import unittest
from pathlib import Path


class TechnicalChecks(unittest.TestCase):
    def test_asset_roots(self):
        import main
        import pve_system
        import shield_gfx
        root = Path(main.__file__).resolve().parent
        for path in (main.ENEMY_FOLDER, main.MODULE_FOLDER, main.KANONEN_FOLDER,
                     pve_system.ENEMY_FOLDER, *shield_gfx._SEARCH_DIRS):
            self.assertTrue(Path(path).resolve().is_relative_to(root))
        self.assertEqual(main.ENEMY_FOLDER, pve_system.ENEMY_FOLDER)
        self.assertTrue(Path(main.BOSS_ART_FOLDER).is_dir())
