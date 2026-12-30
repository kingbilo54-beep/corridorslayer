"""Persistent module progression and clearly defined stat bonuses for CORRIDOR SLAYER.

PAKET 7B:
  * Neues Modul "reaktor" (Reaktor / Energieversorgung) - die geforderten
    5 Upgrade-Module (Waffen, Schild, Reaktor, Antrieb, Hangar) sind damit
    einzeln aufwertbar; die bestehenden Module radar/reparatur bleiben.
  * MODULE_INFO: eine zentrale Tabelle mit Wirktexten. Sie dient AUSSCHLIESSLICH
    der Anzeige ("Aktuelle Werte" / "Naechste Stufe") in der Werft; die echte
    Wirksamkeit bleibt in main._sync_modules_to_combat / pve_system.
  * cost_discount: Rabatt auf Upgrade-Preise (Skill OEkONOMIE "KONTRAKTE").
    main.py setzt das Feld beim Sync - module_system kennt skill_tree nicht.
  * cosmetic_hull: KOSMETISCHES Schiffslevel, strikt vom Gameplay getrennt.
    Es aendert NICHTS an Werten, wird nur manuell veraendert und gespeichert.
    Alle automatischen Optik-Kopplungen (Schiffskorpus, Geschützturm) sind
    entfernt - das Schiff sieht stabil aus, egal wie hoch die Module sind.

PAKET 7C:
  * Neues Modul "huelle" (SCHIFFSHUELLE): steigender Hüllenbonus je Stufe. Das
    Schild-Modul "schild" ist damit ein EIGENSTAENDIGES Schildsystem
    (Schadensreduktion je Stufe) und nicht mehr die Hullen-Anzeige.
  * MIGRATION: Alte Saves kennen "huelle" nicht - dort stand der Hullen-
    Bonus im "schild"-Level. Beim Laden wird "huelle" einmalig aus dem
    alten "schild"-Level uebernommen (kein Verlust!), dann gespeichert.

PAKET 7E:
  * SCHIFFSRUMPF (Feld cosmetic_hull, JSON-Key bleibt fueralte Saves
    kompatibel) ist jetzt ECHT aufwertbar: upgrade_ship() hebt das
    Schiffs-Level 1-12 (SHIP_MAX_LEVEL) gegen steigende Credit-Kosten
    (Schiffsbasis 400, Faktor 1.62, KONTRAKTE-Rabatt wirkt). Die Werft
    ruft das ueber den Button "SCHIFF AUFWERTEN" auf.
  * WIRKUNG je Schiffs-Stufe: steigender Hüllenbonus und +3% Schaden
    (main._sync_modules_to_combat liest die Stufe). Das Schiffsbild
    wechselt auf fortress/ship_lvl_<Stufe>.png (Bilder 1-12).
  * ship_effect_values()/ship_next_effect(): Anzeige-Texte fuer die
    Werft (nur Anzeige - die Wirksamkeit bleibt in main.py).
"""
from dataclasses import dataclass, field
from pathlib import Path
import json
import math
import time
import openpyxl
import logging
# SCHRITT 3: Preisbremse BAL_COST_MULT liegt zentral im BALANCE-Block
# von rpg_config.py und wird nur noch importiert (Wert identisch).
from rpg_config import (BAL_COST_MULT, DRIVE_FIRE_RATE_PER_LEVEL,
                        drive_fire_rate_multiplier, cannon_base_damage,
                        hangar_drone_count, hangar_damage_multiplier,
                        repair_regeneration)
from save_store import data_file, legacy_file, read_json, write_json
import fortress_room_system as fortress_rooms
import interior_command as command_room
import idle_economy
import upgrade_unlocks
import hull_progression as hull_stats
import economy_pricing

SAVE_PATH = data_file("corridor_slayer_modules.json")
_SAVE_LOG = logging.getLogger("corridor_slayer.save")

# PAKET 7E: Schiffs-Rumpf (das Schiff SELBST) - Stufe 1-12.
SHIP_MAX_LEVEL = hull_stats.HULL_MAX_LEVEL
# Kosten der Rumpfklasse bleiben ein eigener Werftpfad. Der historische
# BaseCost wird mit SHIP_COST_SCALE und derselben zentralen Progressionskurve
# verrechnet. Die Hüllenwirkung folgt hull_progression, der Schaden steigt um 3% je Stufe.
SHIP_BASE_COST = 500       # Historischer Referenzwert fuer die Werftanzeige
SHIP_COST_MULT = 1.40      # Veralteter Faktor, fuer alte Werkzeuge lesbar
SHIP_COST_SCALE = 0.05     # Kostenanpassung der separaten Rumpfklasse
SHIP_HP_PER_LVL = hull_stats.HULL_FIRST_GAIN  # Historischer Referenzwert
SHIP_DMG_PCT_PER_LVL = 0.03  # +3% Schaden je Schiffs-Stufe (Wirkung in main.py)

# SCHRITT 3: BAL_COST_MULT (PAKET 8.7 PREISBREMSE STUFE 2) steht jetzt
# im BALANCE-Block von rpg_config.py (mit der Erklaerung dazu) und wird
# oben importiert - Wert und Wirkung identisch.

MODULE_DATA = {}
PLAYER_DATA_MOD = {}
# Defaults fuer Module, die im Excel fehlen (z.B. "reaktor"; PAKET 7C "huelle")
_DEFAULT_STATS = {
    "reaktor": {"BaseCost": 180, "CostMult": 1.8, "MaxLevel": 15},
    "huelle": {"BaseCost": 220, "CostMult": 1.85, "MaxLevel": hull_stats.ARMOR_MAX_LEVEL},
}

# Kostenprogression der Werftmodule, nach tatsaechlichen Kampfsimulationen
# kalibriert. Die Tabellenstufe bezeichnet das aktuelle Level, dessen
# naechstes Upgrade berechnet wird. BAL_COST_MULT bleibt ein globaler Faktor.
UPGRADE_COST_SCALE = 0.18
ARMOR_PRICE_GROWTH_AFTER_15 = 1.03
UPGRADE_COST_GROWTH = (
    1.50, 1.50,                 # Level 1-3: Einstieg
    2.90, 2.90, 2.90,          # Level 3-6: mittlerer Ausbau
    1.70, 1.70, 1.70, 1.70,    # Level 6-10: Fortschritt
    1.45, 1.50,                # Level 10-12: spaeter Ausbau
    1.25, 1.25, 1.25,          # Level 12-15: gedeckeltes Endgame-Wachstum
)


def upgrade_cost_factor(level):
    """Kumulativer Preisfaktor fuer das Upgrade aus `level` heraus."""
    level = max(1, int(level))
    factor = 1.0
    for growth in UPGRADE_COST_GROWTH[:level - 1]:
        factor *= growth
    return factor


def legacy_module_upgrade_cost(key, level):
    """Undiskontierter Creditpreis fuer ein Werftmodul-Upgrade.

    Die Excel-BaseCost-Werte erhalten ihre relative Gewichtung. CostMult aus
    der Arbeitsmappe bleibt fuer Kompatibilitaet lesbar, der aktive Verlauf
    wird zentral durch UPGRADE_COST_GROWTH bestimmt.
    """
    stats = MODULE_DATA.get(key, _DEFAULT_STATS.get(key, {}))
    base = float(stats.get("BaseCost", 150))
    if key == "huelle" and int(level) >= 15:
        # Ab Stufe 15 am letzten regulären Preis weiterrechnen.
        anchor = round(base * UPGRADE_COST_SCALE * upgrade_cost_factor(14) * BAL_COST_MULT)
        return max(1, round(anchor * ARMOR_PRICE_GROWTH_AFTER_15 ** (int(level) - 14)))
    return max(1, int(round(base * UPGRADE_COST_SCALE
                            * upgrade_cost_factor(level) * BAL_COST_MULT)))


def module_upgrade_cost(key, level):
    """Listenpreis der nächsten Modulstufe vor Rabatten."""
    return economy_pricing.module_list_price(key, legacy_module_upgrade_cost(key, level), level)


def module_total_upgrade_cost(key, max_level=None):
    """Gesamtkosten vom Level 1 bis `max_level`, ohne Rabatt."""
    stats = MODULE_DATA.get(key, _DEFAULT_STATS.get(key, {}))
    limit = int(max_level or (hull_stats.ARMOR_MAX_LEVEL if key == "huelle"
                              else stats.get("MaxLevel", 15)))
    return sum(module_upgrade_cost(key, level) for level in range(1, limit))
try:
    # SCHRITT 1c: game_data.xlsx liegt neben dieser Datei - nicht mehr im
    # Arbeitsverzeichnis. So laedt die Werft die Preise auch, wenn das
    # Spiel aus einem anderen Ordner (anderes CWD) gestartet wurde.
    wb = openpyxl.load_workbook(str(Path(__file__).parent / "game_data.xlsx"))
    ws_m = wb["Modules"]
    for row in ws_m.iter_rows(min_row=2, values_only=True):
        if row[0]:
            MODULE_DATA[row[0]] = {"Name": row[1], "BaseCost": row[2], "CostMult": row[3], "MaxLevel": row[4]}

    ws_p = wb["Player"]
    for row in ws_p.iter_rows(min_row=2, values_only=True):
        if row[0]: PLAYER_DATA_MOD[row[0]] = row[1]
except Exception as e:
    print(f"⚠️ Konnte Excel-Daten nicht laden: {e}")


@dataclass
class UpgradeModule:
    key: str
    name: str
    description: str
    level: int = 1

    @property
    def base_cost(self):
        return int(MODULE_DATA.get(self.key, _DEFAULT_STATS.get(self.key, {})).get("BaseCost", 150))
    @property
    def cost_mult(self):
        # Kept for older tools and save-facing integrations. The active
        # price progression is centralized in UPGRADE_COST_GROWTH.
        return float(MODULE_DATA.get(self.key, _DEFAULT_STATS.get(self.key, {})).get("CostMult", 1.8))
    @property
    def max_level(self):
        if self.key == "huelle":
            return hull_stats.ARMOR_MAX_LEVEL
        return int(MODULE_DATA.get(self.key, _DEFAULT_STATS.get(self.key, {})).get("MaxLevel", 15))

    @property
    def cost(self):
        return module_upgrade_cost(self.key, self.level)


@dataclass
class FortressModules:
    modules: dict = field(default_factory=dict)
    credits: int = 0
    data_cores: int = 0
    highest_campaign: int = 1
    highest_stage: int = 1
    completed_stages: list = field(default_factory=list)
    completed_campaigns: list = field(default_factory=list)
    # Per-playable-hull campaign progress; kept separate from planet clears.
    ship_campaign_progress: dict = field(default_factory=dict)
    # PAKET 7B: kosmetisches Schiffslevel (STRIKT vom Gameplay getrennt).
    # Wird NIE automatisch veraendert - nur ein spaeteres Skin-Menue darf es
    # umschalten. Gameplay-Upgrades beruehren diese Zahl nicht.
    cosmetic_hull: int = 1
    # PAKET 7B: Upgrade-Rabatt (0..0.5), gesetzt von main.py (Oekonomie-Skill).
    cost_discount: float = 0.0
    save_path: object = field(default=None, repr=False)
    persistence_enabled: bool = field(default=True, repr=False)

    def __post_init__(self):
        self.play_time_s = 0.0
        self.play_time_known = True
        self.save_error = None
        self.load_error = None
        self.offline_seconds = 0.0
        # PAKET 8.6: saved_at des VORHERIGEN Programmlaufs. main.py liest
        # das beim Start, um das Offline-Einkommen (Idle-Bericht) zu
        # berechnen. 0.0 = erster Start / alter Save ohne Zeitstempel.
        self.prev_saved_at = 0.0
        # PAKET 8: RPG-Block (Spielerlevel/XP, QUANTUM, Quests, Beschoerung)
        # im selben Spielstand. rpg_raw = beim Laden gelesener Alt-Block,
        # rpg_ref = von main.py gesetzte Live-Objekte (RPGBundle).
        self.rpg_raw = None
        self.rpg_ref = None
        self._raw_save_fields = {}
        self.skilltree_state = None
        self.skilltree_state_present = False
        self.legacy_skill_ledger = None
        self.legacy_profile_id = None
        self.module_price_transform = None
        # Transaktionsmarker fuer die Quantum-Skill-Neuverteilung. Der
        # Vorgang umfasst zwei JSON-Dateien und wird nach Absturz fortgesetzt.
        self.skill_respec_pending = False
        # AUFTRAG 22: LIVE-IDLE-FENSTER (Neustart-resistent). Rollierendes
        # 24-h-Fenster: max 8 h Idle-Einkommen und 20 Cores je Fenster.
        # Persistiert im Save; alte Saves ohne die Keys starten sauber mit
        # einem frischen Fenster (Defaults 0).
        self.idle_window_start = 0.0     # Unix-Zeit des Fenster-Starts (0 = frisch)
        self.idle_session_used_s = 0.0   # verbrauchte Idle-Einkommens-Sekunden
        self.idle_live_cores_used = 0    # verbrauchte Idle-Cores im Fenster
        self.live_idle_credits = 0
        self.live_idle_cores = 0
        self.pending_idle_report = None
        self.idle_economy = None
        # AUFTRAG 6: NEW GAME+ Grad (0 = erster Durchlauf). Steigt bei jedem
        # Sieg gegen die letzte Kampagne (Sektor 5, Stufe 15) - siehe
        # rpg_config.NG_* und main.py (VICTORY-Screen). Alte Saves ohne den
        # Key starten sauber bei 0.
        self.ng_plus = 0
        self.fortress_rooms = {key: 0 for key in fortress_rooms.ROOMS}
        import interior_energy
        self.interior_energy_config = interior_energy.clean_config(None, 0, 0)
        self.interior_command_loadout = list(command_room.DEFAULT)
        self.interior_hangar_rank = 0
        self.interior_hangar_slots = ["hunter"] * 6
        self.repair_cells = 0
        import interior_research
        self.interior_research = interior_research.empty()
        import expedition_system
        self.interior_expeditions = expedition_system.empty()
        import endless_system
        self.endless = endless_system.empty()
        import mode_series
        self.series = mode_series.empty()
        import endgame
        self.endgame = endgame.empty()
        self.interior_crew = []
        if not self.modules:
            self.modules = {
                "kanonen": UpgradeModule("kanonen", "Waffen / Kanonen", "Erhöht den Schaden der Hauptgeschütze", 1),
                "schild": UpgradeModule("schild", "Schildsystem", "Energieschild: reduziert erlittenen Schaden", 1),
                # PAKET 7C: eigenstaendiges Huellen-Modul (war frueher an
                # "schild" gekoppelt - siehe MIGRATION in load())
                "huelle": UpgradeModule("huelle", "Schiffshülle", "Verstärkte Panzerung mit steigender Hüllenwirkung", 1),
                "reaktor": UpgradeModule("reaktor", "Reaktor / Energie", "Versorgt alle Systeme: Krit-Chance & Drohnen-Schaden", 1),
                "antrieb": UpgradeModule(
                    "antrieb", "Antrieb",
                    f"Erhöht die Hauptwaffen-Feuerrate um "
                    f"{DRIVE_FIRE_RATE_PER_LEVEL:.0%} je Stufe", 1),
                "hangar": UpgradeModule("hangar", "Hangar", "Startet Jäger-Drohnen im Gefecht", 1),
                "radar": UpgradeModule("radar", "Radar", "Aufklaerung: mehr Credits & Core-Chance", 1),
                "reparatur": UpgradeModule("reparatur", "Reparatur-Drohnen", "Heilt die Hülle über Zeit", 1),
            }
        if self.persistence_enabled:
            self.load()

    @property
    def ship_level(self):
        """GAMEPLAY-Schiffslevel (Gegner-Spawning) - KEIN Optikwert mehr."""
        total_levels = sum(m.level for m in self.modules.values())
        levels_per_ship = int(PLAYER_DATA_MOD.get("levels_per_ship_level", 5))
        return max(1, (total_levels // levels_per_ship))

    # ---------------- PAKET 7E: SCHIFFSRUMPF (Stufe 1-12) ----------------
    @property
    def ship_hull_level(self):
        """Stufe des Schiffs SELBST (Rumpfklasse 1-12). Bestimmt das
        Schiffsbild und die Rumpfboni. JSON-Key bleibt 'cosmetic_hull'
        (alte Saves kompatibel)."""
        return max(1, int(self.cosmetic_hull))

    def legacy_ship_upgrade_cost(self, level=None):
        """Credit-Kosten der naechsten Schiffs-Stufe (mit KONTRAKTE-Rabatt);
        None auf Maximalstufe."""
        lvl = self.ship_hull_level if level is None else max(1, int(level))
        if lvl >= SHIP_MAX_LEVEL:
            return None
        price = int(round(SHIP_BASE_COST * SHIP_COST_SCALE
                          * upgrade_cost_factor(lvl) * BAL_COST_MULT))
        return max(1, int(round(price * (1.0 - min(0.5, max(0.0, self.cost_discount))))))

    def ship_upgrade_cost(self, level=None):
        """Rumpf-Listenpreis mit dem bestehenden Werft-Rabatt."""
        lvl = self.ship_hull_level if level is None else max(1, int(level))
        if lvl >= SHIP_MAX_LEVEL:
            return None
        price = economy_pricing.HULL_UPGRADE_PRICES[lvl + 1]
        return max(1, round(price * (1 - min(0.5, max(0.0, self.cost_discount)))))

    def module_upgrade_price(self, key, level=None):
        """Tatsaechlicher Modulpreis inklusive des aktuellen Skillrabatts."""
        module = self.get(key)
        source_level = module.level if level is None else max(1, int(level))
        raw = module_upgrade_cost(key, source_level)
        discount = min(0.5, max(0.0, float(self.cost_discount)))
        price = max(1, int(round(raw * (1.0 - discount))))
        return self.module_price_transform(price) if self.module_price_transform else price

    def upgrade_quote(self, kind, key=None):
        return upgrade_unlocks.quote(self, kind, key)

    def _require_upgrade(self, kind, key=None):
        quote = self.upgrade_quote(kind, key)
        if quote is None:
            raise ValueError("Maximalstufe erreicht.")
        if not quote.ready:
            missing = ", ".join(row.text() for row in quote.requirements if not row.met)
            raise ValueError(f"Upgrade gesperrt: {missing}")
        return quote

    def upgrade_ship(self):
        if self.ship_hull_level >= SHIP_MAX_LEVEL:
            raise ValueError("Das Schiff ist bereits auf Maximalstufe 12.")
        quote = self._require_upgrade("ship")
        old = (self.credits, self.data_cores, self.cosmetic_hull)
        self.credits -= quote.credits
        self.data_cores -= quote.cores
        self.cosmetic_hull = quote.target
        if not self.save():
            self.credits, self.data_cores, self.cosmetic_hull = old
            raise OSError(self.save_error or "Schiffs-Upgrade konnte nicht gespeichert werden.")
        return quote.credits

    def room_upgrade_quote(self, room_id):
        level = int(self.fortress_rooms.get(room_id, 0))
        if room_id == "command":
            return command_room.next_quote(level, self.ship_hull_level)
        return fortress_rooms.next_rank(room_id, level)

    def room_upgrade_requirements(self, quote):
        """Return the same unmet requirements for the preview and the purchase."""
        if quote is None:
            return ()
        checks = (("hull", self.ship_hull_level, quote["hull"]),
                  ("campaign", self.highest_campaign, quote["campaign"]),
                  ("credits", self.credits, quote["credits"]),
                  ("cores", self.data_cores, quote["cores"]))
        return tuple((key, current, required) for key, current, required in checks
                     if current < required)

    def upgrade_room(self, room_id):
        """Purchase the next room rank; revert live values if saving fails."""
        quote = self.room_upgrade_quote(room_id)
        if quote is None:
            raise ValueError("Dieser Raum ist vollständig ausgebaut.")
        for key, _, required in self.room_upgrade_requirements(quote):
            if key == "hull":
                raise ValueError(f"Rumpfstufe {required} erforderlich.")
            if key == "campaign":
                raise ValueError(f"Kampagne {required} erforderlich.")
            raise ValueError("Nicht genügend Credits oder Data Cores.")
        old = (self.credits, self.data_cores, self.fortress_rooms[room_id], self.interior_energy_config)
        self.credits -= quote["credits"]
        self.data_cores -= quote["cores"]
        if room_id == "command":
            self.fortress_rooms[room_id] = quote["rank"]
        else:
            self.fortress_rooms[room_id] += 1
        import interior_energy as energy
        self.interior_energy_config = energy.clean_config(self.interior_energy_config,
            self.fortress_rooms.get(energy.REACTOR, 0), self.fortress_rooms.get(energy.DEFENSE, 0))
        if not self.save():
            self.credits, self.data_cores, self.fortress_rooms[room_id], self.interior_energy_config = old
            raise OSError(self.save_error or "Raum-Upgrade konnte nicht gespeichert werden.")
        return quote

    @property
    def command_interior_rank(self):
        return command_room.rank_for_hull(self.fortress_rooms.get("command", 0), self.ship_hull_level)

    def configure_interior_command(self, key, index=None):
        rank = self.command_interior_rank
        if key not in command_room.COMMANDS or command_room.COMMANDS[key].rank > rank:
            raise ValueError("Befehl nicht freigeschaltet.")
        old = list(self.interior_command_loadout)
        selected = command_room.clean_loadout(old, rank)
        if key in selected:
            selected.remove(key)
        elif index is not None and 0 <= index < len(selected):
            selected[index] = key
        elif len(selected) < command_room.slots(rank):
            selected.append(key)
        else:
            raise ValueError("Befehlsplätze belegt. Zuerst einen Befehl abwählen.")
        self.interior_command_loadout = selected
        if not self.save():
            self.interior_command_loadout = old
            raise OSError(self.save_error or "Befehle konnten nicht gespeichert werden.")

    @property
    def hangar_interior_rank(self):
        from interior_hangar import rank_for_hull
        return rank_for_hull(self.interior_hangar_rank, self.ship_hull_level)

    def hangar_interior_quote(self):
        from interior_hangar import next_rank_quote
        return next_rank_quote(self.interior_hangar_rank, self.ship_hull_level)

    def upgrade_interior_hangar(self):
        quote = self.hangar_interior_quote()
        if not quote:
            raise ValueError("Der Hangar ist vollständig ausgebaut.")
        if self.ship_hull_level < quote["hull"]:
            raise ValueError(f"Rumpfstufe {quote['hull']} erforderlich.")
        if self.credits < quote["credits"] or self.data_cores < quote["cores"]:
            raise ValueError("Nicht genügend Credits oder Data Cores.")
        old = self.credits, self.data_cores, self.interior_hangar_rank
        self.credits -= quote["credits"]
        self.data_cores -= quote["cores"]
        self.interior_hangar_rank = quote["rank"]
        if not self.save():
            self.credits, self.data_cores, self.interior_hangar_rank = old
            raise OSError(self.save_error or "Hangarausbau konnte nicht gespeichert werden.")
        return quote

    def configure_interior_hangar(self, index, role, active_count=None):
        from interior_hangar import assign_slot
        if self.get("hangar").level == 1 and role != "hunter":
            raise ValueError("Die Leihdrohne bleibt eine Jägerdrohne.")
        old = list(self.interior_hangar_slots)
        self.interior_hangar_slots = assign_slot(
            old, index, role, self.hangar_interior_rank, active_count)
        if not self.save():
            self.interior_hangar_slots = old
            raise OSError(self.save_error or "Flotte konnte nicht gespeichert werden.")

    def configure_interior_energy(self, config):
        import interior_energy as energy
        clean = energy.validate_config(config, self.fortress_rooms.get(energy.REACTOR, 0),
                                       self.fortress_rooms.get(energy.DEFENSE, 0))
        old = self.interior_energy_config
        self.interior_energy_config = clean
        if not self.save():
            self.interior_energy_config = old
            raise OSError(self.save_error or "Raumkonfiguration konnte nicht gespeichert werden.")
        return clean

    def expedition_begin(self, sector, contract=0):
        from copy import deepcopy
        import expedition_system as exp
        old = deepcopy(self.interior_expeditions)
        try:
            base = exp.reward_base(sector)
            plan = exp.begin(self.interior_expeditions, sector, int(self.ng_plus),
                int(self.fortress_rooms.get("navigation_center", 0)), contract, self.highest_campaign, base)
            if not self.save():
                raise OSError(self.save_error or "Einsatz konnte nicht gespeichert werden.")
            return plan
        except (ValueError, OSError):
            self.interior_expeditions = old
            raise

    def expedition_checkpoint(self, run, snapshot):
        from copy import deepcopy
        if self.interior_expeditions["pending"] != run.plan or run.current or not run.completed:
            raise ValueError("Kein gültiger Wegpunktprüfpunkt.")
        old = deepcopy(self.interior_expeditions.get("checkpoint"))
        self.interior_expeditions["checkpoint"] = {
            "routes": [r.index for r in run.completed], "combat": snapshot}
        if not self.save():
            self.interior_expeditions["checkpoint"] = old
            raise OSError(self.save_error or "Prüfpunkt konnte nicht gespeichert werden.")

    def expedition_finish(self, run=None):
        from copy import deepcopy
        import expedition_system as exp
        old = deepcopy(self.interior_expeditions), self.credits, self.data_cores
        try:
            if run is None:
                self.interior_expeditions["pending"] = None
                self.interior_expeditions["checkpoint"] = None
                reward = (0, 0)
            else:
                reward = exp.settle(self.interior_expeditions, run)
                self.credits += reward[0]
                self.data_cores += reward[1]
            if not self.save():
                raise OSError(self.save_error or "Einsatz konnte nicht abgerechnet werden.")
            return reward
        except (ValueError, OSError):
            self.interior_expeditions, self.credits, self.data_cores = old
            raise

    def configure_interior_crew(self, raw, summon):
        import interior_crew as crew
        selected = crew.validate(raw, self.fortress_rooms.get("crew_quarters", 0), summon.owned, self.fortress_rooms)
        old, equipped, blocked = self.interior_crew, list(summon.equipped), set(summon.service_officers)
        self.interior_crew = selected
        summon.service_officers = crew.officers(selected)
        summon.equipped = [None if k in summon.service_officers else k for k in summon.equipped]
        if not self.save():
            self.interior_crew, summon.equipped, summon.service_officers = old, equipped, blocked
            raise OSError(self.save_error or "Mannschaft konnte nicht gespeichert werden.")
        return selected

    def research_view(self, now=None):
        import interior_research as research
        return research.view(self.interior_research, now)

    def research_action(self, action, key=None, slot=None, now=None, persist=True):
        """One transaction for wallet, plans, inventory and loadout."""
        from copy import deepcopy
        import interior_research as research
        old = deepcopy(self.interior_research), self.credits, self.data_cores
        state = self.interior_research
        try:
            research.settle(state, now)
            if action == "start":
                cost, cores = research.start(state, key, self.ship_hull_level,
                    self.fortress_rooms, self.hangar_interior_rank, self.credits, self.data_cores, now)
                self.credits -= cost
                self.data_cores -= cores
            elif action == "pause":
                research.pause(state, now)
            elif action == "cancel":
                credits, cores = research.cancel(state, now)
                self.credits += credits
                self.data_cores += cores
            elif action == "craft":
                cost, cores = research.craft(state, key, self.fortress_rooms,
                                             self.credits, self.data_cores, self.ship_hull_level)
                self.credits -= cost
                self.data_cores -= cores
            elif action == "equip":
                research.equip(state, slot, key, self.fortress_rooms, self.ship_hull_level)
            else:
                raise ValueError("Unbekannte Forschungsaktion.")
            if persist and not self.save():
                raise OSError(self.save_error or "Forschung konnte nicht gespeichert werden.")
        except (ValueError, KeyError, TypeError, OSError):
            self.interior_research, self.credits, self.data_cores = old
            raise

    def research_mission_win(self, sector, mission, now=None):
        import interior_research as research
        research.mission_win(self.interior_research, sector, mission, now)

    def craft_repair_cell(self):
        """Manufacture one active-use field repair cell."""
        capacity = fortress_rooms.repair_capacity(self.fortress_rooms)
        if capacity <= 0:
            raise ValueError("Zuerst die Fertigungsbucht ausbauen.")
        if self.repair_cells >= capacity:
            raise ValueError("Vorrat der Reparaturzellen ist voll.")
        if self.credits < fortress_rooms.REPAIR_CELL_CREDIT_COST or \
                self.data_cores < fortress_rooms.REPAIR_CELL_CORE_COST:
            raise ValueError("Für eine Reparaturzelle fehlen Credits oder Data Cores.")
        old = (self.credits, self.data_cores, self.repair_cells)
        self.credits -= fortress_rooms.REPAIR_CELL_CREDIT_COST
        self.data_cores -= fortress_rooms.REPAIR_CELL_CORE_COST
        self.repair_cells += 1
        if not self.save():
            self.credits, self.data_cores, self.repair_cells = old
            raise OSError(self.save_error or "Reparaturzelle konnte nicht gespeichert werden.")
        return self.repair_cells

    def get(self, key):
        return self.modules[key]

    @property
    def max_allowed_level(self):
        """Höchste verfügbare Modulstufe. Einzelne Module haben eigene Grenzen."""
        return max((module.max_level for module in self.modules.values()), default=1)

    def upgrade(self, key):
        module = self.get(key)
        if module.level >= module.max_level:
            raise ValueError(f"{module.name} ist bereits auf Maximalstufe.")
        quote = self._require_upgrade("module", key)
        old = (self.credits, self.data_cores, module.level)
        self.credits -= quote.credits
        self.data_cores -= quote.cores
        module.level += 1
        if not self.save():
            self.credits, self.data_cores, module.level = old
            raise OSError(self.save_error or "Modul-Upgrade konnte nicht gespeichert werden.")
        return module

    def complete_stage(self, campaign_id, stage_id, credits_earned, *, persist=True):
        self.credits += credits_earned

        stage_tuple = (campaign_id, stage_id)
        if stage_tuple not in self.completed_stages:
            self.completed_stages.append(stage_tuple)

        if campaign_id == self.highest_campaign:
            if stage_id == 15:
                if campaign_id not in self.completed_campaigns:
                    self.completed_campaigns.append(campaign_id)
                self.highest_campaign += 1
                self.highest_stage = 1
            else:
                self.highest_stage = max(self.highest_stage, stage_id + 1)

        if persist:
            self.save()

    def complete_ship_mission(self, ship_id, mission_id, *, persist=True):
        """Record a ship-track clear without mutating planet progression."""
        ship_id, mission_id = str(ship_id), str(mission_id)
        completed = self.ship_campaign_progress.setdefault(ship_id, [])
        if mission_id in completed:
            return False
        completed.append(mission_id)
        if persist:
            self.save()
        return True

    def load(self):
        if not self.persistence_enabled:
            return
        self.load_error = None
        try:
            data = read_json(self.save_path if self.save_path is not None else SAVE_PATH,
                             None if self.save_path is not None else legacy_file("corridor_slayer_modules.json"))
            if data is None:
                return
            if not isinstance(data, dict):
                raise ValueError("Der Spielstand muss ein JSON-Objekt enthalten.")

            from save_store import SAVE_SCHEMA_VERSION
            schema = data.get("save_schema_version")
            if schema is not None and (type(schema) is not int or schema != SAVE_SCHEMA_VERSION):
                raise ValueError("Nicht unterstützte Spielstandversion.")
            if schema == SAVE_SCHEMA_VERSION and "skilltree_state" not in data:
                raise ValueError("Nexus-V2-Zustand fehlt im aktuellen Spielstand.")

            # Parse and validate the whole payload away from the live object.
            # A malformed late field must never leave earlier progress fields
            # partially applied to the current session.
            credits = max(0, int(data.get("credits", self.credits)))
            play_time_s = max(0.0, float(data.get("play_time_s", 0.0) or 0.0))
            if not math.isfinite(play_time_s):
                raise ValueError("Ungültige Spielzeit.")
            play_time_known = bool(data.get("play_time_known", "play_time_s" in data))
            data_cores = max(0, int(data.get("data_cores", 0)))
            highest_campaign = max(1, int(data.get("highest_campaign", 1)))
            highest_stage = max(1, int(data.get("highest_stage", 1)))
            completed_stages = [tuple(s) for s in data.get("completed_stages", [])]
            completed_campaigns = data.get("completed_campaigns", [])
            if not isinstance(completed_campaigns, (list, tuple)):
                raise ValueError("completed_campaigns muss eine Liste sein.")
            completed_campaigns = list(completed_campaigns)
            raw_ship_tracks = data.get("ship_campaign_progress", {})
            ship_campaign_progress = {
                str(ship): list(dict.fromkeys(str(mission) for mission in missions))
                for ship, missions in raw_ship_tracks.items()
                if isinstance(missions, (list, tuple))
            } if isinstance(raw_ship_tracks, dict) else {}
            # PAKET 7B: neue Felder mit sicheren Defaults (alte Saves bleiben
            # voll kompatibel - fehlende Keys werden einfach ergaenzt).
            cosmetic_hull = max(1, int(data.get("cosmetic_hull", 1)))
            # AUFTRAG 6: NG+-Grad aus dem Spielstand (fehlt in alten Saves
            # -> 0, keine Migration noetig).
            ng_plus = max(0, int(data.get("ng_plus", 0)))
            skill_respec_pending = data.get("skill_respec_pending") is True
            room_levels = fortress_rooms.clean_levels(data.get("fortress_rooms", {}))
            import interior_energy
            energy_config = interior_energy.clean_config(data.get("interior_energy_config"),
                room_levels.get(interior_energy.REACTOR, 0), room_levels.get(interior_energy.DEFENSE, 0))
            from interior_hangar import clean_slots
            hangar_rank = max(0, min(5, int(data.get("interior_hangar_rank", 0))))
            hangar_slots = clean_slots(data.get("interior_hangar_slots"))
            repair_cells = max(0, int(data.get("repair_cells", 0)))
            repair_cells = min(repair_cells, fortress_rooms.repair_capacity(room_levels))
            import interior_research
            research_state = interior_research.clean(data.get("interior_research"))
            import expedition_system
            import interior_crew
            expeditions = expedition_system.clean(data.get("interior_expeditions"))
            import endless_system
            endless = endless_system.clean(data.get("endless"))
            import mode_series
            series = mode_series.clean(data.get("series"))
            import endgame
            galaxy = endgame.clean(data.get("endgame"))
            crew = interior_crew.clean(data.get("interior_crew"), room_levels.get("crew_quarters", 0))
            raw_levels = data.get("levels", {})
            if not isinstance(raw_levels, dict):
                raise ValueError("levels muss ein JSON-Objekt enthalten.")
            levels = dict(raw_levels)
            # PAKET 7C MIGRATION: Vor 7C erhoehte "schild" die max. Huelle.
            # Alte Saves bekommen ihr Hullen-Level EINMALIG auf das neue
            # "huelle"-Modul uebertragen (kein Verlust); "schild" wirkt ab
            # jetzt als Schildsystem (Schadensreduktion) ab Level 1.
            if "huelle" not in levels and "schild" in levels:
                levels["huelle"] = levels["schild"]
                levels["schild"] = 1
            module_levels = {}
            for key, module in self.modules.items():
                level = levels.get(key, 1)
                if type(level) is not int or not 1 <= level <= module.max_level:
                    raise ValueError(f"Ungültige Modulstufe: {key}. Keine Kürzung vorgenommen.")
                module_levels[key] = level
            # PAKET 8: RPG-Block erst einmal nur einlesen - die Live-
            # Objekte (rpg_ref) restauriert main.py nach dem Aufbau.
            rpg_raw = data.get("rpg")
            skilltree_state_present = "skilltree_state" in data
            skilltree_state = data.get("skilltree_state")
            legacy_skill_ledger = data.get("legacy_skill_ledger")
            legacy_profile_id = data.get("legacy_profile_id")
            # PAKET 8.6: Zeitstempel der letzten Sicherung merken (Basis
            # fuer das Offline-Einkommen). Kein Schreiben noetig - save()
            # pflegt "saved_at" bereits bei jeder Sicherung.
            try:
                prev_saved_at = max(0.0, float(data.get("saved_at", 0.0)))
            except (TypeError, ValueError):
                prev_saved_at = 0.0
            # AUFTRAG 22: Idle-Fenster laden (fehlt in alten Saves -> Defaults,
            # main.py startet dann mit einem frischen 24-h-Fenster).
            try:
                idle_window_start = max(0.0, float(data.get("idle_window_start", 0.0)))
                idle_session_used_s = max(0.0, float(data.get("idle_session_used_s", 0.0)))
                idle_live_cores_used = max(0, int(data.get("idle_live_cores_used", 0)))
                live_idle_credits = max(0, int(data.get("live_idle_credits", 0)))
                live_idle_cores = max(0, int(data.get("live_idle_cores", 0)))
                pending = data.get("pending_idle_report")
                pending_idle_report = dict(pending) if isinstance(pending, dict) else None
            except (TypeError, ValueError):
                idle_window_start = 0.0
                idle_session_used_s = 0.0
                idle_live_cores_used = 0
                live_idle_credits = live_idle_cores = 0
                pending_idle_report = None
        except (OSError, ValueError, TypeError, OverflowError,
                json.JSONDecodeError) as exc:
            self.load_error = str(exc)
            _SAVE_LOG.exception("Spielstand konnte nicht geladen werden")
            return

        # Commit only after every required value and migration has succeeded.
        self._raw_save_fields = dict(data)
        self.credits = credits
        self.play_time_s = play_time_s
        self.play_time_known = play_time_known
        self.data_cores = data_cores
        self.highest_campaign = highest_campaign
        self.highest_stage = highest_stage
        self.completed_stages = completed_stages
        self.completed_campaigns = completed_campaigns
        self.ship_campaign_progress = ship_campaign_progress
        self.cosmetic_hull = cosmetic_hull
        self.ng_plus = ng_plus
        self.skill_respec_pending = skill_respec_pending
        self.fortress_rooms = room_levels
        self.interior_energy_config = energy_config
        command_rank = command_room.rank_for_hull(room_levels.get("command", 0), cosmetic_hull)
        self.interior_command_loadout = (command_room.clean_loadout(data.get("interior_command_loadout"), command_rank)
            if command_rank else list(command_room.DEFAULT))
        self.interior_hangar_rank = hangar_rank
        self.interior_hangar_slots = hangar_slots
        self.repair_cells = repair_cells
        self.interior_research = research_state
        self.interior_expeditions = expeditions
        self.endless = endless
        self.series = series
        self.endgame = galaxy
        self.interior_crew = crew
        for key, level in module_levels.items():
            self.modules[key].level = level
        self.rpg_raw = rpg_raw
        self.skilltree_state_present = skilltree_state_present
        self.skilltree_state = skilltree_state
        self.legacy_skill_ledger = legacy_skill_ledger
        self.legacy_profile_id = legacy_profile_id
        self.prev_saved_at = prev_saved_at
        self.idle_window_start = idle_window_start
        self.idle_session_used_s = idle_session_used_s
        self.idle_live_cores_used = idle_live_cores_used
        self.live_idle_credits = live_idle_credits
        self.live_idle_cores = live_idle_cores
        self.pending_idle_report = pending_idle_report
        legacy = idle_economy.migrate_state(idle_window_start or prev_saved_at,
            idle_session_used_s, idle_live_cores_used, live_idle_credits, pending_idle_report)
        self.idle_economy = idle_economy.restore_state(data.get("idle_economy"), legacy)

    def save(self):
        self.save_error = None
        if not self.persistence_enabled:
            return True
        try:
            from save_store import SAVE_SCHEMA_VERSION
            payload = {**self._raw_save_fields,
                "credits": int(self.credits),
                "data_cores": int(self.data_cores),
                "highest_campaign": int(self.highest_campaign),
                "highest_stage": int(self.highest_stage),
                "completed_stages": self.completed_stages,
                "completed_campaigns": self.completed_campaigns,
                "ship_campaign_progress": self.ship_campaign_progress,
                "cosmetic_hull": int(self.cosmetic_hull),
                "ng_plus": int(getattr(self, "ng_plus", 0)),
                "skill_respec_pending": bool(
                    getattr(self, "skill_respec_pending", False)),
                "fortress_rooms": dict(self.fortress_rooms),
                "interior_energy_config": self.interior_energy_config,
                "interior_command_loadout": list(self.interior_command_loadout),
                "interior_hangar_rank": self.interior_hangar_rank,
                "interior_hangar_slots": list(self.interior_hangar_slots),
                "repair_cells": int(self.repair_cells),
                "interior_research": self.interior_research,
                "interior_expeditions": self.interior_expeditions,
                "endless": self.endless,
                "series": self.series,
                "endgame": self.endgame,
                "interior_crew": self.interior_crew,
                "saved_at": time.time(),
                "play_time_s": float(self.play_time_s),
                "play_time_known": bool(self.play_time_known),
                "levels": {**(self._raw_save_fields.get("levels") or {}),
                           **{key: int(module.level) for key, module in self.modules.items()}},
                # AUFTRAG 22: Live-Idle-Fenster persistieren (Neustart-
                # resistente 24-h-Deckelung).
                "idle_window_start": float(getattr(self, "idle_window_start", 0.0)),
                "idle_session_used_s": float(getattr(self, "idle_session_used_s", 0.0)),
                "idle_live_cores_used": int(getattr(self, "idle_live_cores_used", 0)),
                "live_idle_credits": int(getattr(self, "live_idle_credits", 0)),
                "live_idle_cores": int(getattr(self, "live_idle_cores", 0)),
                "pending_idle_report": getattr(self, "pending_idle_report", None),
                "idle_economy": self.idle_economy,
            }
            # PAKET 8: RPG-Block anhaengen, sobald die Systeme leben.
            if self.rpg_ref is not None:
                payload["rpg"] = self.rpg_ref.serialize()
            elif isinstance(self.rpg_raw, dict):
                payload["rpg"] = self.rpg_raw
            if self.skilltree_state_present:
                # A pre-existing V2 save without an outer schema remains in
                # its original format until an explicit migration is approved.
                if not self._raw_save_fields or "save_schema_version" in self._raw_save_fields:
                    payload["save_schema_version"] = SAVE_SCHEMA_VERSION
                payload["skilltree_state"] = self.skilltree_state
            if self.legacy_skill_ledger is not None:
                payload["legacy_skill_ledger"] = self.legacy_skill_ledger
            if self.legacy_profile_id is not None:
                payload["legacy_profile_id"] = self.legacy_profile_id
            write_json(self.save_path if self.save_path is not None else SAVE_PATH, payload)
            self._raw_save_fields = dict(payload)
            return True
        except (OSError, TypeError, ValueError) as exc:
            self.save_error = str(exc)
            _SAVE_LOG.exception("Spielstand konnte nicht gespeichert werden")
            return False


# ----------------------------------------------------------------------
# PAKET 7B: ANZEIGE-PROFILE DER MODULEFFEKTE (Werft-Panel)
# ----------------------------------------------------------------------
# Muss inhaltlich mit main._sync_modules_to_combat / pve_system uebereinstimmen.
# Jede Funktion liefert (aktueller_Stand, naechste_Stufe) als Textlisten.

def module_effect_values(key, lvl):
    """Aktuelle Werte eines Moduls (fuer das Werft-Panel)."""
    lvl = max(1, int(lvl))
    if key == "kanonen":
        damage = cannon_base_damage(lvl, PLAYER_DATA_MOD.get("base_cannon_damage", 12.0),
                                    PLAYER_DATA_MOD.get("cannon_dmg_mult", 1.2))
        return [f"Grundschaden: {damage:.2f}".replace(".", ","), "Hauptkanonen: 1"]
    if key == "schild":
        # PAKET 7C: Schildsystem = Schadensreduktion (Huelle jetzt in "huelle")
        return [f"Schadensreduktion: {3 * (lvl - 1)}%",
                "Schildring im Gefecht sichtbar"]
    if key == "huelle":
        return [f"Basis + Panzerung: {hull_stats.BASE_HP + hull_stats.armor_bonus(lvl)}",
                "Hüllenpanzerung am Schiff sichtbar"]
    if key == "reaktor":
        return [f"Krit-Chance: +{2 * (lvl - 1)}%",
                f"Drohnen-Schaden: +{6 * (lvl - 1)}%"]
    if key == "antrieb":
        return [f"Hauptwaffen-Feuerrate: x{drive_fire_rate_multiplier(lvl):.2f}",
                f"Zuwachs: +{DRIVE_FIRE_RATE_PER_LEVEL:.0%} je Stufe"]
    if key == "hangar":
        bonus = round((hangar_damage_multiplier(lvl) - 1.0) * 100)
        return [f"Basis-Drohnen: {hangar_drone_count(lvl)}",
                f"Drohnenschaden: +{bonus}%"]
    if key == "radar":
        return [f"Credits-Bonus: +{4 * (lvl - 1)}%",
                f"Data-Core-Chance: +{2 * (lvl - 1)}%"]
    if key == "reparatur":
        regen = repair_regeneration(lvl, PLAYER_DATA_MOD.get("repair_per_level", 2.0))
        return [f"Reparatur: {regen:.1f} Hülle/s".replace(".", ",")]
    return []


def module_next_effect(key, lvl=1):
    """Wirkung der naechsten Stufe (eine Zeile)."""
    if key == "kanonen":
        level = max(1, int(lvl))
        current = cannon_base_damage(level, 12.0, 1.2)
        following = cannon_base_damage(level + 1, 12.0, 1.2)
        return f"+{round((following / current - 1) * 100)}% Kanonenschaden"
    if key == "schild":
        return "-3% erlittener Schaden"
    if key == "huelle":
        gain = hull_stats.armor_bonus(lvl + 1) - hull_stats.armor_bonus(lvl)
        return f"+{gain} Basis-HP durch Panzerung"
    if key == "reaktor":
        return "+2% Krit-Chance, +6% Drohnen-Schaden"
    if key == "antrieb":
        nxt = drive_fire_rate_multiplier(max(1, int(lvl)) + 1)
        return (f"+{DRIVE_FIRE_RATE_PER_LEVEL:.0%} Hauptwaffen-Feuerrate "
                f"(gesamt x{nxt:.2f})")
    if key == "hangar":
        if int(lvl) < 7:
            return "+1 Basis-Drohne"
        nxt = round((hangar_damage_multiplier(int(lvl) + 1) - 1.0) * 100)
        return f"Drohnenschaden +4%-Pkt. (gesamt +{nxt}%)"
    if key == "radar":
        return "+4% Credits, +2% Core-Chance"
    if key == "reparatur":
        per_level = float(PLAYER_DATA_MOD.get("repair_per_level", 2.0))
        delta = (repair_regeneration(int(lvl) + 1, per_level)
                 - repair_regeneration(lvl, per_level))
        return f"+{delta:g} Hülle/s Reparatur".replace(".", ",")
    return "-"


# ----------------------------------------------------------------------
# PAKET 7E: ANZEIGE-PROFIL DES SCHIFFSRUMPF-UPGRADES (Werft)
# ----------------------------------------------------------------------
# Muss inhaltlich mit main._sync_modules_to_combat uebereinstimmen:
# +SHIP_HP_PER_LVL Huelle und +SHIP_DMG_PCT_PER_LVL Schaden je Stufe.

def ship_effect_values(level):
    """Aktuelle Werte des Schiffs-Rumpfs (fuer die Werft-Anzeige)."""
    lvl = max(1, int(level))
    return [f"Max. Hülle: +{hull_stats.hull_bonus(lvl)}",
            f"Schaden: +{int(round(SHIP_DMG_PCT_PER_LVL * 100)) * (lvl - 1)}%",
            f"Rumpfklasse: Schiff Stufe {lvl} / {SHIP_MAX_LEVEL}"]


def ship_next_effect(level=1):
    """Wirkung der naechsten Schiffs-Stufe (eine Zeile)."""
    gain = hull_stats.hull_bonus(level + 1) - hull_stats.hull_bonus(level)
    return (f"+{gain} maximale Hülle, "
            f"+{int(round(SHIP_DMG_PCT_PER_LVL * 100))}% Schaden, neues Schiffsbild")
