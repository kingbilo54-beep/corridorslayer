"""Capture opt-in fleet effects through the actual game renderer."""
import argparse
import logging
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

_data = tempfile.TemporaryDirectory(prefix="cs_fleet_capture_", ignore_cleanup_errors=True)
os.environ["CS_DATA_DIR"] = _data.name
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame
import main
from combat_test_arena import CombatTestArena
from skilltree_v2 import arsenal


def capture(output):
    game = main.Game()
    arena = CombatTestArena(game)
    game.test_arena = arena
    arena.profile = "custom"
    arena.drone_enabled = True
    screen = pygame.Surface((960, 540))
    main.SCREEN = screen
    result = pygame.Surface((960, 540 * 4))
    font = pygame.font.Font(None, 23)
    cases = (("Leihdrohne · Hangar 1", "early", {"D1": 1}, False, False),
             ("Fächer · Abfangen", "late", arsenal.DRONE_PRESETS[36], False, False),
             ("Keil · Staffelschlag", "late", arsenal.DRONE_PRESETS[36], True, True),
             ("Arsenal + Drohnenkommando", "mid", arsenal.DRONE_PRESETS[36], True, False))
    for panel, (title, profile, ranks, wedge, strike) in enumerate(cases):
        arena.arsenal_equipment = profile
        arena.arsenal_enabled = panel == 3
        arena.arsenal_ranks = arsenal.PRESETS[36] if panel == 3 else {}
        arena.drone_ranks = ranks
        arena.selected_kind, arena.selected_id = "boss", "dreadmaw_behemoth"
        arena.campaign, arena.stage = 2, 5
        arena.reset()
        arena.spawn()
        c = arena.combat
        c.enemy_attacks_enabled = False
        c.enemy_movement_enabled = False
        boss = c.boss_ref
        boss.x = main.pve_sys.BOSS_HOLD_X.get(boss.enemy_type, 400)
        # Keep the QA target alive through the staged capture.
        boss.hp = boss.max_hp = max(100000., boss.max_hp * 100)
        c.main_fire_enabled = panel == 3
        center = game.movement.get_position(game.fortress.x, game.fortress.y)
        if wedge:
            c.toggle_fleet_formation()
        if panel == 3:
            c.activate_overdrive()
        with patch.object(main.pve_sys.SFX, "play"):
            for frame in range(600):
                if panel == 1 and frame == 160:
                    c.projectiles.append(main.pve_sys.Projectile(center[0]+125, center[1], -1, 0,
                        20, (255, 70, 90), 4, speed=220, kind="enemy", interceptable=True))
                poses = game._weapon_mount_poses(c, center, 0)
                game._weapon_runtime_mounts = poses
                c.update(1/60, center, [p["muzzle_world"] for p in poses])
                f = c.drone_runtime
                if strike and f.metrics["strike_triggers"] and any(x.kind == "strike" for x in f.effects):
                    break
                if panel == 1 and f.metrics["intercepts"]:
                    break
                if panel in (0, 3) and frame >= 180:
                    break
        screen.fill((10, 15, 30))
        game._test_arena_draw_world(c, pygame.Rect(0, 0, 960, 540))
        screen.blit(font.render(title, True, (210, 243, 255)), (14, 12))
        result.blit(screen, (0, panel * 540))
    output.parent.mkdir(parents=True, exist_ok=True)
    pygame.image.save(result, str(output))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--replace-qa-output", action="store_true")
    args = parser.parse_args()
    if args.output.exists() and not args.replace_qa_output:
        raise FileExistsError(args.output)
    try:
        capture(args.output)
        print(args.output)
    finally:
        logging.shutdown()
        _data.cleanup()
