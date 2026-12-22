"""Bastion rules and opt-in PvE integration. No persistent profiles are used."""
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')

import pve_system as pve
from combat_test_arena import ArenaCombat, CombatTestArena
from skilltree_v2 import arsenal as a
from skilltree_v2.bastion import BastionRuntime, BastionStats
from tests.test_arsenal_v2 import enemy, step


def battle(ranks=None, *targets, load=None, weapons=None, drones=None):
    c = ArenaCombat(is_idle=False)
    c.spawn_queue = 0
    c.spawn_timer = 100000
    c.enemy_attacks_enabled = False
    c.enemy_movement_enabled = False
    c.main_fire_enabled = False
    c.enemies = list(targets)
    c.enable_arsenal(weapons or {}, load or a.Loadout(), drone_ranks=drones,
                     bastion_ranks=ranks if ranks is not None else {})
    return c


FULL = a.BASTION_PRESETS[36]


class BastionRules(unittest.TestCase):
    def test_presets_and_prerequisites(self):
        catalog = a.load_catalog()
        for cost, ranks in a.BASTION_PRESETS.items():
            valid = a.validate_bastion_build(ranks)
            self.assertEqual(sum(sum(catalog.skills[k].costs[:v]) for k, v in valid.items()), cost)
        for bad in ({'B4': 1}, {'B10': 1}, {'B1': 4}, {'B1': -1}, {'A1': 1}):
            with self.assertRaises(ValueError): a.validate_bastion_build(bad)

    def test_b1_hull_and_b2_guard(self):
        load = a.Loadout(hull=4, hull_module=3, player=12, champion_hp=40)
        base = battle({}, load=load)
        c = battle({'B1': 3, 'B2': 3}, load=load)
        from rpg_config import player_level_bonuses
        self.assertAlmostEqual(c.max_player_hp/base.max_player_hp,
                               1 + .18/(1 + player_level_bonuses(12)['hp_pct']))
        c.player_hp -= 30
        self.assertTrue(c.activate_shield_guard())
        before = c.player_hp
        self.assertAlmostEqual(c._apply_player_damage(100, 100, 270), 19.)
        self.assertAlmostEqual(before - c.player_hp, 19.)
        self.assertFalse(c.activate_shield_guard())

    def test_b3_order_and_cap(self):
        c = battle({'B2': 3, 'B3': 3}, load=a.Loadout(shield=11))
        c.activate_shield_guard()
        c._apply_player_damage(100, 100, 270)
        m = c.bastion_runtime.metrics
        self.assertAlmostEqual(m['prevented'], 37.5)
        self.assertAlmostEqual(m['absorbed'], 62.5*.81)
        self.assertAlmostEqual(m['hp_lost'], 62.5*.19)
        r = BastionRuntime(BastionStats((0,0,3,0,0,0,0,0,0,0), 100))
        self.assertAlmostEqual(r.resolve_hit(100, .55, False, 100, 100).prevented, 60)

    def test_b4_duration_and_readiness(self):
        c = battle(FULL)
        self.assertTrue(c.activate_shield_guard())
        self.assertAlmostEqual(c.shield_guard_timer, 1.45)
        self.assertAlmostEqual(c.shield_guard_cd, 6.15)
        step(c, 1.5)
        self.assertEqual(c.shield_guard_timer, 0)
        self.assertFalse(c.activate_shield_guard())
        step(c, 4.7)
        self.assertTrue(c.activate_shield_guard())

    def test_b5_storage_overflow_discharge_and_invalid_target(self):
        e = enemy(390)
        c = battle(FULL, e)
        b = c.bastion_runtime
        c.activate_shield_guard()
        c._apply_player_damage(100, 100, 270, source=e)
        self.assertAlmostEqual(b.energy, min(3., 14*100*.925*.9/c.max_player_hp))
        b.charge(10)
        self.assertEqual(b.energy, 3)
        self.assertGreater(b.metrics['energy_overflow'], 0)
        self.assertFalse(c.activate_bastion_discharge(enemy(390)))
        before = e.hp
        self.assertTrue(c.activate_bastion_discharge(e))
        self.assertAlmostEqual(before-e.hp, 3*b.stats.reference_dps)
        self.assertFalse(c.activate_bastion_discharge(e))
        self.assertEqual(b.energy, 0)

    def test_b6_per_attack_and_sliding_second_caps(self):
        c = battle(FULL)
        b = c.bastion_runtime
        b.stats = BastionStats(b.stats.ranks, 100.)
        b.shield_started()
        first = b.resolve_hit(1000, 0, True, 1000, 1000, attack_id='a', reflectable=True)
        self.assertEqual(first.reflected, 35)
        self.assertEqual(b.resolve_hit(1000, 0, True, 1000, 1000, attack_id='a', reflectable=True).reflected, 0)
        self.assertEqual(b.resolve_hit(1000, 0, True, 1000, 1000, attack_id='b', reflectable=True).reflected, 0)
        b.advance(1., False)
        self.assertEqual(b.resolve_hit(1000, 0, True, 1000, 1000, attack_id='a', reflectable=True).reflected, 0)
        self.assertEqual(b.resolve_hit(1000, 0, True, 1000, 1000, attack_id='c', reflectable=True).reflected, 35)

    def test_b7_survival_threshold_once_expiry_and_no_self_charge(self):
        c = battle(FULL)
        b = c.bastion_runtime
        c.player_hp = .35*c.max_player_hp + 5
        c._apply_player_damage(5/.925, 0, 0)
        self.assertFalse(b.barrier_used)  # exactly 35%
        c._apply_player_damage(1, 0, 0)
        self.assertTrue(b.barrier_used)
        self.assertAlmostEqual(b.barrier_hp, .08*c.max_player_hp)
        energy = b.energy
        c._apply_player_damage(10, 0, 0)
        self.assertEqual(b.energy, energy)
        b.advance(4., False)
        self.assertEqual(b.barrier_hp, 0)
        c.player_hp = c.max_player_hp
        c._apply_player_damage(c.max_player_hp, 0, 0)
        self.assertEqual(b.metrics['barrier_activations'], 1)
        lethal = battle(FULL)
        lethal._apply_player_damage(10000, 0, 0)
        self.assertFalse(lethal.bastion_runtime.barrier_used)

    def test_b8_only_valid_targets_and_fps_independent(self):
        for fps in (30, 60, 144):
            c = battle(FULL, enemy(390))
            with patch.object(pve.SFX, 'play'): step(c, 2, fps)
            self.assertAlmostEqual(c.bastion_runtime.energy, .4, places=6)
        c = battle(FULL)
        with patch.object(pve.SFX, 'play'): step(c, 2)
        self.assertEqual(c.bastion_runtime.energy, 0)
        c.enemies = [enemy(390, boss=True)]
        from combat_tactics import BossDefenseState
        c.enemies[0].defense_state = BossDefenseState(invulnerable=True)
        with patch.object(pve.SFX, 'play'): step(c, 1)
        self.assertEqual(c.bastion_runtime.energy, 0)

    def test_b9_boundaries_first_contact_only(self):
        b = battle(FULL).bastion_runtime
        for elapsed, expected in ((.249999, True), (.25, False), (.250001, False)):
            b.shield_started(); b.shield_elapsed = elapsed
            hit = b.resolve_hit(100, .3, True, 1000, 1000, attack_id=('a', elapsed))
            self.assertEqual(hit.precision, expected)
            self.assertAlmostEqual(hit.absorbed, 62.5*(.90 if expected else .81))
        b.shield_started()
        self.assertFalse(b.resolve_hit(10, 0, False, 1000, 1000, attack_id='beam').precision)
        self.assertFalse(b.resolve_hit(10, 0, True, 1000, 1000, attack_id='beam').precision)

    def test_b10_single_and_group_budget(self):
        for count in (1, 2, 3, 4):
            targets = [enemy(390 + 10*i) for i in range(count)]
            c = battle(FULL, *targets)
            b = c.bastion_runtime
            b.charge(3)
            before = [e.hp for e in targets]
            with patch.object(pve.SFX, 'play'):
                self.assertTrue(c.activate_bastion_discharge(targets[0]))
            loss = [h-e.hp for h,e in zip(before,targets)]
            self.assertAlmostEqual(sum(loss), 3*b.stats.reference_dps)
            self.assertAlmostEqual(loss[0], (1 if count == 1 else .7)*3*b.stats.reference_dps)
            self.assertEqual(b.discharge_cd, 8)

    def test_normal_discharge_and_reference_isolation(self):
        ranks = {'B1': 2, 'B2': 3, 'B5': 2}
        target = enemy(390)
        c = battle(ranks, target, weapons=a.PRESETS[36], drones=a.DRONE_PRESETS[36],
                   load=a.Loadout(hangar=7, cannon=8, drive=8))
        b = c.bastion_runtime
        self.assertAlmostEqual(b.stats.reference_dps, c.drone_runtime.stats.reference_dps)
        b.charge(3)
        with patch.object(pve.SFX, 'play'):
            self.assertTrue(c.activate_bastion_discharge(target))
        self.assertAlmostEqual(b.metrics['discharge_damage'], 2.4*b.stats.reference_dps)
        self.assertAlmostEqual(b.metrics['energy_discarded_on_discharge'], .6)

    def test_duplicate_self_and_terminal_events(self):
        e = enemy(390)
        c = battle(FULL, e)
        b = c.bastion_runtime
        c.activate_shield_guard()
        c._apply_player_damage(50, 0, 0, source=e, attack_id='attack', event_id='hit')
        hp, energy, enemy_hp = c.player_hp, b.energy, e.hp
        c._apply_player_damage(50, 0, 0, source=e, attack_id='attack', event_id='hit')
        self.assertEqual((c.player_hp, b.energy, e.hp), (hp, energy, enemy_hp))
        c._apply_player_damage(20, 0, 0, source=e, hostile=False)
        self.assertEqual((b.energy, e.hp), (energy, enemy_hp))
        self.assertEqual(b.metrics['duplicate_events'], 1)

    def test_projectile_interception_precedes_shield(self):
        e = enemy(390)
        c = battle(FULL, e, drones=a.DRONE_PRESETS[36])
        c.activate_shield_guard()
        c.projectiles.append(pve.Projectile(230, 270, -1, 0, 30, (255,0,0), 4,
            speed=300, kind='enemy', interceptable=True, **c._hostile_stamp(e)))
        with patch.object(pve.SFX, 'play'): step(c, .7)
        self.assertEqual(c.drone_runtime.metrics['intercepts'], 1)
        self.assertEqual(c.bastion_runtime.metrics['absorbed'], 0)
        self.assertEqual(c.bastion_runtime.metrics['precision_blocks'], 0)

    def test_projectile_source_and_reflection_does_not_ignore_phase(self):
        e = enemy(390, boss=True, kind='dreadmaw_behemoth', hp=10)
        c = battle(FULL, e)
        c.activate_shield_guard()
        c.projectiles.append(pve.Projectile(230, 270, -1, 0, 100, (255,0,0), 4,
            speed=300, kind='enemy', **c._hostile_stamp(e)))
        with patch.object(pve.SFX, 'play'): step(c, .7)
        self.assertGreater(c.bastion_runtime.metrics['reflection_damage'], 0)
        self.assertTrue(pve.phase_locked(e))
        hp = e.hp
        c._bastion_hit(e, 1000)
        self.assertEqual(e.hp, hp)

    def test_normal_contact_reflects_to_real_attacker(self):
        e = enemy(400, kind='husk')
        e.speed, e.damage = 600, 20
        c = battle(FULL, e)
        c.enemy_attacks_enabled = c.enemy_movement_enabled = True
        c.shield_guard_timer = 10
        with patch.object(pve.SFX, 'play'): step(c, 3)
        self.assertGreater(c.bastion_runtime.metrics['absorbed'], 0)
        self.assertGreater(c.bastion_runtime.metrics['reflection_damage'], 0)
        self.assertLess(e.hp, e.max_hp)

    def test_continuous_reflection_has_no_per_tick_rounding(self):
        damage = []
        for fps in (30, 60, 144):
            e = enemy(390)
            c = battle(FULL, e)
            c.activate_shield_guard()
            for _ in range(fps):
                c._apply_player_damage(10/fps, 100, 270, continuous=True,
                                       source=e, attack_id=('beam', 1))
            damage.append(c.bastion_runtime.metrics['reflection_damage'])
            self.assertEqual(c.bastion_runtime.metrics['precision_blocks'], 1)
        self.assertAlmostEqual(damage[0], damage[1], places=7)
        self.assertAlmostEqual(damage[1], damage[2], places=7)

    def test_arena_budget_reset_and_production_opt_out(self):
        arena = CombatTestArena(SimpleNamespace())
        self.assertIsNone(pve.PvECombat(is_idle=False).bastion_runtime)
        arena.arsenal_enabled = arena.drone_enabled = arena.bastion_enabled = True
        self.assertTrue(arena.set_arsenal_build(a.PRESETS[36]))
        self.assertTrue(arena.set_drone_build(a.DRONE_PRESETS[36]))
        self.assertFalse(arena.set_bastion_build(FULL))  # 108 > 90
        partial = {'B1': 2, 'B2': 3, 'B3': 3, 'B4': 2, 'B5': 2, 'B6': 1}
        self.assertTrue(arena.set_bastion_build(partial))
        arena.reset()
        self.assertEqual(arena.combat.bastion_runtime.energy, 0)
        self.assertEqual(arena.combat.bastion_runtime.stats.rank(6), 1)
        arena.combat.bastion_runtime.charge(2)
        arena.reset()
        self.assertEqual(arena.combat.bastion_runtime.energy, 0)


if __name__ == '__main__': unittest.main()
