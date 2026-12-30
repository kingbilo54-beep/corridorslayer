"""Research, fabrication and equipment rules. State is stored inside the active slot."""
from copy import deepcopy
from dataclasses import dataclass
import math
import time


@dataclass(frozen=True)
class Technology:
    name: str
    tier: int
    credits: int
    cores: int
    minutes: int
    slot: str
    effect: str
    dependencies: tuple = ()
    rooms: tuple = ()
    ingredients: tuple = ()
    craft_credits: int = 0
    craft_cores: int = 0
    deferred: bool = False


TECH = {
    "F01": Technology("Druckkanone", 1, 2500, 2, 12, "weapon",
        "1,55× Treffer · 1,65× Intervall · 0,8× Flugtempo", craft_credits=1200, craft_cores=2),
    "F02": Technology("Thermallanze", 1, 3000, 2, 15, "weapon",
        "0,90× kontinuierlicher Haupt-DPS · ohne Mehrfachlauf, Durchschlag, Sprengspitze, Salventakt",
        craft_credits=1500, craft_cores=2),
    "F03": Technology("Haftkassette", 2, 6500, 4, 20, "ammo",
        "3 Haftschüsse · 0,65× sofort + 1,25× nach 1 s · 10 s Sperre",
        ("F01",), craft_credits=900, craft_cores=1),
    "F04": Technology("Strahlrelais", 2, 8000, 4, 25, "aux",
        "3 Einsätze · 1,5 s Kontakt · 4 s Aufteilung 60/40 · 10 s Sperre",
        ("F02",), (("hangar", 2),), craft_credits=2000, craft_cores=2),
    "F05": Technology("Frontfeldgerät", 2, 7500, 5, 25, "aux",
        "2 Einsätze · 2 s · Front ±45° · bis 8 % Hülle · 18 s Sperre",
        rooms=(("production", 1),), craft_credits=1800, craft_cores=2),
    "F06": Technology("Abprallkassette", 3, 18000, 8, 35, "ammo",
        "3 Schüsse · ein Abpraller 0,60× in 130 Einheiten · 10 s Sperre",
        ("F01",), craft_credits=1100, craft_cores=1),
    "F07": Technology("Bomberminenrack", 3, 22000, 9, 40, "aux",
        "2 Minen · Radius 70 · 20 s Sperre · ersetzt einen Bomber-Schuss",
        ("F02",), (("hangar", 1),), craft_credits=2800, craft_cores=3),
    "F08": Technology("Reservefeldgerät", 3, 28000, 12, 50, "aux",
        "Frontfeld mit einzelner Reaktorreserve", ("F05",), rooms=(("reactor_chamber", 1), ("defense_center", 1)), ingredients=("F05",),
        craft_credits=4500, craft_cores=4),
    "F09": Technology("Verbundmagazin", 4, 45000, 18, 70, "ammo",
        "4 gemeinsame Ladungen · Haft, Abprall oder Verbund · 10 s Sperre",
        ("F03", "F06"), ingredients=("F03", "F06"), craft_credits=8500, craft_cores=7),
    "F10": Technology("Staffelgerät", 4, 55000, 22, 80, "aux",
        "3 gemeinsame Ladungen · Relais und Mine · Verbund kostet 2",
        ("F04", "F07"), ingredients=("F04", "F07"), craft_credits=10000, craft_cores=9),
    "F11": Technology("Verbundkern", 4, 65000, 26, 90, "aux",
        "Einzelreserve für Feld oder Kommando", ("F08",), (("command", 1), ("reactor_chamber", 2), ("defense_center", 2)),
        ("F08",), 15000, 12, False),
    "F12": Technology("Impulskassette", 2, 6000, 2, 20, "ammo",
        "Jeder vierte Haupttreffer durchdringt Relais", ("F03",), craft_credits=2000, craft_cores=1),
    "F13": Technology("Isolator", 3, 12000, 4, 35, "aux",
        "Frontfeld neutralisiert Störimpuls · 20 s Sperre", ("F05",), craft_credits=4000, craft_cores=2),
    "F14": Technology("Brecherkanone", 4, 18000, 6, 50, "weapon",
        "Haupttreffer ×0,80 · Module ×1,20", ("F01",), craft_credits=6000, craft_cores=3),
}
TIER_GATES = {1: (9, 1), 2: (10, 1), 3: (11, 2), 4: (12, 3)}
SLOTS = ("weapon", "ammo", "aux")
DEFAULT = {"weapon": "standard", "ammo": None, "aux": None}
SLOT_NAMES = {"weapon": "Hauptwaffe", "ammo": "Munition", "aux": "Zusatzgerät"}


def empty():
    return {"plans": [], "researched": [], "inventory": [], "loadout": dict(DEFAULT), "project": None}


def clean(raw):
    """Missing legacy data is empty. Reject malformed data before applying a save."""
    if raw is None:
        return empty()
    if not isinstance(raw, dict):
        raise ValueError("Ungültige Forschungsdaten.")
    result = empty()
    result["plans"] = [k for k in raw.get("plans", []) if k in ("F12", "F13", "F14")]
    for key in ("researched", "inventory"):
        values = raw.get(key, [])
        if not isinstance(values, list) or any(v not in TECH for v in values):
            raise ValueError("Ungültiger Technologie- oder Gerätebestand.")
        result[key] = list(dict.fromkeys(values))
    loadout = raw.get("loadout", DEFAULT)
    if not isinstance(loadout, dict):
        raise ValueError("Ungültige Ausrüstung.")
    for slot in SLOTS:
        value = loadout.get(slot, DEFAULT[slot])
        if value is not None and value != "standard" and (
                value not in result["inventory"] or TECH[value].slot != slot or TECH[value].deferred):
            raise ValueError("Ausgerüstetes Gerät fehlt im Bestand.")
        if value == "standard" and slot != "weapon":
            raise ValueError("Ungültiger Geräteplatz.")
        result["loadout"][slot] = value
    if not result["loadout"]["weapon"]:
        result["loadout"]["weapon"] = "standard"
    p = raw.get("project")
    if p is not None:
        if not isinstance(p, dict) or p.get("id") not in TECH:
            raise ValueError("Ungültiges Forschungsprojekt.")
        elapsed, anchor = float(p.get("elapsed", 0)), float(p.get("anchor", 0))
        if not math.isfinite(elapsed) or not math.isfinite(anchor) or min(elapsed, anchor) < 0:
            raise ValueError("Ungültige Forschungszeit.")
        missions = p.get("missions", [])
        if not isinstance(missions, list):
            raise ValueError("Ungültige Forschungsnachweise.")
        result["project"] = {"id": p["id"], "elapsed": elapsed, "anchor": anchor,
            "paused": bool(p.get("paused")), "missions": [str(m) for m in missions[:5]]}
    return result


def duration(key):
    return TECH[key].minutes * 60.


def settle(state, now=None):
    """Settle elapsed real time once. A backwards clock never moves the anchor back."""
    now = time.time() if now is None else float(now)
    p = state["project"]
    if not p:
        return state
    if not p["paused"]:
        p["elapsed"] += max(0., now - p["anchor"])
    p["anchor"] = max(p["anchor"], now)
    if p["elapsed"] >= duration(p["id"]):
        if p["id"] not in state["researched"]:
            state["researched"].append(p["id"])
        state["project"] = None
    return state


def view(state, now=None):
    return settle(deepcopy(state), now)


def requirements(key, state, hull, rooms, hangar_rank):
    t = TECH[key]
    hull_req, lab_req = TIER_GATES[t.tier]
    missing = []
    if hull < hull_req:
        missing.append(f"Rumpf {hull}/{hull_req}")
    lab = int(rooms.get("lab", 0))
    if lab < lab_req:
        missing.append(f"Labor {lab}/{lab_req}")
    for dep in t.dependencies:
        if dep not in state["researched"]:
            missing.append(f"{dep} erforschen")
    for room, rank in t.rooms:
        current = hangar_rank if room == "hangar" else int(rooms.get(room, 0))
        if room == "command":
            import interior_command
            current = interior_command.rank_for_hull(current, hull)
        if current < rank:
            missing.append(f"{ {'hangar':'Hangar','production':'Fertigung','command':'Kommando','reactor_chamber':'Reaktor','defense_center':'Verteidigung'}.get(room, room)} {current}/{rank}")
    if key in ("F12", "F13", "F14") and key not in state.get("plans", []):
        missing.append(f"Bruchgalaxie {dict(F12=1, F13=3, F14=5)[key]} · Mittel")
    if t.deferred:
        missing.append("Technologie noch nicht verfügbar")
    return missing


def start(state, key, hull, rooms, hangar_rank, credits, cores, now=None):
    settle(state, now)
    if state["project"]:
        raise ValueError("Es läuft bereits eine Forschung.")
    if key in state["researched"]:
        raise ValueError("Bereits erforscht.")
    missing = requirements(key, state, hull, rooms, hangar_rank)
    t = TECH[key]
    if missing:
        raise ValueError(" · ".join(missing))
    if credits < t.credits or cores < t.cores:
        raise ValueError("Nicht genügend Credits oder Cores.")
    state["project"] = {"id": key, "elapsed": 0., "anchor": time.time() if now is None else float(now),
                        "paused": False, "missions": []}
    return t.credits, t.cores


def pause(state, now=None):
    settle(state, now)
    if not state["project"]:
        raise ValueError("Keine laufende Forschung.")
    state["project"]["paused"] = not state["project"]["paused"]


def cancel(state, now=None):
    settle(state, now)
    p = state["project"]
    if not p:
        raise ValueError("Keine laufende Forschung.")
    t = TECH[p["id"]]
    fraction = max(0., 1. - p["elapsed"] / duration(p["id"]))
    state["project"] = None
    return math.floor(t.credits * fraction), math.floor(t.cores * fraction)


def mission_win(state, sector, mission, now=None):
    settle(state, now)
    p = state["project"]
    if not p or p["paused"]:
        return
    key = f"{sector}:{int(mission)}" if isinstance(sector, str) else f"{int(sector)}:{int(mission)}"
    if key in p["missions"] or len(p["missions"]) >= 5:
        return
    p["missions"].append(key)
    p["elapsed"] += duration(p["id"]) * .2
    settle(state, now)


def craft(state, key, rooms, credits, cores, hull=None):
    t = TECH[key]
    if key not in state["researched"] or t.deferred:
        raise ValueError("Bauplan nicht verfügbar.")
    if not rooms.get("production", 0) and not (key in ("F01", "F02") and rooms.get("lab", 0)):
        raise ValueError("Fertigungsbucht I erforderlich.")
    if key in ("F08", "F11"):
        _check_reserve_rooms(key, rooms, hull)
    if key in state["inventory"]:
        raise ValueError("Gerät bereits im Bestand.")
    for part in t.ingredients:
        if part not in state["inventory"] or part in state["loadout"].values():
            raise ValueError(f"{part} muss im Bestand und abgelegt sein.")
    if credits < t.craft_credits or cores < t.craft_cores:
        raise ValueError("Nicht genügend Credits oder Cores.")
    for part in t.ingredients:
        state["inventory"].remove(part)
    state["inventory"].append(key)
    return t.craft_credits, t.craft_cores


def _check_reserve_rooms(key, rooms, hull):
    if rooms is None:
        raise ValueError("Raumvoraussetzungen fehlen.")
    for room, rank in TECH[key].rooms:
        current = int(rooms.get(room, 0))
        if room == "command":
            import interior_command
            current = interior_command.rank_for_hull(current, hull or 0)
        if current < rank:
            raise ValueError("Reaktor, Verteidigung oder Kommando nicht ausreichend ausgebaut.")


def equip(state, slot, key, rooms=None, hull=None):
    if key in ("F08", "F11"):
        _check_reserve_rooms(key, rooms, hull)
    if slot not in SLOTS:
        raise ValueError("Unbekannter Geräteplatz.")
    if key is not None and key != "standard" and (
            key not in state["inventory"] or TECH[key].slot != slot or TECH[key].deferred):
        raise ValueError("Gerät nicht verfügbar oder inkompatibel.")
    if (slot == "weapon" and key not in ("standard", "F01", "F02", "F14")) or (
            slot != "weapon" and key == "standard"):
        raise ValueError("Ungültige Geräteauswahl.")
    load = dict(state["loadout"])
    load[slot] = key
    if load["ammo"] == "F12" and load["weapon"] == "F02":
        raise ValueError("Impulskassette benötigt eine Projektilwaffe.")
    if load["ammo"] and load["ammo"] != "F12" and load["weapon"] != "F01":
        raise ValueError("Zuerst Munition ablegen; Spezialmunition benötigt die Druckkanone.")
    if load["aux"] == "F04" and load["weapon"] != "F02":
        raise ValueError("Strahlrelais benötigt die Thermallanze. Zuerst Zusatzgerät ablegen.")
    state["loadout"] = load

def action_issue(action, key, slot, state, hull, rooms, hangar_rank, credits, cores):
    """Use the purchase validators on a private copy for UI previews."""
    draft = deepcopy(state)
    try:
        if action == "start":
            start(draft, key, hull, rooms, hangar_rank, credits, cores, now=time.time())
        elif action == "craft":
            craft(draft, key, rooms, credits, cores, hull)
        elif action == "equip":
            equip(draft, slot, key, rooms, hull)
        else:
            raise ValueError("Unbekannte Aktion.")
    except (ValueError, KeyError) as exc:
        return str(exc)
    return ""
