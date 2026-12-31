"""Beta data isolation and first-run checks without production profiles."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import beta_launcher
from beta_diagnostics import Diagnostics
from save_slots import SaveSlots


class BetaTests(unittest.TestCase):
    def test_mobile_motion_cells_keep_anchor_and_frame_order(self):
        from PIL import Image
        from tools.build_beta import mobile_poses

        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp)
            folder = game / "boss_battle_spritesheets/bosses_V3_motion_poses/sample"
            folder.mkdir(parents=True)
            manifest = folder / "test_manifest.json"
            clip = {"frame_count": 2, "frame_size": [800, 400], "anchor_px": [200, 320],
                    "scale_width": 600, "sheet": "poses.png"}
            manifest.write_text(json.dumps({"walk": clip}), encoding="utf-8")
            sheet = Image.new("RGBA", (1600, 400), "red")
            sheet.paste("blue", (800, 0, 1600, 400))
            sheet.save(folder / "poses.png")
            mobile_poses(game)
            result = json.loads(manifest.read_text(encoding="utf-8"))["walk"]
            self.assertEqual(result["frame_size"], [640, 320])
            self.assertEqual(result["anchor_px"], [160, 256])
            self.assertEqual(result["scale_width"], 480)
            with Image.open(folder / "poses.png") as reduced:
                self.assertEqual(reduced.size, (1280, 320))
                self.assertEqual(reduced.getpixel((639, 100)), (255, 0, 0, 255))
                self.assertEqual(reduced.getpixel((640, 100)), (0, 0, 255, 255))

    def test_isolated_directories(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {
                "CS_DATA_DIR": str(Path(tmp) / "production"), "LOCALAPPDATA": tmp}, clear=True):
            self.assertEqual(beta_launcher.beta_directory(), Path(tmp) / "Corridor Slayer Beta")
            os.environ["ANDROID_PRIVATE"] = tmp
            self.assertEqual(beta_launcher.beta_directory(), Path(tmp) / "corridor-slayer-beta")

    def test_profiles_are_seeded_only_once(self):
        from module_system import FortressModules
        from skilltree_v2 import live_profile
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            root = Path(tmp)
            with patch.dict(os.environ, {"CS_DATA_DIR": str(root), "CS_BETA": "1"}):
                beta_launcher.prepare(root)
                slots = SaveSlots(root, root)
                for slot, hull in enumerate((1, 8, 12), 1):
                    modules = FortressModules(save_path=slots.paths(slot)[0])
                    self.assertIsNone(modules.load_error)
                    self.assertEqual(modules.ship_hull_level, hull)
                    live_profile.load_state(modules.skilltree_state)
                modules.credits += 34
                self.assertTrue(modules.save())
                before = slots.paths(3)[0].read_bytes()
                slots.delete(2, confirmed=True)
                beta_launcher.prepare(root)
                self.assertFalse(slots.exists(2))
                self.assertEqual(before, slots.paths(3)[0].read_bytes())

    def test_diagnostics_do_not_use_the_debug_mode(self):
        with patch.dict(os.environ, {"CS_DIAGNOSTICS": "0"}):
            diagnostics = Diagnostics()
            self.assertFalse(diagnostics.enabled)
            diagnostics.toggle()
            self.assertTrue(diagnostics.enabled)
            diagnostics.samples.append(16.7)
            diagnostics.toggle()
            self.assertFalse(diagnostics.enabled)
            self.assertFalse(diagnostics.samples)
