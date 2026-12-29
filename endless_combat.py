"""Endless encounter director. Uses the normal PvE combat and collision path."""
from collections import Counter
from contextlib import contextmanager
from dataclasses import asdict
from statistics import median
from functools import lru_cache
import random

import boss_phases
import campaign_system as campaign
import endless_system as es
import expedition_checkpoint as checkpoint
import pve_system as pve


@lru_cache(maxsize=15)
def enemy_pool(sector):
    level = min(60,12+3*(sector-1))
    return sorted(k for k in campaign.PLANETS[sector]["roster"]
        if k in pve.normal_enemies.PROFILES and k in pve.ENEMY_DATA
        and float(pve.ENEMY_DATA[k].get("Spawn_Weight",10)) > 0
        and int(pve.ENEMY_DATA[k].get("Min_Ship_Level",1)) <= level)


@lru_cache(maxsize=15)
def boss_pool(sector):
    refs = {}
    for s in range(1,sector+1):
        for stage in (5,10,15):
            cfg = pve.boss_cfg_for(s,stage)
            if cfg:
                refs[cfg["type"]] = (s,stage)
    return [refs[k] for k in sorted(refs)]


@lru_cache(maxsize=256)
def boss_total(s,stage,ng=0):
    cfg = pve.boss_cfg_for(s,stage)
    hp,damage,_ = pve.encounter_stats_for_stage(stage,s,ng)
    phase = boss_phases.BOSS_PHASES.get(cfg["type"]) if cfg else None
    second = (phase.phase2_hp if phase and phase.phase2_hp is not None
              else hp*phase.phase2_hp_multiplier if phase else 0)
    return hp+second,damage


@lru_cache(maxsize=128)
def sector_total(s,ng):
    vals = [boss_total(s,t,ng)[0] for t in (5,10,15) if pve.boss_cfg_for(s,t)]
    return max(median(vals),boss_total(s,15,ng)[0]) if pve.boss_cfg_for(s,15) else median(vals)


@lru_cache(maxsize=15)
def available_risks(sector):
    ids = enemy_pool(sector)
    ranged = any(pve.normal_enemies.PROFILES[k].projectile for k in ids)
    close = any(not pve.normal_enemies.PROFILES[k].projectile for k in ids)
    return tuple(r for r in es.RISKS if
                 (r != "ranged" or ranged) and (r != "close" or close)
                 and (r != "switch" or (ranged and close)))


def available_bosses(sector, completed_stages, completed_campaigns, highest_campaign):
    """Only proven defeats; completed earlier sectors cover older profiles."""
    stages = {tuple(x) for x in completed_stages if len(x) == 2}
    cleared = set(completed_campaigns) | set(range(1, max(1, highest_campaign)))
    refs = {}
    for s in range(1,sector+1):
        for stage in (5,10,15):
            if s not in cleared and (s,stage) not in stages: continue
            cfg = pve.boss_cfg_for(s,stage)
            if cfg: refs[cfg["type"]] = (s,stage)
    return [refs[k] for k in sorted(refs)]


def roster_for(run):
    sector, wave = run["sector"],run["next_wave"]
    ids = enemy_pool(sector)
    refs = [tuple(ref) for ref in run["boss_refs"]] if "boss_refs" in run else boss_pool(sector)
    r = es.rules(wave,run["pressure"],run["risk"])
    if r["boss"]:
        order = list(refs)
        random.Random(es.seed_for(es.CONTENT,run["seed"],"boss-order")).shuffle(order)
        ix = (wave//10-1) if wave <= 200 else 20+(wave-200)//5-1
        return [("boss",order[ix % len(order)])],r
    if not ids:
        raise ValueError("Keine zulässigen normalen Gegner.")
    rng = random.Random(es.seed_for(es.CONTENT,run["seed"],wave,run["risk"]))
    heavy = sorted(ids,key=lambda k:(-float(pve.ENEMY_DATA[k].get("Base_HP",1)),k))
    ranged = [k for k in ids if pve.normal_enemies.PROFILES[k].projectile]
    close = [k for k in ids if k not in ranged]
    kind = es.wave_type(wave)
    if kind == "swarm":
        r["count"] = min(28,r["count"]+4)
    out = []
    for i in range(r["count"]):
        if run["risk"] == "ranged":
            choices = ranged if i%3 != 2 else ids
        elif run["risk"] == "close":
            choices = close if i%3 != 2 else ids
        elif run["risk"] == "switch":
            choices = close if i < (r["count"]+1)//2 else ranged
        elif kind == "swarm":
            choices = heavy[1:] or ids
        elif kind == "siege":
            choices = heavy[:2]
        elif kind == "elite":
            choices = heavy[:2] if i%3 == 0 else ids
        elif kind == "disruption":
            choices = ranged if i%3 != 2 else ids
        else:
            choices = ids
        out.append(("normal",rng.choice(choices or ids)))
    return out,r


class Director:
    def __init__(self,run):
        self.run = run
        self.roster,self.rules = roster_for(run)
        self.index = 0
        self.next_attack = 0.
        self.rng = random.Random(es.seed_for(run["seed"],run["next_wave"],"combat"))
        self.metrics = Counter()
        self.sources = Counter()
        self.abilities = Counter()
        self.originals = {}
        self.elapsed = 0.

    @contextmanager
    def random_scope(self):
        old = random.getstate()
        random.setstate(self.rng.getstate())
        try:
            yield
        finally:
            self.rng.setstate(random.getstate())
            random.setstate(old)

    def start(self,c):
        c.endless_director = self
        c.expedition_mode = True
        c.stage_cleared = False
        c.stage_id = 15 if self.rules["boss"] else 3
        c.spawn_queue = len(self.roster)
        c.spawn_timer = 0.
        c.boss_ref = None
        c.record_player_damage_taken = self.damage_taken
        c.record_arena_damage = self.damage_dealt
        for name in ("activate_overdrive","activate_shield_guard","activate_dodge","activate_emp",
                     "activate_champ_skill","activate_interior_command","activate_hangar_tech",
                     "energy_activate","activate_logistics","activate_bastion_discharge"):
            if not hasattr(c,name): continue
            original = self.originals[name] = getattr(c,name)
            def counted(*args,_name=name,_original=original,**kwargs):
                result = _original(*args,**kwargs)
                success = (result == "" if _name == "activate_interior_command"
                           else result is not False and result is not None)
                if success: self.abilities[_name] += 1
                return result
            setattr(c,name,counted)
        heal = self._heal = c._heal_player
        self.kills_before = c.kill_stats["normal"]
        self.cells_spent = self.loans_used = 0
        def healing(*args,**kwargs):
            result = heal(*args,**kwargs)
            self.metrics["healing"] += result
            return result
        c._heal_player = healing

    def stop(self,c):
        if hasattr(self,"_heal"): c._heal_player = self._heal
        for name,original in self.originals.items(): setattr(c,name,original)
        for name in ("record_player_damage_taken","record_arena_damage","endless_director"):
            if hasattr(c,name): delattr(c,name)

    def damage_dealt(self,source,raw,applied):
        self.sources[str(source)] += max(0.,applied)

    def damage_taken(self,raw,applied):
        self.metrics["damage"] += max(0.,applied)
        self.metrics["prevented"] += max(0.,raw-applied)

    def can_spawn(self,c):
        if self.index >= len(self.roster): return False
        if self.rules["boss"]: return True
        if len(c.enemies) >= self.rules["active"]: return False
        if self.run["risk"] == "switch" and self.index == (len(self.roster)+1)//2 and c.enemies:
            return False
        return True

    def spawn(self,c):
        kind,value = self.roster[self.index]
        i = self.index
        self.index += 1
        if kind == "boss":
            s,stage = value
            old = (c.campaign_id,c.stage_id)
            c.campaign_id,c.stage_id = s,stage
            try: c._spawn_single_enemy()
            finally: c.campaign_id,c.stage_id = old
            e = c.enemies[-1]
            ref_hp,ref_dmg = boss_total(s,stage,c.ng_plus)
            ratio = max(.8,min(1.2,ref_hp/sector_total(s,c.ng_plus)))
            sector = self.run["sector"]
            target = sector_total(sector,c.ng_plus)*(.015 if sector == 1 else .05+.95*((sector-1)/14)**2)*ratio
            _,sdmg = boss_total(sector,15,c.ng_plus)
            _,rdmg = boss_total(s,15,c.ng_plus)
            dratio = max(.8,min(1.2,ref_dmg/rdmg))
            e.hp *= target/ref_hp*self.rules["boss_hp"]
            e.max_hp = e.hp
            e.damage = max(1,round(sdmg*dratio*self.rules["boss_damage"]))
        else:
            c._spawn_single_enemy(forced_type=value)
            e = c.enemies[-1]
            kind = es.wave_type(self.run["next_wave"])
            factor = self.rules["hp"]*(.9 if kind == "swarm" else 1.8 if kind == "elite" and i%3 == 0 else 1.)
            e.hp *= factor
            e.max_hp *= factor
            e.damage = max(1,round(e.damage*self.rules["damage"]))
        e._endless_spawn_index = i
        c.spawn_timer = self.rules["interval"]

    def attack_enabled(self,c):
        busy = sum(bool(e.normal_action and e.normal_action.stage == "attack")
                   for e in c.enemies if not e.is_boss)
        return busy < self.rules["slots"] and c.combat_time >= self.next_attack

    def attack_started(self,c):
        self.next_attack = c.combat_time+.45

    def result(self,c):
        return dict(self.metrics, kills=max(0,c.kill_stats["normal"]-self.kills_before),
                    resources=self.metrics.get("resources",0)+self.cells_spent+self.loans_used)

    @staticmethod
    def start_resources(c):
        return ((c.repair_uses_left if c.repair_uses_left > 0 else 0)
                +c.room_scan_charges+getattr(c.research,"ammo_left",0))

    def remember_resources(self,c):
        self.resources_before = self.start_resources(c)


def capture(c,signature):
    data = checkpoint.capture(c,signature)
    data["endless_extra"] = {
        "champ_cd":checkpoint.pack(c.champ_cd),
        "drones":[asdict(d) for d in c.drones],
        "kill_stats":dict(c.kill_stats),
        "champion":({k:checkpoint.pack(getattr(c.champion_v2_runtime,k))
            for k in ("clock","lunara_next","guard_next","solar_next","kuroi_bonus_until",
                      "crit_until","crit_amount","heal_ticks","metrics","repair_next")
            if hasattr(c.champion_v2_runtime,k)} if c.champion_v2_runtime else {}),
        "position":None,
    }
    return data


def restore(c,data,signature):
    extra = data.get("endless_extra",{})
    drones = [pve.DroneUnit(**d) for d in extra.get("drones",[])]
    decoded = {k:checkpoint.unpack(v) for k,v in extra.get("champion",{}).items()}
    checkpoint.restore(c,data,signature)
    if "champ_cd" in extra: c.champ_cd = checkpoint.unpack(extra["champ_cd"])
    c.drones = drones
    c.kill_stats = dict(extra.get("kill_stats",c.kill_stats))
    if c.champion_v2_runtime:
        for k,v in decoded.items():
            setattr(c.champion_v2_runtime,k,v)


def supply_choices(c,run):
    from interior_energy import SYSTEMS
    from research_combat import MODE_LIMIT
    out = []
    if c.player_hp < c.max_player_hp: out.append("repair")
    if c.energy_room and any(c.energy_room.charges[k] < SYSTEMS[k].charges for k in c.energy_room.charges):
        out.append("defense")
    if 0 <= c.repair_uses_left < getattr(c,"endless_repair_capacity",0): out.append("cell")
    if c.room_scan_charges < getattr(c,"endless_scan_capacity",0): out.append("scan")
    ammo = c.research.loadout.get("ammo")
    if ammo and c.research.ammo_left < (4 if ammo == "F09" else 3):
        out.append("ammo")
    if c.command_room and c.command_room.points <= 80: out.append("command")
    return [k for k in out if es.supply_available(run,k)]


def apply_supply(c,run,key):
    from interior_energy import SYSTEMS
    if key not in supply_choices(c,run): raise ValueError("Versorgung nicht verfügbar.")
    if key == "repair": c._heal_player(.10*c.max_player_hp,"checkpoint")
    elif key == "defense":
        k = next(k for k in sorted(c.energy_room.charges) if c.energy_room.charges[k] < SYSTEMS[k].charges)
        c.energy_room.charges[k] += 1
    elif key == "cell": c.repair_uses_left += 1
    elif key == "scan": c.room_scan_charges += 1
    elif key == "ammo": c.research.ammo_left += 1
    elif key == "command": c.command_room.points += 20
    es.use_supply(run,key)
