"""Isolated BAL-06–08 virtual-day economy audit. No player saves are opened."""
import argparse
from collections import Counter
import contextlib
import datetime as dt
import json
import math
import os
from pathlib import Path
import random
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import fortress_room_system as rooms
import idle_economy
import module_system as ms
import pve_system as pve
import quest_system as qs
import rpg_config as cfg
from milestone_system import MILESTONES, MilestoneSystem
from rpg_progression import PlayerProgress
from skilltree_v2 import live_profile
from skilltree_v2.arsenal import Loadout
from summon_system import SummonSystem
from tools.audit_enemy_damage_balance import defend
from upgrade_unlocks import HULL_GATES

BASE_TIME = 1767571200.0  # 2026-01-05 UTC, Monday
DAY = 86400
DT = 1 / 30
ORIGINAL_MODULE_PRICE = ms.legacy_module_upgrade_cost
ORIGINAL_HULL_PRICE = ms.FortressModules.legacy_ship_upgrade_cost
# Prices in proposals are applied only inside this tool's temporary simulation.
PROPOSALS = {
    "current": {"hull": {}, "module": {}, "idle_scale": .20, "active_scale": 1.0,
                "quest_scale": 1.0, "repeat_scale": 1.0},
    "wall": {"hull": {}, "hull_prices": {3: 100000, 4: 120000, 5: 150000, 6: 190000,
              7: 240000, 8: 300000, 9: 380000, 10: 500000, 11: 800000, 12: 1200000}, "module": {},
              "idle_scale": .20, "active_scale": 1.0, "quest_scale": 1.0, "repeat_scale": 1.0},
    "late": {"hull": {}, "hull_prices": {11: 350000, 12: 900000}, "module": {},
             "idle_scale": .20, "active_scale": 1.0, "quest_scale": 1.0, "repeat_scale": 1.0},
    "balanced": {"hull": {}, "hull_prices": {2: 175, 3: 12000, 4: 15000, 5: 20000,
              6: 27000, 7: 36000, 8: 50000, 9: 70000, 10: 100000,
              11: 350000, 12: 900000}, "module": {2: 1.15, 3: 1.35, 4: 1.35, 5: 1.15},
              "idle_scale": .20, "active_scale": 1.0, "quest_scale": 1.0, "repeat_scale": .85},
    "trial": {"hull": {}, "hull_prices": {2: 175, 3: 2500, 4: 5000, 5: 9000,
              6: 16000, 7: 28000, 8: 48000, 9: 80000, 10: 130000,
              11: 300000, 12: 650000}, "module": {2: 1.2, 3: 1.5, 4: 1.5, 5: 1.25, 6: 1.1},
              "idle_scale": .20, "active_scale": 1.0, "quest_scale": 1.0, "repeat_scale": .60},
}


def load_cache(path):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}


class Simulation:
    def __init__(self, mode, minutes, seed, cache, max_days, proposal=None, menu_seconds=12,
                 stop_at_campaign=False):
        self.mode, self.minutes, self.seed = mode, minutes, seed
        self.rules = proposal or PROPOSALS[mode]
        self.cache, self.max_days = cache, max_days
        self.stop_at_campaign = stop_at_campaign
        self.m = ms.FortressModules(persistence_enabled=False)
        self.player = PlayerProgress()
        self.m.rpg_ref = SimpleNamespace(progress=self.player)
        self.skills = live_profile.service()
        self.profile = self.skills.new_profile("isolated-economy")
        self.v2state = {"stage_records": []}
        self.milestones, self.quests = MilestoneSystem(), qs.QuestSystem()
        self.summon = SummonSystem()
        self.idle = idle_economy.initial_state()
        self.now = BASE_TIME
        self.earned, self.spent = Counter(), Counter()
        self.phase_earned, self.phase_spent = {}, {}
        self.events, self.days, self.first = [], [], {}
        self.sector, self.stage, self.farm = 1, 1, None
        self.attempts = Counter()
        self.active_seconds = 0.
        self.pending = None
        self.pending_left = 0.
        self.menu_seconds = max(0., menu_seconds)
        self.menu_left = 0.
        self.menu_total = 0.
        self.losses = self.repeats = self.wins = self.fights = 0
        self.last_idle = None
        self.skill_priority = ["A1", "A2", "L1", "L3", "L2", "L7",
                               "A3", "A4", "A5", "A6", "A7", "A8", "A9", "A10"]

    def date(self):
        return dt.datetime.fromtimestamp(self.now, dt.timezone.utc)

    def phase(self):
        s = min(15, self.sector)
        return "NG+" if self.m.ng_plus else ("S1-3" if s <= 3 else "S4-6" if s <= 6 else "S7-10" if s <= 10 else "S11-15")

    def phase_add(self, table, key, amount):
        table.setdefault(self.phase(), Counter())[key] += amount

    def gain(self, source, credits=0, cores=0, quantum=0, xp=0):
        credits, cores, quantum, xp = map(int, (credits, cores, quantum, xp))
        if credits:
            self.m.credits += credits
            self.earned[source + ":credits"] += credits
            self.phase_add(self.phase_earned, source + ":credits", credits)
        if cores:
            self.m.data_cores += cores
            self.earned[source + ":cores"] += cores
            self.phase_add(self.phase_earned, source + ":cores", cores)
        if quantum:
            self.player.add_quantum(quantum)
            self.earned[source + ":quantum"] += quantum
            self.phase_add(self.phase_earned, source + ":quantum", quantum)
        if xp:
            ups, _ = self.player.add_xp(xp)
            self.earned[source + ":xp"] += xp
            self.m.data_cores += ups * cfg.LEVEL_REWARD_CORES
            self.earned["level:cores"] += ups * cfg.LEVEL_REWARD_CORES
            self.phase_add(self.phase_earned, "level:cores", ups * cfg.LEVEL_REWARD_CORES)

    def reward(self, source, reward):
        if reward:
            self.gain(source, round(reward.get("credits", 0) * self.rules["quest_scale"]),
                      reward.get("cores", 0), reward.get("quantum", 0), reward.get("xp", 0))

    def event(self, kind, key, level, price=0, cores=0):
        e = dict(day=round((self.now - BASE_TIME) / DAY, 4), minutes=round(self.active_seconds/60, 2),
                 sector=min(15,self.sector), stage=self.stage, kind=kind, key=key, level=level,
                 credits=price, cores=cores)
        self.events.append(e)
        if kind == "hull":
            self.first.setdefault("hull_"+str(level), e)
        elif kind == "module":
            self.first.setdefault(f"{key}_{level}", e)
        self.spent[kind+":credits"] += price
        self.spent[kind+":cores"] += cores
        self.phase_add(self.phase_spent, kind+":credits", price)
        self.phase_add(self.phase_spent, kind+":cores", cores)

    def shop(self):
        for _ in range(500):
            changed = False
            self.profile = self.skills.record_level(self.profile, self.player.level)
            self.milestones.set_level(self.player.level)
            for item in MILESTONES:
                rw = self.milestones.claim(item["id"])
                if rw:
                    self.reward("milestone", rw)
                    changed = True
            for scope in ("daily", "weekly"):
                for item in self.quests.active_defs(scope):
                    rw = self.quests.claim(scope, item["id"])
                    if rw:
                        self.reward(scope, rw)
                        changed = True
                rw = self.quests.claim_bonus(scope)
                if rw:
                    self.reward(scope+"_bonus", rw)
                    changed = True
            for sid in (self.skill_priority if self.skills.free_points(self.profile) else ()):
                q = self.skills.quote(self.profile, sid)
                if q.allowed:
                    self.profile = self.skills.buy(self.profile, sid)
                    changed = True
                    break
            ranks = dict(self.profile.ranks)
            if ranks.get("L7"):
                from skilltree_v2.logistics import LogisticsStats
                ls = LogisticsStats.resolve({k:v for k,v in ranks.items() if k.startswith("L")}, 0.)
                self.m.module_price_transform = ls.price
            else:
                self.m.module_price_transform = None
            target = self.m.ship_hull_level + 1
            q = self.m.upgrade_quote("ship")
            if q and q.ready:
                self.m.upgrade_ship()
                self.milestones.record("upgrades")
                self.event("hull","hull",target,q.credits,q.cores)
                continue
            # Buy required hull prerequisites first, then maintain a balanced
            # combat build. Save for the hull once its prerequisites are met.
            gate = HULL_GATES.get(target)
            needed = [(k,n) for k,n in (gate.modules if gate else ())
                      if self.m.get(k).level < n]
            ready_gate = bool(q and all(r.met for r in q.requirements
                                        if r.label not in ("Credits", "Data Cores")))
            if needed:
                order = [k for k,_ in needed]
            elif ready_gate:
                # Small useful purchases can continue while saving for a hull.
                order = ["kanonen","huelle","schild","antrieb","reaktor","hangar","radar","reparatur"]
            else:
                order = ["kanonen","huelle","schild","antrieb","reaktor","hangar","radar","reparatur"]
            for key in order:
                limit = dict(needed).get(key, max(2, self.m.ship_hull_level + (4 if ready_gate else 1)))
                if self.m.get(key).level >= limit:
                    continue
                q = self.m.upgrade_quote("module",key)
                if q and q.ready and (not ready_gate or needed or q.credits <= self.m.upgrade_quote("ship").credits * .05):
                    self.m.upgrade(key)
                    self.milestones.record("upgrades")
                    self.quests.record("module_upgrades")
                    self.event("module",key,q.target,q.credits,q.cores)
                    changed = True
                    break
            if not changed:
                return
        raise RuntimeError("shop loop")

    def idle_parameters(self):
        sector = max(1,min(15,self.m.highest_campaign))
        stage = self.m.highest_stage
        ng = cfg.ng_reward_mult(self.m.ng_plus)
        nominal = pve.idle_nominal_reward(stage,self.m.ship_level,sector)*ng
        cap = pve.stage_nominal_reward(stage,self.m.ship_level,sector)*ng
        power = min(cfg.IDLE_POWER_MAX_MULT, max(.1,1+self.player.stat_bonuses()["dmg_pct"])**cfg.IDLE_POWER_MULT_EXP)
        ranks = dict(self.profile.ranks)
        depth = max(0, min(6, self.skills.validate(self.profile)[1]-30))
        rate = 1 + .02*ranks.get("L3",0) + (.01*depth if ranks.get("L3") and ranks.get("L10") else 0)
        return nominal,power,0.,0.,cap,rate

    def idle_advance(self, start, end, source="offline"):
        nominal,power,ip,cp,cap,rate = self.idle_parameters()
        c,d = idle_economy.advance(self.idle,start,end,nominal,power,ip,cp,cap,
                                    credit_rate_multiplier=rate)
        self.gain(source,c,d)

    def battle(self, sector, stage, attempt):
        levels = {k:v.level for k,v in self.m.modules.items()}
        ranks = dict(self.profile.ranks)
        ng = self.m.ng_plus
        # Identical stage/seed schedule across compared economies.
        seed = self.seed*100000 + sector*1000 + stage*10 + attempt % 3
        repeat = (sector,stage) in self.m.completed_stages
        key_parts = ["v3",sector,stage,ng,repeat,self.m.ship_hull_level,self.player.level,
                     levels,ranks,seed,self.rules["active_scale"]]
        if self.rules["repeat_scale"] != 1.0:
            key_parts.append(self.rules["repeat_scale"])
        key = json.dumps(key_parts,sort_keys=True)
        if key in self.cache:
            return self.cache[key]
        random.seed(seed)
        repeat = (sector,stage) in self.m.completed_stages
        combat = pve.PvECombat(False,campaign_id=sector,stage_id=stage,
                    ship_level=self.m.ship_level,is_repeat=repeat,ng_plus=ng)
        load = Loadout(cannon=levels["kanonen"],drive=levels["antrieb"],hull=self.m.ship_hull_level,
            reactor=levels["reaktor"],player=self.player.level,hangar=levels["hangar"],
            shield=levels["schild"],hull_module=levels["huelle"],repair=levels["reparatur"],radar=levels["radar"],
            collection=self.summon.collection_mods().get("drone_dmg_pct",0))
        ars = {k:v for k,v in ranks.items() if k.startswith("A")}
        log = {k:v for k,v in ranks.items() if k.startswith("L")}
        combat.enable_arsenal(ars,load,logistics_ranks=log or None)
        combat.v2_radar_level = levels["radar"]
        combat.gear_mods = {
            "credit_pct": .04*(levels["radar"]-1),
            "core_chance": .02*(levels["radar"]-1),
            "crit_chance": .02*(levels["reaktor"]-1),
            "dr_pct": min(.45,.03*(levels["schild"]-1)),
            "drone_dmg_pct": .06*(levels["reaktor"]-1),
            "dmg_pct": .03*(self.m.ship_hull_level-1) + self.player.stat_bonuses()["dmg_pct"],
            "hp_pct": self.player.stat_bonuses()["hp_pct"],
        }
        loot = Counter()
        orig = combat._grant_kill_rewards
        def grant(enemy):
            before = combat.credits
            orig(enemy)
            if repeat and self.rules["repeat_scale"] != 1.0:
                combat.credits -= (combat.credits - before) - int((combat.credits - before) * self.rules["repeat_scale"])
            category = "boss" if enemy.is_boss else ("elite" if enemy.is_elite else "normal")
            loot[("repeat_" if repeat else "first_")+category] += combat.credits-before
        combat._grant_kill_rewards = grant
        for tick in range(round(600/DT)):
            if (combat.boss_ref and combat._in_player_range(combat.boss_ref)
                    and combat.overdrive_cd <= 0):
                combat.activate_overdrive()
            if combat.boss_ref and combat.shield_guard_cd <= 0:
                defend(combat,combat.boss_ref)
            elif combat.shield_guard_cd <= 0:
                for enemy in combat.enemies:
                    defend(combat,enemy)
                    if combat.shield_guard_cd > 0: break
            combat.update(DT,(120,270),[(150,270)])
            if combat.stage_cleared or combat.is_defeated:
                break
        result = dict(seconds=(tick+1)*DT,won=bool(combat.stage_cleared and not combat.is_defeated),
            credits=combat.credits,loot=dict(loot),cores=combat.data_cores_earned,
            kills=dict(combat.kill_stats),hp=round(combat.player_hp,1))
        self.cache[key] = result
        return result

    def settle(self, sector, stage, result):
        won = result["won"]
        self.fights += 1
        self.gain("active_drops", cores=result["cores"])
        self.quests.record("cores_earned",result["cores"])
        kills = result["kills"]
        for metric, stat in (("kills","normal"),("elite_kills","elite"),("boss_kills","boss")):
            self.quests.record(metric,kills[stat])
        self.milestones.record("kills",kills["normal"])
        self.milestones.record("boss_kills",kills["boss"])
        if won:
            repeat = (sector,stage) in self.m.completed_stages
            for key,value in result["loot"].items():
                self.gain("active_"+key,credits=value)
            assert sum(result["loot"].values()) == result["credits"]
            # Credits were already posted by gain() while recording their sources.
            self.m.complete_stage(sector,stage,0,persist=False)
            self.gain("mission",xp=cfg.campaign_xp(stage,repeat))
            self.milestones.record("stage_clears")
            self.quests.record_mission_clear()
            self.profile,self.v2state = live_profile.record_win(
                self.v2state,self.profile,self.player.level,sector,stage)
            if sector == 15 and stage == 15:
                self.m.ng_plus += 1
            self.wins += 1
            if repeat:
                self.repeats += 1
            if self.farm:
                self.farm = None
            elif stage == 15:
                if sector < 15:
                    self.sector,self.stage = sector+1,1
                else:
                    self.sector,self.stage,self.farm = 1,1,None
            else:
                self.stage += 1
            if (sector,stage)==(15,15):
                self.first.setdefault("campaign_complete",dict(day=round((self.now-BASE_TIME)/DAY,4),
                    minutes=round(self.active_seconds/60,2),hull=self.m.ship_hull_level,
                    losses=self.losses,repeats=self.repeats,fights=self.fights,
                    credits=self.m.credits,
                    earned_credits=sum(v for k,v in self.earned.items() if k.endswith(":credits")),
                    offline_credits=self.earned["offline:credits"],
                    modules={k:v.level for k,v in self.m.modules.items()}))
        else:
            self.losses += 1
            self.quests.note_loss()
            # Retry a recently cleared ordinary mission until upgrades permit progress.
            candidates=[p for p in self.m.completed_stages if p[1] not in (5,10,15)]
            self.farm=max(candidates) if candidates else None
        self.shop()
        self.menu_left = self.menu_seconds

    def run(self):
        # The real game only changes these prices through quotes. All patches are
        # process-local and restored on exit. No saves or production files are written.
        rules=self.rules
        def hull_price(obj, level=None):
            level = obj.ship_hull_level if level is None else level
            price = ORIGINAL_HULL_PRICE(obj,level)
            return None if price is None else rules.get("hull_prices",{}).get(level+1, max(1,round(price*rules["hull"].get(level+1,1))))
        def module_price(key,level):
            factor = rules.get("module_by_key", {}).get(key, {}).get(
                level+1, rules["module"].get(level+1,1))
            return max(1,round(ORIGINAL_MODULE_PRICE(key,level)*factor))
        with patch.object(ms.FortressModules,"ship_upgrade_cost",hull_price), \
             patch.object(ms,"module_upgrade_cost",module_price), \
             patch.object(pve,"BAL_CREDITS",pve.BAL_CREDITS*rules["active_scale"]), \
             patch.object(pve,"ACTIVE_CREDIT_SCALE",1.), \
             patch.object(pve,"REPEAT_CREDIT_SCALE",1.), \
             patch.object(pve,"REGULAR_CORE_DROP_SCALE",1.), \
             patch.object(idle_economy,"CREDIT_SCALE",rules["idle_scale"]), \
             patch.object(qs,"day_key",lambda *a: self.date().date().isoformat()), \
             patch.object(qs,"week_key",lambda *a: "%04d-W%02d"%self.date().isocalendar()[:2]):
            self.quests.refresh()
            for day in range(self.max_days):
                start=BASE_TIME+day*DAY
                if self.last_idle is not None:
                    self.now=start
                    self.idle_advance(self.last_idle,start)
                self.now=start
                self.quests.refresh()
                self.shop()
                # Starting active missions resets the idle grace in main.py.
                self.idle["grace_seconds"]=0.
                remaining=self.minutes*60.
                while remaining>1e-6:
                    if self.menu_left > 1e-6:
                        step = min(remaining, self.menu_left)
                        self.now += step
                        self.active_seconds += step
                        self.menu_total += step
                        remaining -= step
                        self.menu_left -= step
                        continue
                    if self.pending is None:
                        s,t=self.farm or (self.sector,self.stage)
                        a=self.attempts[(s,t)]
                        self.attempts[(s,t)]+=1
                        result=self.battle(s,t,a)
                        self.quests.begin_mission()
                        self.pending=(s,t,result)
                        self.pending_left=result["seconds"]
                    step=min(remaining,self.pending_left)
                    self.now+=step
                    self.active_seconds+=step
                    remaining-=step
                    self.pending_left-=step
                    if self.pending_left<=1e-6:
                        s,t,result=self.pending
                        self.pending=None
                        self.settle(s,t,result)
                        if self.stop_at_campaign and "campaign_complete" in self.first:
                            break
                    if self.m.ship_hull_level>=12 and "campaign_complete" in self.first:
                        break
                self.last_idle=self.now
                self.days.append(dict(day=day+1,minutes=round(self.active_seconds/60,2),
                    hull=self.m.ship_hull_level,sector=self.sector,stage=self.stage,
                    credits=self.m.credits,cores=self.m.data_cores,level=self.player.level,
                    ng=self.m.ng_plus))
                if ((self.stop_at_campaign and "campaign_complete" in self.first)
                        or (self.m.ship_hull_level>=12 and "campaign_complete" in self.first)):
                    break
        earned_credits=sum(v for k,v in self.earned.items() if k.endswith(":credits"))
        spent_credits=sum(v for k,v in self.spent.items() if k.endswith(":credits"))
        earned_cores=sum(v for k,v in self.earned.items() if k.endswith(":cores"))
        spent_cores=sum(v for k,v in self.spent.items() if k.endswith(":cores"))
        assert earned_credits-spent_credits == self.m.credits, (earned_credits,spent_credits,self.m.credits)
        assert earned_cores-spent_cores == self.m.data_cores, (earned_cores,spent_cores,self.m.data_cores)
        return dict(mode=self.mode,daily_minutes=self.minutes,seed=self.seed,menu_seconds=self.menu_seconds,
                    menu_total_minutes=round(self.menu_total/60,2),days=self.days,
                    first=self.first,earned=dict(self.earned),spent=dict(self.spent),events=self.events,
                    phase_earned=self.phase_earned,phase_spent=self.phase_spent,rules=self.rules,
                    fights=self.fights,wins=self.wins,losses=self.losses,repeats=self.repeats,
                    final=dict(hull=self.m.ship_hull_level,sector=self.sector,stage=self.stage,
                               credits=self.m.credits,cores=self.m.data_cores,ng=self.m.ng_plus))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modes",nargs="+",choices=PROPOSALS,default=["current","trial"])
    parser.add_argument("--minutes",nargs="+",type=int,default=[30,60,120])
    parser.add_argument("--days",type=int,default=120)
    parser.add_argument("--seed",type=int,default=1901)
    parser.add_argument("--menu-seconds",type=float,default=12,help="Assumed active time between fights")
    parser.add_argument("--out",type=Path,default=ROOT/"artifacts/BAL0608_results.json")
    parser.add_argument("--cache",type=Path,default=ROOT/"artifacts/BAL0608_combat_cache.json")
    args=parser.parse_args()
    cache=load_cache(args.cache)
    results=[]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp, patch.dict(os.environ,{"CS_DATA_DIR":tempfile.gettempdir()}):
        os.environ["CS_DATA_DIR"]=temp
        # Quest constructors consult the real clock only for initial period keys;
        # run() refreshes them against the virtual clock before any claims.
        for mode in args.modes:
            for minutes in args.minutes:
                sim=Simulation(mode,minutes,args.seed,cache,args.days,menu_seconds=args.menu_seconds)
                result=sim.run()
                results.append(result)
                args.out.write_text(json.dumps(results,indent=2),encoding="utf-8")
                args.cache.write_text(json.dumps(cache,separators=(",",":")),encoding="utf-8")
                print(mode,minutes,result["final"],"fights",result["fights"],flush=True)


if __name__=="__main__":
    main()

