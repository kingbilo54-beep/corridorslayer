"""Export BAL-06–08 price and idle tables using the current game formulas."""
import csv
import json
import os
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT","1")
import idle_economy as idle
import module_system as ms
import pve_system as pve
import rpg_config as cfg
import upgrade_unlocks as gates
from tools.audit_bal_06_08 import PROPOSALS

def write():
    out=ROOT/"artifacts"
    out.mkdir(exist_ok=True)
    m=ms.FortressModules(persistence_enabled=False)
    trial=PROPOSALS["late"]
    rows=[]
    for target in range(2,13):
        current=m.ship_upgrade_cost(target-1)
        gate=gates.HULL_GATES[target]
        rows.append(dict(kind="hull",key="Rumpf",target=target,current=current,
            proposed=trial["hull_prices"].get(target,current),player=gate.player,
            missions=gate.stages,sectors=gate.sectors,cores=gate.cores,
            modules="; ".join(f"{k}:{v}" for k,v in gate.modules)))
    for key,mod in m.modules.items():
        for target in range(2,mod.max_level+1):
            current=ms.module_upgrade_cost(key,target-1)
            gate=gates.MODULE_GATES.get(min(target,15))
            rows.append(dict(kind="module",key=key,target=target,current=current,
                proposed=max(1,round(current*trial["module"].get(target,1))),
                player=gate.player if gate else "",missions=gate.stages if gate else "",
                sectors=gate.sectors if gate else "",cores=gate.cores if gate else 0,modules=""))
    with (out/"BAL0608_prices.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),delimiter=";")
        w.writeheader(); w.writerows(rows)
    totals={}
    for row in rows:
        t=totals.setdefault(row["key"],{"current":0,"proposed":0})
        t["current"]+=row["current"]; t["proposed"]+=row["proposed"]
    snapshots=[]
    profiles=[(1,1,1,1),(5,10,6,20),(10,10,12,40),(15,15,12,55)]
    for sector,stage,ship,player in profiles:
        nominal=pve.idle_nominal_reward(stage,ship,sector)
        cap=pve.stage_nominal_reward(stage,ship,sector)
        power=min(cfg.IDLE_POWER_MAX_MULT,(1+cfg.player_level_bonuses(player)["dmg_pct"])**cfg.IDLE_POWER_MULT_EXP)
        for rate in (1.,1.06):
            for hours in (1,4,8,12,24):
                a=idle.initial_state()
                c,k=idle.advance(a,100000,100000+hours*3600,nominal,power,0,0,cap,
                                 credit_rate_multiplier=rate)
                b=idle.initial_state()
                cc=kk=0
                for h in range(hours):
                    x,y=idle.advance(b,100000+h*3600,100000+(h+1)*3600,
                        nominal,power,0,0,cap,credit_rate_multiplier=rate)
                    cc+=x; kk+=y
                assert (c,k)==(cc,kk),(sector,hours,c,k,cc,kk)
                snapshots.append(dict(sector=sector,stage=stage,ship_spawn_level=ship,
                    player=player,nominal=nominal,cap_nominal=cap,power=power,
                    skill_rate=rate,hours=hours,credits=c,cores=k,
                    cap_credits=a["credit_cap"],paid_hours=a["paid_seconds"]/3600))
    data=dict(totals=totals,idle=snapshots,rooms={k:v["ranks"] for k,v in __import__("fortress_room_system").ROOMS.items()},
              summon={"single":cfg.SUMMON_COST_SINGLE,"multi":cfg.SUMMON_COST_MULTI,
                      "rates":cfg.SUMMON_RATES,"duplicate_credits":{k:v["dup_credits"] for k,v in cfg.RARITY_INFO.items()}})
    (out/"BAL0608_tables.json").write_text(json.dumps(data,indent=2),encoding="utf-8")
    print("Preistabelle:",len(rows),"Zeilen; Idle-Aufteilungen geprüft; Summen",totals)
if __name__=="__main__":
    write()

