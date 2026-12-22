"""Werftanzeigen und die zugrunde liegenden Kampfwerte bleiben synchron."""
import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import module_system as modules
import pve_system as pve
import rpg_config as config


class EquipmentPerformanceDisplayTests(unittest.TestCase):
    def test_cannon_display_matches_combat_at_every_level(self):
        combat = pve.PvECombat(False)
        for level in range(1, 16):
            combat.dmg_level = level
            expected = f"Grundschaden: {combat.cannon_damage:.2f}".replace(".", ",")
            self.assertEqual(modules.module_effect_values("kanonen", level)[0], expected)
        self.assertIn("+22%", modules.module_next_effect("kanonen", 1))
        self.assertIn("+94%", modules.module_next_effect("kanonen", 4))

    def test_repair_display_matches_actual_regeneration(self):
        per_level = float(pve.PLAYER_DATA.get("repair_per_level", 2.0))
        for level in range(1, 16):
            with self.subTest(level=level):
                combat = pve.PvECombat(False)
                combat.spawn_queue = 0
                combat.spawn_timer = 10000
                combat.enemy_attacks_enabled = False
                combat.repair_level = level
                combat.max_player_hp = 1000
                combat.player_hp = 100
                combat.update(.1)
                regen = config.repair_regeneration(level, per_level)
                self.assertAlmostEqual(combat.player_hp, 100 + .1 * regen)
                self.assertEqual(modules.module_effect_values("reparatur", level)[0],
                                 f"Reparatur: {regen:.1f} Hülle/s".replace(".", ","))
        self.assertEqual(modules.module_next_effect("reparatur", 1), "+4 Hülle/s Reparatur")
        self.assertEqual(modules.module_next_effect("reparatur", 2), "+2 Hülle/s Reparatur")

    def test_hangar_count_and_upgrade_display(self):
        self.assertEqual(modules.module_next_effect("hangar", 1), "+1 Basis-Drohne")
        self.assertEqual(modules.module_next_effect("hangar", 6), "+1 Basis-Drohne")
        self.assertIn("+4%-Pkt.", modules.module_next_effect("hangar", 7))
        for level in range(1, 16):
            combat = pve.PvECombat(False)
            combat.hangar_level = level
            combat.skill_mods = {"extra_drones": 2}
            combat.spawn_queue = 0
            combat.spawn_timer = 10000
            combat.enemy_attacks_enabled = False
            combat.enemies = [pve.Enemy("test", 1e12, 1e12, 0, 0, 0, "skitter",
                                        x=400, y=270)]
            for _ in range(100):
                combat.update(.1)
            count = config.hangar_drone_count(level, 2)
            self.assertEqual(len(combat.drones), count)
            if level == 1:
                self.assertEqual(combat.drone_dps(), 0)
            else:
                self.assertGreater(combat.drone_dps(), 0)


if __name__ == "__main__":
    unittest.main()
