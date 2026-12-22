"""Validate SHP-02 production layers and all permitted cannon/engine pairs.
Run from project root: python -B ship_assets/modular_v1/validate_assets.py
Checks geometry and alpha, not artistic quality or the game renderer.
"""
import json
from functools import lru_cache
from PIL import Image, ImageChops, ImageStat
from build_assets import HERE, ROOT, SIZE, FIT, RESAMPLE, GUN, ENGINE, LIMITS, tier, rgba, visible_bbox

@lru_cache(None)
def gun(level, view):
    p=ROOT/'Corridor_Slayer_Spielerwaffen'/f'kanone_{level:02d}'
    m=json.loads((p/'waffe.json').read_text(encoding='utf-8-sig'))['views'][view]
    return rgba(p/view/'cannon_idle.png'),m

@lru_cache(None)
def engine(level):
    p=ROOT/'antriebe/Antriebsgrafiken_LVL1-12'
    m=json.loads((p/'meta.json').read_text(encoding='utf-8-sig'))['stufen'][str(level)]
    return rgba(p/'ebenen'/f'engine_lvl{level:02d}_body_512x384.png'),m

@lru_cache(None)
def effect_boxes(level, kind):
    p=ROOT/'antriebe/Antriebsgrafiken_LVL1-12/ebenen'/f'engine_lvl{level:02d}_{kind}_8frames_512x384.png'
    atlas=rgba(p)
    return tuple(visible_bbox(atlas.crop((0,i*384,512,(i+1)*384))) for i in range(8))

def effect_fits(box, pivot, anchor, scale):
    if not box: return False
    x,y=round(anchor[0]-pivot[0]*scale),round(anchor[1]-pivot[1]*scale)
    sx,sy=round(512*scale)/512,round(384*scale)/384
    return inside((x+box[0]*sx,y+box[1]*sy,x+box[2]*sx,y+box[3]*sy))

def armor_overlap(im,pivot,anchor,scale,armor_small):
    size=tuple(max(1,round(v*scale/4)) for v in im.size)
    alpha=im.getchannel('A').resize(size,RESAMPLE)
    mask=Image.new('L',armor_small.size)
    mask.paste(alpha,(round((anchor[0]-pivot[0]*scale)/4),round((anchor[1]-pivot[1]*scale)/4)))
    total=ImageStat.Stat(mask).sum[0]
    return 100*ImageStat.Stat(ImageChops.multiply(mask,armor_small)).sum[0]/total if total else 100

def boxes_overlap(a,b):
    return min(a[2],b[2])>max(a[0],b[0]) and min(a[3],b[3])>max(a[1],b[1])

def transform(im,pivot,anchor,scale):
    w,h=(max(1,round(v*scale)) for v in im.size)
    x,y=round(anchor[0]-pivot[0]*scale),round(anchor[1]-pivot[1]*scale)
    b=visible_bbox(im)
    return (x+b[0]*w/im.width,y+b[1]*h/im.height,x+b[2]*w/im.width,y+b[3]*h/im.height), lambda p:(round(x+p[0]*scale),round(y+p[1]*scale))

def inside(b):
    return b[0]>=0 and b[1]>=0 and b[2]<=SIZE[0] and b[3]<=SIZE[1]

def check_matrix():
    path=ROOT/'reports/SHP_01_RUMPF_MODUL_KOMPATIBILITAET.md'
    rows=[]
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        cols=[x.strip() for x in line.split('|')]
        if len(cols)==12 and cols[1].isdigit() and cols[2].isdigit():
            rows.append((int(cols[1]),tuple(map(int,cols[2:10]))))
    return rows[:12]==[(i,tuple(row)) for i,row in enumerate(LIMITS,1)]

def check_legacy(meta, armor):
    width=meta['hull_bounds_px'][2]; an=meta['anchors_px']; view=meta['view']
    gun_boxes=[]; engine_boxes=[]; problems=0; frames=0
    for k in range(1,16):
        t=tier(k); g,gm=gun(GUN[t],view); scale=width*(.115+.010*t)/g.width
        box,point=transform(g,gm['mount_anchor_px'],an['main_cannon'],scale); gun_boxes.append(box)
        if not inside(box): problems+=1
        for muzzle in gm['muzzles_idle_px']:
            x,y=point(muzzle)
            if not (0<=x<SIZE[0] and 0<=y<SIZE[1]) or armor.getpixel((x,y))>=32: problems+=1
    for a in range(1,16):
        t=tier(a); level=ENGINE[t]; e,em=engine(level); b=visible_bbox(e)
        scale=width*(.105+.007*t)/(b[2]-b[0]); box,_=transform(e,em['anchor'],an['engine_body'],scale); engine_boxes.append(box)
        if not inside(box): problems+=1
        for kind in ('flame','glow'):
            for box in effect_boxes(level,kind):
                frames+=1
                if not effect_fits(box,em['anchor'],an['engine_body'],scale): problems+=1
    problems+=sum(boxes_overlap(g,e) for g in gun_boxes for e in engine_boxes)
    return problems,frames

def main():
    results=[]; failures=[]; count=0
    if not check_matrix(): failures.append('SHP-01 matrix differs from production limits')
    for n,limits in enumerate(LIMITS,1):
        folder=HERE/f'hull_{n:02d}'; meta=json.loads((folder/'metadata.json').read_text(encoding='utf-8'))
        layers=[rgba(folder/'layers'/f'{name}.png') for name in ('hull','sockets','foreground_armor')]
        if any(im.size!=SIZE or not visible_bbox(im) for im in layers): failures.append(f'H{n:02d}: empty or incorrectly sized layer')
        src=rgba(folder/'source.png'); src.putalpha(src.getchannel('A').point(lambda a: 0 if a<8 else a))
        b=visible_bbox(src); crop=src.crop(b); scale=min(FIT[0]/crop.width,FIT[1]/crop.height)
        resized=crop.resize((round(crop.width*scale),round(crop.height*scale)),RESAMPLE)
        expected=Image.new('RGBA',SIZE); expected.alpha_composite(resized,dest=((SIZE[0]-resized.width)//2,(SIZE[1]-resized.height)//2))
        combined=Image.new('RGBA',SIZE)
        for im in layers: combined.alpha_composite(im)
        if combined.tobytes()!=expected.tobytes(): failures.append(f'H{n:02d}: layers do not reconstruct master')
        armor=layers[2].getchannel('A'); armor_small=armor.resize((512,384),RESAMPLE)
        hidden=0; clipped=0; pairs=0; collisions=0; gun_overlap={}; engine_overlap={}
        width=meta['hull_bounds_px'][2]; view=meta['view']; anchors=meta['anchors_px']
        for k in range(1,limits[0]+1):
            for a in range(1,limits[1]+1):
                pairs+=1; count+=1; kt,at=tier(k),tier(a); g,gm=gun(GUN[kt],view); e,em=engine(ENGINE[at]); eb=visible_bbox(e)
                gs=width*(.115+.010*kt)/g.width; es=width*(.105+.007*at)/(eb[2]-eb[0])
                gb,gp=transform(g,gm['mount_anchor_px'],anchors['main_cannon'],gs)
                eb,_=transform(e,em['anchor'],anchors['engine_body'],es)
                if not inside(gb) or not inside(eb): clipped+=1
                if boxes_overlap(gb,eb): collisions+=1
                if kt not in gun_overlap:
                    gun_overlap[kt]=armor_overlap(g,gm['mount_anchor_px'],anchors['main_cannon'],gs,armor_small)
                if at not in engine_overlap:
                    engine_overlap[at]=armor_overlap(e,em['anchor'],anchors['engine_body'],es,armor_small)
                for muzzle in gm['muzzles_idle_px']:
                    mx,my=gp(muzzle)
                    if not (0<=mx<SIZE[0] and 0<=my<SIZE[1]) or armor.getpixel((mx,my))>=32:
                        hidden+=1
                        break
        effect_frames=0; clipped_effects=0
        for a in range(1,limits[1]+1):
            at=tier(a); level=ENGINE[at]; e,em=engine(level); b=visible_bbox(e)
            scale=width*(.105+.007*at)/(b[2]-b[0])
            for kind in ('flame','glow'):
                for box in effect_boxes(level,kind):
                    effect_frames+=1
                    if not effect_fits(box,em['anchor'],anchors['engine_body'],scale): clipped_effects+=1
        legacy_problems,legacy_frames=check_legacy(meta,armor)
        if legacy_problems: failures.append(f'H{n:02d}: {legacy_problems} legacy geometry problems')
        if collisions: failures.append(f'H{n:02d}: {collisions} overlapping module bounds')
        if any(not 0<v<35 for v in (*gun_overlap.values(),*engine_overlap.values())):
            failures.append(f'H{n:02d}: unusual foreground overlap')
        if clipped_effects: failures.append(f'H{n:02d}: {clipped_effects} effect frames outside canvas')
        if clipped: failures.append(f'H{n:02d}: {clipped} body bounding boxes outside canvas')
        if hidden: failures.append(f'H{n:02d}: {hidden} obscured muzzle points')
        invalid=[k for k,p in meta.get('interior_reserved_source_px',{}).items() if not (0<=p[0]<src.width and 0<=p[1]<src.height) or src.getpixel(tuple(p))[3]<32]
        if invalid: failures.append(f'H{n:02d}: interior candidate on transparent pixels: {invalid}')
        outer=meta.get('outer_mount_candidates_source_px',{})
        if set(outer)!=set(('shield','armor','reactor','hangar','radar','repair')):
            failures.append(f'H{n:02d}: missing reserved outer surfaces')
        for name,(x,y) in outer.items():
            if not (0<=x<src.width and 0<=y<src.height) or src.getpixel((x,y))[3]<32:
                failures.append(f'H{n:02d}: invalid reserved surface {name}')
        results.append({'hull':n,'pairs':pairs,'layer_reconstruction':'pass' if combined.tobytes()==expected.tobytes() else 'fail','clipped_module_bodies':clipped,'module_bound_collisions':collisions,'legacy_pairs_checked':225,'legacy_geometry_problems':legacy_problems,'legacy_effect_frames_checked':legacy_frames,'gun_foreground_overlap_percent':{k:round(v,2) for k,v in gun_overlap.items()},'engine_foreground_overlap_percent':{k:round(v,2) for k,v in engine_overlap.items()},'checked_effect_frames':effect_frames,'clipped_effect_frames':clipped_effects,'occluded_muzzle_points':hidden,'invalid_interior_candidates':invalid,'reserved_outer_surfaces':len(outer)})
    report={'scope':'Static alpha and geometry checks; no runtime rendering or artistic certification. Effects and other six modules are not independent art layers.','checked_cannon_engine_pairs':count,'legacy_inclusive_pairs':2700,'legacy_extra_pairs':2700-count,'hulls':results,'failures':failures}
    (HERE/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({'pairs':count,'hulls':len(results),'failures':failures},ensure_ascii=False))
    return bool(failures)

if __name__=='__main__': raise SystemExit(main())
