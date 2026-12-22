"""Render SHP-01 purchase states with isolated, representative profiles."""
import os
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/HULL_COMPATIBILITY/visual"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cs_hull_visual_", ignore_cleanup_errors=True) as tmp:
        os.environ.update(CS_DATA_DIR=tmp, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy",
                          PYGAME_HIDE_SUPPORT_PROMPT="1")
        import sys
        sys.path.insert(0, str(ROOT))
        import pygame
        import main as app

        game = app.Game()
        game.state = game.RESEARCH
        game._prev_state = game.RESEARCH
        game._fortress_nav_stack = ["ship"]
        game._fade = 0

        def profile(hull, level, stages):
            game._upgrade_panel = None
            game._shipyard_comparison_cache = None
            game.modules.cosmetic_hull = hull
            game.fortress.set_level(hull)
            game.modules.credits = {1: 500, 3: 40000, 6: 20000, 11: 1000000}[hull]
            game.modules.data_cores = {1: 0, 3: 0, 6: 1, 11: 5}[hull]
            game.rpg.level = level
            game.modules.completed_stages = [(s, n) for s in range(1, 16)
                                             for n in range(1, 16)][:stages]
            game.modules.completed_campaigns = []
            for module in game.modules.modules.values():
                module.level = 1

        def capture(selection, name, details=False):
            game.sel_module = selection
            game.draw()
            if details:
                game._fire("res_upgrade")
                assert game._upgrade_panel is not None
                game.draw()
            pygame.image.save(app.SCREEN, str(OUT / (name + ".png")))

        profile(1, 1, 1)
        capture("antrieb", "R01_antrieb_verfuegbar")
        capture("kanonen", "R01_kanone_gesperrt", True)
        profile(6, 15, 60)
        game.modules.get("kanonen").level = 5
        capture("ship", "R06_rumpf_modulwahl", True)
        profile(11, 32, 160)
        game.modules.get("kanonen").level = 12
        game.modules.get("antrieb").level = 13
        capture("ship", "R11_rumpf_verfuegbar")
        profile(3, 10, 10)
        game.modules.get("kanonen").level = 8
        capture("kanonen", "R03_altprofil_K08", True)
        pygame.quit()


if __name__ == "__main__":
    main()