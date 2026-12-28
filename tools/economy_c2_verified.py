"""Compare C2 and its targeted corrections with the same adaptive 30 Hz bot."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from copy import deepcopy
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import economy_c2_validation as validation
from tools import economy_progression_review as review
HULL_ADJUSTED = {7: 80000, 8: 190000, 9: 225000, 10: 300000}
REPEAT_SCALE = .65
from tools.economy_c2_retry import AdaptiveRetry

BASE = deepcopy(review.MODELS["C2"])


class AdaptiveBefore(AdaptiveRetry, validation.Before):
    pass


class AdaptiveFinal(AdaptiveRetry, validation.Final):
    # Use the same infrastructure purchase policy as the baseline.
    shop = validation.CoreSimulation.shop


def configure(tuned):
    review.MODELS["C2"] = deepcopy(BASE)
    if tuned:
        review.MODELS["C2"]["prices"].update(HULL_ADJUSTED)
        review.MODELS["C2"]["repeat"] = REPEAT_SCALE


def run(job):
    mode, strategy, seed = job
    configure(mode == "tuned")
    result = validation.run(("final" if mode == "tuned" else "before",strategy,seed,14),
                            AdaptiveFinal if mode == "tuned" else AdaptiveBefore)
    result["mode"] = mode
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers",type=int,default=6)
    parser.add_argument("--modes",nargs="+",choices=("before","tuned"),default=("before","tuned"))
    parser.add_argument("--out",type=Path,default=ROOT/"reports/ECON_C2_VERIFIED_PVE.json")
    args = parser.parse_args()
    rows=[]
    jobs=[(m,s,n) for m in args.modes for s in ("offense","defense","balanced")
          for n in (1901,1902,1903)]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for future in as_completed([pool.submit(run,job) for job in jobs]):
            row=future.result(); rows.append(row)
            args.out.write_text(json.dumps(sorted(rows,key=lambda x:(x["mode"],x["strategy"],x["seed"]))), encoding="utf-8")
            print(row["mode"],row["strategy"],row["seed"],row["final"],flush=True)


if __name__ == "__main__":
    main()
