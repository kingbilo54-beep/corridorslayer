"""Replay captured legal profiles with controlled defensive inputs in real PvE."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT","1")
from tools import audit_bal_06_08 as audit
from tools.economy_progression_review import ReviewSimulation

def run(rows):
    results=[]
    for row in rows:
        for key,s in row["snapshots"].items():
            for control in ("no_guard","reactive","early_guard"):
                with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp, \
                     patch.dict(os.environ,{"CS_DATA_DIR":temp}):
                    sim=ReviewSimulation("C2",row["strategy"],row["seed"],{},1)
                    sim.now=s["now"]
                    sim.player.restore(s["player"])
                    sim.profile=sim.skills.deserialize(s["profile"])
                    sim.m.cosmetic_hull=s["hull"]
                    for k,n in s["modules"].items():
                        sim.m.get(k).level=n
                    sim.m.fortress_rooms=s["rooms"]
                    sim.m.interior_research=s["research"]
                    sim.m.interior_energy_config=s["energy"]
                    sim.m.interior_command_loadout=s["command"]
                    sim.m.interior_crew=s["crew"]
                    sim.m.interior_hangar_slots=s["hangar"]
                    def early(combat,enemy):
                        if enemy and enemy.is_boss:
                            combat.activate_shield_guard()
                    guard=(lambda *a: None) if control=="no_guard" else (
                        audit.defend if control=="reactive" else early)
                    damage=Counter()
                    original=audit.pve.PvECombat._apply_player_damage
                    depth=[0]
                    def measure(combat,raw,*args,**kwargs):
                        outer=depth[0]==0
                        depth[0]+=1
                        try:
                            applied=original(combat,raw,*args,**kwargs)
                        finally:
                            depth[0]-=1
                        if outer:
                            damage["raw"]+=raw
                            damage["applied"]+=applied or 0
                            damage["events"]+=1
                        return applied
                    with patch.object(audit,"defend",guard), \
                         patch.object(audit.pve.PvECombat,"_apply_player_damage",measure):
                        r=sim.battle(s["sector"],s["stage"],s["attempt"])
                    results.append(dict(seed=row["seed"],strategy=row["strategy"],
                        sector=s["sector"],build="first_win" if s["won"] else "first_loss",
                        control=control,hull=s["hull"],modules=s["modules"],
                        level=s["player"]["level"],original_won=s["won"],
                        original_seconds=round(s["seconds"],2),won=r["won"],
                        seconds=round(r["seconds"],2),hp=r["hp"],damage=dict(damage)))
    return results

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path,default=ROOT/"reports/ECON_V3_BOSS_SNAPSHOTS.json")
    p.add_argument("--out",type=Path,default=ROOT/"reports/ECON_V3_BOSS_PROBES.json")
    a=p.parse_args()
    out=run(json.loads(a.input.read_text(encoding="utf-8")))
    a.out.write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    print("Bossproben",len(out))
