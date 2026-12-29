"""MOD-02 decision aid only. Exercise existing PvE with fixed, temporary boss fixtures."""
import argparse
from collections import Counter
from dataclasses import replace
import json
from pathlib import Path
import random
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
# The existing measurement harness redirects CS_DATA_DIR before importing PvE.
from tools import probe_mod01_build_diversity as base
from tools.probe_mod01_concept import PROFILES, TREES
from boss_phases import BOSS_PHASES, phase_locked
from champion_v2 import XP
from summon_system import SummonSystem
from upgrade_unlocks import HULL_MODULE_LIMITS

# Campaign references select the existing archetype, actions and armour only.
CASES = {
    1: (24000, 120, [(4,15), (5,15), (6,15)]),
    2: (96000, 460, [(7,15), (4,15), (6,15), (9,15), (10,15)]),
    3: (1320000, 5600, [(4,15), (13,15), (9,15), (14,15), (10,15), (15,10), (15,15)]),
}
GEAR = {1: PROFILES["mid"][3], 2: replace(base.GEAR["r9"], cannon=9, hangar=8),
        3: replace(base.GEAR["r12"], drive=13, hull_module=16)}
FLEET = ["siege","siege","hunter","shield","tech","hunter"]


def ship(tier, build, captain, siege, setup):
    gear = GEAR[tier]
    levels = (gear.cannon,gear.drive,gear.shield,gear.hull_module,gear.reactor,
              gear.hangar,gear.radar,gear.repair)
    assert all(x <= y for x,y in zip(levels,HULL_MODULE_LIMITS[gear.hull-1]))
    ranks = base.allocation(build)
    if len(build) == 2:
        # Late pair, two full trees at 72 SP, within NG+0's 78.
        ranks = {name: dict(presets[36]) if code in build else {}
                 for code,(name,presets) in TREES.items()}
    c = base.pve.PvECombat(is_idle=False,campaign_id=1,stage_id=3,ship_level=gear.hull)
    c.enable_arsenal(ranks["arsenal"], gear, drone_ranks=ranks["drone"],
        bastion_ranks=ranks["bastion"] or None, survival_ranks=ranks["survival"] or None,
        commander_ranks=ranks["commander"] or None,logistics_ranks=ranks["logistics"] or None,
        captain_hull_factor=1.12 if tier==3 and captain=="lunara" else 1.)
    c.logistics_auto = bool(ranks["logistics"])
    c.v2_radar_level = gear.radar
    c.repair_uses_left = 3
    if tier == 2:
        c.configure_interior_hangar(2, ["siege","hunter","hunter"])
        c.configure_interior_command(2, ["focus","barrage"])
    if tier == 3:
        s = SummonSystem()
        team = (captain,"ingenieur","lyra","nova","kuroi")
        for i,k in enumerate(team):
            s.v2.stars[k],s.v2.xp[k] = 5,XP[80]
            s.equip(i,k)
        c.champ_skills = [dict(s.skill(k),captain=k==captain) for k,_ in s.equipped_heroes()]
        c.champ_cd = [0.]*5
        c._champion_v2()
        c.configure_interior_hangar(5,FLEET if siege else ["hunter","hunter"]+FLEET[2:])
        c.configure_interior_command(5,["focus","total","bastion"])
        c.configure_interior_crew([{"role":"command"},{"role":"maintenance"}],2)
        c.configure_research({"weapon":"F01" if setup=="pressure" else "standard",
                              "ammo":None,"aux":"F11"})
        c.configure_interior_energy(2,3,dict(allocation=[3,3,2],defense=["shock","beam"],
                                              reserve_mode="field"))
    return c


def play(c, tier, index, seed, aim, guard):
    hp, damage, route = CASES[tier]
    random.seed(seed+index)
    c.campaign_id,c.stage_id = route[index-1]
    c.stage_cleared = False
    c.spawn_queue = 0
    c._spawn_single_enemy()
    boss, = c.enemies
    assert boss.enemy_type in BOSS_PHASES
    scale = 1 + .05*(index-len(route))
    boss.hp = boss.max_hp = round(hp*scale/2)
    boss.damage = round(damage*scale)
    for m in boss.boss_modules:
        m.hp = m.max_hp = boss.hp*base.pve.SPIRE_WALKER_COMBAT["module_hp_fraction"]
    before = c.player_hp
    stats, sources, modules = Counter(), Counter(), Counter()
    original = c._apply_enemy_damage
    def measure(target, raw, source="cannon", module=None, **kw):
        previous = (module or target).hp
        dealt = original(target,raw,source,module,**kw)
        (modules if module else sources)[source] += max(0,min(previous,dealt))
        return dealt
    c.record_player_damage_taken = lambda raw,applied: stats.update(raw=raw,taken=applied)
    second = destroyed = None
    with patch.object(c,"_apply_enemy_damage",side_effect=measure):
        for frame in range(150*30):
            if boss.boss_phase==2 and second is None:
                second = round(frame/30,2)
            if boss.boss_modules and not base.pve.spire_generator_count(boss) and destroyed is None:
                destroyed = round(frame/30,2)
            ms, ds = boss.mantis_state,boss.dreadmaw_state
            hold = (ms and ms.stage in ("prepare","hold")) or (
                ds and ds.action=="absorb" and ds.stage in ("prepare","active"))
            if frame%3==0 and not phase_locked(boss):
                if aim and boss.boss_modules:
                    target = c._hangar_module(boss)
                    if target and target is not c.manual_module:
                        c.set_manual_module(boss,target)
                if c.main_fire_enabled == bool(hold):
                    c.toggle_main_fire()
                stats["pause_ticks"] += int(bool(hold))
                if guard is True:
                    charge = boss.spire_state=="charging" and getattr(boss.active_attack,'can_interrupt_now',False)
                    if c.energy_room and charge and c.energy_activate("beam"):
                        stats["beam"] += 1
                    if c.energy_room and boss.boss_attack_phase=="telegraph" and not charge:
                        stats["shock"] += int(c.energy_activate("shock"))
                    base.controls(c)
                elif c.command_room and c._command_targets():
                    if (guard=="timed" and boss.spire_state=="charging"
                            and boss.active_attack.elapsed>=1.6 and c.shield_guard_cd<=0):
                        stats["timed_shield"] += int(bool(c.activate_shield_guard()))
                    if c.activate_interior_command("total"):
                        c.activate_interior_command("focus",target=boss)
                for i,skill in enumerate(c.champ_skills):
                    if skill["kind"]=="heal" and c.player_hp > .85*c.max_player_hp:
                        continue
                    if c.champ_cd[i]<=0 and c.activate_champ_skill(i):
                        stats[skill["key"]] += 1
            c.update(1/30,(100.,270.),[(155.,270.)])
            if c.stage_cleared or c.is_defeated:
                break
    c.set_manual_target(None)
    if not c.main_fire_enabled:
        c.toggle_main_fire()
    for seq in (c.projectiles,c.boss_bombs,c.boss_spikes,c.boss_active_beams):
        seq.clear()
    def short(values):
        return {k:round(v,2) for k,v in values.items() if v}
    return dict(index=index,boss=boss.enemy_type,phase_hp=round(hp*scale/2),base=round(damage*scale),
                outcome="win" if c.stage_cleared else "loss" if c.is_defeated else "timeout",
                seconds=round((frame+1)/30,2),phase2=second,disabled=destroyed,
                hp_in=round(100*before/c.max_player_hp,2),hp_out=round(100*c.player_hp/c.max_player_hp,2),
                stats=short(stats),damage=short(sources),modules=short(modules))


def run(tier,build,*,single=False,seed=1901,aim=True,guard=True,siege=True,overgear=False,
        captain="lunara",setup="standard"):
    random.seed(seed)
    profile = 3 if overgear else tier
    c = ship(profile,build,captain,siege,setup)
    rows = []
    with patch.object(base.pve.SFX,"play"):
        for i in ([5] if single else range(1,len(CASES[tier][2])+1)):
            rows.append(play(c,tier,i,seed,aim,guard))
            if not c.stage_cleared:
                break
    return dict(tier=tier,build=build,single=single,seed=seed,aim=aim,guard=guard,
                siege=siege,captain=captain if profile==3 else None,setup=setup,
                hull=GEAR[profile].hull,
                hp=round(c.max_player_hp),drones=[d.hangar_role for d in c.drones],
                cells_left=c.repair_uses_left,
                commander=dict(c.commander_runtime.metrics) if c.commander_runtime else {},
                energy=dict(c.energy_room.metrics) if c.energy_room else {},
                fights=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",required=True,type=Path)
    args = parser.parse_args()
    cases = [(1,"A",{}),(2,"U",{}),(3,"AK",{}),(3,"DU",{})]
    cases += [(3,k,{"single":True}) for k in "ADBUKL"]
    cases += [(3,"D",dict(single=True,**kw)) for kw in
              (dict(siege=False),dict(aim=False),dict(guard=False),dict(captain="solaris"),
               dict(setup="pressure"))]
    cases += [(3,"D",dict(single=True,aim=False,**kw)) for kw in
              (dict(siege=False),dict(guard=False),dict(guard="timed"))]
    cases.append((1,"AK",dict(overgear=True)))
    rows = []
    for tier,build,options in cases:
        row = run(tier,build,**options)
        rows.append(row)
        print(tier,build,options,[(r["outcome"],r["seconds"],r["hp_out"]) for r in row["fights"]],flush=True)
    args.out.write_text(json.dumps(rows,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
