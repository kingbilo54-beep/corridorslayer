"""Anomalies rotate on the combat clock, with a preview of the next rule."""
from dataclasses import dataclass

KEY = "anomalies"
TITLE = "Anomalien"
VERSION = 1
LIMITS = 30000, 5
ROUTES = (
    ("Resonanz", 5, 0, 0, ("Polwechsel", "Feldwechsel", "Resonanz")),
    ("Instabilität", 12, 0, 0, ("Feldwechsel", "Polwechsel", "Instabilität")),
)
GROUPS = (
    (("carrier", "wraith", "hive", "skitter", "lancer"),
     ("shard", "carrier", "stalker", "husk", "eye"),
     ("wraith", "shard", "hive", "carrier", "husk", "stalker")),
    (("carrier", "shard", "lancer", "wraith", "medusa", "eye"),
     ("husk", "lancer", "stalker", "carrier", "wraith", "shard", "interceptor"),
     ("carrier", "wraith", "shard", "husk", "stalker", "hive", "carrier", "medusa")),
)
FIRST = (((600, 1, 2), (1000, 2, 3)), ((1800, 2, 4), (3000, 3, 5)))
SEAL_NAME = "Anpassungen"
GOAL = "Feldwechsel beachten · je Gruppe zwei verschiedene Felder nutzen"


@dataclass(frozen=True)
class Grade:
    name: str
    seconds: int
    pressure: float


GRADES = (Grade("Stabil", 8, 1.), Grade("Instabil", 5, 1.35))
RULES = ("Kanone ×1,5 · Drohnen ×0,5", "Drohnen ×1,5 · Kanone ×0,5",
         "Schutz · Feindtreffer ×0,5", "Überladung · Feindtreffer ×1,5")


def unlock(ledger, route, grade, sectors):
    sector = ROUTES[route][1]
    if sector not in sectors:
        return f"Sektor {sector} abschließen"
    if grade and not ledger["clears"].get(f"{KEY}/{route}/0"):
        return "Stabil abschließen"
    return ""


def credits(route, grade, wins, seals, bonus):
    base = (100, 360)[route]
    return int(base * (wins + seals*.25 + (1 if wins == 3 else 0)) * (1+.3*grade) * (1+bonus))


def cores(route, grade, count):
    return int(count % (8-4*route-2*grade) == 0)


def encounter(director):
    group = GROUPS[director.route][director.position-1]
    director.roster = [("normal", name) for name in group]
    director.rules = dict(boss=False, active=4, slots=2+director.grade, interval=1.3)
    director.offset = (director.position-1+2*director.route) % 4
    director.used = set()
    director.current = director.offset


def configure(director, enemy):
    factor = GRADES[director.grade].pressure
    enemy.hp = enemy.max_hp = enemy.hp * factor
    enemy.damage = max(1, round(enemy.damage*factor))
    enemy.speed *= 1.2


def field(director, now):
    return (director.offset + int(max(0., now-director.started_at+1e-9)/GRADES[director.grade].seconds)) % 4


def outgoing(director, source, now):
    state = field(director, now)
    if source in ("cannon", "arsenal_pierce", "arsenal_splash") or source.startswith("research_"):
        return (1.5, .5, 1., 1.)[state]
    if source in ("drone", "drone_strike", "drone_splash"):
        return (.5, 1.5, 1., 1.)[state]
    return 1.


def incoming(director, now):
    return (1., 1., .5, 1.5)[field(director, now)]


def strike(director, source, damage, now):
    state = field(director, now)
    if damage > 0 and outgoing(director, source, now) > 1:
        director.used.add(state)


def hit(director, loss, source, kind, guarded):
    if guarded and source and director.current in (2, 3):
        director.used.add(director.current)


def objective(director):
    return len(director.used) >= 2


def label(director):
    period = GRADES[director.grade].seconds
    left = period - round(director.elapsed, 6) % period
    state = field(director, director.started_at + director.elapsed)
    return f"{RULES[state]} · {left:.1f} s → {RULES[(state+1)%4]} · {len(director.used)}/2"
