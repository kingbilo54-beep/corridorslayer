"""Endless rules, ledger, real PvE integration and recovery regressions."""
from copy import deepcopy
import os
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT","1")

import endless_system as es
import endless_combat as ec
import expedition_checkpoint as cp
import game_modes
import milestone_system as ms
from module_system import FortressModules
from pve_system import PvECombat


def run_at(wave=1,sector=1,risk="standard",pressure=0):
    ledger=es.empty()
    run=es.begin(ledger,sector,0,pressure,risk,15,0,"signature")
    run["next_wave"]=wave
    return ledger,run


class RulesTests(unittest.TestCase):
    def test_v4_scaling_and_late_pressure(self):
        r=es.rules(1000)
        self.assertAlmostEqual(r["hp"],20.193887348965063)
        self.assertAlmostEqual(r["boss_damage"],2.7473992785695027)
        self.assertGreater(es.rules(2000)["hp"],r["hp"])
        self.assertGreater(es.rules(2000)["boss_damage"],r["boss_damage"])
        self.assertGreater(es.rules(50,2)["damage"],es.rules(50)["damage"])
        with self.assertRaises(ValueError): es.rules(0)

    def test_boss_cadence_and_six_types(self):
        self.assertTrue(es.rules(200)["boss"])
        self.assertFalse(es.rules(201)["boss"])
        self.assertTrue(es.rules(205)["boss"])
        self.assertEqual(set(es.wave_type(w) for w in range(1,21)),
                         {"swarm","siege","elite","disruption","mixed","boss"})

    def test_challenges_have_distinct_tradeoffs(self):
        base=es.rules(30)
        self.assertGreater(es.rules(30,0,"storm")["count"],base["count"])
        self.assertGreater(es.rules(30,0,"armor")["hp"],base["hp"])
        self.assertGreater(es.rules(30,0,"boss")["boss_damage"],base["boss_damage"])
        self.assertLess(es.rules(30,0,"boss")["count"],base["count"])

    def test_unlocks_and_pressure(self):
        self.assertFalse(game_modes.entry_available("endless",1,{}))
        self.assertTrue(game_modes.entry_available("endless",1,{},2))
        l=es.empty()
        with self.assertRaises(ValueError): es.begin(l,1,0,1,"standard",2,0,"x")
        with self.assertRaises(ValueError): es.begin(l,3,0,0,"standard",2,0,"x")
        l["highest_wave"]=50
        es.begin(l,1,0,1,"standard",2,0,"x")
        with self.assertRaises(ValueError): es.begin(l,1,0,0,"standard",2,0,"x")

    def test_rosters_are_deterministic_and_legal_for_all_sectors(self):
        for s in range(1,16):
            l,r=run_at(sector=s)
            for w in (1,2,3,4,5,10,205,500):
                r["next_wave"]=w
                a,_=ec.roster_for(r)
                b,_=ec.roster_for(deepcopy(r))
                self.assertEqual(a,b)
                for kind,ref in a:
                    if kind=="normal": self.assertIn(ref,ec.enemy_pool(s))
                    else: self.assertIn(ref,ec.boss_pool(s))

    def test_section_challenge_and_record_variant(self):
        l,r=run_at(10,3)
        self.assertNotIn("ranged",ec.available_risks(3))
        self.assertNotIn("switch",ec.available_risks(3))
        with self.assertRaises(ValueError): es.select_section_risk(r,"storm",ec.available_risks(3))
        es.complete_wave(l,r,1,{})
        with self.assertRaises(ValueError): es.select_section_risk(r,"ranged",ec.available_risks(3))
        es.select_section_risk(r,"storm",ec.available_risks(3))
        self.assertEqual(r["variant"],"mixed")
        es.record(l,r,"extracted")
        self.assertTrue(next(iter(l["records"])).endswith(":mixed"))

    def test_boss_pool_requires_recorded_defeats(self):
        refs=ec.available_bosses(2,[(1,15),(2,5)],[],2)
        self.assertEqual(refs,[(1,15)])
        self.assertIn((2,15),ec.available_bosses(2,[(2,15)],[1],2))
        _,r=run_at(10,2)
        r["boss_refs"]=[list(ref) for ref in refs]
        self.assertEqual(ec.roster_for(r)[0],[("boss",(1,15))])

    def test_switch_and_ranged_role(self):
        _,r=run_at(2,7,"switch")
        roster,_=ec.roster_for(r)
        half=(len(roster)+1)//2
        self.assertTrue(all(not ec.pve.normal_enemies.PROFILES[k].projectile for _,k in roster[:half]))
        self.assertTrue(all(ec.pve.normal_enemies.PROFILES[k].projectile for _,k in roster[half:]))

    def test_first_rewards_and_repeat_do_not_reset(self):
        l,r=run_at()
        first,boss=es.complete_wave(l,r,2,{"kills":3})
        self.assertTrue(first); self.assertFalse(boss)
        self.assertEqual(r["stats"]["kills"],3)
        es.record(l,r,"abandoned")
        r=es.begin(l,1,0,0,"standard",2,0,"x")
        self.assertFalse(es.complete_wave(l,r,2,{})[0])

    def test_bank_once_and_shared_rolling_budget(self):
        l,r=run_at(10)
        es.complete_wave(l,r,5,{})
        r["credits"],r["cores"]=200000,30
        self.assertEqual(es.bank(l,r,100000,.15),(100000,12))
        with self.assertRaises(ValueError): es.bank(l,r,100000)
        r["next_wave"]=20
        es.complete_wave(l,r,5,{})
        self.assertEqual(es.bank(l,r,100001),(0,0))
        r["next_wave"]=30
        es.complete_wave(l,r,5,{})
        self.assertGreater(es.bank(l,r,186401)[0],0)

    def test_clock_rollback_cannot_refill_budget(self):
        l,r=run_at(10)
        es.complete_wave(l,r,1,{})
        r["credits"],r["cores"]=100000,12
        es.bank(l,r,200000)
        r["next_wave"]=20
        es.complete_wave(l,r,1,{})
        self.assertEqual(es.bank(l,r,1),(0,0))
        self.assertEqual(l["clock"],200000)

    def test_depth_curve_and_five_wave_sections(self):
        # Full sections in S15. The first reward and the ten-wave core
        # rate at the W200 / W205 transition must remain predictable.
        for end,expected in ((10,(4620,1)),(20,(5544,1)),(30,(6468,1)),
                             (40,(6796,1)),(50,(7124,2)),
                             (100,(8778,2)),(200,(9702,2)),(205,(4874,1)),
                             (210,(4897,1)),(500,(6237,1)),(1000,(6237,1))):
            with self.subTest(wave=end):
                start = end - (9 if end <= 200 else 4)
                l,r = run_at(start,15)
                for w in range(start,end+1):
                    first,boss = es.complete_wave(l,r,500,{})
                    self.assertTrue(first)
                    self.assertEqual(boss,w==end)
                self.assertEqual(es.bank(l,r,100000),expected)
                self.assertEqual(r["stats"]["jewels"],end-start+1)
                self.assertFalse(r["last_payout"]["limited"])
        self.assertEqual(es.checkpoint_factor_milli(10**8),2700)

    def test_bonus_is_additive_after_normalization_and_rounds_once(self):
        self.assertEqual(es.checkpoint_rewards(100,4620,1,.15,"standard"),(10094,2))
        self.assertEqual(es.checkpoint_rewards(100,4620,1,.50,"storm"),(10972,2))
        self.assertEqual(es.checkpoint_rewards(205,2970,1,.15,"boss"),(6092,1))
        self.assertEqual(es.checkpoint_rewards(10,560,1,0,"standard"),(560,1))

    def test_deep_budget_is_shared_with_restarts_and_does_not_unlock_early_farming(self):
        l,r=run_at(100,15)
        l["awards"]=[[100000,100000,12]]
        es.complete_wave(l,r,1,{})
        self.assertEqual(es.bank(l,r,100010),(0,2))
        self.assertTrue(r["last_payout"]["limited"])
        self.assertEqual(r["stats"]["capped_credits"],3135)
        self.assertEqual(r["stats"]["capped_cores"],0)
        es.record(l,r,"extracted")
        l=es.clean(l)
        r=es.begin(l,7,1,1,"storm",15,1,"other")
        r["next_wave"]=10
        es.complete_wave(l,r,1,{})
        self.assertEqual(es.bank(l,r,100020,.15),(0,0))
        r["next_wave"]=500
        es.complete_wave(l,r,1,{})
        r["credits"],r["cores"]=200000,30
        self.assertEqual(es.bank(l,r,100030),(50000,10))
        self.assertEqual(es.payout_limits(1000),(150000,24))
        r["next_wave"]=505
        es.complete_wave(l,r,1,{})
        self.assertEqual(es.bank(l,r,100040),(0,0))
        r["next_wave"]=510
        es.complete_wave(l,r,1,{})
        self.assertEqual(es.bank(l,r,100030+es.WINDOW),(2194,1))

    def test_continuing_beats_restart_farming_at_measured_s15_pace(self):
        # Seed 1901: 6,999.61 active seconds cover W1-100 or 13 complete
        # W1-10 sections. Even with zero restart overhead the latter pays less.
        def earned(runs, length):
            ledger=es.empty()
            ledger["highest_wave"]=100
            for i in range(runs):
                run=es.begin(ledger,15,0,0,"standard",15,0,"comparison")
                for w in range(1,length+1):
                    run["at_checkpoint"]=False
                    first,boss=es.complete_wave(ledger,run,0,{})
                    self.assertFalse(first)
                    if boss:
                        es.bank(ledger,run,100000+i*600+w)
                es.record(ledger,run,"extracted")
            return tuple(sum(a[k] for a in ledger["awards"]) for k in (1,2))

        restart=earned(13,10)
        continued=earned(1,100)
        self.assertEqual(restart,(60060,12))
        self.assertEqual(continued,(71132,16))
        self.assertTrue(all(c > r for c,r in zip(continued,restart)))

    def test_pending_old_section_and_settlement_survive_reload(self):
        l,r=run_at(100,7)
        r["credits"]=9*190
        l=es.clean(l)
        r=l["pending"]
        es.complete_wave(l,r,10,{})
        self.assertEqual(es.bank(l,r,100000),(5054,2))
        l=es.clean(l)
        with self.assertRaises(ValueError):
            es.bank(l,l["pending"],100001)
        self.assertEqual(l["awards"],[[100000,5054,2]])
        self.assertEqual(l["pending"]["stats"]["jewels"],1)

    def test_supply_cooldown_and_record(self):
        l,r=run_at(10)
        es.complete_wave(l,r,1,{})
        es.use_supply(r,"repair")
        self.assertFalse(es.supply_available(r,"repair"))
        r["checkpoint"]+=2
        self.assertTrue(es.supply_available(r,"repair"))
        es.record(l,r,"extracted")
        self.assertIsNone(l["pending"])
        self.assertEqual(next(iter(l["records"].values()))["wave"],10)

    def test_milestone_categories_and_once(self):
        m=ms.MilestoneSystem()
        m.record("endless_wave",25)
        self.assertEqual(len(ms.CATEGORIES),6)
        self.assertTrue(m.claimable("endless_25"))
        self.assertEqual(m.claim("endless_25")["quantum"],2)
        self.assertIsNone(m.claim("endless_25"))
        m2=ms.MilestoneSystem(); m2.restore(m.serialize())
        self.assertTrue(m2.is_claimed("endless_25"))


class CombatTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ,{"CS_DATA_DIR":self.tmp.name})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.addCleanup(self.tmp.cleanup)

    def combat(self,wave=1,risk="standard"):
        _,r=run_at(wave,7,risk)
        c=PvECombat(is_idle=False,campaign_id=7,stage_id=3)
        d=ec.Director(r); d.start(c); d.remember_resources(c)
        return c,d

    def test_real_spawn_and_attack_gate(self):
        c,d=self.combat()
        with patch.object(ec.pve.SFX,"play"):
            for _ in range(150): c.update(1/30,(100.,270.),[(155.,270.)])
        self.assertGreater(d.index,0)
        self.assertTrue(c.expedition_mode)
        self.assertEqual(c.credits,0)
        self.assertEqual(c.data_cores_earned,0)
        d.stop(c)
        self.assertFalse(hasattr(c,"endless_director"))

    def test_boss_is_real_two_phase_and_scaled(self):
        c,d=self.combat(10)
        with patch.object(ec.pve.SFX,"play"):
            c.update(1/30,(100.,270.),[(155.,270.)])
        self.assertTrue(c.enemies[0].is_boss)
        self.assertGreater(c.enemies[0].max_hp,0)
        self.assertEqual(d.index,1)
        d.stop(c)

    def test_old_checkpoint_resumes_with_same_hull_fraction(self):
        import json
        from skilltree_v2.arsenal import Loadout
        from pve_system import PvECombat
        gear = Loadout(hull=12, hull_module=27, player=60, cannon=15, hangar=15)
        c = PvECombat(False)
        c.enable_arsenal({}, gear, captain_hull_factor=1.12)
        c.shield_guard_cd = 3.5
        snapshot = ec.capture(c, "old")
        snapshot.pop("max_player_hp")
        snapshot["combat"]["player_hp"] = 55781899.264 * .43
        ec.restore(c, json.loads(json.dumps(snapshot)), "old")
        self.assertAlmostEqual(c.player_hp/c.max_player_hp, .43)
        self.assertEqual(c.shield_guard_cd, 3.5)
        fresh = ec.capture(c, "old")
        ec.restore(c, fresh, "old")
        self.assertAlmostEqual(c.player_hp/c.max_player_hp, .43)
        fresh["max_player_hp"] = 0
        with self.assertRaises(ValueError):
            ec.restore(c, fresh, "old")
        self.assertAlmostEqual(c.player_hp/c.max_player_hp, .43)

    def test_checkpoint_roundtrip_preserves_cooldowns(self):
        c,d=self.combat()
        d.stop(c)
        c.player_hp*=.7; c.auto_fire_timer=.42; c.shield_guard_cd=7
        snap=ec.capture(c,"x")
        other=PvECombat(is_idle=False,campaign_id=7,stage_id=3)
        ec.restore(other,snap,"x")
        self.assertEqual(other.player_hp,c.player_hp)
        self.assertEqual(other.auto_fire_timer,.42)
        self.assertEqual(other.shield_guard_cd,7)
        with self.assertRaises(ValueError): ec.restore(other,snap,"different")

    def test_profile_save_roundtrip_and_isolation(self):
        from pathlib import Path
        a=FortressModules(save_path=Path(self.tmp.name)/"a.json")
        b=FortressModules(save_path=Path(self.tmp.name)/"b.json")
        es.begin(a.endless,1,0,0,"standard",2,0,"sig")
        self.assertTrue(a.save())
        self.assertTrue(b.save())
        aa=FortressModules(save_path=Path(self.tmp.name)/"a.json")
        bb=FortressModules(save_path=Path(self.tmp.name)/"b.json")
        aa.load(); bb.load()
        self.assertIsNotNone(aa.endless["pending"])
        self.assertIsNone(bb.endless["pending"])




class InterfaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import pygame
        import main
        cls.tmp=tempfile.TemporaryDirectory()
        cls.env=patch.dict(os.environ,{"CS_DATA_DIR":cls.tmp.name})
        cls.env.start()
        pygame.init(); pygame.display.set_mode((960,540))
        cls.game=main.Game()

    @classmethod
    def tearDownClass(cls):
        cls.env.stop(); cls.tmp.cleanup()

    def setUp(self):
        from rpg_progression import PlayerProgress
        g=self.game
        g.modules=FortressModules(persistence_enabled=False)
        g.modules.highest_campaign=2
        g.modules.completed_stages=[(1,15)]
        g.rpg=PlayerProgress()
        g.milestones=ms.MilestoneSystem()
        g._endless_active=False
        g.state=g.MODES

    def test_setup_resume_and_safe_extract(self):
        g=self.game
        g._fire("mode_endless")
        self.assertEqual(g.state,g.ENDLESS_SETUP)
        g._fire("end_start")
        self.assertEqual(g.state,g.PLAYING)
        self.assertIsNotNone(g.modules.endless["pending"]["snapshot"])
        # Exercise the actual wave completion path, including atomic reward.
        g.pve.stage_cleared=True
        g._endless_advance(2.)
        self.assertEqual(g.rpg.quantum,1)
        self.assertEqual(g.modules.endless["pending"]["next_wave"],2)
        g.state=g.PAUSED; g._fire("pau_giveup")
        self.assertEqual(g.state,g.ENDLESS_SETUP)
        g._fire("end_resume")
        self.assertEqual(g.state,g.PLAYING)
        self.assertEqual(g.rpg.quantum,1)

    def test_failed_write_rolls_back_first_reward(self):
        g=self.game
        g._fire("mode_endless"); g._fire("end_start")
        g.pve.stage_cleared=True
        with patch.object(g,"_save_modules",return_value=False):
            g._endless_advance(1.)
        self.assertEqual(g.rpg.quantum,0)
        self.assertEqual(g.modules.endless["highest_wave"],0)
        self.assertEqual(g.modules.endless["pending"]["next_wave"],1)
        g._endless_advance(1.)
        self.assertEqual(g.rpg.quantum,1)

    def test_late_checkpoint_wallet_retry_and_limit_display(self):
        import pygame
        import endless_ui
        import time
        g=self.game
        g._fire("mode_endless"); g._fire("end_start")
        ledger=g.modules.endless
        ledger["awards"]=[[int(time.time()),99900,15]]
        ledger["highest_wave"]=100
        ledger["pending"].update(next_wave=100,checkpoint=9,credits=360)
        before=g.modules.credits,g.modules.data_cores
        g.pve.stage_cleared=True
        with patch.object(g,"_save_modules",return_value=False):
            g._endless_advance(1.)
        self.assertEqual((g.modules.credits,g.modules.data_cores),before)
        self.assertEqual(len(g.modules.endless["awards"]),1)
        g._endless_advance(1.)
        self.assertEqual(g.state,g.ENDLESS_CHECKPOINT)
        self.assertEqual((g.modules.credits,g.modules.data_cores),(before[0]+100,before[1]+1))
        self.assertEqual(g.rpg.quantum,0)
        with patch.object(endless_ui.ui,"text",wraps=endless_ui.ui.text) as labels:
            g.draw_endless(pygame.Surface((960,540)))
        self.assertTrue(any("+100 Credits · +1 DC · 24-h-Limit" in str(call) for call in labels.call_args_list))
        g._fire("end_extract")

    def test_checkpoint_bank_supply_and_extract(self):
        g=self.game
        g._fire("mode_endless"); g._fire("end_start")
        run=g.modules.endless["pending"]
        run["next_wave"]=10
        g.pve.stage_cleared=True
        g._endless_advance(1.)
        self.assertEqual(g.state,g.ENDLESS_CHECKPOINT)
        self.assertGreater(g.modules.credits,0)
        self.assertEqual(g.modules.data_cores,1)
        before=g.modules.credits
        g._fire("end_extract")
        self.assertEqual(g.state,g.ENDLESS_RESULT)
        self.assertIsNone(g.modules.endless["pending"])
        self.assertEqual(g.modules.credits,before)

    def test_six_tabs_render_and_claim_once(self):
        import pygame
        g=self.game
        g.state=g.MILESTONES
        g.milestones.record("endless_wave",25)
        for i in range(6):
            g._fire(f"ms_tab_{i}")
            g.draw_milestones()
            self.assertIn(f"ms_tab_{i}",g._ui)
        g._fire("ms_tab_1")
        g._fire("ms_claim_endless_25")
        q=g.rpg.quantum
        g._fire("ms_claim_endless_25")
        self.assertEqual(g.rpg.quantum,q)


if __name__=="__main__": unittest.main()
