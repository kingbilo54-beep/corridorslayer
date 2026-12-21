"""Build preview-only, temporally advected exhaust sheets from generated art."""
from pathlib import Path
import json, math
import numpy as np
from PIL import Image, ImageChops
from scipy.ndimage import map_coordinates
OUT=Path(__file__).resolve().parent
GEO=json.loads((OUT/"geometry.json").read_text())
PAD=80
PROFILES={"normal":(.58, .80),"movement":(1.,1.),"dodge":(2.2,1.13)}
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
def source(n):
 im=Image.open(OUT/"sources"/f"A{n:02}.png").convert("RGBA").resize((768,512),Image.Resampling.LANCZOS)
 ar=np.array(im)
 ar[:,:,3][ar[:,:,3]<10]=0
 # Softly remove any glow touching the source boundary.
 yy,xx=np.mgrid[:512,:768]
 edge=np.minimum.reduce([xx,yy,767-xx,511-yy])
 ar[:,:,3]=(ar[:,:,3]*smooth(0,8,edge)).astype("uint8")
 out=Image.new("RGBA",(928,672));out.paste(Image.fromarray(ar),(PAD,PAD))
 return out
def fit_plume(ar,a,v,n):
 # Fit the luminous plume center in the generated image. Only the exhaust
 # is reoriented; the generated perspective housing remains untouched.
 nv=np.array([-v[1],v[0]])
 yy,xx=np.mgrid[:ar.shape[0],:ar.shape[1]].astype(np.float32)
 d=-((xx-a[0])*v[0]+(yy-a[1])*v[1])
 q=(xx-a[0])*nv[0]+(yy-a[1])*nv[1]
 weight=ar[:,:,3]*(ar[:,:,:3].max(axis=2)-ar[:,:,:3].min(axis=2))*ar[:,:,:3].max(axis=2)
 family=(n-1)//3
 count=2 if family==1 else 4 if family==3 else 1
 spacing=72 if count==2 else 58 if count==4 else 0
 fits=[];centers=[]
 for j in range(count):
  off=(j-(count-1)/2)*spacing
  pts=[]
  for dist in range(50,161,15):
   mask=(abs(d-dist)<5)&(abs(q-off)<(spacing*.46 if count>1 else 65))
   w=weight[mask]
   if w.sum()>1:pts.append((dist,float((q[mask]*w).sum()/w.sum())-off))
  if len(pts)>=4:
   k,b=np.polyfit(*np.array(pts).T,1);fits.append((float(k),float(b)))
   centers.append(float(off+np.clip(b,-35,35)))
  else:centers.append(float(off))
 if not fits:return 0.,0.,centers
 k,b=np.median(fits,axis=0)
 return float(np.clip(k,-.22,.22)),float(np.clip(b,-35,35)),centers
def build(n):
 geo=GEO[f"A{n:02}"]
 front=np.array(geo["front"],dtype=float)*.5+PAD
 aft0=np.array(geo["aft"],dtype=float)*.5+PAD
 v0=(front-aft0);v0/=np.linalg.norm(v0)
 im=source(n); ar=np.array(im).astype(np.float32)/255
 k,b,nozzle_offsets=fit_plume(ar,aft0,v0,n)
 nv0=np.array([-v0[1],v0[0]])
 aft=aft0+nv0*b
 v=(front-aft);v/=np.linalg.norm(v)
 normal=np.array([-v[1],v[0]])
 src_dir=-v0+k*nv0
 delta=math.atan2(-v[1],-v[0])-math.atan2(src_dir[1],src_dir[0])
 delta=(delta+math.pi)%(2*math.pi)-math.pi
 hh,ww=ar.shape[:2]
 yy,xx=np.mgrid[:hh,:ww].astype(np.float32)
 dist=-((xx-aft[0])*v[0]+(yy-aft[1])*v[1])
 body=ar.copy();body[:,:,3]*=(dist<=25)
 folder=OUT/"layers"/f"A{n:02}";folder.mkdir(parents=True,exist_ok=True)
 Image.fromarray(np.uint8(np.clip(body*255,0,255))).save(folder/"body.png")
 fx0=ar.copy();fx0[:,:,3]*=(dist>25)
 bbox=Image.fromarray(np.uint8(np.clip(fx0[:,:,3]*255,0,255))).getbbox()
 if not bbox: raise ValueError(f"No exhaust A{n}")
 x0,y0,x1,y1=bbox
 x0=max(0,x0-55);y0=max(0,y0-55);x1=min(ww,x1+55);y1=min(hh,y1+55)
 # Additional room at the trailing edge for particles.
 x0=max(0,x0-20);y0=max(0,y0-20)
 box=(x0,y0,x1,y1)
 y,x=np.mgrid[y0:y1,x0:x1].astype(np.float32)
 d=dist[y0:y1,x0:x1]
 q=(x-aft[0])*normal[0]+(y-aft[1])*normal[1]
 prem=ar.copy();prem[:,:,:3]*=prem[:,:,3:4]
 family=(n-1)//3
 tail_values=dist[(ar[:,:,3]>.30)&(dist>30)]
 tail_length=max(70.,float(np.percentile(tail_values,99.5)))
 streams=2 if family==1 else 4 if family==3 else 1
 spacing=72 if streams==2 else 58 if streams==4 else 0
 offsets=[(i-(streams-1)/2)*spacing for i in range(streams)]
 rng=np.random.default_rng(1400+n)
 particles=[(float(rng.random()),float(rng.normal(0,1)),float(rng.random())) for _ in range(24 if family>=2 else 12)]
 manifest={"source":f"sources/A{n:02}.png","canvas_px":[ww,hh],"source_scale":.5,"source_offset_px":[PAD,PAD],
           "front_px":front.tolist(),"aft_px":aft.tolist(),"forward_unit":v.tolist(),"fx_box_px":list(box),
           "frames":8,"columns":4,"rows":2,"fps":12,"profiles":{},
           "nozzles_px":[(aft0+nv0*q).tolist() for q in nozzle_offsets],
           "plume_alignment":{"source_slope":k,"source_offset_px":b,"rotation_degrees":math.degrees(delta)}}
 for profile,(strength,length) in PROFILES.items():
  frames=[]
  for f in range(8):
   phase=2*math.pi*f/8
   active=smooth(25,90,d)
   amp=(5 if family<2 else 11 if family==2 else 7 if family==3 else 9)*strength
   bend=amp*active*np.sin(d/(34 if family!=4 else 25)*1.0-phase)
   surge=3.0*strength*active*np.sin(d/27-phase)
   sx=x+normal[0]*bend+v[0]*surge
   sy=y+normal[1]*bend+v[1]*surge
   # Rotate the generated energy texture onto the housing axis, easing the
   # correction in at the nozzle so the metal and root remain stationary.
   turn=delta*smooth(25,70,d)
   dx=sx-aft[0];dy=sy-aft[1]
   sx=aft[0]+np.cos(turn)*dx+np.sin(turn)*dy
   sy=aft[1]-np.sin(turn)*dx+np.cos(turn)*dy
   sample=np.stack([map_coordinates(prem[:,:,c],[sy,sx],order=1,mode="constant",cval=0) for c in range(4)],axis=2)
   sample*= (d>25)[:,:,None]
   # Distinct operating regimes retain the fixed nozzle while changing the
   # travelling structure and the length of the visible energy stream.
   tail=1-smooth(tail_length*length*.77,tail_length*length,d)
   sample*=tail[:,:,None]
   # Narrow travelling filaments and a pulse travel away from each nozzle.
   for j,offset in enumerate(offsets):
    ox=aft[0]+normal[0]*offset;oy=aft[1]+normal[1]*offset
    sd=-((x-ox)*v[0]+(y-oy)*v[1])
    sq=(x-ox)*normal[0]+(y-oy)*normal[1]
    L=tail_length*length
    env=smooth(22,45,sd)*(1-smooth(L*.70,L,sd))
    count=2 if family<2 else 4 if family==2 else 2 if family==3 else 5
    for strand in range(count):
     angle=sd/(13+2*strand)-phase+strand*2*math.pi/count
     spread=(3+sd*(.025 if family<2 else .045 if family==2 else .018 if family==4 else .026))
     curve=spread*np.sin(angle)
     line=np.exp(-((sq-curve)/(1.1 if family<2 else 1.5))**2)*env
     pulse=.55+.45*np.cos(sd/17-phase)
     a=np.clip(line*(.20 if family<2 else .28)*strength*pulse,0,.7)
     color=np.array([.40,.97,1.] if strand%2==0 else [.83,.20,1.],dtype=np.float32)
     sample[:,:,:3]+=color[None,None,:]*a[:,:,None]*(1-sample[:,:,3:4])
     sample[:,:,3]+=a*(1-sample[:,:,3])
    if profile=="dodge":
     pulsepos=((f/8+.15)%1)*L
     pulse=np.exp(-((sd-pulsepos)/15)**2)*np.exp(-(sq/12)**2)*env*.80
     sample[:,:,:3]+=np.array([.65,.96,1.])[None,None,:]*pulse[:,:,None]*(1-sample[:,:,3:4])
     sample[:,:,3]+=pulse*(1-sample[:,:,3])
    if family==4:
     core=np.exp(-(sq/2.5)**2)*env*(.40+.25*np.cos(sd/18-phase))
     sample[:,:,:3]+=np.array([.70,1.,1.])[None,None,:]*core[:,:,None]*(1-sample[:,:,3:4])
     sample[:,:,3]+=core*(1-sample[:,:,3])
    for seed,spread,weight in particles:
     age=(seed+f/8)%1
     pd=28+age*(L-28)
     pq=spread*(3+age*(9 if family!=2 else 17))
     a=np.exp(-((sd-pd)/3.0)**2-((sq-pq)/1.25)**2)*math.sin(math.pi*age)*.42*strength
     a=np.clip(a,0,.75)
     sample[:,:,:3]+=np.array([.38,.88,1.])[None,None,:]*a[:,:,None]*(1-sample[:,:,3:4])
     sample[:,:,3]+=a*(1-sample[:,:,3])
   sample*= (d>25)[:,:,None]
   alpha=sample[:,:,3:4]
   sample[:,:,:3]=np.divide(sample[:,:,:3],alpha,out=np.zeros_like(sample[:,:,:3]),where=alpha>1e-6)
   frame=Image.fromarray(np.uint8(np.clip(sample*255,0,255)))
   frames.append(frame)
  sw,sh=frames[0].size
  sheet=Image.new("RGBA",(sw*4,sh*2))
  for f,frame in enumerate(frames):sheet.paste(frame,((f%4)*sw,(f//4)*sh))
  sheet.save(folder/f"{profile}.png",compress_level=4)
  manifest["profiles"][profile]={"sheet":f"{profile}.png","cell_px":[sw,sh]}
 (folder/"metadata.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
 return manifest
if __name__=="__main__":
 for n in range(1,16):
  build(n);print(f"A{n:02} completed",flush=True)
