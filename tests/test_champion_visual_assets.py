"""Checks for the isolated champion art production manifests."""

import copy
import json
from pathlib import Path
import struct
import tempfile
import unittest

from tools.validate_champion_visuals import ROOT, validate_metadata, validate_pngs


class ChampionVisualAssetTests(unittest.TestCase):
    def setUp(self):
        # These are the three historical production templates in the archive.
        self.ids = ["ingenieur", "lyra", "nova"]
        self.manifests = {
            key: json.loads((ROOT / "asset_archive/legacy_champions/champions" / key / "new_asset/metadata.json")
                            .read_text(encoding="utf-8")) for key in self.ids
        }

    def test_registered_champions_have_valid_planned_manifests(self):
        self.assertTrue(self.ids)
        for key, data in self.manifests.items():
            with self.subTest(champion=key):
                self.assertEqual(validate_metadata(data, key), [])
                self.assertTrue((ROOT / "asset_archive/legacy_champions/champions" / key / "new_asset/effects").is_dir())
                self.assertEqual(data["assets"]["idle"]["loop"], True)
                self.assertEqual(data["assets"]["ability"]["loop"], False)

    def test_all_live_champion_sheets_have_valid_geometry(self):
        from champion_assets import validate_assets, CHAMPION_FOLDERS
        inventory = validate_assets()
        self.assertEqual(set(inventory), set(CHAMPION_FOLDERS))
        for key, sheets in inventory.items():
            with self.subTest(champion=key):
                self.assertIn("idle", sheets)
                self.assertIn("summon_effect", sheets)

    def test_rejects_bad_geometry_and_paths(self):
        key = self.ids[0]
        data = copy.deepcopy(self.manifests[key])
        data["assets"]["idle"]["frame_count"] = 100
        data["assets"]["ability"]["file"] = "../figure.png"
        data["assets"]["portrait"]["anchor"] = [1.5, 0.5]
        errors = validate_metadata(data, key)
        self.assertTrue(any("grid capacity" in e for e in errors))
        self.assertTrue(any("unsafe" in e for e in errors))
        self.assertTrue(any("anchor" in e for e in errors))

    def test_rejects_missing_or_incorrect_png_headers(self):
        key = self.ids[0]
        data = self.manifests[key]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.assertTrue(any("missing" in e for e in validate_pngs(folder, data)))
            # Header-only fixture checks dimensions without creating production artwork.
            master = folder / data["assets"]["master"]["file"]
            master.write_bytes(b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR"
                               + struct.pack(">II", 1, 1) + bytes([8, 6, 0, 0, 0]) + bytes(4))
            self.assertTrue(any("master: expected" in e for e in validate_pngs(folder, data)))
            master.write_bytes(b"not a PNG")
            self.assertTrue(any("master: expected an 8-bit RGBA" in e for e in validate_pngs(folder, data)))


if __name__ == "__main__":
    unittest.main()
