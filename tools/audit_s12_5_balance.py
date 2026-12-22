"""Measure S12/5 or compare S11/5 and S12/5 through PvECombat.update.

The default mode uses the historical progression report. Shield comparison
copies an explicitly selected save slot read-only. No original saves are written.
"""
import argparse
from collections import Counter
from contextlib import nullcontext
from dataclasses import replace
import json
import os
from pathlib import Path
import random
import sys
import tempfile
from unittest.mock import patch
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import campaign_system
import boss_phases
import pve_system as pve
from skilltree_v2 import SkillService, load_catalog
from skilltree_v2.arsenal import Loadout, PRESETS, DRONE_PRESETS
from skilltree_v2.service import Profile, ProgressEvidence


def reference():
    data = json.loads((ROOT / "reports/progression_final_verified_seed1901.json")
                      .read_text(encoding="utf-8-sig"))
    return next(row["loadout"] for row in data["attempts"]
                if row["sector"] == 12 and row["stage"] == 5 and not row["repeat"])


def profiles(level):
    service = SkillService(load_catalog())
    awards = service.catalog.awards
    progress = ProgressEvidence(
        level, frozenset((0, s) for s in range(1, 12)),
        frozenset((s, st) for s, st in awards.bosses
                  if s < 12 or (s == 12 and st < 5)))
    blank = Profile("s12-5-audit", progress)
    choices = {"0 SP": {}, "Arsenal": PRESETS[36],
               "Arsenal + Drohnen": {**PRESETS[36], **DRONE_PRESETS[24]}}
    result = {}
    for name, ranks in choices.items():
        profile = service.commit_draft(blank, ranks)
        earned, spent = service.validate(profile)
        result[name] = (dict(profile.ranks), earned, spent)
    return result


def make_combat(equipment, ranks):
    m = equipment["modules"]
    heroes = equipment.get("heroes", [])
    hero_stats = [hero["stats"] for hero in heroes]
    loadout = Loadout(cannon=m["kanonen"], drive=m["antrieb"],
        hull=equipment["ship"], reactor=m["reaktor"], player=equipment["player"],
        hangar=m["hangar"], shield=m["schild"], hull_module=m["huelle"],
        repair=m["reparatur"], radar=m["radar"],
        champions=tuple((s["dmg_mult"], s["rate_mult"]) for s in hero_stats),
        collection=equipment.get("collection", 0.),
        champion_hp=sum(s.get("hp", 0.) for s in hero_stats))
    combat = pve.PvECombat(False, campaign_id=12, stage_id=5)
    groups = {prefix: {k: v for k, v in ranks.items() if k.startswith(prefix)}
              for prefix in "ADBUKL"}
    combat.tactical_abilities_enabled = any(pve.TACTICAL_ABILITY_UNLOCKS.values())
    combat.enable_arsenal(groups["A"], loadout, drone_ranks=groups["D"],
        bastion_ranks=groups["B"] or None, survival_ranks=groups["U"] or None,
        commander_ranks=groups["K"] or None, logistics_ranks=groups["L"] or None)
    combat.v2_radar_level = loadout.radar
    if heroes:
        import rpg_config
        combat.champ_skills = [dict(rpg_config.CHAMPION_SKILLS[h["key"]],
                                    key=h["key"], hero=h["name"])
                               for h in heroes if h["key"] in rpg_config.CHAMPION_SKILLS]
        combat.champ_cd = [0.] * len(combat.champ_skills)
    return combat


def make_view(equipment):
    # Use the same movement, hull, mount and muzzle calculation as Game.update.
    import main as game
    view = game.Game.__new__(game.Game)
    view.fortress = game.Fortress(*game.FORTRESS_POS, level=equipment["ship"])
    view.modules = SimpleNamespace(ship_hull_level=equipment["ship"])
    view.movement = game.ShipMovement()
    view._weapon_recoil = {}
    view._weapon_runtime_mounts = []
    return view


def run(equipment, ranks, seed, policy, fps, limit, phase2_scale=None, phase2_damage_scale=None,
        *, factory=None, shield_comparison=False, sector=12):
    if not shield_comparison:
        from tools.audit_enemy_damage_balance import defend
    random.seed(seed)
    if factory:
        combat, view = factory()
    else:
        combat = make_combat(equipment, ranks)
        view = make_view(equipment)
    probe = None
    if shield_comparison and sector == 12:
        from tools.audit_shield_profile import WarningProbe
        probe = WarningProbe()
    dt = 1. / fps
    starts, contacts, damaging = {}, set(), set()
    outgoing, by_phase, source_phase = Counter(), Counter(), Counter()
    boss_damage_by_state = {}
    timeline, incoming = [], Counter()
    incoming_by_attack = {}
    first_hit = last_hit = None
    now = 0.
    boss = None
    original_begin = pve.begin_attack_occurrence
    original_event = pve.emit_combat_event
    original_out = combat._apply_enemy_damage
    original_in = combat._apply_player_damage
    original_hit = combat._arsenal_hit
    lane_context = None

    def hit(projectile, *args, **kwargs):
        nonlocal lane_context
        previous_lane = lane_context
        lane_context = "cannon_main" if projectile.arsenal_lane == 0 else "cannon_side"
        try:
            return original_hit(projectile, *args, **kwargs)
        finally:
            lane_context = previous_lane

    def begin(enemy, attack=""):
        result = original_begin(enemy, attack)
        if enemy.is_boss:
            key = (id(enemy), enemy.animation_attack_occurrence)
            starts[key] = {"attack": attack, "phase": enemy.boss_phase, "time": now,
                           "warning_seconds": None, "warning_source": None,
                           "eligible_seconds": None, "contact_seconds": None, "hp_loss": 0.}
        return result

    def event(enemy, event_name, **kwargs):
        result = original_event(enemy, event_name, **kwargs)
        if shield_comparison and event_name == "attack_active":
            key = (id(enemy), getattr(enemy, "animation_attack_occurrence", 0))
            entry = starts.get(key)
            if entry and entry["eligible_seconds"] is None:
                entry["eligible_seconds"] = now + dt
        return result

    def out(enemy, raw, source="cannon", module=None):
        nonlocal first_hit, last_hit
        phase = enemy.boss_phase
        before = module.hp if module is not None else enemy.hp
        value = original_out(enemy, raw, source, module)
        after = module.hp if module is not None else enemy.hp
        loss = max(0., before - after)
        if (shield_comparison and enemy.is_boss
                and enemy.enemy_type == "colossal_armadillo" and module is None and raw > 0):
            key = f"{phase}:{enemy.armadillo_state}:{enemy.boss_phase_state}"
            row = boss_damage_by_state.setdefault(key, Counter())
            row["events"] += 1
            row["raw"] += raw
            row["hp_lost"] += loss
        if loss:
            label = lane_context if source == "cannon" and lane_context else source
            outgoing[label] += loss
            by_phase[str(phase)] += loss
            source_phase[f"{phase}:{label}"] += loss
            if first_hit is None:
                first_hit = now + dt
            last_hit = now + dt
        return value

    def inc(raw, x, y, **kwargs):
        source = kwargs.get("source")
        key = kwargs.get("attack_id")
        if key is None and source is not None:
            key = (id(source), int(getattr(source, "animation_attack_occurrence", 0)))
        before = combat.player_hp
        value = original_in(raw, x, y, **kwargs)
        loss = max(0., before - combat.player_hp)
        if key in starts:
            contacts.add(key)
            entry = starts[key]
            if entry["contact_seconds"] is None:
                entry["contact_seconds"] = now + dt
            entry["hp_loss"] += loss
            if value > 0:
                damaging.add(key)
        elif raw > 0:
            incoming["unattributed_events"] += 1
        if raw > 0:
            name = starts[key]["attack"] if key in starts else "unattributed"
            row = incoming_by_attack.setdefault(name, Counter())
            row["raw"] += raw
            row["hp_lost"] += loss
            row["applied"] += value
            row["damage_events"] += int(value > 0)
        incoming["hp_lost"] += loss
        incoming["damage_ticks"] += int(value > 0)
        return value

    combat._arsenal_hit = hit
    combat._apply_enemy_damage = out
    combat._apply_player_damage = inc
    previous = None
    override = nullcontext()
    if phase2_scale is not None:
        config = boss_phases.BOSS_PHASES["corrupted_gryphon"]
        override = patch.dict(boss_phases.BOSS_PHASES, {
            "corrupted_gryphon": replace(config, phase2_hp_multiplier=phase2_scale)})
    damage_override = nullcontext()
    if phase2_damage_scale is not None:
        balance = boss_phases.damage_balance
        original_scale = balance.phase_damage_multiplier
        def scaled(kind=None):
            return original_scale(kind) * (phase2_damage_scale if kind == "corrupted_gryphon" else 1.)
        damage_override = patch.object(balance, "phase_damage_multiplier", scaled)
    event_patch = patch.object(pve, "emit_combat_event", event) if shield_comparison else nullcontext()
    with patch.object(pve, "begin_attack_occurrence", begin), event_patch, override, damage_override:
        for frame in range(int(limit * fps)):
            now = frame * dt
            if shield_comparison and combat.boss_ref is not None:
                from tools.audit_shield_profile import guard_due
                if policy == "shield-on" and guard_due(combat):
                    combat.activate_shield_guard()
                if combat._in_player_range(combat.boss_ref):
                    combat.activate_overdrive()
                    if not pve.phase_locked(combat.boss_ref):
                        for i, skill in enumerate(combat.champ_skills):
                            if skill["key"] in ("nova", "lyra"):
                                combat.activate_champ_skill(i)
            elif policy != "stationary" and combat.boss_ref is not None:
                if policy != "late-guard" or combat.boss_ref.boss_phase == 2:
                    defend(combat, combat.boss_ref)
                if policy == "tactical" and combat._in_player_range(combat.boss_ref):
                    combat.activate_overdrive()
                    if not pve.phase_locked(combat.boss_ref):
                        for i, skill in enumerate(combat.champ_skills):
                            if skill["key"] != "ingenieur" or combat.player_hp < .75 * combat.max_player_hp:
                                combat.activate_champ_skill(i)
            view.movement.update(dt)
            view._advance_weapon_recoil(dt)
            center = view.movement.get_position(view.fortress.x, view.fortress.y)
            poses = view._weapon_mount_poses(combat, center, view.movement.get_angle())
            before = tuple(combat.muzzle_flashes)
            combat.ship_collision_angle = view.movement.get_angle()
            combat.update(dt, center, [pose["muzzle_world"] for pose in poses])
            view._apply_weapon_shot_feedback(combat, poses, before)
            if boss is None and combat.boss_ref is not None:
                boss = combat.boss_ref
            if boss is not None:
                if shield_comparison:
                    key = (id(boss), getattr(boss, "animation_attack_occurrence", 0))
                    entry = starts.get(key)
                    if entry:
                        from boss_attack_sequences import current_sequence
                        action = current_sequence(boss)
                        if action:
                            elapsed = boss.boss_sequence_elapsed
                            if probe:
                                probe.sample(combat, boss, entry, now + dt, center)
                state = (boss.boss_phase, boss.boss_phase_state)
                if state != previous:
                    timeline.append({"seconds": round(now + dt, 3),
                                     "phase": state[0], "state": state[1],
                                     "max_hp": round(boss.max_hp, 2)})
                    previous = state
            if combat.stage_cleared or combat.is_defeated:
                break
    seconds = (frame + 1) * dt
    metrics = combat.arsenal_runtime.metrics if combat.arsenal_runtime else {}
    per_attack = Counter(item["attack"] for item in starts.values())
    result = {"seed": seed, "policy": policy, "fps": fps,
        "won": bool(combat.stage_cleared and not combat.is_defeated),
        "defeated": bool(combat.is_defeated), "seconds": round(seconds, 3),
        "player_hp": round(combat.player_hp, 2),
        "boss_hp_left": round(max(0., boss.hp), 2) if boss else None,
        "timeline": timeline, "damage_by_source": {k: round(v, 2) for k,v in outgoing.items()},
        "damage_by_phase": {k: round(v, 2) for k,v in by_phase.items()},
        "damage_by_source_phase": {k: round(v, 2) for k,v in source_phase.items()},
        "first_damage_seconds": round(first_hit, 3) if first_hit is not None else None,
        "last_damage_seconds": round(last_hit, 3) if last_hit is not None else None,
        "attacks_started": len(starts), "attacks_contacted": len(contacts),
        "attacks_damaging": len(damaging), "attacks_by_type": dict(per_attack),
        "contacts_by_type": dict(Counter(starts[k]["attack"] for k in contacts)),
        "damaging_by_type": dict(Counter(starts[k]["attack"] for k in damaging)),
        "incoming": {k: round(v, 2) for k,v in incoming.items()},
        "incoming_by_attack": {name: {k: round(v, 2) for k, v in row.items()}
                               for name, row in incoming_by_attack.items()},
        "arsenal_metrics": dict(metrics)}
    if shield_comparison:
        result["player_max_hp"] = round(combat.max_player_hp, 2)
        result["player_hp_pct"] = round(100 * combat.player_hp / combat.max_player_hp, 2)
        result["boss_damage_by_state"] = {
            key: {name: round(value, 2) for name, value in row.items()}
            for key, row in boss_damage_by_state.items()}
        result["attack_samples"] = [
            {**entry, "hp_loss": round(entry["hp_loss"], 2),
             "warning_to_window_s": (round(entry["eligible_seconds"] - entry["warning_seconds"], 3)
                 if entry["eligible_seconds"] is not None and entry["warning_seconds"] is not None else None),
             "warning_to_contact_s": (round(entry["contact_seconds"] - entry["warning_seconds"], 3)
                 if entry["contact_seconds"] is not None and entry["warning_seconds"] is not None else None)}
            for entry in starts.values()]
    return result


def compare_shield(args):
    from save_store import user_data_dir
    from tools.audit_shield_profile import (inspect_gryphon_renderer, snapshot_slot,
                                            slot_summary, slot_view)
    data_root = user_data_dir()
    with snapshot_slot(data_root, args.slot) as snapshot:
        summary = slot_summary(snapshot)
        with tempfile.TemporaryDirectory(prefix="cs_shield_audit_") as tmp:
            os.environ["CS_DATA_DIR"] = tmp
            results = []
            try:
                for sector in (11, 12):
                    for policy in ("shield-off", "shield-on"):
                        for seed in args.seeds:
                            row = run({}, {}, seed, policy, args.fps, args.limit,
                                      factory=lambda s=sector: slot_view(snapshot, s),
                                      shield_comparison=True, sector=sector)
                            row["sector"] = sector
                            results.append(row)
                            print(f"S{sector}/5 {policy} {seed} {row['seconds']} s "
                                  f"win={row['won']} hull={row['player_hp_pct']}%", flush=True)
                report = {"slot": args.slot, "profile": summary,
                          "bosses": {str(s): campaign_system.PLANETS[s]["bosses"][5] for s in (11, 12)},
                          "render_only_gryphon": inspect_gryphon_renderer(snapshot, args.fps),
                          "results": results}
                if args.out:
                    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                                        encoding="utf-8")
            finally:
                # main.py opens a log handler in the temporary data directory.
                import logging
                logging.shutdown()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, nargs="+", default=[821, 822, 823, 824, 825])
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--limit", type=float, default=180.)
    parser.add_argument("--policies", nargs="+", choices=["stationary", "tactical", "guard", "late-guard"],
                        default=["stationary", "tactical"])
    parser.add_argument("--phase2-scale", type=float, help="Nur Simulationsvergleich der HP")
    parser.add_argument("--phase2-damage-scale", type=float, help="Nur Simulationsvergleich des Schadens")
    parser.add_argument("--builds", nargs="+", choices=["0 SP", "Arsenal", "Arsenal + Drohnen"])
    parser.add_argument("--max-unlocked", action="store_true",
                        help="Zusätzlicher Extremtest mit am Prüfpunkt freischaltbaren Stufen")
    parser.add_argument("--max-collection", action="store_true",
                        help="Extremtest mit vollständiger Sammlung und Champions auf Maximalstufe")
    parser.add_argument("--hero-level", type=int,
                        help="Zusatztest mit den drei Champions auf dieser Stufe, ohne übrige Sammlung")
    parser.add_argument("--compare-shield", action="store_true",
                        help="S11/5 und S12/5 mit identischem Slot, Schild aus/ein vergleichen")
    parser.add_argument("--slot", type=int, choices=(1, 2, 3),
                        help="Nur lesend kopierter Speicherplatz für den Schildvergleich")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if (args.fps <= 0 or args.limit <= 0
            or any(v is not None and v <= 0 for v in (args.phase2_scale, args.phase2_damage_scale))):
        parser.error("fps and limit must be positive")
    if args.max_collection and not args.max_unlocked:
        parser.error("--max-collection requires --max-unlocked")
    if args.hero_level is not None and (not 1 <= args.hero_level <= 20 or args.max_collection):
        parser.error("--hero-level must be 1..20 and cannot be combined with --max-collection")
    if args.compare_shield:
        if args.slot is None or any((args.max_unlocked, args.max_collection, args.hero_level,
                                      args.builds, args.phase2_scale, args.phase2_damage_scale)):
            parser.error("--compare-shield requires --slot and cannot combine with build overrides")
        compare_shield(args)
        return
    if args.slot is not None:
        parser.error("--slot requires --compare-shield")
    with tempfile.TemporaryDirectory(prefix="cs_s12_5_") as tmp:
        os.environ["CS_DATA_DIR"] = tmp
        equipment = reference()
        if args.max_unlocked:
            from upgrade_unlocks import HULL_GATES, MODULE_GATES
            from module_system import FortressModules
            modules = FortressModules(persistence_enabled=False)
            caps = {k: v.max_level for k, v in modules.modules.items()}
            for gate in list(MODULE_GATES.values()) + list(HULL_GATES.values()):
                if gate.player > 60 or gate.stages > 169 or gate.sectors > 11:
                    raise ValueError("Maximalprofil am Prüfpunkt noch gesperrt")
                if any(caps[k] < level for k, level in gate.modules):
                    raise ValueError("Modulanforderung nicht erfüllt")
            equipment = {"player": 60, "ship": max(HULL_GATES), "modules": caps}
        if args.max_collection or args.hero_level is not None:
            import rpg_config
            from summon_system import SummonSystem
            summons = SummonSystem()
            owned = rpg_config.ALL_PULLABLE if args.max_collection else rpg_config.HEROES
            summons.owned = {unit["key"]: 1 for unit in owned}
            for slot, hero in enumerate(rpg_config.HEROES[:rpg_config.CHAMPION_SLOTS]):
                summons.champion_levels[hero["key"]] = args.hero_level or rpg_config.CHAMPION_MAX_LEVEL
                summons.equip(slot, hero["key"])
            equipment["heroes"] = [dict(hero, key=key) for key, hero in summons.equipped_heroes()]
            equipment["collection"] = summons.collection_mods().get("drone_dmg_pct", 0.)
        builds = profiles(equipment["player"])
        results = []
        for name, (ranks, earned, spent) in builds.items():
            if args.builds and name not in args.builds:
                continue
            for policy in args.policies:
                for seed in args.seeds:
                    row = run(equipment, ranks, seed, policy, args.fps, args.limit, args.phase2_scale,
                              args.phase2_damage_scale)
                    row["build"] = name
                    results.append(row)
                    print(name, policy, seed, row["seconds"], "win", row["won"],
                          "attacks", (row["attacks_started"], row["attacks_contacted"],
                                      row["attacks_damaging"]), flush=True)
        report = {"sector": 12, "stage": 5, "max_unlocked": args.max_unlocked,
                  "phase2_scale_override": args.phase2_scale,
                  "phase2_damage_scale_override": args.phase2_damage_scale,
                  "boss": campaign_system.PLANETS[12]["bosses"][5],
                  "equipment": equipment, "max_collection": args.max_collection,
                  "hero_level": args.hero_level,
                  "builds": {n: {"ranks": r, "earned": e, "spent": s}
                             for n,(r,e,s) in builds.items()},
                  "results": results}
        if args.out:
            args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                                encoding="utf-8")
        # main.py opens a log handler in CS_DATA_DIR on import.
        # Release it before TemporaryDirectory removes the test directory on Windows.
        import logging
        logging.shutdown()


if __name__ == "__main__":
    main()
