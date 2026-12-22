"""Compare crafted weapons using the regular campaign PvE update path."""
import argparse
from collections import Counter
import csv
from dataclasses import replace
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
from skilltree_v2 import arsenal

PROFILES = {
    "research_entry": (9, 1, arsenal.Loadout(cannon=5, drive=5, hull=9, player=16,
        reactor=4, hangar=3, shield=5, hull_module=5, repair=3)),
    "mid_boss": (11, 10, arsenal.Loadout(cannon=8, drive=8, hull=10, player=30,
        reactor=7, hangar=5, shield=7, hull_module=8, repair=6)),
    "finale": (15, 15, arsenal.Loadout(cannon=11, drive=10, hull=12, player=45,
        reactor=9, hangar=7, shield=9, hull_module=10, repair=8)),
}
VARIANTS = {"standard": ("standard", None, None), "pressure": ("F01", None, None),
            "thermal": ("F02", None, None), "pressure_adhesive": ("F01", "F03", None)}
DEVICES = {"standard_fleet": ("standard", None, None),
           "thermal_fleet": ("F02", None, None),
           "relay": ("F02", None, "F04"), "field": ("standard", None, "F05"),
           "ricochet": ("F01", "F06", None), "mine": ("F02", None, "F07"),
           "magazine": ("F01", "F09", None), "staff": ("F02", None, "F10")}


def run(profile, variant, seed, seconds, fps=30, arsenal_rank=0, devices=False):
    sector, stage, equipment = PROFILES[profile]
    weapon, ammo, aux = (DEVICES if devices else VARIANTS)[variant]
    random.seed(seed)
    c = pve.PvECombat(is_idle=False, campaign_id=sector, stage_id=stage, ship_level=equipment.hull)
    c.enable_arsenal(arsenal.PRESETS[arsenal_rank] if arsenal_rank else {}, equipment, drone_ranks={})
    c.configure_research({"weapon": weapon, "ammo": ammo, "aux": aux})
    if devices:
        c.configure_interior_hangar(2, ["bomber"] + ["hunter"] * 5)
    next_control = 0.
    hybrid_mines = []
    damage = Counter()
    original = c._apply_enemy_damage

    def measured(target, raw, source="cannon", module=None, **kw):
        before = module.hp if module is not None else target.hp
        applied = original(target, raw, source, module=module, **kw)
        damage[source] += min(max(0., before), max(0., applied))
        return applied

    c._apply_enemy_damage = measured
    with patch.object(pve.SFX, "play"):
        for frame in range(round(seconds*fps)):
            rt = c.research
            if ammo == "F09" and rt.mode != "hybrid" and rt.mode_ready <= rt.clock:
                c.research_action("mode")
            if ammo and c.research.clock >= c.research.ammo_ready and not c.research.ammo_armed:
                c.research_action("arm")
            if aux and rt.clock >= next_control:
                next_control = rt.clock + .5
                if aux == "F05":
                    for shot in c.projectiles:
                        if shot.kind != "enemy" or shot.vx >= 0 or shot.cancelled:
                            continue
                        eta = (100. - shot.x) / (shot.vx * shot.speed)
                        if 0 <= eta <= 1.5 and abs(shot.y + shot.vy * shot.speed * eta - 270.) <= 60:
                            c.research_action("field")
                            break
                if aux in ("F04", "F10"):
                    if not rt.relay_valid(c, rt.secondary):
                        c.research_action("secondary")
                    if aux == "F10":
                        if not c.research_action("hybrid_mine") and rt.shared_left < 2:
                            c.research_action("relay")
                    else:
                        c.research_action("relay")
                if aux == "F07":
                    c.research_action("mine")
            if c.shield_guard_cd <= 0:
                c.activate_shield_guard()
            c.update(1./fps, (100., 270.), [(155., 270.)])
            if rt.mine and rt.mine["hybrid"] and not any(m is rt.mine for m in hybrid_mines):
                hybrid_mines.append(rt.mine)
            if c.stage_cleared or c.is_defeated:
                break
    return {"profile": profile, "variant": variant, "seed": seed, "fps": fps,
            "arsenal_sp": arsenal_rank, "result": "win" if c.stage_cleared else
            "loss" if c.is_defeated else "timeout", "seconds": round((frame+1)/fps, 2),
            "hull_pct": round(100*c.player_hp/c.max_player_hp, 2),
            "main_dps_theory": round(c.cannon_dps(), 2),
            "cannon_damage": round(damage["cannon"] + damage["research_beam"], 2),
            "drone_damage": round(damage["drone"] + damage["drone_strike"], 2),
            "device_damage": round(sum(v for k,v in damage.items()
                                      if k.startswith("research_") and k != "research_beam"), 2),
            "ammo_fired": c.research.metrics["ammo_fired"],
            **({"relay_uses": c.research.metrics["relay_uses"],
                "relay_ticks": c.research.metrics["relay_ticks"],
                "mine_detonations": c.research.metrics["mine_detonations"],
                "hybrid_mines": len(hybrid_mines),
                "field_absorbed": round(c.research.metrics["field_absorbed"], 2)}
               if devices else {})}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=180.)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--seeds", type=int, nargs="+", default=[1729, 1901])
    parser.add_argument("--sp", type=int, choices=[0, 6, 18, 36], default=6)
    parser.add_argument("--devices", action="store_true", help="Compare devices with identical bomber fleets")
    parser.add_argument("--profiles", nargs="+", choices=list(PROFILES), default=list(PROFILES))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    variants = DEVICES if args.devices else VARIANTS
    rows = [run(p, v, s, args.seconds, args.fps, args.sp, args.devices)
            for p in args.profiles for s in args.seeds for v in variants]
    args.output = args.output or ROOT/"artifacts/INT08_09"/(
        "device_comparison.csv" if args.devices else "pve_comparison.csv")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
