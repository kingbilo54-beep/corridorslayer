"""Build the separately drawn Shadow Weave form-two idle cycle."""
from pathlib import Path
import json
from statistics import median
import numpy as np
from PIL import Image
from build_boss_v3_motion_poses import ROOT, ORIGINAL, OUTPUT, cuts, solid_bounds


def main():
    boss = "shadow_weave"
    folder = OUTPUT / boss
    source = Image.open(folder / "idle_phase2_generated_source.png").convert("RGBA")
    alpha = np.asarray(source)[:, :, 3]
    xs = cuts((alpha >= 128).sum(axis=0))
    # The source contains two equally sized rows.
    h = source.height
    candidates = range(round(h*.44), round(h*.56))
    proj = (alpha >= 128).sum(axis=1)
    middle = min(candidates, key=lambda j: float(proj[j-2:j+3].mean()) + abs(j-h/2)*.003)
    ys = [0, middle, h]
    clip = json.loads((ORIGINAL / boss / "manifest.json").read_text(encoding="utf-8-sig"))["clips"]["phase2/idle"]
    iw, ih = clip["frame_size"]
    px, py = round(iw*.25), round(ih*.25)
    w, h = iw+2*px, ih+2*py
    original = Image.open(ORIGINAL / boss / clip["sheet"]).convert("RGBA")
    l,t,r,b = solid_bounds(original.crop((0,0,iw,ih)))
    l,r,t,b = l+px,r+px,t+py,b+py
    cells, boxes = [], []
    for y in range(2):
        for x in range(4):
            cell = source.crop((xs[x],ys[y],xs[x+1],ys[y+1]))
            cell.putalpha(cell.getchannel("A").point(lambda v: 0 if v < 8 else v))
            cells.append(cell); boxes.append(solid_bounds(cell))
    scale = (((r-l)/median(a[2]-a[0] for a in boxes))*
             ((b-t)/median(a[3]-a[1] for a in boxes)))**.5
    strip = Image.new("RGBA",(w*8,h))
    for i,(cell,box) in enumerate(zip(cells,boxes)):
        x,y,xx,yy=box
        dx=(l+r)/2-scale*(x+xx)/2
        dy=b-scale*yy
        crop=cell.crop((x,y,xx,yy)).resize((round((xx-x)*scale),round((yy-y)*scale)),Image.Resampling.LANCZOS)
        strip.alpha_composite(crop,(i*w+round(dx+x*scale),round(dy+y*scale)))
    strip.save(folder / "phase2_idle.png",optimize=True)
    data={"phase2/idle":{"sheet":"phase2_idle.png","frame_size":[w,h],"frame_count":8,
          "anchor_px":[clip["anchor_px"][0]+px,clip["anchor_px"][1]+py],
          "scale_width":iw,"preview_frame_ms":150}}
    (folder / "idle_manifest.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    main()
