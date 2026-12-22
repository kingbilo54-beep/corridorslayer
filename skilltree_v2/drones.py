"""Fleet coordination for the opt-in v2 arena. Stats come from arsenal.resolve."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field


@dataclass
class FleetEffect:
    kind: str
    start: tuple[float, float]
    end: tuple[float, float]
    duration: float
    age: float = 0.0


@dataclass
class FleetRuntime:
    stats: object
    clock: float = 0.0
    formation: str = "fan"
    formation_ready: float = 0.0
    intercept_ready: float = 0.0
    strike_ready: float = 0.0
    next_sync: float = 4.0
    launches: dict = field(default_factory=dict)
    next_shots: dict = field(default_factory=dict)
    metrics: Counter = field(default_factory=Counter)
    effects: list = field(default_factory=list)
    requested: object = None
    request_age: float = 0.0
    request_adopted: bool = False
    leader: object = None
    focus: object = None
    focus_age: float = 0.0
    grace: float = 0.0

    @property
    def active_count(self):
        return sum(t <= self.clock for t in self.launches.values())

    def effect(self, kind, start, end=None, duration=.4):
        self.effects.append(FleetEffect(kind, start, end or start, duration))
        if len(self.effects) > 96:
            del self.effects[:-96]

    def toggle_formation(self):
        if not self.stats.rank(5) or self.clock + 1e-9 < self.formation_ready:
            return False
        self.formation = "wedge" if self.formation == "fan" else "fan"
        self.formation_ready = self.clock + 3.0
        return True

    def reconcile(self):
        for i in list(self.next_shots):
            if i >= self.stats.count:
                del self.next_shots[i]
                del self.launches[i]
        for i in range(self.stats.count):
            if i not in self.next_shots:
                launch = self.clock + .85 * i
                self.launches[i] = launch
                self.next_shots[i] = launch + .7 + .25 * i

    def advance_targets(self, dt, requested, valid):
        """Keep object identity, and transfer focus only within the D6 window."""
        valid_ids = {id(e) for e in valid}
        is_valid = lambda e: e is not None and id(e) in valid_ids
        if requested is not self.requested:
            self.requested, self.request_age = requested, 0.0
            self.request_adopted = False
        self.request_age += dt
        if not is_valid(self.requested):
            self.requested = None
            self.request_adopted = False
        delay = .60 - .12 * self.stats.rank(3) if self.stats.rank(3) else 0.0
        adopted = self.requested is not None and self.request_age + 1e-9 >= delay
        if self.focus is not None and not is_valid(self.focus):
            self.focus = None
            self.grace = .75 * self.stats.rank(6)
        else:
            self.grace = max(0.0, self.grace - dt)
        if adopted and not self.request_adopted:
            self.leader = self.requested
            self.request_adopted = True
            self.focus_age = 0.0
            if self.stats.rank(3) or self.grace > 0:
                self.focus = self.leader
                self.grace = 0.0
        elif not is_valid(self.leader):
            self.leader = valid[0] if valid else None
            self.focus_age = 0.0
            if self.leader is not None and self.grace > 0:
                self.focus, self.grace = self.leader, 0.0
        if self.leader is not None:
            self.focus_age += dt
            if self.focus_age >= 1.0:
                self.focus = self.leader
        else:
            self.focus_age = 0.0

    def schedule(self, dt, has_targets, *, logistics=False, offensive_indices=None, interval_scales=None):
        """Return (offset, drone index, synchronized, strike) events.

        Pulling a shot forward preserves its original following deadline. No
        normal shot is added at the old deadline and no backlog is fired.
        """
        self.reconcile()
        start, end = self.clock, self.clock + max(0.0, dt)
        events = []
        offensive = (set(range(self.stats.count)) if offensive_indices is None
                     else set(offensive_indices))
        scales = interval_scales or {}
        # Non-offensive slots do not accumulate a backlog of shots.
        for i in self.next_shots:
            if i not in offensive:
                self.next_shots[i] = max(self.next_shots[i], end)
        if not has_targets or not offensive:
            for i, due in self.next_shots.items():
                self.next_shots[i] = max(due, end)
            if self.next_sync <= end:
                self.next_sync += 4 * (int((end - self.next_sync) // 4) + 1)
        else:
            while True:
                due = min((t for i, t in self.next_shots.items() if i in offensive), default=float("inf"))
                sync = self.next_sync if self.stats.rank(8) else float("inf")
                if min(due, sync) > end + 1e-9:
                    break
                if sync <= due + 1e-9:
                    indices = [i for i, t in self.next_shots.items()
                               if i in offensive and self.launches[i] <= sync + 1e-9 and t <= sync + .30 + 1e-9]
                    strike = bool(indices and self.stats.rank(10) and sync + 1e-9 >= self.strike_ready)
                    if indices:
                        self.metrics["sync_salvos"] += 1
                    if strike:
                        self.strike_ready = sync + 8.0
                        self.metrics["strike_triggers"] += 1
                    for j, i in enumerate(indices):
                        self.next_shots[i] += self.stats.interval(i, logistics) * scales.get(i, 1.)
                        events.append((max(0.0, sync - start), i, True, strike and j == 0))
                    self.next_sync += 4.0
                else:
                    indices = [i for i, t in self.next_shots.items() if i in offensive and abs(t - due) < 1e-9]
                    for i in indices:
                        self.next_shots[i] += self.stats.interval(i, logistics) * scales.get(i, 1.)
                        events.append((max(0.0, due - start), i, False, False))
        self.clock = end
        for fx in self.effects:
            fx.age += max(0.0, dt)
        self.effects[:] = [fx for fx in self.effects if fx.age < fx.duration]
        return events

    def can_intercept(self):
        return (self.stats.rank(7) > 0 and self.formation == "fan"
                and self.active_count > 0
                and self.clock + 1e-9 >= self.intercept_ready)

    def intercept(self, x, y, damage, effective_estimate=0.0):
        if not self.can_intercept():
            return False
        self.intercept_ready = self.clock + 6.0
        self.metrics["intercepts"] += 1
        self.metrics["prevented_raw"] += max(0.0, damage)
        self.metrics["prevented_effective_estimate"] += max(0.0, effective_estimate)
        self.effect("intercept", (x, y), duration=.45)
        return True
