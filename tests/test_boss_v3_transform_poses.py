import os
import unittest
import hashlib

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame
import boss_v3_art as art
from types import SimpleNamespace


class BossTransformationPoseTests(unittest.TestCase):
    def test_drawn_transformations_have_distinct_forward_poses(self):
        for boss in art._index():
            with self.subTest(boss=boss):
                folder, clip = art._body_clip(boss, "transition/transformation")
                self.assertEqual(clip["frame_count"], 10)
                w, h = clip["frame_size"]
                sheet = pygame.image.load(str(folder / clip["sheet"]))
                self.assertEqual(sheet.get_size(), (10*w, h))
                hashes = set()
                for i in range(10):
                    frame = sheet.subsurface((i*w, 0, w, h))
                    self.assertGreater(frame.get_bounding_rect().width, 0)
                    hashes.add(hashlib.sha256(pygame.image.tobytes(frame, "RGBA")).digest())
                self.assertEqual(len(hashes), 10)
                enemy = SimpleNamespace(enemy_type=boss, boss_phase_state="transforming",
                    boss_phase_duration=2., boss_phase_timer=2., boss_phase=1)
                indices = []
                for i in range(20):
                    enemy.boss_phase_timer = 2. - i / 10
                    indices.append(art.frame_index(enemy, "v3:transition/transformation", 10, 8))
                self.assertEqual(indices, sorted(indices))
                self.assertEqual(set(indices), set(range(10)))


if __name__ == "__main__":
    unittest.main()
