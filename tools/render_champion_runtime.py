"""Capture actual Pygame champion views with disposable data."""
import os
import tempfile
from pathlib import Path


def main():
    with tempfile.TemporaryDirectory(prefix="cs_champion_preview_", ignore_cleanup_errors=True) as temp:
        os.environ["CS_DATA_DIR"] = temp
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
        import pygame
        import main as app
        import rpg_config
        from tests.test_arsenal_v2 import enemy
        game = app.Game()
        game.summon.owned = {"ingenieur": 1, "lyra": 1, "nova": 1}
        game.summon.equipped = ["ingenieur", "lyra", "nova"]
        game._summon_from_interior = False
        game._summon_tab = "collection"
        game.state = game.SUMMON
        out = Path("artifacts/CHM07")
        out.mkdir(parents=True, exist_ok=True)
        for key in ("lyra", "kuroi"):
            game._champion_selected = key
            game._prev_state, game._fade = game.SUMMON, 0.0
            game.draw()
            pygame.image.save(app.SCREEN, str(out / ("collection_" + key + ".png")))
        game.idle_mode = False
        game.pve.enemies = [enemy()]
        game.pve._dodge_base_center = (100., 270.)
        game.pve.champ_skills = [dict(rpg_config.CHAMPION_SKILLS[k], key=k)
                                  for k in ("ingenieur", "lyra", "nova")]
        game.pve.champ_cd = [0., 0., 0.]
        for i in range(3):
            game.pve.activate_champ_skill(i)
        game.pve.advance_champion_actions(2.8)
        game.state = game.PLAYING
        game._prev_state, game._fade = game.PLAYING, 0.0
        game.draw()
        pygame.image.save(app.SCREEN, str(out / "combat.png"))
        pygame.quit()
        import logging
        logging.shutdown()


if __name__ == "__main__":
    main()
