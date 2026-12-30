# -*- coding: utf-8 -*-
"""CORRIDOR SLAYER | PAKET 8 - RPG-KONFIGURATION (ZENTRALE QUELLE)
==================================================================
Alle Werte des RPG-Progressionssystems an einem Ort:
  - XP-Kurve des Spielerlevels
  - Kampagnen-XP (First Clear / Wiederholung / Elite / Boss)
  - Daily-/Weekly-Quest-Pools, Boni und Belohnungen
  - Beschwörung: Kosten, Wahrscheinlichkeiten, Duplikat-Entschädigung
  - Einheiten-Katalog (12 Einheiten, 4 Seltenheitsstufen)

KEINE anderen Datei darf Balance-Werte dieses Systems hart kodieren.
Nur diese Datei aendern, um zu balancen.
"""
import math
import json
import os
import re

# ----------------------------------------------------------------------
# Ressourcen
# ----------------------------------------------------------------------
QUANTUM_NAME = "QUANTUM"          # Premium-Waehrung (Anzeige im HUD)

# ----------------------------------------------------------------------
# SCHRITT 3: ZENTRALER BALANCE-BLOCK
# ----------------------------------------------------------------------
# Alle globalen Balancing-Koeffizienten des Spiels an EINEM Ort. Vorher
# verstreut (pve_system.py, module_system.py, skill_tree.py) - die drei
# Module importieren die Werte jetzt nur noch. HIER aendern zum
# Balancen, Werte exakt wie zuvor (nichts verschoben, nur umgezogen).

# NEU PAKET 4: Globale Balancing-Koeffizienten (wirken auch auf Excel-Werte)
BAL_PLAYER_DMG = 1.6    # Kanonenschaden x1.6  -> Grundausstattung traegt die ersten Stufen
BAL_PLAYER_RATE = 0.88  # Feuerintervall x0.88 -> schneller
DRIVE_FIRE_RATE_PER_LEVEL = 0.08  # +8 % tatsaechliche Feuerrate je Antriebsstufe
QUICK_FIRE_INTERVAL_FACTOR = 0.94
EMERGENCY_COOLING_INTERVAL_FACTOR = 0.75
BAL_PLAYER_HP = 1.4     # Huelle x1.4
BAL_ENEMY_HP = 0.85     # Gegner-HP x0.85
BAL_ENEMY_DMG = 0.7     # Gegner-Schaden x0.7
BAL_BOSS_HP = 1.25      # PAKET 8.8: Boss-HP x1.25 (vorher x0.7 - Boss viel zu leicht)


# Hauptkanone: geprüfte Kaufkurve.
MAIN_CANNON_BASE_DAMAGE = 19.2
MAIN_CANNON_EARLY_GROWTH = 1.22
MAIN_CANNON_LATE_GROWTH = 1.94
MAIN_CANNON_EARLY_PURCHASES = 3
MAIN_CANNON_LATE_PURCHASES = 7
MAIN_CANNON_END_GROWTH = 1.45
DRONE_END_GROWTH = 1.65
DRONE_END_RANK_BONUS = .30


def drive_fire_rate_multiplier(level):
    """Linearer Feuerratenbonus des Antriebs ohne Skill-/Championeffekte."""
    level = max(1, int(level))
    return 1.0 + DRIVE_FIRE_RATE_PER_LEVEL * (level - 1)


def cannon_base_damage(level, base_damage, level_multiplier):
    """Grundschaden der Hauptkanone vor Boni. Alte Argumente bleiben kompatibel."""
    purchases = max(0, int(level) - 1)
    return (MAIN_CANNON_BASE_DAMAGE
            * MAIN_CANNON_EARLY_GROWTH ** min(purchases, MAIN_CANNON_EARLY_PURCHASES)
            * MAIN_CANNON_LATE_GROWTH ** min(MAIN_CANNON_LATE_PURCHASES,
                                              max(0, purchases - MAIN_CANNON_EARLY_PURCHASES))
            * MAIN_CANNON_END_GROWTH ** max(0, purchases - MAIN_CANNON_EARLY_PURCHASES
                                            - MAIN_CANNON_LATE_PURCHASES))


def support_cannon_base_damage(level, base_damage, level_multiplier):
    """Bisherige Grundkurve für Drohnen und unterstützende Fähigkeiten."""
    return (float(base_damage) * float(level_multiplier) ** (max(1, int(level)) - 1)
            * BAL_PLAYER_DMG)


def drone_damage_factor(cannon, level_multiplier, mastery=0):
    """Late offensive drone growth relative to the unchanged support curve."""
    steps = max(0, min(15, int(cannon)) - 11)
    if not steps:
        return 1.0
    return (DRONE_END_GROWTH / level_multiplier) ** steps * (
        1 + DRONE_END_RANK_BONUS * mastery * steps / 4)


def hangar_drone_count(level, extra=0):
    """Drohnen sind erst ab Hangarstufe 2 verfügbar."""
    level = max(1, int(level))
    return max(0, min(6, level - 1 + int(extra))) if level > 1 else 0


def hangar_damage_multiplier(level):
    return 1.0 + 0.04 * max(0, min(8, int(level) - 7))


def repair_regeneration(level, repair_per_level):
    """Grundregeneration einschließlich Reparaturmodul, ohne Skills."""
    level = max(1, int(level))
    return 1.5 + (level * float(repair_per_level) if level > 1 else 0.0)

# PAKET 8.4: OEKONOMIE-BREMSKLOETZE (Ressourcen-Flut stoppen).
#   BAL_CREDITS       : ALLE Kill-Belohnungen (aktiv + idle) x0.45
#   BAL_IDLE_CREDITS  : Idle-Zusatzfaktor x0.55 (Idle-Einkommen netto x0.25)
# Grund: Kampagne 1 Erstclear spuelte ~4.300 Cr in einer Session - die
# Kanone war damit in Level 7 durchlaufbar. Mit x0.45 liegt der Erstclear
# bei ~1.900 Cr und Modul-Level 7 (Kosten x5.6, s. BAL_COST_MULT) braucht
# mehrjaehriges Farmen statt einer Session.
BAL_CREDITS = 0.45
BAL_IDLE_CREDITS = 0.55

# PAKET 8.7: KAMPAGNE-FAHRENDAEMPFUNG - Daempfung von HP/DMG ab Stufe 9,
# kumulativ je Stufe (Stufe 12: HP x0.83 / DMG x0.89). Wirkt in
# pve_system.stage_late_hp_factor / stage_late_dmg_factor.
BAL_LATE_STAGE_HP = 0.955        # HP-Faktor je Stufe UEBER Stufe 8
BAL_LATE_STAGE_DMG = 0.97        # DMG-Faktor je Stufe UEBER Stufe 8

# PAKET 8.4: GLOBALE SKILL-KOSTENBREMSE. Grund: Ein Kampagne-1-Erstclear
# brachte vorher ~130 Cores (1 je Kill) und die ersten Stufen kosteten
# nur 8 - der ganze Baum war in einer Session durchtrainiert. Jetzt:
# Core-Drops gedrosselt UND Preise x2.5 (erste 3 Stufen Basispreis,
# danach zusaetzlich x1.5 - siehe skill_tree).
SKILL_COST_MULT = 2.5

# PAKET 8.7: PREISBREMSE STUFE 2 (Nutzer-Feedback: "Upgrades gehen zu
# schnell, Preise sind immer noch zu low - Einkommen kann so bleiben").
# Alle Modul- und Schiffspreise werden mit diesem Faktor multipliziert,
# das EINKOMMEN (Kills, Quests, Idle) bleibt unveraendert.
# PAKET 9.1: KAUFPREISE +25% (Auftrag "Visuals & Economy"). 5.6 -> 7.0:
# Saemtliche Modul-Upgrades und die Schiffs-Rumpf-Kurve verteuern sich
# exakt um x1.25. Einnahmen/Belohnungen/Drops/Idle-Ertraege bleiben
# UNVERAENDERT (BAL_CREDITS/BAL_IDLE_CREDITS und Beute-Tabellen unberuehrt).
BAL_COST_MULT = 7.0

# PAKET 9.1: SKILL-KAUFPEISE +25% (Data Cores). Die Node-Kosten werden in
# skill_tree.py zusaetzlich zu SKILL_COST_MULT mit diesen Faktoren
# multipliziert: Standard x1.25, BESONDERS STARKE Nodes (MEHRFACHLAUF,
# DURCHSCHLAG, ABFANG-FELD, LETZER WILLE, HANGAR-TAKTIK, SYSTEM-SYNERGIE,
# EXEKUTOR, SPRENGSPITZE, UEBERTAKTUNG) x1.40. Nur Preise - Effekte
# bleiben unveraendert.
SKILL_PRICE_MULT = 1.25
SKILL_PRICE_STRONG_MULT = 1.40

# ----------------------------------------------------------------------
# AUFTRAG 16b: KAMPAGNEN-SKALIERUNG (Sektoren 1-5)
# ----------------------------------------------------------------------
# Vorher galten fuer ALLE Sektoren dieselben Gegner-/Boss-Werte - Sektor 5
# war exakt so schwer wie Sektor 1. Jetzt wird JEDE folgende Kampagne
# spuerbar anspruchsvoller; die Beute steigt mit (bewusst weniger stark
# als die Gefahr), damit sich das Farmen im hoeheren Sektor lohnt, ohne
# das Einkommen pauschal anzuheben.
#
# GRUNDPRINZIP (Nutzer-Vorgabe): Kampagne 1 ist mit Schiff L4-5 und
# Moduln um L4-5 realistisch schaffbar -> Sektor 1 bleibt bei Faktor 1.0
# (die Bosswerte von Stufe 10/15 wurden in pve_system.BOSS_DATA direkt
# auf dieses Niveau nachjustiert). Die Werte hier heben die SEKTOREN 2-5
# darueber an. Simulierbar ueber tools/simulate_campaign.py.
# AUFTRAG 19 / REDESIGN: Die Ketten laufen auf SEKTOREN 6-15 weiter.
# (gleiche je-Sektor-Schritte wie 1->5: HP ~x1.30, DMG ~x1.15, Beute
# ~x1.13, Spawn-Takt ~-6 %). Die Spieler-Ausruestung ist dagegen
# gedeckelt (Module max L15, Schiff max L12) - die neuen Sektoren sind
# bewusst das Ende der Progressionsleiter, erreichbar erst mit
# weitgehend ausgebautem Schiff (siehe Profile in simulate_campaign).
CAMPAIGN_HP_MULT     = {1: 1.0, 2: 1.30, 3: 1.70, 4: 2.20, 5: 2.85,
                        6: 3.70, 7: 4.80, 8: 6.25,
                        9: 6.70, 10: 7.20, 11: 7.75, 12: 8.30,
                        13: 8.85, 14: 9.40, 15: 10.00}
CAMPAIGN_DMG_MULT    = {1: 1.0, 2: 1.15, 3: 1.32, 4: 1.52, 5: 1.75,
                        6: 2.01, 7: 2.32, 8: 2.67,
                        9: 2.85, 10: 3.05, 11: 3.28, 12: 3.50,
                        13: 3.72, 14: 3.95, 15: 4.20}
CAMPAIGN_REWARD_MULT = {1: 1.0, 2: 1.12, 3: 1.26, 4: 1.42, 5: 1.60,
                        6: 2.60, 7: 3.30, 8: 4.20,
                        9: 4.65, 10: 5.05, 11: 5.45, 12: 5.85,
                        13: 6.25, 14: 6.65, 15: 7.05}
# AUFTRAG 22: Sektor 6-8-Beute an die Upgrade-Kosten abgestimmt. Vorher
# wuchs die Beute (x1.80/2.03/2.30) weit langsamer als die exponentielle
# Kostenkurve (x1.6 je Modulstufe, BAL_COST_MULT 5.6) - Farm-Minuten je
# Modul-Endstufe explodierten von ~20 (S1) auf ~220 (S8-L15). Mit der
# neuen Kette sinkt sie auf 196/155/122 min je Modul-L15 (progressiv
# BELohnend fuer Fortschritt) - die Ratio zur Sektor-Gefahr (HP x3.70-
# 6.25) bleibt sinnvoll. Sektor 1-8 unveraendert (bestehende Balance).
# Spawn-Intervall-Faktor (multipliziert die Pause zwischen zwei Spawns;
# kleiner = Gegner kommen schneller nach). Kampagne 1 unveraendert.
CAMPAIGN_SPAWN_SPD   = {1: 1.0, 2: 0.93, 3: 0.87, 4: 0.80, 5: 0.75,
                        6: 0.71, 7: 0.67, 8: 0.63,
                        9: 0.60, 10: 0.58, 11: 0.56, 12: 0.54,
                        13: 0.52, 14: 0.50, 15: 0.48}
# AUFTRAG 19: EINE Zahl fuer "wie viele Sektoren hat die Kampagne"
# (Karte, Sperrlogik, Endspiel-Erkennung, Simulatoren). Bestehende Saves
# behalten ihre fortlaufenden IDs; die Erweiterung hängt nach Sektor 8 an.
CAMPAIGN_COUNT = 15

# ----------------------------------------------------------------------
# SPIELERLEVEL / XP-KURVE (zentral konfigurierbar)
# ----------------------------------------------------------------------
# XP von L nach L+1: BASE + STEP * (L-1). Die alte exponentielle
# Kurve benoetigte ~12,19 Mrd. XP bis L60. Die lineare Kurve benoetigt
# 111.805 XP: ca. 2,5 komplette Erstabschlusslaeufe aller 15x15 Missionen
# (44.550 XP je Lauf); Wiederholungen geben weiterhin nur 40%.
PLAYER_XP_BASE = 300
PLAYER_XP_STEP = 55
PLAYER_MAX_LEVEL = 60
LEVEL_REWARD_CORES = 1
QUANTUM_SKILL_RESET_COST = 120

# Dauerhafte, linear begrenzte Spieler-Levelboni. Diese Werte werden nur
# aus dem gespeicherten Level abgeleitet und brauchen keine Save-Migration.
PLAYER_LEVEL_DAMAGE_PER_LEVEL = 0.006
PLAYER_LEVEL_HP_PER_LEVEL = 0.008


def player_level_bonuses(level):
    """Additive, gedeckelte Kampfboni aus dem Spielerlevel."""
    steps = max(0, min(PLAYER_MAX_LEVEL, int(level)) - 1)
    return {"dmg_pct": steps * PLAYER_LEVEL_DAMAGE_PER_LEVEL,
            "hp_pct": steps * PLAYER_LEVEL_HP_PER_LEVEL}

# ----------------------------------------------------------------------
# KAMPAGNEN-XP
# ----------------------------------------------------------------------
CAMPAIGN_XP_BASE = 60             # Grund-XP je abgeschlossener Mission
CAMPAIGN_XP_PER_STAGE = 12        # + XP je Stufe der Mission (1..15)
CAMPAIGN_XP_REPEAT_FACTOR = 0.4   # Wiederholung bringt 40 %
CAMPAIGN_XP_ELITE_MULT = 1.5      # Elite-Missionen (Stufe 5/10)
CAMPAIGN_XP_BOSS_MULT = 3.0       # Boss-Mission (Stufe 15)


def campaign_xp(stage_id, is_repeat=False):
    """XP einer abgeschlossenen Kampagnenmission (zentrale Formel)."""
    xp = CAMPAIGN_XP_BASE + CAMPAIGN_XP_PER_STAGE * max(1, int(stage_id))
    if int(stage_id) in (5, 10):
        xp *= CAMPAIGN_XP_ELITE_MULT
    elif int(stage_id) == 15:
        xp *= CAMPAIGN_XP_BOSS_MULT
    if is_repeat:
        xp *= CAMPAIGN_XP_REPEAT_FACTOR
    return max(1, int(round(xp)))


def xp_for_level(level):
    """XP, die benoetigt wird, um von `level` auf `level+1` zu kommen."""
    if level >= PLAYER_MAX_LEVEL:
        return None
    l = max(1, int(level))
    return PLAYER_XP_BASE + PLAYER_XP_STEP * (l - 1)


# ----------------------------------------------------------------------
# QUESTS - Metriken (Ereignisse aus dem echten Gameplay)
# ----------------------------------------------------------------------
# stages          : Kampagnenmission abgeschlossen (aktiv, nicht Idle)
# kills           : Gegner im aktiven Gefecht besiegt
# elite_kills     : Gegner auf Elite-Stufen (5/10) besiegt
# boss_kills      : Boss (Stufe 15) besiegt
# module_upgrades : Modul in der Werft verbessert
# mission_clean   : Mission abgeschlossen, ohne dabei einmal verloren zu haben
# cores_earned    : Data Cores im Gefecht erhalten (aktiv + idle)
QUEST_COUNT_IDLE_KILLS = False    # Idle-Abschuesse zaehlen fuer "kills"?

# PAKET 8.4: QUEST-OEKONOMIE GEBREMST.
# Vorher spuelten Quests ~47.000 Cr/Woche in die Kasse - 11x so viel wie
# ein kompletter Kampagne-1-Erstclear (~4.300 Cr). Das war die Haupt-
# ursache fuer "zu viele Ressourcen". Jetzt: Daily-Credits ~x0.4,
# Weekly-Credits ~x0.3, Quest-Cores leicht reduziert. XP/Quantum
# unveraendert (Spielerlevel vergibt keine Boni; Quantum ist Gacha-
# Premiumwaehrung und war nicht Teil der Beschwerde).

# Täglicher Reset: lokale Mitternacht. Wöchentlicher Reset: Montag 00:00 lokal.
DAILY_ACTIVE = 4                  # 4 von 7 Pool-Aufgaben erscheinen pro Tag
WEEKLY_ACTIVE = 5                 # 5 von 6 Pool-Aufgaben erscheinen pro Woche

DAILY_POOL = [
    {"id": "schlachtfeld", "name": "SCHLACHTFELD", "metric": "stages",
     "desc": "3 Kampagnenlevel abschliessen", "goal": 3,
     "rewards": {"xp": 250, "credits": 160}},
    {"id": "vernichtung", "name": "VERNICHTUNG", "metric": "kills",
     "desc": "40 Gegner besiegen", "goal": 40,
     "rewards": {"xp": 200, "credits": 140}},
    {"id": "elitejaeger_d", "name": "ELITEJAEGER", "metric": "elite_kills",
     "desc": "2 Elitegegner besiegen", "goal": 2,
     "rewards": {"xp": 220, "credits": 120, "quantum": 2}},
    {"id": "ingenieur_d", "name": "INGENIEUR", "metric": "module_upgrades",
     "desc": "1 Modul verbessern", "goal": 1,
     "rewards": {"xp": 180, "credits": 100}},
    {"id": "einsatzbereit", "name": "EINSATZBEREIT", "metric": "mission_clean",
     "desc": "1 Mission abschliessen, ohne zu verlieren", "goal": 1,
     "rewards": {"xp": 260, "credits": 180}},
    {"id": "sammler", "name": "SAMMLER", "metric": "cores_earned",
     "desc": "3 Data Cores erhalten", "goal": 3,
     "rewards": {"xp": 150, "cores": 2}},
    {"id": "ausdauer", "name": "AUSDAUER", "metric": "stages",
     "desc": "6 Kampagnenlevel abschliessen", "goal": 6,
     "rewards": {"xp": 420, "credits": 280, "quantum": 2}},
]

WEEKLY_POOL = [
    {"id": "kriegsveteran", "name": "KRIEGSVETERAN", "metric": "stages",
     "desc": "25 Kampagnenlevel abschliessen", "goal": 25,
     "rewards": {"xp": 3000, "credits": 1500}},
    {"id": "flottenzerstoerer", "name": "FLOTTENZERSTOERER", "metric": "kills",
     "desc": "300 Gegner besiegen", "goal": 300,
     "rewards": {"xp": 2500, "credits": 1200, "quantum": 10}},
    {"id": "elitejaeger_w", "name": "ELITEJAEGER", "metric": "elite_kills",
     "desc": "10 Elitegegner besiegen", "goal": 10,
     "rewards": {"xp": 2200, "credits": 1000, "quantum": 8}},
    {"id": "sektorbezwinger", "name": "SEKTORBEZWINGER", "metric": "boss_kills",
     "desc": "1 Boss besiegen", "goal": 1,
     "rewards": {"xp": 2800, "credits": 1400, "quantum": 12, "cores": 1}},
    {"id": "ingenieur_w", "name": "INGENIEUR", "metric": "module_upgrades",
     "desc": "10 Modul-Upgrades durchfuehren", "goal": 10,
     "rewards": {"xp": 2000, "credits": 900, "quantum": 6}},
    {"id": "eisern", "name": "EISERN", "metric": "mission_clean",
     "desc": "5 Missionen ohne Niederlage abschliessen", "goal": 5,
     "rewards": {"xp": 2600, "credits": 1100, "quantum": 8}},
]

# Abschlussboni (alle Aufgaben des Zeitraums abgeschlossen)
DAILY_BONUS = {"xp": 400, "credits": 240, "quantum": 3, "cores": 1}
WEEKLY_BONUS = {"xp": 5000, "credits": 2500, "quantum": 40, "cores": 2}

# ----------------------------------------------------------------------
# BESCHWOERUNG
# ----------------------------------------------------------------------
# PAKET 9.1: KAUFPREISE +25%: 3 -> 4 bzw. 27 -> 34 (Preise der Ziehungen;
# Zieh-Raten und Duplikat-Credits bleiben unveraendert).
SUMMON_COST_SINGLE = 4            # Data Cores pro Einzelbeschoerung
SUMMON_COST_MULTI = 36            # 10x-Beschoerung (Rabatt ~15 %)
SUMMON_MULTI_COUNT = 10
SUMMON_EPIC_PITY = 20
SUMMON_LEGENDARY_PITY = 70
SUMMON_HERO_DUPLICATE_XP = 25
CHAMPION_MAX_LEVEL = 80
CHAMPION_XP_BASE = 100
CHAMPION_XP_STEP = 35
CHAMPION_DAMAGE_PER_LEVEL = 0.012
CHAMPION_RATE_PER_LEVEL = 0.003
CHAMPION_HP_PER_LEVEL = 6


def champion_xp_for_level(level):
    from champion_v2 import XP
    return None if level >= 80 else XP[max(1, level)+1] - XP[max(1, level)]


def legacy_champion_xp_for_level(level):
    """Historical per-level cost used only to translate pre-V2 progress."""
    return None if level >= 80 else CHAMPION_XP_BASE + CHAMPION_XP_STEP * (max(1, level)-1)

# Offizielle Zieh-Wahrscheinlichkeiten (in der UI transparent angezeigt)
SUMMON_RATES = {"C": 0.60, "R": 0.27, "E": 0.10, "L": 0.03}

RARITY_ORDER = ["C", "R", "E", "L"]
RARITY_INFO = {
    "C": {"label": "COMMON",    "color": (168, 196, 214), "dup_credits": 150},
    "R": {"label": "RARE",      "color": (80, 180, 255),  "dup_credits": 400},
    "E": {"label": "EPIC",      "color": (190, 92, 255),  "dup_credits": 1200},
    "L": {"label": "LEGENDAER", "color": (255, 190, 76),  "dup_credits": 4000},
}

# SCHRITT 2: SAMMLUNGS-PASSIV (Champions/Einheiten wirken im Gefecht)
# Jede EINMALIG besessene Einheit/Held addiert den Bonus ihrer
# Seltenheit auf den Drohnenschaden (Modifikator "drone_dmg_pct").
# Duplikate zaehlen nicht - nur das Halten zaehlt. Bei voller
# Sammlung (5x C, 5x R, 4x E, 1x L) ergibt das +19,5 % Drohnenschaden.
# Anzeige pro Karte: "PASSIV: +1% Drohnenschaden".
PASSIV_DRONE_DMG_PCT = {"C": 0.005, "R": 0.01, "E": 0.02, "L": 0.04}

# Einheiten-Katalog: Jäger- und Unterstuetzungsdrohnen passend zur
# Hangar-Mechanik. `stats` sind definierte Werte fuer eine SPAETERE
# Integration (werden aktuell nirgendwo automatisch angewendet!).
UNITS = [
    {"key": "skimmer", "name": "SKIMMER MK-I", "rarity": "C",
     "desc": "Wendiger Aufklärungsspäher mit Weitwinkel-Scan.",
     "stats": {"dmg_mult": 1.00, "rate_mult": 1.00, "hp": 40}},
    {"key": "stichel", "name": "STICHEL D-9", "rarity": "C",
     "desc": "Leichter Jagdflieger für vordere Ketten.",
     "stats": {"dmg_mult": 1.10, "rate_mult": 0.95, "hp": 45}},
    {"key": "wachposten", "name": "WACHTPOSTEN", "rarity": "C",
     "desc": "Orbitale Geschützplattform mit standfestem Dauerfeuer.",
     "stats": {"dmg_mult": 0.95, "rate_mult": 1.10, "hp": 60}},
    {"key": "funke", "name": "FUNKE-01", "rarity": "C",
     "desc": "Stördrohne, vernebelt feindliche Zielradare.",
     "stats": {"dmg_mult": 0.90, "rate_mult": 1.05, "hp": 50}},
    {"key": "razorlight", "name": "RAZORLIGHT", "rarity": "C",
     "desc": "Schnelljäger mit Leichtbaurumpf und Klingenkanzel.",
     "stats": {"dmg_mult": 1.05, "rate_mult": 1.15, "hp": 35}},
    {"key": "vulkan", "name": "VULKAN-V2", "rarity": "R",
     "desc": "Schwerer Kanonenjäger mit Doppellauf-Turm.",
     "stats": {"dmg_mult": 1.35, "rate_mult": 0.90, "hp": 80}},
    {"key": "aegis", "name": "AEGIS-WACHTER", "rarity": "R",
     "desc": "Schild-Unterstützungsdrohne, stärkt den Defensivring.",
     "stats": {"dmg_mult": 0.90, "rate_mult": 1.00, "hp": 110}},
    {"key": "nachtfalter", "name": "NACHTFALTER", "rarity": "R",
     "desc": "Tarnaufklärer, schlüpft an Feindverbänden vorbei.",
     "stats": {"dmg_mult": 1.20, "rate_mult": 1.20, "hp": 55}},
    {"key": "ionfaenger", "name": "IONFÄNGER", "rarity": "R",
     "desc": "Ionen-Interzeptor gegen gehärtete Panzerungen.",
     "stats": {"dmg_mult": 1.40, "rate_mult": 1.00, "hp": 70}},
    {"key": "phantom", "name": "PHANTOM-X", "rarity": "E",
     "desc": "Tarnkappenjäger mit schallgedämpftem Antrieb.",
     "stats": {"dmg_mult": 1.60, "rate_mult": 1.25, "hp": 90}},
    {"key": "novakanonier", "name": "NOVA-KANONIER", "rarity": "E",
     "desc": "Artillerie-Drohne mit Plasmabatterie und Zielschleuse.",
     "stats": {"dmg_mult": 1.75, "rate_mult": 0.85, "hp": 130}},
    {"key": "leviathan", "name": "LEVIATHAN-PRIME", "rarity": "L",
     "desc": "Autonomes Flaggschiff mit eigenem Eskortenschwarm.",
     "stats": {"dmg_mult": 2.20, "rate_mult": 1.10, "hp": 220}},
]

# ----------------------------------------------------------------------
# PAKET 8.5: HELDEN-CHAMPIONS (nutzergenerierte Grafiken)
# ----------------------------------------------------------------------
# Eigene Heldentruppe NEBEN den 12 Drohnen. Die Bilder liegen in
# champions/<key>/ :  figure.png  = Sammlungs-/Ergebnis-Sprite
#                     portrait.jpg = Kopfbild (Ergebniskarte)
#                     attack.jpg / special.png / skill_icon.png = Reserve
# `stats` sind wie bei den Drohnen definiert, werden aber NICHT
# automatisch angewendet (spaetere Hangar-Anbindung kann sie lesen).
def load_champion_registry(path=None):
    """Load project-relative champion data and reject ambiguous IDs."""
    path = path or os.path.join(os.path.dirname(__file__), "champions", "registry.json")
    with open(path, "r", encoding="utf-8") as stream:
        data = json.load(stream)
    entries = data.get("champions") if isinstance(data, dict) else None
    if not isinstance(entries, list):
        raise ValueError("champions/registry.json must contain a champions list")
    seen, heroes, skills = set(), [], {}
    for item in entries:
        if not isinstance(item, dict):
            raise ValueError("champion entries must be objects")
        key = item.get("id")
        if not isinstance(key, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", key) or key in seen:
            raise ValueError(f"invalid or duplicate champion id: {key!r}")
        seen.add(key)
        if item.get("rarity") not in RARITY_INFO:
            raise ValueError(f"invalid rarity for champion {key}")
        for field in ("name", "description", "sprite", "portrait"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                raise ValueError(f"champion {key} requires {field}")
        stats = item.get("stats")
        if not isinstance(stats, dict) or any(k not in stats for k in ("dmg_mult", "rate_mult", "hp")):
            raise ValueError(f"champion {key} has incomplete stats")
        ability = item.get("ability")
        hero = {"key": key, "name": item["name"], "rarity": item["rarity"],
                "hero": True, "dir": f"champions/{key}",
                "desc": item["description"], "stats": dict(stats),
                "sprite": item["sprite"], "portrait": item["portrait"]}
        if ability is not None:
            if not isinstance(ability, dict) or not isinstance(ability.get("name"), str):
                raise ValueError(f"champion {key} has invalid ability")
            hero["ability"] = dict(ability)
            skills[key] = dict(ability)
        heroes.append(hero)
    return heroes, skills


HEROES, CHAMPION_SKILLS = load_champion_registry()

# ----------------------------------------------------------------------
# AUFTRAG 8: CHAMPIONS - AUSRUESTUNG & FAEHIGKEITEN
# ----------------------------------------------------------------------
# Drei ausruestbare Champion-Slots (SummonSystem.equipped). Ausgeruestete
# Champions UNTERSTUETZEN das Schiff, ersetzen es nicht:
#   * Aktive Stats: dmg_mult -> +x% Schaden, rate_mult -> Feuerintervall
#     (invers, 1.05 = +5% Feuer rate), hp -> +flache Huelle. Wirkung in
#     main._sync_modules_to_combat (ohne SYSTEM-SYNERGIE-Verstaerkung).
#   * Faehigkeit: EINE aktive Faehigkeit je Champion, ausloesbar im
#     Gefecht (pve_system.PvECombat.activate_champ_skill); im HUD
#     erscheinen maximal drei Skill-Buttons; schmale Layouts blenden bei
#     Platzmangel am Ende der Leiste weitere Buttons aus.
CHAMPION_SLOTS = 5
CHAMPION_HUD_BUTTONS = 5
# Effektfelder (mult/crit_pct/dur/heal_pct) liest pve_system.activate_champ_skill.
# Champion-Faehigkeiten kommen aus champions/registry.json.

# Gesamt-Pool der Beschwörung: Drohnen + Helden
ALL_PULLABLE = UNITS + HEROES

UNITS_BY_KEY = {u["key"]: u for u in ALL_PULLABLE}


def units_of_rarity(rarity):
    return [u for u in ALL_PULLABLE if u["rarity"] == rarity]


# ----------------------------------------------------------------------
# PAKET 8.6: BESCHWOERUNGS-ZEREMONIE (Inszenierung)
# ----------------------------------------------------------------------
# Ablauf in 5 Phasen: Konvergenz -> Materialisierung -> Aufladung ->
# Burst -> Offenbarung. Die Kapsel ist bewusst NICHT von Anfang an
# sichtbar: Sie materialisiert sich erst in Phase 2 auf dem Podest.
CEREMONY_MS_NORMAL = 6000          # Dauer COMMON/RARE-Zeremonie (ms)
CEREMONY_MS_EPIC = 7600            # Dauer EPIC/LEGENDAER-Zeremonie (ms)

# Phasengrenzen (Anteil der Gesamtdauer)
CEREMONY_P1_KONVERGENZ = 0.30      # Dunkelheit, Energie sammelt sich
CEREMONY_P2_MATERIAL = 0.52        # Kapsel materialisiert sich (flickert)
CEREMONY_P3_AUFLADUNG = 0.70       # Streifen glimmen, Zittern steigt
CEREMONY_P4_BURST = 0.78           # Energie-Burst, Kapsel loest sich auf
# ab 0.78: Offenbarung (Einheit steigt auf, Banner mit Name + Seltenheit)

# ----------------------------------------------------------------------
# PAKET 8.6: IDLE-OEKONOMIE (Offline-Einkommen + Idle-Bericht)
# ----------------------------------------------------------------------
# Beim Start wird die Abwesenheitszeit (Diff zur letzten Sicherung)
# verguetet: Credits + Data Cores, angelehnt an die gemessene Live-Idle-
# Rate (~0.7 Cr/s auf Stufe 1 bis ~1.9 Cr/s auf Stufe 12), aber deutlich
# abgemildert (PAKET-8.4-Geist: Oekonomie nicht fluten).
IDLE_MIN_AWAY_S = 90               # kuerzer als 90 s -> kein Bericht
IDLE_CAP_S = 8 * 3600              # max. 8 h werden verguetet
IDLE_CPS_BASE = 0.32               # seit SCHRITT 3b unbenutzt (Report rechnet Live-Formel; Wert bleibt fuer Rueckkehr)
IDLE_CPS_PER_STAGE = 0.075         # seit SCHRITT 3b unbenutzt (dto.)
# AUFTRAG 5: OFFLINE-IDLE ATTRAKTIVER (Live-Idle behaelt den Bonus).
#   IDLE_EFFICIENCY : 0.60 -> 0.85 - Offline bringt jetzt 85 % des Live-
#                     Ertrags (Live-Bonus = +17.6 %). Vorher war Offline
#                     mit 60 % fast nicht mehr lohnend.
#   IDLE_CORE_KILLS : 550 -> 200 - 1 Core je 200 virtuelle Kills (war
#                     je 550: bei 0.22 Kills/s rund 42 min/Core, das war
#                     neunmal schlechter als Live und fühlte sich leer an).
#                     Jetzt ~15 min/Core - Live bleibt klar im Vorteil
#                     (1 Core je 60 echten Kills, ~4-5 min).
#   IDLE_CORE_CAP   : 14 -> 20 - Deckel passt zum hoeheren Core-Zufluss
#                     (8 h ergeben jetzt ~32 Cores, gedeckelt bei 20).
IDLE_EFFICIENCY = 0.85             # ALT (AUFTRAG 5) - seit AUFTRAG 18 abgeloest
                                   # durch IDLE_TAPER/Deckel unten; Wert bleibt
                                   # nur fuer alte Tools zurueckkompatibel stehen.
IDLE_KPS = 0.22                    # virtuelle Abschuesse/s (Messwert Live)
IDLE_GRACE_S = 2 * 3600            # erste 2 h jeder Idle-Phase ohne Beute
IDLE_CORE_KILLS = 200              # 1 Data Core je so viele virtuelle Kills
IDLE_CORE_CAP = 20                 # Core-Deckel pro Bericht
IDLE_AUTOCOLLECT_S = 8.0           # Live: alle 8 s in die Wallet ueberweisen
IDLE_SAVE_HEARTBEAT_S = 30.0       # alle 30 s sichern (saved_at bleibt frisch)

# ----------------------------------------------------------------------
# AUFTRAG 18 (PUNKT 1): OFFLINE-BREMSUNG (Nutzer-Feedback: "Beim erneuten
# Einloggen erhalte ich teilweise rund 69.000 Credits ... Kampagne wird
# viel zu einfach").
# Ursache (Analyse scripts/analyse_economy.py, Stand ec61d43):
#   SCHRITT 3b (Offline zahlt den NOMINALEN Beststufen-Ertrag) plus
#   AUFTRAG 5 (IDLE_EFFICIENCY 0.85, flach ueber alle 8 h) floeten EINEN
#   Bericht mit 46.652 Cr (Fruehspiel, leere Skills) bis 177.440 Cr
#   (NG+ Endspiel) - ein ganzer Werft-Modul-Kauf (Schild L7 = 23.488 Cr
#   bei BAL_COST_MULT 5.6) war damit eine Nebensache, mehrere Module auf
#   einmal kaufbar -> Kampagne per Offline-Geld durchklickbar.
# Neu (Wirkt NUR auf den Offline-Bericht; Live-Idle und aktives Gefecht
#   unveraendert; Upgrade-Preise unveraendert):
#   * IDLE_TAPER - Stunden-Staffel: 1. Stunde 55 %, Stunden 2-3 30 %,
#     Stunden 4-8 15 %. Ein voller 8h-Bericht entspricht ~2.3 "vollen"
#     Stunden statt 8. Lange Abwesenheit bleibt spuerbar belohnt,
#     amortisiert aber nicht mehr das halbe Werft-Angebot.
#   * IDLE_ACTIVE_KPM + IDLE_REPORT_ACTIVE_MIN - absoluter Deckel: EIN
#     Bericht gibt hoechstens so viel wie ~45 Min AKTIVES Spielen der
#     Beststufe (nominal x 18 Kills/min x BAL_CREDITS). Offline kann den
#     Aktiv-Ertrag nie uebertreffen - die Kampagne ist nicht mehr mit
#     Abwesenheits-Geld kaufbar.
#   Ergebnis 8h-Bericht (Simulation): Fruehspiel ~11k, Mitte ~18k,
#   Endspiel ~23k Cr - 1-2 sinnvolle Kaeufe statt 5-10.
# ----------------------------------------------------------------------
IDLE_TAPER = ((3600, 0.55), (10800, 0.30), (8 * 3600, 0.15))
IDLE_ACTIVE_KPM = 18               # konservative aktive Kills/min (Simulator-Messwert)
IDLE_REPORT_ACTIVE_MIN = 45        # Bericht <= Ertrag von 45 Min aktivem Spielen
IDLE_POWER_MAX_MULT = 3.0          # Idle-Beute profitiert, bleibt aber begrenzt
IDLE_POWER_MULT_EXP = 0.5           # abnehmender Grenznutzen fuer DPS-Boni
# AUFTRAG 22: LIVE-IDLE in derselben Waehrung deckeln wie den Offline-
# Bericht. Vorher: Cores 1/60 Kills OHNE Cap (~105 je 8 h-Sitzung,
# Offline-Cap: 20) und das 8-h-Max lebte NUR in der Sitzung - jeder
# Spielstart gab wieder 8 h. Neu: rollierendes 24-h-Fenster (persistiert
# im Save), 8 h Idle-Einkommen und 20 Cores je Fenster.
IDLE_LIVE_WINDOW_S = 24 * 3600     # Fensterlaenge (rollierend, Save-persistiert)
IDLE_LIVE_CORE_CAP = 20            # Live-Idle-Cores je Fenster (= Offline-Cap)

# Tactical combat abilities are deliberately disabled for regular progression
# until unlock criteria are designed. The developer arena bypasses this map.
TACTICAL_ABILITY_UNLOCKS = {"emp": False, "dodge": False}


def idle_tapered_seconds(capped_s):
    """Effektiv verguetete Sekunden unter der Stunden-Staffel (AUFTRAG 18).
    capped_s = min(Abwesenheit, IDLE_CAP_S). Jede Staffel-Stufe ist ein
    (Sekunden-Ende, Effizienz)-Paar; die letzte Staffel gilt bis
    IDLE_CAP_S."""
    capped_s = max(0.0, float(capped_s))
    total = 0.0
    prev = 0.0
    for limit, eff in IDLE_TAPER:
        seg = min(capped_s, float(limit)) - prev
        if seg > 0.0:
            total += seg * eff
        prev = float(limit)
        if capped_s <= prev:
            break
    return total


def idle_report_cap_credits(nominal, credit_pct=0.0, power_mult=1.0):
    """Absoluter Berichts-Deckel (AUFTRAG 18): Ertrag von
    IDLE_REPORT_ACTIVE_MIN Minuten aktiver Beststufe. nominal ist der
    nominale Kill-Ertrag (pve_system.stage_nominal_reward, vor allen
    Multiplikatoren), credit_pct der Skill-Bonus wie im aktiven Gefecht."""
    minutes = float(IDLE_REPORT_ACTIVE_MIN)
    power = max(1.0, min(IDLE_POWER_MAX_MULT, float(power_mult)))
    return nominal * float(IDLE_ACTIVE_KPM) * minutes * power \
        * float(BAL_CREDITS) * (1.0 + max(0.0, float(credit_pct)))

# ----------------------------------------------------------------------
# AUFTRAG 6: NEW GAME+ (nach Kampagne 5)
# ----------------------------------------------------------------------
# Wird die Stufe 15 von Sektor 5 (die letzte Kampagne) gewonnen,
# erscheint der VICTORY-Screen und der NG+-Grad steigt um 1. Jeder
# NG+-Grad skaliert GEGNER und BELOHNUNGEN - alle anderen Mechaniken
# bleiben unveraendert. Werte bewusst moderat (ng = NG+-Grad, ab 1):
NG_HP_PCT = 0.35          # Gegner-/Boss-HP      x(1 + 0.35 * ng)
NG_DMG_PCT = 0.25         # Gegner-/Boss-Schaden x(1 + 0.25 * ng)
NG_REWARD_PCT = 0.30      # Credits/Beute        x(1 + 0.30 * ng)


def ng_hp_mult(ng):
    return 1.0 + NG_HP_PCT * max(0, int(ng))


def ng_dmg_mult(ng):
    return 1.0 + NG_DMG_PCT * max(0, int(ng))


def ng_reward_mult(ng):
    return 1.0 + NG_REWARD_PCT * max(0, int(ng))
