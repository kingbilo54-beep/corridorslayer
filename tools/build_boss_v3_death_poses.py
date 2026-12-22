"""Build one-shot death strips from individually drawn, articulated poses.

The first frame is the existing idle. Every following frame is a separately
drawn pose. No image interpolation or reversed playback is used.
"""
from pathlib import Path
import json
import numpy as np
from PIL import Image
from build_boss_v3_motion_poses import ORIGINAL, OUTPUT, GROUND, cuts, solid_bounds, core_x
from build_boss_v3_breathing_poses import idle_endpoint


def build_boss(folder):
    boss = folder.name
    clips = json.loads((ORIGINAL/boss/"manifest.json").read_text(encoding="utf-8-sig"))["clips"]
    source = Image.open(folder/"death_generated_source.png").convert("RGBA")
    if boss == "dragon":
        a = np.asarray(source.getchannel("A")).copy()
        a[:65,:100] = 0  # generated sheet's detached top-left matte
        source.putalpha(Image.fromarray(a).point(
            lambda v: 0 if v <= 96 else round(v * min(1., (v-96)/48))))
    alpha = np.asarray(source)[:,:,3]
    xs, ys = cuts((alpha>=128).sum(axis=0)), cuts((alpha>=128).sum(axis=1))
    output = {}
    for phase in (1,2):
        idle = clips[f"phase{phase}/idle"]
        iw, ih = idle["frame_size"]
        reference = Image.open(ORIGINAL/boss/idle["sheet"]).convert("RGBA").crop((0,0,iw,ih))
        l,t,r,b = solid_bounds(reference)
        target_x = core_x(reference,(l,t,r,b))
        poses, boxes = [], []
        for row in range((phase-1)*2,phase*2):
            for col in range(4):
                cell = source.crop((xs[col],ys[row],xs[col+1],ys[row+1]))
                cell.putalpha(cell.getchannel("A").point(lambda v: 0 if v<8 else v))
                box = solid_bounds(cell)
                if box is None: raise ValueError(f"Empty death pose {boss}/{phase}")
                poses.append(cell); boxes.append(box)
        first = boxes[0]
        scale = (((r-l)/(first[2]-first[0]))*((b-t)/(first[3]-first[1])))**.5
        layers = []
        for i,(cell,box) in enumerate(zip(poses,boxes)):
            x,y,xx,yy=box
            axis=core_x(cell,box)
            dx=target_x-scale*axis
            fall=0 if boss in GROUND else (b-t)*.22*(i/7)**2
            dy=b+fall-scale*yy
            x, y, xx, yy=max(0,x-4),max(0,y-4),min(cell.width,xx+4),min(cell.height,yy+4)
            crop=cell.crop((x,y,xx,yy)).resize(
                (max(1,round((xx-x)*scale)),max(1,round((yy-y)*scale))), Image.Resampling.LANCZOS)
            layers.append((crop,round(dx+scale*x),round(dy+scale*y)))
        # Start on the same breathing pose used by the live renderer.
        endpoint,(ex,ey)=idle_endpoint(boss,phase,idle["anchor_px"],iw)
        # Grow the canvas around the reference coordinate system if needed.
        left=min(0,ex,min(x for _,x,y in layers)); top=min(0,ey,min(y for _,x,y in layers))
        right=max(iw,ex+endpoint.width,max(x+im.width for im,x,y in layers))
        bottom=max(ih,ey+endpoint.height,max(y+im.height for im,x,y in layers))
        margin=4
        ox,oy=margin-left,margin-top
        w,h=right-left+margin*2,bottom-top+margin*2
        strip=Image.new("RGBA",(w*9,h))
        strip.alpha_composite(endpoint,(ex+ox,ey+oy))
        for i,(im,x,y) in enumerate(layers,1):
            strip.alpha_composite(im,(i*w+x+ox,y+oy))
        name=f"phase{phase}_death.png"
        strip.save(folder/name,optimize=True)
        output[f"phase{phase}/death"]={"sheet":name,"frame_size":[w,h],"frame_count":9,
            "anchor_px":[idle["anchor_px"][0]+ox,idle["anchor_px"][1]+oy],"scale_width":iw}
    (folder/"death_manifest.json").write_text(json.dumps(output,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    for directory in sorted(OUTPUT.iterdir()):
        if directory.is_dir() and (directory/"death_generated_source.png").exists():
            build_boss(directory)
            print(directory.name,flush=True)
