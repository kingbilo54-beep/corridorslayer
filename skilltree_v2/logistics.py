"""Logistics rules. All balances and clocks here belong to an isolated arena run."""
from collections import Counter, deque
from dataclasses import dataclass, field
from math import ceil

from . import load_catalog, SkillService, ProgressEvidence


LOGISTICS_PRESETS = {
    0: {},
    6: {"L1": 3, "L2": 3},
    12: {"L1": 2, "L2": 2, "L3": 2, "L4": 2, "L5": 1},
    24: {"L1": 3, "L2": 3, "L3": 3, "L4": 2, "L5": 2, "L6": 2, "L8": 1},
    30: {"L1": 3, "L2": 3, "L3": 2, "L4": 2, "L5": 2, "L6": 1,
         "L7": 1, "L8": 1, "L10": 1},
    36: {**{f"L{i}": 3 for i in range(1, 4)},
         **{f"L{i}": 2 for i in range(4, 7)},
         **{f"L{i}": 1 for i in range(7, 11)}},
}


def validate_logistics_build(ranks):
    service = SkillService(load_catalog())
    if not isinstance(ranks, dict) or any(k not in service.catalog.skills or not k.startswith("L")
                                          for k in ranks):
        raise ValueError("Only Logistics ranks are permitted")
    from .service import Profile
    progress = ProgressEvidence(60, frozenset((c, s) for c in range(3) for s in range(1, 16)),
                                service.catalog.awards.bosses)
    return dict(service.commit_draft(Profile("arena-logistics", progress), ranks).ranks)


@dataclass(frozen=True)
class LogisticsStats:
    ranks: tuple[int, ...]
    reference_dps: float
    spent: int

    @classmethod
    def resolve(cls, ranks, reference_dps):
        ranks = validate_logistics_build(ranks)
        catalog = load_catalog()
        spent = sum(sum(catalog.skills[k].costs[:v]) for k, v in ranks.items())
        return cls(tuple(ranks.get(f"L{i}", 0) for i in range(1, 11)), reference_dps, spent)

    def rank(self, n):
        return self.ranks[n - 1]

    @property
    def depth(self):
        return min(6, max(0, self.spent - 30))

    @property
    def capacity(self):
        return 2 + self.rank(2) if self.rank(2) else 0

    def credits(self, nominal, radar_level=1):
        """Return baseline and total before the caller's final integer rounding."""
        radar = .04 * max(0, radar_level - 1)
        baseline = nominal * (1 + radar)
        total = nominal * (1 + radar * (1 + .03*self.rank(6)) + .025*self.rank(1))
        total += baseline * self.rank(10) * (.02 + .01*self.depth)
        return baseline, total

    def passive_rate(self):
        return 1 + .02*self.rank(3) + (.01*self.depth if self.rank(3) and self.rank(10) else 0)

    def repair_bonus(self, base_regen):
        return max(0., base_regen - 1.5) * .03*self.rank(6)

    def price(self, listed_price, kind="module"):
        if kind != "module" or not self.rank(7):
            return int(listed_price)
        discount = .04 + .005*self.depth*self.rank(10)
        return max(1, ceil(listed_price * (1 - discount) - 1e-9))

    def passive(self, state, start, end, nominal, **kwargs):
        import idle_economy
        return idle_economy.advance(state, start, end, nominal,
                                    credit_rate_multiplier=self.passive_rate(), **kwargs)


@dataclass
class LogisticsEconomy:
    """Sandbox wallet and purchase quote. Never holds a production profile."""
    stats: LogisticsStats
    credits: int = 0
    cores: int = 0
    levels: dict = field(default_factory=dict)

    def quote(self, key, level):
        from module_system import module_upgrade_cost
        listed = module_upgrade_cost(key, level)
        return listed, self.stats.price(listed)

    def purchase(self, key, level, *, requirements_met, max_level=15):
        _, price = self.quote(key, level)
        if (not requirements_met or level >= max_level or self.credits < price
                or self.levels.get(key, level) != level):
            return False, price
        self.credits -= price
        self.levels[key] = level + 1
        return True, price

    def purchase_quote(self, quote):
        """Use the same displayed price and all non-credit gates from the real quote."""
        if quote is None or quote.kind != "module":
            return False, None
        price = self.stats.price(quote.credits)
        if (any(not r.met for r in quote.requirements if r.label not in ("Credits", "Data Cores"))
                or self.credits < price or self.cores < quote.cores
                or self.levels.get(quote.key, quote.target - 1) != quote.target - 1):
            return False, price
        self.credits -= price
        self.cores -= quote.cores
        self.levels[quote.key] = quote.target
        return True, price


@dataclass
class CoreBudget:
    """Rolling sandbox budget; survives combat resets in the same arena session."""
    clock: float = 0.
    awards: deque = field(default_factory=deque)

    def advance(self, dt):
        self.clock += max(0., float(dt))
        while self.awards and self.awards[0] <= self.clock - 86400:
            self.awards.popleft()

    def roll(self, rank, rng):
        if rank and len(self.awards) < 3 and rng() < .01 * rank:
            self.awards.append(self.clock)
            return 1
        return 0


@dataclass
class LogisticsRuntime:
    stats: LogisticsStats
    budget: CoreBudget = field(default_factory=CoreBudget)
    clock: float = 0.
    charges: int = 0
    spend_ready: float = 0.
    supply_ready: float = 0.
    supply_until: float = 0.
    last_spent: int = 0
    last_salvage: bool = False
    last_charge: float = float("-inf")
    last_gain_at: float = float("-inf")
    last_gain_source: str = ""
    previous_kill_at: float = float("-inf")
    charge_log: deque = field(default_factory=lambda: deque(maxlen=64))
    last_gain_record: dict | None = field(default=None, repr=False)
    boss_seconds: float = 0.
    seen_kills: set = field(default_factory=set)
    metrics: Counter = field(default_factory=Counter)
    effects: list = field(default_factory=list)

    def advance(self, dt, *, targetable_boss=False):
        dt = max(0., float(dt))
        start = self.clock
        self.metrics["supply_seconds"] += max(0., min(dt, self.supply_until - start))
        self.clock += dt
        self.budget.advance(dt)
        if targetable_boss and self.stats.rank(2):
            first = 4 - self.boss_seconds
            self.boss_seconds += dt
            while self.boss_seconds + 1e-9 >= 4:
                self.boss_seconds -= 4
                self._charge(start + first, boss_tick=True)
                first += 4
        for fx in self.effects:
            fx[3] += dt
        self.effects[:] = [fx for fx in self.effects if fx[3] < fx[4]]

    @property
    def supply_active(self):
        return self.clock < self.supply_until

    def effect(self, kind, start, end=None, duration=.6):
        self.effects.append([kind, start, end or start, 0., duration])
        del self.effects[:-64]

    def _charge(self, at=None, *, boss_tick=False):
        if not self.stats.capacity:
            return False
        at = self.clock if at is None else at
        # A boss tick and an eligible kill at the same simulation time share
        # one gain. Prefer the boss tick so the kill cooldown stays unchanged.
        source = "boss" if boss_tick else "kill"
        if not boss_tick and at - self.last_charge + 1e-9 < 1:
            self.metrics["charges_rate_limited"] += 1
            return False
        if abs(at - self.last_gain_at) <= 1e-7 and self.last_gain_source != source:
            if boss_tick:
                self.last_charge = self.previous_kill_at
                self.last_gain_source = "boss"
            self.metrics["charges_coalesced"] += 1
            if self.last_gain_record is not None:
                self.last_gain_record.update(source="boss", combined=True)
            return False
        if self.charges >= self.stats.capacity:
            self.metrics["charges_discarded"] += 1
            return False
        if not boss_tick:
            self.previous_kill_at = self.last_charge
            self.last_charge = at
        self.charges += 1
        self.last_gain_at, self.last_gain_source = at, source
        self.last_gain_record = {"time": at, "kind": "gain", "source": source,
                                 "amount": 1, "combined": False}
        self.charge_log.append(self.last_gain_record)
        self.metrics["charges_gained"] += 1
        return True

    def kill(self, identity, *, boss=False, eligible=True, recursive=False, roll=None, at=None):
        """One terminal kill, one roll. Modules, summons and skill chains are excluded."""
        if identity in self.seen_kills:
            return 0
        self.seen_kills.add(identity)
        if not eligible or recursive:
            return 0
        self.metrics["eligible_kills"] += 1
        if not boss:
            self._charge(at)
        core = self.budget.roll(self.stats.rank(4), roll) if roll is not None else 0
        self.metrics["bonus_cores"] += core
        return core

    def spend(self, *, valid, telegraph=False):
        if not valid or not self.charges or self.clock + 1e-9 < self.spend_ready:
            return None
        charges, self.charges = self.charges, 0
        self.last_spent = charges
        self.last_salvage = bool(self.stats.rank(8) and telegraph)
        self.spend_ready = self.clock + 8
        damage = self.stats.reference_dps * charges * (.25 + .05*self.stats.rank(5))
        if self.stats.rank(8) and telegraph:
            damage += .45*self.stats.reference_dps
            self.metrics["salvage_windows"] += 1
        heal_fraction = .035 if self.stats.rank(9) and charges >= 2 else 0.
        if self.stats.rank(10) and charges >= 3 and self.clock + 1e-9 >= self.supply_ready:
            self.supply_until, self.supply_ready = self.clock + 6, self.clock + 12
            self.metrics["supply_activations"] += 1
        self.metrics["charges_spent"] += charges
        self.metrics["spend_activations"] += 1
        self.charge_log.append({"time": self.clock, "kind": "spend", "amount": -charges})
        return damage, heal_fraction, charges
