"""Checks visual-preview assets and rendered hull bounds without changing game data."""
from pathlib import Path
import importlib.util,json,hashlib
from PIL import Image,ImageDraw,ImageFont
OUT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("compose_v2",OUT/"compose.py")
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
errors=[];sheets=0;cells=0;renders=0;distinct={}
for n in range(1,16):
 folder=OUT/"layers"/f"A{n:02}"
 m=json.loads((folder/"metadata.json").read_text())
 source=Image.open(OUT/"sources"/f"A{n:02}.png")
 if source.mode!="RGBA" or source.getchannel("A").getextrema()[0]!=0:errors.append(f"A{n}: alpha")
 for profile in ("normal","movement","dodge"):
  cw,ch=m["profiles"][profile]["cell_px"]
  sheet=Image.open(folder/f"{profile}.png").convert("RGBA");sheets+=1
  if sheet.size!=(cw*4,ch*2):errors.append(f"A{n}/{profile}: dimensions")
  hashes=set()
  for f in range(8):
   x=f%4*cw;y=f//4*ch;cell=sheet.crop((x,y,x+cw,y+ch));cells+=1
   if not cell.getchannel("A").getbbox():errors.append(f"A{n}/{profile}/{f}: empty")
   hashes.add(hashlib.sha256(cell.tobytes()).hexdigest())
  distinct[f"A{n:02}/{profile}"]=len(hashes)
  if len(hashes)!=8:errors.append(f"A{n}/{profile}: duplicate frames")
for h in range(1,13):
 limits=C.R.hull_meta(h)["limits"]
 for k,a in ((1,1),(min(15,limits["cannon"]),min(15,limits["engine"]))):
  for profile in ("normal","movement","dodge"):
   for width in (720,160):
    im=C.render(h,k,a,frame=3,profile=profile,width=width)
    bb=im.getchannel("A").point(lambda x:255 if x>30 else 0).getbbox()
    renders+=1
    if not bb or bb[0]<=0 or bb[1]<=0 or bb[2]>=C.W or bb[3]>=C.H:errors.append(f"R{h}/{k}/{a}/{profile}/{width}: canvas")
    if width==720 and bb and (bb[0]<70 or bb[1]<110 or bb[2]>990 or bb[3]>675):
     errors.append(f"R{h}/{k}/{a}/{profile}: review crop {bb}")
for n in range(1,6):
 g=Image.open(OUT/"visual"/f"familie_{n:02}.gif")
 if g.n_frames!=8:errors.append(f"GIF {n}: {g.n_frames}")
report={"render_samples":renders,"sheets":sheets,"effect_frames":cells,"distinct_frames_per_sheet":distinct,"errors":errors,
 "scope":"Preview only. Bounds and uniqueness do not certify visual perspective or production readiness."}
(OUT/"validation.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
# Detail boards make motion and nozzle stability directly inspectable.
for n in (11,15):
 out=Image.new("RGB",(2080,660),C.BG)
 for row,profile in enumerate(("normal","movement","dodge")):
  for f in range(8):
   im,_=C.frame_source(n,profile,f)
   pic=C.bg(im.crop((55,65,410,380))).resize((250,190),Image.Resampling.LANCZOS)
   x=f*260;y=row*220
   out.paste(pic,(x+5,y+24))
   C.label(out,(x+5,y+4),f"A{n:02} · {profile} · {f+1}",14)
 out.save(OUT/"visual"/f"detail_frames_A{n:02}.png")
print(f"{renders} Renderprüfungen, {sheets} Sheets, {cells} Frames, {len(errors)} Fehler")
if errors:print("\n".join(errors[:20]))

if errors: raise SystemExit(1)
