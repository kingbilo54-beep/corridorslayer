"""Regression coverage for transactional saves and shared background drawing."""
import os
import logging
import math
import tempfile
import unittest
from collections import OrderedDict
from pathlib import Path
from unittest import mock

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_test_data = tempfile.TemporaryDirectory(prefix="cs_technical_repairs_")
os.environ["CS_DATA_DIR"] = _test_data.name

import pygame

pygame.init()
pygame.display.set_mode((960, 540))

import main
import module_system
import pve_system
import save_store
import summon_system
import campaign_system
import map_locations
import milestone_system
import ship_movement
import combat_fx
import ui_kit
import fortress_room_system
import fortress_interior


def tearDownModule():
    logger = logging.getLogger("corridor_slayer")
    for handler in list(logger.handlers):
        handler.close()
        logger.removeHandler(handler)


class PointerCaptureTests(unittest.TestCase):
    def test_scroll_pointer_is_not_treated_as_pressed_button(self):
        game = main.Game()
        game._ptr = {"kind": "milestone_scroll", "last_y": 123}

        self.assertFalse(game._pressed("ms_back"))

        game._ptr = {"kind": "btn", "id": "ms_back"}
        self.assertTrue(game._pressed("ms_back"))
        self.assertFalse(game._pressed("snd_ms"))

class UITextLayoutRegressionTests(unittest.TestCase):
    def test_two_line_buttons_keep_both_labels_inside_the_visible_frame(self):
        original_screen = (ui_kit.W, ui_kit.H)
        try:
            for size in ((960, 540), (1280, 720), (540, 960)):
                with self.subTest(size=size):
                    pygame.display.set_mode(size)
                    surface = ui_kit.begin_frame()
                    touch_rect = pygame.Rect(ui_kit.u(20), ui_kit.u(20),
                                             ui_kit.u(300), ui_kit.u(34))
                    button = ui_kit.Btn(
                        "two_line", touch_rect, "FORTRESS-INNENAUSBAU",
                        "ERFORDERT LEVEL 15 · AKTUELL 14", ui_kit.VIOLET)
                    original = ui_kit._draw_stacked_button_labels
                    captured = []

                    def capture(*args, **kwargs):
                        result = original(*args, **kwargs)
                        captured.append((args[1].copy(), result))
                        return result

                    with mock.patch.object(ui_kit, "_draw_stacked_button_labels",
                                           side_effect=capture):
                        ui_kit.draw_compact_btn(surface, button)
                        ui_kit.draw_btn(surface, button)
                    self.assertEqual(len(captured), 2)
                    for slot, (title_rect, sub_rect) in captured:
                        self.assertTrue(slot.contains(title_rect))
                        self.assertTrue(slot.contains(sub_rect))
                        self.assertLessEqual(title_rect.bottom, sub_rect.top)
        finally:
            ui_kit.set_screen(*original_screen)

    def test_weekly_cards_have_disjoint_description_progress_and_reward_rows(self):
        original_screen = (ui_kit.W, ui_kit.H)
        try:
            for size in ((960, 540), (1280, 720), (540, 960)):
                with self.subTest(size=size):
                    pygame.display.set_mode(size)
                    ui_kit.begin_frame()
                    game = main.Game()
                    game.state = game.QUESTS_WEEKLY
                    ui = game._layout_quests()
                    self.assertEqual(len(game._quest_cards), 5)
                    bonus = ui["q_bonus"].rect
                    for qid, rect in game._quest_cards:
                        q = next(item for item in game.quests.active_defs("weekly")
                                 if item["id"] == qid)
                        status = f"0/{q['goal']}"
                        reward = game._reward_text(q["rewards"])
                        layout = main._quest_card_layout(
                            rect, q["name"], q["desc"], status, reward)
                        title = layout["title_font"].render(q["name"], True,
                                                             (255, 255, 255)).get_rect(
                            topleft=layout["title_pos"])
                        desc = layout["desc_font"].render(q["desc"], True,
                                                           (255, 255, 255)).get_rect(
                            topleft=layout["desc_pos"])
                        progress = layout["progress_row"]
                        reward_rect = layout["reward_font"].render(
                            reward, True, (255, 255, 255)).get_rect(
                            midleft=layout["reward_pos"])
                        self.assertTrue(rect.contains(title))
                        self.assertTrue(rect.contains(desc))
                        self.assertTrue(rect.contains(progress))
                        self.assertTrue(rect.contains(reward_rect))
                        self.assertLessEqual(title.bottom, desc.top)
                        self.assertLessEqual(desc.bottom, progress.top)
                        self.assertLessEqual(progress.bottom, reward_rect.top)
                        self.assertLessEqual(rect.bottom, bonus.top)
        finally:
            ui_kit.set_screen(*original_screen)


class FortressArtworkTests(unittest.TestCase):
    def test_all_ten_imported_interiors_load_and_keep_their_aspect_ratio(self):
        surface = pygame.Surface((960, 540), pygame.SRCALPHA)
        self.assertEqual(len(fortress_interior.LOCATIONS), 10)
        for location_id, info in fortress_interior.LOCATIONS.items():
            with self.subTest(location=location_id):
                stages = range(4) if fortress_interior.LOCATIONS[location_id].get("paths") else (0,)
                for level in stages:
                    image = fortress_interior.location_image(location_id, level)
                    self.assertIsNotNone(image)
                    target = fortress_interior.draw_location_art(surface, location_id, level)
                    self.assertIsNotNone(target)
                    ratio_before = image.get_width() / image.get_height()
                    ratio_after = target.width / target.height
                    self.assertAlmostEqual(ratio_before, ratio_after, places=2)

    def test_interior_asset_caches_remain_bounded_after_browsing_all_stages(self):
        surface = pygame.Surface((960, 540), pygame.SRCALPHA)
        for location_id, info in fortress_interior.LOCATIONS.items():
            stages = range(4) if info.get("paths") else (0,)
            for level in stages:
                fortress_interior.draw_location_art(surface, location_id, level)
                fortress_interior.draw_location_card(
                    surface, pygame.Rect(10, 10, 220, 140), location_id,
                    level=level)
        self.assertLessEqual(len(fortress_interior._LOCATION_IMAGES),
                             fortress_interior._LOCATION_IMAGE_LIMIT)
        self.assertLessEqual(len(fortress_interior._SCALED_IMAGES),
                             fortress_interior._SCALED_IMAGE_LIMIT)

    def test_room_specific_art_feedback_animates_without_replacing_the_view(self):
        frames = []
        for elapsed in (0.0, 1.0):
            surface = pygame.Surface((640, 360), pygame.SRCALPHA)
            fortress_interior.draw_entered_room(surface, "lab", 1, elapsed)
            frames.append(pygame.image.tostring(surface, "RGBA"))
        self.assertNotEqual(frames[0], frames[1])

    def test_non_upgrade_decks_are_navigable_without_new_upgrade_mechanics(self):
        game = main.Game()
        game.state = game.RESEARCH
        game.modules.cosmetic_hull = 12
        game._fire("res_rooms")
        game._fire("deck_select_hangar_deck")
        self.assertTrue(game._room_entered)

        ui = game._layout_fortress_rooms()
        self.assertIn("room_exit", ui)
        self.assertNotIn("room_upgrade_hangar_deck", ui)
        self.assertEqual(game.selected_deck_id, "hangar_deck")

        game._fire("room_exit")
        self.assertEqual(game.selected_deck_id, "central_junction")
    def test_fortress_map_includes_all_eleven_rooms_inside_viewport(self):
        game = main.Game()
        game.state = game.RESEARCH
        game.modules.cosmetic_hull = 12
        game._fire("res_rooms")
        for size in ((960, 540), (1280, 720), (540, 960)):
            with self.subTest(size=size):
                ui_kit.set_screen(*size)
                ui = game._layout_fortress_rooms()
                from fortress_map import MapButton, ROOMS
                room_buttons = [b for b in ui.values() if isinstance(b, MapButton)]
                self.assertEqual(len(room_buttons), len(ROOMS))
                bounds = pygame.Rect(0, 0, *size)
                self.assertTrue(all(bounds.contains(button.rect)
                                    for button in room_buttons))


class FortressNavigationAndRoundStartTests(unittest.TestCase):
    def test_back_navigation_tracks_fortress_junction_and_multiple_rooms(self):
        game = main.Game()
        game.state = game.RESEARCH
        game.modules.cosmetic_hull = 12

        game._fire("res_rooms")
        self.assertEqual(game._fortress_nav_stack, ["ship", "junction"])
        game._fire("res_rooms")  # Re-entry at the same level must not duplicate it.
        self.assertEqual(game._fortress_nav_stack, ["ship", "junction"])

        game._fire("room_select_lab")
        self.assertEqual(game._fortress_nav_stack[-1], ("room", "lab"))
        game._fire("res_back")
        self.assertEqual(game.selected_deck_id, "central_junction")
        self.assertFalse(game._room_entered)

        game._fire("room_select_command")
        self.assertEqual(game._fortress_nav_stack[-1], ("room", "command"))
        game._fire("room_exit")
        self.assertEqual(game._fortress_nav_stack, ["ship", "junction"])

        game._fire("res_back")
        self.assertEqual(game._fortress_nav_stack, ["ship"])
        self.assertEqual(game.state, game.RESEARCH)
        game._fire("res_back")
        self.assertEqual(game.state, game.MENU)

    def test_alternate_corridor_entry_returns_to_junction_then_ship(self):
        game = main.Game()
        game.state = game.RESEARCH
        game.modules.cosmetic_hull = 12
        game._fire("res_rooms")
        game._fire("deck_corridor")
        self.assertEqual(game._fortress_nav_stack[-1],
                         ("room", "central_corridor"))
        game._fire("room_exit")
        self.assertEqual(game.selected_deck_id, "central_junction")
        game._fire("room_ship")
        self.assertEqual(game._fortress_nav_stack, ["ship"])
        game._fire("res_back")
        self.assertEqual(game.state, game.MENU)

    def test_room_cannot_be_opened_from_stale_or_wrong_route(self):
        game = main.Game()
        game.state = game.RESEARCH
        game.modules.cosmetic_hull = 12
        game._fire("room_select_lab")
        self.assertEqual(game._fortress_nav_stack, ["ship"])
        self.assertFalse(game._room_entered)

    def test_new_round_uses_upgraded_max_hp_and_refills_after_previous_damage(self):
        game = main.Game()
        game.selected_sector = 1
        game.modules.highest_campaign = 1
        game.modules.highest_stage = 1
        game.pve.player_hp = 123
        game.modules.get("huelle").level = 4
        game.modules.cosmetic_hull = 5
        game._collect_idle_loot = lambda: None

        game._try_enter_stage(1)
        first_max = game.pve.max_player_hp
        self.assertGreater(first_max, 700)
        self.assertEqual(game.pve.player_hp, first_max)

        game.pve.player_hp = 87
        game._sync_modules_to_combat()
        self.assertEqual(game.pve.player_hp, 87)
        game._restart_stage()
        self.assertEqual(game.pve.player_hp, game.pve.max_player_hp)
        self.assertGreaterEqual(game.pve.max_player_hp, first_max)

    def test_last_stand_remains_a_combat_recovery_not_a_round_reset(self):
        combat = pve_system.PvECombat(is_idle=False)
        combat.max_player_hp = 1200
        combat.player_hp = 1
        combat.skill_mods["last_stand"] = 1
        combat._apply_player_damage(5, 0, 0)
        self.assertEqual(combat.player_hp, 360)
        self.assertTrue(combat._last_stand_used)


class TransactionalSaveLoadTests(unittest.TestCase):
    def test_invalid_late_field_preserves_entire_live_state(self):
        with mock.patch.object(module_system, "read_json", return_value=None):
            modules = module_system.FortressModules()
        modules.credits = 777
        modules.data_cores = 15
        modules.highest_campaign = 3
        modules.highest_stage = 8
        modules.completed_stages = [(1, 2)]
        modules.completed_campaigns = [1]
        modules.ship_campaign_progress = {"fortress": ["earth_guard"]}
        modules.cosmetic_hull = 4
        modules.ng_plus = 2
        modules.skill_respec_pending = True
        modules.rpg_raw = {"champions": {"owned": ["nova"]}}
        modules.prev_saved_at = 123.0
        modules.idle_window_start = 456.0
        modules.idle_session_used_s = 789.0
        modules.idle_live_cores_used = 5
        modules.live_idle_credits = 91
        modules.live_idle_cores = 6
        modules.pending_idle_report = {"credits": 42}
        modules.modules["kanonen"].level = 4
        modules.modules["hangar"].level = 9

        before = {
            "credits": modules.credits,
            "data_cores": modules.data_cores,
            "highest_campaign": modules.highest_campaign,
            "highest_stage": modules.highest_stage,
            "completed_stages": list(modules.completed_stages),
            "completed_campaigns": list(modules.completed_campaigns),
            "ship_campaign_progress": dict(modules.ship_campaign_progress),
            "cosmetic_hull": modules.cosmetic_hull,
            "ng_plus": modules.ng_plus,
            "skill_respec_pending": modules.skill_respec_pending,
            "rpg_raw": modules.rpg_raw,
            "prev_saved_at": modules.prev_saved_at,
            "idle_window_start": modules.idle_window_start,
            "idle_session_used_s": modules.idle_session_used_s,
            "idle_live_cores_used": modules.idle_live_cores_used,
            "live_idle_credits": modules.live_idle_credits,
            "live_idle_cores": modules.live_idle_cores,
            "pending_idle_report": modules.pending_idle_report,
            "levels": {key: item.level for key, item in modules.modules.items()},
        }
        damaged = {
            "credits": 999999,
            "data_cores": 88,
            "highest_campaign": 4,
            "levels": {"kanonen": "not-a-number"},
        }
        with mock.patch.object(module_system, "read_json", return_value=damaged):
            modules.load()

        self.assertTrue(modules.load_error)
        self.assertEqual(modules.credits, before["credits"])
        self.assertEqual(modules.data_cores, before["data_cores"])
        self.assertEqual(modules.highest_campaign, before["highest_campaign"])
        self.assertEqual(modules.highest_stage, before["highest_stage"])
        self.assertEqual(modules.completed_stages, before["completed_stages"])
        self.assertEqual(modules.completed_campaigns, before["completed_campaigns"])
        self.assertEqual(modules.ship_campaign_progress,
                         before["ship_campaign_progress"])
        self.assertEqual(modules.cosmetic_hull, before["cosmetic_hull"])
        self.assertEqual(modules.ng_plus, before["ng_plus"])
        self.assertEqual(modules.skill_respec_pending,
                         before["skill_respec_pending"])
        self.assertEqual(modules.rpg_raw, before["rpg_raw"])
        self.assertEqual(modules.prev_saved_at, before["prev_saved_at"])
        self.assertEqual(modules.idle_window_start, before["idle_window_start"])
        self.assertEqual(modules.idle_session_used_s,
                         before["idle_session_used_s"])
        self.assertEqual(modules.idle_live_cores_used,
                         before["idle_live_cores_used"])
        self.assertEqual(modules.live_idle_credits, before["live_idle_credits"])
        self.assertEqual(modules.live_idle_cores, before["live_idle_cores"])
        self.assertEqual(modules.pending_idle_report,
                         before["pending_idle_report"])
        self.assertEqual({key: item.level for key, item in modules.modules.items()},
                         before["levels"])

    def test_legacy_shield_migration_and_new_progress_data_commit_together(self):
        payload = {
            "credits": 321,
            "data_cores": 12,
            "highest_campaign": 5,
            "highest_stage": 11,
            "completed_stages": [[1, 3], [2, 7]],
            "completed_campaigns": [1, 2],
            "ship_campaign_progress": {"fortress": ["earth_guard"]},
            "levels": {"schild": 7, "hangar": 9},
            "cosmetic_hull": 6,
            "ng_plus": 1,
            "rpg": {"summon": {"owned": {"nova": 2}},
                    "milestones": {"version": 1, "claims": ["first_clear"]}},
            "idle_window_start": 1000,
            "idle_session_used_s": 3600,
            "idle_live_cores_used": 3,
            "live_idle_credits": 44,
            "live_idle_cores": 2,
            "pending_idle_report": {"credits": 90, "cores": 1},
        }
        with mock.patch.object(module_system, "read_json", return_value=None):
            modules = module_system.FortressModules()
        with mock.patch.object(module_system, "read_json", return_value=payload):
            modules.load()

        self.assertIsNone(modules.load_error)
        self.assertEqual((modules.credits, modules.data_cores), (321, 12))
        self.assertEqual((modules.highest_campaign, modules.highest_stage), (5, 11))
        self.assertEqual(modules.completed_stages, [(1, 3), (2, 7)])
        self.assertEqual(modules.completed_campaigns, [1, 2])
        self.assertEqual(modules.ship_campaign_progress,
                         {"fortress": ["earth_guard"]})
        self.assertEqual(modules.modules["huelle"].level, 7)
        self.assertEqual(modules.modules["schild"].level, 1)
        self.assertEqual(modules.modules["hangar"].level, 9)
        self.assertEqual(modules.cosmetic_hull, 6)
        self.assertEqual(modules.ng_plus, 1)
        self.assertEqual(modules.rpg_raw, payload["rpg"])
        self.assertEqual(modules.idle_window_start, 1000.0)
        self.assertEqual(modules.idle_session_used_s, 3600.0)
        self.assertEqual(modules.idle_live_cores_used, 3)
        self.assertEqual(modules.live_idle_credits, 44)
        self.assertEqual(modules.live_idle_cores, 2)
        self.assertEqual(modules.pending_idle_report, {"credits": 90, "cores": 1})


class BackdropCallTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.game = main.Game()

    def test_menu_research_and_settings_draw_backdrop_once(self):
        for state in (self.game.MENU, self.game.RESEARCH, self.game.SETTINGS):
            with self.subTest(state=state):
                self.game.state = state
                self.game._prev_state = state
                self.game._fade = 0.0
                with mock.patch.object(
                        self.game, "_draw_menu_backdrop",
                        wraps=self.game._draw_menu_backdrop) as draw_backdrop:
                    self.game.draw()
                self.assertEqual(draw_backdrop.call_count, 1)


class VisualIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.game = main.Game()

    def test_metadata_sprite_anchor_is_stable_across_frames(self):
        frames = []
        for offset in (0, 1, 2):
            frame = pygame.Surface((8, 8), pygame.SRCALPHA)
            frame.set_at((2, 3), (255, 255, 255, 255))
            frame.set_at((1 + offset, 1), (255, 0, 0, 255))
            frames.append(frame)
        aligned = main._align_enemy_frames(frames, (2, 3))
        self.assertEqual(len(aligned), len(frames))
        self.assertTrue(all(frame.get_at((4, 4)).a == 255 for frame in aligned))

    def test_campaign_background_mapping_covers_all_sectors_and_chapters(self):
        for sector in range(1, 16):
            for stage in range(1, 16):
                path = campaign_system.planet_background_path(sector, stage)
                chapter = (stage - 1) // 5 + 1
                self.assertEqual(Path(path).suffix, ".gif")
                self.assertEqual(Path(path).stem, campaign_system.CAMPAIGN_GIF_NAMES[sector][chapter - 1])
                self.assertTrue((Path(main._BASE) / path).is_file(), path)
                fallback = campaign_system.planet_static_background_path(sector, stage)
                self.assertTrue((Path(main._BASE) / fallback).is_file(), fallback)
                self.assertNotEqual(Path(fallback).name, "bg_world.jpg")
        self.assertIsNone(campaign_system.planet_background_path(0, 1))
        self.assertIsNone(campaign_system.planet_background_path(1, 16))

    def test_collection_shows_only_six_champions_and_owned_status(self):
        game = self.game
        with mock.patch.object(game.summon, "owned", {"lyra": 1, "nova": 1, "skimmer": 2}):
            cards = game._collection_card_rects()
        entries = [entry for entry, _ in cards]
        self.assertEqual({e["key"] for e in entries},
                         {"ingenieur", "lyra", "nova", "kuroi", "lunara", "solaris"})
        self.assertEqual({e["key"] for e in entries if e["owned"]}, {"lyra", "nova"})
        self.assertTrue(all(not e["owned"] for e in entries if not e["playable"]))

    def test_main_menu_has_prominent_campaign_action(self):
        game = self.game
        game.state = game.MENU
        game._prev_state = game.MENU
        game._fade = 0.0
        game._idle_report = None
        game.draw()
        button = game._ui["menu_campaign"]
        self.assertGreater(button.rect.h, 0)
        self.assertLess(button.rect.bottom, game._menu_bar_rect.top)
        self.assertTrue(button.rect.colliderect(pygame.Rect(
            0, 0, main.ui_kit.W, main.ui_kit.H)))

    def test_fortress_rooms_select_enter_upgrade_view_and_exit(self):
        game = main.Game()
        game.state = game.RESEARCH
        game.modules.cosmetic_hull = 12
        game._fire("res_rooms")
        self.assertEqual(game._werft_view, "rooms")
        game._fire("room_select_lab")
        self.assertEqual(game.selected_room_id, "lab")
        self.assertTrue(game._room_entered)
        ui = game._layout_fortress_rooms()
        self.assertIn("room_upgrade_lab", ui)
        self.assertNotIn("room_upgrade_command", ui)
        game._fire("room_exit")
        self.assertFalse(game._room_entered)
        self.assertIn("room_select_production", game._layout_fortress_rooms())

    def test_fortress_gate_uses_hull_and_cannot_be_bypassed(self):
        game = main.Game()
        game.state = game.RESEARCH
        game.rpg.level = 99
        game.modules.cosmetic_hull = 7
        self.assertFalse(game._layout_research()["res_rooms"].enabled)
        self.assertIn("RUMPF 8", game._layout_research()["res_rooms"].sub)
        game._fire("res_rooms")
        self.assertEqual(game._werft_view, "ship")
        game._fortress_nav_stack[:] = ["ship", "junction"]
        game._fire("room_select_lab")
        self.assertFalse(game._room_entered)
        game._fortress_nav_stack[:] = ["ship"]
        game.modules.cosmetic_hull = 8
        game.rpg.level = 1
        game._fire("res_rooms")
        game._fire("room_select_lab")
        self.assertFalse(game._room_entered)
        game.modules.cosmetic_hull = 9
        game._fire("room_select_lab")
        self.assertTrue(game._room_entered)

    def test_fortress_first_rank_costs_fit_first_campaign_income(self):
        first_rank_cost = sum(fortress_room_system.ROOMS[key]["ranks"][0][0]
                              for key in ("command", "lab", "production"))
        self.assertEqual(first_rank_cost, 1050)
        self.assertLess(first_rank_cost, 1900)
        late_cost = sum(fortress_room_system.ROOMS[key]["ranks"][0][0]
                        for key in ("reactor_chamber", "defense_center"))
        self.assertEqual(late_cost, 118000)

    def test_campaign_map_scene_paths_resolve_to_existing_images(self):
        view = map_locations.SceneView(os.path.join(main._BASE, "scenes"))
        for sector in range(1, 16):
            oid = f"sector_{sector}"
            path = os.path.normpath(os.path.join(
                view.scenes_dir, map_locations.LOCATIONS[oid]["scene"]))
            self.assertTrue(os.path.isfile(path), path)
            self.assertIsNotNone(view._scene_img(oid))
        self.assertLessEqual(len(view._scene_imgs), 3)

    def test_milestone_categories_cover_all_nodes_and_bound_scroll(self):
        game = self.game
        for size in ((960, 540), (1280, 720)):
            ui_kit.set_screen(*size)
            seen = set()
            for category in range(len(milestone_system.CATEGORIES)):
                game._milestone_category = category
                game._milestone_scroll = 0
                ui = game._layout_milestones()
                viewport = game._milestone_viewport()
                items = game._milestone_items
                seen.update(item["id"] for item in items)
                expected = {"ms_claim_" + item["id"] for item, rect in
                            zip(items, game._milestone_nodes) if rect.colliderect(viewport)}
                self.assertEqual({key for key in ui if key.startswith("ms_claim_")}, expected)
                game._milestone_scroll = 10 ** 6
                game._layout_milestones()
                self.assertEqual(game._milestone_scroll,
                                 max(0, game._milestone_content_h - viewport.h))
            self.assertEqual(seen, {item["id"] for item in milestone_system.MILESTONES})
        game._milestone_category = 0
        game._milestone_scroll = 0

    def test_shipyard_hull_stays_inside_multiple_viewports_at_all_levels(self):
        game = self.game
        for screen_size in ((960, 540), (1280, 720), (600, 900)):
            with self.subTest(screen_size=screen_size):
                viewport = pygame.Rect(10, 10, *screen_size)
                for level in range(1, 13):
                    game.modules.cosmetic_hull = level
                    base = pygame.Surface((160 + level * 2, 80 + level))
                    with mock.patch.object(main, "load_werft_hull_image",
                                           return_value=base):
                        rect = game._werft_ship_rect(viewport)
                    self.assertTrue(viewport.contains(rect), (level, rect, viewport))

    def test_shield_impulse_is_combat_only_and_reduces_damage(self):
        idle = pve_system.PvECombat(is_idle=True)
        self.assertFalse(idle.activate_shield_guard())
        combat = pve_system.PvECombat(is_idle=False)
        self.assertTrue(combat.activate_shield_guard())
        before = combat.player_hp
        applied = combat._apply_player_damage(100, 100, 270)
        self.assertEqual(applied, 25)
        self.assertEqual(combat.player_hp, before - 25)
        self.assertGreater(combat.shield_guard_feedback_timer, 0.0)
        self.assertEqual(combat.shield_guard_feedback_amount, 75)
        self.assertFalse(combat.activate_shield_guard())
        combat.update(1.2, cannon_positions=[])
        self.assertEqual(combat.shield_guard_timer, 0.0)
        self.assertGreater(combat.shield_guard_cd, 0.0)
        self.assertEqual(combat.shield_guard_feedback_timer, 0.0)
        self.assertEqual(combat.shield_guard_feedback_amount, 0)

    def test_guard_overlay_renders_inside_surface(self):
        surface = pygame.Surface((320, 220))
        surface.fill((0, 0, 0))
        main._draw_shield_guard_fx(surface, (160, 90), 0.7, 1.15,
                                  0.42, 75, 0.2)
        self.assertNotEqual(surface.get_at((160, 90))[:3], (0, 0, 0))
        self.assertTrue(any(surface.get_at((x, y))[:3] != (0, 0, 0)
                            for x in range(320) for y in range(220)))

    def test_boss_name_anchor_stays_inside_top_edge_at_target_sizes(self):
        game = self.game
        original_size = (main.ui_kit.W, main.ui_kit.H)
        try:
            for screen_size in ((960, 540), (1280, 720), (540, 960)):
                with self.subTest(screen_size=screen_size):
                    width, height = screen_size
                    if height > width:
                        width, height = height, width  # portrait uses landscape canvas
                    main.ui_kit.set_screen(width, height)
                    name_y = main.margin() + main.u(26)
                    name_height = main.F(max(11, main.fs(14))).get_height()
                    player_bar_bottom = main.margin() + main.u(2) + main.u(16)
                    self.assertGreater(name_y, player_bar_bottom)
                    self.assertGreaterEqual(name_y + name_height, 0)
                    self.assertLess(name_y + name_height + main.u(12), height)
        finally:
            main.ui_kit.set_screen(*original_size)

    def test_boss_attack_patterns_all_provide_telegraph_reaction_time(self):
        attacks = [attack for group in pve_system.BOSS_ATTACKS.values()
                   for attack in group]
        self.assertTrue(attacks)
        self.assertTrue(all(float(attack["windup"]) > 0 for attack in attacks))
        self.assertGreater(pve_system.BOMB_TELEGRAPH_S, 0)
        self.assertGreater(pve_system.SPIKE_TELEGRAPH_S, 0)


class EyeAndIdleCombatTests(unittest.TestCase):
    @staticmethod
    def _eye(x=400.0, cooldown=99.0):
        return pve_system.Enemy(name="EYE", hp=1, max_hp=1, damage=17,
                                speed=42.0, reward=1, enemy_type="eye",
                                x=x, y=270.0, base_y=270.0,
                                attack_cooldown=cooldown)

    def test_eye_production_frames_are_nonempty_and_uniform(self):
        for state, expected in (("idle", 16), ("move", 32), ("attack", 16),
                                ("hurt", 8), ("death", 16)):
            frames = main.load_enemy_anim("eye", state)
            self.assertEqual(len(frames), expected, state)
            self.assertTrue(all(frame.get_bounding_rect().width > 0 for frame in frames))
            self.assertEqual(len({frame.get_size() for frame in frames}), 1, state)

    def test_eye_tentacle_hits_without_firing_projectiles(self):
        combat = pve_system.PvECombat(is_idle=False)
        combat.spawn_queue = 0
        eye = self._eye(cooldown=0)
        eye.speed = 600
        combat.enemies = [eye]
        hits = []
        combat.record_player_damage_taken = lambda raw, applied: hits.append(raw)
        for _ in range(120):
            combat.update(1 / 60, (120, 270), [])
            if eye.normal_action and eye.normal_action.stage == "attack":
                eye.attack_cooldown = 10000
        self.assertEqual(hits, [17])
        self.assertFalse(combat.projectiles)

    def test_eye_approaches_and_waits_for_cooldown(self):
        combat = pve_system.PvECombat(is_idle=True)
        combat.spawn_queue = 0
        eye = self._eye(x=600.0)
        combat.enemies = [eye]
        for _ in range(800):
            combat.update(1 / 60, (120, 270), [])
        self.assertEqual(eye.anim_state, "idle")
        self.assertLess(eye.x, 400)
        self.assertFalse(combat.projectiles)
        eye.attack_cooldown = 0
        combat.update(1 / 60, (120, 270), [])
        self.assertEqual(eye.anim_state, "attack")

    def test_fortress_motion_is_subtle_and_smooth(self):
        movement = ship_movement.ShipMovement()
        previous = movement.get_position(120.0, 270.0)
        max_step = 0.0
        for _ in range(1200):
            movement.update(1 / 60)
            pos = movement.get_position(120.0, 270.0)
            max_step = max(max_step, abs(pos[0] - previous[0]),
                           abs(pos[1] - previous[1]))
            previous = pos
        self.assertLessEqual(max_step, 0.0011)
        self.assertLessEqual(movement.float_amplitude, 0.5)
        self.assertLessEqual(movement.drift_amplitude, 0.15)
        self.assertEqual(movement.get_angle(), 0.0)
        self.assertEqual(movement.tilt_amplitude, 0.0)

    def test_explosion_and_hit_shakes_are_blended_with_a_single_peak_limit(self):
        from types import SimpleNamespace
        combined = main._combined_arena_shake(
            SimpleNamespace(shake_x=2.0, shake_y=1.0, _amp=3.0),
            SimpleNamespace(shake_x=6.0, shake_y=-3.0, _shake_amp=7.0))
        self.assertLessEqual(math.hypot(*combined), 7.0)
        lone = main._combined_arena_shake(
            SimpleNamespace(shake_x=2.0, shake_y=1.0, _amp=3.0),
            SimpleNamespace(shake_x=0.0, shake_y=0.0, _shake_amp=0.0))
        self.assertEqual(lone, (2.0, 1.0))


class ExplosionVarietyTests(unittest.TestCase):
    def test_archetypes_use_distinct_bounded_particle_shapes(self):
        combat = pve_system.PvECombat(is_idle=True)
        combat._spawn_explosion(100, 100, "eye")
        organic = {p.shape for p in combat.particles}
        self.assertIn("spore", organic)
        self.assertIn("ring", organic)
        self.assertLessEqual(len(combat.particles), 16)

        combat.particles.clear()
        combat._spawn_explosion(100, 100, "crystal")
        crystal = {p.shape for p in combat.particles}
        self.assertIn("shard", crystal)
        self.assertNotEqual(organic, crystal)
        self.assertLessEqual(len(combat.particles), 16)

    def test_normal_enemy_on_boss_stage_does_not_get_boss_burst(self):
        combat = pve_system.PvECombat(is_idle=False, stage_id=5)
        combat._spawn_explosion(100, 100, "skitter", is_boss=False)
        self.assertLessEqual(len(combat.particles), 11)
        self.assertNotIn("ring", {p.shape for p in combat.particles})

    def test_boss_burst_is_explicit_and_bounded(self):
        combat = pve_system.PvECombat(is_idle=False)
        combat.stage_id = next(iter(pve_system.BOSS_DATA))
        combat._spawn_explosion(100, 100, "brute", is_boss=True)
        shapes = {p.shape for p in combat.particles}
        self.assertEqual(shapes, {"ring", "shard", "spark"})
        self.assertLessEqual(len(combat.particles), 24)

    def test_every_particle_shape_renders(self):
        combat = pve_system.PvECombat(is_idle=True)
        combat.particles = [
            pve_system.Particle(120 + i * 36, 100, 1.0 + i, 0.4,
                                (80 + i * 20, 200, 245), 8, 0.4, 0.6,
                                shape=shape)
            for i, shape in enumerate(("orb", "spark", "shard", "spore", "ring"))]
        surface = pygame.Surface((360, 180))
        surface.fill((0, 0, 0))
        combat_fx.CombatFX().draw(surface, combat,
                                  lambda x, y: (x, y), 1.0, 0.1)
        self.assertGreater(sum(1 for x in range(surface.get_width())
                               for y in range(surface.get_height())
                               if surface.get_at((x, y))[:3] != (0, 0, 0)), 0)


class CeremonyCacheTests(unittest.TestCase):
    def test_lru_limit_eviction_and_reuse(self):
        with mock.patch.object(summon_system, "_ceremony_cache", OrderedDict()), \
                mock.patch.object(summon_system, "_CEREMONY_CACHE_MAX", 2):
            first = summon_system.ceremony_assets("normal", (160, 90))
            second = summon_system.ceremony_assets("epic", (160, 90))
            self.assertIs(summon_system.ceremony_assets("normal", (160, 90)),
                          first)
            third = summon_system.ceremony_assets("normal", (240, 135))

            cache = summon_system._ceremony_cache
            self.assertEqual(len(cache), 2)
            self.assertIn(("normal", (160, 90)), cache)
            self.assertNotIn(("epic", (160, 90)), cache)
            self.assertIs(summon_system.ceremony_assets("normal", (240, 135)),
                          third)

            second_again = summon_system.ceremony_assets("epic", (160, 90))
            self.assertIsNot(second_again, second)
            self.assertLessEqual(len(cache), 2)


class IdlePerformanceStabilityTests(unittest.TestCase):
    @staticmethod
    def _enemy(hp=100, x=400, y=270, pattern="shot"):
        return pve_system.Enemy(
            "audit", hp, hp, 1, 0, 0, "audit", x=x, y=y,
            attack_cooldown=1000, pattern=pattern)

    def test_idle_uses_999_spawn_queue_and_collision_keeps_target_order(self):
        combat = pve_system.PvECombat(is_idle=True, campaign_id=1, stage_id=1)
        self.assertEqual(combat.spawn_queue, 999)
        combat.enemies.clear()
        combat.projectiles.clear()
        first = self._enemy(hp=10)
        second = self._enemy(hp=100, x=399)
        combat.enemies.extend((first, second))
        combat.enemies.extend(
            self._enemy(hp=100, y=100 + (index % 8) * 55)
            for index in range(30))
        combat.projectiles.extend((
            pve_system.Projectile(371, 270, 0, 0, 10, (0, 255, 255), 2,
                                 speed=0, kind="player"),
            pve_system.Projectile(371, 270, 0, 0, 10, (0, 255, 255), 2,
                                 speed=0, kind="player"),
        ))

        combat.update(0.001, center=(100, 270), cannon_positions=[])

        self.assertNotIn(first, combat.enemies)
        self.assertEqual(second.hp, 90)
        self.assertEqual(combat.projectiles, [])
        self.assertEqual(len(combat.enemies), 31)

    def test_many_kills_compact_enemies_once_without_duplicate_rewards(self):
        combat = pve_system.PvECombat(is_idle=True)
        combat.spawn_queue = 0
        combat.enemies = [self._enemy(hp=1) for _ in range(40)]
        combat.projectiles = [
            pve_system.Projectile(400, 270, 0, 0, 10,
                                 (0, 255, 255), 2, speed=0, kind="player")
            for _ in range(40)]
        rewarded = []
        combat._grant_kill_rewards = lambda enemy: rewarded.append(enemy)
        combat._spawn_explosion = lambda *args, **kwargs: None
        combat._spawn_damage = lambda *args, **kwargs: None
        combat._quest_kill_book = lambda: None
        with mock.patch.object(pve_system.SFX, "play"):
            combat.update(0.001, center=(100, 270), cannon_positions=[])

        self.assertEqual(combat.enemies, [])
        self.assertEqual(combat.projectiles, [])
        self.assertEqual(len(rewarded), 40)
        self.assertEqual(len({id(enemy) for enemy in rewarded}), 40)

    def test_idle_queue_can_drain_to_999_active_enemies(self):
        combat = pve_system.PvECombat(is_idle=True, campaign_id=1, stage_id=1)
        queued = combat.spawn_queue
        for _ in range(queued):
            combat._spawn_single_enemy()
            combat.spawn_queue -= 1
        self.assertEqual(queued, 999)
        self.assertEqual(combat.spawn_queue, 0)
        self.assertEqual(len(combat.enemies), 999)
        self.assertTrue(all(enemy.hp == 1 for enemy in combat.enemies))

    def test_projectile_compaction_keeps_split_children_and_expires_bursts(self):
        combat = pve_system.PvECombat(is_idle=True)
        combat.spawn_queue = 0
        combat.enemies.clear()
        combat.projectiles = [pve_system.Projectile(
            200, 200, 1, 0, 10, (255, 80, 80), 4, speed=0,
            kind="enemy", split_after=0.01)]
        combat.particles = [
            pve_system.Particle(0, 0, 0, 0, (1, 1, 1), 2, 0.001, 0.001),
            pve_system.Particle(0, 0, 0, 0, (1, 1, 1), 2, 1.0, 1.0),
        ]
        combat.damage_numbers = [
            pve_system.DamageNumber(0, 0, "1", (255, 255, 255), life=0.001),
            pve_system.DamageNumber(0, 0, "2", (255, 255, 255), life=1.0),
        ]

        combat.update(0.02, center=(100, 270), cannon_positions=[])

        self.assertEqual(len(combat.projectiles), 2)
        self.assertTrue(all(child.projectile_type == "shard"
                            for child in combat.projectiles))
        self.assertEqual(len(combat.particles), 1)
        self.assertEqual(len(combat.damage_numbers), 1)

    def test_repeated_idle_cycles_and_save_loads_remain_bounded(self):
        combat = pve_system.PvECombat(is_idle=True)
        for _ in range(80):
            combat.enemies.extend(self._enemy() for _ in range(40))
            combat.projectiles.extend(
                pve_system.Projectile(-99, 270, 0, 0, 1,
                                      (0, 255, 255), 2, speed=0,
                                      kind="player") for _ in range(80))
            combat.particles.extend(
                pve_system.Particle(0, 0, 0, 0, (1, 1, 1), 2,
                                    0.01, 0.01) for _ in range(30))
            combat.update(0.02, center=(100, 270), cannon_positions=[])
            combat.spawn_stage()
            self.assertEqual(len(combat.enemies), 0)
            self.assertEqual(len(combat.projectiles), 0)
            self.assertEqual(len(combat.particles), 0)
            self.assertEqual(combat.spawn_queue, 999)

        with tempfile.TemporaryDirectory(prefix="cs_idle_save_soak_") as td:
            path = Path(td) / "modules.json"
            with mock.patch.object(module_system, "SAVE_PATH", path):
                modules = module_system.FortressModules()
                for credits in range(40):
                    modules.credits = credits
                    self.assertTrue(modules.save())
                    modules = module_system.FortressModules()
                    self.assertEqual(modules.credits, credits)
                    self.assertIsNone(modules.load_error)

    def test_save_write_interruption_preserves_old_file(self):
        with tempfile.TemporaryDirectory(prefix="cs_atomic_save_fault_") as td:
            path = Path(td) / "modules.json"
            save_store.write_json(path, {"credits": 123})
            with mock.patch.object(save_store.os, "replace",
                                   side_effect=OSError("injected replace failure")):
                with self.assertRaises(OSError):
                    save_store.write_json(path, {"credits": 999})
            self.assertEqual(save_store.read_json(path), {"credits": 123})
            self.assertEqual(os.listdir(td), ["modules.json"])


if __name__ == "__main__":
    unittest.main()


class FortressRoomRegressionTests(unittest.TestCase):
    def _fresh_modules(self):
        with mock.patch.object(module_system, "read_json", return_value=None):
            return module_system.FortressModules()

    def test_legacy_save_initializes_rooms_without_losing_existing_progress(self):
        payload = {
            "credits": 4321, "data_cores": 17, "highest_campaign": 4,
            "highest_stage": 9, "levels": {"hangar": 8, "schild": 5},
            "completed_stages": [[1, 2]], "rpg": {"champions": {"owned": ["lyra"]}},
            "idle_session_used_s": 1200,
        }
        modules = self._fresh_modules()
        with mock.patch.object(module_system, "read_json", return_value=payload):
            modules.load()
        self.assertIsNone(modules.load_error)
        self.assertEqual(modules.fortress_rooms,
                         {"command": 0, "lab": 0, "production": 0,
                          "reactor_chamber": 0, "defense_center": 0,
                          "navigation_center": 0, "crew_quarters": 0})
        self.assertEqual(modules.repair_cells, 0)
        self.assertEqual((modules.credits, modules.data_cores), (4321, 17))
        self.assertEqual(modules.modules["hangar"].level, 8)
        self.assertEqual(modules.modules["huelle"].level, 5)
        self.assertEqual(modules.completed_stages, [(1, 2)])
        self.assertEqual(modules.rpg_raw, payload["rpg"])
        self.assertEqual(modules.idle_session_used_s, 1200)

    def test_room_and_repair_progress_round_trip_and_cell_capacity_clamps(self):
        modules = self._fresh_modules()
        modules.fortress_rooms.update({"command": 2, "lab": 1, "production": 2,
                                       "reactor_chamber": 0, "defense_center": 0})
        modules.repair_cells = 4
        modules.credits = 6789
        modules.data_cores = 22
        written = {}
        with mock.patch.object(module_system, "write_json",
                               side_effect=lambda _path, data: written.update(data)):
            self.assertTrue(modules.save())
        restored = self._fresh_modules()
        with mock.patch.object(module_system, "read_json", return_value=written):
            restored.load()
        self.assertIsNone(restored.load_error)
        self.assertEqual(restored.fortress_rooms, modules.fortress_rooms)
        self.assertEqual(restored.repair_cells, 4)
        self.assertEqual((restored.credits, restored.data_cores), (6789, 22))

        written["repair_cells"] = 99
        with mock.patch.object(module_system, "read_json", return_value=written):
            restored.load()
        self.assertEqual(restored.repair_cells, 4)

    def test_room_purchase_and_repair_cell_crafting_charge_exact_costs(self):
        modules = self._fresh_modules()
        modules.credits = 10000
        modules.data_cores = 50
        modules.credits = 20000
        modules.cosmetic_hull = 10
        modules.highest_campaign = 2
        with mock.patch.object(modules, "save", return_value=True):
            quote = modules.upgrade_room("command")
        self.assertEqual(quote["credits"], 12000)
        self.assertEqual(modules.fortress_rooms["command"], 2)
        self.assertEqual((modules.credits, modules.data_cores), (8000, 46))
        with mock.patch.object(modules, "save", return_value=True):
            self.assertEqual(modules.upgrade_room("production")["credits"], 400)
            self.assertEqual(modules.craft_repair_cell(), 1)
        self.assertEqual(modules.repair_cells, 1)
        self.assertEqual((modules.credits, modules.data_cores), (7280, 43))

    def test_failed_room_upgrade_and_cell_craft_leave_state_unchanged(self):
        modules = self._fresh_modules()
        modules.credits = 20000
        modules.data_cores = 50
        modules.cosmetic_hull = 9
        before = (modules.credits, modules.data_cores,
                  dict(modules.fortress_rooms), modules.repair_cells)
        with mock.patch.object(modules, "save", return_value=False):
            with self.assertRaises(OSError):
                modules.upgrade_room("command")
        self.assertEqual((modules.credits, modules.data_cores,
                          modules.fortress_rooms, modules.repair_cells), before)

        modules.fortress_rooms["production"] = 1
        before = (modules.credits, modules.data_cores, modules.repair_cells)
        with mock.patch.object(modules, "save", return_value=False):
            with self.assertRaises(OSError):
                modules.craft_repair_cell()
        self.assertEqual((modules.credits, modules.data_cores, modules.repair_cells),
                         before)

    def test_room_actions_consume_mission_use_and_repair_inventory_correctly(self):
        game = main.Game()
        game.idle_mode = False
        game.modules.fortress_rooms = {"command": 1, "lab": 2, "production": 2}
        game.modules.repair_cells = 2
        game.pve = pve_system.PvECombat(is_idle=False)
        game._prepare_room_loadout(game.pve)
        with mock.patch.object(main.SFX, "play"):
            game._use_room_scan()
        self.assertEqual(game.pve.room_scan_charges, 1)
        self.assertAlmostEqual(game.pve.room_scan_timer,
                               fortress_room_system.SCAN_SECONDS)

        game.pve.player_hp = game.pve.max_player_hp - 100
        with mock.patch.object(game, "_save_modules", return_value=True):
            with mock.patch.object(main.SFX, "play"):
                game._use_repair_cell()
        self.assertEqual(game.modules.repair_cells, 1)
        self.assertEqual(game.pve.player_hp, game.pve.max_player_hp)
        self.assertEqual(game.pve.repair_uses_left, 1)

    def test_command_room_exposes_mission_intel_only_when_built(self):
        game = main.Game()
        game.modules.fortress_rooms = {"command": 0, "lab": 0, "production": 0}
        self.assertFalse(game._room_campaign_intel(1))
        game.modules.fortress_rooms["command"] = 1
        self.assertTrue(game._room_campaign_intel(1))
        game.modules.fortress_rooms["command"] = 3
        intel = game._room_campaign_intel(1)
        self.assertTrue(intel)
        self.assertIn("BOSS", intel.upper())
        self.assertTrue(any(pattern in intel.upper()
                            for pattern in ("FAN", "RADIAL", "AIMED", "CROSS", "WAVE")))

    def test_invalid_room_level_keeps_loaded_progress_transactional(self):
        modules = self._fresh_modules()
        modules.credits = 444
        modules.fortress_rooms["lab"] = 2
        payload = {"credits": 9999, "fortress_rooms": {"lab": 4},
                   "levels": {"hangar": 10}}
        with mock.patch.object(module_system, "read_json", return_value=payload):
            modules.load()
        self.assertTrue(modules.load_error)
        self.assertEqual(modules.credits, 444)
        self.assertEqual(modules.fortress_rooms["lab"], 2)
        self.assertEqual(modules.modules["hangar"].level, 1)

    def test_lab_scan_pauses_hostile_projectile_motion_only(self):
        combat = pve_system.PvECombat(is_idle=False)
        hostile = pve_system.Projectile(500, 140, 1, 0, 5, (255, 0, 0), 3,
                                        speed=100, kind="enemy")
        friendly = pve_system.Projectile(500, 180, 1, 0, 5, (0, 255, 0), 3,
                                         speed=100, kind="player")
        combat.projectiles.extend((hostile, friendly))
        combat.room_scan_timer = 0.5
        combat.update(0.1, center=(100, 270), cannon_positions=[])
        self.assertAlmostEqual(hostile.x, 500)
        self.assertAlmostEqual(hostile.age, 0)
        self.assertAlmostEqual(friendly.x, 510)
        self.assertAlmostEqual(friendly.age, 0.1)

    def test_redesigned_views_render_at_required_aspect_ratios(self):
        game = main.Game()
        previous_size = pygame.display.get_surface().get_size()
        old_state = game.state
        old_route = list(game._fortress_nav_stack)
        old_tab = game._summon_tab
        try:
            for size in ((960, 540), (1280, 720), (540, 960)):
                pygame.display.set_mode(size)
                for state, view, tab in (
                        (game.MENU, "ship", "summon"),
                        (game.RESEARCH, "ship", "summon"),
                        (game.RESEARCH, "rooms", "summon"),
                        (game.SUMMON, "ship", "collection"),
                        (game.STAGES, "ship", "summon"),
                        (game.MILESTONES, "ship", "summon")):
                    with self.subTest(size=size, state=state, view=view, tab=tab):
                        game.state, game._summon_tab = state, tab
                        game._fortress_nav_stack[:] = (
                            ["ship", "junction"] if view == "rooms" else ["ship"])
                        game._prev_state = state
                        game._fade = 0.0
                        game.draw()
        finally:
            pygame.display.set_mode(previous_size)
            game.state, game._summon_tab = old_state, old_tab
            game._fortress_nav_stack[:] = old_route
            game._prev_state = old_state
            ui_kit.begin_frame()
