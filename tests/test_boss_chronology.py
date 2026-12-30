import json
import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import boss_phases
import boss_progression
import campaign_system as campaign
import pve_system as pve
from module_system import FortressModules


class BossChronologyTests(unittest.TestCase):
    def test_every_new_archetype_first_appears_in_a_sector_finale(self):
        introduced = set()
        elites = 0
        for sector in range(1, 16):
            for stage in (5, 10, 15):
                kind = campaign.boss_type_for(sector, stage)
                with self.subTest(sector=sector, stage=stage):
                    if kind is None:
                        elites += 1
                        self.assertIn(campaign.elite_type_for(sector, stage), pve.ENEMY_DATA)
                        self.assertNotEqual(stage, 15)
                    elif stage != 15:
                        self.assertIn(kind, introduced)
                    else:
                        introduced.add(kind)
                    cfg = pve.boss_cfg_for(sector, stage)
                    self.assertEqual(cfg["type"] if cfg else None, kind)
        self.assertEqual(introduced, set(pve.BOSS_TYPE_CFG))
        self.assertEqual(elites, 3)

    def test_all_slots_spawn_the_planned_enemy_and_keep_fixed_slot_budgets(self):
        for sector in range(1, 16):
            for stage in (5, 10, 15):
                for ng in (0, 3):
                    with self.subTest(sector=sector, stage=stage, ng=ng):
                        combat = pve.PvECombat(False, campaign_id=sector,
                                              stage_id=stage, ng_plus=ng)
                        combat.spawn_stage()
                        self.assertEqual(combat.spawn_queue, 1)
                        combat._spawn_single_enemy()
                        enemy = combat.enemies[0]
                        kind = campaign.boss_type_for(sector, stage)
                        self.assertEqual(enemy.enemy_type, kind or campaign.elite_type_for(sector, stage))
                        self.assertEqual(enemy.is_boss, kind is not None)
                        self.assertEqual(enemy.is_elite, kind is None)
                        hp, damage, reward = pve.encounter_stats_for_stage(stage, sector, ng)
                        self.assertAlmostEqual(enemy.max_hp, hp)
                        self.assertEqual(enemy.damage, round(damage))
                        self.assertEqual(enemy.reward, reward)
                        row = boss_progression.ENCOUNTERS[f"{sector}/{stage}"]
                        old = boss_phases.BOSS_PHASES.get(row.get("balance_reference_type", row["type"]))
                        new = boss_phases.BOSS_PHASES.get(kind)
                        old_total = boss_progression.stats(sector, stage, ng)[0] * (
                            1 + old.phase2_hp_multiplier if old else 1)
                        if (sector, stage, kind) == (15, 15, "astral_centaur"):
                            old_total = max(old_total, 2 * 383126 * boss_progression.hp_factor(ng))
                        self.assertAlmostEqual(hp * (1 + new.phase2_hp_multiplier if new else 1),
                                               old_total)

    def test_legacy_progress_loads_and_replays_without_rewriting_save(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "legacy.json"
            path.write_text(json.dumps({"credits": 1234, "data_cores": 17,
                "highest_campaign": 3, "highest_stage": 6, "ng_plus": 1,
                "completed_stages": [[1, 5], [1, 10], [1, 15], [2, 5], [2, 15]],
                "completed_campaigns": [1, 2]}), encoding="utf-8")
            before = path.read_bytes()
            profile = FortressModules(save_path=path)
            self.assertEqual((profile.highest_campaign, profile.highest_stage), (3, 6))
            self.assertEqual(profile.ng_plus, 1)
            self.assertIn((1, 5), profile.completed_stages)
            for sector, stage in ((1, 5), (1, 10), (2, 5), (2, 15)):
                combat = pve.PvECombat(False, campaign_id=sector, stage_id=stage, ng_plus=1,
                                      is_repeat=True)
                combat._spawn_single_enemy()
                self.assertEqual(combat.enemies[0].is_elite,
                                 campaign.elite_type_for(sector, stage) is not None)
            self.assertEqual(path.read_bytes(), before)
