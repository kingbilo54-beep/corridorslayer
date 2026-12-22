"""Arena-only Bastion state. Damage accounting is independent of other trees."""
from __future__ import annotations

from collections import Counter, OrderedDict, deque
from dataclasses import dataclass, field


@dataclass(frozen=True)
class BastionStats:
    ranks: tuple[int, ...]
    reference_dps: float

    def rank(self, skill):
        return self.ranks[skill - 1]

    @property
    def capacity(self):
        return 1.5 * self.rank(5)

    @property
    def reduction_bonus(self):
        return .025 * self.rank(3)

    @property
    def shield_duration(self):
        return 1.15 + .15 * self.rank(4)

    @property
    def shield_ready(self):
        return 6.15 if self.rank(4) else 5.0


@dataclass(frozen=True)
class DamageResult:
    raw: float = 0.
    prevented: float = 0.
    absorbed: float = 0.
    barrier: float = 0.
    hp_loss: float = 0.
    reflected: float = 0.
    precision: bool = False
    barrier_triggered: bool = False


@dataclass
class BastionRuntime:
    stats: BastionStats
    clock: float = 0.
    energy: float = 0.
    discharge_cd: float = 0.
    shield_elapsed: float = 0.
    barrier_left: float = 0.
    barrier_hp: float = 0.
    barrier_used: bool = False
    metrics: Counter = field(default_factory=Counter)
    effects: list = field(default_factory=list)
    # Attack identity is shared by all ticks and projectiles of an attack.
    contacts: OrderedDict = field(default_factory=OrderedDict)
    precision_attacks: set = field(default_factory=set)
    reflect_window: deque = field(default_factory=deque)
    events: OrderedDict = field(default_factory=OrderedDict)

    def effect(self, kind, start, end=None, value=0., duration=.45):
        self.effects.append([kind, tuple(start), tuple(end or start), value, 0., duration])
        if len(self.effects) > 96:
            del self.effects[:-96]

    def advance(self, dt, valid_target):
        dt = max(0., float(dt))
        self.clock += dt
        self.discharge_cd = max(0., self.discharge_cd - dt)
        self.shield_elapsed += dt
        self.barrier_left = max(0., self.barrier_left - dt)
        if not self.barrier_left:
            self.barrier_hp = 0.
        if self.stats.rank(5) and valid_target:
            self.charge((.10 + .10 * bool(self.stats.rank(8))) * dt)
        for fx in self.effects:
            fx[4] += dt
        self.effects[:] = [fx for fx in self.effects if fx[4] < fx[5]]

    def _window_used(self, t):
        return sum(amount * (max(0., min(end, t) - max(start, t-1.)) / (end-start)
                   if end > start else float(t-1. < end <= t))
                   for start, end, amount in self.reflect_window)

    def _reflect(self, desired, attack_id, interval):
        cap = .35 * self.stats.reference_dps
        left = max(0., cap - self.contacts.get(attack_id, 0.))
        start, end = interval if interval else (self.clock, self.clock)
        self.reflect_window = deque((a, b, v) for a, b, v in self.reflect_window if b > start-1.+1e-9)
        if not interval or end <= start:
            amount = min(desired, left, max(0., cap-self._window_used(end)))
            if amount > 0:
                self.reflect_window.append((end, end, amount))
            return amount
        rate = desired / (end-start)
        total = 0.
        def emit(a, b, speed):
            nonlocal total, left
            if b <= a or speed <= 0 or left <= 0:
                return
            amount = min(left, (b-a)*speed)
            stop = a + amount/speed
            if self.reflect_window:
                x, y, v = self.reflect_window[-1]
                if y > x and abs(y-a) < 1e-9 and abs(v/(y-x)-speed) < 1e-7:
                    self.reflect_window[-1] = (x, stop, v+amount)
                else:
                    self.reflect_window.append((a, stop, amount))
            else:
                self.reflect_window.append((a, stop, amount))
            total += amount
            left -= amount
        # Split where historical flows begin/end or leave the sliding window.
        cuts = sorted({start, end} | {t for a,b,_ in self.reflect_window
                     for t in (a, b, a+1., b+1.) if start < t < end})
        for a,b in zip(cuts, cuts[1:]):
            mid = (a+b)*.5
            entering = sum(v/(y-x) for x,y,v in self.reflect_window if x < mid < y)
            leaving = sum(v/(y-x) for x,y,v in self.reflect_window if x < mid-1. < y)
            used = self._window_used(a)
            rise = rate + entering - leaving
            free_time = (max(0., cap-used)/rise if rise > 1e-12 else b-a)
            split = min(b, a+free_time)
            emit(a, split, rate)
            emit(split, b, min(rate, max(0., leaving-entering)))
        return total

    def charge(self, amount):
        if not self.stats.rank(5):
            return
        amount = max(0., float(amount))
        accepted = min(amount, max(0., self.stats.capacity - self.energy))
        self.energy += accepted
        self.metrics['energy_stored'] += accepted
        self.metrics['energy_overflow'] += amount - accepted

    def shield_started(self):
        self.shield_elapsed = 0.
        self.precision_attacks.clear()
        self.metrics['shield_activations'] += 1

    def resolve_hit(self, raw, gear_dr, shield_active, hp, maximum_hp, *,
                    hostile=True, attack_id=None, event_id=None, reflectable=False, continuous=False,
                    interval=None):
        """Resolve layers once. Caller commits HP and checks survival afterward."""
        raw = max(0., float(raw))
        if event_id is not None:
            if event_id in self.events:
                self.metrics['duplicate_events'] += 1
                return DamageResult()
            self.events[event_id] = True
            if len(self.events) > 512:
                self.events.popitem(last=False)
        first = True
        if hostile and raw > 0 and attack_id is not None:
            first = attack_id not in self.contacts
            if first:
                self.contacts[attack_id] = 0.
            self.contacts.move_to_end(attack_id)
            if len(self.contacts) > 512:
                expired, _ = self.contacts.popitem(last=False)
                self.precision_attacks.discard(expired)
        dr = min(.60, max(0., gear_dr) + self.stats.reduction_bonus)
        after_dr = raw * (1. - dr)
        prevented = raw - after_dr
        precision = bool(hostile and raw > 0 and shield_active and self.stats.rank(9)
                         and self.shield_elapsed < .25 and first)
        if precision and continuous and attack_id is not None:
            self.precision_attacks.add(attack_id)
        sustained_precision = (continuous and attack_id in self.precision_attacks
                               and self.shield_elapsed < .25)
        fraction = .90 if precision or sustained_precision else .75 + .02 * self.stats.rank(2)
        absorbed = after_dr * fraction if shield_active and hostile else 0.
        if precision:
            self.metrics['precision_blocks'] += 1
        if absorbed > 0 and self.stats.rank(5) and maximum_hp > 0:
            self.charge(14. * absorbed / maximum_hp)
        reflected = 0.
        if absorbed > 0 and reflectable and attack_id is not None and self.stats.rank(6):
            used = self.contacts.get(attack_id, 0.)
            reflected = self._reflect(.12 * self.stats.rank(6) * absorbed, attack_id,
                                      interval if continuous else None)
            if reflected > 0:
                self.contacts[attack_id] = used + reflected
                self.metrics['reflection_requested'] += reflected
        remainder = max(0., after_dr - absorbed)
        barrier = min(remainder, self.barrier_hp) if hostile and self.barrier_left > 0 else 0.
        self.barrier_hp = max(0., self.barrier_hp - barrier)
        if not self.barrier_hp:
            self.barrier_left = 0.
        remainder -= barrier
        self.metrics['raw'] += raw
        self.metrics['prevented'] += prevented
        self.metrics['absorbed'] += absorbed
        self.metrics['barrier_absorbed'] += barrier
        return DamageResult(raw, prevented, absorbed, barrier, min(max(0., hp), remainder),
                            reflected, precision)

    def after_hit(self, before, after, maximum_hp):
        if (self.stats.rank(7) and not self.barrier_used and after > 0
                and before >= .35 * maximum_hp and after < .35 * maximum_hp):
            self.barrier_used = True
            self.barrier_hp, self.barrier_left = .08 * maximum_hp, 4.
            self.metrics['barrier_activations'] += 1
            return True
        return False

    def discharge(self):
        if not self.stats.rank(5) or self.discharge_cd > 1e-9 or self.energy <= 1e-9:
            return 0.
        energy = self.energy
        amount = (min(3., 1.35 * energy) if self.stats.rank(10) else min(2.4, energy))
        used = amount / (1.35 if self.stats.rank(10) else 1.)
        self.metrics['energy_discarded_on_discharge'] += max(0., energy - used)
        self.metrics['energy_paid'] += used
        self.metrics['discharge_p_s'] += amount
        self.energy, self.discharge_cd = 0., 8.
        self.metrics['discharges'] += 1
        return amount * self.stats.reference_dps
