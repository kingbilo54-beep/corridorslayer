"""Axis-aligned diagnostic grids for tracing only the old exhaust boundary."""
from pathlib import Path
import json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
for fam in range(5):
    tiles=[]
    for n in range(fam*3+1,fam*3+4):
        m=json.loads((HERE.parent/'layers'/f'A{n:02}'/'metadata.json').read_text())
        v=np.array(m['forward_unit']);w=np.array([-v[1],v[0]])
        roots=np.array(m['nozzles_px']);root=roots.mean(axis=0)
        span=max(50,round(float(np.max(np.abs((roots-root)@w)))+40))
        # Local forward distance u = -35..60, lateral coordinate q = -span..span.
        s=4;uw=75;qh=2*span
        x0,y0=root-v*30-w*span
        im=Image.open(HERE.parent/'layers'/f'A{n:02}'/'body.png').convert('RGBA')
        coeff=(v[0]/s,w[0]/s,x0,v[1]/s,w[1]/s,y0)
        tile=im.transform((uw*s,qh*s),Image.Transform.AFFINE,coeff,Image.Resampling.BICUBIC)
        bg=Image.new('RGBA',tile.size,(15,20,30,255));bg.alpha_composite(tile)
        dr=ImageDraw.Draw(bg)
        for u in (-20,-10,0,10,20,30,40):
            xx=(u+30)*s;dr.line((xx,0,xx,qh*s),fill=(90,100,95,255),width=1)
            dr.text((xx+2,1),str(u),fill='yellow')
        for q in range(-span,span+1,10):
            yy=(q+span)*s;dr.line((0,yy,uw*s,yy),fill=(65,75,70,255),width=1)
            dr.text((2,yy+1),str(q),fill='yellow')
        panel=Image.new('RGB',(uw*s,qh*s+25),(15,20,30));panel.paste(bg.convert('RGB'),(0,25))
        ImageDraw.Draw(panel).text((5,5),f'A{n:02}  q ±{span}',fill='white')
        tiles.append(panel)
    out=Image.new('RGB',(3*(tiles[0].width+10),max(t.height for t in tiles)),(15,20,30))
    for j,t in enumerate(tiles):out.paste(t,(j*(t.width+10),0))
    (HERE/'work_checks').mkdir(exist_ok=True)
    out.save(HERE/'work_checks'/f'trace_detail_{fam+1}.png')