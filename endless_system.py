"""Fixed Endless V4 rules and profile-local, serializable reward ledger."""
from copy import deepcopy
import hashlib
import math
import random

VERSION = 1
CONTENT = "v4"
RISKS = ("standard", "storm", "armor", "ranged", "close", "switch", "boss")
WAVE_TYPES = ("swarm", "siege", "elite", "disruption", "mixed")
RISK_NAMES = dict(zip(RISKS, ("Standard", "Sturmflotte", "Panzerverband", "Fernfeuer",
                              "Nahkampfdruck", "Wechselverband", "Bossdruck")))
TYPE_NAMES = dict(zip(WAVE_TYPES + ("boss",), ("Schwarm", "Belagerung", "Elite", "Störung", "Gemischt", "Boss")))
CREDIT_LIMIT = 100000
CORE_LIMIT = 12
WINDOW = 86400
LAST_TEN_WAVE_BOSS = 200
MAX_REWARD_WAVE = 500
SECOND_CORE_FROM = 50
SUPPLY_KEYS = ("repair", "defense", "cell", "scan", "ammo", "command")
MILESTONES = ((25, 2, 1, 2), (50, 4, 2, 3), (100, 8, 3, 5),
              (200, 12, 5, 8), (500, 20, 8, 12), (1000, 40, 12, 20))


def rules(wave, pressure=0, risk="standard"):
    if type(wave) is not int or wave < 1 or pressure not in (0, 1, 2) or risk not in RISKS:
        raise ValueError("Ungültige Endless-Regeln.")
    k = (wave-1)/100
    z = math.log1p(k)
    t = max(0., (wave-150)/100)
    h = (1+.35*z+.65*k**1.35)*(1+.025*t*t)*(1+.15*pressure)/(1+.15*t)
    d = (1+.30*z+.85*k**1.45)*(1+.006*t*t)*(1+.20*pressure)/(1+.45*t)
    r = dict(hp=h, damage=d, boss_hp=h*(1+.025*(wave//50))/(1+.35*t),
             boss_damage=d*(1+.06*(wave//50))/(1+.60*t),
             count=min(24, 4+int(2.5*math.log2(1+wave/10))+wave//100),
             active=min(6, 3+int(math.log2(1+wave/40))),
             slots=min(4, 1+int(math.log2(1+wave/20))+pressure),
             interval=max(.8, 2.4/(1+.18*math.log1p(wave/20))/(1+.08*pressure)),
             boss=wave % (10 if wave <= LAST_TEN_WAVE_BOSS else 5) == 0)
    if risk == "storm":
        r.update(count=min(28,r["count"]+4), hp=r["hp"]*.90, interval=max(.8,r["interval"]*.85))
    elif risk == "armor":
        r.update(count=max(2,r["count"]-2), hp=r["hp"]*1.25, boss_hp=r["boss_hp"]*1.15)
    elif risk == "close":
        r["slots"] = min(4,r["slots"]+1)
    elif risk == "boss":
        r.update(count=max(2,r["count"]-3), boss_hp=r["boss_hp"]*1.10,
                 boss_damage=r["boss_damage"]*1.12)
    return r


def base_credit(sector):
    s = max(1,min(15,int(sector)))
    return math.floor(40+25*(s-1)-15/16*max(0,s-7)**2+.5)


def checkpoint_factor_milli(wave):
    """Fixed depth premium per 10 waves, in thousandths (1.00 to 2.70)."""
    w = min(MAX_REWARD_WAVE, max(10, wave))
    # Enemy count grows fastest early on. Interpolate through W10/30/100/500.
    if w <= 30:
        return 1000 + 20 * (w - 10)
    if w <= 100:
        return 1400 + 500 * (w - 30) // 70
    return 1900 + 2 * (w - 100)


def payout_limits(wave):
    """A deeper checkpoint can use more of the same rolling slot budget."""
    w = min(MAX_REWARD_WAVE, max(0, wave))
    deep = max(0, w - 100)
    credits = CREDIT_LIMIT + 125 * deep
    cores = CORE_LIMIT + min(4, max(0, w // 10 - 6)) + deep // 50
    return credits, cores


def checkpoint_rewards(wave, credits, cores, log_bonus, risk):
    """Quote unbanked base rewards once, including sections begun on old saves."""
    # Two five-wave sections would otherwise yield 18 B instead of 14 B.
    short = wave > LAST_TEN_WAVE_BOSS
    numerator, denominator = (7, 9) if short else (1, 1)
    # All current logistics rates are exact in basis points. Round credits
    # only at settlement, including the additive challenge premium.
    bonus_bp = round(min(.15, max(0., log_bonus)) * 10000)
    if risk != "standard":
        bonus_bp += 1000
    amount = (credits * checkpoint_factor_milli(wave) * numerator * (10000 + bonus_bp)
              // (1000 * denominator * 10000))
    return amount, cores * (2 if SECOND_CORE_FROM <= wave <= LAST_TEN_WAVE_BOSS else 1)


def wave_type(wave):
    if rules(wave)["boss"]:
        return "boss"
    bosses = wave//10 if wave <= 200 else 20+(wave-200)//5
    return WAVE_TYPES[(wave-bosses-1) % len(WAVE_TYPES)]


def seed_for(*parts):
    return int.from_bytes(hashlib.sha256(repr(parts).encode("utf-8")).digest()[:8], "big")


def composition(wave, pressure, risk, pool, boss_pool, seed):
    """Return a stable list of enemy IDs or one boss encounter reference."""
    if not pool or not boss_pool:
        raise ValueError("Keine zulässigen Gegner verfügbar.")
    r = rules(wave, pressure, risk)
    rng = random.Random(seed_for(CONTENT, seed, wave))
    if r["boss"]:
        # Shuffled cycles preserve variety without immediate repeated archetypes.
        order = list(boss_pool)
        random.Random(seed_for(CONTENT, seed, "boss-order")).shuffle(order)
        ix = (wave//10-1) if wave <= 200 else 20+(wave-200)//5-1
        return [("boss", order[ix % len(order)])]
    from collections import Counter
    types = {k: [] for k in ("ranged","close","elite","disruption","swarm")}
    for name in sorted(pool):
        tags = pool[name]
        for tag in types:
            if tag in tags:
                types[tag].append(name)
    all_names = sorted(pool)
    kind = wave_type(wave)
    desired = {"swarm": ("swarm",), "siege": ("ranged",), "elite": ("elite",),
               "disruption": ("disruption",), "mixed": ("close","ranged","disruption")}[kind]
    if risk == "ranged": desired = ("ranged","ranged","all")
    if risk == "close": desired = ("close","close","all")
    result = []
    for i in range(r["count"]):
        tag = desired[i % len(desired)]
        names = types.get(tag) or all_names
        result.append((rng.choice(names), 1 if risk == "switch" and i >= (r["count"]+1)//2 else 0))
    return result


def empty():
    return dict(version=VERSION, serial=0, highest_wave=0, pending=None, records={},
                awards=[], clock=0, settlements=[])


def clean(raw):
    if raw is None: return empty()
    if not isinstance(raw,dict) or raw.get("version") != VERSION:
        raise ValueError("Unbekanntes Endless-Speicherformat.")
    out = empty()
    for key in ("serial","highest_wave","clock"):
        try: out[key] = max(0,int(raw.get(key,0)))
        except (ValueError,TypeError,OverflowError): pass
    for key, typ in (("pending",dict),("records",dict),("awards",list),("settlements",list)):
        value = raw.get(key)
        if isinstance(value,typ): out[key] = deepcopy(value)
    p = out["pending"]
    if p is not None:
        ints = ("id","sector","ng","pressure","seed","next_wave","checkpoint","credits","cores")
        if (any(type(p.get(k)) is not int or p[k] < 0 for k in ints)
            or not 1 <= p["sector"] <= 15 or p["next_wave"] < 1
            or p["pressure"] not in (0,1,2) or p.get("risk") not in RISKS
            or not isinstance(p.get("signature"),str) or not isinstance(p.get("stats"),dict)
            or not isinstance(p.get("at_checkpoint"),bool)
            or (p.get("snapshot") is not None and not isinstance(p["snapshot"],dict))):
            raise ValueError("Ungültiger gespeicherter Endless-Lauf.")
    if any(not isinstance(a,list) or len(a)!=3 or
           any(type(n) is not int or n<0 for n in a) for a in out["awards"]):
        raise ValueError("Ungültiger Endless-Auszahlungsnachweis.")
    return out


def begin(ledger, sector, ng, pressure, risk, highest_campaign, max_ng, signature, boss_refs=None):
    if ledger["pending"] is not None:
        raise ValueError("Ein Endless-Lauf ist bereits gespeichert.")
    if not 1 <= sector <= min(15,highest_campaign) or not 0 <= ng <= max_ng:
        raise ValueError("Startsektor oder NG+ ist noch gesperrt.")
    if pressure not in (0,1,2) or ledger["highest_wave"] < (0,50,150)[pressure] or risk not in RISKS:
        raise ValueError("Druckstufe oder Herausforderung ist gesperrt.")
    ledger["serial"] += 1
    serial = ledger["serial"]
    ledger["pending"] = dict(id=serial, sector=sector, ng=ng, pressure=pressure, risk=risk,
        signature=signature, variant=risk, seed=seed_for(CONTENT,serial,sector,ng,pressure), next_wave=1,
        checkpoint=0, credits=0, cores=0, snapshot=None, supply_ready={}, at_checkpoint=False,
        stats=dict(seconds=0., kills=0, damage=0., prevented=0., healing=0., resources=0,
                   wave_seconds=0., waves=0, by_type={}))
    if boss_refs is not None:
        if not boss_refs:
            ledger["pending"] = None
            ledger["serial"] -= 1
            raise ValueError("Keine belegten Bossbegegnungen verfügbar.")
        ledger["pending"]["boss_refs"] = [list(ref) for ref in boss_refs]
    return ledger["pending"]


def select_section_risk(run, risk, available):
    if not run["at_checkpoint"] or risk not in available or risk not in RISKS:
        raise ValueError("Herausforderung für diesen Abschnitt nicht verfügbar.")
    if risk != run["risk"]:
        run["variant"] = "mixed"
        run["risk"] = risk


def complete_wave(ledger, run, elapsed, metrics):
    if ledger["pending"] is not run:
        raise ValueError("Lauf ist nicht aktiv.")
    wave = run["next_wave"]
    first = wave > ledger["highest_wave"]
    ledger["highest_wave"] = max(ledger["highest_wave"],wave)
    if first: run["stats"]["jewels"] = run["stats"].get("jewels",0)+1
    r = rules(wave,run["pressure"],run["risk"])
    run["credits"] += (5 if r["boss"] else 1)*base_credit(run["sector"])
    run["cores"] += int(r["boss"])
    for field in ("sources","abilities"):
        target = run["stats"].setdefault(field,{})
        for key,value in metrics.get(field,{}).items():
            target[key] = target.get(key,0)+max(0,value)
    run["stats"]["seconds"] += max(0.,elapsed)
    run["stats"]["waves"] += 1
    kind = wave_type(wave)
    risks = run["stats"].setdefault("challenges",{})
    risks[run["risk"]] = risks.get(run["risk"],0)+1
    bucket = run["stats"]["by_type"].setdefault(kind,dict(waves=0,seconds=0.))
    bucket["waves"] += 1
    bucket["seconds"] += max(0.,elapsed)
    for k in ("kills","damage","prevented","healing","resources"):
        run["stats"][k] += max(0,metrics.get(k,0))
    run["next_wave"] += 1
    if r["boss"]:
        run["checkpoint"] += 1
        run["at_checkpoint"] = True
    return first, r["boss"]


def bank(ledger, run, now, log_bonus=0.):
    if ledger["pending"] is not run or not run["at_checkpoint"]:
        raise ValueError("Kein gültiger Prüfpunkt.")
    key = f'{run["id"]}:{run["checkpoint"]}'
    if key in ledger["settlements"]:
        raise ValueError("Prüfpunkt bereits abgerechnet.")
    now = max(int(now),ledger["clock"])
    ledger["clock"] = now
    ledger["awards"] = [a for a in ledger["awards"] if a[0] > now-WINDOW]
    used_c = sum(a[1] for a in ledger["awards"])
    used_d = sum(a[2] for a in ledger["awards"])
    wave = run["next_wave"] - 1
    credit_limit, core_limit = payout_limits(wave)
    gross_c, gross_d = checkpoint_rewards(wave, run["credits"], run["cores"], log_bonus, run["risk"])
    credits = min(max(0, credit_limit - used_c), gross_c)
    cores = min(max(0, core_limit - used_d), gross_d)
    if credits or cores: ledger["awards"].append([now,credits,cores])
    ledger["settlements"].append(key)
    ledger["settlements"] = ledger["settlements"][-128:]
    stats = run["stats"]
    stats["credits"] = stats.get("credits",0)+credits
    stats["cores"] = stats.get("cores",0)+cores
    stats["capped_credits"] = stats.get("capped_credits",0) + gross_c - credits
    stats["capped_cores"] = stats.get("capped_cores",0) + gross_d - cores
    run["last_payout"] = dict(credits=credits, cores=cores, limited=(credits, cores) != (gross_c, gross_d))
    run["credits"] = run["cores"] = 0
    return credits,cores


def record(ledger, run, outcome):
    key = f'v{VERSION}:c{CONTENT}:ng{run["ng"]}:s{run["sector"]}:p{run["pressure"]}:{run.get("variant",run["risk"])}'
    if outcome != "extracted":
        run["stats"]["lost_credits"] = run["credits"]
        run["stats"]["lost_cores"] = run["cores"]
    row = dict(wave=run["next_wave"]-1, seconds=run["stats"]["seconds"],
               outcome=outcome, stats=deepcopy(run["stats"]))
    old = ledger["records"].get(key)
    if not old or (row["wave"],-row["seconds"]) > (old["wave"],-old["seconds"]):
        ledger["records"][key] = row
    ledger["pending"] = None


def supply_available(run, key):
    return key in SUPPLY_KEYS and run["checkpoint"] >= run["supply_ready"].get(key,0)


def use_supply(run,key):
    if not run["at_checkpoint"] or not supply_available(run,key):
        raise ValueError("Versorgung noch gesperrt.")
    run["supply_ready"][key] = run["checkpoint"]+2
