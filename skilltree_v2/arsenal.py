"""Arsenal-only stat resolution and per-salvo state. Opt-in for the test arena."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from math import prod

import rpg_config as cfg
from . import load_catalog, SkillService, ProgressEvidence
from .bastion import BastionStats
from .survival import SurvivalStats
from .commander import CommanderStats
from .logistics import LogisticsStats, validate_logistics_build, LOGISTICS_PRESETS

SIDE_FACTOR = 0.35
PIERCE_FACTORS = (0.25, 0.125)
SPLASH_FACTOR = 0.25
SECONDARY_CAP = 0.45
SPLASH_RADIUS = 90.0
FREQUENCY_CAP = 0.60
SITUATION_CAP = 0.45
CRIT_CAP = 0.65
OVERDRIVE_SECONDS = 6.0
OVERDRIVE_COOLDOWN = 30.0

PRESETS = {
    0: {},
    6: {"A1": 2, "A2": 2, "A4": 1},
    12: {"A1": 2, "A2": 2, "A3": 2, "A4": 1, "A5": 1, "A6": 1},
    24: {"A1": 2, "A2": 2, "A3": 2, "A4": 2, "A5": 2, "A6": 2,
         "A7": 1, "A8": 1},
    30: {"A1": 2, "A2": 2, "A3": 2, "A4": 2, "A5": 2, "A6": 2,
         "A7": 1, "A8": 1, "A10": 1},
    36: {**{f"A{i}": 3 for i in range(1, 4)},
         **{f"A{i}": 2 for i in range(4, 7)},
         **{f"A{i}": 1 for i in range(7, 11)}},
}


def validate_build(ranks):
    service = SkillService(load_catalog())
    if not isinstance(ranks, dict) or any(k not in service.catalog.skills or not k.startswith("A")
                                          for k in ranks):
        raise ValueError("Only Arsenal ranks are permitted")
    progress = ProgressEvidence(60, frozenset((c, s) for c in range(3) for s in range(1, 16)),
                                service.catalog.awards.bosses)
    from .service import Profile
    return dict(service.commit_draft(Profile("arena-arsenal", progress), ranks).ranks)


def validate_drone_build(ranks):
    """Validate the second tree against the same catalog and purchase rules."""
    service = SkillService(load_catalog())
    if not isinstance(ranks, dict) or any(k not in service.catalog.skills or not k.startswith("D")
                                          for k in ranks):
        raise ValueError("Only Drohnenkommando ranks are permitted")
    progress = ProgressEvidence(60, frozenset((c, s) for c in range(3) for s in range(1, 16)),
                                service.catalog.awards.bosses)
    from .service import Profile
    return dict(service.commit_draft(Profile("arena-drones", progress), ranks).ranks)


def validate_bastion_build(ranks):
    service = SkillService(load_catalog())
    if not isinstance(ranks, dict) or any(k not in service.catalog.skills or not k.startswith("B")
                                          for k in ranks):
        raise ValueError("Only Bastion ranks are permitted")
    progress = ProgressEvidence(60, frozenset((c, s) for c in range(3) for s in range(1, 16)),
                                service.catalog.awards.bosses)
    from .service import Profile
    return dict(service.commit_draft(Profile("arena-bastion", progress), ranks).ranks)


def validate_survival_build(ranks):
    service = SkillService(load_catalog())
    if not isinstance(ranks, dict) or any(k not in service.catalog.skills or not k.startswith("U") for k in ranks):
        raise ValueError("Only Überleben ranks are permitted")
    progress = ProgressEvidence(60, frozenset((c, s) for c in range(3) for s in range(1, 16)),
                                service.catalog.awards.bosses)
    from .service import Profile
    return dict(service.commit_draft(Profile("arena-survival", progress), ranks).ranks)


def validate_commander_build(ranks):
    service = SkillService(load_catalog())
    if not isinstance(ranks, dict) or any(k not in service.catalog.skills or not k.startswith("K") for k in ranks):
        raise ValueError("Only Kommandant ranks are permitted")
    progress = ProgressEvidence(60, frozenset((c, s) for c in range(3) for s in range(1, 16)),
                                service.catalog.awards.bosses)
    from .service import Profile
    return dict(service.commit_draft(Profile("arena-commander", progress), ranks).ranks)


COMMANDER_PRESETS = {
    0: {}, 6: {"K1": 2, "K2": 2, "K3": 2},
    12: {"K1": 2, "K2": 2, "K3": 2, "K4": 1, "K5": 1, "K6": 1},
    24: {**{f"K{i}": 3 for i in range(1, 4)}, **{f"K{i}": 2 for i in range(4, 7)}, "K8": 1},
    30: {**{f"K{i}": 3 for i in range(1, 4)}, **{f"K{i}": 2 for i in range(4, 7)},
         "K7": 1, "K8": 1, "K9": 1},
    36: {**{f"K{i}": 3 for i in range(1, 4)}, **{f"K{i}": 2 for i in range(4, 7)},
         **{f"K{i}": 1 for i in range(7, 11)}},
}


SURVIVAL_PRESETS = {
    0: {},
    6: {"U1": 2, "U2": 2, "U3": 2},
    12: {"U1": 2, "U2": 2, "U3": 2, "U4": 1, "U5": 1, "U6": 1},
    24: {"U1": 3, "U2": 3, "U3": 3, "U4": 2, "U5": 2, "U6": 2, "U7": 1},
    30: {"U1": 3, "U2": 3, "U3": 3, "U4": 2, "U5": 2, "U6": 2, "U7": 1, "U8": 1, "U9": 1},
    36: {**{f"U{i}": 3 for i in range(1, 4)}, **{f"U{i}": 2 for i in range(4, 7)},
         **{f"U{i}": 1 for i in range(7, 11)}},
}


BASTION_PRESETS = {
    0: {},
    6: {"B1": 1, "B2": 3, "B5": 1},
    12: {"B1": 2, "B2": 2, "B3": 2, "B4": 1, "B5": 1, "B6": 1},
    24: {"B1": 3, "B2": 3, "B3": 3, "B4": 2, "B5": 2, "B6": 2, "B7": 1},
    30: {"B1": 3, "B2": 3, "B3": 3, "B4": 2, "B5": 2, "B6": 2,
         "B7": 1, "B8": 1, "B9": 1},
    36: {"B1": 3, "B2": 3, "B3": 3, "B4": 2, "B5": 2, "B6": 2,
         "B7": 1, "B8": 1, "B9": 1, "B10": 1},
}

DRONE_PRESETS = {
    0: {},
    6: {"D1": 2, "D2": 2, "D3": 2},
    12: {"D1": 2, "D2": 2, "D3": 2, "D4": 1, "D5": 1, "D6": 1},
    24: {"D1": 2, "D2": 2, "D3": 2, "D4": 2, "D5": 2, "D6": 2,
         "D7": 1, "D8": 1},
    30: {**{f"D{i}": 3 for i in range(1, 4)},
         **{f"D{i}": 2 for i in range(4, 7)}, **{f"D{i}": 1 for i in range(7, 10)}},
    36: {**{f"D{i}": 3 for i in range(1, 4)},
         **{f"D{i}": 2 for i in range(4, 7)}, **{f"D{i}": 1 for i in range(7, 11)}},
}


@dataclass(frozen=True)
class Loadout:
    cannon: int = 1
    drive: int = 1
    hull: int = 1
    reactor: int = 1
    player: int = 1
    # Equipped champion permanent damage multipliers and interval factors.
    champions: tuple[tuple[float, float], ...] = ()
    collection: float = 0.0
    hangar: int = 1
    shield: int = 1
    hull_module: int = 1
    repair: int = 1
    champion_hp: float = 0.0
    radar: int = 1


@dataclass(frozen=True)
class DroneStats:
    damage: float
    crit_chance: float
    frequency_bonus: float
    count: int
    loan: bool
    ranks: tuple[int, ...]
    reference_dps: float

    def rank(self, skill):
        return self.ranks[skill - 1]

    def interval(self, index, logistics=False):
        return (1.15 + 0.18 * (index % 3)) / (1.0 + min(.45, self.frequency_bonus
                                                         + (.20 if logistics else 0.)))

    def situation(self, wedge, focused):
        return min(SITUATION_CAP, (0.04 * self.rank(5) if wedge else 0.0)
                   + (0.10 if self.rank(9) and focused else 0.0))


@dataclass(frozen=True)
class Stats:
    support_damage: float
    main_damage: float
    frequency: float
    crit_chance: float
    crit_multiplier: float
    support_crit_chance: float
    projectile_speed: float
    range_bonus: float
    side_count: int
    pierce_rank: int
    splash: bool
    cadence: bool
    boss_bonus: float
    overdrive: bool

    @property
    def expected_crit(self):
        return 1.0 + self.crit_chance * (self.crit_multiplier - 1.0)

    def interval(self, active=False, logistics=False):
        bonus = min(FREQUENCY_CAP, self.frequency + (0.25 if active else 0.0)
                    + (0.20 if logistics else 0.0))
        return 1.0 / (self.base_frequency * (1.0 + bonus))

    # Kept separate from the additive skill frequency bonus.
    base_frequency: float = 1.0
    drone: DroneStats | None = None
    bastion: BastionStats | None = None
    survival: SurvivalStats | None = None
    commander: CommanderStats | None = None
    logistics: LogisticsStats | None = None


def resolve(ranks, loadout, *, base_damage, cannon_mult, base_interval, hull_bonus=0.03,
            drone_ranks=None, bastion_ranks=None, survival_ranks=None, commander_ranks=None,
            logistics_ranks=None):
    """Resolve once from unmodified equipment. Legacy skill modifiers never enter."""
    ranks = validate_build(ranks)
    r = lambda n: ranks.get("A" + str(n), 0)
    base = cfg.cannon_base_damage(loadout.cannon, base_damage, cannon_mult)
    support_base = cfg.support_cannon_base_damage(loadout.cannon, base_damage, cannon_mult)
    champion_damage = sum(float(dmg) - 1.0 for dmg, _ in loadout.champions)
    level_damage = cfg.player_level_bonuses(loadout.player)["dmg_pct"]
    common = 1.0 + hull_bonus * (loadout.hull - 1) + level_damage + champion_damage
    support = support_base * common
    main = base * (common + 0.10 * r(1))
    champ_frequency = prod(1.0 / float(interval) for _, interval in loadout.champions
                           if float(interval) > 0.5)
    base_frequency = cfg.drive_fire_rate_multiplier(loadout.drive) * champ_frequency / base_interval
    support_crit = max(0.0, min(CRIT_CAP, 0.02 * (loadout.reactor - 1)))
    crit = min(CRIT_CAP, support_crit + 0.03 * r(6))
    bastion = survival = None
    g = max(1, loadout.hangar)
    regular = min(6, g - 1) if g > 1 else 0
    base_drone_damage = (0.5 * support * cfg.hangar_damage_multiplier(g)
                         * (1 + 0.06 * (loadout.reactor - 1) + loadout.collection))
    reference = support * base_frequency * (1 + support_crit)
    reference += sum(base_drone_damage * (1 + support_crit) / (1.15 + 0.18 * (i % 3))
                     for i in range(regular))
    logistics = (LogisticsStats.resolve(logistics_ranks, reference)
                 if logistics_ranks is not None else None)
    commander = None
    if commander_ranks is not None:
        kr = validate_commander_build(commander_ranks)
        commander = CommanderStats(tuple(kr.get(f"K{i}", 0) for i in range(1, 11)), reference)
        factor = commander.champion_factor
        # Scale only positive equipped contributions. Collection and hull stay independent.
        champion_damage = sum((float(d) - 1.) * (factor if d > 1. else 1.)
                              for d, _ in loadout.champions)
        common = 1. + hull_bonus * (loadout.hull - 1) + level_damage + champion_damage
        support, main = support_base * common, base * (common + .10 * r(1))
        # Loadout stores interval factors. Scale the positive frequency excess.
        champ_frequency = prod(1. + (1. / float(i)-1.) * (factor if i < 1. else 1.)
                               for _, i in loadout.champions if float(i) > .5)
        base_frequency = cfg.drive_fire_rate_multiplier(loadout.drive) * champ_frequency / base_interval
    if bastion_ranks is not None:
        br = validate_bastion_build(bastion_ranks)
        bastion = BastionStats(tuple(br.get(f"B{i}", 0) for i in range(1, 11)), reference)
    if survival_ranks is not None:
        ur = validate_survival_build(survival_ranks)
        survival = SurvivalStats(tuple(ur.get(f"U{i}", 0) for i in range(1, 11)), reference)
    # Regular hangar craft exist at rank zero, independently of Drohnenkommando.
    dr = validate_drone_build(drone_ranks or {})
    d = lambda n: dr.get("D" + str(n), 0)
    extra = d(4) if g > 1 else 0
    blocked = max(0, regular + extra - 6)
    loan = g == 1 and d(1) > 0
    count = int(loan) if g == 1 else min(6, g - 1 + extra)
    hangar_mult = cfg.hangar_damage_multiplier(g)
    drone_damage = (0.5 * support * hangar_mult *
                    (1 + 0.06 * (loadout.reactor - 1) + loadout.collection
                     + 0.05 * d(1) + 0.04 * blocked))
    offensive_factor = cfg.drone_damage_factor(loadout.cannon, cannon_mult, d(1))
    drone = DroneStats(drone_damage * offensive_factor * (0.35 if loan else 1.0), support_crit,
                       min(0.45, 0.05 * d(2)), count, loan,
                       tuple(d(i) for i in range(1, 11)), reference * offensive_factor)
    return Stats(support, main, 0.05 * r(2), crit, min(2.50, 2.0 + 0.20 * r(9)),
                 support_crit, 600.0 * (1 + 0.08 * r(3)), 0.06 * r(3), r(4), r(5),
                 bool(r(7)), bool(r(8)), 0.08 * r(9), bool(r(10)), base_frequency, drone, bastion, survival,
                 commander, logistics)


@dataclass
class Salvo:
    id: int
    critical: bool
    crit_factor: float
    main_value: float
    successful: bool = False
    cadence_bonus: bool = False
    splash_checked: bool = False
    secondary_used: float = 0.0
    special: bool = False


@dataclass
class Effect:
    kind: str
    x: float
    y: float
    duration: float
    radius: float = 0.0
    age: float = 0.0


@dataclass
class ArsenalRuntime:
    stats: Stats
    next_id: int = 0
    successful_salvos: int = 0
    cadence_progress: int = 0
    active_left: float = 0.0
    cooldown_left: float = 0.0
    metrics: Counter = field(default_factory=Counter)
    effects: list[Effect] = field(default_factory=list)
    muzzle: tuple[float, float] | None = None
    target_id: int | None = None

    def advance(self, dt):
        dt = max(0.0, float(dt))
        self.active_left = max(0.0, self.active_left - dt)
        self.cooldown_left = max(0.0, self.cooldown_left - dt)
        for fx in self.effects:
            fx.age += dt
        self.effects[:] = [fx for fx in self.effects if fx.age < fx.duration]

    def activate(self):
        if not self.stats.overdrive or self.cooldown_left > 0:
            return False
        self.active_left, self.cooldown_left = OVERDRIVE_SECONDS, OVERDRIVE_COOLDOWN
        return True

    def effect(self, kind, x, y, duration, radius=0.0):
        self.effects.append(Effect(kind, float(x), float(y), duration, radius))
        # Bound transient visuals even under very high firing rates.
        if len(self.effects) > 256:
            del self.effects[:-256]

    def new_salvo(self, roll, crit_bonus=0.0, *, special=False):
        self.next_id += 1
        critical = roll < min(CRIT_CAP, self.stats.crit_chance + max(0.0, crit_bonus))
        factor = self.stats.crit_multiplier if critical else 1.0
        self.metrics["salvos"] += 1
        self.metrics["critical_salvos"] += int(critical)
        self.metrics["main_fired"] += 1
        self.metrics["side_fired"] += self.stats.side_count
        charged = not special and self.stats.cadence and self.cadence_progress >= 3
        if charged:
            self.cadence_progress = 0
            self.metrics["cadence_salvos"] += 1
        return Salvo(self.next_id, critical, factor, self.stats.main_damage * factor,
                     cadence_bonus=charged, special=special)

    def primary_bonus(self, salvo, boss, mark_bonus=0.):
        return 1.0 + min(SITUATION_CAP, (self.stats.boss_bonus if boss else 0.0)
                         + (0.20 if salvo.cadence_bonus else 0.0) + mark_bonus)

    def confirm_primary(self, salvo):
        if not salvo.successful:
            salvo.successful = True
            self.successful_salvos += 1
            self.metrics["successful_salvos"] += 1
            if self.stats.cadence and not salvo.cadence_bonus and not salvo.special:
                self.cadence_progress = min(3, self.cadence_progress + 1)

    def reserve_secondary(self, salvo, requested):
        available = max(0.0, SECONDARY_CAP * salvo.main_value - salvo.secondary_used)
        amount = min(max(0.0, requested), available)
        salvo.secondary_used += amount
        return amount

    def range_limit(self, muzzle_x, normal_limit):
        # Horizontal distance is measured from the active muzzle in world units.
        return min(650.0, muzzle_x + max(0.0, normal_limit - muzzle_x)
                   * (1.0 + self.stats.range_bonus))
