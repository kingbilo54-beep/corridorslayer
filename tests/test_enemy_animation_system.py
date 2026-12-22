import os
import unittest
from types import SimpleNamespace

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from enemy_animation_system import (
    NEW_ENEMY_ANIMATIONS, advance_animation_timeline, begin_attack_occurrence,
    emit_combat_event, resolve_clip,
)
from boss_animation import advance_boss_animation
import main


class AnimationTimelineTests(unittest.TestCase):
    def test_skipped_frames_still_dispatch_frame_event_once(self):
        enemy = SimpleNamespace()
        events = advance_animation_timeline(
            enemy, frame_count=8, fps=8, dt=.51,
            events=((4, "projectile_release"),), loop=False)
        self.assertEqual(events, ["projectile_release"])
        self.assertEqual(advance_animation_timeline(
            enemy, frame_count=8, fps=8, dt=.2,
            events=((4, "projectile_release"),), loop=False), [])

    def test_looping_clip_dispatches_declared_repeat_each_cycle(self):
        enemy = SimpleNamespace()
        fn = lambda dt: advance_animation_timeline(
            enemy, frame_count=4, fps=4, dt=dt,
            events=((1, "repeat_tick"),), loop=True)
        self.assertEqual(fn(.3), ["repeat_tick"])
        self.assertEqual(fn(.98), ["repeat_tick"])

    def test_loop_frame_zero_dispatches_after_each_wrap(self):
        enemy = SimpleNamespace()
        fn = lambda dt: advance_animation_timeline(
            enemy, frame_count=4, fps=4, dt=dt,
            events=((0, "loop_start"),), loop=True)
        self.assertEqual(fn(.1), ["loop_start"])
        self.assertEqual(fn(1.0), ["loop_start"])

    def test_attack_event_deduplicates_but_new_occurrence_can_repeat(self):
        enemy = SimpleNamespace()
        begin_attack_occurrence(enemy, "bite")
        self.assertFalse(emit_combat_event(enemy, "attack_prepare", attack="bite"))
        self.assertTrue(emit_combat_event(enemy, "projectile_release", attack="bite"))
        self.assertFalse(emit_combat_event(enemy, "projectile_release", attack="bite"))
        begin_attack_occurrence(enemy, "bite")
        self.assertTrue(emit_combat_event(enemy, "projectile_release", attack="bite"))
        self.assertLessEqual(len(enemy.animation_event_log), 32)

    def test_phase_animation_finishes_without_mutating_combat_values(self):
        enemy = SimpleNamespace(boss_anim_state="idle", boss_anim_elapsed=0,
                                 boss_anim_attack_t=0, boss_anim_impact_t=0,
                                 hurt_t=0, boss_attack_phase="rest",
                                 enemy_type="astral_centaur", enraged=True,
                                 boss_phase_transition_t=1.0, hp=123,
                                 max_hp=200, damage=7)
        self.assertEqual(advance_boss_animation(enemy, .4),
                         "phase2_transform")
        self.assertEqual(advance_boss_animation(enemy, .7), "phase2_idle")
        self.assertEqual((enemy.hp, enemy.max_hp, enemy.damage), (123, 200, 7))
        events = [item["event"] for item in enemy.animation_event_log]
        self.assertEqual(events.count("phase_complete"), 1)
        self.assertIn("phase2_transform", [item.get("payload", {}).get("state")
                                            for item in enemy.animation_event_log
                                            if item["event"] == "animation_state"])


class NewSetManifestTests(unittest.TestCase):
    def test_registered_sets_include_phase_and_mantis_art(self):
        self.assertEqual(set(NEW_ENEMY_ANIMATIONS), {
            "astral_centaur", "colossal_armadillo",
            "corrupted_gryphon", "dreadmaw_behemoth", "obsidian_mantis",
            "lich_dragon", "dragon", "primordial_serpent", "shadow_weave",
            "spire_walker", "void_lurker"})
        self.assertNotIn("ice_dragon", NEW_ENEMY_ANIMATIONS)

    def test_phase_transition_uses_the_authored_transformation_duration(self):
        from enemy_animation_system import phase_transition_duration
        self.assertAlmostEqual(phase_transition_duration("astral_centaur"),
                               16 / 9)
        self.assertEqual(phase_transition_duration("ice_dragon"), 0.0)

    def test_sheets_use_their_observed_grids(self):
        expected = {
            ("dragon", "hover"): (8, 4),
            ("dragon", "hover_dash"): (8, 4),
            ("dragon", "death"): (8, 4),
            ("dragon", "hurt"): (4, 4),
            ("astral_centaur", "death"): (8, 4),
            ("astral_centaur", "recovery"): (4, 4),
            ("colossal_armadillo", "death"): (4, 4),
            ("colossal_armadillo", "phase2_transform"): (4, 4),
            ("corrupted_gryphon", "fly"): (8, 4),
            ("dreadmaw_behemoth", "phase2_idle"): (4, 4),
            ("dreadmaw_behemoth", "phase2_attack"): (8, 4),
            ("dreadmaw_behemoth", "ground_attack"): (4, 4),
        }
        for (enemy, state), grid in expected.items():
            spec = NEW_ENEMY_ANIMATIONS[enemy]["states"][state]
            self.assertEqual((spec.columns, spec.rows), grid)

    def test_registered_source_assets_exist(self):
        root = os.path.dirname(os.path.dirname(__file__))
        for enemy_id, config in NEW_ENEMY_ANIMATIONS.items():
            for state, spec in config["states"].items():
                path = os.path.join(root, "new_enemy_asstes",
                                    config["folder"], spec.file)
                with self.subTest(enemy=enemy_id, state=state):
                    self.assertTrue(os.path.isfile(path), path)

    def test_every_registered_clip_loads_as_normalized_transparent_frames(self):
        for enemy_id, config in NEW_ENEMY_ANIMATIONS.items():
            for state in config["states"]:
                with self.subTest(enemy=enemy_id, state=state):
                    frames = main._load_new_enemy_clip(enemy_id, state)
                    self.assertGreaterEqual(len(frames), 2)
                    self.assertEqual(len({frame.get_size() for frame in frames}), 1)
                    self.assertTrue(all(frame.get_bounding_rect(min_alpha=8).size
                                        != (0, 0) for frame in frames))

    def test_attack_and_phase_states_select_the_registered_visual(self):
        from boss_attack_sequences import BOSS_SEQUENCES, sequence_asset, visual_clip
        from pve_system import Enemy
        for enemy_id, phases in BOSS_SEQUENCES.items():
            for phase, actions in phases.items():
                for action in actions:
                    with self.subTest(enemy=enemy_id, phase=phase, action=action.key):
                        enemy = Enemy("test", 100, 100, 10, 0, 0, enemy_id,
                                      is_boss=True, boss_phase=phase,
                                      boss_sequence_key=action.key)
                        enemy.boss_sequence_elapsed = (action.active_start-action.first)/action.fps
                        visual, frames, _fps, loop = main._boss_animation_frames(
                            enemy, sequence_asset(enemy))
                        if phase == 2 and NEW_ENEMY_ANIMATIONS[enemy_id]["states"][action.clip].phase != 2:
                            self.assertEqual(visual, "phase2_idle")
                            self.assertTrue(loop)
                            self.assertGreaterEqual(len(frames), 2)
                            continue
                        self.assertEqual(visual, action.clip)
                        self.assertEqual(len(frames), action.frames)
                        self.assertFalse(loop)
                        self.assertEqual(main._boss_animation_index(
                            enemy, visual, len(frames), loop, _fps), action.active_start)

    def test_combat_windows_drive_one_shot_visual_progress(self):
        enemy = SimpleNamespace(enemy_type="astral_centaur", enraged=False,
                                boss_attack_index=0, boss_attack_phase="telegraph",
                                boss_attack_timer=.26)
        self.assertEqual(main._boss_animation_index(
            enemy, "anticipation", 16, False, 10), 8)
        enemy.boss_attack_phase = "recovery"
        enemy.boss_attack_timer = .275
        self.assertEqual(main._boss_animation_index(
            enemy, "recovery", 16, False, 10), 8)

    def test_armadillo_guard_and_roll_use_distinct_visuals(self):
        enemy = SimpleNamespace(enemy_type="colossal_armadillo", enraged=False,
                                boss_anim_state="idle", armadillo_state="guarded",
                                armadillo_timer=2.2, move_velocity=0)
        self.assertEqual(main._boss_animation_frames(enemy, enemy.enemy_type)[0],
                         "armor_close")
        enemy.armadillo_timer = .1
        self.assertEqual(main._boss_animation_frames(enemy, enemy.enemy_type)[0],
                         "armored_idle")
        enemy.armadillo_state, enemy.boss_anim_state = "rolling", "hurt"
        enemy.hurt_t = .5
        self.assertEqual(advance_boss_animation(enemy, .05), "attack")
        self.assertEqual(enemy.hurt_t, 0.)
        self.assertEqual(main._boss_animation_frames(enemy, enemy.enemy_type)[0], "rolling")

    def test_flight_and_gallop_select_real_locomotion_clips(self):
        for enemy_id, speed, velocity, expected in (
                ("astral_centaur", 34, 60, "gallop"),
               ("colossal_armadillo", 34, 20, "walk"),
               ("dreadmaw_behemoth", 34, 20, "walk"),
                ("corrupted_gryphon", 40, 60, "fly"),
                ("corrupted_gryphon", 40, 12, "move")):
            enemy = SimpleNamespace(enemy_type=enemy_id, speed=speed,
                                    move_velocity=velocity, boss_anim_state="idle",
                                    enraged=False)
            frames, fps, state = main._boss_locomotion_animation(enemy, enemy_id)
            self.assertTrue(frames)
            self.assertGreater(fps, 0)
            self.assertEqual(state, expected)
            self.assertIs(frames, main._load_new_enemy_clip(enemy_id, state))

    def test_new_atlases_face_left_without_mirroring_legacy_art(self):
        import pygame
        surface = pygame.Surface((3, 1), pygame.SRCALPHA)
        surface.set_at((0, 0), (255, 0, 0, 255))
        for enemy_id in NEW_ENEMY_ANIMATIONS:
            left = main.orient_enemy_sprite(surface, enemy_id, 10, 0, 0, 0,
                                           new_enemy_art=True)
            right = main.orient_enemy_sprite(surface, enemy_id, 10, 0, 20, 0,
                                            new_enemy_art=True)
            self.assertEqual(left.get_at((0, 0)), surface.get_at((0, 0)))
            self.assertEqual(right.get_at((2, 0)), surface.get_at((0, 0)))

    def test_side_views_do_not_tilt_with_player_height_or_animation(self):
        import pygame
        image = pygame.Surface((5, 3), pygame.SRCALPHA)
        image.set_at((0, 0), (255, 0, 0, 255))
        image.set_at((4, 2), (0, 0, 255, 255))
        right_art = main.SIDE_VIEW_ENEMIES | main.BOSS_FACES_RIGHT
        left_art = main.ENEMY_FACES_LEFT | main.BOSS_FACES_LEFT
        for state in ("idle", "walk", "run", "fly", "attack", "recovery",
                      "phase2_transform", "death"):
            for enemy in right_art | left_art:
                for ship_y in (20, 270, 520):
                    with self.subTest(state=state, enemy=enemy, ship_y=ship_y):
                        result = main.orient_enemy_sprite(
                            image, enemy, 700, 270, 100, ship_y, state)
                        expected = (pygame.transform.flip(image, True, False)
                                    if enemy in right_art else image)
                        self.assertEqual(result.get_size(), image.get_size())
                        self.assertEqual(pygame.image.tobytes(result, "RGBA"),
                                         pygame.image.tobytes(expected, "RGBA"))
            for enemy in main.NEW_ENEMY_ANIMATIONS:
                result = main.orient_enemy_sprite(
                    image, enemy, 700, 270, 100, 520, state, new_enemy_art=True)
                self.assertEqual(pygame.image.tobytes(result, "RGBA"),
                                 pygame.image.tobytes(image, "RGBA"))
            for enemy in ("eye", "medusa", "crystal", "shadow_weave"):
                result = main.orient_enemy_sprite(
                    image, enemy, 700, 270, 100, 520, state)
                self.assertEqual(pygame.image.tobytes(result, "RGBA"),
                                 pygame.image.tobytes(image, "RGBA"))

    def test_matted_action_sheets_retain_body_without_rectangular_canvas(self):
        import numpy as np
        import pygame
        for enemy_id, state in (("dreadmaw_behemoth", "walk"),
                                ("dreadmaw_behemoth", "phase2_attack"),
                                ("corrupted_gryphon", "fly")):
            frames = main._load_new_enemy_clip(enemy_id, state)
            self.assertTrue(frames)
            alpha = pygame.surfarray.array_alpha(frames[len(frames)//3])
            self.assertGreater(float((alpha > 24).mean()), .08)
            self.assertEqual(int(alpha[0, 0]), 0)
            self.assertEqual(int(alpha[-1, -1]), 0)

    def test_actual_attack_keys_map_to_authored_frames(self):
        for enemy_id, config in NEW_ENEMY_ANIMATIONS.items():
            for attack, state in config.get("attacks", {}).items():
                with self.subTest(enemy=enemy_id, attack=attack):
                    resolved = resolve_clip(enemy_id, "attack", attack)
                    self.assertIsNotNone(resolved)
                    self.assertEqual(resolved[2], state)

    def test_unfinished_sets_keep_legacy_fallback(self):
        self.assertIsNone(resolve_clip("ice_dragon", "attack"))


class LocomotionSynchronizationTests(unittest.TestCase):
    def test_gait_follows_distance_at_different_tick_rates(self):
        phases = []
        for hz in (30, 60, 144):
            enemy = SimpleNamespace(enemy_type="astral_centaur", speed=34,
                                    vx=-34, move_velocity=0, boss_anim_state="idle")
            for _ in range(hz):
                advance_boss_animation(enemy, 1 / hz)
            phases.append(enemy.boss_gait_phase)
        for phase in phases:
            self.assertAlmostEqual(phase, .34)

    def test_stationary_and_action_states_do_not_use_walk(self):
        enemy = SimpleNamespace(enemy_type="colossal_armadillo", speed=34,
                                vx=0, move_velocity=40, boss_anim_state="idle")
        self.assertIsNone(main._boss_locomotion_animation(enemy, enemy.enemy_type))
        enemy.vx = 30
        enemy.boss_anim_state = "attack"
        self.assertIsNone(main._boss_locomotion_animation(enemy, enemy.enemy_type))

    def test_return_and_phase_two_use_movement_art(self):
        for name in ("astral_centaur", "colossal_armadillo", "dreadmaw_behemoth"):
            enemy = SimpleNamespace(enemy_type=name, speed=34, vx=30,
                                    move_velocity=0, boss_anim_state="idle", enraged=True)
            frames, _, state = main._boss_locomotion_animation(enemy, name)
            self.assertTrue(frames)
            self.assertEqual(state, "walk")

    def test_roll_frames_follow_position_not_timer(self):
        enemy = SimpleNamespace(enemy_type="colossal_armadillo",
                                armadillo_state="rolling", armadillo_roll_start_x=700,
                                armadillo_roll_target_x=200, x=575, armadillo_timer=0)
        self.assertEqual(main._boss_animation_index(enemy, "rolling", 32, True, 14), 8)
        enemy.x = 325
        self.assertEqual(main._boss_animation_index(enemy, "rolling", 32, True, 14), 24)

    def test_gryphon_uses_airborne_clips(self):
        enemy = SimpleNamespace(enemy_type="corrupted_gryphon", speed=40,
                                vx=-50, boss_anim_state="idle", enraged=True)
        self.assertEqual(main._boss_locomotion_animation(enemy, enemy.enemy_type)[2], "fly")
        enemy.vx = -15
        self.assertEqual(main._boss_locomotion_animation(enemy, enemy.enemy_type)[2], "move")
        enemy.vx = 0
        self.assertIsNone(main._boss_locomotion_animation(enemy, enemy.enemy_type))

    def test_stalker_stride_is_distance_based(self):
        enemy = SimpleNamespace(enemy_type="stalker", x=700)
        first = main.grounded_enemy_frame(enemy, 24)
        enemy.x -= 35
        self.assertEqual(main.grounded_enemy_frame(enemy, 24), (first + 6) % 24)
        enemy.enemy_type = "medusa"
        self.assertIsNone(main.grounded_enemy_frame(enemy, 24))

    def test_dreadmaw_skips_damaged_walk_cells(self):
        enemy = SimpleNamespace(enemy_type="dreadmaw_behemoth", boss_gait_phase=.35)
        index = main._boss_animation_index(enemy, "walk", 32, True, 11)
        self.assertIn(index, main.DREADMAW_WALK_CELLS)


if __name__ == "__main__":
    unittest.main()
