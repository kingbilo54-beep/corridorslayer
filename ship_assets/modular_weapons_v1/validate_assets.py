"""Verify SHP-03 PNGs, frame grids, anchors and all legal/legacy placements."""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageChops
import build_assets as b

def sha(im):
    return hashlib.sha256(im.tobytes()).hexdigest()

def verify():
    manifest=json.loads((b.HERE/"metadata.json").read_text(encoding="utf-8"))
    errors=[]; counts={"weapon_png":0,"effect_png":0,"mount_overlays":0,
                      "compatible_pairs":0,"legacy_pairs":0,"fire_frames":0,
                      "effect_frames":0,"placements_rendered":0}
    guns={}
    def check(condition,message):
        if not condition: errors.append(message)
    def png(path):
        with Image.open(path) as im:
            check(im.mode=="RGBA",f"{path}: mode {im.mode}")
            im=im.convert("RGBA")
        a=im.getchannel("A")
        check(a.getextrema()[0]==0 and a.getextrema()[1]>32,f"{path}: missing alpha")
        return im
    def grid(im,frame,cols,rows,n,label):
        w,h=frame
        check(im.size==(w*cols,h*rows),f"{label}: sheet size {im.size}")
        frames=[]
        for i in range(n):
            x,y=i%cols*w,i//cols*h
            f=im.crop((x,y,x+w,y+h))
            check(b.bbox(f) is not None,f"{label}: empty {i}")
            frames.append(f)
        return frames
    def near_alpha(im,p,r=7):
        x,y=p
        if not (0<=x<im.width and 0<=y<im.height): return False
        return im.getchannel("A").crop((max(0,x-r),max(0,y-r),
            min(im.width,x+r+1),min(im.height,y+r+1))).getextrema()[1]>=32
    for n in range(1,6):
        for view in ("standard","late"):
            root=b.HERE/"weapons"/f"motif_{n:02d}"/view
            meta=manifest["weapons"][f"motif_{n:02d}"][view]
            base=png(root/"cannon_idle.png");counts["weapon_png"]+=1
            sheet=png(root/"cannon_fire_sheet.png");counts["weapon_png"]+=1
            frames=grid(sheet,meta["frame_px"],meta["columns"],meta["rows"],meta["fire_frame_count"],str(root))
            counts["fire_frames"]+=len(frames)
            check(base.size==tuple(meta["frame_px"]),f"{root}: base dimensions")
            for level in range(3*n-2,3*n+1):
                accented=b.accent_art(base,level)
                check(accented.getchannel("A").tobytes()==base.getchannel("A").tobytes(),
                      f"{root}: accent changed alpha at level {level}")
            check(len({sha(f) for f in frames})>=4,f"{root}: no distinct recoil frames")
            for p in meta["muzzles_idle_px"]:
                check(near_alpha(base,p),f"{root}: idle muzzle outside artwork {p}")
            for i,points in enumerate(meta["muzzles_by_frame"]):
                for p in points:
                    check(near_alpha(frames[i],p,12),f"{root}: frame {i} muzzle outside artwork {p}")
            guns[n,view]=(base,meta)
        eroot=b.HERE/"effects"/f"motif_{n:02d}"
        em=manifest["effects"][f"motif_{n:02d}"]
        projectile=png(eroot/"projectile.png");counts["effect_png"]+=1
        check(projectile.size==tuple(em["projectile"]["frame_px"]),f"{eroot}: projectile size")
        for file,key in (("muzzle_flash_sheet.png","muzzle"),("impact_sheet.png","impact")):
            sheet=png(eroot/file);counts["effect_png"]+=1
            m=em[key]
            frames=grid(sheet,m["frame_px"],m["columns"],m["rows"],m["frames"],str(eroot/file))
            counts["effect_frames"]+=len(frames)
            check(len({sha(f) for f in frames})==len(frames),f"{eroot/file}: duplicate frames")
    for h in range(1,13):
        meta,layers=b.hull_data(h)
        counts["mount_overlays"]+=1
        lipmeta=json.loads((b.HERE/"mounts"/f"hull_{h:02d}"/"metadata.json").read_text(encoding="utf-8"))
        lip=png(b.HERE/"mounts"/f"hull_{h:02d}"/"weapon_front_lip.png")
        ox,oy=lipmeta["origin_px"]; cw,ch=lipmeta["canvas_px"]
        check(ox>=0 and oy>=0 and ox+lip.width<=cw and oy+lip.height<=ch,f"H{h}: lip bounds")
        view="standard" if h<=10 else "late"; maxk=meta["limits"]["cannon"]
        foreground=layers[2].copy()
        l,origin=meta["_lip"];foreground.alpha_composite(l,origin)
        for k in range(1,16):
            n=(k-1)//3+1
            base,gm=guns[n,view]
            image,transform=b.compose(meta,layers,n,base,gm,numeric_level=k)
            counts["placements_rendered"]+=1
            counts["compatible_pairs" if k<=maxk else "legacy_pairs"]+=1
            bb=b.bbox(image)
            check(bb is not None,f"H{h}/K{k}: empty composition")
            gb=b.bbox(base)
            if gb:
                x0,y0=transform(gb[:2]); x1,y1=transform(gb[2:])
                check(0<=x0<x1<=b.SIZE[0] and 0<=y0<y1<=b.SIZE[1],
                      f"H{h}/K{k}: cannon cropped by canvas")
            for points in gm["muzzles_by_frame"]:
                for p in points:
                    x,y=transform(p)
                    if 0<=x<b.SIZE[0] and 0<=y<b.SIZE[1]:
                        check(foreground.getpixel((x,y))[3]<100,
                              f"H{h}/K{k}: moving muzzle occluded at {(x,y)}")
            for p in gm["muzzles_idle_px"]:
                x,y=transform(p)
                check(0<=x<b.SIZE[0] and 0<=y<b.SIZE[1],f"H{h}/K{k}: outside canvas")
                if 0<=x<b.SIZE[0] and 0<=y<b.SIZE[1]:
                    check(foreground.getpixel((x,y))[3]<100,
                          f"H{h}/K{k}: muzzle occluded by armor at {(x,y)}")
            check((b.HERE/"previews"/f"hull_{h:02d}"/"max.png").exists(),f"H{h}: max preview missing")
    check(counts["weapon_png"]==20 and counts["effect_png"]==15,"production file count")
    return {"passed":not errors,"counts":counts,"errors":errors}

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--report",action="store_true")
    args=parser.parse_args()
    result=verify()
    print(json.dumps(result,indent=2))
    if args.report:
        (b.HERE/"validation_report.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    raise SystemExit(0 if result["passed"] else 1)

