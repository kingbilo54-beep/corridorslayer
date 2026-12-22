"""Export V3 source atlases into individual native-resolution sheets and GIF previews.
Run with: python boss_battle_spritesheets/bosses_V3/build_assets.py
Requires Pillow. Source images are never resized or overwritten.
"""
from pathlib import Path
import hashlib
import json
import sys
import statistics
from PIL import Image

ROOT = Path(__file__).resolve().parent
LAYOUT = json.loads((ROOT / "atlas_layout.json").read_text(encoding="utf-8-sig"))
PLAN = json.loads((ROOT / "production_plan.json").read_text(encoding="utf-8-sig"))
TIMING = json.loads((ROOT / "source_timing.json").read_text(encoding="utf-8-sig"))
HOVERING = {"interceptor", "dragon", "corrupted_gryphon", "void_lurker"}
DEFAULT_MS = {"idle": 125, "locomotion": 100, "hurt": 95, "attack_prepare": 145,
              "recovery": 125, "transformation": 145, "death": 175, "effect": 85,
              "action": 120}

def cells(image, cols, rows):
    w, h = image.size
    return [[image.crop((round(x*w/cols), round(y*h/rows),
                         round((x+1)*w/cols), round((y+1)*h/rows)))
             for x in range(cols)] for y in range(rows)]

def four_from_grid(grid, index, clip_count):
    if clip_count == 1:
        return [frame for row in grid for frame in row]
    return grid[index][:4]

def equal_frames(frames):
    size = (max(im.width for im in frames), max(im.height for im in frames))
    result = []
    for im in frames:
        canvas = Image.new("RGBA", size)
        canvas.paste(im, ((size[0]-im.width)//2, size[1]-im.height))
        result.append(canvas)
    return result

def gif_frame(im):
    rgb = im.convert("RGB")
    pal = rgb.quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    mask = im.getchannel("A").point(lambda a: 255 if a < 128 else 0)
    pal.paste(255, mask=mask)
    return pal

def save_clip(boss, group, name, frames, source, kind, is_loop=False, phase=None):
    flip = boss == "dragon" and group == "effects" and name in {
        "ice_breath", "ice_breath_impact", "ice_beam", "ice_beam_impact"}
    if flip:
        frames = [frame.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for frame in frames]
    frames = equal_frames(frames)
    folder = ROOT / boss
    sheet_dir = folder / "sheets" / group
    preview_dir = folder / "previews" / group
    sheet_dir.mkdir(parents=True, exist_ok=True)
    preview_dir.mkdir(parents=True, exist_ok=True)
    w, h = frames[0].size
    sheet = Image.new("RGBA", (w*len(frames), h))
    for i, frame in enumerate(frames):
        sheet.paste(frame, (i*w, 0))
    png = sheet_dir / (name + ".png")
    gif = preview_dir / (name + ".gif")
    sheet.save(png, compress_level=4)
    timing = TIMING.get(boss, {}).get(str(phase), {}).get(name)
    ms = DEFAULT_MS[kind]
    if timing and timing.get("duration_seconds"):
        ms = max(40, round(timing["duration_seconds"]*1000/len(frames)))
    palette_frames = [gif_frame(f) for f in frames]
    opts = dict(save_all=True, append_images=palette_frames[1:],
                duration=ms, disposal=2, transparency=255, optimize=False)
    if is_loop:
        opts["loop"] = 0
    palette_frames[0].save(gif, **opts)
    hashes = [hashlib.sha256(f.tobytes()).hexdigest() for f in frames]
    edge_flags = []
    for i, f in enumerate(frames):
        a = f.getchannel("A")
        bbox = a.point(lambda x: 255 if x > 180 else 0).getbbox()
        if bbox is None:
            edge_flags.append({"frame": i, "reason": "empty"})
        elif bbox[0] < 2 or bbox[1] < 2 or bbox[2] > w-2 or bbox[3] > h-2:
            edge_flags.append({"frame": i, "reason": "alpha near frame edge"})
    if kind == "effect":
        if any(part in name for part in ("impact", "shockwave", "rift", "gravity")):
            anchor_px, method = (round(w * .5), round(h * .75)), "suggested_effect_center"
        elif any(part in name for part in ("beam", "breath", "drain")):
            anchor_px, method = (round(w * .9), round(h * .5)), "suggested_effect_emitter"
        else:
            anchor_px, method = (round(w * .5), round(h * .5)), "suggested_effect_center"
    elif boss in HOVERING:
        anchor_px, method = (round(w * .5), round(h * .5)), "cell_center_hover"
    else:
        bottoms = []
        for frame in frames:
            box = frame.getchannel("A").point(lambda x: 255 if x > 128 else 0).getbbox()
            if box:
                bottoms.append(box[3])
        anchor_px = (round(w * .5), round(statistics.median(bottoms)) if bottoms else round(h * .9))
        method = "median_visible_lower_edge"
    anchor = (round(anchor_px[0] / w, 5), round(anchor_px[1] / h, 5))
    return {
        "sheet": png.relative_to(folder).as_posix(),
        "preview": gif.relative_to(folder).as_posix(),
        "source": source, "source_flipped_horizontally": flip, "kind": kind, "phase": phase,
        "frame_count": len(frames), "frame_size": [w, h],
        "sheet_grid": [len(frames), 1], "frame_order": "left_to_right",
        "anchor_normalized": list(anchor),
        "anchor_px": list(anchor_px), "anchor_method": method,
        "preview_frame_ms": ms, "loop": is_loop,
        "unique_frames": len(set(hashes)), "edge_flags": edge_flags,
        "source_timing": timing,
    }

def main():
    index = {"schema_version": 1, "art_version": "V3",
             "description": "Original generated keyframe art, native PNG exports and GIF previews.",
             "notes": [
                 "Source atlases remain in each boss directory.",
                 "Anchor coordinates are suggested normalized pivots, to be calibrated in the renderer.",
                 "PNG exports preserve native pixels. Native tile sizes vary by source.",
                 "render_scale_to_idle is a suggested width normalization, not an applied resize.",
                 "Preview timing and source event mapping need in-game verification.",
                 "Phase 2 for interceptor, brute and dragon is a visual proposal without existing phase-2 gameplay.",
                 "GIF previews use binary transparency and 256 colors; PNGs retain full alpha."
             ], "generation_brief": "generation_brief.json", "design_review": "design_review.png", "readme": "README.md", "bosses": {}}
    for boss, data in PLAN.items():
        if len(sys.argv) > 1 and boss not in sys.argv[1:]:
            continue
        folder = ROOT / boss
        clips = {}
        idle_width = Image.open(folder / "phase1_idle.png").width // 2
        def export(group, key, frames, src, kind, loop=False, phase=None):
            meta = save_clip(boss, group, key, frames, src, kind, loop, phase)
            meta["render_scale_to_idle"] = round(idle_width / meta["frame_size"][0], 4) if kind != "effect" else None
            clips[group + "/" + key] = meta
        for phase in (1, 2):
            src = f"phase{phase}_idle.png"
            with Image.open(folder / src) as raw:
                grid = cells(raw.convert("RGBA"), 2, 2)
            export(f"phase{phase}", "idle", four_from_grid(grid, 0, 1),
                   src, "idle", True, phase)
        for src, spec in LAYOUT[boss].items():
            with Image.open(folder / src) as raw:
                grid = cells(raw.convert("RGBA"), spec["cols"], spec["rows"])
            kind = spec["type"]
            if kind == "lifecycle":
                export("transition", "transformation", grid[0][:4] + grid[1][:4],
                       src + "#rows=0,1", "transformation")
                export("phase1", "death", grid[2][:4], src + "#row=2", "death", False, 1)
                export("phase2", "death", grid[3][:4], src + "#row=3", "death", False, 2)
                continue
            keys = list(spec["clips"])
            if boss == "astral_centaur" and src == "phase1_support_atlas.png":
                keys = ["locomotion", "attack_prepare", "hurt", "recovery"]
            for row, key in enumerate(keys):
                frames = four_from_grid(grid, row, len(keys))
                if kind == "effects":
                    export("effects", key, frames, src + f"#row={row}", "effect")
                elif kind == "support":
                    export(f"phase{spec['phase']}", key, frames, src + f"#row={row}",
                           key, key == "locomotion", spec["phase"])
                else:
                    export(f"phase{spec['phase']}", key, frames, src + f"#row={row}",
                           "action", key == "counter_hold", spec["phase"])
        manifest = {"schema_version": 1, "boss_id": boss,
                    "facing": "left", "phase2_proposed": data["phase2_proposed"],
                    "clips": clips, "planned_actions": data["phases"]}
        (folder / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        index["bosses"][boss] = {"manifest": f"{boss}/manifest.json", "clip_count": len(clips)}
        print(boss, len(clips), flush=True)
    for boss in PLAN:
        manifest_path = ROOT / boss / "manifest.json"
        if boss not in index["bosses"] and manifest_path.exists():
            existing = json.loads(manifest_path.read_text(encoding="utf-8"))
            index["bosses"][boss] = {"manifest": f"{boss}/manifest.json", "clip_count": len(existing["clips"])}
    (ROOT / "manifest.json").write_text(json.dumps(index, indent=2, ensure_ascii=False), encoding="utf-8")

if __name__ == "__main__":
    main()

