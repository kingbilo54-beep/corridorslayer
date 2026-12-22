"""Capture SHP-05 previews through Game.draw with isolated data and SDL."""
import os
from pathlib import Path
import random
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "artifacts/SHP05/visual"

def compare_captures():
    """Compare matching captures from the before/after benchmark."""
    from PIL import Image, ImageDraw
    OUT.mkdir(parents=True, exist_ok=True)
    for mode, box in (("yard", (70, 65, 640, 405)),
                      ("combat", (0, 190, 245, 350))):
        x0, y0, x1, y1 = box
        w, h = x1 - x0, y1 - y0
        sheet = Image.new("RGB", (w * 2, (h + 22) * 4), "#090e19")
        pen = ImageDraw.Draw(sheet)
        for row, hull in enumerate((1, 8, 11, 12)):
            for col, label in enumerate(("before", "after")):
                path = ROOT / f"artifacts/SHP05/captures_{label}/{mode}_R{hull:02d}_00.png"
                with Image.open(path) as source:
                    tile = source.convert("RGB").crop(box)
                x, y = col * w, row * (h + 22)
                sheet.paste(tile, (x, y + 22))
                pen.text((x + 8, y + 4), f"R{hull:02d} / {label}", fill="#d5faff")
        sheet.save(OUT / ("vergleich_werft.png" if mode == "yard" else "vergleich_kampf.png"))


def main():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    from PIL import Image, ImageDraw
    import pygame

    with tempfile.TemporaryDirectory(prefix="cs_shp05_visual_", ignore_cleanup_errors=True) as tmp:
        os.environ["CS_DATA_DIR"] = tmp
        import main as app
        import ui_kit
        pygame.init()
        pygame.display.set_mode((960, 540))
        ui_kit.set_screen(960, 540)
        OUT.mkdir(parents=True, exist_ok=True)
        game = app.Game()
        game._prev_state = game.RESEARCH
        game.state = game.RESEARCH
        game._fade = 0

        def frame():
            game._fade = 0
            game.draw()
            screen = app.SCREEN
            return Image.frombytes("RGBA", screen.get_size(),
                                   pygame.image.tobytes(screen, "RGBA")).convert("RGB")

        yard = []
        for h in range(1, 13):
            game.modules.cosmetic_hull = h
            game.fortress.set_level(h)
            game.modules.get("kanonen").level = min(15, 1 + (h - 1) * 14 // 11)
            game.modules.get("antrieb").level = min(15, 1 + (h - 1) * 14 // 11)
            game.elapsed = 0
            im = frame()
            if h == 8:
                im.save(OUT / "werft_R08.png")
            yard.append(im)
        # Crop the actual ship stage from each full UI frame for comparison.
        stage = game._werft_stage
        box = (stage.left, stage.top, stage.right, stage.bottom)
        thumbs = [im.crop(box) for im in yard]
        tw, th = 320, 190
        contact = Image.new("RGB", (4 * tw, 3 * th), "#090e19")
        d = ImageDraw.Draw(contact)
        for i, im in enumerate(thumbs):
            im.thumbnail((tw, th - 18))
            x, y = (i % 4) * tw, (i // 4) * th
            contact.paste(im, (x + (tw - im.width) // 2, y + 18))
            d.text((x + 8, y + 3), f"Rumpf {i + 1:02d}", fill="#d5faff")
        contact.save(OUT / "alle_rumpfstaende.png")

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
        game._weapon_runtime_mounts = []
        game.elapsed = 0
        frame().save(OUT / "kampf_R12_boss.png")
        frames = []
        for i in range(8):
            game.elapsed = i / 12
            im = frame()
            # Crop around the player in the same full combat renderer output.
            frames.append(im.crop((0, 130, 300, 410)))
        frames[0].save(OUT / "kampf_antrieb_12fps.gif", save_all=True,
            append_images=frames[1:], duration=[80, 90, 80, 80, 90, 80, 80, 90],
            loop=0, disposal=2)
        game.pve.dodge_timer = .5
        game.pve.dodge_offset_y = 18
        game.elapsed = .25
        frame().save(OUT / "kampf_ausweichen.png")
        game.pve.dodge_timer = 0
        game.pve.dodge_offset_y = 0
        # Capture a real shot from the normal PvE update path.
        game._sync_modules_to_combat(new_round=True)
        game.pve.main_fire_enabled = True
        game.pve.auto_fire_timer = 0.0
        for enemy in game.pve.enemies:
            enemy.x, enemy.y = 350, 270
        for _ in range(12):
            game.update(1 / 60)
            if game.pve.muzzle_flashes:
                break
        if not game.pve.muzzle_flashes:
            raise RuntimeError("No player shot in the visual review")
        frame().save(OUT / "kampf_R12_feuer.png")
        game._weapon_animations.clear()
        game.idle_mode = True
        game.idle_combat.spawn_stage()
        for i in range(4):
            game.idle_combat._spawn_single_enemy()
        game.idle_combat.spawn_queue = 0
        for i, enemy in enumerate(game.idle_combat.enemies):
            enemy.x, enemy.y = 300 + 65 * i, (210, 270, 330)[i % 3]
        frame().save(OUT / "idle_kampf.png")
        import combat_test_arena
        game.idle_mode = False
        game.test_arena = combat_test_arena.CombatTestArena(game)
        game.state = game.TEST_ARENA
        game._prev_state = game.TEST_ARENA
        frame().save(OUT / "testarena.png")
        pygame.quit()
        import logging
        logging.shutdown()


if __name__ == "__main__":
    if "--compare-only" not in sys.argv:
        main()
    compare_captures()
