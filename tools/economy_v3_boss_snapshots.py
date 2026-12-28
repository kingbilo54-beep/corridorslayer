"""Capture actual pre-fight state at S11/15 and S15/15 for controlled probes."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from copy import deepcopy
import json
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import economy_v3_final_validation as v
from tools import economy_c2_validation as validation
from tools import economy_progression_review as review

class Snapshot(v.FinalProgression):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.stop_at_campaign=True
        self.snapshots={}

    def battle(self,sector,stage,attempt):
        result=super().battle(sector,stage,attempt)
        key=f"{sector}:{int(result['won'])}"
        if self.m.ng_plus==0 and sector in (11,15) and stage==15 and key not in self.snapshots:
            m=self.m
            self.snapshots[key]=deepcopy(dict(sector=sector,stage=stage,attempt=attempt,
                won=result["won"],seconds=result["seconds"],hp=result["hp"],
                hull=m.ship_hull_level,modules={k:x.level for k,x in m.modules.items()},
                player=self.player.serialize(),profile=self.skills.serialize(self.profile),
                now=self.now,rooms=m.fortress_rooms,research=m.interior_research,
                energy=m.interior_energy_config,command=m.interior_command_loadout,
                crew=m.interior_crew,hangar=m.interior_hangar_slots,
                hangar_rank=m.hangar_interior_rank))
        return result

def run(job):
    seed,strategy=job
    review.MODELS["C2"]=deepcopy(v.ORIGINAL)
    review.MODELS["C2"]["prices"].update(v.FINAL_PRICES)
    validation.audit.DT=1/30
    validation.configure_current_prices()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp, \
         patch.dict(os.environ,{"CS_DATA_DIR":temp}):
        sim=Snapshot("C2",strategy,seed,{},16,60)
        sim.run()
        return dict(seed=seed,strategy=strategy,snapshots=sim.snapshots)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workers",type=int,default=3)
    p.add_argument("--out",type=Path,default=ROOT/"reports/ECON_V3_BOSS_SNAPSHOTS.json")
    a=p.parse_args()
    jobs=[(seed,s) for s in ("offense","defense","balanced") for seed in (1901,1902,1903)]
    rows=[]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        for f in as_completed([pool.submit(run,j) for j in jobs]):
            row=f.result(); rows.append(row)
            a.out.write_text(json.dumps(sorted(rows,key=lambda x:(x["strategy"],x["seed"])),
                                        ensure_ascii=False),encoding="utf-8")
            print(row["strategy"],row["seed"],len(row["snapshots"]),flush=True)
