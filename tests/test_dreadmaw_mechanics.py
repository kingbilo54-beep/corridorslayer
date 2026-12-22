"""Dreadmaw integration and main-cannon pause regressions."""
import os
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("CS_DATA_DIR", tempfile.mkdtemp(prefix="cs_dreadmaw_"))

import pve_system as pve
import dreadmaw_mechanics as dm
import boss_phases


class DreadmawTests(unittest.TestCase):
    def setUp(self):
        self.combat = pve.PvECombat(False, campaign_id=5, stage_id=15)
        self.combat.spawn_queue = 0
        self.combat._spawn_single_enemy()
        self.boss = self.combat.enemies[0]
        self.boss.x = pve.BOSS_HOLD_X[self.boss.enemy_type]
        self.boss.y = self.boss.base_y = 270.
        self.state = self.boss.dreadmaw_state
        self.combat.player_hp = self.combat.max_player_hp

    def start(self, action, phase=1):
        self.boss.boss_phase = phase
        self.state.rotation = 2
        self.state.last_special = "drain" if action == "absorb" else "absorb"
        self.assertTrue(self.combat._start_dreadmaw_special(self.boss, 100., 270.))
        self.assertEqual(self.state.action, action)

    def test_absorption_consumes_piercing_but_not_drone(self):
        self.start("absorb")
        self.combat._update_dreadmaw_special(self.boss, 100., 270., dm.CONFIG.absorb_prepare)
        self.assertTrue(self.state.absorbing)
        x, y = self.boss.x, self.boss.y
        self.combat.projectiles = [
            pve.Projectile(x, y, 0, 0, 20, (0, 255, 0), 4, speed=0, piercing=True),
            pve.Projectile(x, y, 0, 0, 20, (0, 255, 0), 4, speed=0, is_drone=True)]
        hp = self.boss.hp
        self.combat.update(.01, (100, 270), [])
        self.assertEqual(self.state.energy, 20)
        self.assertLess(self.boss.hp, hp)
        self.assertFalse(any(p.piercing for p in self.combat.projectiles))

    def test_discharge_is_capped_and_recovery_blocks_other_attacks(self):
        self.start("absorb")
        self.state.energy = self.boss.max_hp * 10
        self.combat._update_dreadmaw_special(self.boss, 100., 270., dm.CONFIG.absorb_prepare)
        self.state.energy = self.boss.max_hp * 10
        self.combat._update_dreadmaw_special(self.boss, 100., 270., dm.CONFIG.absorb_active + 2)
        shots = [p for p in self.combat.projectiles if p.kind == "enemy"]
        self.assertEqual(len(shots), 1)
        self.assertEqual(shots[0].damage, self.boss.damage * 1.25 * dm.CONFIG.discharge_max_multiplier)
        self.assertEqual(self.state.stage, "recovery")
        self.combat._update_dreadmaw_special(self.boss, 100., 270., dm.CONFIG.recovery)
        self.assertFalse(self.state.action)
        self.assertEqual(self.state.energy, 0)

    def test_pause_only_main_cannon_and_resume_without_backlog(self):
        self.combat.hangar_level = 2
        self.assertFalse(self.combat.toggle_main_fire())
        self.combat.update(2., (100, 270), [(120, 270)])
        self.assertFalse(any(p.kind == "player" and not p.is_drone for p in self.combat.projectiles))
        self.assertTrue(self.combat.drones)
        self.assertTrue(self.combat.toggle_main_fire())
        self.combat.update(.01, (100, 270), [(120, 270)])
        shots = [p for p in self.combat.projectiles if p.kind == "player" and not p.is_drone]
        self.assertEqual(len(shots), len(self.combat.main_cannon_type.projectile_angles))

    def test_drain_only_active_in_beam_and_heals_actual_damage_with_cap(self):
        self.start("drain", 2)
        self.boss.hp = self.boss.max_hp * .5
        hp, player = self.boss.hp, self.combat.player_hp
        self.combat._update_dreadmaw_special(self.boss, 100., 270., dm.CONFIG.drain_prepare)
        self.assertEqual((self.boss.hp, self.combat.player_hp), (hp, player))
        self.combat._update_dreadmaw_special(self.boss, 100., 420., .5)
        self.assertEqual((self.boss.hp, self.combat.player_hp), (hp, player))
        self.combat._update_dreadmaw_special(self.boss, 100., 270., 1.)
        self.assertAlmostEqual(self.boss.hp - hp,
                               (player - self.combat.player_hp) * dm.CONFIG.drain_heal_fraction)
        self.combat._update_dreadmaw_special(self.boss, 100., 270., dm.CONFIG.drain_active - 1.)
        self.assertLessEqual(self.state.healed, self.boss.max_hp * dm.CONFIG.drain_heal_cap_fraction + 1e-8)
        self.assertEqual(self.state.stage, "recovery")
        self.assertAlmostEqual(self.state.heal_from_damage(1e9, self.boss.max_hp),
            self.boss.max_hp * dm.CONFIG.drain_heal_cap_fraction - self.state.healed)

    def test_guard_interrupts_drain_without_emp(self):
        self.start("drain", 2)
        self.combat._update_dreadmaw_special(self.boss, 100., 270., dm.CONFIG.drain_prepare)
        self.assertTrue(self.combat.activate_shield_guard())
        self.assertEqual(self.state.stage, "recovery")
        self.assertFalse(self.combat.boss_active_beams)
        self.assertFalse(self.combat.boss_live_fx)
        hp = self.combat.player_hp
        self.combat._update_dreadmaw_special(self.boss, 100., 270., .5)
        self.assertEqual(self.combat.player_hp, hp)

    def test_emp_interrupts_when_unlocked_and_clears_energy(self):
        self.start("absorb")
        self.combat._update_dreadmaw_special(self.boss, 100., 270., dm.CONFIG.absorb_prepare)
        self.state.energy = 100
        with patch.dict(pve.TACTICAL_ABILITY_UNLOCKS, {"emp": True}):
            self.assertTrue(self.combat.activate_emp(self.boss))
        self.assertEqual((self.state.stage, self.state.energy), ("recovery", 0))
        self.combat._update_dreadmaw_special(self.boss, 100., 270., dm.CONFIG.recovery + 2)
        self.assertFalse(self.combat.projectiles)

    def test_phase_transition_clears_special_and_effects(self):
        self.start("absorb")
        self.state.energy = 200
        self.combat._apply_enemy_damage(self.boss, self.boss.max_hp * 10)
        self.assertEqual(self.boss.boss_phase_state, "transforming")
        self.assertFalse(self.state.action)
        self.assertEqual(self.state.energy, 0)
        boss_phases.advance_phase(self.boss, self.boss.boss_phase_duration + 1)
        self.assertEqual(self.boss.boss_phase, 2)

    def test_emp_interrupts_phase_two_drain(self):
        self.start("drain", 2)
        self.combat._update_dreadmaw_special(self.boss, 100., 270., dm.CONFIG.drain_prepare + .1)
        self.assertTrue(self.combat.boss_active_beams)
        with patch.dict(pve.TACTICAL_ABILITY_UNLOCKS, {"emp": True}):
            self.assertTrue(self.combat.activate_emp(self.boss))
        self.assertEqual(self.state.stage, "recovery")
        self.assertFalse(self.combat.boss_active_beams)
        self.assertFalse(self.combat.boss_live_fx)

    def test_depletion_only_cancels_owned_projectiles(self):
        def shot(owner):
            return pve.Projectile(400, 270, -1, 0, 10, (0, 255, 0), 5,
                kind="enemy", boss_fx="dreadmaw_wave", boss_owner_id=owner)
        own, other = shot(id(self.boss)), shot(123)
        self.combat.projectiles = [own, other]
        self.combat._apply_enemy_damage(self.boss, self.boss.max_hp * 10)
        self.assertTrue(own.cancelled)
        self.assertFalse(other.cancelled)


if __name__ == "__main__":
    unittest.main()
