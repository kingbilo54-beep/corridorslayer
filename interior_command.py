"""INT-11 tactical command rules. State is local to one active PvE encounter."""
from dataclasses import dataclass
from collections import Counter
import math

HULLS = (8, 9, 10, 11, 12)
PRICES = ((0, 0), (12000, 4), (38000, 10), (100000, 22), (250000, 44))
MAX_POINTS, START_POINTS, REGEN, GLOBAL_CD = 100., 50., 3., 2.
ZONE_RADIUS = 100.
DECOY_SECONDS, DECOY_COUNT, DECOY_OFFSET = 5., 3, 145.
COUNTER_WINDOW, COUNTER_SECONDS = 5., 6.
BREACH_LIMIT, BREACH_RELATIVE, BREACH_FRACTION = .25, .60, .40
BASTION_THRESHOLD, BASTION_SECONDS, BASTION_SHARE, BASTION_CAP = .45, 6., .60, .18
PAYMENTS, PAYMENT_INTERVAL = 12, .5
PROTECT_THRESHOLD = .04

@dataclass(frozen=True)
class Command:
    label: str
    rank: int
    cost: float
    cooldown: float
    duration: float
    description: str
    offensive: bool = False

COMMANDS = {
    "decoy": Command("Scheinziel", 1, 30, 22, 5, "Bis zu 3 zielbare feindliche Projektile umlenken."),
    "focus": Command("Fokusfeuer", 1, 40, 20, 7, "Direkte Treffer gegen das gewählte Ziel +0,55 T.", True),
    "analysis": Command("Systemanalyse", 2, 30, 24, 8, "Kanone wechselt bei starkem Zielschutz zum Ausweichziel.", True),
    "barrage": Command("Sperrfeuer", 2, 35, 20, 7, "Kanone verteilt Feuer in einer Zone; +0,40 T bei mehreren Zielen.", True),
    "breach": Command("Breschenprotokoll", 3, 40, 24, 6, "Direkttreffer umgehen einen Teil geschlossener Körperpanzerung.", True),
    "emergency": Command("Notfallprotokoll", 3, 20, 0, 0, "Einmal je Gefecht eine geeignete Sperre um bis zu 12 s kürzen."),
    "counter": Command("Gegenoffensive", 4, 40, 26, 6, "Nach echter Abwehr gegen das gewählte Ziel +0,85 T.", True),
    "fleet": Command("Staffelkoordination", 4, 40, 24, 8, "Angriff, Schutz oder Störung für vorhandene Drohnen.", True),
    "total": Command("Totaloffensive", 5, 65, 45, 8, "Direkte Kanonen- und offensive Drohnentreffer +1,00 T.", True),
    "bastion": Command("Letzte Bastion", 5, 45, 42, 6, "Bei höchstens 45 % Hülle Schaden auf spätere Zahlungen verschieben."),
}
DEFAULT = ("decoy", "focus")
MODES = ("attack", "protect", "jam")

def rank_for_hull(stored, hull):
    return min(5, max(0, int(stored), int(int(hull) >= 8)))

def next_quote(stored, hull):
    rank = rank_for_hull(stored, hull)
    if rank == 5:
        return None
    target = rank + 1
    cr, cores = PRICES[target - 1]
    return {"rank": target, "hull": HULLS[target - 1], "credits": cr, "cores": cores,
            "campaign": 1, "effect": f"Kommandorang {target}"}

def slots(rank):
    return 3 if rank >= 3 else 2 if rank >= 1 else 0

def clean_loadout(raw, rank):
    """Keep legal unique commands in order; old profiles get the starter pair."""
    result = []
    for key in raw if isinstance(raw, (list, tuple)) else DEFAULT:
        if isinstance(key, str) and key in COMMANDS and COMMANDS[key].rank <= rank and key not in result:
            result.append(key)
        if len(result) >= slots(rank):
            break
    return result[:slots(rank)]

def target_key(enemy, module=None):
    return (id(enemy), getattr(module, "component_id", None)) if enemy is not None else None

def alive(enemy, module=None):
    return (enemy is not None and getattr(enemy, "hp", 0) > 0
            and not getattr(enemy, "transforming", False)
            and not (getattr(enemy, "defense_state", None) and enemy.defense_state.invulnerable)
            and (module is None or not module.destroyed and module.attackable))

@dataclass
class Active:
    key: str
    until: float
    target: object = None
    module: object = None
    alternate: object = None
    alternate_module: object = None
    phase: int = 0
    alternate_phase: int = 0
    point: tuple | None = None
    mode: str = ""
    remaining: int = 0
    armed: bool = False

class CommandRuntime:
    def __init__(self, rank=0, loadout=None):
        self.rank = max(0, min(5, int(rank)))
        self.loadout = clean_loadout(loadout, self.rank)
        self.clock = 0.
        self.points = START_POINTS
        self.global_ready = 0.
        self.ready = {}
        self.active = {}
        self.emergency_used = False
        self.debt = 0.
        self.installment = 0.
        self.payments_left = 0
        self.next_payment = 0.
        self.metrics = Counter()

    def advance(self, dt, regenerate, pay):
        dt = max(0., float(dt))
        self.clock += dt
        if regenerate:
            self.points = min(MAX_POINTS, self.points + REGEN * dt)
        self.active = {k: v for k, v in self.active.items() if self.clock < v.until - 1e-9}
        while self.payments_left and self.clock + 1e-9 >= self.next_payment:
            amount = min(self.debt, self.installment)
            self.debt = max(0., self.debt - amount)
            self.payments_left -= 1
            self.next_payment += PAYMENT_INTERVAL
            self.metrics["debt_paid"] += amount
            pay(amount)

    def settle(self, pay):
        amount = self.debt
        self.debt = self.installment = 0.
        self.payments_left = 0
        self.active.pop("bastion", None)
        if amount:
            self.metrics["debt_paid"] += amount
            pay(amount)

    def reason(self, key, *, hp=1., max_hp=1., target=None, module=None,
               alternate=None, alternate_module=None, mode="", eligible=True, reset_key=None, roles=(), point=None, cost_discount=0.):
        if key not in COMMANDS or key not in self.loadout:
            return "Befehl nicht ausgerüstet"
        c = COMMANDS[key]
        if self.clock + 1e-9 < self.global_ready:
            return "Befehlssperre"
        if self.clock + 1e-9 < self.ready.get(key, 0.):
            return "Abklingzeit"
        if self.points + 1e-9 < max(0., c.cost - min(20., max(0., cost_discount))):
            return "Zu wenig Kommandopunkte"
        if key in self.active or c.offensive and any(COMMANDS[k].offensive for k in self.active):
            return "Offensiver Auftrag bereits aktiv"
        if key in ("decoy", "focus", "analysis", "breach", "counter") and not alive(target, module):
            return "Gültiges Ziel auswählen"
        if key == "analysis" and (not alive(alternate, alternate_module) or alternate is target and alternate_module is module):
            return "Zweites anderes Ziel auswählen"
        if key == "barrage" and not eligible:
            return "Zone auswählen"
        if key == "breach" and not (target.is_boss and module is None and eligible):
            return "Geschlossene Boss-Körperpanzerung erforderlich"
        if key == "decoy" and not eligible:
            return "Kein einzeln zielbarer Projektilangriff"
        if key == "fleet" and (mode not in MODES or
                not {"attack": bool(set(roles) & {"hunter", "bomber", "siege"}),
                     "protect": "shield" in roles, "jam": "jammer" in roles}.get(mode, False)):
            return "Passende Drohnenrolle fehlt"
        if key == "fleet" and mode == "jam" and not alive(target):
            return "Störziel auswählen"
        if key == "bastion" and (max_hp <= 0 or hp > BASTION_THRESHOLD * max_hp or hp <= 0
                                 or self.debt > 1e-9):
            return "Höchstens 45 % Hülle und keine offene Schuld erforderlich"
        if key == "emergency":
            if self.emergency_used:
                return "Bereits verbraucht"
            if (reset_key not in self.loadout or reset_key in ("emergency", "total", "bastion")
                    or reset_key in self.active or self.ready.get(reset_key, 0.) - self.clock < 8. - 1e-9):
                return "Geeignete laufende Sperre auswählen"
        return ""

    def cast(self, key, **kw):
        error = self.reason(key, **kw)
        if error:
            return error
        c = COMMANDS[key]
        self.points = max(0., self.points - max(0., c.cost - min(20., max(0., kw.get("cost_discount", 0.)))))
        self.global_ready = self.clock + GLOBAL_CD
        self.ready[key] = self.clock + c.cooldown
        self.metrics["casts_" + key] += 1
        if key == "emergency":
            other = kw["reset_key"]
            self.ready[other] = self.clock + max(4., self.ready[other] - self.clock - 12.)
            self.emergency_used = True
            return ""
        target = kw.get("target")
        self.active[key] = Active(key, self.clock + (COUNTER_WINDOW if key == "counter" else c.duration),
            target=target, module=kw.get("module"), alternate=kw.get("alternate"),
            alternate_module=kw.get("alternate_module"), phase=getattr(target, "boss_phase", 0),
            alternate_phase=getattr(kw.get("alternate"), "boss_phase", 0),
            point=kw.get("point"), mode=kw.get("mode", ""), remaining=DECOY_COUNT if key == "decoy" else 0,
            armed=key == "counter")
        return ""

    def prune(self, targets):
        live = {id(e) for e in targets if getattr(e, "hp", 0) > 0}
        for key, a in list(self.active.items()):
            if key == "analysis":
                first = id(a.target) in live and alive(a.target, a.module) and getattr(a.target, "boss_phase", 0) == a.phase
                second = (id(a.alternate) in live and alive(a.alternate, a.alternate_module)
                          and getattr(a.alternate, "boss_phase", 0) == a.alternate_phase)
                if not first and not second:
                    self.active.pop(key, None)
                continue
            if key in ("focus", "breach", "counter", "decoy") and a.target is not None:
                if (id(a.target) not in live or getattr(a.target, "boss_phase", 0) != a.phase
                        or not alive(a.target, a.module)):
                    self.active.pop(key, None)

    def counter(self, source, kind):
        a = self.active.get("counter")
        if a and a.armed and source is a.target and kind in ("shield", "dodge"):
            a.armed = False
            a.until = self.clock + COUNTER_SECONDS
            self.metrics["counter_triggered"] += 1

    def defer(self, loss, max_hp, hostile=True):
        if not hostile or loss <= 0 or "bastion" not in self.active:
            return loss
        amount = min(BASTION_SHARE * loss, max(0., BASTION_CAP * max_hp - self.debt))
        self.debt += amount
        self.metrics["debt_created"] += amount
        # First payment starts after the collection window.
        self.next_payment = self.active["bastion"].until + PAYMENT_INTERVAL
        self.installment = self.debt / PAYMENTS
        self.payments_left = PAYMENTS if self.debt > 0 else 0
        return loss - amount

    def direct_bonus(self, enemy, module=None, *, drone=False, targets=(), position=None):
        key = target_key(enemy, module)
        for name in ("focus", "barrage", "counter", "fleet", "total"):
            a = self.active.get(name)
            if not a:
                continue
            if name == "focus" and key == target_key(a.target, a.module):
                return .55
            if name == "counter" and not a.armed and enemy is a.target:
                return .85
            if name == "total":
                return 1.
            if name == "fleet" and a.mode == "attack" and drone:
                return .90
            if name == "barrage" and not drone and a.point and position:
                in_zone = lambda e: alive(e) and math.hypot(e.x-a.point[0], e.y-a.point[1]) <= ZONE_RADIUS
                if math.hypot(position[0]-a.point[0], position[1]-a.point[1]) <= ZONE_RADIUS and sum(in_zone(e) for e in targets) >= 2:
                    return .40
        return 0.

    def armor(self, enemy, module, armor):
        a = self.active.get("breach")
        if a and a.target is enemy and module is None:
            return armor - min(BREACH_FRACTION * armor, BREACH_LIMIT, BREACH_RELATIVE * (1.-armor))
        return armor

    def decoy(self, enemy, origin, destination, bounds=(60., 480.)):
        a = self.active.get("decoy")
        if not a or a.target is not enemy or a.remaining <= 0:
            return destination
        x, y = destination
        lo, hi = bounds
        choices = [v for v in (y-DECOY_OFFSET, y+DECOY_OFFSET) if lo <= v <= hi]
        if not choices:
            return destination
        ny = max(choices, key=lambda v: abs(v-y))
        if abs(ny-y) < 80 or abs(origin[0]-x) < 1:
            return destination
        a.remaining -= 1
        self.metrics["redirected"] += 1
        if not a.remaining:
            self.active.pop("decoy", None)
        return x, ny

    def analysis_target(self, fallback, protection):
        a = self.active.get("analysis")
        if not a:
            return fallback, None
        first, second = a.target, a.alternate
        first_valid = alive(first, a.module) and getattr(first, "boss_phase", 0) == a.phase
        second_valid = (alive(second, a.alternate_module)
                        and getattr(second, "boss_phase", 0) == a.alternate_phase)
        if not first_valid:
            return (second, a.alternate_module) if second_valid else (fallback, None)
        if second_valid:
            ma, mb = protection(first, a.module), protection(second, a.alternate_module)
            if ma <= 0 or mb > 0 and ma < .60 * mb:
                return second, a.alternate_module
        return first, a.module

    def barrage_targets(self, targets):
        a = self.active.get("barrage")
        if not a or not a.point:
            return []
        return sorted((e for e in targets if alive(e) and
                       math.hypot(e.x-a.point[0], e.y-a.point[1]) <= ZONE_RADIUS),
                      key=lambda e: (e.x, e.y))[:3]
