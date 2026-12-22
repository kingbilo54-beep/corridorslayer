"""Visual feedback for real Bastion events; no collision geometry is changed."""
import math
import pygame

CYAN = (73, 230, 255)
WHITE = (220, 253, 255)
GOLD = (255, 215, 125)


def draw_ship(surface, runtime, center, scale, shield_left, maximum_hp=0.):
    x, y = map(round, center)
    s = max(.25, scale)
    rx, ry = max(8, round(47*s)), max(6, round(30*s))
    box = pygame.Rect(x-rx, y-ry, 2*rx, 2*ry)
    if runtime.stats.rank(1):
        # Hull reinforcement stays on the hull; the impulse uses the outer rim.
        inner = box.inflate(-max(4, round(12*s)), -max(4, round(12*s)))
        for start in (.25, 2.25, 3.4, 5.3):
            pygame.draw.arc(surface, (85, 165, 190), inner, start, start+.42, 1)
    if shield_left > 0:
        pygame.draw.ellipse(surface, CYAN, box, max(1, round(2*s)))
        pygame.draw.ellipse(surface, WHITE, box.inflate(-max(2, round(4*s)), -max(2, round(4*s))), 1)
    capacity = runtime.stats.capacity
    if capacity:
        fill = runtime.energy / capacity
        for i in range(3):
            start = -.95 + i * .65
            color = CYAN if fill * 3 > i else (29, 74, 88)
            outer = box.inflate(max(4, round(10*s)), max(4, round(10*s)))
            pygame.draw.arc(surface, color, outer, start, start + .46, max(1, round(3*s)))
    if runtime.barrier_left > 0:
        outer = box.inflate(max(8, round(20*s)), max(8, round(20*s)))
        pygame.draw.ellipse(surface, GOLD, outer, max(1, round(2*s)))
        if maximum_hp > 0:
            bar = pygame.Rect(x-rx//2, outer.top-max(5, round(7*s)), rx, max(3, round(4*s)))
            pygame.draw.rect(surface, (75, 58, 34), bar)
            fill = bar.copy()
            fill.width = round(bar.w*min(1., runtime.barrier_hp/(.08*maximum_hp)))
            pygame.draw.rect(surface, GOLD, fill)
    if capacity and pygame.font.get_init():
        font = pygame.font.Font(None, max(12, round(15*s)))
        label = f"{runtime.energy:.2f}/{capacity:.1f} s  CD {runtime.discharge_cd:.1f}"
        image = font.render(label, True, CYAN)
        surface.blit(image, image.get_rect(midtop=(x, y+ry+max(3, round(5*s)))))


def draw_effects(surface, runtime, transform, scale, reduced=False):
    from .visual_budget import visible_effects
    for kind, start, end, value, age, duration in visible_effects(runtime.effects, reduced, lambda f: f[0]):
        t = min(1., age / duration)
        a = tuple(round(v) for v in transform(*start))
        b = tuple(round(v) for v in transform(*end))
        if kind in ('reflect', 'discharge', 'nova'):
            color = GOLD if kind == 'nova' else CYAN
            pygame.draw.line(surface, color, a, b, max(1, round((4 if kind != 'reflect' else 2)*scale*(1-t))))
            pygame.draw.circle(surface, WHITE, b, max(2, round((7+8*t)*scale)), 1)
            if kind == 'nova':
                pygame.draw.circle(surface, color, b, max(2, round(value*scale*(.2+.8*t))), 2)
        else:
            color = WHITE if kind == 'precision' else GOLD if kind == 'barrier' else CYAN
            radius = (8 + 18*t) * (1.3 if kind == 'precision' else min(1.6, 1 + value/1000))
            pygame.draw.circle(surface, color, a, max(2, round(radius*scale)), max(1, round(2*scale)))
            if kind == "precision":
                r = max(3, round(radius*scale))
                pygame.draw.line(surface, WHITE, (a[0]-r, a[1]), (a[0]+r, a[1]), 1)
