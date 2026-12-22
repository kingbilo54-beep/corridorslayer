"""Build the two breathing cycles from separately drawn, forward-ordered poses."""
import json
from statistics import median
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from build_boss_v3_motion_poses import ORIGINAL, OUTPUT, GROUND, cuts, solid_bounds, core_x

CYCLE_MS = {
    "dragon": 2400, "astral_centaur": 2200, "interceptor": 2000, "brute": 3000,
    "colossal_armadillo": 3200, "corrupted_gryphon": 2300, "dreadmaw_behemoth": 3200,
    "obsidian_mantis": 2400, "primordial_serpent": 2800, "shadow_weave": 2600,
    "spire_walker": 3000, "void_lurker": 2600,
}


def clean_generated_matte(cell):
    # Remove isolated generated matte flecks, keeping the body and its feather edge.
    alpha = cell.getchannel("A")
    small = alpha.resize((max(1,cell.width//2),max(1,cell.height//2)),Image.Resampling.NEAREST)
    a = np.asarray(small) >= 128
    seen = np.zeros(a.shape,dtype=bool)
    best = []
    height,width=a.shape
    for y,x in zip(*np.nonzero(a)):
        if seen[y,x]: continue
        seen[y,x]=True
        stack=[(int(y),int(x))]
        component=[]
        while stack:
            yy,xx=stack.pop()
            component.append((yy,xx))
            for ny,nx in ((yy-1,xx),(yy+1,xx),(yy,xx-1),(yy,xx+1)):
                if 0<=ny<height and 0<=nx<width and a[ny,nx] and not seen[ny,nx]:
                    seen[ny,nx]=True
                    stack.append((ny,nx))
        if len(component)>len(best): best=component
    if not best: return cell
    mask=np.zeros(a.shape,dtype=np.uint8)
    yy,xx=zip(*best); mask[yy,xx]=255
    mask=Image.fromarray(mask).filter(ImageFilter.MaxFilter(9)).resize(cell.size,Image.Resampling.BILINEAR)
    clean=np.minimum(np.asarray(alpha),np.asarray(mask))
    cell.putalpha(Image.fromarray(clean))
    return cell


def build_boss(folder):
    boss=folder.name
    clips=json.loads((ORIGINAL/boss/"manifest.json").read_text(encoding="utf-8-sig"))["clips"]
    source=Image.open(folder/"idle_generated_source.png").convert("RGBA")
    alpha=np.asarray(source)[:,:,3]
    xs,ys=cuts((alpha>=128).sum(axis=0)),cuts((alpha>=128).sum(axis=1))
    output={}
    for phase in (1,2):
        idle=clips[f"phase{phase}/idle"]
        iw,ih=idle["frame_size"]
        px,py=round(iw*.25),round(ih*.25)
        w,h=iw+2*px,ih+2*py
        ref=Image.open(ORIGINAL/boss/idle["sheet"]).convert("RGBA").crop((0,0,iw,ih))
        l,t,r,b=solid_bounds(ref)
        target_x=core_x(ref,(l,t,r,b))+px
        t,b=t+py,b+py
        poses,boxes=[],[]
        for row in range((phase-1)*2,phase*2):
            for col in range(4):
                cell=source.crop((xs[col],ys[row],xs[col+1],ys[row+1]))
                cell.putalpha(cell.getchannel("A").point(lambda v: 0 if v<8 else v))
                if boss in ("corrupted_gryphon", "dragon"): cell=clean_generated_matte(cell)
                box=solid_bounds(cell)
                if box is None: raise ValueError(f"Empty idle pose {boss}/{phase}")
                poses.append(cell); boxes.append(box)
        scale=(((r-l)/median(v[2]-v[0] for v in boxes)) *
               ((b-t)/median(v[3]-v[1] for v in boxes)))**.5
        axes=[core_x(cell,box) for cell,box in zip(poses,boxes)]
        for _ in range(25):
            placements=[]
            for axis,box in zip(axes,boxes):
                x,y,xx,yy=box
                dx=target_x-scale*axis
                dy=b-scale*yy if boss in GROUND else (t+b)/2-scale*(y+yy)/2
                placements.append((dx,dy))
            if all(dx+scale*(v[0]-4)>=0 and dy+scale*(v[1]-4)>=0 and
                   dx+scale*(v[2]+4)<=w and dy+scale*(v[3]+4)<=h
                   for (dx,dy),v in zip(placements,boxes)): break
            scale*=.96
        else: raise ValueError(f"Cannot fit idle {boss}/{phase}")
        strip=Image.new("RGBA",(w*8,h))
        for i,(cell,box,(dx,dy)) in enumerate(zip(poses,boxes,placements)):
            x,y,xx,yy=box
            x,y,xx,yy=max(0,x-4),max(0,y-4),min(cell.width,xx+4),min(cell.height,yy+4)
            crop=cell.crop((x,y,xx,yy)).resize(
                (max(1,round((xx-x)*scale)),max(1,round((yy-y)*scale))),Image.Resampling.LANCZOS)
            cx,cy=round(dx+scale*x),round(dy+scale*y)
            if cx<0 or cy<0 or cx+crop.width>w or cy+crop.height>h:
                raise ValueError(f"Idle outside canvas {boss}/{phase}/{i}")
            strip.alpha_composite(crop,(i*w+cx,cy))
        name=f"phase{phase}_breathing.png"
        strip.save(folder/name,optimize=True)
        output[f"phase{phase}/idle"]={"sheet":name,"frame_size":[w,h],"frame_count":8,
            "anchor_px":[idle["anchor_px"][0]+px,idle["anchor_px"][1]+py],
            "scale_width":iw,"preview_frame_ms":CYCLE_MS[boss]/8}
    (folder/"breathing_manifest.json").write_text(json.dumps(output,indent=2)+"\n",encoding="utf-8")


def idle_endpoint(boss, phase, target_anchor, target_width):
    """Return a tight idle pose and its position relative to a target pivot."""
    folder = OUTPUT / boss
    clip = json.loads((folder/"breathing_manifest.json").read_text(encoding="utf-8"))[f"phase{phase}/idle"]
    w,h = clip["frame_size"]
    frame = Image.open(folder/clip["sheet"]).convert("RGBA").crop((0,0,w,h))
    box = frame.getchannel("A").point(lambda v: 255 if v>=8 else 0).getbbox()
    scale = target_width / clip["scale_width"]
    crop = frame.crop(box)
    crop = crop.resize((max(1,round(crop.width*scale)),max(1,round(crop.height*scale))),
                       Image.Resampling.LANCZOS)
    ax,ay = clip["anchor_px"]
    dx,dy = round((box[0]-ax)*scale),round((box[1]-ay)*scale)
    return crop,(target_anchor[0]+dx,target_anchor[1]+dy)


if __name__=="__main__":
    for directory in sorted(OUTPUT.iterdir()):
        if directory.is_dir() and (directory/"idle_generated_source.png").exists():
            build_boss(directory)
            print(directory.name,flush=True)
