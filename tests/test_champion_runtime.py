import json
import unittest
from PIL import Image
from champion_assets import CHAMPION_FOLDERS, load_sheets, ROOT


class ChampionRuntimeAtlasTests(unittest.TestCase):
    def test_all_clips_have_cell_aligned_runtime_atlases(self):
        base = ROOT / "champions/runtime_v1"
        manifest = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(set(manifest), set(CHAMPION_FOLDERS))
        for key in CHAMPION_FOLDERS:
            source = load_sheets(key)
            self.assertEqual(set(manifest[key]), set(source))
            for clip, row in manifest[key].items():
                with self.subTest(champion=key, clip=clip):
                    self.assertEqual(tuple(row["grid"]), source[clip].grid)
                    with Image.open(base / row["file"]) as image:
                        self.assertEqual(image.size, tuple(a*b for a,b in
                            zip(row["cell"], row["grid"])))
                        self.assertIn("A", image.getbands())
