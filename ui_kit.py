# -*- coding: utf-8 -*-
"""CORRIDOR SLAYER | UI-KIT (PAKET 6, LANDSCAPE)
================================================
Skalierbare Touch-Oberflaechen-Bibliothek + Landscape-Rotations-Layer.

Grundprinzip: Keine hartcodierten Pixel-Rechtecke. Jede Groesse wird
aus der aktuellen Bildschirmmasse abgeleitet:
  - U = min(W,H)/540  ist der Design-Massstab (1.0 bei 540px Breite).
  - u(px) skaliert eine Distanz, fs(pt) skaliert eine Schriftgroesse.
  - Draw und Hit-Test benutzen dieselben Layout-Objekte.

NEU IN PAKET 6:
  - Landscape-Layer: Ist die reale Surface im Hochformat (z.B. Android,
    wenn Pydroid die Ausrichtung nicht freigibt), wird unsichtbar in eine
    virtuelle Querformat-Surface gerendert und pro Frame um 90 Grad
    gedreht ausgegeben. Alle Screens sind damit IMMER Landscape.
    map_pos() rechnet Touch-Koordinaten zurueck (schneller Pfad: 1:1).
  - radial_glow(): gecachte additive Glueh-Sprites (RGB->Schwarz),
    gedacht fuer blit(..., special_flags=pygame.BLEND_ADD).
  - Button-Ripple: mark_pressed(id) beim Antippen -> draw_btn zeichnet
    einen expandierenden Ring als Touch-Feedback.
"""
import os
from functools import lru_cache
from pathlib import Path
import pygame

# ---------------- Palette (Sci-Fi Neon) ----------------
VOID = (3, 6, 14)
PANEL = (8, 15, 29)
LINE = (25, 48, 70)
CYAN = (0, 255, 255)
CYAN_SOFT = (23, 145, 177)
ICE = (203, 247, 255)
WHITE = (232, 242, 250)
MUTED = (91, 119, 145)
DIM = (46, 68, 91)
VIOLET = (153, 94, 255)
MAGENTA = (255, 62, 177)
GREEN = (77, 255, 181)
RED = (255, 77, 100)
AMBER = (255, 190, 76)

NEON_PINK = (255, 54, 203)
HOT_PINK = (255, 99, 207)
NEON_VIOLET = (168, 73, 255)
ELECTRIC_PURPLE = (192, 132, 252)
DARK_PURPLE = (37, 16, 52)
DEEP_BLACK = (9, 6, 16)
_FONT_DIR = Path(__file__).resolve().parent / "ui_fonts"
_DISPLAY_FILES = {
    "heading": _FONT_DIR / "sedgwickavedisplay" / "SedgwickAveDisplay-Regular.ttf",
    "button": _FONT_DIR / "permanentmarker" / "PermanentMarker-Regular.ttf",
    "damage": _FONT_DIR / "bangers" / "Bangers-Regular.ttf",
}

# ---------------- Skalierung ----------------
U = 1.0
W = 540
H = 960
_MAX_FONT_CACHE = {}


def set_screen(w, h):
    """Wird 1x pro Frame aufgerufen; berechnet den Design-Massstab."""
    global W, H, U
    if (w, h) != (W, H):
        _MAX_FONT_CACHE.clear()   # Pixelgroessen ändern sich -> Fontcache leeren
        fit_display_font.cache_clear()
        _label_image.cache_clear()
    W, H = w, h
    U = max(0.62, min(w, h) / 540.0)


def u(px):
    """Skaliert eine Distanz in Bildschirmpixel."""
    return max(1, int(round(px * U)))


def fs(pt):
    """Skaliert eine Schriftgroesse (Designpunkt -> Pixel)."""
    return max(10, int(round(pt * U)))


def margin():
    return u(18)


def btn_h():
    """Standard-Touchhoehe: mind. 48 reale Pixel (Daumen-freundlich)."""
    return max(48, u(46))


# ---------------- Landscape-Rotations-Layer ----------------
# Android/Pydroid erlaubt es pygame nicht, die Bildschirmausrichtung zu
# setzen. Strategie: gerendert wird IMMER im Querformat. Passt die reale
# Surface nicht (Hochformat), landet der Frame in einer virtuellen
# Querformat-Surface und wird um 90 Grad gedreht ausgegeben.
# CS_ROTATE = 90 (Standard, entspricht Android-Landscape "Top nach rechts")
# oder -90 (Ger&auml;t andersherum gedreht).
_ROTATE = 90
try:
    _ROTATE = int(os.environ.get("CS_ROTATE", "90"))
    if _ROTATE not in (90, -90):
        _ROTATE = 90
except Exception:
    _ROTATE = 90

_real_w = 540
_real_h = 960
_vsurf = None
ROTATED = False          # True, wenn dieser Frame rotiert ausgegeben wird


def real_size():
    """Reale (physische) Surface-Groesse - fuer Touch-Events."""
    return (_real_w, _real_h)


def begin_frame():
    """Liefert die Surface, in die dieser Frame gezeichnet wird.
    Setzt W/H/U auf die VIRTUELLEN (Landscape-)Masse."""
    global _real_w, _real_h, _vsurf, ROTATED
    surf = pygame.display.get_surface()
    rw, rh = surf.get_size()
    _real_w, _real_h = rw, rh
    if rw >= rh:                          # Querformat: direkter Pfad
        ROTATED = False
        _vsurf = None
        set_screen(rw, rh)
        return surf
    # Hochformat: virtuelle Querformat-Surface (exakt gespiegelt getauscht)
    ROTATED = True
    vw, vh = rh, rw
    vs = _vsurf
    if vs is None or vs.get_size() != (vw, vh):
        vs = pygame.Surface((vw, vh))
        _vsurf = vs
    set_screen(vw, vh)
    return vs


def end_frame():
    """Rotiert den virtuellen Frame auf die reale Surface (nur Hochformat-Pfad)."""
    if _vsurf is None or not ROTATED:
        return
    surf = pygame.display.get_surface()
    rot = pygame.transform.rotate(_vsurf, _ROTATE)
    if rot.get_size() != (_real_w, _real_h):
        rot = pygame.transform.scale(rot, (_real_w, _real_h))
    surf.blit(rot, (0, 0))


def map_pos(pos):
    """Reale Touch-/Maus-Koordinate -> virtuelle Zeichen-Koordinate."""
    if not ROTATED:
        return (int(pos[0]), int(pos[1]))
    if _ROTATE == -90:
        return (int(pos[1]), _vsurf.get_height() - 1 - int(pos[0]))
    # rotate(90, CCW): Quelle (x, y) -> Ziel (y, VW-1-x); rueckwaerts:
    lx = _vsurf.get_width() - 1 - int(pos[1])
    ly = int(pos[0])
    return (lx, ly)


def rotated():
    return ROTATED


# ---------------- Additive Glueh-Sprites (Cache) ----------------
_GLOW = {}


def radial_glow(color, radius):
    """Gecachtes weiches Glueh-Sprite (RGB nach Schwarz), r in Designpx.
    Einsatz: surface.blit(spr, pos, special_flags=pygame.BLEND_ADD)."""
    r = max(3, u(radius))
    key = (color, r)
    spr = _GLOW.get(key)
    if spr is None:
        size = r * 2
        spr = pygame.Surface((size, size))
        steps = max(6, r // 2)
        for i in range(steps, 0, -1):
            rr = int(r * i / steps)
            k = (1.0 - i / steps) ** 2.2
            c = (int(color[0] * k), int(color[1] * k), int(color[2] * k))
            pygame.draw.circle(spr, c, (r, r), rr)
        if len(_GLOW) > 80:
            _GLOW.clear()
        _GLOW[key] = spr
    return spr


# ---------------- Schriften ----------------
_FAMILY = ["roboto", "segoeui", "helvetica", "arial"]


def set_family(names):
    global _FAMILY
    _FAMILY = list(names)
    _MAX_FONT_CACHE.clear()


def F(pt, bold=True):
    """Font-Cache: pt = Designpunkt (wird auf Screen skaliert)."""
    px = fs(pt)
    key = (px, bold)
    f = _MAX_FONT_CACHE.get(key)
    if f is None:
        f = pygame.font.SysFont(_FAMILY, px, bold=bold)
        _MAX_FONT_CACHE[key] = f
    return f


# PAKET 7D: Schrift-Fitting (kleiner Cache)
_FIT_CACHE = {}


def _F_px(px, bold=True):
    """Font-Cache auf Pixel-Basis (fuer sehr kleine Schrift im Fitting)."""
    key = (int(px), bold)
    f = _MAX_FONT_CACHE.get(key)
    if f is None:
        f = pygame.font.SysFont(_FAMILY, max(6, int(px)), bold=bold)
        _MAX_FONT_CACHE[key] = f
    return f


@lru_cache(maxsize=256)
def display_font(role, px):
    """Load the bundled display faces, with a readable fallback for missing files."""
    try:
        return pygame.font.Font(str(_DISPLAY_FILES[role]), max(7, int(px)))
    except (OSError, pygame.error, KeyError):
        return _F_px(px)


@lru_cache(maxsize=1024)
def fit_display_font(value, role, pt, max_w, max_h=None):
    px = fs(pt)
    while px > 7:
        font = display_font(role, px)
        w, h = font.size(str(value))
        if w <= max(1, max_w) and (max_h is None or h <= max(1, max_h)):
            return font
        px -= 1
    return display_font(role, 7)


@lru_cache(maxsize=768)
def _ink_image(font, value, color):
    glyph = font.render(str(value), True, color)
    outline = font.render(str(value), True, DEEP_BLACK)
    image = pygame.Surface((glyph.get_width() + 6, glyph.get_height() + 6), pygame.SRCALPHA)
    image.blit(outline, (5, 5))
    for dx, dy in ((1, 2), (2, 1), (3, 1), (4, 2), (4, 3), (3, 4), (2, 4), (1, 3)):
        image.blit(outline, (dx, dy))
    image.blit(glyph, (2, 2))
    return image


def ink_text(surface, value, font, color, pos, anchor="topleft", alpha=255):
    image = _ink_image(font, str(value), tuple(color))
    if alpha < 255:
        image = image.copy()
        image.set_alpha(max(0, int(alpha)))
    rect = image.get_rect()
    setattr(rect, anchor, pos)
    surface.blit(image, rect)
    return rect


def heading_text(surface, value, pt, color, pos, anchor="topleft", max_w=None):
    font = (fit_display_font(value, "heading", pt, max_w) if max_w is not None
            else display_font("heading", fs(pt)))
    tone = _neon_accent(color)
    return ink_text(surface, value, font, _mix_col(tone, WHITE, 0.32), pos, anchor)


def damage_text(surface, value, pt, color, pos, alpha=255):
    return ink_text(surface, value, display_font("damage", fs(pt)), color, pos, "center", alpha)


def fit_font(value, base_pt, max_w, bold=True):
    """Groesste Font, deren Text in max_w passt (Start: base_pt, Untergrenze
    7 reale Pixel). Garantiert: Beschriftungen bleiben INNERHALB des Buttons
    - kein Anschneiden, kein Kleben am Rand."""
    value = str(value)
    limit = max(u(10), int(max_w))
    key = (value, fs(base_pt), limit, bold)
    hit = _FIT_CACHE.get(key)
    if hit is not None:
        return hit
    px = fs(base_pt)
    while px > 7 and _F_px(px, bold).size(value)[0] > limit:
        px -= 1
    f = _F_px(px, bold)
    if len(_FIT_CACHE) > 400:
        _FIT_CACHE.clear()
    _FIT_CACHE[key] = f
    return f


def fit_font_box(value, base_pt, max_w, max_h, bold=True):
    """Fit a single-line font to both its horizontal and vertical slot.

    Normal-size labels keep their requested size; shrinking only happens when
    the allocated button slot cannot contain the rendered glyph bounds.
    """
    value = str(value)
    limit_w = max(1, int(max_w))
    limit_h = max(1, int(max_h))
    px = fs(base_pt)
    while px > 7:
        font = _F_px(px, bold)
        width, height = font.size(value)
        if width <= limit_w and height <= limit_h:
            return font
        px -= 1
    return _F_px(7, bold)


def _draw_stacked_button_labels(surface, rect, label, sub, max_w,
                                label_pt, sub_pt, label_color, sub_color,
                                center_x=None):
    """Draw two centered button lines in non-overlapping measured slots."""
    pad_y = min(u(2), max(0, (rect.h - 2) // 4))
    inside_h = max(2, rect.h - 2 * pad_y)
    gap = min(u(2), max(0, inside_h - 2))
    text_h = max(2, inside_h - gap)
    label_slot = max(1, int(text_h * 0.62))
    sub_slot = max(1, text_h - label_slot)
    label_font = fit_display_font(label, "button", label_pt, max_w, label_slot)
    sub_font = fit_font_box(sub, sub_pt, max_w, sub_slot)
    group_h = label_font.get_height() + gap + sub_font.get_height()
    top = rect.centery - group_h // 2
    label_img = _label_image(label_font, str(label), tuple(label_color), None)
    center_x = rect.centerx if center_x is None else int(center_x)
    label_rect = label_img.get_rect(midtop=(center_x, top))
    shadow = _label_image(label_font, str(label), DEEP_BLACK, None)
    surface.blit(shadow, label_rect.move(1, 1))
    surface.blit(label_img, label_rect)
    sub_img = _label_image(sub_font, str(sub), tuple(sub_color), None)
    sub_rect = sub_img.get_rect(midtop=(center_x,
                                        label_rect.bottom + gap))
    surface.blit(sub_img, sub_rect)
    return label_rect, sub_rect


# ---------------- Grund-Draw ----------------
@lru_cache(maxsize=128)
def _label_image(font, value, color, alpha):
    """Reusable immutable glyphs. Each opacity has its own surface."""
    image = font.render(value, True, color)
    if alpha is not None:
        image.set_alpha(alpha)
    return image


def text(surface, value, font, color, pos, anchor="topleft"):
    img = _label_image(font, str(value), tuple(color), None)
    rect = img.get_rect()
    setattr(rect, anchor, pos)
    surface.blit(img, rect)
    return rect


def _ring_pts(k):
    pts = []
    for d in range(1, k + 1):
        pts += [(d, 0), (-d, 0), (0, d), (0, -d), (d, d), (d, -d), (-d, d), (-d, -d)]
    return pts


def neon_text(surface, value, font, color, pos, anchor="topleft", glow_strength=2):
    """Neon-Text (8er-Ring-Glow, performant genug fuer Headlines)."""
    value = str(value)
    img = _label_image(font, value, tuple(WHITE), None)
    base = img.get_rect()
    setattr(base, anchor, pos)
    for alpha in (90, 45):
        glow_img = _label_image(font, value, tuple(color), alpha)
        for dx, dy in _ring_pts(max(1, min(3, glow_strength))):
            surface.blit(glow_img, (base.x + dx, base.y + dy))
    surface.blit(img, base)
    return base


def panel(surface, rect, fill=PANEL, border=LINE, radius=12, width=2):
    if fill:
        pygame.draw.rect(surface, fill, rect, border_radius=radius)
    if border:
        pygame.draw.rect(surface, border, rect, width, border_radius=radius)


def wrap_text(value, font, max_w):
    """Bricht Text an realer Pixelbreite um (kein Abschneiden mehr)."""
    words = str(value).split()
    lines, cur = [], ""
    for w0 in words:
        cand = (cur + " " + w0).strip()
        if not cur or font.size(cand)[0] <= max_w:
            cur = cand
        else:
            lines.append(cur)
            cur = w0
    if cur:
        lines.append(cur)
    return lines or [""]


def draw_wrapped(surface, value, font, color, pos, max_w, line_h=None, anchor="topleft"):
    """Zeichnet umgebrochenen Text, liefert die benutzte Hoehe zurueck."""
    line_h = line_h or int(font.get_height() * 1.25)
    x, y = pos
    for i, ln in enumerate(wrap_text(value, font, max_w)):
        text(surface, ln, font, color, (x, y + i * line_h), anchor)
    return line_h * len(wrap_text(value, font, max_w))


# ---------------- Vollflaechen-Caches (Performance) ----------------
_OV = {}
_GRID = {}


def overlay(surface, alpha=160):
    """Verdunkelungsebene, pro (Groesse, Alpha) gecacht."""
    key = (W, H, alpha)
    s = _OV.get(key)
    if s is None:
        s = pygame.Surface((W, H), pygame.SRCALPHA)
        s.fill((0, 0, 0, alpha))
        if len(_OV) > 24:
            _OV.clear()
        _OV[key] = s
    surface.blit(s, (0, 0))


def grid_bg(surface, elapsed):
    """Hologitter + Scanline, Gitterflaeche gecacht."""
    key = (W, H)
    s = _GRID.get(key)
    if s is None:
        s = pygame.Surface((W, H))
        s.fill(VOID)
        spacing = u(40)
        col = (8, 17, 30)
        for x in range(0, W, spacing):
            pygame.draw.line(s, col, (x, 0), (x, H))
        for y in range(0, H, spacing):
            pygame.draw.line(s, col, (0, y), (W, y))
        if len(_GRID) > 6:
            _GRID.clear()
        _GRID[key] = s
    surface.blit(s, (0, 0))
    y = int((elapsed * 38) % (H + u(80))) - u(40)
    if 0 <= y < H:
        pygame.draw.rect(surface, (12, 35, 50), (0, y, W, u(4)))


# ---------------- Buttons ----------------
class Btn:
    """Ein Touch-Element: Rechteck + Beschriftung + Aktion-ID.
    PAKET 7B: 'active' markiert dauerhaft-aktive Buttons (dezent pulsierende
    Kontur) - z.B. gewaehlte Module in der Werft."""
    __slots__ = ("id", "rect", "label", "sub", "accent", "enabled", "icon",
                 "active")

    def __init__(self, bid, rect, label="", sub="", accent=CYAN, enabled=True,
                 icon="", active=False):
        self.id = bid
        self.rect = rect
        self.label = label
        self.sub = sub
        self.accent = accent
        self.enabled = enabled
        self.icon = icon
        self.active = active

    def hit(self, pos):
        return self.enabled and self.rect.collidepoint(pos)


def _mix_col(c, other, k):
    return (int(c[0] + (other[0] - c[0]) * k),
            int(c[1] + (other[1] - c[1]) * k),
            int(c[2] + (other[2] - c[2]) * k))


def _neon_accent(color):
    color = tuple(color[:3])
    if color in (HOT_PINK, ELECTRIC_PURPLE):
        return color
    if color in (CYAN, CYAN_SOFT, ICE, WHITE):
        return ELECTRIC_PURPLE
    if color in (MAGENTA, NEON_PINK):
        return NEON_PINK
    if color in (VIOLET, NEON_VIOLET):
        return NEON_VIOLET
    if color == AMBER:
        return HOT_PINK
    if color == GREEN:
        return ELECTRIC_PURPLE
    return _mix_col(color, NEON_PINK, 0.62)


@lru_cache(maxsize=224)
def _neon_skin(w, h, color, state, radius, pad):
    """Render a rounded glass button and its soft halo once per size and state."""
    scale = 2
    sw, sh, p = w * scale, h * scale, pad * scale
    radius = min(radius * scale, sw // 2, sh // 2)
    canvas = pygame.Surface((sw + 2 * p, sh + 2 * p), pygame.SRCALPHA)
    body = pygame.Rect(p, p, sw, sh)
    strength = {"disabled": 0, "idle": 0.78, "hover": 0.94,
                "active": 1.0, "upgrade": 1.0, "pressed": 1.0}[state]
    if strength:
        for spread in range(p, 0, -1):
            alpha = int(165 * strength * (1 - spread / (p + 1)) ** 1.7)
            pygame.draw.rect(canvas, (*color, alpha), body.inflate(2 * spread, 2 * spread),
                             border_radius=radius + spread)
    glass = pygame.Surface((sw, sh), pygame.SRCALPHA)
    if state == "disabled":
        top, bottom = (51, 34, 65), (24, 15, 36)
    else:
        top = _mix_col((65, 34, 87), color, 0.27 if state == "idle" else 0.42)
        bottom = _mix_col(DEEP_BLACK, DARK_PURPLE, 0.78)
    for y in range(sh):
        t = y / max(1, sh - 1)
        col = _mix_col(top, bottom, t)
        pygame.draw.line(glass, (*col, 230), (0, y), (sw, y))
    mask = pygame.Surface((sw, sh), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=radius)
    glass.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    canvas.blit(glass, body.topleft)
    edge = (87, 62, 109) if state == "disabled" else color
    pygame.draw.rect(canvas, (*edge, 245), body, max(2, scale), border_radius=radius)
    if state != "disabled":
        shine = body.inflate(-4 * scale, -4 * scale)
        if shine.w > 0 and shine.h > 0:
            pygame.draw.rect(canvas, (*_mix_col(color, WHITE, 0.56), 125), shine,
                             max(1, scale // 2), border_radius=max(1, radius - 3 * scale))
        if state == "pressed":
            pygame.draw.line(canvas, (255, 218, 247, 235),
                             (body.left + radius, body.top + scale),
                             (body.right - radius, body.top + scale), scale)
    return pygame.transform.smoothscale(canvas, (w + 2 * pad, h + 2 * pad))


def draw_neon_skin(surface, rect, accent, state="idle"):
    if rect.w < 2 or rect.h < 2:
        return
    color = NEON_PINK if state == "upgrade" else _neon_accent(accent)
    pad = u(9)
    radius = min(u(16), rect.w // 2, rect.h // 2)
    skin = _neon_skin(rect.w, rect.h, color, state, radius, pad)
    surface.blit(skin, (rect.x - pad, rect.y - pad))
    if state in ("active", "upgrade"):
        k = pulse(pygame.time.get_ticks() * 0.001, 3.8)
        pygame.draw.rect(surface, _mix_col(color, WHITE, 0.22 + 0.30 * k),
                         rect, max(1, u(1)), border_radius=radius)


def _button_state(button, pressed, hovered=False):
    if not button.enabled:
        return "disabled"
    if pressed:
        return "pressed"
    if hovered:
        return "hover"
    if getattr(button, "active", False):
        return "active"
    if "upgrade" in button.id or button.id.startswith("upg_") or button.id in ("train", "nex_train"):
        return "upgrade"
    return "idle"


def _button_label(surface, button, rect, *, center=None, max_w=None, pt=15):
    if not button.label:
        return
    width = max(1, max_w if max_w is not None else rect.w - u(16))
    font = fit_display_font(button.label, "button", pt, width, max(1, rect.h - u(4)))
    ink_text(surface, button.label, font, WHITE if button.enabled else MUTED,
             center or rect.center, "center")


def draw_btn(surface, b, pressed=False):
    if b.rect.w < 2 or b.rect.h < 2:
        return
    hovered = b.enabled and b.rect.collidepoint(map_pos(pygame.mouse.get_pos()))
    draw_neon_skin(surface, b.rect, b.accent, _button_state(b, pressed, hovered))
    if b.icon:
        draw_icon(surface, b.icon, b.rect.centerx, b.rect.centery,
                  min(u(16), max(2, b.rect.h // 2)), WHITE if b.enabled else MUTED)
    elif b.sub:
        _draw_stacked_button_labels(surface, b.rect.inflate(-u(8), -u(4)),
                                    b.label, b.sub, b.rect.w - u(16), 15, 10,
                                    WHITE if b.enabled else MUTED, ELECTRIC_PURPLE)
    else:
        _button_label(surface, b, b.rect, pt=17)
    _draw_ripple(surface, b, b.rect)


# ---------------- Touch-Ripple ----------------
_PULSES = {}


def mark_pressed(bid, now=None):
    """Beim Antippen aufrufen: loest den Ripple in draw_btn aus."""
    _PULSES[bid] = now if now is not None else pygame.time.get_ticks()
    if len(_PULSES) > 24:
        for k in list(_PULSES.keys())[:12]:
            del _PULSES[k]


def _draw_ripple(surface, b, rect):
    t0 = _PULSES.get(b.id)
    if t0 is None:
        return
    t = (pygame.time.get_ticks() - t0) / 260.0
    if t >= 1.0:
        del _PULSES[b.id]
        return
    if b.enabled:
        color = _mix_col(HOT_PINK, WHITE, max(0.0, 0.75 * (1.0 - t)))
        pygame.draw.rect(surface, color, rect, max(1, u(2)),
                         border_radius=min(u(16), rect.w // 2, rect.h // 2))


def draw_btns(surface, btns, pressed_id=None):
    for b in btns.values():
        if b.rect.width > 0 and b.rect.height > 0:
            draw_btn(surface, b, pressed=(pressed_id == b.id))


def first_hit(btns, pos):
    for b in btns.values():
        if b.hit(pos):
            return b
    return None


# ---------------- Schalter (Toggle) ----------------
def draw_toggle(surface, rect, on, accent=GREEN):
    pygame.draw.rect(surface, (26, 32, 44), rect, border_radius=rect.h // 2)
    pygame.draw.rect(surface, accent if on else DIM, rect, 2, border_radius=rect.h // 2)
    r = max(8, int(rect.h * 0.36))
    kx = rect.right - r - u(5) if on else rect.x + r + u(5)
    pygame.draw.circle(surface, accent if on else MUTED, (kx, rect.centery), r)


def icon_button(surface, rect, kind, accent=CYAN, pressed=False, enabled=True):
    hovered = enabled and rect.collidepoint(map_pos(pygame.mouse.get_pos()))
    state = "disabled" if not enabled else "pressed" if pressed else "hover" if hovered else "idle"
    draw_neon_skin(surface, rect, accent, state)
    draw_icon(surface, kind, rect.centerx, rect.centery,
              max(2, min(u(17), min(rect.w, rect.h) // 2)), WHITE if enabled else MUTED)


# ======================================================================
# PAKET 7A: COMPACT SCI-FI RPG LAYER
# PAKET 7B: BUTTON-SKIN MIT TIEFE UND ZUSTAENDEN
# ======================================================================
# Ziel: hochwertige, zurueckhaltende Optik statt Mobile-Game-Look.
#  - Buttons heben sich klar vom Hintergrund ab: dunkles Halbtransparent-
#    Glas + Verlauf + Kantenlicht + Eckwinkel (Tiefe), Akzent-Kontur.
#  - Zustaende: idle / hover / pressed / disabled (+ active = Puls).
#  - Kompakte Buttons: kleines sichtbares Element IM grossen Touch-Rect.
#  - Schmale Aktionsleiste am unteren Bildschirmrand.
#  - Vector-Icons (keine Assets noetig) + langsame, gestaffelte Glow-Pulse.
# Alle bisherigen Funktionen/Konstanten bleiben unveraendert nutzbar.

import math as _math

_BAR_BG = {}
_GLASS = {}
_GLOWK = {}
_BTN_SKIN = {}


def _btn_base(rect, accent, state):
    """PAKET 7B: Gecachte Button-Grundflaeche (Verlauf + Kantenlicht).
    PAKET 7D: KEINE schwarzen Flaeche mehr - transparente, leicht akzent-
    getoente Glasflaeche (der Hintergrund schimmert bewusst durch) mit
    klarer Kontur. state: 'idle'|'hover'|'pressed'|'disabled'."""
    w, h = max(4, int(rect.w)), max(4, int(rect.h))
    key = (w, h, accent, state)
    s = _BTN_SKIN.get(key)
    if s is None:
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        # Grundtoenung: Anteil der Akzentfarbe auf dunklem Glas
        tint_k = {"disabled": 0.05, "pressed": 0.26, "hover": 0.20}.get(state, 0.14)
        tint = tuple(int(c * tint_k) for c in accent)
        # Deckkraft: deutlich transparenter als 7B (7B: 184-248)
        alpha = {"disabled": 52, "pressed": 158, "hover": 128}.get(state, 100)
        s.fill((*tint, alpha))
        # Vertikaler Verlauf: oben etwas heller getoent -> Tiefe ohne Schwarz
        grad = {"disabled": 10, "pressed": 54, "hover": 46}.get(state, 38)
        rows = max(4, h // 2)
        for i in range(rows):
            row_alpha = int((1.0 - i / rows) * grad)
            if row_alpha <= 0:
                continue
            pygame.draw.line(s, (*tint, row_alpha), (0, i), (w, i))
        # Kantenlicht oben + weicher Sockel unten (Plastizitaet)
        light_a = {"disabled": 6, "pressed": 46, "hover": 34}.get(state, 24)
        pygame.draw.line(s, (255, 255, 255, light_a), (0, 0), (w, 0))
        pygame.draw.line(s, (0, 0, 0, 60), (0, h - 1), (w, h - 1))
        if len(_BTN_SKIN) > 140:
            _BTN_SKIN.clear()
        _BTN_SKIN[key] = s
    return s


def _active_overlay(surface, rect, accent, radius):
    """PAKET 7C: Aktiv/Ausgewaehlt-Flaeche - gefuellte Akzentflaeche +
    Akzentkante links. Macht den Zustand UNABHAENGIG von Hover/Puls klar
    erkennbar (Bedienkonsole: 'dieses System ist gewaehlt')."""
    s = pygame.Surface((max(4, rect.w), max(4, rect.h)), pygame.SRCALPHA)
    s.fill((int(accent[0] * 0.30), int(accent[1] * 0.30), int(accent[2] * 0.30), 46))
    pygame.draw.rect(s, (*accent, 120), (0, 0, u(3), rect.h))
    surface.blit(s, rect.topleft)


def _corner_brackets(surface, rect, color, length, lw=1):
    """Vier Eckwinkel im Sci-Fi-Stil (dezent, kein Vollrahmen)."""
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    length = max(2, length)
    ln = pygame.draw.line
    ln(surface, color, (x, y), (x + length, y), lw)
    ln(surface, color, (x, y), (x, y + length), lw)
    ln(surface, color, (x + w, y), (x + w - length, y), lw)
    ln(surface, color, (x + w, y), (x + w, y + length), lw)
    ln(surface, color, (x, y + h), (x + length, y + h), lw)
    ln(surface, color, (x, y + h), (x, y + h - length), lw)
    ln(surface, color, (x + w, y + h), (x + w - length, y + h), lw)
    ln(surface, color, (x + w, y + h), (x + w, y + h - length), lw)


def bar_h():
    """Hoehe der schlanken Aktionsleiste (Touch-Streifen)."""
    return max(44, u(46))


def compact_btn_h():
    """Sichtbare Hoehe kompakter Buttons (Touch-Rect bleibt groesser)."""
    return u(28)


def icon_touch():
    """Touch-Kantenlaenge fuer Icon-Buttons (visuell kleiner gezeichnet)."""
    return max(38, u(38))


def pulse(elapsed, period=3.6, phase=0.0, lo=0.0, hi=1.0):
    """Langsamer Sinus-Puls 0..1. Ueber 'phase' gestaffelt (nicht alle
    Elemente gleichzeitig)."""
    k = 0.5 + 0.5 * _math.sin(_math.tau * elapsed / period + phase)
    return lo + (hi - lo) * k


def radial_glow_k(color, radius, k=1.0):
    """radial_glow mit Intensitaetskaler k (0..1), k in 0.1-Stufen gecacht."""
    kb = round(max(0.05, min(1.0, k)) * 10) / 10.0
    c = (int(color[0] * kb), int(color[1] * kb), int(color[2] * kb))
    return radial_glow(c, radius)


def action_bar_rect(h=None):
    """Schmale Leiste am unteren Bildschirmrand (voll breit)."""
    return pygame.Rect(0, H - (h or bar_h()), W, (h or bar_h()))


@lru_cache(maxsize=32)
def _bar_skin(w, h):
    skin = pygame.Surface((w, h), pygame.SRCALPHA)
    for y in range(h):
        t = y / max(1, h - 1)
        color = _mix_col((42, 19, 62), DEEP_BLACK, min(1.0, t * 1.5))
        pygame.draw.line(skin, (*color, 244), (0, y), (w, y))
    pygame.draw.line(skin, (*NEON_PINK, 135), (0, min(h - 1, 2)), (w, min(h - 1, 2)))
    pygame.draw.line(skin, (*NEON_VIOLET, 65), (0, min(h - 1, 4)), (w, min(h - 1, 4)))
    return skin


def draw_action_bar(surface, rect, accent=CYAN, elapsed=0.0):
    if rect.w < 2 or rect.h < 2:
        return
    skin = _bar_skin(rect.w, rect.h)
    surface.blit(skin, rect.topleft)
    color = _neon_accent(accent)
    k = pulse(elapsed, 4.5)
    pygame.draw.line(surface, _mix_col(color, HOT_PINK, 0.25 + 0.15 * k),
                     rect.topleft, (rect.right - 1, rect.top), max(1, u(2)))


def glass_panel(surface, rect, accent=CYAN, radius=None, alpha=210, width=None):
    """Softes, getoentes Glas mit EINER ruhigen Kontur (gecacht)."""
    radius = u(radius) if radius else u(16)
    width = max(1, min(int(width or u(1)), u(2)))
    key = (rect.w, rect.h, accent, radius, alpha, width)
    s = _GLASS.get(key)
    if s is None:
        s = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        s.fill((6, 13, 26, alpha))
        pygame.draw.rect(s, (*accent, 92), (0, 0, rect.w, rect.h),
                         width, border_radius=radius)
        if len(_GLASS) > 40:
            _GLASS.clear()
        _GLASS[key] = s
    surface.blit(s, rect.topleft)


def draw_icon(surface, kind, cx, cy, s, color):
    """Kleine Vector-Icons fuer kompakte Buttons (s skaliert, ~Design-px)."""
    def U(v):
        return max(1, int(round(v * s / 16.0)))
    lw = max(1, U(2))
    if kind == "flask":                     # Forschung
        pygame.draw.polygon(surface, color,
                            [(cx - U(3), cy - U(8)), (cx + U(3), cy - U(8)),
                             (cx + U(7), cy + U(7)), (cx - U(7), cy + U(7))], lw)
        pygame.draw.line(surface, color, (cx - U(4), cy), (cx + U(4), cy), lw)
    elif kind == "hex":                     # Skill-Nexus
        pts = [(cx + _math.cos(_math.radians(60 * i - 30)) * U(8),
                cy + _math.sin(_math.radians(60 * i - 30)) * U(8)) for i in range(6)]
        pygame.draw.polygon(surface, color, pts, lw)
        pygame.draw.circle(surface, color, (cx, cy), max(1, U(2)))
    elif kind == "map":                     # Galaxie
        pygame.draw.circle(surface, color, (cx - U(3), cy - U(2)), U(4), lw)
        pygame.draw.circle(surface, color, (cx + U(4), cy + U(3)), U(3), lw)
        pygame.draw.line(surface, color, (cx - U(6), cy + U(6)), (cx + U(6), cy - U(6)), lw)
    elif kind == "gear":                    # System
        pygame.draw.circle(surface, color, (cx, cy), U(6), lw)
        for a in (0, 60, 120):
            ar = _math.radians(a)
            pygame.draw.line(surface, color,
                             (cx + _math.cos(ar) * U(6), cy + _math.sin(ar) * U(6)),
                             (cx + _math.cos(ar) * U(9), cy + _math.sin(ar) * U(9)), lw)
    elif kind == "power":                   # Beenden
        pygame.draw.arc(surface, color, (cx - U(6), cy - U(6), U(12), U(12)), 0.6, 5.7, lw)
        pygame.draw.line(surface, color, (cx, cy - U(9)), (cx, cy - U(2)), lw)
    elif kind == "shield":                  # Idle/Verteidigung
        pygame.draw.polygon(surface, color,
                            [(cx, cy - U(8)), (cx + U(6), cy - U(4)),
                             (cx + U(4), cy + U(5)), (cx, cy + U(8)),
                             (cx - U(4), cy + U(5)), (cx - U(6), cy - U(4))], lw)
    elif kind == "bolt":
        pygame.draw.polygon(surface, color,
                            [(cx + U(2), cy - U(8)), (cx - U(4), cy + U(1)),
                             (cx - U(0), cy + U(1)), (cx - U(2), cy + U(8)),
                             (cx + U(4), cy - U(1)), (cx + U(0), cy - U(1))])
    elif kind == "pause":
        bw = U(2)
        pygame.draw.rect(surface, color, (cx - bw * 2 - U(1), cy - U(6), bw, U(12)), border_radius=1)
        pygame.draw.rect(surface, color, (cx + bw + U(1), cy - U(6), bw, U(12)), border_radius=1)
    elif kind in ("sound_on", "sound_off"):
        pygame.draw.polygon(surface, color, [(cx - U(6), cy - U(3)), (cx - U(2), cy - U(3)),
                                             (cx + U(2), cy - U(6)), (cx + U(2), cy + U(6)),
                                             (cx - U(2), cy + U(3)), (cx - U(6), cy + U(3))])
        if kind == "sound_on":
            pygame.draw.arc(surface, color, (cx + U(1), cy - U(5), U(6), U(10)), -1.0, 1.0, lw)
        else:
            pygame.draw.line(surface, RED, (cx + U(3), cy - U(4)), (cx + U(8), cy + U(4)), lw)
            pygame.draw.line(surface, RED, (cx + U(8), cy - U(4)), (cx + U(3), cy + U(4)), lw)
    elif kind == "close":
        pygame.draw.line(surface, color, (cx - U(5), cy - U(5)), (cx + U(5), cy + U(5)), lw + 1)
        pygame.draw.line(surface, color, (cx + U(5), cy - U(5)), (cx - U(5), cy + U(5)), lw + 1)
    elif kind == "back":
        pygame.draw.polygon(surface, color, [(cx + U(4), cy - U(6)), (cx + U(4), cy + U(6)),
                                             (cx - U(6), cy)])
    elif kind == "play":
        pygame.draw.polygon(surface, color, [(cx - U(4), cy - U(6)), (cx - U(4), cy + U(6)),
                                             (cx + U(6), cy)])
    elif kind == "forward":                 # PAKET 8: Leisten-Scroll rechts
        pygame.draw.polygon(surface, color, [(cx - U(4), cy - U(6)), (cx - U(4), cy + U(6)),
                                             (cx + U(6), cy)])
    elif kind == "list":                    # PAKET 8: Quests
        for yy in (-4, 0, 4):
            pygame.draw.line(surface, color, (cx - U(3), cy + U(yy)),
                             (cx + U(7), cy + U(yy)), lw)
            pygame.draw.circle(surface, color, (cx - U(6), cy + U(yy)), U(1))
    elif kind == "calendar":                # PAKET 8: Weekly-Quests
        pygame.draw.rect(surface, color, (cx - U(7), cy - U(5), U(14), U(12)), lw)
        pygame.draw.line(surface, color, (cx - U(7), cy - U(1)), (cx + U(7), cy - U(1)), lw)
        pygame.draw.line(surface, color, (cx - U(4), cy - U(8)), (cx - U(4), cy - U(4)), lw)
        pygame.draw.line(surface, color, (cx + U(4), cy - U(8)), (cx + U(4), cy - U(4)), lw)
    elif kind == "target":                  # Forschungsscan
        pygame.draw.circle(surface, color, (cx, cy), U(7), lw)
        pygame.draw.circle(surface, color, (cx, cy), U(2), lw)
        pygame.draw.line(surface, color, (cx - U(10), cy), (cx - U(6), cy), lw)
        pygame.draw.line(surface, color, (cx + U(6), cy), (cx + U(10), cy), lw)
        pygame.draw.line(surface, color, (cx, cy - U(10)), (cx, cy - U(6)), lw)
        pygame.draw.line(surface, color, (cx, cy + U(6)), (cx, cy + U(10)), lw)
    elif kind == "repair":                  # Feldreparaturzelle
        pygame.draw.circle(surface, color, (cx, cy), U(8), lw)
        pygame.draw.line(surface, color, (cx - U(4), cy), (cx + U(4), cy), lw + 1)
        pygame.draw.line(surface, color, (cx, cy - U(4)), (cx, cy + U(4)), lw + 1)
    elif kind == "star":                    # PAKET 8: Beschwörung
        pts = []
        for i in range(10):
            ang = -_math.pi / 2 + i * _math.pi / 5
            rr = U(8) if i % 2 == 0 else U(3.5)
            pts.append((cx + _math.cos(ang) * rr, cy + _math.sin(ang) * rr))
        pygame.draw.polygon(surface, color, pts, lw)


def draw_compact_btn(surface, b, pressed=False, pulse_k=None, layout="h"):
    r = b.rect
    if r.w < 3 or r.h < 3:
        return
    if b.icon and not b.label:
        draw_compact_icon_btn(surface, b, pressed)
        return
    vr = r.inflate(-u(8), -u(4))
    if vr.w < 2 or vr.h < 2:
        return
    hovered = b.enabled and r.collidepoint(map_pos(pygame.mouse.get_pos()))
    draw_neon_skin(surface, vr, b.accent, _button_state(b, pressed, hovered))
    center = vr.center
    width = vr.w - u(12)
    if b.icon:
        if layout == "v":
            draw_icon(surface, b.icon, vr.centerx, vr.y + vr.h // 3,
                      min(u(12), max(2, vr.h // 3)), WHITE if b.enabled else MUTED)
            center = (vr.centerx, vr.y + 3 * vr.h // 4)
            width = vr.w - u(8)
        else:
            draw_icon(surface, b.icon, vr.x + u(14), vr.centery, u(12),
                      WHITE if b.enabled else MUTED)
            center = (vr.x + u(26) + (vr.w - u(26)) // 2, vr.centery)
            width = vr.w - u(32)
    if b.sub:
        _draw_stacked_button_labels(surface, vr.inflate(-u(6), -u(2)),
                                    b.label, b.sub, width, 13, 9,
                                    WHITE if b.enabled else MUTED,
                                    ELECTRIC_PURPLE if b.enabled else MUTED, center_x=center[0])
    else:
        _button_label(surface, b, vr, center=center, max_w=width, pt=14)
    _draw_ripple(surface, b, r)


def draw_compact_icon_btn(surface, b, pressed=False):
    r = b.rect
    size = max(2, min(r.w, r.h) - u(6))
    vr = pygame.Rect(0, 0, size, size)
    vr.center = r.center
    hovered = b.enabled and r.collidepoint(map_pos(pygame.mouse.get_pos()))
    draw_neon_skin(surface, vr, b.accent, _button_state(b, pressed, hovered))
    draw_icon(surface, b.icon, vr.centerx, vr.centery, min(u(15), size // 2),
              WHITE if b.enabled else MUTED)
    _draw_ripple(surface, b, vr)


# ======================================================================
# PAKET 8: MINI-BUTTONS (kompakte Menueleiste)
# ======================================================================
# Rechteckige Buttons mit maximal leicht gerundeten Ecken, deutlich
# geringerer Hoehe/Breite, kleiner Schrift und einheitlichen Massen.
# Alle Zustaende bleiben erhalten (idle/hover/pressed/disabled/active),
# Leuchteffekte sind bewusst minimal. Bestehende draw_btn/draw_compact_btn
# bleiben unveraendert im Einsatz (Werft, Karten etc.).

MINI_PT = 12          # Basisschriftgroesse (Designpunkt)
MINI_RADIUS = 4       # leicht gerundete Ecken (Designpixel)

_MINI_BG = {}


def mini_btn_h():
    """Einheitliche Hoehe der Mini-Buttons."""
    return max(24, u(30))


def _mini_base(rect, accent, state):
    key = (rect.w, rect.h, accent, state)
    s = _MINI_BG.get(key)
    if s is None:
        s = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        if state == "pressed":
            s.fill((accent[0], accent[1], accent[2], 52))
        elif state == "hover":
            s.fill((accent[0], accent[1], accent[2], 26))
        elif state == "active":
            s.fill((accent[0], accent[1], accent[2], 34))
        elif state == "disabled":
            s.fill((18, 24, 34, 160))
        else:
            s.fill((10, 18, 30, 190))
        _MINI_BG[key] = s
    return s


def draw_mini_btn(surface, b, pressed=False, pulse_k=None):
    r = b.rect
    if r.w < 2 or r.h < 2:
        return
    hovered = b.enabled and r.collidepoint(map_pos(pygame.mouse.get_pos()))
    draw_neon_skin(surface, r, b.accent, _button_state(b, pressed, hovered))
    center, width = r.center, r.w - u(12)
    if b.icon:
        draw_icon(surface, b.icon, r.x + u(12), r.centery, u(11),
                  WHITE if b.enabled else MUTED)
        center = (r.x + u(23) + (r.w - u(23)) // 2, r.centery)
        width = r.w - u(28)
    _button_label(surface, b, r, center=center, max_w=width, pt=13)
    _draw_ripple(surface, b, r)


def mini_bar_layout(items, y=None, bar_h=None, pad=None, gap=None):
    """PAKET 8.1: untere Navigationsleiste mit FESTEN Button-Massen.
    Die Buttons werden NICHT mehr ueber die Bildschirmbreite gestreckt:
    je ~65x34 Design-px, gleichmassige Abstaende, Gruppe zentriert und
    insgesamt nur ~55-65 % der Bildschirmbreite breit. Ist die Gruppe
    breiter als der Screen (sehr schmale Screens), startet sie am linken
    Rand - den Overflow regelt main.py wie bisher per Scroll-Pfeilen.
    Liefert (bar_rect, [Btn...]); bar bleibt die volle schmale Leiste."""
    n = max(1, len(items))
    bw = u(NAV_BTN_W)
    bh = u(NAV_BTN_H)
    gap = u(NAV_GAP) if gap is None else gap
    pad = u(5) if pad is None else pad
    th = bar_h or nav_bar_h()
    bar = pygame.Rect(0, (H - th) if y is None else y, W, th)
    group = n * bw + (n - 1) * gap
    x0 = (W - group) // 2                 # zentriert, keine Streckung
    if x0 < pad:
        x0 = pad                          # Overflow -> Scroll uebernimmt
    by = bar.y + max(u(2), (bar.h - bh) // 2)
    btns = []
    for i, (bid, label, icon, acc) in enumerate(items):
        r = pygame.Rect(x0 + i * (bw + gap), by, bw, bh)
        btns.append(Btn(bid, r, label, "", acc, icon=icon))
    return bar, btns


# ======================================================================
# PAKET 8.1: NAV-LEISTE (eigener Renderer der unteren Navigation)
# ======================================================================
# Kompakte rechteckige Buttons im Dark-Sci-Fi-RPG-Stil:
#   - Feste Groesse ~65x34 Design-px (keine Streckung, einheitlich).
#   - Dunkler, leicht transparenter Metallhintergrund (Verlauf +
#     Kantenlicht, gecacht).
#   - Dezente cyanfarbene Umrandung; Hover/Druck heller; aktiver
#     Menuepunkt mit deutlichem Cyan-Akzent (Kontur + Unterkante +
#     cyan Beschriftung/Icon).
#   - Kleine Vector-Icons + gut lesbare Beschriftung, EINE geteilte
#     Font fuer alle Buttons (einheitliche Schriftgroesse).
#   - Keine uebergrossen Glow-Effekte; Ripple als Touch-Feedback.
# draw_mini_btn bleibt NICHT veraendert im Einsatz (Quest-/Beschwoe-
# rungs-Screens), damit andere Menues unberuehrt bleiben.

NAV_BTN_W = 80         # PAKET 8.7 MOBILE: 65 -> 80 (groessere Touchflaeche)
NAV_BTN_H = 44         # PAKET 8.7 MOBILE: 34 -> 44 (Daumen-freundlich)
NAV_GAP = 9            # Abstand für die weichen Lichtkonturen
NAV_RADIUS = 4         # maximal leicht gerundete Ecken
NAV_PAD_X = 4          # horizontaler Innenrand je Seite
NAV_ICON_W = 11        # Kante der kleinen Icons
NAV_IGAP = 2           # Luecke zwischen Icon und Beschriftung

NAV_BORDER_IDLE = (30, 108, 132)     # dezente Cyan-Umrandung (Normal)
NAV_BORDER_ON = CYAN                 # Hover / Druck / Aktiv

_NAV_BG = {}


def nav_bar_h():
    """Hoehe der Nav-Leiste: Buttonhoehe + gleichmassiger Rand."""
    return u(NAV_BTN_H) + 2 * u(4)


def nav_label_font(labels=("GALAXIE", "SUMMON", "WEEKLY", "SYSTEM")):
    widest = max(labels, key=len, default="")
    return fit_display_font(widest, "button", 13, u(NAV_BTN_W - 8), u(17))


def _nav_base(rect, state):
    """Gecachte Metall-Grundflaeche: dunkel, leicht transparent,
    Vertikal-Verlauf + Kantenlicht; Zustand toent dezent cyan."""
    w, h = max(4, int(rect.w)), max(4, int(rect.h))
    key = (w, h, state)
    s = _NAV_BG.get(key)
    if s is None:
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        tint_k = {"pressed": 0.22, "hover": 0.10, "active": 0.14,
                  "disabled": 0.0}.get(state, 0.0)
        alpha = 150 if state == "disabled" else 198
        top, bot, tint = (54, 66, 84), (13, 19, 29), (0, 176, 206)
        rows = max(2, h)
        for i in range(rows):
            k = i / (rows - 1)
            col = tuple(int(top[j] + (bot[j] - top[j]) * k
                            + (tint[j] - (top[j] + (bot[j] - top[j]) * k))
                            * tint_k) for j in range(3))
            pygame.draw.line(s, (*col, alpha), (0, i), (w, i))
        light = {"disabled": 8, "active": 40}.get(state, 26)
        pygame.draw.line(s, (255, 255, 255, light), (0, 0), (w, 0))
        pygame.draw.line(s, (0, 0, 0, 70), (0, h - 1), (w, h - 1))
        if len(_NAV_BG) > 60:
            _NAV_BG.clear()
        _NAV_BG[key] = s
    return s


def draw_nav_btn(surface, b, pressed=False, pulse_k=None, font=None):
    r = b.rect
    if r.w < 2 or r.h < 2:
        return
    hovered = b.enabled and r.collidepoint(map_pos(pygame.mouse.get_pos()))
    draw_neon_skin(surface, r, b.accent, _button_state(b, pressed, hovered))
    if b.icon:
        draw_icon(surface, b.icon, r.centerx, r.y + r.h // 3, min(u(12), r.h // 3),
                  HOT_PINK if getattr(b, "active", False) else WHITE if b.enabled else MUTED)
        center = (r.centerx, r.y + 3 * r.h // 4)
    else:
        center = r.center
    _button_label(surface, b, r, center=center, max_w=r.w - u(8), pt=13)
    _draw_ripple(surface, b, r)
