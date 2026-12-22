import math
import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import boss_phases
import boss_progression as curve
import campaign_system
import pve_system as pve
from hull_progression import maximum_hp
from tools.build_boss_hull_progression import (
    FIRING_EFFICIENCY, REFERENCE_BOSS_DR, REFERENCE_DAMAGE_WEIGHT,
    REFERENCE_HIT_FRACTION_EARLY, REFERENCE_HIT_FRACTION_LATE,
)


class BossHullProgressionTests(unittest.TestCase):
    def test_all_encounters_have_fixed_reference_curves(self):
        expected = {f"{sector}/{stage}" for sector, planet in campaign_system.PLANETS.items()
                    for stage in planet["bosses"]}
        self.assertEqual(set(curve.ENCOUNTERS), expected)
        self.assertEqual(len(expected), 45)
        for key, row in curve.ENCOUNTERS.items():
            sector, stage = map(int, key.split("/"))
            config = pve.boss_cfg_for(sector, stage)
            kind = config["type"] if config else "elite:" + campaign_system.elite_type_for(sector, stage)
            self.assertEqual(row["type"], kind)
            reference_kind = row.get("balance_reference_type", row["type"])
            original_forms = boss_phases.BOSS_PHASES.get(reference_kind)
            current_forms = boss_phases.BOSS_PHASES.get(config["type"]) if config else None
            old_factor = 1 + original_forms.phase2_hp_multiplier if original_forms else 1
            new_factor = 1 + current_forms.phase2_hp_multiplier if current_forms else 1
            self.assertEqual(len(row["references"]), curve.MAX_REFERENCE_NG + 1)
            for ng, (hp, damage, hull_hp, dr, dps, levels) in enumerate(row["references"]):
                with self.subTest(key=key, ng=ng):
                    self.assertGreater(hp, 0)
                    self.assertGreater(damage, 0)
                    self.assertGreater(dps, 0)
                    self.assertLessEqual(dr, .45)
                    ratio = original_forms.phase2_hp_multiplier if original_forms else 0.
                    target = pve.boss_target_fight_seconds(stage, sector)
                    self.assertAlmostEqual(hp, dps * (1 - REFERENCE_BOSS_DR)
                        * FIRING_EFFICIENCY * target / (1 + ratio)
                        * curve.hp_factor(ng), delta=.1)
                    progress = ((sector - 1) * 15 + stage - 1) / 224
                    fraction = (REFERENCE_HIT_FRACTION_EARLY + progress *
                                (REFERENCE_HIT_FRACTION_LATE - REFERENCE_HIT_FRACTION_EARLY))
                    expected_damage = (hull_hp / (1 - dr) * fraction * math.sqrt(
                        (config["damage"] if config else pve.BOSS_DATA[stage]["damage"])
                        / REFERENCE_DAMAGE_WEIGHT) * curve.damage_factor(ng))
                    self.assertAlmostEqual(damage, expected_damage, delta=.1)
                    # The NG+0 Astral Centaur finale has a separately tuned
                    # first-form pool and base damage. Both forms use 383,126 HP.
                    finale = (sector, stage, ng, kind) == (15, 15, 0, "astral_centaur")
                    runtime_hp = 383126.0 if finale else hp * old_factor / new_factor
                    self.assertAlmostEqual(pve.encounter_stats_for_stage(stage, sector, ng)[0], runtime_hp)
                    self.assertAlmostEqual(pve.encounter_stats_for_stage(stage, sector, ng)[1],
                                           1919.0 if finale else damage)

    def test_ng_beyond_projection_is_fixed_and_increases(self):
        for sector, stage in ((1, 5), (8, 15), (15, 15)):
            hp, damage = curve.stats(sector, stage, curve.MAX_REFERENCE_NG)
            hp_next, damage_next = curve.stats(sector, stage, curve.MAX_REFERENCE_NG + 1)
            ng = curve.MAX_REFERENCE_NG
            self.assertAlmostEqual(hp_next, hp * curve.hp_factor(ng + 1) / curve.hp_factor(ng))
            self.assertAlmostEqual(damage_next, damage * curve.damage_factor(ng + 1) / curve.damage_factor(ng))

    def test_ng_references_follow_legal_repeat_finale_progression(self):
        first_clear = curve.reference(15, 15, 1)[5]
        self.assertEqual(first_clear["ship"], 9)
        self.assertEqual(first_clear["huelle"], 10)
        for sector, stage in ((1, 5), (8, 15), (15, 15)):
            for ng in range(1, curve.MAX_REFERENCE_NG + 1):
                reference = curve.reference(sector, stage, ng)
                self.assertEqual(reference[5], curve.reference(15, 15, ng)[5])
                self.assertLessEqual(reference[5]["huelle"], 12)
            self.assertEqual(curve.reference(sector, stage, 1)[5], first_clear)
        self.assertEqual(curve.reference(15, 15, 15)[5]["ship"], 10)
        self.assertEqual(curve.reference(15, 15, 20)[5]["ship"], 11)
        self.assertGreater(curve.reference(15, 15, 20)[5]["kanonen"], first_clear["kanonen"])

    def test_upgrades_do_not_change_spawned_boss_or_legacy_fx(self):
        for ng in (0, 1, 3, 8):
            results = []
            for hull, cannon in ((1, 1), (12, 15)):
                combat = pve.PvECombat(False, campaign_id=12, stage_id=5, ng_plus=ng)
                combat.ship_collision_level = hull
                combat.dmg_level = cannon
                combat.max_player_hp = combat.player_hp = maximum_hp(hull, 27 if hull == 12 else 1)
                combat._spawn_single_enemy()
                enemy = combat.boss_ref
                results.append((enemy.max_hp, enemy.damage, enemy.dr, combat._boss_fx_dmg()))
            self.assertEqual(results[0], results[1])

    def test_armadillo_armor_and_phase_rules_remain_distinct(self):
        from campaign_system import PLANETS
        for sector, planet in PLANETS.items():
            for stage in planet["bosses"]:
                config = pve.boss_cfg_for(sector, stage)
                if config and config["type"] == "colossal_armadillo":
                    self.assertGreaterEqual(config["dr"], .22)
                    self.assertGreater(config["dr"], .18)
        self.assertEqual(pve.ARMADILLO_COMBAT["closed_damage_multiplier"], .35)

    def test_percentage_healing_is_capped_at_missing_hp_for_large_hulls(self):
        combat = pve.PvECombat(False, campaign_id=15, stage_id=15)
        combat.max_player_hp = maximum_hp(12, 27, .472)
        combat.player_hp = combat.max_player_hp * .9
        before = combat.player_hp
        self.assertAlmostEqual(combat._heal_player(combat.max_player_hp * .18, "cell"),
                               combat.max_player_hp - before)
        self.assertEqual(combat.player_hp, combat.max_player_hp)


if __name__ == "__main__":
    unittest.main()
