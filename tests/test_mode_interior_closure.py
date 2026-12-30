"""MOD-03 and Interior entry, persistence and navigation regressions."""
import os
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame
import main
import game_modes
import fortress_map
import fortress_room_system as rooms
import ui_kit
from module_system import FortressModules
from summon_system import SummonSystem


class ModeInteriorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((960, 540))
        cls.temp = tempfile.TemporaryDirectory(prefix="cs_modes_")
        cls.env = patch.dict(os.environ, {"CS_DATA_DIR": cls.temp.name})
        cls.env.start()
        cls.game = main.Game()

    @classmethod
    def tearDownClass(cls):
        cls.env.stop()
        cls.temp.cleanup()

    def setUp(self):
        g = self.game
        g.modules = FortressModules(persistence_enabled=False)
        g.skill_v2_profile = None
        g._series_director = None
        g.summon = SummonSystem()
        g.state = g.MENU
        g._idle_report = None
        g._fortress_nav_stack = ["ship"]
        g._mode_navigation_origin = False
        g._summon_from_interior = False
        g._expedition = None
        g._ops_log_open = False
        g._ops_abort_confirm = False
        g._ui = {}
        g._ptr = None

    def test_summon_entry_moves_to_chamber_at_r8(self):
        g = self.game
        for hull in range(1, 13):
            g.modules.cosmetic_hull = hull
            self.assertEqual("btn_summon" in g._layout_menu(), hull < 8)
            g._fire("btn_summon")
            self.assertEqual(g.state, g.SUMMON if hull < 8 else g.MENU)
            if hull < 8:
                g._fire("sm_tab_col")
                self.assertEqual(g._summon_tab, "collection")
                g._fire("sm_back")
                self.assertEqual(g.state, g.MENU)
        g._fire("btn_research")
        g._fire("res_rooms")
        g._fire("deck_select_summoning")
        self.assertEqual(g.state, g.SUMMON)
        g._fire("sm_tab_col")
        self.assertEqual(g._summon_tab, "collection")
        g._fire("sm_back")
        self.assertEqual(g._fortress_nav_stack, ["ship", "junction"])

    def test_selector_uses_room_access_and_locks_unearned_modes(self):
        g = self.game
        g._fire("btn_modes")
        self.assertEqual(g.state, g.MODES)
        self.assertEqual(len(game_modes.MODES), 5)
        before = dict(g.modules.interior_expeditions)
        for mode in game_modes.MODES:
            g._fire("mode_" + mode.key)
            self.assertEqual(g.state, g.MODES)
        self.assertEqual(g.modules.interior_expeditions, before)
        g.modules.cosmetic_hull = 9
        for mode in game_modes.MODES[1:]:
            self.assertFalse(game_modes.entry_available(mode.key, 9, {}))
            g._fire("mode_" + mode.key)
            self.assertEqual(g.state, g.MODES)
        g._fire("mode_expeditions")
        self.assertEqual(g.selected_deck_id, "navigation_center")
        self.assertEqual(g.state, g.RESEARCH)
        g._fire("room_exit")
        self.assertEqual(g.state, g.MODES)
        self.assertEqual(g._fortress_nav_stack, ["ship"])
        g._fire("modes_back")
        self.assertEqual(g.state, g.MENU)

    def test_series_unlock_evidence_and_pending_mode(self):
        g = self.game
        for key, sector in (("fortress_defense",3),("anomalies",5),("boss_rush",6)):
            self.assertFalse(game_modes.entry_available(key,1,{},sector))
            self.assertTrue(game_modes.entry_available(key,1,{},sector+1))
            self.assertTrue(game_modes.entry_available(key,1,{},1,[(sector,15)]))
            self.assertTrue(game_modes.entry_available(key,1,{},1,(),[sector]))
            self.assertTrue(game_modes.entry_available(key,1,{},1,(),(),1))
        g.modules.highest_campaign = 7
        g._fire("btn_modes")
        g._fire("mode_boss_rush")
        g._fire("series_grade")
        g._fire("series_start")
        self.assertIsNone(g.modules.series["pending"])
        g._fire("series_grade")
        g._fire("series_grade")
        g._fire("series_grade")
        g._fire("series_start")
        self.assertEqual(g.state,g.PLAYING,g.message)
        g.state = g.PAUSED
        g._fire("pau_giveup")
        g._fire("series_back")
        g._fire("mode_anomalies")
        g._fire("series_start")
        self.assertEqual(g.modules.series["pending"]["mode"],"boss_rush")
        g._fire("series_back")
        g._fire("mode_boss_rush")
        g._fire("series_discard")
        g._fire("series_confirm")
        self.assertIsNone(g.modules.series["pending"])

    def test_legacy_navigation_rank_opens_below_r9(self):
        g = self.game
        g.modules.cosmetic_hull = 3
        g.modules.fortress_rooms["navigation_center"] = 1
        g._fire("btn_modes")
        self.assertTrue(g._layout_modes()["mode_expeditions"].enabled)
        g._fire("mode_expeditions")
        self.assertEqual(g.selected_deck_id, "navigation_center")
        g._key(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_AC_BACK))
        self.assertEqual(g.state, g.MODES)
        self.assertEqual(g.modules.fortress_rooms["navigation_center"], 1)

    def test_mode_entry_starts_existing_pve_and_returns_without_duplicate_payment(self):
        g = self.game
        g.modules.cosmetic_hull = 9
        g.modules.highest_campaign = 2
        g.modules.fortress_rooms["navigation_center"] = 1
        g._fire("btn_modes")
        g._fire("mode_expeditions")
        before = (g.modules.credits, g.modules.data_cores, g.modules.highest_campaign)
        g._fire("ops_begin")
        self.assertIsNotNone(g.modules.interior_expeditions["pending"])
        g._fire("ops_route_0")
        self.assertEqual(g.state, g.PLAYING)
        self.assertTrue(g.pve.expedition_mode)
        g.state = g.PAUSED
        g._fire("pau_giveup")
        self.assertEqual(g.state, g.RESEARCH)
        self.assertIsNone(g.modules.interior_expeditions["pending"])
        self.assertEqual((g.modules.credits, g.modules.data_cores, g.modules.highest_campaign), before)
        g._fire("room_exit")
        self.assertEqual(g.state, g.MODES)
        g._fire("mode_expeditions")
        self.assertEqual(g.selected_deck_id, "navigation_center")

    def test_all_room_gates_and_routes_for_each_hull(self):
        g = self.game
        for hull in range(1, 13):
            g.modules.cosmetic_hull = hull
            g.state = g.RESEARCH
            g._fortress_navigate("ship")
            if hull < 8:
                self.assertFalse(g._fortress_navigate("junction"))
                continue
            self.assertTrue(g._fortress_navigate("junction"))
            for room in fortress_map.ROOMS:
                expected = hull >= rooms.INTERIOR_HULL_UNLOCKS[room.key]
                self.assertEqual(fortress_map.accessible(room.key, hull, g.modules.fortress_rooms), expected)
                self.assertEqual(g._fortress_navigate("room", room.key), expected)
                if expected:
                    if room.key == "summoning":
                        g._fortress_navigate("back")
                    else:
                        self.assertTrue(g._layout_fortress_rooms())
                        g._fortress_navigate("back")
            g._fortress_navigate("back")
            g._fortress_navigate("back")
            self.assertEqual(g.state, g.MENU)

    def test_mode_layout_renders_at_supported_sizes(self):
        g = self.game
        g.modules.cosmetic_hull = 9
        g.state = g.MODES
        for size in ((960, 540), (1280, 720), (540, 960)):
            pygame.display.set_mode(size)
            g.draw()
            rows = [g._ui["mode_" + m.key].rect for m in game_modes.MODES]
            self.assertTrue(all(not a.colliderect(b) for a, b in zip(rows, rows[1:])))
            virtual = pygame.Rect(0, 0, max(size), min(size))
            self.assertTrue(all(virtual.contains(r) for r in rows))
            self.assertFalse(rows[-1].colliderect(g._ui["modes_back"].rect))

    def test_eight_functional_rooms_feed_regular_campaign_combat(self):
        g = self.game
        from skilltree_v2 import live_profile
        g.modules.skilltree_state = live_profile.new_state("interior-test")
        g.modules.skilltree_state_present = True
        g.skill_v2_profile = live_profile.load_state(g.modules.skilltree_state)
        g.modules.cosmetic_hull = 12
        g.modules.highest_campaign = 5
        g.modules.highest_stage = 5
        g.modules.fortress_rooms.update({key: 1 for key in rooms.ROOMS})
        g.modules.interior_hangar_rank = 5
        g.modules.interior_hangar_slots = ["hunter", "bomber", "siege", "shield", "jammer", "tech"]
        g.modules.get("hangar").level = 15
        g.modules.interior_crew = [{"role": "navigation", "officer": None}]
        g.modules.interior_research["researched"] = ["F01"]
        g.modules.interior_research["inventory"] = ["F01"]
        g.modules.interior_research["loadout"]["weapon"] = "F01"
        g.selected_sector = 1
        g._try_enter_stage(1)
        self.assertEqual(g.state, g.PLAYING)
        c = g.pve
        self.assertIsNotNone(c.command_room)
        self.assertIsNotNone(c.crew_room)
        self.assertIsNotNone(c.energy_room)
        self.assertEqual(c.interior_hangar.rank, 5)
        self.assertEqual(c.interior_hangar.slots[2], "siege")
        self.assertEqual(c.research.loadout["weapon"], "F01")
        self.assertEqual(c.room_scan_charges, 1)
        self.assertEqual(c.repair_uses_left, 1)
        self.assertEqual(g.modules.fortress_rooms["navigation_center"], 1)
        self.assertEqual(g.modules.interior_expeditions["serial"], 0)

    def test_room_preview_and_purchase_share_requirements(self):
        g = self.game
        g.modules.cosmetic_hull = 1
        g.modules.highest_campaign = 1
        g.modules.credits = g.modules.data_cores = 0
        for room in rooms.ROOMS:
            with self.subTest(room=room):
                quote = g.modules.room_upgrade_quote(room)
                self.assertTrue(g.modules.room_upgrade_requirements(quote))
                self.assertFalse(g._room_upgrade_display_state(room)["enabled"])
                with self.assertRaises(ValueError):
                    g.modules.upgrade_room(room)
        g.modules.cosmetic_hull = 12
        g.modules.highest_campaign = 15
        g.modules.credits, g.modules.data_cores = 10**7, 1000
        for room in rooms.ROOMS:
            with self.subTest(room=room):
                quote = g.modules.room_upgrade_quote(room)
                self.assertFalse(g.modules.room_upgrade_requirements(quote))
                self.assertTrue(g._room_upgrade_display_state(room)["enabled"])
                before = g.modules.credits, g.modules.data_cores
                g.modules.upgrade_room(room)
                self.assertEqual((g.modules.credits, g.modules.data_cores),
                                 (before[0] - quote["credits"], before[1] - quote["cores"]))

    def test_existing_expedition_resumes_and_settles_once_from_selector(self):
        from tests.test_interior_ops import complete

        g = self.game
        g.modules.cosmetic_hull = 9
        g.modules.highest_campaign = 2
        g.modules.fortress_rooms["navigation_center"] = 1
        plan = g.modules.expedition_begin(1)
        g._fire("btn_modes")
        g._fire("mode_expeditions")
        g._fire("ops_resume")
        run = g._expedition
        self.assertEqual(run.plan, plan)
        self.assertEqual(g.modules.interior_expeditions["serial"], 1)
        complete(run)
        before = g.modules.credits
        g._ops_close(True)
        self.assertGreater(g.modules.credits, before)
        paid = g.modules.credits
        self.assertEqual(g.modules.expedition_finish(run), (0, 0))
        self.assertEqual(g.modules.credits, paid)
        self.assertIsNone(g.modules.interior_expeditions["pending"])
        g._fire("room_exit")
        self.assertEqual(g.state, g.MODES)


if __name__ == "__main__":
    unittest.main()
