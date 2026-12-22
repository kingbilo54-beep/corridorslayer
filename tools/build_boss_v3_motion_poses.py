"""Build forward locomotion cycles from individually drawn eight-pose sheets.

Only crop, alpha cleanup and uniform scaling are used. The simulation owns
movement. Ground poses share a foot baseline, hover poses a central anchor.
"""
import json
from statistics import median

import numpy as np
from PIL import Image
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "boss_battle_spritesheets" / "bosses_V3"
OUTPUT = ROOT / "boss_battle_spritesheets" / "bosses_V3_motion_poses"
GROUND = {"astral_centaur", "brute", "colossal_armadillo", "dreadmaw_behemoth",
          "obsidian_mantis", "shadow_weave", "spire_walker"}


def cuts(projection):
    n = len(projection)
    result = [0]
    for i in range(1, 4):
        center, radius = n*i/4, round(n/4*.12)
        candidates = range(round(center)-radius, round(center)+radius+1)
        result.append(min(candidates, key=lambda j:
            float(projection[max(0,j-2):j+3].mean()) + abs(j-center)*.003))
    return result + [n]


def solid_bounds(image):
    return image.getchannel("A").point(lambda v: 255 if v >= 128 else 0).getbbox()


def core_x(image, box):
    """Estimate the central torso axis while discounting feet and horns."""
    l,t,r,b = box
    band = np.asarray(image.getchannel("A"))[round(t+(b-t)*.34):round(t+(b-t)*.67), l:r]
    weights = (band >= 128).sum(axis=0).astype(float)
    if not weights.sum():
        return (l+r)/2
    return l + float(np.dot(np.arange(r-l), weights) / weights.sum())


def build_boss(folder):
    boss = folder.name
    clips = json.loads((ORIGINAL / boss / "manifest.json").read_text(encoding="utf-8-sig"))["clips"]
    result = {}
    for phase in (1, 2):
        source = Image.open(folder / f"phase{phase}_locomotion_source.png").convert("RGBA")
        if boss == "primordial_serpent" and phase == 2:
            source.putalpha(source.getchannel("A").point(
                lambda v: 0 if v <= 24 else round(v * min(1., (v-24)/40))))
        alpha = np.asarray(source)[:, :, 3]
        xs = cuts((alpha >= 128).sum(axis=0))
        sh = source.height
        projection = (alpha >= 128).sum(axis=1)
        mid = min(range(round(sh*.44), round(sh*.56)),
                  key=lambda j: float(projection[j-2:j+3].mean()) + abs(j-sh/2)*.003)
        ys = [0, mid, sh]
        original = clips[f"phase{phase}/idle"]
        iw, ih = original["frame_size"]
        px, py = round(iw*.25), round(ih*.25)
        w, h = iw+2*px, ih+2*py
        sheet = Image.open(ORIGINAL / boss / original["sheet"]).convert("RGBA")
        reference = sheet.crop((0,0,iw,ih))
        tx, ty, tr, tb = solid_bounds(reference)
        target_x = core_x(reference, (tx,ty,tr,tb)) + px
        ty, tb = ty+py, tb+py
        frames, bounds = [], []
        for row in range(2):
            for col in range(4):
                cell = source.crop((xs[col],ys[row],xs[col+1],ys[row+1]))
                cell.putalpha(cell.getchannel("A").point(lambda v: 0 if v < 8 else v))
                box = solid_bounds(cell)
                if box is None:
                    raise ValueError(f"Empty pose {boss} {phase} {row} {col}")
                frames.append(cell)
                bounds.append(box)
        scale = (((tr-tx) / median(v[2]-v[0] for v in bounds)) *
                 ((tb-ty) / median(v[3]-v[1] for v in bounds))) ** .5
        axes = [core_x(cell, box) for cell,box in zip(frames,bounds)]
        for _ in range(25):
            placements = []
            for axis, box in zip(axes, bounds):
                l,t,r,b = box
                dx = target_x-scale*axis
                dy = tb-scale*b if boss in GROUND else (ty+tb)/2-scale*(t+b)/2
                placements.append((dx,dy))
            if all(dx+scale*(v[0]-4)>=0 and dy+scale*(v[1]-4)>=0
                   and dx+scale*(v[2]+4)<=w and dy+scale*(v[3]+4)<=h
                   for (dx,dy),v in zip(placements,bounds)):
                break
            scale *= .96
        else:
            raise ValueError(f"Cannot fit locomotion {boss} {phase}")
        strip = Image.new("RGBA", (w*8,h))
        for i,(cell,box,(dx,dy)) in enumerate(zip(frames,bounds,placements)):
            l,t,r,b = box
            l,t,r,b = max(0,l-4),max(0,t-4),min(cell.width,r+4),min(cell.height,b+4)
            crop = cell.crop((l,t,r,b)).resize(
                (max(1,round((r-l)*scale)),max(1,round((b-t)*scale))), Image.Resampling.LANCZOS)
            x,y = round(dx+scale*l),round(dy+scale*t)
            if x<0 or y<0 or x+crop.width>w or y+crop.height>h:
                raise ValueError(f"Pose outside canvas {boss} {phase} {i}")
            strip.alpha_composite(crop,(i*w+x,y))
        name = f"phase{phase}_locomotion.png"
        strip.save(folder / name, optimize=True)
        result[f"phase{phase}/locomotion"] = {
            "sheet":name,"frame_size":[w,h],"frame_count":8,
            "anchor_px":[original["anchor_px"][0]+px,original["anchor_px"][1]+py],
            "scale_width":iw,"scale_from_generated":round(scale,5)}
    (folder/"locomotion_manifest.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    for directory in sorted(OUTPUT.iterdir()):
        if directory.is_dir() and (directory/"phase1_locomotion_source.png").exists():
            build_boss(directory)
            print(directory.name,flush=True)
