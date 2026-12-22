"""Build isolated SHP-04/05 review assets from ImageGen key art. No game files are modified."""
from pathlib import Path
import math, json, os, importlib.util
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import find_peaks
from scipy.ndimage import gaussian_filter1d
cv2.setNumThreads(2)
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'SHP04_05_REVISION_V2'
STAGES={5:(4,4,0.43,(.13,.17,.20)),11:(10,10,.18,(.19,.235,.28)),15:(12,15,.18,(.225,.28,.33))}
PROFILES=('normal','movement','dodge')
N=16
def unit(a):
    a=np.asarray(a,dtype=float);return a/np.linalg.norm(a)
def ease(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def rgba(a):
    a=np.clip(a,0,1)
    rgb=a[...,:3]/np.maximum(a[...,3:4],1e-6)
    return Image.fromarray(np.uint8(np.clip(np.concatenate((rgb,a[...,3:4]),axis=2)*255+.5,0,255)),'RGBA')
def prem(im):
    a=np.asarray(im.convert('RGBA'),dtype=np.float32)/255
    a[...,:3]*=a[...,3:4];return a
def over(dst,src):
    return src+dst*(1-src[...,3:4])
def stage_meta(n):
    return json.loads((OLD/'layers'/f'A{n:02}'/'metadata.json').read_text())
def geometry(n):
    # Reference render's native coordinates and projected hull width.
    import sys
    sys.path.insert(0,str(HERE.parent.parent))
    c=compositor()
    h,k,slope,fractions=STAGES[n]
    m=stage_meta(n);v=unit(m['forward_unit']);u=-v;w=np.array([-u[1],u[0]])
    roots=np.array(sorted(m['nozzles_px'],key=lambda p:p[1]))
    scale_per_width=c.RATIOS[c.P.motif(n)-1]*c.FACTORS[h-1]*(1+.03*((n-1)%3))/(c.GEO[f'A{n:02}']['bodyw']*.5)
    lengths=[f/scale_per_width/v[0] for f in fractions]
    margin=(max(lengths)*.34 if len(roots)==1 else
            abs(np.dot(roots[1]-roots[0],w))*1.65)
    pts=[p+u*d+w*q for p in roots for d in (-8,max(lengths)*1.30) for q in (-margin,margin)]
    lo=(np.floor((np.min(pts,axis=0)-16)/20)*20).astype(int)
    hi=(np.ceil((np.max(pts,axis=0)+16)/20)*20).astype(int)
    return m,roots,u,w,lengths,margin,lo,hi,scale_per_width
def compositor():
    spec=importlib.util.spec_from_file_location('ship_preview',OLD/'compose.py')
    c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c);return c
def keyframes(n,profile,geo):
    m,roots,u,w,lengths,margin,lo,hi,_=geo
    slope=STAGES[n][2];length=lengths[PROFILES.index(profile)]
    st=unit([1,slope]);su=-st;sw=np.array([-su[1],su[0]])
    # Source coordinate perpendicular is downward; choose the same sign as the target.
    # Both perpendiculars follow the exhaust direction.
    im=np.asarray(Image.open(HERE/'sources'/f'A{n:02}_{profile}.png').convert('RGBA'))
    hh,ww=im.shape[:2];hh//=2;ww//=2
    yy,xx=np.mgrid[:hi[1]-lo[1],:hi[0]-lo[0]].astype(np.float32)
    dx=xx+lo[0];dy=yy+lo[1];keys=[];measure=[]
    for j in range(4):
        b=im[(j//2)*hh:(j//2+1)*hh,(j%2)*ww:(j%2+1)*ww].copy()
        r,g,bl,al=np.moveaxis(b,-1,0)
        white=(r>155)&(g>190)&(bl>210)&(al>140)
        xs=np.nonzero(white)[1]
        q=int(np.quantile(xs,.995))
        hist=gaussian_filter1d(white[:,max(0,q-35):q+1].sum(axis=1).astype(float),3)
        peaks,_=find_peaks(hist,distance=48,prominence=max(2,hist.max()*.10))
        peaks=sorted(sorted(peaks,key=lambda y:hist[y],reverse=True)[:len(roots)])
        if len(peaks)!=len(roots):
            raise ValueError(f'A{n:02} {profile} key {j}: expected {len(roots)} roots, got {peaks}')
        sy,sx=np.mgrid[:hh,:ww].astype(np.float32)
        srcq=sx*sw[0]+sy*sw[1]
        sr=[]
        for peak in peaks:
            mask=white & (abs(sy-peak)<34) & (sx>q-95)
            px=float(np.quantile(sx[mask],.997))
            near=mask & (sx>px-22)
            py=float(np.mean(sy[near]));sr.append(np.array([px,py]))
        qcent=np.array([p@sw for p in sr])
        # sw points upward for exhaust-to-left; match root order using nearest distances.
        qdist=np.abs(srcq[None,...]-qcent[:,None,None])
        owner=np.argmin(qdist,axis=0)
        edge=np.minimum.reduce([sx,sy,ww-1-sx,hh-1-sy])
        a=b.astype(np.float32)/255
        a[...,3]*=ease(0,14,edge)
        a[...,:3]*=a[...,3:4]
        dst=np.zeros((*xx.shape,4),dtype=np.float32)
        for i,(srcroot,target) in enumerate(zip(sr,roots)):
            sdist=(sx-srcroot[0])*su[0]+(sy-srcroot[1])*su[1]
            sq=(sx-srcroot[0])*sw[0]+(sy-srcroot[1])*sw[1]
            permitted=(owner==i)
            useful=permitted & (al>105) & (sdist>25)
            if not np.any(useful):raise ValueError('Empty plume')
            src_len=float(np.quantile(sdist[useful],.99))
            sl=length/max(60,src_len)
            if len(roots)>1:
                k=1 if i==0 else i-1
                transverse=abs(float((target-roots[k])@w))/max(1,abs(qcent[i]-qcent[k])) * (1.55 if n==11 else 1.22)
            else:
                transverse=sl*1.10
            src=a.copy()
            if len(roots)>1:
                # A soft boundary keeps adjacent painted plumes separate.
                other=np.min(np.delete(qdist,i,axis=0),axis=0)
                src*=ease(0,12,other-qdist[i])[...,None]
            dd=(dx-target[0])*u[0]+(dy-target[1])*u[1]
            qq=(dx-target[0])*w[0]+(dy-target[1])*w[1]
            mx=(srcroot[0]+su[0]*dd/sl+sw[0]*qq/transverse).astype(np.float32)
            my=(srcroot[1]+su[1]*dd/sl+sw[1]*qq/transverse).astype(np.float32)
            placed=cv2.remap(src,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
            placed*=ease(-4,3,dd)[...,None]
            dst=over(dst,placed)
        keys.append(dst)
        measure.append({'source_roots_px':[p.tolist() for p in sr]})
    return keys,measure
def flow(a,b):
    def grey(x):
        return np.uint8(np.clip((x[...,0]*.23+x[...,1]*.55+x[...,2]*.22)*255,0,255))
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    return dis.calc(grey(a),grey(b),None)
def interpolate(keys,once):
    h,w=keys[0].shape[:2]
    yy,xx=np.mgrid[:h,:w].astype(np.float32)
    pairs=[(i,i+1) for i in range(3)] if once else [(i,(i+1)%4) for i in range(4)]
    flows=[(flow(keys[a],keys[b]),flow(keys[b],keys[a])) for a,b in pairs]
    out=[]
    for f in range(N):
        t=f/(N-1)*3 if once else f/N*4
        seg=min(int(t),len(pairs)-1);frac=t-seg
        ia,ib=pairs[seg]
        if frac<1e-6:out.append(rgba(keys[ia]));continue
        if frac>1-1e-6:out.append(rgba(keys[ib]));continue
        ab,ba=flows[seg]
        a=cv2.remap(keys[ia],xx-frac*ab[...,0],yy-frac*ab[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        b=cv2.remap(keys[ib],xx-(1-frac)*ba[...,0],yy-(1-frac)*ba[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        out.append(rgba(a*(1-frac)+b*frac))
    return out
def build_stage(n):
    geo=geometry(n);m,roots,u,w,lengths,margin,lo,hi,scale=geo
    folder=HERE/'sheets'/f'A{n:02}';folder.mkdir(exist_ok=True,parents=True)
    data={'stage':n,'frame_px':((hi-lo)//2).tolist(),'native_frame_px':(hi-lo).tolist(),
          'origin_in_v2_px':lo.tolist(),'pixels_per_v2_pixel':0.5,
          'nozzles_in_frame_px':((roots-lo)*0.5).tolist(),'frames':16,'columns':4,'rows':4,'fps':24,
          'mobile_frame_px':((hi-lo)//4).tolist(),'mobile_pixels_per_v2_pixel':0.25,
          'source':'ImageGen, 4 painted key poses per mode; intermediate frames use optical-flow interpolation',
          'normal_target_hull_width_fraction':STAGES[n][3][0],
          'profiles':{},'source_registration':{}}
    frames={};native_normal=None
    for profile in PROFILES:
        keys,measure=keyframes(n,profile,geo)
        seq=interpolate(keys,profile=='dodge')
        if profile=='normal':native_normal=seq
        if profile=='dodge':
            # The one-shot begins and ends on the normal cycle.
            for f in range(N):
                t=float(ease(0,4,min(f,N-1-f)))
                if t<1:
                    seq[f]=rgba(prem(native_normal[f])*(1-t)+prem(seq[f])*t)
        cw,ch=map(int,(hi-lo)//2);sheet=Image.new('RGBA',(cw*4,ch*4))
        mobile=Image.new('RGBA',(cw*2,ch*2));smallseq=[]
        for f,im in enumerate(seq):
            small=im.convert('RGBa').resize((cw,ch),Image.Resampling.LANCZOS).convert('RGBA')
            smallseq.append(small);sheet.paste(small,((f%4)*cw,(f//4)*ch))
            tiny=small.convert('RGBa').resize((cw//2,ch//2),Image.Resampling.LANCZOS).convert('RGBA')
            mobile.paste(tiny,((f%4)*(cw//2),(f//4)*(ch//2)))
        frames[profile]=smallseq
        sheet.save(folder/f'{profile}.png',compress_level=4)
        mobile.save(folder/f'{profile}_mobile.png',compress_level=4)
        data['profiles'][profile]={'sheet':f'{profile}.png','mobile_sheet':f'{profile}_mobile.png',
                                   'playback':'once' if profile=='dodge' else 'loop'}
        data['source_registration'][profile]=measure
    (folder/'metadata.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    return geo,frames
def base_and_mapping(n,c,geo,width,size):
    m=geo[0];h,k,*_=STAGES[n]
    body=Image.open(OLD/'energy_extended'/'housing'/f'A{n:02}.png').convert('RGBA')
    front=m['front_px'];aft=m['aft_px']
    delta=c.AXES[h-1]-math.degrees(math.atan2(front[1]-aft[1],front[0]-aft[0]))
    center=(round(size[0]*.62),round(size[1]*.53))
    old=c.oriented
    def body_only(a,hull,profile,f):
        rot=body.rotate(-delta,resample=Image.Resampling.BICUBIC,expand=True)
        return rot,c.rotate_point(front,body.size,rot.size,delta),c.rotate_point(aft,body.size,rot.size,delta),m
    c.oriented=body_only
    try: base=c.render(h,k,n,width=width,canvas_size=size,center=center)
    finally:c.oriented=old
    mx,my=c.P.hp(h,c.MOUNTS[h-1],center,width)
    scale=width*geo[-1];a=math.radians(delta);co=math.cos(a);si=math.sin(a)
    def place(fx,origin,source_scale=1):
        # Inverse of the same rotation, scale and mounting transform used by compose.py.
        tx=front[0]-origin[0]-(co*mx+si*my)/scale
        ty=front[1]-origin[1]-(-si*mx+co*my)/scale
        coeff=tuple(v*source_scale for v in (co/scale,si/scale,tx,-si/scale,co/scale,ty))
        # Pillow's premultiplied mode avoids dark fringes during resampling.
        return fx.convert('RGBa').transform(size,Image.Transform.AFFINE,coeff,Image.Resampling.BICUBIC).convert('RGBA')
    return base,place,center
BG=(15,20,30)
def font(n):
    try:return ImageFont.truetype('arialbd.ttf',n)
    except OSError:return ImageFont.load_default()
def dark(im):
    bg=Image.new('RGBA',im.size,BG+(255,));bg.alpha_composite(im);return bg.convert('RGB')
def gif(frames,path):
    # A shared palette keeps luminous colours stable between frames.
    sample=Image.new('RGB',(frames[0].width,frames[0].height*4))
    for j,k in enumerate((0,8,16,24)):sample.paste(frames[k],(0,j*frames[0].height))
    pal=sample.quantize(colors=256,method=Image.Quantize.MEDIANCUT)
    indexed=[im.quantize(palette=pal,dither=Image.Dither.NONE) for im in frames]
    durations=[40,40,40,50,40]*7
    indexed[0].save(path,save_all=True,append_images=indexed[1:],duration=durations[:len(indexed)],loop=0,disposal=2,optimize=False)
def preview(n,c,geo,frames,width,label):
    h,k,*_=STAGES[n];cw=round(width*1.70);ch=round(width*.89)
    size=(cw,ch)
    base,place,center=base_and_mapping(n,c,geo,width,size)
    # Cache only the 16 frames of each mode for this one preview.
    new={};proc={};v2={}
    om=json.loads((OLD/'energy_extended'/'sheets'/f'A{n:02}'/'metadata.json').read_text())
    for profile in PROFILES:
        new[profile]=[]
        for fx in frames[profile]:
            im=place(fx,geo[6],0.5);im.alpha_composite(base);new[profile].append(dark(im))
        sheet=Image.open(OLD/'energy_extended'/'sheets'/f'A{n:02}'/f'{profile}.png').convert('RGBA')
        fw,fh=om['frame_px'];proc[profile]=[]
        for f in range(16):
            fx=sheet.crop(((f%4)*fw,(f//4)*fh,(f%4+1)*fw,(f//4+1)*fh))
            im=place(fx,om['origin_in_v2_px']);im.alpha_composite(base);proc[profile].append(dark(im))
        v2[profile]=[dark(c.render(h,k,n,frame=f,profile=profile,width=width,canvas_size=size,center=center)) for f in range(8)]
    versions=(v2,proc,new);modes=('Normalbetrieb','Bewegung','Ausweichen')
    captions=('V2 · ImageGen','V3 · prozedural','Neu · ImageGen')
    top=32;left=max(115,round(width*.44));row=ch+5
    boards=[]
    for f in range(32):
        board=Image.new('RGB',(left+3*cw,top+3*row),BG)
        d=ImageDraw.Draw(board);fs=max(12,round(width*.043))
        for j,mode in enumerate(modes):
            d.text((left+j*cw+7,7),mode,fill=(225,236,245),font=font(fs))
        for rowidx,(version,caption) in enumerate(zip(versions,captions)):
            y=top+rowidx*row
            d.text((5,y+7),caption,fill=(204,219,237),font=font(max(10,round(width*.032))))
            for col,profile in enumerate(PROFILES):
                if profile=='dodge':
                    pp='dodge' if 8<=f<24 else 'normal'
                    idx=f-8 if pp=='dodge' else ((f-8)%16 if f<8 else (f-24)%16)
                else:pp=profile;idx=f%16
                seq=version[pp];board.paste(seq[idx%len(seq)],(left+col*cw,y))
        boards.append(board)
    dest=HERE/'visual'/f'R{h:02}_A{n:02}_{label}.gif'
    gif(boards,dest)
    boards[12].save(dest.with_suffix('.png'))
    print('Preview',dest.name,flush=True)
def main():
    c=compositor()
    for n in STAGES:
        geo,frames=build_stage(n)
        for width,label in ((160,'kampf'),(420,'werft')):
            preview(n,c,geo,frames,width,label)
        print(f'A{n:02} abgeschlossen',flush=True)
if __name__=='__main__':main()


