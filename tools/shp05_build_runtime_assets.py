"""Build half-resolution runtime derivatives without modifying SHP-02/03 sources."""
import hashlib
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "ship_assets/runtime_v1"
MANIFEST = {}


def export(source, destination, crop=None):
    target = OUT / destination
    target.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source) as image:
        image = image.convert("RGBA")
        if crop:
            x, y, w, h = crop
            image = image.crop((x, y, x + w, y + h))
        image = image.resize((round(image.width / 2), round(image.height / 2)),
                             Image.Resampling.LANCZOS)
        image.save(target, optimize=True)
        MANIFEST[destination.as_posix()] = {
            "source": source.relative_to(ROOT).as_posix(),
            "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            "crop_px": crop, "size_px": image.size,
        }


def main():
    for hull in range(1, 13):
        folder = ROOT / f"ship_assets/modular_v1/hull_{hull:02d}"
        bounds = json.loads((folder / "metadata.json").read_text(encoding="utf-8-sig"))["hull_bounds_px"]
        for name in ("hull", "sockets", "foreground_armor"):
            export(folder / "layers" / f"{name}.png",
                   Path(f"hulls/hull_{hull:02d}/{name}.png"), bounds)
    for motif in range(1, 6):
        for view in ("standard", "late"):
            folder = ROOT / f"ship_assets/modular_weapons_v1/weapons/motif_{motif:02d}/{view}"
            for name in ("cannon_idle", "cannon_fire_sheet"):
                export(folder / f"{name}.png",
                       Path(f"weapons/motif_{motif:02d}/{view}/{name}.png"))
    (OUT / "manifest.json").write_text(json.dumps({
        "scale": 0.5, "description": "Runtime derivatives; original coordinates remain authoritative.",
        "files": MANIFEST}, indent=2), encoding="utf-8")
    print(f"Generated {len(MANIFEST)} runtime PNGs in {OUT}")


if __name__ == "__main__":
    main()
