"""Frame-timed combat for the twelve authored normal enemy sheets.

The production sheets use row-major frames. Frame numbers here are zero based.
Only normal enemies in PROFILES use this controller.
"""
from dataclasses import dataclass
from functools import lru_cache
import math

import combat_hit_geometry as geometry
import normal_enemy_shapes as shapes


@dataclass(frozen=True)
class Profile:
    attack: str
    projectile: str = ""
    duration: float = .55
    release_frame: int = 7
    contact_first: int = 7
    contact_last: int = 10


PROFILES = {
    "carrier": Profile("rocket", "rocket"),
    "crystal": Profile("crystal_stab"),
    "eye": Profile("tentacle_thrust"),
    "hive": Profile("ram"),
    "husk": Profile("armor_ram"),
    "interceptor": Profile("wing_slash"),
    "lancer": Profile("lance_thrust"),
    "medusa": Profile("tentacle_strike"),
    "shard": Profile("crystal_shard", "shard"),
    "skitter": Profile("sting"),
    "stalker": Profile("sickle_slash"),
    "wraith": Profile("phase_dash"),
}
FRAME_COUNT = 16
DEATH_SECONDS = .8
IMPACT_SECONDS = .4
HURT_SECONDS = .72
MOVE_CYCLE_PIXELS = {
    "carrier": 150, "crystal": 70, "eye": 80, "hive": 110,
    "husk": 95, "interceptor": 170, "lancer": 120, "medusa": 85,
    "shard": 75, "skitter": 60, "stalker": 90, "wraith": 80,
}


@dataclass
class Action:
    stage: str = "approach"
    elapsed: float = 0.
    start: tuple = (0., 0.)
    strike: tuple = (0., 0.)
    released: bool = False
    hit: bool = False
    facing_right: bool = False
    dodge_candidate: int | None = None
    hangar_dodge_candidate: int | None = None


def _toward(point, target, distance):
    dx, dy = target[0] - point[0], target[1] - point[1]
    length = math.hypot(dx, dy)
    if length <= max(0., distance) or length < 1e-8:
        return target
    scale = max(0., distance) / length
    return point[0] + dx * scale, point[1] + dy * scale


def _lerp(a, b, t):
    t = max(0., min(1., t))
    t = t * t * (3. - 2. * t)
    return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t


def _pose(action, progress, attack):
    # The first four cells prepare, cells 5–10 strike, and the rest recover.
    if progress < .25:
        return action.start
    if progress < .5:
        t = (progress - .25) / .25
        if attack == "phase_dash":
            t = 1. - (1. - t) ** 3
        x, y = _lerp(action.start, action.strike, t)
        if attack in ("wing_slash", "sickle_slash", "tentacle_strike"):
            y -= math.sin(math.pi * t) * 7.
        return x, y
    if progress < .625:
        return action.strike
    return _lerp(action.strike, action.start, (progress - .625) / .375)


@lru_cache(maxsize=256)
def _alignment(kind, right, ship_shape):
    """Align the forward striking surface with an actual ship strip."""
    contact = shapes.shape(kind, "contact", 8, right)
    candidates = []
    for l, t, r, b in contact:
        for sl, st, sr, sb in ship_shape:
            dy = (st + sb - t - b) * .5
            reach = r - sl if right else sr - l
            if reach > 0 and abs(dy) <= 45.:
                candidates.append((reach - abs(dy) * .3, reach, dy))
    if not candidates:
        return 80., 0.
    _, reach, dy = max(candidates)
    return reach, dy


def advance(combat, enemy, cx, cy, dt, previous_player, *, attacks_enabled=True,
            movement_enabled=True):
    """Advance position and animation together. Return no legacy attack state."""
    spec = PROFILES[enemy.enemy_type]
    action = enemy.normal_action
    if action is None:
        action = enemy.normal_action = Action()
    if enemy.hp <= 0 or dt <= 0:
        return
    enemy.attack_cooldown = max(0., enemy.attack_cooldown - dt)
    if action.stage == "approach":
        action.facing_right = cx > enemy.x
        if spec.projectile:
            target = (max(400., cx + 230.), enemy.base_y)
        else:
            reach, dy = _alignment(enemy.enemy_type, action.facing_right, combat.ship_shape())
            side = -1. if action.facing_right else 1.
            target = (cx + side * (reach + 20.), cy + dy)
        before = (enemy.x, enemy.y)
        if movement_enabled:
            pos = _toward(before, target, max(0., enemy.speed) * dt)
            enemy.x, enemy.y = pos
        distance = math.hypot(enemy.x - before[0], enemy.y - before[1])
        enemy.move_velocity = distance / dt
        desired = ("hurt" if enemy.hurt_t > 0 else
                   "move" if distance > .01 else "idle")
        if enemy.anim_state != desired:
            enemy.anim_state, enemy.anim_elapsed = desired, 0.
        else:
            enemy.anim_elapsed += (distance / MOVE_CYCLE_PIXELS[enemy.enemy_type] * 2.
                                   if desired == "move" else dt)
        enemy.anim_attack_t = 0.
        ready = math.hypot(enemy.x - target[0], enemy.y - target[1]) <= 2.
        if ready and attacks_enabled and enemy.attack_cooldown <= 0:
            action.stage, action.elapsed = "attack", 0.
            action.start = (enemy.x, enemy.y)
            if spec.projectile:
                action.strike = action.start
            else:
                reach, dy = _alignment(enemy.enemy_type, action.facing_right, combat.ship_shape())
                side = -1. if action.facing_right else 1.
                action.strike = (cx + side * max(0., reach - 8.), cy + dy)
            action.released = action.hit = False
            action.dodge_candidate = None
            action.hangar_dodge_candidate = None
            enemy.anim_state, enemy.anim_elapsed = "attack", 0.
            enemy.anim_attack_t = spec.duration
            enemy.attack_cooldown = combat._normal_cooldown(enemy.enemy_type)
            combat._begin_normal_attack(enemy)
        return

    # Split long updates at animation boundaries so contact windows cannot be skipped.
    end = min(spec.duration, action.elapsed + dt)
    start_time = action.elapsed
    while action.elapsed < end - 1e-9:
        old = action.elapsed
        boundary = (math.floor(old / spec.duration * FRAME_COUNT + 1e-8) + 1)
        new = min(end, boundary * spec.duration / FRAME_COUNT)
        a = _pose(action, old / spec.duration, spec.attack)
        b = _pose(action, new / spec.duration, spec.attack)
        if not movement_enabled:
            a = b = (enemy.x, enemy.y)
        old_fraction = (old - start_time) / dt
        new_fraction = (new - start_time) / dt
        def player_at(f):
            return (previous_player[0] + (cx - previous_player[0]) * f,
                    previous_player[1] + (cy - previous_player[1]) * f)
        release = spec.duration * spec.release_frame / FRAME_COUNT
        if not action.released and old < release <= new + 1e-9:
            action.released = True
            if attacks_enabled:
                if spec.projectile:
                    combat._fire_normal_projectile(
                        enemy, spec.projectile, b, (cx, cy), max(0., release - start_time))
                else:
                    combat._normal_attack_event(enemy, spec.attack)
        active_start = spec.duration * spec.contact_first / FRAME_COUNT
        active_end = spec.duration * spec.contact_last / FRAME_COUNT
        if (not spec.projectile and attacks_enabled and not action.hit
                and old < active_end - 1e-9 and new > active_start + 1e-9):
            # Boundaries above coincide with the start/end of the active cells.
            frame = min(9, max(7, int((old + new) * .5 / spec.duration * FRAME_COUNT)))
            if geometry.bodies_touch(a, b, player_at(old_fraction), player_at(new_fraction),
                    shapes.shape(enemy.enemy_type, "contact", frame, action.facing_right),
                    combat.ship_shape(), combat.ship_collision_angle):
                action.hit = True
                combat._ship_damage(enemy.damage, b[0], b[1], source=enemy)
            else:
                commander = getattr(combat, 'commander_runtime', None)
                base = getattr(combat, '_dodge_base_center', None)
                if (base and combat.dodge_offset_y and
                        geometry.bodies_touch(a, b, base, base,
                            shapes.shape(enemy.enemy_type, 'contact', frame, action.facing_right),
                            combat.ship_shape(), combat.ship_collision_angle)):
                    if commander and combat.dodge_elapsed <= commander.stats.dodge_window + 1e-9:
                        action.dodge_candidate = commander.dodge_id
                    action.hangar_dodge_candidate = combat.interior_hangar.dodge_token
                if new >= active_end - 1e-9 and action.hangar_dodge_candidate is not None:
                    if not action.hit and action.hangar_dodge_candidate == combat.interior_hangar.dodge_token:
                        command = getattr(combat, "command_room", None)
                        if command:
                            command.counter(enemy, "dodge")
                        combat.interior_hangar.defense_success("dodge", combat._hangar_count())
                    action.hangar_dodge_candidate = None
            if new >= active_end - 1e-9 and action.dodge_candidate is not None:
                commander = getattr(combat, 'commander_runtime', None)
                if commander and commander.dodge_id == action.dodge_candidate and not action.hit:
                    combat._record_dodge_avoid(enemy, enemy.damage, eligible=True)
                action.dodge_candidate = None
        enemy.x, enemy.y = b
        action.elapsed = new
    enemy.anim_state = "attack"
    enemy.anim_elapsed = action.elapsed
    enemy.anim_attack_t = max(0., spec.duration - action.elapsed)
    enemy.move_velocity = 0.
    if action.elapsed >= spec.duration - 1e-9:
        action.stage, action.elapsed = "approach", 0.
        enemy.anim_state, enemy.anim_elapsed = "idle", 0.
        enemy.anim_attack_t = 0.
