"""Static, isolated A15/R12 visual review. Does not change runtime assets."""
from pathlib import Path
import os, sys, json, math, importlib.util
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import numpy as np
import cv2
from scipy.ndimage import gaussian_filter1d
from PIL import Image, ImageDraw, ImageFont, ImageChops

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("v2_compositor", ROOT/"artifacts/SHP04_05_REVISION_V2/compose.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
import pygame

BG = (15, 20, 30, 255)
V2 = ROOT/"artifacts/SHP04_05_REVISION_V2"
OUT = HERE/"visual"
OUT.mkdir(exist_ok=True)
U = np.array([math.cos(math.radians(22)), math.sin(math.radians(22))])
N = np.array([-U[1], U[0]])
FONT = ImageFont.truetype("arial.ttf", 16)
BOLD = ImageFont.truetype("arialbd.ttf", 18)


def cut_housing():
    # Follow the outer metal edge at the nozzle; the V2 body also contains
    # part of the old plume. Supersample only the mask, preserving the artwork.
    im = Image.open(V2/"layers/A15/body.png").convert("RGBA")
    edge = [(0,0),(365,0),(364,179),(363,191),(357,204),(351,220),
            (345,229),(338,234),(329,241),(322,249),(317,258),
            (313,269),(310,278),(307,286),(301,293),(288,300),
            (275,310),(265,326),(0,326)]
    scale = 4
    mask = Image.new("L", (im.width*scale, im.height*scale), 0)
    d = ImageDraw.Draw(mask)
    poly = [(0,0),(im.width,0),(im.width,im.height),(0,im.height)]
    d.polygon([(x*scale,y*scale) for x,y in poly], fill=255)
    d.polygon([(x*scale,y*scale) for x,y in edge], fill=0)
    mask = mask.resize(im.size, Image.Resampling.LANCZOS)
    im.putalpha(ImageChops.multiply(im.getchannel("A"), mask))
    pixels=np.array(im); pixels[pixels[:,:,3]==0,:3]=0
    im=Image.fromarray(pixels)
    im.save(HERE/"A15_V2_housing_cutout.png")
    flat=Image.new("RGBA",im.size,(26,30,40,255)); flat.alpha_composite(im)
    flat.convert("RGB").save(HERE/"housing_check_flat.png")
    m = json.loads((V2/"layers/A15/metadata.json").read_text())
    front, aft = m["front_px"], m["aft_px"]
    old_angle = math.degrees(math.atan2(front[1]-aft[1], front[0]-aft[0]))
    delta = 22-old_angle
    rot = im.rotate(-delta, Image.Resampling.BICUBIC, expand=True)
    p = C.rotate_point(front, im.size, rot.size, delta)
    q = C.rotate_point(aft, im.size, rot.size, delta)
    rot.save(HERE/"A15_V2_housing_oriented.png")
    return rot, np.array(p), np.array(q)


def source_plasma(kind):
    im = np.asarray(Image.open(HERE/f"plasma_{kind}_source.png").convert("RGBA"), dtype=np.float32)/255
    # Axis of the generated painting. Use premultiplied colors for resampling.
    im[:,:,:3] *= im[:,:,3:4]
    root = np.array([1695.,655.])
    a = math.radians(20)
    u = np.array([math.cos(a),math.sin(a)])
    n = np.array([-u[1],u[0]])
    yy,xx = np.mgrid[:im.shape[0],:im.shape[1]].astype(np.float32)
    ds = (root[0]-xx)*u[0]+(root[1]-yy)*u[1]
    qs = (xx-root[0])*n[0]+(yy-root[1])*n[1]
    valid = im[:,:,3] >= 100/255
    end = float(np.percentile(ds[valid], 99.7))
    centers, widths = [], []
    ts = np.linspace(0,1,101)
    for t in ts:
        q = qs[valid & (abs(ds-t*end)<18)]
        if len(q):
            lo,hi=np.percentile(q,[1,99]); centers.append((lo+hi)/2); widths.append(max(20,hi-lo))
        else:
            centers.append(centers[-1] if centers else 0); widths.append(widths[-1] if widths else 350)
    centers=gaussian_filter1d(np.array(centers),1.2)
    widths=gaussian_filter1d(np.array(widths),1.2)
    return im,root,u,n,end,ts,centers,widths


def plasma_layer(size, nozzle, length, housing_height, kind, src):
    im,root,us,ns,end,ts,centers,widths=src
    yy,xx=np.mgrid[:size[1],:size[0]].astype(np.float32)
    d=((nozzle[0]-xx)*U[0]+(nozzle[1]-yy)*U[1]) / length
    q=(xx-nozzle[0])*N[0]+(yy-nozzle[1])*N[1]
    t=np.clip(d,0,1)
    # Physical width measured perpendicular to the projected engine axis.
    if kind == "normal":
        knots=[0,.06,.19,.34,.52,.70,.88,1]; values=[.78,.95,1.18,1.05,.74,.38,.12,.02]
    else:
        knots=[0,.06,.19,.34,.52,.70,.88,1]; values=[.85,1.02,1.28,1.15,.82,.43,.14,.02]
    target=np.interp(t,knots,values)*housing_height
    src_w=np.interp(t,ts,widths); src_c=np.interp(t,ts,centers)
    sq=src_c+q*src_w/np.maximum(target,1)
    sd=t*end
    mx=(root[0]-sd*us[0]+sq*ns[0]).astype(np.float32)
    my=(root[1]-sd*us[1]+sq*ns[1]).astype(np.float32)
    sampled=cv2.remap(im,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    # Hide the root slightly inside the nozzle and fade the very end.
    def smooth(a,b,v):
        z=np.clip((v-a)/(b-a),0,1); return z*z*(3-2*z)
    # The outer plasma blends in more gradually than the hot core. This avoids
    # a bright, straight cut across the nozzle when the plume is wider than it.
    lateral=np.clip(abs(q)/(.48*housing_height),0,1)
    start=(-.12+.13*lateral**2)*housing_height
    opacity=smooth(start,start+.055*housing_height,d*length)*(1-smooth(.94,1,d))
    sampled *= opacity[:,:,None]
    a=np.clip(sampled[:,:,3:4],0,1)
    rgb=sampled[:,:,:3]/np.maximum(a,1e-6)
    out=Image.fromarray(np.uint8(np.clip(np.concatenate((rgb,a),axis=2)*255+.5,0,255)))
    # Sparse detached sparks accompany the painted plasma at the trailing end.
    sparks=Image.new("RGBA",size); pen=ImageDraw.Draw(sparks)
    rng=np.random.default_rng(1515 if kind=="normal" else 1516)
    for i in range(24):
        t0=float(rng.uniform(.53,.98))
        spread=float(rng.uniform(.15,.43))*(1-t0)**.4*housing_height
        side=spread*(-1 if i%2 else 1)
        center=np.array(nozzle)-U*(t0*length)+N*side
        long=float(rng.uniform(.012,.036))*housing_height*(1-.5*t0)
        wide=float(rng.uniform(.004,.012))*housing_height
        points=[center-U*long,center+N*wide,center+U*long*.4,center-N*wide]
        color=(105,225,255,170) if i%3==0 else (216,72,255,150)
        pen.polygon([tuple(p) for p in points],fill=color)
    sparks.alpha_composite(out)
    return sparks


def surface_image(surface):
    return Image.frombytes("RGBA", surface.get_size(), pygame.image.tobytes(surface,"RGBA"))


def project_height(alpha):
    ys,xs=np.nonzero(np.asarray(alpha)>128)
    if not len(xs): raise ValueError("No visible housing")
    p=xs*N[0]+ys*N[1]
    return float(np.percentile(p,99.8)-np.percentile(p,.2))


def mount_scene(width, magnification, housing, front_anchor, aft_anchor):
    size=(round(width*1.95),round(width*1.18))
    center=(round(width*1.18),round(width*.65))
    base,sockets,front=C.P.layers(12,width)
    rect=base.get_rect(center=center)
    base_im=surface_image(base); socket_im=surface_image(sockets); front_im=surface_image(front)
    canvas=Image.new("RGBA",size)
    canvas.alpha_composite(base_im,rect.topleft); canvas.alpha_composite(socket_im,rect.topleft)
    mx,my=C.P.hp(12,(620,555),center,width)
    # Exact V2 reference scale, then the requested factor about the insertion point.
    scale=(width*C.RATIOS[4]*C.FACTORS[11]*(1+.03*((15-1)%3))/(1020*.5))*magnification
    pos=(round(mx-front_anchor[0]*scale),round(my-front_anchor[1]*scale))
    nozzle=(pos[0]+aft_anchor[0]*scale,pos[1]+aft_anchor[1]*scale)
    body=housing.resize((max(1,round(housing.width*scale)),max(1,round(housing.height*scale))),Image.Resampling.LANCZOS)
    body_layer=Image.new("RGBA",size)
    body_layer.alpha_composite(body,pos)
    # V2 near-side hull occlusion and foreground armor, in hull coordinates.
    hull_layer=Image.new("RGBA",size); hull_layer.alpha_composite(base_im,rect.topleft)
    mask=Image.new("L",size); md=ImageDraw.Draw(mask)
    u=width/C.WIDTH; edge=mx-18*u
    md.polygon([(edge-.22*my,0),(size[0],0),(size[0],size[1]),
                (edge+.22*(size[1]-my),size[1])],fill=255)
    b0=my+.42*(0-mx)+34*u; b1=my+.42*(size[0]-mx)+34*u
    md.polygon([(0,b0),(size[0],b1),(size[0],size[1]),(0,size[1])],fill=255)
    hull_layer.putalpha(ImageChops.multiply(hull_layer.getchannel("A"),mask))
    front_layer=Image.new("RGBA",size); front_layer.alpha_composite(front_im,rect.topleft)
    visible=ImageChops.multiply(body_layer.getchannel("A"),ImageChops.invert(hull_layer.getchannel("A")))
    visible=ImageChops.multiply(visible,ImageChops.invert(front_layer.getchannel("A")))
    height=project_height(visible)
    gun_layer=Image.new("RGBA",size)
    gs=pygame.Surface(size,pygame.SRCALPHA); gun=C.gun_sprite(12,15,width)
    C.R._blit(gs,gun,C.P.hp(12,C.R.hull_meta(12)["anchors_px"]["main_cannon"],center,width))
    gun_layer=surface_image(gs)
    return canvas,body_layer,hull_layer,gun_layer,front_layer,nozzle,height


def composite(scene, fx=None):
    canvas,body,near,gun,front,_,_=scene
    out=canvas.copy()
    if fx is not None: out.alpha_composite(fx)
    for layer in (body,near,gun,front): out.alpha_composite(layer)
    return out


def background(size):
    import campaign_system
    path=campaign_system.planet_background_path(12,1,str(ROOT/"bg"))
    with Image.open(path) as src:
        bg=src.convert("RGB")
    scale=max(size[0]/bg.width,size[1]/bg.height)
    bg=bg.resize((round(bg.width*scale),round(bg.height*scale)),Image.Resampling.LANCZOS)
    x=(bg.width-size[0])//2; y=(bg.height-size[1])//2
    return bg.crop((x,y,x+size[0],y+size[1])).convert("RGBA"),str(path.relative_to(ROOT) if isinstance(path,Path) else Path(path).relative_to(ROOT))


def render_set(display_width, housing, front, aft, sources, on_background=False):
    # Render above target resolution, then downsample to the requested hull width.
    supersample=3 if display_width==160 else 2
    w=display_width*supersample
    previews={}; measurements=[]
    for factor in (1,1.25,1.5):
        scene=mount_scene(w,factor,housing,front,aft)
        size=scene[0].size; nozzle=scene[-2]; height=scene[-1]
        for state in ("off","normal","boost"):
            fx=None
            if state!="off":
                length=(.35 if state=="normal" else .42)*w/U[0]
                fx=plasma_layer(size,nozzle,length,height,state,sources[state])
                a=np.asarray(fx.getchannel("A"))
                yy,xx=np.nonzero(a>128)
                d=((nozzle[0]-xx)*U[0]+(nozzle[1]-yy)*U[1])/length
                q=(xx-nozzle[0])*N[0]+(yy-nozzle[1])*N[1]
                def span(lo,hi):
                    v=q[(d>=lo)&(d<hi)]
                    return float(np.percentile(v,99)-np.percentile(v,1)) if len(v) else 0.
                measurements.append(dict(hull_px=display_width,housing_scale=factor,state=state,
                    visible_housing_height_px=round(height/supersample,2),
                    root_width_ratio=round(span(.015,.055)/height,2),
                    max_width_ratio=round(max(span(t,t+.04) for t in np.arange(.06,.81,.04))/height,2),
                    projected_length_fraction=round((float(np.max(d))*length*U[0])/w,3)))
            art=composite(scene,fx)
            small=art.resize((round(size[0]/supersample),round(size[1]/supersample)),Image.Resampling.LANCZOS)
            if on_background:
                backdrop,bg_path=background((960,540))
                backdrop.alpha_composite(small,(480-round(display_width*1.18),270-round(display_width*.65)))
            else:
                backdrop=Image.new("RGBA",small.size,BG)
                backdrop.alpha_composite(small)
            final=backdrop.convert("RGB")
            previews[(factor,state)]=final
    return previews,measurements


def board(previews, width, tag, background=False):
    cell=next(iter(previews.values())).size
    left=110; top=36
    out=Image.new("RGB",(left+3*cell[0],top+3*cell[1]),BG[:3]); d=ImageDraw.Draw(out)
    for col,factor in enumerate((1,1.25,1.5)):
        d.text((left+col*cell[0]+8,8),f"{factor*100:.0f} % V2",font=BOLD,fill="white")
    for row,(state,title) in enumerate((("off","Ohne FX"),("normal","Normal"),("boost","Verstärkt"))):
        d.text((5,top+row*cell[1]+8),title,font=FONT,fill=(215,229,245))
        for col,factor in enumerate((1,1.25,1.5)):
            im=previews[(factor,state)]; out.paste(im,(left+col*cell[0],top+row*cell[1]))
            if background:
                im.save(OUT/f"R12_A15_{tag}_{int(factor*100)}_{state}.png")
    path=OUT/f"R12_A15_{tag}.png"; out.save(path); print(path.name,flush=True)
    if tag=="vergleich_420px":
        x=left+2*cell[0]; y=top+cell[1]
        previews[(1.5,"normal")].save(OUT/"detail_150_normal.png")


def main():
    cv2.setNumThreads(2)
    housing,front,aft=cut_housing()
    sources={k:source_plasma(k) for k in ("normal","boost")}
    metrics=[]
    for width in (160,420):
        previews,rows=render_set(width,housing,front,aft,sources)
        metrics.extend(rows); board(previews,width,f"vergleich_{width}px")
    previews,_=render_set(420,housing,front,aft,sources,on_background=True)
    board(previews,420,"kampfhintergrund_420px",background=True)
    (HERE/"measurements.json").write_text(json.dumps(metrics,indent=2),encoding="utf-8")
    pygame.quit()


if __name__=="__main__": main()
