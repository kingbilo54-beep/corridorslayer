"""Export current prices, gates and idle examples without opening player saves."""
from dataclasses import asdict
import json
from pathlib import Path
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import economy_pricing as prices
import fortress_room_system as rooms
import idle_economy as idle
import interior_hangar as hangar
import interior_research as research
import module_system as modules
import pve_system as pve
import rpg_config as cfg
import upgrade_unlocks as gates
from milestone_system import MILESTONES


def minimum_hull_paths():
    """Undiscounted cheapest legal module prerequisites, ignoring time/credits."""
    keys = gates.MODULE_KEYS
    states = {(1,)*len(keys)}
    result = []
    def module_cost(levels):
        return sum(modules.module_upgrade_cost(k,n-1)
                   for k,level in zip(keys,levels) for n in range(2,level+1))
    for target,gate in gates.HULL_GATES.items():
        expanded = set()
        for state in states:
            base = dict(zip(keys,state))
            for k,n in gate.modules:
                base[k] = max(base[k],n)
            for option in (gate.alternatives or (None,)):
                levels = dict(base)
                if option:
                    k,n = option
                    levels[k] = max(levels[k],n)
                if all(n <= gates.module_limit(target-1,k) for k,n in levels.items()):
                    expanded.add(tuple(levels[k] for k in keys))
        # A componentwise cheaper state can reach every future requirement.
        states = set()
        for state in sorted(expanded,key=lambda x:(sum(x),x)):
            if not any(all(a<=b for a,b in zip(old,state)) for old in states):
                states.add(state)
        best = min(states,key=module_cost)
        result.append(dict(hull=target,modules=dict(zip(keys,best)),
            module_credits=module_cost(best),
            hull_credits=sum(v for n,v in prices.HULL_UPGRADE_PRICES.items() if n<=target),
            hull_cores=sum(g.cores + prices.HULL_EXTRA_CORES.get(n,0) for n,g in gates.HULL_GATES.items() if n<=target)))
    return result


def build():
    m = modules.FortressModules(persistence_enabled=False)
    hulls = [dict(target=n,credits=prices.HULL_UPGRADE_PRICES[n],
                  gate={**asdict(g), "cores": g.cores + prices.HULL_EXTRA_CORES.get(n,0)})
             for n,g in gates.HULL_GATES.items()]
    mods = []
    for key,mod in m.modules.items():
        for target in range(2,mod.max_level+1):
            gate = gates.MODULE_GATES[min(target,15)]
            mods.append(dict(key=key,target=target,
                credits=modules.module_upgrade_cost(key,target-1),cores=gate.cores,
                hull=gates.minimum_hull(key,target),gate=asdict(gate)))
    room_rows = [dict(key=key,rank=i,credits=r[0],cores=r[1],hull=r[2],campaign=r[3])
                 for key,v in rooms.ROOMS.items() for i,r in enumerate(v["ranks"],1)]
    room_rows += [dict(key="hangar",rank=i,credits=r[0],cores=r[1],hull=h,campaign=None)
                  for i,(r,h) in enumerate(zip(hangar.PRICES,hangar.HULLS),1)]
    tech = {k:asdict(t) for k,t in research.TECH.items()}
    idle_rows = []
    choices = {"current":(7200,28800,5,.20), "short":(3600,14400,3,.35),
               "long":(10800,28800,5,.15)}
    for sector,hull in ((1,1),(5,5),(10,8),(15,12)):
        stage = 8
        nominal = pve.idle_nominal_reward(stage,hull,sector)
        cap = pve.stage_nominal_reward(stage,hull,sector)
        for variant,(grace,limit,core_limit,scale) in choices.items():
            with patch.multiple(idle,GRACE=grace,PAID_LIMIT=limit,
                                CORE_LIMIT=core_limit,CREDIT_SCALE=scale):
                for hours in (1,4,8,12,24,48):
                    state=idle.initial_state()
                    c,d=idle.advance(state,1,1+hours*3600,nominal,cap_nominal=cap)
                    idle_rows.append(dict(sector=sector,hull=hull,stage=stage,
                        variant=variant,hours=hours,credits=c,cores=d,
                        paid_hours=state["paid_seconds"]/3600))
    return dict(hulls=hulls,modules=mods,minimum_hull_paths=minimum_hull_paths(),
                rooms=room_rows,technologies=tech,
                daily=cfg.DAILY_POOL,weekly=cfg.WEEKLY_POOL,
                daily_bonus=cfg.DAILY_BONUS,weekly_bonus=cfg.WEEKLY_BONUS,
                milestones=MILESTONES,idle=idle_rows,
                constants=dict(live_summon_single=cfg.SUMMON_COST_SINGLE,
                    live_summon_multi=cfg.SUMMON_COST_MULTI,
                    repair_cell_credits=rooms.REPAIR_CELL_CREDIT_COST,
                    repair_cell_cores=rooms.REPAIR_CELL_CORE_COST,
                    idle_grace=idle.GRACE,idle_paid_limit=idle.PAID_LIMIT,
                    idle_credit_scale=idle.CREDIT_SCALE,idle_core_limit=idle.CORE_LIMIT))


if __name__ == "__main__":
    out = ROOT/"reports/ECON_INVENTORY.json"
    out.write_text(json.dumps(build(),ensure_ascii=False,indent=2),encoding="utf-8")
    print(out)
