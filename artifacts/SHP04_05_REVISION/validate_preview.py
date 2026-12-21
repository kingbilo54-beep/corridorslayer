import importlib.util, json, os, math
from pathlib import Path
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"]="1"
from PIL import Image, ImageChops
import numpy as np
import pygame
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("ship_preview",here/"preview.py")
v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
v.LAYOUT=json.loads((v.DRAFT/"layers_manifest.json").read_text(encoding="utf-8"))
errors=[]; count=0; muzzle_distances=[]
for h in range(1,13):
    for k,a in ((1,1),(v.limit(h,"cannon"),v.limit(h,"engine"))):
        for profile in ("normal","movement","dodge"):
            for w,ht,width in ((780,350,420),(440,265,260)):
                im=v.tile(h,k,a,w=w,ht=ht,width=width,profile=profile)
                box=im.getchannel("A").getbbox();count+=1
                if not box or box[0]<=0 or box[1]<=0 or box[2]>=w or box[3]>=ht:
                    errors.append(["clipping",h,k,a,profile,w,box])
        sprite,scale=v.gun_sprite(h,k,420)
        target=pygame.Surface((800,600),pygame.SRCALPHA)
        anchor=(350,300);v.R._blit(target,sprite,anchor)
        alpha=pygame.surfarray.array_alpha(target)
        yy,xx=np.nonzero(alpha.T>32)
        gm=v.R.gun_meta(h,k)
        for barrel in range(len(gm["muzzles_idle_px"])):
            dx,dy=v.R.gun_delta(h,k,scale,v.R.gun_angle(h,k),barrel=barrel)
            distance=float(np.sqrt(((xx-(anchor[0]+dx))**2+(yy-(anchor[1]+dy))**2).min()))
            muzzle_distances.append(distance)
            if distance>6: errors.append(["muzzle",h,k,barrel,round(distance,2)])
gifs=[]
for f in sorted(v.VIS.glob("familie_*.gif")):
    with Image.open(f) as im:
        frames=[im.seek(i) or im.convert("RGB").copy() for i in range(im.n_frames)]
        unique=len({frame.tobytes() for frame in frames})
        gifs.append({"file":f.name,"frames":im.n_frames,"unique":unique,"size":list(im.size)})
        if im.n_frames<2 or unique<2: errors.append(["gif",f.name])
for n,info in v.LAYOUT.items():
    for part in ("body","exhaust"):
        with Image.open(v.LAYERS/n/(part+".png")) as im:
            if im.mode!="RGBA" or im.getchannel("A").getbbox() is None: errors.append(["alpha",n,part])
    if not 0<=info["nozzle_px"][0]<=info["body_crop_px"][2]-info["body_crop_px"][0]:
        errors.append(["nozzle",n])
result={"sample_renders":count,"source_levels":len(v.LAYOUT),"gif_checks":gifs,
        "max_muzzle_distance_px_at_420":round(max(muzzle_distances),2),
        "errors":errors}
(here/"validation.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print(json.dumps(result,ensure_ascii=False))
if errors: raise SystemExit(1)

