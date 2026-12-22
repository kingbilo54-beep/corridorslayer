"""V3 boss art selection, playback and rendering regression coverage."""
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame
import boss_v3_art as art
import boss_fx
import boss_attack_sequences as sequences


def boss(kind, phase=1, **values):
    data = dict(enemy_type=kind, is_boss=True, boss_phase=phase,
                boss_phase_state="combat", enraged=phase == 2,
                boss_anim_elapsed=0., boss_locomotion_elapsed=0.,
                boss_attack_phase="rest", boss_sequence_key="",
                hurt_t=0., vx=0., move_velocity=0.)
    data.update(values)
    return SimpleNamespace(**data)


class BossV3ArtTests(unittest.TestCase):
    def test_all_bosses_have_both_forms_and_lifecycle_art(self):
        self.assertEqual(len(art._index()), 12)
        for kind in art._index():
            with self.subTest(kind=kind):
                clips = art.manifest(kind)["clips"]
                for key in ("phase1/idle", "phase2/idle", "phase1/locomotion",
                            "phase2/locomotion", "phase1/hurt", "phase2/hurt",
                            "phase1/death", "phase2/death", "transition/transformation"):
                    self.assertIn(key, clips)
                    self.assertTrue((art.ROOT / kind / clips[key]["sheet"]).is_file())

    def test_every_registered_attack_selects_its_own_form_and_advances(self):
        for kind, phases in sequences.BOSS_SEQUENCES.items():
            if not art.has_boss(kind):
                continue
            for phase, actions in phases.items():
                for action in actions:
                    with self.subTest(kind=kind, phase=phase, action=action.key):
                        e = boss(kind, phase, boss_sequence_key=action.key,
                                 boss_sequence_elapsed=0.)
                        early = art.selection(e)
                        self.assertTrue(early[0].startswith(f"phase{phase}/"))
                        self.assertIn(early[0], art.manifest(kind)["clips"])
                        e.boss_sequence_elapsed = action.duration * .99
                        self.assertGreater(art.frame_index(e, art.PREFIX + early[0], 4, 6), 0)

    def test_attack_plays_its_own_poses_through_contact_and_recovery(self):
        kind = "astral_centaur"
        sequence = sequences.BOSS_SEQUENCES[kind][1][0]
        e = boss(kind, boss_sequence_key=sequence.key, boss_sequence_elapsed=0.)
        key = "phase1/" + sequence.key
        self.assertEqual(art.selection(e)[0], key)
        self.assertEqual(art.frame_index(e, "v3:" + key, 4, 6), 0)
        e.boss_sequence_elapsed = sequence.active_start / sequence.fps
        self.assertEqual(art.selection(e)[0], key)
        self.assertEqual(art.frame_index(e, "v3:" + key, 4, 6), 2)
        e.boss_sequence_elapsed = sequence.duration * .999
        self.assertEqual(art.selection(e)[0], key)
        self.assertEqual(art.frame_index(e, "v3:" + key, 4, 6), 3)

    def test_phase_two_never_falls_back_to_first_form(self):
        for kind in art._index():
            with self.subTest(kind=kind):
                e = boss(kind, 2, hurt_t=.1)
                self.assertEqual(art.selection(e)[0], "phase2/hurt")
                e.boss_phase_state = "dying"
                e.boss_phase_duration = 1.
                e.boss_phase_timer = .5
                self.assertEqual(art.selection(e)[0], "phase2/death")
                e.boss_phase_state = "transforming"
                self.assertEqual(art.selection(e)[0], "transition/transformation")

    def test_legacy_rage_uses_second_form_and_matching_attack(self):
        for kind, key in (("interceptor", "target_lances"), ("brute", "siege_rockets")):
            with self.subTest(kind=kind):
                e = boss(kind, 1, enraged=True, boss_attack_phase="telegraph",
                         boss_attack_key=key, boss_attack_timer=.2)
                self.assertEqual(art.selection(e)[0], "phase2/" + key + "_phase2")
                e.boss_attack_phase = "recovery"
                e.boss_attack_timer = .01
                self.assertGreater(art.selection(e)[1], .5)

    def test_real_sheets_render_on_a_shared_canvas(self):
        pygame.display.init()
        pygame.display.set_mode((1, 1))
        for kind in ("dreadmaw_behemoth", "obsidian_mantis", "astral_centaur"):
            with self.subTest(kind=kind):
                e = boss(kind)
                one = art.animation(e, 180)
                e.boss_phase = 2
                two = art.animation(e, 180)
                self.assertTrue(one[0].startswith("v3:phase1/"))
                self.assertTrue(two[0].startswith("v3:phase2/"))
                self.assertEqual(one[1][0].get_size(), two[1][0].get_size())
                self.assertGreater(one[1][0].get_bounding_rect().width, 0)
                self.assertLessEqual(art._cache_bytes, art.CACHE_BYTES)

    def test_v3_effects_resolve_and_draw(self):
        surface = pygame.Surface((100, 100), pygame.SRCALPHA)
        for key, (kind, name) in boss_fx.V3_EFFECTS.items():
            with self.subTest(key=key):
                self.assertIn("effects/" + name, art.manifest(kind)["clips"])
                with patch.object(art, "effect_frames", return_value=(surface,)):
                    boss_fx.visual_frames.cache_clear()
                    self.assertTrue(boss_fx.visual_frames(key))
        boss_fx.visual_frames.cache_clear()
        boss_fx.draw(surface, "dreadmaw_wave", (50, 50), (30, 20), .5)


if __name__ == "__main__":
    unittest.main()

