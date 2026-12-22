import os
import unittest
from types import SimpleNamespace

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from boss_animation import advance_boss_animation, set_animation_state
from enemy_visual_transitions import _blend, sprite_rect, transition_sprite


def solid(color, size=(20, 20)):
    surface = pygame.Surface(size, pygame.SRCALPHA, 32)
    surface.fill(color)
    return surface


class VisualTransitionTests(unittest.TestCase):
    def test_pivot_is_stable_across_canvas_sizes(self):
        anchor, center, reference = (.5, .8), (100, 100), (100, 80)
        for size in ((100, 80), (140, 105), (80, 55)):
            rect = sprite_rect(solid("white", size), center, reference, anchor)
            self.assertAlmostEqual(rect.x + rect.width * anchor[0], 100, delta=1)
            self.assertAlmostEqual(rect.y + rect.height * anchor[1], 124, delta=1)

    def test_blending_keeps_overlapping_body_opaque(self):
        result = _blend(solid("red"), solid("blue"), .5, (.5, .8))
        r, g, b, a = result.get_at((10, 10))
        self.assertEqual(a, 255)
        self.assertGreater(r, 120)
        self.assertGreater(b, 120)

    def test_pause_and_interruption_keep_the_displayed_pose(self):
        enemy = SimpleNamespace(boss_anim_state="idle", boss_anim_elapsed=0)
        red, blue, green = solid("red"), solid("blue"), solid("green")
        transition_sprite(enemy, red, "idle", 1, (.5, .8), (20, 20))
        transition_sprite(enemy, blue, "walk", 1.02, (.5, .8), (20, 20))
        middle = transition_sprite(enemy, blue, "walk", 1.055, (.5, .8), (20, 20))
        paused = transition_sprite(enemy, blue, "walk", 1.055, (.5, .8), (20, 20))
        interrupted = transition_sprite(enemy, green, "attack", 1.055,
                                        (.5, .8), (20, 20))
        self.assertEqual(middle.get_at((10, 10)), paused.get_at((10, 10)))
        self.assertEqual(middle.get_at((10, 10)), interrupted.get_at((10, 10)))

    def test_resize_discards_old_surface(self):
        enemy = SimpleNamespace()
        transition_sprite(enemy, solid("red"), "idle", 1, (.5, .8), (20, 20))
        new = solid("blue", (30, 30))
        self.assertIs(transition_sprite(enemy, new, "walk", 1.01, (.5, .8),
                                        (30, 30)), new)

    def test_transformation_is_not_cut_off_by_hurt(self):
        enemy = SimpleNamespace(enemy_type="astral_centaur", hurt_t=.2,
                                boss_phase_transition_t=1, boss_anim_state="idle")
        self.assertEqual(advance_boss_animation(enemy, .01), "phase2_transform")

    def test_recovery_starts_at_first_frame_after_impact(self):
        import main
        enemy = SimpleNamespace(enemy_type="astral_centaur", boss_anim_state="impact",
                                boss_attack_timer=.4, boss_attack_phase="recovery")
        set_animation_state(enemy, "recovery")
        self.assertEqual(main._boss_animation_index(enemy, "recovery", 16, False, 10), 0)
        enemy.boss_anim_elapsed = .4
        self.assertEqual(main._boss_animation_index(enemy, "recovery", 16, False, 10), 15)

    def test_armadillo_does_not_flash_idle_before_recovery(self):
        enemy = SimpleNamespace(enemy_type="colossal_armadillo", enraged=True,
                                boss_anim_state="phase2_transform",
                                boss_phase_transition_t=0, boss_attack_phase="rest",
                                armadillo_state="recovery", armadillo_timer=.5)
        self.assertEqual(advance_boss_animation(enemy, .01), "recovery")


if __name__ == "__main__":
    unittest.main()
