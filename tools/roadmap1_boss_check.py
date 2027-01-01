"""Inspect the actual V3 runtime selections, including pose replacements."""
from collections import Counter
import csv
from pathlib import Path
import sys
import pygame
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import boss_v3_art as art


def inspect():
    for boss in art._index():
        clips = art.manifest(boss)["clips"]
        for key in clips:
            if key.startswith("effects/"):
                continue
            folder, clip = art._body_clip(boss, key)
            path = folder / clip["sheet"]
            w, h = clip["frame_size"]
            count = clip["frame_count"]
            ax, ay = clip["anchor_px"]
            with Image.open(path) as image:
                assert image.size == (count*w, h), path
                assert 0 <= ax <= w and 0 <= ay <= h, path
                alpha = image.convert("RGBA").getchannel("A")
                boxes = [alpha.crop((i*w, 0, (i+1)*w, h)).getbbox() for i in range(count)]
                assert all(boxes), path
                edges = sum(b[0] == 0 or b[1] == 0 or b[2] == w or b[3] == h for b in boxes)
            frames = art.body_frames(boss, key, 160)
            assert len(frames) == count, key
            bounds = [frame.get_bounding_rect(min_alpha=32) for frame in frames]
            assert all(b.height for b in bounds), key
            heights = [b.height for b in bounds]
            unique = len({pygame.image.tobytes(frame, "RGBA") for frame in frames})
            yield dict(boss=boss, clip=key, path=path.relative_to(ROOT).as_posix(),
                       width=w, height=h, frames=count, unique=unique, anchor=f"{ax}/{ay}",
                       edges=edges, min_height=min(heights), max_height=max(heights),
                       canvas=f"{frames[0].width}x{frames[0].height}")


if __name__ == "__main__":
    rows = list(inspect())
    with (ROOT / "reports/ROADMAP_1_BOSS_CLIPS.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), Counter(r["frames"] for r in rows), "edge", sum(bool(r["edges"]) for r in rows))
