"""Load the production normal-enemy atlases without modifying their source PNGs."""
from functools import lru_cache
import json
from pathlib import Path
from statistics import median

import pygame
import mobile_assets
from PIL import Image

from normal_enemy_combat import PROFILES, DEATH_SECONDS, IMPACT_SECONDS, HURT_SECONDS

ROOT = Path(__file__).with_name("new_normal_enemy_assets")
_layout_path = Path(__file__).with_name("normal_enemy_layout.json")
LAYOUTS = json.loads(_layout_path.read_text(encoding="utf-8")) if _layout_path.exists() else {}
GRIDS = {"idle": (4, 4), "move": (8, 4), "attack": (4, 4),
         "hurt": (4, 2), "death": (4, 4), "fx_projectile": (4, 4),
         "fx_impact": (4, 4)}
FILES = {"hurt": "damage_taken"}
# Visible idle widths in world pixels, matching the existing combat scale.
WIDTHS = {"skitter": 46, "shard": 50, "husk": 62, "wraith": 52,
          "stalker": 68, "medusa": 64, "carrier": 110, "eye": 66,
          "crystal": 58, "hive": 78, "lancer": 112, "interceptor": 150}
GROUNDED = {"skitter", "stalker"}


def _read(kind, state):
    cols, rows = GRIDS[state]
    path = ROOT / ("enemy_" + kind) / (FILES.get(state, state) + ".png")
    with Image.open(mobile_assets.source(path)) as source:
        image = source.convert("RGBA")
        baked = source.info.get("cs_canvas") == "1"
    if image.width % cols or image.height % rows:
        raise ValueError(f"Invalid atlas grid: {path}")
    w, h = image.width // cols, image.height // rows
    if baked:
        sheet = _surface(image)
        return tuple(sheet.subsurface((i % cols * w, i // cols * h, w, h))
                     for i in range(cols * rows)), None
    cells, boxes = [], []
    for i in range(cols * rows):
        x, y = (i % cols) * w, (i // cols) * h
        cell = image.crop((x, y, x + w, y + h))
        threshold = 0 if state.startswith("fx_") else 16
        box = cell.getchannel("A").point(
            lambda a: 255 if a > threshold else 0).getbbox()
        if box is None:
            raise ValueError(f"Empty atlas cell {i}: {path}")
        cells.append(cell)
        boxes.append(box)
    return cells, boxes


@lru_cache(maxsize=12)
def _idle_size(kind):
    if kind in LAYOUTS:
        return tuple(LAYOUTS[kind]["idle_size"])
    _, boxes = _read(kind, "idle")
    x0, y0, x1, y1 = boxes[0]
    return x1 - x0, y1 - y0


def _surface(image):
    return pygame.image.frombytes(image.tobytes(), image.size, "RGBA")


def _resize(image, size):
    if mobile_assets.APK:
        return _surface(image.resize(size, Image.Resampling.BILINEAR))
    return pygame.transform.smoothscale(_surface(image), size)


def layout(kind, boxes, idle_size):
    """Source-to-world scale and the fixed anchor for an entire clip."""
    idle_w, idle_h = idle_size
    scale = WIDTHS[kind] / idle_w
    height = median(b[3] - b[1] for b in boxes[:4])
    factor = idle_h * scale / max(1, height)
    body_h = idle_h * scale
    canvas_size = (tuple(LAYOUTS[kind]["canvas"]) if kind in LAYOUTS else
                   (max(8, round(WIDTHS[kind] * 2.8)), max(8, round(body_h * 2.8))))
    first = boxes[0]
    ax = (first[0] + first[2]) / 2
    ay = ((first[3] - idle_h * scale / (2 * factor)) if kind in GROUNDED
          else (first[1] + first[3]) / 2)
    return factor, (ax, ay), canvas_size


@lru_cache(maxsize=24)
def clip(kind, state):
    """Return small, consistently anchored surfaces. No source atlas is retained."""
    if kind not in PROFILES or state not in GRIDS:
        return ()
    if state.startswith("fx_") and not PROFILES[kind].projectile:
        return ()
    cells, boxes = _read(kind, state)
    if boxes is None:
        return cells
    if state.startswith("fx_"):
        size = (64, 64) if state == "fx_impact" else (48, 48)
        return tuple(_resize(c, size) for c in cells)
    # Each sheet may have a different source cell size. Use the first poses
    # to recover the body scale, leaving the full attack/death motion intact.
    if kind not in LAYOUTS and state == "idle":
        idle_size = (boxes[0][2] - boxes[0][0], boxes[0][3] - boxes[0][1])
    else:
        idle_size = _idle_size(kind)
    factor, (ax, ay), canvas_size = layout(kind, boxes, idle_size)
    result = []
    for cell, box in zip(cells, boxes):
        crop = cell.crop(box)
        size = (max(1, round(crop.width * factor)),
                max(1, round(crop.height * factor)))
        sprite = _resize(crop, size)
        canvas = pygame.Surface(canvas_size, pygame.SRCALPHA)
        x = round(canvas_size[0] / 2 + (box[0] - ax) * factor)
        y = round(canvas_size[1] / 2 + (box[1] - ay) * factor)
        canvas.blit(sprite, (x, y))
        result.append(canvas)
    return tuple(result)


@lru_cache(maxsize=6)
def _flipped(kind, state):
    return tuple(pygame.transform.flip(frame, True, False) for frame in clip(kind, state))


def frame(kind, state, elapsed, *, facing_right=False):
    frames = _flipped(kind, state) if facing_right else clip(kind, state)
    if not frames:
        return None, 0
    if state == "attack":
        duration = PROFILES[kind].duration
        index = min(len(frames) - 1, max(0, int(elapsed / duration * len(frames))))
    elif state == "hurt":
        index = min(len(frames) - 1, max(0, int(elapsed / HURT_SECONDS * len(frames))))
    elif state == "death":
        index = min(len(frames) - 1, max(0, int(elapsed / DEATH_SECONDS * len(frames))))
    else:
        fps = 16. if state == "move" else 8.
        index = int(max(0., elapsed) * fps) % len(frames)
    return frames[index], index


@lru_cache(maxsize=256)
def _scaled_frame(kind, state, index, right, bucket):
    frames = _flipped(kind, state) if right else clip(kind, state)
    image = frames[index]
    return pygame.transform.smoothscale(image, (
        max(2, image.get_width() * bucket // 8),
        max(2, image.get_height() * bucket // 8)))


def scaled_frame(kind, state, index, right, scale):
    bucket = max(1, round(scale * 8))
    if bucket == 8:
        return (_flipped(kind, state) if right else clip(kind, state))[index]
    return _scaled_frame(kind, state, index, right, bucket)


def fx_frame(kind, state, elapsed, duration):
    frames = clip(kind, state)
    return frames[min(len(frames) - 1, max(0, int(elapsed / duration * len(frames))))] if frames else None


@lru_cache(maxsize=96)
def _fx_surface(kind, state, index, size, angle):
    image = clip(kind, state)[index]
    image = pygame.transform.smoothscale(image, (size, size))
    if angle:
        image = pygame.transform.rotate(image, angle)
    return image


def draw_fx(surface, kind, state, center, elapsed, duration, scale, angle=0):
    frames = clip(kind, state)
    if not frames:
        return
    index = min(len(frames) - 1, max(0, int(elapsed / duration * len(frames))))
    size = max(4, round((64 if state == "fx_impact" else 48) * scale))
    angle = int(round(angle / 10) * 10) % 360
    image = _fx_surface(kind, state, index, size, angle)
    surface.blit(image, image.get_rect(center=(round(center[0]), round(center[1]))))
