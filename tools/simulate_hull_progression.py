"""Estimate hull affordability from a campaign simulation and measured NG+ income.

Run with --campaign-result pointing at simulate_campaign_reachability.py output.
No game saves are opened. Endgame samples use the same fixed loadout and seed
schedule, no skills or champions, and one 24-hour idle interval per week.
"""
import argparse
from contextlib import redirect_stdout
import json
import math
import os
from pathlib import Path
import random
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

with redirect_stdout(sys.stderr):
    import hull_progression as hp
    import idle_economy
    import module_system as modules
    import pve_system as pve
    import rpg_config as cfg
    from skilltree_v2.arsenal import Loadout
    from tools.audit_enemy_damage_balance import defend
    from upgrade_unlocks import HULL_GATES


def purchase_path(final, armor):
    """Cost of hull 12, its required modules and the requested armor level."""
    levels = dict(final["modules"])
    hull = int(final["ship"])
    required = dict(levels)
    cores = 0
    for target in range(hull + 1, modules.SHIP_MAX_LEVEL + 1):
        gate = HULL_GATES[target]
        cores += gate.cores
        for key, level in gate.modules:
            required[key] = max(required[key], level)
    if armor < required["huelle"]:
        raise ValueError("Panzerungsstufe reicht für Rumpf 12 nicht aus.")
    required["huelle"] = armor
    ship_prices = modules.FortressModules(persistence_enabled=False)
    cost = sum(ship_prices.ship_upgrade_cost(n)
               for n in range(hull, modules.SHIP_MAX_LEVEL))
    for key, target in required.items():
        cost += sum(modules.module_upgrade_cost(key, n)
                    for n in range(levels[key], target))
    return cost, cores, required


def measure(final, seconds=900, seeds=(1901, 11901, 21901)):
    _, _, levels = purchase_path(final, 19)
    levels["huelle"] = 19
    # ship_level is the legacy spawn-pool value used by the regular campaign.
    ship_level = sum(levels.values()) // int(modules.PLAYER_DATA_MOD.get("levels_per_ship_level", 5))
    total_credits = total_seconds = wins = losses = 0
    stage_clears = {}
    for seed in seeds:
        random.seed(seed)
        stage, combat = 1, None
        elapsed = 0.0
        while elapsed < seconds - 1e-8:
            if combat is None:
                combat = pve.PvECombat(False, campaign_id=15, stage_id=stage,
                                       ship_level=ship_level, is_repeat=True, ng_plus=1)
                bonus = cfg.player_level_bonuses(final["player"])
                combat.enable_arsenal({}, Loadout(
                    cannon=levels["kanonen"], drive=levels["antrieb"], hull=12,
                    reactor=levels["reaktor"], player=final["player"],
                    hangar=levels["hangar"], shield=levels["schild"],
                    hull_module=19, repair=levels["reparatur"], radar=levels["radar"]),
                    bastion_ranks={}, survival_ranks={}, commander_ranks={}, logistics_ranks={})
                combat.gear_mods = {
                    "crit_chance": .02 * (levels["reaktor"] - 1),
                    "drone_dmg_pct": .06 * (levels["reaktor"] - 1),
                    "credit_pct": .04 * (levels["radar"] - 1),
                    "core_chance": .02 * (levels["radar"] - 1),
                    "dr_pct": min(.45, .03 * (levels["schild"] - 1)),
                    "dmg_pct": .03 * 11 + bonus["dmg_pct"],
                    "hp_pct": bonus["hp_pct"],
                }
                combat.ship_collision_level = 12
            dt = min(1 / 30, seconds - elapsed)
            if combat.shield_guard_cd <= 0:
                for enemy in combat.enemies:
                    defend(combat, enemy)
                    if combat.shield_guard_cd > 0:
                        break
            combat.update(dt, center=(120, 270), cannon_positions=[(150, 270)])
            elapsed += dt
            if combat.stage_cleared:
                total_credits += combat.credits
                wins += 1
                stage_clears[stage] = stage_clears.get(stage, 0) + 1
                # Farm 1–14 at fixed NG+. Winning the sector finale raises NG+.
                stage = stage % 14 + 1
                combat = None
            elif combat.is_defeated:
                losses += 1
                combat = None
        total_seconds += elapsed
    return {"credits": total_credits, "seconds": round(total_seconds, 2),
            "credits_per_hour": total_credits * 3600 / total_seconds,
            "wins": wins, "losses": losses, "modules": levels,
            "ship": 12, "player": final["player"], "ship_level": ship_level,
            "ng": 1, "seeds": seeds, "stage_clears": stage_clears}


def idle_week(measurement):
    player = measurement["player"]
    ship_level = measurement["ship_level"]
    nominal = pve.idle_nominal_reward(1, ship_level, 15) * cfg.ng_reward_mult(1)
    cap = pve.stage_nominal_reward(1, ship_level, 15) * cfg.ng_reward_mult(1)
    power = min(cfg.IDLE_POWER_MAX_MULT,
                (1 + cfg.player_level_bonuses(player)["dmg_pct"]) ** cfg.IDLE_POWER_MULT_EXP)
    state = idle_economy.initial_state()
    return idle_economy.advance(state, 1000, 1000 + idle_economy.WINDOW,
                                nominal, power, cap_nominal=cap)


def hours_after_campaign(needed, hourly, weekly_idle):
    """Eight active hours and one separate 24h idle interval per week."""
    if needed <= 0:
        return 0.0
    weekly = 8 * hourly + weekly_idle
    weeks = max(0, math.ceil(needed / weekly) - 1)
    remaining = needed - weeks * weekly
    return 8 * weeks + min(8.0, remaining / hourly)


def campaign_checkpoints(report):
    """Summarize actual simulated purchases at selected campaign times."""
    timeline, elapsed = [], 0.0
    for attempt in report["attempts"]:
        timeline.append((elapsed, attempt))
        elapsed += attempt["seconds"]
    rows = []
    for minute in (0, 15, 60, 180, 360, 600, 700):
        _, attempt = next(((t, a) for t, a in timeline if t + a["seconds"] >= minute * 60),
                          timeline[-1])
        load = attempt["loadout"]
        purchase = next((p for p in report["purchases"]
                         if p[0] > minute and p[1] in ("hull", "huelle")), None)
        next_purchase = None
        if purchase:
            time, kind, level = purchase
            at_purchase = next((a["loadout"] for t, a in timeline if t >= time * 60),
                               report["final"])
            bonus = hp.hull_bonus if kind == "hull" else hp.armor_bonus
            gain = round((bonus(level) - bonus(level - 1))
                         * (1 + cfg.player_level_bonuses(at_purchase["player"])["hp_pct"]))
            next_purchase = {"minute": time, "kind": kind, "level": level, "gain_hp": gain}
        rows.append({"sample_minute": minute, "player": load["player"], "hull": load["ship"],
                     "armor": load["modules"]["huelle"], "hp": attempt["max_hp"],
                     "next_hp_purchase": next_purchase})
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--campaign-result", type=Path, required=True)
    parser.add_argument("--seconds", type=float, default=900)
    parser.add_argument("--checkpoints-out", type=Path)
    args = parser.parse_args()
    final_report = json.loads(args.campaign_result.read_text(encoding="utf-8"))
    if final_report["completed"] < 225:
        raise SystemExit("Das Referenzprofil muss die Kampagne abgeschlossen haben.")
    if args.checkpoints_out:
        args.checkpoints_out.write_text(
            json.dumps(campaign_checkpoints(final_report), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
    final = final_report["final"]
    with redirect_stdout(sys.stderr), tempfile.TemporaryDirectory(prefix="cs_hull_projection_") as tmp:
        os.environ["CS_DATA_DIR"] = tmp
        result = measure(final, args.seconds)
        idle_credits, idle_cores = idle_week(result)
    print(json.dumps({"reference": final, "campaign_minutes": final_report["minutes"],
                      "benchmark": result, "idle_credits_per_week": idle_credits,
                      "idle_cores_per_week": idle_cores, "active_hours_per_week": 8,
                      "targets": [
                          {"armor": level, "cost_from_reference": cost,
                           "cores_required": cores,
                           "hp": hp.maximum_hp(12, level, cfg.player_level_bonuses(final["player"])["hp_pct"]),
                           "next_armor_gain": (round((hp.armor_bonus(level + 1) - hp.armor_bonus(level))
                                                    * (1 + cfg.player_level_bonuses(final["player"])["hp_pct"]))
                                               if level < hp.ARMOR_MAX_LEVEL else None),
                           "active_hours_total": round(final_report["minutes"] / 60 +
                               hours_after_campaign(cost - final["credits"],
                                   result["credits_per_hour"], idle_credits), 2)}
                      for level in (12, 15, 16, 17, 18, 19, 20, 21, 23, 25, 26, 27)
                          for cost, cores, _ in [purchase_path(final, level)]
                      ]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
