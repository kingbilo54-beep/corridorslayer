"""Save-slot migration and isolation, using temporary data only."""
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import idle_economy
import main
import pygame
import ui_kit
from save_slots import MODULES, SKILLS, SaveSlots
from save_store import read_json, write_json


class SlotStorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.data = self.base / "data"
        self.legacy = self.base / "legacy"
        self.legacy.mkdir()
        self.slots = SaveSlots(self.data, self.legacy)

    def test_migration_backs_up_exact_bytes_and_never_reimports(self):
        original = {MODULES: b'{ "credits": 1234, "rpg": {"progress": {"level": 9}} }\n',
                    SKILLS: b'{"levels": {"waffen_dmg": 2}}\n'}
        for name, raw in original.items():
            (self.legacy / name).write_bytes(raw)
        self.assertTrue(self.slots.migrate_legacy())
        for name, raw in original.items():
            self.assertEqual((self.legacy / name).read_bytes(), raw)
            self.assertEqual((self.slots.root / "legacy_backup" / name).read_bytes(), raw)
            self.assertEqual((self.slots.directory(1) / name).read_bytes(), raw)
        self.assertEqual(self.slots.metadata(1)["level"], 9)
        self.slots.delete(1, confirmed=True)
        self.assertFalse(self.slots.migrate_legacy())
        self.assertFalse(self.slots.occupied(1))

    def test_user_data_takes_precedence_and_backup_failure_does_not_import(self):
        self.data.mkdir()
        (self.data / MODULES).write_bytes(b'{"credits": 77}')
        (self.legacy / MODULES).write_bytes(b'{"credits": 1}')
        backup = self.slots.root / "legacy_backup" / MODULES
        backup.parent.mkdir(parents=True)
        backup.write_bytes(b"different backup")
        with self.assertRaises(OSError):
            self.slots.migrate_legacy()
        self.assertFalse(self.slots.occupied(1))
        backup.unlink()
        self.assertTrue(self.slots.migrate_legacy())
        self.assertEqual(read_json(self.slots.paths(1)[0])["credits"], 77)

    def test_destructive_actions_require_confirmation_and_archive(self):
        def initialize(module_path, skill_path):
            write_json(module_path, {"credits": 500})
            write_json(skill_path, {"levels": {}})
        self.slots.migrate_legacy()
        self.slots.create(2, initialize)
        with self.assertRaises(ValueError):
            self.slots.create(2, initialize)
        with self.assertRaises(ValueError):
            self.slots.delete(2)
        self.assertTrue(self.slots.occupied(2))
        self.slots.create(2, initialize, confirmed=True)
        self.slots.delete(2, confirmed=True)
        self.assertFalse(self.slots.occupied(2))
        self.assertEqual(len(list((self.slots.root / "archive").iterdir())), 2)

    def test_failed_initialization_keeps_existing_slot(self):
        def initialize(module_path, skill_path):
            write_json(module_path, {"credits": 123})
            write_json(skill_path, {"levels": {}})
        self.slots.migrate_legacy()
        self.slots.create(1, initialize)
        def fail(module_path, skill_path):
            write_json(module_path, {"credits": 0})
            raise OSError("test failure")
        with self.assertRaises(OSError):
            self.slots.create(1, fail, confirmed=True)
        self.assertEqual(read_json(self.slots.paths(1)[0])["credits"], 123)


class SlotGameTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.env = mock.patch.dict(os.environ, {"CS_DATA_DIR": self.tmp.name})
        self.env.start()
        self.addCleanup(self.env.stop)
        for patch in (mock.patch.object(main, "load_video_any", return_value=[]),
                      mock.patch.object(main, "load_frame_folder", return_value=[]),
                      mock.patch.object(main.Game, "_try_img", return_value=None),
                      mock.patch.object(main.AnimatedGifBackground, "load", return_value=mock.Mock(frames=[]))):
            patch.start()
            self.addCleanup(patch.stop)

    def game(self):
        game = main.Game()
        game.menu_gif = None
        if game.state == game.INTRO:
            game._fire("skip")
        return game

    def new(self, game, slot):
        game._fire("slot_new")
        game._fire(f"slot_choose_{slot}")
        self.assertEqual(game.active_slot, slot, game._slot_error)

    def load(self, game, slot):
        game._fire("slot_load")
        game._fire(f"slot_choose_{slot}")
        self.assertEqual(game.active_slot, slot, game._slot_error)

    def test_v2_ignores_invalid_unused_legacy_skill_file(self):
        game = self.game()
        self.new(game, 1)
        self.assertTrue(game._return_to_title())
        module_path, skill_path = game.save_slots.paths(1)
        skill_path.write_bytes(b"not valid json")
        self.load(game, 1)
        self.assertIsNotNone(game.skill_v2_profile)
        self.assertTrue(game._return_to_title())
        self.assertEqual(skill_path.read_bytes(), b"not valid json")

        # A legacy profile still requires its own valid skill data.
        raw = read_json(module_path)
        raw.pop("skilltree_state")
        write_json(module_path, raw)
        self.assertFalse(game._activate_slot(1))
        self.assertEqual(skill_path.read_bytes(), b"not valid json")

    def test_new_switch_autosave_restart_and_skill_isolation(self):
        game = self.game()
        self.assertEqual(game.state, game.TITLE)
        self.new(game, 1)
        game.modules.credits = 8765
        game.modules.data_cores = 17
        game.rpg.level = 8
        game.summon.v2.shards["ingenieur"] = 30
        game.summon.progress_action("fuse", "ingenieur")
        game.modules.fortress_rooms["lab"] = 1
        from skilltree_v2 import live_profile
        game.skill_v2_profile = live_profile.service().record_level(game.skill_v2_profile, 8)
        game._fire("btn_skills")
        game._fire("v2_plus")
        game._fire("v2_apply")
        game._fire("v2_back")
        game.update(main.rpg_config.IDLE_SAVE_HEARTBEAT_S + 0.1)
        self.assertTrue(game._return_to_title())
        first = [p.read_bytes() for p in game.save_slots.paths(1)]
        self.new(game, 2)
        self.assertEqual((game.modules.credits, game.modules.data_cores, game.rpg.level), (0, 0, 1))
        self.assertEqual(game.skills.levels, {})
        self.assertEqual(sum(game.summon.owned.values()), 0)
        game.modules.credits = 333
        game.update(main.rpg_config.IDLE_SAVE_HEARTBEAT_S + 0.1)
        self.assertEqual(first, [p.read_bytes() for p in game.save_slots.paths(1)])
        self.assertTrue(game._return_to_title())
        restarted = self.game()
        restarted._fire("slot_continue")
        self.assertEqual(restarted.active_slot, 2)
        self.assertEqual(restarted.modules.credits, 333)
        self.assertTrue(restarted._return_to_title())
        self.load(restarted, 1)
        self.assertEqual((restarted.modules.credits, restarted.modules.data_cores, restarted.rpg.level), (8765, 17, 8))
        self.assertEqual(dict(restarted.skill_v2_profile.ranks).get("A1"), 1)
        self.assertEqual(restarted.skills.levels, {})
        self.assertEqual(restarted.summon.owned["ingenieur"], 1)
        self.assertEqual(restarted.modules.fortress_rooms["lab"], 1)

    def test_offline_budgets_and_pending_reports_are_per_slot(self):
        game = self.game()
        for slot in (1, 2):
            self.new(game, slot)
            self.assertTrue(game._return_to_title())
        now = time.time()
        for slot, used in ((1, idle_economy.PAID_LIMIT), (2, 0)):
            path = game.save_slots.paths(slot)[0]
            data = read_json(path)
            data["saved_at"] = now - 5 * 3600
            data["idle_economy"] = idle_economy.initial_state(now - 5 * 3600, used=used)
            data["idle_economy"]["grace_seconds"] = idle_economy.GRACE
            data["pending_idle_report"] = {"credits": slot * 10, "cores": 0, "away_s": 0, "capped_s": 0}
            write_json(path, data)
        second = game.save_slots.paths(2)[0].read_bytes()
        self.load(game, 1)
        self.assertEqual(game._idle_report["credits"], 10)
        self.assertEqual(second, game.save_slots.paths(2)[0].read_bytes())
        game._collect_idle_report()
        self.assertTrue(game._return_to_title())
        self.load(game, 2)
        self.assertGreater(game._idle_report["credits"], 20)
        self.assertLessEqual(game._idle_state()["cores_used"], idle_economy.CORE_LIMIT)
        self.assertEqual(read_json(game.save_slots.paths(1)[0])["pending_idle_report"], None)

    def test_confirmation_cancel_and_corrupt_slot_does_not_overwrite(self):
        game = self.game()
        self.new(game, 1)
        game.modules.credits = 123
        self.assertTrue(game._return_to_title())
        original = game.save_slots.paths(1)[0].read_bytes()
        game._fire("slot_new")
        game._fire("slot_choose_1")
        self.assertEqual(game.state, game.CONFIRM)
        game._fire("slot_cancel")
        self.assertEqual(original, game.save_slots.paths(1)[0].read_bytes())
        game._fire("slot_delete_1")
        self.assertEqual(game.state, game.CONFIRM)
        game._fire("slot_cancel")
        game._fire("slot_back")
        game.save_slots.paths(1)[0].write_text("{broken", encoding="utf-8")
        game._fire("slot_load")
        game._fire("slot_choose_1")
        self.assertIsNone(game.active_slot)
        self.assertEqual(game.state, game.SLOTS)
        self.assertEqual(b"{broken", game.save_slots.paths(1)[0].read_bytes())

    def test_save_screens_render_with_buttons_inside_landscape(self):
        game = self.game()
        self.new(game, 1)
        self.assertTrue(game._return_to_title())
        old_size = (ui_kit.W, ui_kit.H)
        old_screen = main.SCREEN
        try:
            for size in ((960, 540), (1280, 720), (540, 960)):
                with self.subTest(size=size):
                    pygame.display.set_mode(size)
                    ui_kit.set_screen(*size)
                    game.state = game.TITLE
                    for state in (game.TITLE, game.SLOTS, game.CONFIRM):
                        game.state = state
                        game._slot_confirm = ("delete", 1)
                        game.draw()
                        bounds = pygame.Rect(0, 0, ui_kit.W, ui_kit.H)
                        self.assertTrue(all(bounds.contains(b.rect) for b in game._ui.values()))
        finally:
            ui_kit.set_screen(*old_size)
            main.SCREEN = old_screen


if __name__ == "__main__":
    unittest.main()
