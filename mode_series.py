"""Profile-local settlement and recovery for finite PvE series."""
from collections import Counter
from copy import deepcopy
import random

import boss_rush as rush
import fortress_defense as defense
import anomalies
import endless_combat as combat
from endless_system import seed_for

MODES = {rush.KEY: rush, defense.KEY: defense, anomalies.KEY: anomalies}
WINDOW = 86400


def empty():
    return dict(version=1, serial=0, clock=0, awards=[], clears={}, records={}, pending=None)


def clean(raw):
    if raw is None:
        return empty()
    if not isinstance(raw, dict) or raw.get("version") != 1:
        raise ValueError("Unbekannter Modus-Spielstand.")
    data = deepcopy(raw)
    for key in ("serial", "clock"):
        if type(data.get(key)) is not int or data[key] < 0:
            raise ValueError("Ungültiger Laufzähler.")
    if not isinstance(data.get("awards"), list) or any(
            not isinstance(a, list) or len(a) not in (3, 4) or any(type(n) is not int or n < 0 for n in a[:3])
            or (len(a) == 4 and a[3] not in MODES)
            for a in data["awards"]):
        raise ValueError("Ungültige Modusabrechnung.")
    if not isinstance(data.get("records"), dict) or not isinstance(data.get("clears"), dict):
        raise ValueError("Ungültige Rekorde.")
    if any(type(n) is not int or n < 0 for n in data["clears"].values()):
        raise ValueError("Ungültige Abschlusszahl.")
    run = data.get("pending")
    if run is not None:
        if not isinstance(run, dict) or run.get("mode") not in MODES:
            raise ValueError("Unbekannter Einsatz.")
        mode = MODES[run["mode"]]
        for key in ("route", "grade", "position", "id", "banked", "seals", "kept", "supplies"):
            if type(run.get(key)) is not int or run[key] < 0:
                raise ValueError("Ungültiger Einsatzfortschritt.")
        if (run["route"] >= len(mode.ROUTES) or run["grade"] >= len(mode.GRADES)
                or run["id"] != data["serial"] or not isinstance(run.get("signature"), str)
                or not isinstance(run.get("fights"), list) or not isinstance(run.get("snapshot"), dict)
                or run["position"] != len(run["fights"])+1
                or run["position"] > len(mode.ROUTES[run["route"]][4])
                or not 0 <= run["kept"] <= run["seals"] <= len(run["fights"])
                or run.get("state") not in ("fight", "choice", "stop")
                or run.get("version") != mode.VERSION):
            raise ValueError("Ungültiger Einsatzprüfpunkt.")
    return data


def completed_sectors(highest, stages, campaigns, ng_plus):
    if ng_plus > 0:
        return set(range(1, 16))
    result = set(campaigns) | set(range(1, min(16, highest)))
    result.update(s for s, stage in stages if stage == 15)
    return result


def sectors(modules):
    return completed_sectors(modules.highest_campaign, modules.completed_stages,
                             modules.completed_campaigns, modules.ng_plus)


def begin(ledger, mode, route, grade, completed, signature, snapshot, bonus):
    if ledger["pending"]:
        raise ValueError("Ein Einsatz ist bereits gespeichert.")
    error = mode.unlock(ledger, route, grade, completed)
    if error:
        raise ValueError(error)
    ledger["serial"] += 1
    run = dict(mode=mode.KEY, version=mode.VERSION, id=ledger["serial"], route=route, grade=grade,
               sector=mode.ROUTES[route][1], ng=0, position=1, signature=signature, snapshot=snapshot,
               bonus=min(.15, max(0., bonus)), seed=seed_for(mode.KEY, route, grade, mode.VERSION),
               state="fight", fights=[], seals=0, kept=0, supplies=0, restored=False, banked=0,
               credits=0, cores=0, jewels=0, resumed=False, spent=0, elapsed=0., payments=[])
    ledger["pending"] = run
    return run


def record_key(mode, route, grade):
    prefix = "" if mode is rush else mode.KEY + "/"
    return f"{prefix}{route}/{grade}"


def key(run):
    return record_key(MODES[run["mode"]], run["route"], run["grade"])


def remaining(ledger, mode, now):
    cutoff = max(ledger["clock"], int(now)) - WINDOW
    used = [a for a in ledger["awards"] if a[0] > cutoff and
            (a[3] if len(a) == 4 else rush.KEY) == mode.KEY]
    return tuple(max(0, limit - sum(a[i] for a in used)) for i, limit in enumerate(mode.LIMITS, 1))


def bank(ledger, run, now, final):
    mode = MODES[run["mode"]]
    wins = len(run["fights"])
    if (ledger["pending"] is not run or run["state"] != "choice"
            or not all(f["won"] for f in run["fights"])
            or final != (wins == len(mode.ROUTES[run["route"]][4]))
            or (not final and wins % 2) or any(a[0] == wins for a in run["payments"])):
        raise ValueError("Prüfpunkt bereits abgerechnet oder ungültig.")
    ledger["clock"] = max(ledger["clock"], int(now))
    ledger["awards"] = [a for a in ledger["awards"] if a[0] > ledger["clock"] - WINDOW]
    route, grade = run["route"], run["grade"]
    gross = mode.credits(route, grade, wins, run["kept"], run["bonus"])
    credits = gross - run["banked"]
    cores = 0
    first = (0, 0, 0)
    if final:
        count = ledger["clears"].get(key(run), 0) + 1
        ledger["clears"][key(run)] = count
        cores = mode.cores(route, grade, count)
        if count == 1:
            first = mode.FIRST[route][grade]
    credit_left, core_left = remaining(ledger, mode, now)
    paid = min(credits, credit_left), min(cores, core_left)
    if any(paid):
        award = [ledger["clock"], *paid]
        if mode is not rush:
            award.append(mode.KEY)
        ledger["awards"].append(award)
    run["banked"] = gross
    run["capped_credits"] = run.get("capped_credits",0) + credits-paid[0]
    run["capped_cores"] = run.get("capped_cores",0) + cores-paid[1]
    run["payments"].append([wins, *paid])
    run["state"] = "finished" if final else "stop"
    total = paid[0] + first[0], paid[1] + first[1], first[2]
    for name, value in zip(("credits", "cores", "jewels"), total):
        run[name] += value
    return total


def finish(ledger, run, outcome):
    if ledger["pending"] is not run or (outcome == "win") != (run["state"] == "finished"):
        raise ValueError("Ungültiger Abschluss.")
    row = dict(outcome=outcome, seconds=run["elapsed"], seals=run["seals"], wins=sum(f["won"] for f in run["fights"]),
               loss=sum(f["loss"] for f in run["fights"]), fights=run["fights"],
               credits=run["credits"], cores=run["cores"], jewels=run["jewels"],
               resumed=run["resumed"], supplies=run["supplies"],
               capped_credits=run.get("capped_credits",0), capped_cores=run.get("capped_cores",0))
    if run["mode"] == rush.KEY and outcome == "win":
        count = len(run["fights"])
        medal = "Gold" if run["seals"] == count else "Silber" if run["seals"] >= (2, 4, 5)[run["route"]] else "Bronze"
        row["medal"] = medal
    keys = ledger["records"].setdefault(f"{key(run)}/v{run['version']}", {})
    rankings = {"progress": (-row["wins"], row["seconds"] if not run["resumed"] else 1e30)}
    if outcome == "win":
        tie = (row["seconds"],) if not run["resumed"] else (1e30,)
        rankings.update(precision=(-row["seals"], *tie), hull=(row["loss"], *tie))
        if not run["resumed"]:
            rankings["time"] = (row["seconds"],)
    for label, score in rankings.items():
        if label not in keys or list(score) < keys[label]["score"]:
            keys[label] = dict(row, score=list(score))
    if "medal" in row:
        keys["medal"] = max(keys.get("medal", 0), ("Bronze", "Silber", "Gold").index(medal)+1)
    ledger["pending"] = None
    return row


class Director(combat.Director):
    """Reuse the Endless PvE hooks and deterministic random scope for finite encounters."""
    def __init__(self, run):
        self.run = run
        self.position = run["position"]
        self.mode = MODES[run["mode"]]
        self.route = run["route"]
        self.grade = run["grade"]
        self.roster = [("boss", self.mode.ROUTES[self.route][4][self.position-1])]
        self.rules = dict(boss=True, active=1, slots=1, interval=0.)
        self.index = 0
        self.next_attack = 0.
        self.rng = random.Random(seed_for(run["seed"], self.position))
        self.metrics = Counter()
        self.sources = Counter()
        self.abilities = Counter()
        self.originals = {}
        self.elapsed = 0.
        self.precision = None
        self.modules = Counter()
        self.loss = 0.
        self.started_at = 0.
        self.interruptions = 0
        if self.mode is not rush:
            self.mode.encounter(self)

    def start(self, c):
        super().start(c)
        del c.endless_director
        c.series_director = self
        self.started_at = c.combat_time
        self.initial_hp = c.player_hp
        self.resources_before = self.start_resources(c)
        self.command_start = c.commander_runtime.metrics["interruptions"] if c.commander_runtime else 0
        self.energy_start = dict(c.energy_room.charges) if c.energy_room else {}

    def stop(self, c):
        super().stop(c)
        if getattr(c, "series_director", None) is self:
            del c.series_director

    def can_spawn(self, c):
        return self.index < len(self.roster) and len(c.enemies) < self.rules["active"]

    def spawn(self, c):
        if self.mode is not rush:
            c.campaign_id, c.stage_id = self.run["sector"], 3
            c._spawn_single_enemy(forced_type=self.roster[self.index][1])
            enemy = c.enemies[-1]
            enemy._endless_spawn_index = self.index
            self.index += 1
            self.mode.configure(self, enemy)
            c.spawn_timer = self.rules["interval"]
            return
        sector, stage = self.roster[0][1]
        c.campaign_id, c.stage_id = sector, stage
        c._spawn_single_enemy()
        boss = c.enemies[-1]
        self.index += 1
        boss._endless_spawn_index = 0
        boss.hp, boss.damage = self.mode.stats(self.route, self.grade, self.position)
        boss.max_hp = boss.hp
        level = rush.GRADES[self.grade]
        boss.rush_grade = self.grade
        boss.rush_pause = level.pause
        boss.rush_opening = level.opening
        boss.rush_reload = level.reload
        boss.rush_stomp = level.stomp
        for module in boss.boss_modules:
            module.hp = module.max_hp = boss.hp * combat.pve.SPIRE_WALKER_COMBAT["module_hp_fraction"]
        self.precision = rush.Precision(boss, c.max_player_hp)

    def module_hit(self, enemy, source, applied):
        self.modules[source] += applied

    def body_hit(self, enemy, applied, now, source):
        if self.mode is anomalies:
            anomalies.strike(self, source, applied, now)
        if self.precision and enemy is self.precision.boss:
            self.precision.strike(applied, now - self.started_at)

    def incoming(self, loss, source, debt, command, kind, guarded):
        total = loss + (max(0., command.debt-debt) if command else 0.)
        self.loss += total
        if self.mode is not rush:
            self.mode.hit(self, total, source, kind, guarded)
        if self.precision and source is self.precision.boss:
            self.precision.incoming(total)

    def observe(self, c):
        if c.commander_runtime:
            self.interruptions = c.commander_runtime.metrics["interruptions"] - self.command_start
        self.elapsed = c.combat_time - self.started_at
        if self.precision:
            self.precision.observe(self.elapsed)
        if self.mode is defense and self.integrity <= 0:
            c.stage_cleared = False

    def result_row(self, c, won):
        objective = self.precision
        seal = bool(won and (objective.result() if objective else self.mode.objective(self)))
        return dict(position=self.position, seconds=self.elapsed, hp=c.player_hp, loss=self.loss/c.max_player_hp,
                    integrity=getattr(self, "integrity", None), fields=sorted(getattr(self,"used", set())),
                    damage=self.loss, sources=dict(self.sources), modules=dict(self.modules),
                    abilities=dict(self.abilities), healing=self.metrics["healing"],
                    defenses={key: count-c.energy_room.charges[key] for key, count in self.energy_start.items()},
                    prevented=self.metrics["prevented"],
                    resources=max(0, self.resources_before-self.start_resources(c)), seal=seal,
                    fallback=bool(seal and objective and objective.fallback), phase2=objective.phase_time if objective else None,
                    disabled=objective.module_time if objective else None, energy=objective.energy if objective else 0,
                    interruptions=self.interruptions, won=won)
