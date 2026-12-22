"""Artwork alignment, playback and live NEXUS input regressions."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame
from PIL import Image

import main
import ui_kit
from animated_gif import AnimatedGifBackground, _gif_durations
from skilltree_v2.nexus_view import (BRANCH_TREES, GIFS, OVERVIEW, art_skills, node_positions)


class BufferedPlaybackTests(unittest.TestCase):
    def test_timing_and_lossless_reconstruction(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.gif"
            frames = [Image.new("RGB", (20, 12), c) for c in ("red", "green", "blue")]
            frames[0].save(path, save_all=True, append_images=frames[1:],
                           duration=[40, 110, 80], loop=0, disposal=2)
            self.assertEqual(_gif_durations(path), (.04, .11, .08))
            playback = AnimatedGifBackground.load_buffered(path)
            self.addCleanup(playback.close)
            playback._thread.join(5)
            self.assertIsNone(playback.error)
            for elapsed, index, color in ((.01, 0, (255, 0, 0)), (.06, 1, (0, 128, 0)),
                                          (.17, 2, (0, 0, 255)), (.24, 0, (255, 0, 0))):
                actual, surface = playback.surface_at(elapsed, (20, 12))
                self.assertEqual(actual, index)
                self.assertEqual(tuple(surface.get_at((0, 0)))[:3], color)

    def test_project_gifs_have_timing(self):
        for path in (OVERVIEW, *sorted(GIFS.glob("*_Spiel.gif"))):
            with self.subTest(path=path.name):
                delays = _gif_durations(path)
                self.assertGreater(len(delays), 1)
                self.assertTrue(all(d > 0 for d in delays))

    def test_seek_across_keyframes_matches_gif(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "seek.gif"
            frames = [Image.new("RGB", (18, 12), (i*9, 255-i*7, i*5))
                      for i in range(25)]
            frames[0].save(path, save_all=True, append_images=frames[1:],
                           duration=40, loop=0, disposal=2)
            playback = AnimatedGifBackground.load_buffered(path, target_size=(18, 12))
            self.addCleanup(playback.close)
            playback._thread.join(5)
            self.assertIsNone(playback.error)
            with Image.open(path) as gif:
                for index in (0, 1, 19, 20, 24, 3, 21, 0):
                    gif.seek(index)
                    expected = gif.convert("RGB").getpixel((0, 0))
                    actual, surface = playback.surface_at(index*.04+.001, (18, 12))
                    self.assertEqual(actual, index)
                    self.assertEqual(tuple(surface.get_at((0, 0)))[:3], expected)


class LiveNexusTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        for p in (patch.dict(os.environ, {"CS_DATA_DIR": self.tmp.name}),
                  patch.object(main, "load_video_any", return_value=[]),
                  patch.object(main, "load_frame_folder", return_value=[]),
                  patch.object(main.Game, "_try_img", return_value=None),
                  patch.object(main.AnimatedGifBackground, "load", return_value=Mock(frames=[]))):
            p.start()
            self.addCleanup(p.stop)
        self.game = main.Game()
        self.addCleanup(self.close_game)
        self.game.menu_gif = None
        self.game._fire("skip")
        self.game._fire("slot_new")
        self.game._fire("slot_choose_1")
        self.assertEqual(self.game.active_slot, 1)
        self.resize((960, 540))

    def close_game(self):
        if self.game.skill_v2_view:
            self.game.skill_v2_view.close()
        if self.game._slot_lock:
            self.game._slot_lock.close()
            self.game._slot_lock = None

    def resize(self, size):
        pygame.display.set_mode(size)
        self.game.draw()
        self.game._fade = 0
        self.game.draw()

    def click(self, key, touch=False):
        game = self.game
        point = game._ui[key].rect.center
        if ui_kit.ROTATED:
            vw, vh = ui_kit.W, ui_kit.H
            point = ((vh-1-point[1], point[0]) if ui_kit._ROTATE == -90
                     else (point[1], vw-1-point[0]))
        game.elapsed += 1
        pygame.event.clear()
        if touch:
            w, h = pygame.display.get_surface().get_size()
            for kind in (pygame.FINGERDOWN, pygame.FINGERUP):
                pygame.event.post(pygame.event.Event(kind, x=point[0]/w, y=point[1]/h,
                                                     finger_id=1, touch_id=1))
        else:
            for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
                pygame.event.post(pygame.event.Event(kind, pos=point, button=1))
        game.handle_events()
        game.draw()
        game._fade = 0
        game.draw()

    def finish_zoom(self):
        view = self.game._live_skill_view()
        if view._transition:
            _, branch, direction = view._transition
            view._transition = (0, branch, direction)
            self.game.draw()

    def test_all_branches_and_draft_via_mouse_touch_and_rotation(self):
        self.click("btn_skills")
        view = self.game._live_skill_view()
        view.action("reduced")
        self.game.draw()
        for size in ((960, 540), (1280, 720), (540, 960)):
            self.resize(size)
            for i in range(6):
                self.click("v2_tree_"+str(i), touch=(i % 2 == 1))
                self.finish_zoom()
                tree = BRANCH_TREES[i]
                self.assertEqual(view.editor.tree, tree)
                skills = view.editor.catalog.tree_skills(tree)
                self.assertEqual(len([k for k in view.buttons if k.startswith("v2_node_")]), 10)
                for skill in skills:
                    self.assertIn("v2_node_"+skill.id, self.game._ui)
                self.click("v2_back", touch=True)
                self.finish_zoom()
                self.assertIsNone(view.branch)
        self.click("v2_tree_0")
        self.finish_zoom()
        self.click("v2_node_A1", touch=True)
        self.assertTrue(view.detail_open)
        self.click("v2_plus")
        self.assertEqual(view.editor.draft, {"A1": 1})
        self.assertEqual(view._state("A1"), "draft")
        self.click("v2_back")
        self.finish_zoom()
        self.click("v2_tree_3", touch=True)
        self.finish_zoom()
        self.assertEqual(view.editor.draft, {"A1": 1})
        self.click("v2_apply", touch=True)
        self.assertEqual(dict(self.game.skill_v2_profile.ranks), {"A1": 1})
        self.assertEqual(view._state("A1"), "learned")
        self.click("v2_back")
        self.finish_zoom()
        self.click("v2_back", touch=True)
        self.assertEqual(self.game.state, self.game.MENU)

    def test_art_grid_matches_tier_and_path(self):
        self.click("btn_skills")
        view = self.game._live_skill_view()
        self.assertEqual(len(node_positions(0)), 10)
        for index, tree in enumerate(BRANCH_TREES):
            ordered = art_skills(view.editor.catalog, index)
            self.assertTrue(all(skill.tree == tree for skill in ordered))
            for row in range(3):
                path = ordered[row*3].path
                self.assertEqual(ordered[row*3+1].path, path)
                self.assertEqual(ordered[row*3+2].path, path)
                self.assertEqual([s.tier for s in ordered[row*3:row*3+3]], [1, 2, 3])
            self.assertEqual(node_positions(index)[-1][1], 337)

    def test_playback_cache_keeps_overview_and_evicts_old_branches(self):
        created = []

        def fake_loader(*args, **kwargs):
            playback = Mock(error=None)
            playback.surface_at.return_value = (-1, None)
            created.append(playback)
            return playback

        with patch.object(AnimatedGifBackground, "load_buffered", side_effect=fake_loader):
            self.click("btn_skills")
            view = self.game._live_skill_view()
            for index in (0, 1, 2):
                view.action("tree_"+str(index))
                view.action("back")
            self.assertEqual(len(created), 4)
            self.assertEqual(len(view._playbacks), view.PLAYBACK_CACHE_SIZE)
            self.assertIs(view._playback, created[0])
            created[1].close.assert_called_once()
            view.close()
            created[0].close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
