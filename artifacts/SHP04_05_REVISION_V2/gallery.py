"""Build the V2 visual review boards and animated previews."""
from pathlib import Path
import importlib.util, math, json
from PIL import Image,ImageDraw,ImageFont
import pygame
OUT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("compose_v2",OUT/"compose.py")
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
V=OUT/"visual";BG=C.BG
def font(s,b=False):return ImageFont.truetype("arialbd.ttf" if b else "arial.ttf",s)
def title(im,xy,t,s=20,color=(225,236,245)):
 ImageDraw.Draw(im).text(xy,t,fill=color,font=font(s,True))
def tile(h,k,a,frame=0,profile="movement"):
 return C.panel(C.render(h,k,a,frame,profile),"")
def limits(h):
 m=C.R.hull_meta(h)["limits"];return min(15,m["cannon"]),min(15,m["engine"])
def grid(name,heading,items,cols,tw,th):
 rows=math.ceil(len(items)/cols);out=Image.new("RGB",(cols*tw+20,rows*th+65),BG)
 title(out,(14,12),heading,26)
 for i,(caption,im) in enumerate(items):
  x=10+(i%cols)*tw;y=56+(i//cols)*th
  ImageDraw.Draw(out).rounded_rectangle((x+3,y+3,x+tw-4,y+th-4),radius=10,outline=(45,58,77),width=2)
  title(out,(x+13,y+8),caption,17,(95,223,236))
  im=im.copy();im.thumbnail((tw-20,th-38),Image.Resampling.LANCZOS)
  out.paste(im,(x+(tw-im.width)//2,y+34+(th-38-im.height)//2))
 out.save(V/name)
def isolated(n):
 im,_=C.frame_source(n,"movement",0)
 return C.bg(im.crop((55,55,885,600)))
def gun(n):
 g=C.gun_sprite(12,n,C.WIDTH)
 surf=pygame.Surface((430,250),pygame.SRCALPHA)
 C.R._blit(surf,g,(190,125))
 return C.bg(C.pil_surface(surf))
def build():
 names=["Ionen","Doppel","Plasma","Hochleistung","Hochenergie"]
 grid("01_familien.png","Fünf Antriebsfamilien · Perspektive V2",
  [(f"A{n:02} · {names[(n-1)//3]}",isolated(n)) for n in (2,5,8,11,15)],5,390,290)
 grid("02_antriebe.png","Antriebsstufen A01–A15",
  [(f"A{n:02} · {names[(n-1)//3]}",isolated(n)) for n in range(1,16)],3,500,355)
 grid("03_kanonen.png","Kanonen K01–K15 · gleicher Referenzmaßstab",
  [(f"K{n:02} · Motiv {(n-1)//3+1}",gun(n)) for n in range(1,16)],3,460,300)
 grid("04_rumpfmontage.png","Zwölf Rümpfe · jeweils zulässige Höchstausstattung",
  [(f"R{h:02} · K{limits(h)[0]:02} / A{limits(h)[1]:02}",tile(h,*limits(h))) for h in range(1,13)],3,620,405)
 grid("05_gleicher_rumpf.png","R12 · fünf zulässige Antriebsfamilien, gleicher Ausschnitt",
  [(f"R12 · K15 / A{a:02}",tile(12,15,a)) for a in (2,5,8,11,15)],2,720,450)
 grid("06_min_max.png","Alle Rümpfe · minimale und maximale zulässige Ausstattung",
  [(f"R{h:02} · {t} · K{k:02} / A{a:02}",tile(h,k,a))
   for h in range(1,13) for t,k,a in (("Min",1,1),("Max",*limits(h)))],4,520,340)
 grid("09_altprofile.png","Altprofile · K15 / A15 oberhalb neuer Grenzen",
      [(f"R{h:02} · K15 / A15 (Altprofil)",tile(h,15,15)) for h in (1,4,8,10,12)],2,640,405)
 for h,k,a in ((1,1,2),(8,9,10),(12,15,15)):
  im=C.panel(C.render(h,k,a,debug=True),f"R{h:02} · Perspektive")
  d=ImageDraw.Draw(im)
  d.text((14,38),"Gelb: Rumpfachse  |  Cyan: Antrieb  |  Pink: Schubrichtung  |  Weiß: Düsen",
         fill="white",font=font(15))
  im.save(V/f"debug_R{h:02}.png")
 for fam,(h,a) in enumerate(((1,2),(4,5),(8,8),(10,11),(12,15)),1):
  k,_=limits(h);frames=[]
  for f in range(8):
   out=Image.new("RGB",(1530,345),BG)
   for j,(profile,caption) in enumerate((("normal","Normalbetrieb"),("movement","Bewegung"),("dodge","Ausweichen"))):
    title(out,(j*510+12,8),f"R{h:02} · A{a:02} · {caption}",17,(95,223,236))
    pic=C.bg(C.crop(C.render(h,k,a,frame=f,profile=profile)))
    pic=pic.resize((500,307),Image.Resampling.LANCZOS);out.paste(pic,(j*510+5,35))
   frames.append(out)
  frames[0].save(V/f"familie_{fam:02}.gif",save_all=True,append_images=frames[1:],
     duration=[80,80,90,80,80,90,80,90],loop=0,disposal=2,optimize=False)
  print(f"Familie {fam} fertig",flush=True)
if __name__=="__main__":build()
