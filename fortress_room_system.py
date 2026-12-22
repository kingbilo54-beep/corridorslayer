"""Fortress interior room progression and unique tactical unlocks."""
from dataclasses import dataclass

ROOMS = {
    "command": {
        "name": "Kommandozentrale",
        "description": "Einsatzlage und Boss-Intel vor dem Start",
        # The three first-rank builds total 1,550 Cr, below the ~1,900 Cr
        # first-campaign clear benchmark. Later ranks remain meaningful sinks
        # but are sized against the hull progression they require.
        "ranks": ((500, 2, 1, 1), (2100, 7, 3, 2), (6200, 18, 6, 4)),
        "effects": (
            "Bossmissionen und Flaggschiffziel sichtbar",
            "Gegner-Fraktionen des Sektors sichtbar",
            "Boss-Archetyp und Angriffsmuster sichtbar",
        ),
    },
    "lab": {
        "name": "Forschungslabor",
        "description": "Einmalige Scan-Impulse gegen feindliche Schüsse",
        "ranks": ((650, 3, 1, 1), (2400, 9, 3, 2), (6800, 22, 6, 4)),
        "effects": (
            "1 Scan-Impuls pro Einsatz",
            "2 Scan-Impulse pro Einsatz",
            "3 Scan-Impulse pro Einsatz",
        ),
    },
    "production": {
        "name": "Fertigungsbucht",
        "description": "Fertigt begrenzte, aktive Reparaturzellen",
        "ranks": ((400, 2, 1, 1), (1500, 6, 3, 2), (4200, 14, 6, 4)),
        "effects": (
            "Reparaturzellen fertigen · Vorrat 2",
            "Vorrat auf 4 Zellen erweitern",
            "Vorrat auf 6 Zellen erweitern",
        ),
    },
}
MAX_ROOM_LEVEL = 3
REPAIR_CELL_CREDIT_COST = 320
REPAIR_CELL_CORE_COST = 1
REPAIR_CELL_HULL_FRACTION = 0.18
SCAN_SECONDS = 0.8


def clean_levels(raw):
    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        raise ValueError("fortress_rooms muss ein JSON-Objekt enthalten.")
    out = {key: 0 for key in ROOMS}
    for key in ROOMS:
        value = raw.get(key, 0)
        if isinstance(value, bool):
            raise ValueError(f"Ungültige Raumstufe: {key}")
        level = int(value)
        if not 0 <= level <= MAX_ROOM_LEVEL:
            raise ValueError(f"Raumstufe außerhalb des Bereichs: {key}")
        out[key] = level
    return out


def next_rank(room_id, current_level):
    if room_id not in ROOMS:
        raise KeyError(room_id)
    level = int(current_level)
    if level >= MAX_ROOM_LEVEL:
        return None
    credits, cores, hull, campaign = ROOMS[room_id]["ranks"][level]
    return {"credits": credits, "cores": cores, "hull": hull,
            "campaign": campaign, "effect": ROOMS[room_id]["effects"][level]}


def repair_capacity(room_levels):
    return max(0, min(MAX_ROOM_LEVEL, int(room_levels.get("production", 0)))) * 2


def scan_capacity(room_levels):
    return max(0, min(MAX_ROOM_LEVEL, int(room_levels.get("lab", 0))))


def room_effect(room_levels, room_id):
    level = max(0, min(MAX_ROOM_LEVEL, int(room_levels.get(room_id, 0))))
    return ROOMS[room_id]["effects"][level - 1] if level else "Nicht gebaut"
