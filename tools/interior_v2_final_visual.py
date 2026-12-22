"""Capture the Interior cutaways in Pygame and compare original room art."""
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "INTERIOR_V2_FINAL"
sys.path.insert(0, str(ROOT))


def capture_game():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
    with tempfile.TemporaryDirectory(prefix="cs_interior_final_", ignore_cleanup_errors=True) as tmp:
        os.environ["CS_DATA_DIR"] = tmp
        import pygame
        pygame.init()
        pygame.display.set_mode((960, 540))
        import main as app
        import fortress_map
        game = app.Game()
        game.state = game.RESEARCH
        game.modules.fortress_rooms = {key: 0 for key in game.modules.fortress_rooms}

        def capture(name):
            game._prev_state = game.state
            game._fade = 0.0
            game.draw()
            pygame.image.save(pygame.display.get_surface(), str(OUT / name))

        for size in ((960, 540), (1280, 720), (540, 960)):
            pygame.display.set_mode(size)
            for hull in range(8, 13):
                game.modules.cosmetic_hull = hull
                game._fortress_navigate("ship")
                game._fortress_navigate("junction")
                game._hover_pos = None
                capture(f"R{hull:02d}_{size[0]}x{size[1]}.png")
        pygame.display.set_mode((960, 540))
        game.modules.cosmetic_hull = 12
        game._fortress_navigate("ship")
        game._fortress_navigate("junction")
        buttons = game._layout_fortress_rooms()
        game._hover_pos = buttons[fortress_map.button_id("production")].rect.center
        capture("R12_hover_fertigung.png")
        game._fire(fortress_map.button_id("production"))
        game._fortress_navigate("back")
        game._hover_pos = None
        capture("R12_auswahl_fertigung.png")
        game._fire(fortress_map.button_id("summoning"))
        capture("R12_beschwoerungskammer.png")
        pygame.quit()


def compare_art():
    from PIL import Image, ImageDraw, ImageFont
    import fortress_interior
    from fortress_map_art import OUTLINES
    try:
        font = ImageFont.truetype("arial.ttf", 17)
        small = ImageFont.truetype("arial.ttf", 14)
    except OSError:
        font = small = ImageFont.load_default()
    source = Image.open(ROOT / "ship_interiror" / "R12.png").convert("RGBA")
    keys = list(fortress_interior.LOCATIONS)
    for page in range(2):
        subset = keys[page * 5:(page + 1) * 5]
        sheet = Image.new("RGB", (1600, 1060), (12, 17, 28))
        draw = ImageDraw.Draw(sheet)
        draw.text((12, 8), "R12 Schnitt / vorhandene Raumgrafiken und Ausbaustufen", font=font, fill="white")
        for index, key in enumerate(subset):
            info = fortress_interior.LOCATIONS[key]
            y = 40 + index * 202
            draw.text((12, y), info["label"], font=font, fill=(136, 222, 255))
            points = OUTLINES[12][key]
            xs, ys = zip(*points)
            crop = source.crop((max(0, min(xs)-8), max(0, min(ys)-8),
                                min(source.width, max(xs)+9), min(source.height, max(ys)+9)))
            paths = info.get("paths", (info.get("path"),))
            for col, image in enumerate([crop] + [
                    Image.open(ROOT / "ship_interiors_10_pngs" / path).convert("RGBA")
                    for path in paths]):
                x = 10 + col * 318
                label = "Schnitt R12" if col == 0 else (
                    f"Raum Stufe {col}" if len(paths) > 1 else "Raumgrafik")
                draw.text((x, y + 23), label, font=small, fill=(185, 196, 216))
                image.thumbnail((304, 149), Image.Resampling.LANCZOS)
                background = Image.new("RGBA", (306, 151), (6, 12, 23, 255))
                background.alpha_composite(image, ((306-image.width)//2, (151-image.height)//2))
                sheet.paste(background.convert("RGB"), (x, y + 44))
        sheet.save(OUT / f"raumvergleich_{page + 1}.png")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    capture_game()
    compare_art()


if __name__ == "__main__":
    main()
