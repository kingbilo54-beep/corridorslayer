"""Export single and multi-summon Pygame ceremony previews with fixed results."""
import os
from pathlib import Path


def main():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    import pygame
    from PIL import Image
    from champion_presentation import draw_ceremony, CACHE
    pygame.display.init()
    pygame.font.init()
    pygame.display.set_mode((480, 270))
    screen = pygame.Surface((480, 270))
    out = Path("artifacts/CHM09")
    out.mkdir(parents=True, exist_ok=True)
    names = ("ingenieur", "lyra", "nova")
    def lookup(key):
        return {"name": key.upper(), "rarity": {"ingenieur": "R", "lyra": "E", "nova": "E"}[key]}
    for label, keys in (("summon_single", names[:1]), ("summon_multi", names)):
        results = [{"key": k, "new": True} for k in keys]
        frames = []
        for i in range(64):
            draw_ceremony(screen, i/63, i/8, results, lookup)
            frames.append(Image.frombytes("RGB", screen.get_size(), pygame.image.tobytes(screen, "RGB")))
        frames[0].save(out / (label + ".gif"), save_all=True, append_images=frames[1:],
                       duration=125, loop=0, disposal=2, optimize=True)
    CACHE.clear()
    pygame.quit()


if __name__ == "__main__":
    main()
