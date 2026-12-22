import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("CS_DATA_DIR", tempfile.mkdtemp(prefix="cs_new_sets_"))

from PIL import Image
import boss_attack_sequences as sequences
import boss_fx
from enemy_animation_system import NEW_ENEMY_ANIMATIONS
import pve_system as pve


KINDS = ("primordial_serpent", "shadow_weave", "spire_walker", "void_lurker")


class NewEnemySetTests(unittest.TestCase):
    def test_source_grids_and_alpha(self):
        root = Path(__file__).resolve().parents[1] / "new_enemy_asstes"
        for kind in KINDS:
            config = NEW_ENEMY_ANIMATIONS[kind]
            for spec in set(config["states"].values()):
                with self.subTest(kind=kind, file=spec.file):
                    with Image.open(root / config["folder"] / spec.file) as image:
                        self.assertEqual(image.mode, "RGBA")
                        self.assertEqual(image.width % spec.columns, 0)
                        self.assertEqual(image.height % spec.rows, 0)
                        self.assertEqual(image.getchannel("A").getextrema()[0], 0)

    def test_every_new_action_uses_its_own_form_and_real_effect(self):
        for kind in KINDS:
            for phase, actions in sequences.BOSS_SEQUENCES[kind].items():
                self.assertTrue(actions)
                for action in actions:
                    with self.subTest(kind=kind, phase=phase, action=action.key):
                        specs = NEW_ENEMY_ANIMATIONS[kind]["states"]
                        self.assertEqual(specs[action.clip].phase, phase)
                        self.assertEqual(specs[action.clip].columns * specs[action.clip].rows,
                                         action.frames)
                        for clip in sequences.SUPPORT_CLIPS.get(action.key, ()):
                            if clip:
                                self.assertIn(clip, specs)
                        for key in (action.fx, action.impact_fx):
                            if key:
                                path = boss_fx.SHEETS[key][0]
                                self.assertTrue((boss_fx.ROOT / path).is_file())
                                self.assertTrue(path.startswith(NEW_ENEMY_ANIMATIONS[kind]["folder"] + "/"))

    def test_new_forms_transform_before_death(self):
        for kind in KINDS:
            with self.subTest(kind=kind):
                combat = pve.PvECombat(False)
                combat.enemies.clear()
                enemy = pve.Enemy("test", 1000, 1000, 20, 0, 0, kind,
                                  x=500, y=270, is_boss=True)
                combat.enemies = [enemy]
                combat._apply_enemy_damage(enemy, 100000)
                self.assertEqual(enemy.boss_phase_state, "transforming")
                self.assertEqual(combat._apply_enemy_damage(enemy, 100000), 0)
                combat._advance_boss_phases(enemy.boss_phase_duration + .01)
                self.assertEqual((enemy.boss_phase, enemy.hp), (2, enemy.max_hp))
                combat._apply_enemy_damage(enemy, 100000)
                self.assertEqual(enemy.boss_phase_state, "dying")
                self.assertIn(enemy, combat.enemies)

    def test_spire_loses_pending_energy_attack_without_generators(self):
        combat = pve.PvECombat(False)
        enemy = pve.Enemy("test", 1000, 1000, 20, 0, 0, "spire_walker",
                          x=500, y=270, is_boss=True)
        pve.configure_spire_generators(enemy)
        enemy.boss_sequence_key = "spire_beam"
        for module in enemy.boss_modules:
            module.destroyed = True
        combat._update_spire_walker(enemy, 100, 270, .1)
        self.assertFalse(enemy.boss_sequence_key)
        self.assertFalse(combat.boss_active_beams)

    def test_single_form_with_death_sheet_waits_for_death_animation(self):
        combat = pve.PvECombat(False)
        combat.enemies.clear()
        enemy = pve.Enemy("Ice", 100, 100, 20, 0, 0, "dragon",
                          x=500, y=270, is_boss=True)
        combat.enemies = [enemy]
        combat._apply_enemy_damage(enemy, 1000)
        self.assertEqual(enemy.boss_phase_state, "dying")
        self.assertIn(enemy, combat.enemies)
        combat._advance_boss_phases(enemy.boss_phase_duration + .01)
        self.assertNotIn(enemy, combat.enemies)
