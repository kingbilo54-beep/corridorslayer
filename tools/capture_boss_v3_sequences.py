"""Render every registered body clip through the combat renderer for review.

The review explicitly selects each clip and frame. Movement behavior is also
captured separately by capture_boss_v3_motion.py through the PvE update loop.
"""
import argparse
import os
from pathlib import Path
import random
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")


def main_capture():
    parser = argparse.ArgumentParser()
    parser.add_argument("--boss", action="append")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="cs_v3_review_", ignore_cleanup_errors=True) as data:
        os.environ["CS_DATA_DIR"] = data
        import pygame
        from PIL import Image, ImageDraw
        import main
        import pve_system as pve
        import boss_v3_art as art

        out = ROOT / "artifacts" / "boss_v3_sequences"
        out.mkdir(parents=True, exist_ok=True)
        pygame.init()
        main.SCREEN = pygame.display.set_mode((960, 540))
        main.ui_kit.set_screen(960, 540)
        with patch.object(main, "load_video_any", return_value=[]), \
             patch.object(main, "load_frame_folder", return_value=[]):
            game = main.Game()
        try:
            for boss in args.boss or art._index():
                random.seed(1901)
                combat = pve.PvECombat(False)
                combat.spawn_queue = 0
                combat.spawn_timer = 1e6
                combat.main_fire_enabled = False
                combat.enemy_attacks_enabled = False
                game.pve = combat
                enemy = pve.Enemy(boss, 1e7, 1e7, 1, 0, 0, boss,
                                  x=760., y=270., is_boss=True)
                enemy.base_y = enemy.y
                combat.enemies = [enemy]
                clips = art.manifest(boss)["clips"]
                order = ([k for k in clips if k.startswith("phase1/")] +
                         [k for k in clips if k.startswith("transition/")] +
                         [k for k in clips if k.startswith("phase2/")])
                frames = []
                choice = [None]
                width = main.BOSS_VISIBLE_W.get(boss, main.ENEMY_IMG_W.get(boss, 70))
                scale = min(1.5, 245. / width)
                ox, oy = 320 - enemy.x * scale, 210 - enemy.y * scale
                with patch.object(art, "selection", side_effect=lambda e: choice[0]):
                    for key in order:
                        _, clip = art._body_clip(boss, key)
                        count = clip["frame_count"]
                        for i in range(count):
                            choice[0] = (key, (i + .01) / count, False)
                            # Each sample is a separate pose review. Advance the
                            # renderer clock so a previous clip blend cannot freeze it.
                            combat.combat_time += .21
                            main.SCREEN.fill((14, 18, 27))
                            game._draw_world(combat, scale, ox, oy)
                            crop = main.SCREEN.subsurface((0, 0, 640, 420))
                            im = Image.frombytes("RGB", crop.get_size(), pygame.image.tobytes(crop, "RGB"))
                            d = ImageDraw.Draw(im)
                            d.rectangle((0, 0, 640, 26), fill=(14, 18, 27))
                            d.text((10, 7), f"{boss} | {key} | {i+1}/{count}", fill="white")
                            frames.append(im)
                palette = frames[0].quantize(colors=256)
                indexed = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
                indexed[0].save(out / f"{boss}.gif", save_all=True, append_images=indexed[1:],
                    duration=180, loop=0, disposal=2, optimize=False)
                print(boss, len(frames), flush=True)
        finally:
            pygame.quit()


if __name__ == "__main__":
    main_capture()
