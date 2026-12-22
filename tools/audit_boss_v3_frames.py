"""Inspect authored V3 body frames for duplicate and ping-pong patterns.

The metrics flag candidates for visual review. They do not establish anatomy.
"""
from pathlib import Path
import hashlib
import json
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "boss_battle_spritesheets" / "bosses_V3"
OUT = ROOT / "artifacts" / "boss_v3_quality"


def pixels(frame):
    a = np.asarray(frame.resize((64, 64), Image.Resampling.LANCZOS)).astype(np.float32) / 255.
    a[:, :, :3] *= a[:, :, 3:4]
    return a


def distance(a, b):
    mask = np.maximum(a[:, :, 3], b[:, :, 3]) > .12
    return float(np.abs(a-b)[mask].mean()) if mask.any() else 0.


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    results = {}
    for boss in json.loads((ART / "manifest.json").read_text(encoding="utf-8-sig"))["bosses"]:
        clips = json.loads((ART / boss / "manifest.json").read_text(encoding="utf-8-sig"))["clips"]
        results[boss] = {}
        for key, clip in clips.items():
            if key.startswith("effects/"):
                continue
            sheet = Image.open(ART / boss / clip["sheet"]).convert("RGBA")
            w, h = clip["frame_size"]
            frames = [sheet.crop((i*w, 0, (i+1)*w, h)) for i in range(clip["frame_count"])]
            data = [pixels(f) for f in frames]
            pair = [[round(distance(a, b), 5) for b in data] for a in data]
            exact = len({hashlib.sha256(f.tobytes()).digest() for f in frames})
            maximum = max(map(max, pair)) if pair else 0.
            pingpong = len(pair) == 4 and maximum > 0 and pair[1][3] < maximum * .2
            results[boss][key] = {"frames": len(frames), "unique": exact,
                "max_distance": round(maximum, 5), "possible_return_pose": pingpong,
                "pair_distances": pair}
    (OUT / "source_frame_audit.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    for boss, clips in results.items():
        flags = [k for k, v in clips.items() if v["unique"] < v["frames"] or v["possible_return_pose"]]
        print(boss, len(clips), "review", ", ".join(flags) or "none")


if __name__ == "__main__":
    main()
