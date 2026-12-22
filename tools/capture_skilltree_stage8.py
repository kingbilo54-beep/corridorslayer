"""Headless captures from the real arena and game renderer, using temporary data."""
import argparse
import logging
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch


def capture(output, replace=False):
    with tempfile.TemporaryDirectory(prefix="cs_stage8_capture_", ignore_cleanup_errors=True) as data:
        os.environ["CS_DATA_DIR"] = data
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
        os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        import pygame
        import main
        import pve_system as pve
        import ui_kit
        from combat_test_arena import CombatTestArena, representative_encounter
        from skilltree_v2 import arsenal
        from skilltree_v2.arena_editor import ArenaBuildEditor
        from skilltree_v2.arena_view import ArenaSkillView

        pygame.font.init()
        ui_kit.set_screen(960, 540)
        game = main.Game()
        arena = game.test_arena = CombatTestArena(game)
        game.state = game.TEST_ARENA
        output.mkdir(parents=True, exist_ok=True)
        names = ("01_frueh_960x540.png", "02_abschluss_640x360.png",
                 "03_gemischt_360x640.png", "04_kampf_bosswarnung_960x540.png",
                 "05_aktive_abschlussfaehigkeit_960x540.png")
        if not replace and any((output / name).exists() for name in names):
            raise FileExistsError("Capture output already exists")

        mixed = dict(arsenal.PRESETS[36])
        mixed.update(arsenal.DRONE_PRESETS[36])
        for sid in ("B1",)*3 + ("B2",)*3 + ("B3",)*2 + ("B4",)*2 + ("B5",)*2 + ("B6",):
            mixed[sid] = mixed.get(sid, 0) + 1
        with patch.object(pve.SFX, "play"):
            for name, size, ranks, tree, selected in (
                (names[0], (960, 540), {"A1": 1, "A2": 1}, "Arsenal", "A4"),
                (names[1], (640, 360), arsenal.PRESETS[36], "Arsenal", "A10"),
                (names[2], (360, 640), mixed, "Bastion", "B4"),
            ):
                editor = ArenaBuildEditor(ranks)
                editor.select_tree(tree)
                editor.select(selected)
                arena.skill_view = ArenaSkillView(editor)
                surface = pygame.Surface(size)
                with patch.object(main, "SCREEN", surface):
                    game.draw_test_arena()
                pygame.image.save(surface, str(output / name))

            arena.skill_view = ArenaSkillView(ArenaBuildEditor(mixed))
            arena._apply_skill_editor()
            arena.skill_view = None
            arena.selected_kind, arena.selected_id = "boss", "spire_walker"
            arena.campaign, arena.stage = representative_encounter("spire_walker")
            arena.reset()
            combat, boss = arena.combat, arena.combat.boss_ref
            boss.x, boss.y = 400., 270.
            combat.enemy_movement_enabled = False
            combat.enemy_attacks_enabled = True
            # Start the normal Spire charge on its next simulation step.
            boss.spire_attack_cooldown = 0.
            boss.spire_extra_due = False
            for _ in range(90):
                combat.update(1/60, (100, 270), [(155, 270)])
                if boss.spire_state == "charging" and boss.active_attack and boss.active_attack.elapsed >= .3:
                    break
            assert boss.spire_state == "charging" and boss.active_attack is not None
            surface = pygame.Surface((960, 540))
            with patch.object(main, "SCREEN", surface):
                game._draw_campaign_background(surface, arena.campaign, arena.stage, surface.get_size(), (0, 0))
                game._test_arena_draw_world(combat, surface.get_rect())
            pygame.image.save(surface, str(output / names[3]))
            arena.skill_view = ArenaSkillView(ArenaBuildEditor(arsenal.PRESETS[36]))
            arena._apply_skill_editor()
            arena.skill_view = None
            combat = arena.combat
            combat.enemy_attacks_enabled = False
            assert combat.activate_overdrive(), "A10 must activate in the rendered encounter"
            for _ in range(6):
                combat.update(1/60, (100, 270), [(155, 270)])
            assert combat.arsenal_runtime.active_left > 0
            surface = pygame.Surface((960, 540))
            with patch.object(main, "SCREEN", surface):
                game._draw_campaign_background(surface, arena.campaign, arena.stage, surface.get_size(), (0, 0))
                game._test_arena_draw_world(combat, surface.get_rect())
            pygame.image.save(surface, str(output / names[4]))
            print("Boss phase:", boss.boss_attack_phase, boss.spire_state, "assets:", len(names))
        logging.shutdown()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--replace-qa-output", action="store_true")
    args = parser.parse_args()
    capture(args.output, args.replace_qa_output)
