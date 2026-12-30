"""Research, fabrication, save isolation and live PvE equipment regressions."""
import os
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import interior_research as tech
from module_system import FortressModules
from research_combat import ResearchCombat
from tests.test_arsenal_v2 import combat, enemy, step
from skilltree_v2 import arsenal
import pve_system as pve


def rich(path=None):
    m = FortressModules(save_path=path, persistence_enabled=path is not None)
    m.cosmetic_hull = 12
    m.fortress_rooms.update(lab=3, production=1, command=1)
    m.interior_hangar_rank = 2
    m.credits, m.data_cores = 1000000, 1000
    return m


class ResearchRules(unittest.TestCase):
    def test_catalog_gates_and_deferred(self):
        self.assertEqual(set(tech.TECH), {f"F{i:02}" for i in range(1, 15)})
        m = rich()
        for key in ("F08", "F11"):
            self.assertFalse(tech.TECH[key].deferred)
            self.assertTrue(tech.requirements(key, {"researched": list(tech.TECH)}, 12,
                                              m.fortress_rooms, 2))
        m.fortress_rooms.update(reactor_chamber=2, defense_center=2)
        for key in ("F08", "F11"):
            self.assertFalse(tech.requirements(key, {"researched": list(tech.TECH)}, 12,
                                               m.fortress_rooms, 2))
        m.cosmetic_hull = 8
        with self.assertRaises(ValueError):
            m.research_action("start", "F01", now=100)
        m.cosmetic_hull = 12
        with self.assertRaises(ValueError):
            m.research_action("start", "F03", now=100)
        m.research_action("start", "F01", now=100)
        self.assertEqual((m.credits, m.data_cores), (997500, 998))
        with self.assertRaises(ValueError):
            m.research_action("start", "F02", now=100)

    def test_offline_pause_unique_missions_and_clock_rollback(self):
        m = rich()
        m.research_action("start", "F01", now=100)
        m.research_action("pause", now=160)
        self.assertEqual(m.research_view(500)["project"]["elapsed"], 60)
        m.research_action("pause", now=500)
        m.research_mission_win(1, 5, now=500)
        m.research_mission_win(1, 5, now=500)
        self.assertEqual(len(m.interior_research["project"]["missions"]), 1)
        self.assertAlmostEqual(m.research_view(490)["project"]["elapsed"], 204)
        for stage in range(1, 5):
            m.research_mission_win(2, stage, now=500)
        self.assertIn("F01", m.interior_research["researched"])
        self.assertIsNone(m.interior_research["project"])
        self.assertIn("F01", m.research_view(1000)["researched"])

    def test_cancel_refund_and_completion(self):
        m = rich()
        m.research_action("start", "F01", now=100)
        m.research_action("cancel", now=460)
        self.assertEqual((m.credits, m.data_cores), (998750, 999))
        m.research_action("start", "F02", now=500)
        self.assertIn("F02", m.research_view(1400)["researched"])
        self.assertNotIn("F02", m.interior_research["researched"])
        m.research_action("craft", "F02", now=1400)
        self.assertIn("F02", m.interior_research["inventory"])

    def test_crafting_conversions_and_compatibility(self):
        m = rich()
        m.interior_research["researched"] = [k for k in tech.TECH if not tech.TECH[k].deferred]
        for k in ("F01", "F02", "F03", "F06", "F04", "F07", "F05"):
            m.research_action("craft", k, now=100)
        m.research_action("equip", "F01", "weapon", now=100)
        m.research_action("equip", "F03", "ammo", now=100)
        with self.assertRaises(ValueError):
            m.research_action("craft", "F09", now=100)
        with self.assertRaises(ValueError):
            m.research_action("equip", "F02", "weapon", now=100)
        m.research_action("equip", None, "ammo", now=100)
        m.research_action("craft", "F09", now=100)
        m.research_action("craft", "F10", now=100)
        inv = m.interior_research["inventory"]
        self.assertIn("F09", inv)
        self.assertIn("F10", inv)
        self.assertNotIn("F03", inv)
        self.assertNotIn("F04", inv)
        with self.assertRaises(ValueError):
            m.research_action("craft", "F08", now=100)
        m.research_action("equip", "F09", "ammo", now=100)
        m.research_action("equip", "F10", "aux", now=100)

    def test_save_rollback_slots_and_legacy_scan_cells(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d)/"slot1.json", Path(d)/"slot2.json"
            m = rich(a)
            m.repair_cells = 2
            m.save()
            n = FortressModules(save_path=b)
            n.save()
            with patch.object(m, "save", return_value=False):
                with self.assertRaises(OSError):
                    m.research_action("start", "F01", now=100)
            self.assertIsNone(m.interior_research["project"])
            m.research_action("start", "F01", now=100)
            loaded = FortressModules(save_path=a)
            self.assertEqual(loaded.repair_cells, 2)
            self.assertEqual(loaded.fortress_rooms["lab"], 3)
            self.assertIn("F01", loaded.research_view(820)["researched"])
            self.assertIsNone(FortressModules(save_path=b).interior_research["project"])
        self.assertEqual(tech.clean(None), tech.empty())

    def test_lab_practice_bench_before_production(self):
        m = rich()
        m.fortress_rooms["production"] = 0
        m.interior_research["researched"] = ["F01", "F05"]
        m.research_action("craft", "F01", now=100)
        with self.assertRaises(ValueError):
            m.research_action("craft", "F05", now=100)


class ResearchCombatTests(unittest.TestCase):
    def test_pressure_shot_interval_speed_and_damage(self):
        c = combat({}, enemy(350))
        base_t, base_d = c.attack_rate, c.cannon_damage
        c.configure_research({"weapon": "F01", "ammo": None, "aux": None})
        self.assertAlmostEqual(c.attack_rate, 1.65*base_t)
        c._fire_arsenal_salvo((155, 270), c.enemies, 100)
        shot = c.projectiles[0]
        self.assertAlmostEqual(shot.damage, 1.55*base_d)
        self.assertAlmostEqual(shot.speed, .8*c.arsenal_runtime.stats.projectile_speed)

    def test_beam_time_integration_and_fire_pause(self):
        for fps in (30, 60, 144):
            with self.subTest(fps=fps):
                e = enemy(350)
                c = combat({}, e)
                c.configure_research({"weapon": "F02", "ammo": None, "aux": None})
                expected = .90*c.cannon_damage/c.attack_rate*2
                before = e.hp
                with patch("research_combat.random.random", return_value=.999), patch.object(pve.SFX, "play"):
                    step(c, 2, fps)
                    dealt = before-e.hp
                    c.toggle_main_fire()
                    step(c, 1, fps)
                    self.assertEqual(before-dealt, e.hp)
                    c.toggle_main_fire()
                    step(c, .2, fps)
                self.assertAlmostEqual(dealt, expected, delta=expected*.02)
                self.assertFalse(any(not p.is_drone and p.kind == "player" for p in c.projectiles))

    def test_adhesive_delayed_hit_and_special_salvo_no_pierce(self):
        e = enemy(350)
        c = combat(arsenal.PRESETS[36], e)
        c.configure_research({"weapon": "F01", "ammo": "F03", "aux": None})
        self.assertTrue(c.research_action("arm"))
        with patch.object(pve.SFX, "play"):
            c._fire_arsenal_salvo((155,270), [e], 100)
            self.assertTrue(c.projectiles[0].research_ammo)
            self.assertTrue(all(not p.piercing for p in c.projectiles))
            self.assertFalse(c.projectiles[0].arsenal_salvo.cadence_bonus)
            c.main_fire_enabled = False
            step(c, 2)
        self.assertEqual(c.research.metrics["ammo_fired"], 1)
        self.assertGreater(c.research.metrics["research_delayed_damage"], 0)
        self.assertFalse(c.research.pending)

    def test_delayed_effect_cannot_cross_phase_or_invulnerability(self):
        e = enemy(350, boss=True, kind="astral_centaur")
        c = combat({}, e)
        r = ResearchCombat({"weapon":"F01","ammo":"F03","aux":None})
        r.on_hit(c, "adhesive", e, None, 100, e.x, e.y)
        e.boss_phase = 2
        before = e.hp
        r.advance(c, 1.1, None)
        self.assertEqual(before, e.hp)
        self.assertFalse(r.pending)

    def test_ricochet_is_a_single_physical_projectile(self):
        first, second = enemy(300), enemy(365)
        c = combat({}, first, second)
        c.configure_research({"weapon":"F01","ammo":"F06","aux":None})
        c._research_contact("ricochet", first, None, 100., first.x, first.y)
        self.assertEqual(len(c.projectiles), 1)
        self.assertTrue(c.projectiles[0].research_secondary)
        before = second.hp
        c.main_fire_enabled = False
        with patch.object(pve.SFX, "play"):
            step(c, .5)
        self.assertGreater(before, second.hp)
        self.assertEqual(c.research.metrics["research_ricochet_damage"], 60.)
        self.assertFalse(c.projectiles)

    def test_front_field_direction_capacity_and_cooldown(self):
        c = combat({})
        c.max_player_hp = c.player_hp = 1000
        c.configure_research({"weapon":"standard","ammo":None,"aux":"F05"})
        self.assertTrue(c.research_action("field"))
        self.assertFalse(c.research_action("field"))
        self.assertEqual(c._apply_player_damage(30, 100,270, projectile_direction=(1,0)), 30)
        self.assertEqual(c._apply_player_damage(100, 100,270, projectile_direction=(-1,0)), 20)
        self.assertEqual(c.research.metrics["field_absorbed"], 80)
        c.research.clock += 18
        self.assertTrue(c.research_action("field"))
        self.assertEqual(c.research.field_left, 0)
        c.research.clock += 18
        self.assertFalse(c.research_action("field"))

    def test_mode_limits_and_reset(self):
        r = ResearchCombat({"weapon":"F01","ammo":"F09","aux":None})
        self.assertTrue(r.change_mode())
        self.assertFalse(r.arm())
        r.clock += 2
        self.assertTrue(r.arm())
        self.assertEqual(r.fire_ammo(), "ricochet")
        self.assertFalse(r.arm())
        r.clock += 10
        self.assertTrue(r.arm())
        r.clock += 4
        self.assertIsNone(r.fire_ammo())
        self.assertEqual(r.ammo_left, 3)

    def test_mine_replaces_bomber_and_does_not_duplicate(self):
        e = enemy(330)
        c = combat({}, e)
        c.hangar_level = 2
        c.configure_interior_hangar(2, ["bomber"] + ["hunter"]*5)
        c.drones = [pve.DroneUnit(0, 120, 270, 0, 0, spawn_t=1)]
        c.configure_research({"weapon":"standard","ammo":None,"aux":"F07"})
        self.assertTrue(c.research_action("mine"))
        self.assertTrue(c.research.launch_mine(c, 120,270,e,100))
        self.assertFalse(c.research.launch_mine(c, 120,270,e,100))
        c.main_fire_enabled = False
        with patch.object(pve.SFX, "play"):
            step(c, 2)
        self.assertEqual(c.research.metrics["mine_detonations"], 1)
        self.assertAlmostEqual(c.research.metrics["research_mine_damage"], 40600., delta=1)
        self.assertIsNone(c.research.mine)

    def test_relay_requires_contact_different_target_and_offensive_drone(self):
        a,b = enemy(320),enemy(390)
        c = combat({},a,b)
        c.enable_arsenal({}, arsenal.Loadout(hangar=2))
        c.drones = [pve.DroneUnit(0, 120, 270, 0, 0, spawn_t=1)]
        c.configure_research({"weapon":"F02","ammo":None,"aux":"F04"})
        c.research.beam_target = a
        c.research.secondary = b
        self.assertFalse(c.research_action("relay"))
        c.research.beam_contact = 1.5
        self.assertTrue(c.research_action("relay"))
        self.assertFalse(c.research_action("relay"))
        with patch.object(pve.SFX, "play"):
            step(c, 1)
        self.assertGreater(c.research.metrics["relay_ticks"], 0)

    def test_staff_device_shared_budget_and_pending_order(self):
        e = enemy(330)
        c = combat({}, e)
        c.configure_research({"weapon":"F02", "ammo":None, "aux":"F10"})
        r = c.research
        r.shared_left = 0
        with patch.object(r, "has_role", return_value=True):
            self.assertFalse(c.research_action("mine"))
            self.assertFalse(c.research_action("hybrid_mine"))
            r.shared_left = 2
            with patch.object(r, "relay_valid", return_value=True):
                self.assertTrue(c.research_action("hybrid_mine"))
                r.shared_left = 1
                self.assertFalse(r.launch_mine(c, 120, 270, e, 100))
                self.assertEqual(r.shared_left, 1)
                self.assertIsNone(r.mine_order)

    def test_relay_secondary_has_no_command_bonus_and_ends_on_pause(self):
        a,b = enemy(320),enemy(390)
        c = combat({}, a,b)
        c.enable_arsenal({}, arsenal.Loadout(hangar=2))
        c.drones = [pve.DroneUnit(0, 120, 270, 0, 0, spawn_t=1)]
        c.configure_research({"weapon":"F02", "ammo":None, "aux":"F04"})
        r = c.research
        r.beam_target, r.secondary, r.beam_contact = a, b, 1.5
        with patch.object(c, "_command_bonus", return_value=.5), \
             patch("research_combat.random.random", return_value=.999), patch.object(pve.SFX, "play"):
            self.assertTrue(c.research_action("relay"))
            step(c, .5)
            self.assertAlmostEqual(r.metrics["research_beam_damage"] / r.metrics["research_beam_secondary_damage"], 2.25)
            c.main_fire_enabled = False
            step(c, .1)
        self.assertEqual(r.relay_until, 0)
        self.assertIsNone(r.beam)

    def test_reserve_device_requires_inventory_when_loading(self):
        raw = tech.empty()
        raw["loadout"]["aux"] = "F08"
        with self.assertRaises(ValueError):
            tech.clean(raw)
        raw["inventory"] = ["F08"]
        self.assertEqual(tech.clean(raw)["loadout"]["aux"], "F08")


class ResearchRoomUITests(unittest.TestCase):
    def test_research_craft_and_equipment_navigation_render(self):
        import pygame
        import main
        import ui_kit
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"CS_DATA_DIR":tmp}):
            g = main.Game()
            g._fire("slot_new")
            g._fire("slot_choose_1")
            g.state = g.RESEARCH
            g.modules.cosmetic_hull = 12
            g.modules.fortress_rooms.update(lab=3, production=1)
            g.modules.credits, g.modules.data_cores = 100000, 100
            g._fire("res_rooms")
            g._fire("room_select_lab")
            g._fire("research_open")
            self.assertTrue(g._research_panel)
            try:
                for size in ((960,540),(1280,720),(540,960)):
                    pygame.display.set_mode(size)
                    ui_kit.begin_frame()
                    for tab in ("research","craft","equip"):
                        g._fire("research_tab_"+tab)
                        g._ui = g._layout_fortress_rooms()
                        viewport = pygame.Rect(0,0,ui_kit.W,ui_kit.H)
                        self.assertTrue(all(viewport.contains(b.rect) for b in g._ui.values()))
                        g._prev_state = g.RESEARCH
                        g._fade = 0
                        g.draw()
                g._fire("research_tab_research")
                g._fire("research_start")
                self.assertIsNotNone(g.modules.interior_research["project"])
                g.modules.research_mission_win(1,1)
                g._fire("research_close")
                self.assertFalse(g._research_panel)
            finally:
                pygame.display.set_mode((960,540))
                ui_kit.begin_frame()
