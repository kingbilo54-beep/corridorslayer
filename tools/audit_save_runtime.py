"""Read-only source snapshots; exercise slot switching in disposable data directories.

No profile contents or identifiers are written to the project. Run with
python -B tools/audit_save_runtime.py --save-root <directory containing slot_1 and slot_2>.
"""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def hashes(root):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for slot in (1, 2) for p in (root / f"slot_{slot}").rglob("*") if p.is_file()}


def worker(order):
    os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PYGAME_HIDE_SUPPORT_PROMPT="1")
    import main
    import fortress_map
    import pve_system
    # Intro videos and menu GIF do not affect slot binding or combat.
    with patch.object(main, "load_video_any", return_value=[]), \
         patch.object(main, "load_frame_folder", return_value=[]), \
         patch.object(main.AnimatedGifBackground, "load", side_effect=OSError("audit")), \
         patch.object(main.modular_ships, "prepare", side_effect=lambda h, g, e, w: main.modular_ships.ready(h, g, e)):
        game = main.Game()
        results = []
        for slot in order:
            if not game._activate_slot(slot):
                raise RuntimeError(f"Slot {slot}: {game._slot_error}")
            m = game.modules
            quotes = {}
            for key in ("ship", "kanonen", "antrieb", "schild", "huelle", "reaktor", "hangar", "radar", "reparatur"):
                q = m.upgrade_quote("ship") if key == "ship" else m.upgrade_quote("module", key)
                quotes[key] = None if q is None else {"target": q.target, "credits": q.credits,
                    "cores": q.cores, "ready": q.ready,
                    "missing": [r.text() for r in q.requirements if not r.met]}
            ranks = dict(game.skill_v2_profile.ranks) if game.skill_v2_profile else {}
            legacy_path = game.save_slots.paths(slot)[1]
            legacy_ranks = (json.loads(legacy_path.read_text(encoding="utf-8-sig")).get("levels", {})
                            if legacy_path.is_file() else {})
            hull, gun, engine = m.ship_hull_level, m.get("kanonen").level, m.get("antrieb").level
            record = {"slot": slot, "version": main.VERSION, "schema": (m.skilltree_state or {}).get("schema_version"),
                "origin": (m.skilltree_state or {}).get("origin"), "v2": game.skill_v2_profile is not None,
                "level": game.rpg.level, "hull": hull, "ng": m.ng_plus, "sector": m.highest_campaign,
                "stage": m.highest_stage, "credits": m.credits, "cores": m.data_cores,
                "quantum": game.rpg.quantum, "completed_stages": len(set(m.completed_stages)),
                "completed_sectors": len(set(m.completed_campaigns)), "play_time_s": m.play_time_s,
                "free_sp": main.live_profile.service().free_points(game.skill_v2_profile)
                           if game.skill_v2_profile else None,
                "respec_pending": m.skill_respec_pending,
                "modules": {k: v.level for k, v in m.modules.items()}, "ranks": ranks,
                "legacy_active": game.skill_v2_profile is None,
                "legacy_file_ranks": legacy_ranks, "quotes": quotes,
                "room_ranks": dict(m.fortress_rooms), "hangar_slots": list(m.interior_hangar_slots),
                "command_loadout": list(m.interior_command_loadout),
                "energy_config": m.interior_energy_config, "research": m.research_view()["loadout"],
                "rooms": {r.key: fortress_map.accessible(r.key, hull, m.fortress_rooms) for r in fortress_map.ROOMS},
                "champions": [key for key, _ in game.summon.equipped_heroes()],
                "owned_champions": dict(game.summon.owned),
                "menu_access": {"interior": game._interior_available(),
                                "summoning_in_interior": game._summoning_in_interior()},
                "asset_ready": main.modular_ships.ready(hull, gun, engine),
                "gun_asset": str(main.modular_ships._gun_path(hull, gun).relative_to(main.modular_ships.root)),
                "engine_asset": str(main.modular_ships._final_engine_path(engine, "body", False).relative_to(main.modular_ships.root)),
                "idle_parameters": game._idle_parameters(), "idle_rate": game._v2_idle_rate()}
            native_ng = m.ng_plus
            for ng in dict.fromkeys((native_ng, 0)):
                m.ng_plus = ng
                game.selected_sector = 12
                game.pve.stage_id = 15
                random.seed(1901)
                game._restart_stage()
                combat = game.pve
                boss_hp = getattr(combat.boss_ref, "max_hp", None)
                boss_dr = getattr(combat.boss_ref, "dr", None)
                boss_type = getattr(combat.boss_ref, "enemy_type", None)
                damage = Counter()
                original = combat._apply_enemy_damage
                def track(enemy, raw, source="cannon", module=None, **kw):
                    applied = original(enemy, raw, source, module, **kw)
                    damage[source] += applied or 0
                    return applied
                combat._apply_enemy_damage = track
                random.seed(1901)
                before = combat.player_hp
                for _ in range(450):
                    combat.update(1/30, (120, 270), [(150, 270)])
                    if combat.boss_ref and boss_hp is None:
                        boss_hp, boss_dr = combat.boss_ref.max_hp, combat.boss_ref.dr
                        boss_type = combat.boss_ref.enemy_type
                    if combat.stage_cleared or combat.is_defeated:
                        break
                record.setdefault("combat", {})[str(ng)] = {"max_hp": combat.max_player_hp,
                    "start_hp": before, "end_hp": combat.player_hp, "cannon": combat.cannon_damage,
                    "interval": combat.attack_rate, "dps": combat.total_dps(), "damage": dict(damage),
                    "boss_hp": boss_hp, "boss_dr": boss_dr, "boss_type": boss_type,
                    "seconds": combat.combat_time, "cleared": combat.stage_cleared,
                    "gear": dict(combat.gear_mods), "skills": dict(combat.skill_mods)}
            m.ng_plus = native_ng
            results.append(record)
            if not game._return_to_title():
                raise RuntimeError("Returning to title failed")
        print("AUDIT_RESULT=" + json.dumps(results, sort_keys=True))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--save-root", required=True, type=Path)
    p.add_argument("--worker", nargs="+", type=int, help=argparse.SUPPRESS)
    args = p.parse_args()
    if args.worker:
        data_dir = os.environ.get("CS_DATA_DIR")
        if (not data_dir or not Path(data_dir).resolve().is_relative_to(Path(tempfile.gettempdir()).resolve())
                or args.save_root.resolve() != (Path(data_dir) / "saves").resolve()):
            raise SystemExit("Worker requires an isolated temporary CS_DATA_DIR/saves")
        worker(args.worker)
        return
    source = args.save_root.resolve()
    before = hashes(source)
    if not all(any(k.startswith(f"slot_{n}\\") or k.startswith(f"slot_{n}/") for k in before) for n in (1, 2)):
        raise SystemExit("Both source slots must exist")
    runs = {}
    for order in ((1, 2, 1), (2, 1, 2), (1,), (2,)):
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp) / "saves"
            dest.mkdir()
            for slot in (1, 2):
                shutil.copytree(source / f"slot_{slot}", dest / f"slot_{slot}")
            (dest / "migration.json").write_text('{"complete": true}', encoding="utf-8")
            env = dict(os.environ, CS_DATA_DIR=temp)
            proc = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()),
                                   "--save-root", str(dest), "--worker", *map(str, order)],
                                  cwd=ROOT, env=env, text=True, capture_output=True)
            if proc.returncode:
                raise RuntimeError(proc.stderr[-4000:] + proc.stdout[-2000:])
            line = next(x for x in proc.stdout.splitlines() if x.startswith("AUDIT_RESULT="))
            runs[",".join(map(str, order))] = json.loads(line.split("=", 1)[1])
    # A controlled copy with identical gameplay data but different legacy files.
    with tempfile.TemporaryDirectory() as temp:
        dest = Path(temp) / "saves"
        dest.mkdir()
        for slot in (1, 2):
            shutil.copytree(source / f"slot_{slot}", dest / f"slot_{slot}")
        shutil.copyfile(dest / "slot_2" / "corridor_slayer_modules.json",
                        dest / "slot_1" / "corridor_slayer_modules.json")
        (dest / "migration.json").write_text('{"complete": true}', encoding="utf-8")
        proc = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()),
                               "--save-root", str(dest), "--worker", "1", "2"], cwd=ROOT,
                              env=dict(os.environ, CS_DATA_DIR=temp), text=True, capture_output=True)
        if proc.returncode:
            raise RuntimeError(proc.stderr[-4000:])
        line = next(x for x in proc.stdout.splitlines() if x.startswith("AUDIT_RESULT="))
        normalized = json.loads(line.split("=", 1)[1])
        normalized_differences = [k for k in normalized[0] if k not in ("slot", "legacy_file_ranks")
                                  and normalized[0][k] != normalized[1][k]]
    assert hashes(source) == before, "Source files changed during audit"
    reference = {1: runs["1"][0], 2: runs["2"][0]}
    differences = []
    for order, rows in runs.items():
        for row in rows:
            slot = row["slot"]
            changed = [key for key in row if row[key] != reference[slot][key]]
            if changed:
                differences.append({"order": order, "slot": slot, "fields": changed})
    print(json.dumps({"source_unchanged": True, "switch_differences": differences,
                      "identical_data_different_legacy_file_differences": normalized_differences,
                      "slots": reference}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
