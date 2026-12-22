"""Lightweight fleet effects. All radii are visual and never alter collisions."""
import math

import pygame

from .arsenal_fx import _light


def draw_projectile(surface, p, transform, scale):
    x, y = transform(p.x, p.y)
    color = (125, 235, 255) if p.fleet_packet else (255, 92, 207)
    length = (34 if p.fleet_packet else 15) * scale
    head = (round(x), round(y))
    tail = (round(x - p.vx * length), round(y - p.vy * length))
    _light(surface, color, (12 if p.fleet_packet else 6) * scale, head)
    pygame.draw.line(surface, color, tail, head, max(1, round((4 if p.fleet_packet else 2) * scale)))
    pygame.draw.circle(surface, (240, 252, 255), head, max(1, round(2 * scale)))


def draw_effects(surface, fleet, transform, scale, reduced=False):
    from .visual_budget import visible_effects
    for fx in visible_effects(fleet.effects, reduced, lambda fx: fx.kind):
        t = min(1., fx.age / max(.001, fx.duration))
        a = tuple(round(v) for v in transform(*fx.start))
        b = tuple(round(v) for v in transform(*fx.end))
        color = (110, 229, 255) if fx.kind != "sync" else (255, 111, 211)
        if fx.kind == "muzzle":
            pygame.draw.circle(surface, (245, 220, 255), a, max(2, round(4*scale*(1-t))), 1)
        elif fx.kind in ("sync", "strike"):
            pygame.draw.line(surface, color, a, b, max(1, round((4 if fx.kind == "strike" else 1) * (1-t) * scale)))
            if fx.kind == "strike" and not reduced:
                _light(surface, color, (16 + 10 * (1-t)) * scale, b)
        elif fx.kind == "intercept":
            r = max(2, round((4 + 19 * t) * scale))
            pygame.draw.circle(surface, color, a, r, max(1, round(2 * scale)))
            for i in range(4):
                angle = i * math.pi / 2 + t
                pygame.draw.line(surface, (235, 250, 255), a,
                                 (round(a[0]+math.cos(angle)*r), round(a[1]+math.sin(angle)*r)), 1)
    target = fleet.focus or (fleet.leader if fleet.stats.rank(3) else None)
    if target is not None and target.hp > 0:
        x, y = transform(target.x, target.y)
        r = max(5, round(22 * scale))
        rect = pygame.Rect(round(x-r), round(y-r), 2*r, 2*r)
        for i in range(4):
            start = i * math.pi / 2 + fleet.clock * .5
            pygame.draw.arc(surface, (255, 105, 212), rect, start, start + .65, max(1, round(scale)))


def draw_formation(surface, fleet, drones, transform, scale):
    """Mark actual moving craft positions, never the desired formation slots."""
    if not fleet.stats.rank(5):
        return
    points = [tuple(round(v) for v in transform(d.x, d.y)) for i, d in enumerate(drones)
              if fleet.launches.get(i, float("inf")) <= fleet.clock]
    color = (207, 142, 255) if fleet.formation == "wedge" else (151, 185, 255)
    for x, y in points:
        r = max(3, round(6*scale))
        if fleet.formation == "wedge":
            pygame.draw.lines(surface, color, False, [(x-r, y-r), (x, y), (x-r, y+r)], 1)
        else:
            pygame.draw.arc(surface, color, pygame.Rect(x-r, y-r, 2*r, 2*r), 1.0, 5.2, 1)
