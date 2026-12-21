"""Read-only validation of SHP-04 art; writes a new diagnostic JSON only."""
from pathlib import Path
from statistics import median
from PIL import Image, ImageChops, ImageStat
import hashlib
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
HULLS=HERE.parent/'modular_v1'

def read(p):
    with Image.open(p) as im:
        return im.convert('RGBA')

def data(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def alpha_bounds(im):
    return im.getchannel('A').point(lambda a: 255 if a>=32 else 0).getbbox()

def frame_sheet(im, w, h):
    return [im.crop(((i%4)*w,(i//4)*h,(i%4+1)*w,(i//4+1)*h)) for i in range(8)]

def display(im):
    bg=Image.new('RGBA',im.size,(22,28,40,255));bg.alpha_composite(im)
    return bg.convert('RGB').resize((128,96),Image.Resampling.LANCZOS)

def delta(a,b):
    return sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3

def main():
    errors=[];notes=[];sheets=[];files=[];pairs=legal=legacy=0
    def check(ok,msg):
        if not ok: errors.append(msg)
    for n in range(1,6):
        folder=HERE/'engines'/f'motif_{n:02d}'
        m=data(folder/'metadata.json')
        check(m['frames']==8 and m['columns']==4 and m['rows']==2 and m['fps']==12,f'motif {n} metadata')
        for variant in ('production','mobile'):
            base=folder if variant=='production' else folder/'mobile'
            fw,fh=(512,384) if variant=='production' else (256,192)
            body=read(base/'body.png');expected=(1536,1152) if variant=='production' else (512,384)
            check(body.size==expected and alpha_bounds(body) is not None,f'{base} body geometry')
            check(body.getchannel('A').getextrema()[0]==0,f'{base} body transparency')
            for name in ('body','flame_sheet','glow_sheet'):
                p=base/(name+'.png');im=read(p)
                files.append({'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'rgba8_bytes':im.width*im.height*4,'variant':variant})
            for kind in ('flame','glow'):
                sheet=read(base/(kind+'_sheet.png'))
                check(sheet.size==(fw*4,fh*2),f'{base} {kind} dimensions')
                frames=frame_sheet(sheet,fw,fh);hashes=set();views=[];boxes=[]
                for i,fr in enumerate(frames):
                    box=alpha_bounds(fr);boxes.append(box)
                    check(box is not None,f'{base} {kind} frame {i} empty')
                    if box:
                        check(box[0]>0 and box[1]>0 and box[2]<fw and box[3]<fh,f'{base} {kind} frame {i} clipped')
                    check(fr.getchannel('A').getextrema()[0]==0,f'{base} {kind} frame {i} opaque')
                    hashes.add(hashlib.sha256(fr.tobytes()).hexdigest());views.append(display(fr))
                check(len(hashes)==8,f'{base} {kind} duplicate frames')
                steps=[round(delta(views[i],views[(i+1)%8]),3) for i in range(8)]
                ratio=steps[-1]/max(0.001,median(steps[:-1]))
                if ratio>2.5:notes.append(f'{n}/{variant}/{kind}: wrap change {ratio:.2f}x median')
                sheets.append({'motif':n,'variant':variant,'kind':kind,'unique_frames':len(hashes),'frame_bbox':boxes,'adjacent_mean_pixel_change':steps,'wrap_to_median':round(ratio,2)})
    placements=data(HERE/'placements.json')
    for h in range(1,13):
        hm=data(HULLS/f'hull_{h:02d}'/'metadata.json');cap=hm['limits']['engine']
        lip=HERE/'mounts'/f'hull_{h:02d}'
        lm=data(lip/'metadata.json');li=read(lip/'engine_front_lip.png')
        check(alpha_bounds(li) is not None,f'hull {h} empty lip')
        check(0<=lm['origin_px'][0] and 0<=lm['origin_px'][1] and lm['origin_px'][0]+li.width<=2048 and lm['origin_px'][1]+li.height<=1536,f'hull {h} lip bounds')
        files.append({'path':(lip/'engine_front_lip.png').relative_to(ROOT).as_posix(),'bytes':(lip/'engine_front_lip.png').stat().st_size,'rgba8_bytes':li.width*li.height*4,'variant':'mount_overlay'})
        ml=lip/'mobile';mi=read(ml/'engine_front_lip.png');mm=data(ml/'metadata.json')
        check(alpha_bounds(mi) is not None,f'hull {h} empty mobile lip')
        check(0<=mm['origin_px'][0] and 0<=mm['origin_px'][1] and mm['origin_px'][0]+mi.width<=1024 and mm['origin_px'][1]+mi.height<=768,f'hull {h} mobile lip bounds')
        files.append({'path':(ml/'engine_front_lip.png').relative_to(ROOT).as_posix(),'bytes':(ml/'engine_front_lip.png').stat().st_size,'rgba8_bytes':mi.width*mi.height*4,'variant':'mount_overlay_mobile'})
        for a in range(1,16):
            p=placements[str(h)][str(a)];pairs+=1
            check(p['legal']==(a<=cap),f'hull {h} engine {a} legality')
            legal+=int(p['legal']);legacy+=int(not p['legal'])
            check(p['motif']==(a-1)//3+1,f'hull {h} engine {a} motif')
            x,y=p['nozzle_canvas_px'];mx,my=p['mount_preview_px']
            check(0<x<1280 and 0<y<928 and p['nozzle_preview_px'][0]<mx and p['nozzle_preview_px'][1]<my,f'hull {h} engine {a} anchor')
            check(p['body_scale_to_hull']>0 and p['effect_scale_to_hull']>0,f'hull {h} engine {a} scale')
            mobile=p['mobile']
            check(mobile['hull_canvas_px']==[1024,768] and
                  abs(mobile['body_scale']-p['body_scale_to_hull']*1.5)<1e-7 and
                  mobile['nozzle_px']==[v/2 for v in p['nozzle_hull_px']],
                  f'hull {h} engine {a} mobile transform')
        for name in ('min.png','max.png','legacy_A15.png','shipyard.png','combat.png'):
            if name=='legacy_A15.png' and cap==15:continue
            check((HERE/'previews'/f'hull_{h:02d}'/name).is_file(),f'hull {h} missing preview {name}')
    for n in range(1,6):
        with Image.open(HERE/'previews'/f'motif_{n:02d}_engine.gif') as gif:
            check(gif.n_frames==8,f'motif {n} GIF frames: {gif.n_frames}')
            check(gif.info.get('loop')==0,f'motif {n} GIF loop')
            durations=[]
            for i in range(gif.n_frames):
                gif.seek(i);durations.append(gif.info.get('duration',0))
            check(abs(sum(durations)-8*1000/12)<=10,f'motif {n} GIF timing {durations}')
    check((HERE/'previews'/'overview.png').is_file(),'missing overview')
    report={'passed':not errors,'errors':errors,'visual_review_notes':notes,'pairs':pairs,'legal':legal,'legacy':legacy,'sheets':sheets,'files':files}
    target=HERE/'quality_checks'/'validation_detail.json';target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({k:report[k] for k in ('passed','errors','visual_review_notes','pairs','legal','legacy')},indent=2))
    if errors:raise SystemExit(1)

if __name__=='__main__':main()
