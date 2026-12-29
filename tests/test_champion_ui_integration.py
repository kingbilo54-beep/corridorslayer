"""Exercise summoning skip and champion selection through the real UI handlers."""
import os
import random
import tempfile
import unittest
from unittest.mock import patch

_data = tempfile.TemporaryDirectory(prefix="cs_champion_ui_", ignore_cleanup_errors=True)
os.environ.setdefault("CS_DATA_DIR", _data.name)
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import main as app


class ChampionUIIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="cs_champion_case_", ignore_cleanup_errors=True)
        self.addCleanup(self.temp.cleanup)
        env = patch.dict(os.environ, {"CS_DATA_DIR": self.temp.name})
        env.start()
        self.addCleanup(env.stop)
        for mocker in (patch.object(app, "load_video_any", return_value=[]),
                       patch.object(app, "load_frame_folder", return_value=[]),
                       patch.object(app.Game, "_try_img", return_value=None)):
            mocker.start()
            self.addCleanup(mocker.stop)

    def make_game(self):
        game = app.Game()
        game.state = game.SUMMON
        game._prev_state, game._fade = game.SUMMON, 0.
        game._summon_from_interior = False
        return game

    @patch("main.SFX.play")
    def test_skip_does_not_repeat_single_or_multi_payment(self, _sound):
        for kind, cost, count in (("single", 4, 1), ("multi", 36, 10)):
            with self.subTest(kind=kind):
                game = self.make_game()
                game.modules.data_cores = 50
                pull = game.summon.pull
                game.summon.pull = lambda cores, kind: pull(cores, kind, random.Random(72))
                with patch.object(game, "_save_modules") as save:
                    game._do_summon(kind)
                    self.assertEqual(game.modules.data_cores, 50-cost)
                    self.assertEqual(len(game._summon_result["results"]), count)
                    owned = dict(game.summon.owned)
                    credits = game.modules.credits
                    game._press((20, 20))
                    self.assertTrue(game._ceremony["skip"])
                    self.assertFalse(game._draw_summon_ceremony())
                    self.assertEqual(game.summon.owned, owned)
                    self.assertEqual(game.modules.credits, credits)
                    self.assertEqual(game.modules.data_cores, 50-cost)
                    save.assert_called_once()

    @patch("main.SFX.play")
    def test_select_then_equip_and_block_preview(self, _sound):
        game = self.make_game()
        game._summon_tab = "collection"
        game.summon.v2.stars["lyra"] = 0
        game.summon._sync_champions()
        with patch.object(game, "_save_modules", return_value=True), patch.object(game, "_sync_modules_to_combat"):
            game.draw_summon()
            cards = {entry["key"]: rect for entry, rect in game._collection_card_rects()}
            game._press(cards["lyra"].center)
            game._release(cards["lyra"].center)
            self.assertEqual(game._champion_selected, "lyra")
            game._fire("sm_equip")
            self.assertTrue(game._champion_detail_open)
            game._fire("sm_slot0")
            self.assertIsNone(game.summon.equipped[0])
            game._fire("sm_slot1")
            self.assertEqual(game.summon.equipped[1], "lyra")
            game._fire("sm_detail_back")
            self.assertFalse(game._champion_detail_open)

    @patch("main.SFX.play")
    def test_champion_backup_survives_slot_switch_and_reload(self, _sound):
        from save_store import read_json, write_json
        game = app.Game()
        if game.state == game.INTRO:
            game._fire("skip")
        game._fire("slot_new")
        game._fire("slot_choose_1")
        self.assertEqual(game.active_slot, 1, game._slot_error)
        game.modules.credits = 1234
        self.assertTrue(game._return_to_title())
        path = game.save_slots.paths(1)[0]
        raw = read_json(path)
        raw["rpg"]["summon"] = {"owned":{"ingenieur":2}, "equipped":["ingenieur",None,None],
             "champion_levels":{"ingenieur":4}, "champion_xp":{"ingenieur":0}, "pity_legendary":2}
        write_json(path, raw)
        original = path.read_bytes()
        game._fire("slot_new")
        game._fire("slot_choose_2")
        self.assertEqual(game.active_slot, 2, game._slot_error)
        self.assertTrue(game._return_to_title())
        game._fire("slot_load")
        game._fire("slot_choose_1")
        self.assertEqual(game.active_slot, 1, game._slot_error)
        self.assertEqual(game.modules.credits, 1234)
        self.assertEqual(game.summon.legacy_snapshot["owned"]["ingenieur"], 2)
        backups = list((game.save_slots.root / ".champion_backups" / "slot_1").glob("*/slot/" + path.name))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), original)
        self.assertTrue(game._return_to_title())
        game._fire("slot_load")
        game._fire("slot_choose_1")
        self.assertEqual(game.active_slot, 1, game._slot_error)
        self.assertEqual(game.modules.credits, 1234)
        self.assertEqual(len(list((game.save_slots.root / ".champion_backups" / "slot_1").glob("*/slot/" + path.name))), 1)
