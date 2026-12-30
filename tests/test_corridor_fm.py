import unittest
from unittest.mock import patch

from sound_system import SoundSystem


class RadioTests(unittest.TestCase):
    def test_victory_uses_local_synthesis(self):
        sound = SoundSystem()
        with patch.object(sound, "play") as play:
            sound.play_victory_audio()
            play.assert_called_once_with("victory", .8)

    def test_scores(self):
        import corridor_score as score
        import numpy as np
        for track in score.SCORES.values():
            first = score.render(track, 0, 44100)
            self.assertEqual(len(first), track.frames(44100))
            self.assertTrue(np.isfinite(first).all())
            self.assertGreater(np.max(abs(first)), .1)
            self.assertFalse(np.array_equal(first, score.render(track, 64, 44100)))
        self.assertEqual(score.imported(), {})

    def wait_for_audio(self, radio):
        import time
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline:
            radio.update()
            if radio.blocks >= 2 and (not radio.host or radio.voice.get_busy()):
                return
            time.sleep(.002)
        self.fail("Audio worker timeout")

    def test_transport(self):
        import pygame
        from corridor_fm import Radio
        pygame.mixer.init()
        radio = Radio()
        try:
            self.wait_for_audio(radio)
            self.assertFalse(radio.error)
            self.assertEqual(radio.blocks, 2)
            self.assertTrue(radio.channel.get_busy())
            self.assertIsNotNone(radio.channel.get_queue())
            radio.update()
            self.assertEqual(radio.blocks, 2)
            radio.update(muted=True)
            self.assertTrue(radio.paused)
            radio.update()
            self.assertFalse(radio.paused)
            self.assertEqual(radio.blocks, 2)
            radio.enabled = False
            radio.update()
            self.assertIsNone(radio.channel)
        finally:
            radio.close()

    def test_station_selection(self):
        from corridor_fm import Radio, STATIONS
        for station, playlist in STATIONS.items():
            radio = Radio({"station": station})
            self.assertEqual(radio.current, playlist[0])
            radio.unlocked.update(playlist)
            radio.advance()
            self.assertEqual(radio.current, playlist[1])
            radio.advance()
            self.assertEqual(radio.current, playlist[0])
        self.assertEqual(Radio({"station": "missing"}).station, "Neon City")

    def test_profile_unlocks(self):
        from corridor_fm import Radio
        from types import SimpleNamespace
        radio = Radio()
        m = SimpleNamespace(completed_stages=[(1, 5)], completed_campaigns=[], ng_plus=0)
        radio.bind_profile(m)
        self.assertIn("relay", radio.playlist)
        radio.advance()
        m.completed_stages = []
        radio.bind_profile(m)
        self.assertEqual(radio.current, "neon")
        self.assertNotIn("relay", radio.playlist)
        m.ng_plus = 1
        radio.bind_profile(m)
        self.assertEqual(len(radio.unlocked), 6)

    def test_covers(self):
        from radio_covers import cover
        from corridor_score import SCORES
        import pygame
        images = [pygame.image.tobytes(cover(name, 128), "RGB") for name in SCORES]
        self.assertEqual(len(set(images)), 6)
        self.assertLessEqual(cover.cache_info().currsize, 6)

    def test_wins_keep_music_channel(self):
        import pygame
        from corridor_fm import Radio
        pygame.mixer.init()
        radio = Radio()
        try:
            self.wait_for_audio(radio)
            channel = radio.channel
            SoundSystem().play_victory_audio()
            radio.update()
            self.assertIs(channel, radio.channel)
            self.assertEqual(radio.blocks, 2)
            self.assertEqual(radio.beat, 2)
        finally:
            radio.close()

    def test_radio_ui(self):
        import pygame
        import ui_kit as ui
        from radio_ui import RadioUI
        from corridor_fm import Radio
        pygame.init()
        console = RadioUI()
        console.radio = Radio()
        console.prefs = {}
        console._pressed = lambda key: False
        console._save_prefs = lambda: None
        for size in ((640, 360), (960, 540), (540, 960)):
            ui.set_screen(*size)
            console.draw_radio(pygame.Surface(size))
            rects = [b.rect for b in console._ui.values()]
            for i, rect in enumerate(rects):
                self.assertEqual(rect.collidelist(rects[:i]), -1)
                self.assertTrue(pygame.Rect((0, 0), size).contains(rect))
        console._radio_action("fm_level_music_down")
        self.assertEqual(console.prefs["music_volume"], 55)
        console._radio_action("fm_station_1")
        self.assertEqual(console.prefs["station"], "Dark Circuit")
        ui.set_screen(960, 540)

    def test_dynamic_layers(self):
        import numpy as np
        from corridor_fm import Radio
        radio = Radio({"dynamic_music": True})
        radio.scene(True, True)
        transition = radio.next_block()
        self.assertEqual(radio.mix, 1)
        radio.scene(True, False)
        beat = radio.next_block()
        self.assertEqual(radio.mix, .5)
        radio.scene()
        radio.next_block()
        self.assertEqual(radio.mix, 0)
        self.assertEqual(radio.beat, 3)
        self.assertTrue(np.isfinite(transition).all())
        self.assertFalse(np.array_equal(transition, beat))
        self.assertEqual(transition[-1], 0)
        self.assertEqual(beat[0], 0)

    def test_host_volume_and_combat(self):
        import pygame
        from corridor_fm import Radio
        pygame.mixer.init()
        radio = Radio({"radio_host": True, "voice_volume": 40})
        try:
            self.wait_for_audio(radio)
            self.assertTrue(radio.caption)
            self.assertTrue(radio.voice.get_busy())
            self.assertAlmostEqual(radio.voice.get_volume(), .4, places=2)
            radio.scene(True)
            radio.update()
            self.assertFalse(radio.caption)
            self.assertFalse(radio.voice.get_busy())
            self.assertTrue(radio.channel.get_busy())
        finally:
            radio.close()

    def test_import_identity_and_stream(self):
        import corridor_score as score
        import hashlib
        import json
        import tempfile
        import wave
        from pathlib import Path
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            with wave.open(str(path/"track.wav"), "wb") as stream:
                stream.setparams((1, 2, 44100, 0, "NONE", ""))
                stream.writeframes(bytes(44100*4))
            entry = dict(id="custom", title="Test", author="Test", station="Neon City",
                         file="track.wav", rights="rights.txt", bpm=120, bars=1,
                         sha256=hashlib.sha256((path/"track.wav").read_bytes()).hexdigest())
            (path/"catalog.json").write_text(json.dumps([entry]), encoding="utf-8")
            with self.assertRaises(FileNotFoundError):
                score.imported(path)
            (path/"rights.txt").write_text("Testnachweis", encoding="utf-8")
            tracks = score.imported(path)
            self.assertEqual(len(score.read_beat(tracks["custom"], 3, 44100, path)), 22050)
            entry["sha256"] = "invalid"
            (path/"catalog.json").write_text(json.dumps([entry]), encoding="utf-8")
            with self.assertRaises(ValueError):
                score.imported(path)
