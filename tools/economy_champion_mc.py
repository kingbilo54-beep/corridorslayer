"""Champion Monte Carlo conditional on the long-model spending trajectories."""
import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.economy_progression_model import ChampionLedger, NAMES, TEAM
from tools.summarize_economy_review import read, triplet


def interpolate(snapshots):
    points=[(0,0,0.,0)]
    for s in snapshots:
        frontier=225 if s["ng"] else max(0,(s["sector"]-1)*15+s["stage"]-1)
        points.append((s["day"],s["summons"],s["earned"].get("mission:xp",0)/5,frontier))
    out=[]
    for a,b in zip(points,points[1:]):
        for day in range(a[0]+1,b[0]+1):
            f=(day-a[0])/(b[0]-a[0])
            out.append((day,round((a[1]+f*(b[1]-a[1]))/10)*10,
                        a[2]+f*(b[2]-a[2]),round(a[3]+f*(b[3]-a[3]))))
    return out


def trial(points, seed, xp80):
    c=ChampionLedger(seed)
    achieved={}
    for day,draws,xp,unique in points:
        c.pull(max(0,draws-c.draws))
        c.milestone(unique)
        owned=[i for i in TEAM if c.shards[i]>=30]
        if owned and c.item_bank:
            i=min(owned,key=lambda x:c.items[x]);c.items[i]+=c.item_bank;c.item_bank=0
        for i,name in enumerate(NAMES):
            if c.shards[i]>=30:
                achieved.setdefault(name+":first",day)
            if c.shards[i]>=180:
                achieved.setdefault(name+":stars",day)
                if xp+c.items[i]>=xp80:
                    achieved.setdefault(name+":complete",day)
        if all(name+":complete" in achieved for name in (NAMES[i] for i in TEAM)):
            achieved.setdefault("team:complete",day)
    return achieved


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--trials",type=int,default=200)
    args=p.parse_args()
    rows=[r for r in read() if r["minutes"]==60 and r["strategy"]=="balanced"
          and r["offline"]=="daily"]
    c2_path=ROOT/"reports/ECON_C2_MODEL.jsonl"
    if c2_path.exists():
        rows.extend(json.loads(line) for line in c2_path.read_text(encoding="utf-8").splitlines()
                    if line.strip())
    xp80=json.loads((ROOT/"reports/CHM08_FINAL_MODEL.json").read_text(
        encoding="utf-8"))["xp_thresholds"][-1]
    groups=defaultdict(list)
    for r in rows:
        points=interpolate(r["snapshots"])
        key=(r["mode"],r["investment"])
        for n in range(args.trials):
            groups[key].append(trial(points,r["seed"]*100000+n,xp80))
    out=ROOT/"reports/ECON_CHAMPION_MC.csv"
    with out.open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f);w.writerow(["model","investment","identity","first","five_stars","complete"])
        for key,rs in sorted(groups.items()):
            for name in NAMES:
                w.writerow([*key,name,*[triplet([r.get(name+":"+s) for r in rs])
                                        for s in ("first","stars","complete")]])
            w.writerow([*key,"team","—","—",triplet([r.get("team:complete") for r in rs])])
    print(f"{len(rows)} Budgetverläufe, {len(rows)*args.trials} Champion-Zufallsläufe.")


if __name__=="__main__":
    main()
