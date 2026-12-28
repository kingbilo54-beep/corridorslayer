"""C2 validation: actual 30 Hz combat, scoped proposed drops and purchase policies."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import os
from pathlib import Path
import random
import sys
import tempfile
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.economy_progression_review import ReviewSimulation, audit, configure_current_prices
from tools.champion_v2_core_audit import CoreSimulation
from tools.simulate_bal_06_08_strategies import POLICIES
from tools import economy_progression_review as review
import interior_research as research
import upgrade_unlocks as unlock
import rpg_config as cfg

# C2's 0.12 thinning is translated into independent regular-kill rolls.
# The guaranteed repeat-boss drop and non-kill sources are left untouched.
REGULAR_DROP_SCALE=.12

def grant_final(combat,enemy):
    if combat.is_idle or combat.expedition_mode:
        return
    logistics=combat.logistics_runtime
    if logistics:
        if getattr(enemy,"_v2_reward_booked",False):
            return
        enemy._v2_reward_booked=True
        _,total=logistics.stats.credits(enemy.reward,getattr(combat,"v2_radar_level",1))
        reward=int(total*audit.pve.BAL_CREDITS)
    else:
        reward=int(enemy.reward*(1.+combat.mod("credit_pct",0.))*audit.pve.BAL_CREDITS)
    combat.credits+=reward+int(combat.mod("salvage_flat",0))
    if enemy.is_boss:
        # Keep the existing boss-stage repeat guarantee and the original
        # first-clear roll. Radar remains at its original chance on bosses.
        base=1. if combat.is_repeat and combat.stage_id==15 else (.10 if combat.is_repeat else .30)
        bonus=max(0.,combat.mod("core_chance",0.))
    else:
        base=(.25 if combat.stage_id in (5,10) else .10) if combat.is_repeat else .30
        base*=REGULAR_DROP_SCALE
        bonus=max(0.,combat.mod("core_chance",0.))*REGULAR_DROP_SCALE
    cores=int(random.random()<base)+int(random.random()<bonus)
    combat.data_cores_earned+=cores
    if logistics:
        before=logistics.charges
        extra=logistics.kill(id(enemy),boss=enemy.is_boss,eligible=enemy.reward>0,
            recursive=getattr(enemy,"_logistics_recursive",False),
            roll=random.random if logistics.stats.rank(4) else None)
        combat.data_cores_earned+=extra
        if logistics.charges>before:
            logistics.effect("gain",(enemy.x,enemy.y),combat._last_combat_center or (100.,270.))
    return base, bonus, cores


def reroll_drops(specs, logistics_extra, seed):
    """Draw independent loot even when a combat outcome was cached."""
    rng = random.Random(seed)
    return logistics_extra + sum(int(rng.random() < base) + int(rng.random() < bonus)
                                 for base, bonus in specs)

class Trace:
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.fight_rows=[]
    def battle(self,sector,stage,attempt):
        r=super().battle(sector,stage,attempt)
        if getattr(self, "_new_specs", None) is not None and "_c2_drop_specs" not in r:
            r["_c2_drop_specs"] = [(base, bonus) for base, bonus, _ in self._new_specs]
            r["_c2_extra"] = r["cores"] - sum(cores for _, _, cores in self._new_specs)
        return dict(r,trace_ng=self.m.ng_plus,trace_hull=self.m.ship_hull_level,
                    trace_modules={k:v.level for k,v in self.m.modules.items()})
    def settle(self,sector,stage,result):
        self.fight_rows.append(dict(sector=sector,stage=stage,ng=result["trace_ng"],
            hull=result["trace_hull"],modules=result["trace_modules"],won=result["won"],
            seconds=round(result["seconds"],2),hp=result["hp"],
            reason="win" if result["won"] else ("timeout" if result["seconds"]>=599.9 else "defeat")))
        return super().settle(sector,stage,result)

class Before(Trace,ReviewSimulation):
    pass

class Final(Trace,ReviewSimulation):
    def battle(self,sector,stage,attempt):
        self._new_specs = []
        def capture(combat, enemy):
            spec = grant_final(combat, enemy)
            if spec is not None:
                self._new_specs.append(spec)
        with patch.object(audit.pve.PvECombat,"_grant_kill_rewards",capture):
            result = super().battle(sector,stage,attempt)
        return dict(result, cores=reroll_drops(result["_c2_drop_specs"], result["_c2_extra"],
                                               f"{self.seed}:{sector}:{stage}:{attempt}:loot"))

    def gain(self,source,credits=0,cores=0,quantum=0,xp=0):
        if source=="active_drops":
            self.last_drop=cores
            return CoreSimulation.gain(self,source,credits,cores,quantum,xp)
        return super().gain(source,credits,cores,quantum,xp)


def run(job, simulation_cls=None):
    mode,strategy,seed,days=job
    audit.DT=1/30
    configure_current_prices()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp, patch.dict(os.environ,{"CS_DATA_DIR":temp}):
        cls=simulation_cls or (Before if mode=="before" else Final)
        sim=cls("C2",strategy,seed,{},days,60)
        result=sim.run()
        return dict(mode=mode,strategy=strategy,seed=seed,days=days,
            first=result["first"],earned=result["earned"],spent=result["spent"],
            phase_earned=result["phase_earned"],phase_spent=result["phase_spent"],
            final=result["final"],wins=result["wins"],losses=result["losses"],
            repeats=result["repeats"],fights=sim.fight_rows,events=sim.events)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--modes",nargs="+",default=["before"],choices=["before","final"])
    p.add_argument("--strategies",nargs="+",default=["offense","defense","balanced"])
    p.add_argument("--seeds",nargs="+",type=int,default=[1901,1902,1903])
    p.add_argument("--days",type=int,default=14)
    p.add_argument("--workers",type=int,default=6)
    p.add_argument("--out",type=Path,default=ROOT/"reports/ECON_C2_BASELINE_PVE.json")
    a=p.parse_args()
    jobs=[(m,s,n,a.days) for m in a.modes for s in a.strategies for n in a.seeds]
    rows=[]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        for fut in as_completed([pool.submit(run,j) for j in jobs]):
            r=fut.result();rows.append(r)
            a.out.write_text(json.dumps(sorted(rows,key=lambda x:(x["mode"],x["strategy"],x["seed"]))),encoding="utf-8")
            print(r["mode"],r["strategy"],r["seed"],r["final"],flush=True)

if __name__=="__main__":main()
