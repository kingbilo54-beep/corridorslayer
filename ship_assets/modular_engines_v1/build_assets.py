"""Build isolated SHP-04 engine assets and SHP-05 placement previews."""
import argparse
import importlib.util
import json
import math
from pathlib import Path
from functools import lru_cache
from statistics import median
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
HULLS=HERE.parent/"modular_v1"
WEAPONS=HERE.parent/"modular_weapons_v1"
spec=importlib.util.spec_from_file_location("ship_weapon_production",WEAPONS/"build_assets.py")
W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W)
RESAMPLE=Image.Resampling.LANCZOS
BODY_SIZE=(1536,1152)
FX_SIZE=(512,384)
ANCHOR=(464,230)
# Mount and nozzle centers on the untouched generated housing masters.
POINTS={
 1:((1195,730),(340,380)),2:((1250,735),(305,365)),
 3:((1300,735),(320,380)),4:((1280,745),(315,360)),
 5:((1320,735),(350,380))
}
LEVEL_ACCENTS={n:(0.0,0.05,0.10)[(n-1)%3] for n in range(1,16)}
PROFILES={
 "normal":{"flame_scale":0.86,"glow_opacity":0.70},
 "movement":{"flame_scale":1.0,"glow_opacity":1.0},
 "dodge":{"flame_scale":1.16,"glow_opacity":1.15}
}

def read(path):
 with Image.open(path) as im:return im.convert("RGBA")
def save(im,path):
 path.parent.mkdir(parents=True,exist_ok=True);im.save(path)
def dump(data,path):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(data,indent=2),encoding="utf-8")
def bbox(im,threshold=32):
 return im.getchannel("A").point(lambda x:255 if x>=threshold else 0).getbbox()
def clean(im,soft=False):
 a=im.getchannel("A")
 if soft:
  a=a.point(lambda x:0 if x<8 else x)
 else:
  a=ImageChops.darker(a,a.filter(ImageFilter.MedianFilter(3)))
  a=a.point(lambda x:0 if x<20 else x)
 im.putalpha(a)
 return im
def fit_body(n):
 raw=clean(read(HERE/"sources"/f"housing{n}.png"))
 box=bbox(raw)
 if not box: raise ValueError(f"Empty housing {n}")
 box=(max(0,box[0]-8),max(0,box[1]-8),min(raw.width,box[2]+8),min(raw.height,box[3]+8))
 crop=raw.crop(box)
 scale=min((BODY_SIZE[0]-48)/crop.width,(BODY_SIZE[1]-48)/crop.height)
 size=(round(crop.width*scale),round(crop.height*scale))
 at=((BODY_SIZE[0]-size[0])//2,(BODY_SIZE[1]-size[1])//2)
 canvas=Image.new("RGBA",BODY_SIZE)
 canvas.alpha_composite(crop.resize(size,RESAMPLE),at)
 def point(p):
  return (round(at[0]+(p[0]-box[0])*size[0]/crop.width),
          round(at[1]+(p[1]-box[1])*size[1]/crop.height))
 mount,nozzle=POINTS[n]
 mp,np=point(mount),point(nozzle)
 dx,dy=np[0]-mp[0],np[1]-mp[1];length=math.hypot(dx,dy)
 direction=[round(dx/length,6),round(dy/length,6)]
 meta={"frame_px":list(BODY_SIZE),"mount_anchor_px":list(mp),
       "nozzle_anchor_px":list(np),"exhaust_direction_unit":direction,
       "source":f"sources/housing{n}.png","visible_bbox_px":list(bbox(canvas))}
 return canvas,meta

def core_point(cell):
 # The brightest cyan-white core sits at the right-hand end of every jet.
 px=cell.load();a=cell.getchannel("A");b=bbox(cell,90)
 if not b: raise ValueError("Empty effect frame")
 candidates=[]
 for y in range(b[1],b[3]):
  for x in range(max(b[0],b[2]-55),b[2]):
   r,g,bl,al=px[x,y]
   if al>=100 and r>=125 and g>=155 and bl>=155:
    candidates.append((x,y,al*max(1,r+g+bl-300)))
 if not candidates:
  return b[2]-12,(b[1]+b[3])/2
 w=sum(p[2] for p in candidates)
 return sum(x*z for x,y,z in candidates)/w,sum(y*z for x,y,z in candidates)/w

def split_effect(kind,n):
 raw=read(HERE/"sources"/f"{kind}{n}.png")
 cells=[];cores=[];bounds=[]
 for i in range(8):
  x0=round((i%4)*raw.width/4);x1=round((i%4+1)*raw.width/4)
  y0=round((i//4)*raw.height/2);y1=round((i//4+1)*raw.height/2)
  cell=clean(raw.crop((x0,y0,x1,y1)),soft=(kind=="glow"))
  core=core_point(cell)
  cells.append(cell);cores.append(core);bounds.append(bbox(cell,32))
 # A single scale per sheet preserves natural changes between frames.
 nominal=443.5/(raw.width/4)
 ax,ay=ANCHOR;maxscale=nominal
 for (cx,cy),b in zip(cores,bounds):
  for room,extent in ((ax-8,cx-b[0]),(FX_SIZE[0]-8-ax,b[2]-cx),
                      (ay-8,cy-b[1]),(FX_SIZE[1]-8-ay,b[3]-cy)):
   if extent>0:maxscale=min(maxscale,room/extent)
 frames=[]
 for cell,(cx,cy) in zip(cells,cores):
  inv=1/maxscale
  frame=cell.transform(FX_SIZE,Image.Transform.AFFINE,
      (inv,0,cx-ax*inv,0,inv,cy-ay*inv),Image.Resampling.BICUBIC)
  frames.append(frame)
 return frames

def pack(frames,cols=4):
 w,h=frames[0].size
 out=Image.new("RGBA",(w*cols,h*math.ceil(len(frames)/cols)))
 for i,fr in enumerate(frames):out.alpha_composite(fr,((i%cols)*w,(i//cols)*h))
 return out

def mobile_sheet(frames):
 return pack([f.resize((256,192),RESAMPLE) for f in frames])

def build_motif(n):
 body,bm=fit_body(n)
 flames=split_effect("flame",n);glows=split_effect("glow",n)
 folder=HERE/"engines"/f"motif_{n:02d}"
 for name,im in (("body",body),("flame_sheet",pack(flames)),("glow_sheet",pack(glows))):
  save(im,folder/(name+".png"))
 save(body.resize((512,384),RESAMPLE),folder/"mobile"/"body.png")
 save(mobile_sheet(flames),folder/"mobile"/"flame_sheet.png")
 save(mobile_sheet(glows),folder/"mobile"/"glow_sheet.png")
 bm.update({"effect_frame_px":list(FX_SIZE),"effect_anchor_px":list(ANCHOR),
  "frames":8,"columns":4,"rows":2,"fps":12,"loop":True,
  "mobile":{"body_px":[512,384],"effect_frame_px":[256,192],"effect_anchor_px":[232,115]},
  "effect_sources":[f"sources/flame{n}.png",f"sources/glow{n}.png"]})
 dump(bm,folder/"metadata.json")
 return body,bm,flames,glows

@lru_cache(maxsize=12)
def hull_data(h):
 return W.hull_data(h)

def build_lip(h):
 folder=HULLS/f"hull_{h:02d}"
 m=json.loads((folder/"metadata.json").read_text(encoding="utf-8-sig"))
 full=read(folder/"layers"/"hull.png")
 full.alpha_composite(read(folder/"layers"/"sockets.png"))
 full.alpha_composite(read(folder/"layers"/"foreground_armor.png"))
 x,y=m["anchors_px"]["engine_body"];w=m["hull_bounds_px"][2]*0.133
 poly=[(x-.10*w,y-.14*w),(x+.07*w,y-.05*w),(x+.16*w,y+.09*w),
       (x+.14*w,y+.22*w),(x-.04*w,y+.13*w)]
 mask=Image.new("L",full.size)
 ImageDraw.Draw(mask).polygon([(round(a),round(b)) for a,b in poly],fill=255)
 lip=Image.composite(full,Image.new("RGBA",full.size),mask)
 box=lip.getbbox()
 if not box:raise ValueError(f"Empty lip {h}")
 dest=HERE/"mounts"/f"hull_{h:02d}"
 save(lip.crop(box),dest/"engine_front_lip.png")
 dump({"origin_px":list(box[:2]),"canvas_px":list(full.size),
  "anchor_px":[x,y],"polygon_px":[[round(a),round(b)] for a,b in poly],
  "source":f"ship_assets/modular_v1/hull_{h:02d}/layers",
  "layer":"after foreground_armor"},dest/"metadata.json")
 build_mobile_lip(h)

def build_mobile_lip(h):
 src=HERE/"mounts"/f"hull_{h:02d}"
 m=json.loads((src/"metadata.json").read_text(encoding="utf-8"))
 im=read(src/"engine_front_lip.png")
 small=im.resize((max(1,round(im.width/2)),max(1,round(im.height/2))),RESAMPLE)
 dst=src/"mobile"
 save(small,dst/"engine_front_lip.png")
 dump({"origin_px":[round(v/2) for v in m["origin_px"]],"canvas_px":[1024,768],
       "layer":"after foreground_armor","source":"../engine_front_lip.png"},dst/"metadata.json")

@lru_cache(maxsize=12)
def get_lip(h):
 p=HERE/"mounts"/f"hull_{h:02d}"
 m=json.loads((p/"mobile"/"metadata.json").read_text(encoding="utf-8"))
 im=read(p/"mobile"/"engine_front_lip.png")
 return im,tuple(m["origin_px"])

def alpha_factor(im,f):
 im=im.copy()
 im.putalpha(im.getchannel("A").point(lambda x:round(min(255,x*f))))
 return im

def place(out,im,anchor,target,scale):
 return W.scale_place(out,im,anchor,target,scale)

@lru_cache(maxsize=30)
def gun_data(level,view):
 gn=(level-1)//3+1
 gp=WEAPONS/"weapons"/f"motif_{gn:02d}"/view/"cannon_idle.png"
 gm=json.loads((WEAPONS/"metadata.json").read_text(encoding="utf-8"))["weapons"][f"motif_{gn:02d}"][view]
 gun=W.accent_art(read(gp),level)
 return gun,gm

def with_mobile_transform(p):
 p["mobile"]={"hull_canvas_px":[1024,768],
  "mount_px":[v/2 for v in p["mount_hull_px"]],
  "nozzle_px":[v/2 for v in p["nozzle_hull_px"]],
  "body_origin_px":[round(v/2,3) for v in p["body_origin_hull_px"]],
  "body_scale":round(p["body_scale_to_hull"]*1.5,8),
  "effect_scale":p["effect_scale_to_hull"]}
 return p

def compose(h,level,engines,gun_level=None,frame=0,profile="movement"):
 meta,layers=hull_data(h)
 view="standard" if h<=10 else "late";meta["view"]=view
 n=(level-1)//3+1
 body,bm,flames,glows=engines[n]
 at=tuple(x/2 for x in meta["anchors_px"]["engine_body"])
 b=bbox(body);width=meta["hull_bounds_px"][2]/2*(.105+.007*(n-1))
 s=width/(b[2]-b[0])
 pivot=bm["mount_anchor_px"];noz=bm["nozzle_anchor_px"]
 nozzle=(round(at[0]+(noz[0]-pivot[0])*s),round(at[1]+(noz[1]-pivot[1])*s))
 # Composite on the padded canvas from the start, preserving exhaust beyond the hull canvas.
 pad=(192,80)
 offset=lambda xy:(xy[0]+pad[0],xy[1]+pad[1])
 out=Image.new("RGBA",(1280,928));out.alpha_composite(layers[0],pad);out.alpha_composite(layers[1],pad)
 prof=PROFILES[profile];fscale=width*.95/FX_SIZE[0]
 f=frame%8;accent=1+LEVEL_ACCENTS[level]
 place(out,alpha_factor(glows[f],prof["glow_opacity"]*accent),ANCHOR,offset(nozzle),fscale)
 place(out,alpha_factor(flames[f],accent),ANCHOR,offset(nozzle),fscale*prof["flame_scale"])
 body=W.accent_art(body,level)
 place(out,body,pivot,offset(at),s)
 k=gun_level or meta["limits"]["cannon"]
 gn=(k-1)//3+1
 gun,gm=gun_data(k,view)
 gb=bbox(gun);gw=meta["hull_bounds_px"][2]/2*(.115+.010*(gn-1))
 place(out,gun,gm["mount_anchor_px"],offset(tuple(x/2 for x in meta["anchors_px"]["main_cannon"])),gw/(gb[2]-gb[0]))
 out.alpha_composite(layers[2],pad)
 lip,origin=get_lip(h);out.alpha_composite(lip,offset(origin))
 lip,origin=meta["_lip"];out.alpha_composite(lip,offset(origin))
 return out,with_mobile_transform({"engine_level":level,"motif":n,"mount_preview_px":list(at),
  "nozzle_preview_px":list(nozzle),"visible_body_width_preview_px":round(width,2),
  "nozzle_canvas_px":[nozzle[0]+192,nozzle[1]+80],
  "hull_canvas_px":[2048,1536],"mount_hull_px":[round(at[0]*2),round(at[1]*2)],
  "nozzle_hull_px":[round(nozzle[0]*2),round(nozzle[1]*2)],
  "body_scale_to_hull":round(s*2,8),
  "body_origin_hull_px":[round((at[0]-pivot[0]*s)*2,3),round((at[1]-pivot[1]*s)*2,3)],
  "effect_scale_to_hull":round(fscale*2,8),
  "legal":level<=meta["limits"]["engine"]})

def font(size):
 try:return ImageFont.truetype("arial.ttf",size)
 except OSError:return ImageFont.load_default()

def load_existing_motif(n):
 folder=HERE/"engines"/f"motif_{n:02d}"
 m=json.loads((folder/"metadata.json").read_text(encoding="utf-8"))
 def unpack(name):
  sheet=read(folder/(name+"_sheet.png"));w,h=FX_SIZE
  return [sheet.crop(((i%4)*w,(i//4)*h,(i%4+1)*w,(i//4+1)*h)) for i in range(8)]
 return read(folder/"body.png"),m,unpack("flame"),unpack("glow")

def render_animation_previews(engines):
 # One real eight-frame loop per motif, shown with an integrated ship.
 for n,h in enumerate((1,2,5,8,11),1):
  level=3*n-2
  # The first hull for a motif must permit the chosen numerical level.
  hm=json.loads((HULLS/f"hull_{h:02d}"/"metadata.json").read_text(encoding="utf-8-sig"))
  if hm["limits"]["engine"]<level:raise ValueError(f"Illegal preview R{h}/A{level}")
  frames=[]
  for f in range(8):
   im,_=compose(h,level,engines,frame=f)
   bg=Image.new("RGB",im.size,(22,28,40));bg.paste(im,(0,0),im)
   frames.append(bg.resize((640,464),RESAMPLE))
  dest=HERE/"previews"/f"motif_{n:02d}_engine.gif"
  frames[0].save(dest,save_all=True,append_images=frames[1:],duration=[round((i+1)*1000/12/10)*10-round(i*1000/12/10)*10 for i in range(8)],loop=0,disposal=2)

def run():
 engines={n:build_motif(n) for n in range(1,6)}
 manifest={"schema_version":1,"status":"production_preview_only",
 "level_groups":{str(n):[3*n-2,3*n] for n in range(1,6)},
 "visual_accents":{"brightness_increase_by_level":LEVEL_ACCENTS,"method":"SHP-03 cyan/magenta body accents; flame and glow opacity multiplied by 1 + level accent."},
 "effect_profiles":PROFILES,"profile_scope":"Visual presets for future rendering only. No gameplay triggers.",
 "views":"One shared oblique housing view. R11–12 use the same local axis with their own anchors.",
 "motifs":{f"motif_{n:02d}":engines[n][1] for n in range(1,6)},
 "layer_order":["hull","sockets","engine_glow","engine_flame","engine_body","cannon","foreground_armor","engine_front_lip","weapon_front_lip"],
 "placement":"Use each SHP-02 engine_body anchor, width rule and local nozzle transform.",
 "width_rule":"hull_bounds_width * (0.105 + 0.007 * zero_based_motif)",
 "mount_overlays":"mounts/hull_XX/engine_front_lip.png; mobile/ variant and origin in adjacent metadata.json",
 "mobile_transform":"The mobile hull canvas is 1024x768. Body uses the 512x384 variant at 1.5 times the production body scale. Effect cells and hull coordinates are halved.",
 "runtime":"Not loaded by the current game."}
 dump(manifest,HERE/"metadata.json")
 overview=Image.new("RGB",(1500,1260),(22,28,40));d=ImageDraw.Draw(overview)
 placements={};legal=legacy=0
 for h in range(1,13):
  build_lip(h)
  hm=json.loads((HULLS/f"hull_{h:02d}"/"metadata.json").read_text(encoding="utf-8-sig"))
  placements[str(h)]={}
  for a in range(1,16):
   im,place_data=compose(h,a,engines)
   placements[str(h)][str(a)]=place_data
   if place_data["legal"]:legal+=1
   else:legacy+=1
   if a in {1,hm["limits"]["engine"],15}:
    name="min" if a==1 else ("max" if a==hm["limits"]["engine"] else "legacy_A15")
    dest=HERE/"previews"/f"hull_{h:02d}"
    thumb=im.copy();thumb.thumbnail((1000,725),RESAMPLE);save(thumb,dest/(name+".png"))
   if a==hm["limits"]["engine"]:
    dest=HERE/"previews"/f"hull_{h:02d}"
    save(im.resize((480,348),RESAMPLE),dest/"shipyard.png")
    save(im.resize((160,116),RESAMPLE),dest/"combat.png")
    t=im.copy();t.thumbnail((485,280),RESAMPLE)
    x=(h-1)%3*500;y=(h-1)//3*315
    overview.paste(t,(x+(500-t.width)//2,y+24),t)
    d.text((x+12,y+4),f"R{h:02d} / K{hm['limits']['cannon']:02d} / A{a:02d}",
           font=font(18),fill=(160,232,245))
 save(overview,HERE/"previews"/"overview.png")
 dump(placements,HERE/"placements.json")
 render_animation_previews(engines)
 result={"housing_png":5,"flame_sheets":5,"glow_sheets":5,"mobile_png":15,
         "additional_lip_png":12,"legal_pairs":legal,"legacy_pairs":legacy,
         "animated_previews":5,"hulls":12}
 dump(result,HERE/"validation.json")
 print(json.dumps(result,indent=2))

if __name__=="__main__":
 parser=argparse.ArgumentParser()
 parser.add_argument("--prototype",action="store_true")
 parser.add_argument("--previews-only",action="store_true")
 args=parser.parse_args()
 if args.previews_only:
  for h in range(1,13):build_mobile_lip(h)
  render_animation_previews({n:load_existing_motif(n) for n in range(1,6)})
 elif args.prototype:
  engines={n:build_motif(n) for n in range(1,6)}
  for h,level in ((1,1),(8,10),(11,14),(12,15)):
   build_lip(h);im,_=compose(h,level,engines)
   save(im,HERE/"quality_checks"/f"prototype_R{h:02d}.png")
 else:run()

