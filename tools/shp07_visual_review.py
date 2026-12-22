"""Capture the real shipyard renderer using isolated, in-memory profiles."""
import logging
import os
from pathlib import Path
import tempfile

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/SHP07_FINAL/visual"


def main():
    import pygame
    from PIL import Image, ImageDraw

    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cs_shp07_visual_", ignore_cleanup_errors=True) as tmp:
        os.environ["CS_DATA_DIR"] = tmp
        import main as app
        import ui_kit

        pygame.init()
        pygame.display.set_mode((960, 540))
        game = app.Game()
        game.state = game.RESEARCH
        game._prev_state = game.RESEARCH
        game._fade = 0
        game._fortress_nav_stack = ["ship"]
        game._upgrade_panel = None
        game.modules.credits = 10**9
        game.modules.data_cores = 100
        game.modules.rpg_raw = {"progress": {"level": 50}}
        game.rpg.level = 50
        game.modules.completed_stages = [(s, m) for s in range(1, 16) for m in range(1, 16)]

        def capture(hull, gun, engine, selection, name=None):
            game.rpg.level = 1 if name == "werft_gesperrt.png" else 50
            game.modules.cosmetic_hull = hull
            game.fortress.set_level(hull)
            game.modules.get("kanonen").level = gun
            game.modules.get("antrieb").level = engine
            game.sel_module = selection
            game.draw()
            image = Image.frombytes("RGBA", app.SCREEN.get_size(),
                                    pygame.image.tobytes(app.SCREEN, "RGBA"))
            if name:
                image.save(OUT / name)
            return image

        stages = []
        for hull in range(1, 13):
            level = min(15, 1 + (hull - 1) * 14 // 11)
            image = capture(hull, level, level, "ship")
            stage = game._werft_stage
            stages.append(image.crop((stage.left, stage.top, stage.right, stage.bottom)))
        for hull, gun, engine, selection, filename in (
            (1, 1, 1, "ship", "werft_frueh_R01.png"),
            (6, 6, 6, "kanonen", "werft_mitte_R06.png"),
            (12, 15, 12, "antrieb", "werft_spaet_R12.png"),
            (3, 2, 2, "kanonen", "werft_gesperrt.png"),
            (12, 15, 15, "kanonen", "werft_maximum.png"),
        ):
            capture(hull, gun, engine, selection, filename)

        cell_w, cell_h, gap = 320, 190, 10
        sheet = Image.new("RGB", (3 * cell_w + 4 * gap, 4 * cell_h + 5 * gap), "#090610")
        draw = ImageDraw.Draw(sheet)
        for index, stage in enumerate(stages):
            x = gap + (index % 3) * (cell_w + gap)
            y = gap + (index // 3) * (cell_h + gap)
            stage.thumbnail((cell_w, cell_h), Image.Resampling.LANCZOS)
            sheet.paste(stage.convert("RGB"), (x + (cell_w - stage.width) // 2, y))
            draw.text((x + 5, y + cell_h - 12), f"R{index + 1:02d}", fill="#C084FC")
        sheet.save(OUT / "werft_alle_12_rumpfstufen.png")
        pygame.display.set_mode((540, 960))
        capture(6, 6, 6, "kanonen")
        physical = pygame.display.get_surface()
        Image.frombytes("RGBA", physical.get_size(), pygame.image.tobytes(physical, "RGBA")) \
            .save(OUT / "werft_hochformat_physisch.png")
        logging.shutdown()
        pygame.quit()
    print(OUT)


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(ROOT))
    main()
