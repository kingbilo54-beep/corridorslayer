"""Remove residual V2 exhaust from the preview copy, retaining housing pixels."""
from pathlib import Path
import json
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import map_coordinates, minimum_filter1d, median_filter
HERE=Path(__file__).resolve().parent
V2=HERE.parent
OUT=HERE/'housing'
def isolate(n):
    m=json.loads((V2/'layers'/f'A{n:02}'/'metadata.json').read_text(encoding='utf-8'))
    b=Image.open(V2/'layers'/f'A{n:02}'/'body.png').convert('RGBA')
    ar=np.array(b);v=np.array(m['forward_unit']);w=np.array([-v[1],v[0]])
    root=np.array(m['nozzles_px']).mean(axis=0)
    from scipy.ndimage import uniform_filter, median_filter
    r,g,bl=ar[:,:,:3].astype('float32').transpose(2,0,1)
    peak=np.maximum.reduce([r,g,bl]);low=np.minimum.reduce([r,g,bl])
    # Locate the outside edge of neutral metal in the projected nozzle section.
    # This masks old exhaust only; all surviving housing pixels retain their RGB.
    neutral=(ar[:,:,3]>100)&(peak>25)&(peak<205)&((peak-low)<peak*.26)
    q=np.arange(-400,401,dtype='float32')
    u=np.arange(-29,32,dtype='float32')
    qq,uu=np.meshgrid(q,u,indexing='ij')
    xx=root[0]+v[0]*uu+w[0]*qq;yy=root[1]+v[1]*uu+w[1]*qq
    hits=map_coordinates(neutral.astype('float32'),[yy,xx],order=1,mode='constant',cval=0)
    score=uniform_filter(hits,size=(3,5),mode='constant')
    found=score>.62
    edge=np.where(found,u[None,:],18).min(axis=1)-3
    edge=median_filter(edge,size=3)
    y,x=np.mgrid[:b.height,:b.width].astype('float32')
    dx=x-root[0];dy=y-root[1]
    forward=dx*v[0]+dy*v[1];side=dx*w[0]+dy*w[1]
    nozzle_q=(np.array(m['nozzles_px'])-root)@w
    in_exhaust=np.min(np.abs(side[:,:,None]-nozzle_q[None,None,:]),axis=2)<(135 if len(nozzle_q)==1 else 48)
    limit=np.interp(side,q,edge)
    keep=np.where(in_exhaust,np.clip((forward-limit+1.5)/2,0,1),1)
    keep=np.maximum(keep,neutral.astype("float32"))
    ar[:,:,3]=np.uint8(ar[:,:,3]*keep)
    OUT.mkdir(exist_ok=True)
    Image.fromarray(ar).save(OUT/f'A{n:02}.png')
    return b,Image.fromarray(ar)
if __name__=='__main__':
    board=Image.new('RGB',(1000,1000),(15,20,30));dr=ImageDraw.Draw(board)
    for n in range(1,16):
        old,new=isolate(n)
        if n not in (2,5,8,11,15):continue
        row=(2,5,8,11,15).index(n)
        m=json.loads((V2/'layers'/f'A{n:02}'/'metadata.json').read_text())
        x,y=np.array(m['nozzles_px']).mean(axis=0)
        box=(round(x)-85,round(y)-65,round(x)+85,round(y)+65)
        for col,im in enumerate((old,new)):
            p=im.crop(box);bg=Image.new('RGBA',p.size,(15,20,30,255));bg.alpha_composite(p)
            bg=bg.resize((300,185));board.paste(bg.convert('RGB'),(col*490+40,row*200+15))
            dr.text((col*490+45,row*200+2),f'A{n:02} '+('V2' if col==0 else 'Gehaeuse ohne Alt-FX'),fill='white')
    (HERE/'work_checks').mkdir(exist_ok=True)
    board.save(HERE/'work_checks'/'housing_check.png')