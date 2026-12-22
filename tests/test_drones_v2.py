"""Drohnenkommando rules and live PvE integration, using disposable combat."""
import os
import unittest
from dataclasses import replace
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pve_system as pve
from combat_test_arena import CombatTestArena, ArenaCombat
from combat_tactics import BossModule
from skilltree_v2 import arsenal as a
from skilltree_v2.drones import FleetRuntime
from tests.test_arsenal_v2 import enemy, step
from types import SimpleNamespace


def make_fleet(ranks=None, *enemies, hangar=4, arsenal=None):
    c = ArenaCombat(is_idle=False)
    c.spawn_queue = 0
    c.spawn_timer = 100000
    c.enemy_attacks_enabled = False
    c.enemy_movement_enabled = False
    c.arena_tactical_enabled = False
    c.main_fire_enabled = False
    c.enemies = list(enemies)
    c.enable_arsenal(arsenal or {}, a.Loadout(hangar=hangar), drone_ranks=ranks or {})
    return c


class FleetRulesTests(unittest.TestCase):
    def test_presets_and_invalid_allocations(self):
        catalog = a.load_catalog()
        for points, ranks in a.DRONE_PRESETS.items():
            valid = a.validate_drone_build(ranks)
            self.assertEqual(sum(sum(catalog.skills[k].costs[:v]) for k, v in valid.items()), points)
        for ranks in ({"D4": 1}, {"D10": 1}, {"D1": 4}, {"A1": 1}, {"D3": -1}):
            with self.assertRaises(ValueError):
                a.validate_drone_build(ranks)

    def test_d1_loan_and_damage(self):
        base = make_fleet({}, hangar=1).drone_runtime.stats
        loan = make_fleet({"D1": 1}, hangar=1).drone_runtime.stats
        regular = make_fleet({"D1": 1}, hangar=2).drone_runtime.stats
        self.assertEqual((base.count, loan.count, regular.count), (0, 1, 1))
        self.assertTrue(loan.loan)
        self.assertAlmostEqual(loan.damage, .35 * regular.damage)

    def test_d2_and_d4_limits_and_overflow(self):
        for level, count in ((1, 1), (2, 3), (4, 5), (7, 6), (15, 6)):
            stats = make_fleet(a.DRONE_PRESETS[36], hangar=level).drone_runtime.stats
            self.assertEqual(stats.count, count)
            self.assertAlmostEqual(stats.interval(1), 1.33 / 1.15)
        full = make_fleet(a.DRONE_PRESETS[36], hangar=7).drone_runtime.stats
        ordinary = make_fleet({"D1": 3}, hangar=7).drone_runtime.stats
        self.assertAlmostEqual(full.damage / ordinary.damage, (1+.15+.08)/(1+.15))

    def test_arsenal_never_increases_drone_damage_or_rate(self):
        one = make_fleet(a.DRONE_PRESETS[36], hangar=7)
        both = make_fleet(a.DRONE_PRESETS[36], hangar=7, arsenal=a.PRESETS[36])
        self.assertEqual(one.drone_runtime.stats, both.drone_runtime.stats)
        self.assertEqual(one.drone_dps(), both.drone_dps())
        self.assertGreater(both.cannon_dps(), one.cannon_dps())

    def test_d3_delayed_acquisition_and_d6_transfer(self):
        one, two = enemy(350), enemy(400)
        f = make_fleet(a.DRONE_PRESETS[36]).drone_runtime
        f.advance_targets(.1, one, [one, two])
        self.assertIsNone(f.focus)
        f.advance_targets(.15, one, [one, two])
        self.assertIs(f.focus, one)
        f.advance_targets(.01, None, [two])
        self.assertIs(f.focus, two)
        self.assertAlmostEqual(f.stats.situation(True, True), .18)

    def test_d5_d7_formation_and_intercept_cooldowns(self):
        f = make_fleet(a.DRONE_PRESETS[36]).drone_runtime
        f.reconcile()
        self.assertTrue(f.can_intercept())
        self.assertTrue(f.intercept(170, 270, 42))
        self.assertFalse(f.intercept(170, 270, 42))
        self.assertTrue(f.toggle_formation())
        self.assertFalse(f.can_intercept())
        self.assertFalse(f.toggle_formation())
        f.clock = 6
        self.assertTrue(f.toggle_formation())
        self.assertTrue(f.can_intercept())
        self.assertEqual(f.metrics["prevented_raw"], 42)

    def test_d8_d10_schedule_preserves_shots_and_strike_cooldown(self):
        stats = make_fleet(a.DRONE_PRESETS[36], hangar=7).drone_runtime.stats
        plain = replace(stats, ranks=stats.ranks[:7] + (0,) + stats.ranks[8:])
        for fps in (30, 60, 144):
            sync, normal = FleetRuntime(stats), FleetRuntime(plain)
            events, original = [], []
            for _ in range(40 * fps):
                events.extend(sync.schedule(1/fps, True))
                original.extend(normal.schedule(1/fps, True))
            self.assertLessEqual(abs(len(events) - len(original)), stats.count)
            self.assertGreater(sync.metrics["sync_salvos"], 0)
            self.assertLessEqual(sync.metrics["strike_triggers"], 5)
            self.assertEqual(sum(e[3] for e in events), sync.metrics["strike_triggers"])
            for i in range(stats.count):
                self.assertAlmostEqual(sync.next_shots[i], normal.next_shots[i], places=6)

    def test_no_targets_never_create_a_synchronised_packet(self):
        f = make_fleet(a.DRONE_PRESETS[36], hangar=7).drone_runtime
        self.assertEqual(f.schedule(30, False), [])
        self.assertEqual(f.metrics["strike_triggers"], 0)
        self.assertEqual(f.metrics["sync_salvos"], 0)


class FleetCombatTests(unittest.TestCase):
    @patch.object(pve.SFX, "play")
    def test_real_spawn_and_hits_at_all_hangars(self, _sound):
        for level, expected in ((1, 1), (2, 3), (4, 5), (7, 6), (15, 6)):
            with self.subTest(level=level):
                c = make_fleet(a.DRONE_PRESETS[36], enemy(), hangar=level)
                step(c, 9)
                self.assertEqual(len(c.drones), expected)
                self.assertGreater(c.drone_runtime.metrics["hits"], 0)
                self.assertEqual(len({d.idx for d in c.drones}), expected)

    @patch.object(pve.SFX, "play")
    def test_d5_switch_changes_real_target_assignments_without_reset(self, _sound):
        one, two = enemy(340, 230), enemy(350, 320)
        c = make_fleet(a.DRONE_PRESETS[36], one, two, hangar=4)
        c.set_manual_target(two)
        step(c, 3)
        before = c.drone_runtime.clock
        self.assertTrue(c.toggle_fleet_formation())
        self.assertEqual(c.drone_runtime.clock, before)
        c.projectiles.clear()
        targets = set()
        for _ in range(90):
            step(c, 1/60)
            targets.update(p.target_owner_id for p in c.projectiles if p.is_drone)
        self.assertTrue(targets)
        self.assertEqual(targets, {id(two)})

    @patch.object(pve.SFX, "play")
    def test_invalid_mark_does_not_override_valid_manual_target(self, _sound):
        one, two, stale = enemy(350), enemy(380), enemy(390)
        c = make_fleet(a.DRONE_PRESETS[36], one, two, hangar=2)
        c.set_manual_target(two)
        c.drone_marked_target = stale
        step(c, .4)
        self.assertIs(c.drone_runtime.leader, two)
        c.drone_marked_target = one
        step(c, .4)
        self.assertIs(c.drone_runtime.leader, one)

    @patch.object(pve.SFX, "play")
    def test_d7_only_intercepts_eligible_projectiles(self, _sound):
        for eligible in (False, True):
            c = make_fleet(a.DRONE_PRESETS[36], enemy(), hangar=2)
            step(c, .1)
            c.projectiles.clear()
            c.projectiles.append(pve.Projectile(230, 270, -1, 0, 30, (255, 0, 0), 4,
                speed=300, kind="enemy", interceptable=eligible))
            hp = c.player_hp
            step(c, .7)
            self.assertEqual(c.drone_runtime.metrics["intercepts"], int(eligible))
            self.assertEqual(c.player_hp == hp, eligible)

    @patch.object(pve.SFX, "play")
    def test_interception_estimates_current_shield_mitigation(self, _sound):
        c = make_fleet(a.DRONE_PRESETS[36], enemy(), hangar=2)
        step(c, .1)
        c.shield_guard_timer = 1.0
        c.projectiles.append(pve.Projectile(230, 270, -1, 0, 40, (255, 0, 0), 4,
            speed=300, kind="enemy", interceptable=True))
        step(c, .3)
        self.assertEqual(c.drone_runtime.metrics["prevented_raw"], 40)
        self.assertEqual(c.drone_runtime.metrics["prevented_effective_estimate"], 10)

    @patch.object(pve.SFX, "play")
    def test_d10_strike_hits_once_and_never_criticals(self, _sound):
        c = make_fleet(a.DRONE_PRESETS[36], enemy(), hangar=7)
        step(c, 12)
        f = c.drone_runtime
        self.assertGreater(f.metrics["strike_triggers"], 0)
        self.assertLessEqual(f.metrics["strike_hits"], f.metrics["strike_triggers"])
        self.assertGreater(f.metrics["strike_damage"], 0)
        self.assertGreater(c.arena_metrics["drone_strike_damage"], 0)

    @patch.object(pve.SFX, "play")
    def test_fps_and_boss_phase_module(self, _sound):
        counts = []
        for fps in (30, 60, 144):
            boss = enemy(400, boss=True, kind="dreadmaw_behemoth", hp=1000000)
            c = make_fleet(a.DRONE_PRESETS[36], boss, hangar=7)
            step(c, 10, fps)
            counts.append(c.drone_runtime.metrics["shots"])
            self.assertGreater(c.drone_runtime.metrics["hits"], 0)
        self.assertLessEqual(max(counts) - min(counts), 2)

    @patch.object(pve.SFX, "play")
    def test_drone_targets_module_and_cannot_damage_transformation(self, _sound):
        boss = enemy(390, boss=True, kind="spire_walker", hp=1000000)
        module = BossModule("g1", "spire_walker", 0, 0, 20, 2000, 2000)
        boss.boss_modules = [module]
        c = make_fleet(a.DRONE_PRESETS[36], boss, hangar=4)
        self.assertTrue(c.set_manual_module(boss, module))
        step(c, 4)
        self.assertLess(module.hp, 2000)
        self.assertEqual(boss.hp, boss.max_hp)

        phased = enemy(390, boss=True, kind="dreadmaw_behemoth", hp=10)
        c = make_fleet(a.DRONE_PRESETS[36], phased, hangar=2)
        for _ in range(240):
            step(c, 1/60)
            if phased.boss_phase_state == "transforming":
                break
        self.assertEqual(phased.boss_phase_state, "transforming")
        self.assertEqual(phased.hp, 0)
        before = c.drone_runtime.metrics["hits"]
        step(c, min(.5, phased.boss_phase_duration / 2))
        self.assertEqual(c.drone_runtime.metrics["hits"], before)
        step(c, phased.boss_phase_duration + 1)
        self.assertEqual(phased.boss_phase, 2)

    @patch.object(pve.SFX, "play")
    def test_d9_focus_bonus_only_for_focused_target(self, _sound):
        one = enemy(350)
        c = make_fleet(a.DRONE_PRESETS[36], one, hangar=2)
        c.set_manual_target(one)
        step(c, .4)
        self.assertIs(c.drone_runtime.focus, one)
        self.assertAlmostEqual(c.drone_runtime.stats.situation(False, True), .10)
        self.assertEqual(c.drone_runtime.stats.situation(False, False), 0)

    def test_arena_combination_and_reset(self):
        arena = CombatTestArena(SimpleNamespace())
        arena.arsenal_enabled = arena.drone_enabled = True
        arena.arsenal_ranks = a.PRESETS[36]
        self.assertTrue(arena.set_drone_build(a.DRONE_PRESETS[36]))
        old = arena.drone_ranks.copy()
        self.assertFalse(arena.set_drone_build({"D10": 1}))
        self.assertEqual(arena.drone_ranks, old)
        arena.reset()
        self.assertEqual(arena.combat.drone_runtime.stats.rank(10), 1)
        self.assertEqual(arena.combat.arsenal_runtime.stats.side_count, 2)
        self.assertEqual(arena.combat.drone_runtime.clock, 0)


if __name__ == "__main__":
    unittest.main()
