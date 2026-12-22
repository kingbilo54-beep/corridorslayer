"""Interior V2 room access, cutaway geometry and prototype rendering.

Coordinates are local to the cropped hull, with a diagonal deck spine in the
same perspective as the modular hull art. The same polygons drive drawing and
pointer hit testing.
"""
from dataclasses import dataclass
from functools import lru_cache
import math
import os

import pygame
import ui_kit
import fortress_room_system as room_system
from fortress_map_art import SIZES, OUTLINES


@dataclass(frozen=True)
class Room:
    key: str
    label: str
    short: str
    lane: float
    station: float
    accent: tuple
    upgrade_key: str | None = None
    exterior: str | None = None

    @property
    def hull(self):
        return room_system.INTERIOR_HULL_UNLOCKS[self.key]


ROOMS = (
    Room("central_corridor", "Zentraler Korridor", "Korridor", 0, .28, (90, 219, 255)),
    Room("central_junction", "Verbindungsknoten", "Knoten", 0, .57, (90, 219, 255)),
    Room("command", "Kommandozentrale", "Kommando", -1, .32, (74, 224, 255), "command", "command"),
    Room("hangar_deck", "Hangardeck", "Hangar", 1, .13, (255, 184, 96), exterior="hangar"),
    Room("summoning", "Beschwörungskammer", "Beschwörung", 1, .32, (217, 115, 255)),
    Room("lab", "Forschungszentrum", "Forschung", -1, .51, (196, 114, 255), "lab", "research"),
    Room("navigation_center", "Navigation", "Navigation", -1, .70, (95, 220, 255), exterior="navigation"),
    Room("production", "Fertigungsbucht", "Fertigung", 1, .51, (94, 255, 176), "production", "manufacturing"),
    Room("defense_center", "Verteidigungsleitstand", "Verteidigung", -1, .89, (255, 117, 129), "defense_center", "defense"),
    Room("reactor_chamber", "Reaktorkammer", "Reaktor", -1, .13, (237, 114, 255), "reactor_chamber", "reactor"),
    Room("crew_quarters", "Mannschaftsquartier", "Quartier", 1, .70, (158, 199, 255)),
)
BY_ID = {room.key: room for room in ROOMS}
MIN_HULL = 8


def accessible(room_id, hull, levels):
    return room_system.interior_accessible(room_id, hull, levels)


def map_available(hull, levels):
    return room_system.interior_map_available(hull, levels)


def button_id(room_id):
    room = BY_ID[room_id]
    if room.upgrade_key:
        return "room_select_" + room.upgrade_key
    if room_id == "central_corridor":
        return "deck_corridor"
    return "deck_select_" + room_id


def project(rect, station, lane):
    """Project a longitudinal station and lateral deck offset onto the hull."""
    return (round(rect.x + rect.w * (.10 + .78 * station - .035 * lane)),
            round(rect.y + rect.h * (.26 + .50 * station + .14 * lane)))


def contains(points, pos):
    """Inclusive polygon hit test in the same coordinates used for drawing."""
    x, y = pos
    inside = False
    for a, b in zip(points, points[1:] + points[:1]):
        cross = (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])
        if (cross == 0 and min(a[0], b[0]) <= x <= max(a[0], b[0])
                and min(a[1], b[1]) <= y <= max(a[1], b[1])):
            return True
        if (a[1] > y) != (b[1] > y):
            if x < a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
                inside = not inside
    return inside


class MapButton(ui_kit.Btn):
    __slots__ = ("polygon", "room_id", "shortcut")

    def __init__(self, room, points, enabled, shortcut=None):
        xs, ys = zip(*points)
        rect = pygame.Rect(min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1)
        super().__init__(button_id(room.key), rect, room.label, accent=room.accent,
                         enabled=enabled)
        self.polygon = points
        self.room_id = room.key
        self.shortcut = shortcut

    def hit(self, pos):
        return self.enabled and (bool(self.shortcut and self.shortcut.collidepoint(pos)) or
            (self.rect.collidepoint(pos) and contains(self.polygon, pos)))


class DockButton(ui_kit.Btn):
    __slots__ = ("room_id",)

    def __init__(self, room, rect, enabled):
        super().__init__(button_id(room.key), rect, room.label, accent=room.accent,
                         enabled=enabled)
        self.room_id = room.key


def visual_hull(hull):
    # Existing low-hull profiles retain their purchased room access on the R8 plan.
    return max(MIN_HULL, min(12, int(hull)))


@lru_cache(maxsize=2)
def _art_image(hull):
    path = os.path.join(os.path.dirname(__file__), "ship_interiror", f"R{hull:02d}.png")
    try:
        image = pygame.image.load(path)
        if image.get_size() != SIZES[hull]:
            return None
        return image.convert_alpha() if pygame.display.get_surface() else image
    except (OSError, pygame.error):
        return None


@lru_cache(maxsize=4)
def _scaled_art(hull, size):
    image = _art_image(hull)
    return pygame.transform.smoothscale(image, size) if image is not None else None


def visible_outlines(hull):
    h = visual_hull(hull)
    return OUTLINES[h] if _art_image(h) is not None else {}


def map_layout(hull, area):
    """Fit the entire source canvas. Rooms absent from the drawing get a dock."""
    h = visual_hull(hull)
    outlines = visible_outlines(h)
    missing = tuple(room for room in ROOMS if room.key not in outlines)
    dock = None
    available = area.copy()
    if missing:
        dock_w = min(ui_kit.u(188), max(1, round(area.width * .27)))
        gap = ui_kit.u(12)
        dock = pygame.Rect(area.right - dock_w, area.top, dock_w, area.height)
        available.width = max(1, available.width - dock_w - gap)
    w, height = SIZES[h]
    scale = min(available.width / w, available.height / height)
    size = (max(2, round(w * scale)), max(2, round(height * scale)))
    rect = pygame.Rect(0, 0, *size)
    rect.center = available.center
    return rect, dock, missing


def hull_rect(hull, area, renderer=None):
    return map_layout(hull, area)[0]


def art_polygon(rect, hull, key):
    h = visual_hull(hull)
    w, height = SIZES[h]
    return tuple((rect.x + round(x * rect.width / w),
                  rect.y + round(y * rect.height / height))
                 for x, y in OUTLINES[h][key])


def _dock_layout(dock, rooms):
    if not dock or not rooms:
        return None, ()
    header = min(ui_kit.u(28), max(1, dock.height // 5))
    gap = max(1, ui_kit.u(4))
    row_h = min(ui_kit.u(58), max(1, (dock.height - header - gap * (len(rooms)-1)) // len(rooms)))
    total = header + len(rooms) * row_h + (len(rooms)-1) * gap
    top = dock.centery - total // 2
    title = pygame.Rect(dock.x, top, dock.width, header)
    rows = tuple((room, pygame.Rect(dock.x, top + header + i * (row_h + gap),
                                    dock.width, row_h))
                 for i, room in enumerate(rooms))
    return title, rows


def _dock_rows(dock, rooms):
    return iter(_dock_layout(dock, rooms)[1])


def _corridor_shortcut(area):
    # The corridor is too narrow for a reliable touch target on the cutaway.
    height = max(1, min(ui_kit.u(32), ui_kit.H - area.bottom - ui_kit.u(4)))
    return pygame.Rect(area.left, area.bottom + ui_kit.u(2), ui_kit.u(120), height)


def buttons(rect, hull, levels, area):
    outlines = visible_outlines(hull)
    result = {}
    for room in ROOMS:
        if room.key in outlines:
            result[button_id(room.key)] = MapButton(
                room, art_polygon(rect, hull, room.key), accessible(room.key, hull, levels),
                _corridor_shortcut(area) if room.key == "central_corridor" else None)
    _, dock, missing = map_layout(hull, area)
    for room, row in _dock_rows(dock, missing):
        result[button_id(room.key)] = DockButton(room, row, accessible(room.key, hull, levels))
    return result


def room_at(rect, hull, levels, area, pos):
    if pos is None:
        return None
    # Disabled rooms also expose their unlock requirements on hover.
    for button in buttons(rect, hull, levels, area).values():
        shortcut = getattr(button, "shortcut", None)
        if ((shortcut and shortcut.collidepoint(pos)) or
                (button.rect.collidepoint(pos) and
                 (not isinstance(button, MapButton) or contains(button.polygon, pos)))):
            return BY_ID[button.room_id]
    return None


def _draw_dock(surface, dock, missing, hull, levels, hovered, selected):
    title, rows = _dock_layout(dock, missing)
    if title is None:
        return
    ui_kit.text(surface, "DECKZUGÄNGE", ui_kit.F(10), ui_kit.MUTED,
                title.center, "center")
    for room, row in rows:
        active = accessible(room.key, hull, levels)
        highlight = active and room.key in (hovered, selected)
        color = room.accent if active else (128, 141, 163)
        pygame.draw.rect(surface, (20, 34, 49) if highlight else (12, 21, 34),
                         row, border_radius=ui_kit.u(6))
        pygame.draw.rect(surface, color, row, 2 if highlight else 1, border_radius=ui_kit.u(6))
        status = "ZUGANG" if active else f"RUMPF {room.hull:02d}"
        if active and int(hull) < room.hull:
            status = "ALTPROFIL"
        inner = row.inflate(-ui_kit.u(8), -ui_kit.u(4))
        label_font = ui_kit.fit_font_box(room.short, 12, inner.width, max(8, inner.height * .56))
        status_font = ui_kit.fit_font_box(status, 9, inner.width, max(8, inner.height * .38))
        ui_kit.text(surface, room.short.upper(), label_font, color,
                    (inner.centerx, inner.centery - inner.height // 6), "center")
        ui_kit.text(surface, status, status_font, ui_kit.MUTED,
                    (inner.centerx, inner.centery + inner.height // 4), "center")


def exterior_anchor(hull, room_id, renderer):
    """Return a reserved exterior point on the modular hull canvas."""
    room = BY_ID[room_id]
    meta = renderer.hull_meta(max(1, min(12, int(hull))))
    reserved = meta.get("interior_reserved_canvas_px", {})
    if room.exterior in reserved:
        return tuple(reserved[room.exterior])
    x, y, w, h = meta["hull_bounds_px"]
    return project(pygame.Rect(x, y, w, h), room.station, room.lane * .70)


def _label_box(points, label, font):
    """Place a readable tag within its own polygon without covering adjacent rooms."""
    bounds = pygame.Rect(min(x for x, y in points), min(y for x, y in points),
                         max(x for x, y in points) - min(x for x, y in points),
                         max(y for x, y in points) - min(y for x, y in points))
    if bounds.width < 18 or bounds.height < 12:
        return None
    tw, th = font.size(label)
    width, height = tw + 6, th + 2
    for fraction in (.78, .68, .58, .48, .38, .28):
        y = round(bounds.top + bounds.height * fraction)
        crossings = []
        for a, b in zip(points, points[1:] + points[:1]):
            if (a[1] > y) != (b[1] > y):
                crossings.append(a[0] + (y-a[1]) * (b[0]-a[0]) / (b[1]-a[1]))
        crossings.sort()
        for left, right in zip(crossings[::2], crossings[1::2]):
            if right - left < width + 2:
                continue
            box = pygame.Rect(0, 0, width, height)
            box.center = (round((left+right)/2), y)
            corners = (box.topleft, (box.right-1, box.top),
                       (box.right-1, box.bottom-1), (box.left, box.bottom-1))
            if all(contains(points, p) for p in corners):
                return box
    return None


@lru_cache(maxsize=12)
def _annotations(hull, size, active_rooms, hovered, selected, ui_size):
    # All annotations are cached at the same scale as the artwork.
    local_rect = pygame.Rect(0, 0, *size)
    overlay = pygame.Surface(size, pygame.SRCALPHA)
    font = ui_kit.F(9)
    for key in OUTLINES[hull]:
        room = BY_ID[key]
        points = art_polygon(local_rect, hull, key)
        active = key in active_rooms
        color = room.accent if active else (113, 126, 148)
        focus = active and key == hovered
        chosen = active and key == selected
        if focus or chosen:
            pygame.draw.polygon(overlay, (*color, 32 if focus else 18), points)
        pygame.draw.polygon(overlay, (*color, 220 if focus else (180 if chosen else 90)),
                            points, 2 if focus else 1)
        box = _label_box(points, room.short, font)
        if box:
            pygame.draw.rect(overlay, (5, 12, 24, 215), box, border_radius=3)
            glyph = font.render(room.short, True, color)
            overlay.blit(glyph, glyph.get_rect(center=box.center))
    return overlay


def draw_map(surface, rect, hull, levels, renderer, elapsed=0, *, area, hovered=None, selected=None):
    """Draw the authored cutaway and only the interactive room annotations."""
    h = visual_hull(hull)
    image = _scaled_art(h, rect.size)
    if image is not None:
        surface.blit(image, rect.topleft)
        active = tuple(room.key for room in ROOMS if accessible(room.key, hull, levels))
        surface.blit(_annotations(h, rect.size, active, hovered, selected,
                                  (ui_kit.W, ui_kit.H)), rect.topleft)
        if "central_corridor" in OUTLINES[h]:
            shortcut = _corridor_shortcut(area)
            color = BY_ID["central_corridor"].accent if "central_corridor" in active else (113, 126, 148)
            pygame.draw.rect(surface, (12, 21, 34), shortcut, border_radius=ui_kit.u(5))
            pygame.draw.rect(surface, color, shortcut, 1, border_radius=ui_kit.u(5))
            ui_kit.text(surface, "KORRIDOR", ui_kit.F(9), color, shortcut.center, "center")
    _, dock, missing = map_layout(hull, area)
    _draw_dock(surface, dock, missing, hull, levels, hovered, selected)


def draw_summoning_chamber(surface, elapsed=0):
    """Clearly marked procedural prototype behind the existing summon UI."""
    w, h = surface.get_size()
    surface.fill((5, 10, 22))
    # Receding bulkheads frame the existing controls and text.
    for side in (-1, 1):
        for i in range(4):
            x = w // 2 + side * int(w * (.27 + i * .065))
            pygame.draw.polygon(surface, (13, 23, 40),
                [(x, int(h*.30)), (x+side*w//28, int(h*.25)),
                 (x+side*w//28, int(h*.78)), (x, int(h*.72))])
            pygame.draw.line(surface, (48, 42, 79), (x, int(h*.33)),
                             (x, int(h*.70)), 2)
            for j in range(4):
                yy = int(h * (.38 + j*.075))
                pygame.draw.line(surface, (81, 57, 123), (x, yy),
                                 (x+side*w//80, yy), 2)
    center = (w // 2, round(h * .72))
    for i in range(8):
        y = round(h * (.67 + .025*i))
        pygame.draw.line(surface, (23, 34, 57), (0, y), (w, y), 1)
    for i in range(-9, 10):
        pygame.draw.line(surface, (20, 33, 54), (center[0]+i*w//60, h*2//3),
                         (center[0]+i*w//8, h), 1)
    for i in range(4):
        radius = max(12, round(min(w, h) * (.08 + i * .032)))
        box = pygame.Rect(0, 0, radius*2, max(4, radius//2))
        box.center = center
        pygame.draw.ellipse(surface, (91+i*18, 60+i*14, 145+i*20), box, 2)
    x, y = center
    y -= round(h*.075 + math.sin(elapsed*1.8)*h*.008)
    r = max(6, round(min(w, h)*.025))
    points = [(x, y-r*2), (x+r, y), (x, y+r*2), (x-r, y)]
    pygame.draw.polygon(surface, (88, 47, 159), points)
    pygame.draw.polygon(surface, (217, 169, 255), points, 2)
    ui_kit.text(surface, "INTERIOR V2 · KAMMERPROTOTYP", ui_kit.F(8), (143, 125, 196),
                (w//2, round(h*.83)), "center")
