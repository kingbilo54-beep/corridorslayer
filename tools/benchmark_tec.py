"""Desktop-only repeatable measurements, with temporary saves and dummy SDL."""
import json
import os
from pathlib import Path
import statistics
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.benchmark_champion_runtime import working_set


def run():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        os.environ.update(CS_DATA_DIR=temp, SDL_AUDIODRIVER="dummy", SDL_VIDEODRIVER="dummy")
        start = time.perf_counter()
        import main
        import pygame
        import boss_v3_art
        import champion_presentation
        from champion_v2 import RARITY
        game = main.Game()
        game.draw()
        result = {"first_frame_ms": round(1000*(time.perf_counter()-start), 1),
                  "startup": working_set()}
        game._fire("skip")
        game._fire("slot_new")
        game._fire("slot_choose_1")
        game._fire("menu_help")
        game._fire("tutorial_close")
        game.prefs["reduce_motion"] = False
        game.radio.enabled = True
        game.radio.dynamic = True
        game.radio.host = False
        game.radio.error = ""
        main.SFX.muted = False
        game.draw()
        result["menu"] = working_set()
        for size in ((960, 540), (1280, 720)):
            pygame.display.set_mode(size)
            game.state = game.STAGES
            game.selected_sector = 1
            game._try_enter_stage(1)
            game.pve.campaign_id = 15
            game.pve.stage_id = 15
            game.pve.spawn_queue = 0
            game.pve._spawn_single_enemy()
            game.pve.boss_ref.x = 400
            game.pve.enemy_attacks_enabled = False
            game.pve.main_fire_enabled = False
            game.pve.boss_ref.hp = game.pve.boss_ref.max_hp
            game.pve.boss_ref.speed = 0
            game.draw()
            durations = []
            for frame in range(120):
                start = time.perf_counter()
                game.elapsed += 1/60
                game.update(1/60)
                game.draw()
                durations.append((time.perf_counter()-start)*1000)
                time.sleep(max(0, 1/60-(time.perf_counter()-start)))
            result[str(size)] = {"median_ms": round(statistics.median(durations), 3),
                                 "p95_ms": round(sorted(durations)[113], 3),
                                 "max_ms": round(max(durations), 3),
                                 "ram": working_set(), "audio_blocks": game.radio.blocks}
        for boss in boss_v3_art._index():
            for phase in ("phase1", "phase2"):
                boss_v3_art.body_frames(boss, phase+"/idle", 240)
        for key in RARITY:
            champion_presentation.frame(key, "idle", 0., 128)
        result["rotation"] = working_set()
        result["boss_mib"] = round(boss_v3_art._cache_bytes/2**20, 2)
        result["champion_mib"] = round(champion_presentation.CACHE.bytes/2**20, 2)
        game.radio.close()
        game.campaign_backgrounds.close()
        if game._slot_lock:
            game._slot_lock.close()
        pygame.quit()
        print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    run()
