"""Compare navigation and crew on the real PvE update path, using isolated state."""
import argparse
from collections import Counter
import csv
from dataclasses import replace
import os
from pathlib import Path
import random
import sys
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT","1")
import expedition_system as exp
import pve_system as pve
import rpg_config
from module_system import PLAYER_DATA_MOD
from skilltree_v2 import arsenal
from tools.int08_09_pve import PROFILES

PROFILES_OPS={
    "early":(3,9,1,0),
    "mid":(8,11,3,1),
    "late":(15,12,4,2),
}
# Same owned collection in every scenario. Officers leave the combat team.
HERO_STATS={"ingenieur":(1.15,1.05,95),"lyra":(1.55,1.15,105),"nova":(1.7,1.2,120)}

def run(profile,mode,seed,risk,boss=False,fps=30,seconds=240,boss_sector=15,reference_stage=None,nexus=False):
    sector,hull,rank,crew_rank=PROFILES_OPS[profile]
    template=PROFILES["research_entry" if profile=="early" else "mid_boss" if profile=="mid" else "finale"][2]
    assigned=({"ingenieur"} if profile=="mid" else {"lyra","nova"} if profile=="late" else set()) if mode=="officers" else set()
    heroes=[v for k,v in HERO_STATS.items() if k not in assigned]
    gear=replace(template,hull=hull,champions=tuple((d,r) for d,r,h in heroes),
                 champion_hp=sum(h for d,r,h in heroes))
    roles=([{"role":"navigation","officer":None}] if profile=="early" else
           [{"role":"maintenance","officer":"ingenieur" if mode=="officers" else None}]
           if profile=="mid" else
           [{"role":"command","officer":"lyra" if mode=="officers" else None},
            {"role":"fleet","officer":"nova" if mode=="officers" else None}])
    if mode=="none" or not crew_rank:
        roles=[]
    random.seed(seed)
    stage=reference_stage or (15 if boss else exp.STAGES[0])
    encounter_sector=boss_sector if boss else sector
    ship_level=max(1,sum(getattr(gear,k) for k in
        ("cannon","drive","reactor","hangar","shield","hull_module","repair","radar"))
        // int(PLAYER_DATA_MOD.get("levels_per_ship_level",5)))
    c=pve.PvECombat(is_idle=False,campaign_id=encounter_sector,stage_id=stage,ship_level=ship_level,is_repeat=True)
    c.enable_arsenal(arsenal.PRESETS[6] if nexus else {},gear,
        drone_ranks=arsenal.DRONE_PRESETS[6] if nexus else {},
        commander_ranks=arsenal.COMMANDER_PRESETS[6] if nexus else {})
    c.champ_skills=[dict(rpg_config.CHAMPION_SKILLS[k],key=k) for k in HERO_STATS if k not in assigned]
    c.champ_cd=[0.]*len(c.champ_skills)
    c.configure_interior_command({"early":2,"mid":4,"late":5}[profile],["focus","total","bastion"])
    c.configure_interior_crew(roles,crew_rank)
    c.repair_uses_left=3
    c.expedition_mode=not boss and reference_stage is None
    damage=Counter()
    original=c._apply_enemy_damage
    def measured(target,raw,source="cannon",module=None,**kw):
        before=module.hp if module is not None else target.hp
        applied=original(target,raw,source,module=module,**kw)
        damage[source]+=min(max(0.,before),max(0.,applied))
        return applied
    c._apply_enemy_damage=measured
    if not boss and reference_stage is None:
        ledger=exp.empty()
        ledger["serial"]=seed-1
        plan=exp.begin(ledger,sector,0,rank,0,sector,exp.reward_base(sector))
        route=exp.ExpeditionRun(plan,plan["base"],1.,any(r["role"]=="navigation" for r in roles))
    else:
        route=None
    cells=[3]
    def repair(fraction):
        missing=max(0.,c.max_player_hp-c.player_hp)
        if not cells[0] or not c.repair_uses_left or missing<=.5:
            return False
        cells[0]-=1
        c.repair_uses_left-=1
        c.player_hp+=min(missing,fraction*c.max_player_hp)
        return True
    elapsed=0.
    result="timeout"
    with patch.object(pve.SFX,"play"):
        for node in range(1 if boss or reference_stage is not None else route.limit):
            if route:
                choice=next((x for x in route.options() if x.index==risk),None)
                if choice is None:
                    choice=route.options()[0]
                choice=route.start_node(choice.index)
                c.stage_id=exp.STAGES[node]
                c.stage_cleared=False
                c.projectiles.clear()
                c.spawn_queue=pve.stage_enemy_count(c.stage_id)+exp.RISK_GROUPS[choice.risk]
                c.spawn_timer=.1
                if choice.kind in ("Bergung","Vermessung"):
                    route.mark(0)
                    if choice.kind=="Bergung":
                        route.mark(1)
            for _ in range(round(seconds*fps)):
                if not c.stage_cleared:
                    for i,skill in enumerate(c.champ_skills):
                        if skill["key"]!="ingenieur" or c.player_hp<.88*c.max_player_hp:
                            c.activate_champ_skill(i)
                    if c.shield_guard_cd<=0:
                        c.activate_shield_guard()
                    target=next((e for e in c.enemies if e.hp>0),None)
                    if target and c.command_room and not c.command_room.active:
                        c.activate_interior_command("focus",target=target)
                    if route:
                        route.random_call(c.update,1/fps,(100.,270.),[(155.,270.)])
                    else:
                        c.update(1/fps,(100.,270.),[(155.,270.)])
                    c.try_crew_repair(repair)
                elapsed+=1/fps
                if route:
                    route.advance(1/fps,c)
                    if route.anomaly_target and route.anomaly_target.hp>0:
                        c.set_manual_target(route.anomaly_target)
                if c.is_defeated:
                    result="loss"
                    break
                if c.stage_cleared and (not route or route.objective_done()):
                    if route:
                        route.finish_node(c)
                    result="win" if boss or reference_stage is not None or route.done else "timeout"
                    break
            if result=="loss" or (route and not route.current and route.done):
                break
            if route and route.current:
                break
    metrics=c.crew_room.metrics if c.crew_room else {}
    encounter=("campaign"+str(reference_stage) if reference_stage is not None else
               ("spire" if boss_sector==10 else "boss") if boss else "expedition")
    return {"profile":profile,"mode":mode,"seed":seed,"risk":risk,"encounter":encounter,
            "result":result,"seconds":round(elapsed,2),"hull_pct":round(100*c.player_hp/c.max_player_hp,2),
            "damage":round(sum(damage.values()),1),"drone_damage":round(damage["drone"]+damage["drone_strike"],1),
            "nova_bonus":round(metrics.get("nova_bonus",0),1),"auto_cells":metrics.get("auto_cells",0),
            "field_repairs":metrics.get("field_repairs",0),"lyra_extended":metrics.get("lyra_extended",0),
            "module_damage":round(c.module_damage_dealt,1),"modules_destroyed":c.modules_destroyed,
            "credits":(route.reward()[0] if route else c.credits) if result=="win" else 0,
            "first_core":int(route.reward()[1]) if route and result=="win" else 0}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--seeds",type=int,nargs="+",default=[1901,1729])
    parser.add_argument("--fps",type=int,default=30)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--baseline-only",action="store_true",help="Repeat campaign stages 4, 8, 12 with the same profiles.")
    parser.add_argument("--synergy-only",action="store_true",help="Compare late profiles with and without 18 Nexus SP.")
    args=parser.parse_args()
    rows=[]
    if args.synergy_only:
        for seed in args.seeds:
            for mode in ("none","staff","officers"):
                for nexus in (False,True):
                    for boss,sector in ((False,15),(True,15),(True,10)):
                        row=run("late",mode,seed,2 if not boss else 0,boss=boss,
                            boss_sector=sector,fps=args.fps,nexus=nexus)
                        rows.append(dict(row,nexus_sp=18 if nexus else 0))
    elif args.baseline_only:
        for profile in PROFILES_OPS:
            for seed in args.seeds:
                for stage in exp.STAGES:
                    rows.append(run(profile,"none",seed,0,fps=args.fps,reference_stage=stage))
    else:
        for profile in PROFILES_OPS:
            for seed in args.seeds:
                for mode in ("none","staff","officers"):
                    for risk in ((0,) if profile=="early" else (0,2)):
                        rows.append(run(profile,mode,seed,risk,fps=args.fps))
                    if profile=="late":
                        rows.append(run(profile,mode,seed,0,boss=True,fps=args.fps))
                        rows.append(run(profile,mode,seed,0,boss=True,boss_sector=10,fps=args.fps))
    out=args.output.open("w",encoding="utf-8",newline="") if args.output else sys.stdout
    try:
        w=csv.DictWriter(out,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    finally:
        if args.output:
            out.close()

if __name__=="__main__":
    main()
