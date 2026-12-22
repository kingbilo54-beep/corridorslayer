"""Opt-in Commander mechanics. Events and reference DPS belong to one fight."""
from collections import Counter
from dataclasses import dataclass, field

MARK_SECONDS, MARK_CD = 4., 12.
DODGE_CD, EMP_CD, EMP_RADIUS = 16., 18., 120.
INTERRUPT_IMMUNITY = 12.


@dataclass(frozen=True)
class CommanderStats:
    ranks: tuple[int, ...]
    reference_dps: float

    def rank(self, n):
        return self.ranks[n - 1]

    @property
    def champion_factor(self):
        return 1. + .04 * self.rank(2)

    @property
    def dodge_window(self):
        return .16 + .04 * self.rank(3)

    def champion_cd(self, base):
        return max(.75 * base, base / (1. + .08 * self.rank(5)))


@dataclass
class CommanderRuntime:
    stats: CommanderStats
    clock: float = 0.
    mark: object | None = None
    module: object | None = None
    mark_left: float = 0.
    mark_ready: float = 0.
    mark_id: int = 0
    extended: bool = False
    chain: bool = False
    superior: bool = False
    dodge_id: int = 0
    dodge_used: bool = False
    dodge_manual: bool = True
    emp_id: int = 0
    emp_ready: float = 0.
    immune: dict = field(default_factory=dict)
    metrics: Counter = field(default_factory=Counter)
    effects: list = field(default_factory=list)
    assist: bool = False

    def advance(self, dt):
        dt = max(0., float(dt))
        self.clock += dt
        if self.mark is not None:
            self.metrics['marked_seconds'] += min(dt, self.mark_left)
        self.mark_left = max(0., self.mark_left - dt)
        self.mark_ready = max(0., self.mark_ready - dt)
        self.emp_ready = max(0., self.emp_ready - dt)
        if self.mark_left <= 0:
            self.clear_mark()
        self.immune = {k: (e, t-dt) for k, (e, t) in self.immune.items() if t > dt}
        self.effects[:] = [f for f in self.effects if self.clock - f[3] < f[4]]

    def clear_mark(self):
        self.mark = self.module = None
        self.mark_left = 0.
        self.extended = self.chain = self.superior = False

    def valid_mark(self, targets):
        return (self.mark is not None and any(e is self.mark for e in targets)
                and (self.module is None or (not self.module.destroyed and self.module.attackable)))

    def update_mark(self, targets, manual=None, module=None, leader=None):
        if not self.stats.rank(1):
            return
        if not self.valid_mark(targets):
            self.clear_mark()
        if self.mark is not None or self.mark_ready > 1e-9 or not targets:
            return
        target = next((e for e in (manual, leader) if any(t is e for t in targets)), None)
        target = target or min(targets, key=lambda e: (e.x, e.y))
        self.mark = target
        self.module = module if target is manual and module is not None and not module.destroyed else None
        self.mark_id += 1
        self.mark_left, self.mark_ready = MARK_SECONDS, MARK_CD
        self.metrics['marks'] += 1
        self.fx('mark', target, None, .5)

    def matches(self, target, module=None):
        return (self.mark is target and self.mark_left > 0
                and self.module is module)

    def bonus(self, target, module=None):
        return .03 * self.stats.rank(1) if self.matches(target, module) else 0.

    def scan(self):
        if self.stats.rank(4) and self.mark is not None and not self.extended:
            self.mark_left += self.stats.rank(4)
            self.extended = True
            self.metrics['scan_extensions'] += 1

    def fx(self, kind, a, b=None, duration=.55, manual=True):
        self.effects.append((kind, a, b, self.clock, duration, manual))
        del self.effects[:-64]

    def begin_dodge(self, manual):
        self.dodge_id += 1
        self.dodge_used = False
        self.dodge_manual = manual
        self.metrics['dodge_activations'] += 1
        self.metrics['manual_inputs' if manual else 'assist_inputs'] += 1

    def dodge_success(self):
        if self.dodge_used or not self.dodge_id:
            return False
        self.dodge_used = True
        self.metrics['dodges'] += 1
        return True

    def chain_hit(self, target, module=None):
        if self.stats.rank(8) and self.matches(target, module) and not self.chain:
            self.chain = True
            self.metrics['chain_triggers'] += 1
            return .75 * self.stats.reference_dps
        return 0.

    def defense(self, manual):
        if self.stats.rank(10) and self.chain and not self.superior and self.mark is not None:
            self.superior = True
            self.metrics['superiority_triggers'] += 1
            return (1.4 if manual else .8) * self.stats.reference_dps
        return 0.
