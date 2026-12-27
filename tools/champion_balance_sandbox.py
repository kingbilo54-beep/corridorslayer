"""CHM-08 decision sandbox. Never imported by the production game.

All values are proposals for isolated testing, not approved balance settings.
Damage uses the supplied disposable ArenaCombat's real mitigation path.
"""
from dataclasses import dataclass
from math import hypot


@dataclass(frozen=True)
class Event:
    time: float
    factor: float
    area: float = 0.
    max_targets: int = 1
    per_target_limit: int = 99


@dataclass(frozen=True)
class Proposal:
    champion: str
    clip: str
    fx: str
    duration: float
    cooldown: float
    events: tuple
    slow: float = 0.
    slow_duration: float = 0.


TEST_ONLY = {
    "kuroi": Proposal("kuroi", "attack_combo", "slash_effect", 8.34, 20., (
        Event(2.90, .65), Event(3.50, .65), Event(4.10, .65), Event(5.25, 1.55))),
    "lunar_crescent": Proposal("lunara", "lunar_crescent_cast", "lunar_crescent_projectile",
                              4., 16., (Event(2., .7), Event(2.35, .7), Event(2.70, .7))),
    "eclipse": Proposal("lunara", "eclipse_cast", "eclipse_implosion", 4., 22.,
                        (Event(3., 2.4, 90., 3),), .20, 1.5),
    "moonfall": Proposal("lunara", "moonfall_cast", "moonfall_projectile", 4., 20.,
                         tuple(Event(2.+i*.35, .75, 85., 3, 2) for i in range(4))),
    "solar_judgment": Proposal("solaris", "solar_judgment_cast", "solar_explosion", 4., 24.,
                               (Event(3., 2.8, 100., 3),)),
    "divine_radiance": Proposal("solaris", "divine_radiance_cast", "divine_radiance_beam",
                                4., 20., tuple(Event(2.+i*.5, .9) for i in range(3))),
    "heavens_arsenal": Proposal("solaris", "heavens_arsenal_cast", "celestial_spear_projectile",
                               4., 24., tuple(Event(2.+i*.3, .65, 80., 3, 3) for i in range(5))),
}


class SandboxAction:
    """One cast in a disposable arena. No rewards, saves, or production unlocks."""
    def __init__(self, key, combat, target, base_damage=None):
        self.spec = TEST_ONLY[key]
        self.key = key
        self.combat = combat
        self.target = target
        self.base_damage = (combat.support_cannon_damage if base_damage is None else float(base_damage))
        self.age = 0.
        self.next_event = 0
        self.hit_counts = {}
        self.damage = 0.
        self.controls = []
        self.finished = False
        self.buff_ready = key == "kuroi"

    def advance(self, dt):
        if self.finished:
            return 0.
        self.age += max(0., float(dt))
        dealt = 0.
        while (self.next_event < len(self.spec.events)
               and self.spec.events[self.next_event].time <= self.age):
            event = self.spec.events[self.next_event]
            self.next_event += 1
            if (self.target not in self.combat.enemies or self.target.hp <= 0):
                continue
            candidates = [self.target]
            if event.area:
                candidates += sorted((e for e in self.combat.enemies
                                      if e is not self.target and e.hp > 0
                                      and hypot(e.x-self.target.x, e.y-self.target.y) <= event.area),
                                     key=lambda e: hypot(e.x-self.target.x, e.y-self.target.y))
            used = 0
            for enemy in candidates:
                key = id(enemy)
                if self.hit_counts.get(key, 0) >= event.per_target_limit:
                    continue
                if used >= event.max_targets:
                    break
                self.hit_counts[key] = self.hit_counts.get(key, 0) + 1
                used += 1
                before = enemy.hp
                applied = self.combat._apply_enemy_damage(enemy, self.base_damage * event.factor,
                                                "champion")
                dealt += max(0., before-enemy.hp)
                if applied > 0 and self.spec.slow and enemy.hp > 0 and not getattr(enemy, "is_boss", False):
                    # Sandbox marker only. No production movement/status implementation.
                    self.controls.append((enemy, self.spec.slow, self.spec.slow_duration))
        self.damage += dealt
        self.finished = self.age >= self.spec.duration
        return dealt



    def consume_main_salvo(self, raw):
        """Proposed Kuroi buff, one main salvo within four seconds only."""
        if self.buff_ready and self.age < 4.:
            self.buff_ready = False
            return float(raw) * 1.10
        return float(raw)
