"""Commander feedback drawn from live, confirmed combat state."""
import math
from functools import lru_cache
import pygame

CYAN = (73, 235, 239)
WHITE = (218, 255, 247)
AMBER = (255, 191, 82)


@lru_cache(maxsize=12)
def _font(size):
    return pygame.font.Font(None, size)


def warning(combat):
    c = combat.commander_runtime
    if (not c or not c.stats.rank(4) or not getattr(combat, 'enemy_attacks_enabled', True)
            or (combat.room_scan_charges > 0 and combat.room_scan_timer <= 0)):
        return None
    import boss_attack_sequences
    import normal_enemy_combat as normal_enemies
    from pve_system import phase_locked
    candidates = []
    for e in combat.enemies:
        if e.hp <= 0 or phase_locked(e):
            continue
        normal = getattr(e, 'normal_action', None)
        if not e.is_boss and normal and normal.stage == 'approach':
            spec = normal_enemies.PROFILES.get(e.enemy_type)
            center = combat._last_combat_center
            if not spec or not center:
                continue
            cx, cy = center
            if spec.projectile:
                target = (max(400., cx+230.), e.base_y)
            else:
                reach, dy = normal_enemies._alignment(e.enemy_type, cx > e.x, combat.ship_shape())
                target = (cx + (-1. if cx > e.x else 1.) * (reach+20.), cy+dy)
            remaining = e.attack_cooldown
            if (math.hypot(e.x-target[0], e.y-target[1]) <= 2.
                    and 0 < remaining <= .10*c.stats.rank(4)):
                candidates.append((remaining, e))
            continue
        if (not e.is_boss or e.boss_attack_phase != 'rest'
                or not boss_attack_sequences.sequences_for(e)
                or boss_attack_sequences.current_sequence(e) is not None
                or not combat._in_player_range(e)):
            continue
        # Dedicated controllers can delay or replace the next authored sequence.
        if (e.enemy_type == 'spire_walker' or
                (e.enemy_type == 'colossal_armadillo' and e.boss_phase == 1) or
                getattr(getattr(e, 'mantis_state', None), 'stage', '') or
                getattr(getattr(e, 'dreadmaw_state', None), 'action', '')):
            continue
        remaining = e.boss_sequence_wait
        if 0 < remaining <= .10*c.stats.rank(4):
            candidates.append((remaining, e))
    if not candidates:
        return None
    remaining, target = min(candidates, key=lambda x: x[0])
    return target, remaining


def draw_effects(surface, combat, transform, scale, reduced=False):
    from .visual_budget import visible_effects
    c = combat.commander_runtime
    def point(p):
        if hasattr(p, 'x'):
            p = (p.x, p.y)
        return tuple(round(v) for v in transform(*p))
    def radius(r): return max(2, round(r*scale))
    if c.valid_mark(combat.enemies):
        x, y = point(c.module.world_position(c.mark, (combat._last_combat_center or (100, 270))[0])
                     if c.module else c.mark)
        r = radius(23 if c.module else 38)
        col = WHITE if c.chain else CYAN
        for dx in (-1, 1):
            for dy in (-1, 1):
                a = (x+dx*r, y+dy*r)
                pygame.draw.lines(surface, col, False, [(a[0]-dx*r//3, a[1]), a,
                                                        (a[0], a[1]-dy*r//3)], max(1, round(2*scale)))
        for i in range(8):
            angle = math.tau*i/8
            if i/8 <= c.mark_left/max(4., 4.+(c.stats.rank(4) if c.extended else 0)):
                pygame.draw.circle(surface, col, (x+round(math.cos(angle)*(r+4)),
                                                  y+round(math.sin(angle)*(r+4))), radius(1))
        if c.chain and not c.superior:
            pygame.draw.circle(surface, AMBER, (x, y), r+radius(5), 1)
    for kind, a, b, started, duration, manual in visible_effects(c.effects, reduced, lambda f: f[0]):
        if kind == 'mark':
            continue
        t = min(1., (c.clock-started)/duration)
        p = point(a)
        color = AMBER if kind in ('interrupt', 'superiority', 'chain') else CYAN
        if kind == 'dodge':
            q = point(combat._last_combat_center or a)
            for offset in (-7, 0, 7):
                pygame.draw.line(surface, color, (p[0]-radius(15), p[1]+offset),
                                 (q[0]-radius(23), q[1]+offset), max(1, round(2*scale)))
        elif kind in ('emp', 'champion', 'interrupt'):
            r = radius(8 + (120 if kind == 'emp' else 30)*t)
            pygame.draw.circle(surface, color, p, r, max(1, round(2*scale*(1-t))))
            if kind == 'emp':
                for i in range(0, 12, 3 if reduced else 1):
                    a0 = math.tau*i/12
                    a1 = a0+.11
                    pygame.draw.line(surface, WHITE, (p[0]+round(r*.9*math.cos(a0)), p[1]+round(r*.9*math.sin(a0))),
                                     (p[0]+round(r*math.cos(a1)), p[1]+round(r*math.sin(a1))), 1)
        elif b is not None:
            q = point(b)
            pygame.draw.line(surface, color, p, q, 1 if kind == 'acquire' else max(1, round(2*scale*(1-t))))
            pygame.draw.circle(surface, WHITE, q, radius(5+10*t), 1)
            if kind == 'superiority':
                r = radius(12+14*t)
                pygame.draw.polygon(surface, AMBER, [(q[0],q[1]-r),(q[0]+r,q[1]),
                    (q[0],q[1]+r),(q[0]-r,q[1])], 2)
    for p in combat.projectiles:
        if p.kind == 'enemy' and p.tactical_pause > 0 and combat.room_scan_timer <= 0:
            pygame.draw.circle(surface, CYAN, point(p), radius(7), 1)
    hint = warning(combat)
    if hint and pygame.font.get_init():
        p = point(hint[0])
        label = _font(max(12, round(15*scale))).render(f"SCAN {hint[1]:.2f}s", True, AMBER)
        surface.blit(label, label.get_rect(midbottom=(p[0], p[1]-radius(48))))


