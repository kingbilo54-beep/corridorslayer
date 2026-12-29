"""Fortress Defense. Protect a fixed perimeter against three successive assault groups."""
from dataclasses import dataclass

KEY = "fortress_defense"
TITLE = "Fortress Defense"
VERSION = 1
LIMITS = 24000, 4
ROUTES = (
    ("Außenposten", 3, 0, 0, ("Vorhut", "Raketen", "Durchbruch")),
    ("Zitadelle", 9, 0, 0, ("Sturm", "Kreuzfeuer", "Belagerung")),
)
GROUPS = (
    (("skitter", "hive", "lancer", "skitter"),
     ("shard", "carrier", "hive", "shard", "lancer"),
     ("husk", "lancer", "carrier", "skitter", "hive", "husk")),
    (("wraith", "stalker", "husk", "wraith", "medusa", "lancer"),
     ("carrier", "shard", "stalker", "carrier", "husk", "shard", "carrier"),
     ("husk", "wraith", "carrier", "medusa", "lancer", "shard", "husk", "wraith")),
)


@dataclass(frozen=True)
class Grade:
    name: str
    hp: float
    damage: float
    interval: float
    simultaneous: int


GRADES = (Grade("Standard", 1., 1., 1.65, 2), Grade("Belagerung", 1.3, 1.45, 1., 3))
FIRST = (((400, 1, 2), (750, 1, 3)), ((1200, 2, 4), (2000, 2, 5)))
SEAL_NAME = "intakte Wellen"
GOAL = "Verteidige den Kern · Abwehr und Ausweichen verhindern Durchbrüche"


def unlock(ledger, route, grade, sectors):
    sector = ROUTES[route][1]
    if sector not in sectors:
        return f"Sektor {sector} abschließen"
    if grade and not ledger["clears"].get(f"{KEY}/{route}/0"):
        return "Standard abschließen"
    return ""


def credits(route, grade, wins, seals, bonus):
    base = (70, 260)[route]
    return int(base * (wins + seals*.25 + (1 if wins == 3 else 0)) * (1+.3*grade) * (1+bonus))


def cores(route, grade, count):
    return int(count % (8-4*route-2*grade) == 0)


def encounter(director):
    grade = GRADES[director.grade]
    group = GROUPS[director.route][director.position-1]
    director.roster = [("normal", name) for name in group]
    director.rules = dict(boss=False, active=grade.simultaneous+1, slots=grade.simultaneous,
                          interval=grade.interval)
    director.integrity = director.run.get("integrity", 100.)
    director.initial_integrity = director.integrity


def configure(director, enemy):
    grade = GRADES[director.grade]
    enemy.max_hp = enemy.hp = enemy.hp * grade.hp * (1 + .15*(director.position-1))
    enemy.damage = max(1, round(enemy.damage*grade.damage))
    enemy.speed *= 1.35


def hit(director, loss, source, kind, guarded):
    if loss > 0 and not guarded:
        director.integrity = max(0., director.integrity - (12 if kind == "projectile" else 8))


def label(director):
    return f"Kern {director.integrity:.0f}/100 · Kontakt −8 · Projektil −12 · Schild schützt"


def objective(director):
    return director.integrity >= director.initial_integrity
