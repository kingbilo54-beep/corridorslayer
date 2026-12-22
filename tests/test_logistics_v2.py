"""Logistics rules, isolated economy and live PvE arena regressions."""
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame
import pve_system as pve
import idle_economy
from combat_test_arena import ArenaCombat, CombatTestArena
from skilltree_v2 import arsenal, logistics_fx
from skilltree_v2.logistics import (CoreBudget, LogisticsEconomy, LogisticsRuntime,
                                   LogisticsStats, LOGISTICS_PRESETS, validate_logistics_build)
from tests.test_arsenal_v2 import enemy, step

FULL = LOGISTICS_PRESETS[36]


def fight(*targets, ranks=FULL, **trees):
    c = ArenaCombat(is_idle=False)
    c.spawn_queue = 0
    c.spawn_timer = 100000
    c.enemy_attacks_enabled = c.enemy_movement_enabled = c.main_fire_enabled = False
    c.enemies = list(targets)
    c.enable_arsenal(trees.pop("arsenal", {}), trees.pop("loadout", arsenal.Loadout()),
                     logistics_ranks=ranks, **trees)
    c.economy_stats = c.logistics_runtime.stats
    return c


class LogisticsRules(unittest.TestCase):
    def test_simultaneous_gain_in_both_orders_does_not_trigger_l10(self):
        for fps in (30, 60):
            for kill_first in (False, True):
                r = LogisticsRuntime(LogisticsStats.resolve(FULL, 100))
                r.kill("initial")
                self.assertEqual(r.charges, 1)
                for _ in range(4 * fps - 1):
                    r.advance(1 / fps, targetable_boss=True)
                if kill_first:
                    r.kill("add", at=4)
                r.advance(1 / fps, targetable_boss=True)
                if not kill_first:
                    r.kill("add", at=4)
                self.assertEqual(r.charges, 2, (fps, kill_first))
                self.assertEqual(r.metrics["charges_gained"], 2)
                self.assertEqual(r.metrics["charges_coalesced"], 1)
                self.assertEqual(len(r.charge_log), 2)
                self.assertEqual((r.charge_log[-1]["source"], r.charge_log[-1]["combined"]), ("boss", True))
                self.assertEqual(r.spend(valid=True)[2], 2)
                self.assertEqual(r.charge_log[-1]["amount"], -2)
                self.assertFalse(r.supply_active)
                self.assertEqual(r.metrics["supply_activations"], 0)
                # The coalesced kill does not start a new kill cooldown.
                r.kill("later", at=4.01)
                self.assertEqual(r.charges, 1)

    def test_separate_gain_times_and_kill_limit(self):
        r = LogisticsRuntime(LogisticsStats.resolve(FULL, 100))
        r.advance(3.9, targetable_boss=True)
        r.kill("add")
        r.advance(.1, targetable_boss=True)
        self.assertEqual(r.charges, 2)
        r.advance(.1, targetable_boss=True)
        r.kill("too soon")
        self.assertEqual(r.charges, 2)
        self.assertEqual(r.metrics["charges_coalesced"], 0)

    def test_ineligible_kill_does_not_merge_with_boss_tick(self):
        for kill_first in (False, True):
            r = LogisticsRuntime(LogisticsStats.resolve(FULL, 100))
            r.advance(3.5, targetable_boss=True)
            r.kill("first")
            if kill_first:
                r.kill("limited", at=4)
            r.advance(.5, targetable_boss=True)
            if not kill_first:
                r.kill("limited", at=4)
            self.assertEqual(r.charges, 2)
            self.assertEqual(r.metrics["charges_rate_limited"], 1)
            self.assertEqual(r.metrics["charges_coalesced"], 0)

    def test_presets_and_gates(self):
        catalog = arsenal.load_catalog()
        for cost, ranks in LOGISTICS_PRESETS.items():
            result = validate_logistics_build(ranks)
            self.assertEqual(sum(sum(catalog.skills[k].costs[:v]) for k, v in result.items()), cost)
        for bad in ({"L4": 1}, {"L10": 1}, {"L2": 4}, {"A1": 1}, {"L1": -1}):
            with self.assertRaises(ValueError):
                validate_logistics_build(bad)

    def test_credit_addition_and_reference(self):
        s = LogisticsStats.resolve(FULL, 100)
        base, total = s.credits(1000, 9)
        self.assertAlmostEqual(base, 1320)
        self.assertAlmostEqual(total, 1000*(1+.32*1.06+.075)+1320*.08)
        self.assertAlmostEqual(s.credits(1000, 1)[1], 1155)
        self.assertEqual(s.capacity, 5)
        self.assertAlmostEqual(s.passive_rate(), 1.12)
        self.assertAlmostEqual(s.repair_bonus(11.5), .6)
        self.assertEqual(s.repair_bonus(1.5), 0)

    def test_no_passive_bonus_without_l3(self):
        s = LogisticsStats((0,)*9 + (1,), 100, 36)
        self.assertEqual(s.passive_rate(), 1)

    def test_price_exclusions_rounding_and_purchase(self):
        s = LogisticsStats.resolve(FULL, 100)
        self.assertEqual(s.price(10001), 9301)
        for kind in ("hull", "cores", "reset", "summon", "quest", "refund"):
            self.assertEqual(s.price(10001, kind), 10001)
        wallet = LogisticsEconomy(s, 10000000)
        listed, price = wallet.quote("kanonen", 4)
        self.assertEqual(price, s.price(listed))
        before = wallet.credits
        self.assertEqual(wallet.purchase("kanonen", 4, requirements_met=False), (False, price))
        self.assertEqual(wallet.credits, before)
        self.assertEqual(wallet.purchase("kanonen", 4, requirements_met=True), (True, price))
        self.assertEqual(wallet.credits, before-price)
        self.assertFalse(wallet.purchase("kanonen", 4, requirements_met=True)[0])

    def test_real_quote_preserves_other_gates(self):
        from upgrade_unlocks import UpgradeQuote, Requirement
        s = LogisticsStats.resolve(FULL, 100)
        wallet = LogisticsEconomy(s, 1000)
        quote = UpgradeQuote("module", "kanonen", 2, 100, 0,
                             (Requirement("Spielerlevel", 1, 2), Requirement("Credits", 0, 100)))
        self.assertFalse(wallet.purchase_quote(quote)[0])
        quote = UpgradeQuote("module", "kanonen", 2, 100, 0,
                             (Requirement("Spielerlevel", 2, 2), Requirement("Credits", 0, 100)))
        self.assertEqual(wallet.purchase_quote(quote), (True, 93))
        self.assertEqual(wallet.credits, 907)
        self.assertFalse(wallet.purchase_quote(quote)[0])
        core_quote = UpgradeQuote("module", "radar", 2, 100, 2,
                                  (Requirement("Data Cores", 99, 2),))
        self.assertFalse(wallet.purchase_quote(core_quote)[0])
        wallet.cores = 2
        self.assertTrue(wallet.purchase_quote(core_quote)[0])
        self.assertEqual(wallet.cores, 0)

    def test_idle_uses_existing_limits_and_no_extra_cores(self):
        s = LogisticsStats.resolve(FULL, 100)
        for hours in (1, 2, 4, 8, 12, 24):
            a, b = idle_economy.initial_state(100), idle_economy.initial_state(100)
            x = idle_economy.advance(a, 100, 100+hours*3600, 300, cap_nominal=100)
            y = s.passive(b, 100, 100+hours*3600, 300, cap_nominal=100)
            self.assertEqual(x[1], y[1])
            self.assertLessEqual(y[1], 5)
            self.assertLessEqual(b["paid_seconds"], 8*3600)
            self.assertLessEqual(b["credits_used"], b["credit_cap"])
            if hours <= 2:
                self.assertEqual(y, (0, 0))
            else:
                self.assertGreaterEqual(y[0], x[0])

    def test_idle_shared_ledger_and_replay(self):
        s = LogisticsStats.resolve(FULL, 100)
        state = idle_economy.initial_state(100)
        a = s.passive(state, 100, 100+4*3600, 300)
        b = s.passive(state, 100, 100+4*3600, 300)
        c = s.passive(state, 100+4*3600, 100+24*3600, 300)
        self.assertEqual(b, (0, 0))
        self.assertLessEqual(a[1]+c[1], 5)
        self.assertEqual(state["paid_seconds"], 8*3600)

    def test_charge_rate_capacity_and_no_duplicate_kill(self):
        r = LogisticsRuntime(LogisticsStats.resolve(FULL, 100))
        r.kill("a"); r.kill("a"); r.kill("b")
        self.assertEqual(r.charges, 1)
        for i in range(1, 8):
            r.advance(1); r.kill(i)
        self.assertEqual(r.charges, 5)
        self.assertGreater(r.metrics["charges_discarded"], 0)
        self.assertEqual(r.metrics["charges_gained"], 5)

    def test_boss_targetable_time_and_large_steps(self):
        r = LogisticsRuntime(LogisticsStats.resolve(FULL, 100))
        r.advance(20, targetable_boss=False)
        self.assertEqual(r.charges, 0)
        r.advance(3.9, targetable_boss=True)
        r.advance(10, targetable_boss=False)
        r.advance(8.1, targetable_boss=True)
        self.assertEqual(r.charges, 3)
        self.assertAlmostEqual(r.boss_seconds, 0)

    def test_core_roll_cap_and_rolling_window(self):
        budget = CoreBudget()
        r = LogisticsRuntime(LogisticsStats.resolve(FULL, 100), budget)
        for i in range(20):
            r.kill(i, roll=lambda: 0.)
        self.assertEqual(r.metrics["bonus_cores"], 3)
        fresh = LogisticsRuntime(r.stats, budget)
        self.assertEqual(fresh.kill("new", roll=lambda: 0.), 0)
        fresh.advance(86400)
        self.assertEqual(fresh.kill("later", roll=lambda: 0.), 1)

    def test_spend_validity_damage_heal_and_cooldowns(self):
        r = LogisticsRuntime(LogisticsStats.resolve(FULL, 100))
        r.charges = 5
        self.assertIsNone(r.spend(valid=False))
        self.assertEqual((r.charges, r.spend_ready), (5, 0))
        damage, heal, used = r.spend(valid=True, telegraph=True)
        self.assertAlmostEqual(damage, 220)
        self.assertEqual((heal, used), (.035, 5))
        self.assertTrue(r.supply_active)
        r.charges = 3
        self.assertIsNone(r.spend(valid=True))
        r.advance(8)
        self.assertFalse(r.supply_active)
        self.assertIsNotNone(r.spend(valid=True))
        self.assertEqual(r.metrics["supply_activations"], 1)
        r.advance(12); r.charges = 3; r.spend(valid=True)
        self.assertEqual(r.metrics["supply_activations"], 2)

    def test_terminal_packets_never_reproc(self):
        r = LogisticsRuntime(LogisticsStats.resolve(FULL, 100))
        self.assertEqual(r.kill("x", recursive=True, roll=lambda: 0.), 0)
        self.assertEqual(r.charges, 0)
        self.assertEqual(r.metrics["eligible_kills"], 0)

    def test_supply_duration_counts_only_elapsed_time(self):
        r = LogisticsRuntime(LogisticsStats.resolve(FULL, 100))
        r.charges = 3
        r.spend(valid=True)
        r.advance(2)
        self.assertAlmostEqual(r.metrics["supply_seconds"], 2)
        r.advance(10)
        self.assertAlmostEqual(r.metrics["supply_seconds"], 6)

    def test_caps_frequency_without_affecting_champion(self):
        st = arsenal.resolve(arsenal.PRESETS[36], arsenal.Loadout(hangar=4),
                             base_damage=12, cannon_mult=1.2, base_interval=.704,
                             drone_ranks=arsenal.DRONE_PRESETS[36], logistics_ranks=FULL)
        self.assertAlmostEqual(st.interval(True, True), 1/(st.base_frequency*1.6))
        self.assertAlmostEqual(st.drone.interval(0, True), 1.15/1.35)
        self.assertEqual(st.logistics.reference_dps, st.bastion.reference_dps if st.bastion else st.logistics.reference_dps)


class LogisticsIntegration(unittest.TestCase):
    def test_pve_boss_tick_and_companion_kill_share_charge(self):
        boss, first, add = enemy(boss=True), enemy(350), enemy(400)
        c = fight(boss, first, add)
        c._grant_kill_rewards(first)
        with patch.object(pve.SFX, "play"):
            step(c, 4, 60)
        c._grant_kill_rewards(add)
        l = c.logistics_runtime
        self.assertEqual(l.charges, 2)
        self.assertTrue(l.charge_log[-1]["combined"])
        self.assertEqual(l.spend(valid=True)[2], 2)
        self.assertFalse(l.supply_active)

    def test_production_remains_disabled(self):
        self.assertIsNone(pve.PvECombat(is_idle=False).logistics_runtime)

    def test_real_kill_booked_once_without_wallet_mutation(self):
        e = enemy(); e.reward = 100
        c = fight(e)
        c._grant_kill_rewards(e); c._grant_kill_rewards(e)
        self.assertEqual(c.economy_metrics["eligible_kills"], 1)
        self.assertEqual(c.logistics_runtime.charges, 1)
        self.assertEqual(c.credits, 0)
        self.assertEqual(c.data_cores_earned, 0)

    def test_drone_and_champion_terminal_kills_each_book_once(self):
        for source in ("drone", "champion"):
            e = enemy(hp=1); e.reward = 100
            c = fight(e)
            c._apply_enemy_damage(e, 10, source)
            c._arsenal_finish_target(e, set(), None)
            c._grant_kill_rewards(e)
            self.assertEqual(c.economy_metrics["eligible_kills"], 1)
            self.assertEqual(c.logistics_runtime.charges, 1)

    def test_summoned_targets_do_not_pay_or_generate_charges(self):
        e = enemy(); e.reward = 100; e.is_summon = True
        c = fight(e)
        c._grant_kill_rewards(e)
        self.assertEqual(c.economy_metrics["eligible_kills"], 0)
        self.assertEqual(c.logistics_runtime.charges, 0)

    def test_converter_kill_no_charge_return(self):
        e = enemy(hp=1); e.reward = 100
        c = fight(e)
        c.logistics_runtime.charges = 2
        self.assertTrue(c.activate_logistics())
        self.assertEqual(c.logistics_runtime.charges, 0)
        self.assertEqual(c.economy_metrics["eligible_kills"], 1)
        self.assertEqual(c.logistics_runtime.metrics["charges_gained"], 0)

    def test_no_spend_during_phase_lock_or_invulnerability(self):
        from combat_tactics import BossDefenseState
        e = enemy(boss=True)
        e.defense_state = BossDefenseState(invulnerable=True)
        c = fight(e)
        c.logistics_runtime.charges = 3
        self.assertFalse(c.activate_logistics())
        self.assertEqual(c.logistics_runtime.charges, 3)
        self.assertEqual(c.logistics_runtime.spend_ready, 0)

    def test_telegraph_bonus_and_heal_without_survival_cascade(self):
        e = enemy(boss=True); e.boss_attack_phase = "telegraph"
        c = fight(e, survival_ranks=arsenal.SURVIVAL_PRESETS[36])
        c.player_hp = c.max_player_hp * .5
        u = c.survival_runtime
        energy = u.energy
        l = c.logistics_runtime; l.charges = 3
        before = c.player_hp
        self.assertTrue(c.activate_logistics())
        self.assertAlmostEqual(c.player_hp-before, .035*c.max_player_hp)
        self.assertEqual(u.energy, energy)
        self.assertEqual(l.metrics["salvage_windows"], 1)
        self.assertTrue(l.supply_active)

    def test_boss_charge_with_adds_and_targetability(self):
        boss, add = enemy(boss=True), enemy(350)
        c = fight(boss, add)
        step(c, 4)
        self.assertEqual(c.logistics_runtime.charges, 1)
        from combat_tactics import BossDefenseState
        boss.defense_state = BossDefenseState(invulnerable=True)
        step(c, 8)
        self.assertEqual(c.logistics_runtime.charges, 1)
        boss.defense_state = None
        step(c, 8)
        self.assertEqual(c.logistics_runtime.charges, 3)

    def test_repair_only_module_excess(self):
        c = fight(enemy(), loadout=arsenal.Loadout(repair=5))
        c.player_hp = 100
        step(c, 1)
        self.assertAlmostEqual(c.player_hp-100, 1.5 + 10*1.06, places=5)

    def test_arena_budget_reset_and_combinations(self):
        arena = CombatTestArena(SimpleNamespace())
        arena.logistics_enabled = True
        self.assertTrue(arena.set_logistics_build(FULL))
        arena.arsenal_enabled = arena.drone_enabled = True
        self.assertTrue(arena.set_arsenal_build(arsenal.PRESETS[36]))
        self.assertTrue(arena.set_drone_build(arsenal.DRONE_PRESETS[12]))
        self.assertFalse(arena.set_drone_build(arsenal.DRONE_PRESETS[36]))
        arena.reset()
        budget = arena.combat.logistics_runtime.budget
        arena.combat.logistics_runtime.charges = 4
        arena.reset()
        self.assertIs(arena.combat.logistics_runtime.budget, budget)
        self.assertEqual(arena.combat.logistics_runtime.charges, 0)

    def test_fps_boss_charge_and_frequency(self):
        for fps in (30, 60, 144):
            c = fight(enemy(boss=True))
            with patch.object(pve.SFX, "play"):
                step(c, 12, fps)
            self.assertEqual(c.logistics_runtime.charges, 3, fps)
            c.logistics_runtime.spend(valid=True)
            self.assertAlmostEqual(c.attack_rate, 1/(c.arsenal_runtime.stats.base_frequency*1.2))

    def test_renderer_draws_live_state(self):
        pygame.font.init()
        c = fight(enemy(boss=True))
        l = c.logistics_runtime
        l.charges = 3
        c.activate_logistics()
        surface = pygame.Surface((500, 300))
        transform = lambda x, y: (x, y)
        logistics_fx.draw_effects(surface, l, transform, 1)
        logistics_fx.draw_indicators(surface, l, (100, 200), transform, 1)
        self.assertTrue(l.supply_active)
        self.assertTrue(any(surface.get_at((x,y))[:3] != (0,0,0)
                            for x in range(500) for y in range(300)))


if __name__ == "__main__":
    unittest.main()
