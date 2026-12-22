"""Isolated INT-10 PvE comparisons and Pygame evidence. No player saves are read."""
import argparse
from collections import Counter
import csv
import json
from dataclasses import replace
import os
from pathlib import Path
import random
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
SLOTS = {
    "JJJJJJ": ["hunter"] * 6,
    "JJJBBB": ["hunter"] * 3 + ["bomber"] * 3,
    "JJJJLL": ["hunter"] * 4 + ["siege"] * 2,
    "JJJJJS": ["hunter"] * 5 + ["shield"],
    "JJJJJD": ["hunter"] * 5 + ["jammer"],
    "JJJJJT": ["hunter"] * 5 + ["tech"],
    "JJJSDT": ["hunter"] * 3 + ["shield", "jammer", "tech"],
    "JJBLSD": ["hunter"] * 2 + ["bomber", "siege", "shield", "jammer"],
}
SCENARIOS = {"group": (8, 1, False), "early_boss": (6, 5, True),
             "modules": (14, 10, True), "module_focus": (14, 10, True),
             "late_boss": (15, 15, True)}


def setup(fleet, build, scenario, seed):
    import campaign_system
    import pve_system as pve
    from combat_test_arena import CombatTestArena
    from skilltree_v2 import arsenal
    random.seed(seed)
    arena = CombatTestArena(SimpleNamespace())
    arena.arsenal_equipment = "late"
    arena.drone_enabled = True
    arena.drone_ranks = dict(arsenal.DRONE_PRESETS[36]) if build.startswith("D36") else {}
    arena.campaign, arena.stage, boss = SCENARIOS[scenario]
    arena.selected_kind = "boss" if boss else "normal"
    arena.selected_id = (pve.boss_cfg_for(arena.campaign, arena.stage)["type"] if boss
                         else campaign_system.PLANETS[arena.campaign]["roster"][0])
    arena.enemy_count = 1 if boss else 4
    arena.scaling = "regular"
    arena.reset()
    arena.spawn()
    c = arena.combat
    early = scenario in ("group", "early_boss")
    loadout = replace(arena._arsenal_loadout(), cannon=7 if early else 10, drive=8,
                      hull=9 if early else 12, player=35, reactor=8, hangar=7,
                      shield=8, hull_module=8, repair=8, radar=8)
    from skilltree_v2.logistics import LOGISTICS_PRESETS
    suffix = build.partition("_")[2]
    c.enable_arsenal({}, loadout, drone_ranks=arena.drone_ranks,
        bastion_ranks=arsenal.BASTION_PRESETS[36] if suffix == "B36" else None,
        commander_ranks=arsenal.COMMANDER_PRESETS[36] if suffix == "K36" else None,
        survival_ranks=arsenal.SURVIVAL_PRESETS[36] if suffix == "U36" else None,
        logistics_ranks=LOGISTICS_PRESETS[36] if suffix == "L36" else None)
    c.configure_interior_hangar(5, SLOTS[fleet])
    if scenario == "module_focus":
        c.main_fire_enabled = False
    return c


def run_case(fleet, build, scenario, seed, seconds):
    import pve_system as pve
    c = setup(fleet, build, scenario, seed)
    start_hp = c.player_hp
    boss = c.boss_ref
    phase2_seen = False
    first_module_s = all_modules_s = None
    module_total = len(boss.boss_modules) if boss else 0
    actual = Counter()
    original_damage = c._apply_enemy_damage

    def measured_damage(enemy, raw, source="cannon", module=None):
        before = module.hp if module is not None else enemy.hp
        applied = original_damage(enemy, raw, source, module=module)
        actual[source] += min(max(0., before), max(0., applied))
        return applied

    c._apply_enemy_damage = measured_damage
    dt = 1 / 30
    with patch.object(pve.SFX, "play"):
        for frame in range(round(seconds * 30)):
            t = frame * dt
            if scenario == "module_focus" and boss:
                current = c.manual_module
                if current is None or current.destroyed or not current.attackable:
                    module = next((m for m in boss.boss_modules if not m.destroyed and m.attackable), None)
                    if module:
                        c.set_manual_module(boss, module)
            if scenario not in ("modules", "module_focus") and frame % 240 == 60 and c.enemies:
                target = next((e for e in c.enemies if e.hp > 0), None)
                if target:
                    c.set_manual_target(target)
            if c.shield_guard_cd <= 0 and t >= 1:
                c.activate_shield_guard(manual=True)
            if (c.commander_runtime and c.dodge_cd <= 0 and t > 2
                    and any(p.kind == "enemy" and abs(p.x-100) < 110 and abs(p.y-270) < 50
                            for p in c.projectiles)):
                c.activate_dodge(-1)
            if (scenario not in ("modules", "module_focus") and c.drone_runtime and c.drone_runtime.stats.rank(5)
                    and frame == 180):
                c.toggle_fleet_formation()
            if c.interior_hangar.charges and c.interior_hangar.clock >= c.interior_hangar.tech_ready:
                if 0 < c.shield_guard_cd <= 1.5:
                    c.activate_hangar_tech("shield")
                elif c.max_player_hp - c.player_hp >= .03 * c.max_player_hp:
                    c.activate_hangar_tech("repair")
            c.update(dt, (100, 270), [(155, 270)])
            phase2_seen |= bool(boss and boss.boss_phase >= 2)
            if scenario == "module_focus" and module_total:
                destroyed = sum(m.destroyed for m in boss.boss_modules)
                if destroyed and first_module_s is None:
                    first_module_s = (frame + 1) * dt
                if destroyed >= module_total and all_modules_s is None:
                    all_modules_s = (frame + 1) * dt
            if c.player_hp <= 0 or c.stage_cleared:
                break
    elapsed = (frame + 1) * dt
    m, ar = c.interior_hangar.metrics, c.arena_metrics
    return dict(scenario=scenario, fleet=fleet, build=build, seed=seed,
                result="win" if c.stage_cleared else "loss" if c.player_hp <= 0 else "timeout",
                seconds=round(elapsed, 2), hp_pct=round(100*c.player_hp/start_hp, 2),
                phase2=int(phase2_seen),
                first_module_s=round(first_module_s, 2) if first_module_s is not None else "",
                all_modules_s=round(all_modules_s, 2) if all_modules_s is not None else "",
                damage=round(sum(actual.values()), 2),
                dps=round(sum(actual.values())/elapsed, 2),
                damage_sources=json.dumps({k: round(v, 2) for k, v in sorted(actual.items()) if v},
                                          separators=(",", ":")),
                module_damage=round(ar["module_damage"], 2), modules_destroyed=int(ar["modules_destroyed"]),
                hunter=round(m["hunter_damage"], 2), bomber=round(m["bomber_damage"], 2),
                siege=round(m["siege_damage"], 2), splash=round(m["splash_damage"], 2),
                prevented=round(m["prevented"], 2), jams=int(m["jams"]),
                delay_s=round(m["delay_seconds"], 2), charges_gained=int(m["charges_gained"]),
                tech_uses=int(m["tech_uses"]), tech_heal=round(c.interior_hangar.healed, 2),
                d10_strikes=int(c.drone_runtime.metrics["strike_triggers"]) if c.drone_runtime else 0,
                k8_chains=int(c.commander_runtime.metrics["chain_triggers"]) if c.commander_runtime else 0,
                k10_triggers=int(c.commander_runtime.metrics["superiority_triggers"]) if c.commander_runtime else 0,
                bastion_absorbed=round(c.bastion_runtime.metrics["absorbed"], 2) if c.bastion_runtime else 0,
                survival_heal=round(c.survival_runtime.metrics["actual"], 2) if c.survival_runtime else 0,
                supply=round(c.logistics_runtime.metrics["supply_activations"]) if c.logistics_runtime else 0)


def capture(out):
    import pygame
    import main as app
    from module_system import FortressModules
    import pve_system as pve
    pygame.init()
    pygame.display.set_mode((960, 540))
    game = app.Game()
    game.modules = FortressModules(persistence_enabled=False)
    game.modules.cosmetic_hull = 12
    game.modules.get("hangar").level = 7
    game.modules.interior_hangar_rank = 5
    game.modules.interior_hangar_slots = ["hunter", "bomber", "siege", "shield", "jammer", "tech"]
    game.modules.credits, game.modules.data_cores = 300000, 50
    game.state = game.RESEARCH
    game._fortress_navigate("ship")
    game._fortress_navigate("junction")
    game._fire("deck_select_hangar_deck")

    def shot(name):
        game._prev_state = game.state
        game._fade = 0.0
        game.draw()
        pygame.image.save(pygame.display.get_surface(), str(out / name))

    shot("hangar.png")
    game._fire("hangar_slot_0")
    game._fire("hangar_role_bomber")
    shot("hangar_auswahl.png")
    game.modules.interior_hangar_rank = 4
    game.modules.interior_hangar_slots[5] = "hunter"
    game._fire("hangar_role_tech")
    shot("hangar_ausbau.png")
    c = setup("JJBLSD", "D36", "modules", 1901)
    c.configure_interior_hangar(5, ["bomber", "siege", "shield", "jammer", "tech", "hunter"])
    with patch.object(pve.SFX, "play"):
        for _ in range(210):
            c.update(1 / 30, (100, 270), [(155, 270)])
    game.pve = c
    game.idle_mode = False
    game.show_upgrades = False
    game.state = game.PLAYING
    shot("kampf_drohnen.png")
    game._hangar_tech_open = True
    shot("kampf_technik.png")
    pygame.quit()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--capture", action="store_true")
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts/INT10_HANGAR")
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--seeds", type=int, nargs="+", default=[1729, 1901])
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--synergies", action="store_true")
    parser.add_argument("--focus", action="store_true")
    parser.add_argument("--long", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cs_int10_", ignore_cleanup_errors=True) as tmp:
        os.environ["CS_DATA_DIR"] = tmp
        if args.capture:
            capture(args.output)
            return
        scenarios = ("group", "early_boss", "modules", "late_boss")
        fleets = tuple(SLOTS)
        if args.quick:
            scenarios, fleets, args.seeds = ("group", "modules"), ("JJJJJJ", "JJBLSD"), [1729]
        builds = ("D0", "D36")
        if args.synergies:
            scenarios = ("group", "modules", "late_boss")
            fleets = ("JJJJJJ", "JJJJLL", "JJJSDT", "JJJJJT")
            builds = ("D36_B36", "D36_K36", "D36_U36", "D36_L36")
        if args.long:
            scenarios = ("late_boss",)
            fleets = ("JJJJJJ", "JJJBBB", "JJJJLL", "JJJSDT")
            builds = ("D0", "D36", "D36_B36", "D36_K36", "D36_U36", "D36_L36")
        if args.focus:
            scenarios = ("module_focus",)
            fleets = ("JJJJJJ", "JJJJLL")
            builds = ("D0", "D36")
        rows = [run_case(fleet, build, scenario, seed, args.seconds)
                for scenario in scenarios for fleet in fleets for build in builds
                for seed in args.seeds]
        path = args.output / ("lange_kaempfe.csv" if args.long else
                             "modul_fokus.csv" if args.focus else
                             "pve_synergien.csv" if args.synergies else
                             "quick.csv" if args.quick else "pve_vergleiche.csv")
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        print(f"{len(rows)} isolierte PvE-Läufe: {path}")


if __name__ == "__main__":
    main()
