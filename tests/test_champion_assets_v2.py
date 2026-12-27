import unittest

from champion_assets import CHAMPION_FOLDERS, load_sheets, validate_assets


class ChampionAssetTests(unittest.TestCase):
    def test_six_packages_and_geometry(self):
        inventory = validate_assets()
        self.assertEqual(set(inventory), {
            "ingenieur", "lyra", "nova", "kuroi", "lunara", "solaris"})
        for key in CHAMPION_FOLDERS:
            with self.subTest(champion=key):
                sheets = load_sheets(key)
                self.assertGreater(sheets["idle"].frames, 1)
                self.assertGreater(sheets["summon_effect"].frames, 1)

    def test_individual_sequences_exist(self):
        expected = {
            "ingenieur": {"ability", "repair_beam", "repair_drone", "repair_impact"},
            "lyra": {"ability", "targeting_overlay", "critical_buff", "targeting_pulse"},
            "nova": {"ascend", "airborne_attack", "descend", "attack_projectile", "attack_impact"},
            "kuroi": {"dash_forward", "attack_combo", "finishing_strike", "dash_return"},
            "lunara": {"lunar_crescent_cast", "eclipse_cast", "moonfall_cast"},
            "solaris": {"solar_judgment_cast", "divine_radiance_cast", "heavens_arsenal_cast"},
        }
        for key, clips in expected.items():
            with self.subTest(champion=key):
                self.assertTrue(clips <= load_sheets(key).keys())


if __name__ == "__main__":
    unittest.main()
