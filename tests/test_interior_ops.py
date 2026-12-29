"""INT-14/15: shared expeditions, crew, persistence and actual room entry."""
import os
import tempfile
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import expedition_system as exp
import interior_crew as crew
import fortress_room_system as rooms
from module_system import FortressModules
from summon_system import SummonSystem
import pve_system as pve
from tests.test_arsenal_v2 import enemy


def make_run(rank=4, contract=0, crew_nav=False):
    ledger = exp.empty()
    plan = exp.begin(ledger, 3, 0, rank, contract, 5, 800)
    return ledger, exp.ExpeditionRun(plan, plan["base"], 1., crew_nav)


def complete(run, index=0):
    route = run.start_node(index)
    if route.kind == "Bergung":
        run.mark(0)
        run.mark(1)
    elif route.kind == "Vermessung":
        run.mark(0)
        run.advance(3., SimpleNamespace(enemies=[], stage_cleared=True))
    else:
        run.advance(1.5, SimpleNamespace(enemies=[], stage_cleared=True))
    run.finish_node(SimpleNamespace(stage_cleared=True, is_defeated=False))


class ExpeditionRules(unittest.TestCase):
    def test_reward_base_uses_calibrated_sector_reference(self):
        for sector in range(1,16):
            self.assertEqual(exp.reward_base(sector),max(1,3*pve.idle_nominal_reward(5,12,sector)))

    def test_ranks_and_contracts(self):
        for rank, count, limit in ((1,2,2),(2,3,3),(3,4,3),(4,4,3)):
            ledger, run = make_run(rank)
            self.assertEqual(len(run.options()), count)
            self.assertEqual(run.limit, limit)
            if rank < 4:
                with self.assertRaises(ValueError):
                    exp.begin(exp.empty(), 1, 0, rank, 1, 1, 1)
        _, a = make_run(4, 0)
        _, b = make_run(4, 1)
        self.assertEqual((a.options()[0].kind, b.options()[0].kind), ("Bergung","Vermessung"))

    def test_route_seed_replay_and_navigation_once(self):
        _, a = make_run(2, crew_nav=True)
        _, b = make_run(2, crew_nav=True)
        self.assertEqual(a.options(), b.options())
        complete(a, 4)
        self.assertNotIn(4, [r.index for r in a.options()])
        self.assertIn(4, [r.index for r in b.options()])
        self.assertEqual(len(a.options()), 3)

    def test_navigation_officer_adds_one_safe_alternative(self):
        ledger, original=make_run(2, crew_nav=True)
        officer=exp.ExpeditionRun(ledger["pending"],800,1.,True,True)
        self.assertNotIn(5,[r.index for r in original.options()])
        self.assertEqual(next(r.risk for r in officer.options() if r.index==5),0)
        complete(officer,5)
        self.assertNotIn(4,[r.index for r in officer.options()])
        self.assertNotIn(5,[r.index for r in officer.options()])
        resumed=exp.ExpeditionRun(ledger["pending"],800,1.,True,True)
        resumed.restore_routes([5])
        self.assertEqual(resumed.reward(),officer.reward())

    def test_preview_pool_matches_spawned_families(self):
        for sector in (1,5,10,15):
            c=pve.PvECombat(is_idle=False,campaign_id=sector,stage_id=4,ship_level=12)
            allowed={key for key,_ in pve.normal_spawn_pool(sector,4,12)}
            self.assertTrue(1<=len(allowed)<=2)
            for _ in range(5):
                c._spawn_single_enemy()
                self.assertIn(c.enemies[-1].enemy_type,allowed)

    def test_objectives_and_guarded_finish(self):
        _, run = make_run(1)
        route = run.start_node(0)
        with self.assertRaises(ValueError):
            run.finish_node(SimpleNamespace(stage_cleared=False, is_defeated=False))
        if route.kind == "Bergung":
            run.mark(0); run.mark(0)
            self.assertFalse(run.objective_done())
            run.mark(1)
        else:
            run.mark(0)
            run.advance(1., SimpleNamespace(enemies=[], stage_cleared=True))
            self.assertFalse(run.objective_done())
            run.mark(0)
            run.advance(9., SimpleNamespace(enemies=[], stage_cleared=True))
            run.mark(0)
            run.advance(2., SimpleNamespace(enemies=[], stage_cleared=True))
        self.assertTrue(run.objective_done())
        with self.assertRaises(ValueError):
            run.finish_node(SimpleNamespace(stage_cleared=False, is_defeated=False))
        with self.assertRaises(ValueError):
            run.finish_node(SimpleNamespace(stage_cleared=True, is_defeated=True))
        run.finish_node(SimpleNamespace(stage_cleared=True, is_defeated=False))

    def test_anomaly_extra_group_only_once(self):
        _, run = make_run(2)
        run.start_node(2)
        e = SimpleNamespace(hp=100)
        c = SimpleNamespace(enemies=[e], stage_cleared=False, spawn_queue=0, spawn_timer=0)
        run.advance(1.4,c)
        self.assertIsNone(run.anomaly_target)
        run.advance(.1,c)
        self.assertIs(run.anomaly_target,e)
        run.advance(8,c)
        self.assertEqual(c.spawn_queue,2)
        run.advance(20,c)
        self.assertEqual(c.spawn_queue,2)
        self.assertTrue(run.objective_done())

    def test_anomaly_killed_before_deadline(self):
        _, run = make_run(2)
        run.start_node(2)
        e=SimpleNamespace(hp=100)
        c=SimpleNamespace(enemies=[e], stage_cleared=False,spawn_queue=0)
        run.advance(1.5,c)
        e.hp=0
        run.advance(.1,c)
        self.assertTrue(run.objective_done())
        self.assertEqual(c.spawn_queue,0)

    def test_atomic_settlement_and_first_sector_core(self):
        ledger, run=make_run(2)
        complete(run,2); complete(run,0); complete(run,1)
        self.assertEqual(exp.settle(ledger,run), (3000,1))
        self.assertEqual(exp.settle(ledger,run), (0,0))
        plan=exp.begin(ledger,3,1,2,0,5,800)
        again=exp.ExpeditionRun(plan,800,1)
        complete(again,2)
        self.assertEqual(exp.settle(ledger,again)[1],0)
        self.assertEqual(ledger["cores"],["3"])

    def test_unmatched_plan_cannot_pay(self):
        ledger,run=make_run(1)
        complete(run)
        ledger["pending"]["sector"]=4
        with self.assertRaises(ValueError):
            exp.settle(ledger,run)

    def test_rng_isolation_and_save_validation(self):
        import random
        _,a=make_run(1); _,b=make_run(1)
        a.start_node(0); b.start_node(0)
        state=random.getstate()
        self.assertEqual(a.random_call(random.random),b.random_call(random.random))
        self.assertEqual(state,random.getstate())
        with self.assertRaises(ValueError):
            exp.clean({"pending":{"sector":16}})
        self.assertEqual(exp.clean(None),exp.empty())


class CrewRules(unittest.TestCase):
    def test_roles_and_capacity(self):
        levels={"navigation_center":1,"production":1,"command":1}
        self.assertEqual(crew.validate([{"role":"navigation","officer":"lyra"}],
            1,{"lyra":1},levels)[0]["officer"],"lyra")
        with self.assertRaises(ValueError):
            crew.clean([{"role":"navigation","officer":"lyra"},
                        {"role":"command","officer":"lyra"}],2)
        self.assertEqual(crew.available_roles(0,levels),())
        self.assertEqual(crew.available_roles(1,levels),("navigation","maintenance"))
        self.assertEqual(len(crew.available_roles(2,levels)),4)
        with self.assertRaises(ValueError):
            crew.validate([{"role":"command","officer":"lyra"}],1,{"lyra":1},levels)
        with self.assertRaises(ValueError):
            crew.validate([{"role":"fleet","officer":"nova"}],2,{},levels)
        with self.assertRaises(ValueError):
            crew.clean([{"role":"fleet"},{"role":"fleet"}],2)

    def test_officer_effects_and_regular_limits(self):
        regular=crew.CrewRuntime([{"role":"maintenance"},{"role":"command"}],2)
        officer=crew.CrewRuntime([{"role":"maintenance","officer":"ingenieur"},
                                  {"role":"command","officer":"lyra"}],2)
        self.assertFalse(regular.should_repair(450,1000))
        self.assertTrue(officer.should_repair(450,1000))
        self.assertEqual((regular.repair_fraction,officer.repair_fraction),(.18,.35))
        self.assertEqual((regular.command_bonus,officer.command_bonus),(8,30))
        officer.repaired_cell()
        self.assertFalse(officer.should_repair(10,1000))

    def test_nova_only_direct_boss_and_cap(self):
        c=pve.PvECombat(is_idle=False)
        boss=enemy(boss=True,hp=10000)
        normal=enemy(hp=10000)
        c.configure_interior_crew([{"role":"fleet","officer":"nova"}],2)
        self.assertEqual(c._apply_enemy_damage(normal,100,"drone"),100)
        self.assertEqual(c._apply_enemy_damage(boss,100,"cannon"),100)
        self.assertEqual(c._apply_enemy_damage(boss,100,"drone"),200)
        for _ in range(50):
            c._apply_enemy_damage(boss,100,"drone")
        self.assertEqual(c.crew_room.nova_used,2000)
        c.crew_room.advance(21)
        self.assertEqual(c._apply_enemy_damage(boss,100,"drone"),100)

    def test_lyra_extends_only_first_valid_offensive_command(self):
        c=pve.PvECombat(is_idle=False)
        c.configure_interior_command(5,["focus","total","bastion"])
        c.configure_interior_crew([{"role":"command","officer":"lyra"}],2)
        self.assertEqual(c.command_room.points,80)
        self.assertFalse(c.activate_interior_command("total"))
        self.assertEqual(c.command_room.active["total"].until,11)
        c.crew_room.enhance_command(c.command_room,"total")
        self.assertEqual(c.command_room.active["total"].until,11)
        self.assertEqual(c.crew_room.metrics["lyra_extended"],1)

    def test_lyra_extends_counter_but_not_defensive_commands(self):
        from interior_command import Active
        runtime=crew.CrewRuntime([{"role":"command","officer":"lyra"}],2)
        commands=SimpleNamespace(active={"decoy":Active("decoy",5.),"counter":Active("counter",6.)})
        runtime.enhance_command(commands,"decoy")
        self.assertFalse(runtime.lyra_used)
        runtime.enhance_command(commands,"counter")
        self.assertEqual(commands.active["counter"].until,9.)

    def test_nova_module_bonus_is_unique_and_bounded(self):
        c=pve.PvECombat(is_idle=False)
        boss=enemy(boss=True,hp=10000)
        module=SimpleNamespace(component_id="a",hp=1000,max_hp=1000,dr=0,
                               attackable=True,destroyed=False)
        c.configure_interior_crew([{"role":"fleet","officer":"nova"}],2)
        self.assertEqual(c._apply_enemy_damage(boss,100,"drone",module=module),400)
        self.assertEqual(c._apply_enemy_damage(boss,100,"drone",module=module),200)
        self.assertEqual(len(c.crew_room.nova_modules),1)

    def test_repair_uses_real_callback_once(self):
        c=pve.PvECombat(is_idle=False)
        c.configure_interior_crew([{"role":"maintenance","officer":"ingenieur"}],1)
        c.max_player_hp=1000
        c.player_hp=400
        c.repair_uses_left=2
        fractions=[]
        self.assertTrue(c.try_crew_repair(lambda f: fractions.append(f) or False))
        self.assertFalse(c.try_crew_repair(lambda f: True))
        self.assertEqual(fractions,[])
        self.assertEqual(c.player_hp,750)
        self.assertEqual(c.repair_uses_left,2)

    def test_officer_is_exclusive_and_failed_save_rolls_back(self):
        m=FortressModules(persistence_enabled=False)
        m.fortress_rooms.update(crew_quarters=2,command=1)
        s=SummonSystem()
        s.v2.stars["lyra"]=0
        s.equip(1,"lyra")
        assignment=[{"role":"command","officer":"lyra"}]
        with patch.object(m,"save",return_value=False):
            with self.assertRaises(OSError):
                m.configure_interior_crew(assignment,s)
        self.assertEqual(s.equipped[1],"lyra")
        self.assertEqual(m.interior_crew,[])
        m.configure_interior_crew(assignment,s)
        self.assertIsNone(s.equipped[1])
        with self.assertRaises(ValueError):
            s.equip(1,"lyra")
        m.configure_interior_crew([],s)
        with self.assertRaises(ValueError):
            s.equip(0,"lyra")
        s.equip(1,"lyra")


class OpsPersistence(unittest.TestCase):
    def test_independent_save_and_pending_recovery(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"slot.json"
            m=FortressModules(save_path=path)
            m.cosmetic_hull=12
            m.highest_campaign=5
            m.fortress_rooms.update(navigation_center=4,crew_quarters=2,command=1)
            m.credits=500000; m.data_cores=200
            s=SummonSystem(); s.v2.stars["lyra"]=0; s.equip(1,"lyra")
            m.configure_interior_crew([{"role":"command","officer":"lyra"}],s)
            plan=m.expedition_begin(3,1)
            restored=FortressModules(save_path=path)
            self.assertEqual(restored.interior_expeditions["pending"],plan)
            self.assertEqual(restored.interior_crew,m.interior_crew)
            other=FortressModules(save_path=Path(d)/"other.json")
            self.assertIsNone(other.interior_expeditions["pending"])
            self.assertEqual(other.interior_crew,[])
            run=exp.ExpeditionRun(plan,plan["base"],1.)
            complete(run,2)
            before=(restored.credits,restored.data_cores)
            with patch.object(restored,"save",return_value=False):
                with self.assertRaises(OSError):
                    restored.expedition_finish(run)
            self.assertEqual((restored.credits,restored.data_cores),before)
            self.assertIsNotNone(restored.interior_expeditions["pending"])
            payout=restored.expedition_finish(run)
            self.assertEqual(payout[1],1)
            self.assertEqual(restored.expedition_finish(run),(0,0))
            self.assertEqual(FortressModules(save_path=path).data_cores,before[1]+1)

    def test_room_prices_and_hull_gates(self):
        for key in ("navigation_center","crew_quarters"):
            level=0
            while (quote:=rooms.next_rank(key,level)) is not None:
                self.assertGreaterEqual(quote["hull"],rooms.INTERIOR_HULL_UNLOCKS[key])
                level+=1
            self.assertEqual(level,len(rooms.ROOMS[key]["ranks"]))

    def test_expedition_kills_do_not_grant_campaign_rewards(self):
        c=pve.PvECombat(is_idle=False)
        c.expedition_mode=True
        e=enemy()
        c._grant_kill_rewards(e)
        self.assertEqual((c.credits,c.data_cores_earned),(0,0))


class OpsCheckpoints(unittest.TestCase):
    def test_roundtrip_preserves_resources_and_consumed_officers(self):
        import json
        import expedition_checkpoint as cp
        def create():
            c=pve.PvECombat(is_idle=False)
            c.configure_interior_command(5,["focus","total","bastion"])
            c.configure_interior_energy(2,3,{"defense":["kinetic","beam"]})
            c.configure_interior_crew([{"role":"command","officer":"lyra"},
                                       {"role":"maintenance","officer":"ingenieur"}],2)
            return c
        a=create()
        a.player_hp=123.
        a.shield_guard_cd=7.
        a.champ_cd=[9.,2.]
        a.crew_room.repaired=True
        a.activate_interior_command("total")
        a.energy_activate("kinetic")
        saved=json.loads(json.dumps(cp.capture(a,"same"),allow_nan=False))
        b=create()
        cp.restore(b,saved,"same")
        self.assertEqual((b.player_hp,b.shield_guard_cd,b.champ_cd),(123.,7.,[9.,2.]))
        self.assertTrue(b.crew_room.repaired)
        self.assertTrue(b.crew_room.lyra_used)
        self.assertEqual(b.command_room.points,a.command_room.points)
        self.assertEqual(b.command_room.active["total"].until,a.command_room.active["total"].until)
        self.assertEqual(b.energy_room.charges,a.energy_room.charges)
        with self.assertRaises(ValueError):
            cp.restore(b,saved,"changed")
        self.assertEqual(b.player_hp,123.)
        invalid=dict(saved, combat={"player_hp": 1}, runtimes=[])
        with self.assertRaises(ValueError):
            cp.restore(b,invalid,"same")
        self.assertEqual(b.player_hp,123.)

    def test_saved_route_history_and_checkpoint_rollback(self):
        m=FortressModules(persistence_enabled=False)
        m.cosmetic_hull=12; m.highest_campaign=5
        m.fortress_rooms["navigation_center"]=4
        plan=m.expedition_begin(3)
        run=exp.ExpeditionRun(plan,plan["base"],1.)
        complete(run,2)
        with patch.object(m,"save",return_value=False):
            with self.assertRaises(OSError):
                m.expedition_checkpoint(run,{"signature":"x"})
        self.assertIsNone(m.interior_expeditions["checkpoint"])
        m.expedition_checkpoint(run,{"signature":"x"})
        other=exp.ExpeditionRun(plan,plan["base"],1.)
        other.restore_routes(m.interior_expeditions["checkpoint"]["routes"])
        self.assertEqual(other.reward(),run.reward())
        self.assertEqual(len(other.completed),1)
        m.expedition_finish()
        self.assertIsNone(m.interior_expeditions["checkpoint"])


class OpsInterface(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import pygame
        pygame.init()
        pygame.display.set_mode((960,540))
        import main
        cls.main=main
        cls.game=main.Game()

    def setUp(self):
        g=self.game
        g.modules=FortressModules(persistence_enabled=False)
        g.modules.cosmetic_hull=12
        g.modules.highest_campaign=5
        g.modules.credits=1000000; g.modules.data_cores=1000
        g.modules.fortress_rooms.update(navigation_center=4,crew_quarters=2,production=1,command=1)
        g.summon=SummonSystem()
        g.summon.owned={"lyra":1}
        g.skill_v2_profile=None
        g._fortress_nav_stack=["ship","junction"]
        g._expedition=None; g._ops_crew_draft=None; g._ops_role=None
        g.state=g.RESEARCH

    def test_room_layouts_and_crew_actions(self):
        import pygame, ui_kit
        g=self.game
        for size in ((960,540),(1280,720),(540,960)):
            pygame.display.set_mode(size); ui_kit.begin_frame()
            for room in ("navigation_center","crew_quarters"):
                g._fortress_nav_stack=["ship","junction",("room",room)]
                g.draw_fortress_rooms()
                self.assertIn("room_exit",g._ui)
                self.assertTrue(all(b.rect.w>0 and b.rect.h>0 for b in g._ui.values()))
        g._fire("ops_role_command"); g._fire("ops_assign"); g._fire("ops_officer")
        g._fire("ops_apply"); g._fire("ops_apply")
        self.assertEqual(g.modules.interior_crew,[{"role":"command","officer":"lyra"}])

    def test_real_start_and_return_without_campaign_progress(self):
        g=self.game
        g._fortress_nav_stack=["ship","junction",("room","navigation_center")]
        old=(g.modules.highest_campaign,g.modules.highest_stage,g.modules.credits)
        g._fire("ops_begin")
        g._fire("ops_route_0")
        self.assertEqual(g.state,g.PLAYING)
        self.assertTrue(g.pve.expedition_mode)
        self.assertGreater(g.pve.spawn_queue,0)
        self.assertEqual((g.modules.highest_campaign,g.modules.highest_stage,g.modules.credits),old)
        g.state=g.PAUSED
        g._fire("pau_giveup")
        self.assertEqual(g.state,g.RESEARCH)
        self.assertIsNone(g.modules.interior_expeditions["pending"])

    def test_discovery_log_pages_and_back(self):
        g=self.game
        g._ops_log_open=False
        g._fortress_nav_stack=["ship","junction",("room","navigation_center")]
        g.modules.interior_expeditions["discoveries"]=[f"{n}:Bergung" for n in range(1,9)]
        g._fire("ops_log")
        self.assertEqual(len(g._ops_discoveries()),8)
        g._fire("ops_log_next")
        self.assertEqual(g._ops_log_page,1)
        g._fire("room_exit")
        self.assertFalse(g._ops_log_open)
        self.assertEqual(g.selected_deck_id,"navigation_center")

    def test_waypoint_settles_bastion_before_checkpoint(self):
        g=self.game
        g._fortress_nav_stack=["ship","junction",("room","navigation_center")]
        g._fire("ops_begin"); g._fire("ops_route_0")
        run=g._expedition
        if run.current.kind=="Bergung":
            run.mark(0); run.mark(1)
        else:
            run.mark(0)
        g.pve.stage_cleared=True
        g.pve.player_hp=100.
        g.pve.command_room.debt=10.
        g._ops_advance(3.)
        self.assertEqual(g.pve.player_hp,90.)
        self.assertEqual(g.pve.command_room.debt,0.)
        self.assertEqual(len(run.completed),1)
        self.assertIsNotNone(g.modules.interior_expeditions["checkpoint"])

    def test_navigation_preview_uses_v2_combat_hull_level(self):
        g=self.game
        g._fortress_nav_stack=["ship","junction",("room","navigation_center")]
        g.modules.interior_crew=[{"role":"navigation","officer":"lyra"}]
        g.skill_v2_profile=SimpleNamespace(ranks={})
        g._fire("ops_begin")
        with patch("interior_ops_ui.normal_spawn_pool",wraps=pve.normal_spawn_pool) as pool:
            g.draw_fortress_rooms()
        self.assertEqual(pool.call_args.args[2],g.modules.ship_hull_level)

if __name__=="__main__":
    unittest.main()
