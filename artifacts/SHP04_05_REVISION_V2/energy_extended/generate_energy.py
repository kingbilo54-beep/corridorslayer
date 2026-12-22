"""Render independent, advected plasma fields for the V2 engine review."""
from pathlib import Path
import json, math
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter

HERE=Path(__file__).resolve().parent
V2=HERE.parent
OUT=HERE/'sheets'
W,H=384,352
N,FPS=16,24
LENGTH=(130,145,165,175,205)
WIDTH=(7,8,17,8,18)
# Linear light colours, from cool ion to violet experimental plasma.
COLORS=((.17,.77,1.),(.19,.85,1.),(.38,.57,1.),(.24,.77,1.),(.70,.27,1.))
EDGE=((.08,.40,1.),(.18,.51,1.),(.70,.12,1.),(.54,.18,1.),(1.,.09,.58))
PROFILES=('normal','movement','dodge')

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)

def image_geometry(n):
    m=json.loads((V2/'layers'/f'A{n:02}'/'metadata.json').read_text(encoding='utf-8'))
    v=np.array(m['forward_unit'],dtype=np.float32)
    w=np.array([-v[1],v[0]],dtype=np.float32)
    roots=np.array(m['nozzles_px'],dtype=np.float32)
    fam=(n-1)//3
    L=LENGTH[fam]*(1+.045*((n-1)%3))*1.13
    margin=34 if fam in (1,3) else 56
    bounds=np.array([p-v*d+w*q for p in roots for d in (0,L) for q in (-margin,margin)])
    lo,hi=bounds.min(axis=0),bounds.max(axis=0)
    if np.any(hi-lo > np.array([W-8,H-8])):
        raise ValueError(f'A{n}: canvas too small: {hi-lo}')
    origin=np.floor((lo+hi-np.array([W,H]))/2).astype(int)
    return m,v,w,roots-origin,origin,fam

def noise_grid(seed):
    rng=np.random.default_rng(seed)
    arr=gaussian_filter(rng.normal(size=(64,128)).astype('float32'),1.1,mode='wrap')
    return (arr / max(float(arr.std()),1e-5)).astype('float32')

def sample_noise(grid,d,q,t,scale_d,scale_q,cycles,offset):
    # A periodic 2D field advects along the exhaust axis. Integer cycles
    # make t=0 and t=1 identical for continuous profiles.
    xx=(d/(scale_d*128)-t*cycles)*128
    yy=q/scale_q+offset
    return map_coordinates(grid,[yy,xx],order=1,mode='grid-wrap',prefilter=False)

def over(rgb,alpha,color,amount):
    amount=np.clip(amount,0,1)
    rgb += np.asarray(color,dtype='float32')[None,None,:]*amount[:,:,None]
    alpha += amount

class Stage:
    def __init__(self,n):
        self.n=n
        self.meta,self.v,self.w,self.roots,self.origin,self.fam=image_geometry(n)
        self.grid=noise_grid(7100+n)
        self.regions=[]
        rng=np.random.default_rng(5500+n)
        for j,root in enumerate(self.roots):
            # Work only in a compact region surrounding each nozzle.
            length=LENGTH[self.fam]*(1+.045*((n-1)%3))*1.13
            margin=34 if self.fam in (1,3) else 56
            pts=np.array([root-self.v*d+self.w*q for d in (0,length) for q in (-margin,margin)])
            lo=np.maximum(0,np.floor(pts.min(axis=0)-2).astype(int))
            hi=np.minimum([W,H],np.ceil(pts.max(axis=0)+3).astype(int))
            y,x=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]].astype('float32')
            dx=x-root[0];dy=y-root[1]
            d=-(dx*self.v[0]+dy*self.v[1]);q=dx*self.w[0]+dy*self.w[1]
            particles=rng.random((30 if self.fam>=2 else 16,4)).astype('float32')
            self.regions.append((tuple(lo),d,q,particles))

    def _field(self,profile,t):
        fam=self.fam
        rgb=np.zeros((H,W,3),dtype='float32')
        opacity=np.zeros((H,W),dtype='float32')
        normal=profile=='normal';dodge=profile=='dodge'
        strength=.70 if normal else 1.
        length=LENGTH[fam]*(1+.045*((self.n-1)%3))*(.72 if normal else 1.)
        width=WIDTH[fam]*(.80 if normal else 1.)
        if dodge:
            length *= 1.13
        for j,(lo,d,q,particles) in enumerate(self.regions):
            # Retarded time makes a dodge pulse travel from the nozzle to the tail.
            u=np.clip(d/length,0,1)
            envelope=(smooth(0,.19,t-u*.25)*(1-smooth(.48,.73,t-u*.25))) if dodge else np.ones_like(d)
            env=smooth(-4,3,d)*(1-smooth(.63,1,u))*envelope
            if dodge:
                env*=1.35
            phase=2*math.pi*t
            speed=1
            flow=2 if profile=="movement" else 1
            n1=sample_noise(self.grid,d,q,t,2.1,2.2,flow,7+j*13)
            n2=sample_noise(self.grid,d,q,t,.83,.94,flow*2,22+j*11)
            n3=sample_noise(self.grid,d,q,t,4.7,3.8,speed,41+j*7)
            # Turbulent edge and pulsating core are generated at every sample.
            bend=(.12 if fam<2 else .25)*width*u*np.sin(d*.065-phase*speed+j)
            qq=q-bend
            turb=(.64*n1+.25*n2+.11*n3)
            radius=width*(.62+.48*np.sin(np.pi*u))*(1-.63*u)
            edge_r=np.maximum(1.,radius*(1+.29*turb))
            haze=np.exp(-.5*(qq/(edge_r*1.65))**2)*env*.24*strength
            layer_rgb=np.zeros((*d.shape,3),dtype='float32')
            layer_a=np.zeros(d.shape,dtype='float32')
            over(layer_rgb,layer_a,EDGE[fam],haze)
            body=np.exp(-.5*(qq/edge_r)**4)*env*np.clip(.42+.13*turb,0,.78)
            over(layer_rgb,layer_a,COLORS[fam],body)
            # Travelling energy packets, with a second harmonic for the core.
            pulse=.62+.24*np.cos(d*.072-phase*speed*2)+.14*np.cos(d*.127-phase*speed*3)
            core=np.exp(-.5*(qq/np.maximum(1.,edge_r*.24))**2)*env*pulse*.9
            over(layer_rgb,layer_a,(.72,.97,1.),core)
            strands=(2,2,5,3,6)[fam]
            for s in range(strands):
                a=d/(13+2.6*s)-phase*speed+s*2*math.pi/strands+j
                spread=radius*(.53+.25*np.sin(d*.026-phase*speed))
                curve=spread*np.sin(a)+(.23*radius*n1 if fam==2 else .08*radius*n2)
                stripe=np.exp(-.5*((qq-curve)/(1.0 if fam<2 else 1.25))**2)
                stripe*=env*(.54+.23*np.cos(a+d*.07))
                color=(.52,.92,1.) if s%2==0 else EDGE[fam]
                over(layer_rgb,layer_a,color,stripe)
            if fam>=2:
                # Fine, evolving ridges create turbulent edges, rather than a scaled image.
                ridges=np.exp(-((np.abs(qq)-edge_r*(.85+.22*n1))/1.4)**2)
                over(layer_rgb,layer_a,EDGE[fam],ridges*env*.29)
            x0,y0=lo;hh,ww=d.shape
            rgb[y0:y0+hh,x0:x0+ww]+=layer_rgb
            opacity[y0:y0+hh,x0:x0+ww]+=layer_a
            # Individual particles move outwards, fading at birth and death.
            for seed,spread,velocity,heat in particles:
                age=(float(seed)+t*(1 if normal or dodge or velocity<.35 else 2))%1
                dist=8+age*length*1.02
                side=(float(spread)-.5)*width*(.7+age*3.1)
                side+=math.sin(age*7+float(velocity)*6)*width*.20
                pos=self.roots[j]-self.v*dist+self.w*side
                gain=math.sin(math.pi*age)**2*(.55 if fam<2 else .8)
                if dodge:
                    rt=t-age*.25
                    gain*=float(smooth(0,.19,rt)*(1-smooth(.48,.73,rt)))
                px,py=float(pos[0]),float(pos[1])
                xa=max(0,int(px)-5);xb=min(W,int(px)+6)
                ya=max(0,int(py)-5);yb=min(H,int(py)+6)
                if xa>=xb or ya>=yb:continue
                yy,xx=np.mgrid[ya:yb,xa:xb].astype('float32')
                dx=xx-px;dy=yy-py
                along=dx*self.v[0]+dy*self.v[1];across=dx*self.w[0]+dy*self.w[1]
                a=np.exp(-.5*((along/(1.3+float(heat)*1.5))**2+(across/.75)**2))*gain
                rgb[ya:yb,xa:xb]+=np.array((.40,.88,1.) if heat>.4 else EDGE[fam])*a[:,:,None]
                opacity[ya:yb,xa:xb]+=a
        # Tone map emissive energy to straight-alpha PNG.
        peak=rgb.max(axis=2)
        color=rgb/np.maximum(peak[:,:,None],1e-6)
        brightness=1-np.exp(-peak*2.7)
        alpha=np.clip((1-np.exp(-opacity*1.7))*brightness,0,1)
        rgba=np.concatenate([color,alpha[:,:,None]],axis=2)
        rgba=np.uint8(np.clip(rgba*255+.5,0,255))
        rgba[rgba[:,:,3]<2]=0
        return Image.fromarray(rgba)

    def frame(self,profile,t):
        if profile=='dodge':
            # Keep the normal exhaust continuous underneath the one-shot impulse.
            base=self._field('normal',t*(N-1)/N)
            return Image.alpha_composite(base,self._field('dodge',t))
        return self._field(profile,t)
    def save(self):
        folder=OUT/f'A{self.n:02}';folder.mkdir(parents=True,exist_ok=True)
        meta={'stage':self.n,'canvas_px':[928,672],'frame_px':[W,H],'frames':N,'columns':4,'rows':4,'fps':FPS,
              'dodge_has_normal_baseline':True,'origin_in_v2_px':self.origin.tolist(),'nozzles_in_frame_px':self.roots.tolist(),
              'exhaust_unit':(-self.v).tolist(),'body':'../../../layers/A%02d/body.png'%self.n,'preview_housing':'../../housing/A%02d.png'%self.n,
              'profiles':{},'mobile':{'frame_px':[W//2,H//2],'scale':.5}}
        for profile in PROFILES:
            sheet=Image.new('RGBA',(W*4,H*4))
            mobile=Image.new('RGBA',(W*2,H*2))
            for f in range(N):
                frame=self.frame(profile,f/(N-1) if profile=='dodge' else f/N)
                sheet.paste(frame,((f%4)*W,(f//4)*H))
                small=frame.resize((W//2,H//2),Image.Resampling.LANCZOS)
                mobile.paste(small,((f%4)*(W//2),(f//4)*(H//2)))
            sheet.save(folder/f'{profile}.png',compress_level=4)
            mobile.save(folder/f'{profile}_mobile.png',compress_level=4)
            meta['profiles'][profile]={'sheet':f'{profile}.png','mobile_sheet':f'{profile}_mobile.png',
                                      'playback':'once' if profile=='dodge' else 'loop'}
        (folder/'metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
        print(f'A{self.n:02} fertig',flush=True)

if __name__=='__main__':
    import sys
    for n in (list(map(int,sys.argv[1:])) or range(1,16)):
        Stage(n).save()