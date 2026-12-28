"""Validate the original C2 economy with moderate R7/R8 adjustments at 30 Hz."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from copy import deepcopy
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import economy_c2_validation as validation
from tools import economy_progression_review as review
from tools.economy_c2_retry import AdaptiveRetry

ORIGINAL=deepcopy(review.MODELS["C2"])
FINAL_PRICES={7:50000,8:105000}


class FinalProgression(AdaptiveRetry,validation.Final):
    shop=validation.CoreSimulation.shop

    def settle(self,sector,stage,result):
        out=super().settle(sector,stage,result)
        if self.m.ship_hull_level>=10 and "campaign_complete" in self.first:
            self.stop_at_campaign=True
        return out


def run(seed_strategy):
    seed,strategy=seed_strategy
    review.MODELS["C2"]=deepcopy(ORIGINAL)
    review.MODELS["C2"]["prices"].update(FINAL_PRICES)
    row=validation.run(("final",strategy,seed,16),FinalProgression)
    row["mode"]="candidate"
    return row


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers",type=int,default=6)
    parser.add_argument("--out",type=Path,default=ROOT/"reports/ECON_V3_FINAL_PVE.json")
    args=parser.parse_args()
    jobs=[(seed,s) for s in ("offense","defense","balanced") for seed in (1901,1902,1903)]
    rows=[]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for future in as_completed([pool.submit(run,j) for j in jobs]):
            row=future.result()
            rows.append(row)
            args.out.write_text(json.dumps(sorted(rows,key=lambda r:(r["strategy"],r["seed"]))),encoding="utf-8")
            print(row["strategy"],row["seed"],{k:row["first"].get(k,{}).get("day")
                  for k in ("hull_8","hull_10","campaign_complete")},flush=True)


if __name__=="__main__":
    main()
