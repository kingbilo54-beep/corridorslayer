"""Safe JSON checkpoints at expedition waypoint boundaries."""
from collections import Counter, OrderedDict, deque
from math import isfinite

VERSION = 1
COMBAT_FIELDS = (
    "player_hp","combat_time","_last_stand_used","main_fire_enabled","auto_fire_timer",
    "drone_timer","overdrive_timer","overdrive_cd","retaliate_timer","retaliate_tick",
    "shield_guard_timer","shield_guard_cd","shield_guard_feedback_timer","emp_cd",
    "dodge_cd","dodge_timer","dodge_elapsed","dodge_offset_y","crit_buff_t","crit_buff_pct",
    "room_scan_charges","room_scan_timer","repair_uses_left","champ_cd","module_damage_dealt",
    "modules_destroyed","defense_damage_reduced","dodge_avoided_hits","cannon_mode_override",
)
RUNTIMES = ("command_room","energy_room","crew_room","interior_hangar","research",
            "arsenal_runtime","drone_runtime","commander_runtime","bastion_runtime",
            "survival_runtime","logistics_runtime")
SKIP = frozenset(("stats","config","loadout","rank","reactor_rank","defense_rank","reserve_mode",
    "assignments","roles","slots","effects","events","muzzle","target_id","requested",
    "leader","focus","mark","module","selected","selected_module","confirmed","jam_locks",
    "contacts","immune","precision_attacks","seen_kills","pending","mine","mine_order",
    "secondary","beam","beam_target","relay_link","budget","last_gain_record","muzzle_pulse"))
COMMAND_GLOBAL = frozenset(("total","bastion","barrage","fleet"))

def pack(v):
    if v is None or type(v) in (str,int,bool):
        return v
    if type(v) is float:
        if isfinite(v):
            return v
        return {"t":"float","v":"-inf" if v < 0 else "inf"} if v == v else None
    if isinstance(v,Counter):
        return {"t":"counter","v":[[pack(k),pack(x)] for k,x in v.items()]}
    if isinstance(v,dict):
        return {"t":"dict","v":[[pack(k),pack(x)] for k,x in v.items()]}
    if isinstance(v,deque):
        return {"t":"deque","max":v.maxlen,"v":[pack(x) for x in v]}
    if isinstance(v,(list,tuple,set)):
        return {"t":type(v).__name__,"v":[pack(x) for x in v]}
    raise ValueError("Nicht speicherbarer Laufzeitzustand")

def unpack(v):
    if v is None or type(v) in (str,int,bool,float):
        if type(v) is float and not isfinite(v):
            raise ValueError("Ungültige Zahl")
        return v
    if not isinstance(v,dict) or "t" not in v:
        raise ValueError("Ungültiger Prüfpunkt")
    t, data=v["t"],v.get("v")
    if t=="float" and data in ("-inf","inf"):
        return float(data)
    if not isinstance(data,list):
        raise ValueError("Ungültiger Prüfpunkt")
    if t in ("dict","counter"):
        result={unpack(k):unpack(x) for k,x in data}
        return Counter(result) if t=="counter" else result
    values=[unpack(x) for x in data]
    if t=="list": return values
    if t=="tuple": return tuple(values)
    if t=="set": return set(values)
    if t=="deque": return deque(values,maxlen=v.get("max"))
    raise ValueError("Unbekannter Prüfpunkt-Typ")

def capture(combat, signature):
    state={"version":VERSION,"signature":signature,"combat":{},"runtimes":{}}
    if hasattr(combat, "max_player_hp"):
        state["max_player_hp"] = pack(combat.max_player_hp)
    for key in COMBAT_FIELDS:
        if hasattr(combat,key):
            state["combat"][key]=pack(getattr(combat,key))
    for name in RUNTIMES:
        obj=getattr(combat,name,None)
        if obj is None:
            continue
        values={}
        for key,value in vars(obj).items():
            if key in SKIP:
                continue
            if name=="command_room" and key=="active":
                values[key]={k:{a:getattr(active,a) for a in
                    ("key","until","point","mode","remaining","armed")}
                    for k,active in value.items() if k in COMMAND_GLOBAL and active.target is None}
                continue
            try:
                values[key]=pack(value)
            except ValueError:
                # Target references and transient visuals are not carried between waypoints.
                pass
        state["runtimes"][name]=values
    return state

def restore(combat, state, signature):
    if (not isinstance(state,dict) or state.get("version")!=VERSION
            or state.get("signature")!=signature):
        raise ValueError("Ausrüstung oder Dienstposten weichen vom Einsatzprüfpunkt ab.")
    if not isinstance(state.get("combat"),dict) or not isinstance(state.get("runtimes"),dict):
        raise ValueError("Ungültiger Einsatzprüfpunkt.")
    # Decode everything before changing live state.
    changes=[]
    for key,value in state.get("combat",{}).items():
        if key in COMBAT_FIELDS and hasattr(combat,key):
            decoded = unpack(value)
            if key == "player_hp" and hasattr(combat, "max_player_hp"):
                old_max = state.get("max_player_hp", getattr(
                    combat, "legacy_checkpoint_max_hp", combat.max_player_hp))
                if (type(old_max) not in (int, float) or not isfinite(old_max) or old_max <= 0
                        or type(decoded) not in (int, float) or not isfinite(decoded)):
                    raise ValueError("Ungültige Hülle im Einsatzprüfpunkt.")
                if old_max != combat.max_player_hp:
                    decoded = min(1., max(0., decoded / old_max)) * combat.max_player_hp
            changes.append((combat,key,decoded))
    for name,values in state.get("runtimes",{}).items():
        if name not in RUNTIMES:
            continue
        obj=getattr(combat,name,None)
        if obj is None or not isinstance(values,dict):
            raise ValueError("Einsatzsystem ist nicht verfügbar.")
        for key,value in values.items():
            if key in SKIP or key not in vars(obj):
                continue
            if name=="command_room" and key=="active":
                from interior_command import Active
                if not isinstance(value,dict) or any(not isinstance(v,dict) for v in value.values()):
                    raise ValueError("Ungültiger Kommandoprüfpunkt.")
                decoded={k:Active(**v) for k,v in value.items() if k in COMMAND_GLOBAL}
            else:
                decoded=unpack(value)
            changes.append((obj,key,decoded))
    for obj,key,value in changes:
        setattr(obj,key,value)
