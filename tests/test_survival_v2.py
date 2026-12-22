"""Survival uses isolated PvE state and real hit/heal paths."""
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pve_system as pve
from combat_tactics import BossDefenseState
from combat_test_arena import ArenaCombat, CombatTestArena
from skilltree_v2 import arsenal as a
from tests.test_arsenal_v2 import enemy, step

FULL = a.SURVIVAL_PRESETS[36]


def fight(ranks=FULL, *targets, bastion=None, weapons=None, drones=None, load=None):
    c = ArenaCombat(is_idle=False)
    c.spawn_queue = 0
    c.spawn_timer = 100000
    c.enemy_attacks_enabled = c.enemy_movement_enabled = c.main_fire_enabled = False
    c.enemies = list(targets)
    c.enable_arsenal(weapons or {}, load or a.Loadout(hangar=7),
                     drone_ranks=drones, bastion_ranks=bastion, survival_ranks=ranks)
    c.main_fire_enabled = False
    return c


class SurvivalTests(unittest.TestCase):
    def test_presets_and_budget(self):
        catalog = a.load_catalog()
        for cost, ranks in a.SURVIVAL_PRESETS.items():
            a.validate_survival_build(ranks)
            self.assertEqual(sum(sum(catalog.skills[k].costs[:v]) for k, v in ranks.items()), cost)
        for ranks in ({"U4": 1}, {"U10": 1}, {"U1": 4}, {"B1": 1}):
            with self.assertRaises(ValueError):
                a.validate_survival_build(ranks)
        arena = CombatTestArena(SimpleNamespace())
        arena.arsenal_enabled = arena.drone_enabled = arena.bastion_enabled = arena.survival_enabled = True
        self.assertTrue(arena.set_arsenal_build(a.PRESETS[36]))
        self.assertTrue(arena.set_drone_build(a.DRONE_PRESETS[36]))
        self.assertTrue(arena.set_survival_build(
            {"U1": 3, "U2": 3, "U3": 3, "U4": 2, "U5": 1, "U7": 1}))
        self.assertFalse(arena.set_bastion_build(a.BASTION_PRESETS[36]))
        self.assertFalse(arena.set_survival_build(FULL))
        arena.reset()
        self.assertEqual(arena.combat.survival_runtime.energy, 0)

    def test_regular_hangar_does_not_require_drone_tree(self):
        for enabled in (None, {}):
            e = enemy(390)
            c = fight({}, e, drones=enabled)
            with patch.object(pve.SFX, "play"):
                step(c, 5)
            self.assertEqual(c.drone_runtime.stats.count, 6)
            self.assertGreater(c.drone_runtime.metrics["damage"], 0)
            self.assertEqual(c.drone_runtime.metrics["damage"], c.arena_metrics["drone_damage"])
        self.assertIsNone(pve.PvECombat(is_idle=False).survival_runtime)

    def test_u1_and_u4_regeneration_and_no_free_healing(self):
        for cells, expected in ((0, 8), (1, 6)):
            c = fight(FULL, enemy(390))
            c.repair_uses_left = cells
            c.player_hp = c.max_player_hp / 2
            before = c.player_hp
            base = pve.repair_regeneration(c.repair_level, float(pve.PLAYER_DATA.get("repair_per_level", 2)))
            with patch.object(pve.SFX, "play"):
                step(c, 1)
            self.assertAlmostEqual(c.player_hp-before, base + expected, places=5)
        c = fight(FULL)
        self.assertEqual(c.survival_runtime.energy, 0)
        c.max_player_hp += 100
        self.assertEqual(c.survival_runtime.energy, 0)

    def test_u2_u5_tick_and_threshold(self):
        c = fight(FULL, enemy(390))
        u, h = c.survival_runtime, c.max_player_hp
        self.assertAlmostEqual(u.stats.drone_heal(h, .35*h), .012*h)
        self.assertAlmostEqual(u.stats.drone_heal(h, .34999*h), .018*h)
        c.player_hp = .20*h
        with patch.object(pve.SFX, "play"):
            step(c, 3.9)
            self.assertEqual(u.metrics["drone_actual"], 0)
            step(c, .1)
        self.assertAlmostEqual(u.metrics["drone_actual"], .018*h)
        self.assertEqual(c.drone_runtime.stats.count, 6)

    def test_u3_overflow_sources_and_caps(self):
        c = fight({"U3": 3}, enemy(390))
        u, h = c.survival_runtime, c.max_player_hp
        c.player_hp = h - .01*h
        c._heal_player(.02*h, "engineer", "one")
        self.assertAlmostEqual(u.energy, .6)
        c._heal_player(.02*h, "engineer", "one")
        self.assertAlmostEqual(u.energy, .6)
        c._heal_player(h, "leech")
        self.assertAlmostEqual(u.energy, .6)
        c._heal_player(h, "rescue")
        self.assertAlmostEqual(u.energy, .6)
        c._heal_player(h, "cell")
        self.assertEqual(u.energy, 2)
        self.assertGreater(u.metrics["energy_overflow"], 0)
        self.assertAlmostEqual(u.metrics["requested"], u.metrics["actual"] + u.metrics["excess"])

    def test_u4_cell_and_champion(self):
        c = fight(FULL, enemy(390))
        c.repair_uses_left = 1
        c.player_hp = .4*c.max_player_hp
        with patch.object(pve.SFX, "play"):
            self.assertTrue(c.activate_repair_cell())
            self.assertFalse(c.activate_repair_cell())
        self.assertAlmostEqual(c.survival_runtime.metrics["cell_actual"], .23*c.max_player_hp)
        c.champ_skills = [{"key": "ingenieur", "heal_pct": .12, "cd": 25}]
        c.champ_cd = [0]
        with patch.object(pve.SFX, "play"):
            self.assertTrue(c.activate_champ_skill(0))
        self.assertAlmostEqual(c.survival_runtime.metrics["engineer_actual"], .12*c.max_player_hp)

    def test_u6_actual_threshold_and_cooldown(self):
        u = fight(FULL).survival_runtime
        h = 1000
        u.heal(9.99, 500, h, "cell")
        self.assertEqual(u.metrics["cascade_triggers"], 0)
        u.heal(10, 500, h, "cell")
        self.assertEqual(u.metrics["cascade_triggers"], 1)
        u.heal(20, 500, h, "drone")
        self.assertEqual(u.metrics["cascade_triggers"], 1)
        u.advance(4)
        u.heal(20, 500, h, "leech")
        self.assertEqual(u.metrics["cascade_triggers"], 1)
        u.heal(10, 500, h, "engineer")
        self.assertEqual(u.metrics["cascade_triggers"], 2)

    def test_u6_regen_uses_fixed_seconds(self):
        for fps in (30, 60, 144):
            c = fight(FULL)
            c.max_player_hp = 100
            c.player_hp = 30
            c.repair_uses_left = 0
            with patch.object(pve.SFX, "play"):
                step(c, 1, fps)
            self.assertEqual(c.survival_runtime.metrics["cascade_triggers"], 1)

    def test_u7_only_direct_actual_hp_no_overkill_or_secondary(self):
        e = enemy(390, hp=2)
        c = fight(FULL, e, weapons=a.PRESETS[36])
        c.player_hp -= 100
        c._fire_arsenal_salvo((155, 270), [e], 100)
        shots = c.projectiles[:]
        with patch.object(pve.SFX, "play"):
            c._arsenal_hit(shots[0], e, None, 390, 270, set(), None)
        self.assertAlmostEqual(c.survival_runtime.metrics["leech_actual"], .05)
        other = enemy(400)
        c._arsenal_hit(shots[1], other, None, 400, 270, set(), None)
        self.assertAlmostEqual(c.survival_runtime.metrics["leech_actual"], .05)
        c.survival_runtime.advance(1)
        self.assertAlmostEqual(c.survival_runtime.leech(100000, c.max_player_hp, 100000),
                               .006*c.max_player_hp)

    def test_u8_u10_single_target_and_no_recursion(self):
        e = enemy(390, boss=True, kind="dreadmaw_behemoth")
        c = fight(FULL, e)
        u = c.survival_runtime
        with patch.object(pve.SFX, "play"):
            step(c, 4)
        self.assertAlmostEqual(u.metrics["bridge_damage"], .32*u.stats.reference_dps)
        self.assertGreaterEqual(u.metrics["pulse_damage"], .20*u.stats.reference_dps - 1e-6)
        self.assertEqual(u.metrics["leech_actual"], 0)
        self.assertEqual(u.metrics["cascade_triggers"], 0)

    def test_u9_after_bastion_once_and_no_barrier_on_lethal_hit(self):
        e = enemy(390)
        c = fight(FULL, e, bastion=a.BASTION_PRESETS[36])
        h = c.max_player_hp
        c._apply_player_damage(2*h, 100, 270, source=e)
        self.assertAlmostEqual(c.player_hp, .18*h)
        self.assertFalse(c.bastion_runtime.barrier_used)
        self.assertEqual(c.survival_runtime.metrics["rescues"], 1)
        c._apply_player_damage(2*h, 100, 270, source=e)
        self.assertEqual(c.player_hp, 0)
        with patch.object(pve.SFX, "play"):
            step(c, 1)
        self.assertEqual(c.player_hp, 0)

    def test_invulnerability_and_terminal_damage(self):
        e = enemy(390, boss=True, kind="dreadmaw_behemoth")
        e.defense_state = BossDefenseState(invulnerable=True)
        c = fight(FULL, e)
        c.player_hp /= 2
        before = e.hp
        with patch.object(pve.SFX, "play"):
            step(c, 4)
        self.assertEqual(e.hp, before)
        self.assertEqual(c.survival_runtime.metrics["bridge_damage"], 0)
        self.assertEqual(c.survival_runtime.metrics["pulse_damage"], 0)

    def test_independent_bastion_and_survival_payouts(self):
        e = enemy(390)
        c = fight(FULL, e, bastion=a.BASTION_PRESETS[36])
        b, u = c.bastion_runtime, c.survival_runtime
        b.charge(3)
        u.charge(2)
        with patch.object(pve.SFX, "play"):
            self.assertTrue(c.activate_bastion_discharge(e))
            step(c, 4)
        self.assertGreater(b.metrics["discharge_damage"], 0)
        self.assertGreater(u.metrics["pulse_damage"], 0)
        self.assertEqual(u.metrics["leech_actual"], 0)

    def test_terminal_packets_are_identified_per_source_and_tick(self):
        e = enemy(390)
        c = fight(FULL, e)
        before = e.hp
        first = c._survival_strike(e, 10, "bridge", 4.)
        duplicate = c._survival_strike(e, 10, "bridge", 4.)
        other = c._survival_strike(e, 10, "pulse", 4.)
        self.assertGreater(first, 0)
        self.assertEqual(duplicate, 0)
        self.assertGreater(other, 0)
        self.assertAlmostEqual(before - e.hp, first + other)
        self.assertEqual(c.survival_runtime.metrics["duplicate_events"], 1)

    def test_u3_and_u10_payout_boundaries(self):
        for energy, expected in ((1.199, 1.199), (1.2, 1.2), (1.201, 1.2)):
            u = fight({"U3": 1}).survival_runtime
            u.charge(energy)
            self.assertAlmostEqual(u.payout(0, 100), expected * u.stats.reference_dps)
            self.assertEqual(u.energy, 0)
        for hp, expected in ((89.999, 0), (90, .20), (90.001, .20)):
            u = fight(FULL).survival_runtime
            self.assertAlmostEqual(u.payout(hp, 100), expected * u.stats.reference_dps)
        u = fight(FULL).survival_runtime
        u.charge(3)
        self.assertEqual(u.energy, 2)
        self.assertAlmostEqual(u.payout(100, 100), 1.55 * u.stats.reference_dps)
        self.assertEqual(u.energy, 0)

    def test_fps_timers_and_no_healing_on_dead_or_duplicate(self):
        results = []
        for fps in (30, 60, 144):
            c = fight(FULL, enemy(390))
            c.player_hp = .5*c.max_player_hp
            with patch.object(pve.SFX, "play"):
                step(c, 8, fps)
            u = c.survival_runtime
            results.append((u.metrics["drone_actual"], u.metrics["bridge_damage"], u.metrics["rescues"]))
            hp = c.player_hp
            c._heal_player(10, "engineer", "unique")
            c._heal_player(10, "engineer", "unique")
            self.assertAlmostEqual(c.player_hp, hp+10)
        for result in results[1:]:
            for x, y in zip(result, results[0]):
                self.assertAlmostEqual(x, y, places=5)


if __name__ == "__main__":
    unittest.main()
