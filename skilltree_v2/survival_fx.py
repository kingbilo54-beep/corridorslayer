"""Green and white feedback for actual survival events."""
import math
from functools import lru_cache
import pygame

GREEN = (83, 255, 158)
WHITE = (224, 255, 235)
ENERGY = (133, 255, 212)


@lru_cache(maxsize=12)
def _font(size):
    return pygame.font.Font(None, size)


def drone_offset(clock):
    a = clock * 1.4
    return -38 + 9 * math.cos(a), -30 + 8 * math.sin(a)


def draw_ship(surface, runtime, center, scale):
    x, y = center
    s = max(.25, scale)
    if runtime.stats.rank(2):
        dx, dy = drone_offset(runtime.clock)
        p = (round(x + dx*s), round(y + dy*s))
        r = max(3, round(7*s))
        pygame.draw.circle(surface, (20, 72, 54), p, r+1)
        pygame.draw.circle(surface, GREEN, p, r, max(1, round(2*s)))
        pygame.draw.line(surface, WHITE, (p[0]-r, p[1]), (p[0]+r, p[1]), 1)
        pygame.draw.line(surface, WHITE, (p[0], p[1]-r), (p[0], p[1]+r), 1)
    if runtime.stats.rank(3) and pygame.font.get_init():
        font = _font(max(12, round(15*s)))
        label = font.render(f"U {runtime.energy:.2f}/2.00 s", True, GREEN)
        surface.blit(label, label.get_rect(midtop=(round(x), round(y+42*s))))
        bar = pygame.Rect(round(x-25*s), round(y+57*s), max(20, round(50*s)), max(3, round(5*s)))
        pygame.draw.rect(surface, (20, 72, 54), bar, border_radius=2)
        fill = bar.copy()
        fill.width = round(bar.width * min(1., runtime.energy/2.))
        if fill.width:
            pygame.draw.rect(surface, ENERGY, fill, border_radius=2)
        pygame.draw.rect(surface, GREEN, bar, 1, border_radius=2)
    if runtime.stats.rank(9) and pygame.font.get_init():
        font = _font(max(12, round(15*s)))
        label = font.render("R: AUS" if runtime.rescue_used else "R: BEREIT", True,
                            (105, 145, 124) if runtime.rescue_used else WHITE)
        surface.blit(label, label.get_rect(midtop=(round(x), round(y+65*s))))


def draw_effects(surface, runtime, transform, scale, reduced=False):
    from .visual_budget import visible_effects
    for kind, start, end, age, duration in visible_effects(runtime.effects, reduced, lambda f: f[0]):
        t = min(1., age / duration)
        a = tuple(round(v) for v in transform(*start))
        b = tuple(round(v) for v in transform(*end))
        if kind == "heal":
            # Only committed HP recovery creates inward-moving threads.
            r = max(3, round((26-15*t)*scale))
            for dx, dy in ((-1, -1), (-1, 1), (1, -1), (1, 1))[:2 if reduced else 4]:
                pygame.draw.line(surface, GREEN, (a[0]+dx*r, a[1]+dy*r), a, 1)
            pygame.draw.circle(surface, WHITE, a, max(2, round(5*scale)), 1)
        elif kind == "overflow":
            destination = (a[0]-round(18*scale), a[1]+round(30*scale))
            pygame.draw.line(surface, ENERGY, a, destination, 1)
            pygame.draw.circle(surface, GREEN, destination, max(2, round(5*scale)), 1)
        elif kind == "drone":
            dx, dy = drone_offset(runtime.clock)
            a = (round(a[0]+dx*scale), round(a[1]+dy*scale))
            pygame.draw.line(surface, GREEN, a, b, max(1, round(2*scale)))
        elif kind in ("bridge", "pulse", "leech"):
            pygame.draw.line(surface, GREEN if kind == "bridge" else WHITE, a, b,
                             max(1, round(({"bridge": 3, "pulse": 6, "leech": 2}[kind])*scale*(1-t))))
            pygame.draw.circle(surface, ENERGY, b, max(2, round((6+14*t)*scale)), 1)
        else:
            color = WHITE if kind == "rescue" else ENERGY if kind == "overflow" else GREEN
            radius = (8 + (35 if kind == "rescue" else 14)*t) * scale
            pygame.draw.circle(surface, color, a, max(2, round(radius)), max(1, round(2*scale)))
            if kind == "triage":
                pygame.draw.circle(surface, WHITE, a, max(2, round(radius*1.35)), 1)
                dx, dy = drone_offset(runtime.clock)
                origin = (round(a[0]+dx*scale), round(a[1]+dy*scale))
                pygame.draw.line(surface, WHITE, (origin[0], origin[1]+3), (a[0], a[1]+3), 1)
