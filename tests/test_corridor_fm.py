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

    def test_transport(self):
        import pygame
        from corridor_fm import Radio
        pygame.mixer.init()
        radio = Radio()
        try:
            radio.update()
            self.assertFalse(radio.error)
            self.assertEqual(radio.blocks, 2)
            self.assertTrue(radio.channel.get_busy())
            self.assertIsNotNone(radio.channel.get_queue())
            radio.update()
            self.assertEqual(radio.blocks, 2)
            radio.update(muted=True)
            self.assertIsNone(radio.channel)
        finally:
            radio.close()

    def test_station_selection(self):
        from corridor_fm import Radio, STATIONS
        for station, playlist in STATIONS.items():
            radio = Radio({"station": station})
            self.assertEqual(radio.current, playlist[0])
            radio.advance()
            self.assertEqual(radio.current, playlist[1])
            radio.advance()
            self.assertEqual(radio.current, playlist[0])
        self.assertEqual(Radio({"station": "missing"}).station, "Neon City")
