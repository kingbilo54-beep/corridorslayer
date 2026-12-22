"""Post-process generated SHP-02 art and build non-runtime previews.

No artwork is drawn by this tool. Masks separate pixels from the supplied
generated master; existing cannon/engine sprites are used only in previews.
Run from the project root with python -B ship_assets/modular_v1/build_assets.py 8.
"""
import argparse
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SIZE = (2048, 1536)
FIT = (1920, 1408)
RESAMPLE = Image.Resampling.LANCZOS
GUN = (1, 4, 7, 10, 12)
ENGINE = (1, 4, 7, 10, 13)
LIMITS = [
    [1,2,2,2,2,2,2,2], [3,4,3,4,3,3,4,4],
    [4,5,4,6,4,4,5,6], [5,6,6,8,5,6,6,7],
    [6,7,7,10,6,7,7,8], [7,8,8,11,7,8,8,9],
    [8,9,9,12,8,9,9,10], [9,10,10,13,9,10,10,11],
    [10,11,11,14,10,11,11,12], [11,12,12,18,11,12,12,13],
    [13,14,14,23,13,14,14,14], [15,15,15,27,15,15,15,15],
]

def tier(level):
    return min(4, max(0, (int(level)-1)//3))

def rgba(path):
    with Image.open(path) as im:
        return im.convert("RGBA")

def save(im, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)

def font(size):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()

def add_sprite(canvas, sprite, pivot, target, scale):
    size = tuple(max(1, round(v*scale)) for v in sprite.size)
    sprite = sprite.resize(size, RESAMPLE)
    xy = (round(target[0]-pivot[0]*scale), round(target[1]-pivot[1]*scale))
    canvas.alpha_composite(sprite, dest=xy)
    return lambda p: [round(xy[0]+p[0]*scale, 2), round(xy[1]+p[1]*scale, 2)]

def visible_bbox(im):
    return im.getchannel("A").point(lambda x: 255 if x >= 32 else 0).getbbox()

def build(level):
    folder = HERE / f"hull_{level:02d}"
    cfg = json.loads((folder/"production.json").read_text(encoding="utf-8-sig"))
    src = rgba(folder/"source.png")
    alpha = src.getchannel("A").point(lambda a: 0 if a < 8 else a)
    src.putalpha(alpha)
    bbox = visible_bbox(src)
    if not bbox:
        raise ValueError("Empty generated source")
    crop = src.crop(bbox)
    scale = min(FIT[0]/crop.width, FIT[1]/crop.height)
    resized = crop.resize((round(crop.width*scale), round(crop.height*scale)), RESAMPLE)
    ox, oy = (SIZE[0]-resized.width)//2, (SIZE[1]-resized.height)//2
    full = Image.new("RGBA", SIZE)
    full.alpha_composite(resized, dest=(ox,oy))
    sx, sy = resized.width/crop.width, resized.height/crop.height
    def point(p):
        return [round(ox+(p[0]-bbox[0])*sx), round(oy+(p[1]-bbox[1])*sy)]
    def mask(polys):
        out = Image.new("L", SIZE)
        draw = ImageDraw.Draw(out)
        for poly in polys:
            draw.polygon([tuple(point(p)) for p in poly], fill=255)
        return out
    armor_mask = mask(cfg["foreground_polygons"])
    socket_mask = mask(cfg["socket_polygons"])
    # Disjoint pixel ownership keeps the assembled hull identical to the master.
    from PIL import ImageChops
    socket_mask = ImageChops.subtract(socket_mask, armor_mask)
    hull_mask = ImageChops.invert(ImageChops.lighter(socket_mask, armor_mask))
    empty = Image.new("RGBA", SIZE)
    hull = Image.composite(full, empty, hull_mask)
    sockets = Image.composite(full, empty, socket_mask)
    armor = Image.composite(full, empty, armor_mask)
    for name, im in (("hull",hull), ("sockets",sockets), ("foreground_armor",armor)):
        save(im, folder/"layers"/(name+".png"))
    gun_at, engine_at = point(cfg["cannon_anchor"]), point(cfg["engine_anchor"])
    view = "standard" if level <= 10 else "spaet"
    engine_meta = json.loads((ROOT/"antriebe/Antriebsgrafiken_LVL1-12/meta.json").read_text(encoding="utf-8-sig"))
    placements = {}
    def compose(k, a):
        kt, at = tier(k), tier(a)
        kl, al = GUN[kt], ENGINE[at]
        gun_root = ROOT/"Corridor_Slayer_Spielerwaffen"/f"kanone_{kl:02d}"
        gun_meta = json.loads((gun_root/"waffe.json").read_text(encoding="utf-8-sig"))["views"][view]
        gun = rgba(gun_root/view/"cannon_idle.png")
        engine_dir = ROOT/"antriebe/Antriebsgrafiken_LVL1-12/ebenen"
        engine = rgba(engine_dir/f"engine_lvl{al:02d}_body_512x384.png")
        body = full.crop(visible_bbox(full))
        width = body.width
        es = width*(.105+.007*at) / (visible_bbox(engine)[2]-visible_bbox(engine)[0])
        gs = width*(.115+.010*kt) / gun.width
        out = Image.new("RGBA", SIZE)
        # Reuse frame zero of the existing engine effects behind the hull.
        for kind in ("glow", "flame"):
            atlas = rgba(engine_dir/f"engine_lvl{al:02d}_{kind}_8frames_512x384.png")
            add_sprite(out, atlas.crop((0, 0, 512, 384)),
                       engine_meta["stufen"][str(al)]["anchor"], engine_at, es)
        out.alpha_composite(hull)
        out.alpha_composite(sockets)
        ep = engine_meta["stufen"][str(al)]["anchor"]
        ep_fn = add_sprite(out, engine, ep, engine_at, es)
        gp_fn = add_sprite(out, gun, gun_meta["mount_anchor_px"], gun_at, gs)
        out.alpha_composite(armor)
        key = f"K{k}_A{a}"
        placements[key] = {
            "visual_levels": [kl,al],
            "cannon_muzzle_px": gp_fn(gun_meta["muzzles_idle_px"][0]),
            "cannon_muzzles_px": [gp_fn(p) for p in gun_meta["muzzles_idle_px"]],
            "cannon_fire_direction_unit": gun_meta["fire_direction_unit"],
            "engine_nozzle_px": ep_fn(engine_meta["stufen"][str(al)]["flame_root_canvas"]),
        }
        return out
    kmax, amax = LIMITS[level-1][:2]
    combos = {"min_min":(1,1), "min_max":(1,amax), "max_min":(kmax,1),
              "max_max":(kmax,amax), "legacy_K15_A15":(15,15)}
    for name, (k,a) in combos.items():
        im = compose(k,a)
        im.thumbnail((1000,750), RESAMPLE)
        save(im, folder/"previews"/(name+".png"))
    for name, dims in (("shipyard", (480,360)), ("combat", (160,120))):
        im = compose(kmax,amax)
        im.thumbnail(dims, RESAMPLE)
        save(im, folder/"previews"/(name+".png"))
    meta = {
        "schema_version":1, "hull_level":level, "canvas_px":list(SIZE),
        "source_size_px":list(src.size), "source_bbox_px":list(bbox),
        "hull_bounds_px":[ox,oy,resized.width,resized.height],
        "pivot_px":[SIZE[0]//2,SIZE[1]//2], "view":view,
        "anchors_px":{"main_cannon":gun_at,"engine_body":engine_at},
        "layer_order":["rear_fx","hull","sockets","installed_modules","foreground_armor","front_fx"],
        "limits":dict(zip(["cannon","engine","shield","armor","reactor","hangar","radar","repair"],LIMITS[level-1])),
        "visual_tiers":{"gun":list(GUN),"engine":list(ENGINE)},
        "preview_placements":placements,
        "outer_mount_candidates_source_px":cfg["outer_mount_candidates"],
        "outer_mount_candidates_canvas_px":{k:point(v) for k,v in cfg["outer_mount_candidates"].items()},
        "outer_mount_candidates_status":"Reserved surfaces for future art, not final module placements.",
        "interior_reserved_source_px":cfg["interior_reserved"],
        "interior_reserved_canvas_px":{k:point(v) for k,v in cfg["interior_reserved"].items()},
        "interior_unlock":"Later decisions govern room access; all covers remain closed.",
        "legacy_display_policy":"Preview uses the actual K/A level through the five visual tiers even above the proposed hull cap. No profile data is changed. Runtime policy remains a separate decision.",
        "production_note":"Generated master split into disjoint transparent layers. Preview modules are existing project assets.",
    }
    (folder/"metadata.json").write_text(json.dumps(meta,indent=2),encoding="utf-8")
    print(f"H{level:02d}: {len(combos)} previews, {kmax} / {amax} maximum")

def overview():
    tiles=[]
    for level in range(1,13):
        path=HERE/f"hull_{level:02d}"/"previews"/"max_max.png"
        if path.exists():
            im=rgba(path)
            im.thumbnail((470,300),RESAMPLE)
            tiles.append((level,im))
    if not tiles: return
    sheet=Image.new("RGB",(1500,4*355),(22,28,40))
    draw=ImageDraw.Draw(sheet)
    for i,(level,im) in enumerate(tiles):
        x,y=(i%3)*500,(i//3)*355
        sheet.paste(im,(x+(500-im.width)//2,y+22),im)
        draw.text((x+14,y+3),f"H{level:02d}",font=font(18),fill=(160,232,245))
    save(sheet,HERE/"overview.png")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("levels",type=int,nargs="*")
    parser.add_argument("--overview",action="store_true")
    args=parser.parse_args()
    for n in args.levels:
        if not 1<=n<=12: raise ValueError(n)
        build(n)
    if args.overview: overview()
