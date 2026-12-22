"""Regression tests for the visual-only V3 movement clock and interpolation."""
import os
import unittest
from types import SimpleNamespace

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame
import boss_v3_art as art
import boss_v3_motion as motion
from boss_animation import advance_boss_animation


def enemy(kind="dreadmaw_behemoth", **values):
    fields = dict(enemy_type=kind, is_boss=True, boss_phase=1, boss_phase_state="combat",
                  boss_anim_state="idle", boss_attack_phase="rest", boss_sequence_key="",
                  vx=-42., move_velocity=0., speed=24., hurt_t=0.)
    fields.update(values)
    return SimpleNamespace(**fields)


class BossMotionTests(unittest.TestCase):
    def test_distance_clock_is_frame_rate_independent_for_both_forms(self):
        for kind, profile in motion.PROFILES.items():
            if profile.kind != "ground":
                continue
            for phase in (1, 2):
                for hz in (30, 60, 144):
                    with self.subTest(kind=kind, phase=phase, hz=hz):
                        e = enemy(kind, boss_phase=phase)
                        for _ in range(hz):
                            advance_boss_animation(e, 1 / hz)
                        self.assertAlmostEqual(motion.phase(e), 42. / profile.stride, places=6)
                        self.assertEqual(art.selection(e)[0], f"phase{phase}/locomotion")

    def test_distance_stop_reverse_and_attack_do_not_reset_phase(self):
        e = enemy()
        motion.advance(e, 1.)
        before = motion.phase(e)
        e.vx = 0.
        motion.advance(e, 1.)
        self.assertFalse(motion.visible(e))
        self.assertEqual(motion.phase(e), before)
        e.vx = 42.
        motion.advance(e, .5, locked=True)
        self.assertEqual(motion.phase(e), before)
        motion.advance(e, .5)
        self.assertAlmostEqual(motion.phase(e), (before + 21. / motion.PROFILES[e.enemy_type].stride) % 1.)

    def test_hover_and_wing_cycles_continue_without_steps(self):
        for kind, profile in motion.PROFILES.items():
            if profile.kind == "ground":
                continue
            with self.subTest(kind=kind):
                e = enemy(kind, vx=0.)
                motion.advance(e, .5)
                self.assertTrue(motion.visible(e))
                self.assertAlmostEqual(motion.phase(e), profile.frequency * .5)
                self.assertEqual(art.selection(e)[0], "phase1/locomotion")

    def test_all_generated_locomotion_sheets_have_eight_distinct_poses(self):
        import hashlib
        for boss in art._index():
            for phase in (1, 2):
                with self.subTest(boss=boss, phase=phase):
                    folder, clip = art._body_clip(boss, f"phase{phase}/locomotion")
                    self.assertEqual(clip["frame_count"], 8)
                    sheet = pygame.image.load(str(folder / clip["sheet"]))
                    w, h = clip["frame_size"]
                    self.assertEqual(sheet.get_size(), (8 * w, h))
                    hashes = set()
                    for i in range(8):
                        frame = sheet.subsurface((i*w, 0, w, h))
                        self.assertGreater(frame.get_bounding_rect().width, 0)
                        hashes.add(hashlib.sha256(pygame.image.tobytes(frame, "RGBA")).digest())
                    self.assertEqual(len(hashes), 8)

    def test_frame_index_uses_visual_phase_in_forward_order(self):
        e = enemy(boss_v3_motion_phase=.37, boss_v3_motion_active=True)
        self.assertEqual(art.frame_index(e, "v3:phase1/locomotion", 8, 10), 2)
        self.assertEqual(art.frame_index(e, "v3:phase1/locomotion", 8, 100), 2)
        self.assertEqual([motion.sample_index(i / 8, 8) for i in range(8)], list(range(8)))

    def test_retreat_does_not_reverse_the_authored_walk(self):
        forward, retreat = enemy(vx=-42.), enemy(vx=42.)
        motion.advance(forward, .5)
        motion.advance(retreat, .5)
        self.assertAlmostEqual(motion.phase(forward), motion.phase(retreat))

    def test_attack_poses_are_forward_and_strike_is_in_contact_window(self):
        from boss_attack_sequences import BOSS_SEQUENCES
        for phases in BOSS_SEQUENCES.values():
            for sequences in phases.values():
                for sequence in sequences:
                    with self.subTest(sequence=sequence.key):
                        values = [art._sequence_progress(sequence, sequence.duration * i / 100, 4)
                                  for i in range(100)]
                        self.assertEqual(values, sorted(values))
                        elapsed = (sequence.active_start - sequence.first) / sequence.fps
                        self.assertEqual(int(art._sequence_progress(sequence, elapsed, 4) * 4), 2)

    def test_lifecycle_and_attack_still_take_priority(self):
        e = enemy(boss_sequence_key="dreadmaw_bite", boss_sequence_elapsed=.5)
        advance_boss_animation(e, 1 / 60)
        self.assertFalse(e.boss_v3_motion_active)
        self.assertNotEqual(art.selection(e)[0], "phase1/locomotion")
        e.boss_phase_state = "transforming"
        self.assertEqual(art.selection(e)[0], "transition/transformation")


if __name__ == "__main__":
    unittest.main()
