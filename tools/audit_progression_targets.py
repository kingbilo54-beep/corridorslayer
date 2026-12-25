"""Isolated 30 Hz economy comparison. Never opens player saves."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import tools.audit_bal_06_08 as audit
import tools.simulate_bal_06_08_strategies as strategies
from upgrade_unlocks import module_limit

PROPOSED_HULL = {2: 300, 3: 16000, 4: 26000, 5: 39000, 6: 56000,
                 7: 82000, 8: 125000, 9: 230000, 10: 340000,
                 11: 350000, 12: 900000}
PROPOSED_INCOME = dict(active_scale=1., quest_scale=1., repeat_scale=1., idle_scale=.20)
PROPOSED_MODULE_FACTOR = .80


class TargetSimulation(strategies.StrategySimulation):
    interior = False

    def buy_optional(self):
        if not self.interior:
            return
        # A specific optional interior path, bought only when the real quote permits.
        for key in ("command", "lab", "production", "hangar"):
            if key == "hangar":
                q = self.m.hangar_interior_quote()
                if not q or q["rank"] != 2 or self.m.ship_hull_level < q["hull"] \
                        or self.m.credits < q["credits"] or self.m.data_cores < q["cores"]:
                    continue
                self.m.upgrade_interior_hangar()
                target = q["rank"]
            else:
                q = self.m.room_upgrade_quote(key)
                target = (q.get("rank", self.m.fortress_rooms.get(key, 0) + 1) if q else 0)
                if not q or target != (2 if key == "command" else 1) \
                        or self.m.room_upgrade_requirements(q):
                    continue
                self.m.upgrade_room(key)
            self.event("room", key, target, q["credits"], q["cores"])

    def base_shop(self):
        # The older hull-only policy omitted the documented one-of gate.
        # Choose the cheapest currently reachable alternative for that policy.
        gates = strategies.HULL_GATES
        if self.strategy != "hull":
            return super().shop()
        adjusted = {}
        for target, gate in gates.items():
            if gate.alternatives:
                def cost(option):
                    key, level = option
                    return sum(self.m.module_upgrade_price(key, i)
                               for i in range(self.m.get(key).level, level))
                choice = min(gate.alternatives, key=cost)
                gate = replace(gate, modules=gate.modules + (choice,))
            adjusted[target] = gate
        strategies.HULL_GATES = adjusted
        try:
            return super().shop()
        finally:
            strategies.HULL_GATES = gates

    def shop(self):
        self.buy_optional()
        for _ in range(100):
            self.base_shop()
            if self.strategy != "hull":
                break
            hull = self.m.ship_hull_level
            # Hull-first still buys a minimum viable combat loadout after hull gates.
            floors = (("kanonen", hull + 1), ("schild", hull - 2),
                      ("huelle", hull - 2), ("antrieb", hull - 2))
            for key, floor in floors:
                if self.m.get(key).level >= min(max(1, floor), module_limit(hull, key)):
                    continue
                q = self.m.upgrade_quote("module", key)
                if q and q.ready:
                    self.m.upgrade(key)
                    self.quests.record("module_upgrades")
                    self.milestones.record("upgrades")
                    self.event("module", key, q.target, q.credits, q.cores)
                    break
            else:
                break
        else:
            raise RuntimeError("support shop loop")
        self.buy_optional()

    def settle(self, sector, stage, result):
        super().settle(sector, stage, result)
        # Stop on the first campaign completion once R10 is also reached.
        if "campaign_complete" in self.first and self.m.ship_hull_level >= 10:
            self.stop_at_campaign = True


def run_seed(seed, output, max_days, modes, policies, prices, income, interior, module_factor=1.):
    audit.DT = 1 / 30
    # Compare against the actual current prices, not the pre-BAL legacy curves.
    audit.ORIGINAL_MODULE_PRICE = audit.ms.module_upgrade_cost
    audit.ORIGINAL_HULL_PRICE = audit.ms.FortressModules.ship_upgrade_cost
    audit.PROPOSALS["targets"] = dict(audit.PROPOSALS["current"], hull_prices=prices,
                                      module={n: module_factor for n in range(2, 28)}, **income)
    cache, results = {}, []
    with tempfile.TemporaryDirectory() as temp:
        os.environ["CS_DATA_DIR"] = temp
        for mode in modes:
            for policy in policies:
                sim = TargetSimulation(mode, policy, seed, cache, max_days, 10, True, 60)
                sim.interior = interior
                result = sim.run()
                # Keep the campaign result, hull purchase timeline and source ledger.
                compact = {k: result[k] for k in ("mode", "seed", "first", "days", "earned",
                           "spent", "fights", "wins", "losses", "repeats", "final")}
                compact["strategy"] = policy
                compact["purchases"] = result["events"]
                results.append(compact)
                Path(output).mkdir(parents=True, exist_ok=True)
                Path(output, f"seed_{seed}.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
                print(seed, mode, policy, result["first"].get("campaign_complete", {}).get("minutes"),
                      result["final"], flush=True)
    return seed


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=ROOT / "artifacts" / "progression_targets")
    p.add_argument("--days", type=int, default=16)
    p.add_argument("--seeds", type=int, nargs="+", default=[1901, 1902, 1903])
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--modes", nargs="+", choices=("current", "targets"), default=["current", "targets"])
    p.add_argument("--strategies", nargs="+", choices=strategies.POLICIES, default=list(strategies.POLICIES))
    p.add_argument("--hull-prices", type=json.loads, default=PROPOSED_HULL,
                   help="JSON object with target levels and proposed prices")
    p.add_argument("--income", type=json.loads, default=PROPOSED_INCOME,
                   help="Process-local income factors")
    p.add_argument("--interior", action="store_true", help="Spend on selected optional rooms")
    p.add_argument("--module-factor", type=float, default=PROPOSED_MODULE_FACTOR, help="Proposed module list-price factor")
    p.add_argument("--parallel-policies", action="store_true", help="Distribute policies as well as seeds")
    p.add_argument("--resume", action="store_true", help="Reuse completed results from the same configuration")
    args = p.parse_args()
    prices = {int(k): int(v) for k, v in args.hull_prices.items()}
    if args.parallel_policies:
        args.output.mkdir(parents=True, exist_ok=True)
        existing = {}
        for seed in args.seeds:
            path = args.output / f"seed_{seed}.json"
            rows = json.loads(path.read_text(encoding="utf-8")) if args.resume and path.exists() else []
            existing[seed] = {(r["mode"], r["strategy"]): r for r in rows}
        with tempfile.TemporaryDirectory() as temp, ProcessPoolExecutor(max_workers=args.workers) as pool:
            jobs = {}
            for seed in args.seeds:
                for policy in args.strategies:
                    modes = [m for m in args.modes if (m, policy) not in existing[seed]]
                    if modes:
                        folder = Path(temp) / str(seed) / policy
                        job = pool.submit(run_seed, seed, str(folder), args.days, modes,
                                          [policy], prices, args.income, args.interior, args.module_factor)
                        jobs[job] = (seed, folder)
            for job in as_completed(jobs):
                seed, folder = jobs[job]
                job.result()
                for row in json.loads((folder / f"seed_{seed}.json").read_text(encoding="utf-8")):
                    existing[seed][row["mode"], row["strategy"]] = row
                rows = [existing[seed][m, s] for m in args.modes for s in args.strategies
                        if (m, s) in existing[seed]]
                (args.output / f"seed_{seed}.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
        return
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        jobs = [pool.submit(run_seed, seed, str(args.output.resolve()), args.days,
                            args.modes, args.strategies, prices, args.income, args.interior,
                            args.module_factor) for seed in args.seeds]
        for job in as_completed(jobs):
            print("Completed seed", job.result(), flush=True)


if __name__ == "__main__":
    main()
