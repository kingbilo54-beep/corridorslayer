"""Economy V3 champion proposals. Model only, no game or save changes."""
import argparse
from contextlib import contextmanager
import json
from pathlib import Path
from random import Random
import sys
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import champion_v2_final_review as ch
from tools import economy_c2_champion_mc as old

# Probabilities are global rarity probabilities. Individual targets share
# each rarity's probability equally. Full hits remain 1% / 5% / 1%.
PROPOSAL=dict(rare_full=.01,shards=(.16,.055,.15),size=(4,2,5),xp=.35,item=240)
MILESTONE_SHARDS=dict(R=6,E=7,L=10)
NAMES=old.NAMES

@contextmanager
def proposal():
    with patch.dict(ch.DISTRIBUTIONS,{"B":PROPOSAL}), \
         patch.object(ch,"MILESTONE_SHARDS",MILESTONE_SHARDS):
        yield

def profile(row, reference):
    """Interpolate recorded earnings, then project measured NG+ rates."""
    from economy_pricing import HULL_EXTRA_CORES
    from upgrade_unlocks import HULL_GATES
    events=row["first"]
    end=events["campaign_complete"]["day"]
    elapsed=row["days"]
    if row["final"]["hull"]>=10:
        elapsed=max(events["hull_10"]["day"],end)+1/1440
    ng_days=max(0.,elapsed-end)
    ng=row["phase_earned"].get("NG+",{})
    ng_c=old.amount(ng,"cores")
    ng_x=old.mission_xp_ng(row["fights"],row["earned"].get("mission:xp",0))
    if ng_days>=2:
        rate_c=ng_c/ng_days
        rate_x=ng_x/ng_days
    else:
        rate_c=old.projection(reference,reference)["ng_core_rate"]
        ref_end=reference["first"]["campaign_complete"]["day"]
        rate_x=old.mission_xp_ng(reference["fights"],reference["earned"].get("mission:xp",0))/(reference["days"]-ref_end)
    total=old.amount(row["earned"],"cores")
    total_x=row["earned"].get("mission:xp",0)
    spent=old.amount(row["spent"],"cores")
    reserve=sum(HULL_GATES[i].cores+HULL_EXTRA_CORES.get(i,0) for i in range(row["final"]["hull"]+1,13))
    reserve+=sum(max(0,reference["spent"].get(k+":cores",0)-row["spent"].get(k+":cores",0)) for k in ("room","research","craft"))
    safe=[]; xp=[]; unique=[]; previous_x=previous_u=0
    for day in range(1,61):
        before=min(1.,day/end)
        after=max(0.,day-end)
        used=min(after,ng_days)
        gross=(total-ng_c)*before+(ng_c*used/ng_days if ng_days else 0)+max(0.,after-ng_days)*rate_c
        cx=(total_x-ng_x)*before+(ng_x*used/ng_days if ng_days else 0)+max(0.,after-ng_days)*rate_x
        safe.append(max(0,int(gross-spent-reserve)))
        x=round(cx); xp.append(x-previous_x); previous_x=x
        u=min(225,round(225*day/end)); unique.append(u-previous_u); previous_u=u
    return dict(safe=safe,xp=xp,unique=unique,eligible=[0]*60),dict(reserve=reserve,ng_core_rate=round(rate_c,2),observed_ng_days=round(ng_days,2))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path,default=ROOT/"reports/ECON_V3_FINAL_PVE.json")
    p.add_argument("--trials",type=int,default=200)
    p.add_argument("--out",type=Path,default=ROOT/"reports/ECON_V3_CHAMPION_MODEL.json")
    p.add_argument("--pilot",action="store_true",help="Use earlier measured C2 profiles for calibration")
    a=p.parse_args()
    rows=[] if a.pilot else json.loads(a.input.read_text(encoding="utf-8"))
    refs=json.loads((ROOT/"reports/ECON_C2_VERIFIED_PVE.json").read_text(encoding="utf-8"))
    xp80=json.loads((ROOT/"reports/CHM08_FINAL_MODEL.json").read_text(encoding="utf-8"))["xp80"]
    if a.pilot:
        rows=[r for r in refs if r["mode"]=="tuned"]
    profiles=[]; budgets=[]
    for row in rows:
        ref=next(r for r in refs if r["seed"]==row["seed"] and r["strategy"]==row["strategy"] and r["mode"]=="tuned")
        prof,info=profile(row,ref)
        profiles.append((row,prof))
        budgets.append(dict(seed=row["seed"],strategy=row["strategy"],safe_day30=prof["safe"][29],safe_day60=prof["safe"][59],**info))
    result=[]
    with proposal():
        for share in (.1,.25,.5,1.):
            for i,name in enumerate(NAMES):
                runs=[]
                for row,prof in profiles:
                    rng=Random(row["seed"]*10000+i*100+round(share*100))
                    runs.extend(ch.trial(rng,prof,"B","milestones",old.RARITIES[i],xp80,allocation=share)
                                for _ in range(a.trials))
                lo,hi=old.TARGETS[i]
                complete=[r[3] for r in runs]
                result.append(dict(name=name,budget_share=share,runs=len(runs),
                    first=old.triplet([r[0] for r in runs]),stars=old.triplet([r[1] for r in runs]),
                    complete=old.triplet(complete),by60_pct=round(100*sum(v is not None for v in complete)/len(runs),2),
                    target_pct=round(100*sum(v is not None and lo<=v<=hi for v in complete)/len(runs),2)))
    out=dict(note="Proposal only. Quantiles P10/median/P90; >60 means censored. Full-hit 1%/5%/1%, pity70. Shared XP, one-time targeted milestones. Budget shares voluntary.",
             proposal=PROPOSAL,milestone_shards=MILESTONE_SHARDS,xp80=xp80,budgets=budgets,results=result)
    a.out.write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    print("Champion-Modellläufe",sum(r["runs"] for r in result))

if __name__=="__main__":
    main()
