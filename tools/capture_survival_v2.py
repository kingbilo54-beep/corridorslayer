"""Capture actual Survival events through the game renderer in an isolated arena."""
import argparse
import logging
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

_data = tempfile.TemporaryDirectory(prefix="cs_survival_capture_", ignore_cleanup_errors=True)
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
    arena.arsenal_equipment = "late"
    arena.arsenal_enabled = arena.survival_enabled = True
    arena.arsenal_ranks = arsenal.PRESETS[36]
    arena.survival_ranks = arsenal.SURVIVAL_PRESETS[36]
    arena.selected_kind, arena.selected_id = "boss", "dreadmaw_behemoth"
    arena.campaign, arena.stage = 2, 5
    screen = pygame.Surface((960, 540))
    main.SCREEN = screen
    result = pygame.Surface((960, 540 * 5))
    font = pygame.font.Font(None, 23)
    center = game.movement.get_position(game.fortress.x, game.fortress.y)
    titles = ("Triage · Wartungsdrohne", "Lebensentzug · direkter Haupttreffer",
              "Reparaturbrücke und Umkehrimpuls", "Notfallrettung", "Gespeicherte Überschussenergie")
    with patch.object(main.pve_sys.SFX, "play"):
        for panel, title in enumerate(titles):
            arena.survival_ranks = ({"U1": 3, "U2": 3, "U5": 2} if panel == 0
                                    else arsenal.SURVIVAL_PRESETS[36])
            arena.reset()
            arena.spawn()
            c, boss = arena.combat, arena.combat.boss_ref
            c.enemy_attacks_enabled = c.enemy_movement_enabled = c.main_fire_enabled = False
            boss.x = main.pve_sys.BOSS_HOLD_X.get(boss.enemy_type, 400)
            boss.hp = boss.max_hp = max(100000., boss.max_hp * 100)
            c.player_hp = (.2 if panel in (0, 1) else .8) * c.max_player_hp
            if panel == 2:
                c.activate_repair_cell()
            if panel in (0, 2):
                for _ in range(240):
                    c.update(1/60, center, [(155, 270)])
            else:
                for _ in range(60):
                    c.update(1/60, center, [(155, 270)])
                if panel == 1:
                    c._fire_arsenal_salvo((155, 270), [boss], 100)
                    shot = next(p for p in reversed(c.projectiles)
                                if p.arsenal_salvo is not None and p.arsenal_lane == 0)
                    c._arsenal_hit(shot, boss, None, boss.x, boss.y, set(), None)
                elif panel == 3:
                    c._apply_player_damage(2*c.max_player_hp, *center, source=boss)
                    for _ in range(10):
                        c.update(1/60, center, [(155, 270)])
                else:
                    c.activate_repair_cell()
            expected = ("triage", "leech", "pulse", "rescue", "overflow")[panel]
            assert any(fx[0] == expected for fx in c.survival_runtime.effects), expected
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
