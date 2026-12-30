"""Hull growth, purchase gates, persistence and percentage healing."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import hull_progression as hp
import module_system as modules
import pve_system as pve
from rpg_config import player_level_bonuses
from skilltree_v2.arsenal import Loadout


class HullProgressionTests(unittest.TestCase):
    def test_base_and_gains_increase_without_time_or_player_level(self):
        self.assertEqual(hp.maximum_hp(1, 1), 1000)
        for bonus, start, cap in ((hp.hull_bonus, 1, hp.HULL_MAX_LEVEL),
                                  (hp.armor_bonus, 1, 15),
                                  (hp.armor_bonus, 15, 18),
                                  (hp.armor_bonus, 18, hp.ARMOR_MAX_LEVEL)):
            gains = [bonus(n + 1) - bonus(n) for n in range(start, cap)]
            self.assertTrue(all(gain > 0 for gain in gains))
            self.assertTrue(all(b > a for a, b in zip(gains, gains[1:])))
        self.assertEqual(hp.hull_bonus(2), 80)
        self.assertEqual(hp.armor_bonus(2), 100)
        self.assertEqual(hp.armor_bonus(20) - hp.armor_bonus(19), 22_796)
        self.assertEqual(hp.armor_bonus(hp.ARMOR_MAX_LEVEL), 488_654)

    def test_percentage_and_flat_bonuses_are_applied_once(self):
        expected = (1000 + hp.hull_bonus(12) + hp.armor_bonus(19) + 35 + 60) * 1.416
        self.assertAlmostEqual(hp.maximum_hp(12, 19, .416, 35, 60), expected)
        combat = pve.PvECombat(is_idle=False)
        combat.enable_arsenal({}, Loadout(hull=12, hull_module=19, player=53, champion_hp=60),
                              bastion_ranks={})
        self.assertAlmostEqual(combat.max_player_hp,
                               hp.maximum_hp(12, 19, player_level_bonuses(53)["hp_pct"],
                                             champion_hp=60))

    def test_extended_armor_prices_and_gates_are_real_purchases(self):
        m = modules.FortressModules(persistence_enabled=False)
        m.get("huelle").level = 15
        self.assertEqual(m.get("huelle").max_level, hp.ARMOR_MAX_LEVEL)
        self.assertGreater(modules.module_upgrade_cost("huelle", 15),
                           modules.module_upgrade_cost("huelle", 14))
        m.credits = 10**12
        self.assertFalse(m.upgrade_quote("module", "huelle").ready)
        m.rpg_raw = {"progress": {"level": 32}}
        m.completed_stages = [(s, t) for s in range(1, 12) for t in range(1, 16)]
        self.assertFalse(m.upgrade_quote("module", "huelle").ready)
        m.cosmetic_hull = 12
        for level in range(15, hp.ARMOR_MAX_LEVEL):
            quote = m.upgrade_quote("module", "huelle")
            self.assertTrue(quote.ready)
            self.assertEqual(quote.credits, modules.module_upgrade_cost("huelle", level))
            m.upgrade("huelle")
        self.assertIsNone(m.upgrade_quote("module", "huelle"))
        with self.assertRaises(ValueError):
            m.upgrade("huelle")

    def test_high_armor_survives_reload_without_changing_other_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "profile.json"
            original = {"credits": 1234, "data_cores": 7, "cosmetic_hull": 12,
                        "levels": {"huelle": 24, "kanonen": 8}}
            path.write_text(json.dumps(original), encoding="utf-8")
            m = modules.FortressModules(save_path=path)
            self.assertIsNone(m.load_error)
            self.assertEqual((m.get("huelle").level, m.credits, m.data_cores), (24, 1234, 7))
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), original)
            self.assertTrue(m.save())
            self.assertEqual(modules.FortressModules(save_path=path).get("huelle").level, 24)

    def test_percentage_healing_scales_and_never_exceeds_maximum(self):
        combat = pve.PvECombat(is_idle=False)
        combat.enable_arsenal({}, Loadout(hull=12, hull_module=19, player=53))
        maximum = combat.max_player_hp
        combat.player_hp = maximum * .4
        combat.repair_uses_left = 1
        self.assertTrue(combat.activate_repair_cell())
        self.assertAlmostEqual(combat.player_hp, maximum * .58)
        combat.champ_skills = [{"key": "ingenieur", "heal_pct": .12, "cd": 25}]
        combat.champ_cd = [0]
        with patch.object(pve.SFX, "play"):
            self.assertTrue(combat.activate_champ_skill(0))
        self.assertAlmostEqual(combat.player_hp, maximum * .70)
        combat._heal_player(maximum, "test")
        self.assertEqual(combat.player_hp, maximum)


if __name__ == "__main__":
    unittest.main()
