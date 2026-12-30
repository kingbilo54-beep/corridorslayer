"""Bruchgalaxie. Mission keys are local to a profile and independent of NG+."""
from dataclasses import dataclass

AREAS = ("Splittergürtel", "Relaisbruch", "Ionengrab", "Glutstrom", "Nullpunkt")
GRADES = ("Mittel", "Hoch")
BOSS_STATS = ((420000, 2200), (560000, 2650), (700000, 3100),
              (820000, 3550), (960000, 4000))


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

    def boss_stats(self):
        hp, damage = BOSS_STATS[self.area - 1]
        return hp // 2, damage


def empty():
    return {"wins": [], "records": {}}


def clean(raw):
    data = empty()
    if isinstance(raw, dict):
        wins = raw.get("wins")
        if isinstance(wins, list):
            data["wins"] = sorted(set(k for k in wins if isinstance(k, str)))
    return data


def available(modules):
    return ((15, 15) in modules.completed_stages or
            15 in modules.completed_campaigns or modules.ng_plus > 0)


def lock_reason(modules, mission):
    a, n, g = mission.area, mission.number, mission.grade
    if a not in range(1, 6) or n not in range(1, 7) or g != 0:
        return "Ungültige Mission"
    if not available(modules):
        return "Zuerst 15/15 abschließen"
    wins = modules.endgame["wins"]
    if a > 1 and Mission(a - 1, 6, g).key not in wins:
        return f"{AREAS[a - 2]} abschließen"
    if n in (2, 3) and Mission(a, 1, g).key not in wins:
        return "Einführung abschließen"
    if n == 4 and not any(Mission(a, i, g).key in wins for i in (2, 3)):
        return "Eine Route abschließen"
    if n >= 5 and Mission(a, n - 1, g).key not in wins:
        return "Vorherige Mission abschließen"
    return ""


def record_win(modules, mission):
    error = lock_reason(modules, mission)
    if error:
        raise ValueError(error)
    wins = modules.endgame["wins"]
    if mission.key in wins:
        return False
    wins.append(mission.key)
    return True
