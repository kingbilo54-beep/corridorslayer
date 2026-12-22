"""Freeze boss reference values from an isolated campaign simulation.

Usage: python -B tools/build_boss_hull_progression.py
Use --campaign-result FILE --save-reference to freeze a new simulated campaign.
No player save is read. The output is used by the game without consulting a build.
"""
import argparse
import json
import math
import os
from pathlib import Path
import sys
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import boss_phases
import boss_progression as curve
import campaign_system
import enemy_damage_balance as balance
import pve_system as pve
import rpg_config as cfg
from module_system import FortressModules
from rpg_progression import PlayerProgress
from skilltree_v2.arsenal import Loadout

NG_MAX_REFERENCE = 40
REFERENCE_HIT_FRACTION_EARLY = .020
REFERENCE_HIT_FRACTION_LATE = .023
REFERENCE_DAMAGE_WEIGHT = 32.0
REFERENCE_BOSS_DR = .18
FIRING_EFFICIENCY = .80

# Previous encounter adjustments, kept here solely for reproducible comparisons.
PREVIOUS_HP_FACTORS = {
    (1, 5): .55, (1, 10): .40, (1, 15): .70, (2, 10): .40,
    (2, 15): .50, (3, 10): .325, (3, 15): .50, (4, 15): .85,
    (5, 10): .80, (6, 10): .80, (6, 15): .275, (7, 15): .312,
    (4, 10): .40, (8, 10): .65, (8, 15): .225, (9, 15): .50,
    (10, 15): .65, (12, 10): .65,
}


def previous_stats(sector, stage):
    cfg = pve.boss_cfg_for(sector, stage) or pve.BOSS_DATA[stage]
    hp = (cfg["base_hp"] * cfg["hp_mult"] ** stage * pve.BAL_BOSS_HP
          * pve.campaign_hp_mult(sector) * PREVIOUS_HP_FACTORS.get((sector, stage), 1.))
    damage = (cfg["damage"] * pve.BAL_ENEMY_DMG * pve.boss_campaign_dmg_mult(sector)
              * balance.boss_base_scale(sector, stage))
    return hp, damage


def flatten(load):
    return dict(player=load["player"], ship=load["ship"], **load["modules"])


def make_combat(levels, sector, stage):
    combat = pve.PvECombat(False, campaign_id=sector, stage_id=stage)
    load = Loadout(cannon=levels["kanonen"], drive=levels["antrieb"], hull=levels["ship"],
                   reactor=levels["reaktor"], player=levels["player"], hangar=levels["hangar"],
                   shield=levels["schild"], hull_module=levels["huelle"],
                   repair=levels["reparatur"], radar=levels["radar"])
    combat.enable_arsenal({}, load)
    return combat


def repeat_finale_profiles(first_end):
    """Estimate reachable builds by spending only repeat-finale rewards.

    This conservative route can actually advance NG. It excludes passive income,
    quests and random extra cores. Purchases use the normal unlock and price rules.
    """
    modules = FortressModules(persistence_enabled=False)
    player = PlayerProgress()
    player.level = first_end["player"]
    modules.rpg_ref = SimpleNamespace(progress=player)
    modules.cosmetic_hull = first_end["ship"]
    modules.credits, modules.data_cores = first_end["credits"], first_end["cores"]
    modules.completed_stages = [(s, t) for s in range(1, 16) for t in range(1, 16)]
    modules.completed_campaigns = list(range(1, 16))
    modules.highest_campaign = 16
    for key, level in first_end["modules"].items():
        modules.get(key).level = level
    profiles = [flatten(first_end)]
    choices = [("ship", None)] + [("module", key) for key in
        ("kanonen", "huelle", "schild", "antrieb", "reaktor", "hangar", "reparatur", "radar")]
    finale_reward = pve.boss_stats_for_stage(15, 15)[2]
    for ng in range(1, NG_MAX_REFERENCE + 1):
        for _ in range(200):
            for kind, key in choices:
                quote = modules.upgrade_quote(kind, key)
                if quote and quote.ready:
                    modules.upgrade_ship() if kind == "ship" else modules.upgrade(key)
                    break
            else:
                break
        profiles.append(dict(player=player.level, ship=modules.ship_hull_level,
                             **{key: item.level for key, item in modules.modules.items()}))
        # A repeat finale guarantees one core. Other rewards are deliberately omitted.
        reward = round(finale_reward * pve.ng_reward_mult(ng))
        modules.credits += int(reward * (1 + .04 * (modules.get("radar").level - 1))
                               * pve.BAL_CREDITS)
        modules.data_cores += 1
        ups, _ = player.add_xp(cfg.campaign_xp(15, True))
        modules.data_cores += ups * cfg.LEVEL_REWARD_CORES
    return profiles


def generate(snapshot, first_end):
    rows = {}
    ng_builds = repeat_finale_profiles(first_end)
    for (sector, stage), load in sorted(snapshot.items()):
        cfg = pve.boss_cfg_for(sector, stage)
        old_row = curve.ENCOUNTERS[f"{sector}/{stage}"]
        kind = cfg["type"] if cfg else "elite:" + campaign_system.elite_type_for(sector, stage)
        reference_kind = old_row.get("balance_reference_type", old_row["type"])
        slot_cfg = cfg or pve.BOSS_DATA[stage]
        target = pve.boss_target_fight_seconds(stage, sector)
        two_forms = reference_kind in boss_phases.BOSS_PHASES
        entries = []
        for ng in range(NG_MAX_REFERENCE + 1):
            # The mapping is a fixed design reference, never a runtime requirement.
            levels = flatten(load) if ng == 0 else ng_builds[ng]
            combat = make_combat(levels, sector, stage)
            dps = combat.cannon_dps(boss=True) + combat.drone_dps()
            dr = combat.mod("dr_pct", 0.)
            hp = combat.max_player_hp
            # Two independent pools, with the second using the existing phase ratio.
            phase_ratio = (boss_phases.BOSS_PHASES[reference_kind].phase2_hp_multiplier
                           if two_forms else 0.)
            phase_hp = max(1., dps * (1 - REFERENCE_BOSS_DR) * FIRING_EFFICIENCY
                           * target / (1 + phase_ratio) * curve.hp_factor(ng))
            progress = ((sector - 1) * 15 + stage - 1) / 224
            hit_fraction = (REFERENCE_HIT_FRACTION_EARLY + progress *
                            (REFERENCE_HIT_FRACTION_LATE - REFERENCE_HIT_FRACTION_EARLY))
            archetype_weight = math.sqrt(float(slot_cfg["damage"]) / REFERENCE_DAMAGE_WEIGHT)
            damage = hp / (1 - dr) * hit_fraction * archetype_weight * curve.damage_factor(ng)
            entries.append([round(phase_hp, 2), round(damage, 2), round(hp, 1),
                            round(dr, 4), round(dps, 4), levels])
        rows[f"{sector}/{stage}"] = {"type": kind, "target_seconds": round(target, 2),
                                    "previous": [round(x, 4) for x in previous_stats(sector, stage)],
                                    "references": entries}
        if reference_kind != kind:
            rows[f"{sector}/{stage}"]["balance_reference_type"] = reference_kind
    return {"version": 2, "max_reference_ng": NG_MAX_REFERENCE,
            "description": "Fixed values from a no-skill campaign and legal repeat-finale purchases.",
            "encounters": rows}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--campaign-result", type=Path)
    parser.add_argument("--reference", type=Path, default=ROOT / "reports/boss_hull_reference_profiles.json")
    parser.add_argument("--save-reference", action="store_true")
    parser.add_argument("--out", type=Path, default=ROOT / "boss_progression_data.json")
    args = parser.parse_args()
    if args.save_reference and not args.campaign_result:
        parser.error("--save-reference requires --campaign-result")
    if args.campaign_result:
        data = json.loads(args.campaign_result.read_text(encoding="utf-8"))
        if data.get("use_skills"):
            raise SystemExit("Expected a campaign without skills.")
        refs = {f"{a['sector']}/{a['stage']}": a["loadout"] for a in data["attempts"]
                if a["won"] and not a["repeat"] and a["stage"] in (5, 10, 15)}
        reference = {"seed": data["seed"], "boss_loadouts": refs, "final": data["final"]}
    else:
        reference = json.loads(args.reference.read_text(encoding="utf-8"))
    snapshot = {tuple(map(int, key.split("/"))): value
                for key, value in reference["boss_loadouts"].items()}
    if len(snapshot) != 45:
        raise SystemExit("Expected a complete 45-encounter campaign without skills.")
    result = generate(snapshot, reference["final"])
    if args.save_reference:
        args.reference.write_text(json.dumps(reference, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(result['encounters'])} fixed encounters to {args.out}")


if __name__ == "__main__":
    main()
