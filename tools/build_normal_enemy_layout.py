"""Compute the smallest common, unclipped canvas for each enemy's clips."""
from pathlib import Path
import json
import math
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import normal_enemy_assets as art


def main():
    layouts = {}
    for kind in art.PROFILES:
        _, boxes = art._read(kind, "idle")
        idle = (boxes[0][2] - boxes[0][0], boxes[0][3] - boxes[0][1])
        extent_x = extent_y = 0.
        for state in ("idle", "move", "attack", "hurt", "death"):
            cells, boxes = art._read(kind, state)
            factor, anchor, _ = art.layout(kind, boxes, idle)
            for box in boxes:
                extent_x = max(extent_x, abs((box[0] - anchor[0]) * factor),
                               abs((box[2] - anchor[0]) * factor))
                extent_y = max(extent_y, abs((box[1] - anchor[1]) * factor),
                               abs((box[3] - anchor[1]) * factor))
            del cells
        layouts[kind] = {"idle_size": idle,
                         "canvas": [2 * math.ceil(extent_x + 2),
                                    2 * math.ceil(extent_y + 2)]}
    (ROOT / "normal_enemy_layout.json").write_text(
        json.dumps(layouts, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
