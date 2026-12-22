"""One-time conversion of preview sheets exported before baseline composition."""
from pathlib import Path
import json
from PIL import Image
from generate_energy import OUT,W,H,N
for n in range(1,16):
    p=OUT/f'A{n:02}'
    mp=p/'metadata.json';m=json.loads(mp.read_text(encoding='utf-8'))
    if m.get('dodge_has_normal_baseline'):continue
    for suffix,w,h in (('',W,H),('_mobile',W//2,H//2)):
        normal=Image.open(p/f'normal{suffix}.png').convert('RGBA')
        raw=Image.open(p/f'dodge{suffix}.png').convert('RGBA')
        out=Image.new('RGBA',raw.size)
        for f in range(N):
            box=((f%4)*w,(f//4)*h,(f%4+1)*w,(f//4+1)*h)
            cell=Image.alpha_composite(normal.crop(box),raw.crop(box))
            out.paste(cell,box[:2])
        out.save(p/f'dodge{suffix}.png',compress_level=4)
    m['dodge_has_normal_baseline']=True
    mp.write_text(json.dumps(m,indent=2),encoding='utf-8')
    print(f'A{n:02} Ausweichen ergänzt',flush=True)