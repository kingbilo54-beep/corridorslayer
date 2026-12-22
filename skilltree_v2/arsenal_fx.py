"""Procedural Arsenal visuals. Draw sizes are independent of collision sizes."""
import math
from functools import lru_cache

import pygame


@lru_cache(maxsize=96)
def _glow(color, radius):
    """Reuse small alpha surfaces for soft light without per-frame generation."""
    radius = max(2, min(64, int(radius)))
    image = pygame.Surface((radius * 2 + 2, radius * 2 + 2), pygame.SRCALPHA)
    center = (radius + 1, radius + 1)
    for r in range(radius, 0, -1):
        alpha = round(100 * (1.0 - r / (radius + 1)) ** 2)
        pygame.draw.circle(image, (*color, alpha), center, r)
    return image


def _light(surface, color, radius, center):
    image = _glow(color, max(2, round(radius)))
    surface.blit(image, image.get_rect(center=center))


def draw_projectile(surface, p, transform, scale, stats):
    x, y = transform(p.x, p.y)
    ux, uy = p.vx, p.vy
    side = p.arsenal_lane != 0
    strength = min(1.0, max(0.0, (stats.main_damage / stats.support_damage - 1.0)
                              / 0.30) * 0.6
                          + max(0.0, 1.0 - 19.2 / stats.main_damage) * 0.4)
    width = max(1, round((1.2 if side else 2.2 + 1.4 * strength) * scale))
    length = (13 if side else 20 + 8 * strength) * scale
    tail = (round(x - ux * length), round(y - uy * length))
    head = (round(x), round(y))
    color = (105, 174, 255) if side else (255, 155, 90)
    _light(surface, color, (6 if side else 11 + strength * 5) * scale, head)
    pygame.draw.line(surface, (46, 37, 91) if side else (130, 48, 94),
                     tail, head, max(2, width * 3))
    pygame.draw.line(surface, color, tail, head, width + 1)
    pygame.draw.line(surface, (225, 250, 255),
                     (round(x - ux * length * .35), round(y - uy * length * .35)), head, width)
    pygame.draw.circle(surface, (235, 250, 255), head, max(1, width))
    if p.arsenal_salvo.critical:
        pygame.draw.circle(surface, (255, 195, 90), head, max(3, width + 2), 1)


def draw_effects(surface, runtime, transform, scale, reduced=False, hide_muzzle=False):
    from .visual_budget import visible_effects
    for fx in visible_effects(runtime.effects, reduced, lambda fx: fx.kind):
        if hide_muzzle and fx.kind == "muzzle":
            continue
        t = min(1.0, max(0.0, fx.age / max(.001, fx.duration)))
        x, y = transform(fx.x, fx.y)
        center = (round(x), round(y))
        fade = 1.0 - t
        if fx.kind in ("muzzle", "cadence", "overdrive"):
            warm = (255, 144, 84) if fx.kind == "muzzle" else (255, 184, 110)
            radius = (5 + fx.radius * fade) * scale
            if not reduced or fx.kind == "overdrive":
                _light(surface, warm, radius * (1.4 if fx.kind == "overdrive" else 1.0), center)
            r = max(2, round(radius * .55))
            color = (round(255*fade), round(213*fade), round(145*fade))
            pygame.draw.circle(surface, color, center, r, 1)
            pygame.draw.line(surface, color, (center[0]-r, center[1]),
                             (center[0]+r, center[1]), 1)
            if fx.kind != "muzzle":
                pygame.draw.circle(surface, color, center, max(2, r + 3), 1)
        elif fx.kind == "splash":
            radius = max(2, round(fx.radius * scale))
            brightness = 0.55 + 0.45 * fade
            color = (round(255*brightness), round(170*brightness), round(78*brightness))
            pygame.draw.circle(surface, color, center, radius, max(1, round(2 * scale)))
            pygame.draw.circle(surface, color, center, max(1, round(radius*t)), 1)
        elif fx.kind in ("critical", "pierce"):
            radius = max(2, round((3 + fx.radius*t) * scale))
            color = (round(255*fade), round(215*fade), round(105*fade)) if fx.kind == "critical" else (75, round(220*fade), round(255*fade))
            pygame.draw.circle(surface, color, center, radius, 1)
            if fx.kind == "critical":
                pygame.draw.line(surface, color, (center[0]-radius, center[1]), (center[0]+radius, center[1]), 1)
                pygame.draw.line(surface, color, (center[0], center[1]-radius), (center[0], center[1]+radius), 1)
        else:
            radius = max(2, round((3 + fx.radius*t) * scale))
            color = (round(110*fade), round(230*fade), round(255*fade))
            pygame.draw.circle(surface, color, center, radius, max(1, round(scale)))
            if fx.kind in ("cadence", "overdrive"):
                pygame.draw.circle(surface, color, center, max(1, round(radius*.55)), 1)
                pygame.draw.line(surface, color, (center[0]-radius, center[1]),
                                 (center[0]+radius, center[1]), 1)


def draw_indicators(surface, runtime, combat, transform, scale):
    """Small persistent indicators stay within the ship or target silhouette."""
    stats = runtime.stats
    if runtime.muzzle:
        x, y = transform(*runtime.muzzle)
        x, y = round(x), round(y)
        r = max(3, round(7 * scale))
        if stats.cadence:
            # Three small charge marks, then a bright ready mark.
            for i in range(3):
                color = (255, 195, 106) if i < runtime.cadence_progress else (78, 70, 82)
                pygame.draw.line(surface, color, (x-r+i*3, y+r+2),
                                 (x-r+i*3+1, y+r+4), max(1, round(scale)))
            if runtime.cadence_progress == 3:
                pygame.draw.circle(surface, (255, 215, 140), (x, y), r, 1)
        if stats.range_bonus:
            rect = pygame.Rect(x-r*2, y-r*2, r*4, r*4)
            pygame.draw.arc(surface, (85, 180, 218), rect, -0.6, 0.6, 1)
        if runtime.active_left > 0:
            pulse = 1.0 + 0.15 * math.sin(runtime.active_left * 12)
            pygame.draw.circle(surface, (255, 190, 115), (x, y), max(2, round(r*1.6*pulse)), 1)
    if stats.boss_bonus and runtime.target_id is not None:
        for enemy in combat.enemies:
            if id(enemy) != runtime.target_id or not enemy.is_boss or enemy.hp <= 0:
                continue
            x, y = transform(enemy.x, enemy.y)
            x, y = round(x), round(y)
            r = max(5, round(11 * scale))
            color = (255, 188, 112)
            pygame.draw.line(surface, color, (x-r, y), (x-r//2, y), 1)
            pygame.draw.line(surface, color, (x+r//2, y), (x+r, y), 1)
            pygame.draw.line(surface, color, (x, y-r), (x, y-r//2), 1)
            pygame.draw.line(surface, color, (x, y+r//2), (x, y+r), 1)
            break
