"""Play the campaign from a new in-memory save using the real PvE update path."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import random
import sys
import tempfile
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pve_system as pve
import rpg_config as config
from milestone_system import MILESTONES, MilestoneSystem
from module_system import FortressModules
from hull_progression import maximum_hp, armor_bonus, hull_bonus
from quest_system import QuestSystem
from rpg_progression import PlayerProgress
from skill_tree import SkillTree
from tools.audit_enemy_damage_balance import defend
from tools.simulate_upgrade_unlocks import build_combat


def simulate(seed=1901, sectors=15, minutes=1800, guard=True, policy="combat",
             progress_log=False, stop_after=None, use_skills=False):
    random.seed(seed)
    modules = FortressModules(persistence_enabled=False)
    player = PlayerProgress()
    skills = SkillTree(persistence_enabled=False)
    modules.rpg_ref = SimpleNamespace(progress=player)
    milestones, quests = MilestoneSystem(), QuestSystem()
    sector = stage = 1
    elapsed = 0.0
    attempts, purchases, bosses = [], [], []
    repeats = losses = 0
    farm = None
    unsafe_farms = set()
    stalled = 0
    priority = ("kanonen", "huelle", "schild", "antrieb", "reaktor", "hangar", "reparatur", "radar")
    skill_plan = (("waffen_dmg", 3), ("vert_panzerung", 2), ("vert_schild", 2),
                  ("waffen_salve", 2), ("vert_nano", 2), ("waffen_rate", 3),
                  ("ener_leitung", 3), ("ener_taktik", 2), ("vert_puls", 2),
                  ("vert_wille", 1), ("spez_adrenalin", 1), ("spez_overdrive", 1),
                  ("spez_boss", 3), ("tec_synergie", 3))

    def make_combat(s, st):
        combat = build_combat(modules, player, s, st)
        if use_skills:
            skills.apply_to_combat(combat)
            mods = skills.modifiers()
            amp = 1 + mods.get("gear_amp", 0)
            for key in ("crit_chance", "drone_dmg_pct", "credit_pct", "core_chance", "dmg_pct"):
                # Only the module contribution is amplified, as in main.py.
                if key == "dmg_pct":
                    bonus = player.stat_bonuses()["dmg_pct"]
                    combat.gear_mods[key] = (combat.gear_mods[key] - bonus) * amp + bonus
                else:
                    combat.gear_mods[key] *= amp
            combat.gear_mods["dr_pct"] = min(.45, .03 * (modules.get("schild").level - 1) * amp)
            combat.max_player_hp = maximum_hp(
                modules.ship_hull_level, modules.get("huelle").level,
                combat.mod("hp_pct", 0), mods.get("hp_flat", 0))
            combat.player_hp = combat.max_player_hp
        return combat

    def reward(item):
        if not item:
            return
        modules.credits += int(item.get("credits", 0))
        modules.data_cores += int(item.get("cores", 0))
        ups, _ = player.add_xp(item.get("xp", 0))
        modules.data_cores += ups * config.LEVEL_REWARD_CORES

    def shop():
        count = 0
        while True:
            milestones.set_level(player.level)
            for item in MILESTONES:
                reward(milestones.claim(item["id"]))
            for scope in ("daily", "weekly"):
                for item in quests.active_defs(scope):
                    reward(quests.claim(scope, item["id"]))
                reward(quests.claim_bonus(scope))
            if use_skills:
                trained = False
                for key, target in skill_plan:
                    if skills.level_of(key) >= target or not skills.unlock_info(key)[0]:
                        continue
                    cost = skills.cost_of(key)
                    # Keep cores available for ship upgrades.
                    if modules.data_cores < cost + 10:
                        continue
                    skills.unlock(key)
                    modules.data_cores -= cost
                    modules.cost_discount = skills.modifiers().get("cost_discount", 0)
                    purchases.append((round(elapsed / 60, 2), key, skills.level_of(key)))
                    count += 1
                    trained = True
                    break
                if trained:
                    continue
            choices = [("ship", None)] + [("module", key) for key in priority]
            if policy == "focused":
                # Save for the best eligible combat improvement per credit.
                # Unmet progression and core requirements are never bypassed.
                hull = modules.ship_hull_level
                armor = modules.get("huelle").level
                hp = maximum_hp(hull, armor, player.stat_bonuses()["hp_pct"])
                drive = modules.get("antrieb").level
                shield = modules.get("schild").level
                hangar = modules.get("hangar").level
                reactor = modules.get("reaktor").level
                gains = {"kanonen": .20,
                         "huelle": (armor_bonus(armor + 1) - armor_bonus(armor)) / hp,
                         "schild": .03 / max(.55, 1 - .03 * (shield - 1)) if shield < 15 else 0,
                         "antrieb": .08 / (1 + .08 * (drive - 1)),
                         "hangar": .5 / (1 + .5 * (hangar - 1)) if hangar < 7 else 0,
                         "reaktor": (.02 + (.06 if hangar > 1 else 0))
                                    / (1 + .02 * (reactor - 1)),
                         "ship": ((hull_bonus(hull + 1) - hull_bonus(hull)) / hp
                                  + .03 / (1 + .03 * (hull - 1)))}
                eligible = []
                for kind, key in choices:
                    quote = modules.upgrade_quote(kind, key)
                    gain = gains.get(key if kind == "module" else "ship", 0)
                    if quote and gain > 0 and all(row.met for row in quote.requirements
                                                  if row.label != "Credits"):
                        eligible.append((gain / quote.credits, kind, key, quote))
                if not eligible:
                    return count
                _, kind, key, quote = max(eligible, key=lambda item: item[0])
                if not quote.ready:
                    return count
                choices = [(kind, key)]
            elif policy == "balanced":
                choices = [("module", key) for key in sorted(priority,
                    key=lambda key: (modules.get(key).level, priority.index(key)))] + [("ship", None)]
            for kind, key in choices:
                quote = modules.upgrade_quote(kind, key)
                if not quote or not quote.ready:
                    continue
                if kind == "ship":
                    modules.upgrade_ship()
                    label, level = "hull", modules.ship_hull_level
                else:
                    modules.upgrade(key)
                    label, level = key, modules.get(key).level
                    quests.record("module_upgrades")
                milestones.record("upgrades")
                purchases.append((round(elapsed / 60, 2), label, level))
                count += 1
                break
            else:
                return count

    def loadout():
        result = {"player": player.level, "ship": modules.ship_hull_level,
                "credits": modules.credits, "cores": modules.data_cores,
                "modules": {k: v.level for k, v in modules.modules.items()}}
        if use_skills:
            result["skills"] = dict(skills.levels)
        return result

    while sector <= sectors and elapsed < minutes * 60:
        current = farm or (sector, stage)
        s, st = current
        combat = make_combat(s, st)
        combat.ship_collision_level = modules.ship_hull_level
        quests.begin_mission()
        initial = loadout()
        damage, incoming = Counter(), []
        combat.record_arena_damage = lambda source, raw, applied: damage.update({source: applied})
        combat.record_player_damage_taken = lambda raw, applied: incoming.append(applied)
        start = elapsed
        while elapsed < minutes * 60:
            if (use_skills and combat.boss_ref and combat._in_player_range(combat.boss_ref)
                    and combat.overdrive_cd <= 0):
                combat.activate_overdrive()
            if guard and combat.shield_guard_cd <= 0:
                for enemy in combat.enemies:
                    defend(combat, enemy)
                    if combat.shield_guard_cd > 0:
                        break
            combat.update(1 / 30, center=(120, 270), cannon_positions=[(150, 270)])
            elapsed += 1 / 30
            if combat.data_cores_earned:
                modules.data_cores += combat.data_cores_earned
                quests.record("cores_earned", combat.data_cores_earned)
                combat.data_cores_earned = 0
            if combat.stage_cleared or combat.is_defeated:
                break
        won = combat.stage_cleared and not combat.is_defeated
        entry = dict(sector=s, stage=st, repeat=bool(farm), won=won,
                     seconds=round(elapsed - start, 2), hp=round(combat.player_hp, 1),
                     max_hp=round(combat.max_player_hp, 1),
                     cannon_damage=round(combat.cannon_damage, 2),
                     attack_interval=round(combat.attack_rate, 4),
                     theoretical_cannon_dps=round(combat.cannon_dps(), 2),
                     damage_by_source={k: round(v, 1) for k, v in damage.items()},
                     incoming=round(sum(incoming), 1), damage_events=len(incoming),
                     loadout=initial)
        if st in (5, 10, 15):
            cfg = pve.encounter_stats_for_stage(st, s)
            entry["boss_base_hp"] = round(cfg[0], 1)
            entry["boss_base_damage"] = round(cfg[1], 2)
            boss = combat.boss_ref or next((e for e in combat.enemies if e.is_elite), None)
            entry["boss_hp_left"] = round(max(0., boss.hp), 1) if boss else 0.
        if st in (5, 10, 15) and not farm:
            bosses.append(entry)
        attempts.append(entry)
        if won:
            milestones.record("kills", combat.kill_stats["normal"])
            milestones.record("boss_kills", combat.kill_stats["boss"])
            milestones.record("stage_clears")
            for metric, stat in (("kills", "normal"), ("elite_kills", "elite"), ("boss_kills", "boss")):
                quests.record(metric, combat.kill_stats[stat])
            quests.record_mission_clear()
            modules.complete_stage(s, st, combat.get_result()["credits_earned"])
            ups, _ = player.add_xp(config.campaign_xp(st, combat.is_repeat))
            modules.data_cores += ups * config.LEVEL_REWARD_CORES
            if farm:
                repeats += 1
                if shop():
                    farm = None
            else:
                stalled = 0
                if stage == 15:
                    sector, stage = sector + 1, 1
                    if progress_log:
                        print(f"Sector {sector - 1} cleared at {elapsed / 60:.1f} min", flush=True)
                else:
                    stage += 1
                shop()
        else:
            losses += 1
            milestones.record("kills", combat.kill_stats["normal"])
            milestones.record("boss_kills", combat.kill_stats["boss"])
            for metric, stat in (("kills", "normal"), ("elite_kills", "elite"), ("boss_kills", "boss")):
                quests.record(metric, combat.kill_stats[stat])
            quests.note_loss()
            if farm:
                unsafe_farms.add(farm)
            bought = shop()
            if bought and not farm:
                farm = None
            else:
                stalled += 1
                # Avoid retrying a farming mission that the current loadout failed.
                previous = [pair for pair in modules.completed_stages
                            if pair[1] not in (5, 10, 15) and pair not in unsafe_farms]
                farm = max(previous) if previous else None
            if stalled >= 20:
                break
        if (stop_after and current == tuple(stop_after) and not entry["repeat"]) or elapsed >= minutes * 60:
            break
    return dict(seed=seed, policy=policy, guard=guard, use_skills=use_skills, minutes=round(elapsed / 60, 2),
                next_sector=sector, next_stage=stage, completed=len(modules.completed_stages),
                losses=losses, repeats=repeats, final=loadout(), bosses=bosses,
                purchases=purchases, attempts=attempts)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=1901)
    parser.add_argument("--sectors", type=int, default=15)
    parser.add_argument("--minutes", type=float, default=1800)
    parser.add_argument("--no-guard", action="store_true")
    parser.add_argument("--skills", action="store_true")
    parser.add_argument("--stop-after", type=int, nargs=2, metavar=("SECTOR", "STAGE"))
    parser.add_argument("--policy", choices=("combat", "balanced", "focused"), default="combat")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="cs_campaign_reach_") as data:
        os.environ["CS_DATA_DIR"] = data
        with mock.patch("quest_system.day_key", return_value="2026-12-16"), \
             mock.patch("quest_system.week_key", return_value="2026-W51"):
            result = simulate(args.seed, args.sectors, args.minutes, not args.no_guard,
                              args.policy, True, args.stop_after, args.skills)
    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"{result['completed']} missions; next {result['next_sector']}/{result['next_stage']}; "
          f"{result['minutes']} minutes, {result['losses']} losses, {result['repeats']} repeats")


if __name__ == "__main__":
    main()
