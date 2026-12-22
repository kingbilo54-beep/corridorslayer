"""Before/after measurement of the actual main-cannon fire-rate path.

Uses PvECombat.update at fixed frame intervals and the campaign boss spawn
path. It writes no saves and keeps all simulation state in memory.
"""
from __future__ import annotations

import json
import os
import random
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
_temporary_data = tempfile.TemporaryDirectory(prefix="cs_drive_rate_")
os.environ["CS_DATA_DIR"] = _temporary_data.name
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame

pygame.init()
pygame.display.set_mode((1, 1))

import module_system
from hull_progression import maximum_hp
import pve_system
import rpg_config


BASE_INTERVAL = (float(pve_system.PLAYER_DATA.get("base_fire_rate", 0.8))
                 * rpg_config.BAL_PLAYER_RATE)
PROFILES = {1: 1, 3: 2, 5: 4, 8: 6, 10: 8, 12: 10, 15: 12}


@contextmanager
def drive_formula(old: bool):
    original = pve_system.drive_fire_rate_multiplier
    if old:
        pve_system.drive_fire_rate_multiplier = (
            lambda level: 0.85 ** (-(max(1, int(level)) - 1)))
    try:
        yield
    finally:
        pve_system.drive_fire_rate_multiplier = original


def make_combat(level=1, skill_mods=None, gear_mods=None):
    combat = pve_system.PvECombat(False, campaign_id=1, stage_id=1)
    combat.speed_level = level
    combat.skill_mods = dict(skill_mods or {})
    combat.gear_mods = dict(gear_mods or {})
    combat.spawn_queue = 0
    combat.spawn_timer = 10_000.0
    combat.enemy_attacks_enabled = False
    combat.enemies = [pve_system.Enemy(
        name="RATE TARGET", hp=1_000_000_000, max_hp=1_000_000_000,
        damage=0, speed=0, reward=0, enemy_type="skitter",
        x=400.0, y=270.0)]
    combat.shot_events = []
    combat.record_arena_projectile = (
        lambda kind, is_drone: combat.shot_events.append(
            (combat.combat_time, bool(is_drone))))
    return combat


def measure_runtime(level, fps=60, seconds=20.0, skill_mods=None,
                    gear_mods=None, overdrive=False, old=False):
    combat = make_combat(level, skill_mods, gear_mods)
    if overdrive:
        combat.overdrive_timer = seconds + 1.0
    with drive_formula(old):
        interval = combat.attack_rate
        for _ in range(round(seconds * fps)):
            combat.update(1.0 / fps, center=(100, 270),
                          cannon_positions=[(130, 270)])
        shot_times = sorted(set(t for t, drone in combat.shot_events
                                if not drone))
        intervals = [b - a for a, b in zip(shot_times, shot_times[1:])]
        shots = len(shot_times)
        projectiles = sum(1 for _t, drone in combat.shot_events if not drone)
        return {
            "fps": fps,
            "shots": shots,
            "shots_per_second": round(shots / seconds, 3),
            "projectiles_per_second": round(projectiles / seconds, 3),
            "measured_interval_median": round(
                sorted(intervals)[len(intervals) // 2], 5) if intervals else None,
            "attack_interval": round(interval, 6),
            "main_cannon_dps": round(combat.cannon_dps(), 3),
            "projectiles_per_attack": len(combat.main_cannon_type.projectile_angles),
        }


def simulate_boss(sector, level, old=False, max_seconds=600.0):
    random.seed(5000 + sector)
    combat = pve_system.PvECombat(
        False, campaign_id=sector, stage_id=5,
        ship_level=max(1, (8 * level) // 5))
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
    # The pilot is held at full HP so the comparison isolates weapon cadence.
    combat.max_player_hp = combat.player_hp = 1_000_000_000.0
    combat.enemy_attacks_enabled = False
    dt = 1.0 / 30.0
    elapsed = 0.0
    with drive_formula(old):
        while elapsed < max_seconds and not combat.stage_cleared:
            combat.update(dt, center=(100, 270),
                          cannon_positions=[(130, 270)])
            elapsed += dt
    return {
        "sector": sector,
        "module_level": level,
        "cleared": combat.stage_cleared,
        "seconds": round(elapsed, 2),
        "credits": combat.credits,
        "boss": combat.boss_name,
    }


def main():
    print(json.dumps({
        "base_interval": BASE_INTERVAL,
        "drive_levels": [
            {
                "level": level,
                "old_multiplier": round(0.85 ** (-(level - 1)), 4),
                "new_multiplier": round(
                    rpg_config.drive_fire_rate_multiplier(level), 4),
                "old_interval": round(BASE_INTERVAL * 0.85 ** (level - 1), 5),
                "new_interval": round(
                    BASE_INTERVAL / rpg_config.drive_fire_rate_multiplier(level),
                    5),
                "old_cannon_dps": round(19.2 / max(
                    0.05, BASE_INTERVAL * 0.85 ** (level - 1)), 2),
                "new_cannon_dps": round(
                    19.2 * rpg_config.drive_fire_rate_multiplier(level)
                    / BASE_INTERVAL, 2),
                "new_measured_60fps": measure_runtime(level, fps=60),
            }
            for level in range(1, 16)
        ],
        "representative_builds": {
            "mid_drive_skill_champion": {
                "before": measure_runtime(
                    8, skill_mods={"rate_mult": 0.94 ** 3,
                                   "cannon_multilauf": 1,
                                   "gear_amp": 0.20},
                    gear_mods={"rate_mult": 1 / 1.10}, old=True),
                "after": measure_runtime(
                    8, skill_mods={"rate_mult": 0.94 ** 3,
                                   "cannon_multilauf": 1,
                                   "gear_amp": 0.20},
                    gear_mods={"rate_mult": 1 / 1.10}),
            },
            "end_drive_rapidfire_multibarrel_champion": {
                "before": measure_runtime(
                    15, skill_mods={"rate_mult": 0.94 ** 5,
                                    "cannon_multilauf": 2,
                                    "gear_amp": 0.20},
                    gear_mods={"rate_mult": 1 / 1.20}, old=True),
                "after": measure_runtime(
                    15, skill_mods={"rate_mult": 0.94 ** 5,
                                    "cannon_multilauf": 2,
                                    "gear_amp": 0.20},
                    gear_mods={"rate_mult": 1 / 1.20}),
                "after_overdrive": measure_runtime(
                    15, skill_mods={"rate_mult": 0.94 ** 5,
                                    "cannon_multilauf": 2,
                                    "gear_amp": 0.20},
                    gear_mods={"rate_mult": 1 / 1.20}, overdrive=True),
            },
            "fps_sensitivity": {
                f"{fps}fps_drive15": measure_runtime(15, fps=fps, seconds=30)
                for fps in (30, 60, 144)
            },
        },
        "boss_stage_5": [
            {
                "before": simulate_boss(sector, level, old=True),
                "after": simulate_boss(sector, level, old=False),
            }
            for sector, level in PROFILES.items()
        ],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
