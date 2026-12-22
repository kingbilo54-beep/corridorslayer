"""Reproducible INT-11 comparisons using the live PvE update in the test arena."""
import argparse
from collections import Counter
import csv
import json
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

import interior_command as cmd
import pve_system as pve
from combat_test_arena import CombatTestArena, representative_encounter
from skilltree_v2 import arsenal

SCENARIOS = ("group", "ranged", "early_boss", "armor", "modules", "late_boss")
VARIANTS = ("none", *cmd.COMMANDS, "fleet_protect", "fleet_jam")
MIXED = ["hunter", "bomber", "siege", "shield", "jammer", "tech"]


NEXUS = {
    "none": {},
    "arsenal": {"A": 36}, "drones": {"D": 36}, "bastion": {"B": 36},
    "survival": {"U": 36}, "commander": {"K": 36}, "logistics": {"L": 36},
    "mixed90": {"A": 36, "D": 36, "B": 12, "L": 6},
}


def setup(scenario, seed, nexus="none", champions=False):
    random.seed(seed)
    arena = CombatTestArena(SimpleNamespace())
    arena.arsenal_equipment = "mid" if scenario in ("group", "ranged", "early_boss") else "late"
    arena.drone_enabled = True
    arena.drone_ranks = {}
    if scenario in ("group", "ranged"):
        arena.campaign, arena.stage = 8, 1
        arena.selected_kind = "normal"
        arena.selected_id = "carrier" if scenario == "ranged" else "eye"
        arena.enemy_count = 4
    else:
        if scenario == "armor":
            arena.campaign, arena.stage = representative_encounter("colossal_armadillo")
            arena.selected_id = "colossal_armadillo"
        elif scenario == "modules":
            arena.campaign, arena.stage = 14, 10
            arena.selected_id = (pve.boss_cfg_for(14, 10) or {})["type"]
        elif scenario == "early_boss":
            arena.campaign, arena.stage = 8, 5
            arena.selected_id = (pve.boss_cfg_for(6, 5) or {})["type"]
        else:
            arena.campaign, arena.stage = 15, 15
            arena.selected_id = (pve.boss_cfg_for(15, 15) or {})["type"]
        arena.selected_kind, arena.enemy_count = "boss", 1
    arena.scaling = "regular"
    arena.reset()
    arena.spawn()
    c = arena.combat
    # Fixed, attainable reference builds, identical within each comparison.
    if scenario == "armor":
        loadout = arsenal.Loadout(cannon=6, drive=7, hull=8, player=18, reactor=7,
                                  hangar=6, shield=7, hull_module=8, repair=7, radar=7)
    elif scenario in ("modules", "late_boss"):
        loadout = arsenal.Loadout(cannon=10 if scenario == "modules" else 11,
            drive=9, hull=9 if scenario == "modules" else 10, player=45, reactor=9,
            hangar=7, shield=8, hull_module=8, repair=8, radar=8)
    else:
        loadout = arsenal.Loadout(cannon=6, drive=7, hull=8, player=20, reactor=7,
                                  hangar=6, shield=7, hull_module=8, repair=7, radar=7)
    from skilltree_v2 import logistics
    presets = {"A": arsenal.PRESETS, "D": arsenal.DRONE_PRESETS, "B": arsenal.BASTION_PRESETS,
               "U": arsenal.SURVIVAL_PRESETS, "K": arsenal.COMMANDER_PRESETS,
               "L": logistics.LOGISTICS_PRESETS}
    groups = {k: presets[k][v] for k, v in NEXUS[nexus].items()}
    if champions:
        from dataclasses import replace
        from rpg_config import HEROES
        stats = [h["stats"] for h in HEROES]
        loadout = replace(loadout, champions=tuple((s["dmg_mult"], s["rate_mult"]) for s in stats),
                          champion_hp=sum(s.get("hp", 0) for s in stats))
    c.enable_arsenal(groups.get("A", {}), loadout, drone_ranks=groups.get("D", {}),
        bastion_ranks=groups.get("B"), survival_ranks=groups.get("U"),
        commander_ranks=groups.get("K"), logistics_ranks=groups.get("L"))
    if champions:
        from rpg_config import CHAMPION_SKILLS
        c.champ_skills = [dict(CHAMPION_SKILLS[k], key=k) for k in ("nova", "lyra", "ingenieur")]
        c.champ_cd = [0.] * len(c.champ_skills)
    c.configure_interior_hangar(5, MIXED)
    if scenario == "modules" and c.enemies:
        boss = c.enemies[0]
        if boss.boss_modules:
            c.set_manual_module(boss, boss.boss_modules[0])
    return c


def play(scenario, variant, seed, limit, nexus="none", champions=False):
    c = setup(scenario, seed, nexus, champions)
    key = "fleet" if variant.startswith("fleet_") else variant
    mode = {"fleet_protect": "protect", "fleet_jam": "jam"}.get(variant, "attack")
    loadout = [] if key == "none" else ["focus", "emergency"] if key == "emergency" else [key]
    c.configure_interior_command(5, loadout)
    sources = Counter()
    original = c._apply_enemy_damage

    def measured(enemy, raw, source="cannon", module=None, **kw):
        hp = module.hp if module is not None else enemy.hp
        applied = original(enemy, raw, source, module=module, **kw)
        sources[source] += min(max(0., hp), max(0., applied))
        return applied

    c._apply_enemy_damage = measured
    start_hp, dt, phases = c.max_player_hp, 1/30, set()
    with patch.object(pve.SFX, "play"):
        for frame in range(round(limit / dt)):
            t = frame * dt
            targets = c._command_targets()
            if scenario == "modules" and targets:
                boss = targets[0]
                module = next((m for m in boss.boss_modules if not m.destroyed and m.attackable), None)
                if module and c.manual_module is not module:
                    c.set_manual_module(boss, module)
                elif module is None and c.manual_module is not None:
                    c.set_manual_target(None)
                    c.set_manual_target(boss)
            if key != "none" and targets:
                target = next((e for e in targets if key != "decoy" or c._command_decoy_eligible(e)), None)
                alt = next((e for e in targets if e is not target), None)
                args = dict(target=target, alternate=alt, point=(target.x, target.y) if target else None)
                if scenario == "modules" and key in ("focus", "analysis") and target is c.manual_target:
                    args["module"] = c.manual_module
                    if key == "analysis" and target and len(target.boss_modules) > 1:
                        other = next((m for m in target.boss_modules if not m.destroyed and m is not c.manual_module), None)
                        if other:
                            args["alternate"], args["alternate_module"] = target, other
                use = True
                if key == "bastion":
                    use = c.player_hp <= .45 * start_hp
                elif key == "counter":
                    use = bool(c.shield_guard_cd <= 0 and t >= 1)
                elif key == "fleet":
                    args["mode"] = mode
                elif key == "emergency":
                    if "focus" not in c.command_room.ready:
                        c.activate_interior_command("focus", target=target)
                    args["reset_key"] = "focus"
                    use = t >= 7
                if use and not c.activate_interior_command(key, preview=True, **args):
                    c.activate_interior_command(key, **args)
            if champions and targets:
                # The same champion policy is used on both sides of each pair.
                for i in (0, 1, 2):
                    if i != 2 or c.player_hp < .75 * c.max_player_hp:
                        c.activate_champ_skill(i)
            # Same defensive policy and aiming for every variant.
            if t >= 1 and c.shield_guard_cd <= 0:
                c.activate_shield_guard(manual=True)
            c.update(dt, (100, 270), [(155, 270)])
            phases.update((id(e), e.boss_phase) for e in c.enemies if e.is_boss)
            if c.stage_cleared or c.is_defeated:
                break
    seconds = (frame+1)*dt
    runtime = c.command_room
    return dict(scenario=scenario, variant=variant, seed=seed,
                result="win" if c.stage_cleared else "loss" if c.is_defeated else "timeout",
                seconds=round(seconds, 3), hull_pct=round(100*c.player_hp/start_hp, 2),
                phase2=int(any(p == 2 for _, p in phases)),
                damage=round(sum(sources.values()), 2),
                sources=json.dumps({k: round(v, 2) for k, v in sorted(sources.items()) if v}),
                commands=json.dumps(dict(runtime.metrics), sort_keys=True),
                debt=round(runtime.debt, 2), points=round(runtime.points, 2),
                modules=int(c.modules_destroyed))


def capture(out):
    import pygame
    import main as app
    from module_system import FortressModules
    pygame.init()
    pygame.display.set_mode((960, 540))
    game = app.Game()
    game.modules = FortressModules(persistence_enabled=False)
    game.modules.cosmetic_hull = 12
    game.modules.fortress_rooms["command"] = 5
    game.modules.interior_command_loadout = ["focus", "fleet", "bastion"]
    game.modules.credits, game.modules.data_cores = 180000, 42
    game.state = game.RESEARCH
    game._fortress_navigate("ship")
    game._fortress_navigate("junction")
    game._fire("room_select_command")

    def shot(name):
        game._prev_state = game.state
        game._fade = 0.
        game.draw()
        pygame.image.save(pygame.display.get_surface(), str(out / name))

    shot("kommando_raum.png")
    game._fire("cmd_room_page")
    shot("kommando_raum_seite2.png")
    c = setup("late_boss", 1901)
    c.configure_interior_command(5, game.modules.interior_command_loadout)
    game.pve, game.idle_mode, game.show_upgrades = c, False, False
    with patch.object(pve.SFX, "play"):
        for _ in range(600):
            if c._command_targets():
                break
            c.update(1/30, (100, 270), [(155, 270)])
    game.state = game.PLAYING
    game._command_hud_key = ""
    shot("kampf_befehlswahl.png")
    game._command_hud_key = "focus"
    shot("kampf_zielwahl.png")
    game._command_hud_key = None
    with patch.object(pve.SFX, "play"):
        c.activate_interior_command("focus", target=c.enemies[0])
        for _ in range(90):
            c.update(1/30, (100, 270), [(155, 270)])
    shot("kampf_fokus.png")
    pygame.quit()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--capture", action="store_true")
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts/INT11_KOMMANDO")
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--seeds", type=int, nargs="+", default=[1729, 1901])
    parser.add_argument("--scenarios", nargs="+", choices=SCENARIOS, default=SCENARIOS)
    parser.add_argument("--variants", nargs="+", choices=VARIANTS, default=VARIANTS)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cs_int11_", ignore_cleanup_errors=True) as tmp:
        os.environ["CS_DATA_DIR"] = tmp
        if args.capture:
            capture(args.output)
            return
        rows = [play(sc, v, seed, args.seconds) for sc in args.scenarios
                for seed in args.seeds for v in args.variants]
        with (args.output / "vergleich.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        print(f"{len(rows)} Vergleiche: {args.output / 'vergleich.csv'}")


if __name__ == "__main__":
    main()
