import os
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("CS_DATA_DIR", tempfile.mkdtemp(prefix="cs_sequences_"))

import boss_attack_sequences as sequences
import pve_system as pve


class BossSequenceTests(unittest.TestCase):
    def make_boss(self, kind, phase):
        combat = pve.PvECombat(False)
        combat.spawn_queue = 0
        combat.enemies.clear()
        combat.projectiles.clear()
        enemy = pve.Enemy("test", 1000, 1000, 20, 0, 0, kind,
                          x=pve.BOSS_HOLD_X.get(kind, 400), y=270, is_boss=True,
                          boss_phase=phase)
        enemy.base_y = 270
        enemy.visual_type = kind
        enemy.boss_sequence_wait = 0
        combat.enemies = [enemy]
        return combat, enemy

    def test_every_action_uses_only_its_declared_mechanic(self):
        for kind, phases in sequences.BOSS_SEQUENCES.items():
            for phase, actions in phases.items():
                for index, action in enumerate(actions):
                    with self.subTest(kind=kind, phase=phase, action=action.key):
                        combat, enemy = self.make_boss(kind, phase)
                        enemy.boss_sequence_cursor = index
                        hits = []
                        amounts = []
                        def damage(amount, x, y, **kwargs):
                            hits.append(action.stage(enemy.boss_sequence_elapsed))
                            amounts.append(amount)
                            return amount
                        with patch.object(combat, "_apply_player_damage", side_effect=damage):
                            for _ in range(500):
                                combat.boss_active_beams.clear()
                                combat._update_authored_boss(enemy, 100, 270, .01)
                                if not enemy.boss_sequence_key:
                                    break
                            else:
                                self.fail("Action did not finish")
                        releases = len(action.releases) or 1
                        self.assertEqual(len(combat.projectiles), releases if action.kind == "projectile" else 0)
                        if action.kind == "beam":
                            self.assertGreater(len(hits), 1)
                            self.assertAlmostEqual(sum(amounts), enemy.damage * 1.125)
                            self.assertTrue(all(h in ("active", "recovery") for h in hits))
                        elif action.kind in ("contact", "dive", "teleport", "ground"):
                            self.assertEqual(len(hits), len(action.hits) or 1)
                            self.assertTrue(all(h in ("active", "recovery") for h in hits))
                        else:
                            self.assertFalse(hits)
                        events = [entry["event"] for entry in enemy.animation_event_log]
                        self.assertEqual(events.count("attack_active"), 1)
                        self.assertEqual(events.count("projectile_release"),
                                         releases if action.kind == "projectile" else 0)
                        self.assertEqual(events.count("beam_activate"), int(action.kind == "beam"))
                        self.assertEqual(events.count("beam_deactivate"), int(action.kind == "beam"))
                        self.assertEqual(events.count("attack_complete"), 1)

    def test_legacy_salvos_and_extras_never_run_for_owned_phase(self):
        for kind, phases in sequences.BOSS_SEQUENCES.items():
            for phase in phases:
                with self.subTest(kind=kind, phase=phase):
                    combat, enemy = self.make_boss(kind, phase)
                    with patch.object(combat, "_update_boss_attack", side_effect=AssertionError), \
                         patch.object(combat, "_boss_extra_attack", side_effect=AssertionError), \
                         patch.object(combat, "_dragon_breath", side_effect=AssertionError):
                        for _ in range(50):
                            combat.update(.05, (100, 270), [])
                    self.assertFalse(combat.boss_bombs)
                    self.assertFalse(combat.boss_spikes)

    def test_transformation_cancels_action_and_blocks_legacy_entrypoints(self):
        combat, enemy = self.make_boss("dreadmaw_behemoth", 1)
        combat._update_authored_boss(enemy, 100, 270, .1)
        combat._apply_enemy_damage(enemy, 10000)
        self.assertEqual(enemy.boss_phase_state, "transforming")
        self.assertFalse(enemy.boss_sequence_key)
        combat._update_authored_boss(enemy, 100, 270, 10)
        combat._fire_boss_attack(enemy, pve.BOSS_ATTACKS[enemy.enemy_type][0], 100, 270)
        self.assertFalse(combat.projectiles)
        self.assertFalse(combat.boss_active_beams)

    def test_all_profiles_have_valid_body_and_effect_assets(self):
        from enemy_animation_system import NEW_ENEMY_ANIMATIONS
        from boss_fx import SHEETS, ROOT
        for kind, phases in sequences.BOSS_SEQUENCES.items():
            asset = kind
            for actions in phases.values():
                for action in actions:
                    self.assertIn(action.clip, NEW_ENEMY_ANIMATIONS[asset]["states"])
                    self.assertLess(action.first, action.active_start)
                    self.assertLess(action.active_start, action.active_end)
                    self.assertLess(action.active_end, action.last)
                    for fx in (action.fx, action.impact_fx):
                        if fx:
                            self.assertTrue((ROOT / SHEETS[fx][0]).is_file())

    def test_dreadmaw_effects_use_complete_sprite_cells(self):
        from boss_fx import SHEETS, frames
        # The source contains four complete sprites per row. Splitting each
        # sprite into two cells visibly cuts the wave and impact in half.
        for key in ("dreadmaw_wave", "dreadmaw_impact"):
            self.assertEqual(SHEETS[key][1:], (4, 4))
            self.assertEqual(len(frames(key)), 16)
        self.assertEqual(frames("dreadmaw_wave")[0].get_at((0, 0)).a, 0)

    def test_tail_strike_uses_rear_and_keeps_facing_during_pass(self):
        combat, enemy = self.make_boss("primordial_serpent", 1)
        enemy.boss_sequence_cursor = 2
        combat._update_authored_boss(enemy, 100, 270, .01)
        self.assertFalse(enemy.boss_sequence_facing_right)
        rear = pve.authored_strike_shape(enemy, 100, "tail")
        front = pve.authored_strike_shape(enemy, 100, "front")
        self.assertGreater(min(r[0] for r in rear), max(r[2] for r in front))
        # Passing the target must not flip the body or move the tail to its head.
        enemy.x = 50
        self.assertEqual(pve.authored_strike_shape(enemy, 200, "tail"), rear)
        combat._apply_enemy_damage(enemy, enemy.max_hp * 10)
        self.assertIsNone(enemy.boss_sequence_facing_right)


if __name__ == "__main__":
    unittest.main()
