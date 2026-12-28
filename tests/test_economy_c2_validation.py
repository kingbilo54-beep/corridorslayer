import unittest
from types import SimpleNamespace
from unittest.mock import patch
from tools.economy_c2_validation import grant_final, reroll_drops, REGULAR_DROP_SCALE
from tools.economy_c2_retry import AdaptiveRetry
from tools.economy_c2_champion_mc import projection, percentile, evaluate, mission_xp_ng

class Combat:
    is_idle=False
    expedition_mode=False
    logistics_runtime=None
    def __init__(self,repeat=False,stage=1,bonus=0):
        self.is_repeat=repeat
        self.stage_id=stage
        self.bonus=bonus
        self.credits=0
        self.data_cores_earned=0
    def mod(self,key,default=0):
        return self.bonus if key=="core_chance" else 0

def kill(combat,boss=False,rolls=(.02,.99)):
    enemy=SimpleNamespace(is_boss=boss,reward=10)
    with patch("tools.economy_c2_validation.random.random",side_effect=rolls):
        grant_final(combat,enemy)
    return combat.data_cores_earned

class C2DropTests(unittest.TestCase):
    def test_regular_rolls_are_independent_and_scaled(self):
        self.assertAlmostEqual(REGULAR_DROP_SCALE,.12)
        self.assertEqual(kill(Combat(),rolls=(.035,.9)),1)
        self.assertEqual(kill(Combat(),rolls=(.037,.9)),0)
        self.assertEqual(kill(Combat(True,1),rolls=(.011,.9)),1)
        self.assertEqual(kill(Combat(True,1),rolls=(.013,.9)),0)
        self.assertEqual(kill(Combat(True,5),rolls=(.029,.9)),1)
        self.assertEqual(kill(Combat(True,5),rolls=(.031,.9)),0)

    def test_boss_guarantee_and_radar_bonus_are_preserved(self):
        self.assertEqual(kill(Combat(True,15,.2),True,(.99,.19)),2)
        self.assertEqual(kill(Combat(False,15,.2),True,(.29,.19)),2)
        self.assertEqual(kill(Combat(False,15,.2),True,(.31,.21)),0)

    def test_radar_regular_bonus_is_scaled_separately(self):
        self.assertEqual(kill(Combat(False,1,.2),rolls=(.99,.023)),1)
        self.assertEqual(kill(Combat(False,1,.2),rolls=(.99,.025)),0)

    def test_idle_and_expedition_do_not_pay(self):
        for attr in ("is_idle","expedition_mode"):
            c=Combat();setattr(c,attr,True)
            self.assertEqual(kill(c,rolls=()),0)
            self.assertEqual(c.credits,0)

    def test_cached_combat_uses_independent_reproducible_loot(self):
        specs=[(.036, .01)]*100+[(1., 0.)]
        first=reroll_drops(specs, 2, "seed:1")
        self.assertEqual(first, reroll_drops(specs, 2, "seed:1"))
        self.assertGreaterEqual(first, 3)
        self.assertGreater(len({reroll_drops(specs, 2, n) for n in range(20)}), 1)


class RetryBase:
    farm=None
    build=0
    def settle(self, sector, stage, result):
        self.farm=None if result["won"] else (1, 1)
        self.build += result.get("upgrade", 0)
        return result


class RetryBot(AdaptiveRetry, RetryBase):
    def combat_build(self):
        return self.build
    def can_improve(self):
        return True


class C2RetryTests(unittest.TestCase):
    def test_waits_for_upgrade_after_loss(self):
        bot=RetryBot()
        bot.settle(2, 15, {"won":False})
        self.assertEqual(bot.farm, (1, 1))
        bot.settle(1, 1, {"won":True})
        self.assertEqual(bot.farm, (1, 1))
        bot.settle(1, 1, {"won":True,"upgrade":1})
        self.assertIsNone(bot.farm)

    def test_failed_farm_or_retry_limit_releases_target(self):
        for fail in (True, False):
            bot=RetryBot(); bot.settle(2, 15, {"won":False})
            for _ in range(1 if fail else 5):
                bot.settle(1, 1, {"won":not fail})
            self.assertIsNone(bot.farm)


class C2ChampionBudgetTests(unittest.TestCase):
    def test_projection_reserves_committed_costs_and_censors(self):
        row=dict(days=14,first={"campaign_complete":{"day":7}},
                 phase_earned={"NG+":{"repeat:cores":70,"mission:xp":700}},
                 earned={"all:cores":140,"mission:xp":1400},
                 spent={"room:cores":20},final={"hull":12})
        from rpg_config import campaign_xp
        row["fights"]=[dict(sector=1,stage=1,ng=0,won=True),
                       dict(sector=1,stage=1,ng=1,won=True)]
        row["earned"]["mission:xp"]=campaign_xp(1,False)+campaign_xp(1,True)
        p=projection(row,dict(spent={"room:cores":30}))
        self.assertEqual(p["safe"][13],110)
        self.assertEqual(p["safe"][14],120)
        self.assertEqual(sum(p["xp"][:14]),row["earned"]["mission:xp"])
        self.assertEqual(mission_xp_ng(row["fights"],row["earned"]["mission:xp"]),campaign_xp(1,True))
        self.assertEqual(sum(p["unique"]),225)
        self.assertEqual(percentile([20,30,None],.9),">60")

    def test_all_six_targets_are_simulated(self):
        p=dict(safe=[360*d for d in range(60)],xp=[100]*60,
               unique=[4]*60,eligible=[0]*60)
        rows=[dict(seed=s,projection=p) for s in (1901,1902,1903)]
        results=evaluate(rows,2,1000)
        self.assertEqual(len(results),6)
        self.assertTrue(all('complete' in r and 'by60_pct' in r for r in results))

if __name__=="__main__":
    unittest.main()
