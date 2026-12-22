"""Capture isolated, live-renderer normal-enemy fights as GIF previews."""
import argparse
import logging
import os
from pathlib import Path
import statistics
import sys
import tempfile
import time
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")


def main_capture():
    parser = argparse.ArgumentParser()
    parser.add_argument("--kind", action="append")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="cs_normal_capture_") as data:
        os.environ["CS_DATA_DIR"] = data
        import pygame
        from PIL import Image
        import main
        import pve_system as pve
        import normal_enemy_combat as normal

        output = ROOT / "artifacts" / "normal_enemy_sequences"
        output.mkdir(parents=True, exist_ok=True)
        try:
            main.SCREEN = pygame.display.set_mode((960, 540))
            main.ui_kit.set_screen(960, 540)
            with mock.patch.object(main, "load_video_any", return_value=[]), \
                    mock.patch.object(main, "load_frame_folder", return_value=[]):
                game = main.Game()
            game.idle_mode = False
            ship = game.movement.get_position(game.fortress.x, game.fortress.y)
            for kind in args.kind or normal.PROFILES:
                if kind not in normal.PROFILES:
                    raise ValueError(f"Unknown enemy: {kind}")
                combat = pve.PvECombat(False)
                combat.spawn_queue = 0
                combat.max_player_hp = combat.player_hp = 100000.
                game.pve = combat
                enemy = pve.Enemy(kind.upper(), 40, 40, 12, 340, 0, kind,
                                  x=600., y=ship[1], attack_cooldown=0.)
                enemy.base_y = enemy.y
                combat.enemies = [enemy]
                frames, timings = [], []
                first_attack = False
                attack_finished = False
                hurt_sent = final_sent = False
                for tick in range(330):
                    if enemy.normal_action and enemy.normal_action.stage == "attack":
                        first_attack = True
                    elif first_attack:
                        attack_finished = True
                    if tick == 30 or (attack_finished and not final_sent):
                        if tick == 30 and not hurt_sent:
                            damage = 8
                            hurt_sent = True
                        elif attack_finished and not final_sent:
                            damage = 100
                            final_sent = True
                        else:
                            damage = 0
                        if damage and enemy in combat.enemies:
                            dx, dy = enemy.x - ship[0], enemy.y - ship[1]
                            dist = (dx * dx + dy * dy) ** .5 or 1.
                            combat.projectiles.append(pve.Projectile(
                                ship[0], ship[1], dx / dist, dy / dist, damage,
                                (90, 235, 255), 3, speed=650., kind="player"))
                    combat.update(1 / 60, ship, [])
                    game.elapsed = tick / 60
                    if tick % 4:
                        continue
                    begin = time.perf_counter()
                    main.SCREEN.fill((12, 15, 25))
                    game._draw_world(combat, 1., 0, 0)
                    timings.append((time.perf_counter() - begin) * 1000)
                    shot = pygame.image.tobytes(main.SCREEN, "RGB")
                    image = Image.frombytes("RGB", (960, 540), shot)
                    frames.append(image.crop((25, 100, 660, 440)))
                    if final_sent and not combat.enemies and not combat.normal_deaths:
                        break
                if not first_attack or combat.enemies:
                    raise RuntimeError(f"Incomplete preview for {kind}")
                palette = frames[0].quantize(colors=192)
                encoded = [im.quantize(palette=palette, dither=Image.Dither.NONE)
                           for im in frames]
                encoded[0].save(output / f"{kind}.gif", save_all=True,
                                append_images=encoded[1:], duration=67, loop=0,
                                disposal=2, optimize=False)
                print(f"{kind}: {len(frames)} frames, renderer median "
                      f"{statistics.median(timings):.2f} ms")
        finally:
            pygame.quit()
            logging.shutdown()


if __name__ == "__main__":
    main_capture()
