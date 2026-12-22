"""Build form-change sequences from newly drawn poses, preserving idle endpoints.

Each source is a 4 by 2 sheet. Intermediate poses share one uniform scale.
No frames are interpolated, mirrored or duplicated.
"""
import json
from statistics import median

import numpy as np
from PIL import Image
from build_boss_v3_motion_poses import ROOT, ORIGINAL, OUTPUT, GROUND, cuts, solid_bounds
from build_boss_v3_breathing_poses import idle_endpoint


def build_boss(folder):
    boss = folder.name
    clips = json.loads((ORIGINAL / boss / "manifest.json").read_text(encoding="utf-8-sig"))["clips"]
    idle1, idle2 = clips["phase1/idle"], clips["phase2/idle"]
    iw, ih = idle1["frame_size"]
    px, py = round(iw * .25), round(ih * .25)
    w, h = iw + 2 * px, ih + 2 * py
    anchor = (idle1["anchor_px"][0] + px, idle1["anchor_px"][1] + py)
    endpoints = []
    for phase in (1, 2):
        frame, (x, y) = idle_endpoint(boss, phase, anchor, iw)
        if x < 0 or y < 0 or x + frame.width > w or y + frame.height > h:
            raise ValueError(f"Idle endpoint outside canvas: {boss}/{phase}")
        canvas = Image.new("RGBA", (w, h))
        canvas.alpha_composite(frame, (x, y))
        endpoints.append(canvas)
    l, t, r, b = solid_bounds(endpoints[0])
    source = Image.open(folder / "transformation_generated_source.png").convert("RGBA")
    # This generated sheet contains a translucent gray rectangular matte.
    # Remove that low-alpha matte while retaining the opaque painted contours.
    if boss == "shadow_weave":
        source.putalpha(source.getchannel("A").point(
            lambda v: 0 if v <= 72 else round(v * min(1., (v-72)/56))))
    alpha = np.asarray(source)[:, :, 3]
    xs = cuts((alpha >= 128).sum(axis=0))
    height = source.height
    projection = (alpha >= 128).sum(axis=1)
    middle = min(range(round(height * .44), round(height * .56)),
                 key=lambda j: float(projection[j-2:j+3].mean()) + abs(j-height/2) * .003)
    ys = [0, middle, height]
    frames, boxes = [], []
    for row in range(2):
        for col in range(4):
            cell = source.crop((xs[col], ys[row], xs[col+1], ys[row+1]))
            cell.putalpha(cell.getchannel("A").point(lambda v: 0 if v < 8 else v))
            box = solid_bounds(cell)
            if box is None:
                raise ValueError(f"Empty transformation pose: {boss} {row} {col}")
            frames.append(cell)
            boxes.append(box)
    scale = (((r-l) / median(v[2]-v[0] for v in boxes[:2])) *
             ((b-t) / median(v[3]-v[1] for v in boxes[:2]))) ** .5
    center_y = (t + b) / 2
    for _ in range(25):
        placements = []
        for box in boxes:
            x, y, xx, yy = box
            dx = (l+r)/2 - scale*(x+xx)/2
            dy = b - scale*yy if boss in GROUND else center_y - scale*(y+yy)/2
            placements.append((dx, dy))
        if all(dx + scale*(v[0]-4) >= 0 and dy + scale*(v[1]-4) >= 0
               and dx + scale*(v[2]+4) <= w and dy + scale*(v[3]+4) <= h
               for (dx, dy), v in zip(placements, boxes)):
            break
        scale *= .96
    else:
        raise ValueError(f"Cannot fit transformation: {boss}")
    result = [endpoints[0]]
    for cell, box, (dx, dy) in zip(frames, boxes, placements):
        l0, t0, r0, b0 = box
        l0, t0 = max(0, l0-4), max(0, t0-4)
        r0, b0 = min(cell.width, r0+4), min(cell.height, b0+4)
        crop = cell.crop((l0, t0, r0, b0))
        crop = crop.resize((max(1, round(crop.width*scale)), max(1, round(crop.height*scale))),
                           Image.Resampling.LANCZOS)
        x, y = round(dx + scale*l0), round(dy + scale*t0)
        if x < 0 or y < 0 or x+crop.width > w or y+crop.height > h:
            raise ValueError(f"Transformation outside canvas: {boss}")
        canvas = Image.new("RGBA", (w, h))
        canvas.alpha_composite(crop, (x, y))
        result.append(canvas)
    result.append(endpoints[1])
    strip = Image.new("RGBA", (w * len(result), h))
    for i, frame in enumerate(result):
        strip.paste(frame, (i*w, 0))
    strip.save(folder / "transformation.png", optimize=True)
    data = {"transition/transformation": {"sheet": "transformation.png",
            "frame_size": [w, h], "frame_count": len(result),
            "anchor_px": list(anchor), "scale_width": iw}}
    (folder / "transformation_manifest.json").write_text(json.dumps(data, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    for directory in sorted(OUTPUT.iterdir()):
        if directory.is_dir() and (directory / "transformation_generated_source.png").exists():
            build_boss(directory)
            print(directory.name, flush=True)
