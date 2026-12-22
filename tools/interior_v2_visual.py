"""Capture Interior V2 from the real Pygame UI with isolated profile data."""
import os
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/INTERIOR_V2/visual"


def main():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
    with tempfile.TemporaryDirectory(prefix="cs_interior_visual_", ignore_cleanup_errors=True) as tmp:
        os.environ["CS_DATA_DIR"] = tmp
        import sys
        sys.path.insert(0, str(ROOT))
        import pygame
        pygame.init()
        pygame.display.set_mode((960, 540))
        import main as app
        game = app.Game()
        game.state = game.RESEARCH
        game.modules.fortress_rooms = {key: 0 for key in game.modules.fortress_rooms}
        OUT.mkdir(parents=True, exist_ok=True)

        def capture(name):
            game._prev_state = game.state
            game._fade = 0.0
            game.draw()
            pygame.image.save(pygame.display.get_surface(), str(OUT / name))

        for hull in range(8, 13):
            game.modules.cosmetic_hull = hull
            game._fortress_navigate("ship")
            game._fortress_navigate("junction")
            capture(f"R{hull:02d}_schiffsmap.png")
        game._fortress_navigate("ship")
        game.modules.cosmetic_hull = 8
        game._fortress_navigate("junction")
        game._fire("deck_select_summoning")
        capture("R08_beschwoerungskammer.png")
        game._exit_summoning()
        pygame.display.set_mode((540, 960))
        capture("R08_touch_hochformat.png")
        pygame.quit()


if __name__ == "__main__":
    main()
