"""Shared, deterministic expedition rules for INT-14 and future MOD-03 modes.

The profile owns the ledger; an ExpeditionRun only owns transient combat state.
"""
from dataclasses import dataclass
import hashlib
import random

HULLS = (9, 10, 11, 12)
PRICES = ((12000, 4), (38000, 10), (95000, 20), (220000, 40))
CAMPAIGNS = (2, 3, 4, 5)
KINDS = ("Bergung", "Vermessung", "Anomalie")
RISK_NAMES = ("Sicher", "Riskant", "Anomalie")
RISK_GROUPS = (0, 2, 4)
STAGES = (4, 8, 12)
SCAN_SECONDS = 3.
WARNING_SECONDS = 1.5
ANOMALY_SECONDS = 8.
REFERENCE_SCALE = 3

def reward_base(sector):
    # Calibrated against repeat-mission credits per active minute.
    import pve_system
    return max(1, REFERENCE_SCALE * pve_system.idle_nominal_reward(5, 12, sector))

def empty():
    return {"serial": 0, "pending": None, "checkpoint": None, "paid": [], "cores": [], "discoveries": []}

def clean(raw):
    if raw is None:
        return empty()
    if not isinstance(raw, dict):
        raise ValueError("Ungültiges Expeditionsarchiv.")
    out = empty()
    serial = raw.get("serial", 0)
    if type(serial) is not int or serial < 0:
        raise ValueError("Ungültige Einsatznummer.")
    out["serial"] = serial
    for key in ("paid", "cores", "discoveries"):
        values = raw.get(key, [])
        if not isinstance(values, list) or any(not isinstance(v, str) for v in values):
            raise ValueError("Ungültiger Expeditionsnachweis.")
        out[key] = list(dict.fromkeys(values))
    p = raw.get("pending")
    if p is not None:
        if (not isinstance(p, dict) or type(p.get("sector")) is not int
            or not 1 <= p["sector"] <= 15 or type(p.get("ng")) is not int or p["ng"] < 0
            or type(p.get("serial")) is not int or not 1 <= p["serial"] <= serial
            or type(p.get("contract")) is not int or p["contract"] not in (0, 1)
            or type(p.get("rank")) is not int or not 1 <= p["rank"] <= 4
            or type(p.get("base")) is not int or p["base"] < 1):
            raise ValueError("Ungültiger offener Einsatz.")
        out["pending"] = {k: p[k] for k in ("sector", "ng", "serial", "contract", "rank", "base")}
        if run_id(out["pending"]) in out["paid"]:
            out["pending"] = None
    checkpoint = raw.get("checkpoint")
    if checkpoint is not None and out["pending"] is not None:
        if (not isinstance(checkpoint, dict) or not isinstance(checkpoint.get("routes"), list)
            or len(checkpoint["routes"]) > 3 or any(type(i) is not int or not 0 <= i <= 5 for i in checkpoint["routes"])
            or not isinstance(checkpoint.get("combat"), dict)):
            raise ValueError("Ungültiger Expeditionsprüfpunkt.")
        out["checkpoint"] = checkpoint
    return out

def run_id(plan):
    return "exp:" + str(plan["serial"])

def begin(ledger, sector, ng, rank, contract, highest, base):
    if ledger["pending"] is not None:
        raise ValueError("Es gibt bereits einen offenen Einsatz.")
    if not 1 <= sector <= min(15, highest) or not 1 <= rank <= 4 or contract not in (0, 1) or (contract and rank < 4):
        raise ValueError("Einsatz oder Route nicht freigeschaltet.")
    if ng < 0:
        raise ValueError("Ungültiger NG+-Grad.")
    ledger["serial"] += 1
    plan = dict(sector=sector, ng=ng, serial=ledger["serial"], rank=rank, contract=contract, base=max(1, int(base)))
    ledger["pending"] = plan
    ledger["checkpoint"] = None
    return dict(plan)

def seed_for(plan):
    text = ":".join(str(plan[k]) for k in ("serial", "sector", "ng", "contract"))
    return int.from_bytes(hashlib.sha256(text.encode("ascii")).digest()[:8], "big")

@dataclass(frozen=True)
class Route:
    index: int
    risk: int
    kind: str
    variant: int

class ExpeditionRun:
    """A reusable route engine. Rooms and future modes share the same run contract."""
    def __init__(self, plan, base, ng_multiplier, crew_nav=False, nav_officer=False):
        self.plan = dict(plan)
        self.id = run_id(plan)
        self.base = max(1, int(plan["base"]))
        self.mult = float(ng_multiplier)
        self.rank = plan["rank"]
        self.limit = 2 if self.rank == 1 else 3
        self.completed = []
        self.current = None
        self.crew_nav = bool(crew_nav)
        self.nav_officer = bool(crew_nav and nav_officer)
        self.nav_used = False
        self.elapsed = 0.
        self.marks = set()
        self.scanning = False
        self.scan_time = 0.
        self.anomaly_target = None
        self.anomaly_resolved = False
        self.rng = random.Random(seed_for(plan))
        self.combat_rng = random.Random(seed_for(plan) ^ 0xAD409)
        self.routes = []
        for n in range(self.limit):
            options = []
            for index in range(3):
                risk = (0, 1, 2)[index]
                kind = ("Anomalie" if risk == 2 else
                        KINDS[plan["contract"]] if index == 0 and self.rank == 4 else
                        self.rng.choice(KINDS[:2]))
                options.append(Route(index, risk, kind, self.rng.randrange(100000)))
            options.append(Route(3, 1, self.rng.choice(KINDS[:2]), self.rng.randrange(100000)))
            options.append(Route(4, 1, self.rng.choice(KINDS[:2]), self.rng.randrange(100000)))
            alternative = options[4]
            options.append(Route(5, 0, KINDS[1 - KINDS.index(alternative.kind)],
                                 (alternative.variant + 7919) % 100000))
            self.routes.append(tuple(options))

    @property
    def done(self):
        return len(self.completed) >= self.limit

    def options(self):
        if self.done or self.current is not None:
            return ()
        count = 2 if self.rank == 1 else 4 if self.rank >= 3 else 3
        options = self.routes[len(self.completed)]
        extra = ((options[4],) + ((options[5],) if self.nav_officer else ()))
        return options[:count] + (extra if self.crew_nav and not self.nav_used else ())

    def restore_routes(self, indices):
        if self.completed or self.current or len(indices) > self.limit:
            raise ValueError("Ungültiger Routenprüfpunkt.")
        for index in indices:
            route = next((r for r in self.options() if r.index == index), None)
            if route is None:
                raise ValueError("Ungültiger Routenprüfpunkt.")
            if index in (4, 5):
                self.nav_used = True
            self.completed.append(route)

    def start_node(self, index):
        opts = self.options()
        choice = next((r for r in opts if r.index == index), None)
        if choice is None:
            raise ValueError("Ungültige Route.")
        self.current = choice
        self.combat_rng.seed(seed_for(self.plan) ^ choice.variant ^ (len(self.completed) << 24))
        if index in (4, 5):
            self.nav_used = True
        self.elapsed = self.scan_time = 0.
        self.marks.clear()
        self.scanning = False
        self.anomaly_target = None
        self.anomaly_resolved = False
        return self.current

    def mark(self, index):
        if not self.current:
            return False
        if self.current.kind == "Bergung" and index in (0, 1):
            self.marks.add(index)
            return True
        if self.current.kind == "Vermessung" and index == 0:
            self.scanning = not self.scanning
            return True
        return False

    def advance(self, dt, combat):
        if not self.current:
            return
        self.elapsed += max(0., float(dt))
        if self.scanning:
            self.scan_time = min(SCAN_SECONDS, self.scan_time + max(0., float(dt)))
        if self.current.kind == "Anomalie" and not self.anomaly_resolved:
            if self.elapsed < WARNING_SECONDS:
                return
            if self.anomaly_target is None:
                self.anomaly_target = next((e for e in combat.enemies if e.hp > 0), None)
            if self.anomaly_target is not None and self.anomaly_target.hp <= 0:
                self.anomaly_resolved = True
            elif combat.stage_cleared and self.anomaly_target is None:
                self.anomaly_resolved = True
            elif self.elapsed >= WARNING_SECONDS + ANOMALY_SECONDS or combat.stage_cleared:
                self.anomaly_resolved = True
                combat.stage_cleared = False
                combat.spawn_queue += 2
                combat.spawn_timer = 0.1

    def objective_done(self):
        if not self.current:
            return False
        if self.current.kind == "Bergung":
            return len(self.marks) == 2
        if self.current.kind == "Vermessung":
            return self.scan_time >= SCAN_SECONDS
        return self.anomaly_resolved

    def finish_node(self, combat):
        if (not self.current or not self.objective_done() or not combat.stage_cleared
                or combat.is_defeated):
            raise ValueError("Wegpunkt noch nicht abgeschlossen.")
        self.completed.append(self.current)
        self.current = None

    def reward(self):
        credits = int(self.mult * sum(self.base * (1 + .25 * r.risk) for r in self.completed))
        core = any(r.risk == 2 for r in self.completed)
        discoveries = sorted({str(self.plan["sector"]) + ":" + r.kind for r in self.completed})
        return credits, core, discoveries

    def random_call(self, callback, *args):
        # The game is single-threaded. Preserve the global RNG used by other systems.
        old = random.getstate()
        random.setstate(self.combat_rng.getstate())
        try:
            return callback(*args)
        finally:
            self.combat_rng.setstate(random.getstate())
            random.setstate(old)

def settle(ledger, run):
    """Mutate a copy in the caller, then persist wallet and ledger together."""
    if run.id in ledger["paid"]:
        return 0, 0
    if not ledger["pending"] or ledger["pending"] != run.plan or not run.completed or run.current:
        raise ValueError("Einsatz kann nicht abgerechnet werden.")
    credits, core, discoveries = run.reward()
    sector = str(run.plan["sector"])
    cores = int(core and sector not in ledger["cores"])
    if cores:
        ledger["cores"].append(sector)
    ledger["discoveries"] = sorted(set(ledger["discoveries"]) | set(discoveries))
    ledger["paid"].append(run.id)
    ledger["paid"] = ledger["paid"][-64:]
    ledger["pending"] = None
    ledger["checkpoint"] = None
    return credits, cores
