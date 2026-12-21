"""Prepare SHP-04 handoff and annotate the legacy inventory without moving files."""
from pathlib import Path
import hashlib
import json
import re
from PIL import Image

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
MANIFEST=ROOT/'asset_archive'/'legacy_ship_assets'/'manifest.json'
OLD=ROOT/'antriebe'/'Antriebsgrafiken_LVL1-12'

def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,obj):p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def motif(level):return (max(1,min(15,level))-1)//3+1

def augment_legacy(m):
    records=m['retained'];known={r['path']:r for r in records}
    # The current game scans these directories; preserve their locations.
    old_media={'.png','.jpg','.jpeg','.gif','.webp'}
    for p in sorted(OLD.rglob('*')):
        if not p.is_file() or p.suffix.lower() not in old_media:continue
        rel=p.relative_to(ROOT).as_posix()
        if rel not in known:
            record={'path':rel,'category':'engines','role':'production_reference',
                    'reason':'Historical engine production material; retained at its original path.',
                    'sha256':sha(p),'bytes':p.stat().st_size,'action':'retained'}
            records.append(record);known[rel]=record
    fallbacks=sorted((ROOT/'antrieb').glob('*.png'),key=lambda p:(
        1,int(re.search(r'\((\d+)\)$',p.stem).group(1))) if re.search(r'\((\d+)\)$',p.stem) else (0,0))
    fallback_levels={p.relative_to(ROOT).as_posix():list(range(i+1,16 if i==len(fallbacks)-1 else i+2)) for i,p in enumerate(fallbacks)}
    count=0
    for r in records:
        if r.get('category')!='engines':continue
        p=ROOT/r['path']
        if not p.is_file():raise FileNotFoundError(p)
        if sha(p)!=r['sha256']:raise ValueError(f'Legacy file changed: {p}')
        match=re.search(r'engine_lvl(\d+)',r['path'],re.I)
        levels=([int(match.group(1))] if match else fallback_levels.get(r['path'],[]))
        r['superseded_by_stage']='SHP-04'
        r['replacement']=[f'ship_assets/modular_engines_v1/engines/motif_{n:02d}/' for n in sorted({motif(x) for x in levels})] or ['ship_assets/modular_engines_v1/']
        r['retained_until']='SHP-05/06 renderer acceptance; recheck all dependencies before moving'
        count+=1
    m['retained']=sorted(records,key=lambda r:r['path'])
    groups={}
    for r in records:groups.setdefault(r['sha256'],[]).append(r['path'])
    m['identical_content_groups']=[sorted(v) for v in groups.values() if len(v)>1]
    return m,count

def annotate_legacy():
    m,count=augment_legacy(load(MANIFEST))
    write(MANIFEST,m)
    return count

def ship_budget():
    hulls=ROOT/'ship_assets'/'modular_v1'
    guns=ROOT/'ship_assets'/'modular_weapons_v1'
    engines=HERE/'engines'
    files=[]
    for h in range(1,13):
        files.extend((hulls/f'hull_{h:02d}'/'layers').glob('*.png'))
        files.append(guns/'mounts'/f'hull_{h:02d}'/'weapon_front_lip.png')
        files.append(HERE/'mounts'/f'hull_{h:02d}'/'engine_front_lip.png')
    for n in range(1,6):
        for view in ('standard','late'):
            files.extend((guns/'weapons'/f'motif_{n:02d}'/view).glob('*.png'))
        files.extend((guns/'effects'/f'motif_{n:02d}').glob('*.png'))
        files.extend((engines/f'motif_{n:02d}').glob('*.png'))
    def size(paths):
        paths=set(paths);decoded=0;compressed=0
        for p in paths:
            with Image.open(p) as im:decoded+=im.width*im.height*4
            compressed+=p.stat().st_size
        return {'png_count':len(paths),'png_bytes':compressed,'rgba8_bytes':decoded}
    fire_fx=[p for p in files if p.name=='cannon_fire_sheet.png' or (guns/'effects') in p.parents]
    static=[p for p in files if p not in fire_fx]
    active=[]
    for h in range(1,13):
        hm=load(hulls/f'hull_{h:02d}'/'metadata.json');k=motif(hm['limits']['cannon']);a=motif(hm['limits']['engine'])
        view='standard' if h<=10 else 'late'
        base=list((hulls/f'hull_{h:02d}'/'layers').glob('*.png'))
        base+=list((guns/'weapons'/f'motif_{k:02d}'/view).glob('*.png'))
        base+=list((guns/'effects'/f'motif_{k:02d}').glob('*.png'))
        base.append(guns/'mounts'/f'hull_{h:02d}'/'weapon_front_lip.png')
        engine=list((engines/f'motif_{a:02d}').glob('*.png'))
        lip=HERE/'mounts'/f'hull_{h:02d}'/'engine_front_lip.png'
        mobile=list((engines/f'motif_{a:02d}'/'mobile').glob('*.png'))
        mlip=HERE/'mounts'/f'hull_{h:02d}'/'mobile'/'engine_front_lip.png'
        static_base=[p for p in base if p.name!='cannon_fire_sheet.png' and (guns/'effects') not in p.parents]
        active.append({'hull':h,'cannon_level':hm['limits']['cannon'],'engine_level':hm['limits']['engine'],
                       'production':size(base+engine+[lip]),'mobile_engine_only':size(base+mobile+[mlip]),
                       'static_production':size(static_base+engine+[lip]),'static_mobile_engine_only':size(static_base+mobile+[mlip])})
    return {'candidate_production_library':size(files),'shp05_static_library':size(static),
            'shp06_weapon_fire_and_fx_library':size(fire_fx),'active_max_load_by_hull':active,
            'note':'RGBA8 upper estimate if complete selected sheets are decoded; includes all effects for one ship. Mobile column changes engine assets only. GPU copies, scaled surfaces and gameplay assets excluded.'}

def budget():
    v=load(HERE/'quality_checks'/'validation_detail.json')['files']
    groups={}
    for kind in ('production','mobile','mount_overlay','mount_overlay_mobile'):
        fs=[f for f in v if f['variant']==kind]
        groups[kind]={'png_count':len(fs),'png_bytes':sum(f['bytes'] for f in fs),'rgba8_bytes':sum(f['rgba8_bytes'] for f in fs)}
    lipmax={}
    for kind in ('mount_overlay','mount_overlay_mobile'):
        lipmax[kind]=max(f['rgba8_bytes'] for f in v if f['variant']==kind)
    motifs={}
    for n in range(1,6):
        motifs[str(n)]={}
        for variant in ('production','mobile'):
            selected=[f for f in v if f['variant']==variant and f'/motif_{n:02d}/' in f['path']]
            motifs[str(n)][variant]={'png_bytes':sum(f['bytes'] for f in selected),'rgba8_bytes':sum(f['rgba8_bytes'] for f in selected)}
    result={'scope':'Engine PNGs and mount overlays only; decoded RGBA8 without GPU copies, mipmaps, temporary surfaces or other ship assets.',
        'groups':groups,'per_motif':motifs,'max_one_motif_plus_one_overlay_rgba8_bytes':{
            'production':max(m['production']['rgba8_bytes'] for m in motifs.values())+lipmax['mount_overlay'],
            'mobile':max(m['mobile']['rgba8_bytes'] for m in motifs.values())+lipmax['mount_overlay_mobile']},
        'engine_runtime_png_per_variant':27,'engine_runtime_png_both_variants':54,
        'ship_candidate_png_production':{'hull_layers':36,'weapon_and_fx':35,'weapon_lips':12,'engine_and_fx':15,'engine_lips':12,'total':110},
        'ship_budget':ship_budget(),
        'note':'SHP-05 should load only the active motif, hull and overlays; choose one resolution per device. Source images, GIFs and previews are excluded.'}
    write(HERE/'runtime_budget.json',result)
    return result

if __name__=='__main__':
    count=annotate_legacy();b=budget()
    print(json.dumps({'legacy_engine_records':count,'groups':b['groups'],'max_active_engine_bytes':b['max_one_motif_plus_one_overlay_rgba8_bytes']},indent=2))
