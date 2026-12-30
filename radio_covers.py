"""Original vector artwork for the six synthesized tracks."""
from functools import lru_cache

import pygame

from corridor_score import SCORES


@lru_cache(maxsize=6)
def cover(key, size):
    track = SCORES[key]
    tint = track.tint
    art = pygame.Surface((size, size))
    art.fill((13, 9, 30))
    center = size // 2
    for i in range(10):
        radius = size * (15+i*3)//100
        color = tuple(int(c*(.85-i*.066)) for c in tint)
        pygame.draw.circle(art, color, (center, center), radius, max(1, size//100))
    for index, value in enumerate(track.melody):
        x = (index+1)*size//9
        height = (value+3)*size//75
        pygame.draw.line(art, tint, (x, center-height), (x, center+height), max(1, size//44))
    for index, value in enumerate(track.bass):
        x = (index+1)*size//9
        pygame.draw.circle(art, (245, 242, 255), (x, center-value*size//75), max(2, size//80))
    return art
