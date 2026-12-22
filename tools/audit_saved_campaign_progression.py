"""Replay campaign fights from isolated copies of a selected save slot.

Examples:
  python -B tools/audit_saved_campaign_progression.py --slot-dir PATH --sectors 1 2 --stages 13
  python -B tools/audit_saved_campaign_progression.py --slot-dir PATH --sequence --baseline
No game data is written to the supplied directory.
"""
import argparse
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
import json
import os
import random
import shutil
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def run(args, scratch):
    import pve_system as pve
    import rpg_config as cfg
    import fortress_room_system
    from milestone_system import MILESTONES, MilestoneSystem
    from module_system import FortressModules, SHIP_DMG_PCT_PER_LVL
    from hull_progression import maximum_hp
    from quest_system import QuestSystem
    from rpg_progression import PlayerProgress
    from skill_tree import SkillTree
    from summon_system import SummonSystem

    def load_copy():
        slot = scratch / "slot"
        slot.mkdir(exist_ok=True)
        for name in ("corridor_slayer_modules.json", "corridor_slayer_skills.json"):
            shutil.copy2(args.slot_dir / name, slot / name)
        modules = FortressModules(save_path=slot / "corridor_slayer_modules.json")
        skills = SkillTree(save_path=slot / "corridor_slayer_skills.json")
        if modules.load_error or skills.load_error:
            raise RuntimeError((modules.load_error, skills.load_error))
        modules.persistence_enabled = skills.persistence_enabled = False
        progress = PlayerProgress()
        progress.restore(modules.rpg_raw.get("progress", {}))
        summons = SummonSystem()
        summons.restore(modules.rpg_raw.get("summon", {}))
        modules.rpg_ref = SimpleNamespace(progress=progress)
        return modules, skills, progress, summons

    def combat_for(state, sector, stage):
        m, skills, progress, summons = state
        level = lambda key: m.get(key).level
        mods = skills.modifiers()
        amp = 1 + mods.get("gear_amp", 0)
        c = pve.PvECombat(False, campaign_id=sector, stage_id=stage,
                          ship_level=m.ship_level, ng_plus=m.ng_plus,
                          is_repeat=(sector, stage) in m.completed_stages)
        c.dmg_level, c.speed_level = level("kanonen"), level("antrieb")
        c.hangar_level, c.repair_level = level("hangar"), level("reparatur")
        c.ship_collision_level = m.ship_hull_level
        c.tactical_abilities_enabled = any(cfg.TACTICAL_ABILITY_UNLOCKS.get(k, False)
                                           for k in ("emp", "dodge"))
        bonuses = progress.stat_bonuses()
        gear = {
            "crit_chance": .02 * (level("reaktor") - 1) * amp,
            "drone_dmg_pct": .06 * (level("reaktor") - 1) * amp
                            + summons.collection_mods().get("drone_dmg_pct", 0),
            "credit_pct": .04 * (level("radar") - 1) * amp,
            "core_chance": .02 * (level("radar") - 1) * amp,
            "dr_pct": min(.45, .03 * (level("schild") - 1) * amp),
            "dmg_pct": SHIP_DMG_PCT_PER_LVL * (m.ship_hull_level - 1) * amp
                       + bonuses["dmg_pct"],
            "hp_pct": bonuses["hp_pct"],
        }
        hp, rate, abilities = 0, 1, []
        for key, hero in summons.equipped_heroes():
            stats = hero.get("stats") or {}
            gear["dmg_pct"] += stats.get("dmg_mult", 1) - 1
            if stats.get("rate_mult", 1) > .5:
                rate /= stats.get("rate_mult", 1)
            hp += stats.get("hp", 0)
            if key in cfg.CHAMPION_SKILLS and len(abilities) < cfg.CHAMPION_HUD_BUTTONS:
                abilities.append(dict(cfg.CHAMPION_SKILLS[key], key=key,
                                      hero=hero.get("name", key)))
        if rate != 1:
            gear["rate_mult"] = rate
        skills.apply_to_combat(c)
        c.gear_mods = gear
        c.champ_skills, c.champ_cd = abilities, [0.0] * len(abilities)
        c.max_player_hp = maximum_hp(m.ship_hull_level, level("huelle"),
                                     c.mod("hp_pct", 0), mods.get("hp_flat", 0), hp)
        c.player_hp = c.max_player_hp
        c.room_scan_charges = fortress_room_system.scan_capacity(m.fortress_rooms)
        c.repair_uses_left = max(0, m.fortress_rooms.get("production", 0))
        return c

    def defend(c):
        if c.shield_guard_cd > 0:
            return
        if any(p.kind == "enemy" and 0 < p.x - 100 < 100 for p in c.projectiles):
            c.activate_shield_guard()
            return
        for e in c.enemies:
            a = getattr(e, "normal_action", None)
            normal = a and a.stage == "attack" and .12 <= a.elapsed <= .3
            seq = pve.authored_bosses.current_sequence(e) if e.is_boss else None
            boss = seq and 0 <= (seq.active_start - seq.first) / seq.fps - e.boss_sequence_elapsed <= .22
            special = e.is_boss and (
                (e.armadillo_state == "windup" and e.armadillo_timer < .25)
                or (e.spire_state == "charging" and e.spire_timer < .25)
                or (e.dreadmaw_state and e.dreadmaw_state.stage == "prepare"
                    and e.dreadmaw_state.action == "drain"))
            if normal or boss or special:
                c.activate_shield_guard()
                return

    def fight(state, sector, stage, seed):
        random.seed(seed)
        c = combat_for(state, sector, stage)
        spawned, damage, incoming = Counter(), Counter(), []
        original = c._spawn_single_enemy

        def spawn():
            n = len(c.enemies)
            original()
            if len(c.enemies) > n:
                spawned[c.enemies[-1].enemy_type] += 1

        c._spawn_single_enemy = spawn
        c.record_arena_damage = lambda source, raw, applied: damage.update({str(source): applied})
        c.record_player_damage_taken = lambda raw, applied: incoming.append(applied)
        for tick in range(args.limit * 30):
            if not args.no_guard:
                defend(c)
            if c.boss_ref and c._in_player_range(c.boss_ref):
                c.activate_overdrive()
            for i in range(len(c.champ_skills)):
                c.activate_champ_skill(i)
            c.update(1 / 30, center=(120, 270), cannon_positions=[(150, 270)])
            if c.stage_cleared or c.is_defeated:
                break
        return dict(sector=sector, stage=stage, seed=seed,
                    result="win" if c.stage_cleared and not c.is_defeated else
                           "loss" if c.is_defeated else "timeout",
                    seconds=round((tick + 1) / 30, 2), hp=round(c.player_hp, 1),
                    max_hp=round(c.max_player_hp, 1), incoming=round(sum(incoming), 1),
                    hits=len(incoming), spawns=dict(spawned), kills=dict(c.kill_stats),
                    damage={k: round(v, 1) for k, v in damage.items()},
                    cannon_dps=round(c.cannon_dps(), 1),
                    credits=c.get_result()["credits_earned"], cores=c.data_cores_earned)

    def sequence(seed):
        state = load_copy()
        m, skills, progress, _ = state
        milestones, quests = MilestoneSystem(), QuestSystem()
        milestones.restore(m.rpg_raw.get("milestones", {}))
        quests.restore(m.rpg_raw.get("quests", {}))

        def reward(r):
            if r:
                m.credits += int(r.get("credits", 0))
                m.data_cores += int(r.get("cores", 0))
                ups, _ = progress.add_xp(r.get("xp", 0))
                m.data_cores += ups * cfg.LEVEL_REWARD_CORES

        def shop():
            for _ in range(30):
                milestones.set_level(progress.level)
                for item in MILESTONES:
                    reward(milestones.claim(item["id"]))
                for scope in ("daily", "weekly"):
                    for item in quests.active_defs(scope):
                        reward(quests.claim(scope, item["id"]))
                    reward(quests.claim_bonus(scope))
                trained = False
                for key in ("waffen_dmg", "waffen_rate", "vert_panzerung"):
                    target = 3 if key == "waffen_dmg" else 1
                    if skills.unlock_info(key)[0] and skills.level_of(key) < target:
                        cost = skills.cost_of(key)
                        if m.data_cores >= cost:
                            skills.unlock(key)
                            m.data_cores -= cost
                            m.cost_discount = skills.modifiers().get("cost_discount", 0)
                            trained = True
                            break
                if trained:
                    continue
                gun = m.upgrade_quote("module", "kanonen")
                if gun and all(r.met for r in gun.requirements if r.label != "Credits") and not gun.ready:
                    repair = m.upgrade_quote("module", "reparatur")
                    if m.get("reparatur").level == 1 and repair and repair.ready:
                        m.upgrade("reparatur")
                        milestones.record("upgrades")
                        continue
                    return
                choices = [("module", k) for k in
                           ("kanonen", "huelle", "schild", "antrieb", "reparatur", "hangar", "reaktor")]
                choices.append(("ship", None))
                for kind, key in choices:
                    quote = m.upgrade_quote(kind, key)
                    if quote and quote.ready:
                        if kind == "ship":
                            m.upgrade_ship()
                        else:
                            m.upgrade(key)
                            quests.record("module_upgrades")
                        milestones.record("upgrades")
                        break
                else:
                    return

        for stage in range(args.start_stage, 16):
            shop()
            quests.begin_mission()
            for attempt in range(args.retries + 1):
                result = fight(state, 1, stage, seed + stage * 100 + attempt * 10000)
                result["attempt"] = attempt + 1
                result["build"] = dict(level=progress.level, hull=m.ship_hull_level,
                                       modules={k: v.level for k, v in m.modules.items()},
                                       skills=dict(skills.levels), credits=m.credits, cores=m.data_cores)
                print(json.dumps(result), flush=True)
                kills = result["kills"]
                milestones.record("kills", kills["normal"])
                milestones.record("boss_kills", kills["boss"])
                for metric, stat in (("kills", "normal"), ("elite_kills", "elite"), ("boss_kills", "boss")):
                    quests.record(metric, kills[stat])
                m.data_cores += result["cores"]
                if result["cores"]:
                    quests.record("cores_earned", result["cores"])
                if result["result"] == "win":
                    break
                quests.note_loss()
                quests.begin_mission()
            if result["result"] != "win":
                break
            milestones.record("stage_clears")
            quests.record_mission_clear()
            m.complete_stage(1, stage, result["credits"])
            ups, _ = progress.add_xp(cfg.campaign_xp(stage, False))
            m.data_cores += ups * cfg.LEVEL_REWARD_CORES

    with ExitStack() as stack:
        if args.baseline:
            hp = dict(pve.CAMPAIGN_WAVE_HP_SCALES)
            for key in ((1, 7), (1, 9), (1, 12), (1, 13), (1, 14)):
                hp.pop(key, None)
            hp[(1, 13)] = .72
            damage = dict(pve.CAMPAIGN_WAVE_DAMAGE_SCALES)
            damage.pop((1, 13), None)
            from tools.build_boss_hull_progression import previous_stats, PREVIOUS_HP_FACTORS
            old_factors = {(1, 15): 1., (2, 10): 1., (2, 15): 1., (3, 10): 1.,
                           (3, 15): 1., (6, 15): .55, (7, 15): .48, (8, 10): 1.,
                           (8, 15): .45, (10, 15): 1., (4, 10): 1., (9, 15): 1.,
                           (12, 10): 1.}

            def previous_boss(stage, sector=1, ng_plus=0):
                result = pve.boss_cfg_for(sector, stage)
                if result is None:
                    return None
                hp, damage = previous_stats(sector, stage)
                key = (sector, stage)
                hp *= old_factors.get(key, PREVIOUS_HP_FACTORS.get(key, 1.)) / PREVIOUS_HP_FACTORS.get(key, 1.)
                reward = round(result["reward"] * pve.campaign_reward_mult(sector))
                if ng_plus:
                    hp *= pve.ng_hp_mult(ng_plus)
                    damage = round(int(damage) * pve.ng_dmg_mult(ng_plus))
                    reward = round(reward * pve.ng_reward_mult(ng_plus))
                return hp, damage, reward
            stack.enter_context(patch.object(pve, "CAMPAIGN_WAVE_HP_SCALES", hp))
            stack.enter_context(patch.object(pve, "CAMPAIGN_WAVE_DAMAGE_SCALES", damage))
            stack.enter_context(patch.object(pve, "boss_stats_for_stage", side_effect=previous_boss))
        for seed in args.seeds:
            if args.sequence:
                sequence(seed)
            else:
                for sector in args.sectors:
                    for stage in args.stages:
                        print(json.dumps(fight(load_copy(), sector, stage, seed)), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slot-dir", type=Path, required=True)
    parser.add_argument("--sectors", type=int, nargs="+", default=[1])
    parser.add_argument("--stages", type=int, nargs="+", default=[8])
    parser.add_argument("--seeds", type=int, nargs="+", default=[1901])
    parser.add_argument("--sequence", action="store_true", help="Continue sector 1 using earned rewards")
    parser.add_argument("--start-stage", type=int, default=7)
    parser.add_argument("--retries", type=int, default=0, help="Retry losses in sequence mode without farming")
    parser.add_argument("--baseline", action="store_true", help="Use values from before this repair")
    parser.add_argument("--no-guard", action="store_true")
    parser.add_argument("--limit", type=int, default=180, help="Maximum combat seconds per fight")
    args = parser.parse_args()
    if args.retries < 0:
        parser.error("--retries must be nonnegative")
    if args.limit < 1:
        parser.error("--limit must be positive")
    with tempfile.TemporaryDirectory(prefix="cs-save-audit-") as root:
        os.environ.update(CS_DATA_DIR=root, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy",
                          PYGAME_HIDE_SUPPORT_PROMPT="1")
        run(args, Path(root))


if __name__ == "__main__":
    main()
