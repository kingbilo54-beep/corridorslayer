"""Capture confirmed Logistics events via the actual game renderer."""
import argparse
import logging
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

_data = tempfile.TemporaryDirectory(prefix="cs_logistics_capture_", ignore_cleanup_errors=True)
os.environ["CS_DATA_DIR"] = _data.name
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pygame
import main
import pve_system as pve
from combat_test_arena import CombatTestArena
from skilltree_v2.logistics import LOGISTICS_PRESETS


def capture(output, replace=False):
    game = main.Game()
    arena = CombatTestArena(game)
    game.test_arena = arena
    arena.arsenal_equipment = "mid"
    arena.logistics_enabled = True
    arena.logistics_ranks = LOGISTICS_PRESETS[36]
    arena.selected_kind, arena.selected_id = "boss", "dreadmaw_behemoth"
    arena.campaign, arena.stage = 2, 5
    screen = pygame.Surface((960, 540))
    main.SCREEN = screen
    sheet = pygame.Surface((1920, 1080))
    font = pygame.font.Font(None, 24)
    titles = ("Schrottgewinn", "Konverter im Telegraphen", "Ersatzteilreserve", "Kampfversorgung")
    with patch.object(pve.SFX, "play"):
        for i, title in enumerate(titles):
            arena.reset()
            c, boss = arena.combat, arena.combat.boss_ref
            c.enemy_attacks_enabled = c.enemy_movement_enabled = c.auto_fire_enabled = False
            boss.x, boss.y = 410, 270
            boss.hp = boss.max_hp = max(100000., boss.max_hp*100)
            for _ in range(90):
                c.update(1/60, (100, 270), [(155, 270)])
            l = c.logistics_runtime
            if i == 0:
                # A genuine regular kill is booked through the arena reward hook.
                e = pve.Enemy("Test", 0, 1, 0, 0, 20, "skitter", x=340, y=250)
                c._grant_kill_rewards(e)
                l.effects[-1][3] = .25
            else:
                l.charges = 2 if i == 2 else 3
                c.player_hp = .65*c.max_player_hp
                boss.boss_attack_phase = "telegraph" if i == 1 else "rest"
                c.activate_logistics()
                if i == 2:
                    l.effects[:] = [fx for fx in l.effects if fx[0] == "repair"]
                if i == 3:
                    l.effects[:] = [fx for fx in l.effects if fx[0] == "supply"]
                for fx in l.effects:
                    fx[3] = .18
            screen.fill((10, 15, 30))
            game._test_arena_draw_world(c, pygame.Rect(0, 0, 960, 540))
            screen.blit(font.render(title, True, (255, 222, 130)), (14, 12))
            sheet.blit(screen, ((i % 2)*960, (i // 2)*540))
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists() and not replace:
        raise FileExistsError(output)
    pygame.image.save(sheet, str(output))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--replace-qa-output", action="store_true")
    args = parser.parse_args()
    try:
        capture(args.output, args.replace_qa_output)
    finally:
        logging.shutdown()
        _data.cleanup()
