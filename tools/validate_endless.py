"""Run connected Endless segments through the production PvE path in temporary data."""
import argparse
import json
import random
from pathlib import Path
from types import SimpleNamespace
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
from endless_ui import EndlessUI
from tools.probe_mod01_concept import PROFILES, make_combat, controls


def segment(profile,start,seed,pressure=0,risk="standard",limit=180,*,tree="none",waves=10):
    sector,_,sp,gear=PROFILES[profile]
    c=make_combat(sector,gear,sp,tree,3)
    c.v2_radar_level=gear.radar
    c.ng_plus=0
    ledger=es.empty()
    ledger["highest_wave"]=1000  # compare repeatable rewards only
    run=es.begin(ledger,sector,0,pressure,risk,sector,0,"probe")
    run["next_wave"]=start
    run["seed"]=seed
    bonus=EndlessUI._endless_log_bonus(SimpleNamespace(pve=c),run)
    rows=[]
    with patch.object(ec.pve.SFX,"play"):
        for _ in range(waves):
            run["at_checkpoint"]=False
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
                    credit,core=es.bank(ledger,run,100000+int(run["stats"]["seconds"]),bonus)
                    row.update(banked_credits=credit,banked_cores=core)
                    row["checkpoint_heal"]=round(c._heal_player(.05*c.max_player_hp,"checkpoint"),2)
                c.projectiles.clear(); c.boss_bombs.clear(); c.boss_spikes.clear(); c.boss_active_beams.clear()
            d.stop(c); rows.append(row)
            if result!="win": break
    seconds=sum(r["seconds"] for r in rows)
    credits=sum(r.get("banked_credits",0) for r in rows)
    cores=sum(r.get("banked_cores",0) for r in rows)
    return dict(profile=profile,tree=tree,bonus=bonus,sector=sector,start=start,seed=seed,pressure=pressure,risk=risk,
                rows=rows,seconds=round(seconds,2),credits=credits,cores=cores,
                credits_per_hour=round(credits*3600/max(1,seconds)),cores_per_hour=round(cores*3600/max(1,seconds),2))


def campaign_repeats():
    """Matched V3 repeats, same pilots and radar as the game, no quest income."""
    results = []
    for profile in ("mid", "late"):
        sector, _, sp, gear = PROFILES[profile]
        for seed in (1901, 1729):
            for stage in (3, 15):
                random.seed(seed)
                c = make_combat(sector, gear, sp, "none", stage)
                c.v2_radar_level = gear.radar
                c.gear_mods.update(core_chance=.02*(gear.radar-1), credit_pct=.04*(gear.radar-1))
                with patch.object(ec.pve.SFX, "play"):
                    for frame in range(300*30):
                        if frame % 3 == 0:
                            controls(c)
                        c.update(1/30, (100.,270.), [(155.,270.)])
                        if c.is_defeated or c.stage_cleared:
                            break
                results.append(dict(profile=profile, sector=sector, seed=seed, stage=stage,
                                    win=c.stage_cleared, seconds=round((frame+1)/30, 2),
                                    credits=c.credits, cores=c.data_cores_earned,
                                    kills=c.kill_stats))
    return results


def replay(probe, rows):
    """Apply current settlement to measured waves. Legacy payouts are in the traces."""
    sector = probe["sector"]
    ledger = es.empty()
    ledger["highest_wave"] = 1000
    run = es.begin(ledger, sector, 0, 0, "standard", sector, 0, "replay")
    run["next_wave"] = rows[0]["wave"]
    bonus = probe.get("bonus", 0.)
    light = 0
    for row in rows:
        if row["result"] != "win":
            break
        run["at_checkpoint"] = False
        _, boss = es.complete_wave(ledger, run, row["seconds"], {})
        if boss:
            w = row["wave"]
            factor = min(1600, 1000 + 7 * (w - 10))
            cadence = 7/9 if w > 200 else 1
            light += int(run["credits"] * factor * cadence * (1+bonus) / 1000)
            es.bank(ledger, run, 100000+int(run["stats"]["seconds"]), bonus)
    seconds = round(sum(row["seconds"] for row in rows), 2)
    old = [sum(row.get("banked_"+k, 0) for row in rows) for k in ("credits","cores")]
    new = [run["stats"].get(k, 0) for k in ("credits","cores")]

    def rates(pair):
        return [round(pair[0]*3600/seconds),round(pair[1]*3600/seconds, 2)]

    return dict(sector=sector, seed=probe["seed"], tree=probe.get("tree","none"),
                waves=[rows[0]["wave"], rows[-1]["wave"]], seconds=seconds,
                old=old, new=new, old_hour=rates(old), light_credits_hour=round(light*3600/seconds),
                new_hour=rates(new))


def limit_probe():
    """Only accounting, not an assertion that all these waves can be survived."""
    ledger = es.empty()
    run = es.begin(ledger, 15, 0, 0, "standard", 15, 0, "limits")
    results = {}
    for w in range(1,501):
        run["at_checkpoint"] = False
        if es.complete_wave(ledger, run, 0, {})[1]:
            es.bank(ledger, run, 100000)
            if w in (50,100,150,200,210,500):
                stats = run["stats"]
                paid = [stats[k] for k in ("credits", "cores")]
                gross = [stats[k]+stats["capped_"+k] for k in ("credits", "cores")]
                results[w] = dict(gross=gross, old_caps=[min(100000,gross[0]),min(12,gross[1])],
                                  paid=paid)
    return results


def economy():
    def read(name):
        return json.loads((ROOT/"reports"/f"MOD_01_{name}.json").read_text(encoding="utf-8"))

    probes = read("RUNTIME_VALIDATION") + read("REWARD_PROBES")
    sections = [replay(p,p["rows"][i:i+10]) for p in probes for i in range(0,len(p["rows"]),10)]
    chain = read("REWARD_CHAIN")
    checks = []
    for profile,start,seed,tree in (("mid",91,1729,"none"), ("late",91,1901,"L"),
                                     ("late",201,1729,"none")):
        live = segment(profile,start,seed,tree=tree,limit=300)
        archived = next(r for r in sections if (r["sector"],r["waves"][0],r["seed"],r["tree"])
                        == (live["sector"],start,seed,tree))
        if archived["new"] != [live["credits"],live["cores"]] or live["rows"][-1]["result"] != "win":
            raise ValueError(f"Live settlement did not match replay: {live}")
        checks.append({k:v for k,v in live.items() if k not in ("rows","cores_per_hour","credits_per_hour")})
    return dict(archived_sections=sections, continuous=replay(chain,chain["rows"]),
                limits=limit_probe(), live_checks=checks, campaign=campaign_repeats())


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--economy",action="store_true",help="Reprice archived waves and check live rewards")
    args=parser.parse_args()
    if args.economy:
        args.out.write_text(json.dumps(economy(),indent=2)+"\n",encoding="utf-8")
        return
    rows=[segment(p,w,1901) for p in ("early","mid","late") for w in (1,91)]
    args.out.write_text(json.dumps(rows,indent=2),encoding="utf-8")
    for r in rows:
        print(r["profile"],r["start"],r["rows"][-1]["result"],r["seconds"],
              r["credits_per_hour"],r["cores_per_hour"],flush=True)

if __name__=="__main__": main()
