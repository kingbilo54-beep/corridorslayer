"""Zentrale Voraussetzungen für Werftkäufe. Zielstufen sind einsbasiert."""
from dataclasses import dataclass

from rpg_config import CAMPAIGN_COUNT
from economy_pricing import HULL_EXTRA_CORES

STAGES_PER_SECTOR = 15


@dataclass(frozen=True)
class Gate:
    player: int
    stages: int
    sectors: int = 0
    modules: tuple = ()
    cores: int = 0
    alternatives: tuple = ()


# Index ist die ZIELstufe. Module hängen nur von Spielprogression ab.
# Dadurch können die für eine Rumpfklasse benötigten Module zuerst gekauft werden.
MODULE_GATES = {
    2: Gate(1, 1), 3: Gate(2, 4), 4: Gate(3, 6), 5: Gate(4, 7),
    6: Gate(5, 9), 7: Gate(7, 12), 8: Gate(9, 20, 1),
    9: Gate(11, 35, 2), 10: Gate(13, 50, 3), 11: Gate(16, 65, 4),
    12: Gate(19, 90, 6), 13: Gate(23, 110, 7), 14: Gate(27, 135, 9),
    15: Gate(32, 160, 10),
}
# SHP-01: konstruktive Grenzen, Zielstufen und Wahlbedingungen.
MODULE_KEYS = ("kanonen", "antrieb", "schild", "huelle", "reaktor",
               "hangar", "radar", "reparatur")
MODULE_LABELS = dict(zip(MODULE_KEYS, ("Kanone", "Antrieb", "Schild", "Panzerung",
                                      "Reaktor", "Hangar", "Radar", "Reparatur")))
HULL_MODULE_LIMITS = (
    (1, 2, 2, 2, 2, 2, 2, 2),
    (3, 4, 3, 4, 3, 3, 4, 4),
    (4, 5, 4, 6, 4, 4, 5, 6),
    (5, 6, 6, 8, 5, 6, 6, 7),
    (6, 7, 7, 10, 6, 7, 7, 8),
    (7, 8, 8, 11, 7, 8, 8, 9),
    (8, 9, 9, 12, 8, 9, 9, 10),
    (9, 10, 10, 13, 9, 10, 10, 11),
    (10, 11, 11, 14, 10, 11, 11, 12),
    (11, 12, 12, 18, 11, 12, 12, 13),
    (13, 14, 14, 23, 13, 14, 14, 14),
    (15, 15, 15, 27, 15, 15, 15, 15),
)


def module_limit(hull, key):
    """Konstruktive Obergrenze für einen Rumpf und ein Außenmodul."""
    if not 1 <= int(hull) <= len(HULL_MODULE_LIMITS):
        raise ValueError("Unbekannte Rumpfstufe.")
    return HULL_MODULE_LIMITS[int(hull) - 1][MODULE_KEYS.index(key)]


def minimum_hull(key, target):
    """Kleinster Rumpf, der die Zielstufe erlaubt, oder None."""
    return next((h for h in range(1, len(HULL_MODULE_LIMITS) + 1)
                 if module_limit(h, key) >= target), None)


def hull_gate(player, stages, sectors, cores, cannon, choices):
    if len(choices) != len(MODULE_KEYS) - 1:
        raise ValueError("Unvollstaendige Modulwahl.")
    fixed = (("kanonen", cannon),) if cannon else ()
    return Gate(player, stages, sectors, fixed, cores,
                tuple(zip(MODULE_KEYS[1:], choices)))


HULL_GATES = {
    2: hull_gate(2, 3, 0, 0, None, (2, 2, 2, 2, 2, 2, 2)),
    3: hull_gate(4, 6, 0, 0, 2, (2, 2, 3, 2, 2, 2, 2)),
    4: hull_gate(6, 9, 0, 0, 3, (3, 3, 4, 3, 3, 3, 3)),
    5: hull_gate(9, 17, 1, 0, 4, (4, 4, 5, 4, 4, 4, 4)),
    6: hull_gate(12, 45, 3, 1, 5, (5, 5, 6, 5, 4, 5, 5)),
    7: hull_gate(15, 60, 4, 1, 5, (6, 6, 7, 6, 5, 6, 6)),
    8: hull_gate(18, 75, 5, 1, 6, (7, 7, 8, 7, 6, 7, 7)),
    9: hull_gate(21, 90, 6, 2, 7, (8, 8, 9, 8, 7, 8, 8)),
    10: hull_gate(24, 110, 7, 2, 8, (9, 9, 10, 9, 8, 9, 9)),
    11: hull_gate(27, 130, 8, 3, 10, (11, 11, 13, 11, 10, 11, 11)),
    12: hull_gate(30, 150, 10, 4, 12, (13, 13, 16, 13, 12, 13, 13)),
}


@dataclass(frozen=True)
class Requirement:
    label: str
    current: int
    required: int

    @property
    def met(self):
        return self.current >= self.required

    def text(self):
        fmt = lambda value: f"{value:,}".replace(",", ".")
        return f"{self.label}: {fmt(self.current)} / {fmt(self.required)}"


@dataclass(frozen=True)
class AnyModuleRequirement:
    options: tuple
    label: str = "Modulwahl"

    @property
    def met(self):
        return any(option.met for option in self.options)

    def text(self):
        return "Modulwahl: mindestens 1 von " + str(len(self.options))


def detail_rows(requirements):
    """Zeilen für den Dialog, Wahlbedingungen zweispaltig aufgelöst."""
    rows = []
    for requirement in requirements:
        rows.append((requirement,))
        if isinstance(requirement, AnyModuleRequirement):
            rows.extend(requirement.options[i:i + 2]
                        for i in range(0, len(requirement.options), 2))
    return rows


@dataclass(frozen=True)
class UpgradeQuote:
    kind: str
    key: str | None
    target: int
    credits: int
    cores: int
    requirements: tuple

    @property
    def ready(self):
        return all(item.met for item in self.requirements)


def campaign_progress(modules):
    """Einmalige Missions- und Sektorabschlüsse, auch für alte Spielstände."""
    stages = set()
    for pair in modules.completed_stages:
        if (isinstance(pair, (tuple, list)) and len(pair) == 2
                and all(type(value) is int for value in pair)):
            sector, stage = pair
            if 1 <= sector <= CAMPAIGN_COUNT and 1 <= stage <= STAGES_PER_SECTOR:
                stages.add((sector, stage))
    sectors = {value for value in modules.completed_campaigns
               if type(value) is int and 1 <= value <= CAMPAIGN_COUNT}
    sectors.update(sector for sector, stage in stages if stage == STAGES_PER_SECTOR)
    # Ältere Saves können die Abschlusslisten noch nicht enthalten.
    if not stages:
        last = min(CAMPAIGN_COUNT + 1, max(1, int(modules.highest_campaign)))
        sectors.update(range(1, last))
        if last <= CAMPAIGN_COUNT:
            stages.update((last, stage) for stage in range(
                1, min(STAGES_PER_SECTOR + 1, max(1, int(modules.highest_stage)))))
    for sector in sectors:
        stages.update((sector, stage) for stage in range(1, STAGES_PER_SECTOR + 1))
    return len(stages), len(sectors)


def player_level(modules):
    bundle = getattr(modules, "rpg_ref", None)
    progress = getattr(bundle, "progress", None)
    if progress is not None:
        return max(1, int(progress.level))
    raw = getattr(modules, "rpg_raw", None)
    raw = raw.get("progress", {}) if isinstance(raw, dict) else {}
    try:
        return max(1, int(raw.get("level", 1)))
    except (AttributeError, TypeError, ValueError, OverflowError):
        return 1


def quote(modules, kind, key=None):
    if kind == "ship":
        target = modules.ship_hull_level + 1
        gate = HULL_GATES.get(target)
        price = modules.ship_upgrade_cost()
    elif kind == "module":
        module = modules.get(key)
        target = module.level + 1
        gate = None
        if target <= module.max_level:
            gate = (MODULE_GATES[15] if key == "huelle" and target > 15
                    else MODULE_GATES.get(target))
        price = modules.module_upgrade_price(key)
    else:
        raise ValueError("Unbekannte Upgrade-Art.")
    if gate is None or price is None:
        return None
    stages, sectors = campaign_progress(modules)
    rows = [Requirement("Spielerlevel", player_level(modules), gate.player),
            Requirement("Missionen", stages, gate.stages)]
    if gate.sectors:
        rows.append(Requirement("Abgeschlossene Sektoren", sectors, gate.sectors))
    rows.extend(Requirement(MODULE_LABELS[name], modules.get(name).level, level)
                for name, level in gate.modules)
    if gate.alternatives:
        rows.append(AnyModuleRequirement(tuple(
            Requirement(MODULE_LABELS[name], modules.get(name).level, level)
            for name, level in gate.alternatives)))
    if kind == "module":
        required_hull = minimum_hull(key, target)
        rows.append(Requirement(f"Rumpf für {MODULE_LABELS[key]} {target}",
                                modules.ship_hull_level,
                                required_hull if required_hull is not None else len(HULL_MODULE_LIMITS) + 1))
    rows.append(Requirement("Credits", int(modules.credits), int(price)))
    cores = gate.cores + (HULL_EXTRA_CORES.get(target, 0) if kind == "ship" else 0)
    if cores:
        rows.append(Requirement("Data Cores", int(modules.data_cores), cores))
    return UpgradeQuote(kind, key, target, int(price), cores, tuple(rows))
