"""Arena-only healing, overflow and rescue accounting."""
from collections import Counter, OrderedDict, deque
from dataclasses import dataclass, field


@dataclass(frozen=True)
class SurvivalStats:
    ranks: tuple[int, ...]
    reference_dps: float

    def rank(self, skill):
        return self.ranks[skill - 1]

    def regeneration_bonus(self, cell_available):
        return 2 * self.rank(1) + (self.rank(4) if self.rank(1) and not cell_available else 0)

    def drone_heal(self, maximum, hp):
        triage = 1 + .25 * self.rank(5) if hp < .35 * maximum else 1.
        return .004 * self.rank(2) * maximum * triage

    def cell_heal(self, maximum, fraction):
        return (fraction + .025 * self.rank(4)) * maximum


@dataclass
class SurvivalRuntime:
    stats: SurvivalStats
    clock: float = 0.
    energy: float = 0.
    next_tick: float = 4.
    cascade_ready: float = 0.
    rescue_used: bool = False
    regen_elapsed: float = 0.
    regen_net: float = 0.
    last_regen_fx: float = -10.
    last_overflow_fx: float = -10.
    sequence: int = 0
    metrics: Counter = field(default_factory=Counter)
    events: OrderedDict = field(default_factory=OrderedDict)
    leech_window: deque = field(default_factory=deque)
    effects: list = field(default_factory=list)

    def advance(self, dt):
        self.clock += max(0., dt)
        while self.leech_window and self.leech_window[0][0] <= self.clock - 1. + 1e-9:
            self.leech_window.popleft()
        for fx in self.effects:
            fx[3] += max(0., dt)
        self.effects[:] = [fx for fx in self.effects if fx[3] < fx[4]]

    def effect(self, kind, start, end=None, duration=.45):
        self.effects.append([kind, tuple(start), tuple(end or start), 0., duration])
        if len(self.effects) > 96:
            del self.effects[:-96]

    def claim(self, event_id):
        if event_id is None:
            return True
        if event_id in self.events:
            self.metrics['duplicate_events'] += 1
            return False
        self.events[event_id] = True
        if len(self.events) > 512:
            self.events.popitem(last=False)
        return True

    def new_event(self, source):
        self.sequence += 1
        return ("auto", source, self.sequence)

    def charge(self, amount):
        accepted = min(max(0., amount), max(0., 2. - self.energy))
        self.energy += accepted
        self.metrics['energy_stored'] += accepted
        self.metrics['energy_overflow'] += max(0., amount - accepted)

    def _cascade(self, actual, maximum):
        if (self.stats.rank(6) and actual + 1e-9 >= .01 * maximum
                and self.clock + 1e-9 >= self.cascade_ready):
            self.charge(.25 * self.stats.rank(6))
            self.cascade_ready = self.clock + 4.
            self.metrics['cascade_triggers'] += 1

    def heal(self, requested, hp, maximum, source, event_id=None):
        if hp <= 0 or not self.claim(event_id):
            return 0.
        requested = max(0., float(requested))
        actual = min(requested, max(0., maximum - hp))
        excess = requested - actual
        for key, value in (('requested', requested), ('actual', actual), ('excess', excess)):
            self.metrics[key] += value
            self.metrics[source + '_' + key] += value
        if source in ('regen', 'drone', 'cell', 'engineer'):
            if self.stats.rank(3) and maximum > 0:
                self.charge(20 * self.stats.rank(3) * excess / maximum)
            if source == 'regen':
                self.regen_net += actual
            else:
                self._cascade(actual, maximum)
        return actual

    def finish_regen_slice(self, dt, maximum):
        self.regen_elapsed += dt
        if self.regen_elapsed >= 1. - 1e-9:
            self._cascade(self.regen_net, maximum)
            self.regen_elapsed = self.regen_net = 0.

    def leech(self, lost, maximum, missing):
        if not self.stats.rank(7):
            return 0.
        desired = max(0., lost) * .025
        used = sum(value for _, value in self.leech_window)
        capped = min(desired, max(0., .006 * maximum - used))
        allowed = min(capped, max(0., missing))
        self.metrics['leech_discarded'] += desired - capped
        if allowed:
            self.leech_window.append((self.clock, allowed))
        return allowed

    def rescue(self, maximum):
        if not self.stats.rank(9) or self.rescue_used:
            return 0.
        self.rescue_used = True
        self.metrics['rescues'] += 1
        return .18 * maximum

    def payout(self, hp, maximum):
        if not self.stats.rank(3):
            return 0.
        units = (min(1.55, 1.30 * self.energy + (.20 if hp >= .90 * maximum else 0.))
                 if self.stats.rank(10) else min(1.20, self.energy))
        if units <= 0:
            return 0.
        spent = min(self.energy, units / (1.30 if self.stats.rank(10) else 1.))
        self.metrics['energy_paid'] += spent
        self.metrics['energy_discarded'] += self.energy - spent
        self.metrics['pulse_units'] += units
        self.energy = 0.
        return units * self.stats.reference_dps
