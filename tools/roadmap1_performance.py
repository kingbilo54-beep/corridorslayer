"""Isolated software-renderer benchmark. Run with python -B tools/roadmap1_performance.py APK."""
import cProfile
import json
import os
from pathlib import Path
import pstats
import random
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def main():
    os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy",
                      PYGAME_HIDE_SUPPORT_PROMPT="1", CS_ANDROID_APK=str(Path(sys.argv[1]).resolve()))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        os.environ["CS_DATA_DIR"] = tmp
        import main as app
        import beta_diagnostics as diag
        import normal_enemy_assets as art
        import pygame
        random.seed(1901)
        app.IS_ANDROID = True
        game = app.Game()
        game.save_slots.create(1, game._initialize_slot)
        game._activate_new_slot(1)
        assert game.skill_v2_profile is not None
        game.selected_sector = 1
        game.state = game.STAGES
        if "--compiled" in sys.argv:
            art.ROOT = Path(sys.argv[sys.argv.index("--compiled") + 1])
        game._try_enter_stage(1)

        assert game.state == game.PLAYING
        profile = cProfile.Profile()
        samples, memory = [], []
        cpu = time.process_time()
        profile.enable()
        for tick in range(300):
            started = time.perf_counter()
            game._advance_frame(1 / 30)
            game.draw()
            pygame.display.flip()
            samples.append((time.perf_counter() - started) * 1000)
            if tick % 30 == 0:
                memory.append(diag.resident_mib())
        profile.disable()
        stats = pstats.Stats(profile)
        stats.strip_dirs().sort_stats("cumulative").print_stats(16)
        ordered = sorted(samples)
        print(json.dumps(dict(fps=300000 / sum(samples), p95=ordered[284], p99=ordered[296],
                              max=max(samples), cpu=100000 * (time.process_time() - cpu) / sum(samples),
                              ram=memory, cache=str(art.clip.cache_info()),
                              slowest=sorted(enumerate(samples), key=lambda x: -x[1])[:5])))
        pygame.quit()


if __name__ == "__main__":
    main()
