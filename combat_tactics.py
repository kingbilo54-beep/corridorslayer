"""Small, data-driven primitives for future tactical boss mechanics."""

from __future__ import annotations

from dataclasses import dataclass, field
import math


@dataclass
class InterruptibleAttack:
    attack_id: str
    interruptible: bool = False
    windup: float = 1.0
    window_start: float = 0.25
    window_end: float = 0.80
    release_at: float = 0.95
    recovery: float = 1.0
    damage: float = 20.0
    state: str = "idle"
    elapsed: float = 0.0
    recovery_left: float = 0.0
    effect_emitted: bool = False
    result: str = "none"

    def start(self) -> bool:
        if self.state not in ("idle", "complete"):
            return False
        self.state = "windup"
        self.elapsed = 0.0
        self.recovery_left = 0.0
        self.effect_emitted = False
        self.result = "pending"
        return True

    @property
    def can_interrupt_now(self) -> bool:
        return (self.interruptible and self.state == "windup"
                and self.window_start <= self.elapsed <= self.window_end
                and not self.effect_emitted)

    def interrupt(self) -> bool:
        if not self.can_interrupt_now:
            return False
        self.state = "recovery"
        self.recovery_left = max(0.0, float(self.recovery))
        self.result = "interrupted"
        # The attack has one not-yet-released effect. It is intentionally
        # discarded here; projectiles already emitted belong to combat.
        self.effect_emitted = True
        return True

    def advance(self, dt: float) -> bool:
        """Advance and return True exactly when the attack releases its effect."""
        dt = max(0.0, float(dt))
        if self.state == "windup":
            old = self.elapsed
            self.elapsed += dt
            if not self.effect_emitted and old < self.release_at <= self.elapsed:
                self.effect_emitted = True
                self.result = "released"
                self.state = "recovery"
                self.recovery_left = max(0.0, float(self.recovery))
                return True
        elif self.state == "recovery":
            self.recovery_left = max(0.0, self.recovery_left - dt)
            if self.recovery_left <= 0.0:
                self.state = "complete"
        return False


@dataclass
class BossDefenseState:
    """Optional temporary or phase-based defense modifiers; defaults are inert."""
    armor_state: str = "open"       # open | closed
    closed_armor_dr: float = 0.0
    shield_active: bool = False
    shield_dr: float = 0.0
    vulnerable: bool = False
    vulnerability_multiplier: float = 1.0
    damage_multiplier: float = 1.0
    invulnerable: bool = False
    regeneration_per_second: float = 0.0
    shield_duration: float = 0.0
    vulnerability_duration: float = 0.0
    invulnerable_duration: float = 0.0

    def advance(self, dt: float) -> None:
        dt = max(0.0, float(dt))
        if self.shield_duration > 0.0:
            self.shield_duration = max(0.0, self.shield_duration - dt)
            if self.shield_duration == 0.0:
                self.shield_active = False
        if self.vulnerability_duration > 0.0:
            self.vulnerability_duration = max(0.0, self.vulnerability_duration - dt)
            if self.vulnerability_duration == 0.0:
                self.vulnerable = False
        if self.invulnerable_duration > 0.0:
            self.invulnerable_duration = max(0.0, self.invulnerable_duration - dt)
            if self.invulnerable_duration == 0.0:
                self.invulnerable = False


@dataclass
class BossModule:
    component_id: str
    boss_id: str
    offset_x: float
    offset_y: float
    radius: float
    hp: float
    max_hp: float
    dr: float | None = None
    attackable: bool = True
    destroy_behavior: str = "disable"
    destroyed: bool = False
    mirror_with_facing: bool = True

    def world_position(self, boss, player_x: float) -> tuple[float, float]:
        # x offsets are authored in the boss's facing frame. All current
        # combat boss renderers orient the face toward the player's side.
        facing = (-1.0 if float(player_x) < float(boss.x) else 1.0) \
            if self.mirror_with_facing else 1.0
        return (float(boss.x) + float(self.offset_x) * facing,
                float(boss.y) + float(self.offset_y))


def segment_circle_time(x1, y1, x2, y2, cx, cy, radius):
    """Earliest normalized segment parameter intersecting a circle, else None."""
    dx, dy = float(x2) - float(x1), float(y2) - float(y1)
    fx, fy = float(x1) - float(cx), float(y1) - float(cy)
    a = dx * dx + dy * dy
    r = max(0.0, float(radius))
    # A swept segment that starts inside the hit circle is already a contact.
    # The quadratic entry root is negative in that case, and checking only
    # roots inside [0, 1] would otherwise let the projectile escape unharmed.
    if fx * fx + fy * fy <= r * r:
        return 0.0
    if a <= 1e-12:
        return None
    b = 2.0 * (fx * dx + fy * dy)
    c = fx * fx + fy * fy - r * r
    disc = b * b - 4.0 * a * c
    if disc < 0.0:
        return None
    root = math.sqrt(disc)
    t0, t1 = (-b - root) / (2.0 * a), (-b + root) / (2.0 * a)
    if 0.0 <= t0 <= 1.0:
        return t0
    if 0.0 <= t1 <= 1.0:
        return t1
    return None
