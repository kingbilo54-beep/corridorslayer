"""Headless full-frame SHP-05 combat measurements with temporary profile data."""
import argparse
import json
import os
from pathlib import Path
import random
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from shp05_benchmark import memory, stats


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts/SHP05/combat_benchmark.json")
    parser.add_argument("--frames", type=int, default=240)
    args = parser.parse_args()
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    with tempfile.TemporaryDirectory(prefix="cs_shp05_combat_", ignore_cleanup_errors=True) as tmp:
        os.environ["CS_DATA_DIR"] = tmp
        import pygame
        import main as app
        import pve_system as pve
        import ui_kit

        pygame.init()
        results = []
        for resolution in ((960, 540), (1280, 720)):
            pygame.display.set_mode(resolution)
            ui_kit.set_screen(*resolution)
            game = app.Game()
            bg_times, ship_times = [], []
            original_bg = game._draw_campaign_background
            original_ship = app.modular_ships.draw
            def timed_bg(*args, **kwargs):
                start = time.perf_counter()
                try:
                    return original_bg(*args, **kwargs)
                finally:
                    bg_times.append((time.perf_counter() - start) * 1000)
            def timed_ship(*args, **kwargs):
                start = time.perf_counter()
                try:
                    return original_ship(*args, **kwargs)
                finally:
                    ship_times.append((time.perf_counter() - start) * 1000)
            game._draw_campaign_background = timed_bg
            app.modular_ships.draw = timed_ship
            game.modules.cosmetic_hull = 12
            game.fortress.set_level(12)
            for module in game.modules.modules.values():
                module.level = min(12, module.max_level)
            for encounter in ("group", "boss"):
                bg_times.clear()
                ship_times.clear()
                random.seed(1901)
                game.idle_mode = False
                game.state = game.PLAYING
                game._prev_state = game.PLAYING
                game.pve = pve.PvECombat(False, campaign_id=15,
                                        stage_id=1 if encounter == "group" else 15, ship_level=12)
                prep_start = time.perf_counter()
                game._sync_modules_to_combat(new_round=True)
                setup_ms = (time.perf_counter() - prep_start) * 1000
                ship_times.clear()  # Measure gameplay draws separately from prewarming.
                combat = game.pve
                combat.spawn_stage()
                for i in range(10 if encounter == "group" else 1):
                    combat._spawn_single_enemy()
                combat.spawn_queue = 0
                combat.boss_banner_t = 0
                for i, enemy in enumerate(combat.enemies):
                    enemy.x = 280 + i * 18 if encounter == "group" else pve.BOSS_HOLD_X.get(enemy.enemy_type, 400)
                    enemy.y = (210, 270, 330)[i % 3] if encounter == "group" else 270
                game._weapon_runtime_mounts = []
                frames, updates, draws = [], [], []
                peak_entities = [0, 0]
                before = memory()
                for _ in range(args.frames):
                    if game.state != game.PLAYING:
                        break
                    game.elapsed += 1 / 60
                    t0 = time.perf_counter()
                    game.update(1 / 60)
                    t1 = time.perf_counter()
                    game.draw()
                    t2 = time.perf_counter()
                    updates.append((t1 - t0) * 1000)
                    draws.append((t2 - t1) * 1000)
                    frames.append((t2 - t0) * 1000)
                    peak_entities[0] = max(peak_entities[0], len(combat.enemies))
                    peak_entities[1] = max(peak_entities[1], len(combat.projectiles))
                results.append(dict(resolution=resolution, encounter=encounter, seed=1901,
                    frames=len(frames), frame=stats(frames), update=stats(updates), draw=stats(draws),
                    warm_frame=stats(frames[30:]), ship=stats(ship_times),
                    background=stats(bg_times) if bg_times else None,
                    first_frame_ms=round(frames[0], 3), setup_ms=round(setup_ms, 3),
                    peak_enemies=peak_entities[0], peak_projectiles=peak_entities[1],
                    memory_before=before, memory_after=memory(),
                    ship_cache=app.modular_ships.cache_info()))
            app.modular_ships.draw = original_ship
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(results, indent=2), encoding="utf-8")
        print(json.dumps(results, indent=2))
        pygame.quit()
        import logging
        logging.shutdown()


if __name__ == "__main__":
    main()
