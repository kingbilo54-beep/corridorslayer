"""Compare legal shipyard investment policies using the real isolated PvE loop."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch
from concurrent.futures import ProcessPoolExecutor, as_completed

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import economy_pricing
from tools.audit_bal_06_08 import (Simulation, PROPOSALS, MILESTONES, HULL_GATES,
                                    ms, pve, idle_economy, qs)

# Target hull levels and multipliers for prices of the next module purchase.
PROPOSALS["candidate"] = {
    "hull": {}, "hull_prices": economy_pricing.HULL_UPGRADE_PRICES,
    "module": economy_pricing.MODULE_PRICE_MULTIPLIERS,
    "idle_scale": .20, "active_scale": 1., "quest_scale": 1., "repeat_scale": 1.,
}
PROPOSALS["refined"] = dict(PROPOSALS["candidate"], module_by_key=economy_pricing.MODULE_PRICE_BY_KEY)
POLICIES = {
    "offense": ("kanonen", "antrieb", "reaktor", "hangar", "huelle", "schild", "radar", "reparatur"),
    "drones": ("hangar", "reaktor", "kanonen", "antrieb", "huelle", "schild", "radar", "reparatur"),
    "defense": ("huelle", "schild", "reparatur", "kanonen", "antrieb", "reaktor", "hangar", "radar"),
    "balanced": ("kanonen", "huelle", "antrieb", "schild", "reaktor", "hangar", "radar", "reparatur"),
    "hull": ("kanonen", "huelle", "reaktor", "antrieb", "schild", "hangar", "radar", "reparatur"),
}


class StrategySimulation(Simulation):
    def __init__(self, mode, strategy, seed, cache, days=30, hull_cap=12, continue_ng=False, minutes=60):
        super().__init__(mode, minutes, seed, cache, days, stop_at_campaign=not continue_ng)
        self.strategy = strategy
        self.hull_cap = hull_cap

    def shop(self):
        for _ in range(500):
            changed = False
            self.profile = self.skills.record_level(self.profile, self.player.level)
            self.milestones.set_level(self.player.level)
            for item in MILESTONES:
                reward = self.milestones.claim(item["id"])
                if reward:
                    self.reward("milestone", reward)
                    changed = True
            for scope in ("daily", "weekly"):
                for item in self.quests.active_defs(scope):
                    reward = self.quests.claim(scope, item["id"])
                    if reward:
                        self.reward(scope, reward)
                        changed = True
                reward = self.quests.claim_bonus(scope)
                if reward:
                    self.reward(scope + "_bonus", reward)
                    changed = True
            for sid in (self.skill_priority if self.skills.free_points(self.profile) else ()):
                if self.skills.quote(self.profile, sid).allowed:
                    self.profile = self.skills.buy(self.profile, sid)
                    changed = True
                    break
            ranks = dict(self.profile.ranks)
            if ranks.get("L7"):
                from skilltree_v2.logistics import LogisticsStats
                self.m.module_price_transform = LogisticsStats.resolve(
                    {k:v for k,v in ranks.items() if k.startswith("L")}, 0.).price
            else:
                self.m.module_price_transform = None

            hull = self.m.upgrade_quote("ship") if self.m.ship_hull_level < self.hull_cap else None
            gate = HULL_GATES.get(self.m.ship_hull_level + 1) if hull else None
            required = {k:n for k,n in (gate.modules if gate else ())
                        if self.m.get(k).level < n}
            primary = {"offense": ("kanonen", "antrieb"), "drones": ("hangar", "reaktor"),
                       "defense": ("huelle", "schild", "reparatur"),
                       "balanced": tuple(self.m.modules), "hull": ()}[self.strategy]
            # Balance uses the lowest level first; focused policies purchase their
            # preferred systems up to two levels above the current hull.
            if self.strategy == "balanced":
                primary = tuple(sorted(primary, key=lambda k: (self.m.get(k).level, POLICIES[self.strategy].index(k))))
            order = list(dict.fromkeys((*primary, *required, *POLICIES[self.strategy])))
            chosen = None
            if self.strategy == "hull" and hull and hull.ready:
                chosen = ("hull", None, hull)
            if chosen is None:
                for key in order:
                    level = self.m.get(key).level
                    cap = self.m.ship_hull_level + (2 if key in primary else 1)
                    if self.strategy == "hull":
                        cap = required.get(key, 1)
                    cap = max(cap, required.get(key, 1))
                    if level >= cap:
                        continue
                    q = self.m.upgrade_quote("module", key)
                    if q and q.ready:
                        chosen = ("module", key, q)
                        break
                if hull and hull.ready:
                    if chosen is None or chosen[1] not in primary:
                        chosen = ("hull", None, hull)
            if chosen:
                kind, key, q = chosen
                if kind == "hull":
                    self.m.upgrade_ship()
                    self.event("hull", "hull", q.target, q.credits, q.cores)
                else:
                    self.m.upgrade(key)
                    self.quests.record("module_upgrades")
                    self.event("module", key, q.target, q.credits, q.cores)
                self.milestones.record("upgrades")
                changed = True
            if not changed:
                return
        raise RuntimeError("shop loop")


def run_group(job):
    mode, seed, strategies, days, hz, hull_cap, continue_ng, minutes = job
    import tools.audit_bal_06_08 as audit
    audit.DT = 1. / hz
    cache, results = {}, []
    with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {"CS_DATA_DIR": temp}):
        for strategy in strategies:
            result = StrategySimulation(mode, strategy, seed, cache, days, hull_cap, continue_ng, minutes).run()
            result.update(strategy=strategy, simulation_hz=hz, hull_cap=hull_cap)
            results.append(result)
            print(mode, strategy, seed, result["first"].get("campaign_complete", "NOT REACHED"), flush=True)
    return results


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--modes", nargs="+", default=["current", "candidate"])
    ap.add_argument("--strategies", nargs="+", choices=POLICIES, default=list(POLICIES))
    ap.add_argument("--seeds", nargs="+", type=int, default=[1901, 1902, 1903])
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--minutes", type=int, default=60)
    ap.add_argument("--out", type=Path, default=ROOT/"artifacts/BAL0608_strategies.json")
    ap.add_argument("--hz", type=int, default=10)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--hull-cap", type=int, default=12, choices=range(1, 13))
    ap.add_argument("--continue-ng", action="store_true", help="Continue into NG+ until hull 12 or the day limit")
    args = ap.parse_args()
    results = []
    jobs = [(mode, seed, args.strategies, args.days, args.hz, args.hull_cap, args.continue_ng, args.minutes)
            for mode in args.modes for seed in args.seeds]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for future in as_completed([pool.submit(run_group, job) for job in jobs]):
            results.extend(future.result())
            args.out.write_text(json.dumps(results, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
