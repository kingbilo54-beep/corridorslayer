"""Bruchgalaxie. Mission keys are local to a profile and independent of NG+."""
from dataclasses import dataclass

AREAS = ("Splittergürtel", "Relaisbruch", "Ionengrab", "Glutstrom", "Nullpunkt")
GRADES = ("Mittel", "Hoch")
STORIES = (
    "Hinter dem Thronmond zerlegen Splitterträger die ersten Wracks.",
    "Ein Relais im Wrackfeld speist die Schutzfelder der Eskorte.",
    "Störsender verdecken den Kurs der Flotte durch das Ionengrab.",
    "Glutwerfer sichern die letzte Passage zum Nullpunkt.",
    "Am Nullpunkt hält ein Anker den Riss offen. Der Astralkentaur kehrt zurück.",
)
ROUTES = (("Schwarm", "Eskorte"), ("Generatoren", "Eskorte"), ("Abfangen", "Störsender"),
          ("Salven", "Nahkampf"), ("Eskorte", "Belagerung"))
OBJECTIVES = ("Konter meiden · in Erholung treffen", "Beide Generatoren vor dem Strahl zerstören",
              "Absorption ohne Ladung", "Zwei Öffnungen nutzen · Rollen abwehren",
              "Beide Sturmangriffe abwehren · mindestens 40 % Hülle")
BOSS_STATS = ((420000, 2200), (560000, 2650), (700000, 3100),
              (820000, 3550), (960000, 4000))

HIGH_STATS = ((1050000, 5000), (1200000, 5800), (1350000, 6600),
              (1500000, 7400), (1650000, 8200))


@dataclass(frozen=True)
class Mission:
    area: int
    number: int
    grade: int = 0
    ng: int = 0
    precision: bool = False

    @property
    def key(self):
        return f"{self.grade}/{self.area}/{self.number}"

    @property
    def boss(self):
        return self.number == 6

    @property
    def warning(self):
        return 1.5 if self.grade else 2.

    @property
    def pause(self):
        return (1. if self.grade else 3.) / (1 + .10 * self.ng)

    @property
    def heavy_multiplier(self):
        return 3.0 if self.grade and self.area == 5 and self.boss else 1.0

    @property
    def rift_interval(self):
        return 9.0 - .4 * self.ng

    def scaled(self, hp, damage):
        # The optional cycle is fixed by the selected grade, independent of the ship.
        damage_step = .35 if self.boss else .18
        return round(hp * (1 + .06 * self.ng)), round(damage * (1 + damage_step * self.ng))

    def normal_stats(self, hp, damage):
        hp *= 1.15 if self.grade else .85
        damage *= 1.25 if self.grade else .9
        if self.number == 5:
            hp *= 1.5
            damage *= 1.2
        return self.scaled(hp, damage)

    def boss_stats(self):
        hp, damage = (HIGH_STATS if self.grade else BOSS_STATS)[self.area - 1]
        return self.scaled(hp / 2, damage)

    @property
    def record_key(self):
        return f"{self.key}/{self.ng}"


def empty():
    return {"wins": [], "records": {}, "budget": [], "seals": [], "claims": {}}


def clean(raw):
    data = empty()
    if isinstance(raw, dict):
        wins = raw.get("wins")
        if isinstance(wins, list):
            data["wins"] = sorted(set(k for k in wins if isinstance(k, str)))
        data["budget"] = [row for row in raw.get("budget", []) if isinstance(row, list)
                          and len(row) == 3 and all(type(v) is int and v >= 0 for v in row)]
        data["seals"] = sorted(set(k for k in raw.get("seals", []) if k in data["wins"]))
        data["claims"] = {k: v for k, v in raw.get("claims", {}).items() if k in data["seals"]}
        records = raw.get("records")
        if isinstance(records, dict):
            for key, row in records.items():
                if isinstance(row, dict) and all(type(row.get(k)) is int and row[k] >= 0
                                                 for k in ("ms", "hull")):
                    data["records"][key] = row
    return data


def available(modules):
    return ((15, 15) in modules.completed_stages or
            15 in modules.completed_campaigns or modules.ng_plus > 0)


def lock_reason(modules, mission):
    a, n, g = mission.area, mission.number, mission.grade
    if a not in range(1, 6) or n not in range(1, 7) or g not in range(2):
        return "Ungültige Mission"
    if mission.precision and not (mission.boss and g):
        return "Präzision nur bei Bossen auf Hoch"
    if mission.ng not in range(min(10, modules.ng_plus) + 1):
        return "NG+-Grad noch nicht erreicht"
    if not available(modules):
        return "Zuerst 15/15 abschließen"
    wins = modules.endgame["wins"]
    if g and Mission(a, 6).key not in wins:
        return "Gebiet auf Mittel abschließen"
    if a > 1 and Mission(a - 1, 6, g).key not in wins:
        return f"{AREAS[a - 2]} abschließen"
    if n in (2, 3) and Mission(a, 1, g).key not in wins:
        return "Einführung abschließen"
    if n == 4 and not any(Mission(a, i, g).key in wins for i in (2, 3)):
        return "Eine Route abschließen"
    if n >= 5 and Mission(a, n - 1, g).key not in wins:
        return "Vorherige Mission abschließen"
    return ""


def record_win(modules, mission, elapsed=0, hull=0):
    error = lock_reason(modules, mission)
    if error:
        raise ValueError(error)
    records = modules.endgame["records"]
    row = records.setdefault(mission.record_key, {"ms": round(elapsed * 1000), "hull": round(hull * 100)})
    row["ms"] = min(row["ms"], round(elapsed * 1000))
    row["hull"] = max(row["hull"], round(hull * 100))
    wins = modules.endgame["wins"]
    if mission.key in wins:
        return False
    wins.append(mission.key)
    return True


def remaining(data, now):
    rows = [r for r in data["budget"] if r[0] > now - 86400]
    return (max(0, 30000 - sum(r[1] for r in rows)), max(0, 5 - sum(r[2] for r in rows)))


def award(modules, mission, elapsed, hull, now, precision=False):
    data = modules.endgame
    first = record_win(modules, mission, elapsed, hull)
    high = mission.grade == 1
    jewels = 0
    if first:
        credits = (3000 if high else 2000) * (3 if mission.boss else 1)
        cores = (3 if high else 2) if mission.boss else 0
        if mission.boss:
            jewels = 5 if high else 3
    else:
        credit_limit, core_limit = remaining(data, now)
        credits = min(credit_limit, (900 if high else 600) * (3 if mission.boss else 1))
        cores = min(core_limit, int(mission.boss))
        data["budget"] = [r for r in data["budget"] if r[0] > now - 86400]
        if credits or cores:
            data["budget"].append([int(now), credits, cores])
    if precision and mission.precision and mission.boss and high and mission.key not in data["seals"]:
        data["seals"].append(mission.key)
        jewels += 5
    modules.credits += credits
    modules.data_cores += cores
    return credits, cores, jewels


def claim(data, champion, key, shards):
    if key not in data["seals"] or key in data["claims"] or champion not in shards:
        raise ValueError("Keine offene Prämie")
    data["claims"][key] = champion
    shards[champion] += 2
