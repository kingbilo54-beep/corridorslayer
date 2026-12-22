"""Fortress interior room progression and unique tactical unlocks."""
from dataclasses import dataclass
import interior_command as command

ROOMS = {
    "navigation_center": {
        "name": "Navigationszentrale", "description": "Optionale Expeditionen und Routen",
        "ranks": ((12000, 4, 9, 2), (38000, 10, 10, 3), (95000, 20, 11, 4), (220000, 40, 12, 5)),
        "effects": ("Zwei Wegpunkte", "Drei Wegpunkte und Anomalien", "Verzweigte Routen", "Zwei Einsatzverträge"),
    },
    "crew_quarters": {
        "name": "Mannschaftsquartier", "description": "Dienstposten und Champion-Offiziere",
        "ranks": ((70000, 16, 11, 3), (180000, 36, 12, 4)),
        "effects": ("Ein Dienstposten", "Zwei Dienstposten"),
    },
    "reactor_chamber": {
        "name": "Reaktorkammer",
        "description": "Manuelle Energieverteilung und Forschungsreserve",
        "ranks": ((90000, 20, 11, 3), (220000, 42, 12, 4)),
        "effects": ("6 Energieeinheiten und Reserve", "8 Energieeinheiten"),
    },
    "defense_center": {
        "name": "Verteidigungsleitstand",
        "description": "Aktive Schutzsysteme für verschiedene Angriffsklassen",
        "ranks": ((28000, 8, 10, 2), (75000, 17, 11, 3), (180000, 34, 12, 4)),
        "effects": ("Kinetischer Ableiter", "Strahlverteiler und zweiter Platz", "Stoßanker"),
    },
    "command": {
        "name": "Kommandozentrale",
        "description": "Taktische Befehle und Kampagnen-Intel",
        "ranks": tuple((credits, cores, hull, 1)
                       for (credits, cores), hull in zip(command.PRICES, command.HULLS)),
        "effects": tuple(f"Kommandorang {rank}" for rank in range(1, 6)),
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
# Interior access is independent of the existing room-rank costs and effects.
INTERIOR_HULL_UNLOCKS = {
    "central_corridor": 8, "central_junction": 8, "command": 8,
    "hangar_deck": 8, "summoning": 8, "lab": 9, "navigation_center": 9,
    "production": 10, "defense_center": 10, "reactor_chamber": 11,
    "crew_quarters": 11,
}


def interior_accessible(room_id, hull, levels):
    threshold = INTERIOR_HULL_UNLOCKS.get(room_id)
    return threshold is not None and (int(hull) >= threshold or
        (room_id in ROOMS and int(levels.get(room_id, 0)) > 0))


def interior_map_available(hull, levels):
    return int(hull) >= 8 or any(int(levels.get(key, 0)) > 0 for key in ROOMS)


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
        if not 0 <= level <= len(ROOMS[key]["ranks"]):
            raise ValueError(f"Raumstufe außerhalb des Bereichs: {key}")
        out[key] = level
    return out


def next_rank(room_id, current_level):
    if room_id not in ROOMS:
        raise KeyError(room_id)
    if room_id == "command":
        return command.next_quote(current_level, 0)
    level = int(current_level)
    if level >= len(ROOMS[room_id]["ranks"]):
        return None
    credits, cores, hull, campaign = ROOMS[room_id]["ranks"][level]
    if level == 0:
        hull = max(hull, INTERIOR_HULL_UNLOCKS[room_id])
    if level == len(ROOMS[room_id]["ranks"]) - 1:
        hull = max(hull, 12)  # Full Interior expansion is available at R12.
    return {"credits": credits, "cores": cores, "hull": hull,
            "campaign": campaign, "effect": ROOMS[room_id]["effects"][level]}


def repair_capacity(room_levels):
    return max(0, min(MAX_ROOM_LEVEL, int(room_levels.get("production", 0)))) * 2


def scan_capacity(room_levels):
    return max(0, min(MAX_ROOM_LEVEL, int(room_levels.get("lab", 0))))


def room_effect(room_levels, room_id):
    if room_id == "command":
        rank = int(room_levels.get(room_id, 0))
        return (f"Kommandorang {rank}" if rank else "Nicht gebaut")
    level = max(0, min(len(ROOMS[room_id]["ranks"]), int(room_levels.get(room_id, 0))))
    return ROOMS[room_id]["effects"][level - 1] if level else "Nicht gebaut"
