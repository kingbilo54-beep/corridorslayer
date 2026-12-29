import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("CS_DATA_DIR", tempfile.mkdtemp(prefix="cs_repairs_"))

import pygame
import main
import module_system
import milestone_system
import pve_system
import rpg_config as cfg
import summon_system
import ui_kit


class ConfirmedRepairTests(unittest.TestCase):
    def test_registry_preserves_current_champions_and_rejects_duplicate_ids(self):
        self.assertEqual({h["key"] for h in cfg.HEROES}, {"ingenieur", "lyra", "nova", "kuroi", "lunara", "solaris"})
        self.assertEqual(cfg.UNITS_BY_KEY["nova"]["stats"]["dmg_mult"], 1.0)
        self.assertEqual(cfg.CHAMPION_SKILLS["lyra"]["kind"], "crit")
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "registry.json"
            item = json.loads((Path(cfg.__file__).parent / "champions" / "registry.json").read_text(encoding="utf-8"))["champions"][0]
            path.write_text(json.dumps({"champions": [item, item]}), encoding="utf-8")
            with self.assertRaises(ValueError):
                cfg.load_champion_registry(path)
            item["id"] = "Bad-ID"
            path.write_text(json.dumps({"champions": [item]}), encoding="utf-8")
            with self.assertRaises(ValueError):
                cfg.load_champion_registry(path)

    def test_three_champions_equip_and_rank_save_load(self):
        s = summon_system.SummonSystem()
        from champion_v2 import XP
        keys = ["lunara", "ingenieur", "lyra", "nova", "kuroi"]
        for slot, key in enumerate(keys):
            s.v2.stars[key] = 0
            s.equip(slot, key)
        s.v2.xp["nova"] = XP[4]
        s._sync_champions()
        restored = summon_system.SummonSystem()
        restored.restore(s.serialize())
        self.assertEqual([key for key, _ in restored.equipped_heroes()], keys)
        self.assertEqual(restored.champion_levels["nova"], 4)

    def test_missing_champion_sprite_falls_back_to_procedural_image(self):
        key = "fallback_test_champion"
        unit = {"key": key, "hero": True, "rarity": "R", "name": "TEST",
                "stats": {"dmg_mult": 1, "rate_mult": 1, "hp": 1}, "dir": "missing",
                "sprite": "missing/not_here.png"}
        with mock.patch.dict(cfg.UNITS_BY_KEY, {key: unit}):
            image = summon_system.SummonSystem.sprite(key, 48)
        self.assertIsNotNone(image)
        self.assertEqual(image.get_size(), (48, 48))

    def test_missing_portrait_uses_existing_sprite_fallback(self):
        key = "lyra"
        summon_system._portrait_cache.pop(("portrait", key, 48), None)
        fallback = pygame.Surface((48, 48), pygame.SRCALPHA)
        with mock.patch.object(summon_system.SummonSystem, "sprite", return_value=fallback):
            result = summon_system.SummonSystem.portrait(key, 48)
        self.assertIsNotNone(result)
        self.assertEqual(result.get_height(), 48)
        summon_system._portrait_cache.pop(("portrait", key, 48), None)

    def test_offline_report_success_clears_pending_before_repeat_claim(self):
        game = object.__new__(main.Game)
        game._idle_report = {"credits": 12, "cores": 1}
        game.modules = SimpleNamespace(credits=10, data_cores=2)
        game._save_modules = lambda: True
        game.show_message = lambda *args, **kwargs: None
        with mock.patch.object(main.SFX, "play"):
            main.Game._collect_idle_report(game)
            main.Game._collect_idle_report(game)
        self.assertEqual((game.modules.credits, game.modules.data_cores), (22, 3))
        self.assertIsNone(game._idle_report)

    def test_live_idle_payout_is_exactly_once_after_success(self):
        game = object.__new__(main.Game)
        game.idle_combat = SimpleNamespace(credits=9, data_cores_earned=2)
        game.modules = SimpleNamespace(credits=4, data_cores=1)
        game.quests = SimpleNamespace(record=lambda *args: None)
        game._save_modules = lambda: True
        self.assertTrue(main.Game._collect_idle_loot(game))
        self.assertTrue(main.Game._collect_idle_loot(game))
        self.assertEqual((game.modules.credits, game.modules.data_cores), (13, 3))
    def test_25_collection_entries_scroll_without_card_compression(self):
        old_size = (ui_kit.W, ui_kit.H)
        ui_kit.set_screen(1280, 720)
        game = object.__new__(main.Game)
        items = [{"unit": {"key": f"unit_{i}", "hero": False}, "count": 1, "owned": True}
                 for i in range(25)]
        game.summon = SimpleNamespace(owned={})
        game._collection_scroll = 0
        try:
            with mock.patch("champion_catalog.collection_rows", return_value=items):
                rects = main.Game._collection_card_rects(game)
                self.assertEqual(len(rects), 25)
                self.assertEqual(len({r.h for _, r in rects}), 1)
                self.assertGreater(main.Game._collection_max_scroll(game), 0)
        finally:
            ui_kit.set_screen(*old_size)

    def test_text_render_signature_accepts_rank_label(self):
        surface = pygame.Surface((200, 80), pygame.SRCALPHA)
        font = pygame.font.Font(None, 16)
        rect = main.text(surface, "RANG L2 · 3/100 XP", font, (0, 255, 255), (100, 30), "center")
        self.assertTrue(surface.get_rect().contains(rect))

    def test_general_and_boss_kill_milestones_do_not_double_count(self):
        game = object.__new__(main.Game)
        game.milestones = milestone_system.MilestoneSystem()
        for metric in ("kills", "elite_kills", "boss_kills"):
            main.Game._record_kill_milestones(game, metric, 1)
        self.assertEqual(game.milestones.progress["kills"], 1)
        self.assertEqual(game.milestones.progress["boss_kills"], 1)

    def test_idle_report_and_live_buffer_persist(self):
        path = Path(tempfile.mkdtemp()) / "modules.json"
        with mock.patch.object(module_system, "SAVE_PATH", path):
            modules = module_system.FortressModules()
            modules.pending_idle_report = {"credits": 321, "cores": 2, "away_s": 7200, "capped_s": 7200}
            modules.live_idle_credits, modules.live_idle_cores = 77, 3
            self.assertTrue(modules.save())
            restored = module_system.FortressModules()
        self.assertEqual(restored.pending_idle_report["credits"], 321)
        self.assertEqual((restored.live_idle_credits, restored.live_idle_cores), (77, 3))

    def test_idle_report_payout_rolls_back_if_save_fails(self):
        game = object.__new__(main.Game)
        game._idle_report = {"credits": 12, "cores": 1}
        game.modules = SimpleNamespace(credits=10, data_cores=2)
        game._save_modules = lambda: False
        self.assertFalse(main.Game._collect_idle_report(game))
        self.assertEqual((game.modules.credits, game.modules.data_cores), (10, 2))
        self.assertIsNotNone(game._idle_report)

    def test_live_idle_payout_preserves_buffer_if_save_fails(self):
        game = object.__new__(main.Game)
        game.idle_combat = SimpleNamespace(credits=40, data_cores_earned=2)
        game.modules = SimpleNamespace(credits=5, data_cores=1)
        game._save_modules = lambda: False
        self.assertFalse(main.Game._collect_idle_loot(game))
        self.assertEqual((game.idle_combat.credits, game.idle_combat.data_cores_earned), (40, 2))
        self.assertEqual((game.modules.credits, game.modules.data_cores), (5, 1))

    def test_offline_reward_uses_real_campaign_id(self):
        game = object.__new__(main.Game)
        game.modules = SimpleNamespace(prev_saved_at=1.0, highest_campaign=3,
                                       highest_stage=7, ship_level=4, ng_plus=0)
        game.skills = SimpleNamespace(modifiers=lambda: {})
        game.rpg = SimpleNamespace(stat_bonuses=lambda: {"dmg_pct": 0.0})
        game.summon = SimpleNamespace(equipped_heroes=lambda: [])
        with mock.patch.object(main.time, "time", return_value=10000.0), \
             mock.patch.object(main.pve_sys, "idle_nominal_reward", return_value=20) as reward:
            main.Game._compute_idle_report(game)
        self.assertEqual(reward.call_args.kwargs["campaign_id"], 3)

    def test_hangar_damage_multiplier_levels_8_to_15(self):
        combat = pve_system.PvECombat()
        for level in range(1, 16):
            combat.hangar_level = level
            self.assertAlmostEqual(combat.hangar_drone_damage_mult(), 1 + .04 * max(0, level - 7))
        self.assertEqual(module_system.module_effect_values("hangar", 15)[1], "Drohnenschaden: +32%")

    def test_weekly_layout_fits_five_cards_banner_and_button_at_1280x720(self):
        old_size = (ui_kit.W, ui_kit.H)
        ui_kit.set_screen(1280, 720)
        game = object.__new__(main.Game)
        game.state = main.Game.QUESTS_WEEKLY
        game.quests = SimpleNamespace(active_defs=lambda _scope: [{"id": f"q{i}"} for i in range(5)])
        try:
            layout = main.Game._layout_quests(game)
            rects = [layout[f"qcard_q{i}"].rect for i in range(5)]
            banner, claim = layout["q_bonus"].rect, layout["q_bonus_go"].rect
            self.assertTrue(all(r.top >= 0 and r.bottom <= 720 for r in rects))
            self.assertLessEqual(banner.bottom, 720)
            self.assertLessEqual(claim.bottom, 720)
            self.assertTrue(banner.contains(claim))
            self.assertTrue(all(a.bottom <= b.top for a, b in zip(rects, rects[1:])))
        finally:
            ui_kit.set_screen(*old_size)


    def test_collection_renderer_survives_required_owned_and_equipped_scenarios(self):
        old_size = (ui_kit.W, ui_kit.H)
        old_screen = main.SCREEN
        old_pool = cfg.ALL_PULLABLE
        ui_kit.set_screen(1280, 720)
        main.SCREEN = pygame.Surface((1280, 720), pygame.SRCALPHA)
        try:
            game = main.Game()
            game.state = game.SUMMON
            game._summon_tab = "collection"
            game.draw_summon()  # no owned champions
            game.summon.owned["ingenieur"] = 1
            game.draw_summon()  # one champion, base rank
            for hero in cfg.HEROES:
                game.summon.owned[hero["key"]] = 1
                game.summon.champion_levels[hero["key"]] = 3
            game.summon.equipped = [hero["key"] for hero in cfg.HEROES]
            game.draw_summon()  # mixed rarities, ranks, and all three slots
            extras = []
            for i in range(10):
                unit = dict(cfg.UNITS[0])
                unit["key"] = f"collection_ui_test_{i}"
                unit["name"] = f"TEST UNIT {i}"
                unit["stats"] = dict(cfg.UNITS[0].get("stats", {}))
                extras.append(unit)
            cfg.ALL_PULLABLE = list(old_pool) + extras
            game._collection_scroll = 0
            game.draw_summon()  # 25 total collection cards
            game._collection_scroll = game._collection_max_scroll()
            game.draw_summon()  # bottom of the scroll viewport
        finally:
            cfg.ALL_PULLABLE = old_pool
            main.SCREEN = old_screen
            ui_kit.set_screen(*old_size)
if __name__ == "__main__":
    unittest.main()
