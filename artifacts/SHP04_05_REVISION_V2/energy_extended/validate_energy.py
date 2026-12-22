"""Validate exports, timing, looping and lazy cache behavior."""
from pathlib import Path
import sys, json, hashlib, statistics
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import numpy as np
from PIL import Image
from generate_energy import OUT,W,H,N,FPS,PROFILES,Stage
from preview_loader import EnergyLoader

errors=[];details={};edge_max=0;total_bytes=0
for n in range(1,16):
    p=OUT/f'A{n:02}'
    m=json.loads((p/'metadata.json').read_text(encoding='utf-8'))
    if (m['frames'],m['fps'],m['frame_px'])!=(N,FPS,[W,H]):errors.append(f'A{n}: metadata')
    if not m.get('dodge_has_normal_baseline'):errors.append(f'A{n}: baseline')
    if not (p/m['body']).is_file():errors.append(f'A{n}: body reference')
    if not (p/m['preview_housing']).is_file():errors.append(f'A{n}: preview housing reference')
    else:
        orig=np.asarray(Image.open(p/m['body']).convert('RGBA'))
        matte=np.asarray(Image.open(p/m['preview_housing']).convert('RGBA'))
        if not np.array_equal(orig[:,:,:3],matte[:,:,:3]):errors.append(f'A{n}: housing RGB changed')
    roots=np.array(m['nozzles_in_frame_px'])
    if np.any(roots<0) or np.any(roots[:,0]>=W) or np.any(roots[:,1]>=H):
        errors.append(f'A{n}: nozzle bounds')
    for profile in PROFILES:
        for mobile in (False,True):
            name=profile+('_mobile' if mobile else '')+'.png'
            path=p/name;total_bytes+=path.stat().st_size
            with Image.open(path) as im:
                w,h=(W//2,H//2) if mobile else (W,H)
                if im.mode!='RGBA' or im.size!=(4*w,4*h):errors.append(f'A{n}/{name}: format')
                hashes=set(); local_edge=0
                for f in range(N):
                    x=f%4*w;y=f//4*h
                    cell=im.crop((x,y,x+w,y+h))
                    hashes.add(hashlib.sha256(cell.tobytes()).hexdigest())
                    a=np.asarray(cell.getchannel('A'))
                    if not a.max():errors.append(f'A{n}/{name}/{f}: empty')
                    local_edge=max(local_edge,int(max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max())))
                if len(hashes)!=N:errors.append(f'A{n}/{name}: {len(hashes)} unique')
                edge_max=max(edge_max,local_edge)
                if local_edge>8:errors.append(f'A{n}/{name}: edge alpha {local_edge}')
                details[f'A{n:02}/{name}']=len(hashes)
    # Endpoints of the one-shot return to the matching normal frame.
    for f in (0,N-1):
        a=Image.open(p/'normal.png');b=Image.open(p/'dodge.png')
        x=f%4*W;y=f//4*H;box=(x,y,x+W,y+H)
        if a.crop(box).tobytes()!=b.crop(box).tobytes():errors.append(f'A{n}: dodge endpoint {f}')
# The procedural continuous field is periodic at the loop boundary.
loop_diffs={}
for n in (1,5,8,11,15):
    stage=Stage(n)
    for profile in ('normal','movement'):
        a=np.asarray(stage.frame(profile,0),dtype=np.int16)
        b=np.asarray(stage.frame(profile,1),dtype=np.int16)
        diff=int(np.abs(a-b).max());loop_diffs[f'A{n:02}/{profile}']=diff
        if diff>3:errors.append(f'A{n}/{profile}: loop difference {diff}')
loader=EnergyLoader(raw_budget=9*1024**2,frame_budget=1024**2)
f0,_,_=loader.frame(1,'normal',0)
f1,_,_=loader.frame(1,'normal',N/FPS)
if f0 is not f1:errors.append('loop cache reuse')
if loader.frame(1,'dodge',N/FPS) is not None:errors.append('one-shot did not end')
loader.frame(2,'normal',0);loader.frame(3,'normal',0)
stats=loader.info()
if stats['raw']['evictions']<1 or stats['raw']['bytes']>stats['raw']['budget']:errors.append('raw budget')
if stats['frames']['bytes']>stats['frames']['budget']:errors.append('frame budget')
mobile=EnergyLoader(mobile=True);img,_,_=mobile.frame(15,'movement',0)
if img.get_size()!=(W//2,H//2):errors.append('mobile size')
gifs=[]
for path in sorted((OUT.parents[1]/'visual'/'energy_extended').glob('*.gif')):
    with Image.open(path) as im:
        duration=0
        for f in range(im.n_frames):
            im.seek(f);duration+=im.info.get('duration',0)
        gifs.append({'name':path.name,'frames':im.n_frames,'duration_ms':duration})
        if im.n_frames<40 or abs(duration-2000)>30:errors.append(f'{path.name}: timing')
if len(gifs)!=20:errors.append(f'expected 20 GIFs, got {len(gifs)}')
result={'stages':15,'desktop_sheets':45,'mobile_sheets':45,'frames_per_sequence':N,'fps':FPS,
        'desktop_frames':15*3*N,'sheet_file_bytes':total_bytes,'maximum_edge_alpha':edge_max,
        'unique_frames':details,'loop_max_channel_differences':loop_diffs,'cache_test':stats,
        'gifs':gifs,'errors':errors}
( Path(__file__).resolve().parent/'validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(f'15 Stufen, 90 Sheets, {len(gifs)} GIFs, {len(errors)} Fehler')
if errors:print('\n'.join(errors[:30]));raise SystemExit(1)