"""Verify GIF metadata, packed frames, source identity and campaign coverage."""
import argparse
import csv
import hashlib
from io import BytesIO
from itertools import permutations
import mmap
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from PIL import Image, ImageChops, ImageStat
import campaign_system as campaign
from campaign_bg_pack import read_index, read_frame


def gif_metadata(path):
    with path.open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data:
        width, height = struct.unpack_from("<HH", data, 6)
        flags = data[10]
        pos = 13 + (3 * 2 ** ((flags & 7) + 1) if flags & 128 else 0)
        delays, delay = [], 100
        while pos < len(data):
            tag = data[pos]
            pos += 1
            if tag == 0x3B:
                break
            if tag == 0x21:
                label = data[pos]
                pos += 1
                if label == 0xF9 and data[pos] >= 4:
                    delay = max(10, struct.unpack_from("<H", data, pos + 2)[0] * 10)
                while data[pos]:
                    pos += 1 + data[pos]
                pos += 1
            elif tag == 0x2C:
                flags = data[pos + 8]
                pos += 9
                if flags & 128:
                    pos += 3 * 2 ** ((flags & 7) + 1)
                pos += 1
                while data[pos]:
                    pos += 1 + data[pos]
                pos += 1
                delays.append(delay)
                delay = 100
            else:
                raise ValueError(f"Unexpected GIF block {tag:#x} in {path}")
    return (width, height), delays


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def thumbnail(data):
    with Image.open(BytesIO(data)) as image:
        image.draft("RGB", (64, 36))
        return image.convert("RGB").resize((64, 36), Image.Resampling.BILINEAR)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="reports/campaign_backgrounds.csv")
    args = parser.parse_args()
    rows, issues, mapped, hashes = [], [], set(), {}
    for sector in range(1, 16):
        first_frames, static_frames, sector_rows = [], [], []
        for chapter in range(1, 4):
            stage = (chapter - 1) * 5 + 1
            source = ROOT / campaign.planet_background_path(sector, stage)
            pack = ROOT / campaign.planet_background_pack_path(sector, stage)
            fallback = ROOT / campaign.planet_static_background_path(sector, stage)
            mapped.add(source.resolve())
            size, delays = gif_metadata(source)
            digest = sha256(source)
            if digest in hashes:
                issues.append(f"Duplicate source content {source} and {hashes[digest]}")
            hashes[digest] = source
            with pack.open("rb") as stream:
                info = read_index(stream)
                if info.source_sha256 != digest or info.source_size != source.stat().st_size:
                    issues.append(f"Source identity mismatch {source}")
                if [f.duration_ms for f in info.frames] != delays:
                    issues.append(f"Frame timing mismatch {source}")
                previous = first = None
                darkest, max_step, black = 255, 0.0, 0
                for i in range(len(info.frames)):
                    image = thumbnail(read_frame(stream, info, i))
                    extrema = image.getextrema()
                    maximum = max(pair[1] for pair in extrema)
                    darkest = min(darkest, maximum)
                    black += int(maximum < 16)
                    if previous is not None:
                        difference = ImageStat.Stat(ImageChops.difference(previous, image)).mean
                        max_step = max(max_step, sum(difference) / 3)
                    else:
                        first = image.copy()
                    previous = image
                seam = sum(ImageStat.Stat(ImageChops.difference(first, previous)).mean) / 3
                first_frames.append(first)
            if black:
                issues.append(f"{black} near-black frames {source}")
            if not fallback.is_file():
                issues.append(f"Missing static fallback {fallback}")
                static_frames.append(None)
            else:
                with Image.open(fallback) as image:
                    static_frames.append(image.convert("RGB").resize((64, 36)))
            row = dict(sector=sector, chapter=chapter, stages=f"{stage}-{stage + 4}",
                source=source.relative_to(ROOT).as_posix(), original_size=f"{size[0]}x{size[1]}",
                frames=len(delays), duration_ms=sum(delays),
                frame_delays_ms="|".join(map(str, sorted(set(delays)))),
                pack=pack.relative_to(ROOT).as_posix(), pack_size=f"{info.size[0]}x{info.size[1]}",
                pack_bytes=pack.stat().st_size, sha256=digest, near_black_frames=black,
                minimum_frame_max_channel=darkest, max_adjacent_difference=round(max_step, 2),
                loop_difference=round(seam, 2), fallback=fallback.relative_to(ROOT).as_posix())
            rows.append(row)
            sector_rows.append(row)
        if all(image is not None for image in static_frames):
            distances = [[sum(ImageStat.Stat(ImageChops.difference(frame, ref)).mean) / 3
                          for ref in static_frames] for frame in first_frames]
            score = lambda order: sum(distances[i][order[i]] for i in range(3))
            best = min(permutations(range(3)), key=score)
            if best != (0, 1, 2):
                issues.append(f"Static thumbnail matching suggests a chapter review in sector {sector}")
            for i, row in enumerate(sector_rows):
                row["static_thumbnail_difference"] = round(distances[i][i], 2)
    found = {p.resolve() for p in (ROOT / "bg").rglob("*") if p.is_file() and p.suffix.lower() == ".gif"}
    for path in sorted(found - mapped):
        issues.append(f"Unmapped GIF {path}")
    for path in sorted(mapped - found):
        issues.append(f"Missing GIF {path}")
    output = ROOT / args.out
    with output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} backgrounds, {sum(r['frames'] for r in rows)} frames, {len(issues)} issues")
    for issue in issues:
        print(issue)
    return bool(issues)


if __name__ == "__main__":
    sys.exit(main())
