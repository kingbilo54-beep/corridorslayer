"""Boss body selection, sustained fire and explicit interruptions in PvE."""
import os
import random
import tempfile
import unittest
import atexit
import logging
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_data = tempfile.TemporaryDirectory(prefix="cs_boss_priorities_")
os.environ["CS_DATA_DIR"] = _data.name

import pygame
import boss_attack_sequences as sequences
from boss_animation import advance_boss_animation
from boss_phases import BOSS_PHASES
from enemy_animation_system import NEW_ENEMY_ANIMATIONS
from enemy_visual_transitions import hit_flash_sprite, transition_sprite
import main
import pve_system as pve

atexit.register(logging.shutdown)  # Release the Windows log handle before temp cleanup.


KINDS = sorted(set(pve.BOSS_ATTACKS) | set(sequences.BOSS_SEQUENCES) | set(BOSS_PHASES))


def make_combat(kind, phase=1):
    combat = pve.PvECombat(False)
    combat.spawn_queue = 0
    combat.main_fire_enabled = False
    combat.enemies.clear()
    combat.projectiles.clear()
    combat.player_hp = combat.max_player_hp = 1e9
    enemy = pve.Enemy("test", 1000000, 1000000, 20, 0, 0, kind,
                      x=pve.BOSS_HOLD_X.get(kind, 400), y=270, is_boss=True,
                      boss_phase=phase, enraged=phase == 2)
    enemy.base_y = 270
    enemy.visual_type = kind
    enemy.boss_sequence_wait = 0
    combat.enemies = [enemy]
    return combat, enemy


class BossPriorityTests(unittest.TestCase):
    def test_sustained_hits_do_not_restart_hurt_or_attack(self):
        rng = random.getstate()
        self.addCleanup(random.setstate, rng)
        for kind in KINDS:
            for phase in ((1, 2) if kind in BOSS_PHASES else (1,)):
                for rate in (0, 4, 30, 90):
                    with self.subTest(boss=kind, phase=phase, shots_per_second=rate):
                        random.seed(3817)
                        combat, enemy = make_combat(kind, phase)
                        last_key = ""
                        last_occurrence = 0
                        completed = []
                        original_emit = pve.emit_combat_event

                        def emit(e, event, **kwargs):
                            result = original_emit(e, event, **kwargs)
                            if e is enemy and event == "attack_complete" and result:
                                completed.append(getattr(e, "animation_attack_occurrence", 0))
                            return result

                        with patch.object(pve, "emit_combat_event", new=emit):
                            for tick in range(360):
                                shots = (3 if rate == 90 else int(rate == 30 or tick % 8 == 0)
                                         if rate else 0)
                                for n in range(shots):
                                    combat.projectiles.append(pve.Projectile(
                                        enemy.x, enemy.y, 0, 0, 1, (255, 0, 0), 3,
                                        speed=0, is_drone=rate == 90 and n == 0))
                                combat.update(1 / 30, (100, 270), [])
                                key = enemy.boss_sequence_key
                                occurrence = getattr(enemy, "animation_attack_occurrence", 0)
                                if last_key and (key != last_key or occurrence != last_occurrence):
                                    self.assertIn(last_occurrence, completed)
                                if key:
                                    self.assertNotEqual(enemy.boss_anim_state, "hurt")
                                    self.assertEqual(enemy.hurt_t, 0.)
                                last_key, last_occurrence = key, occurrence
                        self.assertGreater(getattr(enemy, "animation_attack_occurrence", 0), 0)
                        if rate:
                            self.assertLess(enemy.hp, enemy.max_hp)

    def test_idle_hit_is_bounded_even_with_continuous_fire(self):
        combat, enemy = make_combat("astral_centaur")
        combat.enemy_attacks_enabled = False
        combat.enemy_movement_enabled = False
        hurt_frames = 0
        for _ in range(150):
            combat._apply_enemy_damage(enemy, 1)
            combat.update(1 / 60, (100, 270), [])
            hurt_frames += enemy.boss_anim_state == "hurt"
        self.assertGreater(hurt_frames, 0)
        self.assertLessEqual(hurt_frames, round(pve.HURT_T_S * 60) + 1)
        self.assertGreater(enemy.hit_flash, 0)
        self.assertEqual(enemy.hp, enemy.max_hp - 150)
        for _ in range(60):
            combat.update(1 / 60, (100, 270), [])
        combat._apply_enemy_damage(enemy, 1)
        self.assertGreater(enemy.hurt_t, 0)

    def test_all_second_form_selections_and_lifecycle_are_phase_correct(self):
        with patch.object(main, "_load_new_enemy_clip", new=lambda *_: [object()] * 16):
            for kind in BOSS_PHASES:
                with self.subTest(boss=kind):
                    combat, enemy = make_combat(kind)
                    combat._apply_enemy_damage(enemy, 10**9)
                    self.assertEqual(enemy.boss_phase_state, "transforming")
                    enemy.hurt_t = .5
                    self.assertEqual(main._boss_animation_frames(enemy, kind)[0], "phase2_transform")
                    self.assertEqual(combat._apply_enemy_damage(enemy, 100), 0)
                    combat._advance_boss_phases(enemy.boss_phase_duration + .01)
                    self.assertEqual(enemy.boss_phase, 2)
                    states = NEW_ENEMY_ANIMATIONS[kind]["states"]
                    for action in sequences.BOSS_SEQUENCES.get(kind, {}).get(2, ()):
                        enemy.boss_sequence_key = action.key
                        for frame in (0, action.active_start, action.active_end, action.last - 1):
                            enemy.boss_sequence_elapsed = (frame - action.first) / action.fps
                            enemy.hurt_t = .5
                            clip = main._boss_animation_frames(enemy, kind)[0]
                            self.assertEqual(states[clip].phase, 2, (kind, action.key, frame))
                    enemy.boss_sequence_key = ""
                    enemy.boss_anim_state = "hurt"
                    clip = main._boss_animation_frames(enemy, kind)[0]
                    self.assertEqual(states[clip].phase, 2)
                    self.assertIn(clip, ("phase2_hurt", "phase2_idle"))
                    combat._apply_enemy_damage(enemy, 10**9)
                    self.assertEqual(enemy.boss_phase_state, "dying")
                    clip = main._boss_animation_frames(enemy, kind)[0]
                    self.assertEqual(states[clip].phase, 2)
                    self.assertIn(clip, ("phase2_death", "phase2_idle"))

    def test_missing_phase2_file_never_loads_phase1(self):
        combat, enemy = make_combat("astral_centaur", 2)
        enemy.boss_anim_state = "hurt"
        calls = []
        def load(kind, clip):
            calls.append(clip)
            return [] if clip == "phase2_hurt" else [object()]
        with patch.object(main, "_load_new_enemy_clip", new=load):
            self.assertEqual(main._boss_animation_frames(enemy, enemy.enemy_type)[0], "phase2_idle")
        self.assertTrue(all(name.startswith("phase2_") for name in calls))
        with patch.object(main, "_load_new_enemy_clip", new=lambda *_: []), \
             patch.object(main, "load_enemy_anim", side_effect=AssertionError("phase 1 fallback")):
            self.assertFalse(main._boss_animation_frames(enemy, enemy.enemy_type)[1])

    def test_emp_only_interrupts_existing_interruptible_windows(self):
        for kind in KINDS:
            with self.subTest(boss=kind):
                combat, enemy = make_combat(kind)
                combat.arena_tactical_enabled = True
                for _ in range(180):
                    combat.update(1 / 30, (100, 270), [])
                    if enemy.boss_sequence_key or enemy.boss_attack_phase != "rest" or enemy.active_attack:
                        break
                attack = enemy.active_attack
                if attack and attack.interruptible:
                    attack.elapsed = (attack.window_start + attack.window_end) / 2
                expected = bool(attack and attack.can_interrupt_now)
                key = enemy.boss_sequence_key
                self.assertEqual(combat.activate_emp(enemy), expected)
                if expected:
                    self.assertEqual(attack.result, "interrupted")
                else:
                    self.assertEqual(enemy.boss_sequence_key, key)

    def test_explicit_interrupts_survive_hits_for_dreadmaw_and_spire(self):
        for kind in ("dreadmaw_behemoth", "spire_walker"):
            with self.subTest(boss=kind):
                combat, enemy = make_combat(kind)
                combat.arena_tactical_enabled = True
                if kind == "dreadmaw_behemoth":
                    enemy.dreadmaw_state.rotation = 2
                    self.assertTrue(combat._start_dreadmaw_special(enemy, 100, 270))
                else:
                    pve.configure_spire_generators(enemy)
                    self.assertTrue(combat._begin_spire_weapon(enemy, 100, 270))
                attack = enemy.active_attack
                attack.elapsed = (attack.window_start + attack.window_end) / 2
                before = enemy.hp
                for _ in range(10):
                    combat._apply_enemy_damage(enemy, 1, "drone")
                    advance_boss_animation(enemy, 1 / 60)
                self.assertLess(enemy.hp, before)
                self.assertEqual(enemy.hurt_t, 0.)
                self.assertEqual(attack.state, "windup")
                self.assertTrue(combat.activate_emp(enemy))
                self.assertEqual(attack.result, "interrupted")
                self.assertNotEqual(advance_boss_animation(enemy, .01), "hurt")

    def test_form_change_never_blends_old_body_and_flash_preserves_alpha(self):
        from types import SimpleNamespace
        enemy = SimpleNamespace(boss_anim_elapsed=0., boss_anim_state="idle")
        old = pygame.Surface((3, 3), pygame.SRCALPHA, 32)
        old.fill((10, 30, 50, 180))
        new = pygame.Surface((3, 3), pygame.SRCALPHA, 32)
        new.fill((80, 90, 100, 90))
        transition_sprite(enemy, old, "idle", 1., (.5, .5), (3, 3), form=(1, "combat"))
        result = transition_sprite(enemy, new, "phase2_idle", 1.01, (.5, .5), (3, 3),
                                   form=(2, "combat"))
        self.assertIs(result, new)
        transition_sprite(enemy, old, "phase2_hurt", 1.02, (.5, .5), (3, 3), form=(2, "combat"))
        result = transition_sprite(enemy, new, "phase2_attack", 1.03, (.5, .5), (3, 3),
                                   form=(2, "combat"), protected=True)
        self.assertIs(result, new)
        flash = hit_flash_sprite(new, .15)
        self.assertEqual(flash.get_at((0, 0)).a, 90)
        self.assertGreater(flash.get_at((0, 0)).r, new.get_at((0, 0)).r)
        self.assertEqual(new.get_at((0, 0)).r, 80)

    def test_locked_hit_never_changes_damage_or_restarts_legacy_clock(self):
        combat, enemy = make_combat("brute")
        enemy.boss_attack_phase = "telegraph"
        enemy.boss_attack_timer = .5
        enemy.hurt_t = .4
        self.assertGreater(combat._apply_enemy_damage(enemy, 10), 0)
        self.assertEqual(enemy.hurt_t, 0.)
        self.assertEqual(enemy.boss_attack_timer, .5)
        self.assertEqual(advance_boss_animation(enemy, .05), "anticipation")
        self.assertEqual(enemy.boss_attack_timer, .5)
        self.assertEqual(enemy.hp, enemy.max_hp - 10)


if __name__ == "__main__":
    unittest.main()
