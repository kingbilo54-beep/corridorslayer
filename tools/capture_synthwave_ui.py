"""Capture the game UI using an isolated temporary save profile."""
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
    output = ROOT / "artifacts" / "synthwave_ui"
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cs_ui_capture_") as data:
        os.environ["CS_DATA_DIR"] = data
        import pygame
        import main
        import ui_kit

        try:
            with mock.patch.object(main, "load_video_any", return_value=[]), \
                    mock.patch.object(main, "load_frame_folder", return_value=[]):
                game = main.Game()
            game._fire("slot_new")
            game._fire("slot_choose_1")
            if game.active_slot != 1:
                raise RuntimeError(game._slot_error or "Could not create temporary profile")
            game.rpg.level = 15
            game.modules.highest_campaign = 3
            game.modules.highest_stage = 5

            def show(name):
                if name == "title":
                    game._return_to_title()
                    game.state = game.TITLE
                elif name == "slots":
                    game.state = game.TITLE
                    game._fire("slot_load")
                else:
                    if game.active_slot is None:
                        game.state = game.TITLE
                        game._fire("slot_continue")
                    states = {"home": game.MENU, "shipyard": game.RESEARCH,
                              "fortress": game.RESEARCH, "campaign": game.STAGES,
                              "skills": game.SKILLTREE, "champions": game.SUMMON,
                              "weekly": game.QUESTS_WEEKLY, "milestones": game.MILESTONES}
                    game.state = states[name]
                    if name in ("shipyard", "fortress"):
                        game._fortress_navigate("ship")
                        if name == "fortress":
                            game._fortress_navigate("junction")
                    if name == "campaign":
                        game.selected_sector = 1
                    if name == "champions":
                        game._summon_tab = "collection"

            for size, names in (
                ((960, 540), ("title", "slots", "home", "shipyard", "fortress", "campaign",
                              "skills", "champions", "weekly", "milestones")),
                ((1280, 720), ("home", "shipyard", "weekly")),
                ((540, 960), ("home", "shipyard", "weekly")),
            ):
                pygame.display.set_mode(size)
                ui_kit.set_screen(*size)
                for name in names:
                    show(name)
                    game._prev_state = game.state
                    game._fade = 0.0
                    game.draw()
                    pygame.image.save(pygame.display.get_surface(),
                                      str(output / f"{size[0]}x{size[1]}_{name}.png"))

            pygame.display.set_mode((1280, 720))
            ui_kit.set_screen(1280, 720)
            show("home")
            game._prev_state = game.state
            game._fade = 0.0
            game.draw()
            samples = []
            for _ in range(60):
                start = time.perf_counter()
                game.draw()
                samples.append((time.perf_counter() - start) * 1000)
            print(f"Home render 1280x720, 60 frames: median {statistics.median(samples):.2f} ms, "
                  f"p95 {sorted(samples)[56]:.2f} ms")
            print(f"Screenshots: {output}")
        finally:
            pygame.quit()
            logging.shutdown()


if __name__ == "__main__":
    main_capture()
