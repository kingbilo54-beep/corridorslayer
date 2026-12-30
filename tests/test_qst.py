import datetime
import unittest
from unittest.mock import patch
import quest_system as quests


class Quests(unittest.TestCase):
    def test_daily_rotation_and_clock_rollback(self):
        q = quests.QuestSystem()
        today = datetime.datetime.now() + datetime.timedelta(days=2)
        q.refresh(today)
        active = q.active_defs("daily")
        self.assertEqual(len(active), 4)
        self.assertTrue(all(x["metric"] in ("kills","stages","mission_clean") for x in active))
        q.record("stages", 10)
        before = q.serialize()
        q.refresh(today-datetime.timedelta(days=1))
        self.assertEqual(before, q.serialize())
        restored = quests.QuestSystem()
        restored.restore(before)
        self.assertEqual(active, restored.active_defs("daily"))
        self.assertEqual(restored.daily, q.daily)

    def test_legacy_rotation(self):
        q = quests.QuestSystem()
        old = quests.pick_pool(quests.rcfg.DAILY_POOL, 4, q.daily["period"])
        q.restore({"daily":dict(period=q.daily["period"], claimed=[old[0]["id"]])})
        self.assertEqual([x["id"] for x in q.active_defs("daily")], [x["id"] for x in old])
        self.assertIsNone(q.claim("daily", old[0]["id"]))

    def test_weekly_boundaries(self):
        q = quests.QuestSystem()
        sunday = datetime.datetime(2099, 1, 4)
        q.refresh(sunday)
        self.assertEqual(len(q.active_defs("weekly")),5)
        q.record("kills",300)
        q.record("stages",25)
        q.record("mission_clean",5)
        self.assertTrue(q.all_complete("weekly"))
        self.assertTrue(q.claim_bonus("weekly"))
        saved = q.serialize()
        clone = quests.QuestSystem()
        clone.restore(saved)
        self.assertFalse(clone.claim_bonus("weekly"))
        clone.refresh(sunday+datetime.timedelta(days=1))
        self.assertFalse(clone.all_complete("weekly"))

    def test_milestone_evidence(self):
        import milestone_system as ms
        from module_system import FortressModules
        from summon_system import SummonSystem
        m = ms.MilestoneSystem()
        modules = FortressModules(persistence_enabled=False)
        summon = SummonSystem()
        modules.completed_stages = [(1,1),(1,1)]
        modules.series["clears"]["0/0"] = 1
        m.sync_profile(modules,summon,None)
        self.assertEqual(m.progress["campaign_unique"],1)
        self.assertTrue(m.is_claimed("series_boss_rush_0_0"))
        self.assertIsNone(m.claim("series_boss_rush_0_0"))
        self.assertEqual(len(ms._BY_ID),len(ms.MILESTONES))
        self.assertFalse(m.claimable("research_first"))

    def test_masteries_unique_and_monotonic(self):
        import milestone_system as ms
        from module_system import FortressModules
        from summon_system import SummonSystem
        m = ms.MilestoneSystem()
        modules = FortressModules(persistence_enabled=False)
        summon = SummonSystem()
        modules.series["clears"] = {"0/0":100,"0/1":2,"1/0":1}
        m.sync_profile(modules,summon,None)
        self.assertEqual(m.progress["rush_wins"],3)
        self.assertTrue(m.claim("mastery_rush"))
        other = ms.MilestoneSystem()
        other.restore(m.serialize())
        self.assertIsNone(other.claim("mastery_rush"))
        self.assertFalse(other.visible(ms._BY_ID["mastery_lab"]))

    def test_sector_goals(self):
        import milestone_system as ms
        from module_system import FortressModules
        from summon_system import SummonSystem
        m = ms.MilestoneSystem()
        modules = FortressModules(persistence_enabled=False)
        summon = SummonSystem()
        for sector, targets in enumerate(ms.SECTOR_TARGETS,1):
            key = f"sector_{sector}"
            modules.completed_stages = [(sector, targets[0])]*10
            m.sync_profile(modules, summon, None)
            self.assertEqual(m.progress[key],1)
            modules.completed_stages = [(sector,t) for t in targets]
            m.sync_profile(modules, summon, None)
            self.assertTrue(m.claim(key))
            self.assertIsNone(m.claim(key))
        self.assertEqual(len(ms.SECTOR_TARGETS),15)

    def test_claim_rollback(self):
        import main
        import milestone_system
        from module_system import FortressModules
        from rpg_progression import PlayerProgress
        from types import SimpleNamespace
        g = SimpleNamespace(quests=quests.QuestSystem(), milestones=milestone_system.MilestoneSystem(),
                            modules=FortressModules(persistence_enabled=False), rpg=PlayerProgress(),
                            show_message=lambda *args: None, _save_modules=lambda: False)
        g._apply_rewards = lambda *args: main.Game._apply_rewards(g,*args)
        g.milestones.record("upgrades",10)
        before = g.modules.credits, g.modules.data_cores
        claim = lambda: g.milestones.claim("upgrades_10")
        main.Game._claim_goal(g,claim,"TEST")
        self.assertEqual(before,(g.modules.credits,g.modules.data_cores))
        self.assertTrue(g.milestones.claimable("upgrades_10"))
        g._save_modules = lambda: True
        main.Game._claim_goal(g,claim,"TEST")
        self.assertIsNone(claim())

    def test_mode_credit_and_bounds(self):
        q = quests.QuestSystem()
        for mode in ("endless","expeditions","boss_rush","fortress_defense","anomalies"):
            q.record_mode(mode)
        for key in ("daily","weekly"):
            for item in q.active_defs(key):
                self.assertEqual(q.progress_of(key,item["id"]), min(item["goal"],5) if item["metric"]=="stages" else 0)
        self.assertRaises(ValueError,q.record_mode,"idle")
        for key,bonus in (("daily",quests.rcfg.DAILY_BONUS),("weekly",quests.rcfg.WEEKLY_BONUS)):
            rows = q.active_defs(key)
            self.assertLessEqual(sum(r["rewards"].get("credits",0) for r in rows)+bonus["credits"], 1000 if key=="daily" else 9000)

    def test_boss_rotation_requires_progress(self):
        from module_system import FortressModules
        modules = FortressModules(persistence_enabled=False)
        q = quests.QuestSystem()
        q.bind_progress(modules)
        self.assertFalse(any(row["metric"]=="boss_kills" for row in q.active_defs("daily")))
        modules.completed_stages = [(1,15)]
        q.bind_progress(modules)
        for day in range(1,30):
            q.refresh(datetime.datetime(2099, 3, day))
            if any(row["metric"]=="boss_kills" for row in q.active_defs("daily")):
                break
        else:
            self.fail("Bossrotation fehlt")
        clone = quests.QuestSystem()
        clone.restore(q.serialize())
        self.assertEqual(clone.active_defs("daily"),q.active_defs("daily"))

    def test_nexus_sp_from_real_profile(self):
        from skilltree_v2 import live_profile
        from module_system import FortressModules
        from summon_system import SummonSystem
        from milestone_system import MilestoneSystem
        profile = live_profile.load_state(live_profile.new_state("test"))
        milestones = MilestoneSystem()
        milestones.sync_profile(FortressModules(persistence_enabled=False),SummonSystem(),profile)
        self.assertEqual(milestones.progress["nexus"],0)
