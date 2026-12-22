"""Amber feedback for confirmed Logistics events and the actual charge store."""
import math
import pygame

AMBER = (255, 183, 62)
GOLD = (255, 222, 130)
DARK = (107, 66, 27)


def draw_effects(surface, runtime, transform, scale, reduced=False):
    from .visual_budget import visible_effects
    def point(p):
        return tuple(round(v) for v in transform(*p))

    def size(n):
        return max(1, round(n * scale))

    for kind, start, end, age, duration in visible_effects(runtime.effects, reduced, lambda f: f[0]):
        t = min(1., age / duration)
        a, b = point(start), point(end)
        if kind in ("gain", "spend", "credit"):
            if kind == "spend":
                pygame.draw.line(surface, DARK, a, b, size(7))
                pygame.draw.line(surface, AMBER, a, b, size(3))
                pygame.draw.line(surface, GOLD, a, b, size(1))
            for i in range(2 if reduced else (3 if kind == "credit" else 5)):
                u = max(0., min(1., t * 1.4 - i * .08))
                x = round(a[0] + (b[0] - a[0]) * u)
                y = round(a[1] + (b[1] - a[1]) * u + math.sin(u * math.pi) * size(9) * (i % 3 - 1))
                if kind == "credit":
                    pygame.draw.rect(surface, GOLD, pygame.Rect(x-size(2), y-size(2), size(4), size(4)), 1)
                else:
                    pygame.draw.circle(surface, GOLD, (x, y), size(2))
        elif kind in ("repair", "supply", "core", "salvage"):
            radius = size(10 + (1 - (1-t)**2) * (32 if kind == "supply" else 19))
            pygame.draw.circle(surface, DARK, a, radius + size(2), size(4))
            pygame.draw.circle(surface, AMBER, a, radius, size(2))
            pygame.draw.circle(surface, GOLD, a, max(1, radius - size(4)), 1)
            if kind == "repair":
                x, y = a
                pygame.draw.line(surface, GOLD, (x-size(6), y), (x+size(6), y), size(2))
                pygame.draw.line(surface, GOLD, (x, y-size(6)), (x, y+size(6)), size(2))
            if kind == "supply":
                x, y = a
                for dy in (-15, 15):
                    pygame.draw.lines(surface, GOLD, False, [(x, y), (x+size(10), y+dy*scale),
                                      (x+size(25), y+dy*scale)], size(2))
            if kind == "salvage":
                x, y = a
                r = radius + size(3)
                for dx in (-1, 1):
                    for dy in (-1, 1):
                        pygame.draw.lines(surface, GOLD, False,
                            [(x+dx*r, y+dy*r//2), (x+dx*r, y+dy*r),
                             (x+dx*r//2, y+dy*r)], size(2))


def draw_supply_links(surface, runtime, combat, transform, scale):
    if not runtime.supply_active or not combat._last_combat_center:
        return
    center = tuple(round(v) for v in transform(*combat._last_combat_center))
    destinations = []
    if combat.arsenal_runtime and combat.arsenal_runtime.muzzle:
        destinations.append(combat.arsenal_runtime.muzzle)
    destinations.extend((d.x, d.y) for d in combat.drones)
    for pos in destinations:
        end = tuple(round(v) for v in transform(*pos))
        pygame.draw.line(surface, AMBER, center, end, 1)


def draw_arena_status(surface, runtime, rect):
    """Arena-only readout of actual charge consumption and bonus state."""
    if not runtime.stats.capacity or not pygame.font.get_init():
        return
    face = pygame.font.Font(None, 15)
    remaining = max(0., runtime.spend_ready-runtime.clock)
    lines = [f"L2  {runtime.charges}/{runtime.stats.capacity}  ·  CD {remaining:.1f}s"]
    if runtime.metrics["charges_coalesced"]:
        lines.append(f"Zeitgleiche Gewinne: {runtime.metrics['charges_coalesced']} zusammengefasst")
    if remaining > 0 and runtime.last_spent:
        lines.append(f"Ausgabe {runtime.last_spent}" + (" · L8 aktiv" if runtime.last_salvage else ""))
    if runtime.supply_active:
        lines.append(f"L10 Versorgung {runtime.supply_until-runtime.clock:.1f}s")
    box = pygame.Rect(rect.x+5, rect.bottom-5-len(lines)*17-6, min(210, rect.w-10), len(lines)*17+6)
    pygame.draw.rect(surface, (28, 24, 21), box, border_radius=4)
    pygame.draw.rect(surface, AMBER, box, 1, border_radius=4)
    for i, line in enumerate(lines):
        image = face.render(line, True, GOLD)
        surface.blit(image, (box.x+5, box.y+3+i*17))


def draw_indicators(surface, runtime, center, transform, scale):
    if not runtime.stats.capacity:
        return
    x, y = transform(center[0], center[1] + 35)
    step = max(5, round(9 * scale))
    radius = max(2, round(3 * scale))
    for i in range(runtime.stats.capacity):
        p = (round(x + (i - (runtime.stats.capacity-1)/2) * step), round(y))
        pygame.draw.circle(surface, GOLD if i < runtime.charges else DARK, p, radius)
        pygame.draw.circle(surface, AMBER, p, radius, 1)
    if runtime.supply_active:
        pygame.draw.arc(surface, GOLD, pygame.Rect(round(x - 24*scale), round(y - 58*scale),
                        max(2, round(48*scale)), max(2, round(42*scale))), 0, math.pi, 1)
