"""Long-horizon economic model calibrated to archived PvE samples, not live PvE.

The real quote, purchase, quest, room and research paths are used. Combat is
estimated from the archived 10 Hz samples; see ECONOMY_V3.md for limitations.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import math
import os
from pathlib import Path
import random
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.economy_progression_review import ReviewSimulation, MODELS, DEFAULT_MODES, audit, configure_current_prices
import rpg_config as cfg
import upgrade_unlocks as unlock

MILESTONES = (15, 45, 75, 120, 180)
NAMES = ("Ingenieur", "Lyra", "Nova", "Kuroi", "Lunara", "Solaris")
RARITIES = ((0,), (1, 2), (3, 4, 5))
TEAM = (4, 3, 2, 1, 0)
CHECKPOINTS = (1, 3, 7, 14, 21, 30, 45, 60)


def load_samples():
    raw = json.loads((ROOT / "artifacts/BAL0608_strategy_cache.json").read_text(encoding="utf-8"))
    index = defaultdict(list)
    for key, result in raw.items():
        k = json.loads(key)
        if k[0] == "v3":
            index[k[1], k[2]].append((k, result))
    return index


class ChampionLedger:
    """Proposed V2 economy only; no V2 combat stats or game saves are changed."""
    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.shards = [0] * 6
        self.items = [0] * 6
        self.item_bank = 0
        self.shared_xp = 0.
        self.draws = 0
        self.claimed = set()
        self.achieved = {}

    def pull(self, count):
        for _ in range(count):
            self.draws += 1
            if self.draws % 70 == 0:
                self.shards[self.rng.choice(RARITIES[2])] += 30
                continue
            r = self.rng.random()
            if r < .01:
                self.shards[self.rng.choice(RARITIES[0])] += 30
            elif r < .06:
                self.shards[self.rng.choice(RARITIES[1])] += 30
            elif r < .07:
                self.shards[self.rng.choice(RARITIES[2])] += 30
            elif r < .32:
                self.shards[self.rng.choice(RARITIES[0])] += 4
            elif r < .50:
                self.shards[self.rng.choice(RARITIES[1])] += 3
            elif r < .75:
                self.shards[self.rng.choice(RARITIES[2])] += 6
            else:
                owned = [i for i in TEAM if self.shards[i] >= 30]
                if owned:
                    i = min(owned, key=lambda x:self.items[x])
                    self.items[i] += 240
                else:
                    self.item_bank += 240

    def milestone(self, unique):
        for m in MILESTONES:
            if unique >= m and m not in self.claimed:
                self.claimed.add(m)
                # Player selects a team member; policy completes the captain first.
                i = next((i for i in TEAM if self.shards[i] < 180), TEAM[0])
                self.shards[i] += 6 if i == 0 else (4 if i in (1,2) else 2)

    def snapshot(self, day, thresholds):
        owned = [i for i in TEAM if self.shards[i] >= 30]
        if owned and self.item_bank:
            i = min(owned, key=lambda x:self.items[x])
            self.items[i] += self.item_bank
            self.item_bank = 0
        for i in range(6):
            xp = self.shared_xp + self.items[i]
            flags = (self.shards[i] >= 30, self.shards[i] >= 180,
                     self.shards[i] >= 30 and xp >= thresholds[-1])
            for name, flag in zip(("first", "stars", "complete"), flags):
                if flag:
                    self.achieved.setdefault(f"{NAMES[i]}:{name}", day)
        if all(f"{NAMES[i]}:complete" in self.achieved for i in TEAM):
            self.achieved.setdefault("team:complete", day)
        return {NAMES[i]:dict(shards=self.shards[i],
                  stars=max(0,min(5,self.shards[i]//30-1)),
                  level=sum(self.shared_xp+self.items[i] >= t for t in thresholds[1:])+1
                        if self.shards[i] >= 30 else 0)
                for i in range(6)}


class LongModel(ReviewSimulation):
    def __init__(self, mode, strategy, seed, days, minutes, offline, investment, samples):
        super().__init__(mode,strategy,seed,{},days,minutes)
        self.offline, self.investment, self.samples = offline, investment, samples
        self.champs = ChampionLedger(seed + 711)
        self.snapshots, self.seen, self.campaign_day = [], set(), None
        self.last_shop = self.last_interior = -1e20
        # Long-horizon scenarios use no purchased Nexus ranks. The real PvE
        # pilot retains its normal legal skill allocation.
        self.skill_priority = []
        self.thresholds = json.loads((ROOT/"reports/CHM08_FINAL_MODEL.json").read_text(
            encoding="utf-8"))["xp_thresholds"]

    def gain(self, source, credits=0, cores=0, quantum=0, xp=0):
        if source == "mission":
            self.champs.shared_xp += xp / 5
        return super().gain(source,credits,cores,quantum,xp)

    def summon_spend(self, reserve):
        count = max(0, int(self.m.data_cores - reserve) // 36)
        if not count:
            return
        self.m.data_cores -= 36 * count
        self.event("summon","multi",count*10,0,36*count)
        self.milestones.record("summons", count*10)
        self.champs.pull(count*10)

    def shop(self):
        if self.now - self.last_shop < 60:
            return
        self.last_shop = self.now
        if self.investment == "summon":
            self.summon_spend(0)
        self.milestones.set_level(self.player.level)
        for item in audit.MILESTONES:
            reward = self.milestones.claim(item["id"])
            if reward:
                self.reward("milestone", reward)
        for scope in ("daily","weekly"):
            for item in self.quests.active_defs(scope):
                reward = self.quests.claim(scope,item["id"])
                if reward:
                    self.reward(scope,reward)
            reward = self.quests.claim_bonus(scope)
            if reward:
                self.reward(scope+"_bonus",reward)
        if self.now-self.last_interior >= 600:
            self.last_interior = self.now
            self.interior_shop()
        self.buy_ship_and_modules()
        if self.now-self.last_interior == 0:
            self.interior_shop()
        if self.investment == "ship":
            if self.m.ship_hull_level >= 12:
                self.summon_spend(0)
        elif self.investment == "balanced":
            q = self.m.upgrade_quote("ship")
            self.summon_spend((q.cores if q else 0) + 12)

    def buy_ship_and_modules(self):
        m = self.m
        priorities = {"offense": ("kanonen","antrieb"),
                      "defense": ("huelle","schild","reparatur"),
                      "balanced": unlock.MODULE_KEYS}
        fallback = {"offense": ("kanonen","antrieb","reaktor","hangar","huelle","schild","radar","reparatur"),
                    "defense": ("huelle","schild","reparatur","kanonen","antrieb","reaktor","hangar","radar"),
                    "balanced": unlock.MODULE_KEYS}
        sectors = sum((s,15) in self.seen for s in range(1,16))
        def eligible(gate):
            return (gate and self.player.level >= gate.player and len(self.seen) >= gate.stages
                    and sectors >= gate.sectors
                    and all(m.get(k).level >= n for k,n in gate.modules)
                    and (not gate.alternatives or any(m.get(k).level >= n for k,n in gate.alternatives)))
        for _ in range(250):
            target = m.ship_hull_level+1
            gate = unlock.HULL_GATES.get(target)
            needed = {k:n for k,n in (gate.modules if gate else ()) if m.get(k).level<n}
            hull_ready = (eligible(gate) and m.credits >= m.ship_upgrade_cost()
                          and m.data_cores >= gate.cores+self.model["extra"].get(target,0))
            primary = priorities[self.strategy]
            if self.strategy == "balanced":
                primary = tuple(sorted(primary,key=lambda k:(m.get(k).level,primary.index(k))))
            chosen = None
            for k in dict.fromkeys((*needed,*primary,*fallback[self.strategy])):
                level = m.get(k).level
                cap = max(needed.get(k,1),m.ship_hull_level+(2 if k in primary else 1))
                if level >= cap or level >= m.get(k).max_level:
                    continue
                nxt = level+1
                mg = unlock.MODULE_GATES.get(min(nxt,15))
                if (not mg or unlock.module_limit(m.ship_hull_level,k)<nxt
                    or not eligible(mg) or m.data_cores < mg.cores
                    or m.credits < m.module_upgrade_price(k)):
                    continue
                chosen = k
                break
            if hull_ready and (not chosen or chosen not in primary):
                q = m.upgrade_quote("ship")
                if not q or not q.ready:
                    break
                m.upgrade_ship()
                self.event("hull","hull",q.target,q.credits,q.cores)
            elif chosen:
                q = m.upgrade_quote("module",chosen)
                if not q or not q.ready:
                    break
                m.upgrade(chosen)
                self.quests.record("module_upgrades")
                self.event("module",chosen,q.target,q.credits,q.cores)
            elif hull_ready:
                continue
            else:
                return
            self.milestones.record("upgrades")
        raise RuntimeError("model shop loop")

    def battle(self, sector, stage, attempt):
        # Choose an archived encounter at the same sector/stage. Distance uses
        # actual main-cannon growth and hull; this is a timing approximation.
        m = self.m
        cannon = m.get("kanonen").level
        power = lambda c,h,d: cfg.cannon_base_damage(c, 1, 1) * (1+.03*(h-1)) * cfg.drive_fire_rate_multiplier(d)
        p = power(cannon,m.ship_hull_level,m.get("antrieb").level)
        repeat = (sector,stage) in m.completed_stages
        # Failed archived attempts have no completed encounter or usable
        # completion loot. Use successful samples for the timing/loot proxy.
        candidates = [pair for pair in self.samples[sector,stage] if pair[1]["won"]]
        def distance(pair):
            k,_ = pair
            lv = k[7]
            ref = power(lv["kanonen"],k[5],lv["antrieb"])
            return (abs(math.log(max(1e-9,p/ref))) + abs(m.ship_hull_level-k[5])*.04
                    + (k[6]!=self.player.level)*.01 + (k[4]!=repeat)*2)
        k, ref = min(candidates,key=distance)
        lv = k[7]
        refpower = power(lv["kanonen"],k[5],lv["antrieb"])
        ratio = max(.65,min(3.,math.sqrt(refpower/max(1e-9,p))))
        ng = m.ng_plus
        seconds = max(2., ref["seconds"] * ratio * math.sqrt(cfg.ng_hp_mult(ng)))
        rng = random.Random(self.seed*10000000 + ng*1000000 + sector*10000 + stage*100 + attempt)
        kills = dict(ref["kills"])
        radar = m.get("radar").level
        credit_factor = (1+.04*(radar-1)) / (1+.04*(lv["radar"]-1))
        credit_factor *= self.model["active"] * (self.model["repeat"] if repeat else 1.) * cfg.ng_reward_mult(ng)
        loot = {}
        for key,value in ref["loot"].items():
            category = key.split("_",1)[-1]
            name = ("repeat_" if repeat else "first_") + category
            loot[name] = loot.get(name,0) + max(0, int(value*credit_factor))
        cores = 0
        for _ in range(sum(kills.values())):
            chance = (.10 if stage not in (5,10,15) else .25 if stage != 15 else 1.) if repeat else .30
            cores += int(rng.random() < chance) + int(rng.random() < .02*(radar-1))
        # An overlong estimated fight is a modelled loss, not an observed one.
        won = bool(seconds < 600 and (ratio < 2.2 or rng.random() >= min(.8,(ratio-2.2)*.5)))
        return dict(seconds=min(600.,seconds),won=won,credits=sum(loot.values()),
                    loot=loot,cores=cores,kills=kills,hp=ref["hp"] if won else 0.)

    def settle(self, sector, stage, result):
        if result["won"]:
            self.seen.add((sector,stage))
            self.champs.milestone(len(self.seen))
        won = result["won"]
        self.fights += 1
        self.gain("active_drops", cores=result["cores"])
        self.quests.record("cores_earned",self.last_drop)
        kills = result["kills"]
        for metric, stat in (("kills","normal"),("elite_kills","elite"),("boss_kills","boss")):
            self.quests.record(metric,kills[stat])
        self.milestones.record("kills",kills["normal"])
        self.milestones.record("boss_kills",kills["boss"])
        if won:
            repeat = (sector,stage) in self.m.completed_stages
            for key,value in result["loot"].items():
                self.gain("active_"+key,credits=value)
            self.m.complete_stage(sector,stage,0,persist=False)
            self.gain("mission",xp=cfg.campaign_xp(stage,repeat))
            if self.m.interior_research["project"]:
                self.m.research_mission_win(sector,stage,self.now)
            self.milestones.record("stage_clears")
            self.quests.record_mission_clear()
            self.wins += 1
            self.repeats += int(repeat)
            if sector == 15 and stage == 15:
                self.m.ng_plus += 1
                if self.campaign_day is None:
                    self.campaign_day = int((self.now-audit.BASE_TIME)//audit.DAY)+1
            if self.farm:
                self.farm = None
            elif stage == 15:
                self.sector,self.stage = (sector+1,1) if sector<15 else (1,1)
            else:
                self.stage += 1
        else:
            self.losses += 1
            self.quests.note_loss()
            choices = [p for p in self.m.completed_stages if p[1] not in (5,10,15)]
            self.farm = max(choices) if choices else None
        self.shop()
        self.menu_left = self.menu_seconds

    def snapshot(self, day):
        champs = self.champs.snapshot(day,self.thresholds)
        return dict(day=day,hull=self.m.ship_hull_level,sector=self.sector,stage=self.stage,
            ng=self.m.ng_plus,credits=self.m.credits,cores=self.m.data_cores,level=self.player.level,
            modules={k:v.level for k,v in self.m.modules.items()},rooms=dict(self.m.fortress_rooms),
            hangar=self.m.hangar_interior_rank,research=len(self.m.interior_research["researched"]),
            inventory=len(self.m.interior_research["inventory"]),summons=self.champs.draws,
            earned=dict(self.earned),spent=dict(self.spent),upgrades=sum(e["kind"] in ("hull","module","room")
            for e in self.events),wins=self.wins,losses=self.losses,repeats=self.repeats,
            champions=champs,champion_milestones=dict(self.champs.achieved),campaign_day=self.campaign_day,
            first_hulls={k:dict(day=int(v["day"])+1,minutes=v["minutes"])
                         for k,v in self.first.items() if k.startswith("hull_")})

    def idle_advance(self, start, end, source="offline"):
        day = int((end-audit.BASE_TIME)//audit.DAY)
        self.champs.snapshot(day,self.thresholds)
        if day in CHECKPOINTS:
            self.snapshots.append(self.snapshot(day))
        if self.offline == "none":
            return
        if self.offline == "short":
            return super().idle_advance(start,min(end,start+4*3600),source)
        if self.offline == "split":
            mid = (start+end)/2
            super().idle_advance(start,mid,source)
            self.idle["grace_seconds"] = 0.  # second active session, same 24h budget
            return super().idle_advance(mid,end,source)
        return super().idle_advance(start,end,source)

    def run_long(self):
        self.run()
        if self.max_days in CHECKPOINTS:
            self.snapshots.append(self.snapshot(self.max_days))
        return self.snapshots


def one(job):
    mode,strategy,seed,minutes,offline,investment,days = job
    with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ,{"CS_DATA_DIR":temp}):
        sim = LongModel(mode,strategy,seed,days,minutes,offline,investment,SAMPLES)
        rows = sim.run_long()
        return dict(mode=mode,strategy=strategy,seed=seed,minutes=minutes,offline=offline,
                    investment=investment,snapshots=rows)


SAMPLES = None


def init_worker():
    global SAMPLES
    configure_current_prices()
    SAMPLES = load_samples()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--modes",nargs="+",default=list(DEFAULT_MODES))
    p.add_argument("--strategies",nargs="+",default=["offense","defense","balanced"])
    p.add_argument("--seeds",nargs="+",type=int,default=[1901,1902,1903])
    p.add_argument("--minutes",nargs="+",type=int,default=[30,60,120])
    p.add_argument("--offline",nargs="+",default=["none","short","split","daily"])
    p.add_argument("--investments",nargs="+",default=["ship","summon","balanced"])
    p.add_argument("--days",type=int,default=60)
    p.add_argument("--workers",type=int,default=4)
    p.add_argument("--out",type=Path,default=ROOT/"reports/ECON_LONG_MODEL.jsonl")
    a = p.parse_args()
    jobs = [(m,s,seed,t,o,i,a.days) for m in a.modes for s in a.strategies for seed in a.seeds
            for t in a.minutes for o in a.offline for i in a.investments]
    with a.out.open("w",encoding="utf-8") as f, ProcessPoolExecutor(
            max_workers=a.workers,initializer=init_worker) as pool:
        for n,future in enumerate(as_completed([pool.submit(one,j) for j in jobs]),1):
            f.write(json.dumps(future.result(),separators=(",",":"))+"\n")
            f.flush()
            if n%25 == 0 or n == len(jobs):
                print(n,"/",len(jobs),flush=True)


if __name__ == "__main__":
    main()
