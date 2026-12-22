"""Recreate visual inspection sheets from SHP-03 outputs."""
import json
from pathlib import Path
from PIL import Image, ImageDraw
import build_assets as b

OUT=b.HERE/"quality_checks"
BG=(24,29,42)
WHITE=(230,235,245)
def read(p): return b.read(p)
def thumb(im,size):
    im=im.copy();im.thumbnail(size,b.RESAMPLE);return im
def place(canvas,im,x,y):
    canvas.paste(im,(x,y),im)
def label(draw,xy,s): draw.text(xy,s,fill=WHITE)

def run():
    OUT.mkdir(exist_ok=True)
    names=[f"gun{n}_{v}" for n in range(1,6) for v in ("standard","late")]+[f"fx{n}" for n in range(1,6)]
    sheet=Image.new("RGB",(1200,1450),BG);d=ImageDraw.Draw(sheet)
    for i,name in enumerate(names):
        im=thumb(read(b.HERE/"sources"/(name+".png")),(390,260))
        x,y=i%3*400,i//3*290
        place(sheet,im,x+(400-im.width)//2,y+22);label(d,(x+10,y+3),name)
    sheet.save(OUT/"source_contact.png")
    anchors=Image.new("RGB",(1500,5*365),BG);ad=ImageDraw.Draw(anchors)
    recoil=Image.new("RGB",(1536,5*300),BG);rd=ImageDraw.Draw(recoil)
    effects=Image.new("RGB",(1500,5*260),BG);ed=ImageDraw.Draw(effects)
    animated=Image.new("RGB",(1500,5*290),BG);gd=ImageDraw.Draw(animated)
    manifest=json.loads((b.HERE/"metadata.json").read_text(encoding="utf-8"))
    for n in range(1,6):
        grid=Image.new("RGB",(1536,550),BG);g=ImageDraw.Draw(grid)
        for j,v in enumerate(("standard","late")):
            raw=read(b.HERE/"sources"/f"gun{n}_{v}.png").resize((768,512))
            place(grid,raw,j*768,28);label(g,(j*768+8,5),f"Motif {n} {v}")
            for x in range(0,1536,128):
                xx=j*768+x//2
                g.line((xx,28,xx,540),fill=(59,72,86));g.text((xx+1,29),str(x),fill=(135,209,211))
            for y in range(128,1024,128):
                yy=28+y//2
                g.line((j*768,yy,(j+1)*768-1,yy),fill=(59,72,86));g.text((j*768+2,yy+1),str(y),fill=(135,209,211))
            root=b.HERE/"weapons"/f"motif_{n:02d}"/v
            meta=manifest["weapons"][f"motif_{n:02d}"][v]
            im=thumb(read(root/"cannon_idle.png"),(730,320))
            x,y=j*750+10,(n-1)*365+30
            place(anchors,im,x,y);label(ad,(x,y-24),f"{n} {v}: yellow mount / red muzzle")
            for p,col in [(meta["mount_anchor_px"],"yellow")]+[(p,"red") for p in meta["muzzles_idle_px"]]:
                xx=x+p[0]*im.width/1024;yy=y+p[1]*im.height/768
                ad.ellipse((xx-5,yy-5,xx+5,yy+5),outline=col,width=2)
            fire=read(root/"cannon_fire_sheet.png")
            for k,fr in enumerate((0,2)):
                im=thumb(fire.crop((fr%3*1024,fr//3*768,(fr%3+1)*1024,(fr//3+1)*768)),(380,260))
                x=j*768+k*384;y=(n-1)*300+26
                place(recoil,im,x+(384-im.width)//2,y);label(rd,(x+10,y-22),f"{n} {v} f{fr}")
        grid.save(OUT/f"grid{n}.png")
        er=b.HERE/"effects"/f"motif_{n:02d}"
        for j,name in enumerate(("projectile.png","muzzle_flash_sheet.png","impact_sheet.png")):
            im=read(er/name)
            if j==1: im=im.crop((640,0,960,192))
            if j==2: im=im.crop((0,256,256,512))
            im=thumb(im,(440,225));x=j*500;y=(n-1)*260+22
            place(effects,im,x+(500-im.width)//2,y);label(ed,(x+10,y-20),f"{n} {name}")
        with Image.open(b.HERE/"previews"/f"motif_{n:02d}_fire.gif") as gif:
            for j,fr in enumerate((0,2,4,7)):
                gif.seek(min(fr,gif.n_frames-1));im=thumb(gif.convert("RGB"),(365,250))
                x=j*375;y=(n-1)*290+26
                animated.paste(im,(x+(375-im.width)//2,y));label(gd,(x+10,y-22),f"{n} GIF f{fr}")
    for im,name in ((anchors,"muzzle_anchors.png"),(recoil,"recoil_comparison.png"),
                    (effects,"effects_comparison.png"),(animated,"animated_preview_frames.png")):
        im.save(OUT/name)
if __name__=="__main__": run()

