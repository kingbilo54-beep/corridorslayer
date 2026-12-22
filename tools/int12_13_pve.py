"""Compare reactor/defense configurations in the regular headless PvE update."""
import argparse
from collections import Counter
import csv
import os
from pathlib import Path
import random
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pve_system as pve
from skilltree_v2 import arsenal, logistics
from tools.int08_09_pve import PROFILES

SCENARIOS = {
    "baseline": (0, 0, [0,0,0], [], None),
    "offense": (2, 3, [4,4,0], ["kinetic","beam"], None),
    "defense": (2, 3, [2,2,4], ["shock","beam"], None),
    "dynamic": (2, 3, [3,3,2], ["kinetic","shock"], "command"),
}


def run(profile, scenario, seed, seconds, fps=30, nexus="full", fleet="hunters"):
    sector, _, equipment = PROFILES["finale"]
    stage = 15 if profile == "finale" else 14
    rr, dr, allocation, systems, reserve = SCENARIOS[scenario]
    random.seed(seed)
    c = pve.PvECombat(is_idle=False, campaign_id=sector, stage_id=stage,
                      ship_level=equipment.hull)
    full = nexus == "full"
    c.enable_arsenal(arsenal.PRESETS[36] if full else {}, equipment,
                     drone_ranks=arsenal.DRONE_PRESETS[24] if full else {},
                     bastion_ranks=arsenal.BASTION_PRESETS[12] if full else {},
                     survival_ranks=arsenal.SURVIVAL_PRESETS[6] if full else {},
                     commander_ranks=arsenal.COMMANDER_PRESETS[6] if full else {},
                     logistics_ranks=logistics.LOGISTICS_PRESETS[6] if full else {})
    roles = ["hunter"]*6 if fleet == "hunters" else ["hunter","hunter","bomber","shield","jammer","tech"]
    c.configure_interior_hangar(5, roles)
    c.configure_research({"weapon":"standard", "ammo":None, "aux":"F11" if reserve else None})
    c.configure_interior_command(5, ["focus", "total", "bastion"])
    c.configure_interior_energy(rr, dr, {"allocation":allocation, "defense":systems,
                                       "reserve_mode":reserve or "field"})
    damage = Counter()
    incoming = Counter()
    original = c._apply_enemy_damage

    def measured(target, raw, source="cannon", module=None, **kw):
        before = module.hp if module is not None else target.hp
        applied = original(target, raw, source, module=module, **kw)
        damage[source] += min(max(0., before), max(0., applied))
        return applied

    def received(raw, applied):
        incoming["raw"] += max(0., raw)
        incoming["booked"] += max(0., applied)

    c._apply_enemy_damage = measured
    c.record_player_damage_taken = received
    transferred = set()
    next_defense = 1.
    index = 0
    with patch.object(pve.SFX, "play"):
        for frame in range(round(seconds*fps)):
            t = frame/fps
            if scenario == "dynamic":
                for when, src, dst in ((10., 1, 0), (24., 2, 1)):
                    if t >= when and when not in transferred and c.energy_transfer(src, dst):
                        transferred.add(when)
            if systems and t >= next_defense:
                key = systems[index % len(systems)]
                if c.energy_activate(key):
                    index += 1
                    next_defense = t+8.
                else:
                    next_defense = t+.5
            if c.shield_guard_cd <= 0:
                c.activate_shield_guard()
            cmd = c.command_room
            if cmd and not cmd.active:
                target = next((e for e in c.enemies if e.hp > 0 and not getattr(e, "transforming", False)), None)
                if target:
                    if reserve and c.energy_room and c.energy_room.can_reserve("command"):
                        c.activate_interior_command("focus", target=target, use_reserve=True)
                    elif cmd.points >= 65:
                        c.activate_interior_command("total")
                    else:
                        c.activate_interior_command("focus", target=target)
            c.update(1./fps, (100.,270.), [(155.,270.)])
            if c.stage_cleared or c.is_defeated:
                break
    metrics = c.energy_room.metrics if c.energy_room else Counter()
    return {"profile":profile, "scenario":scenario, "seed":seed, "fps":fps,
            "nexus":nexus, "fleet":fleet,
            "result":"win" if c.stage_cleared else "loss" if c.is_defeated else "timeout",
            "seconds":round((frame+1)/fps,2), "hull_pct":round(100*c.player_hp/c.max_player_hp,2),
            "cannon":round(damage["cannon"]+damage["arsenal_splash"]+damage["arsenal_pierce"],2),
            "drones":round(damage["drone"]+damage["drone_strike"],2),
            "other":round(sum(damage.values())-damage["cannon"]-damage["arsenal_splash"]
                          -damage["arsenal_pierce"]-damage["drone"]-damage["drone_strike"],2),
            "incoming_raw":round(incoming["raw"],2), "incoming_booked":round(incoming["booked"],2),
            "kinetic_prevented":round(metrics["prevented_kinetic"],2),
            "beam_prevented":round(metrics["prevented_beam"],2),
            "shock_prevented":round(metrics["prevented_shock"],2),
            "transfers":metrics["transfers"], "reserve_commands":metrics["reserve_command"]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=120.)
    parser.add_argument("--seeds", type=int, nargs="+", default=[1729,1901])
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--nexus", choices=("full","none"), default="full")
    parser.add_argument("--fleet", choices=("hunters","mixed"), default="hunters")
    parser.add_argument("--output", type=Path, default=ROOT/"artifacts/INT12_13/pve_comparison.csv")
    args = parser.parse_args()
    rows = []
    for profile in ("normal", "finale"):
        for seed in args.seeds:
            for scenario in SCENARIOS:
                row = run(profile, scenario, seed, args.seconds, args.fps, args.nexus, args.fleet)
                rows.append(row)
                print(row, flush=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
