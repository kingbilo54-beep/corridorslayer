"""Headless full combat rendering benchmark and visual contact sheets."""
import argparse
import csv
import ctypes
import gc
import logging
import os
from pathlib import Path
import random
import statistics
import sys
import tempfile
import time
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")


def working_set():
    if sys.platform == "win32":
        from ctypes import wintypes
        class Counters(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD)] + [
                (name, ctypes.c_size_t) for name in ("peak_ws", "ws", "peak_paged", "paged",
                "peak_nonpaged", "nonpaged", "pagefile", "peak_pagefile")]
        counters = Counters()
        counters.cb = ctypes.sizeof(counters)
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        ok = ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(kernel.GetCurrentProcess()),
                                                       ctypes.byref(counters), counters.cb)
        return counters.ws if ok else 0
    try:
        import resource
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)
    except ImportError:
        return 0


def percentile(values, fraction):
    values = sorted(values)
    return values[min(len(values) - 1, round((len(values) - 1) * fraction))]


def combat_scene(pve, sector, stage, center):
    combat = pve.PvECombat(False, campaign_id=sector, stage_id=stage, ship_level=15)
    combat._spawn_single_enemy()
    combat.spawn_queue = 0
    boss = combat.boss_ref
    if boss:
        boss.x = pve.BOSS_HOLD_X.get(boss.enemy_type, 400)
        boss.y = boss.base_y = 270
    extras = pve.PvECombat(False, campaign_id=sector, stage_id=1, ship_level=15)
    for i in range(4):
        extras._spawn_single_enemy()
        enemy = extras.enemies[-1]
        enemy.x = 390 + i * 75
        enemy.y = enemy.base_y = 150 + i * 65
        combat.enemies.append(enemy)
    combat.max_player_hp = combat.player_hp = 1e7
    for _ in range(75):
        combat.update(1 / 30, center, [(center[0] + 30, center[1])])
    return combat


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="artifacts/campaign_background_review")
    parser.add_argument("--frames", type=int, default=15)
    args = parser.parse_args()
    output = ROOT / args.out
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cs_bg_benchmark_") as data:
        os.environ["CS_DATA_DIR"] = data
        import pygame
        from PIL import Image, ImageDraw
        import main as game_module
        import pve_system as pve
        import ui_kit
        rows, sheets = [], {chapter: [] for chapter in range(1, 4)}
        random.seed(821)
        try:
            for width, height in ((960, 540), (1280, 720)):
                screen = pygame.display.set_mode((width, height))
                game_module.SCREEN = screen
                ui_kit.set_screen(width, height)
                if width == 960:
                    with mock.patch.object(game_module, "load_video_any", return_value=[]), \
                         mock.patch.object(game_module, "load_frame_folder", return_value=[]), \
                         mock.patch.object(game_module.AnimatedGifBackground, "load",
                                           return_value=SimpleNamespace(frames=[])):
                        game = game_module.Game()
                    game.idle_mode = False
                game.state = game.PLAYING
                center = game.movement.get_position(game.fortress.x, game.fortress.y)
                for sector in range(1, 16):
                    for chapter in range(1, 4):
                        stage = chapter * 5
                        game.pve = combat_scene(pve, sector, stage, center)
                        game.elapsed += 1
                        game.campaign_backgrounds.held_frames = 0
                        memory_start = working_set()
                        frames, backgrounds, opens = [], [], []
                        original = game._draw_campaign_background
                        def measured(*a, **kw):
                            t = time.perf_counter()
                            result = original(*a, **kw)
                            backgrounds.append((time.perf_counter() - t) * 1000)
                            return result
                        with mock.patch.object(game, "_draw_campaign_background", side_effect=measured):
                            for frame in range(args.frames):
                                started = time.perf_counter()
                                game.elapsed += 1 / 30
                                game.pve.update(1 / 30, center, [(center[0] + 30, center[1])])
                                game.fx.update(1 / 30, game.pve, center)
                                game.draw_playing()
                                pygame.display.flip()
                                frames.append((time.perf_counter() - started) * 1000)
                                if frame == 0:
                                    opens.append(game.campaign_backgrounds.last_open_ms)
                                if width == 960 and frame == args.frames - 1:
                                    rgb = pygame.image.tobytes(screen, "RGB")
                                    shot = Image.frombytes("RGB", (width, height), rgb)
                                    sheets[chapter].append((sector, shot.resize((320, 180))))
                                    if (sector, chapter) == (1, 1):
                                        shot.save(output / "combat_960.png")
                                time.sleep(max(0, 1 / 30 - (time.perf_counter() - started)))
                        playback = game.campaign_backgrounds.playback
                        if playback is None:
                            raise RuntimeError(f"Static fallback at {sector}/{chapter}")
                        rows.append(dict(width=width, height=height, sector=sector, chapter=chapter,
                            frames=len(frames), frame_median_ms=round(statistics.median(frames), 2),
                            frame_p95_ms=round(percentile(frames, .95), 2),
                            background_median_ms=round(statistics.median(backgrounds[1:] or backgrounds), 2),
                            background_p95_ms=round(percentile(backgrounds[1:] or backgrounds, .95), 2),
                            open_ms=round(opens[0], 2), rss_start_mib=round(memory_start / 2**20, 1),
                            rss_end_mib=round(working_set() / 2**20, 1),
                            cache_peak_mib=round(playback.peak_bytes / 2**20, 1),
                            held_frames=game.campaign_backgrounds.held_frames,
                            enemies=len(game.pve.enemies), projectiles=len(game.pve.projectiles)))
                game.campaign_backgrounds.close()
                gc.collect()
            for chapter, shots in sheets.items():
                sheet = Image.new("RGB", (1600, 3 * 204), "#10131c")
                draw = ImageDraw.Draw(sheet)
                for i, (sector, shot) in enumerate(shots):
                    x, y = (i % 5) * 320, (i // 5) * 204
                    sheet.paste(shot, (x, y))
                    draw.text((x + 8, y + 183), f"Sector {sector:02d} / Chapter {chapter}", fill="white")
                sheet.save(output / f"chapter_{chapter}.png")
            with (output / "benchmark.csv").open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
            cycles = []
            for width, height in ((960, 540), (1280, 720)):
                for cycle in range(1, 4):
                    for sector in range(1, 16):
                        game.elapsed += 1
                        game._campaign_background(sector, 1, (width, height))
                        time.sleep(.05)
                    game.campaign_backgrounds.close()
                    gc.collect()
                    cycles.append(dict(width=width, height=height, cycle=cycle,
                                       working_set_mib=round(working_set() / 2**20, 1)))
            with (output / "memory_cycles.csv").open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=cycles[0].keys())
                writer.writeheader()
                writer.writerows(cycles)
            print(f"{len(rows)} combat scenarios written to {output}")
        finally:
            if "game" in locals():
                game.campaign_backgrounds.close()
            pygame.quit()
            logging.shutdown()


if __name__ == "__main__":
    main()
