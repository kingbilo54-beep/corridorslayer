"""Validate planned champion art manifests without loading them in the game."""

import argparse
import json
from pathlib import Path, PurePosixPath
import re
import struct

ROOT = Path(__file__).resolve().parents[1]


def _pair(value, positive=False):
    if not isinstance(value, list) or len(value) != 2:
        return False
    if positive:
        return all(type(n) is int and n > 0 for n in value)
    return all(type(n) in (int, float) and 0 <= n <= 1 for n in value)


def validate_metadata(data, champion_id):
    """Return errors in the declared production targets, including sheet geometry."""
    errors = []
    if not isinstance(data, dict):
        return ["metadata must be an object"]
    if data.get("schema_version") != 1:
        errors.append("unsupported schema_version")
    if data.get("champion_id") != champion_id or not re.fullmatch(r"[a-z][a-z0-9_]*", champion_id):
        errors.append("champion_id does not match the registry directory")
    if data.get("production_status") not in ("planned", "ready"):
        errors.append("invalid production_status")
    if data.get("coordinates") != "normalized_from_frame_top_left":
        errors.append("unsupported coordinates")
    if data.get("facing") not in ("right", "left", "front"):
        errors.append("invalid facing")
    assets = data.get("assets")
    if not isinstance(assets, dict):
        return errors + ["assets must be an object"]
    effects = assets.get("effects")
    if not isinstance(effects, list):
        errors.append("effects must be a list")
        effects = []
    items = [(name, assets.get(name)) for name in ("master", "portrait", "idle", "ability")]
    items += [("effect", item) for item in effects]
    seen = set()
    for kind, item in items:
        if not isinstance(item, dict):
            errors.append(f"{kind}: missing asset definition")
            continue
        name = item.get("file")
        if not isinstance(name, str) or "\\" in name:
            errors.append(f"{kind}: invalid file path")
        else:
            path = PurePosixPath(name)
            if (path.is_absolute() or ".." in path.parts or path.suffix.lower() != ".png"
                    or ":" in name or name in seen
                    or (kind == "effect" and (len(path.parts) < 2 or path.parts[0] != "effects"))):
                errors.append(f"{kind}: unsafe or duplicate file path")
            seen.add(name)
        if not _pair(item.get("anchor")):
            errors.append(f"{kind}: anchor must be normalized")
        if kind in ("master", "portrait"):
            if not _pair(item.get("size_px"), positive=True):
                errors.append(f"{kind}: invalid size_px")
            continue
        frame, grid = item.get("frame_size_px"), item.get("grid")
        count, fps = item.get("frame_count"), item.get("fps")
        if not _pair(frame, positive=True) or not _pair(grid, positive=True):
            errors.append(f"{kind}: invalid frame size or grid")
        elif type(count) is int and count > grid[0] * grid[1]:
            errors.append(f"{kind}: frame_count exceeds grid capacity")
        if type(count) is not int or count < 1:
            errors.append(f"{kind}: invalid frame_count")
        if type(fps) not in (int, float) or not 0 < fps <= 120:
            errors.append(f"{kind}: invalid fps")
        if type(item.get("loop")) is not bool:
            errors.append(f"{kind}: loop must be boolean")
    return errors


def validate_pngs(folder, data):
    """Check PNG headers and declared dimensions after metadata validation succeeds."""
    errors = []
    assets = data["assets"]
    for kind, item in [(k, assets[k]) for k in ("master", "portrait", "idle", "ability")] + [
            ("effect", item) for item in assets["effects"]]:
        path = (folder / item["file"]).resolve()
        if not path.is_relative_to(folder.resolve()):
            errors.append(f"{kind}: file resolves outside asset directory")
            continue
        if not path.is_file():
            errors.append(f"{kind}: missing {item['file']}")
            continue
        with path.open("rb") as stream:
            header = stream.read(33)
        if (len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n" or
                header[12:16] != b"IHDR" or header[24] != 8 or header[25] != 6):
            errors.append(f"{kind}: expected an 8-bit RGBA PNG")
            continue
        actual = struct.unpack(">II", header[16:24])
        expected = item.get("size_px") or [a * b for a, b in zip(item["frame_size_px"], item["grid"])]
        if actual != tuple(expected):
            errors.append(f"{kind}: expected {expected}, found {actual}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-assets", action="store_true", help="also validate the PNGs")
    args = parser.parse_args()
    registry = json.loads((ROOT / "champions/registry.json").read_text(encoding="utf-8"))
    errors = []
    for entry in registry["champions"]:
        key = entry["id"]
        if not re.fullmatch(r"[a-z][a-z0-9_]*", key):
            errors.append(f"invalid registry id: {key!r}")
            continue
        folder = ROOT / "asset_archive/legacy_champions/champions" / key / "new_asset"
        try:
            data = json.loads((folder / "metadata.json").read_text(encoding="utf-8"))
            issues = validate_metadata(data, key)
            if not issues and args.require_assets:
                issues = validate_pngs(folder, data)
            errors.extend(f"{key}: {issue}" for issue in issues)
        except (OSError, ValueError) as exc:
            errors.append(f"{key}: {exc}")
    if errors:
        print("\n".join(errors))
        return 1
    print("Champion visual manifests valid" + ("; PNG headers valid" if args.require_assets else " (targets only)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
