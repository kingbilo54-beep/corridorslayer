"""Build isolated A15 review sprites and previews. Never changes the game assets."""
from pathlib import Path
import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import json
import math
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter1d

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
import pygame
from modular_ship_renderer import ModularShipRenderer

KEYS = ("00", "01", "02", "03", "03b", "05", "06", "07", "08", "09", "09b")
MODES = ("normal", "movement", "dodge")
ROWS = ((75, 292), (295, 526), (533, 886))
THICKNESS = (0.17, 0.23, 0.30)
SIZES = (25, 35, 45)
CELL = (448, 192)
ANCHOR = (420, 96)
REFERENCE_WIDTH = 800
DURATIONS = (80, 80, 90, 120, 90, 80, 100, 80, 80, 80, 90)
BG = (15, 20, 30)


def ease(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def extract(key, mode):
    """Register one painted row by its cyan nozzle and alpha silhouette."""
    im = np.array(Image.open(HERE/"sources"/f"key_{key}.png").convert("RGBA"))
    lo, hi = ROWS[mode]
    a = im[lo:hi].copy()
    r, g, b, alpha = np.moveaxis(a.astype(np.float32), -1, 0)
    white = (r > 150) & (g > 180) & (b > 200) & (alpha > 140)
    yy, xx = np.nonzero(white)
    root = float(np.quantile(xx, .999))
    root_y = float(np.median(yy[xx > root-25]))
    color = np.maximum.reduce((r, g, b))-np.minimum.reduce((r, g, b))
    solid = (alpha > 125) & (color > 35)
    _, xx = np.nonzero(solid)
    tail = float(np.quantile(xx, .002))
    band = solid & (np.indices(solid.shape)[1] > tail+.12*(root-tail)) & (
        np.indices(solid.shape)[1] < root-.08*(root-tail))
    yy, _ = np.nonzero(band)
    height = float(np.quantile(yy, .99)-np.quantile(yy, .01))
    score = np.maximum(0, np.minimum(r, b)-g-22)*np.maximum(0, r-150)*np.maximum(0, b-160)*(alpha/255)**2
    profile = gaussian_filter1d(score.sum(axis=0), 12)
    peak = float(np.argmax(profile[int(tail):int(root)])+int(tail))
    phase = (root-peak)/(root-tail)
    # Remove low-alpha dust at row boundaries, keeping the painted flame.
    y = np.arange(a.shape[0], dtype=np.float32)[:, None]
    x = np.arange(a.shape[1], dtype=np.float32)[None, :]
    edge = ease(0, 9, np.minimum(y, a.shape[0]-1-y))*ease(0, 7, np.minimum(x, a.shape[1]-1-x))
    alpha = alpha/255 * edge * (alpha >= 12)
    rgb = a[..., :3].astype(np.float32)/255
    prem = np.concatenate((rgb*alpha[..., None], alpha[..., None]), axis=2)
    return prem, dict(root_x=root, root_y=root_y, tail_x=tail, height=height, wave_phase=phase)


def make_frame(src, reg, mode, percent, median_height):
    """Resample the painted art into a stable, horizontal effect cell."""
    length = REFERENCE_WIDTH*percent/100/.939052
    sx = (reg["root_x"]-reg["tail_x"])/length
    sy = median_height/(length*THICKNESS[mode])
    yy, xx = np.mgrid[:CELL[1], :CELL[0]].astype(np.float32)
    d = ANCHOR[0]-xx
    mx = (reg["root_x"]-d*sx).astype(np.float32)
    my = (reg["root_y"]+(yy-ANCHOR[1])*sy).astype(np.float32)
    out = cv2.remap(src, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    out *= (ease(-6, 3, d)*(1-ease(length*.985, length*1.045, d)))[..., None]
    alpha = np.clip(out[..., 3:4], 0, 1)
    rgb = out[..., :3]/np.maximum(alpha, 1e-6)
    return Image.fromarray(np.uint8(np.clip(np.concatenate((rgb, alpha), axis=2)*255+.5, 0, 255)))


def save_sheets(frames, regs):
    out = HERE/"sheets"
    out.mkdir(exist_ok=True)
    for mode in MODES:
        for percent in SIZES:
            seq = frames[(mode, percent)]
            sheet = Image.new("RGBA", (CELL[0]*4, CELL[1]*3))
            for i, frame in enumerate(seq):
                sheet.paste(frame, ((i%4)*CELL[0], (i//4)*CELL[1]))
            sheet.save(out/f"{mode}_{percent}.png", compress_level=4)
    meta = dict(frame_px=CELL, columns=4, rows=3, frames=len(KEYS),
                anchor_px=ANCHOR, reference_hull_width_px=REFERENCE_WIDTH,
                exhaust_unit=[-.939052, -.343776], playback=dict(normal="loop", movement="loop", dodge="once"),
                preview_frame_durations_ms=DURATIONS, key_order=KEYS,
                source_registration=regs, note="All frames use separately generated painted key art; no interpolation.")
    (out/"metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


class ShipWithoutExhaust(ModularShipRenderer):
    """Use the production renderer on a private surface, omitting only old FX."""
    def _sprite(self, path, *args, **kwargs):
        if Path(path).name in ("flame_sheet.png", "glow_sheet.png"):
            return pygame.Surface((1, 1), pygame.SRCALPHA), (0, 0)
        return super()._sprite(path, *args, **kwargs)


def ship_at(renderer, size, width, center):
    surface = pygame.Surface(size, pygame.SRCALPHA)
    assert renderer.draw(surface, hull=12, gun=15, engine=15, center=center, width=width)
    image = Image.frombytes("RGBA", size, pygame.image.tobytes(surface, "RGBA"))
    mobile = renderer.mobile or width <= 800
    en = renderer.engine_meta(5)
    path = renderer._engine_path(15, "body", mobile)
    bounds = renderer._image_bounds(path)
    factor = 1/3 if mobile else 1
    scale = width*(.105+.007*4)/bounds.width
    mount = renderer.hull_point(12, "engine_body", center, width)
    root = (mount[0]+(en["nozzle_anchor_px"][0]-en["mount_anchor_px"][0])*factor*scale,
            mount[1]+(en["nozzle_anchor_px"][1]-en["mount_anchor_px"][1])*factor*scale)
    return image, root


def place_fx(fx, size, width, root):
    u = np.array([-.939052, -.343776], dtype=float)
    u /= np.linalg.norm(u)
    forward = -u
    side = np.array([u[1], -u[0]])
    scale = width/REFERENCE_WIDTH
    rx, ry = root
    ax, ay = ANCHOR
    v, w = forward, side
    coeff = (v[0]/scale, v[1]/scale, ax-(rx*v[0]+ry*v[1])/scale,
             w[0]/scale, w[1]/scale, ay-(rx*w[0]+ry*w[1])/scale)
    return fx.convert("RGBa").transform(size, Image.Transform.AFFINE, coeff,
                                         Image.Resampling.BICUBIC).convert("RGBA")


def font(n):
    try:
        return ImageFont.truetype("arialbd.ttf", n)
    except OSError:
        return ImageFont.load_default()


def gif(images, path, durations):
    # Shared palette avoids per-frame color shifts.
    samples = [images[i].resize((max(1, images[i].width//3), max(1, images[i].height//3)))
               for i in np.linspace(0, len(images)-1, min(6, len(images)), dtype=int)]
    palette_sample = Image.new("RGB", (max(x.width for x in samples), sum(x.height for x in samples)))
    y = 0
    for im in samples:
        palette_sample.paste(im, (0, y))
        y += im.height
    pal = palette_sample.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    indexed = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in images]
    indexed[0].save(path, save_all=True, append_images=indexed[1:], duration=list(durations),
                    loop=0, disposal=2, optimize=False)


def comparison(renderer, frames, width, label):
    cell = (round(width*1.86), round(width*.86))
    center = (round(cell[0]*.65), round(cell[1]*.57))
    ship, root = ship_at(renderer, cell, width, center)
    cells = {}
    for mode in MODES:
        for percent in SIZES:
            seq = []
            for fx in frames[(mode, percent)]:
                im = place_fx(fx, cell, width, root)
                im.alpha_composite(ship)
                bg = Image.new("RGBA", cell, BG+(255,))
                bg.alpha_composite(im)
                seq.append(bg.convert("RGB"))
            cells[(mode, percent)] = seq
    left = max(90, round(width*.24))
    top = max(30, round(width*.08))
    boards = []
    for f in range(len(KEYS)):
        board = Image.new("RGB", (left+3*cell[0], top+3*cell[1]), BG)
        d = ImageDraw.Draw(board)
        fs = max(13, round(width*.035))
        for col, percent in enumerate(SIZES):
            d.text((left+col*cell[0]+8, 6), f"{percent} %", fill="white", font=font(fs))
        for row, (mode, title) in enumerate(zip(MODES, ("Normal", "Bewegung", "Ausweichen"))):
            y = top+row*cell[1]
            d.text((4, y+5), title, fill=(210, 224, 240), font=font(fs))
            for col, percent in enumerate(SIZES):
                board.paste(cells[(mode, percent)][f], (left+col*cell[0], y))
        boards.append(board)
    path = HERE/"visual"/f"R12_A15_vergleich_{label}.gif"
    gif(boards, path, DURATIONS)
    boards[4].save(path.with_suffix(".png"))
    print(path.name, flush=True)


def background(renderer, frames):
    import campaign_system
    path = ROOT/campaign_system.planet_background_path(12, 1, str(ROOT/"bg"))
    # A single real campaign background, advancing at its original frame duration.
    with Image.open(path) as src:
        durations = []
        for i in range(src.n_frames):
            src.seek(i)
            durations.append(src.info.get("duration", 40))
        ends = np.cumsum(durations)
        samples = []
        size = (960, 540)
        ship, root = ship_at(renderer, size, 160, (380, 280))
        # Show all three modes at 35% in consecutive segments.
        for index in range(len(KEYS)*3):
            mode = MODES[index//len(KEYS)]
            f = index % len(KEYS)
            t = sum(DURATIONS[:f])/1000 + (index//len(KEYS))*sum(DURATIONS)/1000
            bg_index = int(np.searchsorted(ends, (t*1000)%ends[-1], side="right"))
            src.seek(bg_index)
            bg = src.convert("RGB")
            scale = max(size[0]/bg.width, size[1]/bg.height)
            bg = bg.resize((round(bg.width*scale), round(bg.height*scale)), Image.Resampling.LANCZOS)
            x, y = (bg.width-size[0])//2, (bg.height-size[1])//2
            bg = bg.crop((x, y, x+size[0], y+size[1])).convert("RGBA")
            fx = place_fx(frames[(mode, 35)][f], size, 160, root)
            fx.alpha_composite(ship)
            bg.alpha_composite(fx)
            ImageDraw.Draw(bg).text((14, 12), f"R12 / A15 · 35 % · {mode}", fill="white",
                                    stroke_width=2, stroke_fill=(10, 15, 25), font=font(16))
            samples.append(bg.convert("RGB"))
    path = HERE/"visual"/"R12_A15_kampfhintergrund.gif"
    gif(samples, path, DURATIONS*3)
    samples[5].save(path.with_suffix(".png"))
    print(path.name, flush=True)


def main():
    cv2.setNumThreads(2)
    (HERE/"visual").mkdir(exist_ok=True)
    sources, regs = {}, {}
    for mode_idx, mode in enumerate(MODES):
        regs[mode] = []
        sources[mode] = []
        for key in KEYS:
            art, reg = extract(key, mode_idx)
            sources[mode].append(art)
            regs[mode].append(reg)
    frames = {}
    for m, mode in enumerate(MODES):
        median_height = float(np.median([r["height"] for r in regs[mode]]))
        for percent in SIZES:
            frames[(mode, percent)] = [
                make_frame(art, reg, m, percent, median_height)
                for art, reg in zip(sources[mode], regs[mode])]
    save_sheets(frames, regs)
    pygame.init()
    pygame.display.set_mode((1, 1))
    renderer = ShipWithoutExhaust()
    comparison(renderer, frames, 160, "160px")
    comparison(renderer, frames, 420, "420px")
    background(renderer, frames)
    pygame.quit()


if __name__ == "__main__":
    main()
