"""Capture real Commander event feedback through the game renderer."""
import argparse
import logging
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

_data = tempfile.TemporaryDirectory(prefix='cs_commander_capture_', ignore_cleanup_errors=True)
os.environ['CS_DATA_DIR'] = _data.name
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pygame
import main
import pve_system as pve
from combat_tactics import InterruptibleAttack
from combat_test_arena import CombatTestArena
from skilltree_v2 import arsenal


def capture(output):
    game = main.Game()
    arena = CombatTestArena(game)
    game.test_arena = arena
    arena.arsenal_equipment = 'mid'
    arena.commander_enabled = True
    arena.commander_ranks = arsenal.COMMANDER_PRESETS[36]
    arena.commander_champions = 'all'
    arena.selected_kind, arena.selected_id = 'boss', 'dreadmaw_behemoth'
    arena.campaign, arena.stage = 2, 5
    screen = pygame.Surface((960,540)); main.SCREEN = screen
    sheet = pygame.Surface((1920,1620))
    font = pygame.font.Font(None, 24)
    titles = ('K1 · Zielmarkierung', 'K8 · Befehlskette', 'K10 · Schildblock',
              'K6 · EMP-Welle', 'K7 · Unterbrechung', 'K9 · Ausweichkonter')
    with patch.object(pve.SFX, 'play'):
        for panel, title in enumerate(titles):
            arena.reset(); arena.spawn()
            c, boss = arena.combat, arena.combat.boss_ref
            c.enemy_attacks_enabled = c.enemy_movement_enabled = c.main_fire_enabled = False
            boss.x, boss.y = 410, 270
            boss.hp = boss.max_hp = max(100000., boss.max_hp*100)
            for _ in range(90): c.update(1/60, (100,270), [(155,270)])
            k = c.commander_runtime
            if panel in (1,2):
                c._fire_arsenal_salvo((155,270), [boss], 100)
                p = c.projectiles[-1]
                c._arsenal_hit(p,boss,None,boss.x,boss.y,set(),None)
            if panel == 2:
                c.activate_shield_guard(); c._apply_player_damage(30,100,270,source=boss)
            if panel == 3:
                c.projectiles.append(pve.Projectile(180,270,-1,0,20,(255,90,90),5,
                    kind='enemy',interceptable=True))
                c.activate_emp(boss)
                for _ in range(15): c.update(1/60,(100,270),[(155,270)])
            if panel == 4:
                attack = InterruptibleAttack('capture', True, window_start=.2, window_end=.8)
                attack.start(); attack.advance(.3); boss.active_attack = attack
                c.activate_emp(boss)
            if panel == 5:
                c.projectiles.append(pve.Projectile(200,270,-1,0,25,(255,90,90),3,
                    kind='enemy',speed=500,hostile_owner_id=id(boss)))
                c.activate_dodge(1)
                for _ in range(24): c.update(1/60,(100,270),[(155,270)])
            screen.fill((10,15,30))
            game._test_arena_draw_world(c, pygame.Rect(0,0,960,540))
            screen.blit(font.render(title,True,(210,243,255)), (14,12))
            sheet.blit(screen, ((panel%2)*960, (panel//2)*540))
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists() and not args.replace_qa_output: raise FileExistsError(output)
    pygame.image.save(sheet, str(output))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--replace-qa-output', action='store_true')
    args = parser.parse_args()
    try: capture(args.output)
    finally:
        logging.shutdown()
        _data.cleanup()
