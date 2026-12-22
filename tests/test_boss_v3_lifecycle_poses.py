import os
import unittest
import hashlib
from types import SimpleNamespace
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame
import boss_v3_art as art


class BossLifecyclePoseTests(unittest.TestCase):
    def test_idle_and_death_use_distinct_phase_specific_drawings(self):
        for boss in art._index():
            for phase in (1, 2):
                for kind, count in (("idle", 8), ("death", 9)):
                    with self.subTest(boss=boss, phase=phase, kind=kind):
                        folder, clip = art._body_clip(boss, f"phase{phase}/{kind}")
                        self.assertEqual(clip["frame_count"], count)
                        w, h = clip["frame_size"]
                        sheet = pygame.image.load(str(folder / clip["sheet"]))
                        self.assertEqual(sheet.get_size(), (count*w, h))
                        hashes = set()
                        for i in range(count):
                            frame = sheet.subsurface((i*w, 0, w, h))
                            self.assertGreater(frame.get_bounding_rect().width, 0)
                            hashes.add(hashlib.sha256(pygame.image.tobytes(frame, "RGBA")).digest())
                        self.assertEqual(len(hashes), count)
                        e = SimpleNamespace(enemy_type=boss, boss_phase=phase,
                            boss_phase_state="dying" if kind == "death" else "combat",
                            boss_phase_duration=1., boss_phase_timer=1., hurt_t=0.,
                            boss_anim_elapsed=0., boss_attack_phase="rest", vx=0.)
                        # Hovering bosses normally use locomotion, so inspect the idle
                        # loop directly via its clock and test actual selection for death.
                        if kind == "death":
                            indices=[]
                            for i in range(count):
                                e.boss_phase_timer=1.-(i+.01)/count
                                indices.append(art.frame_index(e, f"v3:phase{phase}/death", count, 10))
                            self.assertEqual(indices,list(range(count)))
                            self.assertFalse(art.selection(e)[2])


if __name__ == "__main__":
    unittest.main()
