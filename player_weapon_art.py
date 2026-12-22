"""Player cannon artwork, anchored to the shared ship hardpoints."""
from functools import lru_cache
import json
import math
from pathlib import Path

import pygame

from ship_hardpoints import rotate_weapon_offset

ROOT = Path(__file__).resolve().parent / "Corridor_Slayer_Spielerwaffen"


@lru_cache(maxsize=12)
def catalog(level):
    level = max(1, min(12, int(level)))
    path = ROOT / f"kanone_{level:02d}" / "waffe.json"
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None


def view_for(hull_level):
    return "spaet" if int(hull_level) >= 11 else "standard"


def view_data(level, view):
    data = catalog(level)
    return data["views"].get(view) if data else None


def art_scale(level, view, width):
    data = view_data(level, view)
    return float(width) / data["assets"]["cannon_idle.png"]["frame_px"][0] if data else 0.0


def hull_scale(level, hull, displayed_width, original_width):
    """Apply the catalog's weapon scale to the displayed hull artwork."""
    data = catalog(level)
    mount = data and data["hulls"].get(f"ship_lvl_{int(hull)}.png")
    if not mount or original_width <= 0:
        return 0.0
    return float(mount["scale"]) * float(displayed_width) / float(original_width)


def rotation(level, view, aim):
    data = view_data(level, view)
    return float(aim) - float(data["angle_screen_cw_deg"]) if data else float(aim)


def muzzle_delta(level, view, scale, aim, barrel=0, frame=None):
    """Return the muzzle offset from the hardpoint, in screen coordinates."""
    data = view_data(level, view)
    if not data:
        return None
    clips = data["clips"]
    clip = clips[int(barrel) % len(clips)]
    index = clip["emit_local_frame"] if frame is None else int(frame)
    points = clip["active_muzzle_px_by_frame"]
    point = points[max(0, min(len(points) - 1, index))]
    ax, ay = data["mount_anchor_px"]
    return rotate_weapon_offset(((point[0] - ax) * scale, (point[1] - ay) * scale),
                                rotation(level, view, aim))


def fire_frame(level, view, barrel, elapsed):
    data = view_data(level, view)
    if not data:
        return None
    clip = data["clips"][int(barrel) % len(data["clips"])]
    local = int(max(0.0, elapsed) * data["assets"]["cannon_fire_sheet.png"]["fps"])
    return (clip["first_frame"] + local, local) if local < clip["frame_count"] else None


def frame_at(level, view, name, elapsed):
    data = view_data(level, view)
    asset = data and data["assets"].get(name)
    if not asset:
        return None
    count = asset["frames"]
    index = int(max(0.0, elapsed) * asset["fps"])
    if asset["loop"]:
        return index % count
    return min(index, count - 1) if index < count else None


@lru_cache(maxsize=6)
def _sheet(level, view, name):
    path = ROOT / f"kanone_{level:02d}" / view / name
    try:
        return pygame.image.load(str(path))
    except (pygame.error, OSError):
        return None


@lru_cache(maxsize=256)
def _transformed(level, view, name, frame, width, angle):
    data = view_data(level, view)
    asset = data and data["assets"].get(name)
    if not asset:
        return None
    sheet = _sheet(level, view, name)
    if sheet is None:
        return None
    fw, fh = asset["frame_px"]
    if not 0 <= frame < asset["frames"]:
        return None
    col, row = frame % asset["columns"], frame // asset["columns"]
    rect = pygame.Rect(col * fw, row * fh, fw, fh)
    if not sheet.get_rect().contains(rect):
        return None
    height = max(2, round(width * fh / fw))
    image = pygame.transform.smoothscale(sheet.subsurface(rect), (width, height))
    ax, ay = asset["anchor_px"]
    offset = ((ax / fw - .5) * width, (ay / fh - .5) * height)
    offset = rotate_weapon_offset(offset, angle)
    rotated = pygame.transform.rotate(image, -angle) if angle else image
    return rotated, (rotated.get_width() / 2 + offset[0],
                     rotated.get_height() / 2 + offset[1])


def draw(surface, level, view, name, frame, anchor, scale, aim):
    """Draw a frame with its authored anchor at a screen-space position."""
    level = max(1, min(12, int(level)))
    data = view_data(level, view)
    asset = data and data["assets"].get(name)
    if not asset or scale <= 0 or frame is None:
        return False
    width = max(2, round(asset["frame_px"][0] * scale))
    # Quantize only the cached image rotation; the pivot uses the same angle.
    angle = round(rotation(level, view, aim) * 2) / 2
    if name == "beam_strip.png":
        angle = round(float(aim) * 2) / 2
    result = _transformed(int(level), view, name, int(frame), width, angle)
    if result is None:
        return False
    image, pivot = result
    surface.blit(image, (round(anchor[0] - pivot[0]), round(anchor[1] - pivot[1])))
    return True


def draw_projectile(surface, projectile, position, screen_scale):
    level = getattr(projectile, "weapon_level", 0)
    if not level:
        return False
    view = projectile.weapon_view
    scale = projectile.weapon_art_scale * screen_scale
    if getattr(projectile, "arsenal_lane", 0):
        scale *= .7
    aim = math.degrees(math.atan2(projectile.vy, projectile.vx))
    data = view_data(level, view)
    if not data:
        return False
    if "beam_strip.png" in data["assets"]:
        # The strip follows the moving round as a visual trail only.
        length = data["assets"]["beam_strip.png"]["frame_px"][0] * scale
        dx, dy = math.cos(math.radians(aim)), math.sin(math.radians(aim))
        draw(surface, level, view, "beam_strip.png", 0,
             (position[0] - dx * length, position[1] - dy * length), scale, aim)
    name = "projectile_flight_sheet.png" if "projectile_flight_sheet.png" in data["assets"] else "projectile.png"
    frame = frame_at(level, view, name, projectile.age)
    return draw(surface, level, view, name, frame, position, scale, aim)


def draw_flash(surface, flash, position, screen_scale):
    if len(flash) < 7:
        return False
    _, _, angle, remaining, level, view, scale = flash[:7]
    duration = 6 / 32
    frame = frame_at(level, view, "muzzle_flash_sheet.png", max(0, duration - remaining))
    return draw(surface, level, view, "muzzle_flash_sheet.png", frame, position,
                scale * screen_scale, math.degrees(angle))


def draw_impact(surface, impact, position, screen_scale):
    x, y, angle, level, view, scale, age = impact
    frame = frame_at(level, view, "impact_sheet.png", age)
    return draw(surface, level, view, "impact_sheet.png", frame, position, scale * screen_scale, angle)


def impact_duration(level, view):
    data = view_data(level, view)
    asset = data and data["assets"].get("impact_sheet.png")
    return asset["frames"] / asset["fps"] if asset else 0.0


def thumbnail(level, view, max_size):
    """Return a fitted idle image for the equipment card."""
    level = max(1, min(12, int(level)))
    data = view_data(level, view)
    sheet = _sheet(level, view, "cannon_idle.png") if data else None
    if sheet is None:
        return None
    factor = min(max_size[0] / sheet.get_width(), max_size[1] / sheet.get_height())
    return _thumbnail(level, view, max(2, round(sheet.get_width() * factor)))


@lru_cache(maxsize=48)
def _thumbnail(level, view, width):
    image = _sheet(level, view, "cannon_idle.png")
    height = max(2, round(width * image.get_height() / image.get_width()))
    return pygame.transform.smoothscale(image, (width, height))
