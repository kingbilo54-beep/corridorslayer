"""Bruchgalaxie. Mission keys are local to a profile and independent of NG+."""
from dataclasses import dataclass

AREAS = ("Splittergürtel", "Relaisbruch", "Ionengrab", "Glutstrom", "Nullpunkt")
GRADES = ("Mittel", "Hoch")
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
        return 1. if self.grade else 3.

    def normal_stats(self, hp, damage):
        hp *= 1.15 if self.grade else .85
        damage *= 1.25 if self.grade else .9
        if self.number == 5:
            hp *= 1.5
            damage *= 1.2
        return round(hp), round(damage)

    def boss_stats(self):
        hp, damage = (HIGH_STATS if self.grade else BOSS_STATS)[self.area - 1]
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
    if a not in range(1, 6) or n not in range(1, 7) or g not in range(2):
        return "Ungültige Mission"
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


def record_win(modules, mission):
    error = lock_reason(modules, mission)
    if error:
        raise ValueError(error)
    wins = modules.endgame["wins"]
    if mission.key in wins:
        return False
    wins.append(mission.key)
    return True
