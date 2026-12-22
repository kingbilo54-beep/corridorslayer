import os
import unittest
from types import SimpleNamespace

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import main
from enemy_animation_system import attack_visual_frame, legacy_attack_frame, resolve_clip
from enemy_visual_transitions import align_shard_attack


class AttackAnimationRoutingTests(unittest.TestCase):
    def test_authored_attacks_and_phase_two_are_distinct(self):
        cases = {
            "astral_centaur": {"astral_lances": "ranged_attack", "starfall_fan": "charge_attack"},
            "colossal_armadillo": {"armadillo_roll": "rolling"},
            "corrupted_gryphon": {"talon_dive": "dive_attack", "wing_sweep": "attack2"},
            "dreadmaw_behemoth": {"maw_barrage": "energy_discharge", "shock_ring": "ground_attack"},
        }
        for enemy, attacks in cases.items():
            for key, clip in attacks.items():
                with self.subTest(enemy=enemy, attack=key):
                    self.assertEqual(resolve_clip(enemy, "attack", key, 1)[2], clip)
        self.assertEqual(resolve_clip("dreadmaw_behemoth", "attack", "shock_ring", 2)[2],
                         "phase2_attack")

    def test_action_segments_do_not_replay_preparation(self):
        for state, expected in (("anticipation", (0, 3)), ("attack", (4, 11))):
            got = tuple(attack_visual_frame("corrupted_gryphon", "wing_sweep",
                                            state, "attack2", 16, p) for p in (0, 1))
            self.assertEqual(got, expected)
        self.assertEqual(attack_visual_frame("dreadmaw_behemoth", "shock_ring",
                                             "recovery", "ground_attack", 16, 1), 15)
        self.assertEqual([legacy_attack_frame(8, state, 1) for state in
                          ("anticipation", "attack", "impact", "recovery")], [1, 4, 4, 7])

    def test_legacy_boss_uses_combat_phase_for_single_strip(self):
        enemy = SimpleNamespace(enemy_type="brute", boss_anim_state="recovery",
                                boss_attack_index=0, boss_attack_timer=0)
        self.assertEqual(main._boss_animation_index(enemy, "attack", 8, False, 10), 7)
        enemy.boss_anim_state = "impact"
        self.assertEqual(main._boss_animation_index(enemy, "attack", 8, False, 10), 4)

    def test_wave_gap_does_not_restart_the_strike(self):
        enemy = SimpleNamespace(enemy_type="astral_centaur", boss_anim_state="attack",
                                boss_attack_key="astral_lances", boss_anim_elapsed=0,
                                boss_anim_attack_t=0)
        self.assertEqual(main._boss_animation_index(enemy, "ranged_attack", 16, False, 12), 11)
        enemy.boss_anim_attack_t = .18
        self.assertEqual(main._boss_animation_index(enemy, "ranged_attack", 16, False, 12), 8)

    def test_dragon_extra_uses_charge_and_return_not_beam(self):
        enemy = SimpleNamespace(atk_kind=2, atk_t=main.pve_sys.BOMB_TELEGRAPH_S)
        main._dragon_extra_state(enemy, 1000)
        self.assertEqual(main._dragon_extra_body_frame(enemy, range(8), 1000),
                         ("extra_charge", 0))
        enemy.atk_kind = 0
        self.assertEqual(main._dragon_extra_state(enemy, 1200), "attack2")
        self.assertEqual(main._dragon_extra_body_frame(enemy, range(8), 1200)[0],
                         "extra_recovery")
        self.assertIsNone(main._dragon_extra_state(enemy, 1500))

    def test_shard_flash_moves_without_mutating_original(self):
        idle = pygame.Surface((10, 10), pygame.SRCALPHA)
        idle.fill((80, 80, 80, 255), (2, 2, 6, 6))
        attack = idle.copy()
        attack.set_at((0, 4), (0, 255, 0, 255))
        result = align_shard_attack(attack, idle)
        self.assertEqual(result.get_at((9, 4)), (0, 255, 0, 255))
        self.assertEqual(result.get_at((0, 4)).a, 0)
        self.assertEqual(attack.get_at((0, 4)), (0, 255, 0, 255))
        self.assertIs(align_shard_attack(attack, idle), result)

    def test_astral_attack_does_not_expose_transparent_blue_pixels(self):
        import numpy as np
        pygame.display.init()
        if not pygame.display.get_surface():
            pygame.display.set_mode((1, 1))
        for clip in ("ranged_attack", "charge_attack"):
            for frame in main._load_new_enemy_clip("astral_centaur", clip):
                rgb = pygame.surfarray.array3d(frame).astype(np.int16)
                alpha = pygame.surfarray.array_alpha(frame)
                blue = ((rgb[:, :, 2] > 180) & (rgb[:, :, 0] < 45)
                        & (rgb[:, :, 1] < 65) & (alpha > 80))
                self.assertFalse(blue.any())
