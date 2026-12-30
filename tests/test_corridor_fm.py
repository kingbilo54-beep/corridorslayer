import unittest
from unittest.mock import patch

from sound_system import SoundSystem


class RadioTests(unittest.TestCase):
    def test_victory_uses_local_synthesis(self):
        sound = SoundSystem()
        with patch.object(sound, "play") as play:
            sound.play_victory_audio()
            play.assert_called_once_with("victory", .8)
