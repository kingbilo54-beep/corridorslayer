"""Run connected Endless segments through the production PvE path in temporary data."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
import os

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
_temp=tempfile.TemporaryDirectory(prefix="corridor_endless_probe_")
os.environ["CS_DATA_DIR"]=_temp.name
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT","1")

from unittest.mock import patch
import endless_system as es
import endless_combat as ec
from tools.probe_mod01_concept import PROFILES, make_combat, controls


def segment(profile,start,seed,pressure=0,risk="standard",limit=180):
    sector,_,sp,gear=PROFILES[profile]
    c=make_combat(sector,gear,sp,"none",3)
    c.ng_plus=0
    ledger=es.empty()
    ledger["highest_wave"]=1000  # compare repeatable rewards only
    ledger["highest_wave"]=150 if pressure else 0
    run=es.begin(ledger,sector,0,pressure,risk,sector,0,"probe")
    run["next_wave"]=start
    run["seed"]=seed
    rows=[]
    with patch.object(ec.pve.SFX,"play"):
        for _ in range(10):
            d=ec.Director(run); d.start(c); d.remember_resources(c)
            for frame in range(limit*30):
                if frame%3==0: controls(c)
                with d.random_scope(): c.update(1/30,(100.,270.),[(155.,270.)])
                if c.is_defeated or c.stage_cleared: break
            result="loss" if c.is_defeated else "win" if c.stage_cleared else "timeout"
            elapsed=(frame+1)/30
            metrics=d.result(c)
            metrics["sources"]=dict(d.sources); metrics["abilities"]=dict(d.abilities)
            row=dict(wave=run["next_wave"],result=result,seconds=round(elapsed,2),
                     hull_pct=round(100*c.player_hp/max(1,c.max_player_hp),2))
            if result=="win":
                first,boss=es.complete_wave(ledger,run,elapsed,metrics)
                row["first_jewel"]=int(first)
                if boss:
                    credit,core=es.bank(ledger,run,100000+len(rows))
                    row.update(banked_credits=credit,banked_cores=core)
                    row["checkpoint_heal"]=round(c._heal_player(.05*c.max_player_hp,"checkpoint"),2)
                c.projectiles.clear(); c.boss_bombs.clear(); c.boss_spikes.clear(); c.boss_active_beams.clear()
            d.stop(c); rows.append(row)
            if result!="win": break
    seconds=sum(r["seconds"] for r in rows)
    credits=sum(r.get("banked_credits",0) for r in rows)
    cores=sum(r.get("banked_cores",0) for r in rows)
    return dict(profile=profile,sector=sector,start=start,seed=seed,pressure=pressure,risk=risk,
                rows=rows,seconds=round(seconds,2),credits=credits,cores=cores,
                credits_per_hour=round(credits*3600/max(1,seconds)),cores_per_hour=round(cores*3600/max(1,seconds)))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    rows=[segment(p,w,1901) for p in ("early","mid","late") for w in (1,91)]
    args.out.write_text(json.dumps(rows,indent=2),encoding="utf-8")
    for r in rows:
        print(r["profile"],r["start"],r["rows"][-1]["result"],r["seconds"],
              r["credits_per_hour"],r["cores_per_hour"],flush=True)

if __name__=="__main__": main()
