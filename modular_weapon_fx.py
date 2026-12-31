"""Visual-only playback for the modular cannon effects and their authored anchors."""
from functools import lru_cache
import math
from pathlib import Path

import pygame
import mobile_assets

from modular_ship_renderer import SurfaceCache, mobile_default, motif
from ship_hardpoints import rotate_weapon_offset

ROOT = Path(__file__).resolve().parent / "ship_assets/modular_weapons_v1/effects"
_raw = SurfaceCache((12 if mobile_default() else 32) * 1024**2)
_frames = SurfaceCache((16 if mobile_default() else 32) * 1024**2)
_failed = set()
_FILES = {"projectile": "projectile.png", "muzzle": "muzzle_flash_sheet.png",
          "impact": "impact_sheet.png"}


@lru_cache(maxsize=1)
def _metadata():
    import json
    try:
        return json.loads((ROOT.parent / "metadata.json").read_text(encoding="utf-8-sig"))["effects"]
    except (OSError, ValueError, KeyError):
        return {}


def _key(level):
    return f"motif_{motif(level):02d}"


@lru_cache(maxsize=15)
def ready(level):
    key = _key(level)
    data = _metadata().get(key, {})
    return all(kind in data and (key, kind) not in _failed and (ROOT / key / filename).is_file()
               for kind, filename in _FILES.items())


def _asset(level, kind):
    return _metadata().get(_key(level), {}).get(kind)


def impact_duration(level):
    asset = _asset(level, "impact")
    return asset["frames"] / asset["fps"] if asset else 0.0


def flash_duration(level):
    asset = _asset(level, "muzzle")
    return asset["frames"] / asset["fps"] if asset else 0.0


def _sheet(key, kind):
    if (key, kind) in _failed:
        return None
    path = ROOT / key / _FILES[kind]
    def load():
        try:
            image = mobile_assets.load_image(path)
            return image.convert_alpha() if pygame.display.get_surface() else image
        except (OSError, pygame.error):
            _failed.add((key, kind))
            ready.cache_clear()
            return None
    return _raw.get(str(path), load)


def prepare(level):
    """Decode only the equipped family's sheets before entering combat."""
    if not ready(level):
        return False
    return all(_sheet(_key(level), kind) is not None for kind in _FILES)


def _frame(level, kind, age):
    asset = _asset(level, kind)
    if not asset:
        return None
    if kind == "projectile":
        return 0
    frame = int(max(0.0, age) * asset["fps"])
    return frame if frame < asset["frames"] else None


def _transformed(key, kind, frame, width, angle):
    asset = _metadata()[key][kind]
    sheet = _sheet(key, kind)
    if sheet is None:
        return None
    fw, fh = asset["frame_px"]
    columns = asset.get("columns", 1)
    if not 0 <= frame < asset.get("frames", 1):
        return None
    rect = pygame.Rect((frame % columns) * fw, (frame // columns) * fh, fw, fh)
    if not sheet.get_rect().contains(rect):
        return None
    height = max(2, round(width * fh / fw))
    image = pygame.transform.smoothscale(sheet.subsurface(rect), (width, height))
    ax, ay = asset["anchor_px"]
    offset = rotate_weapon_offset(((ax / fw - .5) * width, (ay / fh - .5) * height), angle)
    rotated = pygame.transform.rotate(image, -angle) if angle else image
    return rotated, (rotated.get_width() / 2 + offset[0], rotated.get_height() / 2 + offset[1])


def draw(surface, level, kind, age, anchor, scale, angle):
    """Place the authored anchor at the given screen position, clockwise in degrees."""
    asset = _asset(level, kind)
    frame = _frame(level, kind, age)
    if not asset or frame is None or scale <= 0:
        return False
    width = max(2, round(asset["frame_px"][0] * scale))
    angle = round(float(angle) * 2) / 2
    key = (_key(level), kind, frame, width, angle)
    result = _frames.get(key, lambda: _transformed(*key))
    if result is None:
        return False
    image, pivot = result
    surface.blit(image, (round(anchor[0] - pivot[0]), round(anchor[1] - pivot[1])))
    return True


def draw_projectile(surface, projectile, position, screen_scale):
    level = projectile.weapon_level
    scale = projectile.weapon_art_scale * screen_scale
    if getattr(projectile, "arsenal_lane", 0):
        scale *= .7
    angle = math.degrees(math.atan2(projectile.vy, projectile.vx))
    return draw(surface, level, "projectile", 0, position, scale, angle)


def draw_flash(surface, flash, position, screen_scale):
    _, _, angle, remaining, level, _, scale = flash[:7]
    return draw(surface, level, "muzzle", max(0., flash_duration(level) - remaining), position,
                scale * screen_scale, math.degrees(angle))


def draw_impact(surface, impact, position, screen_scale):
    _, _, angle, level, _, scale, age = impact[:7]
    return draw(surface, level, "impact", age, position, scale * screen_scale * 1.65, angle)


def cache_info():
    return {"raw": _raw.info(), "frames": _frames.info()}
