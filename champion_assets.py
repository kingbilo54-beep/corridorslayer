"""Read the three published champion sheet metadata formats without rewriting art."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from dataclasses import dataclass

ROOT = Path(__file__).resolve().parent
CHAMPION_DIR = ROOT / "champions"
# Stable runtime IDs. The source folder for Lunara is named luna.
CHAMPION_FOLDERS = {
    "ingenieur": "ingenieur", "lyra": "lyra", "nova": "nova",
    "kuroi": "kuroi", "lunara": "luna", "solaris": "solaris",
}


@dataclass(frozen=True)
class Sheet:
    path: Path
    size: tuple
    cell: tuple
    grid: tuple
    frames: int
    fps: float
    loop: bool
    anchor: tuple


def _sheet(folder, name, data):
    filename = data.get("file", name)
    if not filename.endswith(".png"):
        filename += ".png"
    path = (folder / filename).resolve()
    if not path.is_relative_to(folder.resolve()):
        raise ValueError(f"Invalid asset path: {filename}")
    size = data.get("size_px") or (data.get("width"), data.get("height"))
    grid = data.get("grid") or (data.get("columns", 1), data.get("rows", 1))
    cell = data.get("frame_size_px") or (
        data.get("cell_width", data.get("frame_width", size[0] // grid[0])),
        data.get("cell_height", data.get("frame_height", size[1] // grid[1])))
    frames = int(data.get("frame_count", data.get("frames", 1)))
    fps = float(data.get("fps") or 0)
    anchor = tuple(data.get("anchor") or (0.5, 0.5))
    return Sheet(path, tuple(size), tuple(cell), tuple(grid), frames, fps,
                 bool(data.get("loop", False)), anchor)


@lru_cache(maxsize=6)
def load_sheets(champion_id):
    folder = CHAMPION_DIR / CHAMPION_FOLDERS[champion_id]
    data = json.loads((folder / "metadata.json").read_text(encoding="utf-8-sig"))
    entries = {}
    for section in ("static_assets", "assets", "animations"):
        for name, spec in (data.get(section) or {}).items():
            if isinstance(spec, dict):
                key = name.removesuffix(".png")
                entries[key] = _sheet(folder, name, spec)
    return entries


def validate_assets(verify_png=False):
    """Return a JSON-serializable inventory; raise on missing or inconsistent sheets."""
    from PIL import Image
    inventory = {}
    for champion_id in CHAMPION_FOLDERS:
        sheets = load_sheets(champion_id)
        if not {"master", "portrait", "idle", "summon_effect"} <= sheets.keys():
            raise ValueError(f"Incomplete core assets: {champion_id}")
        inventory[champion_id] = {}
        for name, s in sheets.items():
            cols, rows = s.grid
            if (min(*s.size, *s.cell, cols, rows, s.frames) <= 0
                    or s.cell[0] * cols != s.size[0]
                    or s.cell[1] * rows != s.size[1]
                    or s.frames > cols * rows
                    or (s.frames > 1 and s.fps <= 0)
                    or len(s.anchor) != 2 or not all(0 <= v <= 1 for v in s.anchor)):
                raise ValueError(f"Invalid sheet geometry: {s.path}")
            with Image.open(s.path) as image:
                if image.size != s.size or "A" not in image.getbands():
                    raise ValueError(f"Invalid PNG dimensions or alpha: {s.path}")
                if verify_png:
                    image.verify()
            inventory[champion_id][name] = {
                "file": s.path.relative_to(ROOT).as_posix(), "size": s.size,
                "cell": s.cell, "grid": s.grid, "frames": s.frames,
                "fps": s.fps, "loop": s.loop, "anchor": s.anchor}
    return inventory


if __name__ == "__main__":
    print(json.dumps(validate_assets(verify_png=True), indent=2))
