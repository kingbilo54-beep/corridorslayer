"""Isolated 30 Hz campaign economy audit for the Champion V2 proposal."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import interior_research as research
import tools.audit_bal_06_08 as audit
from tools.simulate_bal_06_08_strategies import StrategySimulation


class ContextCache:
    def __init__(self, shared):
        self.shared, self.context = shared, ""

    def __contains__(self, key):
        return (self.context, key) in self.shared

    def __getitem__(self, key):
        return self.shared[self.context, key]

    def __setitem__(self, key, value):
        self.shared[self.context, key] = value


class CoreSimulation(StrategySimulation):
    """Use real room/research transactions; do not summon or change combat stats."""
    def __init__(self, strategy, seed, cache, days):
        super().__init__("current", strategy, seed, cache, days=days,
                         hull_cap=12, continue_ng=True, minutes=60)
        self.xp_by_day = Counter()
        self.cache = ContextCache(cache)

    def battle(self, sector, stage, attempt):
        m = self.m
        levels = m.fortress_rooms
        load = research.view(m.interior_research, self.now)["loadout"]
        self.cache.context = json.dumps([
            levels, load, m.interior_energy_config, m.interior_command_loadout,
            m.interior_crew, m.interior_hangar_slots, m.hangar_interior_rank
        ], sort_keys=True)
        cls = audit.pve.PvECombat
        original = cls.enable_arsenal

        def configure(combat, *args, **kwargs):
            result = original(combat, *args, **kwargs)
            combat.configure_interior_command(m.command_interior_rank, m.interior_command_loadout)
            combat.configure_interior_crew(m.interior_crew, levels.get("crew_quarters", 0))
            combat.configure_research(load)
            combat.configure_interior_energy(levels.get("reactor_chamber", 0),
                levels.get("defense_center", 0), m.interior_energy_config)
            combat.configure_interior_hangar(m.hangar_interior_rank, m.interior_hangar_slots)
            return result

        with patch.object(cls, "enable_arsenal", configure):
            return super().battle(sector, stage, attempt)

    def gain(self, source, credits=0, cores=0, quantum=0, xp=0):
        if xp and source == "mission":
            day = int((self.now - audit.BASE_TIME) // audit.DAY) + 1
            self.xp_by_day[day] += int(xp)
        return super().gain(source, credits, cores, quantum, xp)

    def settle(self, sector, stage, result):
        if result["won"]:
            self.m.research_mission_win(sector, stage, self.now)
        return super().settle(sector, stage, result)

    def interior_shop(self):
        m = self.m
        research.settle(m.interior_research, self.now)
        # Prioritize the lab and fabrication; later add combat rooms.
        for key in ("lab", "production", "command", "defense_center",
                    "reactor_chamber", "navigation_center", "crew_quarters"):
            q = m.room_upgrade_quote(key)
            if q and not m.room_upgrade_requirements(q):
                m.upgrade_room(key)
                self.event("room", key, q.get("rank", m.fortress_rooms[key]), q["credits"], q["cores"])
        q = m.hangar_interior_quote()
        if q and m.ship_hull_level >= q["hull"] and m.credits >= q["credits"] and m.data_cores >= q["cores"]:
            m.upgrade_interior_hangar()
            self.event("room", "hangar", q["rank"], q["credits"], q["cores"])
        state = m.interior_research
        for key, t in research.TECH.items():
            if key in state["researched"] and key not in state["inventory"]:
                if m.credits >= t.craft_credits and m.data_cores >= t.craft_cores:
                    try:
                        m.research_action("craft", key, now=self.now, persist=False)
                    except ValueError:
                        continue
                    self.event("craft", key, 1, t.craft_credits, t.craft_cores)
        state = m.interior_research
        # Equip one compatible crafted set, using the real slot validator.
        weapon = "F02" if self.strategy == "balanced" else "F01"
        if weapon in state["inventory"]:
            if state["loadout"]["weapon"] != weapon:
                if state["loadout"]["ammo"]:
                    m.research_action("equip", None, slot="ammo", now=self.now, persist=False)
                if state["loadout"]["aux"] == "F04":
                    m.research_action("equip", None, slot="aux", now=self.now, persist=False)
                m.research_action("equip", weapon, slot="weapon", now=self.now, persist=False)
            secondary = "F04" if weapon == "F02" else "F03"
            slot = "aux" if weapon == "F02" else "ammo"
            if secondary in state["inventory"] and state["loadout"][slot] != secondary:
                m.research_action("equip", secondary, slot=slot, now=self.now, persist=False)
        if not state["project"]:
            for key, t in research.TECH.items():
                if key in state["researched"] or research.requirements(
                    key, state, m.ship_hull_level, m.fortress_rooms, m.hangar_interior_rank):
                    continue
                if m.credits >= t.credits and m.data_cores >= t.cores:
                    m.research_action("start", key, now=self.now, persist=False)
                    self.event("research", key, 1, t.credits, t.cores)
                    break

    def shop(self):
        # Defense keeps ship development first; other policies buy affordable
        # interior opportunities before discretionary module purchases.
        if self.strategy != "defense":
            self.interior_shop()
        super().shop()
        self.interior_shop()


def configure_current_prices():
    # The generic audit defaults to legacy prices; select current list prices.
    audit.ORIGINAL_MODULE_PRICE = audit.ms.module_upgrade_cost
    audit.ORIGINAL_HULL_PRICE = audit.ms.FortressModules.ship_upgrade_cost


def run_one(seed, strategy, days):
    audit.DT = 1 / 30
    configure_current_prices()
    with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {"CS_DATA_DIR": temp}):
        sim = CoreSimulation(strategy, seed, {}, days)
        r = sim.run()
        result = {k: r[k] for k in ("seed", "days", "earned", "spent", "first",
                                     "wins", "losses", "repeats", "final")}
        result.update(strategy=strategy, xp_by_day=dict(sim.xp_by_day))
        print(f"{seed} {strategy} {r['final']}", flush=True)
        return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--days", type=int, default=30)
    p.add_argument("--workers", type=int, default=9)
    p.add_argument("--seeds", nargs="+", type=int, default=[1901, 1902, 1903])
    p.add_argument("--out", type=Path, default=ROOT / "reports/CHM08_CORE_PVE.json")
    args = p.parse_args()
    rows = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        jobs = [pool.submit(run_one, seed, strategy, args.days) for seed in args.seeds
                for strategy in ("offense", "balanced", "defense")]
        for job in as_completed(jobs):
            rows.append(job.result())
            args.out.write_text(json.dumps(sorted(rows, key=lambda x: (x["seed"], x["strategy"])),
                                          indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
