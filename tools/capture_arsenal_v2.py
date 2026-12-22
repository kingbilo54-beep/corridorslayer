"""Capture a headless visual QA strip using the game's combat renderer."""
import argparse
import os
import sys
import tempfile
from unittest.mock import patch
from pathlib import Path

os.environ["CS_DATA_DIR"] = tempfile.mkdtemp(prefix="cs_arsenal_capture_")
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame
import main
from combat_test_arena import CombatTestArena
from skilltree_v2.arsenal import PRESETS


def main_capture():
    output = Path(__file__).resolve().parents[1] / "reports" / "arsenal_v2_visual_check.png"
    parser = argparse.ArgumentParser()
    parser.add_argument("--replace-qa-output", action="store_true")
    args = parser.parse_args()
    if output.exists() and not args.replace_qa_output:
        raise FileExistsError(output)
    game = main.Game()
    arena = CombatTestArena(game)
    game.test_arena = arena
    arena.profile = "custom"
    arena.arsenal_enabled = True
    arena.arsenal_equipment = "mid"
    arena.selected_kind, arena.selected_id = "boss", "dreadmaw_behemoth"
    arena.campaign, arena.stage = 2, 5
    output_surface = pygame.Surface((960, 540 * 4))
    screen = pygame.Surface((960, 540))
    main.SCREEN = screen
    for panel, ranks in enumerate(({}, PRESETS[12], PRESETS[36])):
        arena.arsenal_ranks = dict(ranks)
        arena.reset()
        arena.spawn()
        c = arena.combat
        c.enemy_attacks_enabled = False
        c.enemy_movement_enabled = False
        boss = c.boss_ref
        # The arena's entrance is advanced to its normal firing position.
        boss.x = main.pve_sys.BOSS_HOLD_X.get(boss.enemy_type, 400)
        center = game.movement.get_position(game.fortress.x, game.fortress.y)
        if panel == 2:
            c.activate_overdrive()
        for frame in range(90):
            poses = game._weapon_mount_poses(c, center, 0)
            game._weapon_runtime_mounts = poses
            c.update(1/60, center, [p["muzzle_world"] for p in poses])
        screen.fill((10, 15, 30))
        game._test_arena_draw_world(c, pygame.Rect(0, 0, 960, 540))
        output_surface.blit(screen, (0, panel * 540))
    # Stage a dense formation for the splash and critical-hit visual check.
    arena.selected_kind, arena.selected_id = "normal", "eye"
    arena.campaign, arena.stage = 8, 10
    arena.enemy_count = 4
    arena.enemy_hp_scale = 3.0
    arena.arsenal_ranks = dict(PRESETS[36])
    arena.reset()
    arena.spawn()
    c = arena.combat
    c.enemy_attacks_enabled = False
    c.enemy_movement_enabled = False
    for i, enemy in enumerate(c.enemies):
        enemy.x, enemy.y, enemy.base_y = 340 + i * 18, 260 + i * 8, 260 + i * 8
    center = game.movement.get_position(game.fortress.x, game.fortress.y)
    # Force criticals solely for the visual QA panel.
    with patch.object(main.pve_sys.random, "random", return_value=0.0):
        for frame in range(35):
            poses = game._weapon_mount_poses(c, center, 0)
            game._weapon_runtime_mounts = poses
            c.update(1/60, center, [p["muzzle_world"] for p in poses])
    screen.fill((10, 15, 30))
    game._test_arena_draw_world(c, pygame.Rect(0, 0, 960, 540))
    output_surface.blit(screen, (0, 540 * 3))
    pygame.image.save(output_surface, str(output))
    print(output)


if __name__ == "__main__":
    main_capture()
