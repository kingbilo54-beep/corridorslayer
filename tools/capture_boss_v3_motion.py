"""Render isolated V3 boss locomotion previews using the real combat renderer."""
import argparse
import hashlib
import json
import logging
import os
from pathlib import Path
import random
import statistics
import sys
import tempfile
import time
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
    with tempfile.TemporaryDirectory(prefix="cs_boss_motion_", ignore_cleanup_errors=True) as data:
        os.environ["CS_DATA_DIR"] = data
        import pygame
        from PIL import Image, ImageDraw
        import main
        import pve_system as pve
        import boss_v3_art as art
        import boss_v3_motion as motion

        out = ROOT / "artifacts" / "boss_v3_motion_v2"
        out.mkdir(parents=True, exist_ok=True)
        pygame.init()
        main.SCREEN = pygame.display.set_mode((960, 540))
        main.ui_kit.set_screen(960, 540)
        with patch.object(main, "load_video_any", return_value=[]), \
             patch.object(main, "load_frame_folder", return_value=[]):
            game = main.Game()
        game.idle_mode = False
        ship = game.movement.get_position(game.fortress.x, game.fortress.y)
        speeds = {"dragon": 30, "interceptor": 24, "brute": 26,
                  "astral_centaur": 34, "colossal_armadillo": 22,
                  "corrupted_gryphon": 40, "dreadmaw_behemoth": 24,
                  "obsidian_mantis": 37, "primordial_serpent": 29,
                  "shadow_weave": 35, "spire_walker": 21, "void_lurker": 29}
        results = {}
        try:
            for kind in args.boss or art._index():
                panels, info = [], {}
                manifest = art.manifest(kind)
                for phase in (1, 2):
                    key = f"phase{phase}/locomotion"
                    width = main.BOSS_VISIBLE_W.get(kind, main.ENEMY_IMG_W.get(kind, 70))
                    source = art.body_frames(kind, key, width)
                    art.locomotion_frames(kind, key, width)
                    random.seed(1901)
                    combat = pve.PvECombat(False)
                    combat.spawn_queue = 0
                    combat.spawn_timer = 1e6
                    combat.main_fire_enabled = False
                    combat.enemy_attacks_enabled = False
                    game.pve = combat
                    legacy = kind in ("dragon", "brute", "interceptor")
                    enemy = pve.Enemy(kind, 1e7, 1e7, 1, speeds[kind], 0, kind,
                        x=900., y=270., is_boss=True, boss_phase=1 if legacy else phase,
                        enraged=phase == 2, boss_sequence_wait=1e6, boss_cd=1e6,
                        atk_cd=1e6, spire_attack_cooldown=1e6, spire_secondary_cooldown=1e6)
                    enemy.base_y = enemy.y
                    combat.enemies = [enemy]
                    frames, render_ms, indices = [], [], set()
                    start_x = enemy.x
                    prev_phase = prev_clock = cycles = legacy_seconds = 0.
                    scale = min(1.5, 270. / width)
                    ox, oy = 600 - 790 * scale, 260 - 270 * scale
                    for tick in range(300):
                        combat.update(1 / 60, ship, [])
                        current_phase = motion.phase(enemy)
                        delta = (current_phase - prev_phase + .5) % 1. - .5
                        cycles += abs(delta)
                        prev_phase = current_phase
                        clock = float(getattr(enemy, "boss_locomotion_elapsed", 0.))
                        legacy_seconds += max(0., clock - prev_clock)
                        prev_clock = clock
                        game.elapsed = tick / 60
                        if tick % 4:
                            continue
                        before = time.perf_counter()
                        # Follow the boss in the review camera so the full body
                        # stays visible throughout the real movement update.
                        ox, oy = 600 - enemy.x * scale, 260 - enemy.y * scale
                        main.SCREEN.fill((14, 18, 27))
                        for gx in range(0, 960, 32):
                            pygame.draw.line(main.SCREEN, (22, 28, 38), (gx, 0), (gx, 540))
                        for gy in range(0, 540, 32):
                            pygame.draw.line(main.SCREEN, (22, 28, 38), (0, gy), (960, gy))
                        game._draw_world(combat, scale, ox, oy)
                        render_ms.append((time.perf_counter() - before) * 1000)
                        indices.add(getattr(enemy, "anim_frame_index", -1))
                        crop = main.SCREEN.subsurface((290, 80, 620, 360))
                        image = Image.frombytes("RGB", crop.get_size(), pygame.image.tobytes(crop, "RGB"))
                        frames.append((image, enemy.x, motion.phase(enemy)))
                    panels.append(frames)
                    clip = manifest["clips"][key]
                    info[str(phase)] = {"source_frames": len(source),
                        "reference_preview_frame_ms": clip["preview_frame_ms"],
                        "reference_edge_flags": clip.get("edge_flags", []),
                        "unique_source_frames": len({hashlib.sha256(
                            pygame.image.tobytes(f, "RGBA")).digest() for f in source}),
                        "previous_clock_cycles_s": round(legacy_seconds * 1000 /
                            (clip["preview_frame_ms"] * clip["frame_count"] * 5), 3),
                        "new_cycles_s": round(cycles / 5, 3),
                        "nominal_speed_px_s": speeds[kind],
                        "mean_horizontal_speed_px_s": round(abs(enemy.x - start_x) / 5, 2),
                        "profile": motion.PROFILES[kind].kind,
                        "travel_px": round(abs(enemy.x - start_x), 2),
                        "rendered_indices": len(indices),
                        "median_render_ms": round(statistics.median(render_ms), 2)}
                images = []
                for a, b in zip(*panels):
                    canvas = Image.new("RGB", (1240, 390), (14, 18, 27))
                    canvas.paste(a[0], (0, 30)); canvas.paste(b[0], (620, 30))
                    d = ImageDraw.Draw(canvas)
                    d.text((12, 8), f"{kind} | Phase 1 | x={a[1]:.0f} | cycle={a[2]:.2f}", fill="white")
                    d.text((632, 8), f"{kind} | Phase 2 | x={b[1]:.0f} | cycle={b[2]:.2f}", fill="white")
                    images.append(canvas)
                palette = images[0].quantize(colors=256)
                indexed = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in images]
                indexed[0].save(out / f"{kind}.gif", save_all=True, append_images=indexed[1:],
                    duration=70, loop=0, disposal=2, optimize=False)
                results[kind] = info
                print(kind, info, flush=True)
            (out / "measurements.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        finally:
            pygame.quit()
            logging.shutdown()


if __name__ == "__main__":
    main_capture()
