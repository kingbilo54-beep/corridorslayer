from pathlib import Path
import importlib.util
from PIL import Image,ImageDraw,ImageFont
OUT=Path('artifacts/SHP04_05_REVISION_V2').resolve()
spec=importlib.util.spec_from_file_location("compose_v2",OUT/"compose.py")
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
V=OUT/"visual"
size=(1500,900);center=(780,440);box=(120,100,1240,790)
def historical(h):
 im=Image.open(C.ROOT/f"fortress/ship_lvl_{h}.png").convert("RGBA")
 im=im.crop(im.getchannel("A").getbbox())
 im=im.resize((C.WIDTH,round(C.WIDTH*im.height/im.width)),Image.Resampling.LANCZOS)
 out=Image.new("RGBA",size)
 out.alpha_composite(im,(round(center[0]-im.width/2),round(center[1]-im.height/2)))
 return out
def panel(im,caption):
 out=C.bg(im.crop(box));C.label(out,(15,12),caption,24);return out
rows=[]
for h,k,a in ((1,1,2),(8,9,10),(12,15,15)):
 old=C.pygame.Surface(size,C.pygame.SRCALPHA)
 C.P.preview(old,h,k,a,center,C.WIDTH,frame=0,profile="movement")
 variants=[historical(h),C.pil_surface(old),C.render(h,k,a,canvas_size=size,center=center)]
 tiles=[panel(im,f"R{h:02} · {name}") for im,name in zip(variants,("Historisch","Revision V1","Revision V2"))]
 for name,im in zip(("historisch","v1","v2"),tiles):im.save(V/f"vergleich_R{h:02}_{name}.png")
 row=Image.new("RGB",(box[2]*0+tiles[0].width*3,tiles[0].height),C.BG)
 for j,im in enumerate(tiles):row.paste(im,(j*im.width,0))
 rows.append(row)
board=Image.new("RGB",(rows[0].width,rows[0].height*3),C.BG)
for j,row in enumerate(rows):board.paste(row,(0,j*row.height))
board.save(V/"07_historisch_v1_v2.png")
# Compare with fixed hull width and exact one-to-one pixel crops.
board=Image.new("RGB",(1450,850),C.BG);C.label(board,(15,12),"Werft und Kampf · Pixelmaßstab",26)
for row,h in enumerate((8,12)):
 k,a=(min(15,C.R.hull_meta(h)["limits"][s]) for s in ("cannon","engine"))
 y=60+row*400
 C.label(board,(15,y),f"R{h:02} · Werft 420 px",17,(95,223,236))
 im=C.render(h,k,a,width=420);cx,cy=C.CENTER
 board.paste(C.bg(im.crop((cx-350,cy-190,cx+225,cy+180))),(15,y+25))
 for j,caption in enumerate(("Kampf · 160 px","Werft · 160 px","Ausweichen · 160 px")):
  x=630+j*265
  C.label(board,(x,y+20),caption,16,(95,223,236))
  im=C.render(h,k,a,width=160,profile="dodge" if j==2 else "movement")
  board.paste(C.bg(im.crop((cx-135,cy-105,cx+90,cy+100))),(x,y+55))
board.save(V/"08_werft_kampf.png")
