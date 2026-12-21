from pathlib import Path
import runpy,json,numpy as np
p=Path('artifacts/SHP04_05_REVISION_V2')
m=runpy.run_path(str(p/'build_fx.py'))
for n in range(1,16):
 geo=m['GEO'][f'A{n:02}'];a=np.array(geo['aft'])*.5+m['PAD'];f=np.array(geo['front'])*.5+m['PAD']
 v=f-a;v=v/np.linalg.norm(v);nv=np.array([-v[1],v[0]])
 ar=np.array(m['source'](n)).astype(np.float32)/255
 _,_,offsets=m['fit_plume'](ar,a,v,n)
 path=p/'layers'/f'A{n:02}'/'metadata.json';meta=json.loads(path.read_text())
 meta['nozzles_px']=[(a+nv*q).tolist() for q in offsets]
 path.write_text(json.dumps(meta,indent=2),encoding='utf-8')
print('15 nozzle groups measured')
