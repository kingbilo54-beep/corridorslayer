"""The live NEXUS artwork and interaction areas fill the viewport."""
import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame

from skilltree_v2 import live_profile
from skilltree_v2.live_editor import LiveBuildEditor
from skilltree_v2.nexus_view import BRANCH_TREES, NexusSkillView, node_positions, art_skills


class NexusFullscreenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.font.init()

    def setUp(self):
        profile = live_profile.service().new_profile("fullscreen-test")
        self.view = NexusSkillView(LiveBuildEditor(profile))
        self.view.editor.wallet = 0
        self.view.reduced = True
        self.addCleanup(self.view.close)

    def test_artwork_and_hit_areas_use_entire_viewport(self):
        for size in ((960, 540), (1280, 720), (1920, 1200), (2560, 1080)):
            with self.subTest(size=size):
                screen = pygame.Surface(size)
                canvas = self.view._fit_canvas(*size)
                self.assertEqual(canvas, screen.get_rect())
                self.view.branch = None
                self.view._change_art()
                buttons = self.view.draw(screen, None)
                self.assertEqual(self.view._still_scaled.get_size(), size)
                for i in range(6):
                    self.assertTrue(canvas.contains(buttons["v2_tree_" + str(i)]))
                for i, tree in enumerate(BRANCH_TREES):
                    self.view.branch = i
                    self.view.editor.select_tree(tree)
                    self.view._change_art()
                    buttons = self.view.draw(screen, None)
                    self.assertEqual(self.view._still_scaled.get_size(), size)
                    for skill, (x, y, _, _) in zip(art_skills(self.view.editor.catalog, i),
                                                   node_positions(i)):
                        hit = buttons["v2_node_" + skill.id]
                        self.assertTrue(canvas.contains(hit))
                        point = (round(x * size[0] / 1200), round(y * size[1] / 675))
                        self.assertTrue(hit.collidepoint(point))


if __name__ == "__main__":
    unittest.main()
