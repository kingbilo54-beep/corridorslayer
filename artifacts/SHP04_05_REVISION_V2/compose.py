"""Visual-only SHP-04/05 V2 compositor. Never imported by the game."""
from pathlib import Path
import importlib.util, json, os, math
from functools import lru_cache
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT","1")
from PIL import Image, ImageDraw, ImageFont, ImageChops
import pygame
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
VIS=OUT/"visual";VIS.mkdir(exist_ok=True)
spec=importlib.util.spec_from_file_location("previous_preview",ROOT/"artifacts/SHP04_05_REVISION/preview.py")
P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
P.LAYOUT=json.loads((ROOT/"artifacts/SHP04_05_REVISION/drafts/layers_manifest.json").read_text())
R=P.R
GEO=json.loads((OUT/"geometry.json").read_text())
MOUNTS=[(450,530),(420,550),(405,525),(430,525),(450,570),(435,520),
        (460,545),(485,550),(495,540),(505,535),(555,550),(620,555)]
RATIOS=[.185,.198,.220,.250,.280]
FACTORS=[.94,.97,.99,1.,1.,1.02,1.02,1.04,1.04,1.05,1.07,1.08]
AXES=[23,23,24,24,24,24,25,25,24,23,22,22]
W,H=1100,760
CENTER=(560,390)
WIDTH=720
BG=(15,20,30)
def pil_surface(s):
 return Image.frombytes("RGBA",s.get_size(),pygame.image.tobytes(s,"RGBA"))
def bg(im):
 out=Image.new("RGBA",im.size,BG+(255,));out.alpha_composite(im);return out.convert("RGB")
def label(im,xy,t,size=20,color=(225,236,245)):
 ImageDraw.Draw(im).text(xy,t,fill=color,font=ImageFont.truetype("arialbd.ttf",size))
@lru_cache(maxsize=16)
def frame_source(n,profile,f):
 folder=OUT/"layers"/f"A{n:02}"
 m=json.loads((folder/"metadata.json").read_text())
 body=Image.open(folder/"body.png").convert("RGBA")
 sheet=Image.open(folder/f"{profile}.png").convert("RGBA")
 cw,ch=m["profiles"][profile]["cell_px"]; x=(f%4)*cw;y=(f//4)*ch
 cell=sheet.crop((x,y,x+cw,y+ch))
 body.alpha_composite(cell,tuple(m["fx_box_px"][:2]))
 return body,m
def rotate_point(p,old_size,new_size,deg):
 a=math.radians(deg);c=math.cos(a);s=math.sin(a)
 x=p[0]-old_size[0]/2;y=p[1]-old_size[1]/2
 return (new_size[0]/2+c*x-s*y,new_size[1]/2+s*x+c*y)
@lru_cache(maxsize=16)
def oriented(n,h,profile,f):
 im,m=frame_source(n,profile,f)
 front=m["front_px"];aft=m["aft_px"]
 angle=math.degrees(math.atan2(front[1]-aft[1],front[0]-aft[0]))
 delta=AXES[h-1]-angle
 rotated=im.rotate(-delta,resample=Image.Resampling.BICUBIC,expand=True)
 a=rotate_point(aft,im.size,rotated.size,delta)
 p=rotate_point(front,im.size,rotated.size,delta)
 return rotated,p,a,m
def gun_sprite(h,k,width):
 g,_=P.gun_sprite(h,k,width)
 im,pivot=g
 factor=1+.025*((k-1)%3)
 if factor!=1:
  im=pygame.transform.smoothscale(im,(max(1,round(im.get_width()*factor)),max(1,round(im.get_height()*factor))))
  pivot=tuple(v*factor for v in pivot)
 return im,pivot
def render(h,k,a,frame=0,profile="movement",debug=False,width=WIDTH,canvas_size=(W,H),center=CENTER):
 meta=R.hull_meta(h); bx,by,bw,bh=meta["hull_bounds_px"]
 s=width/bw; base,sockets,front=P.layers(h,width); rect=base.get_rect(center=center)
 canvas=Image.new("RGBA",canvas_size)
 canvas.alpha_composite(pil_surface(base),rect.topleft)
 canvas.alpha_composite(pil_surface(sockets),rect.topleft)
 im,p,nozzle,m=oriented(a,h,profile,frame%8)
 scale=width*RATIOS[P.motif(a)-1]*FACTORS[h-1]*(1+.03*((a-1)%3))/(GEO[f"A{a:02}"]["bodyw"]*.5)
 size=(round(im.width*scale),round(im.height*scale))
 img=im.resize(size,Image.Resampling.LANCZOS)
 mx,my=P.hp(h,MOUNTS[h-1],center,width)
 pos=(round(mx-p[0]*scale),round(my-p[1]*scale))
 canvas.alpha_composite(img,pos)
 # Reapply near-side hull armor and the forward mounting lip. Existing hull
 # pixels provide the occlusion; no hull design is repainted.
 overlay=Image.new("RGBA",canvas_size)
 overlay.alpha_composite(pil_surface(base),rect.topleft)
 mask=Image.new("L",canvas_size);md=ImageDraw.Draw(mask)
 u=width/WIDTH
 edge=mx-18*u
 md.polygon([(edge-.22*my,0),(canvas_size[0],0),(canvas_size[0],canvas_size[1]),
             (edge+.22*(canvas_size[1]-my),canvas_size[1])],fill=255)
 # The lower armor edge follows the ship's longitudinal direction.
 x0=0;x1=canvas_size[0];b0=my+.42*(x0-mx)+34*u;b1=my+.42*(x1-mx)+34*u
 md.polygon([(x0,b0),(x1,b1),(x1,canvas_size[1]),(x0,canvas_size[1])],fill=255)
 overlay.putalpha(ImageChops.multiply(overlay.getchannel("A"),mask))
 canvas.alpha_composite(overlay)
 g=gun_sprite(h,k,width)
 gs=pygame.Surface(canvas_size,pygame.SRCALPHA)
 R._blit(gs,g,P.hp(h,meta["anchors_px"]["main_cannon"],center,width))
 canvas.alpha_composite(pil_surface(gs))
 canvas.alpha_composite(pil_surface(front),rect.topleft)
 if debug:
  d=ImageDraw.Draw(canvas)
  def pt(v):return (pos[0]+v[0]*scale,pos[1]+v[1]*scale)
  fp=pt(p);np=pt(nozzle)
  dx=fp[0]-np[0];dy=fp[1]-np[1];mag=math.hypot(dx,dy);vx,vy=dx/mag,dy/mag
  na=(-vy,vx)
  h0=P.hp(h,(bx+bw*.12,by+bh*.27),center,width)
  h1=P.hp(h,(bx+bw*.88,by+bh*.77),center,width)
  d.line((h0,h1),fill=(255,190,55,255),width=3)
  d.line((np,fp),fill=(55,245,237,255),width=3)
  angle=math.degrees(math.atan2(m["front_px"][1]-m["aft_px"][1],m["front_px"][0]-m["aft_px"][0]))
  delta=AXES[h-1]-angle
  for raw in m["nozzles_px"]:
   local=rotate_point(raw,m["canvas_px"],im.size,delta)
   start=pt(local)
   end=(start[0]-vx*75*u,start[1]-vy*75*u)
   d.line((start,end),fill=(255,75,210,255),width=4)
   tip=(end[0],end[1]); back=(tip[0]+vx*11*u,tip[1]+vy*11*u)
   d.polygon([tip,(back[0]+na[0]*5*u,back[1]+na[1]*5*u),(back[0]-na[0]*5*u,back[1]-na[1]*5*u)],fill=(255,75,210,255))
   x,y=start;d.ellipse((x-4,y-4,x+4,y+4),fill=(255,255,255,255))
  x,y=fp;d.ellipse((x-4,y-4,x+4,y+4),fill=(255,255,255,255))
 return canvas
def legacy(h):
 im=Image.open(ROOT/f"fortress/ship_lvl_{h}.png").convert("RGBA")
 im=im.crop(im.getchannel("A").getbbox())
 size=(WIDTH,round(WIDTH*im.height/im.width))
 im=im.resize(size,Image.Resampling.LANCZOS)
 out=Image.new("RGBA",(W,H));out.alpha_composite(im,(round(CENTER[0]-size[0]/2),round(CENTER[1]-size[1]/2)))
 return out
def previous(h,k,a):
 s=pygame.Surface((W,H),pygame.SRCALPHA)
 P.preview(s,h,k,a,CENTER,WIDTH,frame=0,profile="movement")
 return pil_surface(s)
def crop(im):return im.crop((70,110,990,675))
def panel(im,caption):
 out=bg(crop(im));label(out,(14,12),caption,20);return out
def pilot():
 for h,k,a in ((1,1,2),(8,9,10),(12,15,15)):
  panel(render(h,k,a),f"R{h:02d} / K{k:02d} / A{a:02d} · V2").save(VIS/f"referenz_R{h:02d}.png")
  dbg=panel(render(h,k,a,debug=True),f"R{h:02d} · Perspektive")
  d=ImageDraw.Draw(dbg)
  d.text((14,38),"Gelb: Rumpfachse  |  Cyan: Antrieb  |  Pink: Schub",fill="white",font=ImageFont.truetype("arial.ttf",16))
  dbg.save(VIS/f"debug_R{h:02d}.png")
if __name__=="__main__":pilot()
