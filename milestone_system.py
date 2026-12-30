# -*- coding: utf-8 -*-
"""Lifetime progression milestones with save-safe, one-time rewards."""
from __future__ import annotations

MILESTONES = (
    {"id": "level_5", "metric": "level", "goal": 5,
     "name": "ERSTER SCHRITT", "desc": "Spielerlevel 5 erreichen",
     "rewards": {"credits": 500, "cores": 2, "xp": 100}},
    {"id": "level_15", "metric": "level", "goal": 15,
     "name": "KAMPFERPROBT", "desc": "Spielerlevel 15 erreichen",
     "rewards": {"credits": 1800, "cores": 4, "xp": 300}},
    {"id": "level_30", "metric": "level", "goal": 30,
     "name": "VETERAN", "desc": "Spielerlevel 30 erreichen",
     "rewards": {"credits": 6000, "cores": 8, "quantum": 2}},
    {"id": "level_60", "metric": "level", "goal": 60,
     "name": "LEGENDE", "desc": "Maximales Spielerlevel erreichen",
     "rewards": {"credits": 18000, "cores": 20, "quantum": 8}},
    {"id": "clears_15", "metric": "stage_clears", "goal": 15,
     "name": "SEKTOR-PATROUILLE", "desc": "15 Missionen abschliessen",
     "rewards": {"credits": 1200, "cores": 3, "xp": 180}},
    {"id": "clears_75", "metric": "stage_clears", "goal": 75,
     "name": "FLOTTE IM EINSATZ", "desc": "75 Missionen abschliessen",
     "rewards": {"credits": 7500, "cores": 10, "quantum": 3}},
    {"id": "clears_225", "metric": "stage_clears", "goal": 225,
     "name": "GALAXIEBEZWINGER", "desc": "Alle 225 Missionen abschliessen",
     "rewards": {"credits": 30000, "cores": 30, "quantum": 12}},
    {"id": "kills_100", "metric": "kills", "goal": 100,
     "name": "ERSTER ABSCHUSS", "desc": "100 Gegner aktiv besiegen",
     "rewards": {"credits": 500, "xp": 120}},
    {"id": "kills_1000", "metric": "kills", "goal": 1000,
     "name": "GEFAECHTSERPROBT", "desc": "1.000 Gegner aktiv besiegen",
     "rewards": {"credits": 4000, "cores": 6, "xp": 400}},
    {"id": "bosses_5", "metric": "boss_kills", "goal": 5,
     "name": "BOSSJAEGER", "desc": "5 Bosse aktiv besiegen",
     "rewards": {"credits": 5000, "cores": 8, "quantum": 2}},
    {"id": "summons_10", "metric": "summons", "goal": 10,
     "name": "VERSTAERKUNG", "desc": "10 Einheiten beschwoeren",
     "rewards": {"credits": 1200, "cores": 3}},
    {"id": "summons_50", "metric": "summons", "goal": 50,
     "name": "FLOTTENAUFBAU", "desc": "50 Einheiten beschwoeren",
     "rewards": {"credits": 6000, "cores": 10, "quantum": 3}},
    {"id": "upgrades_10", "metric": "upgrades", "goal": 10,
     "name": "WERFT-INGENIEUR", "desc": "10 Verbesserungen kaufen",
     "rewards": {"credits": 1600, "cores": 4}},
    {"id": "upgrades_50", "metric": "upgrades", "goal": 50,
     "name": "FLOTTE AUFGERUESTET", "desc": "50 Verbesserungen kaufen",
     "rewards": {"credits": 10000, "cores": 12, "quantum": 4}},
    {"id": "champion_ranks_10", "metric": "champion_ranks", "goal": 10,
     "name": "CHAMPION-ELITE", "desc": "10 Champion-Rangaufstiege erzielen",
     "rewards": {"credits": 5000, "cores": 8, "quantum": 3}},
)

CATEGORIES = ("Kampagne", "Endless", "Schiffsausbau", "Champions", "Spielmodi", "Langzeitziele")
MILESTONES += tuple({"id":f"endless_{w}", "metric":"endless_wave", "goal":w,
    "name":f"ENDLESS {w}", "desc":f"Welle {w} abschließen",
    "rewards":{"credits":b*40,"cores":c,"quantum":q}}
    for w,b,c,q in ((25,2,1,2),(50,4,2,3),(100,8,3,5),(200,12,5,8),(500,20,8,12),(1000,40,12,20)))
MILESTONES += tuple({"id":f"campaign_unique_{n}", "metric":"campaign_unique", "goal":n,
    "name":f"KAMPAGNE {n}", "desc":f"{n} verschiedene Missionen abschließen",
    "rewards":{"quantum":q}} for n,q in ((15,1),(45,2),(75,3),(120,4),(180,5)))

import boss_rush
import fortress_defense
import anomalies

MILESTONES += tuple(
    dict(id=f"series_{mode.KEY}_{route}_{grade}", metric="mode_clear", goal=1,
         series_key=("" if mode is boss_rush else mode.KEY + "/") + f"{route}/{grade}",
         name=f"{name} · {difficulty.name}", desc=f"{mode.TITLE} · Automatisch bei Abschluss",
         rewards=dict(zip(("credits", "cores", "quantum"), mode.FIRST[route][grade])))
    for mode in (boss_rush, fortress_defense, anomalies)
    for route, (name, *_) in enumerate(mode.ROUTES)
    for grade, difficulty in enumerate(mode.GRADES))


def goal(identifier, metric, name, desc, target, **rewards):
    return dict(id=identifier, metric=metric, name=name, desc=desc, goal=target, rewards=rewards)


MILESTONES += (
    goal("nexus_first", "nexus", "NEXUS", "Ersten Skill übernehmen", 1, credits=100),
    goal("room_first", "rooms", "INNENAUSBAU", "Einen Raum ausbauen", 1, credits=300),
    goal("research_first", "research", "FORSCHUNG", "Eine Technologie erforschen", 1, cores=1),
    goal("expedition_first", "expeditions", "ENTDECKER", "Eine Expedition abschließen", 1, credits=300),
    goal("hull_8", "hull", "NEUER RUMPF", "Rumpfstufe 8 erreichen", 8, credits=500),
)


MASTERIES = (
    goal("mastery_ship", "upgrades", "WERFTMEISTER", "75 Ausbauten", 75, cores=1),
    goal("mastery_nexus", "nexus", "SPEZIALIST", "36 SP im Nexus investieren", 36, quantum=1),
    goal("mastery_champions", "champion_ranks", "STERNENFLOTTE", "15 Sterne insgesamt", 15, cores=2),
    goal("mastery_lab", "research", "TECHNOLOGE", "Vier Technologien erforschen", 4, credits=800),
    goal("mastery_endless", "endless_wave", "AUSDAUER", "Welle 150 erreichen", 150, quantum=2),
    goal("mastery_ops", "expeditions", "KARTOGRAF", "Fünf Expeditionen abschließen", 5, credits=600),
    goal("mastery_rush", "rush_wins", "BOSSMEISTER", "Drei verschiedene Rush-Abschlüsse", 3, cores=1),
    goal("mastery_defense", "defense_wins", "WÄCHTER", "Zwei Verteidigungsstufen schaffen", 2, credits=500),
    goal("mastery_anomalies", "anomaly_wins", "FELDFORSCHER", "Zwei Anomalienstufen schaffen", 2, credits=500),
    goal("mastery_campaign", "campaign_unique", "GALAXIS", "225 verschiedene Missionen", 225, quantum=3),
)
MILESTONES += MASTERIES


import campaign_system

# Each sector has a distinct set of mission objectives, with a single permanent receipt.
SECTOR_TARGETS = (
    (1, 2, 3), (2, 4, 5), (1, 5, 10), (3, 6, 9), (5, 10, 15),
    (2, 7, 12), (4, 8, 12), (3, 10, 15), (5, 8, 13), (1, 10, 15),
    (5, 9, 15), (4, 10, 14), (3, 7, 15), (5, 10, 14, 15), (5, 10, 15),
)
MILESTONES += tuple(
    goal(f"sector_{s}", f"sector_{s}", f"S{s} · {campaign_system.PLANETS[s]['name']}",
         "Missionen " + " / ".join(map(str, targets)), len(targets), credits=50*s)
    for s, targets in enumerate(SECTOR_TARGETS, 1)
)


def category(item):
    if item["id"].startswith("sector_"):
        return "Kampagne"
    if item["id"].startswith("mastery_"):
        return "Langzeitziele"
    metric = item["metric"]
    if metric == "endless_wave": return "Endless"
    if metric in ("stage_clears","campaign_unique"): return "Kampagne"
    if metric in ("upgrades","rooms","research","hull"): return "Schiffsausbau"
    if metric in ("summons","champion_ranks"): return "Champions"
    if metric in ("boss_kills","kills","mode_clear","expeditions"): return "Spielmodi"
    return "Langzeitziele"

MILESTONES += tuple(dict(goal(f"endgame_{key}", f"endgame_{key}", title, description, target),
                         automatic=True)
                    for key, title, description, target in (
                        ("routes", "BRUCHGALAXIE", "Alle Missionen auf Mittel und Hoch", 60),
                        ("seals", "PRÄZISION", "Alle fünf Präzisionsziele", 5)))
_BY_ID = {item["id"]: item for item in MILESTONES}
_METRICS = {item["metric"] for item in MILESTONES}


class MilestoneSystem:
    def __init__(self):
        self.progress = {metric: 0 for metric in _METRICS}
        self.claimed = set()

    def sync_profile(self, modules, summon, profile):
        from skilltree_v2 import live_profile
        evidence = {
            "campaign_unique": len(set(modules.completed_stages)),
            "endless_wave": modules.endless["highest_wave"],
            "hull": modules.ship_hull_level,
            "rooms": sum(modules.fortress_rooms.values()) + modules.hangar_interior_rank,
            "research": len(modules.interior_research["researched"]),
            "expeditions": len(modules.interior_expeditions["paid"]),
            "champion_ranks": sum(summon.v2.stars.values()),
            "nexus": live_profile.service().validate(profile)[1] if profile else 0,
        }
        for key, count, target in (("routes", len(modules.endgame["wins"]), 60),
                                   ("seals", len(modules.endgame["seals"]), 5)):
            identifier = "endgame_" + key
            evidence[identifier] = count
            if count >= target:
                self.claimed.add(identifier)
        clears = modules.series["clears"]
        evidence.update(rush_wins=sum("/" in key and key.count("/") == 1 for key in clears),
                        defense_wins=sum(key.startswith("fortress_defense/") for key in clears),
                        anomaly_wins=sum(key.startswith("anomalies/") for key in clears))
        evidence["upgrades"] = sum(max(0,m.level-1) for m in modules.modules.values()) + max(0,modules.ship_hull_level-1)
        evidence["summons"] = summon.v2.draws
        wins = set(modules.completed_stages)
        for sector, targets in enumerate(SECTOR_TARGETS, 1):
            evidence[f"sector_{sector}"] = sum((sector, stage) in wins for stage in targets)
        for metric, value in evidence.items():
            self.progress[metric] = max(self.progress[metric], value)
        for row in MILESTONES:
            if row.get("series_key") in modules.series["clears"]:
                self.claimed.add(row["id"])

    def visible(self, item):
        if item.get("automatic"):
            return self.progress[item["metric"]] > 0
        if item["metric"] in ("nexus", "research", "rooms", "expeditions", "champion_ranks", "endless_wave", "boss_kills"):
            return self.progress[item["metric"]] > 0 or self.is_claimed(item["id"])
        if item.get("series_key"):
            return self.is_claimed(item["id"])
        if item["id"].startswith("sector_"):
            return self.progress[item["metric"]] > 0
        if item["id"].startswith("mastery_"):
            return self.progress[item["metric"]] > 0
        return True

    def record(self, metric, amount=1):
        if metric not in _METRICS or metric == "level":
            return 0
        try:
            amount = int(amount)
        except (TypeError, ValueError, OverflowError):
            return 0
        if amount <= 0:
            return 0
        self.progress[metric] = max(0, int(self.progress.get(metric, 0))) + amount
        return amount

    def set_level(self, level):
        try:
            level = max(0, int(level))
        except (TypeError, ValueError, OverflowError):
            return
        self.progress["level"] = max(self.progress.get("level", 0), level)

    def progress_of(self, milestone):
        item = _BY_ID.get(milestone) if isinstance(milestone, str) else milestone
        if not item:
            return 0
        return min(item["goal"], max(0, int(self.progress.get(item["metric"], 0))))

    def is_claimed(self, milestone_id):
        return milestone_id in self.claimed

    def claimable(self, milestone_id):
        item = _BY_ID.get(milestone_id)
        return bool(item and not item.get("automatic") and item["metric"] != "mode_clear" and milestone_id not in self.claimed
                    and self.progress_of(item) >= item["goal"])

    def claim(self, milestone_id):
        item = _BY_ID.get(milestone_id)
        if not item or not self.claimable(milestone_id):
            return None
        self.claimed.add(milestone_id)
        return dict(item["rewards"])

    def claimable_count(self):
        return sum(self.claimable(item["id"]) for item in MILESTONES)

    def serialize(self):
        return {"version": 1,
                "progress": {key: int(max(0, value))
                             for key, value in self.progress.items()},
                "claimed": sorted(self.claimed)}

    def restore(self, data):
        if not isinstance(data, dict):
            return
        raw = data.get("progress", {})
        if isinstance(raw, dict):
            clean = dict(self.progress)
            for metric in _METRICS:
                value = raw.get(metric, clean[metric])
                if isinstance(value, bool):
                    continue
                try:
                    clean[metric] = max(0, int(value))
                except (TypeError, ValueError, OverflowError):
                    continue
            self.progress = clean
        claimed = data.get("claimed", [])
        if isinstance(claimed, (list, tuple, set)):
            self.claimed = {key for key in claimed
                            if isinstance(key, str) and key in _BY_ID}
