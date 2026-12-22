"""Simulate a fresh campaign with the real PvE update path and no saves."""
import argparse
import json
import os
import random
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pve_system
import rpg_config
from milestone_system import MILESTONES, MilestoneSystem
from module_system import FortressModules, SHIP_DMG_PCT_PER_LVL
from hull_progression import maximum_hp
from quest_system import QuestSystem
from rpg_progression import PlayerProgress
from upgrade_unlocks import HULL_GATES


def build_combat(modules, progress, sector, stage):
    repeat = (sector, stage) in modules.completed_stages
    combat = pve_system.PvECombat(is_idle=False, campaign_id=sector, stage_id=stage,
                                  ship_level=modules.ship_level, is_repeat=repeat)
    level = lambda key: modules.get(key).level
    combat.dmg_level = level("kanonen")
    combat.speed_level = level("antrieb")
    combat.hangar_level = level("hangar")
    combat.repair_level = level("reparatur")
    bonuses = progress.stat_bonuses()
    combat.gear_mods = {
        "crit_chance": 0.02 * (level("reaktor") - 1),
        "drone_dmg_pct": 0.06 * (level("reaktor") - 1),
        "credit_pct": 0.04 * (level("radar") - 1),
        "core_chance": 0.02 * (level("radar") - 1),
        "dr_pct": min(0.45, 0.03 * (level("schild") - 1)),
        "dmg_pct": SHIP_DMG_PCT_PER_LVL * (modules.ship_hull_level - 1)
                   + bonuses["dmg_pct"],
        "hp_pct": bonuses["hp_pct"],
    }
    combat.max_player_hp = maximum_hp(modules.ship_hull_level, level("huelle"),
                                      bonuses["hp_pct"])
    combat.player_hp = combat.max_player_hp
    return combat


def simulate(minutes=60, seed=1901, claim_milestones=True, claim_quests=True,
             policy="balanced", farm="boss"):
    random.seed(seed)
    modules = FortressModules(persistence_enabled=False)
    progress = PlayerProgress()
    milestones = MilestoneSystem()
    quests = QuestSystem()
    modules.rpg_ref = SimpleNamespace(progress=progress)
    sector = stage = 1
    elapsed = 0.0
    losses = 0
    events = []
    checkpoints = []
    next_checkpoint = 30
    combat = None
    farm_target = None
    repeats = 0
    boss_clears = 0
    boss_attempts = []
    earned = {"combat": 0, "milestones": 0, "quests": 0}
    priority = ("kanonen", "huelle", "antrieb", "schild",
                "reaktor", "hangar", "radar", "reparatur")

    def apply_reward(reward, source):
        if not reward:
            return
        earned[source] += reward.get("credits", 0)
        modules.credits += reward.get("credits", 0)
        modules.data_cores += reward.get("cores", 0)
        ups, _ = progress.add_xp(reward.get("xp", 0))
        modules.data_cores += ups * rpg_config.LEVEL_REWARD_CORES

    def buy_available():
        count = 0
        while True:
            if claim_milestones:
                milestones.set_level(progress.level)
                for item in MILESTONES:
                    reward = milestones.claim(item["id"])
                    if reward:
                        apply_reward(reward, "milestones")
            if claim_quests:
                for scope in ("daily", "weekly"):
                    for item in quests.active_defs(scope):
                        apply_reward(quests.claim(scope, item["id"]), "quests")
                    apply_reward(quests.claim_bonus(scope), "quests")
            ship = modules.upgrade_quote("ship")
            if ship and ship.ready:
                modules.upgrade_ship()
                milestones.record("upgrades")
                events.append((round(elapsed / 60, 2), "Rumpf", modules.ship_hull_level))
                count += 1
                continue
            preferred = []
            gate = HULL_GATES.get(modules.ship_hull_level + 1)
            if (gate and progress.level >= gate.player
                    and len(modules.completed_stages) >= gate.stages
                    and len(modules.completed_campaigns) >= gate.sectors):
                preferred = [key for key, level in gate.modules
                             if modules.get(key).level < level]
            combat_keys = {"kanonen", "huelle", "schild", "antrieb"}
            balanced = sorted(priority, key=lambda key: (
                int(policy == "combat" and key not in combat_keys),
                modules.get(key).level, priority.index(key)))
            for key in dict.fromkeys(preferred + balanced):
                quote = modules.upgrade_quote("module", key)
                if not quote or any(not row.met for row in quote.requirements
                                    if row.label != "Credits"):
                    continue
                if not quote.ready:
                    return count
                if quote.ready:
                    modules.upgrade(key)
                    milestones.record("upgrades")
                    quests.record("module_upgrades")
                    events.append((round(elapsed / 60, 2), key, modules.get(key).level))
                    count += 1
                    break
            else:
                return count

    while elapsed + 1e-8 < minutes * 60 and sector <= rpg_config.CAMPAIGN_COUNT:
        if combat is None:
            current_sector, current_stage = farm_target or (sector, stage)
            combat = build_combat(modules, progress, current_sector, current_stage)
            quests.begin_mission()
        # A player can activate the existing shield guard without an upgrade.
        if combat.shield_guard_cd <= 0:
            combat.activate_shield_guard()
        dt = min(1 / 30, minutes * 60 - elapsed)
        combat.update(dt, center=(100, 270), cannon_positions=[(130, 270)])
        elapsed += dt
        if combat.data_cores_earned:
            modules.data_cores += combat.data_cores_earned
            quests.record("cores_earned", combat.data_cores_earned)
            combat.data_cores_earned = 0
        if combat.stage_cleared and not combat.is_defeated:
            if not farm_target and stage in (5, 10, 15):
                boss_clears += 1
                boss_attempts.append((sector, stage, "win", round(elapsed / 60, 2),
                                      modules.get("kanonen").level,
                                      modules.get("huelle").level, modules.ship_hull_level))
            milestones.record("kills", combat.kill_stats["normal"])
            milestones.record("boss_kills", combat.kill_stats["boss"])
            milestones.record("stage_clears")
            for metric, stat in (("kills", "normal"), ("elite_kills", "elite"),
                                 ("boss_kills", "boss")):
                quests.record(metric, combat.kill_stats[stat])
            quests.record_mission_clear()
            reward = combat.get_result()["credits_earned"]
            earned["combat"] += reward
            modules.complete_stage(current_sector, current_stage, reward)
            ups, _ = progress.add_xp(rpg_config.campaign_xp(current_stage, combat.is_repeat))
            modules.data_cores += ups * rpg_config.LEVEL_REWARD_CORES
            if farm_target:
                repeats += 1
                if buy_available():
                    farm_target = None
            else:
                if stage == 15:
                    sector, stage = sector + 1, 1
                else:
                    stage += 1
                buy_available()
            combat = None
        elif combat.is_defeated:
            if not farm_target and stage in (5, 10, 15):
                boss_attempts.append((sector, stage, "loss", round(elapsed / 60, 2),
                                      modules.get("kanonen").level,
                                      modules.get("huelle").level, modules.ship_hull_level))
            milestones.record("kills", combat.kill_stats["normal"])
            milestones.record("boss_kills", combat.kill_stats["boss"])
            for metric, stat in (("kills", "normal"), ("elite_kills", "elite"),
                                 ("boss_kills", "boss")):
                quests.record(metric, combat.kill_stats[stat])
            quests.note_loss()
            losses += 1
            if not farm_target and not buy_available():
                previous = (sector, stage - 1) if stage > 1 else (sector - 1, 15)
                if previous in modules.completed_stages:
                    if farm == "boss":
                        cleared_bosses = [(s, st) for s, st in modules.completed_stages
                                          if st in (5, 10, 15)]
                        if cleared_bosses:
                            previous = max(cleared_bosses)
                    farm_target = previous
            elif farm_target:
                # If the previous mission is also too hard, try the first stage.
                farm_target = (1, 1)
            combat = None
        if elapsed + 1e-6 >= next_checkpoint * 60:
            checkpoints.append({"minutes": next_checkpoint, "sector": sector,
                                "stage": stage, "player_level": progress.level,
                                "hull": modules.ship_hull_level, "credits": modules.credits,
                                "clears": len(modules.completed_stages), "losses": losses,
                                "repeat_wins": repeats, "boss_clears": boss_clears,
                                "modules": {k: v.level for k, v in modules.modules.items()}})
            next_checkpoint += 30
    return {"seed": seed, "seconds": round(elapsed, 1), "checkpoints": checkpoints,
            "first_purchases": events[:20], "purchases": len(events),
            "boss_attempts": boss_attempts,
            "credits_earned": earned,
            "last_sector": sector, "last_stage": stage, "losses": losses}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--minutes", type=int, default=60)
    parser.add_argument("--seed", type=int, default=1901)
    parser.add_argument("--no-milestones", action="store_true")
    parser.add_argument("--no-quests", action="store_true")
    parser.add_argument("--policy", choices=("balanced", "combat"), default="balanced")
    parser.add_argument("--farm", choices=("previous", "boss"), default="boss")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="cs_unlock_sim_") as directory:
        os.environ["CS_DATA_DIR"] = directory
        # Fixed quest rotation makes the run independent of today's date.
        with mock.patch("quest_system.day_key", return_value="2026-12-16"), \
                mock.patch("quest_system.week_key", return_value="2026-W51"):
            print(json.dumps(simulate(args.minutes, args.seed, not args.no_milestones,
                                      not args.no_quests, args.policy, args.farm), indent=2))
