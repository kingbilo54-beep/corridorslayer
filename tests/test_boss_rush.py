"""Boss Rush rules and real game entry with temporary profiles."""
import os
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame
import boss_rush as rush
import mode_series as series
from module_system import FortressModules
from pve_system import PvECombat


class Rules(unittest.TestCase):
    def test_all_routes_and_grades(self):
        ledger = series.empty()
        for route, data in enumerate(rush.ROUTES):
            for grade in range(4):
                self.assertTrue(rush.unlock(ledger, route, grade, set()))
                if grade:
                    self.assertTrue(rush.unlock(ledger, route, grade, {data[1]}))
                    ledger["clears"][f"{route}/{grade-1}"] = 1
                self.assertFalse(rush.unlock(ledger, route, grade, {data[1]}))
                for position in range(1,len(data[4])+1):
                    combat = PvECombat(False, campaign_id=1, stage_id=3)
                    run = dict(route=route,grade=grade,position=position,mode=rush.KEY,seed=12)
                    director = series.Director(run)
                    director.start(combat)
                    director.spawn(combat)
                    boss = combat.boss_ref
                    self.assertEqual((boss.hp,boss.damage),rush.stats(route,grade,position))
                    self.assertEqual(boss.rush_pause,rush.GRADES[grade].pause)
                    self.assertIn(boss.enemy_type,rush.OBJECTIVES)
                    director.stop(combat)
        self.assertEqual(rush.stats(2,3,5),(736560,12600))
        self.assertEqual(rush.stats(2,3,7),(818400,14000))

    def test_budget_and_first_awards(self):
        ledger = series.empty()
        ledger["clears"] = {"0/0":1,"1/0":1,"2/0":1,"2/1":1,"2/2":1}
        for n in range(1,26):
            run = series.begin(ledger,rush,2,3,{15},"sig",{},0)
            for i in range(1,8):
                run["fights"].append(dict(won=True,loss=.01))
                run.update(state="choice",position=i+1,kept=i,seals=i)
                if i%2==0 or i==7:
                    total = series.bank(ledger,run,1000,i==7)
                    if i==7 and n==1:
                        self.assertEqual(total,(9488,5,10))
                    with self.assertRaises(ValueError):
                        series.bank(ledger,run,1000,i==7)
            series.finish(ledger,run,"win")
            ledger = series.clean(ledger)
        self.assertEqual(series.remaining(ledger,rush,999),(0,0))
        self.assertEqual(series.remaining(ledger,rush,87400),(60000,12))
        self.assertEqual(ledger["clears"]["2/3"],25)
        self.assertEqual(sum(rush.cores(2,3,i) for i in range(1,5)),3)
        self.assertEqual(ledger["records"]["2/3/v1"]["medal"],3)

    def test_independent_budgets_and_automatic_milestones(self):
        import milestone_system
        ledger = series.empty()
        rewards = [item for item in milestone_system.MILESTONES if "series_key" in item]
        self.assertEqual(len(rewards),20)
        self.assertEqual(len({item["series_key"] for item in rewards}),20)
        milestones = milestone_system.MilestoneSystem()
        for mode in series.MODES.values():
            run = series.begin(ledger,mode,0,0,{3,5,6},"sig",{},.10)
            run.update(state="choice",position=4,kept=3,seals=3,
                       fights=[dict(won=True, loss=0)]*3)
            total = series.bank(ledger,run,1000,True)
            first = mode.FIRST[0][0]
            self.assertEqual(total,(first[0]+mode.credits(0,0,3,3,.10),first[1],first[2]))
            series.finish(ledger,run,"win")
            self.assertEqual(series.remaining(ledger,mode,1000),
                             (mode.LIMITS[0]-mode.credits(0,0,3,3,.10),mode.LIMITS[1]))
            ledger = series.clean(ledger)
        self.assertEqual(len(ledger["clears"]),3)
        self.assertEqual(len(ledger["records"]),3)
        for item in rewards:
            self.assertIsNone(milestones.claim(item["id"]))

    def test_generator_and_counter(self):
        c = PvECombat(False,campaign_id=10,stage_id=15)
        c._spawn_single_enemy()
        boss = c.boss_ref
        precision = rush.Precision(boss,1000)
        self.assertFalse(precision.result())
        for module in boss.boss_modules:
            module.destroyed = True
        precision.observe(1)
        self.assertTrue(precision.result())
        c.campaign_id,c.stage_id = 6,15
        c._spawn_single_enemy()
        boss = c.boss_ref
        precision = rush.Precision(boss,1000)
        boss.mantis_state.stage = "prepare"
        precision.observe(1)
        boss.mantis_state.stage = "triggered"
        precision.observe(2)
        boss.mantis_state.stage = "recovery"
        precision.strike(5,3)
        self.assertFalse(precision.result())


class Interface(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import main
        cls.temp = tempfile.TemporaryDirectory()
        cls.env = patch.dict(os.environ, {"CS_DATA_DIR": cls.temp.name})
        cls.env.start()
        pygame.init()
        pygame.display.set_mode((960,540))
        cls.game = main.Game()

    @classmethod
    def tearDownClass(cls):
        cls.env.stop()
        cls.temp.cleanup()

    def setUp(self):
        g = self.game
        g.modules = FortressModules(persistence_enabled=False)
        g.modules.highest_campaign = 7
        g.state = g.MODES
        g._fire("mode_boss_rush")
        g.draw_series(pygame.display.get_surface())
        g._fire("series_start")
        self.assertEqual(g.state,g.PLAYING)
        g.update(1/30)

    def test_resume_and_checkpoint_retry(self):
        g = self.game
        g.state = g.PAUSED
        g._fire("pau_giveup")
        g._fire("series_resume")
        self.assertEqual(g.state,g.PLAYING)
        for i in range(3):
            g.update(1/30)
            g.pve.stage_cleared = True
            if i==2:
                with patch.object(g,"_save_modules",return_value=False):
                    g._series_advance()
                self.assertFalse(g.modules.series["clears"])
            g._series_advance()
            self.assertEqual(g.state,g.SERIES)
            if i<2:
                g._fire("series_choice_keep")
                g._fire("series_continue")
                self.assertEqual(g.state,g.PLAYING)
        self.assertEqual(g.modules.series["clears"],{"0/0":1})
        self.assertNotIn("time",g.modules.series["records"]["0/0/v1"])
        self.assertEqual(g.modules.credits,620)
        self.assertEqual(g.modules.data_cores,1)
        self.assertEqual(g.modules.endless["highest_wave"],0)

    def test_fortress_defense_protection_and_breach(self):
        g = self.game
        g.state = g.PAUSED
        g._fire("pau_giveup")
        g._fire("series_discard")
        g._fire("series_confirm")
        g.state = g.MODES
        g._fire("mode_fortress_defense")
        g._fire("series_start")
        g.update(1/30)
        c = g.pve
        director = g._series_director
        self.assertEqual(len(c.enemies),1)
        enemy = c.enemies[0]
        c.activate_shield_guard()
        c._apply_player_damage(10,100,270,source=enemy,attack_kind="projectile")
        self.assertEqual(director.integrity,100)
        c.shield_guard_timer = 0
        c._apply_player_damage(10,100,270,source=enemy,attack_kind="projectile")
        self.assertEqual(director.integrity,88)
        c._apply_player_damage(10,100,270,source=enemy,attack_kind="contact")
        self.assertEqual(director.integrity,80)
        c.stage_cleared = True
        g._series_advance()
        g._fire("series_continue")
        self.assertEqual(g._series_director.integrity,80)
        g.update(1/30)
        for i in range(10):
            g.pve._apply_player_damage(10,100,270,source=g.pve.enemies[0],attack_kind="contact")
        self.assertTrue(g.pve.is_defeated)
        g._series_advance()
        self.assertEqual(g._series_result["outcome"],"loss")
        self.assertFalse(g.modules.series["clears"])

    def test_anomaly_switches_on_combat_clock(self):
        import anomalies
        g = self.game
        g.state = g.PAUSED
        g._fire("pau_giveup")
        g._fire("series_discard")
        g._fire("series_confirm")
        g.state = g.MODES
        g._fire("mode_anomalies")
        g._fire("series_start")
        g.update(1/30)
        c = g.pve
        director = g._series_director
        enemy = c.enemies[0]
        enemy.hp = enemy.max_hp = 10000
        self.assertEqual(c._apply_enemy_damage(enemy,100,"cannon"),150)
        c.combat_time = 8
        self.assertEqual(c._apply_enemy_damage(enemy,100,"cannon"),50)
        self.assertEqual(c._apply_enemy_damage(enemy,100,"drone"),150)
        self.assertTrue(anomalies.objective(director))
        c.combat_time = 16
        self.assertEqual(c._apply_player_damage(100,100,270,source=enemy),50)
        c.combat_time = 24
        self.assertEqual(c._apply_player_damage(100,100,270,source=enemy),150)
        c.combat_time = 32
        self.assertEqual(c._apply_enemy_damage(enemy,100,"champion_v2"),100)
        self.assertEqual(anomalies.field(director,32),0)
        self.assertFalse(g.modules.series["clears"])

    def test_loss_and_changed_loadout(self):
        g = self.game
        g.state = g.PAUSED
        g._fire("pau_giveup")
        g.modules.modules["kanonen"].level = 2
        g._fire("series_resume")
        self.assertEqual(g.state,g.SERIES)
        g.modules.modules["kanonen"].level = 1
        g._fire("series_resume")
        g.pve.player_hp = 0
        g.pve.stage_cleared = True
        g._series_advance()
        self.assertEqual(g._series_result["wins"],0)
        self.assertFalse(g.modules.series["clears"])
        self.assertIsNone(g.modules.series["pending"])
