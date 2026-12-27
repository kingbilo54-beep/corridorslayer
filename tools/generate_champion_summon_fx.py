"""Generate original transparent, animated summoning FX sheets. No character art."""
from pathlib import Path
import math
import random
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1] / "champions" / "summon_fx" / "v2"
N, CELL, COLS = 16, 160, 4


def make_frame(phase, t):
    scale = 2
    n = CELL * scale
    im = Image.new("RGBA", (n, n))
    d = ImageDraw.Draw(im)
    rng = random.Random(481 + phase)
    cx = cy = n / 2
    colors = [(93, 220, 255), (110, 142, 255), (216, 112, 255),
              (175, 239, 255), (255, 108, 225), (255, 202, 130)]
    color = colors[phase]
    def pt(r, a, squash=1):
        return (cx + r * math.cos(a), cy + r * math.sin(a) * squash)
    def line(points, alpha, width=2):
        d.line(points, fill=(*color, alpha), width=width, joint="curve")
    # Rotating segmented rings, radial circuitry and orbiting sparks.
    for ring in range(3 + (phase >= 2)):
        radius = (27 + ring * 22) * scale
        spin = t * (1 if ring % 2 else -1) * math.tau + ring * 0.45
        for k in range(8 + phase * 2):
            a = spin + k * math.tau / (8 + phase * 2)
            line([pt(radius, a + j * 0.012, .83) for j in range(12)],
                 165 + ring * 17, 2 + ring)
            if k % 2 == 0:
                line([pt(radius - 6, a, .83), pt(radius + 7, a, .83)], 210, 2)
    for i in range(24 + phase * 8):
        a0, offset, speed = rng.random() * math.tau, rng.random(), rng.uniform(.7, 1.5)
        p = (offset + t * speed) % 1
        radius = (1 - p) * 145 + 8
        a = a0 + p * (1.1 + phase * .22)
        x, y = pt(radius, a, .83)
        x0, y0 = pt(min(155, radius + 9), a - .04, .83)
        line([(x0, y0), (x, y)], int(65 + 175 * math.sin(math.pi * p)), 2)
        d.ellipse((x-2, y-2, x+2, y+2), fill=(*color, 230))
    if phase in (2, 4, 5):
        for k in range(6):
            a = k * math.tau / 6 + t * math.tau
            line([pt(14, a), pt(25, a+.18), pt(31, a)], 230, 3)
    glow = im.filter(ImageFilter.GaussianBlur(7))
    glow = Image.alpha_composite(glow, im)
    return glow.resize((CELL, CELL), Image.Resampling.LANCZOS)


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    for phase, name in enumerate(("activation", "accumulation", "rarity",
                                  "materialization", "reveal", "settle")):
        sheet = Image.new("RGBA", (CELL * COLS, CELL * (N // COLS)))
        for i in range(N):
            sheet.paste(make_frame(phase, i / N), ((i % COLS) * CELL, (i // COLS) * CELL))
        sheet.save(ROOT / (name + ".png"), optimize=True)


if __name__ == "__main__":
    main()
