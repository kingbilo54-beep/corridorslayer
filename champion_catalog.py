"""Champion identities. Pending designs carry no production stats or rarity."""
import json
from pathlib import Path

CATALOG = Path(__file__).resolve().parent / "champions" / "catalog.json"


def catalog():
    entries = json.loads(CATALOG.read_text(encoding="utf-8"))["champions"]
    result = {}
    for entry in entries:
        key = entry["id"]
        if key in result:
            raise ValueError(f"Duplicate champion: {key}")
        result[key] = entry
    return result


def production_ids():
    import rpg_config
    return frozenset(hero["key"] for hero in rpg_config.HEROES)


def preview_entries():
    active = production_ids()
    return [dict(entry, playable=key in active) for key, entry in catalog().items()]


def collection_rows(summon):
    import rpg_config
    rows = []
    for entry in preview_entries():
        key = entry["id"]
        live = rpg_config.UNITS_BY_KEY.get(key)
        rows.append({"key": key, "name": entry["name"], "role": entry["role"],
                     "playable": entry["playable"],
                     "owned": bool(entry["playable"] and summon.owned.get(key, 0)),
                     "unit": live})
    return rows
