"""Bounded champion sheet playback and six-stage summoning presentation."""
from collections import OrderedDict
from functools import lru_cache
import math
import json
import pygame
import mobile_assets
from champion_assets import load_sheets, ROOT

PHASES = ("activation", "accumulation", "rarity", "materialization", "reveal", "settle")
BOUNDARIES = (0.13, 0.32, 0.46, 0.66, 0.88, 1.0)
COLORS = {"C": (155, 205, 225), "R": (72, 179, 255),
          "E": (194, 100, 255), "L": (255, 191, 83)}
FX_DIR = ROOT / "champions" / "summon_fx" / "v2"


class SheetCache:
    def __init__(self, budget=48 * 1024 * 1024):
        self.budget = budget
        self.bytes = 0
        self.items = OrderedDict()

    def get(self, path, grid, cell, size):
        size = max(8, min(384, int(size)))
        # Buckets keep resize and UI layout changes from proliferating surfaces.
        size = min(384, ((size + 15) // 16) * 16)
        key = (str(path), tuple(grid), size)
        if key in self.items:
            self.items.move_to_end(key)
            return self.items[key][0]
        image = mobile_assets.load_image(path)
        if pygame.display.get_surface():
            image = image.convert_alpha()
        cols, rows = grid
        w = max(1, round(cell[0] * size / max(cell)))
        h = max(1, round(cell[1] * size / max(cell)))
        image = pygame.transform.smoothscale(image, (w * cols, h * rows))
        cost = image.get_pitch() * image.get_height()
        while self.items and self.bytes + cost > self.budget:
            _, (_, old_cost) = self.items.popitem(last=False)
            self.bytes -= old_cost
        if cost <= self.budget:
            self.items[key] = (image, cost)
            self.bytes += cost
        return image

    def clear(self):
        self.items.clear()
        self.bytes = 0


CACHE = SheetCache()


@lru_cache(maxsize=1)
def runtime_manifest():
    path = ROOT / "champions" / "runtime_v1" / "manifest.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def frame(champion, clip, seconds, size, loop=None):
    sheets = load_sheets(champion)
    spec = sheets.get(clip)
    if not spec:
        return None
    runtime = runtime_manifest().get(champion, {}).get(clip)
    path, grid, cell = spec.path, spec.grid, spec.cell
    if runtime:
        path = ROOT / "champions" / "runtime_v1" / runtime["file"]
        grid, cell = tuple(runtime["grid"]), tuple(runtime["cell"])
    sheet = CACHE.get(path, grid, cell, min(size, max(cell)))
    cols, _ = grid
    cw, ch = sheet.get_width() // cols, sheet.get_height() // grid[1]
    if spec.frames == 1:
        index = 0
    else:
        index = max(0, int(seconds * spec.fps))
        repeat = spec.loop if loop is None else loop
        index = index % spec.frames if repeat else min(index, spec.frames - 1)
    return sheet.subsurface(((index % cols) * cw, (index // cols) * ch, cw, ch))


def fx_frame(phase, seconds, size):
    sheet = CACHE.get(FX_DIR / (PHASES[phase] + ".png"), (4, 4), (160, 160), size)
    cell = sheet.get_width() // 4
    i = int(max(0, seconds) * 20) % 16
    return sheet.subsurface(((i % 4) * cell, (i // 4) * cell, cell, cell))


def phase_at(progress):
    start = 0.0
    for i, end in enumerate(BOUNDARIES):
        if progress < end or i == len(BOUNDARIES) - 1:
            return i, min(1.0, max(0.0, (progress - start) / (end - start)))
        start = end


@lru_cache(maxsize=3)
def background(size, color):
    w, h = size
    surface = pygame.Surface(size)
    surface.fill((7, 6, 19))
    cx, cy, radius = w // 2, int(h * .46), min(w, h)
    for r in range(32, 0, -1):
        tint = tuple(min(255, base + int(c * (33-r) / 650)) for base, c in zip((7, 6, 19), color))
        pygame.draw.circle(surface, tint, (cx, cy), int(radius * r / 55))
    return surface


def draw_ceremony(screen, progress, seconds, results, lookup, legacy_sprite=None):
    """Visual only. Results were committed before this function is called."""
    w, h = screen.get_size()
    phase, local = phase_at(progress)
    if not results:
        return
    if phase == 4:
        item = results[min(len(results)-1, int(local * len(results)))]
    elif phase == 5:
        item = results[-1]
    else:
        item = results[0]
    unit = lookup(item["key"])
    rarity = unit.get("rarity", "C") if unit else "C"
    color = COLORS.get(rarity, COLORS["C"])
    screen.blit(background((w, h), color), (0, 0))
    cx, cy = w // 2, int(h * .46)
    radius = min(w, h)
    effect = fx_frame(phase, seconds, min(radius, 384))
    effect = pygame.transform.smoothscale(effect, (int(radius*.83), int(radius*.83)))
    screen.blit(effect, effect.get_rect(center=(cx, cy)))
    key = item["key"]
    if phase >= 3:
        if key in ("ingenieur", "lyra", "nova", "kuroi", "lunara", "solaris"):
            if phase >= 4:
                individual = frame(key, "summon_effect", seconds, min(300, int(radius*.65)))
                if individual:
                    screen.blit(individual, individual.get_rect(center=(cx, cy)))
            body = frame(key, "idle", seconds, min(384, int(radius*.68)))
        else:
            body = legacy_sprite(key, min(320, int(radius*.68))) if legacy_sprite else None
        if body:
            if phase == 3:
                body = body.copy()
                body.set_alpha(int(255 * min(1.0, local * 1.6)))
            screen.blit(body, body.get_rect(center=(cx, cy)))
    if phase >= 5:
        font = pygame.font.Font(None, max(20, int(h*.055)))
        label = font.render((unit or {}).get("name", key.upper()), True, color)
        screen.blit(label, label.get_rect(center=(cx, int(h*.83))))
        small = pygame.font.Font(None, max(16, int(h*.03)))
        detail = small.render(rarity + ("  ·  NEU" if item.get("new") else ""), True, color)
        screen.blit(detail, detail.get_rect(center=(cx, int(h*.89))))
    font = pygame.font.Font(None, max(16, int(h*.028)))
    hint = font.render("TIPPEN / KLICKEN ZUM ÜBERSPRINGEN", True, (205, 196, 224))
    screen.blit(hint, hint.get_rect(center=(cx, int(h*.95))))
