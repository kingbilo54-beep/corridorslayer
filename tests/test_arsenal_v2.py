"""Arsenal v2: isolated rules and real PvE update regressions."""
import math
import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame
import pve_system as pve
from combat_tactics import BossModule, BossDefenseState
from combat_test_arena import ArenaCombat, CombatTestArena
from skilltree_v2 import arsenal as a
from skilltree_v2 import arsenal_fx
from ship_hardpoints import active_mounts


def enemy(x=350, y=270, boss=False, kind="eye", hp=1000000):
    e = pve.Enemy("Test", hp, hp, 0, 0, 0, kind, x=x, y=y, is_boss=boss)
    e.base_y = y
    return e


def combat(ranks=None, *enemies, loadout=None):
    c = ArenaCombat(is_idle=False)
    c.spawn_queue = 0
    c.spawn_timer = 100000
    c.enemy_attacks_enabled = False
    c.enemy_movement_enabled = False
    c.arena_tactical_enabled = False
    c.enemies = list(enemies)
    c.enable_arsenal(ranks or {}, loadout or a.Loadout())
    return c


def step(c, seconds, fps=60):
    for _ in range(round(seconds * fps)):
        c.update(1 / fps, (100, 270), [(155, 270)])


class ArsenalRulesTests(unittest.TestCase):
    def test_presets_are_legal_and_have_exact_cost(self):
        service = a.SkillService(a.load_catalog())
        for cost, ranks in a.PRESETS.items():
            with self.subTest(cost=cost):
                ranks = a.validate_build(ranks)
                self.assertEqual(service.catalog.cost(ranks) if hasattr(service.catalog, "cost")
                                 else sum(sum(service.catalog.skills[k].costs[:v])
                                          for k, v in ranks.items()), cost)
        for invalid in ({"A4": 1}, {"A1": 4}, {"D1": 1}, {"A10": 1}, {"A1": -1}):
            with self.assertRaises(ValueError):
                a.validate_build(invalid)

    def test_damage_and_frequency_are_separate_from_support(self):
        load = a.Loadout(cannon=3, drive=4, hull=2, player=10,
                         reactor=5, champions=((1.1, .95),), collection=.1)
        base = a.resolve({}, load, base_damage=12, cannon_mult=1.2, base_interval=.704)
        stats = a.resolve(a.PRESETS[36], load, base_damage=12, cannon_mult=1.2, base_interval=.704)
        self.assertAlmostEqual(stats.main_damage - base.main_damage,
                               19.2 * 1.22**2 * .30)
        self.assertEqual(stats.support_damage, base.support_damage)
        self.assertAlmostEqual(stats.base_frequency, (1 + .08 * 3) / .95 / .704)
        self.assertAlmostEqual(1 / stats.interval(), stats.base_frequency * 1.15)
        self.assertAlmostEqual(1 / stats.interval(True), stats.base_frequency * 1.40)
        self.assertAlmostEqual(stats.crit_chance, .14)
        self.assertAlmostEqual(stats.crit_multiplier, 2.2)

    def test_a3_real_range_and_speed(self):
        c = combat({"A3": 3})
        self.assertAlmostEqual(c.arsenal_runtime.stats.projectile_speed, 744)
        self.assertAlmostEqual(c.arsenal_runtime.range_limit(155, 450), 503.1)
        e = enemy(480)
        c.enemies = [e]
        self.assertIn(e, c._arsenal_targets(155))
        self.assertNotIn(e, combat({}, e)._arsenal_targets(155))
        self.assertEqual(c.arsenal_runtime.range_limit(155, 640), 650)

    def test_a4_lanes_and_shared_critical(self):
        c = combat(a.PRESETS[36], enemy())
        c._fire_arsenal_salvo((155, 270), c.enemies, 100)
        shots = c.projectiles
        self.assertEqual(len(shots), 3)
        self.assertEqual(len({id(p.arsenal_salvo) for p in shots}), 1)
        self.assertEqual(len({round(p.vy, 4) for p in shots}), 3)
        self.assertAlmostEqual(shots[1].damage / shots[0].damage, .35)
        self.assertAlmostEqual(shots[2].damage / shots[0].damage, .35)
        self.assertTrue(all(p.size == 4 for p in shots))

    def test_a5_a7_share_budget_and_do_not_hit_same_body_twice(self):
        e, e2, e3, e4 = (enemy(x) for x in (330, 345, 360, 375))
        c = combat(a.PRESETS[36], e, e2, e3, e4)
        c._fire_arsenal_salvo((155, 270), c.enemies, 100)
        p = c.projectiles[0]
        salvo = p.arsenal_salvo
        with patch.object(pve.SFX, "play"):
            self.assertTrue(c._arsenal_hit(p, e, None, 330, 270, set(), None))
            self.assertAlmostEqual(salvo.secondary_used, .25 * salvo.main_value)
            self.assertFalse(c._arsenal_hit(p, e2, None, 345, 270, set(), None))
        self.assertAlmostEqual(salvo.secondary_used, .45 * salvo.main_value)
        self.assertLessEqual(c.arsenal_runtime.metrics["arsenal_splash_damage"]
                             + c.arsenal_runtime.metrics["arsenal_pierce_damage"],
                             .45 * salvo.main_value)
        self.assertEqual(c.arsenal_runtime.metrics["successful_salvos"], 1)

    def test_a5_pierce_uses_own_projectile_value_and_distinct_bodies(self):
        e, e2, e3 = (enemy(x) for x in (320, 340, 360))
        ranks = {"A1": 2, "A2": 2, "A5": 2}
        c = combat(ranks, e, e2, e3)
        c._fire_arsenal_salvo((155, 270), c.enemies, 100)
        p = c.projectiles[0]
        with patch.object(pve.SFX, "play"):
            self.assertTrue(c._arsenal_hit(p, e, None, 320, 270, set(), None))
            self.assertTrue(c._arsenal_hit(p, e2, None, 340, 270, set(), None))
            self.assertFalse(c._arsenal_hit(p, e3, None, 360, 270, set(), None))
        self.assertAlmostEqual(p.arsenal_salvo.secondary_used, p.damage * .375)

    def test_a6_a9_and_active_lyra_crit(self):
        c = combat(a.PRESETS[36], enemy(350, boss=True, kind="dreadmaw_behemoth"))
        r = c.arsenal_runtime
        self.assertAlmostEqual(r.stats.crit_chance, .06)
        self.assertAlmostEqual(r.stats.boss_bonus, .08)
        self.assertAlmostEqual(r.new_salvo(.20, .25).crit_factor, 2.2)
        self.assertFalse(r.new_salvo(.4, .25).critical)
        shot = r.new_salvo(.99)
        self.assertAlmostEqual(r.primary_bonus(shot, True), 1.08)
        self.assertAlmostEqual(r.primary_bonus(shot, False), 1.0)

    def test_a8_counts_once_and_charged_miss_consumes_charge(self):
        r = combat(a.PRESETS[36]).arsenal_runtime
        for _ in range(3):
            s = r.new_salvo(.99)
            r.confirm_primary(s)
            r.confirm_primary(s)
        self.assertEqual(r.cadence_progress, 3)
        charged = r.new_salvo(.99)
        self.assertTrue(charged.cadence_bonus)
        self.assertAlmostEqual(r.primary_bonus(charged, True), 1.28)
        self.assertEqual(r.cadence_progress, 0)
        self.assertFalse(r.new_salvo(.99).cadence_bonus)

    def test_a10_duration_cooldown_and_no_legacy_stacking(self):
        c = combat(a.PRESETS[36])
        r = c.arsenal_runtime
        self.assertTrue(c.activate_overdrive())
        self.assertFalse(c.activate_overdrive())
        self.assertAlmostEqual(c.attack_rate, r.stats.interval(True))
        r.advance(6)
        self.assertAlmostEqual(c.attack_rate, r.stats.interval(False))
        self.assertFalse(c.activate_overdrive())
        r.advance(24)
        self.assertTrue(c.activate_overdrive())
        c.skill_mods["dmg_pct"] = 100
        self.assertAlmostEqual(c.cannon_damage, r.stats.main_damage)

    def test_secondary_never_selects_another_boss_module(self):
        boss = enemy(350, boss=True, kind="spire_walker")
        boss.boss_modules = [BossModule("g1", "spire_walker", 0, 0, 20, 1000, 1000),
                             BossModule("g2", "spire_walker", 0, 0, 20, 1000, 1000)]
        other = enemy(365)
        c = combat(a.PRESETS[36], boss, other)
        c.set_manual_module(boss, boss.boss_modules[0])
        c._fire_arsenal_salvo((155, 270), c.enemies, 100)
        with patch.object(pve.SFX, "play"):
            c._arsenal_hit(c.projectiles[0], boss, boss.boss_modules[0], 350, 270, set(), None)
        self.assertLess(boss.boss_modules[0].hp, 1000)
        self.assertEqual(boss.boss_modules[1].hp, 1000)
        self.assertEqual(boss.hp, boss.max_hp)
        self.assertLess(other.hp, other.max_hp)

    def test_phase_and_invulnerability_block_damage_and_side_effects(self):
        boss = enemy(350, boss=True, kind="spire_walker")
        boss.defense_state = BossDefenseState(invulnerable=True)
        c = combat(a.PRESETS[36], boss)
        self.assertFalse(c._arsenal_targets(155))
        boss.defense_state.invulnerable = False
        c._fire_arsenal_salvo((155, 270), [boss], 100)
        boss.defense_state.invulnerable = True
        self.assertFalse(c._arsenal_hit(c.projectiles[0], boss, None, 350, 270, set(), None))
        self.assertEqual(boss.hp, boss.max_hp)
        self.assertEqual(c.arsenal_runtime.metrics["successful_salvos"], 0)


class ArsenalUpdateTests(unittest.TestCase):
    def setUp(self):
        self.sound = patch.object(pve.SFX, "play")
        self.sound.start()

    def tearDown(self):
        self.sound.stop()

    def test_real_update_at_three_framerates(self):
        for fps in (30, 60, 144):
            with self.subTest(fps=fps):
                e = enemy()
                c = combat(a.PRESETS[36], e)
                step(c, 4, fps)
                m = c.arsenal_runtime.metrics
                self.assertGreater(m["main_hits"], 0)
                self.assertGreater(m["side_hits"], 0)
                self.assertEqual(m["side_fired"], 2 * m["salvos"])
                expected = 4 / c.attack_rate
                self.assertLessEqual(abs(m["salvos"] - expected), 1.01)
                self.assertLess(e.hp, e.max_hp)

    def test_pause_no_backlog_and_miss_does_not_count(self):
        c = combat(a.PRESETS[36], enemy())
        step(c, 1)
        c.toggle_main_fire()
        before = c.arsenal_runtime.metrics["salvos"]
        step(c, 4)
        self.assertEqual(c.arsenal_runtime.metrics["salvos"], before)
        c.toggle_main_fire()
        step(c, 1 / 60)
        self.assertEqual(c.arsenal_runtime.metrics["salvos"], before + 1)

    def test_all_twelve_hulls_use_one_mount_and_fx_render(self):
        pygame.display.init()
        pygame.display.get_surface() or pygame.display.set_mode((960, 540))
        surface = pygame.Surface((640, 360))
        for hull in range(1, 13):
            with self.subTest(hull=hull):
                self.assertEqual(len(active_mounts(hull, 3)), 1)
                c = combat(a.PRESETS[36], enemy(), loadout=a.Loadout(hull=hull))
                c.update(1/60, (100, 270), [(155, 270)])
                surface.fill((0, 0, 0))
                transform = lambda x, y: (x, y)
                for shot in c.projectiles:
                    arsenal_fx.draw_projectile(surface, shot, transform, 1.0, c.arsenal_runtime.stats)
                arsenal_fx.draw_effects(surface, c.arsenal_runtime, transform, 1.0)
                arsenal_fx.draw_indicators(surface, c.arsenal_runtime, c, transform, 1.0)
                self.assertTrue(pygame.mask.from_surface(surface).count() > 0)

    def test_arena_opt_in_and_atomic_edit(self):
        arena = CombatTestArena(type("Game", (), {})())
        self.assertIsNone(arena.combat.arsenal_runtime)
        self.assertFalse(arena.set_arsenal_build({"A10": 1}))
        self.assertEqual(arena.arsenal_ranks, {})
        self.assertTrue(arena.set_arsenal_build(a.PRESETS[12]))
        arena.arsenal_enabled = True
        arena.arsenal_equipment = "mid"
        arena.reset()
        self.assertIsNotNone(arena.combat.arsenal_runtime)
        self.assertIsNone(arena.combat.test_player_dps)
        self.assertEqual(arena.combat.dmg_level, 7)


if __name__ == "__main__":
    unittest.main()
