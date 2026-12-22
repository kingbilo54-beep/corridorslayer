"""Prepare approved V2 housings and painted plasma for the modular renderer.

Run from the project root with Pillow, NumPy, OpenCV and SciPy installed.
Only writes the separate runtime export; original artwork is never modified.
"""
from pathlib import Path
import json
import math
import sys

import cv2
import numpy as np
from PIL import Image, ImageChops
from scipy.ndimage import gaussian_filter1d

ROOT = Path(__file__).resolve().parents[1]
V2 = ROOT / "artifacts/SHP04_05_REVISION_V2"
PAINT = ROOT / "artifacts/SHP04_05_A15_DIMENSION_REVIEW"
OUT = ROOT / "ship_assets/modular_engines_v2"
FRAME = 320
ANCHOR = (307, 160)
FRAMES = 16
AXES = [23, 23, 24, 24, 24, 24, 25, 25, 24, 23, 22, 22]
MOUNTS = [(450,530),(420,550),(405,525),(430,525),(450,570),(435,520),
          (460,545),(485,550),(495,540),(505,535),(555,550),(620,555)]
RATIOS = [.185,.198,.220,.250,.280]
FACTORS = [.94,.97,.99,1.,1.,1.02,1.02,1.04,1.04,1.05,1.07,1.08]
SIZE_FACTOR = 1.25


def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def read_paint(kind):
    # The approved painting is sampled in its own axis. Premultiplication
    # prevents dark fringes when resampling its transparent edges.
    im = np.asarray(Image.open(PAINT / f"plasma_{kind}_source.png").convert("RGBA"),
                    dtype=np.float32) / 255
    im[:,:,:3] *= im[:,:,3:4]
    root = np.array([1695., 655.])
    a = math.radians(20)
    u = np.array([math.cos(a), math.sin(a)])
    n = np.array([-u[1], u[0]])
    yy, xx = np.mgrid[:im.shape[0], :im.shape[1]].astype(np.float32)
    ds = (root[0]-xx)*u[0]+(root[1]-yy)*u[1]
    qs = (xx-root[0])*n[0]+(yy-root[1])*n[1]
    valid = im[:,:,3] >= 100/255
    end = float(np.percentile(ds[valid], 99.7))
    centers, widths = [], []
    ts = np.linspace(0, 1, 101)
    for t in ts:
        q = qs[valid & (abs(ds-t*end)<18)]
        if len(q):
            lo, hi = np.percentile(q, [1, 99])
            centers.append((lo+hi)/2); widths.append(max(20, hi-lo))
        else:
            centers.append(centers[-1] if centers else 0)
            widths.append(widths[-1] if widths else 350)
    return im, root, u, n, end, ts, gaussian_filter1d(centers, 1.2), gaussian_filter1d(widths, 1.2)


def sample_paint(source, t, side):
    im, root, u, n, end, ts, centers, widths = source
    t = np.clip(t, 0, 1)
    q = np.interp(t, ts, centers) + side*np.interp(t, ts, widths)
    x = (root[0]-t*end*u[0]+q*n[0]).astype(np.float32)
    y = (root[1]-t*end*u[1]+q*n[1]).astype(np.float32)
    return cv2.remap(im, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)


def tint(premul, family):
    # Retain white-hot cores; shift the painted midtones for each family.
    rgb = premul[:,:,:3]
    r, g, b = rgb[:,:,0], rgb[:,:,1], rgb[:,:,2]
    if family == 0:
        rgb[:,:,0] = r*.42; rgb[:,:,1] = np.minimum(b, g*.94+r*.24)
    elif family == 1:
        rgb[:,:,0] = r*.66; rgb[:,:,1] = np.minimum(b, g*.97+r*.12)
    elif family == 2:
        rgb[:,:,0] = np.minimum(b, r*.86+b*.10); rgb[:,:,1] = g*.85
    elif family == 3:
        rgb[:,:,0] = r*.76; rgb[:,:,1] = np.minimum(b, g*.94+r*.07)
    return premul


def plasma_frame(paints, family, width_ratio, profile, frame):
    yy, xx = np.mgrid[:FRAME, :FRAME].astype(np.float32)
    length = 292.
    d = (ANCHOR[0]-xx)/length
    q = yy-ANCHOR[1]
    u = np.clip(d, 0, 1)
    phase = 2*math.pi*frame/FRAMES
    # Advect the painted structure away from the nozzle, with a fixed root.
    bend = (np.sin(2*math.pi*2*u-phase)-np.sin(-phase)) * u * .035
    # Match the approved broad nozzle mouth and taper the plasma toward its
    # tail. Sampling at a constant width would turn the painted plume into a
    # rectangular beam after normalizing the source slices.
    envelope = np.interp(u, [0,.06,.19,.34,.52,.70,.88,1],
                         [.78,.95,1.18,1.05,.74,.38,.12,.02])
    width = length*width_ratio
    qn = q / np.maximum(1., width*envelope) - bend
    ripple = .023*np.sin(2*math.pi*3*u-phase*2)*np.sin(math.pi*u)
    sample_u = np.clip(u+ripple, 0, 1)
    normal = sample_paint(paints[0], sample_u, qn)
    if profile == "movement":
        mix = .30+.12*(1+np.sin(2*math.pi*2*u-phase*2))
    elif profile == "dodge":
        # A travelling, single pulse over a continuous normal baseline.
        local_t = frame/(FRAMES-1)-u*.20
        mix = smooth(0, .22, local_t)*(1-smooth(.56, .80, local_t))
    else:
        mix = .08*(1+np.sin(2*math.pi*u-phase))*np.sin(math.pi*u)
    boosted = sample_paint(paints[1], sample_u, qn)
    mixed = normal*(1-np.asarray(mix)[...,None])+boosted*np.asarray(mix)[...,None]
    mixed = tint(mixed, family)
    lateral = np.clip(abs(q)/max(1., .48*width), 0, 1)
    start = (-.12+.13*lateral**2)*width/length
    fade = smooth(start, start+.055*width/length, d)*(1-smooth(.97, 1.025, d))
    mixed *= fade[:,:,None]
    alpha = np.clip(mixed[:,:,3:4], 0, 1)
    rgb = mixed[:,:,:3]/np.maximum(alpha, 1e-6)
    rgba = np.uint8(np.clip(np.concatenate((rgb, alpha), axis=2)*255+.5, 0, 255))
    rgba[rgba[:,:,3] < 2] = 0
    return Image.fromarray(rgba)


def outline(alpha):
    contours, _ = cv2.findContours(np.uint8(alpha > 16), cv2.RETR_EXTERNAL,
                                    cv2.CHAIN_APPROX_SIMPLE)
    return [p for contour in contours for p in contour.reshape(-1, 2)]


def write_outlines(folder):
    """Store compact alpha hulls for fitting the complete ship in UI panels."""
    path = folder / "metadata.json"
    meta = json.loads(path.read_text(encoding="utf-8"))
    body = np.asarray(Image.open(folder / "body.png").convert("RGBA"))[:,:,3]
    body_points = outline(body)
    points = []
    fw, fh = meta["frame_px"]
    for profile in ("normal", "movement", "dodge"):
        sheet = np.asarray(Image.open(folder / (profile + ".png")).convert("RGBA"))[:,:,3]
        for frame in range(meta["frames"]):
            x, y = (frame % 4)*fw, (frame // 4)*fh
            points.extend(outline(sheet[y:y+fh, x:x+fw]))
    meta["body_outline_px"] = cv2.convexHull(np.asarray(body_points, np.int32)).reshape(-1, 2).tolist()
    meta["plasma_outline_px"] = cv2.convexHull(np.asarray(points, np.int32)).reshape(-1, 2).tolist()
    path.write_text(json.dumps(meta, indent=2), encoding="utf-8")


def build():
    paints = [read_paint("normal"), read_paint("boost")]
    geometry = json.loads((V2 / "geometry.json").read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {"schema": 1, "housing_scale": SIZE_FACTOR, "axes_deg": AXES,
                "mounts_px": MOUNTS, "ratios": RATIOS, "hull_factors": FACTORS,
                "gun_ratios": [.145,.153,.168,.187,.210],
                "gun_hull_factors": [1.,1.,1.02,1.,1.02,1.02,1.01,1.03,1.02,1.01,1.04,1.05],
                "stages": {}}
    for level in range(1, 16):
        stage = f"A{level:02d}"
        folder = OUT / stage
        (folder / "mobile").mkdir(parents=True, exist_ok=True)
        vm = json.loads((V2 / f"layers/{stage}/metadata.json").read_text(encoding="utf-8"))
        body_path = V2 / f"energy_extended/housing/{stage}.png"
        body = Image.open(body_path).convert("RGBA")
        if level == 15:
            body = Image.open(PAINT / "A15_V2_housing_cutout.png").convert("RGBA")
        # Remove invisible RGB before cropping and exporting.
        arr = np.array(body); arr[arr[:,:,3] == 0, :3] = 0
        body = Image.fromarray(arr)
        front = np.array(vm["front_px"])
        aft = np.array(vm["aft_px"])
        v = (front-aft)/np.linalg.norm(front-aft)
        n = np.array([-v[1], v[0]])
        ys, xs = np.nonzero(arr[:,:,3] > 128)
        cross = xs*n[0]+ys*n[1]
        height = float(np.percentile(cross, 99.5)-np.percentile(cross, .5))
        box = body.getchannel("A").getbbox()
        if not box: raise ValueError(f"Empty housing {stage}")
        body = body.crop(box)
        body.save(folder / "body.png", compress_level=6)
        body.resize((max(1,round(body.width/2)),max(1,round(body.height/2))),
                    Image.Resampling.LANCZOS).save(folder / "mobile/body.png", compress_level=6)
        family = (level-1)//3
        length = geometry[stage]["bodyw"]*.5 * [.70,.78,.83,.88,.90][family]
        nozzle_count = len(vm["nozzles_px"])
        width = height * [.64,.86,.90,.92,1.08][family] / nozzle_count
        ratio = width/length
        # Keep the whole painted silhouette inside the fixed cell.
        if ratio*292 > FRAME-16:
            raise ValueError(f"{stage}: plasma width exceeds frame ({ratio*292})")
        for profile in ("normal", "movement", "dodge"):
            sheet = Image.new("RGBA", (FRAME*4, FRAME*4))
            small = Image.new("RGBA", (FRAME*2, FRAME*2))
            for f in range(FRAMES):
                cell = plasma_frame(paints, family, ratio, profile, f)
                sheet.paste(cell, ((f%4)*FRAME, (f//4)*FRAME))
                thumb = cell.resize((FRAME//2, FRAME//2), Image.Resampling.LANCZOS)
                small.paste(thumb, ((f%4)*(FRAME//2), (f//4)*(FRAME//2)))
            sheet.save(folder / f"{profile}.png", compress_level=5)
            small.save(folder / f"mobile/{profile}.png", compress_level=5)
        meta = {"level": level, "family": family+1, "body_bounds_v2_px": list(box),
                "front_px": (front-np.array(box[:2])).tolist(),
                "nozzles_px": (np.array(vm["nozzles_px"])-np.array(box[:2])).tolist(),
                "source_angle_deg": math.degrees(math.atan2(v[1],v[0])),
                "reference_width_px": geometry[stage]["bodyw"]*.5,
                "plasma_length_px": length, "frame_px": [FRAME,FRAME], "anchor_px": list(ANCHOR),
                "frames": FRAMES, "columns": 4, "fps": 24, "dodge_seconds": .6}
        (folder / "metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        write_outlines(folder)
        manifest["stages"][stage] = f"{stage}/metadata.json"
        print(f"{stage}: {nozzle_count} nozzles, {width:.1f}px plasma", flush=True)
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


if __name__ == "__main__":
    if "--bounds-only" in sys.argv:
        for stage in range(1, 16):
            write_outlines(OUT / f"A{stage:02d}")
    else:
        build()
