"""Capture the shared ship composition and real game screens using temporary data."""
import os
from pathlib import Path
import random
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/SHP04_05_FINAL/visual"
sys.path.insert(0, str(ROOT))


def main():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    with tempfile.TemporaryDirectory(prefix="cs_shp04_review_", ignore_cleanup_errors=True) as tmp:
        os.environ["CS_DATA_DIR"] = tmp
        import pygame
        from PIL import Image, ImageDraw
        import main as app
        import ui_kit
        from modular_ship_renderer import renderer as r

        OUT.mkdir(parents=True, exist_ok=True)
        pygame.init()
        pygame.display.set_mode((960, 540))
        ui_kit.set_screen(960, 540)
        game = app.Game()
        game._fade = 0

        def image(surface):
            return Image.frombytes("RGBA", surface.get_size(), pygame.image.tobytes(surface, "RGBA"))

        def screen():
            game._fade = 0
            game.draw()
            return image(app.SCREEN).convert("RGB")

        # Inspect the actual composition at a legible size for every hull.
        tile = (500, 320)
        board = Image.new("RGB", (tile[0]*3, tile[1]*4), "#0f141e")
        labels = ImageDraw.Draw(board)
        for hull in range(1, 13):
            level = min(15, 1 + (hull-1)*14//11)
            surface = pygame.Surface(tile, pygame.SRCALPHA)
            assert r.draw(surface, hull=hull, gun=level, engine=level,
                          center=(300, 160), width=320, time_s=.15, profile="movement")
            part = image(surface)
            x, y = ((hull-1)%3)*tile[0], ((hull-1)//3)*tile[1]
            board.paste(part, (x, y), part)
            labels.text((x+10, y+8), f"R{hull:02d} / K{level:02d} / A{level:02d}", fill="white")
        board.save(OUT / "alle_rumpfstaende.png")

        game.modules.cosmetic_hull = 12
        game.fortress.set_level(12)
        game.modules.get("kanonen").level = 15
        game.modules.get("antrieb").level = 15
        game.state = game.MENU
        game._prev_state = game.MENU
        screen().save(OUT / "hauptmenue.png")
        overview = pygame.Surface((640, 360), pygame.SRCALPHA)
        overview.fill((15, 20, 30, 255))
        center, width = r.fit_composition(12, 15, 15, pygame.Rect(18, 18, 604, 324))
        assert r.draw(overview, hull=12, gun=15, engine=15, center=center,
                      width=width, time_s=.15, profile="normal")
        image(overview).save(OUT / "schiffsuebersicht.png")
        game.state = game.RESEARCH
        game._prev_state = game.RESEARCH
        screen().save(OUT / "werft_R12.png")
        game.modules.get("kanonen").level = 9
        game.sel_module = "kanonen"
        game._upgrade_panel = None
        screen().save(OUT / "upgrade_vorschau.png")
        game.modules.get("kanonen").level = 15
        game.state = game.PLAYING
        game._prev_state = game.PLAYING
        game.idle_mode = False
        game.pve.is_idle = False
        game.pve.campaign_id = 15
        game.pve.stage_id = 15
        game.pve.ship_level = 12
        random.seed(1901)
        game.pve.spawn_stage()
        game.pve._spawn_single_enemy()
        for enemy in game.pve.enemies:
            enemy.x, enemy.y = 420, 270
        game.pve.boss_banner_t = 0
        game.elapsed = .15
        screen().save(OUT / "kampagne_boss_R12.png")
        frames = []
        for i in range(16):
            game.elapsed = i/24
            frames.append(screen().crop((0, 130, 300, 410)))
        frames[0].save(OUT / "kampf_bewegung.gif", save_all=True, append_images=frames[1:],
                       duration=42, loop=0, disposal=2)
        game.pve.dodge_timer = .3
        game.pve.dodge_elapsed = .3
        game.pve.dodge_offset_y = 18
        screen().save(OUT / "kampf_ausweichen.png")
        game.pve.dodge_timer = 0
        game.pve.dodge_offset_y = 0
        game._sync_modules_to_combat(new_round=True)
        game.pve.main_fire_enabled = True
        game.pve.auto_fire_timer = 0.
        for _ in range(12):
            game.update(1/60)
            if game.pve.muzzle_flashes:
                break
        if game.pve.muzzle_flashes:
            screen().save(OUT / "kampf_kanone_feuert.png")
        game.idle_mode = True
        game.idle_combat.spawn_stage()
        game.idle_combat._spawn_single_enemy()
        game.idle_combat.spawn_queue = 0
        for enemy in game.idle_combat.enemies:
            enemy.x, enemy.y = 420, 270
        screen().save(OUT / "idle.png")
        import combat_test_arena
        game.idle_mode = False
        game.test_arena = combat_test_arena.CombatTestArena(game)
        game.state = game.TEST_ARENA
        game._prev_state = game.TEST_ARENA
        screen().save(OUT / "testarena.png")
        pygame.quit()
        import logging
        logging.shutdown()


if __name__ == "__main__":
    main()
