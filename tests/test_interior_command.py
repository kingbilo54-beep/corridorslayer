"""INT-11 rules, persistence, UI and real PvE integration."""
import os
import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import interior_command as cmd
import module_system
import pve_system as pve
from combat_tactics import BossDefenseState, BossModule
from tests.test_arsenal_v2 import enemy, step
from tests.test_drones_v2 import make_fleet


def combat(*enemies, loadout=("focus",), hangar=1):
    c = make_fleet({}, *enemies, hangar=hangar)
    c.configure_interior_command(5, loadout)
    return c


class CommandRules(unittest.TestCase):
    def test_ranks_costs_and_slots(self):
        self.assertEqual(len(cmd.COMMANDS), 10)
        self.assertEqual(tuple(map(sum, zip(*cmd.PRICES))), (400000, 80))
        self.assertEqual([cmd.slots(i) for i in range(6)], [0, 2, 2, 3, 3, 3])
        self.assertEqual([cmd.rank_for_hull(0, i) for i in (1, 7, 8, 12)], [0, 0, 1, 1])
        self.assertEqual(cmd.rank_for_hull(3, 2), 3)
        for rank in range(1, 5):
            q = cmd.next_quote(rank, 1)
            self.assertEqual((q["rank"], q["hull"], q["credits"], q["cores"]),
                             (rank+1, cmd.HULLS[rank], *cmd.PRICES[rank]))
        self.assertIsNone(cmd.next_quote(5, 12))

    def test_clean_loadout_and_legal_slots(self):
        self.assertEqual(cmd.clean_loadout([{}, "focus", "focus", "total", "decoy"], 1),
                         ["focus", "decoy"])
        self.assertEqual(cmd.clean_loadout(None, 1), ["decoy", "focus"])
        self.assertEqual(cmd.clean_loadout(["total", "focus", "bastion", "decoy"], 5),
                         ["total", "focus", "bastion"])
        self.assertEqual(cmd.clean_loadout(["focus"], 0), [])

    def test_points_cooldown_exclusion_and_reset(self):
        e = enemy()
        r = cmd.CommandRuntime(5, ["focus", "emergency", "total"])
        self.assertEqual(r.cast("focus", target=e), "")
        self.assertEqual(r.points, 10)
        self.assertTrue(r.reason("total"))
        r.advance(7, True, lambda _: None)
        self.assertEqual(r.cast("emergency", reset_key="focus"), "")
        self.assertAlmostEqual(r.ready["focus"], 11)
        self.assertEqual(r.points, 11)
        r.advance(5, True, lambda _: None)
        self.assertTrue(r.reason("emergency", reset_key="focus"))
        self.assertTrue(r.reason("focus", target=e))
        r.advance(7, True, lambda _: None)
        self.assertEqual(r.cast("focus", target=e), "")
        self.assertTrue(r.reason("total"))
        r.advance(100, True, lambda _: None)
        self.assertEqual(r.points, 100)
        self.assertNotIn("focus", r.active)

    def test_no_regeneration_outside_targetable_combat(self):
        r = cmd.CommandRuntime(5, ["total"])
        r.advance(4.99, False, lambda _: None)
        self.assertEqual(r.points, 50)
        self.assertTrue(r.reason("total"))
        r.advance(5, True, lambda _: None)
        self.assertEqual(r.cast("total"), "")
        self.assertAlmostEqual(r.points, 0)

    def test_counter_only_real_defense_once(self):
        e, other = enemy(), enemy(400)
        r = cmd.CommandRuntime(5, ["counter"])
        self.assertEqual(r.cast("counter", target=e), "")
        r.counter(other, "shield")
        r.counter(e, "barrier")
        self.assertEqual(r.direct_bonus(e), 0)
        r.counter(e, "dodge")
        r.counter(e, "shield")
        self.assertEqual(r.metrics["counter_triggered"], 1)
        self.assertEqual(r.direct_bonus(e), .85)
        r.advance(6, True, lambda _: None)
        self.assertEqual(r.direct_bonus(e), 0)

    def test_analysis_switches_modules_and_ignores_changed_forms(self):
        e = enemy(boss=True, kind="astral_centaur")
        m = BossModule("core", "test", 0, 0, 10, 100, 100, dr=.8)
        r = cmd.CommandRuntime(5, ["analysis"])
        self.assertEqual(r.cast("analysis", target=e, module=m, alternate=e), "")
        self.assertEqual(r.analysis_target(e, lambda a, mod: .2 if mod else 1), (e, None))
        m.destroyed = True
        r.prune([e])
        self.assertEqual(r.analysis_target(e, lambda *_: 1), (e, None))
        e.boss_phase = 2
        r.prune([e])
        self.assertNotIn("analysis", r.active)

    def test_bastion_cap_payment_and_settlement(self):
        r = cmd.CommandRuntime(5, ["bastion"])
        self.assertTrue(r.reason("bastion", hp=451, max_hp=1000))
        self.assertEqual(r.cast("bastion", hp=450, max_hp=1000), "")
        self.assertEqual(r.defer(100, 1000), 40)
        self.assertEqual(r.defer(300, 1000), 180)
        self.assertEqual(r.debt, 180)
        paid = []
        r.advance(6, True, paid.append)
        self.assertFalse(paid)
        r.advance(.5, True, paid.append)
        self.assertEqual(paid, [15])
        r.settle(paid.append)
        r.settle(paid.append)
        self.assertEqual(sum(paid), 180)
        self.assertEqual(r.debt, 0)
        self.assertEqual(r.defer(100, 1000), 100)


class CommandPvE(unittest.TestCase):
    @patch.object(pve.SFX, "play")
    def test_focus_changes_real_projectile_hits(self, _sound):
        def run(use, fps):
            random.seed(41)
            e = enemy()
            c = combat(e)
            c.main_fire_enabled = True
            if use:
                self.assertEqual(c.activate_interior_command("focus", target=e), "")
            step(c, 4, fps)
            return 1000000-e.hp
        for fps in (30, 60, 144):
            base, boosted = run(False, fps), run(True, fps)
            self.assertGreater(base, 0)
            self.assertGreater(boosted, base * 1.4)

    @patch.object(pve.SFX, "play")
    def test_barrage_round_robin_and_no_single_target_bonus(self, _sound):
        a, b, d = enemy(350, 260), enemy(380, 280), enemy(400, 290)
        c = combat(a, b, d, loadout=("barrage",))
        self.assertTrue(c.activate_interior_command("barrage"))
        self.assertEqual(c.activate_interior_command("barrage", point=(375, 270)), "")
        picked = [c._command_primary(a)[0] for _ in range(3)]
        self.assertEqual([id(e) for e in picked], [id(a), id(b), id(d)])
        self.assertEqual(c._command_bonus(a), .4)
        b.hp = d.hp = 0
        self.assertEqual(c._command_bonus(a), 0)
        self.assertIs(c._command_primary(a)[0], a)

    @patch.object(pve.SFX, "play")
    def test_breach_only_explicit_closed_body_and_direct_hits(self, _sound):
        e = enemy(boss=True, kind="astral_centaur")
        e.defense_state = BossDefenseState(armor_state="closed", closed_armor_dr=.6)
        c = combat(e, loadout=("breach",))
        self.assertEqual(c.activate_interior_command("breach", target=e), "")
        self.assertEqual(c._apply_enemy_damage(e, 100, "cannon", command_direct=False), 40)
        self.assertEqual(c._apply_enemy_damage(e, 100, "cannon", command_direct=True), 64)
        e.defense_state.armor_state = "open"
        self.assertEqual(c._apply_enemy_damage(e, 100, "cannon", command_direct=True), 100)
        e.defense_state.invulnerable = True
        self.assertEqual(c._apply_enemy_damage(e, 100, "cannon", command_direct=True), 0)

    @patch.object(pve.SFX, "play")
    def test_breach_uses_real_armadillo_shell_layer(self, _sound):
        e = enemy(boss=True, kind="colossal_armadillo")
        e.armadillo_state = "guarded"
        c = combat(e, loadout=("breach",))
        self.assertEqual(c.activate_interior_command("breach", target=e), "")
        base = c._apply_enemy_damage(e, 1000, "cannon")
        boosted = c._apply_enemy_damage(e, 1000, "cannon", command_direct=True)
        self.assertEqual(base, 350)
        self.assertGreater(boosted, base * 1.5)
        e.armadillo_state = "recovery"
        self.assertEqual(c._apply_enemy_damage(e, 1000, "cannon", command_direct=True), 1500)
        self.assertTrue(c.activate_interior_command("breach", target=e, preview=True))

    @patch.object(pve.SFX, "play")
    def test_decoy_redirects_only_new_eligible_projectiles(self, _sound):
        e = enemy(kind="carrier")
        c = combat(e, loadout=("decoy",))
        c._fire_normal_projectile(e, "rocket", (e.x, e.y), (100, 270))
        old = c.projectiles[-1]
        baseline = (old.vx, old.vy)
        self.assertEqual(c.activate_interior_command("decoy", target=e), "")
        for i in range(3):
            c._fire_normal_projectile(e, "rocket", (e.x, e.y), (100, 270))
            self.assertGreater(abs(c.projectiles[-1].vy - baseline[1]), .1)
        self.assertEqual((old.vx, old.vy), baseline)
        self.assertEqual(c.command_room.metrics["redirected"], 3)
        c._fire_normal_projectile(e, "rocket", (e.x, e.y), (100, 270))
        self.assertEqual((c.projectiles[-1].vx, c.projectiles[-1].vy), baseline)
        self.assertTrue(combat(enemy(), loadout=("decoy",)).activate_interior_command("decoy"))

    @patch.object(pve.SFX, "play")
    def test_real_shield_and_dodge_trigger_counter(self, _sound):
        e, other = enemy(), enemy(400)
        c = combat(e, other, loadout=("counter",))
        self.assertEqual(c.activate_interior_command("counter", target=e), "")
        self.assertTrue(c.activate_shield_guard())
        c._apply_player_damage(100, 100, 270, source=other)
        self.assertTrue(c.command_room.active["counter"].armed)
        c._apply_player_damage(100, 100, 270, source=e)
        self.assertFalse(c.command_room.active["counter"].armed)
        self.assertEqual(c._command_bonus(e), .85)
        self.assertEqual(c._command_bonus(other), 0)
        c._record_dodge_avoid(e)
        self.assertEqual(c.command_room.metrics["counter_triggered"], 1)

    @patch.object(pve.SFX, "play")
    def test_fleet_modes_require_real_roles_and_protect_threshold(self, _sound):
        e = enemy()
        c = combat(e, loadout=("fleet",), hangar=7)
        c.configure_interior_hangar(5, ["shield"] + ["hunter"]*5)
        step(c, 2)
        self.assertIn("shield", c._hangar_roles())
        self.assertTrue(c.activate_interior_command("fleet", mode="jam", target=e))
        self.assertEqual(c.activate_interior_command("fleet", mode="protect"), "")
        before = c.player_hp
        c._apply_player_damage(10, 100, 270, source=e)
        self.assertEqual(c.interior_hangar.barrier_hp, 0)
        c._apply_player_damage(50, 100, 270, source=e)
        self.assertEqual(c.player_hp, before-10)
        self.assertAlmostEqual(c.interior_hangar.barrier_hp, 10)
        self.assertEqual(c._command_bonus(e, drone=True), 0)

    @patch.object(pve.SFX, "play")
    def test_bastion_real_damage_and_debt_cannot_be_shielded(self, _sound):
        e = enemy()
        c = combat(e, loadout=("bastion",))
        c.player_hp = 400
        self.assertEqual(c.activate_interior_command("bastion"), "")
        c._apply_player_damage(100, 100, 270, source=e)
        self.assertEqual(c.player_hp, 360)
        self.assertEqual(c.command_room.debt, 60)
        c.activate_shield_guard()
        step(c, 12.1)
        self.assertAlmostEqual(c.player_hp, 300 + 1.5 * 12.1, places=5)
        self.assertAlmostEqual(c.command_room.debt, 0)
        self.assertAlmostEqual(c.command_room.metrics["debt_paid"], 60)

    @patch.object(pve.SFX, "play")
    def test_end_of_fight_settles_before_victory(self, _sound):
        e = enemy()
        c = combat(e, loadout=("bastion",))
        c.player_hp = 400
        self.assertEqual(c.activate_interior_command("bastion"), "")
        c._apply_player_damage(100, 100, 270, source=e)
        c.enemies.clear()
        c.spawn_queue = 0
        c.normal_deaths.clear()
        step(c, .1)
        self.assertAlmostEqual(c.player_hp, 300 + 1.5 * .1)
        self.assertEqual(c.command_room.debt, 0)

    @patch.object(pve.SFX, "play")
    def test_total_and_focus_do_not_stack_and_phase_clears(self, _sound):
        e = enemy(boss=True, kind="astral_centaur")
        c = combat(e, loadout=("total", "focus"))
        c.command_room.advance(5, True, c._command_pay)
        self.assertEqual(c.activate_interior_command("total"), "")
        self.assertEqual(c._command_bonus(e), 1)
        c.command_room.advance(2, True, c._command_pay)
        self.assertTrue(c.activate_interior_command("focus", target=e))
        c.command_room.active.clear()
        c.command_room.points = 100
        self.assertEqual(c.activate_interior_command("focus", target=e), "")
        e.boss_phase = 2
        step(c, .1)
        self.assertNotIn("focus", c.command_room.active)

    @patch.object(pve.SFX, "play")
    def test_manual_target_cancels_only_target_routing(self, _sound):
        a, b = enemy(), enemy(390)
        c = combat(a, b, loadout=("analysis",))
        self.assertEqual(c.activate_interior_command("analysis", target=a, alternate=b), "")
        c._command_manual_target()
        self.assertNotIn("analysis", c.command_room.active)


    @patch.object(pve.SFX, "play")
    def test_legacy_fire_and_champion_damage_remain_separate(self, _sound):
        from combat_test_arena import ArenaCombat
        from rpg_config import CHAMPION_SKILLS
        def run(focus):
            random.seed(19)
            e = enemy()
            c = ArenaCombat(is_idle=False)
            c.spawn_queue = 0
            c.spawn_timer = 100000
            c.enemy_attacks_enabled = False
            c.enemy_movement_enabled = False
            c.arena_tactical_enabled = False
            c.enemies = [e]
            c.main_fire_enabled = True
            c.configure_interior_command(1, ["focus"])
            if focus:
                self.assertEqual(c.activate_interior_command("focus", target=e), "")
            step(c, 4)
            return e.hp
        self.assertLess(run(True), run(False))
        e = enemy()
        c = ArenaCombat(is_idle=False)
        c.spawn_queue = 0
        c.enemies = [e]
        c.configure_interior_command(1, ["focus"])
        self.assertEqual(c.activate_interior_command("focus", target=e), "")
        from summon_system import SummonSystem
        summoning = SummonSystem()
        summoning.v2.stars["nova"] = 0
        c.champ_skills = [summoning.skill("nova")]
        c.champ_cd = [0.]
        with patch.object(c, "_apply_enemy_damage", wraps=c._apply_enemy_damage) as damage:
            self.assertTrue(c.activate_champ_skill(0))
            self.assertIsNone(damage.call_args)
            c.advance_champion_actions(4.0625)
        self.assertEqual(damage.call_args.args[2], "champion_v2")
        self.assertFalse(damage.call_args.kwargs.get("command_direct", False))

    @patch.object(pve.SFX, "play")
    def test_v2_direct_bonus_is_additive_and_secondary_is_excluded(self, _sound):
        from skilltree_v2 import arsenal
        e = enemy(boss=True, kind="astral_centaur")
        c = combat(e, loadout=("focus",))
        c.enable_arsenal(arsenal.PRESETS[36], arsenal.Loadout(), drone_ranks={})
        self.assertEqual(c.activate_interior_command("focus", target=e), "")
        c._fire_arsenal_salvo((155, 270), [e], 100)
        projectile = c.projectiles[-1]
        salvo = projectile.arsenal_salvo
        salvo.cadence_bonus = True
        expected = projectile.damage * salvo.crit_factor * (
            c.arsenal_runtime.primary_bonus(salvo, True) + .55)
        with patch.object(c, "_apply_enemy_damage", wraps=c._apply_enemy_damage) as damage:
            c._arsenal_hit(projectile, e, None, e.x, e.y, set(), set())
        self.assertAlmostEqual(damage.call_args_list[0].args[1], expected)
        self.assertTrue(damage.call_args_list[0].kwargs["command_direct"])

    @patch.object(pve.SFX, "play")
    def test_v2_bastion_uses_post_shield_damage_before_hp_clamp(self, _sound):
        from skilltree_v2 import arsenal
        e = enemy()
        c = combat(e, loadout=("bastion",))
        c.enable_arsenal({}, arsenal.Loadout(), drone_ranks={}, bastion_ranks={})
        c.player_hp = .40 * c.max_player_hp
        self.assertEqual(c.activate_interior_command("bastion"), "")
        self.assertTrue(c.activate_shield_guard())
        c._apply_player_damage(4 * c.max_player_hp, 100, 270, source=e)
        self.assertAlmostEqual(c.command_room.debt, .18 * c.max_player_hp)
        self.assertEqual(c.player_hp, 0)

class CommandPersistence(unittest.TestCase):
    def test_legacy_and_purchase_roundtrip_without_cross_profile_changes(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "slot.json"
            m = module_system.FortressModules(save_path=path)
            m.cosmetic_hull = 8
            m.fortress_rooms["command"] = 3
            m.credits, m.data_cores = 500000, 100
            self.assertTrue(m.save())
            n = module_system.FortressModules(save_path=path)
            self.assertEqual(n.command_interior_rank, 3)
            self.assertEqual(n.interior_command_loadout, ["decoy", "focus"])
            with self.assertRaises(ValueError):
                n.upgrade_room("command")
            n.cosmetic_hull = 11
            n.upgrade_room("command")
            self.assertEqual((n.credits, n.data_cores), (400000, 78))
            n.configure_interior_command("fleet")
            n.configure_interior_command("decoy")
            n.configure_interior_command("counter")
            q = module_system.FortressModules(save_path=path)
            self.assertEqual(q.command_interior_rank, 4)
            self.assertEqual(q.interior_command_loadout, ["focus", "fleet", "counter"])
            self.assertEqual(q.fortress_rooms["command"], 4)

    def test_old_profile_load_is_lossless_and_does_not_write(self):
        import json
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "legacy.json"
            m = module_system.FortressModules(save_path=path)
            m.cosmetic_hull = 6
            m.fortress_rooms["command"] = 3
            m.credits, m.data_cores = 123456, 37
            self.assertTrue(m.save())
            data = json.loads(path.read_text(encoding="utf-8"))
            data.pop("interior_command_loadout", None)
            path.write_text(json.dumps(data), encoding="utf-8")
            original = path.read_bytes()
            for _ in range(2):
                loaded = module_system.FortressModules(save_path=path)
                self.assertEqual(loaded.command_interior_rank, 3)
                self.assertEqual(loaded.interior_command_loadout, list(cmd.DEFAULT))
                self.assertEqual((loaded.credits, loaded.data_cores), (123456, 37))
                self.assertEqual(path.read_bytes(), original)

    def test_failed_save_rolls_back_purchase_and_configuration(self):
        m = module_system.FortressModules(persistence_enabled=False)
        m.cosmetic_hull = 9
        m.credits, m.data_cores = 20000, 10
        with patch.object(m, "save", return_value=False):
            with self.assertRaises(OSError):
                m.upgrade_room("command")
            with self.assertRaises(OSError):
                m.configure_interior_command("decoy")
        self.assertEqual((m.credits, m.data_cores, m.fortress_rooms["command"]), (20000, 10, 0))
        self.assertEqual(m.interior_command_loadout, ["decoy", "focus"])

class CommandInterface(unittest.TestCase):
    def setUp(self):
        import pygame
        import main
        import ui_kit
        pygame.init()
        pygame.display.set_mode((960, 540))
        self.game = main.Game()
        self.game.modules = module_system.FortressModules(persistence_enabled=False)
        self.game.modules.cosmetic_hull = 12
        self.game.modules.credits, self.game.modules.data_cores = 500000, 100
        self.game.state = self.game.RESEARCH
        self.game._fortress_navigate("ship")
        self.game._fortress_navigate("junction")
        self.game._fire("room_select_command")
        self.addCleanup(ui_kit.set_screen, 960, 540)

    def test_room_purchase_and_loadout_at_resolutions(self):
        import ui_kit
        import pygame
        g = self.game
        self.assertEqual(g.modules.command_interior_rank, 1)
        g._fire("room_upgrade_command")
        self.assertEqual(g.modules.command_interior_rank, 2)
        self.assertEqual((g.modules.credits, g.modules.data_cores), (488000, 96))
        g._fire("cmd_room_pick_focus")
        g._fire("cmd_room_toggle")
        self.assertNotIn("focus", g.modules.interior_command_loadout)
        g._fire("cmd_room_pick_analysis")
        g._fire("cmd_room_toggle")
        self.assertIn("analysis", g.modules.interior_command_loadout)
        for size in ((960, 540), (1280, 720), (540, 960)):
            ui_kit.set_screen(*size)
            buttons = {}
            g._layout_command_room(buttons)
            bounds = pygame.Rect(0, 0, ui_kit.W, ui_kit.H)
            self.assertTrue(all(bounds.contains(b.rect) for b in buttons.values()))

    @patch.object(pve.SFX, "play")
    def test_combat_hud_selects_and_casts(self, _sound):
        g = self.game
        e = enemy()
        g.pve = combat(e, loadout=("focus",))
        g.idle_mode = False
        g.state = g.PLAYING
        g._command_hud_key = None
        g._fire("hud_command")
        self.assertIn("hud_cmd_pick_focus", g._layout_command_hud())
        g._fire("hud_cmd_pick_focus")
        self.assertIn("hud_cmd_cast", g._layout_command_hud())
        g._fire("hud_cmd_cast")
        self.assertIn("focus", g.pve.command_room.active)
        self.assertIsNone(g._command_hud_key)
        g._fire("hud_command")
        self.assertIn("AKTIV", g._layout_command_hud()["hud_cmd_pick_focus"].sub)
        g.pve.command_room.advance(8, True, lambda _: None)
        self.assertIn("ABKLINGZEIT", g._layout_command_hud()["hud_cmd_pick_focus"].sub)
