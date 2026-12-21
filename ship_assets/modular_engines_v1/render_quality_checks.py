"""Check actual alpha overlap for each hull/motif and render SHP-04 review sheets."""
from pathlib import Path
import importlib.util
import json
from PIL import Image, ImageChops, ImageDraw

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('engine_build',HERE/'build_assets.py')
B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)

def mass(mask):
    return sum(i*n for i,n in enumerate(mask.histogram()))

def padded(im,xy):
    out=Image.new('L',(1280,928));out.paste(im,xy);return out

def main():
    placements=json.loads((HERE/'placements.json').read_text(encoding='utf-8'))
    checks=[];errors=[];pad=(192,80)
    for h in range(1,13):
        hm,layers=B.hull_data(h)
        hull=layers[0].copy();hull.alpha_composite(layers[1])
        hullmask=padded(hull.getchannel('A'),pad)
        front=layers[2].copy()
        lip,origin=B.get_lip(h);front.alpha_composite(lip,origin)
        frontmask=padded(front.getchannel('A'),pad)
        for n in range(1,6):
            level=(n-1)*3+1;p=placements[str(h)][str(level)]
            body=B.read(HERE/'engines'/f'motif_{n:02d}'/'body.png')
            s=p['body_scale_to_hull']/2
            size=(max(1,round(body.width*s)),max(1,round(body.height*s)))
            alpha=body.resize(size,B.RESAMPLE).getchannel('A')
            ox,oy=p['body_origin_hull_px'];xy=(round(ox/2)+pad[0],round(oy/2)+pad[1])
            mask=padded(alpha,xy);total=mass(mask)
            overlap=mass(ImageChops.multiply(mask,hullmask))/max(1,total)
            occluded=mass(ImageChops.multiply(mask,frontmask))/max(1,total)
            nx,ny=p['nozzle_canvas_px'];covered=frontmask.getpixel((nx,ny))
            if overlap<=0 or covered>=128 or occluded>=0.95:
                errors.append(f'R{h:02d}/M{n}: overlap={overlap:.3f}, front={occluded:.3f}, nozzle={covered}')
            checks.append({'hull':h,'motif':n,'body_on_hull_fraction':round(overlap,4),
                           'body_covered_by_front_fraction':round(occluded,4),'nozzle_front_alpha':covered})
    # Display all source-independent, normalized effect frames in their true order.
    contact=Image.new('RGB',(1400,1450),(22,28,40));d=ImageDraw.Draw(contact)
    for n in range(1,6):
        for k,kind in enumerate(('flame','glow')):
            y=((n-1)*2+k)*145
            sheet=B.read(HERE/'engines'/f'motif_{n:02d}'/f'{kind}_sheet.png')
            d.text((5,y+4),f'M{n} {kind}',fill=(180,233,247))
            for i in range(8):
                x=100+i*160;fr=sheet.crop(((i%4)*512,(i//4)*384,(i%4+1)*512,(i//4+1)*384))
                fr.thumbnail((154,125),B.RESAMPLE);contact.paste(fr,(x,y+15),fr)
                d.text((x,y+2),str(i),fill='white')
    contact.save(HERE/'quality_checks'/'effects_contact.png')
    engine={4:B.load_existing_motif(4)}
    comp=Image.new('RGB',(1200,330),(22,28,40));d=ImageDraw.Draw(comp)
    for i,profile in enumerate(('normal','movement','dodge')):
        im,_=B.compose(8,10,engine,profile=profile)
        im.thumbnail((390,295),B.RESAMPLE);comp.paste(im,(i*400+5,28),im)
        d.text((i*400+10,5),profile,fill='white')
    comp.save(HERE/'quality_checks'/'effect_profiles.png')
    sizes=Image.new('RGB',(800,4*355),(22,28,40));d=ImageDraw.Draw(sizes)
    for i,h in enumerate((1,8,11,12)):
        folder=HERE/'previews'/f'hull_{h:02d}';y=i*355
        d.text((10,y+5),f'R{h:02d} shipyard',fill='white')
        d.text((610,y+5),'combat',fill='white')
        yard=B.read(folder/'shipyard.png');combat=B.read(folder/'combat.png')
        sizes.paste(yard,(10,y+20),yard);sizes.paste(combat,(610,y+90),combat)
    sizes.save(HERE/'quality_checks'/'display_sizes.png')
    result={'passed':not errors,'checks':len(checks),'errors':errors,'placements':checks}
    (HERE/'quality_checks'/'mount_validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:result[k] for k in ('passed','checks','errors')},indent=2))
    print('body overlap range',min(c['body_on_hull_fraction'] for c in checks),max(c['body_on_hull_fraction'] for c in checks))
    if errors:raise SystemExit(1)

if __name__=='__main__':main()
