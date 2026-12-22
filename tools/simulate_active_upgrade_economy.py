"""Run deterministic, headless campaign combats for economy calibration.

Each profile receives fifteen active minutes split across three fixed seeds.
The normal PvECombat.update and kill reward path run at 30 simulation steps/s.
Defeated missions restart at full profile HP. Cleared missions advance to the
next stage. No save files are loaded or written.
"""
from __future__ import annotations

import json
import os
import random
import sys
import tempfile
from pathlib import Path
from types import MethodType

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Keep module import side effects and any future persistence isolated.
_temporary_data = tempfile.TemporaryDirectory(prefix="cs_active_economy_")
os.environ["CS_DATA_DIR"] = _temporary_data.name
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame

pygame.init()
pygame.display.set_mode((1, 1))

import idle_economy
import module_system
from hull_progression import maximum_hp
import pve_system
import rpg_config


PROFILES = {1: 1, 3: 2, 5: 4, 8: 6, 10: 8, 12: 10, 15: 12}
SIMULATION_SECONDS = 300.0
REPLICATES = 3
DT = 1.0 / 30.0
ECONOMIC_BUILDS = {
    "baseline": (0.00, 0),
    "mid_economy": (0.20, 2),
    "max_economy": (0.50, 8),
}


def build_combat(sector: int, level: int, stage: int):
    ship_level = max(1, (8 * level) // 5)
    combat = pve_system.PvECombat(
        is_idle=False, campaign_id=sector, stage_id=stage,
        ship_level=ship_level)
    combat.dmg_level = min(15, level)
    combat.speed_level = min(15, level)
    combat.hangar_level = min(15, level)
    combat.repair_level = min(15, level)
    hull_level = min(module_system.SHIP_MAX_LEVEL, level)
    combat.max_player_hp = maximum_hp(hull_level, level)
    combat.player_hp = combat.max_player_hp
    combat.gear_mods = {
        "crit_chance": 0.02 * max(0, level - 1),
        "drone_dmg_pct": 0.06 * max(0, level - 1),
        "credit_pct": 0.04 * max(0, level - 1),
        "core_chance": 0.02 * max(0, level - 1),
        "dr_pct": min(0.45, 0.03 * max(0, level - 1)),
        "dmg_pct": module_system.SHIP_DMG_PCT_PER_LVL
                    * max(0, hull_level - 1),
    }
    return combat


def simulate_campaign_minutes(sector: int, level: int, seed: int):
    random.seed(seed)
    seconds = credits = kills = clears = losses = 0.0
    stage = 1
    reward_values = []
    attempts: dict[int, int] = {}
    combat = None

    while seconds < SIMULATION_SECONDS - 1e-9:
        if combat is None:
            combat = build_combat(sector, level, stage)
            attempts[stage] = attempts.get(stage, 0) + 1
            original_grant = combat._grant_kill_rewards

            def record_reward(self, enemy, _grant=original_grant):
                reward_values.append(int(enemy.reward))
                return _grant(enemy)

            combat._grant_kill_rewards = MethodType(record_reward, combat)

        step = min(DT, SIMULATION_SECONDS - seconds)
        previous_kills = sum(combat.kill_stats.values())
        combat.update(step, center=(100, 270), cannon_positions=[(130, 270)])
        seconds += step
        current_kills = sum(combat.kill_stats.values())
        kills += current_kills - previous_kills

        if combat.stage_cleared:
            credits += combat.credits
            clears += 1
            stage += 1
            combat = None
            if stage > 15:
                break
        elif combat.player_hp <= 0:
            credits += combat.credits
            losses += 1
            combat = None

    gear_credit_pct = 0.04 * max(0, level - 1)
    active_by_build = {}
    for name, (skill_credit_pct, salvage_per_kill) in ECONOMIC_BUILDS.items():
        earned = sum(
            int(reward * (1.0 + gear_credit_pct + skill_credit_pct)
                * pve_system.BAL_CREDITS) + salvage_per_kill
            for reward in reward_values)
        active_by_build[name] = {
            "credits": earned,
            "credits_per_min": round(earned / max(seconds, 1.0) * 60, 2),
        }

    return {
        "seed": seed,
        "sector": sector,
        "module_level": level,
        "ship_level": max(1, (8 * level) // 5),
        "profile_max_hp": maximum_hp(min(module_system.SHIP_MAX_LEVEL, level), level),
        "simulated_seconds": round(seconds, 1),
        "normal_kills": int(kills),
        "cleared_stages": clears,
        "defeated_attempts": losses,
        "last_stage": stage,
        "attempts": attempts,
        "active_income": active_by_build,
    }


def passive_report(sector: int, level: int, idle_skill_level=0,
                   credit_skill_level=0):
    ship_level = max(1, (8 * level) // 5)
    stage = 5
    nominal = pve_system.idle_nominal_reward(stage, ship_level, sector)
    cap_nominal = pve_system.stage_nominal_reward(stage, ship_level, sector)
    gear_credit_pct = 0.04 * max(0, level - 1)
    credit_pct = gear_credit_pct + 0.10 * credit_skill_level
    hull_level = min(module_system.SHIP_MAX_LEVEL, level)
    power = min(3.0, max(0.1, 1.0 + 0.03 * (hull_level - 1))) ** 0.5
    state = idle_economy.initial_state()
    credits, cores = idle_economy.advance(
        state, 1_000.0, 1_000.0 + idle_economy.WINDOW,
        nominal, power, 0.15 * idle_skill_level, credit_pct,
        cap_nominal=cap_nominal)
    return {"credits_24h": credits, "cores_24h": cores,
            "normal_pool_nominal": nominal}


def main():
    for sector, level in PROFILES.items():
        runs = [simulate_campaign_minutes(
            sector, level, 1900 + sector + replicate * 10_000)
            for replicate in range(REPLICATES)]
        total_seconds = sum(run["simulated_seconds"] for run in runs)
        active_income = {}
        for build in ECONOMIC_BUILDS:
            credits = sum(run["active_income"][build]["credits"]
                          for run in runs)
            active_income[build] = {
                "credits": credits,
                "credits_per_min": round(credits / max(total_seconds, 1.0)
                                          * 60, 2),
            }
        result = {
            "sector": sector,
            "module_level": level,
            "ship_level": max(1, (8 * level) // 5),
            "replicates": REPLICATES,
            "simulated_seconds": round(total_seconds, 1),
            "normal_kills": sum(run["normal_kills"] for run in runs),
            "cleared_stages": sum(run["cleared_stages"] for run in runs),
            "defeated_attempts": sum(run["defeated_attempts"] for run in runs),
            "active_income": active_income,
            "attempts_by_seed": [run["attempts"] for run in runs],
        }
        result["passive_no_idle_skill"] = passive_report(sector, level)
        result["passive_max_idle_skills"] = passive_report(
            sector, level, idle_skill_level=5, credit_skill_level=5)
        print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
