import unittest
from types import SimpleNamespace
import os
import tempfile
import json
import hashlib

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_test_data = tempfile.TemporaryDirectory(prefix="corridor_boss_anim_tests_")
os.environ.setdefault("CS_DATA_DIR", _test_data.name)
import pygame
pygame.init()
pygame.display.set_mode((1, 1))

from boss_animation import advance_boss_animation
from enemy_animation_system import NEW_ENEMY_ANIMATIONS
import pve_system as pve
from main import (BOSS_ART_DIRS, BOSS_FACES_LEFT, BOSS_FACES_RIGHT,
                  BOSS_GIF_IDLE_TYPES,
                  BOSS_IDLE_SHEETS, BOSS_VALID_PHASE2_FORMS,
                  _crop_frames_shared_alpha_bounds,
                  _boss_animation_frames, _dragon_extra_state, _load_boss_art_frames,
                  _enemy_anim_fps, _state_anim_idx, enemy_rotated,
                  load_enemy_anim)
from animated_gif import AnimatedGifBackground


class BossAnimationStateTests(unittest.TestCase):
    def enemy(self, **overrides):
        values = dict(
            enemy_type="astral_centaur", hurt_t=0.0,
            boss_anim_state="idle", boss_anim_elapsed=0.0,
            boss_anim_attack_t=0.0, boss_anim_impact_t=0.0,
            boss_attack_phase="rest",
            breath_phase=0, atk_kind=0, atk_t=0.0,
        )
        values.update(overrides)
        return SimpleNamespace(**values)

    def test_attack_phase_map(self):
        e = self.enemy(boss_attack_phase="telegraph")
        self.assertEqual(advance_boss_animation(e, .05), "anticipation")
        self.assertEqual(e.boss_anim_elapsed, 0.0)
        self.assertEqual(advance_boss_animation(e, .05), "anticipation")
        self.assertAlmostEqual(e.boss_anim_elapsed, .05)
        e.boss_attack_phase = "fire"
        self.assertEqual(advance_boss_animation(e, .05), "attack")
        self.assertEqual(e.boss_anim_elapsed, 0.0)

    def test_impact_window_and_recovery(self):
        e = self.enemy(boss_attack_phase="recovery", boss_anim_impact_t=.1)
        self.assertEqual(advance_boss_animation(e, .04), "impact")
        self.assertEqual(advance_boss_animation(e, .08), "recovery")

    def test_projectile_release_runs_attack_then_impact_before_recovery(self):
        e = self.enemy(boss_attack_phase="recovery", boss_anim_attack_t=.1)
        self.assertEqual(advance_boss_animation(e, .05), "attack")
        self.assertEqual(advance_boss_animation(e, .05), "attack")
        self.assertEqual(advance_boss_animation(e, .05), "impact")
        self.assertEqual(advance_boss_animation(e, .08), "recovery")

    def test_attack_has_priority_and_idle_can_show_hurt(self):
        e = self.enemy(hurt_t=.2, boss_attack_phase="telegraph")
        self.assertEqual(advance_boss_animation(e, .05), "anticipation")
        self.assertEqual(e.hurt_t, 0.)
        e.boss_attack_phase = "fire"
        e.hurt_t = .2
        self.assertEqual(advance_boss_animation(e, .05), "attack")
        e.boss_attack_phase, e.hurt_t = "rest", .2
        self.assertEqual(advance_boss_animation(e, .05), "hurt")

    def test_dragon_breath_states(self):
        e = self.enemy(enemy_type="dragon", breath_phase=1)
        self.assertEqual(advance_boss_animation(e, .1), "anticipation")
        e.breath_phase = 2
        self.assertEqual(advance_boss_animation(e, .1), "attack")
        e.breath_phase = 0
        self.assertEqual(advance_boss_animation(e, .1), "idle")

    def test_dragon_extra_attack_states(self):
        e = self.enemy(enemy_type="dragon", atk_kind=3, atk_t=.4)
        self.assertEqual(advance_boss_animation(e, .1), "anticipation")
        e.atk_t = 0.0
        self.assertEqual(advance_boss_animation(e, .1), "attack")

    def test_non_negative_clock_and_pause_by_no_tick(self):
        e = self.enemy(boss_attack_phase="fire")
        advance_boss_animation(e, .2)
        before = e.boss_anim_elapsed
        self.assertEqual(advance_boss_animation(e, 0.0), "attack")
        self.assertEqual(e.boss_anim_elapsed, before)
        self.assertEqual(advance_boss_animation(e, -1.0), "attack")
        self.assertEqual(e.boss_anim_elapsed, before)

    def test_alpha_crop_uses_one_shared_frame_rectangle(self):
        a = pygame.Surface((40, 30), pygame.SRCALPHA)
        b = pygame.Surface((40, 30), pygame.SRCALPHA)
        pygame.draw.rect(a, (255, 255, 255, 255), (10, 8, 8, 10))
        pygame.draw.rect(b, (255, 255, 255, 255), (14, 6, 8, 12))
        cropped = _crop_frames_shared_alpha_bounds([a, b])
        self.assertEqual(cropped[0].get_size(), cropped[1].get_size())
        rect_a = cropped[0].get_bounding_rect(min_alpha=8)
        rect_b = cropped[1].get_bounding_rect(min_alpha=8)
        self.assertEqual(rect_a.x, 2)
        self.assertEqual(rect_b.x, 6)
        self.assertGreater(cropped[0].get_width(), rect_b.right)

    def test_all_ten_boss_idle_sequences_load_as_normalized_frames(self):
        for boss_type in BOSS_IDLE_SHEETS:
            with self.subTest(boss=boss_type):
                frames = load_enemy_anim(boss_type, "idle")
                self.assertEqual(len(frames),
                                 16 if boss_type in NEW_ENEMY_ANIMATIONS else
                                 32 if boss_type in BOSS_GIF_IDLE_TYPES else 8)
                self.assertEqual(len({frame.get_size() for frame in frames}), 1)

    def test_imported_v6_gif_idles_keep_all_frames_and_authored_cadence(self):
        for boss_type in BOSS_GIF_IDLE_TYPES - set(NEW_ENEMY_ANIMATIONS):
            with self.subTest(boss=boss_type):
                frames = load_enemy_anim(boss_type, "idle")
                self.assertEqual(len(frames), 32)
                self.assertTrue(all(frame.get_bounding_rect().size != (0, 0)
                                    for frame in frames))
                self.assertEqual(len({hashlib.sha1(
                    pygame.image.tobytes(frame, "RGBA")).digest()
                    for frame in frames}), 32)
                self.assertEqual(frames[0].get_at((0, 0)).a, 0)
                self.assertAlmostEqual(_enemy_anim_fps(boss_type, "idle"),
                                       1000 / 60, places=5)
                enemy = SimpleNamespace(enemy_type=boss_type,
                                        boss_anim_state="idle", hurt_t=0.0,
                                        enraged=False)
                state, rendered_frames, fps, loop = _boss_animation_frames(
                    enemy, boss_type)
                self.assertEqual(state, "idle")
                self.assertIs(rendered_frames, frames)
                self.assertAlmostEqual(fps, 1000 / 60, places=5)
                self.assertTrue(loop)
        for boss_type in {"shadow_weave"}:
            with self.subTest(boss=boss_type):
                spec = NEW_ENEMY_ANIMATIONS[boss_type]["states"]["idle"]
                self.assertEqual(len(load_enemy_anim(boss_type, "idle")), spec.columns * spec.rows)
                self.assertEqual(spec.fps, 8.0)

    def test_all_present_boss_art_strips_load_as_transparent_frames(self):
        for boss_type in BOSS_ART_DIRS:
            for asset in ("damage_taken", "phase2_form", "skill1", "skill2"):
                with self.subTest(boss=boss_type, asset=asset):
                    frames = _load_boss_art_frames(boss_type, asset)
                    self.assertEqual(len(frames), 8)
                    self.assertGreater(frames[0].get_bounding_rect().width, 0)
                    self.assertEqual(frames[0].get_at((0, 0)).a, 0)

    def test_boss_skill_illustrations_are_not_used_as_body_animation(self):
        # Legacy bosses without authored body sequences retain their idle
        # body instead of substituting a composite skill illustration.
        from boss_attack_sequences import BOSS_SEQUENCES
        for boss_type, attacks in pve.BOSS_ATTACKS.items():
            if boss_type not in BOSS_ART_DIRS or boss_type in BOSS_SEQUENCES:
                continue
            for attack in attacks:
                with self.subTest(boss=boss_type, attack=attack["name"]):
                    enemy = SimpleNamespace(
                        enemy_type=boss_type,
                        boss_anim_state="attack",
                        boss_attack_key=attack["name"],
                        hurt_t=0.0,
                        enraged=False,
                    )
                    state, frames, _fps, _loop = _boss_animation_frames(
                        enemy, boss_type)
                    self.assertEqual(state, "idle")
                    self.assertIs(frames, load_enemy_anim(boss_type, "idle"))

    def test_composite_damage_strips_are_never_substituted_for_boss_body(self):
        for boss_type in BOSS_ART_DIRS:
            with self.subTest(boss=boss_type):
                is_new_set = "hurt" in NEW_ENEMY_ANIMATIONS.get(
                    boss_type, {}).get("states", {})
                enemy = SimpleNamespace(enemy_type=boss_type,
                                        boss_anim_state=("hurt" if is_new_set else "idle"), hurt_t=.2,
                                        enraged=False)
                state, frames, _fps, _loop = _boss_animation_frames(
                    enemy, boss_type)
                if is_new_set:
                    self.assertEqual(state, "hurt")
                    self.assertGreaterEqual(len(frames), 2)
                else:
                    self.assertEqual(state, "idle")
                    self.assertIs(frames, load_enemy_anim(boss_type, "idle"))

    def test_only_visually_verified_phase_forms_replace_the_boss_body(self):
        from boss_phases import BOSS_PHASES
        self.assertTrue({"astral_centaur", "colossal_armadillo",
                         "corrupted_gryphon", "dreadmaw_behemoth",
                         "obsidian_mantis", "void_lurker"} <= set(BOSS_PHASES))
        for boss_type in BOSS_ART_DIRS:
            enemy = SimpleNamespace(enemy_type=boss_type,
                                    boss_anim_state="idle", hurt_t=0.0,
                                    is_boss=True, boss_phase=2,
                                    boss_phase_state="combat", enraged=True)
            state, frames, _fps, _loop = _boss_animation_frames(enemy, boss_type)
            with self.subTest(boss=boss_type):
                if boss_type in ("void_lurker", "lich_dragon") or (boss_type in BOSS_PHASES
                        and "phase2_idle" in NEW_ENEMY_ANIMATIONS.get(
                            boss_type, {}).get("states", {})):
                    self.assertEqual(state, "phase2_idle")
                    self.assertGreaterEqual(len(frames), 2)
                else:
                    self.assertEqual(state, "idle")
                    self.assertIs(frames, load_enemy_anim(boss_type, "idle"))

    def test_boss_facing_is_applied_once_from_player_side(self):
        surface = pygame.Surface((3, 1), pygame.SRCALPHA)
        surface.set_at((0, 0), (255, 0, 0, 255))
        surface.set_at((2, 0), (0, 0, 255, 255))
        for boss_type in BOSS_IDLE_SHEETS:
            with self.subTest(boss=boss_type):
                points_left = enemy_rotated(surface, boss_type, 100, 100,
                                            20, 100)
                points_right = enemy_rotated(surface, boss_type, 100, 100,
                                             180, 100)
                if boss_type in BOSS_FACES_RIGHT:
                    self.assertEqual(points_left.get_at((0, 0))[:3],
                                     (0, 0, 255))
                    self.assertEqual(points_right.get_at((0, 0))[:3],
                                     (255, 0, 0))
                elif boss_type in BOSS_FACES_LEFT:
                    self.assertEqual(points_left.get_at((0, 0))[:3],
                                     (255, 0, 0))
                    self.assertEqual(points_right.get_at((0, 0))[:3],
                                     (0, 0, 255))
                else:
                    self.assertEqual(points_left.get_at((0, 0))[:3],
                                     (255, 0, 0))
                    self.assertEqual(points_right.get_at((0, 0))[:3],
                                     (255, 0, 0))

    def test_asset_registry_runtime_paths_exist(self):
        root = os.path.dirname(os.path.dirname(__file__))
        registry_path = os.path.join(root, "enemy_asset_registry.json")
        with open(registry_path, encoding="utf-8") as stream:
            registry = json.load(stream)
        self.assertEqual(len(registry["enemies"]), 28)
        registered_ids = {entry["id"] for entry in registry["enemies"]}
        self.assertTrue(set(registry["summary"]["campaign_boss_ids"])
                        <= registered_ids)
        for group, paths in registry["asset_inventory"].items():
            for path in paths:
                with self.subTest(inventory=group, path=path):
                    self.assertTrue(os.path.isfile(os.path.join(root, path)),
                                    path)
        for entry in registry["enemies"]:
            paths = [entry["assets"].get(key) for key in (
                "portrait", "sprite_metadata", "idle_source_sheet",
                "source_gif", "boss_art_dir")]
            paths.extend(state.get("source") for state in
                         entry["animation_states"].values())
            paths.extend(attack.get("source") for attack in
                         entry.get("attacks", {}).values())
            for path in filter(None, paths):
                if "numbered PNG sequence" in path:
                    continue
                if "{index}" in path:
                    path = path.replace("{index}", "0")
                with self.subTest(enemy=entry["id"], path=path):
                    self.assertTrue(os.path.exists(os.path.join(root, path)),
                                    path)

    def test_new_enemy_atlases_expose_each_authored_state(self):
        for enemy_type, expected in (("brute", (6, 6, 8, 4)),
                                     ("skitter", (16, 32, 16, 8))):
            with self.subTest(enemy=enemy_type):
                actual = tuple(len(load_enemy_anim(enemy_type, state))
                               for state in ("idle", "move", "attack", "hurt"))
                self.assertEqual(actual, expected)

    def test_normal_enemy_uses_its_combat_clock_for_animation(self):
        normal = self.enemy(anim_elapsed=.25, is_boss=False)
        boss = self.enemy(anim_elapsed=.25, boss_anim_elapsed=.5, is_boss=True)
        self.assertEqual(_state_anim_idx(normal, 24, loop=True, fps=12), 3)
        self.assertEqual(_state_anim_idx(boss, 24, loop=True, fps=12), 6)

    def test_gif_loads_all_frames_and_uses_authored_frame_delay(self):
        gif = AnimatedGifBackground.load(os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "Bruecke_Hyperlapse_Loop.gif"))
        self.assertEqual(len(gif.frames), 72)
        self.assertAlmostEqual(gif.duration, 4.32, places=2)
        self.assertEqual(gif.frame_index(0.0), 0)
        self.assertEqual(gif.frame_index(.061), 1)
        self.assertEqual(gif.frame_index(gif.duration), 0)

    def test_dragon_attack3_has_explicit_idle_animation_fallback(self):
        # Legacy extra-attack presentation remains callable, but the new
        # dragon combat route must not dispatch these extra attacks.
        dragon = SimpleNamespace(atk_kind=3)
        state = _dragon_extra_state(dragon, clock_ms=1000)
        self.assertIn(state, ("attack3", "attack3_fallback"))
        dragon.atk_kind = 0
        self.assertEqual(_dragon_extra_state(dragon, clock_ms=1001), state)


if __name__ == "__main__":
    unittest.main()
