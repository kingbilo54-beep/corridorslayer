"""Measure the live Pygame champion view with disposable profile data."""
import ctypes
import os
import statistics
import tempfile
import time


def working_set():
    if os.name != "nt":
        return None
    from ctypes import wintypes
    class Counters(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD)] + [
            (name, ctypes.c_size_t) for name in (
                "peak", "current", "peak_paged", "paged", "peak_nonpaged",
                "nonpaged", "pagefile", "peak_pagefile")]
    data = Counters()
    data.cb = ctypes.sizeof(data)
    kernel = ctypes.windll.kernel32
    kernel.GetCurrentProcess.restype = ctypes.c_void_p
    psapi = ctypes.windll.psapi
    psapi.GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD]
    if not psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(), ctypes.byref(data), data.cb):
        return None
    return {"working_set_mib": round(data.current / 1048576, 2),
            "peak_working_set_mib": round(data.peak / 1048576, 2)}


def main():
    with tempfile.TemporaryDirectory(prefix="cs_chm_bench_", ignore_cleanup_errors=True) as temp:
        os.environ.update(CS_DATA_DIR=temp, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy",
                          PYGAME_HIDE_SUPPORT_PROMPT="1")
        import json
        import pygame
        import main as app
        import rpg_config
        from champion_presentation import CACHE
        from tests.test_arsenal_v2 import enemy
        start = time.perf_counter()
        game = app.Game()
        game.idle_mode = False
        game.state = game.PLAYING
        game._prev_state, game._fade = game.PLAYING, 0.
        game.pve.enemies = [enemy(350, 270)]
        game.pve._dodge_base_center = (100., 270.)
        keys = ("ingenieur", "lyra", "nova")
        game.pve.champ_skills = [dict(rpg_config.CHAMPION_SKILLS[k], key=k) for k in keys]
        game.pve.champ_cd = [0.] * 3
        for i in range(3):
            game.pve.activate_champ_skill(i)
        game.pve.advance_champion_actions(2.5)
        CACHE.clear()
        before = working_set()
        cold = time.perf_counter()
        game.draw()
        cold_ms = (time.perf_counter()-cold)*1000
        samples = []
        for _ in range(120):
            start_frame = time.perf_counter()
            game.pve.advance_champion_actions(1/60)
            game.draw()
            samples.append((time.perf_counter()-start_frame)*1000)
        samples.sort()
        result = {"view": pygame.display.get_surface().get_size(), "frames": len(samples),
                  "cold_draw_ms": round(cold_ms, 2),
                  "median_update_draw_ms": round(statistics.median(samples), 2),
                  "p95_update_draw_ms": round(samples[int(.95*(len(samples)-1))], 2),
                  "cache_mib": round(CACHE.bytes/1048576, 2),
                  "memory_before": before, "memory_after": working_set(),
                  "startup_and_run_s": round(time.perf_counter()-start, 2)}
        from champion_presentation import draw_ceremony
        CACHE.clear()
        surface = pygame.Surface((960, 540))
        rewards = [{"key": "lyra", "new": True}]
        lookup = lambda key: {"name": key.upper(), "rarity": "E"}
        start_ceremony = time.perf_counter()
        draw_ceremony(surface, 0., 0., rewards, lookup)
        ceremony_cold = (time.perf_counter()-start_ceremony)*1000
        ceremony_samples = []
        for i in range(60):
            start_frame = time.perf_counter()
            draw_ceremony(surface, i/59, i/8, rewards, lookup)
            ceremony_samples.append((time.perf_counter()-start_frame)*1000)
        ceremony_samples.sort()
        result["ceremony"] = {
            "cold_ms": round(ceremony_cold, 2),
            "median_ms": round(statistics.median(ceremony_samples), 2),
            "p95_ms": round(ceremony_samples[int(.95*(len(ceremony_samples)-1))], 2),
            "cache_mib": round(CACHE.bytes/1048576, 2),
            "memory_after": working_set()}
        print(json.dumps(result, indent=2))
        pygame.quit()
        import logging
        logging.shutdown()


if __name__ == "__main__":
    main()
