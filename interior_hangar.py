"""Interior hangar rules and combat-local state. All times are simulation seconds."""
from collections import Counter
from dataclasses import dataclass, field
import math

ROLES = ("hunter", "bomber", "siege", "shield", "jammer", "tech")
OFFENSIVE = frozenset(ROLES[:3])
LABELS = dict(zip(ROLES, ("Jäger", "Bomber", "Belagerung", "Schutz", "Stör", "Technik")))
UNLOCK = dict(zip(ROLES, (1, 1, 2, 3, 4, 5)))
LIMIT = dict(zip(ROLES, (6, 3, 2, 1, 1, 1)))
HULLS = (8, 9, 10, 11, 12)
PRICES = ((0, 0), (15000, 5), (45000, 12), (120000, 25), (300000, 50))
DESCRIPTIONS = {
    "hunter": "Einzeltreffer im gewohnten Takt",
    "bomber": "Fläche bis zu zwei Nebenziele im Radius 90",
    "siege": "Langsamer Schuss, +40 % gegen Bossmodule",
    "shield": "6 % Hülle als kurzzeitige Barriere",
    "jammer": "Verzögert den nächsten noch nicht gestarteten Angriff",
    "tech": "Manuelle Systemimpulse mit begrenzten Ladungen",
}
DETAILS = {
    "hunter": "1,00× Schaden · Standardtakt",
    "bomber": "0,60× Schaden · 1,45× Intervall · 2 × 0,55× im Radius 90",
    "siege": "2,20× Schaden · 2,20× Intervall · +40 % gegen Bossmodule",
    "shield": "6 % Hülle · maximal 2 s · 8 s Sperre",
    "jammer": "2,0 s / Boss 1,2 s Verzögerung · 14 s Schusstakt",
    "tech": "Schild −1,5 s · Ausweichen −2 s · Reparatur bis 3 %",
}
DAMAGE = {"hunter": 1., "bomber": .60, "siege": 2.20}
INTERVAL = {"hunter": 1., "bomber": 1.45, "siege": 2.20}
SPLASH_RADIUS, SPLASH_FACTOR, SPLASH_COUNT = 90., .55, 2
SIEGE_MODULE_FACTOR = 1.40
BARRIER_FRACTION, BARRIER_DURATION, BARRIER_CD = .06, 2., 8.
JAM_SPEED, JAM_CD = 600., 14.
JAM_DELAY, JAM_LOCK = (2., 1.2), (12., 18.)
TECH_CD, TECH_MAX, TECH_GAIN_CD = 16., 2, 5.
TECH_HEAL, TECH_HEAL_LIMIT = .03, .06


def clean_slots(raw):
    """Preserve valid inactive slots; reject invalid or over-limit entries safely."""
    if not isinstance(raw, (list, tuple)):
        return ["hunter"] * 6
    result, counts = [], Counter()
    for i in range(6):
        role = raw[i] if i < len(raw) and isinstance(raw[i], str) else "hunter"
        if role not in ROLES or counts[role] >= LIMIT[role]:
            role = "hunter"
        counts[role] += 1
        result.append(role)
    return result


def rank_for_hull(stored, hull):
    return min(5, max(int(stored or 0), int(int(hull) >= 8)))


def next_rank_quote(stored, hull):
    rank = rank_for_hull(stored, hull)
    if rank >= 5:
        return None
    target = rank + 1
    credits, cores = PRICES[target - 1]
    return {"rank": target, "hull": HULLS[target - 1], "credits": credits, "cores": cores}


def slot_allowed(slots, index, role, rank, active_count=None):
    if role not in ROLES or not 0 <= index < 6 or UNLOCK[role] > rank:
        return False
    if active_count is not None and index >= active_count:
        return False
    used = sum(r == role for i, r in enumerate(slots) if i != index)
    return used < LIMIT[role] or (active_count is not None and any(
        r == role for i, r in enumerate(slots) if i >= active_count and i != index))


def assign_slot(slots, index, role, rank, active_count=None):
    """Move a capped role from an inactive slot by swapping its assignment."""
    if not slot_allowed(slots, index, role, rank, active_count):
        raise ValueError("Drohnentyp gesperrt oder Platzlimit erreicht.")
    result = list(slots)
    if sum(r == role for i, r in enumerate(result) if i != index) >= LIMIT[role]:
        other = next(i for i, r in enumerate(result) if i >= active_count and r == role)
        result[other] = result[index]
    result[index] = role
    return result


@dataclass
class HangarRuntime:
    rank: int = 0
    slots: list = field(default_factory=lambda: ["hunter"] * 6)
    clock: float = 0.
    charges: int = 1
    tech_ready: float = 0.
    gain_ready: float = 0.
    healed: float = 0.
    barrier_hp: float = 0.
    barrier_until: float = 0.
    barrier_ready: float = 0.
    jam_ready: float = 0.
    # References keep identity keys stable throughout the encounter.
    jam_locks: dict = field(default_factory=dict)
    selected: object = None
    selected_module: object = None
    selected_at: float = -100.
    confirmed: dict = field(default_factory=dict)
    cleanup_at: float = 0.
    shield_token: int = 0
    dodge_token: int = 0
    shield_manual: bool = False
    dodge_manual: bool = False
    used_shield: int = -1
    used_dodge: int = -1
    last_shield: float = -100.
    last_dodge: float = -100.
    metrics: Counter = field(default_factory=Counter)
    effects: list = field(default_factory=list)

    def effect(self, kind, position, duration=.7):
        self.effects.append((kind, position, self.clock, duration))
        del self.effects[:-32]

    def configure(self, rank, slots):
        self.rank = max(0, min(5, int(rank)))
        self.slots = clean_slots(slots)

    def roles(self, count, loan=False):
        if loan:
            return ["hunter"] * count
        return [r if self.rank >= UNLOCK[r] else "hunter"
                for r in self.slots[:count]]

    def has(self, role, count):
        return role in self.roles(count)

    def advance(self, dt, targets=None):
        self.clock += max(0., dt)
        self.effects[:] = [f for f in self.effects if self.clock - f[2] < f[3]]
        if self.clock >= self.barrier_until:
            self.barrier_hp = 0.
        if targets is not None and self.clock >= self.cleanup_at:
            self.cleanup_at = self.clock + 1.
            if self.jam_locks or self.confirmed or self.selected is not None:
                live = {id(target) for target in targets}
                self.jam_locks = {key: value for key, value in self.jam_locks.items()
                                  if key in live and value[1] > self.clock}
                self.confirmed = {key: value for key, value in self.confirmed.items()
                                  if key[0] in live}
                if self.selected is not None and id(self.selected) not in live:
                    self.select(None)

    def gain(self, reason):
        if self.charges >= TECH_MAX or self.clock + 1e-9 < self.gain_ready:
            return False
        self.charges += 1
        self.gain_ready = self.clock + TECH_GAIN_CD
        self.metrics["charges_gained"] += 1
        self.metrics["gain_" + reason] += 1
        return True

    def begin_defense(self, kind, manual):
        if kind == "shield":
            self.shield_token += 1
            self.shield_manual = manual
            self.last_shield = self.clock
        else:
            self.dodge_token += 1
            self.dodge_manual = manual
            self.last_dodge = self.clock

    def defense_success(self, kind, count):
        if not self.has("tech", count):
            return
        if kind == "shield" and self.shield_manual and self.used_shield != self.shield_token:
            self.used_shield = self.shield_token
            self.gain(kind)
        if kind == "dodge" and self.dodge_manual and self.used_dodge != self.dodge_token:
            self.used_dodge = self.dodge_token
            self.gain(kind)

    def select(self, enemy, module=None):
        self.selected, self.selected_module, self.selected_at = enemy, module, self.clock

    def direct_hit(self, enemy, module, count):
        if (not self.has("tech", count) or self.clock - self.selected_at > 2. + 1e-9
                or enemy is not self.selected or module is not self.selected_module):
            return
        key = (id(enemy), getattr(module, "component_id", None))
        if key not in self.confirmed:
            self.confirmed[key] = (enemy, module)
            self.gain("target")

    def protect(self, loss, max_hp, count, *, threshold=0.):
        if loss <= 0 or not self.has("shield", count):
            return loss
        if self.barrier_hp <= 0 and loss + 1e-9 >= threshold * max_hp and self.clock + 1e-9 >= self.barrier_ready:
            self.barrier_hp = max(0., max_hp * BARRIER_FRACTION)
            self.barrier_until = self.clock + BARRIER_DURATION
            self.barrier_ready = self.clock + BARRIER_CD
            self.metrics["barriers"] += 1
        if self.clock >= self.barrier_until:
            self.barrier_hp = 0.
        absorbed = min(loss, self.barrier_hp)
        self.barrier_hp -= absorbed
        self.metrics["prevented"] += absorbed
        return loss - absorbed

    def tech_use(self, mode, count, shield_cd, dodge_cd, dodge_unlocked, hp, max_hp):
        if not self.has("tech", count) or self.charges <= 0 or self.clock < self.tech_ready or hp <= 0:
            return None
        if mode == "shield":
            value = max(0., shield_cd - 1.5, 3.5 - (self.clock - self.last_shield))
            effect = max(0., shield_cd - value)
        elif mode == "dodge" and dodge_unlocked:
            value = max(0., dodge_cd - 2., 6. - (self.clock - self.last_dodge))
            effect = max(0., dodge_cd - value)
        elif mode == "repair":
            effect = min(max(0., max_hp - hp), max_hp * TECH_HEAL,
                         max(0., max_hp * TECH_HEAL_LIMIT - self.healed))
        else:
            return None
        if effect <= 1e-9:
            return None
        self.charges -= 1
        self.tech_ready = self.clock + TECH_CD
        self.metrics["tech_uses"] += 1
        self.metrics["tech_" + mode] += 1
        if mode == "repair":
            self.healed += effect
        return effect
