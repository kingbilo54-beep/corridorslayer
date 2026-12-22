"""Build visual review GIFs; no runtime files are changed."""
from pathlib import Path
import importlib.util, json, math, os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT','1')
from PIL import Image,ImageDraw,ImageFont
from generate_energy import HERE,V2,OUT,W,H,N,FPS,PROFILES

VIS=V2/'visual'/'energy_extended'
BG=(15,20,30)
def font(size):
    try:return ImageFont.truetype('arialbd.ttf',size)
    except OSError:return ImageFont.load_default()
def title(im,xy,s,size=15):
    ImageDraw.Draw(im).text(xy,s,fill=(225,236,245),font=font(size))
def dark(im):
    bg=Image.new('RGBA',im.size,BG+(255,));bg.alpha_composite(im);return bg.convert('RGB')
def load_stage(n):
    p=OUT/f'A{n:02}'
    m=json.loads((p/'metadata.json').read_text(encoding='utf-8'))
    frames={}
    for profile in PROFILES:
        sheet=Image.open(p/f'{profile}.png').convert('RGBA')
        frames[profile]=[sheet.crop(((f%4)*W,(f//4)*H,(f%4+1)*W,(f//4+1)*H)) for f in range(N)]
    m.update(json.loads((V2/'layers'/f'A{n:02}'/'metadata.json').read_text(encoding='utf-8')))
    body=Image.open(HERE/'housing'/f'A{n:02}.png').convert('RGBA')
    return m,frames,body
def chosen(frames,f):
    # The dodge runs once per demonstration, then returns to normal.
    return (frames['normal'][f%N],frames['movement'][f%N],
            frames['dodge'][f-8] if 8<=f<24 else frames['normal'][(f-8)%N])
def full_fx(m,fx):
    out=Image.new('RGBA',tuple(m['canvas_px']))
    out.alpha_composite(fx,tuple(m['origin_in_v2_px']))
    return out
def gif_save(frames,path):
    # One shared palette avoids frame-to-frame colour flicker.
    sample=Image.new('RGB',(frames[0].width,frames[0].height*4))
    for j,k in enumerate((0,11,17,30)):sample.paste(frames[k],(0,j*frames[0].height))
    pal=sample.quantize(colors=256,method=Image.Quantize.MEDIANCUT)
    indexed=[im.quantize(palette=pal,dither=Image.Dither.NONE) for im in frames]
    durations=[40,40,40,50,40,40]*8
    indexed[0].save(path,save_all=True,append_images=indexed[1:],duration=durations,
                    loop=0,disposal=2,optimize=False)
def isolated(n):
    m,frames,body=load_stage(n)
    bb=body.getchannel('A').getbbox()
    for profile in PROFILES:
        for fx in frames[profile]:
            b=full_fx(m,fx).getchannel('A').getbbox()
            if b:bb=(min(bb[0],b[0]),min(bb[1],b[1]),max(bb[2],b[2]),max(bb[3],b[3]))
    bb=(max(0,bb[0]-9),max(0,bb[1]-9),min(body.width,bb[2]+9),min(body.height,bb[3]+9))
    scale=min(304/(bb[2]-bb[0]),173/(bb[3]-bb[1]))
    sz=(round((bb[2]-bb[0])*scale),round((bb[3]-bb[1])*scale))
    result=[]
    for f in range(48):
        board=Image.new('RGB',(960,210),BG)
        for j,(fx,label) in enumerate(zip(chosen(frames,f),('Normalbetrieb','Bewegung','Ausweichen · einmalig'))):
            im=full_fx(m,fx);im.alpha_composite(body)
            im=dark(im.crop(bb).resize(sz,Image.Resampling.LANCZOS))
            board.paste(im,(j*320+(320-sz[0])//2,33+(173-sz[1])//2))
            title(board,(j*320+10,7),f'A{n:02} · {label}')
        result.append(board)
    gif_save(result,VIS/f'A{n:02}_betriebsarten.gif')
def compositor():
    spec=importlib.util.spec_from_file_location('ship_preview',V2/'compose.py')
    c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
    return c
def mounted(n,h,k,c):
    m,frames,body=load_stage(n)
    original=c.oriented
    def body_only(a,hull,profile,f):
        front=m['front_px'];aft=m['aft_px']
        angle=math.degrees(math.atan2(front[1]-aft[1],front[0]-aft[0]))
        delta=c.AXES[hull-1]-angle
        rotated=body.rotate(-delta,resample=Image.Resampling.BICUBIC,expand=True)
        return rotated,c.rotate_point(front,body.size,rotated.size,delta),c.rotate_point(aft,body.size,rotated.size,delta),m
    center=(340,180);width=160;size=(600,360)
    c.oriented=body_only
    try:base=c.render(h,k,n,width=width,canvas_size=size,center=center)
    finally:c.oriented=original
    front=m['front_px'];aft=m['aft_px']
    delta=c.AXES[h-1]-math.degrees(math.atan2(front[1]-aft[1],front[0]-aft[0]))
    rot_size=body_only(n,h,'normal',0)[0].size
    p=c.rotate_point(front,body.size,rot_size,delta)
    geo=json.loads((V2/'geometry.json').read_text())[f'A{n:02}']
    scale=width*c.RATIOS[c.P.motif(n)-1]*c.FACTORS[h-1]*(1+.03*((n-1)%3))/(geo['bodyw']*.5)
    mx,my=c.P.hp(h,c.MOUNTS[h-1],center,width)
    xy=(round(mx-p[0]*scale),round(my-p[1]*scale))
    sz=(round(rot_size[0]*scale),round(rot_size[1]*scale))
    cache={}
    def placed(profile,idx):
        key=(profile,idx)
        if key not in cache:
            fx=full_fx(m,frames[profile][idx]).rotate(-delta,resample=Image.Resampling.BICUBIC,expand=True)
            fx=fx.resize(sz,Image.Resampling.LANCZOS)
            layer=Image.new('RGBA',size);layer.alpha_composite(fx,xy);layer.alpha_composite(base)
            cache[key]=dark(layer.crop((190,100,460,265)))
        return cache[key]
    result=[]
    for f in range(48):
        board=Image.new('RGB',(810,198),BG)
        keys=(('normal',f%N),('movement',f%N),('dodge',f-8) if 8<=f<24 else ('normal',(f-8)%N))
        for j,((prof,idx),label) in enumerate(zip(keys,('Normalbetrieb','Bewegung','Ausweichen · einmalig'))):
            board.paste(placed(prof,idx),(j*270,30))
            title(board,(j*270+5,6),f'R{h:02} / A{n:02} · {label}',13)
        result.append(board)
    gif_save(result,VIS/f'kampf_R{h:02}_A{n:02}.gif')
def main():
    VIS.mkdir(parents=True,exist_ok=True)
    for n in range(1,16):
        isolated(n);print(f'A{n:02} Vorschau fertig',flush=True)
    c=compositor()
    for h,k,n in ((1,1,2),(4,4,5),(8,9,8),(10,10,11),(12,15,15)):
        mounted(n,h,k,c);print(f'R{h:02} Kampf-Vorschau fertig',flush=True)
if __name__=='__main__':main()