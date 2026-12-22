"""Build portable background packs without modifying original GIFs."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import campaign_system as campaign
from campaign_bg_pack import HEADER, ENTRY, MAGIC, PACK_WIDTH, read_index


def digest_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.digest()


def build_one(task):
    from PIL import Image, ImageOps
    sector, chapter, source, output = task
    source, output = Path(source), Path(output)
    stat = source.stat()
    with Image.open(source) as image:
        width = min(PACK_WIDTH, image.width)
        ratio = image.width / image.height
        height = (round(width * 9 / 16) if abs(ratio - 16 / 9) < .04
                  else round(image.height * width / image.width))
        target_size = (width, height)
    if output.exists():
        try:
            with output.open("rb") as stream:
                info = read_index(stream)
            if ((info.source_size, info.source_mtime_ns) == (stat.st_size, stat.st_mtime_ns)
                    and info.size == target_size):
                return sector, chapter, len(info.frames), output.stat().st_size, "cached"
        except (OSError, ValueError):
            pass
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(".bgpack.tmp")
    digest = digest_file(source)
    try:
        with Image.open(source) as image, temporary.open("w+b") as stream:
            count = image.n_frames
            stream.write(HEADER.pack(MAGIC, width, height, count, stat.st_size,
                                     stat.st_mtime_ns, digest))
            stream.write(b"\0" * (ENTRY.size * count))
            entries = []
            for index in range(count):
                image.seek(index)
                duration = max(10, int(image.info.get("duration", 100)))
                frame = image.convert("RGB")
                if frame.size != target_size:
                    frame = ImageOps.fit(frame, target_size, method=Image.Resampling.BILINEAR)
                start = stream.tell()
                frame.save(stream, "JPEG", quality=90, subsampling=0)
                entries.append((start, stream.tell() - start, duration))
            stream.seek(HEADER.size)
            for entry in entries:
                stream.write(ENTRY.pack(*entry))
        os.replace(temporary, output)
    finally:
        if temporary.exists():
            temporary.unlink()
    return sector, chapter, count, output.stat().st_size, digest.hex()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--sector", type=int, action="append")
    parser.add_argument("--chapter", type=int, action="append")
    args = parser.parse_args()
    tasks = []
    for sector in range(1, 16):
        for chapter in range(1, 4):
            if args.sector and sector not in args.sector or args.chapter and chapter not in args.chapter:
                continue
            stage = (chapter - 1) * 5 + 1
            source = ROOT / campaign.planet_background_path(sector, stage)
            output = ROOT / campaign.planet_background_pack_path(sector, stage)
            tasks.append((sector, chapter, str(source), str(output)))
    start = time.perf_counter()
    results = []
    with ProcessPoolExecutor(max_workers=max(1, args.workers)) as pool:
        pending = {pool.submit(build_one, task): task for task in tasks}
        for future in as_completed(pending):
            result = future.result()
            results.append(result)
            print(f"{len(results)}/{len(tasks)} sector {result[0]} chapter {result[1]} "
                  f"{result[2]} frames {result[3] / 1024**2:.1f} MiB", flush=True)
    print(f"Completed in {time.perf_counter() - start:.1f}s")


if __name__ == "__main__":
    main()
