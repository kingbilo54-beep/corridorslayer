"""Render reproducible Pygame previews without loading or writing a player save."""
import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
from pathlib import Path
import pygame
from champion_presentation import draw_ceremony


def main():
    pygame.display.init()
    pygame.font.init()
    pygame.display.set_mode((960, 540))
    out = Path("artifacts/CHM02")
    out.mkdir(parents=True, exist_ok=True)
    screen = pygame.Surface((960, 540))
    for phase, progress in enumerate((.06, .23, .39, .56, .76, .95)):
        draw_ceremony(screen, progress, progress * 7.6,
                      [{"key": "lyra", "new": True}],
                      lambda key: {"name": key.upper(), "rarity": "E"})
        pygame.image.save(screen, str(out / ("phase_%d.png" % phase)))
    pygame.quit()


if __name__ == "__main__":
    main()
