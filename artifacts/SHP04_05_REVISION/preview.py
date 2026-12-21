from __future__ import annotations
import os, sys, json, math
from functools import lru_cache
from pathlib import Path
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFont
import pygame
from modular_ship_renderer import ModularShipRenderer, motif, PROFILES
from ship_hardpoints import rotate_hull_offset

OUT = Path(__file__).resolve().parent
DRAFT = OUT / "drafts"
VIS = OUT / "visual"
LAYERS = DRAFT / "layers"
VIS.mkdir(parents=True, exist_ok=True)
LAYERS.mkdir(parents=True, exist_ok=True)
pygame.init()
pygame.display.set_mode((1, 1))
R = ModularShipRenderer(root=ROOT)
FAMILIES = ["Ionen", "Doppelantrieb", "Plasma", "Hochleistung", "Hochenergie"]
# Per-hull attachment position, in the unscaled SHP-02 canvas.
MOUNTS = [(428,438),(388,490),(380,431),(399,435),(422,495),(411,430),
          (425,456),(444,450),(461,438),(465,415),(515,431),(583,445)]
BASE_WIDTHS = [275,310,350,365,380,395,410,425,435,445,470,490]
GUN_RATIOS = [.145, .153, .168, .187, .210]
HULL_GUN_FACTORS = [1.00,1.00,1.02,1.00,1.02,1.02,1.01,1.03,1.02,1.01,1.04,1.05]
FX_LENGTH = [.56,.67,.73,.81,.88]

# Pixel seams separate generated exhaust from its housing. Plasma rails extend
# behind the nozzle plane in A07–A09, so their seam follows a stepped contour.
SEAMS = [710,690,680,670,670,650,610,610,575,580,580,575,580,575,570]
LAYOUT = {}
def clean_sources():
    global LAYOUT
    manifest = {}
    for file in sorted((DRAFT/"sources_side").glob("A*.png")):
        n = int(file.stem[1:])
        im = Image.open(file).convert("RGBA")
        a = np.asarray(im).copy()
        alpha = a[:,:,3]
        mask, count = ndimage.label(alpha > 12)
        sizes = np.bincount(mask.ravel())
        keep = sizes >= 100
        keep[0] = False
        keep = ndimage.binary_dilation(keep[mask], iterations=1)
        a[:,:,3][~keep] = 0
        a[:,:,3][a[:,:,3] < 8] = 0
        h,w=alpha.shape
        seam = SEAMS[n-1]
        if n in (7,8,9):
            seam_by_y=np.interp(np.arange(h),[0,290,355,600,660,h-1],
                                [seam-95,seam-95,seam,seam,seam-95,seam-95])
        else:
            seam_by_y=np.full(h,seam)
        body_mask=np.arange(w)[None,:] >= seam_by_y[:,None]
        if n in (7,8,9):
            # Restore isolated rail tips that cross the nozzle seam.
            labels,num=ndimage.label((a[:,:,3]>16) & ~body_mask)
            counts=np.bincount(labels.ravel())
            small=(counts<10000); small[0]=False
            body_mask |= ndimage.binary_dilation(small[labels],iterations=1)
        folder=LAYERS/file.stem
        folder.mkdir(exist_ok=True)
        boxes={}
        for name,part in (("body",body_mask),("exhaust",~body_mask)):
            data=a.copy()
            data[:,:,3][~part]=0
            pic=Image.fromarray(data)
            box=pic.getchannel("A").getbbox()
            if box is None: raise ValueError(f"{file}: empty {name}")
            pic.crop(box).save(folder/(name+".png"))
            boxes[name]=box
        eb=boxes["exhaust"]; bb=boxes["body"]
        # Center of the generated exhaust at its attachment end.
        ex=np.asarray(Image.open(folder/"exhaust.png"))[:,:,3].astype(float)
        band=ex[:,max(0,ex.shape[1]-45):]
        cy=float((np.arange(ex.shape[0])*band.sum(axis=1)).sum()/max(1,band.sum()))
        cy += eb[1]
        body_anchor=[(bb[2]-bb[0])*.95,cy-bb[1]]
        nozzle=[max(0,seam-bb[0]),cy-bb[1]]
        manifest[file.stem]={"seam_x":seam,"body_crop_px":bb,"exhaust_crop_px":eb,
            "body_anchor_px":body_anchor,"nozzle_px":nozzle,
            "exhaust_anchor_px":[eb[2]-eb[0]-1,cy-eb[1]]}
    if len(manifest)!=15: raise ValueError("Expected 15 side views")
    LAYOUT=manifest
    (DRAFT/"layers_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    return manifest

def load_fx(n, frame, profile):
    src = Image.open(LAYERS/f"A{n:02d}/exhaust.png").convert("RGBA")
    arr = np.asarray(src).astype(np.float32)
    h,w = arr.shape[:2]
    yy,xx = np.mgrid[0:h,0:w].astype(np.float32)
    phase = frame*2*math.pi/8
    distance = 1-xx/max(1,w-1)
    # Only the generated exhaust FX is animated. The housing remains untouched.
    sy = yy + np.sin(xx/max(1,w)*10 - phase)*h*.035*distance
    sx = xx + np.sin(yy/max(1,h)*5 + phase)*w*.015*distance
    out = np.stack([ndimage.map_coordinates(arr[:,:,c], [sy,sx], order=1, mode="constant",cval=0) for c in range(4)],axis=2)
    brightness = 1 + .13*np.sin(xx/max(1,w)*15+phase)*distance
    out[:,:,:3] *= brightness[:,:,None]
    length, opacity = PROFILES[profile]
    out[:,:,3] *= min(1.0,opacity)
    return pygame.image.frombytes(Image.fromarray(np.uint8(np.clip(out,0,255))).tobytes(),(w,h),"RGBA"), length

FX = {}
def fx_surface(n, frame, profile):
    k=(n,frame%8,profile)
    if k not in FX: FX[k]=load_fx(*k)
    return FX[k]

def scaled(im, size):
    return pygame.transform.smoothscale(im,(max(1,round(size[0])),max(1,round(size[1]))))

def hull_layers(h, width):
    meta=R.hull_meta(h); bx,by,bw,bh=meta["hull_bounds_px"]
    size=(round(width),round(width*bh/bw))
    folder=ROOT/f"ship_assets/modular_v1/hull_{h:02d}/layers"
    crop=pygame.Rect(bx,by,bw,bh)
    layers=[scaled(R._image(folder/f"{n}.png").subsurface(crop),size) for n in ("hull","sockets","foreground_armor")]
    gunfolder=ROOT/f"ship_assets/modular_weapons_v1/mounts/hull_{h:02d}"
    info=json.loads((gunfolder/"metadata.json").read_text(encoding="utf-8-sig"))
    lip=R._image(gunfolder/"weapon_front_lip.png")
    s=width/bw; ox,oy=info["origin_px"]
    layers[2].blit(scaled(lip,(lip.get_width()*s,lip.get_height()*s)),(round((ox-bx)*s),round((oy-by)*s)))
    return layers

HL = {}
def layers(h,w):
    key=(h,round(w))
    if key not in HL: HL[key]=hull_layers(*key)
    return HL[key]

def hp(h, xy, center, width):
    bx,by,bw,bh=R.hull_meta(h)["hull_bounds_px"]
    s=width/bw
    return (center[0]+(xy[0]-bx-bw/2)*s,center[1]+(xy[1]-by-bh/2)*s)

def gun_scale(h,k,width):
    bounds=R._image_bounds(R._gun_path(h,k))
    return width*GUN_RATIOS[motif(k)-1]*HULL_GUN_FACTORS[h-1]*R._source_factor(R._gun_path(h,k))/bounds.width

def gun_sprite(h,k,width):
    gm=R.gun_meta(h,k); path=R._gun_path(h,k)
    im=R._image(path); factor=R._source_factor(path)
    scale=gun_scale(h,k,width)
    spr=R._sprite(path,im.get_rect(),tuple(v*factor for v in gm["mount_anchor_px"]),scale/factor,0,accent=k)
    return spr,scale

# Front rim follows each hull's existing painted rear edge in the SHP-02 canvas.
RIM_Y = [510,580,527,525,585,525,558,557,545,505,523,524]
def mount_adapter(h,width, body_height_px):
    key=(h,round(width))
    if key in AD: return AD[key]
    bx,by,bw,bh=R.hull_meta(h)["hull_bounds_px"]
    x,y=MOUNTS[h-1]
    src=Image.open(ROOT/f"ship_assets/modular_v1/hull_{h:02d}/layers/hull.png").convert("RGBA")
    mask=Image.new("L",src.size,0)
    d=ImageDraw.Draw(mask)
    yy=RIM_Y[h-1]
    # Original hull pixels occlude the bottom rim and the buried mounting end.
    d.polygon([(90,yy-56),(x+50,yy+int((x+50-250)*.36)),
               (x+50,min(1535,yy+390)),(90,min(1535,yy+390))],fill=255)
    d.rectangle((x-12,max(0,y-400),min(2047,x+65),min(1535,y+400)),fill=255)
    src.putalpha(Image.fromarray(np.minimum(np.asarray(src.getchannel("A")),np.asarray(mask))))
    cropped=src.crop((bx,by,bx+bw,by+bh))
    im=pygame.image.frombytes(cropped.tobytes(),cropped.size,"RGBA")
    s=width/bw
    item=scaled(im,(bw*s,bh*s))
    AD[key]=item
    return item
AD={}

SHEAR = [.09,.11,.13,.14,.15,.15,.16,.17,.17,.18,.19,.20]
@lru_cache(maxsize=24)
def projected_body(h,n):
    info=LAYOUT[f"A{n:02d}"]
    source=Image.open(LAYERS/f"A{n:02d}/body.png").convert("RGBA")
    w,ht=source.size
    shear=SHEAR[h-1]
    result=source.transform((w,ht+math.ceil(shear*w)),Image.Transform.AFFINE,
                            (1,0,0,-shear,1,0),resample=Image.Resampling.BICUBIC)
    surface=pygame.image.frombytes(result.tobytes(),result.size,"RGBA")
    def projected(point):
        return (point[0],point[1]+shear*point[0])
    return surface,projected(info["body_anchor_px"]),projected(info["nozzle_px"])

BODY = {}
def body_info(n):
    if n not in BODY:
        im=pygame.image.load(str(LAYERS/f"A{n:02d}/body.png")).convert_alpha()
        BODY[n]=im
    return BODY[n]

def preview(surface,h,k,a,center,width,frame=0,profile="movement",legacy=False):
    if legacy:
        if not R.draw(surface,hull=h,gun=k,engine=a,center=center,width=width,
                      time_s=frame/12,profile=profile,mobile=False):
            raise ValueError(f"legacy render failed {h,k,a}")
        return
    base,sockets,front=layers(h,width)
    bx,by,bw,bh=R.hull_meta(h)["hull_bounds_px"]; s=width/bw
    x,y=MOUNTS[h-1]
    mount=hp(h,(x,y),center,width)
    body,anchor,nozzle_local=projected_body(h,a); fam=motif(a)-1
    # The rear of the housing penetrates the socket; upper tiers occupy more volume.
    bw_screen=(BASE_WIDTHS[h-1]*(1+fam*.135)+((a-1)%3)*4)*s
    bs=bw_screen/body.get_width()
    info=LAYOUT[f"A{a:02d}"]
    mount=(mount[0],mount[1]+SHEAR[h-1]*(bw_screen/s)*.5*s)
    nozzle=(mount[0]+(nozzle_local[0]-anchor[0])*bs,
            mount[1]+(nozzle_local[1]-anchor[1])*bs)
    fx, profile_len=fx_surface(a,frame,profile)
    fxw=bw_screen*FX_LENGTH[fam]*profile_len
    fxh=fxw*fx.get_height()/fx.get_width()
    fxim=scaled(fx,(fxw,fxh))
    ea=info["exhaust_anchor_px"]
    surface.blit(fxim,(round(nozzle[0]-fxim.get_width()*ea[0]/fx.get_width()),
                       round(nozzle[1]-fxim.get_height()*ea[1]/fx.get_height())))
    rect=base.get_rect(center=(round(center[0]),round(center[1])))
    surface.blit(base,rect);surface.blit(sockets,rect)
    img=scaled(body,(body.get_width()*bs,body.get_height()*bs))
    surface.blit(img,(round(mount[0]-anchor[0]*bs),round(mount[1]-anchor[1]*bs)))
    gun,gs=gun_sprite(h,k,width)
    R._blit(surface,gun,hp(h,R.hull_meta(h)["anchors_px"]["main_cannon"],center,width))
    surface.blit(front,rect)
    body_height_px=body.get_height()*bs/s
    lip=mount_adapter(h,width,body_height_px)
    surface.blit(lip,rect)

BG=(14,20,31)
FG=(226,233,245)
MUTED=(152,171,193)
ACC=(75,223,236)
def font(size,bold=False):
    return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf",size)
def canvas(size):
    return Image.new("RGB",size,BG)
def label(im,xy,txt,size=18,color=FG,bold=False):
    ImageDraw.Draw(im).text(xy,txt,font=font(size,bold),fill=color)
def tile(h,k,a,w=780,ht=350,width=420,frame=0,profile="movement",legacy=False):
    surf=pygame.Surface((w,ht),pygame.SRCALPHA)
    center=(round((w+width)/2+15-width/2),ht//2)
    # Hull is centered at a fixed point in every comparison; reserve space for exhaust.
    center=(round((w-width)/2+width/2+45),ht//2)
    preview(surf,h,k,a,center,width,frame,profile,legacy)
    return Image.frombytes("RGBA",surf.get_size(),pygame.image.tobytes(surf,"RGBA"))
def paste(im,part,xy):
    im.paste(part,xy,part if part.mode=="RGBA" else None)
def limit(h,key):
    return min(15,R.hull_meta(h)["limits"][key])
def isolated_engine(n,w=430,ht=210,frame=0,profile="movement"):
    body=body_info(n);fx,ln=fx_surface(n,frame,profile)
    s=pygame.Surface((w,ht),pygame.SRCALPHA)
    # Fixed physical scale within the comparison.
    bw=205; bh=bw*body.get_height()/body.get_width()
    exw=bw*FX_LENGTH[motif(n)-1]*ln; exh=exw*fx.get_height()/fx.get_width()
    y=ht/2; x=w-bw-12
    info=LAYOUT[f"A{n:02d}"]
    nozzle=info["nozzle_px"]; ea=info["exhaust_anchor_px"]
    bscale=bw/body.get_width()
    body_y=y-nozzle[1]*bscale
    nozzle_x=x+nozzle[0]*bscale
    s.blit(scaled(fx,(exw,exh)),(round(nozzle_x-exw*ea[0]/fx.get_width()),
                              round(y-exh*ea[1]/fx.get_height())))
    s.blit(scaled(body,(bw,bh)),(round(x),round(body_y)))
    return Image.frombytes("RGBA",s.get_size(),pygame.image.tobytes(s,"RGBA"))
def isolated_gun(k,w=370,ht=210):
    h=12; spr,scale=gun_sprite(h,k,1000)
    im,pivot=spr; s=pygame.Surface((w,ht),pygame.SRCALPHA)
    # Center the visible art, preserving identical scale for every tier.
    bounds=im.get_bounding_rect(min_alpha=32)
    s.blit(im,(round(w/2-bounds.centerx),round(ht/2-bounds.centery)))
    return Image.frombytes("RGBA",s.get_size(),pygame.image.tobytes(s,"RGBA"))
def panel_grid(filename, rows, cols, tw, th, items, title):
    im=canvas((cols*tw+24,rows*th+62))
    label(im,(12,10),title,25,FG,True)
    for i,(caption,part) in enumerate(items):
        x=12+(i%cols)*tw;y=55+(i//cols)*th
        ImageDraw.Draw(im).rounded_rectangle((x+3,y+3,x+tw-5,y+th-5),radius=10,outline=(45,58,77),width=1)
        label(im,(x+13,y+8),caption,17,ACC,True)
        paste(im,part,(x+(tw-part.width)//2,y+32+(th-35-part.height)//2))
    im.save(VIS/filename)

def main():
    clean_sources()
    famitems=[(f"A{n:02d}  {FAMILIES[motif(n)-1]}",isolated_engine(n)) for n in (1,4,7,10,13)]
    panel_grid("01_antriebsfamilien.png",1,5,450,265,famitems,"Fünf Antriebsfamilien · gleicher Gehäusemaßstab")
    panel_grid("02_antriebsprogression.png",5,3,450,255,
      [(f"A{n:02d}  {FAMILIES[motif(n)-1]}",isolated_engine(n)) for n in range(1,16)],"Antriebe A01–A15")
    panel_grid("03_kanonenprogression.png",5,3,390,255,
      [(f"K{n:02d}  Motiv {motif(n)}",isolated_gun(n)) for n in range(1,16)],"Kanonen K01–K15 · differenzierte Motivgrößen")
    hs=[1,4,8,10,12]
    panel_grid("04_schiffe.png",5,1,800,385,
      [(f"R{h:02d}  K{limit(h,'cannon'):02d}  A{limit(h,'engine'):02d}",tile(h,limit(h,"cannon"),limit(h,"engine"))) for h in hs],
      "Zulässige Referenzschiffe · gleicher Rumpfmaßstab")
    panel_grid("05_gleicher_rumpf.png",2,2,800,385,
      [(f"R08  K09  A{a:02d}",tile(8,9,a)) for a in (1,4,7,10)],"R08 mit zulässigen Antriebsstufen")
    comp=[]
    for h in hs:
        k,a=limit(h,"cannon"),limit(h,"engine")
        comp += [(f"R{h:02d}  bisher  K{k:02d} A{a:02d}",tile(h,k,a,legacy=True)),
                 (f"R{h:02d}  Entwurf  K{k:02d} A{a:02d}",tile(h,k,a))]
    panel_grid("06_vorher_nachher.png",5,2,800,385,comp,"SHP-05 · identischer Ausschnitt und Maßstab")
    sizes=[]
    for h in (8,12):
        k,a=limit(h,"cannon"),limit(h,"engine")
        sizes.extend([(f"R{h:02d}  Werft · Referenzbreite 420 px",tile(h,k,a)),
                      (f"R{h:02d}  Kampf · Referenzbreite 160 px",tile(h,k,a,width=160))])
    panel_grid("07_werft_kampf.png",2,2,800,385,sizes,"Gleicher Ausschnitt · Werft und Kampf")
    panel_grid("08_altprofile.png",2,1,800,385,
      [(f"R{h:02d}  Altprofil K15 / A15 · oberhalb Rumpfgrenze",tile(h,15,15)) for h in (1,8)],
      "Altprofile · unveränderte erworbene Modulstufen")
    panel_grid("09_rumpf_anschluesse.png",12,2,560,290,
      [(f"R{h:02d}  {caption}",tile(h,k,a,w=548,ht=250,width=310))
       for h in range(1,13)
       for caption,k,a in (("Minimum",1,1),("Maximum",limit(h,"cannon"),limit(h,"engine")))],
      "Rumpfanschlüsse · zulässige Minimal- und Maximalausstattung")
    for fam,h in enumerate((1,3,6,10,12)):
        a=1+fam*3; k=limit(h,"cannon")
        frames=[]
        for f in range(8):
            im=canvas((1320,310))
            for j,(p,caption) in enumerate(zip(("normal","movement","dodge"),("Normal","Bewegung","Ausweichen"))):
                label(im,(j*440+12,8),f"R{h:02d} · A{a:02d} · {caption}",17,ACC,True)
                paste(im,tile(h,k,a,w=440,ht=265,width=260,frame=f,profile=p),(j*440,35))
            frames.append(im)
        frames[0].save(VIS/f"familie_{fam+1:02d}.gif",save_all=True,append_images=frames[1:],
                       duration=[80,80,90,80,80,90,80,90],loop=0,disposal=2,optimize=False)
    print("Vorschauen erstellt:",VIS)
if __name__=="__main__": main()

