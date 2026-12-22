"""Zentrale Voraussetzungen für Werftkäufe. Zielstufen sind einsbasiert."""
from dataclasses import dataclass

from rpg_config import CAMPAIGN_COUNT

STAGES_PER_SECTOR = 15


@dataclass(frozen=True)
class Gate:
    player: int
    stages: int
    sectors: int = 0
    modules: tuple = ()
    cores: int = 0


# Index ist die ZIELstufe. Module hängen nur von Spielprogression ab.
# Dadurch können die für eine Rumpfklasse benötigten Module zuerst gekauft werden.
MODULE_GATES = {
    2: Gate(1, 1), 3: Gate(2, 4), 4: Gate(3, 6), 5: Gate(4, 7),
    6: Gate(5, 9), 7: Gate(7, 12), 8: Gate(9, 20, 1),
    9: Gate(11, 35, 2), 10: Gate(13, 50, 3), 11: Gate(16, 65, 4),
    12: Gate(19, 90, 6), 13: Gate(23, 110, 7), 14: Gate(27, 135, 9),
    15: Gate(32, 160, 10),
}
HULL_GATES = {
    2: Gate(2, 3, modules=(("kanonen", 2), ("huelle", 2))),
    3: Gate(4, 6, modules=(("kanonen", 3), ("antrieb", 2))),
    4: Gate(6, 9, 0, (("kanonen", 4), ("huelle", 4), ("reaktor", 3))),
    5: Gate(9, 17, 1, (("kanonen", 5), ("huelle", 4), ("antrieb", 4))),
    6: Gate(12, 45, 3, (("kanonen", 6), ("huelle", 6), ("reaktor", 5)), 1),
    7: Gate(15, 60, 4, (("kanonen", 7), ("antrieb", 6), ("huelle", 6)), 1),
    8: Gate(18, 75, 5, (("kanonen", 8), ("huelle", 8), ("reaktor", 7)), 1),
    9: Gate(21, 90, 6, (("kanonen", 9), ("antrieb", 8), ("huelle", 8)), 2),
    10: Gate(24, 110, 7, (("kanonen", 10), ("huelle", 10), ("reaktor", 9)), 2),
    11: Gate(27, 130, 8, (("kanonen", 11), ("antrieb", 10), ("huelle", 10)), 3),
    12: Gate(30, 150, 10, (("kanonen", 12), ("huelle", 12), ("reaktor", 11)), 4),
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
    rows.extend(Requirement(modules.get(name).name, modules.get(name).level, level)
                for name, level in gate.modules)
    rows.append(Requirement("Credits", int(modules.credits), int(price)))
    if gate.cores:
        rows.append(Requirement("Data Cores", int(modules.data_cores), gate.cores))
    return UpgradeQuote(kind, key, target, int(price), gate.cores, tuple(rows))
