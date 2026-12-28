"""Regression checks for the finalized C2 economy rules."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import economy_pricing as prices
import idle_economy
import pve_system as pve
from module_system import FortressModules
from upgrade_unlocks import HULL_GATES


class EconomyV3Tests(unittest.TestCase):
    def combat(self, repeat=False, stage=1, bonus=0., flat=0.):
        return SimpleNamespace(is_idle=False, expedition_mode=False,
            logistics_runtime=None, is_repeat=repeat, stage_id=stage, credits=0,
            data_cores_earned=0, mod=lambda key, default=0.: {
                "core_chance":bonus, "salvage_flat":flat}.get(key,default))

    def test_credit_scales_first_and_repeat_once(self):
        enemy=SimpleNamespace(reward=100, is_boss=False)
        first=self.combat(flat=5)
        repeat=self.combat(repeat=True,flat=5)
        with patch.object(pve.random,"random",return_value=1.):
            pve.PvECombat._grant_kill_rewards(first,enemy)
            pve.PvECombat._grant_kill_rewards(repeat,enemy)
        expected=int(100*pve.BAL_CREDITS*prices.ACTIVE_CREDIT_SCALE)+5
        self.assertEqual(first.credits,expected)
        self.assertEqual(repeat.credits,int(expected*prices.REPEAT_CREDIT_SCALE))

    def test_independent_regular_rolls_and_boss_guarantee(self):
        normal=SimpleNamespace(reward=100,is_boss=False)
        boss=SimpleNamespace(reward=100,is_boss=True)
        a=self.combat(repeat=True,stage=15,bonus=.2)
        b=self.combat(repeat=True,stage=15,bonus=.2)
        with patch.object(pve.random,"random",side_effect=[.5,.01,.99,.99]):
            pve.PvECombat._grant_kill_rewards(a,normal)
            pve.PvECombat._grant_kill_rewards(b,boss)
        self.assertEqual(a.data_cores_earned,1)
        self.assertEqual(b.data_cores_earned,1)
        c=self.combat(bonus=.2)
        with patch.object(pve.random,"random",side_effect=[.001,.001]):
            pve.PvECombat._grant_kill_rewards(c,normal)
        self.assertEqual(c.data_cores_earned,2)

    def test_hull_quotes_use_c2_cores_and_price(self):
        m=FortressModules(persistence_enabled=False)
        for target in range(2,13):
            m.cosmetic_hull=target-1
            q=m.upgrade_quote("ship")
            self.assertEqual(q.credits,prices.HULL_UPGRADE_PRICES[target])
            self.assertEqual(q.cores,HULL_GATES[target].cores+prices.HULL_EXTRA_CORES.get(target,0))

    def test_passive_cap_remains_shared(self):
        self.assertAlmostEqual(idle_economy.CREDIT_SCALE,.20*.85)
        self.assertEqual(idle_economy.PAID_LIMIT,8*3600)
        self.assertEqual(idle_economy.CORE_LIMIT,5)


if __name__=="__main__":
    unittest.main()
