"""Render isolated reactor, defense and combat controls with the Pygame UI."""
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame
import main
import pve_system as pve
import ui_kit as ui
from module_system import FortressModules


def main_previews():
    out = ROOT/"artifacts/INT12_13"
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cs_int12_preview_") as tmp:
        os.environ["CS_DATA_DIR"] = tmp
        pygame.init()
        pygame.display.set_mode((960, 540))
        main.SCREEN = ui.begin_frame()
        game = main.Game()
        game.modules = FortressModules(save_path=Path(tmp)/"profile.json")
        game.modules.cosmetic_hull = 12
        game.modules.highest_campaign = 4
        game.modules.fortress_rooms.update(reactor_chamber=2, defense_center=3)
        game.modules.configure_interior_energy({"allocation":[3,3,2],
            "defense":["kinetic","beam"], "reserve_mode":"command"})
        game.state = game.RESEARCH
        game._fortress_navigate("ship")
        game._fortress_navigate("junction")
        for room, name in (("reactor_chamber","reaktor"), ("defense_center","verteidigung")):
            if game._room_entered:
                game._fortress_navigate("back")
            game._fire("room_select_"+room)
            game._fire("energy_ui_open")
            game.draw_fortress_rooms()
            pygame.image.save(main.SCREEN, str(out/(name+".png")))
            game._fire("energy_ui_close")
        game.state = game.PLAYING
        game.idle_mode = False
        game.pve = pve.PvECombat(False, campaign_id=15, stage_id=15, ship_level=12)
        game.pve.configure_interior_energy(2, 3, game.modules.interior_energy_config)
        game.pve.energy_activate("kinetic")
        game._fire("hud_energy")
        game.draw_playing()
        pygame.image.save(main.SCREEN, str(out/"kampfsteuerung.png"))
        pygame.quit()


if __name__ == "__main__":
    main_previews()
