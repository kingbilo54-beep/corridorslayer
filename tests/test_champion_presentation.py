import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import unittest
import pygame
from champion_presentation import SheetCache, phase_at, draw_ceremony, FX_DIR


class SummonPresentationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.display.init()
        pygame.font.init()
        pygame.display.set_mode((320, 180))

    def test_phases_and_bounds(self):
        for i, t in enumerate((0, .13, .32, .46, .66, .88)):
            self.assertEqual(phase_at(t)[0], i)
        self.assertEqual(phase_at(1)[0], 5)

    def test_render_single_and_multiple_without_mutating_results(self):
        screen = pygame.Surface((320, 180))
        results = [{"key": "lyra", "new": True}, {"key": "nova", "new": False}]
        for t in (0, .2, .4, .55, .75, .95):
            draw_ceremony(screen, t, t, results, lambda k: {"name": k, "rarity": "E"})
        self.assertEqual(results, [{"key": "lyra", "new": True}, {"key": "nova", "new": False}])
        self.assertTrue(all((FX_DIR / (n+".png")).exists() for n in
                            ("activation","accumulation","rarity","materialization","reveal","settle")))

    def test_cache_is_bounded(self):
        cache = SheetCache(100000)
        for name in ("activation", "accumulation", "rarity"):
            cache.get(FX_DIR / (name+".png"), (4,4), (160,160), 32)
        self.assertLessEqual(cache.bytes, cache.budget)
        cache.clear()
        self.assertEqual(cache.bytes, 0)
