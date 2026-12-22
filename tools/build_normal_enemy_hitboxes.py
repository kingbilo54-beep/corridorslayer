"""Rebuild world-space collision strips from the authored normal enemy atlases."""
from pathlib import Path
import json
import sys

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import normal_enemy_assets as art


def strips(cell, box, factor, anchor, canvas_size, forward_only=False):
    crop = cell.crop(box)
    size = (max(1, round(crop.width * factor)), max(1, round(crop.height * factor)))
    alpha = np.asarray(crop.getchannel("A").resize(size, Image.Resampling.LANCZOS))
    x0 = round(canvas_size[0] / 2 + (box[0] - anchor[0]) * factor) - canvas_size[0] / 2
    y0 = round(canvas_size[1] / 2 + (box[1] - anchor[1]) * factor) - canvas_size[1] / 2
    result = []
    for y in range(0, size[1], 3):
        xs = np.flatnonzero((alpha[y:y + 3] > 80).any(axis=0))
        if forward_only:
            xs = xs[xs + x0 <= 0]
        if not len(xs):
            continue
        # Preserve large gaps between limbs and tentacles.
        for run in np.split(xs, np.where(np.diff(xs) > 3)[0] + 1):
            if len(run) < 2:
                continue
            result.append([round(x0 + int(run[0]), 1), round(y0 + y, 1),
                           round(x0 + int(run[-1]) + 1, 1),
                           round(y0 + min(size[1], y + 3), 1)])
    return result


def main():
    data = {}
    for kind, profile in art.PROFILES.items():
        idle_size = art._idle_size(kind)
        data[kind] = {}
        for state in ("idle", "attack"):
            cells, boxes = art._read(kind, state)
            factor, anchor, canvas = art.layout(kind, boxes, idle_size)
            indices = (0,) if state == "idle" else range(16)
            data[kind][state] = {
                str(i): strips(cells[i], boxes[i], factor, anchor, canvas)
                for i in indices}
            if state == "attack" and not profile.projectile:
                ram = profile.attack in ("ram", "armor_ram", "phase_dash")
                data[kind]["contact"] = {
                    str(i): strips(cells[i], boxes[i], factor, anchor, canvas,
                                   forward_only=not ram)
                    for i in (7, 8, 9)}
    (ROOT / "normal_enemy_hitboxes.json").write_text(
        json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
