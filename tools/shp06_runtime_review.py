"""Capture SHP-06 effects through Game.update and Game.draw using temporary data."""
import os
from pathlib import Path
import random
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/SHP06_FINAL/visual"
sys.path.insert(0, str(ROOT))


def main():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    with tempfile.TemporaryDirectory(prefix="cs_shp06_", ignore_cleanup_errors=True) as tmp:
        os.environ["CS_DATA_DIR"] = tmp
        import pygame
        from PIL import Image, ImageDraw
        import main as app
        import pve_system as pve
        import ui_kit

        OUT.mkdir(parents=True, exist_ok=True)
        pygame.init()
        pygame.display.set_mode((960, 540))
        ui_kit.set_screen(960, 540)
        game = app.Game()
        game.state = game.PLAYING
        game._prev_state = game.PLAYING
        game.idle_mode = False
        game.debug_mode = False
        random.seed(1901)

        def capture():
            game._fade = 0
            game.draw()
            return Image.frombytes("RGBA", app.SCREEN.get_size(),
                                   pygame.image.tobytes(app.SCREEN, "RGBA")).convert("RGB")

        def setup(hull, gun):
            game.modules.cosmetic_hull = hull
            game.fortress.set_level(hull)
            game.modules.get("kanonen").level = gun
            game.modules.get("antrieb").level = gun
            game._weapon_animations.clear()
            game._weapon_animation_hulls.clear()
            game._weapon_recoil.clear()
            game._weapon_next_barrel.clear()
            game._sync_modules_to_combat(new_round=True)
            c = game.pve
            c.is_idle = False
            c.spawn_queue = 0
            c.spawn_timer = 10000
            c.enemy_attacks_enabled = False
            c.enemies = [pve.Enemy("Target", 1e12, 1e12, 0, 0, 0, "husk", x=410, y=270)]
            c.enemies[0].speed = 0
            c.enemies[0].base_y = 270
            c.projectiles.clear()
            c.muzzle_flashes.clear()
            c.player_weapon_impacts.clear()
            c.main_fire_enabled = True
            c.auto_fire_timer = 0
            return c

        # Five authored effect families, at the same actual combat viewport scale.
        tiles = []
        for hull, gun in ((1, 1), (4, 4), (7, 7), (10, 10), (12, 15)):
            c = setup(hull, gun)
            for _ in range(12):
                game.update(1/60)
                if c.muzzle_flashes:
                    break
            if not c.muzzle_flashes:
                raise RuntimeError(f"No live shot for hull {hull}, cannon {gun}")
            # Capture the bright part of the authored six-frame muzzle sequence.
            for _ in range(3):
                game.update(1/60)
            im = capture()
            tiles.append((hull, gun, im.crop((0, 150, 500, 390))))
            if gun == 15:
                im.save(OUT / "kampf_A15_feuer.png")
                im.crop((150, 220, 285, 310)).resize((810, 540)).save(OUT / "detail_feuer.png")
                c.arena_tactical_enabled = True
                if not c.activate_dodge(-1):
                    raise RuntimeError("Dodge unavailable in review")
                frames = [im.crop((0, 140, 500, 400))]
                impact_saved = False
                for step in range(1, 31):
                    game.update(1/60)
                    shot = capture()
                    frames.append(shot.crop((0, 140, 500, 400)))
                    if (c.player_weapon_impacts and c.player_weapon_impacts[0][6] >= .06
                            and not impact_saved):
                        shot.save(OUT / "kampf_A15_einschlag.png")
                        impact_saved = True
                if not impact_saved:
                    raise RuntimeError("No live impact captured")
                frames[0].save(OUT / "kampf_A15_feuer_ausweichen.gif", save_all=True,
                               append_images=frames[1:], duration=17, loop=0, disposal=2)

        board = Image.new("RGB", (1000, 3 * 264), "#090610")
        pen = ImageDraw.Draw(board)
        for i, (hull, gun, tile) in enumerate(tiles):
            x, y = (i % 2)*500, (i // 2)*264
            pen.text((x+10, y+5), f"R{hull:02d} / K{gun:02d}", fill="#c084fc")
            board.paste(tile, (x, y+24))
        board.save(OUT / "waffenfamilien_kampf.png")
        pygame.quit()
        import logging
        logging.shutdown()


if __name__ == "__main__":
    main()
