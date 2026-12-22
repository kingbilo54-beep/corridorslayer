"""Headless update and sprite-cache measurements with disposable combat data."""
import ctypes
import gc
import os
from pathlib import Path
import statistics
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")


def working_set():
    if sys.platform != "win32":
        return None
    from ctypes import wintypes

    class Counters(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD)] + [
            (name, ctypes.c_size_t) for name in (
                "peak_ws", "ws", "peak_paged", "paged", "peak_nonpaged",
                "nonpaged", "pagefile", "peak_pagefile")]

    counters = Counters()
    counters.cb = ctypes.sizeof(counters)
    current = ctypes.windll.kernel32.GetCurrentProcess
    current.restype = wintypes.HANDLE
    query = ctypes.windll.psapi.GetProcessMemoryInfo
    query.argtypes = (wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD)
    if query(current(), ctypes.byref(counters), counters.cb):
        return round(counters.ws / 1024 / 1024, 1)
    return None


def main():
    with tempfile.TemporaryDirectory(prefix="cs_normal_bench_") as data:
        os.environ["CS_DATA_DIR"] = data
        import normal_enemy_assets as art
        import normal_enemy_combat as normal
        import pve_system as pve

        before = working_set()
        surfaces = 0
        for kind, profile in normal.PROFILES.items():
            states = ["idle", "move", "attack", "hurt", "death"]
            if profile.projectile:
                states += ["fx_projectile", "fx_impact"]
            for state in states:
                surfaces += sum(f.get_pitch() * f.get_height() for f in art.clip(kind, state))
        gc.collect()
        print(f"64 clips: {surfaces / 1024**2:.1f} MiB surfaces, "
              f"working set {before} -> {working_set()} MiB")
        for count in (12, 60, 120):
            combat = pve.PvECombat(False)
            combat.spawn_queue = 0
            combat.max_player_hp = combat.player_hp = 1e9
            kinds = tuple(normal.PROFILES)
            for i in range(count):
                enemy = pve.Enemy(str(i), 1e6, 1e6, 10, 65, 0,
                                  kinds[i % len(kinds)], x=400 + i % 12 * 20,
                                  y=100 + i % 9 * 40, attack_cooldown=0)
                enemy.base_y = enemy.y
                combat.enemies.append(enemy)
            samples = []
            for _ in range(240):
                start = time.perf_counter()
                combat.update(1 / 60, (100, 270), [])
                samples.append((time.perf_counter() - start) * 1000)
            samples.sort()
            print(f"{count} enemies: update median {statistics.median(samples):.2f} ms, "
                  f"p95 {samples[227]:.2f} ms, projectiles {len(combat.projectiles)}, "
                  f"working set {working_set()} MiB")


if __name__ == "__main__":
    main()
