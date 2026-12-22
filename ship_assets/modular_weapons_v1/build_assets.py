"""Build isolated SHP-03 production assets and previews. No runtime imports.

The artwork in sources/ is generated raster art. This tool only crops, masks,
translates mechanical layers, composites and resamples it.
"""
import json
import math
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageEnhance

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HULLS = HERE.parent / "modular_v1"
SIZE = (1024, 768)
RESAMPLE = Image.Resampling.LANCZOS
# Coordinates refer to the unmodified generated source PNGs.
# Pivot is the lower mounting flange; muzzles mark the visible barrel apertures.
CONFIG = {
 (1,"standard"): ((650,750), [(1220,635)], 775),
 (1,"late"): ((660,680), [(1210,660)], 775),
 (2,"standard"): ((630,700), [(1155,620)], 720),
 (2,"late"): ((625,675), [(1280,655)], 840),
 (3,"standard"): ((610,750), [(1230,600),(1105,675)], 690),
 (3,"late"): ((610,685), [(1340,580),(1260,715)], 815),
 (4,"standard"): ((625,750), [(1240,615),(1130,690),(1050,760)], 695),
 (4,"late"): ((620,660), [(1325,565),(1300,660),(1260,770)], 810),
 (5,"standard"): ((625,730), [(1220,620),(1080,745)], 680),
 (5,"late"): ((620,665), [(1300,595),(1217,735)], 800),
}
# Hand-traced barrel regions in source coordinates. Each barrel remains
# independent so the stationary mounting flange and housing are preserved.
BARREL_POLYGONS = {
 (1,"standard"):[[(805,365),(900,390),(1290,575),(1300,700),(1190,735),(805,550)]],
 (1,"late"):[[(920,420),(1000,435),(1265,605),(1270,715),(1190,735),(910,560)]],
 (2,"standard"):[[(790,375),(890,400),(1200,560),(1200,680),(1120,700),(770,520)]],
 (2,"late"):[[(970,420),(1040,440),(1320,590),(1320,720),(1250,745),(950,565)]],
 (3,"standard"):[
   [(825,345),(925,370),(1290,555),(1290,645),(1210,655),(815,445)],
   [(745,425),(850,450),(1160,630),(1160,730),(1080,745),(740,535)]],
 (3,"late"):[
   [(925,345),(1010,360),(1390,535),(1390,630),(1310,645),(900,450)],
   [(900,465),(990,485),(1310,670),(1310,770),(1230,780),(875,580)]],
 (4,"standard"):[
   [(820,320),(925,355),(1290,560),(1290,660),(1210,670),(805,425)],
   [(755,405),(850,435),(1180,630),(1180,735),(1100,750),(735,515)],
   [(710,490),(815,515),(1100,710),(1100,815),(1025,825),(690,585)]],
 (4,"late"):[
   [(935,325),(1020,345),(1380,520),(1380,615),(1300,635),(915,430)],
   [(905,435),(1000,455),(1360,615),(1360,710),(1280,730),(880,540)],
   [(880,540),(980,555),(1320,720),(1320,825),(1240,840),(855,645)]],
 (5,"standard"):[
   [(810,325),(920,355),(1280,550),(1280,665),(1200,685),(785,445)],
   [(740,435),(845,460),(1150,690),(1150,800),(1070,815),(715,555)]],
 (5,"late"):[
   [(920,335),(1015,355),(1350,550),(1350,650),(1270,670),(900,445)],
   [(875,460),(975,485),(1300,680),(1300,790),(1210,800),(850,580)]],
}
FX_BREAKS = {1:(350,850), 2:(375,890), 3:(385,890), 4:(310,850), 5:(310,825)}
RECOIL = (0, .025, .060, .040, .015, 0)
DIRECTION = {"standard":(.898,.440), "late":(.951,.309)}
# Visual only. Reusable intensity for the illuminated areas within each motif.
LEVEL_ACCENTS = {level: (0.0,0.05,0.10)[(level-1)%3] for level in range(1,16)}

def read(path):
    with Image.open(path) as im:
        return im.convert("RGBA")

def save(im, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)

def clean(im):
    a=im.getchannel("A")
    im.putalpha(a.point(lambda v: 0 if v<8 else v))
    return im

def bbox(im):
    return im.getchannel("A").point(lambda v: 255 if v>=32 else 0).getbbox()

def fit_source(im, size=SIZE, margin=(24,24)):
    b=bbox(im)
    if not b:
        raise ValueError("Empty artwork")
    b=(max(0,b[0]-8),max(0,b[1]-8),min(im.width,b[2]+8),min(im.height,b[3]+8))
    crop=im.crop(b)
    factor=min((size[0]-2*margin[0])/crop.width,(size[1]-2*margin[1])/crop.height)
    w,h=round(crop.width*factor),round(crop.height*factor)
    x,y=(size[0]-w)//2,(size[1]-h)//2
    canvas=Image.new("RGBA",size)
    canvas.alpha_composite(crop.resize((w,h),RESAMPLE),(x,y))
    def point(p):
        return (round(x+(p[0]-b[0])*w/crop.width), round(y+(p[1]-b[1])*h/crop.height))
    return canvas,point

def shifted(im, dx, dy):
    out=Image.new("RGBA", im.size)
    out.alpha_composite(im,(round(dx),round(dy)))
    return out

def pack(frames, cols):
    w,h=frames[0].size
    out=Image.new("RGBA",(w*cols,h*math.ceil(len(frames)/cols)))
    for i,fr in enumerate(frames):
        out.alpha_composite(fr,((i%cols)*w,(i//cols)*h))
    return out

def gun(n,view):
    raw=clean(read(HERE/"sources"/f"gun{n}_{view}.png"))
    pivot,mu,cut=CONFIG[n,view]
    base,point=fit_source(raw)
    p=point(pivot); mu=[point(m) for m in mu]
    # The moving barrel layer overlaps the fixed breech at its root.
    moving_mask=Image.new("L",SIZE)
    overlap=Image.new("L",SIZE)
    dm=ImageDraw.Draw(moving_mask)
    do=ImageDraw.Draw(overlap)
    for polygon in BARREL_POLYGONS[n,view]:
        dm.polygon([point(v) for v in polygon],fill=255)
        do.polygon([point(v) for v in polygon],fill=255)
        do.polygon([point((x-55,y-24)) for x,y in polygon],fill=255)
    # Beyond the housing, all remaining pixels belong to the barrels.
    distal=[point((1020,0)),point((raw.width,raw.height))]
    dm.rectangle(distal,fill=255)
    do.rectangle(distal,fill=255)
    moving=Image.composite(base,Image.new("RGBA",SIZE),overlap)
    fixed=Image.composite(Image.new("RGBA",SIZE),base,moving_mask)
    dx,dy=DIRECTION[view]
    frames=[]; muzzle_frames=[]
    # Distances in normalized frame pixels, independent of display scale.
    for r in RECOIL:
        dist=r*960
        frame=shifted(moving,-dx*dist,-dy*dist)
        frame.alpha_composite(fixed)
        frames.append(frame)
        muzzle_frames.append([[round(x-dx*dist),round(y-dy*dist)] for x,y in mu])
    folder=HERE/"weapons"/f"motif_{n:02d}"/view
    save(base,folder/"cannon_idle.png")
    save(pack(frames,3),folder/"cannon_fire_sheet.png")
    meta={
      "frame_px":list(SIZE),"mount_anchor_px":list(p),"muzzles_idle_px":mu,
      "direction_unit":list(DIRECTION[view]),"fire_frame_count":6,"columns":3,"rows":2,
      "fps":26,"loop":False,"emit_frame":1,"muzzles_by_frame":muzzle_frames,
      "recoil_fraction":list(RECOIL),"source":f"sources/gun{n}_{view}.png",
      "note":"Mechanical recoil is a translated cut-out barrel layer beneath the fixed housing."
    }
    return base,meta

def alpha_fade(im, amount):
    im=im.copy()
    im.putalpha(im.getchannel("A").point(lambda v: round(v*max(0,min(1,amount)))))
    return im

def effect_piece(raw, box):
    return clean(raw.crop(box))

def effect(n):
    raw=clean(read(HERE/"sources"/f"fx{n}.png"))
    a,b=FX_BREAKS[n]
    projectile=effect_piece(raw,(0,0,raw.width,a))
    muzzle=effect_piece(raw,(0,a,raw.width,b))
    impact=effect_piece(raw,(0,b,raw.width,raw.height))
    proj,_=fit_source(projectile,(256,128),(12,12))
    out=HERE/"effects"/f"motif_{n:02d}"
    save(proj,out/"projectile.png")
    # Normalize each independently. The muzzle starts at the left edge.
    mb=bbox(muzzle); muzzle=muzzle.crop(mb)
    ib=bbox(impact); impact=impact.crop(ib)
    mframes=[]
    for scale,opacity in zip((.43,.78,1,.92,.72,.42),(.76,1,1,.88,.62,.22)):
        canvas=Image.new("RGBA",(320,192))
        f=min(270/muzzle.width,160/muzzle.height)*scale
        part=alpha_fade(muzzle.resize((max(1,round(muzzle.width*f)),max(1,round(muzzle.height*f))),RESAMPLE),opacity)
        canvas.alpha_composite(part,(20,(192-part.height)//2))
        mframes.append(canvas)
    iframes=[]
    for i,(scale,opacity) in enumerate(zip((.23,.46,.70,.90,1,.95,.79,.55),(.78,1,1,1,.92,.72,.43,.22))):
        canvas=Image.new("RGBA",(256,256))
        f=min(232/impact.width,232/impact.height)*scale
        part=impact.resize((max(1,round(impact.width*f)),max(1,round(impact.height*f))),RESAMPLE)
        part=part.rotate((i-3)*2,Image.Resampling.BICUBIC,expand=True)
        part=alpha_fade(part,opacity)
        canvas.alpha_composite(part,((256-part.width)//2,(256-part.height)//2))
        iframes.append(canvas)
    save(pack(mframes,3),out/"muzzle_flash_sheet.png")
    save(pack(iframes,4),out/"impact_sheet.png")
    return {
     "source":f"sources/fx{n}.png","projectile":{"frame_px":[256,128],"anchor_px":[128,64]},
     "muzzle":{"frame_px":[320,192],"anchor_px":[20,96],"frames":6,"columns":3,"rows":2,"fps":32},
     "impact":{"frame_px":[256,256],"anchor_px":[128,128],"frames":8,"columns":4,"rows":2,"fps":28},
     "animation_method":"Resampled generated effect artwork with expansion and fade."
    },proj,mframes

def scale_place(canvas, sprite, pivot, at, scale):
    wh=(max(1,round(sprite.width*scale)),max(1,round(sprite.height*scale)))
    resized=sprite.resize(wh,RESAMPLE)
    xy=(round(at[0]-pivot[0]*scale),round(at[1]-pivot[1]*scale))
    canvas.alpha_composite(resized,xy)
    return lambda p:(round(xy[0]+p[0]*scale),round(xy[1]+p[1]*scale))

def build_lip(level):
    folder=HULLS/f"hull_{level:02d}"
    meta=json.loads((folder/"metadata.json").read_text(encoding="utf-8-sig"))
    original=read(folder/"layers"/"hull.png")
    original.alpha_composite(read(folder/"layers"/"sockets.png"))
    original.alpha_composite(read(folder/"layers"/"foreground_armor.png"))
    x,y=meta["anchors_px"]["main_cannon"]
    width=meta["hull_bounds_px"][2]*.155
    poly=[(x-.39*width,y+.06*width),(x-.12*width,y+.15*width),
          (x+.30*width,y+.27*width),(x+.44*width,y+.47*width),
          (x-.43*width,y+.48*width)]
    mask=Image.new("L",original.size)
    ImageDraw.Draw(mask).polygon([(round(a),round(b)) for a,b in poly],fill=255)
    overlay=Image.composite(original,Image.new("RGBA",original.size),mask)
    box=overlay.getbbox()
    if not box:
        raise ValueError(f"No mount lip pixels for hull {level}")
    dest=HERE/"mounts"/f"hull_{level:02d}"
    save(overlay.crop(box),dest/"weapon_front_lip.png")
    (dest/"metadata.json").write_text(json.dumps({
      "origin_px":list(box[:2]),"canvas_px":list(original.size),
      "anchor_px":[x,y],"polygon_px":[[round(a),round(b)] for a,b in poly],
      "source":f"ship_assets/modular_v1/hull_{level:02d}/layers",
      "layer":"after foreground_armor; before muzzle effects"
    },indent=2),encoding="utf-8")

def hull_data(level):
    folder=HULLS/f"hull_{level:02d}"
    meta=json.loads((folder/"metadata.json").read_text(encoding="utf-8-sig"))
    layers=[read(folder/"layers"/(n+".png")).resize(SIZE,RESAMPLE) for n in ("hull","sockets","foreground_armor")]
    mount=HERE/"mounts"/f"hull_{level:02d}"
    mm=json.loads((mount/"metadata.json").read_text(encoding="utf-8"))
    lip=read(mount/"weapon_front_lip.png")
    lip=lip.resize((max(1,round(lip.width/2)),max(1,round(lip.height/2))),RESAMPLE)
    meta["_lip"]=(lip,tuple(round(v/2) for v in mm["origin_px"]))
    return meta,layers

def accent_art(im,level):
    strength=LEVEL_ACCENTS.get(level,0.0)
    if not strength:
        return im
    r,g,b,a=im.split()
    cyan=ImageChops.subtract(ImageChops.lighter(g,b),r)
    magenta=ImageChops.subtract(ImageChops.lighter(r,b),g)
    saturation=ImageChops.lighter(cyan,magenta).point(lambda v:max(0,min(255,(v-45)*3)))
    brighter=ImageEnhance.Brightness(im).enhance(1+strength)
    result=Image.composite(brighter,im,saturation)
    result.putalpha(a)
    return result

def compose(meta,layers,n,gun_art,gun_meta,frame=None,numeric_level=None):
    out=layers[0].copy()
    out.alpha_composite(layers[1])
    at=tuple(v/2 for v in meta["anchors_px"]["main_cannon"])
    # The full artwork stays intact. A front lip made of existing hull pixels
    # covers the bottom of the mount in the preview, as a renderer would do.
    width=meta["hull_bounds_px"][2]/2*(.115+.010*(n-1))
    b=bbox(gun_art); scale=width/(b[2]-b[0])
    sprite=gun_art
    if frame is not None:
        sheet=read(HERE/"weapons"/f"motif_{n:02d}"/meta["view"]/"cannon_fire_sheet.png")
        fx,fy=(frame%3)*SIZE[0],(frame//3)*SIZE[1]
        sprite=sheet.crop((fx,fy,fx+SIZE[0],fy+SIZE[1]))
    sprite=accent_art(sprite,numeric_level)
    transform=scale_place(out,sprite,gun_meta["mount_anchor_px"],at,scale)
    out.alpha_composite(layers[2])
    lip,origin=meta["_lip"]
    out.alpha_composite(lip,origin)
    return out,transform

def font(size):
    try:
        return ImageFont.truetype("arial.ttf",size)
    except OSError:
        return ImageFont.load_default()

def run():
    guns={}; effects={}; mfx={}
    for n in range(1,6):
        for view in ("standard","late"):
            guns[n,view]=gun(n,view)
        effects[n],_,mfx[n]=effect(n)
    manifest={"schema_version":1,"status":"production_preview_only",
      "level_groups":{str(n):[3*n-2,3*n] for n in range(1,6)},
      "visual_accents":{"brightness_increase_by_level":LEVEL_ACCENTS,
        "method":"Brightness on saturated cyan/magenta pixels only; alpha and anchors unchanged."},
      "views":{"standard":"hulls 1-10","late":"hulls 11-12"},
      "weapons":{f"motif_{n:02d}":{v:guns[n,v][1] for v in ("standard","late")} for n in range(1,6)},
      "effects":{f"motif_{n:02d}":effects[n] for n in range(1,6)},
      "placement":"Use each hull's main_cannon anchor, matching view, and preview width rule.",
      "preview_width_rule":"hull_bounds_width * (0.115 + 0.010 * zero_based_motif)",
      "legacy":"Show actual K level by visual group even above hull limit; no profile changes.",
      "mount_overlays":"mounts/hull_XX/weapon_front_lip.png with origin in adjacent metadata.json",
      "layer_order":["hull","sockets","cannon","foreground_armor","weapon_front_lip","muzzle_fx"],
      "runtime":"Not loaded by the current game."}
    (HERE/"metadata.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    overview=Image.new("RGB",(1500,4*315),(22,28,40)); draw=ImageDraw.Draw(overview)
    allpairs=[]; legacy=[]; placement={}
    for h in range(1,13):
        build_lip(h)
        meta,layers=hull_data(h)
        view="standard" if h<=10 else "late"; meta["view"]=view
        maxk=meta["limits"]["cannon"]
        placement[str(h)]={}
        for k in range(1,16):
            n=(k-1)//3+1
            base,gm=guns[n,view]
            im,tf=compose(meta,layers,n,base,gm,numeric_level=k)
            muzzle=[tf(p) for p in gm["muzzles_idle_px"]]
            mb=bbox(im)
            if not mb or not all(0<=x<SIZE[0] and 0<=y<SIZE[1] for x,y in muzzle):
                raise ValueError(f"Bad placement {h}/{k}: {muzzle}")
            dest=HERE/"previews"/f"hull_{h:02d}"
            placement[str(h)][str(k)]={"muzzles_preview_px":muzzle,"legal":k<=maxk}
            if k<=maxk:
                allpairs.append((h,k))
            else:
                legacy.append((h,k))
            if k in {1,maxk,15}:
                tag="min" if k==1 else ("max" if k==maxk else "legacy_K15")
                thumb=im.copy(); thumb.thumbnail((1000,750),RESAMPLE)
                save(thumb,dest/(tag+".png"))
                if k==1 and k==maxk:
                    save(thumb,dest/"max.png")
                if k==maxk:
                    for name,sz in (("shipyard",(480,360)),("combat",(160,120))):
                        t=im.resize(sz,RESAMPLE);save(t,dest/(name+".png"))
                    t=im.copy();t.thumbnail((485,280),RESAMPLE)
                    x=(h-1)%3*500;y=(h-1)//3*315
                    overview.paste(t,(x+(500-t.width)//2,y+24),t)
                    draw.text((x+12,y+4),f"R{h:02d} / K{maxk:02d}",font=font(18),fill=(160,232,245))
        print(f"R{h:02d}: {maxk} compatible cannon levels")
    save(overview,HERE/"previews"/"overview.png")
    (HERE/"placements.json").write_text(json.dumps(placement,indent=2),encoding="utf-8")
    # Short animated combat-size previews, one representative legal hull per motif.
    for n,h in enumerate((1,3,6,9,11),1):
        meta,layers=hull_data(h); view="standard" if h<=10 else "late";meta["view"]=view
        base,gm=guns[n,view]; frames=[]
        for i in range(12):
            fi=min(i,5)
            im,tf=compose(meta,layers,n,base,gm,fi,numeric_level=3*n-2)
            if i<6:
                fx=mfx[n][min(i,5)].rotate(-math.degrees(math.atan2(gm["direction_unit"][1],gm["direction_unit"][0])),Image.Resampling.BICUBIC,expand=True)
                w=meta["hull_bounds_px"][2]/2*.048
                for m in gm["muzzles_by_frame"][i]:
                    scale_place(im,fx,(fx.width*.08,fx.height*.50),tf(m),w/fx.width)
            bg=Image.new("RGB",SIZE,(22,28,40));bg.paste(im,(0,0),im)
            frames.append(bg.resize((640,480),RESAMPLE))
        path=HERE/"previews"/f"motif_{n:02d}_fire.gif"
        frames[0].save(path,save_all=True,append_images=frames[1:],duration=55,loop=0,disposal=2)
    result={"compatible_pairs":len(allpairs),"legacy_pairs":len(legacy),"hulls":12,
       "generated_production_pngs":35,"additional_mount_overlays":12,"animated_previews":5,
       "checks":"All 180 hull/level placements rendered and muzzle positions inside canvas."}
    (HERE/"validation.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    run()

