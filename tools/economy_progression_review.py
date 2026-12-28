"""Isolated economic proposals and actual 30 Hz PvE pilot runs. No saves are loaded."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
import json
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import audit_bal_06_08 as audit
from tools.champion_v2_core_audit import CoreSimulation, configure_current_prices
import economy_pricing
import upgrade_unlocks as unlock
import fortress_room_system as rooms

# These are experimental values, never imported by the game.
HULL_B = {2:300, 3:2400, 4:5500, 5:12000, 6:25000, 7:48000,
          8:90000, 9:170000, 10:300000, 11:650000, 12:1300000}
HULL_C = {2:300, 3:2000, 4:4500, 5:10000, 6:21000, 7:40000,
          8:75000, 9:140000, 10:250000, 11:550000, 12:1100000}
EXTRA_B = {4:1, 5:2, 6:3, 7:4, 8:6, 9:9, 10:12, 11:18, 12:25}
EXTRA_C = {5:1, 6:2, 7:3, 8:5, 9:7, 10:10, 11:15, 12:20}
MODELS = {
    "current": dict(prices={}, extra={}, drop=1., active=1., repeat=1., quest=1., idle=1.),
    "A": dict(prices={}, extra={}, drop=.08, active=.60, repeat=.80, quest=.80, idle=.75),
    "B": dict(prices=HULL_B, extra=EXTRA_B, drop=1., active=1., repeat=1., quest=1., idle=1.),
    "C": dict(prices=HULL_C, extra=EXTRA_C, drop=.12, active=.85, repeat=.80, quest=1., idle=.85),
}
DEFAULT_MODES = ("current","A","B","C")
# Follow-up candidate after the 14-day PvE pilot. Kept out of the main grid.
MODELS["C2"] = dict(MODELS["C"], prices=dict(HULL_C))
MODELS["C2"]["prices"].update({8:85000, 10:175000})


class ReviewSimulation(CoreSimulation):
    def __init__(self, mode, strategy, seed, cache, days, minutes=60):
        super().__init__(strategy, seed, cache, days)
        self.mode = mode
        self.minutes = minutes
        self.model = MODELS[mode]
        self.drop_remainder = 0.
        self.rules = dict(audit.PROPOSALS["current"])
        self.rules.update(
            hull={k:v/economy_pricing.HULL_UPGRADE_PRICES[k]
                  for k,v in self.model["prices"].items()},
            active_scale=self.model["active"], repeat_scale=self.model["repeat"],
            quest_scale=self.model["quest"], idle_scale=.20*self.model["idle"])

    def interior_shop(self):
        # A low rank quote alone does not grant physical access to a room.
        original = self.m.room_upgrade_quote
        def accessible_quote(key):
            if not rooms.interior_accessible(key,self.m.ship_hull_level,self.m.fortress_rooms):
                return None
            return original(key)
        with patch.object(self.m,"room_upgrade_quote",accessible_quote):
            return super().interior_shop()

    def gain(self, source, credits=0, cores=0, quantum=0, xp=0):
        if source == "active_drops":
            # Aggregate expected payouts in this experiment; retain fractional
            # credit between battles. This is not a proposed guaranteed drop.
            raw = cores * self.model["drop"] + self.drop_remainder
            cores = int(raw + 1e-9)
            self.drop_remainder = raw - cores
            self.last_drop = cores
        return super().gain(source, credits, cores, quantum, xp)

    def settle(self, sector, stage, result):
        record = self.quests.record
        def record_paid(metric, amount=1):
            return record(metric, self.last_drop if metric == "cores_earned" else amount)
        with patch.object(self.quests,"record",record_paid):
            return super().settle(sector,stage,result)

    def run(self):
        original = unlock.quote
        extra = self.model["extra"]
        def quote(modules, kind, key=None):
            q = original(modules, kind, key)
            if not q or kind != "ship":
                return q
            cores = q.cores - economy_pricing.HULL_EXTRA_CORES.get(q.target, 0) + extra.get(q.target, 0)
            req = tuple(r for r in q.requirements if r.label != "Data Cores")
            if cores:
                req += (unlock.Requirement("Data Cores", int(modules.data_cores), cores),)
            return replace(q, cores=cores, requirements=req)
        with patch.object(unlock, "quote", quote):
            return super().run()


def pilot(job):
    mode, strategy, seed, days, minutes = job
    audit.DT = 1 / 30
    configure_current_prices()
    with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {"CS_DATA_DIR": temp}):
        sim = ReviewSimulation(mode, strategy, seed, {}, days, minutes)
        r = sim.run()
        return {k:r[k] for k in ("mode","seed","days","first","earned","spent",
                                 "wins","losses","repeats","final")} | {
                    "strategy":strategy, "minutes":minutes, "xp_by_day":dict(sim.xp_by_day)}


def run_pilots(args):
    jobs = [(m,s,seed,args.days,args.minutes) for m in args.modes
            for s in args.strategies for seed in args.seeds]
    rows = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for future in as_completed([pool.submit(pilot, job) for job in jobs]):
            row = future.result()
            rows.append(row)
            args.out.write_text(json.dumps(sorted(rows, key=lambda x:(x["mode"],x["strategy"],x["seed"])),
                                           indent=2), encoding="utf-8")
            print(row["mode"],row["strategy"],row["seed"],row["final"],flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--modes", nargs="+", default=list(DEFAULT_MODES))
    p.add_argument("--strategies", nargs="+", default=["balanced"])
    p.add_argument("--seeds", nargs="+", type=int, default=[1901,1902,1903])
    p.add_argument("--days", type=int, default=1)
    p.add_argument("--minutes", type=int, default=60)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--out", type=Path, default=ROOT/"reports/ECON_PVE_PILOT.json")
    run_pilots(p.parse_args())


if __name__ == "__main__":
    main()
