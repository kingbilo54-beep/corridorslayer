"""Central catalogue for the mode selector. Progress belongs to each mode's existing core."""
from dataclasses import dataclass

import fortress_room_system as rooms


@dataclass(frozen=True)
class Mode:
    key: str
    name: str
    description: str
    entry_room: str | None = None


MODES = (
    Mode("expeditions", "Expeditionen", "Routen, Fundstücke und sichere Ausfahrt", "navigation_center"),
    Mode("endless", "Endless", "Endlose Gefechte"),
    Mode("boss_rush", "Boss Rush", "Aufeinanderfolgende Bossbegegnungen"),
    Mode("fortress_defense", "Fortress Defense", "Verteidigung des Schiffs"),
    Mode("anomalies", "Anomalien", "Anomale Begegnungen"),
)
BY_KEY = {mode.key: mode for mode in MODES}


def entry_available(key, hull, levels, highest_campaign=1, completed_stages=()):
    """Use the room's existing access rules, including purchased legacy ranks."""
    mode = BY_KEY.get(key)
    if key == "endless":
        return highest_campaign >= 2 or (1,15) in completed_stages
    return bool(mode and mode.entry_room and rooms.interior_accessible(mode.entry_room, hull, levels))


def entry_hint(key, hull, levels, highest_campaign=1, completed_stages=()):
    mode = BY_KEY.get(key)
    if key == "endless":
        return ("ENDLESS ÖFFNEN" if entry_available(key,hull,levels,highest_campaign,completed_stages)
                else "SEKTOR 1 ABSCHLIESSEN")
    if not mode or not mode.entry_room:
        return "IN VORBEREITUNG"
    if not entry_available(key, hull, levels):
        return f"RUMPF {rooms.INTERIOR_HULL_UNLOCKS[mode.entry_room]} ERFORDERLICH"
    if not levels.get(mode.entry_room, 0):
        return "NAVIGATION AUSBAUEN"
    return "NAVIGATION ÖFFNEN"
