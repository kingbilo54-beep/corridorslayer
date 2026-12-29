"""Fixed Boss Rush routes, grades, rewards and combat objectives."""
from dataclasses import dataclass

import boss_attack_sequences as sequences

KEY = "boss_rush"
TITLE = "Boss Rush"
VERSION = 1
ROUTES = (
    ("Duell", 6, 24000, 120, ((4, 15), (5, 15), (6, 15))),
    ("Durchbruch", 10, 96000, 460, ((7, 15), (4, 15), (6, 15), (9, 15), (10, 15))),
    ("Meisterserie", 15, 1320000, 5600, ((4, 15), (13, 15), (9, 15), (14, 15),
                                         (10, 15), (15, 10), (15, 15))),
)


@dataclass(frozen=True)
class Grade:
    name: str
    hp: int
    damage: int
    pause: float
    opening: float
    reload: float
    stomp: float
    credits: int


GRADES = (
    Grade("Normal", 100, 100, 1., 3., 3., 3.8, 100),
    Grade("Veteran", 106, 135, .86, 2.8, 2.7, 3.5, 112),
    Grade("Albtraum", 114, 185, .72, 2.6, 2.4, 3.2, 126),
    Grade("Meister", 124, 250, .60, 2.4, 2.1, 2.9, 140),
)
# Per boss, retained seal, finish. Core fractions accrue on full clears only.
CREDITS = ((20, 10, 30), (80, 40, 250), (150, 70, 700))
CORES = (((0, 1), (1, 20), (1, 15), (1, 12)),
         ((1, 4), (1, 3), (2, 5), (1, 2)),
         ((1, 2), (3, 5), (2, 3), (3, 4)))
FIRST = (((500, 1, 3), (700, 1, 4), (950, 2, 5), (1250, 2, 6)),
         ((1500, 2, 5), (2000, 2, 6), (2600, 3, 7), (3300, 3, 8)),
         ((4000, 3, 7), (5200, 3, 8), (6600, 4, 9), (8200, 5, 10)))
LIMITS = 60000, 12
OBJECTIVES = {
    "corrupted_gryphon": ("Sturzflug ≤1 % · Gegentreffer in 2 s", "talon_dive", 1, .01),
    "primordial_serpent": ("Doppelbiss ≤2 % · Gegentreffer in 2 s", "serpent_double", 1, .02),
    "shadow_weave": ("Hinterhalt ≤1 % · Gegentreffer in 2 s", "web_ambush", 1, .01),
    "astral_centaur": ("Erster Sturm II ≤2 % · Gegentreffer in 2 s", "centaur_charge", 2, .02),
    "spire_walker": ("Beide Generatoren vor Form II zerstören", "", 1, 0),
    "dreadmaw_behemoth": ("Absorption leer / EMP · Entzug ≤1 %", "absorb", 1, 0),
    "obsidian_mantis": ("Ersten Konter meiden · in Erholung treffen", "guard", 1, 0),
    "colossal_armadillo": ("In einer Erholung 12 % von Form I abtragen", "roll", 1, 0),
}


def unlock(ledger, route, grade, sectors):
    if not (0 <= route < len(ROUTES) and 0 <= grade < len(GRADES)):
        raise ValueError("Ungültige Route oder Schwierigkeit.")
    sector = ROUTES[route][1]
    if sector not in sectors:
        return f"Sektor {sector} abschließen"
    if route and not ledger["clears"].get(f"{route-1}/0"):
        return f"{ROUTES[route-1][0]} auf Normal abschließen"
    if grade and not ledger["clears"].get(f"{route}/{grade-1}"):
        return f"{GRADES[grade-1].name} abschließen"
    return ""


def stats(route, grade, position):
    _, _, hp, damage, refs = ROUTES[route]
    level = GRADES[grade]
    factor = 100 - 5 * (len(refs) - position)
    return ((hp * factor * level.hp + 10000) // 20000,
            (damage * factor * level.damage + 5000) // 10000)


def credits(route, grade, wins, seals, bonus):
    base, seal, finish = CREDITS[route]
    total = base * wins + seal * seals + (finish if wins == len(ROUTES[route][4]) else 0)
    return total * GRADES[grade].credits * (10000 + round(10000 * bonus)) // 1000000


def cores(route, grade, count):
    p, q = CORES[route][grade]
    return count * p // q - (count - 1) * p // q


def sequence_order(enemy, grade):
    actions = sequences.BOSS_SEQUENCES.get(enemy.enemy_type, {}).get(enemy.boss_phase, ())
    priority = ()
    if grade >= 1 and enemy.enemy_type == "corrupted_gryphon" and enemy.boss_phase == 2:
        priority = ("talon_dive", "talon_sweep")
    if grade >= 2 and enemy.enemy_type == "shadow_weave" and enemy.boss_phase == 1:
        priority = ("web_ambush", "web_combo")
    if grade == 3 and enemy.boss_phase == 2:
        if enemy.enemy_type == "astral_centaur":
            priority = ("centaur_charge", "astral_lances")
        elif enemy.enemy_type == "obsidian_mantis":
            priority = ("mantis_p2_dash",)
    return tuple(sorted(actions, key=lambda a: priority.index(a.key) if a.key in priority else len(priority)))


class Precision:
    """Track actual damage, attack windows and resulting seals for a single boss."""
    def __init__(self, boss, maximum):
        self.boss = boss
        self.maximum = maximum
        self.name = boss.enemy_type
        self.label, self.action, self.phase, self.limit = OBJECTIVES[self.name]
        self.started = False
        self.passed = False
        self.failed = False
        self.loss = self.drain = self.attack_loss = self.open_damage = 0.
        self.occurrence = None
        self.window = None
        self.module_time = self.phase_time = None
        self.energy = 0.
        self.elapsed = 0.
        self.absorption = False
        self.first_guard = False
        self.fallback = False

    def observe(self, now):
        self.elapsed = now
        boss = self.boss
        if boss.boss_phase == 2 and self.phase_time is None:
            self.phase_time = now
        if self.name == "spire_walker":
            if boss.boss_phase == 1 and boss.boss_modules and all(m.destroyed for m in boss.boss_modules):
                self.passed = True
                if self.module_time is None:
                    self.module_time = now
            return
        if boss.boss_phase != self.phase:
            return
        if self.action == "roll":
            if boss.armadillo_state == "rolling":
                self.started = True
                self.open_damage = 0.
        elif self.action == "guard":
            state = boss.mantis_state.stage
            if not self.started and state == "prepare":
                self.started = self.first_guard = True
            if self.first_guard and state in ("triggered", "attack"):
                self.failed = True
            if state == "recovery" and self.first_guard and not self.failed:
                self.window = now
            elif state == "" and self.first_guard:
                self.first_guard = False
                self.window = None
        elif self.action == "absorb":
            state = boss.dreadmaw_state
            if state.action == "absorb":
                self.started = True
                self.energy = max(self.energy, state.energy)
                if state.stage == "discharge":
                    self.passed |= state.energy == 0
        elif boss.boss_sequence_key == self.action:
            occurrence = boss.animation_attack_occurrence
            if self.occurrence != occurrence and not self.passed:
                if self.started and self.action == "centaur_charge":
                    return
                self.started = True
                self.occurrence = occurrence
                self.attack_loss = 0.
                self.window = None
            if self.occurrence == occurrence and self.window is None:
                attack = sequences.current_sequence(boss)
                if attack and attack.stage(boss.boss_sequence_elapsed) == "recovery":
                    self.window = now - boss.boss_sequence_elapsed + (attack.active_end - attack.first) / attack.fps

    def incoming(self, loss):
        boss = self.boss
        if boss.boss_phase == self.phase:
            self.loss += loss
        if boss.dreadmaw_state and boss.dreadmaw_state.draining:
            self.drain += loss
        if self.occurrence is not None and boss.animation_attack_occurrence == self.occurrence:
            self.attack_loss += loss

    def strike(self, damage, now):
        if self.boss.boss_phase != self.phase or damage <= 0:
            return
        if self.action == "guard" and self.first_guard and self.boss.mantis_state.stage == "recovery":
            self.passed |= not self.failed
        elif self.action == "roll" and self.boss.armadillo_state == "recovery":
            self.open_damage += damage
            self.passed |= self.open_damage >= .12 * self.boss.max_hp
        elif self.window is not None and 0 <= now - self.window <= 2 and not self.failed:
            self.passed |= self.attack_loss <= self.maximum * self.limit

    def result(self):
        self.fallback = not self.started and self.name != "spire_walker" and self.loss <= .02 * self.maximum
        return (self.passed or self.fallback) and self.drain <= .01 * self.maximum
