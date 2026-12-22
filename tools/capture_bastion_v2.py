"""Render staged, real Bastion events through the game world renderer."""
import argparse
import logging
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

_data = tempfile.TemporaryDirectory(prefix='cs_bastion_capture_', ignore_cleanup_errors=True)
os.environ['CS_DATA_DIR'] = _data.name
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pygame
import main
from combat_test_arena import CombatTestArena
from skilltree_v2 import arsenal


def capture(output):
    game = main.Game()
    arena = CombatTestArena(game)
    game.test_arena = arena
    arena.arsenal_equipment = 'late'
    arena.bastion_enabled = True
    arena.bastion_ranks = arsenal.BASTION_PRESETS[36]
    arena.selected_kind, arena.selected_id = 'boss', 'dreadmaw_behemoth'
    arena.campaign, arena.stage = 2, 5
    screen = pygame.Surface((960,540))
    main.SCREEN = screen
    result = pygame.Surface((960, 540*3))
    font = pygame.font.Font(None, 23)
    for panel, title in enumerate(('Praezisionsblock und Reflexion', 'Notbarriere nach Treffer', 'Schildnova gegen Einzelziel')):
        arena.reset(); arena.spawn()
        c, boss = arena.combat, arena.combat.boss_ref
        c.enemy_attacks_enabled = False
        c.enemy_movement_enabled = False
        c.main_fire_enabled = False
        boss.x = main.pve_sys.BOSS_HOLD_X.get(boss.enemy_type, 400)
        boss.hp = boss.max_hp = max(100000., boss.max_hp*100)
        center = game.movement.get_position(game.fortress.x, game.fortress.y)
        with patch.object(main.pve_sys.SFX, 'play'):
            for _ in range(90): c.update(1/60, center, [(155,270)])
            if panel == 0:
                c.activate_shield_guard()
                c._apply_player_damage(.25*c.max_player_hp, *center, source=boss)
            elif panel == 1:
                dr = min(.60, c.mod('dr_pct', 0.) + c.bastion_runtime.stats.reduction_bonus)
                c._apply_player_damage(.72*c.max_player_hp/(1-dr), *center, source=boss)
            else:
                c.activate_shield_guard()
                c._apply_player_damage(.40*c.max_player_hp, *center, source=boss)
                c.activate_bastion_discharge(boss)
        screen.fill((10,15,30))
        game._test_arena_draw_world(c, pygame.Rect(0,0,960,540))
        screen.blit(font.render(title, True, (210,243,255)), (14,12))
        result.blit(screen,(0,panel*540))
    output.parent.mkdir(parents=True, exist_ok=True)
    pygame.image.save(result,str(output))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', type=Path, required=True)
    p.add_argument('--replace-qa-output', action='store_true')
    args = p.parse_args()
    if args.output.exists() and not args.replace_qa_output: raise FileExistsError(args.output)
    try:
        capture(args.output)
        print(args.output)
    finally:
        logging.shutdown(); _data.cleanup()
