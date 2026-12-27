"""Derive bounded, cell-aligned runtime atlases from the untouched source sheets."""
import argparse
import json
from pathlib import Path
from PIL import Image
from champion_assets import CHAMPION_FOLDERS, ROOT, load_sheets

OUT = ROOT / "champions" / "runtime_v1"
BODY = {"idle", "ability", "ascend", "descend", "airborne_attack", "dash_forward",
        "dash_return", "attack_combo", "finishing_strike", "lunar_crescent_cast",
        "eclipse_cast", "moonfall_cast", "solar_judgment_cast",
        "divine_radiance_cast", "heavens_arsenal_cast"}


def build(core=False):
    OUT.mkdir(parents=True, exist_ok=True)
    manifest_path = OUT / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    for key in CHAMPION_FOLDERS:
        target = OUT / key
        target.mkdir(exist_ok=True)
        for clip, spec in load_sheets(key).items():
            if core and clip not in {"idle", "summon_effect"}:
                continue
            if clip in manifest.get(key, {}) and (target / (clip + ".png")).is_file():
                continue
            limit = 512 if clip == "master" else 384 if clip == "portrait" else 256 if clip in BODY else 160
            ratio = limit / max(spec.cell)
            cell = tuple(max(1, round(d * ratio)) for d in spec.cell)
            size = tuple(cell[i] * spec.grid[i] for i in range(2))
            with Image.open(spec.path) as source:
                image = source.convert("RGBA").resize(size, Image.Resampling.LANCZOS)
                image.save(target / (clip + ".png"), optimize=True)
            manifest.setdefault(key, {})[clip] = {
                "file": f"{key}/{clip}.png", "cell": cell, "grid": spec.grid}
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", action="store_true")
    build(parser.parse_args().core)
