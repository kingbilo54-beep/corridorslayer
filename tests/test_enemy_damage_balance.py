import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import campaign_system
import boss_progression as curve
import enemy_damage_balance as balance
import normal_enemy_combat as normal
import pve_system as pve


class EnemyDamageBalanceTests(unittest.TestCase):
    def test_normal_profiles_apply_once_at_spawn(self):
        for kind in normal.PROFILES:
            sector = next(s for s, planet in campaign_system.PLANETS.items()
                          if kind in planet["roster"])
            combat = pve.PvECombat(False, campaign_id=sector, stage_id=4, ship_level=15)
            with patch.object(pve.random, "choices", return_value=[kind]):
                combat._spawn_single_enemy()
            enemy = combat.enemies[0]
            data = pve.ENEMY_DATA[kind]
            old = int((float(data.get("Base_Damage", 5))
                       + 4 * float(data.get("Damage_Add_Per_Stage", 2)))
                      * pve.BAL_ENEMY_DMG * pve.stage_late_dmg_factor(4)
                      * pve.campaign_dmg_mult(sector))
            factor = (0.8 if kind in {"hive", "husk", "wraith"} else
                      1.0 if kind in {"carrier", "shard"} else .85)
            with self.subTest(kind=kind):
                self.assertFalse(enemy.is_boss)
                self.assertEqual(enemy.damage, max(1, round(old * factor)))

    def test_all_campaign_boss_base_damage_and_hp(self):
        for sector, planet in campaign_system.PLANETS.items():
            for stage, kind in planet["bosses"].items():
                with self.subTest(sector=sector, stage=stage, kind=kind):
                    hp, damage, reward = pve.encounter_stats_for_stage(stage, sector, 0)
                    cfg = pve.boss_cfg_for(sector, stage)
                    reference_hp, reference_damage = curve.stats(sector, stage, 0)
                    # The NG+0 Astral Centaur finale uses a fixed HP pool.
                    if (sector, stage, kind) == (15, 15, "astral_centaur"):
                        reference_hp, reference_damage = 383126.0, 1919.0
                    self.assertEqual(damage, reference_damage)
                    self.assertGreater(hp, 0)
                    combat = pve.PvECombat(False, campaign_id=sector, stage_id=stage)
                    combat._spawn_single_enemy()
                    self.assertEqual(combat.enemies[0].enemy_type,
                                     kind or campaign_system.elite_type_for(sector, stage))
                    self.assertEqual(combat.enemies[0].damage, round(damage))
                    self.assertEqual(combat.enemies[0].reward, reward)

    def test_damage_categories_and_multiple_contacts(self):
        self.assertEqual(balance.boss_hit_scale("projectile"), 1)
        self.assertEqual(balance.boss_hit_scale("contact"), 1.125)
        self.assertEqual(balance.boss_hit_scale("beam"), 1.125)
        self.assertEqual(balance.boss_hit_scale("ground"), 1.25)
        self.assertEqual(balance.boss_hit_scale("contact", multiple=True), 1)
        self.assertEqual(balance.boss_hit_scale("projectile", "dreadmaw_discharge"), 1.25)
        self.assertAlmostEqual(balance.phase_damage_multiplier() / 1.15, 1.2)

    def test_legacy_effects_use_the_same_encounter_damage(self):
        for sector in (1, 8, 12, 15):
            for stage in (5, 10, 15):
                for ng in (0, 1, 3):
                    combat = pve.PvECombat(False, campaign_id=sector, stage_id=stage, ng_plus=ng)
                    damage = pve.encounter_stats_for_stage(stage, sector, ng)[1]
                    cfg = pve.boss_cfg_for(sector, stage)
                    self.assertAlmostEqual(combat._boss_fx_dmg(),
                                           damage / cfg["damage"] * 1.25 if cfg else 1.0)

    def test_late_bosses_use_archetype_damage_and_boss_only_curve(self):
        for sector in range(9, 16):
            for stage in (5, 10, 15):
                cfg = pve.boss_cfg_for(sector, stage)
                with self.subTest(sector=sector, stage=stage):
                    reference = curve.ENCOUNTERS[f"{sector}/{stage}"]
                    kind = reference.get("balance_reference_type", cfg["type"])
                    self.assertEqual(cfg["damage"], balance.late_boss_base_damage(
                        pve.BOSS_DATA[15]["damage"], pve.BOSS_ARCHETYPE_DAMAGE[kind]))
        self.assertEqual(pve.campaign_dmg_mult(15), 4.2)
        self.assertEqual(pve.boss_campaign_dmg_mult(12), 3.5)
        self.assertEqual(pve.boss_campaign_dmg_mult(15), 4.65)
        self.assertGreater(pve.boss_stats_for_stage(15, 12)[1],
                           pve.boss_stats_for_stage(15, 8)[1])

    def test_all_two_form_bosses_escalate_only_after_transformation(self):
        from boss_phases import BOSS_PHASES
        for kind in BOSS_PHASES:
            enemy = pve.Enemy(kind, 1000, 1000, 100, 0, 0, kind, is_boss=True)
            enemy.hp = 0
            self.assertEqual(pve.begin_depletion(enemy), "transforming")
            self.assertEqual(enemy.damage, 100)
            self.assertEqual(pve.advance_phase(enemy, enemy.boss_phase_duration + 1),
                             "phase_complete")
            expected = int(100 * balance.phase_damage_multiplier(kind))
            self.assertEqual(enemy.damage, expected)
            self.assertEqual(enemy.boss_phase, 2)
            self.assertIsNone(pve.advance_phase(enemy, 10))
            self.assertEqual(enemy.damage, expected)

    def test_only_selected_forms_receive_extra_phase_pressure(self):
        for kind in ("primordial_serpent", "shadow_weave", "spire_walker"):
            self.assertAlmostEqual(balance.phase_damage_multiplier(kind), 1.656)
        self.assertAlmostEqual(balance.phase_damage_multiplier("dreadmaw_behemoth"), 1.38)
        self.assertAlmostEqual(balance.phase_damage_multiplier("interceptor"), 1.38)


if __name__ == "__main__":
    unittest.main()
