"""Capture the live NEXUS renderer with an isolated temporary save slot."""
import argparse
import logging
import os
from pathlib import Path
import tempfile
import time
from unittest.mock import Mock, patch


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("artifacts/nexus"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as data:
        os.environ["CS_DATA_DIR"] = data
        import pygame
        import main as game_module

        # Skip unrelated intro and menu media. The NEXUS assets load normally.
        with patch.object(game_module, "load_video_any", return_value=[]), \
                patch.object(game_module, "load_frame_folder", return_value=[]), \
                patch.object(game_module.Game, "_try_img", return_value=None), \
                patch.object(game_module.AnimatedGifBackground, "load", return_value=Mock(frames=[])):
            game = game_module.Game()
            game.menu_gif = None
            game._fire("skip")
            game._fire("slot_new")
            game._fire("slot_choose_1")
            pygame.display.set_mode((1280, 720))

            def draw():
                game.draw()
                game._fade = 0
                game.draw()

            def click(key, touch=False):
                point = game._ui[key].rect.center
                game.elapsed += 1
                pygame.event.clear()
                if touch:
                    for kind in (pygame.FINGERDOWN, pygame.FINGERUP):
                        pygame.event.post(pygame.event.Event(
                            kind, x=point[0]/1280, y=point[1]/720, finger_id=1, touch_id=1))
                else:
                    for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
                        pygame.event.post(pygame.event.Event(kind, pos=point, button=1))
                game.handle_events()
                draw()

            def save(name):
                pygame.image.save(pygame.display.get_surface(), str(args.output / (name+".png")))

            draw()
            click("btn_skills")
            time.sleep(.6)
            draw()
            save("overview")
            for index in range(6):
                click("v2_tree_"+str(index), touch=bool(index % 2))
                time.sleep(.55)
                draw()
                save(("arsenal", "drohnenkommando", "bastion", "kommandant",
                      "logistik", "ueberleben")[index])
                if index == 0:
                    click("v2_node_A1")
                    save("purchase_preview")
                    click("v2_plus", touch=True)
                click("v2_back")
                time.sleep(.5)
                draw()
            click("v2_apply", touch=True)
            click("v2_back")
            if game.skill_v2_view:
                game.skill_v2_view.close()
            if game._slot_lock:
                game._slot_lock.close()
        logging.shutdown()
    print(f"NEXUS captures saved to {args.output.resolve()}")


if __name__ == "__main__":
    main()
