# -*- coding: utf-8 -*-
"""CORRIDOR SLAYER | LANDSCAPE EDITION (PAKET 8.6)
===============================================
PAKET 8.6 - ZEREMONIE-INSZENIERUNG + IDLE-OEKONOMIE:

  * BESCHWOERUNGS-ZEREMONIE NEU INSZENIERT: 5 Phasen (Konvergenz ->
    Materialisierung -> Aufladung -> Burst -> Offenbarung). Die Kapsel
    ist zu Beginn bewusst NICHT sichtbar: Die Kammer startet dunkel und
    LEER (retouchierte Kulisse), die geschlossene Kapsel materialisiert
    sich erst auf dem Podest (Flicker), laedt auf (glimmende Streifen,
    Zittern, Runenring), loest sich im Energie-Burst auf - und die beste
    gezogene Einheit steigt mit Seltenheits-Strahlen und Banner auf.
    Epic-Ziehungen laden stattdessen das Portal (Swirl-Wachstum +
    Blitzboegen) und die Einheit tritt aus dem Portal.
  * IDLE-OEKONOMIE: Offline-Einkommen mit Bericht beim Reinkommen
    (Abwesenheit seit letzter Sicherung, max. 8 h, 60 % Effizienz -
    Credits + Data Cores, ABHOLEN-Button). Im Idle-Betrieb wird das
    verdiente Geld jetzt alle 8 s automatisch in die Wallet ueberwiesen
    (mit Meldung) statt erst beim Beenden; Save-Heartbeat alle 30 s.
  * Alles von Paket 8.5 bleibt: 3 Helden-Champions (Ingenieur/Lyra/
    Nova), 15er-Pool, Duplikat-Credits, Ergebnis-/Sammlungs-Ansicht.

PAKET 8.1 - NAVIGATIONSLEISTE ÜBERARBEITET (nur Darstellung/Anordnung,
alle Funktionen und Klickaktionen unveraendert):

  * KOMPAKTE BUTTONS: die 9 Nav-Buttons haben feste Masse (~65x34
    Design-px, mindestens leicht gerundet) und werden NICHT mehr ueber
    die Bildschirmbreite gestreckt - die Gruppe sitzt zentriert und
    nimmt nur ~55-65 % der Breite ein, mit gleichmassigen Abstaenden.
  * HOCHWERTIGE OPTIK: dunkler, leicht transparenter Metallhintergrund,
    dezente cyanfarbene Umrandung; aktiver Menuepunkt mit deutlichem
    Cyan-Akzent; kleine Icons + kurze, gut lesbare Beschriftungen
    (IDLE/WERFT/NEXUS/GALAXIE/DAILY/WEEKLY/SUMMON/SYSTEM/ENDE) in
    EINHEITLICHER Schriftgroesse und Button-Hoehe.
  * Eigener Renderer ui_kit.draw_nav_btn - Quest-/Beschwoerungs-Screens
    und alle anderen Menues bleiben unveraendert. Bei sehr schmalen
    Screens weiterhin Scroll-Overflow mit Pfeilen.

PAKET 7E - SCHIFFS-UPGRADE ENDLICH NUTZBAR (auf Basis von Paket 7D):

  * SCHIFFSRUMPF STUFE 1-12: In der Werft gibt es jetzt den Button
    "SCHIFF AUFWERTEN" - das Schiff SELBST wird aufgewertet, gegen
    steigende Credit-Kosten. Wirkung ist ECHT (+80 max. Huelle und
    +3% Schaden je Stufe, wirkt sofort im Gefecht) und das Schiffsbild
    wechselt auf fortress/ship_lvl_<Stufe>.png (Bilder 1-12).
  * KANONEN-BILD FOLGT WAFFEN-STUFE: Der Geschuetzturm zeigt jetzt
    kanonen/kanonen_lvl_<Waffen-Stufe>.png (1-12; fehlt ein Bild, wird
    automatisch die naechstniedrigere vorhandene Stufe geladen).
  * Fallback: fortress_2d.set_level + Verzeichnis-Scan - das Schiff
    verschwindet nie, auch wenn Bilder fehlen.

PAKET 7D - UI- UND GAMEPLAY-KORREKTUREN (auf Basis von Paket 7C):

  * BUTTONS: keine schwarzen Flaeche mehr - transparente, leicht
    akzent-getoente Glasflaechen mit klarer Neon-Kontur (auch disabled);
    Schrift-Fitting (ui_kit.fit_font) haelt jede Beschriftung INNERHALB
    des Buttons (kein Anschneiden mehr, z. B. Werft-Chips).
  * WELTKARTE = KAMPAGNE: Flottenhub/Werft/Nexus-Symbole entfernt -
    nur noch die 5 Sektoren mit Story-Texten, FEINDSIGNALE (naechster
    Einsatz) und BOSS-SIGNAL. Kopfzeile "KAMPAGNE".
  * SCHIFFS-UPGRADES: Stufen-Gate entfernt (frueher 3 Stufen = +1 Level,
    was alle Upgrades sperrte) - Credits sind das Tor, alle 8 Module
    sind sofort bis Stufe 15 aufwertbar und wirken echt im Gefecht.

UI-REDESIGN + INTERAKTIVE GALAXIEKARTE (auf Basis der stabilen
Paket-6-Version; Kampfmechanik, Skill-System und Spielstaende
unveraendert):

  * COMPACT SCI-FI RPG UI: schmale Aktionsleiste am unteren Rand
    (Menue + Gefechts-HUD), deutlich kleinere Button-Optik bei
    erhaltenen Touch-Flaechen (kompakte Elemente sitzen zentriert im
    grossen Touch-Rect), dunkle transparente Panels mit duennen
    Neon-Konturen (ui_kit Compact-Layer + world_map.glass_panel).
  * STARTMENÜ-NEON-GLOW: Cyan/Magenta-Glows pulsieren langsam und
    gestaffelt, GALAXIE-Button als einziges UI-Element mit dezentem
    Puls, Touch-Ripple + Glow-Flash beim Antippen. Hintergrund bleibt
    dunkel, keine hektischen Effekte.
  * INTERAKTIVE WELTKARTE (world_map.py): bg_world.jpg wird zur
    Spieloberflaeche. Planeten = Sektoren, Stationen = Forschung /
    Skill-Nexus, zentrale Struktur = Flottenhub (Idle-Betrieb),
    Signale = Elite-/Boss-Einsatz. Hitboxen liegen als UV-Koordinaten
    RELATIV ZUM BILD vor; Zeichnen und Touch-Hit-Testing nutzen
dieselbe Transformation (cover, unverzerrt, mit Anti-Beschnitt).
    Formfitting-Highlights (Kreis/Hex/Ring/Diamant), kompaktes
    Info-Panel mit Status, Fortschritt, Voraussetzungen und Direkt-
    start verfuegbarer Missionen. Bild-, Overlay- und Panel-Caching.
  * DEBUG: F1 zeigt auf der Karte Hitboxen + UV-Koordinaten.
  * PAKET 7B - UI-POLISH: Button-Skin mit Tiefe (Verlauf, Kantenlicht,
    Eckwinkel), klar unterscheidbaren Zustaenden (idle/hover/pressed/
    disabled/active) und dezentem Puls aktiver Buttons; Panel-Konturen
    kraeftiger. Hintergrundbilder bleiben sichtbar.
  * PAKET 7B - WERFT (eigenstaendiges Schiffs-Upgrade-Menue, State
    RESEARCH): Schiff als interaktives Objekt - Modul-Hotspots direkt am
    Schiffwaehlbar, plus Chip-Leiste als Alternative. Detail-Panel mit
    aktuellen Werten, naechster Stufe, Kosten und echtem Upgrade-Button.
    Neues Modul "reaktor" (Reaktor / Energie); alle Module wirken wirklich
    aufs Gefecht (gear_mods -> pve_system).
  * PAKET 7B - OPTIK-STRIKT GETRENNT: Schiffskorpus und Geschützturm
    haengen NUR am kosmetischen Level (cosmetic_hull, Standard 1) und
    NIE an Modul-Stufen - keine automatische Gesamtaufwertung mehr.
    (Fix: der Turm verschwand frueher ab Kanonen-Stufe 2, da nur
    kanonen_lvl_1.png existiert.) Schildring/Triebwerks-Glow bleiben als
    System-Effekte (Funktionsanzeige, keine Huelenaenderung).
  * PAKET 7B - SKILL-NEXUS: 5 Spezialisierungen, 30 Knoten, echte
    Verzweigungen mit sichtbaren Voraussetzungs-Kanten; neue Effekte
    (LETZER WILLE, BOSS-JAEGER, SCHROTTBERGUNG, KONTRAKTE, TEMPFELD,
    KUEHLSYSTEM, NOTSTROMZELLEN, SYSTEM-SYNERGIE, SCHILDKONDENSATOR,
    DURCHSCHLAG) wirken wirklich im Spiel.
  * Alles Erhaltene (Paket 6): Landscape-Rotationsschicht, Orbital
    Energy Lattice, Kampfeffekte, Victory-Video + Ton, Damage Numbers,
    Idle-Modus + Data Cores, Balancing aus Paket 4.
"""
import math
import os
import sys
import json
import logging
import random
import time
import pygame
import numpy as np
from collections import OrderedDict

from module_system import (FortressModules, module_effect_values,
                           module_next_effect, SHIP_MAX_LEVEL,
                           SHIP_DMG_PCT_PER_LVL)
import hull_progression
from pve_system import PvECombat
import pve_system as pve_sys      # PAKET 8.8b: BREATH_*-Konstanten fürs Rendering
import normal_enemy_assets as normal_art
import boss_v3_art
import combat_test_arena
from enemy_animation_system import (NEW_ENEMY_ANIMATIONS, resolve_clip,
                                    phase_transition_duration,
                                    visual_horizontal_velocity, locomotion_clip,
                                    DREADMAW_WALK_CELLS, grounded_enemy_frame,
                                     attack_visual_frame, legacy_attack_frame)
from enemy_visual_transitions import (sprite_rect, transition_sprite, align_shard_attack,
                                      hit_flash_sprite,
                                      _blend as blend_phase_forms)
from boss_animation import boss_action_locked
try:
    from effects.engine_effect import EngineEffect   # PAKET 7E: Triebwerks-FX
except ImportError:                       # SCHRITT 1d: Datei auch FLACH neben
    from engine_effect import EngineEffect   # main.py wird akzeptiert (Hotfix)
try:
    from effects.damage_fx import DamageFX   # PAKET 8.3: Einschlag-FX am Schiff
except ImportError:                          # SCHRITT 1d: Fallback wie bei burn_fx
    from damage_fx import DamageFX           # Dateien auch FLACH akzeptieren
try:
    from effects.burn_fx import BurnFX   # PAKET 8.7: Schiff brennt < 50 % HP
except ImportError:                      # PAKET 8.7a: Datei auch FLACH neben
    from burn_fx import BurnFX           # main.py wird akzeptiert (Hotfix)
from campaign_backgrounds import CampaignBackgroundRenderer
from animated_gif import AnimatedGifBackground
import shield_gfx                        # PAKET 8.7: eigene Schild-Grafiken (DS4)
from fortress_2d import Fortress
from ship_movement import ShipMovement
from sound_system import SFX
from skill_tree import SkillTree, SKILL_TREE
import ui_kit
from ui_kit import (set_screen, u, fs, F, margin, btn_h, text, neon_text, panel,
                    overlay, grid_bg, draw_btn, draw_btns, first_hit, Btn,
                    draw_toggle, wrap_text, radial_glow,
                    VOID, PANEL, LINE, CYAN, CYAN_SOFT, ICE, WHITE, MUTED,
                    DIM, VIOLET, MAGENTA, GREEN, RED, AMBER,
                    bar_h, compact_btn_h, icon_touch, pulse, radial_glow_k,
                    action_bar_rect, draw_action_bar, glass_panel, draw_icon,
                    draw_compact_btn, draw_compact_icon_btn, _mix_col,
                    fit_font, fit_font_box)
import skill_nexus
import combat_fx
import player_weapon_art
import modular_weapon_fx
from modular_ship_renderer import AssetError, renderer as modular_ships
import world_map
import map_locations   # PAKET 7F: Zoom-Navigation + Orts-Szenen
import upgrade_fx
from upgrade_fx import UpgradeFX
# PAKET 8: RPG-Progression, Quests, Beschwörung (Werte in rpg_config.py)
import datetime
import idle_economy
import rpg_config
import campaign_system
import fortress_room_system
import fortress_interior
import fortress_map
import game_modes
import interior_hangar as hangar
import interior_command as command_room
import interior_energy as energy_room
from interior_energy_ui import EnergyUI
from interior_ops_ui import InteriorOpsUI, OPS_ROOMS
import interior_crew as crew_room
import ship_hardpoints
import shipyard_preview
import rpg_progression
import quest_system
import milestone_system
import summon_system
from save_store import data_file, legacy_file, read_json, user_data_dir, write_json
from save_slots import SaveSlots, SLOT_COUNT
import uuid
from skilltree_v2 import live_profile
from skilltree_v2.live_editor import LiveBuildEditor
from skilltree_v2.nexus_view import NexusSkillView


# =====================================================================
# PAKET A3: NOTFALL-RENDERER FUER KAMPF-EFFEKTE
# ---------------------------------------------------------------------
# Paket A1 hatte versehentlich einen Test-Stub als combat_fx.py aus-
# geliefert - Folge: Schuesse des Schiffs UND der Gegner waren unsicht-
# bar, waehrend die Boss-Angriffe (die main.py selbst zeichnet) normal
# erschienen. Damit das NIE wieder vorkommen kann, prueft main.py die
# Versions-Kennung der combat_fx und schaltet bei fehlender Kennung
# ODER bei einem Fehler im Update-/Draw-Pfad automatisch auf diesen
# eingebauten Renderer um. Er zeichnet dieselben Datenquellen
# (combat.projectiles / combat.particles / combat.muzzle_flashes)
# bewusst schlicht, aber garantiert sichtbar.
# =====================================================================
class _FallbackCombatFX:
    """Minimaler, aber garantiert sichtbarer Kampf-Effekt-Renderer."""

    def __init__(self):
        self.shake_x = 0.0
        self.shake_y = 0.0

    def update(self, dt, combat=None, center=(0, 0)):
        self.shake_x = 0.0
        self.shake_y = 0.0

    def draw(self, surface, combat, T, s, elapsed):
        # ---- Projektile: kurze Flugspur + Leuchtkreis + heller Kern ----
        for p in getattr(combat, "projectiles", []):
            col = p.color if isinstance(p.color, tuple) else (255, 255, 255)
            x, y = T(p.x, p.y)
            r = max(1, int(getattr(p, "size", 4) * s))
            speed = float(getattr(p, "speed", 0.0) or 0.0)
            if speed > 0.0:
                tx = p.x - getattr(p, "vx", 0.0) * speed * 0.035
                ty = p.y - getattr(p, "vy", 0.0) * speed * 0.035
                sx0, sy0 = T(tx, ty)
                pygame.draw.line(surface, col,
                                 (int(sx0), int(sy0)), (int(x), int(y)),
                                 max(1, r))
            g = radial_glow_k(col, max(6, r * 3), 0.55)
            surface.blit(g, g.get_rect(center=(int(x), int(y))),
                         special_flags=pygame.BLEND_ADD)
            pygame.draw.circle(surface, col, (int(x), int(y)), r)
            pygame.draw.circle(surface, (255, 255, 255),
                               (int(x), int(y)), max(1, r // 2))
        # ---- Partikel (Explosionen/Glut/Funken) ----
        for pt in getattr(combat, "particles", []):
            life = float(getattr(pt, "life", 0.0) or 0.0)
            ml = float(getattr(pt, "max_life", 0.0) or 0.0)
            if life <= 0.0:
                continue
            k = life / ml if ml > 0.0 else 0.0
            x, y = T(pt.x, pt.y)
            r = max(1, int(getattr(pt, "size", 3) * s * (0.5 + 0.5 * k)))
            c = getattr(pt, "color", (255, 180, 90))
            if not isinstance(c, tuple):
                c = (255, 180, 90)
            fade = tuple(int(v * (0.35 + 0.65 * k)) for v in c[:3])
            pygame.draw.circle(surface, fade, (int(x), int(y)), r)
        # ---- Muendungsfeuer der Kanonen ----
        for mf in getattr(combat, "muzzle_flashes", []):
            try:
                mx, my, ang, t = mf[0], mf[1], mf[2], mf[3]
            except Exception:
                continue
            if t <= 0:
                continue
            x, y = T(mx, my)
            k = max(0.0, min(1.0, t / 0.08))
            L = (12 + 22 * k) * s
            dx, dy = math.cos(ang), math.sin(ang)
            pygame.draw.line(surface, (255, 220, 140), (int(x), int(y)),
                             (int(x + dx * L), int(y + dy * L)),
                             max(1, int(3 * s)))
            pygame.draw.circle(surface, (255, 255, 220),
                               (int(x), int(y)), max(1, int(2.5 * s)))

pygame.init()

# ---------- Anzeige: Landscape-Fenster (Desktop) / Vollbild (Handy) ----------
IS_ANDROID = any(k in os.environ for k in
                 ("ANDROID_ARGUMENT", "ANDROID_PRIVATE", "ANDROID_ENTRYPOINT",
                  "PYDROID3", "PYDROID"))
FORCE_FULLSCREEN = IS_ANDROID or os.environ.get("CS_FULLSCREEN") == "1"

if FORCE_FULLSCREEN:
    try:
        SCREEN = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    except Exception:
        # Bewusst still: Vollbild ist auf manchen Geraeten nicht verfueg-
        # bar (Treiber/Rechte) - das normale Fenster ist der erwartete,
        # harmlose Rueckfall.
        SCREEN = pygame.display.set_mode((960, 540), pygame.RESIZABLE)
else:
    SCREEN = pygame.display.set_mode((960, 540), pygame.RESIZABLE)
pygame.display.set_caption("CORRIDOR SLAYER // LANDSCAPE EDITION")
CLOCK = pygame.time.Clock()
FPS = 60

# ---------- Weltkonstanten (unveraendert -> Gameplay-Balance bleibt) ----------
WORLD_W, WORLD_H = 960.0, 540.0
FORTRESS_POS = (120.0, 270.0)


def combat_render_view(scale, ox, oy):
    """Leave room behind the ship for the full modular engine exhaust.

    The world and its hit targets share this render transform. Simulation
    coordinates and the available world area remain unchanged.
    """
    gutter = 72.0
    fitted = scale * WORLD_W / (WORLD_W + gutter)
    return fitted, ox + gutter * fitted, oy + (scale - fitted) * WORLD_H / 2

# Legacy-only offset for the developer's freely movable debug cannon.
# Normal play uses the per-hull mounts in ship_hardpoints.py.
CANNON_OFFSETS = [(4, -14)]

VERSION = "LANDSCAPE EDITION v8.7"
_BASE = os.path.dirname(os.path.abspath(__file__))
_PREFS_PATH = data_file("ui_prefs.json")

# ---------- Asset-Ordner: erst neben dieser Datei, dann alter Hartpfad ----------
def _folder(name, old_abs):
    p = os.path.join(_BASE, name)
    if os.path.isdir(p):
        return p
    if os.path.isdir(old_abs):
        return old_abs
    return p


# ---------- REFAKTOR SCHRITT 2: FEHLER-LOGGING ----------
# Alle bisher still verschluckten Fehler ("except: pass") landen ab jetzt
# in corridor_slayer.log (Level WARNING, mit Zeitstempel). Das Verhalten
# des Spiels aendert sich NICHT - es laeuft wie vorher weiter, der Fehler
# wird nur noch sichtbar.
_log = logging.getLogger("corridor_slayer")
_log.setLevel(logging.WARNING)
try:
    user_data_dir().mkdir(parents=True, exist_ok=True)
    _log_fh = logging.FileHandler(str(data_file("corridor_slayer.log")),
                                  encoding="utf-8")
    _log_fh.setFormatter(logging.Formatter(
        "%(asctime)s  %(levelname)-7s %(message)s"))
    _log.addHandler(_log_fh)
except Exception:
    # Bewusst still: Ist keine Log-Datei schreibbar (z. B. schreibge-
    # schuetzter Ordner), laeuft das Spiel unveraendert weiter - es fehlt
    # nur die Protokolldatei. Kein anderer Rueckfall moeglich/nuetzlich.
    pass

ENEMY_FOLDER = _folder("enemys", r"C:\Users\bsahi\Desktop\corridorSlayers\DS4\enemys")
ENEMY_SPRITES_FOLDER = os.path.join(_BASE, "enemys_sprites")
BOSS_ART_FOLDER = os.path.join(_BASE, "boss_battle_spritesheets", "bosses")
MODULE_FOLDER = _folder("modules", r"C:\Users\bsahi\Desktop\corridorSlayers\DS4\modules")
KANONEN_FOLDER = _folder("kanonen", r"C:\Users\bsahi\Desktop\corridorSlayers\DS4\kanonen")

enemy_images = {}
module_images = {}
kanonen_images = {}
_enemy_scaled = {}
_module_scaled = {}
_kanonen_scaled = {}


def _scaled(cache, key, img, s):
    """Skaliert ein Image mit s (Viertel-Pixel-Buckets gecacht)."""
    b = max(1, int(round(s * 8)))
    k = (key, b)
    out = cache.get(k)
    if out is None:
        nw = max(2, int(img.get_width() * b / 8))
        nh = max(2, int(img.get_height() * b / 8))
        out = pygame.transform.smoothscale(img, (nw, nh))
        if len(cache) > 60:
            cache.clear()
        cache[k] = out
    return out


# PAKET 8.2/8.8: In-Game-Breite je Gegnertyp (Weltkoordinaten 960x540).
# 8.8: Die neuen Nutzer-Grafiken - Bosse bewusst deutlich groesser;
# unbekannte Typen fallen auf 70 zurueck (alter Standard).
# 8.8a: BOSSE MIT PRAESENZ (Nutzerwunsch) - TARNJAEGER/SCHLACHTSCHIFF/
# EISDRACHE nochmal ~1.6x groesser (150/195/235 statt 96/124/148).
# A2 (Nutzerwunsch "Der Eisdrache sollte auch etwas groesser sein"):
# EISDRACHE 235 -> 300 (~x1.28); Kollisionsradius in pve_system
# (BOSS_HIT_R dragon 60 -> 75) passt mit.
# AUFTRAG DRACHE-GROSS (Nutzer: "mach den Drachen groesser, der wirkt
# wie eine Fliege im Vergleich zum Schiff"): EISDRACHE 300 -> 460.
# Das neue Sprite ist sehr breit (900x366, Seitansicht mit ausgebrei-
# teten Fluegeln) - bei 300 wirkte der Koerper trotz Boss-Status klein
# gegen das Schiff (160 px). 460 px = ~2.9x Schiffsbreite; BOSS_HIT_R
# dragon waechst proportional mit (pve_system: 75 -> 110). BOSS_HOLD_X
# 560 -> 445 (RANGE-FIX in pve_system: Bosse liegen innerhalb der
# Zielrange der Kanonen; Drache spannt dann 162..728 bei Schiff x=120).
ENEMY_IMG_W = {"skitter": 46, "shard": 50, "husk": 62, "wraith": 52,
               "hive": 78, "lancer": 112,
               "stalker": 68, "medusa": 64, "carrier": 110,
               "eye": 66, "crystal": 58,
               "interceptor": 150, "brute": 195, "dragon": 460,
               "astral_centaur": 340, "colossal_armadillo": 350,
               "corrupted_gryphon": 340, "dreadmaw_behemoth": 410,
               "obsidian_mantis": 350, "primordial_serpent": 420,
               "shadow_weave": 350, "spire_walker": 350,
               "void_lurker": 390, "lich_dragon": 430}

# Boss idle sheets are mostly transparent 1024px tiles. These per-archetype
# widths describe the visible alpha bounds after the common-frame crop.
BOSS_VISIBLE_W = {
    "astral_centaur": 145, "colossal_armadillo": 205,
    "corrupted_gryphon": 165, "dreadmaw_behemoth": 225,
    "obsidian_mantis": 150, "primordial_serpent": 165,
    "shadow_weave": 205, "spire_walker": 135,
    "void_lurker": 155, "lich_dragon": 180,
}

# Eight supplied v6 GIF idles have been safely keyed to transparent PNG
# sequences. Their source cadence is 32 frames at 60 ms per frame.
BOSS_GIF_IDLE_TYPES = frozenset({
    "astral_centaur", "colossal_armadillo", "corrupted_gryphon",
    "lich_dragon", "obsidian_mantis", "primordial_serpent",
    "spire_walker", "void_lurker",
})
BOSS_GIF_IDLE_FPS = 1000.0 / 60.0

# These phase strips clearly depict the same boss body in a phase form.
# Other phase2_form files contain a different creature or an ambiguous
# composite, so they remain catalogued but are not rendered as body art.
BOSS_VALID_PHASE2_FORMS = frozenset({
    "astral_centaur", "colossal_armadillo", "corrupted_gryphon",
    "lich_dragon", "void_lurker",
})

# Eigene idle-Sheets aus dem Repository. Diese zehn Bosse hatten Assets,
# aber weder Spawn-Konfiguration noch einen Loader im normalen Spritepfad.
# Die Verzeichnis-/Dateinamen sind hier explizit, einschließlich der beiden
# historischen Schreibweisen im Assetbestand.
BOSS_IDLE_SHEETS = {
    "astral_centaur": ("enemy_astral_centaur", "boss_astral_centaur_idle_8frames_1024x420.png"),
    "colossal_armadillo": ("enemy_colossal_armadillo", "boss_colossal_armadillo_turtle_idle_8frames_1024x420.png"),
    "corrupted_gryphon": ("enemy_corrupted_gryphon", "boss_corrupted_gryphon_idle_8frames_1024x420.png"),
    "dreadmaw_behemoth": ("enemy_dreadmaw_behemoth", "boss_dreadmaw_behemoth_idle_8frames_1024x420.png"),
    "obsidian_mantis": ("enemy_obsidian_mantis", "boss_obsidian_mantis_idle_8frames_1024x420.png"),
    "primordial_serpent": ("enemy_primodial_serpent", "boss_primordial_serpent_idle_8frames_1024x420.png"),
    "shadow_weave": ("enemy_shadow_weave", "boss_shadow_weave_arachnid_idle_8frames_1024x420.png"),
    "spire_walker": ("enemy_spire_walker", "boss_spire_walker_idle_8frames_1024x420.png"),
    "void_lurker": ("enemy_void_lurker", "boss_void_lurker_idle_8frames_1024x420.png"),
    "lich_dragon": ("eney_lich_dragon", "boss_lich_dragon_idle_8frames_1024x420.png"),
}

BOSS_ART_DIRS = {
    "astral_centaur": "astral_centaur",
    "colossal_armadillo": "colossal_armadillo_turtle",
    "corrupted_gryphon": "corrupted_gryphon",
    "dreadmaw_behemoth": "dreadmaw_behemoth",
    "obsidian_mantis": "obsidian_mantis",
    "primordial_serpent": "primordial_serpent",
    "shadow_weave": "shadow_weave_arachnid",
    "spire_walker": "spire_walker",
    "void_lurker": "void_lurker",
    "lich_dragon": "lich_dragon",
}
BOSS_SKILL_BY_ATTACK = {
    "astral_lances": "skill1", "starfall_fan": "skill2",
    "rolling_shells": "skill1", "shell_burst": "skill2",
    "talon_dive": "skill1", "wing_sweep": "skill2",
    "maw_barrage": "skill1", "shock_ring": "skill2",
    "cross_lasers": "skill1", "scissor_shards": "skill2",
    "serpent_wave": "skill1", "coil_orbs": "skill2",
    "web_spiral": "skill1", "void_mines": "skill2",
    "pillar_laser": "skill1", "spire_shards": "skill2",
    "seeking_void": "skill1", "eclipse_burst": "skill2",
}
BOSS_ART_CACHE = {}
BOSS_ART_NORMALIZED_CACHE = {}

# ============================================================
# AUFTRAG DRACHE-ANIMATIONEN (IDLE + ANGRIFF): Echte Frame-
# Animationen aus PNGs.
# Pfad-Konvention GENAU WIE IM REPO VORLIEGEND (nicht veraendern):
#   enemys/enemy_<typ>/<zustand>/enemy_<typ>_<zustand>_<nr>.png (Nr ab 0)
#   -> Idle:    enemys/enemy_dragon/idle/enemy_dragon_idle_0..7.png
#   -> Angriff: enemys/enemy_dragon/attack/enemy_dragon_attack_0..7.png
# Existiert eine Sequenz (mind. 2 Frames), uebernimmt sie die komplette
# Optik des Typs im jeweiligen Zustand - das statische enemy_<typ>.png
# und alle Zustands-Varianten (Maul zu/offen) bleiben Rueckfall.
# SKALIERUNG (AUFTRAG ATTACK2, Nutzer: "Du musst bei beiden Angriffen
# dafuer sorgen, dass die Groesse des Drachens gleich bleibt. Der Drache
# darf nicht kleiner werden beim Angreifen."):
# Idle laeuft auf die ENEMY_IMG_W-Breite (Drache 460) - wie bisher.
# ALLE anderen Zustaende (attack, attack2, hurt, ...) werden ueber die
# SICHTBARE Inhaltshoehe angeglichen: gemessen wird die hoechste opaque
# Pixel-Box ueber alle Frames des Zustands (get_bounding_rect), und
# genau diese Drachen-Hoehe wird auf die Idle-Drachen-Hoehe skaliert.
# Vorher wurde die CANVAS-Hoehe angeglichen - ein Sheet mit viel
# transparentem Rand (wie attack2) liess den Drachen damit schrumpfen.
# Jetzt ist die sichtbare Drachengroesse in Idle = Angriff = 2. Angriff
# = Hurt identisch, egal wie gross die Sheets/Canvases geliefert werden.
# Das wirkt GENERISCH: gleich aufgebaute Ordner fuer andere Typen,
# Zustaende (auch attack3 fuer den EISSPIESS) animieren automatisch
# mit - ohne weitere Code-Aenderung.
ANIM_FPS = 8.0            # Animationstempo (Frames pro Sekunde)
_enemy_anim_cache = {}


def _anim_content_h(frames):
    """AUFTRAG ATTACK2: sichtbare Inhaltshoehe eines Animations-Zustands
    = hoechste Bounding-Box opaker Pixel ueber alle Frames. Alpha-
    Schwelle 12 ignoriert Rausch-Pixel; gemessen wird der DRACHE, nicht
    die Leinwand (Canvas) - genau dagegen hat der Nutzer gekaempft."""
    best = 0
    for f in frames or ():
        try:
            r = f.get_bounding_rect(min_alpha=12)
        except TypeError:          # aelteres pygame ohne kw-Arg
            r = f.get_bounding_rect()
        best = max(best, int(r.height))
    return best


_enemy_sprite_meta_cache = {}


def _enemy_sprite_meta(enemy_type):
    if enemy_type not in _enemy_sprite_meta_cache:
        path = os.path.join(ENEMY_SPRITES_FOLDER, enemy_type,
                            f"enemy_{enemy_type}.json")
        try:
            with open(path, "r", encoding="utf-8") as stream:
                _enemy_sprite_meta_cache[enemy_type] = json.load(stream)
        except (OSError, ValueError, TypeError):
            _enemy_sprite_meta_cache[enemy_type] = None
    return _enemy_sprite_meta_cache[enemy_type]


def _load_enemy_sprite_sheet(enemy_type, state):
    """Load metadata-authored 8x4 enemy atlases and 8x3 state strips."""
    folder = os.path.join(ENEMY_SPRITES_FOLDER, enemy_type)
    meta = _enemy_sprite_meta(enemy_type)
    if meta:
        source_state = "hit" if state == "hurt" else state
        anim = meta.get("animations", {}).get(source_state)
        sheet_meta = meta.get("sheet", {})
        if not anim:
            return []
        path = os.path.join(folder, sheet_meta.get("file", ""))
        try:
            sheet = pygame.image.load(path).convert_alpha()
            cell = int(sheet_meta.get("cell", 0))
            columns = int(sheet_meta.get("columns", 0))
            row = int(anim.get("row", -1))
            count = int(anim.get("frames", 0))
            if (cell <= 0 or columns <= 0 or row < 0 or count < 2
                    or row >= int(sheet_meta.get("rows", 0))
                    or sheet.get_width() != columns * cell
                    or sheet.get_height() < (row + 1) * cell):
                return []
            frames = [sheet.subsurface((i * cell, row * cell, cell, cell)).copy()
                      for i in range(min(count, columns))]
            anchor = meta.get("anchor", {}).get("center_in_cell")
            if isinstance(anchor, (list, tuple)) and len(anchor) == 2:
                frames = _align_enemy_frames(frames, anchor)
            return frames
        except (OSError, pygame.error, ValueError):
            return []

    if enemy_type in ("skitter", "stalker", "wraith"):
        path = os.path.join(folder, f"{enemy_type}_{state}.png")
        try:
            sheet = pygame.image.load(path).convert_alpha()
            cell = 512
            columns = sheet.get_width() // cell
            rows = sheet.get_height() // cell
            if columns != 8 or rows < 1 or sheet.get_width() % cell \
                    or sheet.get_height() % cell:
                return []
            return [sheet.subsurface((col * cell, row * cell, cell, cell)).copy()
                    for row in range(rows) for col in range(columns)]
        except (OSError, pygame.error):
            return []
    return []


def _align_enemy_frames(frames, anchor):
    """Place metadata's authored pivot at the cell center in every frame."""
    if not frames:
        return frames
    ax, ay = map(float, anchor)
    cell_w, cell_h = frames[0].get_size()
    dx = int(round(cell_w / 2.0 - ax))
    dy = int(round(cell_h / 2.0 - ay))
    if dx == 0 and dy == 0:
        return frames
    aligned = []
    for frame in frames:
        canvas = pygame.Surface(frame.get_size(), pygame.SRCALPHA)
        canvas.blit(frame, (dx, dy))
        aligned.append(canvas)
    return aligned


def _enemy_anim_fps(enemy_type, state):
    if enemy_type in normal_art.PROFILES and enemy_type != "interceptor":
        return (16. / normal_art.PROFILES[enemy_type].duration if state == "attack"
                else 8. / normal_art.HURT_SECONDS if state == "hurt"
                else 16. / normal_art.DEATH_SECONDS if state == "death"
                else 16. if state == "move" else 8.)
    resolved = resolve_clip(enemy_type, state)
    if resolved:
        return resolved[1].fps
    if state == "idle" and enemy_type in BOSS_GIF_IDLE_TYPES:
        return BOSS_GIF_IDLE_FPS
    meta = _enemy_sprite_meta(enemy_type)
    source_state = "hit" if state == "hurt" else state
    if meta:
        try:
            return max(1.0, float(meta["animations"][source_state]["fps"]))
        except (KeyError, TypeError, ValueError):
            return ANIM_FPS
    if enemy_type in ("skitter", "stalker", "wraith"):
        return 12.5
    return ANIM_FPS


def _load_boss_art_frames(boss_type, asset_name):
    """Split an 8-frame black-backed strip and key its black pixels to alpha."""
    folder = BOSS_ART_DIRS.get(boss_type)
    if not folder:
        return []
    cache_key = (boss_type, asset_name)
    if cache_key in BOSS_ART_CACHE:
        return BOSS_ART_CACHE[cache_key]
    # The archived Astral hit strip has a numeric suffix in the project.
    filename = {("astral_centaur", "damage_taken"): "damage_taken2"}.get(
        (boss_type, asset_name), asset_name)
    path = os.path.join(BOSS_ART_FOLDER, folder, f"{filename}.png")
    frames = []
    try:
        from PIL import Image
        with Image.open(path) as source:
            rgba = source.convert("RGBA")
            if rgba.width % 8 or rgba.height < 1:
                raise ValueError(f"Unexpected boss strip size {rgba.size}")
            cell_w = rgba.width // 8
            for index in range(8):
                tile = rgba.crop((index * cell_w, 0,
                                  (index + 1) * cell_w, rgba.height))
                pixels = np.array(tile, dtype=np.uint8, copy=True)
                # RGB assets use pure/near black as the canvas. Remove that
                # canvas while preserving antialiased colored edges and glow.
                black = pixels[:, :, :3].max(axis=2) <= 8
                pixels[black, 3] = 0
                frames.append(pygame.image.frombuffer(
                    pixels.tobytes(), tile.size, "RGBA").copy())
        frames = _crop_frames_shared_alpha_bounds(frames)
    except (ImportError, OSError, ValueError, pygame.error) as exc:
        _log.warning("Boss art failed to load (%s): %s", path, exc)
        frames = []
    BOSS_ART_CACHE[cache_key] = frames
    return frames


def load_enemy_anim(enemy_type, state="idle"):
    """Laedt die Animation eines Gegnertyps fuer einen Zustand
    (einmalig, gecacht). Liefert eine Liste VORSKALIERTER Frames oder
    eine LEERE Liste, wenn keine/weniger als 2 Frames im Ordner liegen
    - dann greift alles unveraendert auf das statische Sprite zurueck.
    Fremd-Zustaende (attack, attack2, hurt, ...) werden auf DIESELBE
    SICHTBARE Hoehe wie Idle gebracht -> der Drache bleibt in jedem
    Zustand gleich gross, kein Schrumpfen beim Angriff."""
    # Interceptor is also a campaign boss. Its boss artwork stays on the
    # existing route; normal combat explicitly selects the new atlas.
    if enemy_type in normal_art.PROFILES and enemy_type != "interceptor":
        return list(normal_art.clip(enemy_type, state)) if state in (
            "idle", "move", "attack", "hurt", "death") else []
    cache_key = (enemy_type, state)
    if cache_key in _enemy_anim_cache:
        return _enemy_anim_cache[cache_key]
    frames = []
    resolved = resolve_clip(enemy_type, state)
    if resolved:
        frames = _load_new_enemy_clip(enemy_type, state)
    if not frames:
        frames = _load_enemy_sprite_sheet(enemy_type, state)
    if not frames:
        frames = []
        anim_dirs = [os.path.join(ENEMY_FOLDER, f"enemy_{enemy_type}", state)]
        if enemy_type == "dragon":
            anim_dirs.insert(0, os.path.join(
                BOSS_ART_FOLDER, "enemy_dragon", state))
        for anim_ordner in anim_dirs:
            idx = 0
            numbered = []
            while idx <= 64:      # hard bound guards malformed folders
                path = os.path.join(
                    anim_ordner, f"enemy_{enemy_type}_{state}_{idx}.png")
                if not os.path.exists(path):
                    break
                try:
                    numbered.append(pygame.image.load(path).convert_alpha())
                except (OSError, pygame.error):
                    break
                idx += 1
            if len(numbered) >= 2:
                frames = numbered
                break
    if len(frames) < 2:
        # AUFTRAG DRACHEN-HURT: Keine (oder < 2) nummerierte Frames?
        # Dann Spritesheet suchen und die Sequenz automatisch
        # herausfiltern (Spalten-Luecken oder gleichmaessige Teilung).
        frames = _load_anim_sheet(enemy_type, state)
    if len(frames) >= 2:
        w0, h0 = frames[0].get_size()
        if state == "idle":
            # Boss sheets: target width is the visible crop, not the source
            # canvas width. Other enemy types retain their prior target.
            target_w = (BOSS_VISIBLE_W.get(enemy_type, ENEMY_IMG_W.get(enemy_type, 70))
                        if enemy_type in BOSS_IDLE_SHEETS
                        else ENEMY_IMG_W.get(enemy_type, 70))
            target_h = max(1, int(h0 * (target_w / max(1, w0))))
        else:
            # AUFTRAG ATTACK2: Angriff & Co. ueber die SICHTBARE
            # Inhaltshoehe angleichen. Vorher wurde die Canvas-Hoehe
            # an Idle angepasst - Sheets mit transparentem Rand haben
            # den Drachen damit kleiner gezeichnet. Jetzt gilt: hoechste
            # sichtbare Drachen-Box des Zustands == hoechste sichtbare
            # Idle-Drachen-Box -> exakt gleich gross in jedem Zustand.
            ref = load_enemy_anim(enemy_type, "idle")
            ref_h = _anim_content_h(ref) if ref else 0
            own_h = _anim_content_h(frames)
            if ref_h > 4 and own_h > 4:
                k = ref_h / float(own_h)
                target_w = max(2, int(round(w0 * k)))
                target_h = max(2, int(round(h0 * k)))
            elif ref:
                # Fallback (keine messbare Content-Box): Canvas-Hoehe
                # wie bisher.
                target_h = ref[0].get_height()
                target_w = max(2, int(w0 * (target_h / max(1, h0))))
            else:
                target_w = ENEMY_IMG_W.get(enemy_type, 70)
                target_h = max(1, int(h0 * (target_w / max(1, w0))))
        frames = [pygame.transform.smoothscale(f, (target_w, target_h))
                  for f in frames]
    else:
        frames = []
    _enemy_anim_cache[cache_key] = frames
    return frames


_new_enemy_clip_cache = OrderedDict()
_NEW_ENEMY_CLIP_CACHE_LIMIT = 48
_new_enemy_animation_issues = {}


def _extract_enemy_matte(surface, kind):
    """Separate the matte in specific exported sheets without erasing dark limbs.

    Work on a small mask; keep the source RGB and alpha in the final frame.
    Return None if the optional image processing library is unavailable.
    """
    try:
        import cv2
        import numpy as np
        w, h = surface.get_size()
        rgba = np.frombuffer(pygame.image.tobytes(surface, "RGBA"), np.uint8).reshape(h, w, 4)
        if kind == "dreadmaw_phase2":
            # The phase-two strike changes silhouette substantially. A fixed
            # polygon cuts off raised limbs and the tail in the action cells.
            rgb = rgba[:, :, :3].astype(np.float32)
            border = np.concatenate((rgb[:3].reshape(-1, 3), rgb[-3:].reshape(-1, 3),
                                     rgb[:, :3].reshape(-1, 3), rgb[:, -3:].reshape(-1, 3)))
            background = np.median(border, axis=0)
            mask = (np.max(np.abs(rgb - background), axis=2) > 20).astype(np.uint8) * 255
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            filled = np.zeros_like(mask)
            for contour in contours:
                if cv2.contourArea(contour) > 100:
                    cv2.drawContours(filled, [contour], -1, 255, -1)
            result = surface.copy()
            alpha = pygame.surfarray.pixels_alpha(result)
            alpha[:] = np.minimum(alpha, filled.T)
            del alpha
            return result
        sw, sh = min(w, 112), min(h, 112)
        rgb = cv2.resize(rgba[:, :, :3], (sw, sh), interpolation=cv2.INTER_AREA)
        if kind == "dreadmaw":
            mask = np.full((sh, sw), cv2.GC_BGD, np.uint8)
            outline = [(0.04,.42),(.18,.22),(.40,.16),(.60,.05),(.83,.20),
                       (.96,.43),(.98,.89),(.80,.95),(.58,.93),(.34,.95),(.05,.91)]
            points = np.array([(int(x*sw), int(y*sh)) for x,y in outline], np.int32)
            cv2.fillPoly(mask, [points], cv2.GC_PR_FGD)
            for x,y,rx,ry in ((.53,.48,.15,.15),(.26,.46,.07,.07)):
                cv2.ellipse(mask, (int(x*sw), int(y*sh)),
                            (int(rx*sw), int(ry*sh)), 0, 0, 360, cv2.GC_FGD, -1)
        else:
            border = np.concatenate((rgb[:2].reshape(-1,3), rgb[-2:].reshape(-1,3),
                                     rgb[:,:2].reshape(-1,3), rgb[:,-2:].reshape(-1,3)))
            bg = np.median(border, axis=0)
            diff = np.max(abs(rgb.astype(np.float32)-bg), axis=2)
            mask = np.where(diff > 32, cv2.GC_PR_FGD, cv2.GC_PR_BGD).astype(np.uint8)
            sure = cv2.erode((diff > 70).astype(np.uint8), np.ones((3,3), np.uint8)) > 0
            mask[sure] = cv2.GC_FGD
            mask[:2] = mask[-2:] = cv2.GC_BGD
            mask[:,:2] = mask[:,-2:] = cv2.GC_BGD
        cv2.grabCut(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), mask, None,
                    np.zeros((1,65), np.float64), np.zeros((1,65), np.float64),
                    2, cv2.GC_INIT_WITH_MASK)
        fg = ((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)).astype(np.uint8)*255
        alpha = cv2.resize(fg, (w,h), interpolation=cv2.INTER_LINEAR)
        result = surface.copy()
        view = pygame.surfarray.pixels_alpha(result)
        view[:] = np.minimum(view, alpha.T)
        del view
        return result
    except Exception as exc:
        _log.debug("Enemy matte extraction unavailable: %s", exc)
        return None


def _load_new_enemy_clip(enemy_type, state):
    """Load a declared grid from the four complete new enemy sets.

    Grid dimensions come from the set manifest; no contour-count or spacing
    heuristic is used.  RGB/matted sheets are rejected rather than displayed
    with a rectangular background.
    """
    resolved = resolve_clip(enemy_type, state)
    if not resolved:
        return []
    config, spec, _resolved_name = resolved
    cache_key = (enemy_type, spec.file)
    if cache_key in _new_enemy_clip_cache:
        _new_enemy_clip_cache.move_to_end(cache_key)
        return _new_enemy_clip_cache[cache_key]
    root = os.path.join(_BASE, "new_enemy_asstes", config["folder"])
    path = os.path.join(root, spec.file)
    frames = []
    try:
        from PIL import Image
        with Image.open(path) as source:
            if source.mode not in ("RGBA", "LA", "P") and spec.background != "black_matte":
                raise ValueError("animation sheet has no alpha channel")
            sheet = source.convert("RGBA")
            if spec.background == "black_matte":
                import numpy as np
                # The Ice Dragon hit export has a black RGB matte. Preserve
                # its colored glow in the runtime copy and feather black noise.
                rgba = np.array(sheet)
                brightness = rgba[:, :, :3].max(axis=2).astype(np.float32)
                rgba[:, :, 3] = (np.clip((brightness - 5.) / 13., 0., 1.) * 255).astype(np.uint8)
                sheet = Image.fromarray(rgba, "RGBA")
            if (sheet.width < spec.columns or sheet.height < spec.rows):
                raise ValueError("animation sheet is smaller than its declared grid")
            cell_w = math.ceil(sheet.width / spec.columns)
            cell_h = math.ceil(sheet.height / spec.rows)
            for row in range(spec.rows):
                top = round(row * sheet.height / spec.rows)
                bottom = round((row + 1) * sheet.height / spec.rows)
                for col in range(spec.columns):
                    left = round(col * sheet.width / spec.columns)
                    right = round((col + 1) * sheet.width / spec.columns)
                    frame = sheet.crop((left, top, right, bottom))
                    if not frame.getchannel("A").getbbox():
                        continue
                    surface = pygame.image.frombuffer(
                        frame.tobytes(), frame.size, "RGBA").copy()
                    # Grids often have dimensions that do not divide evenly.
                    # Pad each crop into one equal cell canvas before the
                    # shared-alpha crop, preserving the authored top-left.
                    if surface.get_size() != (cell_w, cell_h):
                        padded = pygame.Surface((cell_w, cell_h),
                                                pygame.SRCALPHA)
                        padded.blit(surface, (0, 0))
                        surface = padded
                    source_alpha = None
                    if (enemy_type == "astral_centaur" and spec.file in
                            {"ranged_attack.png", "charge_attack.png", "recovery.png"}):
                        # Background cleanup must preserve transparent pixels.
                        source_alpha = pygame.surfarray.array_alpha(surface)
                    corners = ((0, 0), (surface.get_width() - 1, 0),
                               (0, surface.get_height() - 1),
                               (surface.get_width() - 1,
                                surface.get_height() - 1))
                    matte_kind = ("dreadmaw_phase2" if enemy_type == "dreadmaw_behemoth"
                                    and spec.file == "phase2_attack.png"
                                    else "dreadmaw" if enemy_type == "dreadmaw_behemoth"
                                  and spec.file in {"heavy_walk.png", "phase2_attack.png",
                                                    "ground_attack.png", "roar.png",
                                                    "bite_attack.png", "claw_attack.png"}
                                  else "gryphon" if enemy_type == "corrupted_gryphon"
                                  and spec.file == "fly.png" else None)
                    extracted = _extract_enemy_matte(surface, matte_kind) if matte_kind else None
                    if extracted is not None:
                        surface = extracted
                    elif any(surface.get_at(point).a > 24 for point in corners):
                        content, has_matte, matte_color = _content_mask(surface)
                        if has_matte and matte_color is not None:
                            cleaned = _cleaned_surface(surface, content, True,
                                                       matte_color)
                        else:
                            edge_colors = [surface.get_at(point)[:3]
                                           for point in corners]
                            matte_color = tuple(
                                (round(sum(c[i] for c in edge_colors)
                                       / len(edge_colors)) // 16) * 16
                                for i in range(3))
                            cleaned = _bg_clean_cv2(surface, matte_color)
                        if cleaned is None:
                            raise ValueError("non-transparent canvas could not be separated")
                        surface = cleaned
                    if source_alpha is not None:
                        import numpy as np
                        alpha = pygame.surfarray.pixels_alpha(surface)
                        alpha[:] = np.minimum(alpha, source_alpha)
                        if spec.file in {"ranged_attack.png", "charge_attack.png"}:
                            # Remove the neutral dark matte behind the
                            # forward spell, preserving the colored body.
                            rgb = pygame.surfarray.array3d(surface).astype(np.int16)
                            limit = int(surface.get_width() * .48)
                            patch = rgb[:limit]
                            darkest = patch.max(axis=2)
                            neutral = darkest - patch.min(axis=2) < 14
                            fade = np.clip((darkest - 20) / 25.0, 0, 1)
                            alpha[:limit][neutral] = (
                                alpha[:limit][neutral] * fade[neutral]).astype(np.uint8)
                        del alpha
                    if surface.get_bounding_rect(min_alpha=8).size != (0, 0):
                        frames.append(surface)
        if len(frames) < 2:
            raise ValueError("declared grid contains fewer than two usable frames")
        frames = _crop_frames_shared_alpha_bounds(frames)
        if state == "idle":
            target_w = max(2, int(BOSS_VISIBLE_W.get(
                enemy_type, ENEMY_IMG_W.get(enemy_type, 70))))
            scale = target_w / max(1, frames[0].get_width())
            frames = [pygame.transform.smoothscale(
                frame, (target_w, max(2, int(round(frame.get_height() * scale)))))
                      for frame in frames]
        else:
            # Match every pose to the idle body's visible height and keep a
            # common bottom-center pivot. This prevents pose-specific canvas
            # crops from making the boss jump or change apparent scale.
            reference = _load_new_enemy_clip(enemy_type, "idle")
            ref_w = reference[0].get_width() if reference else frames[0].get_width()
            ref_h = _anim_content_h(reference) if reference else 0
            own_h = _anim_content_h(frames)
            scale = (ref_h / float(own_h) if ref_h > 4 and own_h > 4
                     else ref_w / float(max(1, frames[0].get_width())))
            scaled = [pygame.transform.smoothscale(
                frame, (max(2, int(round(frame.get_width() * scale))),
                        max(2, int(round(frame.get_height() * scale)))))
                      for frame in frames]
            target_w = max(ref_w, *(frame.get_width() for frame in scaled))
            target_h = max((reference[0].get_height() if reference else 0),
                           *(frame.get_height() for frame in scaled))
            aligned = []
            anchor_x, anchor_y = config.get("anchor", (0.5, 0.8))
            for frame in scaled:
                canvas = pygame.Surface((target_w, target_h), pygame.SRCALPHA)
                canvas.blit(frame, (round(target_w * anchor_x
                                          - frame.get_width() * anchor_x),
                                    round(target_h * anchor_y
                                          - frame.get_height() * anchor_y)))
                aligned.append(canvas)
            frames = aligned
    except (ImportError, OSError, ValueError, pygame.error) as exc:
        _log.debug("New enemy animation unavailable (%s): %s", path, exc)
        _new_enemy_animation_issues[cache_key] = str(exc)
        frames = []
    _new_enemy_clip_cache[cache_key] = frames
    while len(_new_enemy_clip_cache) > _NEW_ENEMY_CLIP_CACHE_LIMIT:
        _new_enemy_clip_cache.popitem(last=False)
    return frames


def _enemy_anim_idx(enemy_type, state="idle"):
    """Aktuelle Frame-Nummer nach der globalen Spiel-Uhr. Alle Gegner
    desselben Typs laufen dadurch synchron und loopen endlos."""
    frames = load_enemy_anim(enemy_type, state)
    if not frames:
        return 0
    return int((pygame.time.get_ticks() / 1000.0)
               * _enemy_anim_fps(enemy_type, state)) % len(frames)


def _state_anim_idx(enemy, n_frames, *, loop, fps=ANIM_FPS):
    """Select a frame from combat-owned time, never from the global clock."""
    if n_frames <= 1:
        return 0
    clock_name = "boss_anim_elapsed" if getattr(enemy, "is_boss", False) \
        else "anim_elapsed"
    elapsed = max(0.0, float(getattr(enemy, clock_name, 0.0)))
    idx = int(elapsed * float(fps))
    return idx % n_frames if loop else min(n_frames - 1, idx)


def _phase2_boss_animation_frames(enemy):
    """Resolve only second-form body sheets, including during special actions."""
    kind = enemy.enemy_type
    states = NEW_ENEMY_ANIMATIONS.get(kind, {}).get("states", {})
    lifecycle = getattr(enemy, "boss_phase_state", "combat")
    state = getattr(enemy, "boss_anim_state", "idle")
    names = []
    if lifecycle == "transforming":
        names.append("phase2_transform")
    elif lifecycle in ("dying", "dead"):
        names.append("phase2_death")
    else:
        from boss_attack_sequences import current_sequence, visual_clip
        sequence = current_sequence(enemy)
        special = getattr(enemy, "dreadmaw_state", None)
        if kind == "dreadmaw_behemoth" and special and special.action:
            import dreadmaw_mechanics as dreadmaw
            names.append(dreadmaw.visual_clip(special, 2))
        elif sequence:
            names.append(visual_clip(sequence, getattr(enemy, "boss_sequence_elapsed", 0.)))
        elif kind == "spire_walker":
            names.append({"charging": "phase2_beam_charge", "firing": "phase2_beam_attack",
                          "recovery": "phase2_beam_recovery"}.get(
                              getattr(enemy, "spire_state", "rest"), ""))
        if state == "hurt" and not any(names):
            names.append("phase2_hurt")
        if (not sequence and state in ("idle", "hurt")
                and all(name in ("", "phase2_hurt") for name in names)):
            velocity = visual_horizontal_velocity(enemy)
            if abs(velocity) > 4:
                if abs(velocity) > max(1., getattr(enemy, "speed", 1.)) * 1.15:
                    names.append("phase2_sprint")
                names.extend(("phase2_walk", "phase2_move", "phase2_fly"))
        if not sequence and not any(names) and state in ("anticipation", "attack", "recovery"):
            key = getattr(enemy, "boss_attack_key", "")
            if key:
                resolved = resolve_clip(kind, state, key, phase=2)
                if resolved and resolved[2] != "phase2_idle":
                    names.append(resolved[2])
            else:
                names.append({"anticipation": "phase2_anticipation", "attack": "phase2_attack",
                              "recovery": "phase2_recovery"}[state])
    # A missing action sheet keeps the transformed body visible. Never borrow
    # a phase-one body, even if an old sequence names one explicitly.
    names.append("phase2_idle")
    for name in names:
        spec = states.get(name)
        if spec and spec.phase == 2:
            frames = _load_new_enemy_clip(kind, name)
            if frames:
                return name, frames, spec.fps, spec.loop
    return "", [], 1., False


def _boss_animation_frames(enemy, visual_type):
    """Select phase/skill art from the live combat state, with honest fallbacks."""
    if (pve_sys.phase_config(enemy) and
            (getattr(enemy, "boss_phase", 1) == 2 or
             getattr(enemy, "boss_phase_state", "combat") == "transforming")):
        return _phase2_boss_animation_frames(enemy)
    if getattr(enemy, "boss_phase_state", "combat") == "dying":
        states = NEW_ENEMY_ANIMATIONS.get(enemy.enemy_type, {}).get("states", {})
        if "death" in states:
            frames = _load_new_enemy_clip(enemy.enemy_type, "death")
            if frames:
                return "death", frames, states["death"].fps, False
        if "idle" in states:
            frames = _load_new_enemy_clip(enemy.enemy_type, "idle")
            if frames:
                return "idle", frames, states["idle"].fps, True
        return "idle", load_enemy_anim(visual_type, "idle"), _enemy_anim_fps(visual_type, "idle"), True
    ms = getattr(enemy, "mantis_state", None)
    if ms and ms.stage in ("prepare", "hold", "recovery"):
        clip = {"prepare": "counter_prepare", "hold": "counter_idle",
                "recovery": "recovery"}[ms.stage]
        spec = NEW_ENEMY_ANIMATIONS["obsidian_mantis"]["states"][clip]
        return clip, _load_new_enemy_clip("obsidian_mantis", clip), spec.fps, ms.stage == "hold"
    special = getattr(enemy, "dreadmaw_state", None)
    if (getattr(enemy, "enemy_type", "") == "dreadmaw_behemoth" and special
            and special.action and getattr(enemy, "boss_phase_state", "combat") == "combat"):
        import dreadmaw_mechanics as dreadmaw
        clip = dreadmaw.visual_clip(special, enemy.boss_phase)
        spec = NEW_ENEMY_ANIMATIONS[enemy.enemy_type]["states"].get(clip)
        frames = _load_new_enemy_clip(enemy.enemy_type, clip) if spec else []
        if frames:
            return clip, frames, spec.fps, special.stage == "active"
    from boss_attack_sequences import current_sequence, sequence_asset, visual_clip
    sequence = current_sequence(enemy)
    if sequence and getattr(enemy, "boss_phase_state", "combat") == "combat":
        asset = sequence_asset(enemy)
        clip = visual_clip(sequence, getattr(enemy, "boss_sequence_elapsed", 0.))
        frames = (_load_new_enemy_clip(asset, clip)
                  if clip in NEW_ENEMY_ANIMATIONS.get(asset, {}).get("states", {}) else [])
        if frames:
            spec = NEW_ENEMY_ANIMATIONS[asset]["states"][clip]
            return clip, frames, spec.fps, False
    if getattr(enemy, "boss_phase_state", "combat") == "dying":
        states = NEW_ENEMY_ANIMATIONS.get(enemy.enemy_type, {}).get("states", {})
        clip = ("phase2_idle" if ms and enemy.boss_phase == 2 else
                "phase2_death" if getattr(enemy, "boss_phase", 1) == 2 and "phase2_death" in states else "death")
        if clip in states:
            frames = _load_new_enemy_clip(enemy.enemy_type, clip)
            if frames:
                return clip, frames, states[clip].fps, False
    if (enemy.enemy_type == "spire_walker" and hasattr(enemy, "spire_state") and
            getattr(enemy, "boss_phase_state", "combat") == "combat"):
        spire_state = getattr(enemy, "spire_state", "rest")
        state = {"charging": "beam_charge", "firing": "beam_attack",
                 "stomp_telegraph": "heavy_stomp", "recovery": "recovery"}.get(spire_state)
        if getattr(enemy, "spire_power_failure_t", 0.) > 0 and spire_state == "rest":
            state = "power_failure"
        elif spire_state == "rest" and getattr(enemy, "spire_module_reaction_t", 0.) > 0:
            state = "generator_damage_reaction"
        elif (spire_state == "rest" and getattr(enemy, "boss_modules", ())
              and not pve_sys.spire_generator_count(enemy)):
            state = "phase2_idle" if enemy.boss_phase == 2 else "weakened_idle"
        elif spire_state == "charging" and enemy.boss_phase == 1:
            progress = 1. - enemy.spire_timer / max(.001, pve_sys.SPIRE_WALKER_COMBAT["charge_seconds"])
            if progress < .2:
                state = "siege_deploy"
        elif spire_state == "recovery" and getattr(enemy, "active_attack", None):
            progress = 1. - enemy.spire_timer / max(.001, pve_sys.SPIRE_WALKER_COMBAT["weapon_recovery_seconds"])
            state = "siege_release" if progress >= .75 else "beam_recovery"
        if state:
            frames = _load_new_enemy_clip("spire_walker", state)
            if frames:
                spec = NEW_ENEMY_ANIMATIONS["spire_walker"]["states"][state]
                return state, frames, spec.fps, spec.loop
    state = getattr(enemy, "boss_anim_state", "idle")
    asset_type = visual_type if visual_type in BOSS_ART_DIRS else enemy.enemy_type

    if asset_type in NEW_ENEMY_ANIMATIONS:
        phase = 1
        arm_state = getattr(enemy, "armadillo_state", "")
        if getattr(enemy, "enraged", False) and state == "idle":
            state = "phase2_idle"
        elif state == "anticipation":
            state = "anticipation"
        elif state == "recovery":
            state = "recovery"
        elif state == "hurt":
            state = "hurt"
        elif state == "death":
            state = "death"
        elif state == "attack":
            state = "attack"
        elif state == "impact":
            # The combat clock's post-release window is not a new impact
            # animation. Hold the action pose instead of flashing back to idle.
            state = "attack"
        if (asset_type == "colossal_armadillo" and state == "idle"
                and arm_state == "guarded" and phase == 1):
            elapsed = (pve_sys.ARMADILLO_COMBAT["closed_duration"]
                       - getattr(enemy, "armadillo_timer", 0.0))
            close = NEW_ENEMY_ANIMATIONS[asset_type]["states"]["armor_close"]
            state = "armor_close" if elapsed < close.columns * close.rows / close.fps else "armored_idle"
        if (asset_type == "colossal_armadillo" and state in ("attack", "idle")
                and arm_state == "rolling"):
            state = "rolling"
            phase = 1  # no authored phase-2 roll sheet exists
        elif phase == 2 and state == "death" and "phase2_death" in \
                NEW_ENEMY_ANIMATIONS[asset_type]["states"]:
            state = "phase2_death"
        resolved = resolve_clip(asset_type, state,
                                getattr(enemy, "boss_attack_key", ""),
                                phase=phase)
        if resolved:
            config, spec, resolved_name = resolved
            frames = _load_new_enemy_clip(asset_type, resolved_name)
            if frames:
                return resolved_name, frames, spec.fps, spec.loop

    # This authored section of the Armadillo skill sheet shows the body
    # curled into its shell. Use those real poses during the moving roll;
    # never simulate rolling by rotating or scaling the idle creature.
    if (asset_type == "colossal_armadillo"
            and getattr(enemy, "armadillo_state", "") == "rolling"):
        cache_key = (asset_type, "armadillo_roll")
        frames = BOSS_ART_NORMALIZED_CACHE.get(cache_key)
        if frames is None:
            sheet_frames = _load_boss_art_frames(asset_type, "skill2")
            idle_frames = load_enemy_anim(asset_type, "idle")
            if len(sheet_frames) >= 6:
                # Cells 3–5 in the authored sheet are pixel-identical. Use
                # one real curled-shell pose as a moving body sprite instead
                # of cycling duplicate frames, and match the idle silhouette
                # width so the attack does not visibly shrink the boss.
                raw = sheet_frames[3]
                target_w = (idle_frames[0].get_width() if idle_frames
                            else BOSS_VISIBLE_W.get(asset_type, raw.get_width()))
                target_h = max(1, int(round(raw.get_height()
                                            * target_w / raw.get_width())))
                frames = [pygame.transform.smoothscale(raw, (target_w, target_h))]
                BOSS_ART_NORMALIZED_CACHE[cache_key] = frames
        if frames:
            return "armadillo_roll", frames, 1.0, False

    # damage_taken strips contain prominent impact art and, for some bosses,
    # unrelated bodies. Until a dedicated hurt sequence/FX anchor is authored,
    # keep the correct boss body and let the existing combat hit flash show hurt.
    if (getattr(enemy, "enraged", False) and state == "idle"
            and asset_type in BOSS_VALID_PHASE2_FORMS):
        frames = _load_boss_art_frames(asset_type, "phase2_form")
        if frames:
            return "phase2_form", frames, 8.0, True

    # `skill1.png` and `skill2.png` are authored ability illustrations, not
    # clean body-animation strips: their cells include attack effects and, in
    # some sets, different poses/figures.  Rendering those cells as the boss
    # replaces its body with unrelated artwork.  Keep the live combat state
    # and telegraph/projectile FX, and only use body frames from explicit
    # state sequences below.  The skill sheets remain available for a future
    # ability-FX integration with per-asset anchors and timing metadata.

    candidates = []
    attack_key = getattr(enemy, "boss_attack_key", "")
    if state != "idle" and attack_key:
        candidates.append(f"{state}_{attack_key}")
    candidates.append(state)
    for candidate in candidates:
        frames = load_enemy_anim(visual_type, candidate)
        if frames:
            return candidate, frames, _enemy_anim_fps(visual_type, candidate), \
                candidate in ("idle", "move")
    if visual_type in ("interceptor", "brute") and state in (
            "anticipation", "impact", "recovery"):
        frames = load_enemy_anim(visual_type, "attack")
        if len(frames) == 8:
            return "attack", frames, _enemy_anim_fps(visual_type, "attack"), False
    return "idle", load_enemy_anim(visual_type, "idle"), \
        _enemy_anim_fps(visual_type, "idle"), True


def _boss_locomotion_animation(enemy, visual_type):
    """Return authored move art during approach, or None for an honest fallback."""
    velocity = (visual_horizontal_velocity(enemy)
                if visual_type in NEW_ENEMY_ANIMATIONS
                else -float(getattr(enemy, "move_velocity", 0.0)))
    if (abs(velocity) <= 4.0
            or getattr(enemy, "boss_anim_state", "idle") != "idle"):
        return None
    state = (locomotion_clip(visual_type, velocity, getattr(enemy, "speed", 34.0))
             if visual_type in NEW_ENEMY_ANIMATIONS else "move")
    # Keep the authored frame list for new sets. The general loader may
    # rescale into a new list, losing the source identity used for facing.
    frames = (_load_new_enemy_clip(visual_type, state)
              if visual_type in NEW_ENEMY_ANIMATIONS
              else load_enemy_anim(visual_type, state))
    if len(frames) < 2:
        return None
    resolved = resolve_clip(visual_type, state) if visual_type in NEW_ENEMY_ANIMATIONS else None
    fps = resolved[1].fps if resolved else _enemy_anim_fps(visual_type, state)
    return frames, fps, state


def _boss_animation_index(enemy, state, count, loop, fps):
    """Fit visual one-shots to the existing combat windows; never change combat time."""
    if state.startswith(boss_v3_art.PREFIX):
        return boss_v3_art.frame_index(enemy, state, count, fps)
    if state == "phase2_idle" and loop:
        return _state_anim_idx(enemy, count, loop=True, fps=fps)
    ms = getattr(enemy, "mantis_state", None)
    if ms and ms.stage in ("prepare", "hold", "recovery"):
        if ms.stage == "hold":
            return int(ms.elapsed * fps) % max(1, count)
        import mantis_mechanics as mantis
        duration = mantis.CONFIG.counter_prepare if ms.stage == "prepare" else mantis.CONFIG.counter_recovery
        return min(count - 1, max(0, int(ms.elapsed / max(.001, duration) * count)))
    special = getattr(enemy, "dreadmaw_state", None)
    if (getattr(enemy, "enemy_type", "") == "dreadmaw_behemoth" and special
            and special.action and getattr(enemy, "boss_phase_state", "combat") == "combat"):
        import dreadmaw_mechanics as dreadmaw
        if state == dreadmaw.visual_clip(special, enemy.boss_phase):
            return dreadmaw.visual_pose(special, enemy.boss_phase, count, fps)[1]
    from boss_attack_sequences import current_sequence, visual_clip, visual_frame
    sequence = current_sequence(enemy)
    elapsed = getattr(enemy, "boss_sequence_elapsed", 0.)
    if sequence and state == visual_clip(sequence, elapsed):
        return visual_frame(sequence, elapsed, state, count)
    if count <= 1:
        return 0
    if getattr(enemy, "enemy_type", "") == "spire_walker" and not sequence:
        if state == "power_failure":
            return min(count - 1, max(0, int((1. - enemy.spire_power_failure_t / 2.) * count)))
        if state == "generator_damage_reaction":
            return min(count - 1, max(0, int((1. - enemy.spire_module_reaction_t / .35) * count)))
        if state in ("siege_deploy", "beam_charge", "beam_recovery", "siege_release"):
            cfg = pve_sys.SPIRE_WALKER_COMBAT
            if state in ("siege_deploy", "beam_charge"):
                progress = 1. - enemy.spire_timer / max(.001, cfg["charge_seconds"])
                progress = progress / .2 if state == "siege_deploy" else (progress - .2) / .8
            else:
                progress = 1. - enemy.spire_timer / max(.001, cfg["weapon_recovery_seconds"])
                progress = (progress - .75) / .25 if state == "siege_release" else progress / .75
            return min(count - 1, max(0, int(progress * count)))
        timing = {"beam_charge": "charge_seconds", "beam_attack": "weapon_active_seconds",
                  "heavy_stomp": "stomp_telegraph_seconds", "recovery": "weapon_recovery_seconds"}
        if state in timing:
            duration = pve_sys.SPIRE_WALKER_COMBAT[timing[state]]
            progress = 1. - getattr(enemy, "spire_timer", 0.) / max(.001, duration)
            return min(count - 1, max(0, int(progress * count)))
    if (getattr(enemy, "boss_phase_state", "combat") in ("transforming", "dying")
            and state in ("phase2_transform", "phase2_death", "death")):
        progress = 1.0 - enemy.boss_phase_timer / max(.001, enemy.boss_phase_duration)
        return min(count - 1, max(0, int(progress * count)))
    if getattr(enemy, "enemy_type", "") not in NEW_ENEMY_ANIMATIONS:
        action = getattr(enemy, "boss_anim_state", "")
        if (getattr(enemy, "enemy_type", "") in ("interceptor", "brute")
                and state == "attack" and count == 8
                and action in ("anticipation", "attack", "impact", "recovery")):
            if action == "impact":
                return legacy_attack_frame(count, action, 1.0)
            attacks = pve_sys.BOSS_ATTACKS.get(enemy.enemy_type, ())
            index = getattr(enemy, "boss_attack_index", 0)
            if attacks and 0 <= index < len(attacks):
                attack = attacks[index]
                if action == "anticipation":
                    duration = max(.18, attack["windup"] * (.78 if enemy.enraged else 1.0))
                    remaining = enemy.boss_attack_timer
                elif action == "recovery":
                    duration, remaining = attack["recovery"], enemy.boss_attack_timer
                else:
                    duration = .18
                    remaining = getattr(enemy, "boss_anim_attack_t", 0.0)
                return legacy_attack_frame(count, action, 1.0 - remaining / max(.001, duration))
        return _state_anim_idx(enemy, count, loop=loop, fps=fps)
    if (getattr(enemy, "enemy_type", "") == "colossal_armadillo"
            and state == "rolling" and getattr(enemy, "armadillo_state", "") == "rolling"):
        start = float(getattr(enemy, "armadillo_roll_start_x", 0.0))
        end = float(getattr(enemy, "armadillo_roll_target_x", start))
        if abs(end - start) > 1e-6:
            progress = (float(getattr(enemy, "x", start)) - start) / (end - start)
            return min(count - 1, max(0, int(progress * count)))
    if loop and state in ("walk", "gallop", "run") and hasattr(enemy, "boss_gait_phase"):
        if (getattr(enemy, "enemy_type", "") == "dreadmaw_behemoth"
                and state == "walk" and count == 32):
            return DREADMAW_WALK_CELLS[
                int(enemy.boss_gait_phase * len(DREADMAW_WALK_CELLS))
                % len(DREADMAW_WALK_CELLS)]
        return int(enemy.boss_gait_phase * count) % count
    if loop and state in ("walk", "gallop", "run", "fly", "move", "sprint", "heavy_advance", "charge_run",
                          "phase2_walk", "phase2_move", "phase2_fly", "phase2_sprint"):
        return int(max(0.0, getattr(enemy, "boss_locomotion_elapsed", 0.0))
                   * fps) % count
    visual_state = state
    state = getattr(enemy, "boss_anim_state", state)
    def action_frame(progress, action=state):
        return attack_visual_frame(
            getattr(enemy, "enemy_type", ""), getattr(enemy, "boss_attack_key", ""),
            action, visual_state, count, progress)
    if state == "impact":
        return action_frame(1.0, "attack")
    if state == "recovery" and hasattr(enemy, "boss_visual_recovery_duration"):
        progress = max(0.0, min(1.0, float(getattr(enemy, "boss_anim_elapsed", 0.0))
                               / enemy.boss_visual_recovery_duration))
        return action_frame(progress)
    duration = remaining = None
    arm_state = getattr(enemy, "armadillo_state", "")
    if getattr(enemy, "enemy_type", "") == "colossal_armadillo":
        key = {"windup": "windup_duration", "rolling": "roll_duration",
               "recovery": "recovery_duration"}.get(arm_state)
        if key and state not in ("hurt", "phase2_transform"):
            duration = pve_sys.ARMADILLO_COMBAT[key]
            remaining = getattr(enemy, "armadillo_timer", duration)
        elif visual_state == "armor_close":
            duration = count / max(1.0, fps)
            remaining = duration - (pve_sys.ARMADILLO_COMBAT["closed_duration"]
                                    - getattr(enemy, "armadillo_timer", 0.0))
    if duration is None and state == "phase2_transform":
        duration = phase_transition_duration(getattr(enemy, "enemy_type", ""))
        remaining = getattr(enemy, "boss_phase_transition_t", 0.0)
    if duration is None and state == "hurt":
        duration = pve_sys.HURT_T_S
        remaining = getattr(enemy, "hurt_t", 0.0)
    if duration is None and state in ("anticipation", "attack", "recovery"):
        attacks = pve_sys.BOSS_ATTACKS.get(getattr(enemy, "enemy_type", ""), ())
        index = getattr(enemy, "boss_attack_index", 0)
        if attacks and 0 <= index < len(attacks):
            attack = attacks[index]
            phase = getattr(enemy, "boss_attack_phase", "")
            if state == "anticipation" and phase == "telegraph":
                duration = max(.18, attack["windup"] * (.78 if enemy.enraged else 1.0))
                remaining = enemy.boss_attack_timer
            elif state == "attack":
                duration = .18
                # The release timer is reset for each real wave. The state
                # clock can also restart after the impact window between waves.
                remaining = getattr(enemy, "boss_anim_attack_t",
                                    max(0.0, duration - getattr(enemy, "boss_anim_elapsed", 0.0)))
            elif state == "recovery" and phase == "recovery":
                duration = attack["recovery"]
                remaining = enemy.boss_attack_timer
    if duration and remaining is not None:
        progress = max(0.0, min(1.0, 1.0 - remaining / duration))
        return action_frame(progress)
    return _state_anim_idx(enemy, count, loop=loop, fps=fps)


# ============================================================
# AUFTRAG DRACHEN-HURT 2.0 (Nutzer: "Du hast beim Boss-Schaden die
# Bilder nicht aus dem Sprite sheet extrahiert. Du hast womoeglich
# das richtige gemacht aber es sieht nicht gut aus. Die Einzelnen
# Sprites muessen aus dem Bild gefiltert und separat eingesetzt
# werden."):
# Der erste Splitter trennte nur nach Spalten-Luecken. Ein echtes
# Sheet besteht aber pro Frame aus MEHReren alpha-getrennten Teilen
# (Koerper, Fluegel, Effekte - Luecken 2-3 px) und die Frames selbst
# trennen GROSSE Luecken (~130 px) - der erste Splitter schnitt
# deshalb 27 Mini-Frames statt 8 Drachen-Frames heraus.
# Der neue Filter findet die EINZELNEN Sprites wirklich:
#   1. Hintergrund-Erkennung (opaker Rand) + Befreiung des Motivs
#      per cv2-Flood-Fill von den Raendern (optional, ohne cv2 wird
#      der Farb-Key benutzt - alles mit try/except abgesichert).
#   2. ECHTE Sprite-Filterung: Connected Components ueber die
#      Content-Maske (pygame.mask, C-Tempo) -> Bounding-Box je
#      zusammenhaengender Sprite-Gruppe.
#   3. Teile -> Frames per LUECKEN-CLUSTERING: kleine Luecken
#      (Sprite-Teile desselben Frames) verschmelzen, grosse Luecken
#      (zwischen Frames) trennen - die Schwelle liegt automatisch in
#      der groessten multiplikativen Sprungstelle der Luecken-Groessen.
#      Abgetrennte Kleinteile (Feuerball ueber dem Kopf) wandern in
#      ihr Frame, 2-Reihen-Grids bleiben erhalten (row-major).
#   4. Alle Frames landen 1:1 an ihrer Sheet-Position auf gleich
#      grossen transparenten Leinwaenden -> gleiche Groesse und
#      Ausrichtung, keine Groessen-Spruenge im Animations-Wechsel.
#   5. Fallbacks: Profil-Runs mit demselben Clustering, dann
#      Perioden-Erkennung ueber die AUTOKORRELATION des Profils
#      (lueckenlose Streifen: die Frame-Anzahl, deren Schrittweite das
#      Profil sauber wiederholt und deren HALBE Schrittweite nicht).
# Validiert gegen das ECHTE Idle-Sheet (8192x420): 8 Frames,
# Inhalt-IoU 1.000 je Frame; lueckenlos/Grid/Hintergrund/Hochkant/
# mehrteilig je 8/8 (scripts/test_anim_sheet_filter.py).
# ============================================================
def _downscaled(sheet, maxdim=1024):
    w, h = sheet.get_size()
    k = min(1.0, maxdim / float(max(w, h)))
    if k >= 1.0:
        return sheet, 1.0
    nw, nh = max(2, int(w * k)), max(2, int(h * k))
    return pygame.transform.smoothscale(sheet, (nw, nh)), k


def _detect_background(sheet):
    """Liefert (bg_color|None, bg_share). Deckt der Bildrand opaque und
    einfarbig, ist das ein Sheet MIT Hintergrund (z. B. JPG/Export)."""
    small, _k = _downscaled(sheet, 512)
    w, h = small.get_size()
    border = []
    for x in range(0, w, 2):
        border.append(small.get_at((x, 0)))
        border.append(small.get_at((x, h - 1)))
    for y in range(0, h, 2):
        border.append(small.get_at((0, y)))
        border.append(small.get_at((w - 1, y)))
    opaque = [c for c in border if c.a >= 200]
    if len(opaque) < 0.55 * len(border):
        return None, 0.0
    counts = {}
    for c in opaque:
        key = (c.r // 16 * 16, c.g // 16 * 16, c.b // 16 * 16)
        counts[key] = counts.get(key, 0) + 1
    col, n = max(counts.items(), key=lambda kv: kv[1])
    return col, n / float(len(border))


def _content_mask(sheet):
    """Content-Maske: Bits = zum Motiv gehoerige Pixel.
    -> (maske, hatte_hintergrund, hintergrundfarbe). Die Maske dient der
    BLOCK-Suche (Komponenten); die saubere Pixel-Befreiung vom
    Hintergrund macht _cleaned_surface (Flood-Fill von den Raendern)."""
    bg_col, share = _detect_background(sheet)
    if bg_col is not None:
        bg_mask = pygame.mask.from_threshold(
            sheet, bg_col, threshold=(14, 14, 14, 255))
        bg_mask.invert()                     # in-place: Bits = Motiv
        if bg_mask.count() > 0:
            return bg_mask, True, bg_col
    return pygame.mask.from_surface(sheet, threshold=0), False, None


def _bg_border_seeds(img, bg_col, max_step=96):
    """Seed-Punkte am Bildrand, die zum Hintergrund passen (numpy-Array
    HxWx4, Hintergrund quantisiert) - Startpunkte des Flood-Fills."""
    import numpy as np
    h, w = img.shape[0], img.shape[1]
    bg = np.array(bg_col, dtype=np.int16)
    seeds = []
    pts = []
    for x in range(0, w, max(1, min(max_step, w // 4 or 1))):
        pts += [(x, 0), (x, h - 1)]
    for y in range(0, h, max(1, min(max_step, h // 4 or 1))):
        pts += [(0, y), (w - 1, y)]
    for (x, y) in pts:
        px = img[y, x, :3].astype(np.int16)
        if np.abs(px - bg).max() <= 20:
            seeds.append((int(x), int(y)))
    return seeds


def _bg_clean_cv2(sheet, bg_col):
    """Hintergrund per Flood-Fill von allen Rand-Seeds entfernen (cv2,
    C-Tempo). Im Gegensatz zum Farb-Key werden nur ERREICHBARE
    Hintergrund-Pixel entfernt - dunkle Motiv-Partien bleiben ganz.
    Liefert convert_alpha-Surface oder None (cv2/numpy fehlt)."""
    try:
        import cv2
        import numpy as np
    except Exception:
        return None
    try:
        w, h = sheet.get_size()
        src = sheet.convert_alpha()
        raw = pygame.image.tobytes(src, "RGBA")
        img = np.frombuffer(raw, np.uint8).reshape((h, w, 4))
        bgr = np.ascontiguousarray(img[:, :, :3][:, :, ::-1])
        work = bgr.copy()
        mask2 = np.zeros((h + 2, w + 2), np.uint8)
        flags = 4 | cv2.FLOODFILL_MASK_ONLY | (255 << 8)
        for seed in _bg_border_seeds(img, bg_col):
            if mask2[seed[1] + 1, seed[0] + 1]:
                continue
            cv2.floodFill(work, mask2, seed, 0,
                          loDiff=(8, 8, 8), upDiff=(8, 8, 8),
                          flags=flags)
        bg = mask2[1:-1, 1:-1] > 0
        content = (~bg).astype(np.uint8)
        kern = np.ones((5, 5), np.uint8)
        content = cv2.morphologyEx(content, cv2.MORPH_CLOSE, kern)
        out = src.copy()
        pa = pygame.surfarray.pixels_alpha(out)
        pa[:] = np.transpose(content * 255).astype(np.uint8)
        del pa
        return out
    except Exception:
        return None


def _cleaned_surface(sheet, mask, had_bg, bg_col=None):
    """Sheet mit entferntem Hintergrund: 1. Wahl cv2-Flood-Fill (keine
    Loecher im Motiv), Fallback Mask.to_surface (Faerbung strikt)."""
    if not had_bg:
        return sheet
    if bg_col is not None:
        out = _bg_clean_cv2(sheet, bg_col)
        if out is not None:
            return out
    try:
        blank = pygame.Surface(sheet.get_size(), pygame.SRCALPHA)
        src = sheet.convert_alpha()
        strict = pygame.mask.from_threshold(
            sheet, bg_col, threshold=(8, 8, 8, 255))
        strict.invert()
        return strict.to_surface(setsurface=src, unsetsurface=blank,
                                 setcolor=None, unsetcolor=(0, 0, 0, 0))
    except Exception:
        return sheet


def _component_boxes(mask):
    """Bounding-Boxen aller zusammenhaengenden Content-Bloecke."""
    boxes = []
    try:
        comps = mask.connected_components(1)
    except Exception:
        try:
            comps = mask.connected_components()
        except Exception:
            return boxes
    mw, mh = mask.get_size()
    min_area = max(24, (mw * mh) // 40000)
    for c in comps:
        if c.count() < min_area:
            continue
        pts = c.outline()
        if not pts:
            continue
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        x0, x1 = min(xs), max(xs)
        y0, y1 = min(ys), max(ys)
        if x1 - x0 >= 2 and y1 - y0 >= 2:
            boxes.append(pygame.Rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1))
    return boxes


def _y_overlap(a, b, frac=0.35):
    ov = min(a.bottom, b.bottom) - max(a.top, b.top)
    return ov > frac * min(a.h, b.h)


def _gap_mode(gaps, median_w):
    """Drei Faelle der Luecken zwischen Content-Bloecken (auf der
    Streifen-Achse sortiert):
      'parts'      - alle Luecken winzig (Sprite-Teile desselben
                     Frames, z. B. 2-3 px) -> ALLES verschmilzt, die
                     Perioden-Erkennung uebernimmt.
      'clusters'   - klare zwei Groessenklassen (Teile 2-3 px vs.
                     Frames ~130 px) -> Schwelle im groessten
                     multiplikativen Sprung.
      'separated'  - Luecken gleichmaessig SUBSTANZIELL -> die Bloecke
                     SIND bereits die Frames (nicht verschmelzen!).
    """
    pos = sorted(g for g in gaps if g > 0)
    if not pos:
        return "parts", 1e9
    small_abs = max(4.0, 0.02 * median_w)
    if pos[-1] <= small_abs:
        return "parts", 1e9
    if pos[-1] / max(1.0, float(pos[0])) >= 3.0:
        best_i, best_ratio = 0, 0.0
        for i in range(len(pos) - 1):
            ratio = pos[i + 1] / max(1.0, float(pos[i]))
            if ratio > best_ratio:
                best_ratio, best_i = ratio, i
        return "clusters", (pos[best_i] + pos[best_i + 1]) / 2.0
    return "separated", 0.0


def _merge_boxes_to_frames(boxes, horizontal):
    """Content-Bloecke -> Frames. Streifen-Achse: horizontal (w >= h)
    oder vertikal. Modus 'separated': Bloecke sind bereits Frames -
    ABER erst nach Sanitaets-Check (Rausch-/Teil-Boxen aussieben,
    einheitliche Breiten - sonst ist 'separiert' nur scheinbar so und
    es folgt die y-Band-Verschmelzung + Perioden-Erkennung).
    Modus 'clusters': Verschmelzen kleiner Teile-Luecken (nur bei
    y-Ueberlappung). Modus 'parts': alles verschmilzt (-> Fallback).
    Danach: Kleinteile (Effekt-Orb) dem Frame im selben x-Bereich
    zuschlagen, ungewoehlich breite Boxen teilen, row-major ordnen."""
    if not boxes:
        return []

    def _sorted(bs):
        return sorted(bs, key=(lambda r: (r.x, r.y)) if horizontal
                      else (lambda r: (r.y, r.x)))

    def _gaps(bs):
        if horizontal:
            return [bs[i + 1].x - (bs[i].x + bs[i].width)
                    for i in range(len(bs) - 1)]
        return [bs[i + 1].y - (bs[i].y + bs[i].height)
                for i in range(len(bs) - 1)]

    boxes = _sorted(boxes)
    widths = sorted(b.width for b in boxes)
    median_w = widths[len(widths) // 2]
    mode, thr = _gap_mode(_gaps(boxes), median_w)
    if mode == "separated":
        # Sanitaets-Check: echter Frame-Streifen oder nur Stueckwerk?
        # (a) Rausch-/Teil-Boxen mit < 4 % der 75-%-Flaeche fliegen.
        areas = sorted(b.width * b.height for b in boxes)
        ref = areas[int(len(areas) * 0.75)]
        boxes = [b for b in boxes
                 if b.width * b.height >= max(200.0, 0.04 * ref)]
        if len(boxes) >= 2:
            boxes = _sorted(boxes)
            widths = sorted(b.width for b in boxes)
            median_w = widths[len(widths) // 2]
            mode, thr = _gap_mode(_gaps(boxes), median_w)
            # (b) Breiten-Mix: groesste >> median -> Fragmente statt
            # Frames (z. B. Drache + gleichmaessig verteilte Effekt-
            # Stueckchen) -> Verschmelzen + Perioden-Erkennung.
            if mode == "separated" and max(widths) > 2.5 * median_w:
                mode = "parts"
        else:
            mode = "parts"
    if mode == "separated":
        merged = [b.copy() for b in boxes]
    elif mode == "clusters":
        merged = [boxes[0].copy()]
        for i in range(1, len(boxes)):
            prev = merged[-1]
            if horizontal:
                gap = boxes[i].x - (prev.x + prev.width)
            else:
                gap = boxes[i].y - (prev.y + prev.height)
            if gap < thr and _y_overlap(prev, boxes[i]):
                prev.union_ip(boxes[i])
            else:
                merged.append(boxes[i].copy())
    else:  # parts: nur innerhalb y-Baender verschmelzen (Grids bleiben)
        merged = [boxes[0].copy()]
        for i in range(1, len(boxes)):
            prev = merged[-1]
            if _y_overlap(prev, boxes[i]):
                prev.union_ip(boxes[i])
            else:
                merged.append(boxes[i].copy())
    # Abgetrennte Kleinteile (Effekt-Orb ueber dem Kopf) dem Frame im
    # selben Streifen-Bereich zuschlagen: voll enthalten, deutlich
    # schmaler, vertikal nahe.
    widths = sorted(b.width for b in merged)
    median_w = widths[len(widths) // 2]
    keep = [True] * len(merged)
    order = sorted(range(len(merged)),
                   key=lambda i: merged[i].width, reverse=True)
    for j in order:
        if not keep[j]:
            continue
        big = merged[j]
        for i in range(len(merged)):
            if i == j or not keep[i]:
                continue
            small = merged[i]
            if (small.width <= 0.6 * big.width
                    and small.x >= big.x and small.right <= big.right
                    and (small.top - big.top) < 0.5 * big.h
                    and small.y >= big.y - big.h * 0.35):
                big.union_ip(small)
                keep[i] = False
    merged = [b for b, k in zip(merged, keep) if k]
    # Sicherheit: ungewoehlich breite Box (aneinanderklebende Frames)
    # in round(w / median) gleiche Zellen teilen.
    out = []
    for b in merged:
        if median_w > 0 and b.width > 1.8 * median_w:
            n = max(2, int(round(b.width / float(median_w))))
            step = b.width / float(n)
            for k in range(n):
                x0 = b.x + int(round(k * step))
                x1 = b.x + int(round((k + 1) * step))
                out.append(pygame.Rect(x0, b.y, x1 - x0, b.h))
        else:
            out.append(b)
    # row-major Ordnung: y-Baender, darin links -> rechts
    out.sort(key=lambda r: (r.y + r.h / 2.0, r.x))
    bands = []
    for r in out:
        placed = False
        for band in bands:
            ref = band[0]
            ov = min(ref.bottom, r.bottom) - max(ref.top, r.top)
            if ov > 0.5 * min(ref.h, r.h):
                band.append(r)
                placed = True
                break
        if not placed:
            bands.append([r])
    bands.sort(key=lambda band: min(r.y for r in band))
    ordered = []
    for band in bands:
        band.sort(key=lambda r: r.x)
        ordered.extend(band)
    return ordered


def _aligned_frames(cleaned, boxes):
    """Jede Box zentriert auf eine gemeinsame, gleich grosse transpa-
    rente Leinwand blitten -> einheitliche Frame-Groesse UND - und das
    ist fuer die Animation entscheidend - das Motiv sitzt in JEDER
    Frame an derselben Stelle (das Spiel zeichnet das Sprite zentriert
    auf die Gegner-Position; wuerde man die Sheet-Positionen 1:1
    erhalten, wuerde das Motiv pro Frame quer ueber den Schirm
    springen)."""
    gw = max(b.width for b in boxes)
    gh = max(b.height for b in boxes)
    frames = []
    for b in boxes:
        part = cleaned.subsurface((b.x, b.y, b.width, b.height))
        canvas = pygame.Surface((gw, gh), pygame.SRCALPHA)
        canvas.blit(part, ((gw - b.width) // 2, (gh - b.height) // 2))
        frames.append(canvas)
    return frames


def _profile_runs_1d(profile, min_val, gap):
    runs, start, empty = [], None, 0
    for i, val in enumerate(profile):
        if val >= min_val:
            if start is None:
                start = i
            empty = 0
        elif start is not None:
            empty += 1
            if empty >= gap:
                runs.append((start, i - empty + 1))
                start, empty = None, 0
    if start is not None:
        runs.append((start, len(profile)))
    return [r for r in runs if r[1] - r[0] >= 2]


def _shift_diff(prof, step):
    """Mittlerer Profil-Unterschied bei Verschiebung um step (wrap-
    around, das Sheet ist ein Loop)."""
    n = len(prof)
    s = int(round(step))
    if s <= 0 or s >= n:
        return 1.0
    total = 0
    for x in range(n):
        total += abs(prof[x] - prof[(x + s) % n])
    return total / float(n * 255)


def _axis_profile(surface, horizontal, had_bg=False, bg_col=None):
    """1D-Inhalts-Profil entlang der Streifen-Achse (0..255).
    Transparente Sheets: gemitteltes ALPHA je Spalte/Reihe.
    Hintergrund-Sheets: gemittelter FARB-ABSTAND zum Hintergrund
    (Alpha ist dort konstant 255 und damit nutzlos)."""
    w, h = surface.get_size()
    outer = w if horizontal else h
    if outer < 2:
        return [], 4
    strip = pygame.transform.smoothscale(
        surface, (outer, 1)) if horizontal else pygame.transform.smoothscale(
            surface, (1, outer))
    if not had_bg or bg_col is None:
        prof = [strip.get_at((i, 0) if horizontal else (0, i)).a
                for i in range(outer)]
        return prof, 4
    br, bg_, bb = bg_col
    prof = []
    for i in range(outer):
        c = strip.get_at((i, 0) if horizontal else (0, i))
        d = max(abs(c.r - br), abs(c.g - bg_), abs(c.b - bb))
        prof.append(min(255, d * 3))         # Kontrast fuer die Schwelle
    return prof, 12


def _best_strip_count(sheet, horizontal, had_bg=False, bg_col=None):
    """Perioden-Erkennung fuer lueckenlose Streifen via AUTOKORRELATION:
    Gut ist eine Frame-Anzahl n, deren Schrittweite das Profil sauber
    wiederholt (kleiner Shift-Diff) UND deren HALBE Schrittweite es
    NICHT schon wiederholt (Grundperiode, kein Vielfaches). Bevorzugt
    kleinere n bei Gleichstand."""
    small, _k = _downscaled(sheet, 1024)
    ow, oh = small.get_size()
    horizontal = ow >= oh
    prof, _mv = _axis_profile(small, horizontal, had_bg, bg_col)
    outer = len(prof)
    best_n, best_score = None, None
    scores = {}
    for n in range(2, 25):
        step = outer / float(n)
        if step < 8:
            break
        d = _shift_diff(prof, step)
        d_half = (_shift_diff(prof, step / 2.0)
                  if step / 2.0 >= 8 else d)
        seg_mass = []
        for i in range(n):
            a, b = int(round(i * step)), int(round((i + 1) * step))
            seg_mass.append(sum(prof[a:b]))
        mean_m = sum(seg_mass) / float(n)
        cv = 0.0
        if mean_m > 0:
            var = sum((m - mean_m) ** 2 for m in seg_mass) / float(n)
            cv = (var ** 0.5) / mean_m
        score = d - 0.8 * d_half + 0.15 * cv
        scores[n] = score
        if best_score is None or score < best_score:
            best_n, best_score = n, score
    if best_n is None:
        w, h = sheet.get_size()
        return max(2, min(32, int(round(max(w, h) / float(min(w, h))))))
    # Gleichstand: kleinere n bevorzugen (Uebersegmentierung vermeiden)
    for n in range(2, best_n):
        if n in scores and scores[n] <= best_score * 1.08:
            return n
    return best_n


def _plausible_frames(boxes):
    """Plausibilitaets-Filter fuer Komponenten-Ergebnisse bei Backgrund-
    Sheets (Rausch-Sprenkel und Fragmente aussieben). Nur Boxen mit
    >= 2 % der groessten Flaeche und >= 12 % der groessten Breite
    bleiben; mehr als 24 Frames sind unplaussibel."""
    if len(boxes) < 2 or len(boxes) > 24:
        return []
    max_a = max(b.width * b.height for b in boxes)
    max_w = max(b.width for b in boxes)
    keep = [b for b in boxes
            if b.width * b.height >= 0.02 * max_a
            and b.width >= 0.12 * max_w]
    return keep if len(keep) >= 2 else []


def _split_anim_sheet(sheet):
    """Filtert die EINZELNEN Sprites aus einem Spritesheet. Liefert eine
    Liste gleich grosser, ausgerichteter Frames (>= 2) oder []."""
    w, h = sheet.get_size()
    if w < 4 or h < 4:
        return []
    try:
        mask, had_bg, bg_col = _content_mask(sheet)
    except Exception:
        mask, had_bg, bg_col = (pygame.mask.from_surface(sheet,
                                  threshold=0), False, None)
    cleaned = _cleaned_surface(sheet, mask, had_bg, bg_col)
    # Bei Hintergrund-Sheets wird Pfad 2/3 auf dem ORIGINAL geschnitten
    # (die Bereinigung kann bei Motiv-farbigem Grund rueckresten) - die
    # Bereinigung dient nur Pfad 1 (Komponenten-Boxen).
    prof_sheet = sheet if had_bg else cleaned

    # --- Pfad 1: ECHTE Sprite-Filterung (Connected Components) -------
    box_mask = mask
    if had_bg and cleaned is not sheet:
        try:
            bm = pygame.mask.from_surface(cleaned, threshold=0)
            if bm.count() > 0:
                box_mask = bm
        except Exception:
            pass
    try:
        boxes = _component_boxes(box_mask)
        boxes = _merge_boxes_to_frames(boxes, w >= h)
        if had_bg:
            boxes = _plausible_frames(boxes)
    except Exception:
        boxes = []
    if len(boxes) >= 2:
        try:
            return _aligned_frames(cleaned, boxes)
        except Exception:
            pass

    # --- Pfad 2: Profil-Fallback (Luecken in einer Achse) ------------
    horizontal = w >= h
    outer, inner = (w, h) if horizontal else (h, w)
    prof, min_val = _axis_profile(prof_sheet, horizontal, had_bg, bg_col)
    runs = _profile_runs_1d(prof, min_val, 2)
    frames = []
    if len(runs) >= 2:
        inner_per_run = []
        for (a0, a1) in runs:
            if horizontal:
                sub = prof_sheet.subsurface((a0, 0, a1 - a0, h))
            else:
                sub = prof_sheet.subsurface((0, a0, w, a1 - a0))
            prof2, mv2 = _axis_profile(sub, not horizontal,
                                       had_bg, bg_col)
            inner_per_run.append(_profile_runs_1d(prof2, mv2, 1))
        counts = {len(r) for r in inner_per_run}
        if len(counts) == 1 and next(iter(counts)) >= 2:
            # GRID-Sheet: jede Spalte enthaelt gleich viele Reihen ->
            # Zellen row-major herausfiltern.
            k = next(iter(counts))
            if horizontal:
                for j in range(k):
                    for (a0, a1), iruns in zip(runs, inner_per_run):
                        b0, b1 = iruns[j]
                        frames.append(prof_sheet.subsurface(
                            (a0, b0, a1 - a0, b1 - b0)).copy())
            else:
                for (a0, a1), iruns in zip(runs, inner_per_run):
                    for j in range(k):
                        b0, b1 = iruns[j]
                        frames.append(prof_sheet.subsurface(
                            (b0, a0, b1 - b0, a1 - a0)).copy())
            return frames
        # Streifen: Mini-Bloecke (Sprite-Teile) zuerst wie in Pfad 1
        # clusterieren - sind danach < 2 Bloecke, ist der Streifen
        # lueckenlos/parts -> Perioden-Erkennung (Pfad 3) uebernehmen.
        run_rects = [(pygame.Rect(a0, 0, a1 - a0, h) if horizontal
                      else pygame.Rect(0, a0, w, a1 - a0))
                     for (a0, a1) in runs]
        try:
            merged_runs = _merge_boxes_to_frames(run_rects, horizontal)
        except Exception:
            merged_runs = run_rects
        if len(merged_runs) < 2:
            frames = []
        else:
            inner_runs = [r for iruns in inner_per_run for r in iruns]
            if inner_runs:
                i0 = max(0, min(r0 for r0, _r1 in inner_runs))
                i1 = min(inner, max(r1 for _r0, r1 in inner_runs))
            else:
                i0, i1 = 0, inner
            for b in merged_runs:
                if horizontal:
                    frames.append(prof_sheet.subsurface(
                        (b.x, i0, b.width, i1 - i0)).copy())
                else:
                    frames.append(prof_sheet.subsurface(
                        (i0, b.y, i1 - i0, b.height)).copy())
        if frames:
            return frames

    # --- Pfad 3: lueckenlos -> Perioden-Erkennung -> gleiche Teilung -
    n = _best_strip_count(prof_sheet, horizontal, had_bg, bg_col)
    step = outer / float(n)
    for i in range(n):
        a0, a1 = int(round(i * step)), int(round((i + 1) * step))
        if horizontal:
            frames.append(prof_sheet.subsurface((a0, 0, a1 - a0, h)).copy())
        else:
            frames.append(prof_sheet.subsurface((0, a0, w, a1 - a0)).copy())
    return frames

def _anim_sheet_candidates(enemy_type, state):
    """Alle sinnvollen Sheet-Pfade fuer einen Zustand (gepruefte
    Reihenfolge: genau benannte Datei zuerst, dann Rest des Ordners)."""
    base = os.path.join(ENEMY_FOLDER, f"enemy_{enemy_type}")
    cands = []
    if state == "idle" and enemy_type in BOSS_IDLE_SHEETS:
        folder_name, filename = BOSS_IDLE_SHEETS[enemy_type]
        cands.append(os.path.join(ENEMY_FOLDER, folder_name, filename))
    for ext in (".png", ".jpg", ".jpeg"):
        # enemys/enemy_dragon/hurt.png bzw. enemys/enemy_dragon_hurt.png
        cands.append(os.path.join(base, f"{state}{ext}"))
        cands.append(os.path.join(
            ENEMY_FOLDER, f"enemy_{enemy_type}_{state}{ext}"))
    folder = os.path.join(base, state)
    if os.path.isdir(folder):
        try:
            entries = sorted(os.listdir(folder))
        except OSError:
            entries = []
        named, other = [], []
        for name in entries:
            low = name.lower()
            if not low.endswith((".png", ".jpg", ".jpeg")):
                continue
            if low.startswith("_"):
                continue          # _debug/_cache-Bilder bewusst ignorieren
            (named if ("sheet" in low or state in low)
             else other).append(os.path.join(folder, name))
        cands += named + other
    return cands


def _crop_frames_shared_alpha_bounds(frames):
    """Crop a frame sequence with one union rectangle and stable anchors."""
    bounds = [frame.get_bounding_rect(min_alpha=8) for frame in frames]
    bounds = [rect for rect in bounds if rect.width and rect.height]
    if not bounds:
        return frames
    left = min(rect.left for rect in bounds)
    top = min(rect.top for rect in bounds)
    right = max(rect.right for rect in bounds)
    bottom = max(rect.bottom for rect in bounds)
    padx = max(2, int((right - left) * 0.035))
    pady = max(2, int((bottom - top) * 0.035))
    crop = pygame.Rect(left - padx, top - pady,
                       right - left + 2 * padx, bottom - top + 2 * pady)
    crop = crop.clip(pygame.Rect(0, 0, frames[0].get_width(),
                                 frames[0].get_height()))
    if crop.width <= 0 or crop.height <= 0:
        return frames
    return [frame.subsurface(crop).copy() for frame in frames]


def _load_anim_sheet(enemy_type, state):
    """Sucht + filtert das Spritesheet eines Zustands. Liefert >= 2
    Frames oder [] (dann greift alles wie bisher)."""
    if state == "idle" and enemy_type in BOSS_IDLE_SHEETS:
        folder_name, filename = BOSS_IDLE_SHEETS[enemy_type]
        path = os.path.join(ENEMY_FOLDER, folder_name, filename)
        try:
            sheet = pygame.image.load(path).convert_alpha()
            if sheet.get_width() % 8 or sheet.get_height() < 1:
                raise ValueError(f"Unerwartetes Boss-Sheetformat: {sheet.get_size()}")
            cell_w = sheet.get_width() // 8
            frames = [sheet.subsurface((i * cell_w, 0, cell_w,
                                        sheet.get_height())).copy()
                      for i in range(8)]
            return _crop_frames_shared_alpha_bounds(frames)
        except Exception as exc:
            _log.warning("Boss-Idle-Sheet nicht ladbar (%s): %s", filename, exc)
    for path in _anim_sheet_candidates(enemy_type, state):
        try:
            sheet = pygame.image.load(path).convert_alpha()
        except Exception:
            continue
        frames = _split_anim_sheet(sheet)
        if len(frames) >= 2:
            print(f"[ANIM] Sheet gefunden: {state}-Sequenz von "
                  f"{enemy_type} -> {len(frames)} Frames "
                  f"({os.path.basename(path)})")
            return frames
    return []


def _enemy_ckey(enemy_type, state="idle"):
    """Cache-Key fuer _scaled(): beim statischen Sprite der Typname,
    bei laufender Animation Typ + Zustand + Frame-Index - sonst wuerde
    der _scaled-Cache den ersten Animations-Frame dauerhaft einfrieren."""
    if load_enemy_anim(enemy_type, state):
        return f"{enemy_type}#{state}#{_enemy_anim_idx(enemy_type, state)}"
    return enemy_type

# ============================================================
# AUFTRAG DRACHEN-STRAHL-FIX (Nutzer: "Der Strahl wird irgendwie
# von dir animiert ab der Mitte - sieht schlecht aus. Der Strahl
# vom PNG muesste weitergefuehrt werden."):
# Die ATTACK-Frames enthalten den Eis-Strahl ALS KUNSTWERK - er
# startet am Maul und ist am rechten Frame-Rand abgeschnitten.
# Per Pixelanalyse (Frames 2-4) GEMESSEN, Bruchteile der Frame-
# Groesse (1026x338):
#   Maul / Strahl-Ursprung : x 0.74, y 0.50
#   Strahl-Mitte am Rand   : y 0.449 (Streuung < 1 px -> stabil)
#   Strahlbreite am Rand   : ~0.08 der Frame-Hoehe (Halbbreite 0.04)
#   Kunstwerk-Steigung     : ~3.9 deg nach oben (Maul 0.50 -> Rand
#                            0.449 ueber 0.26 Framebreiten; nach dem
#                            Spiegeln zeigt der Strahl links leicht
#                            nach OBEN)
# Die alten Pauschal-Anker (-44 % Frambreite) lagen VOR dem Maul -
# deshalb schien der alte Feuer-Strahl "ab der Mitte" zu starten.
# Der neue Renderer setzt am PNG-Strahl an und fuehrt ihn fort.
# Zusaetzlich laeuft die Attack-Animation in TEILMENGEN: Frames
# 0-1 = Aufladen (Telegraf, Kugel glimmt im Maul), 2-5 = Strahl
# aktiv. Vorher liefen alle 8 Frames im Loop - der eingebaute
# PNG-Strahl "blinzelte" also 8x pro Sekunde mitten im Angriff.
DRAGON_ATTACK_SUBSETS = {"telegraph": (0, 1), "fire": (2, 3, 4, 5)}
DRAGON_ATK_MOUTH_FRAC = (0.74, 0.50)      # Strahl-Ursprung im Frame
DRAGON_ATK_EDGE_Y_FRAC = 0.449            # Strahl-Mitte am Frame-Rand
DRAGON_ATK_HALFW_FRAC = 0.040             # Strahl-Halbbreite am Rand
DRAGON_ATK_ART_TILT = math.radians(3.9)   # Kunstwerk-Steigung
DRAGON_IDLE_MOUTH_FRAC = (0.94, 0.50)     # Maul der Idle-Frames
DRAGON_STATIC_MOUTH_FRAC = (0.94, 0.56)   # altes Standbild (Faktor 0.44)


def _dragon_atk_state(enemy):
    """Welche Attack-Teilmenge ist aktiv? "fire" (Strahl brennt),
    "telegraph" (Maul laedt auf) oder None (Normalflug -> Idle)."""
    phase = getattr(enemy, "breath_phase", 0)
    if phase == 2:
        return "fire"
    if phase == 1:
        return "telegraph"
    return None


def _dragon_atk_frame_idx(subset, enemy=None):
    """Frame-Index der Teilmenge, synchron zur aktuellen Combat-Phase."""
    idxs = DRAGON_ATTACK_SUBSETS[subset]
    return _state_anim_idx(enemy, len(idxs), loop=(subset == "fire"))


# ============================================================
# AUFTRAG ATTACK2 (Nutzer: "Ich hab ein Sprite erstellt im Pfad
# ...enemys\\enemy_dragon\\attack2. Das ist der 2. Angriff des
# Drachen."):
# Der Drache hat neben dem Atem (attack/-Sheet, Teilmengen Telegraf/
# Feuer) die ZUSATZ-ANGRIFFE aus pve_system._boss_extra_attack:
#   atk_kind 2 = GLUTBOMBEN  -> attack2/-Sequenz (das neue Sheet)
#   atk_kind 3 = EISSPIESSE  -> attack3/-Sequenz, falls vorhanden
#                               (sonst Idle wie bisher)
# Die Sequenz laeuft waehrend des Telegrafen und kurz NACH dem Abschuss
# weiter (Nachlauf-Phase, damit der Wurf nicht hart abschneidet), dann
# zurueck ins Idle. Kein Eingriff in pve_system: main.py merkt sich
# selbst, wann ein Zusatz-Angriff zuletzt aktiv war.
DRAGON_EXTRA_STATES = {2: "attack2", 3: "attack3"}
DRAGON_EXTRA_LINGER_MS = 450     # Nachlauf nach dem Abschuss (ms)


def _dragon_extra_state(enemy, clock_ms=None):
    """'attack2'/'attack3', waehrend ein ZUSATZ-ANGRIFF (GLUTBOMBEN/
    EISSPIESSE) telegrafiert - plus kurze Nachlaufzeit nach dem Abschuss.
    None heisst: kein Zusatz-Angriff im Bild -> Idle/Regelfall."""
    kind = getattr(enemy, "atk_kind", 0)
    now = pygame.time.get_ticks() if clock_ms is None else clock_ms
    if kind in DRAGON_EXTRA_STATES:
        enemy._dragon_extra_seen = (now, kind)
    else:
        seen = getattr(enemy, "_dragon_extra_seen", None)
        if seen is not None:
            t0, k0 = seen
            if 0 <= now - t0 <= DRAGON_EXTRA_LINGER_MS:
                kind = k0              # Nachlauf: Wurf fliegt noch weiter
            else:
                del enemy._dragon_extra_seen
    state = DRAGON_EXTRA_STATES.get(kind)
    if state and len(load_enemy_anim("dragon", state)) >= 2:
        return state
    if kind == 3:
        # Temporary art fallback: keep the real ice-spike lane telegraph and
        # play the dragon's animated idle until a dedicated attack3 sequence
        # is supplied. Never silently substitute a static dragon image.
        return "attack3_fallback"
    return None


def _dragon_extra_frame_idx(n_frames, enemy=None):
    """Combat-clock frame for a dragon extra-attack sequence."""
    return _state_anim_idx(enemy, n_frames, loop=False)


def _dragon_extra_body_frame(enemy, frames, clock_ms):
    """Bombs and ground spikes have no matching beam body animation."""
    kind = getattr(enemy, "atk_kind", 0)
    if kind in (2, 3):
        duration = pve_sys.BOMB_TELEGRAPH_S if kind == 2 else pve_sys.SPIKE_TELEGRAPH_S
        progress = 1.0 - max(0.0, getattr(enemy, "atk_t", 0.0)) / max(.001, duration)
        return "extra_charge", min(1, max(0, int(progress * 2)))
    seen = getattr(enemy, "_dragon_extra_seen", None)
    progress = max(0.0, min(1.0, (clock_ms - seen[0]) / DRAGON_EXTRA_LINGER_MS)) if seen else 1.0
    return "extra_recovery", max(0, min(len(frames) - 1, len(frames) - 2 + int(progress * 2)))


def _hurt_frame_idx(enemy, n_frames):
    """AUFTRAG DRACHEN-HURT: Frame-Index der Verletz-Animation. Spielt
    die Sequenz EINMAL proportional zur Restzeit von e.hurt_t ab
    (Treffer -> Frame 0, kurz vor Ablauf -> letzter Frame). Kein Loop -
    der Flinzer endet sauber und der Drache kehrt ins Idle zurueck."""
    total = max(0.05, float(getattr(pve_sys, "HURT_T_S", 0.72)))
    t = max(0.0, float(getattr(enemy, "hurt_t", 0.0)))
    prog = 1.0 - min(1.0, t / total)
    return max(0, min(n_frames - 1, int(prog * n_frames)))


# Source directions for the older artwork. Side views are mirrored only
# horizontally. The new boss sheets have their own left-facing convention.
SIDE_VIEW_ENEMIES = {
    "dragon", "skitter", "shard", "husk", "wraith", "hive", "carrier",
    "interceptor", "bomber", "frigate", "destroyer", "brute",
}
ENEMY_FACES_LEFT = {"stalker", "lancer"}
ENEMY_NO_ROTATE = {"eye", "medusa", "crystal"} | set(BOSS_IDLE_SHEETS)
BOSS_FACES_RIGHT = {
    "astral_centaur", "colossal_armadillo", "corrupted_gryphon",
    "dreadmaw_behemoth", "lich_dragon", "spire_walker",
}
BOSS_FACES_LEFT = {"void_lurker"}

def orient_enemy_sprite(img, enemy_type, enemy_x, enemy_y, ship_x, ship_y,
                        anim_state="idle", *, new_enemy_art=False):
    """Orient side views consistently across animation states."""
    if new_enemy_art and enemy_type in NEW_ENEMY_ANIMATIONS:
        # The four new atlases face left in their source pixels; the old
        # boss portraits have a different facing convention.
        return pygame.transform.flip(img, ship_x > enemy_x, False)
    return enemy_rotated(img, enemy_type, enemy_x, enemy_y, ship_x, ship_y)


def _combined_arena_shake(combat_fx, damage_fx):
    """Blend explosion and player-hit shake without adding their peaks."""
    x = float(getattr(combat_fx, "shake_x", 0.0)) + float(
        getattr(damage_fx, "shake_x", 0.0))
    y = float(getattr(combat_fx, "shake_y", 0.0)) + float(
        getattr(damage_fx, "shake_y", 0.0))
    limit = max(float(getattr(combat_fx, "_amp", 0.0)),
                float(getattr(damage_fx, "_shake_amp", 0.0)))
    magnitude = math.hypot(x, y)
    if limit <= 0.0:
        return 0.0, 0.0
    if magnitude > limit:
        scale = limit / magnitude
        x *= scale
        y *= scale
    return x, y


def enemy_rotated(img, enemy_type, enemy_x, enemy_y, ship_x, ship_y):
    """Mirror side views horizontally and leave frontal art upright.

    The historical function name is retained for existing callers.
    """
    if enemy_type in BOSS_FACES_RIGHT:
        return pygame.transform.flip(img, ship_x < enemy_x, False)
    if enemy_type in BOSS_FACES_LEFT:
        return pygame.transform.flip(img, ship_x > enemy_x, False)
    if enemy_type in SIDE_VIEW_ENEMIES:
        # Seitlich gezeichnet: nur spiegeln, NICHT kippen (bewaehrt).
        return pygame.transform.flip(img, ship_x < enemy_x, False)
    if enemy_type in ENEMY_FACES_LEFT:
        return pygame.transform.flip(img, ship_x > enemy_x, False)
    # Frontal and unclassified artwork stays upright and unmirrored.
    return img

# PAKET 8.8b: IDLE-OEKONOMIE GEBREMST (Nutzerfeedback: "Im idle Modus
# sollte es auch ca. 1h dauern bis der idle reward generiert wird.
# Ansonsten macht der afkler zu viel Profit. Es sollte auch ein Limit
# geben, dass nach 8h das Maximum erreicht worden ist.")
#   IDLE_PAYOUT_S      : Beute sammelt sich an, Auszahlung alle 60 min
#   IDLE_SESSION_CAP_S : nach 8 h Idle in EINER Sitzung ist das Maximum
#                        erreicht -> Einkommen wird eingefroren (HUD zeigt
#                        "MAXIMUM ERREICHT"). Der Offline-Bericht bleibt
#                        separat bei 60 % Effizienz / 8 h Deckel.
IDLE_PAYOUT_S = 3600
IDLE_SESSION_CAP_S = 8 * 3600


def load_enemy_image(enemy_type, state="idle"):
    # ANIMATION: existiert eine Frame-Sequenz fuer den Zustand, gewinnt
    # sie gegenueber dem statischen Sprite (Drache: idle/ + attack/).
    frames = load_enemy_anim(enemy_type, state)
    if frames:
        return frames[_enemy_anim_idx(enemy_type, state)]
    if enemy_type in enemy_images:
        return enemy_images[enemy_type]
    path = os.path.join(ENEMY_FOLDER, f"enemy_{enemy_type}.png")
    try:
        img = pygame.image.load(path).convert_alpha()
        rect = img.get_bounding_rect()
        cropped = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        cropped.blit(img, (0, 0), rect)
        target_w = ENEMY_IMG_W.get(enemy_type, 70)
        target_h = int(cropped.get_height() * (target_w / cropped.get_width()))
        scaled = pygame.transform.smoothscale(cropped, (target_w, target_h))
        enemy_images[enemy_type] = scaled
        return scaled
    except Exception:
        # Bewusst still: Fehlendes Gegner-Bild ist erwartet (nicht jeder
        # Typ hat eine eigene Datei) -> Magenta-Platzhalter als Rueckfall.
        surf = pygame.Surface((40, 40), pygame.SRCALPHA)
        pygame.draw.circle(surf, MAGENTA, (20, 20), 20)
        enemy_images[enemy_type] = surf
        return surf


# PAKET 8.8c: DRACHEN-MAUL-ZUSTAND. Der Eisdrache hat jetzt ZWEI Sprites:
#   enemy_dragon.png          = Maul OFFEN   (nur waehrend Angriffen)
#   enemy_dragon_closed.png   = Maul ZU      (Normalflug) - vorher "blieb
#     die Schnauze permanent offen", was ungewollt dumm aussah.
# pve_system setzt enemy.mouth_open; die Zeichnung waehlt das passende
#   Sprite (gleiche Zielhoehe -> kein Groessen-Sprung beim Wechsel).
_enemy_variant_images = {}


def load_enemy_variant(enemy_type, suffix):
    """Laedt enemy_<typ><suffix>.png als ZUSTANDS-Variante (z. B. Drachen-
    maul zu). Skaliert auf DIESELBE HOEHE wie das Haupt-Sprite (ENEMY_IMG_W
    auf den Haupt-Sprite angewandt) - so springt beim Wechsel nichts.
    Gecacht je (Typ, Suffix); fehlt die Datei, greift das Haupt-Sprite
    zurueck."""
    key = (enemy_type, suffix)
    if key in _enemy_variant_images:
        return _enemy_variant_images[key]
    # IDLE-ANIMATION: laeuft eine Animation, uebernimmt sie ALLE Zustands-
    # Varianten (auch "Maul zu") - kein Mischbetrieb zwischen neuem
    # Animations-Look und altem Standbild.
    if load_enemy_anim(enemy_type):
        return load_enemy_image(enemy_type)
    path = os.path.join(ENEMY_FOLDER, f"enemy_{enemy_type}{suffix}.png")
    try:
        ref = load_enemy_image(enemy_type)          # Referenz-Hoehe
        ref_h = ref.get_height()
        img = pygame.image.load(path).convert_alpha()
        rect = img.get_bounding_rect()
        cropped = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        cropped.blit(img, (0, 0), rect)
        target_w = max(8, int(cropped.get_width() * ref_h / cropped.get_height()))
        scaled = pygame.transform.smoothscale(cropped, (target_w, ref_h))
        _enemy_variant_images[key] = scaled
        return scaled
    except Exception:
        # Bewusst still: Die Zustands-Variante (z. B. Drachen-Maul zu) darf
        # fehlen -> Haupt-Sprite bleibt gueltiger Rueckfall.
        return load_enemy_image(enemy_type)


# PAKET 8.8a: BOSS-PRAESENZ - vorgerenderte Aura in Boss-Farbe (radialer
# Schein). Wird 1x je Farbe gebaut und 1x je Groesse skaliert (gecacht);
# im Gefecht nur geblittet, der Puls laeuft ueber set_alpha - kein
# Neu-Rendern pro Frame, handyttauglich.
_boss_glow_cache = {}
_boss_glow_scaled = {}


def _boss_glow(col):
    """Radialer Schein (256px) in der Boss-Farbe - 1x pro Farbe gebaut."""
    if col in _boss_glow_cache:
        return _boss_glow_cache[col]
    d = 256
    surf = pygame.Surface((d, d), pygame.SRCALPHA)
    steps = 26
    for i in range(steps, 0, -1):
        r = max(2, int(d * 0.5 * i / steps))
        a = int(165 * (1.0 - i / steps) ** 1.7)
        pygame.draw.circle(surf, (col[0], col[1], col[2], a),
                           (d // 2, d // 2), r)
    _boss_glow_cache[col] = surf
    return surf


# PAKET 8.8b: EIS-ATEM (Eisdrache) - Rendering. AUFTRAG DRACHEN-
# STRAHL-FIX (Nutzer: "Der Strahl wird ab der Mitte animiert - sieht
# schlecht aus. Der Strahl vom PNG muesste weitergefuehrt werden."):
# Der Strahl ist jetzt EIS-BLAU (passt zum Kunstwerk der Attack-
# Frames), startet GENAU am Maul bzw. setzt am PNG-Strahl-Ende
# (Frame-Rand) an und wird bis zum Schiff WEITERGEFUEHRT. Ablauf:
#   1) Polylinie: Maul -> Frame-Rand (im Kunstwerk-Winkel) -> mit
#      weicher Winkel-Anpassung in die eingefrorene Atem-Richtung
#   2) 3 Schichten (aussen blau, Mitte hellblau, Kern weiss) mit
#      Flackern als Polygon-Streifen um die Polylinie
#   3) additive Eis-Flares an Maul, Uebergang und Einschlag
_beam_tmp = None


def _dragon_sprite_geom(boss, T, s, now_ms, ship_x):
    """Gemeinsame Geometrie fuer Maul-Glow und Strahl (Screen-px):
    (maul, rand, art_ang, img_w, img_h). Der Drache schaut immer zum
    Schiff -> horizontal gespiegelt (enemy_rotated); die gemessenen
    Anker folgen dem Spiegel-Flag. Der zeichnerische Bob ist identisch
    zur Gegner-Schleife (Boss-Schweben), damit Maul/Strahl am Sprite
    kleben."""
    bx, by = T(boss.x, boss.y)
    by += math.sin(now_ms * 0.0021 + boss.x * 0.13) * 4.0 * s   # Bob wie Draw
    flipped = ship_x < boss.x
    frames = load_enemy_anim("dragon", "attack")
    atk = _dragon_atk_state(boss)
    if atk and frames:
        dimg = frames[0]
        mfx, mfy = DRAGON_ATK_MOUTH_FRAC
    else:
        dimg = load_enemy_image("dragon")
        mfx, mfy = (DRAGON_IDLE_MOUTH_FRAC if load_enemy_anim("dragon")
                    else DRAGON_STATIC_MOUTH_FRAC)
    img_w = dimg.get_width() * s
    img_h = dimg.get_height() * s
    fx = 1.0 - mfx if flipped else mfx
    maul = (bx + (fx - 0.5) * img_w, by + (mfy - 0.5) * img_h)
    # PNG-Strahl-Ende am Frame-Rand (nur mit Attack-Frames existent)
    rand = (bx + (-0.5 if flipped else 0.5) * img_w,
            by + (DRAGON_ATK_EDGE_Y_FRAC - 0.5) * img_h)
    # Kunstwerk-Winkel: ungespiegelt zeigt der Strahl leicht nach
    # OBEN rechts (-tilt); gespiegelt links leicht nach oben.
    art_ang = ((math.pi + DRAGON_ATK_ART_TILT) if flipped
               else -DRAGON_ATK_ART_TILT)
    return maul, rand, art_ang, img_w, img_h


def _dragon_mouth_pos(boss, T, s, now_ms, ship_x=None):
    """Maul-Position des (geflippten) Drachen-Sprites in Screen-px -
    gemeinsame Basis fuer Atem-Telegraf, GLUTBOMBEN-Telegraf und
    Bomben-Abschuss-Optik. GEMESSENE Anker statt der alten 44 %-
    Pauschale, die den Effekt "ab der Mitte" verursachte. Ohne Schiff-
    Info (ship_x=None) gilt die Normal-Situation "Schiff links vom
    Drachen" -> gespiegelt (wie beim alten Renderer)."""
    maul, _rand, _art, img_w, img_h = _dragon_sprite_geom(
        boss, T, s, now_ms,
        (-1e9 if ship_x is None else ship_x))   # -1e9 -> immer gespiegelt
    return maul[0], maul[1], img_w, img_h


def _beam_strip(pts, half_w, taper=0.80):
    """Polygon-Streifen um eine Polylinie (Strahlkoerper): an der
    Wurzel schmal anlaufend (Maul), in der Mitte voll, am Ende auf
    `taper` verjuengt. Punkte in Screen-px."""
    n = len(pts)
    if n < 2:
        return [(pts[0][0] - half_w, pts[0][1]),
                (pts[0][0] + half_w, pts[0][1])]
    links, rechts = [], []
    for i, (x, y) in enumerate(pts):
        if i == 0:
            dx_, dy_ = pts[1][0] - x, pts[1][1] - y
        else:
            dx_, dy_ = x - pts[i - 1][0], y - pts[i - 1][1]
        L = math.hypot(dx_, dy_) or 1.0
        nx_, ny_ = -dy_ / L, dx_ / L
        # Breiten-Profil: Mund 0.55 -> voll (ab Punkt 2) -> taper am Ende
        w_in = half_w * (0.55 + 0.45 * min(1.0, i / 2.0))
        w_out = w_in * (1.0 - (1.0 - taper) * (i / max(1, n - 1)))
        links.append((x + nx_ * w_out, y + ny_ * w_out))
        rechts.append((x - nx_ * w_out, y - ny_ * w_out))
    return links + rechts[::-1]


def _draw_dragon_breath(surface, boss, T, s, ship_x, ship_y, now_ms):
    """Zeichnet Telegraf (Maul laedt Eis auf + flackernde Ziellinie)
    und den brennenden Eis-Strahl, der den PNG-Strahl der Attack-
    Frames am Frame-Rand WEITERFUEHRT bis zum Schiff. Pure Optik -
    Schaden/Logik liegen in pve_system._dragon_breath."""
    global _beam_tmp
    maul, rand, art_ang, img_w, img_h = _dragon_sprite_geom(
        boss, T, s, now_ms, ship_x)
    mx, my = maul

    if boss.breath_phase == 1:
        # --- TELEGRAF: Eis glimmt im Maul auf + flackernde Ziellinie ---
        prog = 1.0 - max(0.0, boss.breath_t) / pve_sys.BREATH_TELEGRAPH_S
        ang = math.atan2(ship_y - boss.y, ship_x - boss.x)
        glow = _boss_glow((150, 205, 255))
        gr = int(u(10) + prog * u(26) + 2 * math.sin(now_ms * 0.03))
        if gr > 6:
            gs = pygame.transform.smoothscale(glow, (gr, gr))
            gs.set_alpha(int(90 + 150 * prog))
            surface.blit(gs, gs.get_rect(center=(int(mx), int(my))))
        # dünne Warnlinie (flackert, macht die Richtung lesbar)
        if math.sin(now_ms * 0.021) > -0.55:
            ex_ = mx + math.cos(ang) * u(210)
            ey_ = my + math.sin(ang) * u(210)
            pygame.draw.line(surface, (150, 200, 255),
                             (int(mx), int(my)), (int(ex_), int(ey_)), 2)
        return

    # --- STRAHL AKTIV: PNG-Strahl weiterfuehren ---
    ang = boss.breath_ang
    rage = getattr(boss, "enraged", False)
    use_png = (bool(_dragon_atk_state(boss))
               and bool(load_enemy_anim("dragon", "attack")))
    # Endpunkt wie die Schadens-Logik (Boss-Mitte + BREATH_RANGE in
    # Atem-Richtung), visuell aber am Schiff "aufgesetzt" (+45 px
    # Aufschlag), damit der Strahl IM Schiff endet und nicht 200 px
    # dahinter ins Leere brennt.
    pts = [T(x, y) for x, y in pve_sys.dragon_beam_points(boss)]
    ex_, ey_ = pts[-1]

    W, H = surface.get_size()
    if _beam_tmp is None or _beam_tmp.get_size() != (W, H):
        _beam_tmp = pygame.Surface((W, H), pygame.SRCALPHA)
    _beam_tmp.fill((0, 0, 0, 0))
    # Halbbreite am Ansatz = GEMESSENE PNG-Strahlbreite am Frame-Rand
    w0 = DRAGON_ATK_HALFW_FRAC * img_h if use_png else 7.0 * s
    # EIS-FARBEN (Kunstwerk: weisser Kern, hellblauer Mantel, blauer
    # Schein) - vorher Feuer-Rot/Orange, das zum Eisdrachen passte wie
    # eine Dampfheizung zum Igloo.
    layers = (((80, 140, 225), 62, 3.30),
              ((150, 205, 255), 135, 1.95),
              ((238, 248, 255), 235, 1.00))
    for i, (col, alpha, wm) in enumerate(layers):
        wf = w0 * wm * (0.86 + 0.14 * math.sin(now_ms * 0.031 + i * 2.1))
        if rage:
            wf *= 1.22
        pygame.draw.polygon(_beam_tmp, (col[0], col[1], col[2], alpha),
                            _beam_strip(pts, wf))
    # abgerundete Strahlspitze am Einschlag
    pygame.draw.circle(_beam_tmp, (238, 248, 255, 235),
                       (int(ex_), int(ey_)), max(3, int(w0)))
    surface.blit(_beam_tmp, (0, 0))

    # Maul-Flare (additiv): Strahl "klebt" optisch am Kunstwerk-Maul
    glow = _boss_glow((170, 215, 255))
    gr = int(u(21) + 3 * math.sin(now_ms * 0.028))
    gs = pygame.transform.smoothscale(glow, (gr, gr))
    surface.blit(gs, gs.get_rect(center=(int(mx), int(my))),
                 special_flags=pygame.BLEND_ADD)
    if use_png:
        # Uebergangs-Flare am Frame-Rand: kaschiert den Knick zwischen
        # Kunstwerk-Steigung und eingefrorener Atem-Richtung (bewusst
        # kleiner als das Maul-Flare -> wirkt wie ein Energie-Knoten,
        # nicht wie eine zweite Kugel)
        gr2 = int(u(11) + 2 * math.sin(now_ms * 0.033))
        gs2 = pygame.transform.smoothscale(glow, (gr2, gr2))
        surface.blit(gs2, gs2.get_rect(center=(int(rand[0]), int(rand[1]))),
                     special_flags=pygame.BLEND_ADD)
    # Eisiger Einschlag am Schiff
    glow_i = _boss_glow((190, 225, 255))
    gri = int(u(30) + 4 * math.sin(now_ms * 0.037))
    gsi = pygame.transform.smoothscale(glow_i, (gri, gri))
    surface.blit(gsi, gsi.get_rect(center=(int(ex_), int(ey_))),
                 special_flags=pygame.BLEND_ADD)


# PAKET 8.8c: ZUSATZ-ANGRIFFE rendern - GLUTBOMBEN (Telegraf-Marken +
# bogenfliegende Kometen mit Glut-Schweif) und EISSPIESSE (Warnringe +
# Spalten-Markierung am Boden, aufsteigende Eissäulen). Pure Optik -
# Logik/Schaden liegen in pve_system (boss_bombs / boss_spikes).
def _boss_bomb_pos(b, k):
    """Position der Bombe bei Bahnfortschritt k (0..1) - Welt-px."""
    wx = b.sx + (b.tx - b.sx) * k
    wy = b.sy + (b.ty - b.sy) * k - pve_sys.BOMB_ARC_H * 4.0 * k * (1.0 - k)
    return wx, wy


def _draw_boss_attacks(surface, combat, T, s, now_ms, ship_x=None, ship_y=270.0):
    for enemy in combat.enemies:
        if not enemy.is_boss:
            continue
        special = getattr(enemy, "dreadmaw_state", None)
        if enemy.enemy_type == "dreadmaw_behemoth" and special and special.action == "drain":
            if special.stage == "prepare":
                ax, ay = T(*special.origin)
                bx, by = T(*special.target)
                pygame.draw.line(surface, (126, 181, 65), (int(ax), int(ay)),
                                 (int(bx), int(by)), max(1, int(2 * s)))
                pygame.draw.circle(surface, (180, 236, 91), (int(bx), int(by)),
                                   max(3, int(14 * s)), max(1, int(2 * s)))
                text(surface, "SCHILDIMPULS UNTERBRICHT", F(max(9, int(11*s))),
                     (190, 245, 110), (int(bx), int(by - 20*s)), anchor="midbottom")
        if enemy.enemy_type == "spire_walker":
            state = getattr(enemy, "spire_state", "rest")
            cfg = pve_sys.SPIRE_WALKER_COMBAT
            if state == "charging":
                attack = getattr(enemy, "active_attack", None)
                progress = min(1.0, max(0.0, getattr(attack, "elapsed", 0.0)
                                        / max(.001, cfg["charge_seconds"])))
                start_x = enemy.x + (-1.0 if enemy.spire_aim_x < enemy.x else 1.0) * 28.0
                start_y = enemy.y - 12.0
                end_x = start_x + math.cos(enemy.spire_aim_angle) * cfg["weapon_length"]
                end_y = start_y + math.sin(enemy.spire_aim_angle) * cfg["weapon_length"]
                sx, sy = T(start_x, start_y); ex, ey = T(end_x, end_y)
                pulse = .65 + .35 * math.sin(now_ms * .025)
                interruptible = bool(attack and attack.can_interrupt_now)
                color = ((70, 235, 255) if interruptible else (90, 165, 220))
                pygame.draw.line(surface, (28, 72, 100), (int(sx), int(sy)),
                                 (int(ex), int(ey)), max(4, int(cfg["weapon_width"] * s)))
                pygame.draw.line(surface, color, (int(sx), int(sy)), (int(ex), int(ey)),
                                 max(1, int((2 + progress * 3) * s)))
                pygame.draw.circle(surface, (135, 250, 255), (int(ex), int(ey)),
                                   max(6, int((9 + 3 * pulse) * s)), max(1, int(2 * s)))
            elif state == "firing":
                start_x = enemy.x + (-1.0 if enemy.spire_aim_x < enemy.x else 1.0) * 28.0
                start_y = enemy.y - 12.0
                end_x = start_x + math.cos(enemy.spire_aim_angle) * cfg["weapon_length"]
                end_y = start_y + math.sin(enemy.spire_aim_angle) * cfg["weapon_length"]
                from boss_fx import draw as draw_boss_fx
                center = T((start_x + end_x) / 2, (start_y + end_y) / 2)
                right = end_x > start_x
                angle = (math.degrees(math.atan2(start_y-end_y, end_x-start_x)) if right
                         else math.degrees(math.atan2(end_y-start_y, start_x-end_x)))
                progress = 1. - enemy.spire_timer / max(.001, cfg["weapon_active_seconds"])
                draw_boss_fx(surface, "spire_beam", center,
                             (cfg["weapon_length"] * s, cfg["weapon_width"] * s),
                             max(0., progress), right=right, angle=angle)
            elif state == "stomp_telegraph":
                tx, ty = T(enemy.spire_stomp_x, enemy.spire_stomp_y)
                radius = int(cfg["stomp_radius"] * s)
                pulse = .65 + .35 * math.sin(now_ms * .02)
                pygame.draw.circle(surface, (255, 164, 92), (int(tx), int(ty)),
                                   max(8, int(radius * pulse)), max(2, int(2 * s)))
                pygame.draw.circle(surface, (255, 218, 164), (int(tx), int(ty)),
                                   max(3, int(5 * s)), 1)
            if enemy.spire_stomp_flash_t > 0:
                tx, ty = T(enemy.spire_stomp_x, enemy.spire_stomp_y)
                pygame.draw.circle(surface, (255, 196, 125), (int(tx), int(ty)),
                                   max(2, int(cfg["stomp_radius"] * s)),
                                   max(1, int(3 * s)))
        if enemy.enemy_type == "colossal_armadillo":
            arm_state = getattr(enemy, "armadillo_state", "approach")
            bx, by = T(enemy.x, enemy.y)
            radius = max(10, int(pve_sys.BOSS_HIT_R["colossal_armadillo"] * s))
            pulse = .5 + .5 * math.sin(now_ms * .018)
            if arm_state in ("approach", "guarded", "windup"):
                # Muted green shell outline communicates the closed-armor
                # damage window without covering boss telegraphs elsewhere.
                inset = max(2, int((8 + pulse * 2) * s))
                pygame.draw.ellipse(
                    surface, (113, 174, 108),
                    (int(bx - radius - inset), int(by - radius * .72 - inset),
                     2 * (radius + inset), int(2 * (radius * .72 + inset))),
                    max(1, int(2 * s)))
            elif arm_state == "recovery":
                pygame.draw.ellipse(
                    surface, (255, 190, 100),
                    (int(bx - radius - 7 * s), int(by - radius * .72 - 7 * s),
                     2 * (radius + int(7 * s)),
                     int(2 * (radius * .72 + 7 * s))), max(2, int(3 * s)))
            if arm_state == "windup":
                lane_y = float(getattr(enemy, "armadillo_roll_lane_y", enemy.y))
                target_x = float(getattr(enemy, "armadillo_roll_target_x", enemy.x))
                line_start_x = enemy.x - pve_sys.BOSS_HIT_R["colossal_armadillo"]
                sx, sy = T(line_start_x, lane_y)
                tx, ty = T(target_x, lane_y)
                color = (255, 191, 93)
                pygame.draw.line(surface, color, (int(sx), int(sy)),
                                 (int(tx), int(ty)), max(2, int(3 * s)))
                pygame.draw.circle(surface, (255, 226, 154), (int(tx), int(ty)),
                                   max(5, int(11 * s)), max(2, int(2 * s)))
            elif arm_state == "rolling":
                lane_x, lane_y = T(enemy.x, enemy.y)
                for trail in range(3):
                    yoff = int((trail - 1) * 9 * s)
                    trail_start = radius + int((12 + trail * 7) * s)
                    trail_end = radius + int((34 + trail * 9) * s)
                    pygame.draw.line(
                        surface, (154, 222, 105),
                        (int(lane_x + trail_start), int(lane_y + yoff)),
                        (int(lane_x + trail_end), int(lane_y + yoff)),
                        max(1, int(2 * s)))
        if enemy.boss_attack_phase == "telegraph" and enemy.boss_attack_timer > 0:
            attack = next((a for a in pve_sys.BOSS_ATTACKS.get(enemy.enemy_type, ())
                           if a["name"] == enemy.boss_attack_key), None)
            if attack:
                bx, by = T(enemy.x, enemy.y)
                aim_x, aim_y = T(ship_x if ship_x is not None else 100.0, ship_y)
                pulse = .5 + .5 * math.sin(now_ms * .018)
                tele_col = (255, 205, 100) if attack["projectile"] in ("rocket", "laser") else enemy.boss_col
                if attack["pattern"] in ("radial", "spiral", "cross"):
                    radius = int((34 + 12 * pulse) * s)
                    pygame.draw.circle(surface, tele_col, (int(bx), int(by)), radius, 2)
                    pygame.draw.circle(surface, (255, 245, 210), (int(bx), int(by)),
                                       max(2, radius // 3), 1)
                    if attack["pattern"] == "cross":
                        # The cross includes an aimed lane; mark it explicitly
                        # so the player can time the shield impulse to impact.
                        pygame.draw.line(surface, (255, 235, 150),
                                         (int(bx), int(by)),
                                         (int(aim_x), int(aim_y)),
                                         max(2, int(2 * s)))
                else:
                    pygame.draw.line(surface, tele_col, (int(bx), int(by)),
                                     (int(aim_x), int(aim_y)), max(1, int((1 + pulse) * s)))
                    radius = int((15 + 8 * pulse) * s)
                    pygame.draw.circle(surface, tele_col, (int(aim_x), int(aim_y)), radius, 2)
                    pygame.draw.circle(surface, (255, 245, 210), (int(aim_x), int(aim_y)),
                                       max(2, radius // 3), 1)
        # ---------- GLUTBOMBEN: Telegraf ----------
        if enemy.atk_kind == 2 and enemy.atk_t > 0 and (enemy.bomb_marks or []):
            prog = 1.0 - max(0.0, enemy.atk_t) / pve_sys.BOMB_TELEGRAPH_S
            if enemy.enemy_type == "dragon":
                mx, my, _, _ = _dragon_mouth_pos(enemy, T, s, now_ms,
                                                 ship_x=ship_x)
            else:
                mx, my = T(enemy.x, enemy.y)
            glow = _boss_glow((255, 120, 40))
            gr = int(u(8) + prog * u(22) + 2 * math.sin(now_ms * 0.031))
            if gr > 6:
                gs = pygame.transform.smoothscale(glow, (gr, gr))
                gs.set_alpha(int(80 + 150 * prog))
                surface.blit(gs, gs.get_rect(center=(int(mx), int(my))))
            pulse = 0.5 + 0.5 * math.sin(now_ms * 0.012 + enemy.x * 0.7)
            for (tx, ty) in enemy.bomb_marks:
                sx_, sy_ = T(tx, ty)
                rr = int((15 + 9 * pulse) * s)
                pygame.draw.circle(surface, (255, 90, 30),
                                   (int(sx_), int(sy_)), rr, 2)
                pygame.draw.circle(surface, (255, 170, 70),
                                   (int(sx_), int(sy_)),
                                   max(2, int(rr * 0.38)), 1)
                pygame.draw.line(surface, (255, 120, 40),
                                 (int(sx_) - rr - 4, int(sy_)),
                                 (int(sx_) + rr + 4, int(sy_)), 1)
        # ---------- EISSPIESSE: Telegraf ----------
        if enemy.atk_kind == 3 and enemy.atk_t > 0 and (enemy.spike_marks or []):
            prog = 1.0 - max(0.0, enemy.atk_t) / pve_sys.SPIKE_TELEGRAPH_S
            pulse = 0.5 + 0.5 * math.sin(now_ms * 0.014 + enemy.x * 0.5)
            for x in enemy.spike_marks:
                bx_, by_ = T(x, 537.0)
                rr = int((13 + 8 * pulse) * s)
                pygame.draw.circle(surface, (120, 225, 255),
                                   (int(bx_), int(by_)), rr, 2)
                pygame.draw.circle(surface, (60, 140, 190),
                                   (int(bx_), int(by_)),
                                   max(2, int(rr * 0.45)), 1)
                # gestrichelte Spalten-Markierung bis ueber das Schiff hinaus
                y0 = int(by_)
                y1 = int(by_ - (250 + 90 * prog) * s)
                seg = max(4, int(9 * s))
                yy = y1
                while yy < y0:
                    pygame.draw.line(surface, (110, 190, 230),
                                     (int(bx_), yy), (int(bx_), min(y0, yy + seg // 2)), 1)
                    yy += seg

    for x, y, radius, life in getattr(combat, "area_impacts", ()):
        px, py = T(x, y)
        color = (255, int(90 + 100 * min(1., life / .3)), 55)
        pygame.draw.circle(surface, color, (int(px), int(py)), max(2, int(radius * s)),
                           max(1, int(3 * s)))

    # ---------- GLUTBOMBEN: Flug + Impact-Optik ----------
    for b in getattr(combat, "boss_bombs", []):
        k = max(0.0, min(1.0, b.t / b.T))
        sx_, sy_ = T(*_boss_bomb_pos(b, k))
        # Glut-Schweif (3 abklingende Kreise entlang der Bahn zurueck)
        for i in range(1, 4):
            kk = max(0.0, k - i * 0.05)
            dx_, dy_ = T(*_boss_bomb_pos(b, kk))
            r_ = max(2, int((7 - i * 1.7) * s))
            pygame.draw.circle(surface, (255, 90 + 45 * i, 25),
                               (int(dx_), int(dy_)), r_)
        glow = _boss_glow((255, 150, 45))
        gr = int(u(17) + 2 * math.sin(now_ms * 0.027))
        gs = pygame.transform.smoothscale(glow, (gr, gr))
        surface.blit(gs, gs.get_rect(center=(int(sx_), int(sy_))),
                     special_flags=pygame.BLEND_ADD)
        pygame.draw.circle(surface, (255, 235, 170),
                           (int(sx_), int(sy_)), max(2, int(5.5 * s)))

    # ---------- EISSPIESSE: Ausbruch ----------
    for sp in getattr(combat, "boss_spikes", []):
        p = max(0.0, min(1.0, sp.t / pve_sys.SPIKE_RISE_S))
        ease = 1.0 - (1.0 - p) ** 3
        fade = 1.0 if sp.t <= pve_sys.SPIKE_RISE_S else \
            max(0.0, 1.0 - (sp.t - pve_sys.SPIKE_RISE_S) / 0.45)
        a_out = int(150 * fade)
        a_mid = int(205 * fade)
        a_core = int(255 * fade)
        base_sx, base_sy = T(sp.x, 545.0)
        tip_sx, tip_sy = T(sp.x, 545.0 - 600.0 * ease)
        w0 = 26.0 * s * (0.55 + 0.45 * min(1.0, ease * 2.0))
        # außen (dunkles Blau) -> Mitte (Cyan) -> Kern (weiss)
        for col, wm, a_ in (((40, 95, 145), 1.0, a_out),
                            ((120, 225, 255), 0.62, a_mid),
                            ((235, 250, 255), 0.28, a_core)):
            half = w0 * wm
            pygame.draw.polygon(surface, (col[0], col[1], col[2], a_), [
                (base_sx - half, base_sy),
                (base_sx - half * 0.55, base_sy + (tip_sy - base_sy) * 0.45),
                (tip_sx, tip_sy),
                (base_sx + half * 0.55, base_sy + (tip_sy - base_sy) * 0.45),
                (base_sx + half, base_sy)])
        # heller Boden-Glow an der Bruchstelle
        glow = _boss_glow((140, 220, 255))
        gr = int(u(15) + 3 * math.sin(now_ms * 0.03))
        gs = pygame.transform.smoothscale(glow, (gr, gr))
        gs.set_alpha(int(120 * fade))
        surface.blit(gs, gs.get_rect(center=(int(base_sx), int(base_sy))),
                     special_flags=pygame.BLEND_ADD)


def load_module_image(module_key, level):
    cache_key = f"{module_key}_{level}"
    if cache_key in module_images:
        return module_images[cache_key]
    path = os.path.join(MODULE_FOLDER, f"{module_key}_lvl_{level}.png")
    try:
        img = pygame.image.load(path).convert_alpha()
        rect = img.get_bounding_rect()
        cropped = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        cropped.blit(img, (0, 0), rect)
        target_w = 40
        target_h = int(cropped.get_height() * (target_w / cropped.get_width()))
        scaled = pygame.transform.smoothscale(cropped, (target_w, target_h))
        module_images[cache_key] = scaled
        return scaled
    except Exception:
        # Das Repository enthaelt keine separaten modules/-Levelicons.
        # Ein markierter, gleichmaessiger Glyph-Fallback haelt jedes Modul
        # unterscheidbar, ohne die Werft oder Spielwerte zu beeinflussen.
        surf = pygame.Surface((40, 40), pygame.SRCALPHA)
        pygame.draw.rect(surf, (15, 24, 40), (0, 0, 40, 40), border_radius=7)
        accents = {
            "kanonen": MAGENTA, "schild": CYAN, "huelle": ICE,
            "reaktor": VIOLET, "antrieb": AMBER, "hangar": GREEN,
            "radar": (168, 196, 232), "reparatur": WHITE,
        }
        glyphs = {"kanonen": "W", "schild": "S", "huelle": "H",
                  "reaktor": "R", "antrieb": "A", "hangar": "D",
                  "radar": "R", "reparatur": "+"}
        accent = accents.get(module_key, CYAN)
        pygame.draw.rect(surf, accent, (1, 1, 38, 38), 1, border_radius=7)
        glyph = pygame.font.SysFont(None, 23, bold=True).render(
            glyphs.get(module_key, "?"), True, accent)
        surf.blit(glyph, glyph.get_rect(center=(20, 19)))
        module_images[cache_key] = surf
        return surf


# PAKET 7E: Verfuegbare Kanonen-Bildstufen im Ordner (1x scannen, cachen).
_kan_avail_cache = {}


def _available_kanonen_levels():
    if "lvls" not in _kan_avail_cache:
        lvls = set()
        try:
            for f in os.listdir(KANONEN_FOLDER):
                n = f.lower()
                if n.startswith("kanonen_lvl_") and n.endswith(".png"):
                    try:
                        lvls.add(int(n[len("kanonen_lvl_"):-4]))
                    except ValueError as e:
                        _log.warning("Kanonen-Bildname ohne Levelnummer ueberlesen: %s (%s)",
                                     f, e)
        except OSError as e:
            _log.warning("Kanonen-Ordner nicht lesbar: %s", e)
        _kan_avail_cache["lvls"] = lvls
    return _kan_avail_cache["lvls"]


def _resolve_kanonen_level(level):
    """PAKET 7E: Waffen-Stufe auf vorhandene Bildstufe abbilden
    (1-12 geklemmt; fehlt das Bild, naechstniedrigere Stufe nutzen)."""
    lvl = max(1, min(SHIP_MAX_LEVEL, int(level)))
    avail = _available_kanonen_levels()
    while lvl > 1 and avail and lvl not in avail:
        lvl -= 1
    return lvl


def load_kanonen_image(level):
    lvl = _resolve_kanonen_level(level)
    if lvl in kanonen_images:
        return kanonen_images[lvl]
    path = os.path.join(KANONEN_FOLDER, f"kanonen_lvl_{lvl}.png")
    try:
        img = pygame.image.load(path).convert_alpha()
        rect = img.get_bounding_rect()
        cropped = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        cropped.blit(img, (0, 0), rect)
        target_w = 25
        target_h = int(cropped.get_height() * (target_w / cropped.get_width()))
        scaled = pygame.transform.smoothscale(cropped, (target_w, target_h))
        kanonen_images[lvl] = scaled
        return scaled
    except Exception:
        # Bewusst still: Fehlende Kanonen-Stufe ist erwartet ->
        # 25x25-Platzhalter (loest _resolve_kanonen_level schon vorher).
        surf = pygame.Surface((25, 25), pygame.SRCALPHA)
        kanonen_images[lvl] = surf
        return surf


# =====================================================================
# AUFTRAG WERFT-INTEGRATION: Modulgrafiken am Schiff (NUR Werft-Ansicht)
# ---------------------------------------------------------------------
# Die Ordner antrieb/, radar/, hangar/ und drohnen/ enthalten die vom
# Nutzer gelieferten PNGs: radar als rada_lvl_N.png (1..14), die
# uebrigen mit generischen Gemini-/Sheet-Dateinamen in Download-
# Reihenfolge (Basisbild, dann (1), (2), ... numerisch). Es werden
# AUSSCHLIESSLICH diese vorhandenen Assets benutzt - keine Ersatz-
# grafiken. Fehlt ein Bild, liefert der Loader None und die Werft
# zeichnet an dieser Stelle einfach nichts (Zustand wie bisher).
#
# Positionen/Groessen stehen in WERFT_LAYOUT relativ zum Schiffs-
# rechteck (UV 0..1 je Schiffsstufe) - keine absoluten Bildschirm-
# koordinaten. Der Kanonen-Anker wird direkt aus der vorhandenen
# Waffenposition CANNON_OFFSETS abgeleitet, damit Werft und Gefecht
# denselben Geschuetzstandort zeigen.
# =====================================================================
ANTRIEB_FOLDER = _folder("antrieb", r"C:\Users\bsahi\Desktop\corridorSlayers\DS4\antrieb")
RADAR_FOLDER = _folder("radar", r"C:\Users\bsahi\Desktop\corridorSlayers\DS4\radar")
HANGAR_FOLDER = _folder("hangar", r"C:\Users\bsahi\Desktop\corridorSlayers\DS4\hangar")
DRONEN_FOLDER = _folder("drohnen", r"C:\Users\bsahi\Desktop\corridorSlayers\DS4\drohnen")

_part_files_cache = {}
_part_img_cache = {}
_werft_scaled_cache = {}
_werft_hull_cache = {}


def _werft_scaled(img, asset_key, size):
    """Gecachte Modul-Skalierung fuer die Werft, begrenzt auf 96 Varianten."""
    size = (max(2, int(size[0])), max(2, int(size[1])))
    key = (asset_key, size)
    scaled = _werft_scaled_cache.get(key)
    if scaled is None:
        if len(_werft_scaled_cache) >= 96:
            _werft_scaled_cache.clear()
        scaled = pygame.transform.smoothscale(img, size)
        _werft_scaled_cache[key] = scaled
    return scaled


def _nat_filename_key(fname):
    """Natuerliche Sortierung: Basisbild zuerst, danach (1), (2), ...
    numerisch - '(10)' kommt NACH '(2)' (os.listdir wuerde sonst
    '(1), (10), (11), (2)' liefern und das Level-Mapping verschieben)."""
    stem = os.path.splitext(fname)[0].rstrip()
    if stem.endswith(")"):
        i = stem.rfind("(")
        if i >= 0 and stem[i + 1:-1].isdigit():
            return (1, int(stem[i + 1:-1]))
    return (0, 0)


def _part_files(folder):
    """PNG-Namen eines Modul-Ordners in natuerlicher Reihenfolge
    (Download-Reihenfolge = Level 1..N), einmalig gescannt + gecacht."""
    names = _part_files_cache.get(folder)
    if names is None:
        try:
            names = [f for f in os.listdir(folder) if f.lower().endswith(".png")]
        except OSError as e:
            _log.warning("Werft-Asset-Ordner nicht lesbar: %s (%s)", folder, e)
            names = []
        names.sort(key=_nat_filename_key)
        _part_files_cache[folder] = names
    return names


def _load_part_crop(folder, fname):
    """Original-Zuschnitt (get_bounding_rect) eines Werft-Assets.
    Transparenz und Seitenverhaeltnis bleiben unveraendert; skaliert
    wird erst zur Laufzeit relativ zum Schiffsrechteck."""
    key = (folder, fname)
    if key in _part_img_cache:
        return _part_img_cache[key]
    img = None
    try:
        raw = pygame.image.load(os.path.join(folder, fname)).convert_alpha()
        rect = raw.get_bounding_rect()
        img = pygame.Surface((max(1, rect.width), max(1, rect.height)),
                             pygame.SRCALPHA)
        img.blit(raw, (0, 0), rect)
    except Exception as e:
        _log.warning("Werft-Asset nicht ladbar: %s/%s (%s)", folder, fname, e)
        img = None
    _part_img_cache[key] = img
    return img


def load_werft_hull_image(level, folder):
    """Liefert den transparenten Rumpf in Originalauflösung für die Werft.

    fortress_2d skaliert das Kampfbild bewusst auf 160 px Breite. Die Werft
    braucht dagegen die vorhandene PNG-Auflösung, damit das große Schiff
    nicht sichtbar hochskaliert und weichgezeichnet wird.
    """
    lvl = max(1, int(level))
    while lvl > 1 and not os.path.isfile(os.path.join(folder, f"ship_lvl_{lvl}.png")):
        lvl -= 1
    key = ("werft_hull", os.path.abspath(folder), lvl)
    if key in _werft_hull_cache:
        return _werft_hull_cache[key]
    img = None
    try:
        raw = pygame.image.load(os.path.join(folder, f"ship_lvl_{lvl}.png")).convert_alpha()
        bounds = raw.get_bounding_rect()
        img = pygame.Surface((max(1, bounds.w), max(1, bounds.h)), pygame.SRCALPHA)
        img.blit(raw, (0, 0), bounds)
    except Exception as exc:
        _log.warning("Werftrumpf nicht ladbar: Stufe %s (%s)", lvl, exc)
    _werft_hull_cache[key] = img
    return img


def _generic_part_image(folder, level):
    """Level -> generisches Modul-PNG (antrieb/hangar/drohnen).
    Die natuerlich sortierten Dateien bilden die Level 1..N ab;
    Stufen ueber N nutzen das letzte Bild (naechstniedrigere Logik)."""
    files = _part_files(folder)
    if not files:
        return None
    idx = min(len(files) - 1, max(0, int(level) - 1))
    return _load_part_crop(folder, files[idx])


def load_antrieb_image(level):
    """Antriebsblock-PNG fuer die Werft (Level 1..12+ -> vorhandene Dateien)."""
    return _generic_part_image(ANTRIEB_FOLDER, level)


# Neue, levelgenau benannte Antriebs-Sprites (Ebenen-Export LVL 1-12).
# Die Quelldateien sind bereits korrekt ausgerichtet: Flamme oben-links,
# Gehaeuse unten-rechts. Deshalb KEIN horizontales Spiegeln.
ENGINE_SPRITE_FOLDER = os.path.join(
    _BASE, "antriebe", "Antriebsgrafiken_LVL1-12"
)
# Gemeinsame Groessennorm aller drei Ansichten (Werft, Idle, Kampagne):
# FORTRESS_NORM_W = normierte Schiffsbreite in Welt-Einheiten (Fortress
# target_width), ENGINE_SHIP_SCALE = Faktor der meta-Skalierung, mit dem
# die Sprite-Zelle relativ zur Schiffsbreite gezeichnet wird. Ergebnis:
# Die Engine-Sprites werden bewusst gross gezeichnet; die Progression
# der 12 Asset-Stufen bleibt erhalten.
FORTRESS_NORM_W = 160   # = Fortress.target_width (fortress_2d.py, Instanz-Attribut)
ENGINE_SHIP_SCALE = 1.0
_engine_sprite_meta = None
_engine_sprite_cache = {}
_engine_render_cache = {}


def _load_engine_sprite_data(level):
    """Laedt Body sowie 8 Flame-/Glow-Frames aus dem Ebenen-Export."""
    global _engine_sprite_meta
    lvl = max(1, min(15, int(level)))
    if lvl in _engine_sprite_cache:
        return _engine_sprite_cache[lvl]
    try:
        if _engine_sprite_meta is None:
            with open(os.path.join(ENGINE_SPRITE_FOLDER, "meta.json"),
                      "r", encoding="utf-8") as fh:
                _engine_sprite_meta = json.load(fh)

        meta = _engine_sprite_meta
        info = meta["stufen"][str(lvl)]
        cell_w = int(meta["zelle"]["breite"])
        cell_h = int(meta["zelle"]["hoehe"])
        frame_count = max(1, int(info.get("frames", meta["zelle"]["frames"])))
        fps = max(1, int(info.get("fps", meta["zelle"]["fps"])))
        prefix = f"engine_lvl{lvl:02d}"
        layer_dir = os.path.join(ENGINE_SPRITE_FOLDER, "ebenen")

        body = pygame.image.load(os.path.join(
            layer_dir, f"{prefix}_body_512x384.png"
        )).convert_alpha()
        flame_sheet = pygame.image.load(os.path.join(
            layer_dir, f"{prefix}_flame_8frames_512x384.png"
        )).convert_alpha()
        glow_sheet = pygame.image.load(os.path.join(
            layer_dir, f"{prefix}_glow_8frames_512x384.png"
        )).convert_alpha()

        expected = (cell_w, cell_h)
        if body.get_size() != expected:
            raise ValueError(f"Body-Groesse {body.get_size()} statt {expected}")
        for label, sheet in (("Flamme", flame_sheet), ("Glow", glow_sheet)):
            if (sheet.get_width() != cell_w or
                    sheet.get_height() < cell_h * frame_count):
                raise ValueError(
                    f"{label}-Sheet {sheet.get_size()} ungueltig fuer "
                    f"{frame_count} Frames"
                )

        def split_frames(sheet):
            return [
                sheet.subsurface((0, i * cell_h, cell_w, cell_h)).copy()
                for i in range(frame_count)
            ]

        anchor = tuple(map(float, info.get("anchor", meta["anker"]["position"])))
        data = {
            "info": {
                "cell": (cell_w, cell_h),
                "frames": frame_count,
                "fps": fps,
                "anchor": {"position": anchor},
                "scale": float(info.get("scale", 0.2635)),
                "body_diag_final": float(info.get("body_diag_final", 92.9)),
            },
            "body": body,
            "frames": split_frames(flame_sheet),
            "glow_frames": split_frames(glow_sheet),
        }
        _engine_sprite_cache[lvl] = data
        return data
    except Exception as exc:
        _log.warning("Neue Antriebsgrafik Level %s nicht ladbar: %s", lvl, exc)
        return None


def draw_engine_sprites(surface, level, hull_edge_pos, scale=1.0, angle=0.0,
                        flame_scale=1.0, glow_scale=1.0):
    """Zeichnet einen vergroesserten Antrieb mit separat skaliertem Glow/Plasma."""
    data = _load_engine_sprite_data(level)
    if data is None:
        return False

    info = data["info"]
    cell_w, cell_h = info["cell"]
    count = len(data["frames"])
    frame_index = int(pygame.time.get_ticks() * info["fps"] / 1000.0) % count
    base_scale = max(0.02, float(scale))
    engine_angle = float(angle)
    anchor_x, anchor_y = info["anchor"]["position"]

    # Die Metadaten enthalten bereits den finalen Skalierungsfaktor.
    # Keine zusaetzliche Vergroesserung aus dem frueheren Grafikprogramm:
    # Body, Flamme und Glow verwenden dieselbe Zellgroesse und denselben
    # Anker, damit der komplette Antrieb zur Schiffsbreite passt.
    layers = (
        (data["glow_frames"][frame_index], base_scale * max(.1, float(glow_scale))),
        (data["frames"][frame_index], base_scale * max(.1, float(flame_scale))),
        (data["body"], base_scale),
    )
    rad = math.radians(engine_angle)
    cos_a, sin_a = math.cos(rad), math.sin(rad)

    for layer, layer_scale in layers:
        size = (
            max(1, int(round(cell_w * layer_scale))),
            max(1, int(round(cell_h * layer_scale))),
        )
        render_key = (id(layer), size, round(engine_angle, 2))
        image = _engine_render_cache.get(render_key)
        if image is None:
            image = layer
            if image.get_size() != size:
                image = pygame.transform.smoothscale(image, size)
            if abs(engine_angle) > 0.001:
                image = pygame.transform.rotate(image, engine_angle)
            if len(_engine_render_cache) >= 128:
                _engine_render_cache.clear()
            _engine_render_cache[render_key] = image

        # Ankerposition fuer jede Ebene separat berechnen. So vergroessern
        # sich Flamme und Glow um denselben Austrittspunkt statt wegzurutschen.
        dx = anchor_x * layer_scale - (cell_w * layer_scale) / 2.0
        dy = anchor_y * layer_scale - (cell_h * layer_scale) / 2.0
        rotated_dx = cos_a * dx + sin_a * dy
        rotated_dy = -sin_a * dx + cos_a * dy
        anchor_screen_x = image.get_width() / 2.0 + rotated_dx
        anchor_screen_y = image.get_height() / 2.0 + rotated_dy
        left = int(round(hull_edge_pos[0] - anchor_screen_x))
        top = int(round(hull_edge_pos[1] - anchor_screen_y))
        surface.blit(image, (left, top))

    return True


def load_hangar_image(level):
    """Hangar-PNG fuer die Werft (Level 1..12+ -> vorhandene Dateien)."""
    return _generic_part_image(HANGAR_FOLDER, level)


def load_drone_image(level):
    """Drohnen-PNG fuer die Werft-Vorschau (Level 1..12+ -> vorhandene Dateien)."""
    return _generic_part_image(DRONEN_FOLDER, level)


_rada_avail_cache = {}


def _available_rada_levels():
    """Vorhandene rada_lvl_N.png-Stufen (1x scannen, cachen)."""
    if "lvls" not in _rada_avail_cache:
        lvls = set()
        try:
            for f in os.listdir(RADAR_FOLDER):
                n = f.lower()
                if n.startswith("rada_lvl_") and n.endswith(".png"):
                    try:
                        lvls.add(int(n[len("rada_lvl_"):-4]))
                    except ValueError as e:
                        _log.warning("Radar-Bildname ohne Levelnummer ueberlesen: %s (%s)",
                                     f, e)
        except OSError as e:
            _log.warning("Radar-Ordner nicht lesbar: %s", e)
        _rada_avail_cache["lvls"] = lvls
    return _rada_avail_cache["lvls"]


def _resolve_rada_level(level):
    """Radar-Stufe auf vorhandenes Bild abbilden (naechstniedrigere Stufe;
    das Bild verschwindet nie, weil der Aufrufer bei None nur nichts zeichnet)."""
    lvl = max(1, int(level))
    avail = _available_rada_levels()
    while lvl > 1 and avail and lvl not in avail:
        lvl -= 1
    return lvl


def load_radar_image(level):
    """Radar-PNG fuer die Werft (volle Aufloesung, Zuschnitt wie gehabt)."""
    lvl = _resolve_rada_level(level)
    return _load_part_crop(RADAR_FOLDER, f"rada_lvl_{lvl}.png")


def load_kanonen_crop(level):
    """Kanonen-PNG in voller Aufloesung fuer die Werft (Originalzuschnitt).
    Das Gefecht bleibt unveraendert bei load_kanonen_image (25 px)."""
    lvl = _resolve_kanonen_level(level)
    key = ("kanonen_crop", lvl)
    if key not in _part_img_cache:
        img = None
        try:
            raw = pygame.image.load(
                os.path.join(KANONEN_FOLDER, f"kanonen_lvl_{lvl}.png")).convert_alpha()
            rect = raw.get_bounding_rect()
            img = pygame.Surface((max(1, rect.width), max(1, rect.height)),
                                 pygame.SRCALPHA)
            img.blit(raw, (0, 0), rect)
        except Exception as e:
            _log.warning("Kanonen-Bild nicht ladbar: lvl %s (%s)", lvl, e)
            img = None
        _part_img_cache[key] = img
    return _part_img_cache[key]


# ---------------------------------------------------------------------
# WERFT-LAYOUT: Positionen/Groessen RELATIV zum Schiffsrechteck.
# Key = geladenes Schiffs-Bild (fortress.level, naechstniedrigere Stufe).
#   engine  : (ux, uy) HULL-ANSCHLUSSPUNKT des Antriebs; hier sitzt der
#             Koerper-Anker (336,200) aus meta.json - Gehaeuse ragt
#             hinter die Heckkante, Flamme spritzt nach links-oben.
#             Diese UV nutzt AUCH das Gefecht/Idle (_engine_anchor_offset).
#   engine_w: Fallback-Breite (alte antrieb-PNGs) als Anteil der
#             Schiffs-BREITE; die neuen Sprites skalieren ueber die
#             einheitliche Formel meta.scale * ENGINE_SHIP_SCALE.
#   engine_angle: Pygame-Drehwinkel des Antriebs (Standard 0.0: die
#             neuen Sprites sind bereits passend zur Diagonal-Heck-
#             ausrichtung exportiert; kein Spiegeln, kein Drehen).
#   radar   : (ux, uy) FUSSPUNKT der Radarantenne (midbottom-Anker) auf
#             dem Heckaufbau; radar_h = Zielhoehe als Anteil der
#             Schiffs-HOEHE (klein! feste Schiffsantenne, kein Funkturm).
#   hangar  : (ux, uy) MITTE der vorhandenen Hangar-Aussparung im Rumpf;
#             hangar_w/hangar_hmax = Zielgroesse als Anteil von
#             Schiffs-Breite/Hoehe (der Rumpfrand rahmt die Grafik ein).
#   drone_* : Parkpositionen der Drohnen RELATIV zur Hangarbox
#             (dx, dy = Anteil von Hangarbreite/-hoehe), drone_w =
#             Drohnenbreite als Anteil der Schiffs-BREITE.
#   cannon_w: obsolete legacy field; the current weapon size and position
#             are defined per hull in ship_hardpoints.py.
#   hotspots: UV-Anker der Modul-Hotspots (Zeichnen UND Hit-Test nutzen
#             dieselbe Quelle _werft_hotspots).
# Alle Werte beziehen sich auf den auf 160 px Breite normierten
# Schiffs-Ausschnitt (fortress.target_width); die Hoehe ergibt sich
# aus dem Seitenverhaeltnis des jeweiligen ship_lvl_N.png.
# ---------------------------------------------------------------------
WERFT_LAYOUT_DEFAULT = {
    "engine": (0.075, 0.155), "engine_w": 0.30,
    "engine_angle": 0.0,
    "radar": (0.235, 0.135), "radar_h": 0.185,
    "hangar": (0.545, 0.465), "hangar_w": 0.205, "hangar_hmax": 0.30,
    "drone_w": 0.085,
    "drone_slots": ((-0.34, -0.16), (0.24, -0.24), (-0.26, 0.28), (0.30, 0.22)),
    "cannon_w": 0.21,
    "hotspots": {
        "antrieb": (0.055, 0.185), "radar": (0.235, 0.135),
        "kanonen": (0.525, 0.335), "hangar": (0.545, 0.465),
        "reparatur": (0.415, 0.615), "huelle": (0.315, 0.40),
        "reaktor": (0.36, 0.245), "schild": (0.70, 0.62),
    },
}
WERFT_LAYOUT = {
    1: {"engine": (0.095, 0.165), "engine_w": 0.30,
        "radar": (0.235, 0.135), "radar_h": 0.185,
        "hangar": (0.545, 0.465), "hangar_w": 0.205, "hangar_hmax": 0.30,
        "cannon_w": 0.21,
        "hotspots": {
            "antrieb": (0.065, 0.185), "radar": (0.235, 0.135),
            "kanonen": (0.525, 0.335), "hangar": (0.545, 0.465),
            "reparatur": (0.415, 0.615), "huelle": (0.315, 0.40),
            "reaktor": (0.36, 0.245), "schild": (0.70, 0.62),
        }},
    2: {"engine": (0.075, 0.145), "engine_w": 0.28,
        "radar": (0.215, 0.115), "radar_h": 0.175,
        "hangar": (0.515, 0.46), "hangar_w": 0.185, "hangar_hmax": 0.28,
        "cannon_w": 0.21,
        "hotspots": {
            "antrieb": (0.05, 0.165), "radar": (0.215, 0.115),
            "kanonen": (0.525, 0.34), "hangar": (0.515, 0.46),
            "reparatur": (0.36, 0.615), "huelle": (0.28, 0.38),
            "reaktor": (0.34, 0.235), "schild": (0.72, 0.63),
        }},
    3: {"engine": (0.055, 0.13), "engine_w": 0.26,
        "radar": (0.16, 0.105), "radar_h": 0.175,
        "hangar": (0.68, 0.53), "hangar_w": 0.165, "hangar_hmax": 0.28,
        "cannon_w": 0.21,
        "hotspots": {
            "antrieb": (0.035, 0.15), "radar": (0.16, 0.105),
            "kanonen": (0.525, 0.325), "hangar": (0.68, 0.53),
            "reparatur": (0.30, 0.60), "huelle": (0.30, 0.36),
            "reaktor": (0.36, 0.22), "schild": (0.78, 0.62),
        }},
    4: {"engine": (0.06, 0.165), "engine_w": 0.27,
        "radar": (0.235, 0.10), "radar_h": 0.175,
        "hangar": (0.635, 0.51), "hangar_w": 0.17, "hangar_hmax": 0.28,
        "cannon_w": 0.21,
        "hotspots": {
            "antrieb": (0.04, 0.19), "radar": (0.235, 0.10),
            "kanonen": (0.525, 0.33), "hangar": (0.635, 0.51),
            "reparatur": (0.335, 0.60), "huelle": (0.29, 0.37),
            "reaktor": (0.37, 0.225), "schild": (0.76, 0.63),
        }},
    5: {"engine": (0.08, 0.145), "engine_w": 0.27,
        "radar": (0.30, 0.095), "radar_h": 0.17,
        "hangar": (0.735, 0.585), "hangar_w": 0.19, "hangar_hmax": 0.30,
        "cannon_w": 0.21,
        "hotspots": {
            "antrieb": (0.055, 0.175), "radar": (0.30, 0.095),
            "kanonen": (0.525, 0.315), "hangar": (0.735, 0.585),
            "reparatur": (0.36, 0.60), "huelle": (0.31, 0.35),
            "reaktor": (0.40, 0.21), "schild": (0.80, 0.63),
        }},
    6: {"engine": (0.075, 0.125), "engine_w": 0.26,
        "radar": (0.27, 0.095), "radar_h": 0.17,
        "hangar": (0.465, 0.565), "hangar_w": 0.155, "hangar_hmax": 0.32,
        "cannon_w": 0.21,
        "hotspots": {
            "antrieb": (0.05, 0.15), "radar": (0.27, 0.095),
            "kanonen": (0.525, 0.315), "hangar": (0.465, 0.565),
            "reparatur": (0.26, 0.63), "huelle": (0.28, 0.35),
            "reaktor": (0.38, 0.21), "schild": (0.80, 0.62),
        }},
    7: {"engine": (0.045, 0.295), "engine_w": 0.24,
        "radar": (0.305, 0.075), "radar_h": 0.115,
        "hangar": (0.52, 0.565), "hangar_w": 0.155, "hangar_hmax": 0.26,
        "cannon_w": 0.21,
        "hotspots": {
            "antrieb": (0.03, 0.30), "radar": (0.305, 0.075),
            "kanonen": (0.525, 0.38), "hangar": (0.52, 0.565),
            "reparatur": (0.28, 0.66), "huelle": (0.36, 0.40),
            "reaktor": (0.42, 0.27), "schild": (0.78, 0.62),
        }},
    8: {"engine": (0.045, 0.295), "engine_w": 0.24,
        "radar": (0.305, 0.075), "radar_h": 0.115,
        "hangar": (0.52, 0.565), "hangar_w": 0.155, "hangar_hmax": 0.26,
        "cannon_w": 0.21,
        "hotspots": {
            "antrieb": (0.03, 0.30), "radar": (0.305, 0.075),
            "kanonen": (0.525, 0.38), "hangar": (0.52, 0.565),
            "reparatur": (0.28, 0.66), "huelle": (0.36, 0.40),
            "reaktor": (0.42, 0.27), "schild": (0.78, 0.62),
        }},
    9: {"engine": (0.045, 0.295), "engine_w": 0.24,
        "radar": (0.30, 0.07), "radar_h": 0.115,
        "hangar": (0.52, 0.565), "hangar_w": 0.155, "hangar_hmax": 0.26,
        "cannon_w": 0.21,
        "hotspots": {
            "antrieb": (0.03, 0.30), "radar": (0.30, 0.07),
            "kanonen": (0.525, 0.38), "hangar": (0.52, 0.565),
            "reparatur": (0.28, 0.66), "huelle": (0.36, 0.40),
            "reaktor": (0.42, 0.27), "schild": (0.78, 0.62),
        }},
    10: {"engine": (0.06, 0.33), "engine_w": 0.26,
         "radar": (0.40, 0.115), "radar_h": 0.10,
         "hangar": (0.57, 0.70), "hangar_w": 0.20, "hangar_hmax": 0.22,
         "cannon_w": 0.21,
         "hotspots": {
             "antrieb": (0.035, 0.34), "radar": (0.40, 0.115),
             "kanonen": (0.525, 0.41), "hangar": (0.57, 0.70),
             "reparatur": (0.36, 0.80), "huelle": (0.30, 0.45),
             "reaktor": (0.44, 0.32), "schild": (0.80, 0.58),
         }},
    # Pfeil-Form der Rumpfklassen 11/12: Heckblock mittig-links (nicht
    # oben-links wie bei den diagonalen Rumpfen) - Antrieb und Antriebs-
    # Hotspot folgen der Heckkante; uebrige Anker wie bisher (Default).
    11: {"engine": (0.06, 0.36), "engine_w": 0.26,
         "radar": (0.235, 0.135), "radar_h": 0.185,
         "hangar": (0.545, 0.465), "hangar_w": 0.205, "hangar_hmax": 0.30,
         "cannon_w": 0.21,
         "hotspots": {
             "antrieb": (0.035, 0.37), "radar": (0.235, 0.135),
             "kanonen": (0.525, 0.335), "hangar": (0.545, 0.465),
             "reparatur": (0.415, 0.615), "huelle": (0.315, 0.40),
             "reaktor": (0.36, 0.245), "schild": (0.70, 0.62),
         }},
    12: {"engine": (0.055, 0.36), "engine_w": 0.26,
         "radar": (0.235, 0.135), "radar_h": 0.185,
         "hangar": (0.545, 0.465), "hangar_w": 0.205, "hangar_hmax": 0.30,
         "cannon_w": 0.21,
         "hotspots": {
             "antrieb": (0.03, 0.37), "radar": (0.235, 0.135),
             "kanonen": (0.525, 0.335), "hangar": (0.545, 0.465),
             "reparatur": (0.415, 0.615), "huelle": (0.315, 0.40),
             "reaktor": (0.36, 0.245), "schild": (0.70, 0.62),
         }},
}


def _werft_drone_count(hangar_level, extra_drones=0):
    """Anzahl parkender Drohnen in der Werft = exakt die Anzahl, die das
    Gefecht auch fliegen wuerde (pve_system: min(6, hangar-1+extra)), hier
    auf die 4 sichtbaren Starplaetze der Hangarbox begrenzt. Stufe 1 hat
    keine Drohnen im Gefecht -> auch keine in der Werft."""
    if hangar_level <= 1:
        return 0
    return max(0, min(4, (hangar_level - 1) + int(extra_drones)))


VIDEO_TARGET_FPS = 12.0
VIDEO_MAX_SIZE = (960, 540)


class FrameSequence(list):
    """Decoded animation frames with the playback rate they were sampled at."""
    def __init__(self, frames=(), fps=30.0):
        super().__init__(frames)
        self.fps = max(1.0, float(fps))


def _video_surface(rgb_frame):
    """Copy a decoded RGB frame into a bounded Pygame surface."""
    h, w = rgb_frame.shape[:2]
    surface = pygame.image.frombuffer(rgb_frame.tobytes(), (w, h), "RGB").copy()
    max_w, max_h = VIDEO_MAX_SIZE
    if w > max_w or h > max_h:
        scale = min(max_w / float(w), max_h / float(h))
        surface = pygame.transform.smoothscale(
            surface, (max(1, int(w * scale)), max(1, int(h * scale)))
        )
    return surface


def _sequence_duration(frames):
    return len(frames) / max(1.0, float(getattr(frames, "fps", 30.0)))


def _sequence_index(frames, seconds):
    fps = max(1.0, float(getattr(frames, "fps", 30.0)))
    return min(max(0, int(seconds * fps)), len(frames) - 1)


def load_video_frames(path):
    """PAKET 8.3: Liest ein Video NATIV ein - primaer mit OpenCV (cv2),
    Fallback imageio. Dekodierte Frames werden fuer den Speicherbedarf
    auf maximal 960x540 und 12 FPS begrenzt.
    Liefert [] wenn Datei fehlt oder kein Decoder vorhanden ist."""
    frames = FrameSequence(fps=VIDEO_TARGET_FPS)
    if not os.path.exists(path):
        return []
    cap = None
    try:
        import cv2
        cap = cv2.VideoCapture(path)
        source_fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
        if not math.isfinite(source_fps) or source_fps <= 0:
            source_fps = 30.0
        sample_step = max(1, int(round(source_fps / VIDEO_TARGET_FPS)))
        frames.fps = source_fps / sample_step
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            source_index = max(0, int(cap.get(cv2.CAP_PROP_POS_FRAMES)) - 1)
            if source_index % sample_step == 0:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frames.append(_video_surface(frame))
        if frames:
            return frames
    except Exception as e:
        _log.warning("Video-Einlesen mit cv2 fehlgeschlagen (%s): %s",
                     os.path.basename(path), e)
        frames = FrameSequence(fps=VIDEO_TARGET_FPS)
    finally:
        if cap is not None:
            cap.release()
    # PAKET 8.3: Fallback ohne opencv (imageio/FFMPEG), falls installiert
    try:
        import imageio
        reader = imageio.get_reader(path)
        meta = reader.get_meta_data()
        source_fps = float(meta.get("fps") or 30.0)
        if not math.isfinite(source_fps) or source_fps <= 0:
            source_fps = 30.0
        sample_step = max(1, int(round(source_fps / VIDEO_TARGET_FPS)))
        frames.fps = source_fps / sample_step
        try:
            for source_index, fr in enumerate(reader):
                if source_index % sample_step == 0:
                    frames.append(_video_surface(fr))
        finally:
            reader.close()
    except Exception as e:
        _log.warning("Video-Fallback imageio fehlgeschlagen (%s): %s",
                     os.path.basename(path), e)
    return frames


def load_frame_folder(path):
    """PAKET 8.3: Laedt eine Bildsequenz (defeat_001.jpg ...) als Video-
    Ersatz. Reines pygame - funktioniert OHNE cv2/imageio auf jedem
    Rechner. Fuer das prozedurale Defeat-Fallback gedacht."""
    frames = FrameSequence(fps=30.0)
    if not os.path.isdir(path):
        return []
    for name in sorted(os.listdir(path)):
        if not name.lower().endswith((".jpg", ".jpeg", ".png")):
            continue
        try:
            img = pygame.image.load(os.path.join(path, name)).convert()
            frames.append(img)
        except Exception as e:
            _log.warning("Frame-Datei unlesbar uebersprungen (%s): %s", name, e)
    return frames


def load_video_any(candidates, label="Video"):
    """PAKET 8.3: Probier die Kandidaten der Reihe nach (Eigenes Video des
    Nutzers zuerst, dann mitgelieferte Fallbacks) und loggt die Wahl."""
    for p in candidates:
        frames = load_video_frames(p)
        if frames:
            print(f"OK: {label} geladen ({len(frames)} Frames) "
                  f"<- {os.path.basename(p)}")
            return frames
    print(f"HINWEIS: {label} nicht geladen - Fallback-Animation aktiv.")
    return []


# Namen + Story der Kampagnen-Sektoren (Positionen/Formen: world_map.SECTOR_UV)
# PAKET 7D: Jeder Sektor erzaehlt seinen Abschnitt der Kampagne - die
# Weltkarte zeigt NUR NOCH Kampagnen-Inhalte (keine Menues mehr).
SECTOR_DATA = {
    sector: {"name": profile["name"], "story": profile["story"]}
    for sector, profile in campaign_system.PLANETS.items()
}


def _quest_card_layout(rect, name, description, status, reward):
    """Measured single-line slots for quest cards; progress and reward rows
    never share vertical space, even at the compact five-weekly-card height.
    """
    x = rect.x + u(10)
    width = max(u(80), rect.w - u(230))
    title_font = fit_font_box(name, 13, width, max(1, rect.h // 3))
    desc_font = fit_font_box(description, 10, width, max(1, rect.h // 4))
    status_font = fit_font_box(status, 9, max(u(40), width // 3),
                               max(1, rect.h // 4))
    reward_font = fit_font_box(reward, 10, width, max(1, rect.h // 4))
    bar_y = rect.bottom - u(31)
    bar_h = u(5)
    progress_row_h = max(bar_h, status_font.get_height())
    bar_width = max(1, width - status_font.size(status)[0] - u(8))
    bar = pygame.Rect(x, bar_y, bar_width, bar_h)
    progress_y = bar_y + progress_row_h // 2
    title_pos = (x, rect.y + u(3))
    desc_pos = (x, rect.y + u(23))
    reward_pos = (x, rect.bottom - u(8))
    return {
        "content_width": width, "title_font": title_font,
        "desc_font": desc_font, "status_font": status_font,
        "reward_font": reward_font, "title_pos": title_pos,
        "desc_pos": desc_pos, "bar": bar,
        "status_pos": (bar.right + u(6), progress_y),
        "progress_row": pygame.Rect(x, bar_y, width, progress_row_h),
        "reward_pos": reward_pos,
    }


def _draw_shield_guard_fx(surface, center, scale, active_timer,
                          feedback_timer, reduced_amount, elapsed):
    """Draw a compact defensive pulse around the ship, below attack telegraphs."""
    cx, cy = map(int, center)
    scale = max(0.5, float(scale))
    if active_timer > 0.0:
        remain = max(0.0, min(1.0, active_timer / 1.15))
        rx, ry = max(26, int(94 * scale)), max(18, int(58 * scale))
        veil = pygame.Surface((rx * 2, ry * 2), pygame.SRCALPHA)
        pulse = 0.5 + 0.5 * math.sin(elapsed * 24.0)
        pygame.draw.ellipse(veil, (35, 185, 255, int(12 + pulse * 10)), veil.get_rect())
        pygame.draw.ellipse(veil, (119, 239, 255, int(145 + pulse * 70)),
                            veil.get_rect(), max(2, int(2 * scale)))
        inner = veil.get_rect().inflate(-max(8, int(18 * scale)),
                                        -max(8, int(12 * scale)))
        pygame.draw.arc(veil, (172, 251, 255, 190), inner,
                        elapsed * 2.8, elapsed * 2.8 + math.pi * 1.32,
                        max(1, int(2 * scale)))
        surface.blit(veil, (cx - rx, cy - ry))
        # The outward ring happens only on activation; it stays centered on the hull.
        age = 1.0 - remain
        if age < 0.32:
            progress = age / 0.32
            radius_x = int((58 + 104 * progress) * scale)
            radius_y = max(8, int(radius_x * 0.60))
            alpha = max(0, int(220 * (1.0 - progress)))
            ring = pygame.Surface((radius_x * 2 + 4, radius_y * 2 + 4), pygame.SRCALPHA)
            pygame.draw.ellipse(ring, (101, 236, 255, alpha), ring.get_rect(),
                                max(2, int(3 * scale)))
            surface.blit(ring, (cx - radius_x - 2, cy - radius_y - 2))
    if feedback_timer > 0.0:
        ratio = max(0.0, min(1.0, feedback_timer / 0.42))
        radius = max(10, int((25 + (1.0 - ratio) * 22) * scale))
        pygame.draw.circle(surface, (215, 251, 255), (cx, cy), radius,
                           max(2, int(3 * scale)))
        label = f"SCHADEN GEDÄMPFT  −{max(0, int(reduced_amount))}"
        text(surface, label, F(10), ICE,
             (cx, cy + int(76 * scale)), anchor="midtop")


class Game(EnergyUI, InteriorOpsUI):
    STAGE_CLEAR = "stage_clear"
    VICTORY = "victory"          # AUFTRAG 6: Endscreen nach Kampagne 5 (+ NG+)
    INTRO = "intro"
    LOADING = "loading"
    MENU = "menu"
    MODES = "game_modes"
    PLAYING = "playing"
    STAGES = "stages"
    SETTINGS = "settings"
    RESEARCH = "research"
    SKILLTREE = "skilltree"
    DEFEAT = "defeat"
    PAUSED = "paused"
    # PAKET 8: RPG-Screens (eine Quest-Ansicht, zwei Bereiche + Beschwörung)
    QUESTS_DAILY = "quests_daily"
    QUESTS_WEEKLY = "quests_weekly"
    SUMMON = "summon"
    MILESTONES = "milestones"
    TEST_ARENA = "test_arena"
    TITLE = "save_title"
    SLOTS = "save_slots"
    CONFIRM = "save_confirm"

    def __init__(self):
        self.running = True
        self.state = self.INTRO
        self.save_slots = SaveSlots()
        self.active_slot = None
        self._slot_lock = None
        self.skill_v2_profile = None
        self.skill_v2_view = None
        self._v2_core_budget = None
        self._skill_migration_open = False
        self._skill_migration_plan = None
        self._v2_actions_page = False
        self._hangar_tech_open = False
        self._slot_mode = "load"
        self._slot_confirm = None
        self._slot_error = ""
        try:
            self.save_slots.migrate_legacy()
        except (OSError, ValueError) as exc:
            self._slot_error = f"Migration fehlgeschlagen: {exc}"
        self._refresh_slot_list()
        self.elapsed = 0.0
        self.loading_time = 0.0

        self.debug_mode = False
        self.test_arena = None
        self.last_stage_reward = 0
        self.debug_target = "cannon"
        self.is_dragging_cannon = False
        self.is_dragging_engine = False
        self.debug_cannon_offset = [4, -14]
        # Manuelle Justage DESKTOP-Debug: Delta AUF dem automatischen
        # Heckanker (_engine_anchor_offset) - nicht mehr eine absolute
        # Hartkodierung vom Schiffszentrum (alte Werte [-106, -24]).
        self.debug_engine_offset = [0, 0]
        self.rumble_x = 0.0
        self.rumble_y = 0.0

        self.intro_timer = 0.0
        self.defeat_timer = 0.0
        self._defeat_exit_timer = 0.0   # PAKET 8.4: Nachlauf nach Video-Ende
        self.victory_timer = 0.0
        self.settings_return_state = self.MENU

        self.selected_sector = 0
        self.campaign_track = "planet"
        self.active_ship_id = "fortress"
        self.active_ship_mission_id = None
        self.message = ""
        self.message_timer = 0.0

        # PAKET 8.3: Defeat-Video robust einrichten. Reihenfolge:
        #   1. defeat_animation.mp4   (eigenes Video des Nutzers)
        #   2. defeat_fallback.mp4    (mitgeliefertes Fallback-Video)
        #   3. defeat_fallback/       (Bildsequenz, laeuft OHNE Decoder)
        self.intro_frames = load_video_any(
            [os.path.join(_BASE, "intro2.mp4")], "Intro-Video")
        _defeat_dir = os.path.join(_BASE, "defeat_fallback")
        self.defeat_frames = (load_video_any(
            [os.path.join(_BASE, "defeat_animation.mp4"),
             os.path.join(_BASE, "defeat_fallback.mp4")], "Defeat-Video")
            or load_frame_folder(_defeat_dir))
        if self.defeat_frames:
            print(f"OK: Defeat-Fallback-Sequenz aktiv "
                  f"({len(self.defeat_frames)} Frames).")
        self.victory_frames = load_video_any(
            [os.path.join(_BASE, "victory_screen.mp4")], "Victory-Video")
        if not self.intro_frames:
            self.state = self.TITLE

        # Hintergrundbilder (nativ halten, beim Zeichnen einpassen)
        self.menu_bg = self._try_img("menu_bg.png", conv=True)
        self.menu_gif = None
        self._menu_backdrop_cache = OrderedDict()
        _menu_gif_path = os.path.join(_BASE, "Bruecke_Hyperlapse_Loop.gif")
        if os.path.isfile(_menu_gif_path):
            try:
                self.menu_gif = AnimatedGifBackground.load(_menu_gif_path)
                logging.info("Loaded bridge GIF (%d frames)",
                             len(self.menu_gif.frames))
            except (OSError, RuntimeError, ValueError, pygame.error) as exc:
                logging.warning("Bridge GIF unavailable: %s", exc)
        self.world_bg = self._try_img("bg_world.jpg", conv=True)
        self.logo_img = None
        logo = self._try_img("logo.png", conv=False)
        if logo is not None:
            self.logo_img = logo
        self._fit_cache = {}
        self.campaign_backgrounds = CampaignBackgroundRenderer()
        self._vcache = {}

        self.skills = SkillTree(persistence_enabled=False)
        self.nexus = skill_nexus.NexusUI()
        self.nexus_bg = self._try_img("skill_tree_bg.jpg", conv=True)
        # PAKET 7A: interaktive Galaxiekarte + Auswahl-Zustand
        self.gmap = world_map.GalaxyMap()
        self.map_sel = None
        # PAKET 7F: Zoom-Navigation + eigene Szenerie je Kartenobjekt.
        # Kampagne bleibt unveraendert; Hangar/Werft/Nexus bleiben draussen.
        self.map_scene = map_locations.SceneView(os.path.join(_BASE, "scenes"))
        self.map_scene.on_closed = self._map_deselect
        # PAKET 7B: Module VOR dem Schiff laden - die Optik haengt nur am
        # kosmetischen Level (Standard 1), nie an Modul-Stufen (kein
        # automatischer Wechsel mehr, siehe _draw_world).
        # PAKET 7E: Das Level ist jetzt ECHT aufwertbar (Werft-Button
        # "SCHIFF AUFWERTEN", Stufe 1-12, fortress/ship_lvl_x.png).
        self.modules = FortressModules(persistence_enabled=False)
        self.fortress = Fortress(FORTRESS_POS[0], FORTRESS_POS[1],
                                 level=self.modules.cosmetic_hull)
        self.sel_module = "kanonen"     # PAKET 7B: Werft-Auswahl
        # One authoritative route for the Fortress interior.
        self._fortress_nav_stack = ["ship"]
        self._mode_navigation_origin = False
        self._expedition = None
        self._ops_crew_draft = None
        self._ops_resume_snapshot = None
        self._ops_checkpoint_dirty = False
        self._ops_abort_confirm = False
        self._ops_log_open = False
        self._ops_log_page = 0
        self._summon_from_interior = False
        self.selected_room_id = "command"
        self._werft_stage = None
        self._werft_panel = None
        self._weapon_runtime_mounts = []
        self._weapon_recoil = {}
        self._weapon_animations = {}
        self._weapon_animation_hulls = {}
        self._weapon_next_barrel = {}
        # PAKET 7C: Upgrade-Animationen (Energie-Scan, Funken, LVL-Text)
        self.upgrade_fx = UpgradeFX()
        self.engine_effect = EngineEffect(0, 0)
        self.movement = ShipMovement()
        self.fx = self._new_fx()   # PAKET A3: mit Kennungs-/Defekt-Pruefung
        self.damage_fx = DamageFX()   # PAKET 8.3: Treffer-Explosion am Schiff
        self.burn_fx = BurnFX()       # PAKET 8.7: Feuer ab < 50 % Huelle
        if shield_gfx.available():
            print(f"OK: Eigene Schild-Grafiken gefunden "
                  f"<- {shield_gfx.source_name() or 'schilder/'}")

        self._restore_rpg_progress()
        self._summon_result = None       # letztes Beschwörungs-Ergebnis
        self._ceremony = None            # PAKET 8.5: laufende Zeremonie
        self._summon_tab = "summon"      # "summon" | "collection"
        self._menu_scroll = 0.0          # Overflow-Scroll der Menüleiste
        self._menu_overflow = False
        self._menu_max_scroll = 0
        self._nav_active = None          # PAKET 8.1: aktiver Menuepunkt
        self.last_xp_gain = 0            # für die STAGE-CLEAR-Anzeige
        self.last_levelups = 0
        # Kill-Deltas (Quest-Fortschritt aus echten Gefechten)
        self._kill_seen = {"active": {"normal": 0, "elite": 0, "boss": 0},
                           "idle": {"normal": 0, "elite": 0, "boss": 0}}

        self.idle_combat = PvECombat(is_idle=True, campaign_id=self.modules.highest_campaign,
                                     stage_id=self.modules.highest_stage,
                                     ship_level=self.modules.ship_level)
        self.idle_combat.credits = max(0, int(getattr(self.modules, "live_idle_credits", 0)))
        self.idle_combat.data_cores_earned = max(0, int(getattr(self.modules, "live_idle_cores", 0)))
        self.pve = PvECombat(is_idle=False, campaign_id=1, stage_id=1,
                             ship_level=self.modules.ship_level)

        # AUFTRAG 22: LIVE-IDLE-FENSTER laden (Neustart-resistent). Das
        # 8-h-Einkommens-Max und die 20 Cores gelten je rollierendem
        # 24-h-Fenster und werden im Save persistiert - ein Spielstart
        # gibt die verbrauchte Zeit NICHT mehr frei (Fenster-Rollover
        # erst nach 24 h, siehe _idle_window_check).
        self._idle_state()
        self.idle_combat.income_frozen = False

        self.idle_mode = True
        self.show_upgrades = False
        self._upgrade_panel = None

        # UI-Polish: Screen-Fade, Menue-Partikel, Credits-Zahllauf
        self._fade = 0.0
        self._prev_state = None
        self._motes = None
        self._disp_credits = None

        # Eingabe-Zustand (Touch & Maus, Feuer beim Loslassen)
        self._ptr = None
        self._hover_pos = None
        self._stage_terminal_cache = {}
        self._campaign_font_cache = {}
        self._touch_guard = 0.0
        self._milestone_scroll = 0
        self._collection_scroll = 0

        self._load_prefs()
        self._ui = {}
        self._sync_modules_to_combat()

        # PAKET 8.6: IDLE-OEKONOMIE. Offline-Bericht (Abwesenheit seit dem
        # letzten Speichern) einmalig beim Start berechnen; Live-Idle zahlt
        # regelmaessig in die Wallet (Auto-Collect) statt nur beim Beenden.
        self._idle_report = getattr(self.modules, "pending_idle_report", None)
        new_report = self._compute_idle_report()
        if new_report:
            if self._idle_report:
                self._idle_report = dict(self._idle_report)
                for key in ("credits", "cores", "away_s", "capped_s"):
                    self._idle_report[key] = self._idle_report.get(key, 0) + new_report.get(key, 0)
            else:
                self._idle_report = new_report
        if getattr(self.modules, "prev_saved_at", 0):
            self._save_modules()
        self._idle_live_at = time.time()
        self._idle_auto_t = 0.0        # Sekunden bis zum naechsten Auto-Collect
        self._idle_session_t = 0.0     # PAKET 8.8b: Idle-Dauer dieser Sitzung (8h-Max)
        self._save_heartbeat = 0.0     # Sekunden bis zur naechsten Sicherung

    def _restore_rpg_progress(self):
        """Build fresh RPG objects for the currently bound save."""
        self.rpg = rpg_progression.PlayerProgress()
        self.quests = quest_system.QuestSystem()
        self.milestones = milestone_system.MilestoneSystem()
        self.summon = summon_system.SummonSystem()
        self._rpg_bundle = rpg_progression.RPGBundle(self.rpg, self.quests,
                                                     self.summon, self.milestones)
        self.modules.rpg_ref = self._rpg_bundle
        self._rpg_bundle.restore(self.modules.rpg_raw)
        # A damaged or externally edited profile must not grant an unowned officer.
        self.modules.interior_crew = [
            {"role": row["role"], "officer": row["officer"] if
             self.summon.owned.get(row["officer"], 0) else None}
            for row in self.modules.interior_crew
        ]
        self.summon.service_officers = crew_room.officers(self.modules.interior_crew)
        self.summon.equipped = [None if k in self.summon.service_officers else k
                                for k in self.summon.equipped]
        if not isinstance(self.modules.rpg_raw, dict) or "milestones" not in self.modules.rpg_raw:
            self.milestones.record("stage_clears", len(set(self.modules.completed_stages)))
            self.milestones.record("summons", sum(self.summon.owned.values()))
            upgrades = sum(max(0, int(m.level) - 1) for m in self.modules.modules.values())
            upgrades += max(0, int(self.modules.ship_hull_level) - 1)
            self.milestones.record("upgrades", upgrades)
        self.milestones.set_level(self.rpg.level)
        if self.modules.skill_respec_pending and self.skill_v2_profile is None:
            if self.skills.reset_all(save=True) is not None:
                self.modules.skill_respec_pending = False
                if not self._save_modules():
                    self.modules.skill_respec_pending = True
                    self.show_message("Skill-Neuverteilung wird beim naechsten Start fortgesetzt", 6.0)
            else:
                self.show_message("Skill-Neuverteilung konnte nicht abgeschlossen werden", 6.0)
        self.quests.refresh()

    def _refresh_slot_list(self):
        self._slot_entries = {i: self.save_slots.metadata(i)
                              for i in range(1, SLOT_COUNT + 1)}
        self._last_slot = self.save_slots.last_active()

    @staticmethod
    def _initialize_slot(module_path, skill_path):
        modules = FortressModules(save_path=module_path)
        skills = SkillTree(save_path=skill_path)
        modules.skilltree_state = live_profile.new_state(str(uuid.uuid4()))
        modules.skilltree_state_present = True
        if not modules.save() or not skills.save():
            raise OSError(modules.save_error or skills.save_error or "Speichern fehlgeschlagen")

    def _activate_slot(self, slot):
        if self.active_slot is not None or not self.save_slots.exists(slot):
            return False
        lock = None
        try:
            lock = self.save_slots.acquire(slot)
            if not self._activate_slot_locked(slot):
                lock.close()
                return False
            self._slot_lock = lock
            return True
        except (OSError, ValueError, TypeError) as exc:
            if lock:
                lock.close()
            self.active_slot = None
            self._slot_error = str(exc)
            return False

    def _activate_slot_locked(self, slot):
        """Bind every persistent subsystem to one slot before processing offline rewards."""
        if self.active_slot is not None or not self.save_slots.exists(slot):
            return False
        module_path, skill_path = self.save_slots.paths(slot)
        try:
            from skilltree_v2.migration_preview import _read
            raw, _ = _read(module_path)
            if not isinstance(raw, dict):
                raise ValueError("Modulspielstand fehlt oder ist ungültig.")
            is_v2 = "skilltree_state" in raw
            profile = live_profile.load_state(raw["skilltree_state"]) if is_v2 else None
            if not is_v2 or skill_path.exists():
                legacy, _ = _read(skill_path)
                if not isinstance(legacy, dict) or not isinstance(legacy.get("levels"), dict):
                    raise ValueError("Legacy-Skilldatei fehlt oder ist ungültig. Der Slot wurde nicht verändert.")
        except (OSError, ValueError) as exc:
            self._slot_error = str(exc)
            return False
        modules = FortressModules(save_path=module_path)
        skills = SkillTree(save_path=skill_path, persistence_enabled=not is_v2)
        if modules.load_error or skills.load_error:
            self._slot_error = modules.load_error or skills.load_error
            return False
        self.active_slot = slot
        self.modules, self.skills = modules, skills
        self.skill_v2_profile = profile
        self._v2_core_budget = live_profile.core_budget(modules.skilltree_state) if is_v2 else None
        self.skill_v2_view = None
        self._skill_migration_open = False
        self._skill_migration_plan = None
        self._v2_actions_page = False
        # A previous slot's pending buffers must never enter the new save.
        if hasattr(self, "idle_combat"):
            del self.idle_combat
        self._idle_report = getattr(modules, "pending_idle_report", None)
        self._restore_rpg_progress()
        if self.skill_v2_profile is not None:
            self.skill_v2_profile = live_profile.service().record_level(self.skill_v2_profile, self.rpg.level)
        self.fortress.set_level(modules.cosmetic_hull)
        self.idle_combat = PvECombat(is_idle=True, campaign_id=modules.highest_campaign,
                                    stage_id=modules.highest_stage, ship_level=modules.ship_level)
        self.idle_combat.credits = max(0, int(modules.live_idle_credits))
        self.idle_combat.data_cores_earned = max(0, int(modules.live_idle_cores))
        self.pve = PvECombat(is_idle=False, campaign_id=1, stage_id=1,
                             ship_level=modules.ship_level)
        self._idle_params_cache = None
        self._idle_state()
        self.idle_mode = True
        self.show_upgrades = False
        self._upgrade_panel = None
        self._summon_result = self._ceremony = None
        self._summon_tab = "summon"
        self._kill_seen = {"active": {"normal": 0, "elite": 0, "boss": 0},
                           "idle": {"normal": 0, "elite": 0, "boss": 0}}
        self._fortress_nav_stack = ["ship"]
        self._mode_navigation_origin = False
        self._expedition = None
        self._ops_crew_draft = None
        self._ops_resume_snapshot = None
        self._ops_checkpoint_dirty = False
        self._ops_abort_confirm = False
        self._ops_log_open = False
        self._ops_log_page = 0
        self._summon_from_interior = False
        self.selected_room_id = "command"
        self.selected_sector = 0
        self.campaign_track = "planet"
        self.active_ship_id = "fortress"
        self.active_ship_mission_id = None
        self._map_deselect()
        self._disp_credits = None
        self._nav_active = None
        self._menu_scroll = 0.0
        self._sync_modules_to_combat()
        report = self._compute_idle_report()
        if report:
            if self._idle_report:
                self._idle_report = dict(self._idle_report)
                for key in ("credits", "cores", "away_s", "capped_s"):
                    self._idle_report[key] = self._idle_report.get(key, 0) + report.get(key, 0)
            else:
                self._idle_report = report
        if modules.prev_saved_at:
            self._save_modules()
        self._idle_live_at = time.time()
        self._idle_auto_t = self._idle_session_t = self._save_heartbeat = 0.0
        self._slot_error = ""
        try:
            self.save_slots.remember(slot)
        except OSError as exc:
            _log.warning("Aktiver Speicherplatz konnte nicht gemerkt werden: %s", exc)
        self.state = self.MENU
        return True

    def _return_to_title(self):
        if self.active_slot is not None:
            if not self._collect_idle_loot() or not self._save_modules():
                self.show_message("Spielstand konnte nicht gespeichert werden.", 5.0)
                return False
        self.active_slot = None
        if self._slot_lock:
            self._slot_lock.close()
            self._slot_lock = None
        self.skill_v2_profile = self.skill_v2_view = None
        self._v2_core_budget = None
        self._skill_migration_open = False
        self._upgrade_panel = None
        self._slot_error = ""
        self._slot_confirm = None
        self._refresh_slot_list()
        self.state = self.TITLE
        return True

    def _slot_action(self, bid):
        if self.state == self.TITLE:
            if self._slot_error.startswith("Migration fehlgeschlagen"):
                try:
                    self.save_slots.migrate_legacy()
                    self._slot_error = ""
                    self._refresh_slot_list()
                except (OSError, ValueError) as exc:
                    self._slot_error = f"Migration fehlgeschlagen: {exc}"
                    return
            if bid == "slot_continue" and self._last_slot:
                self._activate_slot(self._last_slot)
            elif bid in ("slot_new", "slot_load"):
                self._slot_mode = "new" if bid == "slot_new" else "load"
                self._slot_error = ""
                self._refresh_slot_list()
                self.state = self.SLOTS
            elif bid == "slot_quit":
                self._quit()
            return
        if self.state == self.CONFIRM:
            if bid == "slot_cancel":
                self._slot_confirm = None
                self.state = self.SLOTS
            elif bid == "slot_yes" and self._slot_confirm:
                action, slot = self._slot_confirm
                self._slot_confirm = None
                self.state = self.SLOTS
                try:
                    if action == "delete":
                        self.save_slots.delete(slot, confirmed=True)
                        self._refresh_slot_list()
                    else:
                        self.save_slots.create(slot, self._initialize_slot, confirmed=True)
                        self._refresh_slot_list()
                        self._activate_slot(slot)
                except (OSError, ValueError) as exc:
                    self._slot_error = str(exc)
            return
        if self.state != self.SLOTS:
            return
        if bid == "slot_back":
            self.state = self.TITLE
            self._slot_error = ""
            return
        if not bid.startswith("slot_"):
            return
        parts = bid.split("_")
        if len(parts) != 3 or parts[1] not in ("choose", "delete") or not parts[2].isdigit():
            return
        slot = int(parts[2])
        if not 1 <= slot <= SLOT_COUNT:
            return
        exists = self.save_slots.occupied(slot)
        if parts[1] == "delete" and exists:
            self._slot_confirm = ("delete", slot)
            self.state = self.CONFIRM
        elif parts[1] == "choose" and self._slot_mode == "load" and exists:
            self._activate_slot(slot)
        elif parts[1] == "choose" and self._slot_mode == "new":
            if exists:
                self._slot_confirm = ("overwrite", slot)
                self.state = self.CONFIRM
            else:
                try:
                    self.save_slots.create(slot, self._initialize_slot)
                    self._refresh_slot_list()
                    self._activate_slot(slot)
                except (OSError, ValueError) as exc:
                    self._slot_error = str(exc)

    # ---------------- PAKET A3: Kampf-Effekt-Schutzschalter ----------------
    @staticmethod
    def _new_fx():
        """Erzeugt die Kampf-Effekte. Traegt die combat_fx.py KEINE
        A2-Kennung (alter Stand, Test-Stub wie in Paket A1 oder beschaedigte
        Datei), greift der eingebaute Notfall-Renderer - Schuesse des Schiffs
        und der Gegner bleiben garantiert sichtbar."""
        if getattr(combat_fx, "FX_VERSION", "") == "A2":
            return combat_fx.CombatFX()
        _log.warning("combat_fx.py traegt keine A2-Kennung (alt/Stub/beschaedigt) "
                     "- eingebauter Notfall-Renderer fuer Schuesse/Partikel aktiv.")
        return _FallbackCombatFX()

    def _fx_broken(self, where):
        """PAKET A3: combat_fx wirft im Update/Draw einen Fehler ->
        dauerhaft auf den Notfall-Renderer umschalten (einmalige Warnung
        mit Stacktrace in corridor_slayer.log), Spiel laeuft weiter."""
        if not isinstance(self.fx, _FallbackCombatFX):
            _log.exception("combat_fx.%s fehlgeschlagen - Notfall-Renderer "
                           "aktiv (Schuesse bleiben sichtbar)", where)
            self.fx = _FallbackCombatFX()

    # ---------------- Hilfs-Loader / Prefs ----------------
    def _try_img(self, name, conv=True):
        path = os.path.join(_BASE, name)
        try:
            img = pygame.image.load(path)
            return img.convert() if conv else img.convert_alpha()
        except Exception:
            # Bewusst still: _try_img ist NUR fuer optionale Bilder da
            # (Fehlen ist der Normalfall) -> None, Aufrufer hat Rueckfall.
            return None

    def _fit_surf(self, img, key, brighten=0):
        """Skaliert ein Hintergrundbild auf Vollbild (Cover), gecacht pro Groesse.
        PAKET 7C: brighten > 0 hellt das Bild beim Cachen auf (BLEND_RGB_ADD),
        damit der Weltraum-Hintergrund lesbar bleibt (einmalig, keine
        Frame-Kosten)."""
        W, H = ui_kit.W, ui_kit.H
        k = (key, W, H)
        out = self._fit_cache.get(k)
        if out is None:
            iw, ih = img.get_size()
            s = max(W / iw, H / ih)
            out = pygame.transform.smoothscale(img, (max(1, int(iw * s)), max(1, int(ih * s))))
            if brighten:
                out.fill((brighten, brighten, min(255, brighten + 8)),
                         special_flags=pygame.BLEND_RGB_ADD)
            if len(self._fit_cache) > 12:
                self._fit_cache.clear()
            self._fit_cache[k] = out
        return out

    def _campaign_background(self, campaign, stage, size=None):
        """Return the current frame for the selected campaign chapter."""
        source = campaign_system.planet_background_path(campaign, stage)
        pack = campaign_system.planet_background_pack_path(campaign, stage)
        fallback = campaign_system.planet_static_background_path(campaign, stage)
        if not source or not pack or not fallback:
            return None
        if size is None:
            size = (ui_kit.W, ui_kit.H)
        return self.campaign_backgrounds.surface(
            os.path.join(_BASE, pack), os.path.join(_BASE, fallback),
            time.monotonic(), size, os.path.join(_BASE, source))

    def _draw_campaign_background(self, target, campaign, stage, size, origin):
        image = self._campaign_background(campaign, stage, size)
        if image is None:
            return False
        target.blit(image, origin)
        return True

    def _shgfx_scaled(self, schild_lvl, d):
        """PAKET 8.7: eigene Schild-Grafik auf den Ring-Durchmesser `d`
        skaliert (gecacht pro Stufe+Groesse), sonst None."""
        img = shield_gfx.image_for(schild_lvl)
        if img is None:
            return None
        key = ("shgfx", schild_lvl, d)
        out = self._fit_cache.get(key)
        if out is None:
            try:
                out = pygame.transform.smoothscale(img, (d, d))
            except Exception:
                # Bewusst still: Skalierung kann bei Mini-Groessen (d<2)
                # scheitern -> None, es zeichnet der Standard-Schildring.
                return None
            out.set_alpha(200)          # dezente Transparenz, einmalig
            if len(self._fit_cache) > 12:
                self._fit_cache.clear()
            self._fit_cache[key] = out
        return out

    def _video_frame(self, frames, idx):
        """Skaliert das Videoframe bildschirmfuellend (kleiner Cache)."""
        W, H = ui_kit.W, ui_kit.H
        k = (W, H, idx)
        c = self._vcache
        out = c.get(k)
        if out is None:
            if len(c) > 3:
                c.clear()
            f = frames[idx]
            fw, fh = f.get_size()
            s = max(W / fw, H / fh)
            out = pygame.transform.smoothscale(f, (max(1, int(fw * s)), max(1, int(fh * s))))
            c[k] = out
        return out

    def _load_prefs(self):
        self.prefs = {}
        try:
            self.prefs = read_json(_PREFS_PATH, legacy_file("ui_prefs.json"), {})
        except Exception as e:
            _log.warning("ui_prefs.json unlesbar, Einstellungen zurueckgesetzt: %s", e)
            self.prefs = {}
        if self.prefs.get("muted"):
            SFX.muted = True

    def _save_prefs(self):
        try:
            write_json(_PREFS_PATH, self.prefs)
        except Exception as e:
            _log.warning("Einstellungen konnten nicht gespeichert werden: %s", e)
            self.show_message("Einstellungen konnten nicht gespeichert werden.", 5.0)

    def _display_save_errors(self):
        """Show load/save failures instead of silently discarding them."""
        for label, obj, attr in (
                ("Spielstand", self.modules, "save_error"),
                ("Spielstand", self.modules, "load_error"),
                ("Skills", self.skills, "save_error"),
                ("Skills", self.skills, "load_error")):
            error = getattr(obj, attr, None)
            if error:
                _log.error("%s-Fehler: %s", label, error)
                setattr(obj, attr, None)
                self.show_message(
                    f"{label} konnte nicht verarbeitet werden. Details im Benutzerordner-Log.",
                    6.0)

    def _record_kill_milestones(self, metric, amount):
        """Record normal and boss kill milestones without double counting."""
        if metric == "kills":
            self.milestones.record("kills", amount)
        elif metric == "boss_kills":
            self.milestones.record("boss_kills", amount)

    def _save_modules(self):
        if self.skill_v2_profile is not None:
            self.modules.skilltree_state = live_profile.with_profile(
                self.modules.skilltree_state, self.skill_v2_profile)
            if self._v2_core_budget is not None:
                self.modules.skilltree_state["active_core_awards"] = list(self._v2_core_budget.awards)
            self.modules.skilltree_state_present = True
        if hasattr(self, "idle_combat"):
            self.modules.live_idle_credits = max(0, int(self.idle_combat.credits))
            self.modules.live_idle_cores = max(0, int(self.idle_combat.data_cores_earned))
        self.modules.pending_idle_report = getattr(self, "_idle_report", None)
        saved = self.modules.save()
        self._display_save_errors()
        return saved

    # ---------------- Bruecken (Paket 3/4 + PAKET 7B/7C gear_mods) ----------------
    @property
    def _werft_view(self):
        return "ship" if self._fortress_nav_stack[-1] == "ship" else "rooms"

    @property
    def _room_entered(self):
        return isinstance(self._fortress_nav_stack[-1], tuple)

    @property
    def selected_deck_id(self):
        current = self._fortress_nav_stack[-1]
        if current == "ship":
            return "command"
        if current == "junction":
            return "central_junction"
        return current[1]

    def _interior_available(self):
        return fortress_map.map_available(self.modules.ship_hull_level,
                                          self.modules.fortress_rooms)

    def _summoning_in_interior(self):
        return (self._interior_available() and fortress_map.accessible(
            "summoning", self.modules.ship_hull_level, self.modules.fortress_rooms))

    def _open_mode(self, key):
        """Enter the existing room through the same access checks as the ship map."""
        if not game_modes.entry_available(key, self.modules.ship_hull_level,
                                          self.modules.fortress_rooms):
            return False
        room = game_modes.BY_KEY[key].entry_room
        self._fortress_navigate("ship")
        if not self._fortress_navigate("junction") or not self._fortress_navigate("room", room):
            return False
        self._mode_navigation_origin = True
        self.state = self.RESEARCH
        return True

    def _fortress_navigate(self, action, location_id=None):
        """Apply one transition to the Fortress route stack."""
        stack = self._fortress_nav_stack
        current = stack[-1]
        self._energy_room_open = False
        if action == "ship":
            stack[:] = ["ship"]
            self._mode_navigation_origin = False
        elif action == "junction":
            if not self._interior_available():
                return False
            if current == "ship":
                stack.append("junction")
        elif action == "room":
            if (current != "junction" or not self._interior_available() or
                    not fortress_map.accessible(location_id, self.modules.ship_hull_level,
                                                self.modules.fortress_rooms)):
                return False
            stack.append(("room", location_id))
            room = fortress_map.BY_ID[location_id]
            self._fortress_last_room = location_id
            if room.upgrade_key:
                self.selected_room_id = room.upgrade_key
        elif action == "back":
            if current == "ship":
                self.state = self.MENU
            elif (isinstance(current, tuple) and current[1] == "navigation_center"
                  and getattr(self, "_mode_navigation_origin", False)):
                stack[:] = ["ship"]
                self._mode_navigation_origin = False
                self.state = self.MODES
            else:
                stack.pop()
        else:
            return False
        return True

    def _exit_summoning(self):
        self._ceremony = None
        if self._summon_from_interior:
            self._summon_from_interior = False
            self._fortress_navigate("back")
            self.state = self.RESEARCH
        else:
            self.state = self.MENU

    def _v2_loadout(self):
        from skilltree_v2.arsenal import Loadout
        heroes = self.summon.equipped_heroes()
        stats = [hero.get("stats") or {} for _, hero in heroes]
        return Loadout(cannon=self.modules.get("kanonen").level,
            drive=self.modules.get("antrieb").level, hull=self.modules.ship_hull_level,
            reactor=self.modules.get("reaktor").level, player=self.rpg.level,
            champions=tuple((float(s.get("dmg_mult", 1)), float(s.get("rate_mult", 1))) for s in stats),
            collection=float(self.summon.collection_mods().get("drone_dmg_pct", 0)),
            hangar=self.modules.get("hangar").level, shield=self.modules.get("schild").level,
            hull_module=self.modules.get("huelle").level, repair=self.modules.get("reparatur").level,
            champion_hp=sum(float(s.get("hp", 0)) for s in stats), radar=self.modules.get("radar").level)

    def _sync_modules_to_combat(self, new_round=False, *, prepare_visuals=True):
        """PAKET 7B: Modul-Levels wirken direkt aufs Gefecht.
        gear_mods = Boni der Werft-Module (additiv zu den Skill-Mods, siehe
        pve_system.PvECombat.mod). SYSTEM-SYNERGIE verstaerkt gear_mods.
        Hülle und Rumpf nutzen die gemeinsame Wachstumskurve. Das Schild
        reduziert den eingehenden Schaden."""
        if new_round:
            self._hangar_tech_open = False
        self._idle_params_cache = None
        v2 = self.skill_v2_profile is not None
        amp = 1.0 + (self.skills.modifiers().get("gear_amp", 0.0)
                     if hasattr(self, "skills") and not v2 else 0.0)
        kan_l = self.modules.get("kanonen").level
        rea_l = self.modules.get("reaktor").level
        rad_l = self.modules.get("radar").level
        sch_l = self.modules.get("schild").level
        hul_l = self.modules.get("huelle").level
        # Rumpfklasse 1–12, Hüllenwerte aus der gemeinsamen Wachstumskurve.
        ship_l = self.modules.ship_hull_level
        gear = {
            # REAKTOR: Energieversorgung -> Krit-Chance & Drohnen-Schaden
            "crit_chance": 0.02 * max(0, rea_l - 1) * amp,
            "drone_dmg_pct": 0.06 * max(0, rea_l - 1) * amp,
            # RADAR: Aufklaerung -> Credits & Core-Chance
            "credit_pct": 0.04 * max(0, rad_l - 1) * amp,
            "core_chance": 0.02 * max(0, rad_l - 1) * amp,
            # SCHILD (PAKET 7C): Schadensreduktion, gedeckelt (Skill + Gear)
            "dr_pct": min(0.45, 0.03 * max(0, sch_l - 1) * amp),
            # SCHIFFSRUMPF (PAKET 7E): groessere Rumpfklasse = mehr Feuerkraft
            "dmg_pct": SHIP_DMG_PCT_PER_LVL * max(0, ship_l - 1) * amp,
        }
        level_bonuses = (self.rpg.stat_bonuses()
                         if hasattr(self, "rpg") else {"dmg_pct": 0.0,
                                                       "hp_pct": 0.0})
        gear["dmg_pct"] += float(level_bonuses.get("dmg_pct", 0.0))
        gear["hp_pct"] = float(level_bonuses.get("hp_pct", 0.0))
        # SCHRITT 2: Sammlungs-Passiv der Champions/Einheiten. Jede
        # einmalig besessene Einheit addiert ihren Seltenheits-Bonus auf
        # "drone_dmg_pct" (siehe SummonSystem.collection_mods). Bewusst
        # NICHT mit SYSTEM-SYNERGIE (gear_amp) multipliziert - der
        # Sammlungs-Bonus ist ein eigenes System und bleibt davon
        # unberuehrt.
        col = self.summon.collection_mods() if hasattr(self, "summon") else {}
        gear["drone_dmg_pct"] = gear.get("drone_dmg_pct", 0.0) \
            + float(col.get("drone_dmg_pct", 0.0))
        # AUFTRAG 8: AUSGERUESTETE CHAMPIONS unterstuetzen das Schiff.
        # Aktive Stats (rpg_config.HEROES): dmg_mult -> +x% Schaden (additiv),
        # rate_mult -> Feuerintervall (invers multiplikativ, 1.05 = +5 %
        # Feuerrate), hp -> +flache Huelle. Bewusst OHNE SYSTEM-SYNERGIE
        # (gear_amp) - wie der Sammlungs-Bonus ein eigenes System.
        # Eine Faehigkeit je Champion (bis zu CHAMPION_HUD_BUTTONS Buttons)
        # geht als champ_skills ins Gefecht (pve_system.activate_champ_skill).
        helden = self.summon.equipped_heroes() if hasattr(self, "summon") else []
        champ_hp = 0.0
        champ_rate = 1.0
        sk_defs = []
        for _hk, _hero in helden:
            st = _hero.get("stats") or {}
            gear["dmg_pct"] = gear.get("dmg_pct", 0.0) \
                + (float(st.get("dmg_mult", 1.0)) - 1.0)
            _rm = float(st.get("rate_mult", 1.0))
            if _rm > 0.5:
                champ_rate *= 1.0 / _rm
            champ_hp += float(st.get("hp", 0.0))
            _sd = rpg_config.CHAMPION_SKILLS.get(_hk)
            if _sd and len(sk_defs) < rpg_config.CHAMPION_HUD_BUTTONS:
                _d = dict(_sd)
                _d["key"] = _hk
                _d["hero"] = _hero.get("name", _hk)
                sk_defs.append(_d)
        if champ_rate != 1.0:
            gear["rate_mult"] = gear.get("rate_mult", 1.0) * champ_rate
        hp_flat = float(self.skills.modifiers().get("hp_flat", 0.0)) \
            if hasattr(self, "skills") and not v2 else 0.0
        if v2:
            ranks = dict(self.skill_v2_profile.ranks)
            groups = {p: {k: v for k, v in ranks.items() if k.startswith(p)} for p in "ADBUKL"}
            loadout = self._v2_loadout()
        for combat in (self.idle_combat, self.pve):
            combat.dmg_level = kan_l
            combat.speed_level = self.modules.get("antrieb").level
            combat.tactical_abilities_enabled = bool(
                rpg_config.TACTICAL_ABILITY_UNLOCKS.get("emp", False)
                or rpg_config.TACTICAL_ABILITY_UNLOCKS.get("dodge", False))
            combat.hangar_level = self.modules.get("hangar").level
            combat.configure_interior_hangar(self.modules.hangar_interior_rank, self.modules.interior_hangar_slots)
            combat.repair_level = self.modules.get("reparatur").level
            combat.ship_level = self.modules.ship_level
            # AUFTRAG 6: NG+-Grad auf beide Gefechte (Gegner/Beute-Skalierung)
            combat.ng_plus = int(getattr(self.modules, "ng_plus", 0))
            if v2:
                combat.enable_arsenal(groups["A"], loadout, drone_ranks=groups["D"],
                    bastion_ranks=groups["B"] or None, survival_ranks=groups["U"] or None,
                    commander_ranks=groups["K"] or None, logistics_ranks=groups["L"] or None,
                    preserve_runtime=not (new_round and combat is self.pve))
                combat.v2_radar_level = loadout.radar
                if combat.logistics_runtime and self._v2_core_budget is not None:
                    combat.logistics_runtime.budget = self._v2_core_budget
            elif hasattr(self, "skills"):
                self.skills.apply_to_combat(combat)
            combat.gear_mods = gear
            # AUFTRAG 8: Champion-Faehigkeiten ans Gefecht. Laufende
            # Abklingzeiten bleiben erhalten, solange dieselbe Zahl von
            # Faehigkeiten aktiv ist (kein CD-Reset durch Mid-Fight-Sync).
            if len(getattr(combat, "champ_skills", [])) != len(sk_defs):
                combat.champ_cd = [0.0] * len(sk_defs)
            combat.champ_skills = sk_defs
            if v2:
                continue
            combat.max_player_hp = hull_progression.maximum_hp(
                ship_l, hul_l, combat.mod("hp_pct", 0.0), hp_flat, champ_hp)
            if new_round and combat is self.pve:
                combat.player_hp = combat.max_player_hp
            else:
                combat.player_hp = min(combat.player_hp, combat.max_player_hp)
        # PAKET 7B: KONTRAKTE (Oekonomie) - Rabatt auf Werft-Upgrades
        self.modules.cost_discount = self.skills.modifiers().get("cost_discount", 0.0) \
            if hasattr(self, "skills") and not v2 else 0.0
        self.modules.module_price_transform = (
            self.pve.logistics_runtime.stats.price if v2 and self.pve.logistics_runtime else None)
        if new_round and prepare_visuals:
            if modular_ships.prepare(ship_l, kan_l, self.modules.get("antrieb").level,
                                     self.fortress.target_width):
                modular_weapon_fx.prepare(kan_l)

    def _collect_idle_loot(self):
        """Atomar auszahlen; bei Save-Fehler bleibt der Live-Puffer erhalten."""
        credits = max(0, int(self.idle_combat.credits))
        cores = max(0, int(self.idle_combat.data_cores_earned))
        if not credits and not cores:
            return True
        old_credits, old_cores = self.modules.credits, self.modules.data_cores
        self.modules.credits += credits
        self.modules.data_cores += cores
        self.idle_combat.credits = self.idle_combat.data_cores_earned = 0
        if not self._save_modules():
            self.modules.credits, self.modules.data_cores = old_credits, old_cores
            self.idle_combat.credits, self.idle_combat.data_cores_earned = credits, cores
            return False
        if cores:
            self.quests.record("cores_earned", cores)
            self._save_modules()
        return True

    # ---------------- PAKET 8.6: IDLE-BERICHT (OFFLINE-EINKOMMEN) ------
    def _idle_state(self):
        state = getattr(self.modules, "idle_economy", None)
        if state is None:
            state = idle_economy.migrate_state(
                getattr(self.modules, "idle_window_start", 0) or
                getattr(self.modules, "prev_saved_at", 0),
                getattr(self.modules, "idle_session_used_s", 0),
                getattr(self.modules, "idle_live_cores_used", 0),
                getattr(self.modules, "live_idle_credits", 0),
                getattr(self.modules, "pending_idle_report", None))
            self.modules.idle_economy = state
        return state

    def _idle_parameters(self):
        if getattr(self, "_idle_params_cache", None) is not None:
            return self._idle_params_cache
        sector = max(1, min(rpg_config.CAMPAIGN_COUNT, int(self.modules.highest_campaign)))
        nominal = pve_sys.idle_nominal_reward(
            self.modules.highest_stage, self.modules.ship_level, campaign_id=sector)
        nominal *= rpg_config.ng_reward_mult(getattr(self.modules, "ng_plus", 0))
        legacy_cap_nominal = pve_sys.stage_nominal_reward(
            self.modules.highest_stage, self.modules.ship_level, campaign_id=sector)
        legacy_cap_nominal *= rpg_config.ng_reward_mult(getattr(self.modules, "ng_plus", 0))
        mods = self.skills.modifiers() if hasattr(self, "skills") and getattr(self, "skill_v2_profile", None) is None else {}
        power = 1.0 + self.rpg.stat_bonuses().get("dmg_pct", 0.0)
        rate = 1.0
        for _, hero in self.summon.equipped_heroes():
            stats = hero.get("stats") or {}
            power += max(0.0, float(stats.get("dmg_mult", 1.0)) - 1.0)
            rate *= max(0.5, float(stats.get("rate_mult", 1.0)))
        power = min(rpg_config.IDLE_POWER_MAX_MULT,
                    max(0.1, power / max(0.35, rate)) ** rpg_config.IDLE_POWER_MULT_EXP)
        self._idle_params_cache = (nominal, power, mods.get("idle_pct", 0.0),
                                   mods.get("credit_pct", 0.0), legacy_cap_nominal)
        return self._idle_params_cache

    def _compute_idle_report(self):
        prev = float(getattr(self.modules, "prev_saved_at", 0.0) or 0.0)
        now = time.time()
        if prev <= 0 or now <= prev:
            return None
        credits, cores = idle_economy.advance(
            self._idle_state(), prev, now, *self._idle_parameters(),
            credit_rate_multiplier=self._v2_idle_rate())
        if not credits and not cores:
            return None
        return {"away_s": now - prev, "capped_s": min(now - prev, idle_economy.PAID_LIMIT),
                "credits": credits, "cores": cores}

    def _advance_live_idle(self):
        now = time.time()
        last = getattr(self, "_idle_live_at", now)
        credits, cores = idle_economy.advance(
            self._idle_state(), last, now, *self._idle_parameters(),
            credit_rate_multiplier=self._v2_idle_rate())
        self._idle_live_at = max(last, now)
        self.idle_combat.credits += credits
        self.idle_combat.data_cores_earned += cores
        self.idle_combat.idle_loot_earned += credits

    def _v2_idle_rate(self):
        runtime = getattr(getattr(self, "pve", None), "logistics_runtime", None)
        return runtime.stats.passive_rate() if getattr(self, "skill_v2_profile", None) is not None and runtime else 1.0

    def _reset_idle_grace(self):
        self._idle_state()["grace_seconds"] = 0.0
        self._idle_live_at = time.time()

    def _collect_idle_report(self):
        """Offline-Beute abholen: in die Wallet, sichern, Meldung zeigen."""
        rep = self._idle_report
        if not rep:
            return
        old_credits, old_cores = self.modules.credits, self.modules.data_cores
        self.modules.credits += int(rep["credits"])
        self.modules.data_cores += int(rep["cores"])
        self._idle_report = None
        if not self._save_modules():
            self.modules.credits, self.modules.data_cores = old_credits, old_cores
            self._idle_report = rep
            return False
        msg = f"IDLE-BERICHT ABGEHOLT: +{rep['credits']:,} Cr"
        if rep["cores"]:
            msg += f", +{rep['cores']} Cores"
        self.show_message(msg, duration=3.5)
        SFX.play("upgrade")

    @staticmethod
    def _fmt_away(seconds):
        seconds = int(max(0, seconds))
        h, m = seconds // 3600, (seconds % 3600) // 60
        if h >= 1:
            return f"{h} H {m:02d} MIN"
        return f"{max(1, m)} MIN"

    def _layout_idle_report(self):
        """Button-Layout des Idle-Berichts (nur ABHOLEN ist klickbar)."""
        W, H = ui_kit.W, ui_kit.H
        pw = min(W - 2 * margin(), u(430))
        ph = u(250)
        panel = pygame.Rect((W - pw) // 2, (H - ph) // 2 - u(10), pw, ph)
        bw = min(pw - u(40), u(240))
        return {"panel": panel,
                "idle_collect": Btn("idle_collect",
                                    pygame.Rect((W - bw) // 2,
                                                panel.bottom - u(52),
                                                bw, u(38)),
                                    "ABHOLEN", "IN DIE WALLET", CYAN)}

    def _draw_idle_report(self):
        """PAKET 8.6: Belohnungs-Overlay beim Reinkommen - zeigt, was das
        Basis-Team waehrend der Abwesenheit verdient hat (Credits + Data
        Cores). Nur der ABHOLEN-Button ist klickbar."""
        rep = self._idle_report
        if not rep:
            return
        W, H = ui_kit.W, ui_kit.H
        lay = self._layout_idle_report()
        self._ui = {k: v for k, v in lay.items() if isinstance(v, Btn)}
        overlay(SCREEN, 215)
        prect = lay["panel"]
        glass_panel(SCREEN, prect, accent=CYAN, radius=u(12), alpha=235,
                    width=2)
        g = radial_glow_k(CYAN, u(120), 0.22)
        SCREEN.blit(g, g.get_rect(center=(prect.centerx, prect.top + u(4))),
                    special_flags=pygame.BLEND_ADD)
        neon_text(SCREEN, "IDLE-BERICHT", F(16), CYAN,
                  (prect.centerx, prect.y + u(18)), "midtop", 1)
        text(SCREEN, "AUTOMATISCHE SAMMLUNG WÄHREND DEINER ABWESENHEIT",
             F(9), MUTED, (prect.centerx, prect.y + u(44)), "center")
        capped = rep["capped_s"] < rep["away_s"]
        text(SCREEN, f"ABWESEND: {self._fmt_away(rep['away_s'])}"
                     + ("  (ANGERECHNET: 8 H MAX)" if capped else ""),
             F(11), WHITE, (prect.centerx, prect.y + u(68)), "center")
        text(SCREEN, f"+{rep['credits']:,} CREDITS", F(18), GREEN,
             (prect.centerx, prect.y + u(98)), "center")
        if rep["cores"]:
            text(SCREEN, f"+{rep['cores']} DATA CORES", F(13), CYAN,
                 (prect.centerx, prect.y + u(126)), "center")
        else:
            text(SCREEN, "KEINE DATA CORES DIESMAL", F(10), MUTED,
                 (prect.centerx, prect.y + u(126)), "center")
        text(SCREEN, "DIE BEUTE WIRD NACH DEM ABHOLEN GUTGESCHRIEBEN.",
             F(8), DIM, (prect.centerx, prect.y + u(152)), "center")
        draw_compact_btn(SCREEN, lay["idle_collect"],
                         pressed=self._pressed("idle_collect"))

    def _prepare_room_loadout(self, combat):
        levels = getattr(self.modules, "fortress_rooms", {})
        combat.configure_interior_command(self.modules.command_interior_rank,
                                          self.modules.interior_command_loadout)
        if not combat.is_idle:
            combat.configure_interior_crew(self.modules.interior_crew,
                                           levels.get("crew_quarters", 0))
        combat.configure_research(self.modules.research_view()["loadout"])
        combat.configure_interior_energy(levels.get(energy_room.REACTOR, 0),
                                         levels.get(energy_room.DEFENSE, 0),
                                         self.modules.interior_energy_config)
        self._energy_hud = False
        self._energy_room_open = False
        self._command_use_reserve = False
        self._research_hud = False
        self._command_hud_key = None
        self._command_aiming = False
        combat.room_scan_charges = fortress_room_system.scan_capacity(levels)
        combat.room_scan_timer = 0.0
        combat.repair_uses_left = max(0, int(levels.get("production", 0)))

    def _use_room_scan(self):
        if self.idle_mode:
            return
        combat = self.pve
        if not combat.activate_room_scan():
            return
        self.show_message("FORSCHUNGSSCAN · FEINDLICHE SCHÜSSE ANGEHALTEN", 2.0)
        SFX.play("upgrade", 0.35)

    def _use_repair_cell(self, fraction=None):
        if self.idle_mode or self.modules.repair_cells <= 0 \
                or self.pve.repair_uses_left <= 0:
            return
        missing = max(0.0, self.pve.max_player_hp - self.pve.player_hp)
        if missing <= 0.5:
            self.show_message("HÜLLE IST BEREITS VOLL")
            return
        old = (self.modules.repair_cells, self.pve.player_hp,
               self.pve.repair_uses_left)
        fraction = (fortress_room_system.REPAIR_CELL_HULL_FRACTION if fraction is None
                    else max(0.0, min(1.0, float(fraction))))
        restored = min(missing, self.pve.max_player_hp * fraction)
        self.modules.repair_cells -= 1
        self.pve.player_hp += restored
        self.pve.repair_uses_left -= 1
        if not self._save_modules():
            (self.modules.repair_cells, self.pve.player_hp,
             self.pve.repair_uses_left) = old
            return
        self.show_message(f"REPARATURZELLE · +{int(restored)} HÜLLE", 2.0)
        SFX.play("upgrade", 0.4)
        return True

    def _restart_stage(self):
        campaign = self.selected_sector if self.selected_sector > 0 else self.pve.campaign_id
        stage = self.pve.stage_id
        # PAKET 7C: Repeat-Flag fuer die Core-Vergabe (Erstbeendung vs. Farm)
        repeat = (campaign, stage) in self.modules.completed_stages
        self.pve = PvECombat(is_idle=False, campaign_id=campaign, stage_id=stage,
                             ship_level=self.modules.ship_level, is_repeat=repeat)
        self._prepare_room_loadout(self.pve)
        self._sync_modules_to_combat(new_round=True)
        self.quests.begin_mission()   # PAKET 8: neuer Missionsversuch, clean
        self._reset_idle_grace()
        self.state = self.PLAYING

    def show_message(self, msg, duration=3.0):
        self.message = msg
        self.message_timer = duration

    def _toggle_sound(self):
        SFX.toggle_mute()
        self.prefs["muted"] = bool(SFX.muted)
        self._save_prefs()
        self.show_message(f"SOUND: {'AUS' if SFX.muted else 'AN'}")

    def _overdrive(self):
        if self.idle_mode:
            return
        if self.pve.activate_overdrive():
            self.show_message("ÜBERTAKTUNG AKTIV" if self.skill_v2_profile else
                              "ÜBERTAKTUNG AKTIV: doppelte Feuerrate (8s)")
        elif self.pve.mod("overdrive", 0) < 1:
            self.show_message("Übertaktung nicht trainiert (Skill-Nexus, Sparte SPEZIAL)")
        else:
            self.show_message("Übertaktung nicht bereit (Abklingzeit)")

    def _shield_guard(self):
        if self.idle_mode:
            return
        if self.pve.activate_shield_guard():
            self.show_message("SCHILDIMPULS AKTIV · 1,15 s Schadensschutz")
        else:
            self.show_message("SCHILDIMPULS NICHT BEREIT")

    def _champ_skill(self, idx):
        """AUFTRAG 8: Champion-Faehigkeit (HUD-Button) ausloesen."""
        if self.idle_mode:
            return
        sks = getattr(self.pve, "champ_skills", [])
        if not (0 <= int(idx) < len(sks)):
            return
        sk = sks[int(idx)]
        if self.pve.activate_champ_skill(idx):
            self.show_message(f"{sk.get('hero', '')}: {sk.get('name', '')}!")
        else:
            self.show_message(f"{sk.get('name', '')} nicht bereit (Abklingzeit)")

    def _live_skill_view(self):
        if self.skill_v2_view is None:
            self.skill_v2_view = NexusSkillView(LiveBuildEditor(self.skill_v2_profile))
        self.skill_v2_view.editor.wallet = self.modules.data_cores
        return self.skill_v2_view

    def _live_skill_preview(self, current, following, skill):
        from skilltree_v2.arena_editor import preview_values
        from pve_system import PLAYER_DATA, BAL_PLAYER_RATE
        editor = self._live_skill_view().editor
        loadout = self._v2_loadout()
        base = dict(base_damage=float(PLAYER_DATA.get("base_cannon_damage", 12)),
                    cannon_mult=float(PLAYER_DATA.get("cannon_dmg_mult", 1.2)),
                    base_interval=float(PLAYER_DATA.get("base_fire_rate", .8)) * BAL_PLAYER_RATE)
        before = editor.resolve(current, loadout, include=skill.id[0], **base)
        after = editor.resolve(following, loadout, include=skill.id[0], **base)
        a = preview_values(skill.id, before, loadout)
        b = preview_values(skill.id, after, loadout)
        return [f"{k}: {v:.2f} → {b[k]:.2f}" for k, v in a.items()
                if abs(v-b[k]) > 1e-8] or ["Wirkung beim beschriebenen Ereignis."]

    def _live_skill_action(self, key):
        view = self._live_skill_view()
        e = view.editor
        if key == "back":
            if view.action("back") == "back":
                self.skill_v2_view = None
                self.state = self.MENU
            return
        if key == "reset":
            if e.profile.ranks and not e.confirm_reset:
                e.confirm_reset = True
                self._v2_reset_request = str(uuid.uuid4())
            return
        if key == "reset_no":
            e.confirm_reset = False
            return
        old_profile, old_wallet = self.skill_v2_profile, self.modules.data_cores
        old_state = self.modules.skilltree_state
        try:
            if key == "apply":
                if not e.dirty:
                    return
                updated = e.service.commit_draft(old_profile, e.draft)
                wallet = old_wallet
            elif key == "reset_yes":
                if not e.confirm_reset:
                    return
                result = e.service.reset(old_profile, old_wallet, self._v2_reset_request)
                updated, wallet = result.profile, result.balance_after
            else:
                view.action(key)
                return
            self.skill_v2_profile, self.modules.data_cores = updated, wallet
            if not self._save_modules():
                self.skill_v2_profile, self.modules.data_cores = old_profile, old_wallet
                self.modules.skilltree_state = old_state
                e.message = "Speichern fehlgeschlagen. Keine Änderung übernommen."
                return
            e.refresh(updated)
            e.draft = dict(updated.ranks)
            e.confirm_reset = False
            e.message = "Ausbau gespeichert." if key == "apply" else "Skills zurückgesetzt."
            view.detail_open = False
            self._sync_modules_to_combat()
        except ValueError as exc:
            e.message = f"Änderung nicht möglich: {exc}"
            e.confirm_reset = False

    def _migration_preview(self, reference_consent=None):
        try:
            from skilltree_v2.migration_preview import _read
            module_path, skill_path = self.save_slots.paths(self.active_slot)
            return live_profile.plan_migration(_read(module_path)[0], _read(skill_path)[0],
                slot=self.active_slot, reference_consent=reference_consent)
        except (OSError, ValueError, TypeError) as exc:
            return live_profile.MigrationPlan(False, f"Spielstand nicht lesbar: {exc}")

    def _confirm_v2_migration(self, reference_consent=None):
        if not self._skill_migration_open or self.skill_v2_profile is not None:
            return
        plan = self._migration_preview(reference_consent)
        previous = self._skill_migration_plan
        if (not plan.ready or not previous or not previous.ready or plan.fingerprint != previous.fingerprint
                or self.modules.data_cores != plan.before):
            self._skill_migration_plan = plan
            self.show_message("Vorschau geändert. Bitte erneut prüfen.", 5.0)
            return
        module_path, skill_path = self.save_slots.paths(self.active_slot)
        try:
            from skilltree_v2.migration_preview import _read
            raw_modules, _ = _read(module_path)
            raw_skills, _ = _read(skill_path)
            state, profile = live_profile.prepare_migration(raw_modules, raw_skills, plan,
                slot=self.active_slot, reference_consent=reference_consent)
        except (OSError, ValueError, TypeError, KeyError) as exc:
            self.show_message(f"Übernahme nicht möglich: {exc}", 5.0)
            return
        old_state = self.modules.skilltree_state
        self.modules.skilltree_state = state
        self.modules.skilltree_state_present = True
        self.modules.data_cores, self.skill_v2_profile = plan.after, profile
        self._v2_core_budget = live_profile.core_budget(self.modules.skilltree_state)
        if not self._save_modules():
            self.modules.skilltree_state, self.modules.skilltree_state_present = old_state, False
            self.modules.data_cores, self.skill_v2_profile = plan.before, None
            self._v2_core_budget = None
            self.show_message("Übernahme nicht gespeichert. Das alte Profil bleibt aktiv.", 5.0)
            return
        self.skills.persistence_enabled = False
        self.skills.levels = {}
        self._skill_migration_open = False
        self.skill_v2_view = None
        self._sync_modules_to_combat()
        self.show_message("Skilltree v2 übernommen.", 4.0)

    def _skill_train(self):
        node_id = self.nexus.selected
        if not node_id:
            return
        ok, reason = self.skills.unlock_info(node_id)
        if not ok:
            self.show_message(f"Nicht moeglich: {reason}")
            return
        cost = self.skills.cost_of(node_id)
        if self.modules.data_cores < cost:
            self.show_message(f"Zu wenig Data Cores: {cost} benoetigt")
            return
        self.modules.data_cores -= cost
        self.skills.unlock(node_id)
        self._sync_modules_to_combat()
        self._save_modules()
        SFX.play("upgrade")
        pos = self.nexus.nodes.get(node_id)
        if pos:
            branch, _i, _n = None, -1, None
            for br in SKILL_TREE:
                for nd in br["nodes"]:
                    if nd["id"] == node_id:
                        branch = br
            self.nexus.fire(pos[0], pos[1], branch["color"] if branch else CYAN)
        self.show_message(f"Skill trainiert: {node_id}")

    def _award_level_cores(self, levels):
        cores = max(0, int(levels)) * rpg_config.LEVEL_REWARD_CORES
        self.modules.data_cores += cores
        return cores

    def _quantum_skill_respec(self):
        cost = rpg_config.QUANTUM_SKILL_RESET_COST
        if not self.skills.levels:
            self.show_message("Keine Skills zum Neuverteilen")
            return
        if self.rpg.quantum < cost:
            self.show_message(f"Neuverteilen kostet {cost} QUANTUM")
            return
        old_levels = dict(self.skills.levels)
        old_cores, old_quantum = self.modules.data_cores, self.rpg.quantum
        refund = self.skills.total_spent()
        self.modules.data_cores += refund
        self.rpg.spend_quantum(cost)
        self.modules.skill_respec_pending = True
        if not self._save_modules():
            self.modules.skill_respec_pending = False
            self.skills.levels = old_levels
            self.modules.data_cores, self.rpg.quantum = old_cores, old_quantum
            self.show_message("Neuverteilung nicht gespeichert; Kauf abgebrochen")
            return
        if self.skills.reset_all(save=True) is None:
            self.modules.skill_respec_pending = False
            self.modules.data_cores, self.rpg.quantum = old_cores, old_quantum
            self._save_modules()
            self.show_message("Skill-Spielstand konnte nicht gespeichert werden")
            return
        self.modules.skill_respec_pending = False
        if not self._save_modules():
            # Der zuvor gespeicherte Marker bleibt auf Disk aktiv. Der naechste
            # Start vervollstaendigt den bereits abgezogenen Kauf idempotent.
            self.modules.skill_respec_pending = True
            self.show_message("Neuverteilung wird beim naechsten Start abgeschlossen")
            return
        self.nexus.select(None)
        self._sync_modules_to_combat()
        self.show_message(f"Skills neu verteilt: {refund} CORES rueckerstattet")

    def _quit(self):
        if self.active_slot is None:
            self.running = False
            return
        if not self._collect_idle_loot():
            self.show_message("Idle-Puffer nicht gespeichert; Spiel bleibt geöffnet", 5.0)
            return
        if not self.idle_mode and getattr(self.pve, "command_room", None):
            self.pve.command_room.settle(self.pve._command_pay)
        if not self._save_modules():
            self.show_message("Spielstand konnte nicht gespeichert werden.", 5.0)
            return
        if self._slot_lock:
            self._slot_lock.close()
            self._slot_lock = None
        self.running = False

    # ---------------- Hauptschleife ----------------
    def run(self):
        while self.running:
            dt = min(CLOCK.tick(FPS) / 1000.0, 0.05)
            if self.message_timer > 0:
                self.message_timer -= dt
            self.elapsed += dt
            if self._fade > 0:
                self._fade = max(0.0, self._fade - dt * 3.5)
            self.handle_events()
            self.update(dt)
            self.draw()
        self.campaign_backgrounds.close()
        pygame.quit()
        sys.exit()

    # ---------------- Eingabe (Touch + Maus, Tastatur optional) ----------------
    def _fpos(self, event):
        rw, rh = ui_kit.real_size()
        return ui_kit.map_pos((event.x * rw, event.y * rh))

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit()
                return

            if event.type == pygame.FINGERDOWN:
                self._touch_guard = self.elapsed + 0.45
                self._press(self._fpos(event))

            elif event.type == pygame.FINGERUP:
                self._release(self._fpos(event))

            elif event.type == pygame.FINGERMOTION:
                pos = self._fpos(event)
                if self._ptr and self._ptr.get("kind") == "milestone_scroll":
                    dy = self._ptr["last_y"] - pos[1]
                    self._milestone_scroll = self._clamp_milestone_scroll(
                        self._milestone_scroll + dy)
                    self._ptr["last_y"] = pos[1]
                elif self._ptr and self._ptr.get("kind") == "arena_scroll" and self.test_arena:
                    dy = self._ptr["last_y"] - pos[1]
                    if abs(dy) >= 12:
                        self.test_arena.handle_scroll(1 if dy > 0 else -1)
                        self._ptr["last_y"] = pos[1]

            elif event.type == pygame.MOUSEWHEEL:
                if self.state == self.TEST_ARENA and self.test_arena:
                    self.test_arena.handle_scroll(event.y)
                elif self.state == self.SKILLTREE and self.skill_v2_profile is not None:
                    self._live_skill_view().scroll(event.y)
                elif self.state == self.MILESTONES:
                    self._milestone_scroll = self._clamp_milestone_scroll(
                        self._milestone_scroll - int(event.y * u(72)))
                elif self.state == self.SUMMON and self._summon_tab == "collection":
                    area = pygame.Rect(margin(), u(116), ui_kit.W - 2 * margin(), ui_kit.H - u(132))
                    self._collection_scroll = max(0, min(self._collection_max_scroll(area),
                        self._collection_scroll - int(event.y * u(80))))
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self.elapsed < self._touch_guard:
                    continue                     # synthetisches Touch-Maus-Event
                pos = ui_kit.map_pos(event.pos)
                if event.button == 1 and self._debug_drag_start(pos):
                    continue
                if event.button == 1:
                    self._press(pos)
                elif event.button == 3 and self.debug_mode and self.state == self.PLAYING:
                    # Greifpunkt = automatischer Heckanker + Debug-Delta
                    # (UNSKALIERT: Event-Koordinaten sind Screen-px, der
                    # Anker Welt-Einheiten; das Delta reicht fuer Testzwecke)
                    _ax, _ay = self._engine_anchor_offset()
                    ex = self.fortress.x + _ax + self.debug_engine_offset[0]
                    ey = self.fortress.y + _ay + self.debug_engine_offset[1]
                    if math.hypot(pos[0] - ex, pos[1] - ey) < 60:
                        self.is_dragging_engine = True

            elif event.type == pygame.MOUSEBUTTONUP:
                if self.elapsed < self._touch_guard:
                    continue
                if event.button == 1:
                    self._release(ui_kit.map_pos(event.pos))
                self.is_dragging_cannon = False
                self.is_dragging_engine = False

            elif event.type == pygame.MOUSEMOTION:
                pos = ui_kit.map_pos(event.pos)
                self._hover_pos = pos
                self._debug_drag_move(pos)
                if self._ptr and self._ptr.get("kind") == "milestone_scroll":
                    dy = self._ptr["last_y"] - pos[1]
                    self._milestone_scroll = self._clamp_milestone_scroll(
                        self._milestone_scroll + dy)
                    self._ptr["last_y"] = pos[1]

            elif event.type == pygame.KEYDOWN:
                self._key(event)

    def _debug_drag_start(self, pos):
        """Desktop-Debug: Kanone/Antrieb ziehen (rechte Maustaste = Antrieb)."""
        if not (self.debug_mode and self.state == self.PLAYING):
            return False
        cx = self.fortress.x + self.debug_cannon_offset[0]
        cy = self.fortress.y + self.debug_cannon_offset[1]
        if math.hypot(pos[0] - cx, pos[1] - cy) < 35:
            self.is_dragging_cannon = True
            self.debug_target = "cannon"
            return True
        return False

    def _debug_drag_move(self, pos):
        if self.is_dragging_cannon:
            self.debug_cannon_offset[0] = pos[0] - self.fortress.x
            self.debug_cannon_offset[1] = pos[1] - self.fortress.y
        if self.is_dragging_engine:
            # Antrieb ziehen: Delta zum AUTOMATISCHEN Heckanker speichern
            _ax, _ay = self._engine_anchor_offset()
            self.debug_engine_offset[0] = pos[0] - (self.fortress.x + _ax)
            self.debug_engine_offset[1] = pos[1] - (self.fortress.y + _ay)

    def _press(self, pos):
        self._ptr = None
        if self.state == self.PLAYING and getattr(self, "_command_aiming", False):
            scale, ox, oy, aw, ah = self._view()
            if scale > 0 and pygame.Rect(ox, oy, aw, ah).collidepoint(pos):
                self._command_zone_point = ((pos[0]-ox)/scale, (pos[1]-oy)/scale)
                self._command_aiming = False
                self._command_hud_key = "barrage"
            return
        if getattr(self, "_upgrade_panel", None):
            button = first_hit(self._ui, pos)
            if button and button.id in ("req_close", "req_buy"):
                ui_kit.mark_pressed(button.id)
                self._ptr = {"kind": "btn", "id": button.id}
            return
        if self.state == self.SKILLTREE and self.skill_v2_profile is None and not self._skill_migration_open:
            nid = self.nexus.hit(pos)
            if nid:
                self._ptr = {"kind": "node", "id": nid}
                return
        if self.state == self.RESEARCH and self._werft_view == "ship":
            # PAKET 7B: Modul-Hotspots direkt am Schiff (Release-on-selbigem)
            mk = self._werft_hit(pos)
            if mk:
                self._ptr = {"kind": "mod", "id": mk}
                return
        if (self.state == self.STAGES and self.selected_sector == 0
                and not self.map_scene.blocks_map()):
            # PAKET 7A/7F: Kartenobjekte haben Vorrang - ausser auf dem Panel;
            # waehrend Zoom/Szene uebernehmen die Szenen-Buttons die Eingabe
            self.gmap.prepare(self.world_bg)
            pr = self.gmap.panel_rect()
            if pr and pr.collidepoint(pos):
                pass                       # Panel-Zone: Buttons behandeln
            else:
                nid = self.gmap.hit(pos)
                if nid:
                    self._ptr = {"kind": "obj", "id": nid}
                    return
                if self.map_sel:
                    self._ptr = {"kind": "obj", "id": None}   # leergetippt
                    return
        if self.state == self.SUMMON and self._ceremony:
            # PAKET 8.5: beliebiger Tipp überspringt die Zeremonie
            self._ceremony["skip"] = True
            return
        hit_ui = self._ui
        if self.state == self.MILESTONES and not self._milestone_viewport().collidepoint(pos):
            hit_ui = {key: value for key, value in self._ui.items()
                      if not key.startswith("ms_claim_")}
        b = first_hit(hit_ui, pos)
        if b:
            ui_kit.mark_pressed(b.id)          # Touch-Ripple
            self._ptr = {"kind": "btn", "id": b.id}
            return
        if self.state == self.TEST_ARENA and self.test_arena \
                and self.test_arena.last_panel.collidepoint(pos):
            self._ptr = {"kind": "arena_scroll", "last_y": pos[1]}
            return
        if self.state == self.PLAYING and getattr(self, "_expedition", None):
            for hit_rect, index in getattr(self, "_ops_hits", []):
                if hit_rect.collidepoint(pos):
                    self._ptr = {"kind": "ops_signal", "id": index}
                    return
        if self.state in (self.PLAYING, self.TEST_ARENA):
            for hit_rect, target_id in reversed(getattr(self, "_combat_target_hitboxes", [])):
                if hit_rect.collidepoint(pos):
                    self._ptr = {"kind": "combat_target", "id": target_id}
                    return
        if self.state == self.MILESTONES and self._milestone_viewport().collidepoint(pos):
            self._ptr = {"kind": "milestone_scroll", "last_y": pos[1]}
            return
        # AUFTRAG 8: Helden-Karte in der Sammlung angetippt -> Ausruesten
        # (Release auf derselben Karte loest aus - gleiches Muster wie
        # "obj" auf der Kampagnenkarte).
        if self.state == self.SUMMON and self._summon_tab == "collection":
            key = self._collection_hero_hit(pos)
            if key:
                self._ptr = {"kind": "smcard", "id": key}

    def _release(self, pos):
        p, self._ptr = self._ptr, None
        if not p:
            return
        if p["kind"] == "node":
            if self.state == self.SKILLTREE and self.nexus.hit(pos) == p["id"]:
                self.nexus.select(p["id"])
                SFX.play("click", 0.4)
            return
        if p["kind"] == "milestone_scroll":
            return
        if p["kind"] == "arena_scroll":
            return
        if p["kind"] == "ops_signal":
            if self.state == self.PLAYING:
                self._ops_world_release(pos, p["id"])
            return
        if p["kind"] == "combat_target":
            if self.state == self.TEST_ARENA and self.test_arena:
                combat = self.test_arena.combat
            elif self.state == self.PLAYING and not self.idle_mode:
                combat = self.pve
            else:
                return
            for hit_rect, target_id in reversed(getattr(self, "_combat_target_hitboxes", [])):
                if target_id == p["id"] and hit_rect.collidepoint(pos):
                    if isinstance(target_id, tuple) and len(target_id) == 2:
                        enemy = next((e for e in combat.enemies if id(e) == target_id[0]), None)
                        module = next((m for m in getattr(enemy, "boss_modules", [])
                                       if m.component_id == target_id[1]), None) if enemy else None
                        if enemy and module: combat.set_manual_module(enemy, module)
                    else:
                        enemy = next((e for e in combat.enemies if id(e) == target_id), None)
                        if enemy: combat.set_manual_target(enemy)
                    return
            return
        if p["kind"] == "mod":
            # PAKET 7B: Werft-Modul am Schiff gewaehlt
            if self.state == self.RESEARCH and self._werft_hit(pos) == p["id"]:
                if self.sel_module != p["id"]:
                    SFX.play("click", 0.4)
                self.sel_module = p["id"]
            return
        if p["kind"] == "obj":
            # PAKET 7A: Kartenobjekt gewaehlt (Release-on-selbigem Objekt)
            if self.state == self.STAGES and self.selected_sector == 0:
                if p["id"] is None:
                    self._map_deselect()
                elif self.gmap.hit(pos) == p["id"]:
                    self._map_select(p["id"])
            return
        if p["kind"] == "smcard":
            # AUFTRAG 8: Ausruesten nur, wenn der Finger auf derselben
            # Helden-Karte hochkommt (Release-Bestaetigung wie ueberall).
            if self.state == self.SUMMON and self._summon_tab == "collection" \
                    and self._collection_hero_hit(pos) == p["id"]:
                self._toggle_equip(p["id"])
            return
        b = self._ui.get(p["id"])
        if b and b.hit(pos):
            self._fire(b.id)

    def _key(self, event):
        """PAKET 8.7 MOBILE: KEINE Tastatur-Kurzbefehle mehr (kein ESC,
        kein F1/M/Q/R - das Spiel ist komplett touch-bedienbar). Nur die
        Android-ZURUECK-Taste bleibt aktiv (pausiert / schliesst gestuft),
        weil sie zum System gehoert und auf dem Handy keine Tastatur ist."""
        k = event.key
        if k == pygame.K_AC_BACK and getattr(self, "_energy_room_open", False):
            self._energy_room_open = False
            return
        if k == pygame.K_AC_BACK and getattr(self, "_energy_hud", False):
            self._energy_hud = False
            return
        if k == pygame.K_AC_BACK and getattr(self, "_research_panel", False):
            self._research_panel = False
            return
        if k == pygame.K_AC_BACK and getattr(self, "_research_hud", False):
            self._research_hud = False
            return
        if k == pygame.K_AC_BACK and getattr(self, "_upgrade_panel", None):
            self._upgrade_panel = None
            return
        if (k == pygame.K_AC_BACK and self.state == self.TEST_ARENA
                and self.test_arena and self.test_arena.skill_view):
            self.test_arena.skill_view = None
            return
        if k == pygame.K_AC_BACK and self.state == self.TEST_ARENA:
            self.state = self.SETTINGS
            self.test_arena = None
            return
        if k != pygame.K_AC_BACK:            # Android-Zurueck-Taste
            return
        if self.state == self.PLAYING and (getattr(self, "_command_hud_key", None) is not None
                                          or getattr(self, "_command_aiming", False)):
            self._command_hud_key = None
            self._command_aiming = False
            return
        if self.state == self.PLAYING:
            self.state = self.PAUSED
        elif self.state == self.CONFIRM:
            self._slot_action("slot_cancel")
        elif self.state == self.SLOTS:
            self._slot_action("slot_back")
        elif self.state == self.MENU:
            self._return_to_title()
        elif self.state == self.MODES:
            self.state = self.MENU
        elif self.show_upgrades:
            self.show_upgrades = False
        elif self.state == self.STAGES:
            # PAKET 7A/7F: gestuftes Schliessen
            # (Sheet -> Szene schliessen (Zoom zurueck) -> Auswahl -> Menue)
            if self.selected_sector > 0:
                self.selected_sector = 0
            elif self.map_scene.active:
                self.map_scene.close()
            elif self.map_sel:
                self._map_deselect()
            else:
                self.state = self.MENU
        elif self.state == self.RESEARCH:
            if (self._room_entered and self.selected_deck_id == "navigation_center"
                    and getattr(self,"_ops_log_open",False)):
                self._ops_log_open=False
            elif (self._room_entered and self.selected_deck_id == "navigation_center"
                    and getattr(self, "_expedition", None)):
                self._ops_abort_confirm = True
                self.show_message("EINSATZ · ABBRUCH ODER AUSFAHRT WÄHLEN")
            else:
                self._ops_crew_draft = None
                self._ops_role = None
                self._ops_confirm_crew = False
                self._fortress_navigate("back")
        elif self.state == self.SUMMON:
            self._exit_summoning()
        elif self.state == self.SKILLTREE and self.skill_v2_profile is not None:
            self._live_skill_action("back")
        elif self.state in (self.SETTINGS, self.RESEARCH, self.SKILLTREE,
                            self.QUESTS_DAILY, self.QUESTS_WEEKLY, self.SUMMON):
            if self.state == self.SETTINGS:
                self.state = self.settings_return_state
            else:
                self.state = self.MENU

    # ---------------- Update (Logik unveraendert) ----------------
    def update(self, dt):
        if self.state in (self.TITLE, self.SLOTS, self.CONFIRM):
            return
        if self.active_slot is not None:
            self.modules.play_time_s += max(0.0, dt)
        if self.state == self.TEST_ARENA and self.test_arena:
            self._advance_weapon_recoil(dt)
            combat = self.test_arena.combat
            combat.ship_collision_level = (combat.ship_level if getattr(combat, "arsenal_runtime", None)
                                            else self.modules.ship_hull_level)
            combat.ship_collision_angle = 0.0
            center = (100.0, 270.0)
            poses = self._weapon_mount_poses(combat, center, 0.0)
            before_items = tuple(combat.muzzle_flashes)
            combat.weapon_art_scale = poses[0]["effect_scale"] if poses else 0.0
            combat.weapon_art_view = poses[0]["weapon_view"] if poses else "standard"
            combat.weapon_modular_fx = bool(poses and poses[0]["modular_fx"])
            self.test_arena.update(dt, center,
                                   [pose["muzzle_world"] for pose in poses])
            self._apply_weapon_shot_feedback(combat, poses, before_items)
            return
        self._display_save_errors()
        self.quests.refresh()   # PAKET 8: Tages-/Wochen-Reset pruefen (billig)
        # Credits-Zahllauf (Anzeige naehert sich dem echten Stand an)
        target = self.modules.credits
        if self._disp_credits is None:
            self._disp_credits = float(target)
        else:
            d = target - self._disp_credits
            self._disp_credits += d * min(1.0, dt * 9.0)
            if abs(d) < 1.0:
                self._disp_credits = float(target)

        # PAKET 8.6: IDLE-LIVE-EINKOMMEN. Im Idle-Betrieb wird das
        # verdiente Geld regelmaessig in die Wallet ueberwiesen.
        # PAKET 8.8b: GEBREMST (Nutzerfeedback) - Auszahlung nur noch ALLE
        # STUNDE (IDLE_PAYOUT_S).
        # AUFTRAG 22: Das 8-h-Max ist jetzt an ein PERSISTIERTES 24-h-
        # Fenster gebunden (idle_window_start/idle_session_used_s im Save)
        # und die Cores an IDLE_LIVE_CORE_CAP je Fenster - ein Neustart
        # setzt das Maximum NICHT mehr zurueck (vorher: jede Spielstart-
        # Sitzung bekam frische 8 h und ungedeckelte Cores).
        if self.state == self.PLAYING and self.idle_mode:
            self._idle_auto_t += dt
            self._idle_session_t += dt
            self._advance_live_idle()
            state = self._idle_state()
            self.idle_combat.income_frozen = state["paid_seconds"] >= idle_economy.PAID_LIMIT
            if self._idle_auto_t >= IDLE_PAYOUT_S:
                self._idle_auto_t = 0.0
                cr = int(self.idle_combat.credits)
                co = int(self.idle_combat.data_cores_earned)
                if cr > 0 or co > 0:
                    paid = self._collect_idle_loot()
                    if paid:
                        msg = f"IDLE-STUNDENLOHN: +{cr:,} Cr überwiesen"
                        if co:
                            msg += f", +{co} Data Core{'s' if co != 1 else ''}"
                        self.show_message(msg, duration=2.6)
                # AUFTRAG 22: Core-Zaehler in den Save spiegeln (Neustart-
                # resistent; die verbrauchten Sekunden laufen schon mit dem
                # Save-Heartbeat, hier kommt der Core-Stand dazu).
                self.modules.idle_live_cores_used = int(
                    getattr(self.idle_combat, "idle_cores_used", 0))
        # PAKET 8.6: Save-Heartbeat haelt "saved_at" frisch (Basis des
        # Offline-Einkommens; schuetzt ausserdem den Fortschritt bei
        # Abstuerzen).
        self._save_heartbeat += dt
        if self._save_heartbeat >= rpg_config.IDLE_SAVE_HEARTBEAT_S:
            self._save_heartbeat = 0.0
            self._save_modules()

        if self.state == self.INTRO:
            if self.intro_frames:
                self.intro_timer += dt
                if self.intro_timer >= _sequence_duration(self.intro_frames):
                    self.state = self.TITLE
            return

        if self.state in (self.STAGE_CLEAR, self.VICTORY):   # AUFTRAG 6: auch VICTORY
            if self.victory_frames:
                self.victory_timer += dt * 2.0
                full = _sequence_duration(self.victory_frames)
                if self.victory_timer >= full:
                    self.victory_timer = full
            return

        if self.state == self.LOADING:
            self.loading_time += dt
            if self.loading_time >= 2.5:
                self.state = self.MENU
            return

        if self.state == self.DEFEAT:
            # PAKET 8.7: Video laeuft einmal durch, danach bleibt der
            # Endbildschirm mit TOUCH-BUTTONS stehen (kein Auto-Sprung,
            # keine Tastatur-Hinweise - siehe _layout_defeat). Der untere
            # Bereich der eigenen Defeat-Animation enthaelt eingebrannte
            # {R}/{ESC}-Buttons - die Endkarte ueberdeckt genau diesen
            # Streifen mit Touch-Buttons.
            if self.defeat_frames:
                self.defeat_timer += dt
                full = _sequence_duration(self.defeat_frames)
                if self.defeat_timer > full:
                    self.defeat_timer = full
            return

        if self.state == self.PAUSED:
            return

        self.fortress.update(dt)
        self.movement.update(dt)
        self.upgrade_fx.update(dt)   # PAKET 7C: Upgrade-Animationen ticken
        self.map_scene.update(dt)    # PAKET 7F: Zoom-/Szenen-Uebergaenge ticken

        engine_lvl = self.modules.get("antrieb").level
        self.engine_effect.update(dt, engine_lvl)

        if self.state == self.PLAYING:
            self._advance_weapon_recoil(dt)
        center = self.movement.get_position(self.fortress.x, self.fortress.y)
        if self.debug_mode:
            # Debug-Werkzeug: EINE frei verschiebbare Kanone (unveraendert)
            combat_sel = self.idle_combat if self.idle_mode else self.pve
            poses = self._weapon_mount_poses(combat_sel, center,
                                             self.movement.get_angle())
            poses = poses[:1]
            if poses:
                poses[0]["mount_world"] = (
                    center[0] + self.debug_cannon_offset[0],
                    center[1] + self.debug_cannon_offset[1])
                pose = poses[0]
                if pose.get("modular_cannon"):
                    meta = modular_ships.gun_meta(pose["hull_level"], pose["weapon_level"])
                    delta = modular_ships.gun_delta(pose["hull_level"], pose["weapon_level"],
                        pose["art_scale"], pose["rotation_deg"], pose["barrel"], meta["emit_frame"])
                else:
                    delta = player_weapon_art.muzzle_delta(pose["weapon_level"], pose["weapon_view"],
                        pose["art_scale"], pose["rotation_deg"], pose["barrel"])
                if delta is not None:
                    pose["muzzle_world"] = (pose["mount_world"][0] + delta[0],
                                            pose["mount_world"][1] + delta[1])
            self._weapon_runtime_mounts = poses
            mounted_cannons = [pose["muzzle_world"] for pose in poses]
        else:
            combat_sel = self.idle_combat if self.idle_mode else self.pve
            poses = self._weapon_mount_poses(
                combat_sel, center, self.movement.get_angle())
            self._weapon_runtime_mounts = poses
            mounted_cannons = [pose["muzzle_world"] for pose in poses]

        if self.state == self.PLAYING:
            combat = self.idle_combat if self.idle_mode else self.pve
            combat.ship_collision_level = self.modules.ship_hull_level
            combat.ship_collision_angle = self.movement.get_angle()
            combat.weapon_art_scale = poses[0]["effect_scale"] if poses else 0.0
            combat.weapon_art_view = poses[0]["weapon_view"] if poses else "standard"
            combat.weapon_modular_fx = bool(poses and poses[0]["modular_fx"])
            before_items = tuple(combat.muzzle_flashes)
            if self.idle_mode:
                self.idle_combat.update(dt, center, mounted_cannons)
            else:
                run = getattr(self, "_expedition", None)
                if run and run.current:
                    if not self.pve.stage_cleared:
                        run.random_call(self.pve.update, dt, center, mounted_cannons)
                else:
                    self.pve.update(dt, center, mounted_cannons)
                if not self.pve.stage_cleared and not self.pve.is_defeated:
                    if (self.pve.try_crew_repair(self._use_repair_cell)
                            and self.pve.crew_room.free_repair):
                        self.show_message("FELDMEISTER · NOTREPARATUR AKTIV", 2.0)
            self._apply_weapon_shot_feedback(combat, poses, before_items)
            try:   # PAKET A3: Defekt-Schutzschalter
                self.fx.update(dt, combat, center)
            except Exception:
                self._fx_broken("update")
            # PAKET 8.3: Einschlags-FX am Schiff aktualisieren (update + decay)
            ship_wx, ship_wy = self.movement.get_position(self.fortress.x,
                                                          self.fortress.y)
            self.damage_fx.update(dt, combat, (ship_wx, ship_wy))
            # PAKET 8.7: Schiff brennt, sobald die Huelle unter 50 % faellt
            self.burn_fx.update(
                dt,
                combat.player_hp / max(1.0, combat.max_player_hp),
                (ship_wx, ship_wy))
            if getattr(self, "_expedition", None):
                self._ops_advance(dt)
                return
            # PAKET 8: Quest-Fortschritt aus echten Gefechts-Ereignissen
            # (Deltas der Kill-Statistik; neues Gefecht startet bei 0).
            seen = self._kill_seen["idle" if self.idle_mode else "active"]
            for k, metric in (("normal", "kills"), ("elite", "elite_kills"),
                              ("boss", "boss_kills")):
                cur = combat.kill_stats[k]
                if cur < seen[k]:            # neues Gefechts-Objekt
                    seen[k] = 0
                d = cur - seen[k]
                seen[k] = cur
                if d > 0 and (not self.idle_mode
                              or rpg_config.QUEST_COUNT_IDLE_KILLS):
                    self.quests.record(metric, d)
                if d > 0 and not self.idle_mode:
                    self._record_kill_milestones(metric, d)

            if hasattr(self.pve, 'data_cores_earned') and self.pve.data_cores_earned > 0:
                n_cores = self.pve.data_cores_earned
                self.modules.data_cores += n_cores
                self.pve.data_cores_earned = 0
                self.quests.record("cores_earned", n_cores)   # PAKET 8 (aktiv)
                self._save_modules()

            if not self.idle_mode and self.pve.is_defeated:
                self.quests.note_loss()      # PAKET 8: Mission nicht mehr 'clean'
                # PAKET 8.4: Video von vorn - auch beim zweiten Tod in
                # derselben Session laeuft die Sequenz voll durch.
                self.defeat_timer = 0.0
                self._defeat_exit_timer = 0.0
                self.state = self.DEFEAT
                return

            if not self.idle_mode:
                result = self.pve.get_result()
                if result["won"] and self.state == self.PLAYING:
                    # AUFTRAG 6: Endspiel-Erkennung VOR complete_stage -
                    # AUFTRAG 19: die letzte Kampagne ist Sektor
                    # rpg_config.CAMPAIGN_COUNT, Stufe 15 deren
                    # Finale. Dann: VICTORY-Screen + NG+.
                    final_win = (self.selected_sector
                                 == rpg_config.CAMPAIGN_COUNT
                                 and self.pve.stage_id == 15)
                    ship_mission = bool(self.active_ship_mission_id)
                    self.modules.complete_stage(
                        campaign_id=self.selected_sector,
                        stage_id=self.pve.stage_id,
                        credits_earned=result["credits_earned"], persist=False
                    )
                    if not ship_mission:
                        self.modules.research_mission_win(self.selected_sector, self.pve.stage_id)
                    if self.active_ship_mission_id:
                        self.modules.complete_ship_mission(
                            self.active_ship_id, self.active_ship_mission_id, persist=False)
                        self.active_ship_mission_id = None
                    # PAKET 8: Spieler-XP + Quest-Fortschritt fuer Missionsende
                    self.last_xp_gain = rpg_config.campaign_xp(
                        self.pve.stage_id, bool(getattr(self.pve, "is_repeat", False)))
                    self.last_levelups, _ = self.rpg.add_xp(self.last_xp_gain)
                    if self.skill_v2_profile is not None:
                        if ship_mission:
                            self.skill_v2_profile = live_profile.service().record_level(
                                self.skill_v2_profile, self.rpg.level)
                        else:
                            self.skill_v2_profile, self.modules.skilltree_state = live_profile.record_win(
                                self.modules.skilltree_state, self.skill_v2_profile, self.rpg.level,
                                self.selected_sector, self.pve.stage_id)
                    if final_win:
                        self.modules.ng_plus = int(getattr(self.modules, "ng_plus", 0)) + 1
                    self.milestones.set_level(self.rpg.level)
                    if self.last_levelups:
                        self._award_level_cores(self.last_levelups)
                        self._sync_modules_to_combat()
                    self.milestones.record("stage_clears", 1)
                    self.quests.record_mission_clear()
                    self._save_modules()
                    self.last_stage_reward = result["credits_earned"]
                    self.victory_timer = 0.0
                    if final_win:
                        # AUFTRAG 6: NEW GAME+ freischalten (Grad +1) und
                        # sofort auf beide Gefechte syncen - der naechste
                        # Einsatz laeuft mit skalierten Gegnern/Beute.
                        self._sync_modules_to_combat()
                        self.state = self.VICTORY
                    else:
                        self.state = self.STAGE_CLEAR
                    SFX.play_victory_audio()
                    return
        elif self.state != self.PAUSED:
            try:   # PAKET A3: Defekt-Schutzschalter
                self.fx.update(dt, None)
            except Exception:
                self._fx_broken("update")
            self.damage_fx.update(dt, None)   # PAKET 8.3: Shake/Vignette klingen ab

    def credits_display(self):
        """Anzeige-Stand des Credits-Zaehlers (Zahllauf)."""
        return int(round(self._disp_credits or 0.0))

    # ---------------- Aktionen (Fire-on-Release) ----------------
    def _fire(self, bid):
        SFX.play("click", 0.4)
        if getattr(self, "_upgrade_panel", None):
            kind, key = self._upgrade_panel
            if bid == "req_close":
                self._upgrade_panel = None
            elif bid == "req_buy":
                quote = self.modules.upgrade_quote(kind, key)
                if quote and quote.ready:
                    self._upgrade_panel = None
                    if kind == "ship":
                        self._buy_ship()
                    else:
                        self._buy_module(key)
            return
        # PUNKT-4-FIX: snd_q (Quests) und snd_s (Beschwoerung) waren im
        # Tupel nicht enthalten - die Buttons wurden gezeichnet, ein Klick
        # tat aber nichts. Jetzt schalten alle fuenf Sound-Icons um.
        if bid in ("snd_menu", "snd_res", "snd_stg", "snd_q", "snd_s"):
            self._toggle_sound()
            return
        st = self.state

        if st in (self.TITLE, self.SLOTS, self.CONFIRM):
            self._slot_action(bid)
            return

        if st == self.INTRO:
            self.state = self.TITLE
            return

        if st == self.MENU:
            # PAKET 8.6: Idle-Bericht blockiert das Menue bis zum Abholen
            if self._idle_report:
                if bid == "idle_collect":
                    self._collect_idle_report()
                return
            # PAKET 8.1: aktiven Menuepunkt merken (deutlicher Cyan-Akzent)
            if bid in ("btn_idle", "btn_research", "btn_skills", "btn_stages", "btn_modes",
                       "btn_daily", "btn_weekly", "btn_summon", "btn_milestones",
                       "btn_settings"):
                self._nav_active = bid
            if bid == "btn_saves":
                self._return_to_title()
            elif bid == "btn_idle":
                self.idle_mode = True
                self.idle_combat.stage_id = self.modules.highest_stage
                self._sync_modules_to_combat()
                # PAKET 8.8b: frische Idle-Sitzung (1h-Auszahlung).
                # AUFTRAG 22: das 8-h-Max bleibt am PERSISTIERTEN 24-h-
                # Fenster - nur ein abgelaufenes Fenster gibt es neu frei.
                self._idle_live_at = time.time()
                self.idle_combat.campaign_id = max(1, min(rpg_config.CAMPAIGN_COUNT,
                                                         self.modules.highest_campaign))
                self.idle_combat.income_frozen = (
                    self._idle_state()["paid_seconds"] >= idle_economy.PAID_LIMIT)
                self._idle_auto_t = 0.0
                self._idle_session_t = 0.0
                self.state = self.PLAYING
            elif bid == "btn_research":
                self._fortress_navigate("ship")
                self.state = self.RESEARCH
            elif bid == "btn_skills":
                self.nexus.select(None)
                self.skill_v2_view = None
                self._skill_migration_open = False
                self.state = self.SKILLTREE
            elif bid in ("btn_stages", "menu_campaign"):
                self._nav_active = "btn_stages"
                self.selected_sector = 0
                self._map_deselect()
                self.state = self.STAGES
            elif bid == "btn_modes":
                self.state = self.MODES
            elif bid == "btn_settings":
                self.settings_return_state = self.MENU
                self.state = self.SETTINGS
            elif bid == "btn_daily":            # PAKET 8: Daily-Quests
                self.quests.refresh()
                self.state = self.QUESTS_DAILY
            elif bid == "btn_weekly":           # PAKET 8: Weekly-Quests
                self.quests.refresh()
                self.state = self.QUESTS_WEEKLY
            elif bid == "btn_milestones":
                self.state = self.MILESTONES
            elif bid == "btn_summon" and not self._summoning_in_interior():
                self._summon_from_interior = False
                self._summon_tab = "summon"
                self.state = self.SUMMON
            elif bid == "menu_left":            # PAKET 8: Leisten-Scroll
                self._menu_scroll = max(0.0, self._menu_scroll - u(150))
            elif bid == "menu_right":
                self._menu_scroll = min(float(self._menu_max_scroll),
                                        self._menu_scroll + u(150))
            elif bid == "btn_quit":
                self._quit()
            elif bid == "snd_menu":
                self._toggle_sound()
            return

        if st == self.MODES:
            if bid == "modes_back":
                self.state = self.MENU
            elif bid.startswith("mode_"):
                self._open_mode(bid[len("mode_"):])
            return

        # ---------------- PAKET 8: QUEST-SCREEN ----------------
        if st == self.MILESTONES:
            if bid == "ms_back":
                self.state = self.MENU
            elif bid == "snd_ms":
                self._toggle_sound()
            elif bid.startswith("ms_claim_"):
                milestone_id = bid[len("ms_claim_"):]
                rewards = self.milestones.claim(milestone_id)
                if rewards:
                    self._apply_rewards(rewards, "MEILENSTEIN")
                else:
                    self.show_message("Meilenstein noch nicht verfuegbar")
            return

        if st in (self.QUESTS_DAILY, self.QUESTS_WEEKLY):
            scope_key = "daily" if st == self.QUESTS_DAILY else "weekly"
            if bid == "q_back":
                self.state = self.MENU
            elif bid == "q_tab_d" and scope_key != "daily":
                self.state = self.QUESTS_DAILY
            elif bid == "q_tab_w" and scope_key != "weekly":
                self.state = self.QUESTS_WEEKLY
            elif bid in ("q_bonus", "q_bonus_go"):
                rw = self.quests.claim_bonus(scope_key)
                if rw:
                    self._apply_rewards(rw, "BONUS")
                else:
                    self.show_message("Bonus noch nicht verfuegbar")
            elif bid.startswith("q_claim_"):
                # PAKET 8.7 FIX: Off-by-One (bid[7:] lieferte "_id" statt
                # "id") - genau deshalb liess sich KEINE Daily-Quest
                # abholen. Korrekt: Praefix "q_claim_" hat 8 Zeichen.
                rw = self.quests.claim(scope_key, bid[len("q_claim_"):])
                if rw:
                    self._apply_rewards(rw, "QUEST")
                else:
                    self.show_message("Belohnung nicht verfuegbar")
            elif bid.startswith("qcard_"):
                # PAKET 8.7 MOBILE: Tipp auf die GANZE Karte holt ab
                rw = self.quests.claim(scope_key, bid[len("qcard_"):])
                if rw:
                    self._apply_rewards(rw, "QUEST")
                else:
                    self.show_message("Belohnung nicht verfuegbar")
            return

        # ---------------- PAKET 8: BESCHWOERUNG ----------------
        if st == self.SUMMON:
            if bid == "sm_back":
                self._exit_summoning()
            elif bid == "sm_tab_sum":
                self._summon_tab = "summon"
            elif bid == "sm_tab_col":
                self._summon_tab = "collection"
            elif bid in ("sm_pull1", "sm_pull10"):
                self._do_summon("single" if bid == "sm_pull1" else "multi")
            elif bid == "sm_close":
                self._summon_result = None
            return

        if st == self.RESEARCH:
            if self._room_entered and self.selected_deck_id in OPS_ROOMS:
                if bid.startswith("ops_"):
                    self._ops_action(bid)
                    return
                if bid in ("room_exit", "res_back"):
                    if self.selected_deck_id == "navigation_center" and getattr(self,"_ops_log_open",False):
                        self._ops_log_open=False
                        return
                    if self.selected_deck_id == "navigation_center" and getattr(self, "_expedition", None):
                        self._ops_abort_confirm = True
                        self.show_message("EINSATZ · ABBRUCH ODER AUSFAHRT WÄHLEN")
                        return
                    self._ops_crew_draft = None
                    self._ops_role = None
                    self._ops_confirm_crew = False
            if getattr(self, "_energy_room_open", False) and bid.startswith("energy_ui_"):
                self._energy_room_action(bid)
                return
            if (bid == "energy_ui_open" and self._room_entered
                    and self.selected_deck_id in (energy_room.REACTOR, energy_room.DEFENSE)):
                self._energy_draft = energy_room.clean_config(self.modules.interior_energy_config,
                    self.modules.fortress_rooms.get(energy_room.REACTOR, 0),
                    self.modules.fortress_rooms.get(energy_room.DEFENSE, 0))
                self._energy_room_open = True
                return
            if bid.startswith("research_") and self._room_entered and self.selected_deck_id in ("lab", "production"):
                self._research_room_action(bid)
                return
            if bid == "room_ship":
                self._fortress_navigate("ship")
            elif bid == "res_rooms":
                self._fortress_navigate("junction")
            elif bid == "deck_corridor" or bid.startswith(("deck_select_", "room_select_")):
                if bid == "deck_corridor":
                    location_id = "central_corridor"
                elif bid.startswith("deck_select_"):
                    location_id = bid[len("deck_select_"):]
                else:
                    location_id = bid[len("room_select_"):]
                if self._fortress_navigate("room", location_id) and location_id == "summoning":
                    self._summon_from_interior = True
                    self._summon_tab = "summon"
                    self._summon_result = None
                    self.state = self.SUMMON
            elif bid in ("room_exit", "res_back"):
                self._fortress_navigate("back")
            elif bid.startswith("hangar_slot_") and self._room_entered and self.selected_deck_id == "hangar_deck":
                self._hangar_ui_slot = int(bid.rsplit("_", 1)[1])
                self._hangar_ui_preview = self.modules.interior_hangar_slots[self._hangar_ui_slot]
            elif bid.startswith("hangar_role_") and self._room_entered and self.selected_deck_id == "hangar_deck":
                role = bid[len("hangar_role_"):]
                self._hangar_ui_preview = role
                slot = getattr(self, "_hangar_ui_slot", 0)
                count = self._interior_hangar_slot_count()
                allowed = (self.modules.get("hangar").level > 1 or role == "hunter") and hangar.slot_allowed(
                    self.modules.interior_hangar_slots, slot, role, self.modules.hangar_interior_rank, count)
                if allowed:
                    try:
                        self.modules.configure_interior_hangar(slot, role, count)
                    except (ValueError, OSError) as exc:
                        self.show_message(str(exc))
            elif bid == "hangar_buy" and self._room_entered and self.selected_deck_id == "hangar_deck":
                try:
                    q = self.modules.upgrade_interior_hangar()
                    self.show_message(f"HANGAR · RANG {q['rank']}")
                    SFX.play("upgrade")
                except (ValueError, OSError) as exc:
                    self.show_message(str(exc))
            elif bid.startswith("cmd_room_") and self._room_entered and self.selected_deck_id == "command":
                self._command_room_action(bid)
            elif bid.startswith("room_upgrade_"):
                room_id = bid[len("room_upgrade_"):]
                if not self._room_entered or self.selected_deck_id != room_id:
                    return
                try:
                    quote = self.modules.upgrade_room(room_id)
                    button = self._ui.get(bid)
                    if button is not None:
                        button.enabled = False
                    self.show_message(f"{fortress_room_system.ROOMS[room_id]['name']} "
                                      f"auf Rang {self.modules.fortress_rooms[room_id]} "
                                      f"ausgebaut · {quote['effect']}")
                    SFX.play("upgrade")
                except (ValueError, OSError) as exc:
                    self.show_message(str(exc))
            elif bid == "room_craft":
                if not self._room_entered or self.selected_deck_id != "production":
                    return
                try:
                    count = self.modules.craft_repair_cell()
                    self.show_message(f"Reparaturzelle gefertigt · Vorrat {count}")
                    SFX.play("upgrade")
                except (ValueError, OSError) as exc:
                    self.show_message(str(exc))
            elif bid == "res_ship":
                self.sel_module = "ship"
            elif bid == "res_upgrade":
                if self.sel_module == "ship":
                    self._buy_ship()
                elif self.sel_module:
                    self._buy_module(self.sel_module)
            elif bid.startswith("mod_"):
                # PAKET 7B: Chip-Leiste (Alternative zur Direktwahl am Schiff)
                if self.sel_module != bid[4:]:
                    SFX.play("click", 0.4)
                self.sel_module = bid[4:]
            elif bid.startswith("res_"):
                self._buy_module(bid[4:])
            return

        if st == self.STAGES:
            if bid == "map_track":
                self.campaign_track = "ship" if self.campaign_track == "planet" else "planet"
                self.selected_sector = 0
                self._map_deselect()
            elif bid == "stg_back":
                self.state = self.MENU
                self._map_deselect()
                self.selected_sector = 0
            elif bid == "stg_close":
                self.selected_sector = 0
            elif bid == "map_close":
                # PAKET 7F: Szene schliessen spielt den Zoom zurueck zur Karte
                if self.map_scene.active:
                    self.map_scene.close()
                else:
                    self._map_deselect()
            elif bid == "scene_close":
                self.map_scene.close()
            elif bid == "scene_second":
                # PAKET 7F: vorhandenes Stufen-Sheet ueber der Szene oeffnen
                oid = self.map_sel
                if oid and oid.startswith("sector_"):
                    sec = int(oid.split("_")[1])
                    if sec <= self.modules.highest_campaign:
                        self.selected_sector = sec
            elif bid == "scene_primary":
                # PAKET 7F: Kampfstart ueber den BEKANNTEN Pfad (_map_action)
                self._map_action()
            elif bid == "map_second":
                if self.campaign_track == "ship":
                    self.campaign_track = "planet"
                    return
                oid = self.map_sel
                if oid and oid.startswith("sector_"):
                    sec = int(oid.split("_")[1])
                    if sec <= self.modules.highest_campaign:
                        # NEU: Auswahl bleibt bestehen - der Planet bleibt
                        # hinter dem Stufen-Sheet angehoben stehen.
                        self.selected_sector = sec
            elif bid == "map_primary":
                self._map_action()
            elif bid.startswith("stage_"):
                self._try_enter_stage(int(bid[6:]))
            return

        if st == self.SKILLTREE:
            if self.skill_v2_profile is not None and bid.startswith("v2_"):
                self._live_skill_action(bid[3:])
                return
            if bid == "nex_migrate":
                self._skill_migration_plan = self._migration_preview()
                self._skill_migration_open = True
            elif bid == "nex_migrate_confirm":
                self._confirm_v2_migration()
            elif bid == "nex_migrate_cancel":
                self._skill_migration_open = False
            elif bid == "nex_back":
                self.state = self.MENU
            elif bid == "nex_train":
                self._skill_train()
            elif bid == "nex_respec":
                self._quantum_skill_respec()
            elif bid == "nex_close":
                self.nexus.select(None)
            return

        if st == self.SETTINGS:
            if bid == "set_back":
                self.state = self.settings_return_state
            elif bid == "set_sound":
                self._toggle_sound()
            elif bid == "set_full":
                self._toggle_fullscreen()
            elif bid == "set_debug":
                self.debug_mode = not self.debug_mode
                self.show_message(f"DEBUG MODUS: {'AN' if self.debug_mode else 'AUS'}")
            elif (bid == "set_test_arena" and combat_test_arena.ENABLED
                  and self.debug_mode):
                self.test_arena = combat_test_arena.CombatTestArena(self)
                self.test_arena._load_animation()
                self.state = self.TEST_ARENA
            return

        if st == self.TEST_ARENA:
            if self.test_arena and self.test_arena.handle_click(bid) == "exit":
                self.test_arena = None
                self.state = self.SETTINGS
            return

        if st == self.PLAYING:
            if bid == "hud_energy" or bid.startswith("hud_energy_"):
                self._energy_hud_action(bid)
                return
            if bid == "hud_research":
                self._research_hud = True
                return
            if bid.startswith("hud_research_"):
                action = bid[len("hud_research_"):]
                if action == "close":
                    self._research_hud = False
                elif self.pve.research_action(action):
                    self.show_message("GERÄT · EINSATZ BESTÄTIGT")
                    if action != "secondary" and action != "mode":
                        self._research_hud = False
                else:
                    self.show_message("GERÄT · VORAUSSETZUNG NICHT ERFÜLLT")
                return
            if bid.startswith("hud_cmd_") or bid == "hud_command":
                self._command_hud_action(bid)
                return
            if getattr(self, "_hangar_tech_open", False):
                if bid == "hud_tech_close":
                    self._hangar_tech_open = False
                elif bid.startswith("hud_tech_"):
                    if self.pve.activate_hangar_tech(bid[len("hud_tech_"):]):
                        self._hangar_tech_open = False
                        self.show_message("TECHNIK · SYSTEMIMPULS AKTIV")
                    else:
                        self.show_message("TECHNIK · IMPULS DERZEIT OHNE WIRKUNG")
                return
            if self.show_upgrades:
                if bid == "upg_close":
                    self.show_upgrades = False
                elif bid.startswith("upg_"):
                    self._buy_module(bid[4:])
                return
            if bid == "hud_pause":
                self._v2_actions_page = False
                self.state = self.PAUSED
            elif bid == "hud_sound":
                self._toggle_sound()
            elif bid == "hud_tech":
                self._hangar_tech_open = True
            elif bid == "hud_guard":
                self._shield_guard()
            elif bid == "hud_main_fire":
                self.pve.toggle_main_fire()
            elif bid == "hud_emp":
                if self.pve.activate_emp():
                    self.show_message("EMP-IMPULS · ANGRIFF UNTERBROCHEN")
                else:
                    self.show_message("EMP-IMPULS · KEIN UNTERBRECHBARES ANGRIFFSFENSTER")
            elif bid == "hud_dodge_up":
                self.pve.activate_dodge(-1)
            elif bid == "hud_dodge_down":
                self.pve.activate_dodge(1)
            elif bid == "hud_scan":
                self._use_room_scan()
            elif bid == "hud_repair":
                self._use_repair_cell()
            elif bid == "hud_upgrades":
                self.show_upgrades = True
            elif bid == "hud_overdrive":
                self._overdrive()
            elif bid.startswith("hud_champ"):      # AUFTRAG 8
                try:
                    self._champ_skill(int(bid[len("hud_champ"):]))
                except ValueError:
                    return
            return

        if st == self.PAUSED:
            if bid == "pau_v2":
                self._v2_actions_page = True
                return
            if bid == "pau_v2_back":
                self._v2_actions_page = False
                return
            if bid.startswith("pau_v2_"):
                actions = {
                    "formation": self.pve.toggle_fleet_formation,
                    "discharge": self.pve.activate_bastion_discharge,
                    "logistics": self.pve.activate_logistics,
                    "emp": self.pve.activate_emp,
                    "dodge_up": lambda: self.pve.activate_dodge(-1),
                    "dodge_down": lambda: self.pve.activate_dodge(1),
                    "overdrive": self.pve.activate_overdrive,
                }
                action = actions.get(bid[len("pau_v2_"):])
                if self._v2_actions_page and action:
                    if not action():
                        self.show_message("Fähigkeit momentan nicht verfügbar.")
                    self._v2_actions_page = False
                    self.state = self.PLAYING
                return
            if bid == "pau_resume":
                self._v2_actions_page = False
                self.state = self.PLAYING
            elif bid == "pau_settings":
                self.settings_return_state = self.PAUSED
                self.state = self.SETTINGS
            elif bid == "pau_sound":
                self._toggle_sound()
            elif bid == "pau_giveup":
                if getattr(self, "_expedition", None) and not self.idle_mode:
                    if self.pve.command_room:
                        self.pve.command_room.settle(self.pve._command_pay)
                    self._ops_close(False)
                    return
                self._collect_idle_loot()
                if not self.idle_mode and getattr(self.pve, "command_room", None):
                    self.pve.command_room.settle(self.pve._command_pay)
                self._command_hud_key = None
                self._command_aiming = False
                self.state = self.MENU
            return

        if st == self.DEFEAT:
            # Ein Tap auf das Video beendet nur die Sequenz und oeffnet
            # die Auswahl. Neustart/Startseite sind danach getrennte Ziele.
            if bid == "def_skip":
                if self.defeat_frames:
                    self.defeat_timer = _sequence_duration(self.defeat_frames)
            elif bid == "def_restart":
                self._restart_stage()
            elif bid == "def_home":
                SFX.stop_music()
                self._map_deselect()
                self.selected_sector = 0
                self.state = self.MENU
            return

        if st in (self.STAGE_CLEAR, self.VICTORY):   # AUFTRAG 6: gleiche Buttons
            if bid == "vic_skip":
                if self.victory_frames:
                    self.victory_timer = _sequence_duration(self.victory_frames)
            elif bid == "vic_next":
                # AUFTRAG 20 (PUNKT 3): naechste Etage DIREKT aus dem
                # Sieg-Screen starten - kein Zwangsrückweg zur Karte.
                nxt = self._next_stage_target()
                if nxt is None:
                    self.show_message("Kein Folgeeinsatz verfuegbar")
                    return
                SFX.stop_music()
                self.victory_timer = 0.0
                campaign, stage, _label = nxt
                self._map_deselect()
                self.selected_sector = campaign
                self._try_enter_stage(stage)
            elif bid == "vic_continue":
                SFX.stop_music()
                campaign = self.selected_sector if self.selected_sector > 0 else self.pve.campaign_id
                self.state = self.STAGES
                self._map_deselect()
                self.selected_sector = 0
                repeat = (campaign, 1) in self.modules.completed_stages   # PAKET 7C
                self.pve = PvECombat(is_idle=False, campaign_id=campaign, stage_id=1,
                                     ship_level=self.modules.ship_level, is_repeat=repeat,
                                     ng_plus=int(getattr(self.modules, "ng_plus", 0)))
                self.victory_timer = 0.0
            return

    def _draw_upgrade_requirements(self):
        kind, key = self._upgrade_panel
        quote = self.modules.upgrade_quote(kind, key)
        if quote is None:
            self._upgrade_panel = None
            return
        W, H = ui_kit.W, ui_kit.H
        width = min(W - u(28), u(510))
        from upgrade_unlocks import detail_rows
        details = detail_rows(quote.requirements)
        height = min(H - u(24), u(100) + len(details) * u(25))
        panel = pygame.Rect(0, 0, width, height)
        panel.center = (W // 2, H // 2)
        overlay(SCREEN, 205)
        glass_panel(SCREEN, panel, accent=VIOLET, radius=u(16), alpha=240, width=2)
        name = "Schiffsrumpf" if kind == "ship" else self.modules.get(key).name
        neon_text(SCREEN, f"{name.upper()}  /  STUFE {quote.target}", F(13),
                  ui_kit.NEON_PINK, (panel.centerx, panel.y + u(14)), "midtop", 1)
        text(SCREEN, "FREISCHALTBEDINGUNGEN", F(11), MUTED,
             (panel.x + u(18), panel.y + u(38)))
        button_h = min(u(34), max(1, panel.h // 6))
        row_top = panel.y + u(56)
        button_y = panel.bottom - button_h - u(12)
        step = max(1, (button_y - row_top - u(4)) // len(details))
        for index, cells in enumerate(details):
            for column, row in enumerate(cells):
                col = GREEN if row.met else RED
                cell_w = (panel.w - u(36)) // len(cells)
                x = panel.x + u(18) + column * cell_w
                value = row.text()
                font = fit_font_box(value, 12, max(1, cell_w - u(4)), max(1, step - 1))
                text(SCREEN, value, font, col, (x, row_top + index * step))
        bw = (panel.w - u(48)) // 2
        self._ui = {
            "req_close": Btn("req_close", pygame.Rect(panel.x + u(16), button_y, bw, button_h),
                             "ZURÜCK", accent=VIOLET),
            "req_buy": Btn("req_buy", pygame.Rect(panel.right - u(16) - bw, button_y, bw, button_h),
                           "KAUFEN", accent=GREEN, enabled=quote.ready),
        }
        for button in self._ui.values():
            draw_compact_btn(SCREEN, button, pressed=self._pressed(button.id))

    def _buy_module(self, key):
        quote = self.modules.upgrade_quote("module", key)
        if quote and not quote.ready:
            self._upgrade_panel = ("module", key)
            return
        old_level = self.modules.get(key).level
        try:
            self.modules.upgrade(key)
            self._sync_modules_to_combat()
            SFX.play("upgrade")
            self._start_upgrade_fx(key, old_level + 1)   # PAKET 7C: Feedback
            self.quests.record("module_upgrades", 1)     # PAKET 8: Quest-Fortschritt
            self.milestones.record("upgrades", 1)
            self._save_modules()
        except (ValueError, OSError) as e:
            self.show_message(str(e))

    def _buy_ship(self):
        """PAKET 7E: Das Schiff SELBST aufwerten (Schiffs-Rumpf, Stufe 1-12).
        Steigende Hüllenboni und +3% Schaden je Stufe, dazu ein neues Schiffsbild
        (fortress/ship_lvl_<Stufe>.png) + Upgrade-Animation am Schiff."""
        quote = self.modules.upgrade_quote("ship")
        if quote and not quote.ready:
            self._upgrade_panel = ("ship", None)
            return
        try:
            price = self.modules.upgrade_ship()
        except (ValueError, OSError) as e:
            self.show_message(str(e))
            return
        new_lvl = self.modules.ship_hull_level
        self._sync_modules_to_combat()
        self.milestones.record("upgrades", 1)
        self._save_modules()
        # Bild + Caches: neues Schiff sofort ueberall sichtbar
        self.fortress.set_level(new_lvl)
        self._fit_cache.clear()
        _ship_scaled.clear()
        SFX.play("upgrade")
        stage = self._werft_stage
        if stage is not None:
            ship = self._werft_ship_rect(stage)
            self.upgrade_fx.start("ship", new_lvl, ship.centerx, ship.centery,
                                  ICE, rect=ship)
        self.show_message(f"SCHIFF AUFGEWERTET: STUFE {new_lvl}/12 "
                          f"({price} Cr - +80 Hülle, +3% Schaden)")

    def _start_upgrade_fx(self, key, new_level):
        """PAKET 7C: Upgrade-Animation starten (Werft: am Schiff-Hotspot,
        Gefecht-Sheet: auf der Modul-Karte)."""
        try:
            col = self.HOTSPOT_COL.get(key, CYAN)
            if self.state == self.RESEARCH and self._werft_stage:
                hs = self._werft_hotspots().get(key)
                if hs:
                    self.upgrade_fx.start(key, new_level, hs[0], hs[1], col,
                                          rect=self._werft_ship_rect(self._werft_stage))
                    return
            if self.state == self.PLAYING and self.show_upgrades:
                b = self._ui.get("upg_" + key)
                if b is not None:
                    self.upgrade_fx.start(key, new_level, b.rect.centerx,
                                          b.rect.centery, col, rect=b.rect)
                    return
            # Fallback: Schiffsposition in der Arena
            combat = self.idle_combat if self.idle_mode else self.pve
            s, ox, oy, _aw, _ah = self._view()
            s, ox, oy = combat_render_view(s, ox, oy)
            sx, sy = self.movement.get_position(self.fortress.x, self.fortress.y)
            self.upgrade_fx.start(key, new_level, ox + sx * s, oy + sy * s, col)
        except Exception as e:
            # Nur Optik-Animation: Schlaegt sie fehl, laeuft das Gefecht
            # unveraendert weiter - der Fehler wird jetzt aber sichtbar.
            _log.warning("Upgrade-Animation fehlgeschlagen (%s): %s", key, e)

    def _try_enter_stage(self, stage, ship_mission_id=None):
        sector = self.selected_sector
        unlocked = (sector < self.modules.highest_campaign or
                    (sector == self.modules.highest_campaign and stage <= self.modules.highest_stage))
        if unlocked:
            self._collect_idle_loot()
            self.idle_mode = False
            self.map_scene.abort()   # PAKET 7F: Szene schliesst beim Einsatz
            # PAKET 7C: Wiederholung einer bereits geschafften Stufe?
            repeat = (sector, stage) in self.modules.completed_stages
            # A2: NG+-Grad mitgeben (fehlerhaft in A1 vergessen - die
            # Gegner-/Beute-Skalierung griff auf Karten-Einsaetzen nicht).
            self.pve = PvECombat(is_idle=False, campaign_id=sector, stage_id=stage,
                                 ship_level=self.modules.ship_level, is_repeat=repeat,
                                 ng_plus=int(getattr(self.modules, "ng_plus", 0)))
            self._prepare_room_loadout(self.pve)
            self.active_ship_mission_id = ship_mission_id
            self._sync_modules_to_combat(new_round=True)
            self.quests.begin_mission()   # PAKET 8: Mission startet 'clean'
            self._reset_idle_grace()
            self.state = self.PLAYING
        else:
            self.show_message(f"Stufe {stage} ist gesperrt! Schaffe erst fruehere Stufen.")

    # ---------------- PAKET 7A: Galaxiekarten-Logik ----------------
    def _map_select(self, oid):
        """Kartenobjekt auswaehlen - NUTZER-FASSUNG (ueberarbeitet):
          1. Klick  : Das Gebiet HEBT SICH HERVOR (Planet loest sich
                      sichtbar aus der Karte, Umgebung dunkelt leicht
                      ab, Info-Panel + Hinweis-Chip). Die Karte bleibt
                      VOLL ersichtlich. Klick woanders waehlt um.
          2. Klick  : SEKTOR -> STUFENANSICHT: das bekannte Stufen-Sheet
                      oeffnet UEBER der Karte; Auswahl + Anhebung
                      bleiben sichtbar. Gesperrte Sektoren melden die
                      Sperre. Kampagnenziele oeffnen die Stufenauswahl.
        Panel-Aktionen (KAMPF STARTEN / STUFEN) wirken weiter auf die
        Selektion - der Direkteinstieg ueber die Buttons bleibt."""
        if oid != self.map_sel:
            SFX.play("click", 0.4)
            self.map_sel = oid
            self.gmap.select(oid)
            return                       # 1. Klick: nur hervorheben
        obj = world_map.BY_ID.get(oid)
        if not obj:
            return
        if oid.startswith("sector_"):
            sec = int(oid.split("_")[1])
            if self.campaign_track == "ship":
                self._map_action()
                return
            if sec > self.modules.highest_campaign:
                # Gleiche Sperr-FRUEHWARNUNG wie _map_action
                self.show_message(
                    f"SEKTOR {sec} GESPERRT  \u00b7  schliesse erst Sektor "
                    f"{sec - 1} (Stufe 15) ab")
                return
            SFX.play("click", 0.4)
            # 2. Klick: STUFENANSICHT. Bewusst KEIN _map_deselect() -
            # der Planet bleibt hinter dem Sheet angehoben stehen.
            self.selected_sector = sec
        elif not self.map_scene.active:
            SFX.play("click", 0.4)
            self.map_scene.open(oid, obj["uv"])   # Signale: Zoom + Detail

    def _map_deselect(self):
        if self.map_sel:
            self.map_sel = None
            self.gmap.select(None)
        if self.map_scene.active:
            self.map_scene.abort()

    def _map_action(self):
        """Primaer-Aktion des gewaehlten Kartenobjekts.
        PAKET 7D: Die Karte ist Kampagne - nur noch Missionsstarts
        (Sektor, Feindsignale) und der Boss-Kampf. Menues (Werft, Nexus,
        Idle) erreicht man ueber die Befehlsleiste, nicht ueber die Karte."""
        oid = self.map_sel
        if not oid:
            return
        mods = self.modules
        if oid.startswith("sector_"):
            sec = int(oid.split("_")[1])
            if self.campaign_track == "ship":
                mission = campaign_system.next_ship_mission(
                    mods.ship_campaign_progress, self.active_ship_id)
                if mission is None:
                    self.show_message("SCHIFFSKAMPAGNE ABGESCHLOSSEN")
                    return
                if sec != mission["planet"]:
                    target = campaign_system.planet_profile(mission["planet"])
                    self.show_message(f"NÄCHSTE SCHIFFSMISSION: {target['name']}")
                    return
                if mods.ship_hull_level < mission["hull"]:
                    self.show_message(f"BENÖTIGT: SCHIFFSHÜLLE STUFE {mission['hull']}")
                    return
                self.selected_sector = sec
                self._try_enter_stage(mission["stage"], ship_mission_id=mission["id"])
                if self.state == self.PLAYING:
                    self._map_deselect()
                return
            if sec > mods.highest_campaign:
                # A2: Sperr-FRUEHWARNUNG statt stiller Abbruch (Nutzer:
                # "die Kampagnen sollten gesperrt sein. Sprich Erde
                # abgeschlossen, dann kann man zum naechsten Planeten").
                self.show_message(
                    f"SEKTOR {sec} GESPERRT  ·  schliesse erst Sektor "
                    f"{sec - 1} (Stufe 15) ab")
                return
            self.selected_sector = sec
            stage = mods.highest_stage if sec == mods.highest_campaign else 15
            self._try_enter_stage(stage)
        elif oid == "signal_a":
            # FEINDSIGNALE: Feindverband im aktiven Sektor - naechster Einsatz
            self.selected_sector = mods.highest_campaign
            self._try_enter_stage(mods.highest_stage)
        elif oid == "signal_b":
            if mods.highest_stage >= 15:
                self.selected_sector = mods.highest_campaign
                self._try_enter_stage(15)
            else:
                return
        self._map_deselect()

    def _map_states(self):
        """Status aller Kartenobjekte (Daten: module_system - unveraendert).
        AUFTRAG 19: dynamisch ueber ALLE Sektoren (rpg_config.CAMPAIGN_COUNT)."""
        mods = self.modules
        states = {}
        ship_mission = campaign_system.next_ship_mission(
            mods.ship_campaign_progress, self.active_ship_id) \
            if self.campaign_track == "ship" else None
        for sec in range(1, rpg_config.CAMPAIGN_COUNT + 1):
            done = sum(1 for (c, _s) in mods.completed_stages if c == sec)
            if sec in mods.completed_campaigns:
                status, scol, col = "ABGESCHLOSSEN", GREEN, GREEN
            elif sec == mods.highest_campaign:
                status, scol, col = "AKTIV", CYAN, CYAN
            elif sec < mods.highest_campaign:
                status, scol, col = "FREIGEGEBEN", GREEN, GREEN
            else:
                status, scol, col = "GESPERRT", MUTED, MUTED
            states[f"sector_{sec}"] = {
                "name": SECTOR_DATA[sec]["name"], "status": status,
                "status_col": scol, "col": col,
                "pulse": sec == mods.highest_campaign,
                "progress": done / 15.0,
            }
            if ship_mission and ship_mission["planet"] == sec:
                ready = (mods.ship_hull_level >= ship_mission["hull"]
                         and (sec < mods.highest_campaign or
                              (sec == mods.highest_campaign
                               and ship_mission["stage"] <= mods.highest_stage)))
                states[f"sector_{sec}"].update(
                    status="SCHIFFSMISSION" if ready else "SCHIFFSMISSION GESPERRT",
                    status_col=CYAN if ready else MUTED,
                    col=CYAN if ready else MUTED, pulse=ready)
        states["signal_a"] = {
            # PAKET 7D: Feindsignale = aktiver Feindverband im Kampagnen-Sektor
            "name": "FEINDSIGNALE",
            "status": f"VERBAND IM SEKTOR {mods.highest_campaign}",
            "status_col": GREEN, "col": GREEN, "pulse": True,
            "lines": [f"Naechster Einsatz: Sektor {mods.highest_campaign} \u00b7 "
                      f"Stufe {mods.highest_stage}"]}
        boss_ready = mods.highest_stage >= 15
        states["signal_b"] = {"name": "BOSS-SIGNAL",
                              "status": "BOSS BEREIT" if boss_ready else "GESPERRT",
                              "status_col": AMBER if boss_ready else MUTED,
                              "col": AMBER if boss_ready else MUTED,
                              "pulse": boss_ready,
                              "lines": [] if boss_ready else
                              [f"Erreiche Stufe 15 in Sektor {mods.highest_campaign}"]}
        return states

    def _map_panel_info(self):
        """Panel-Inhalt fuer das gewaehlte Kartenobjekt (oder None).
        PAKET 7F: liefert zusaetzlich tag/story/battles fuer das
        Szenen-Panel (VERFUEGBARE KAEMPFE)."""
        oid = self.map_sel
        if not oid or oid not in world_map.BY_ID or self.selected_sector > 0:
            return None
        mods = self.modules
        st = self._map_states()[oid]
        loc = map_locations.LOCATIONS.get(oid, {})
        info = {"title": st["name"], "accent": st.get("col", CYAN),
                "status": st["status"], "status_col": st.get("status_col", WHITE),
                "progress": st.get("progress"), "lines": list(st.get("lines", [])),
                "primary": None, "second": None, "progress_text": None,
                "hint": None,
                "tag": loc.get("kind", ""), "story": "", "battles": []}
        if oid.startswith("sector_"):
            sec = int(oid.split("_")[1])
            if self.campaign_track == "ship":
                return self._ship_campaign_panel_info(sec, st)
            done = int(round((st.get("progress") or 0.0) * 15))
            info["progress_text"] = f"{done}/15 STUFEN"
            # PAKET 7D: Story-Zeile des Sektors (Kampagnen-Bezug)
            story = SECTOR_DATA[sec].get("story", "")
            info["story"] = story
            if sec > mods.highest_campaign:
                info["lines"] = [f"Voraussetzung: Sektor {sec - 1} vollstaendig abschliessen"]
                info["battles"] = [{"label": f"SEKTOR {sec - 1} ABSCHLIESSEN",
                                    "note": "GESPERRT", "col": MUTED}]
            else:
                stage = mods.highest_stage if sec == mods.highest_campaign else 15
                info["primary"] = ("KAMPF STARTEN", st.get("col", CYAN), True)
                info["second"] = ("STUFEN", VIOLET, True)
                # NUTZER-FLOW: der Hinweis-Chip erklaert den 2. Klick
                info["hint"] = "NOCHMAL ANTIPPEN \u00b7 STUFEN \u00d6FFNEN"
                info["lines"] = [f"Naechster Einsatz: Stufe {stage}"]
                # PAKET 7F: verfuegbare Kaempfe (Kampagnensystem unveraendert)
                battles = [{"label": f"STUFE {stage}", "note": "N\u00c4CHSTER EINSATZ",
                            "col": CYAN}]
                if sec in mods.completed_campaigns:
                    battles = [{"label": "ALLE STUFEN 1-15",
                                "note": "WIEDERHOLBAR", "col": GREEN}]
                else:
                    for stg in (5, 10):
                        if (sec, stg) in mods.completed_stages:
                            battles.append({"label": f"ELITE \u00b7 STUFE {stg}",
                                            "note": "GESCHAFFT", "col": GREEN})
                        elif stg <= mods.highest_stage:
                            battles.append({"label": f"ELITE \u00b7 STUFE {stg}",
                                            "note": "OFFEN", "col": MAGENTA})
                    if mods.highest_stage >= 15:
                        battles.append({"label": "BOSS \u00b7 STUFE 15",
                                        "note": "BEREIT", "col": AMBER})
                info["battles"] = battles[:4]
        elif oid == "signal_a":
            info["primary"] = ("EINSATZ STARTEN", GREEN, True)
            info["hint"] = "NOCHMAL ANTIPPEN \u00b7 EINSATZ-DETAILS"
            info["story"] = ("Feindlicher Verband im Anmarsch - abfangen, "
                             "bevor er den Sektor erreicht.")
            info["lines"] = [f"Naechster Einsatz: Sektor {mods.highest_campaign} \u00b7 "
                             f"Stufe {mods.highest_stage}",
                             "Feindlicher Verband im Anmarsch - abfangen!"]
            info["battles"] = [{"label": f"SEKTOR {mods.highest_campaign} \u00b7 "
                                         f"STUFE {mods.highest_stage}",
                                "note": "ABFANGEN", "col": GREEN}]
        elif oid == "signal_b":
            if mods.highest_stage >= 15:
                info["primary"] = ("BOSS-ANGRIFF", AMBER, True)
                info["hint"] = "NOCHMAL ANTIPPEN \u00b7 BOSS-DETAILS"
                info["story"] = "Das Flaggschiff des Sektors wartet."
                info["lines"] = [f"Sektor {mods.highest_campaign} \u00b7 Stufe 15",
                                 "Das Flaggschiff des Sektors wartet."]
                info["battles"] = [{"label": "BOSS \u00b7 STUFE 15",
                                    "note": "FLAGSCHIFF", "col": AMBER}]
            else:
                info["story"] = "Ein gewaltiges Signal laeuert im Nebel."
                info["lines"] = [f"Erreiche Stufe 15 in Sektor {mods.highest_campaign}"]
                info["battles"] = [{"label": "BOSS \u00b7 STUFE 15",
                                    "note": "GESPERRT", "col": MUTED}]
        return info

    def _room_campaign_intel(self, sector):
        level = self.modules.command_interior_rank
        if level <= 0:
            return None
        profile = campaign_system.planet_profile(sector) or {}
        roster = tuple(profile.get("roster", ()))
        bosses = profile.get("bosses", {})
        if level == 1:
            return f"INTEL · ELITE {5 if 5 in bosses else '—'} / {10 if 10 in bosses else '—'} · FLAGGSCHIFF STUFE 15"
        if level == 2:
            names = " · ".join(str(k).replace("_", " ").upper() for k in roster[:4])
            return f"FEINDSIGNATUREN · {names}"
        boss_names = []
        for stage, key in sorted(bosses.items()):
            cfg = pve_sys.boss_cfg_for(sector, stage) or {}
            if key is None:
                elite = campaign_system.elite_type_for(sector, stage) or "unbekannt"
                boss_names.append(f"{stage:02d}: ELITE · {elite.upper()}")
                continue
            attacks = pve_sys.BOSS_ATTACKS.get(cfg.get("type"), ())
            patterns = "/".join(dict.fromkeys(
                str(attack.get("pattern", "")).upper() for attack in attacks))
            if key == "dragon":
                # The dragon aims its breath during the telegraph and locks it on release.
                patterns = "AIMED BEAM"
            boss_names.append(
                f"{stage:02d}: {cfg.get('name', str(key).replace('_', ' ').upper())}"
                + (f" · {patterns}" if patterns else ""))
        return "BOSS-INTEL · " + "  /  ".join(boss_names)

    def _ship_campaign_panel_info(self, planet_id, planet_state):
        """Render the selected planet as a mission node in the active hull track."""
        profile = campaign_system.ship_profile(self.active_ship_id) or {}
        missions = profile.get("missions", ())
        completed = self.modules.ship_campaign_progress.get(self.active_ship_id, [])
        mission = campaign_system.next_ship_mission(
            self.modules.ship_campaign_progress, self.active_ship_id)
        info = {
            "title": profile.get("name", "SCHIFFSKAMPAGNE"),
            "accent": CYAN, "status": "SCHIFFSKAMPAGNE",
            "status_col": CYAN, "progress": None,
            "progress_text": f"{min(len(completed), len(missions))}/{len(missions)} MISSIONEN",
            "lines": [profile.get("trait", "")], "primary": None,
            "second": ("PLANETENKAMPAGNE", VIOLET, True),
            "hint": None, "tag": "EIGENE SCHIFFSPROGRESSION",
            "story": "", "battles": [],
        }
        if mission is None:
            info.update(status="REIHE ABGESCHLOSSEN", status_col=GREEN,
                        accent=GREEN, story="Alle Schiffskampagnen-Missionen sind abgeschlossen.",
                        lines=["Planetfortschritt und Schiffserfolge bleiben getrennt."],
                        battles=[{"label": "ALLE MISSIONEN", "note": "GESCHAFFT", "col": GREEN}])
            return info

        mission_planet = campaign_system.planet_profile(mission["planet"])
        info["title"] = mission["title"] if mission["planet"] == planet_id else profile.get("name", "SCHIFFSKAMPAGNE")
        info["story"] = mission["objective"]
        info["battles"] = [{"label": mission["title"],
                            "note": f"{mission_planet['name']} · STUFE {mission['stage']}",
                            "col": CYAN}]
        if mission["planet"] != planet_id:
            info["status"] = "NÄCHSTER EINSATZ"
            info["status_col"] = MUTED
            info["lines"] = [f"Nächste Station: {mission_planet['name']}",
                             f"Hülle {mission['hull']} erforderlich"]
            return info

        self_planet_unlocked = (mission["planet"] < self.modules.highest_campaign or
                                (mission["planet"] == self.modules.highest_campaign and
                                 mission["stage"] <= self.modules.highest_stage))
        hull_ready = self.modules.ship_hull_level >= mission["hull"]
        enabled = self_planet_unlocked and hull_ready
        info["tag"] = f"SCHIFF · {self.active_ship_id.upper()}"
        info["status"] = "MISSION BEREIT" if enabled else "VORAUSSETZUNGEN FEHLEN"
        info["status_col"] = CYAN if enabled else MUTED
        info["primary"] = ("SCHIFFSMISSION STARTEN", CYAN, enabled)
        info["hint"] = "EINSATZ ÜBER DEN PLANETEN STARTEN"
        info["lines"] = [f"Hülle {self.modules.ship_hull_level}/{mission['hull']} erforderlich",
                         ("Planetmission freigeschaltet" if self_planet_unlocked
                          else f"Schließe Planet {mission['planet'] - 1} bis Stufe 15 ab")]
        return info

    def _toggle_fullscreen(self):
        try:
            pygame.display.toggle_fullscreen()
            self.show_message("VOLLBILD umgeschaltet")
        except Exception as e:
            self.show_message(f"Vollbild nicht moeglich: {e}")

    # ---------------- Layouts (einzige Quelle fuer Rects) ----------------
    def _save_card_rects(self):
        W, H = ui_kit.W, ui_kit.H
        top, bottom, gap = u(76), H - u(58), u(8)
        height = max(1, (bottom - top - gap * (SLOT_COUNT - 1)) // SLOT_COUNT)
        return [pygame.Rect(u(24), top + i * (height + gap), W - u(48), height)
                for i in range(SLOT_COUNT)]

    def _layout_save_screen(self):
        W, H = ui_kit.W, ui_kit.H
        ui = {}
        if self.state == self.TITLE:
            for i, (bid, label, enabled) in enumerate((
                    ("slot_continue", "Spiel fortsetzen", self._last_slot is not None),
                    ("slot_new", "Neues Spiel", True),
                    ("slot_load", "Spielstand laden", True))):
                ui[bid] = Btn(bid, pygame.Rect(W // 2 - u(145), H // 2 - u(76) + i * u(50),
                                               u(290), u(42)), label, accent=CYAN,
                              enabled=enabled)
            ui["slot_quit"] = Btn("slot_quit", pygame.Rect(W // 2 - u(70), H - u(52),
                                                          u(140), u(34)), "Beenden", accent=MUTED)
        elif self.state == self.SLOTS:
            for i, card in enumerate(self._save_card_rects(), 1):
                occupied = self._slot_entries.get(i) is not None
                bw, bh = u(104), min(u(34), max(1, card.h - u(12)))
                choose = pygame.Rect(card.right - u(12) - bw * 2 - u(8),
                                     card.centery - bh // 2, bw, bh)
                delete = pygame.Rect(choose.right + u(8), choose.y, bw, bh)
                label = "Starten" if self._slot_mode == "new" and not occupied else \
                        "Ersetzen" if self._slot_mode == "new" else "Laden"
                ui[f"slot_choose_{i}"] = Btn(f"slot_choose_{i}", choose, label, accent=CYAN,
                                              enabled=occupied or self._slot_mode == "new")
                ui[f"slot_delete_{i}"] = Btn(f"slot_delete_{i}", delete, "Löschen", accent=RED,
                                              enabled=occupied)
            ui["slot_back"] = Btn("slot_back", pygame.Rect(u(24), H - u(46), u(112), u(34)),
                                   "Zurück", accent=MUTED)
        elif self.state == self.CONFIRM:
            for bid, label, x, color in (("slot_cancel", "Abbrechen", -u(120), MUTED),
                                         ("slot_yes", "Bestätigen", u(8), RED)):
                ui[bid] = Btn(bid, pygame.Rect(W // 2 + x, H // 2 + u(18), u(112), u(40)),
                              label, accent=color)
        return ui

    def draw_save_screen(self):
        W, H = ui_kit.W, ui_kit.H
        self._draw_menu_backdrop(overlay_alpha=112)
        self._ui = self._layout_save_screen()
        if self.state == self.TITLE:
            ui_kit.heading_text(SCREEN, "CORRIDOR SLAYER", 24, ui_kit.HOT_PINK,
                                (W // 2, H // 2 - u(118)), "center", int(W * .8))
        elif self.state == self.SLOTS:
            title = "NEUES SPIEL" if self._slot_mode == "new" else "SPIELSTAND LADEN"
            self._draw_header(title)
            for i, card in enumerate(self._save_card_rects(), 1):
                panel = pygame.Surface(card.size, pygame.SRCALPHA)
                panel.fill((12, 32, 48, 205))
                SCREEN.blit(panel, card.topleft)
                pygame.draw.rect(SCREEN, CYAN_SOFT, card, max(1, u(1)))
                meta = self._slot_entries.get(i)
                heading = f"Speicherplatz {i}"
                if meta is None:
                    detail = "Leer"
                elif meta.get("error"):
                    detail = "Spielstand nicht lesbar"
                else:
                    detail = f"Level {meta['level']}  ·  Sektor {meta['campaign']} / Stufe {meta['stage']}"
                left = card.x + u(12)
                text(SCREEN, heading, F(14), CYAN, (left, card.y + u(9)))
                text(SCREEN, detail, fit_font(detail, 11, max(u(70), card.w - u(260))),
                     WHITE, (left, card.y + u(30)))
                if meta and not meta.get("error"):
                    seconds = meta.get("play_time_s")
                    duration = "unbekannt" if seconds is None else f"{int(max(0, seconds) // 3600)} h {int(max(0, seconds) % 3600 // 60)} min"
                    if seconds is not None and not meta.get("play_time_known", True):
                        duration = f"ab Migration {duration}"
                    try:
                        saved = datetime.datetime.fromtimestamp(meta["saved_at"]).strftime("%d.%m.%Y %H:%M") if meta["saved_at"] > 0 else "unbekannt"
                    except (ValueError, OSError, OverflowError):
                        saved = "unbekannt"
                    detail = f"Spielzeit {duration}  ·  Zuletzt {saved}"
                    text(SCREEN, detail, fit_font(detail, 10, max(u(70), card.w - u(260))),
                         MUTED, (left, card.y + u(49)))
        else:
            action, slot = self._slot_confirm or ("", 0)
            title = "Spielstand löschen?" if action == "delete" else "Spielstand überschreiben?"
            ui_kit.heading_text(SCREEN, title, 19, WHITE, (W // 2, H // 2 - u(44)),
                                "center", int(W * .85))
            text(SCREEN, f"Speicherplatz {slot}", F(13), MUTED,
                 (W // 2, H // 2 - u(17)), "center")
        for bid, button in self._ui.items():
            draw_compact_btn(SCREEN, button, pressed=self._pressed(bid))
        if self._slot_error:
            message = self._slot_error
            text(SCREEN, message, fit_font(message, 11, W - u(32)), RED,
                 (W // 2, H - u(8)), "midbottom")

    def _layout_modes(self):
        W, H = ui_kit.W, ui_kit.H
        m, gap = margin(), u(8)
        width = min(u(560), W - 2 * m)
        x = (W - width) // 2
        height = min(u(66), max(1, (H - u(145) - 4 * gap) // len(game_modes.MODES)))
        buttons = {}
        for i, mode in enumerate(game_modes.MODES):
            bid = "mode_" + mode.key
            available = game_modes.entry_available(mode.key, self.modules.ship_hull_level,
                                                   self.modules.fortress_rooms)
            buttons[bid] = Btn(bid, pygame.Rect(x, u(66) + i * (height + gap), width, height),
                mode.name.upper(), game_modes.entry_hint(mode.key, self.modules.ship_hull_level,
                                                        self.modules.fortress_rooms),
                CYAN if available else VIOLET, enabled=available)
        buttons["modes_back"] = Btn("modes_back", pygame.Rect(x, H - u(56), width, u(42)),
                                    "ZURÜCK", "HAUPTMENÜ", CYAN)
        return buttons

    def draw_modes(self):
        self._draw_menu_backdrop(overlay_alpha=96)
        self._draw_header("SPIELMODI", CYAN)
        self._ui = self._layout_modes()
        for bid, button in self._ui.items():
            draw_compact_btn(SCREEN, button, pressed=self._pressed(bid))

    def _layout_menu(self):
        """PAKET 8.1: kompakte Navigationsleiste - 9 feste Buttons (~65x34,
        Gruppe ~55-65 % der Breite, zentriert, gleichmassige Abstaende).
        Bei schmalen Screens Scroll-Overflow mit Pfeilen. Alle bisherigen
        Button-IDs/Handler bleiben unveraendert; kurze Beschriftungen."""
        W, H = ui_kit.W, ui_kit.H
        ui = {}
        isz = icon_touch()
        ui["snd_menu"] = Btn("snd_menu", pygame.Rect(W - u(8) - isz, u(8), isz, isz),
                             icon=("sound_off" if SFX.muted else "sound_on"), accent=MUTED)
        ui["btn_saves"] = Btn("btn_saves", pygame.Rect(W - isz - u(138), u(8), u(124), isz),
                              "Spielstände", accent=CYAN)
        ui["menu_campaign"] = Btn(
            "menu_campaign", pygame.Rect(W // 2 - u(130), H - u(112), u(260), u(40)),
            "KAMPAGNE FORTSETZEN", "", GREEN, icon="map")
        items = [
            ("btn_idle", "IDLE", "play", CYAN),
            ("btn_research", "WERFT", "flask", MAGENTA),
            ("btn_skills", "NEXUS", "hex", AMBER),
            ("btn_stages", "GALAXIE", "map", GREEN),
            ("btn_modes", "MODI", "play", CYAN),
            ("btn_daily", "DAILY", "list", ICE),
            ("btn_weekly", "WEEKLY", "calendar", VIOLET),
        ]
        if not self._summoning_in_interior():
            items.append(("btn_summon", "SUMMON", "star", MAGENTA))
        items += [
            ("btn_milestones", "ZIELE", "target", AMBER),
            ("btn_settings", "SYSTEM", "gear", VIOLET),
            ("btn_quit", "ENDE", "power", RED),
        ]
        bar, btns = ui_kit.mini_bar_layout(items)
        self._menu_bar_rect = bar
        # PAKET 8.1: EINE Font fuer alle Beschriftungen (einheitliche
        # Schriftgroesse), laengstes Label ("GALAXIE") bestimmt die Groesse
        self._nav_font = ui_kit.nav_label_font()
        # PAKET 8.1: aktiver Menuepunkt (zuletzt gewaehlter Bereich)
        nav_active = getattr(self, "_nav_active", None)
        for b in btns:
            b.active = (b.id == nav_active)
        # PAKET 8: Overflow ermitteln (Mindestbreite der Buttons erreicht?)
        content_right = btns[-1].rect.right + u(6)
        self._menu_overflow = content_right > W
        self._menu_max_scroll = max(0, content_right - W + u(6))
        self._menu_scroll = max(0.0, min(self._menu_scroll, self._menu_max_scroll))
        if self._menu_overflow:
            off = int(self._menu_scroll)
            for b in btns:
                b.rect.x -= off
            aw = u(24)
            # Pfeile zuerst einsetzen (Hit-Test hat Vorrang am Rand)
            ui["menu_left"] = Btn("menu_left", pygame.Rect(0, bar.y + u(5), aw, bar.h - u(10)),
                                  icon="back", accent=CYAN,
                                  enabled=self._menu_scroll > 0.5)
            ui["menu_right"] = Btn("menu_right", pygame.Rect(W - aw, bar.y + u(5), aw, bar.h - u(10)),
                                   icon="forward", accent=CYAN,
                                   enabled=self._menu_scroll < self._menu_max_scroll - 0.5)
        for b in btns:
            ui[b.id] = b
        return ui

    def _research_hud_rect(self):
        W, H = ui_kit.W, ui_kit.H
        return pygame.Rect(max(margin(), (W-min(W-2*margin(), u(510)))//2),
                           int(H*.20), min(W-2*margin(), u(510)), min(int(H*.58), u(260)))

    def _layout_research_hud(self):
        r = self._research_hud_rect()
        rt = self.pve.research
        actions = []
        if rt.loadout.get("ammo"):
            actions.append(("arm", f"MUNITION SCHARF · {rt.ammo_left}"))
            if rt.loadout["ammo"] == "F09":
                actions.append(("mode", f"ZÜNDER · {rt.mode}"))
        if rt.aux in ("F05", "F08", "F11"):
            actions.append(("field", f"FRONTFELD · {rt.field_left}"))
            if self.pve.energy_room and self.pve.energy_room.can_reserve("field") and rt.field_left == 0:
                actions.append(("reserve_field", "RESERVE · FELD"))
        if rt.aux in ("F04", "F10"):
            actions.extend((("secondary", "NEBENZIEL WÄHLEN"), ("relay", f"RELAIS · {rt.relay_left}")))
        if rt.aux in ("F07", "F10"):
            actions.append(("mine", f"MINE · {rt.mine_left}"))
            if rt.aux == "F10":
                actions.append(("hybrid_mine", "VERBUNDMINE"))
        gap = u(5)
        bw = (r.w-3*gap)//2
        bh = max(u(27), min(u(40), (r.h-u(56))//max(1,(len(actions)+1)//2)))
        ui = {}
        for i, (action, label) in enumerate(actions):
            bid = "hud_research_" + action
            ui[bid] = Btn(bid, pygame.Rect(r.x+gap+(i%2)*(bw+gap), r.y+u(43)+(i//2)*(bh+gap),
                                           bw, bh), label, "", VIOLET)
        ui["hud_research_close"] = Btn("hud_research_close",
            pygame.Rect(r.x+gap, r.bottom-u(35), r.w-2*gap, u(30)), "SCHLIESSEN", "", CYAN)
        return ui

    def _draw_research_world(self, combat, T, scale):
        rt = getattr(combat, "research", None)
        if not rt:
            return
        def point(pos):
            x, y = T(*pos)
            return int(x), int(y)
        if rt.muzzle_pulse:
            pos, started, charged = rt.muzzle_pulse
            age = rt.clock-started
            if age < .16:
                p = point(pos)
                radius = max(3, int((5+35*age/.16)*scale))
                pygame.draw.circle(SCREEN, (255, 190, 110) if charged else (125, 220, 255),
                                   p, radius, max(1, int(2*scale)))
        for x, y, started, source in rt.effects:
            age = max(0., rt.clock-started)
            radius = max(2, int((4+38*age/.45)*scale))
            pygame.draw.circle(SCREEN, (175, 115, 255), point((x, y)), radius, max(1,int(scale)))
        for shot in combat.projectiles:
            if getattr(shot, "research_weapon", "") == "F01":
                p = point((shot.x, shot.y))
                color = (255, 170, 95) if shot.research_ammo else (135, 225, 255)
                pygame.draw.circle(SCREEN, color, p, max(3, int(6*scale)), max(1,int(scale)))
        if rt.beam:
            a, b = map(point, rt.beam)
            for color, width in (((48, 65, 142), 7), ((94, 212, 255), 4), ((233, 255, 255), 1)):
                pygame.draw.line(SCREEN, color, a, b, max(1, int(width*scale)))
            pygame.draw.circle(SCREEN, (173, 110, 255), b, max(3, int(7*scale)), 1)
            if rt.relay_link and rt.secondary:
                a = point(rt.beam[1])
                relay = point(rt.relay_link)
                b = point((rt.secondary.x, rt.secondary.y))
                pygame.draw.lines(SCREEN, (152, 100, 255), False, (a, relay, b), max(1, int(2*scale)))
        if rt.mine:
            m = rt.mine
            f = min(1., m["age"]/max(1e-9, m["travel"]))
            x = m["x"]*(1-f)+m["tx"]*f
            y = m["y"]*(1-f)+m["ty"]*f
            pos = point((x, y))
            pygame.draw.circle(SCREEN, (255, 160, 76), pos, max(3, int(6*scale)))
            if m["age"] >= m["travel"] + .8:
                pygame.draw.circle(SCREEN, (255, 125, 65), pos, max(4, int(70*scale)), 1)
        if rt.field_until > rt.clock and rt.field_hp > 0:
            x, y = getattr(combat, "_last_combat_center", None) or (100., 270.)
            pos = point((x+28, y))
            pygame.draw.arc(SCREEN, (90, 230, 255),
                (pos[0]-int(25*scale), pos[1]-int(32*scale), max(2,int(50*scale)), max(2,int(64*scale))),
                -math.pi/4, math.pi/4, max(1,int(3*scale)))

    def _layout_hud(self):
        """PAKET 7A: schmale Aktionsleiste unten - die Spielwelt bleibt frei."""
        W, H = ui_kit.W, ui_kit.H
        ui = {}
        bar = action_bar_rect()
        self._hud_bar_rect = bar
        if not self.idle_mode and getattr(self, "_energy_hud", False):
            return self._energy_hud_layout()
        if not self.idle_mode and getattr(self, "_research_hud", False):
            return self._layout_research_hud()
        isz = icon_touch()
        x = u(8)
        ui["hud_pause"] = Btn("hud_pause", pygame.Rect(x, bar.y + (bar.h - isz) // 2,
                                                       isz, isz), icon="pause", accent=CYAN)
        x += isz + u(6)
        ui["hud_sound"] = Btn("hud_sound", pygame.Rect(x, bar.y + (bar.h - isz) // 2,
                                                       isz, isz),
                              icon=("sound_off" if SFX.muted else "sound_on"), accent=MUTED)
        x += isz + u(6)
        if not self.idle_mode:
            lab_level = int(self.modules.fortress_rooms.get("lab", 0))
            if lab_level > 0:
                ui["hud_scan"] = Btn("hud_scan",
                    pygame.Rect(x, bar.y + (bar.h - isz) // 2, isz, isz),
                    "", "", VIOLET,
                    enabled=self.pve.room_scan_charges > 0, icon="target")
                x += isz + u(6)
            if (self.modules.repair_cells > 0 and
                    self.pve.repair_uses_left > 0):
                ui["hud_repair"] = Btn("hud_repair",
                    pygame.Rect(x, bar.y + (bar.h - isz) // 2, isz, isz),
                    "", "", GREEN,
                    enabled=self.pve.player_hp < self.pve.max_player_hp - 1,
                    icon="repair")
                x += isz + u(6)
            guard_cd = float(getattr(self.pve, "shield_guard_cd", 0.0) or 0.0)
            ui["hud_guard"] = Btn("hud_guard",
                                  pygame.Rect(x, bar.y + (bar.h - isz) // 2, isz, isz),
                                  icon="shield", accent=CYAN, enabled=(guard_cd <= 0.0))
            x += isz + u(6)                  # Platz fuer Champion-Buttons
            fire_w = min(u(64), max(u(44), int(W * .07)))
            ui["hud_main_fire"] = Btn("hud_main_fire",
                pygame.Rect(x, bar.y + (bar.h - isz) // 2, fire_w, isz),
                "FEUER", "AN" if getattr(self.pve, "main_fire_enabled", True) else "PAUSE",
                GREEN if getattr(self.pve, "main_fire_enabled", True) else MAGENTA)
            x += fire_w + u(5)
            compact_w = min(u(48), max(u(34), int(W * .09)))
            if rpg_config.TACTICAL_ABILITY_UNLOCKS.get("emp", False):
                ui["hud_emp"] = Btn("hud_emp", pygame.Rect(x, bar.y + (bar.h - isz) // 2,
                    compact_w, isz), "EMP", "Impuls", VIOLET,
                    enabled=getattr(self.pve, "emp_cd", 0.0) <= 0.0)
                x += compact_w + u(5)
            if rpg_config.TACTICAL_ABILITY_UNLOCKS.get("dodge", False):
                for bid, label in (("hud_dodge_up", "↑"), ("hud_dodge_down", "↓")):
                    ui[bid] = Btn(bid, pygame.Rect(x, bar.y + (bar.h - isz) // 2,
                        compact_w, isz), label, "Ausweichen", CYAN,
                        enabled=getattr(self.pve, "dodge_cd", 0.0) <= 0.0)
                    x += compact_w + u(5)
        od_learned = (bool(self.pve.arsenal_runtime.stats.overdrive)
                      if getattr(self, "skill_v2_profile", None) is not None and self.pve.arsenal_runtime
                      else self.skills.level_of("spez_overdrive") > 0)
        show_od = (not self.idle_mode) and od_learned
        bw_up = min(u(160), int(W * 0.32))
        bw_od = min(u(150), int(W * 0.30))   # AUFTRAG 8: vorab fuer Platz-Check
        yb = bar.y + u(6)
        bh = bar.h - u(12)
        ui["hud_upgrades"] = Btn("hud_upgrades",
                                 pygame.Rect(W - u(8) - bw_up, yb, bw_up, bh),
                                 "UPGRADES", "Module ausbauen", MAGENTA, icon="flask")
        if show_od:
            cd = float(self.pve.arsenal_runtime.cooldown_left if getattr(self, "skill_v2_profile", None) is not None
                       and self.pve.arsenal_runtime else getattr(self.pve, "overdrive_cd", 0.0) or 0.0)
            ui["hud_overdrive"] = Btn("hud_overdrive",
                                      pygame.Rect(W - u(8) - bw_up - u(8) - bw_od, yb,
                                                  bw_od, bh),
                                      "ÜBERTAKTUNG",
                                      ("BEREIT" if getattr(self, "skill_v2_profile", None) is not None else "BEREIT · 8s x2")
                                      if cd <= 0 else f"ABKLINGZEIT {int(cd)}s",
                                      VIOLET, enabled=(cd <= 0), icon="bolt")
        # AUFTRAG 8: CHAMPION-SKILL-BUTTONS (max. CHAMPION_HUD_BUTTONS).
        # Nur im aktiven Gefecht mit ausgeruesteten Helden - sonst bleibt
        # die Leiste exakt wie bisher. Platz-Kontrolle: sie stehen links in
        # der Leiste und ueberlappen die rechte Button-Gruppe nicht.
        if not self.idle_mode:
            grenze = W - u(8) - bw_up - u(8)
            if show_od:
                grenze -= bw_od + u(8)
            if (getattr(self.pve, "interior_hangar", None) is not None
                    and self.pve.interior_hangar.has("tech", self.pve._hangar_count())
                    and x + u(58) < grenze):
                h = self.pve.interior_hangar
                ui["hud_tech"] = Btn("hud_tech", pygame.Rect(x, bar.y + (bar.h-isz)//2, u(52), isz),
                    "TECH", f"{h.charges}/2", GREEN, enabled=h.clock >= h.tech_ready and h.charges > 0)
                x += u(58)
            _kurz = {"nova": "NOVA", "lyra": "LYRA", "ingenieur": "ING."}
            for ci, sk in enumerate(getattr(self.pve, "champ_skills", [])
                                    [:rpg_config.CHAMPION_HUD_BUTTONS]):
                bw_c = min(u(64), int(W * 0.17))
                if x + bw_c + u(6) > grenze:
                    break                    # kein Platz mehr - weniger Buttons
                cds = getattr(self.pve, "champ_cd", [])
                cd0 = float(cds[ci]) if ci < len(cds) else 0.0
                ui[f"hud_champ{ci}"] = Btn(
                    f"hud_champ{ci}",
                    pygame.Rect(x, bar.y + (bar.h - isz) // 2, bw_c, isz),
                    _kurz.get(sk.get("key"), sk.get("hero", "?")[:5]),
                    sk.get("name", ""), AMBER, enabled=(cd0 <= 0))
                x += bw_c + u(6)
        if getattr(self, "_hangar_tech_open", False) and not self.idle_mode:
            for i, (mode, label) in enumerate((("shield", "SCHILDWARTUNG"),
                    ("dodge", "FLUGSTEUERUNG"), ("repair", "NOTINSTANDSETZUNG"))):
                ui["hud_tech_" + mode] = Btn("hud_tech_" + mode, pygame.Rect(
                    W//2-min(u(170), W//3), int(H*.35)+i*u(48),
                    min(u(340), 2*(W//2-min(u(170), W//3))), u(42)), label, "SYSTEMIMPULS", CYAN)
            ui["hud_tech_close"] = Btn("hud_tech_close", pygame.Rect(W//2-u(70), int(H*.35)+u(144),
                u(140), u(36)), "SCHLIESSEN", "", MUTED)
        research = getattr(self.pve, "research", None)
        if not self.idle_mode and research and (research.weapon != "standard" or
                                    research.loadout.get("ammo") or research.aux):
            ui["hud_research"] = Btn("hud_research", pygame.Rect(W-margin()-u(132), u(58), u(132), u(34)),
                                     "GERÄTE", "EINSATZ", VIOLET)
        if not self.idle_mode and getattr(self.pve, "energy_room", None):
            ui["hud_energy"] = Btn("hud_energy", pygame.Rect(W//2-u(62), u(58), u(124), u(34)),
                                    "ENERGIE", "SYSTEME", CYAN)
        if not self.idle_mode and getattr(self.pve, "command_room", None):
            if getattr(self, "_command_hud_key", None) is not None:
                return self._layout_command_hud()
            command = self.pve.command_room
            status = f"SCHULD {command.debt:,.0f}" if command.debt > 0 else f"{command.points:.0f}/100 KP"
            ui["hud_command"] = Btn("hud_command", pygame.Rect(margin(), u(58), u(132), u(34)),
                                    "BEFEHLE", status, CYAN)
        return ui

    def _layout_upgrades(self):
        W, H = ui_kit.W, ui_kit.H
        ui = {}
        landscape = W > H
        if landscape:
            sh = int(H * 0.74)
            sw = min(W - u(16), u(860))
            rect = pygame.Rect((W - sw) // 2, H - sh - u(8), sw, sh)
            cols, rows = 4, 2            # PAKET 7B: 8 Zellen fuer 7 Module
        else:
            sh = int(H * 0.62)
            rect = pygame.Rect(u(8), H - sh - u(8), W - u(16), sh)
            cols, rows = 2, 4            # PAKET 7B: 8 Zellen fuer 7 Module
        cs = u(40)
        ui["upg_close"] = Btn("upg_close", pygame.Rect(rect.right - u(40) - u(10), rect.y + u(8),
                                                       u(40), u(40)),
                              icon="close", accent=RED)
        keys = list(self.modules.modules.keys())
        gap = u(10)
        head = u(48)
        cw = (rect.w - u(24) - gap * (cols - 1)) // cols
        ch = (rect.h - head - u(16) - gap * (rows - 1)) // rows
        for i, key in enumerate(keys):
            r = pygame.Rect(rect.x + u(12) + (i % cols) * (cw + gap),
                            rect.y + head + (i // cols) * (ch + gap), cw, ch)
            ui["upg_" + key] = Btn("upg_" + key, r, accent=CYAN)
        return ui, rect

    def _layout_research(self):
        """Shipyard stage, module selector and comparison panel."""
        W, H = ui_kit.W, ui_kit.H
        m, gap, icon = margin(), u(8), icon_touch()
        top = m + icon + u(12)
        body = pygame.Rect(m, top, W - 2 * m, H - top - m)
        ui = {
            "res_back": Btn("res_back", pygame.Rect(m, m, icon, icon), icon="back", accent=CYAN),
            "snd_res": Btn("snd_res", pygame.Rect(W - m - icon, m, icon, icon),
                           icon="sound_off" if SFX.muted else "sound_on", accent=MUTED),
        }
        if W >= H:
            selector = body.copy()
            selector.w = int((body.w - gap) * .53)
            panel = pygame.Rect(selector.right + gap, body.y,
                                body.right - selector.right - gap, body.h)
        else:
            selector = body.copy()
            selector.h = int((body.h - gap) * .44)
            panel = pygame.Rect(body.x, selector.bottom + gap, body.w,
                                body.bottom - selector.bottom - gap)
        keys = list(self.modules.modules)
        chip_h, action_h = u(44), u(44)
        chips_y = selector.bottom - 2 * chip_h - gap
        action_y = chips_y - gap - action_h
        stage = pygame.Rect(selector.x, selector.y, selector.w,
                            max(1, action_y - gap - selector.y))
        self._werft_stage, self._werft_panel = stage, panel
        action_w = (selector.w - gap) // 2
        ship_level = self.modules.ship_hull_level
        ui["res_ship"] = Btn("res_ship",
            pygame.Rect(selector.x, action_y, action_w, action_h),
            "RUMPF", f"STUFE {ship_level}/{SHIP_MAX_LEVEL}", ICE,
            active=self.sel_module == "ship")
        unlocked = self._interior_available()
        ui["res_rooms"] = Btn("res_rooms",
            pygame.Rect(selector.x + action_w + gap, action_y,
                        selector.w - action_w - gap, action_h),
            "INNENAUSBAU", "SCHIFFSMAP" if unlocked else
            f"ERFORDERT RUMPF 8 · AKTUELL {ship_level}",
            VIOLET, enabled=unlocked)
        cell_w = (selector.w - 3 * gap) // 4
        for index, key in enumerate(keys):
            row, col = divmod(index, 4)
            rect = pygame.Rect(selector.x + col * (cell_w + gap),
                               chips_y + row * (chip_h + gap), cell_w, chip_h)
            mod = self.modules.get(key)
            quote = self.modules.upgrade_quote("module", key)
            status = "MAX" if quote is None else "FREI" if quote.ready else "GESPERRT"
            ui["mod_" + key] = Btn("mod_" + key, rect, self.MOD_SHORT.get(key, mod.name).upper(),
                                   f"ST. {mod.level} · {status}",
                                   GREEN if status == "FREI" else VIOLET,
                                   active=self.sel_module == key)
        quote = self.modules.upgrade_quote("ship" if self.sel_module == "ship" else "module",
                                           None if self.sel_module == "ship" else self.sel_module)
        ui["res_upgrade"] = Btn("res_upgrade",
            pygame.Rect(panel.x + u(12), panel.bottom - action_h - u(10),
                        panel.w - u(24), action_h),
            "MAXIMAL" if quote is None else "UPGRADE KAUFEN" if quote.ready else "VORAUSSETZUNGEN",
            "" if quote is None else f"{quote.credits:,} Cr".replace(",", "."),
            GREEN if quote and quote.ready else VIOLET,
            enabled=quote is not None)
        return ui

    def _fortress_map_area(self):
        return pygame.Rect(margin(), u(82), ui_kit.W - 2 * margin(),
                           max(2, ui_kit.H - u(124)))

    def _fortress_map_rect(self):
        return fortress_map.hull_rect(self.modules.ship_hull_level,
                                      self._fortress_map_area(), modular_ships)


    def _layout_command_room(self, ui):
        W, H = ui_kit.W, ui_kit.H
        rank = self.modules.command_interior_rank
        page = getattr(self, "_command_room_page", 0) % 2
        keys = list(command_room.COMMANDS)[page * 5:page * 5 + 5]
        choice = getattr(self, "_command_room_choice", "decoy")
        width = min(W - 2*margin(), u(660))
        left = (W-width)//2
        gap = u(8)
        bw = (width-gap)//2
        bh = max(u(32), int(H*.105))
        for i, key in enumerate(keys):
            c = command_room.COMMANDS[key]
            label = ("AUSGERÜSTET" if key in self.modules.interior_command_loadout else
                     f"R{command_room.HULLS[c.rank-1]}" if c.rank > rank else "VERFÜGBAR")
            button = Btn("cmd_room_pick_"+key, pygame.Rect(left+(i%2)*(bw+gap),
                int(H*.23)+(i//2)*(bh+gap), bw, bh), c.label.upper(), label,
                CYAN if c.rank <= rank else MUTED)
            button.active = choice == key
            ui[button.id] = button
        ui["cmd_room_page"] = Btn("cmd_room_page", pygame.Rect(left+bw+gap, int(H*.23)+2*(bh+gap),
            bw, bh), "SEITE WECHSELN", f"{page+1}/2", VIOLET)
        c = command_room.COMMANDS.get(choice, command_room.COMMANDS["decoy"])
        chosen = choice in self.modules.interior_command_loadout
        can = c.rank <= rank and (chosen or len(self.modules.interior_command_loadout) < command_room.slots(rank))
        y = int(H*.79)
        ui["cmd_room_toggle"] = Btn("cmd_room_toggle", pygame.Rect(left, y, bw, u(39)),
            "ABLEGEN" if chosen else "AUSRÜSTEN", c.label, GREEN, enabled=can)
        quote = self.modules.room_upgrade_quote("command")
        ready = bool(quote and self.modules.ship_hull_level >= quote["hull"]
            and self.modules.highest_campaign >= quote["campaign"]
            and self.modules.credits >= quote["credits"] and self.modules.data_cores >= quote["cores"])
        upgrade_label = ("MAXIMAL" if not quote else "AUSBAUEN" if ready else
                         f"R{quote['hull']} ERFORDERLICH" if self.modules.ship_hull_level < quote["hull"]
                         else "RESSOURCEN FEHLEN")
        ui["room_upgrade_command"] = Btn("room_upgrade_command",
            pygame.Rect(left+bw+gap, y, bw, u(39)), upgrade_label,
            f"{quote['credits']:,} CR / {quote['cores']} C · R{quote['hull']}" if quote else "",
            CYAN, enabled=ready)

    def _draw_command_room(self):
        W, H = ui_kit.W, ui_kit.H
        rank = self.modules.command_interior_rank
        choice = getattr(self, "_command_room_choice", "decoy")
        c = command_room.COMMANDS.get(choice, command_room.COMMANDS["decoy"])
        overlay(SCREEN, 105)
        ui_kit.heading_text(SCREEN, "KOMMANDOZENTRALE", 16, CYAN, (W//2, u(18)), "midtop", int(W*.72))
        status = (f"RANG {rank}/5 · {len(self.modules.interior_command_loadout)}/"
                  f"{command_room.slots(rank)} PLÄTZE · {self.modules.credits:,} CR / "
                  f"{self.modules.data_cores} CORES")
        text(SCREEN, status, fit_font(status, 10, int(W*.8)), ICE, (W//2, u(49)), "midtop")
        panel = pygame.Rect(max(margin(), (W-min(W-2*margin(), u(660)))//2), int(H*.65),
                            min(W-2*margin(), u(660)), int(H*.12))
        glass_panel(SCREEN, panel, accent=CYAN, radius=8, alpha=232)
        lines = (f"{c.label.upper()} · {c.cost:.0f} KP · {c.cooldown:.0f} s",
                 c.description)
        for i, line in enumerate(lines):
            text(SCREEN, line, fit_font(line, 10, panel.w-u(22)), CYAN if i == 0 else ICE,
                 (panel.x+u(10), panel.y+u(5)+i*(panel.h//2)))
        for bid, button in self._ui.items():
            if bid == "snd_res" or bid == "res_back":
                ui_kit.draw_compact_icon_btn(SCREEN, button, pressed=self._pressed(bid))
            elif bid == "room_exit" or bid == "room_upgrade_command" or bid.startswith("cmd_room_"):
                draw_compact_btn(SCREEN, button, pressed=self._pressed(bid))

    def _command_room_action(self, bid):
        if bid.startswith("cmd_room_pick_"):
            key = bid[len("cmd_room_pick_"):]
            if key in command_room.COMMANDS:
                self._command_room_choice = key
        elif bid == "cmd_room_page":
            page = 1 - getattr(self, "_command_room_page", 0) % 2
            self._command_room_page = page
            self._command_room_choice = list(command_room.COMMANDS)[page*5]
        elif bid == "cmd_room_toggle":
            try:
                self.modules.configure_interior_command(getattr(self, "_command_room_choice", "decoy"))
            except (ValueError, OSError) as exc:
                self.show_message(str(exc))

    def _command_options(self, key):
        enemies = sorted(self.pve._command_targets(), key=lambda e: (e.x, e.y, id(e)))
        if key == "decoy":
            enemies = [e for e in enemies if self.pve._command_decoy_eligible(e)]
        if key == "breach":
            enemies = [e for e in enemies if self.pve._command_closed_armor(e) is not None]
        result = []
        for e in enemies:
            result.append((e, None))
            if key in ("focus", "analysis"):
                result.extend((e, m) for m in getattr(e, "boss_modules", ())
                              if not m.destroyed and m.attackable)
        return result

    @staticmethod
    def _command_option_name(pair):
        if not pair or pair[0] is None:
            return "KEIN ZIEL"
        e, m = pair
        name = str(getattr(e, "boss_name", "") or e.enemy_type).replace("_", " ").upper()
        return name + (f" · {m.component_id}" if m else " · KÖRPER")

    @staticmethod
    def _command_pair_index(options, pair):
        if pair:
            for i, (e, m) in enumerate(options):
                if e is pair[0] and m is pair[1]:
                    return i
        return -1

    def _command_hud_args(self, key):
        options = self._command_options(key)
        primary = getattr(self, "_command_hud_primary", None)
        alt = getattr(self, "_command_hud_alt", None)
        if self._command_pair_index(options, primary) < 0:
            primary = options[0] if options else (None, None)
        alts = [p for p in options if not (p[0] is primary[0] and p[1] is primary[1])]
        if self._command_pair_index(alts, alt) < 0:
            alt = alts[0] if alts else (None, None)
        self._command_hud_primary, self._command_hud_alt = primary, alt
        mode = getattr(self, "_command_hud_mode", "")
        reset = getattr(self, "_command_hud_reset", None)
        point = getattr(self, "_command_zone_point", None)
        if key == "barrage" and point is None and primary[0]:
            point = (primary[0].x, primary[0].y)
        return dict(target=primary[0], module=primary[1], alternate=alt[0],
                    alternate_module=alt[1], mode=mode, reset_key=reset, point=point,
                    use_reserve=bool(getattr(self, "_command_use_reserve", False)))

    def _command_reset_options(self):
        r = self.pve.command_room
        return [k for k in r.loadout if k not in ("emergency", "total", "bastion")
                and k not in r.active and r.ready.get(k, 0.)-r.clock >= 8.-1e-9]

    def _command_modes(self):
        roles = self.pve._hangar_roles()
        return [mode for mode, ok in (("attack", bool(set(roles) & hangar.OFFENSIVE)),
                ("protect", "shield" in roles), ("jam", "jammer" in roles)) if ok]

    def _command_hud_rect(self):
        W, H = ui_kit.W, ui_kit.H
        w, h = min(W-u(20), u(520)), min(H-u(22), int(H*.72))
        return pygame.Rect((W-w)//2, (H-h)//2, w, h)

    def _layout_command_hud(self):
        panel = self._command_hud_rect()
        x, y, w, h = panel
        key = self._command_hud_key
        ui = {}
        def button(bid, left, top, width, height, title, sub="", enabled=True):
            ui[bid] = Btn(bid, pygame.Rect(left, top, width, height), title, sub, CYAN, enabled=enabled)
        pad, gap = u(12), u(6)
        inner = w-2*pad
        button("hud_cmd_close", x+w-u(37), y+u(4), u(32), u(30), "×")
        if not key:
            for i, cmd in enumerate(self.pve.command_room.loadout):
                c = command_room.COMMANDS[cmd]
                runtime = self.pve.command_room
                active = runtime.active.get(cmd)
                remaining = max(0., runtime.ready.get(cmd, 0.) - runtime.clock)
                if active:
                    status = f"{'BEREIT' if active.armed else 'AKTIV'} · {max(0., active.until-runtime.clock):.1f} s"
                elif remaining > 0:
                    status = f"ABKLINGZEIT · {remaining:.1f} s"
                elif cmd == "emergency" and runtime.emergency_used:
                    status = "VERBRAUCHT"
                else:
                    status = f"{c.cost:.0f} KP · {c.cooldown:.0f} s"
                button("hud_cmd_pick_"+cmd, x+pad, y+int(h*(.23+.19*i)), inner, int(h*.16),
                       c.label.upper(), status)
        else:
            c = command_room.COMMANDS[key]
            args = self._command_hud_args(key)
            half = (inner-gap)//2
            top = y+int(h*.43)
            bh = max(u(30), int(h*.14))
            if key in ("decoy", "focus", "analysis", "breach", "counter", "fleet", "barrage"):
                button("hud_cmd_target", x+pad, top, half, bh, "ZIEL WECHSELN",
                       self._command_option_name((args["target"], args["module"])))
            if key == "analysis":
                button("hud_cmd_alt", x+pad+half+gap, top, half, bh, "ZWEITES ZIEL",
                       self._command_option_name((args["alternate"], args["alternate_module"])))
            if key == "barrage":
                button("hud_cmd_zone", x+pad+half+gap, top, half, bh, "ZONE SETZEN", "FELD ANTIPPEN")
            if key == "fleet":
                button("hud_cmd_mode", x+pad+half+gap, top, half, bh, "AUFTRAG",
                       {"attack":"ANGRIFF","protect":"SCHUTZ","jam":"STÖRUNG"}.get(args["mode"], "KEINER"))
            if key == "emergency":
                button("hud_cmd_reset", x+pad, top, inner, bh, "SPERRE WÄHLEN",
                       str(args["reset_key"] or "KEINE VERFÜGBAR").upper())
            energy = self.pve.energy_room
            if (energy and energy.can_reserve("command") and key not in energy_room.COMMAND_EXCLUDED):
                button("hud_cmd_reserve", x+pad, y+int(h*.30), inner, max(u(24), int(h*.11)),
                       "KOMMANDORESERVE", "EIN" if args["use_reserve"] else "AUS")
            reason = self.pve.activate_interior_command(key, preview=True, **args)
            cost = max(0., c.cost - (energy_room.RESERVE_DISCOUNT if args["use_reserve"] else 0.))
            button("hud_cmd_cast", x+pad, y+int(h*.64), inner, bh,
                   "AUSLÖSEN", reason or f"{cost:.0f} KP", not reason)
            button("hud_cmd_back", x+pad, y+int(h*.81), inner, bh, "ZURÜCK")
        return ui

    def _draw_command_hud(self):
        panel = self._command_hud_rect()
        overlay(SCREEN, 105)
        glass_panel(SCREEN, panel, accent=CYAN, radius=12, alpha=245, width=2)
        r = self.pve.command_room
        key = self._command_hud_key
        title = command_room.COMMANDS[key].label.upper() if key else "TAKTISCHE BEFEHLE"
        text(SCREEN, title, fit_font(title, 14, panel.w-u(26)), CYAN,
             (panel.centerx, panel.y+u(10)), "midtop")
        line = f"{r.points:.0f}/100 KP"
        if r.debt:
            line += f" · BASTIONSSCHULD {r.debt:,.0f}"
        text(SCREEN, line, fit_font(line, 10, panel.w-u(26)), AMBER,
             (panel.centerx, panel.y+u(34)), "midtop")
        if key:
            desc = command_room.COMMANDS[key].description
            text(SCREEN, desc, fit_font(desc, 10, panel.w-u(24)), ICE,
                 (panel.centerx, panel.y+int(panel.h*(.19 if self.pve.energy_room and
                     self.pve.energy_room.can_reserve("command") else .25))), "midtop")

    def _command_hud_action(self, bid):
        r = self.pve.command_room
        if not r:
            return
        if bid == "hud_command":
            self._command_hud_key = ""
        elif bid == "hud_cmd_close":
            self._command_hud_key = None
        elif bid == "hud_cmd_back":
            self._command_hud_key = ""
        elif bid.startswith("hud_cmd_pick_"):
            key = bid[len("hud_cmd_pick_"):]
            if key not in r.loadout:
                return
            self._command_hud_key = key
            self._command_use_reserve = False
            self._command_hud_primary = self._command_hud_alt = None
            self._command_zone_point = None
            self._command_hud_mode = (self._command_modes() or [""])[0] if key == "fleet" else ""
            self._command_hud_reset = (self._command_reset_options() or [None])[0]
        elif bid == "hud_cmd_reserve":
            self._command_use_reserve = not getattr(self, "_command_use_reserve", False)
        elif bid == "hud_cmd_zone":
            self._command_aiming = True
            self._command_hud_key = None
            self.show_message("SPERRFEUER · ZONE IM KAMPFFELD ANTIPPEN")
        elif bid in ("hud_cmd_target", "hud_cmd_alt"):
            key = self._command_hud_key
            args = self._command_hud_args(key)
            options = self._command_options(key)
            attr = "_command_hud_primary"
            if bid == "hud_cmd_alt":
                options = [p for p in options if not (p[0] is args["target"] and p[1] is args["module"])]
                attr = "_command_hud_alt"
            if options:
                i = self._command_pair_index(options, getattr(self, attr, None))
                setattr(self, attr, options[(i+1) % len(options)])
                if key == "barrage":
                    self._command_zone_point = None
        elif bid == "hud_cmd_mode":
            modes = self._command_modes()
            if modes:
                current = getattr(self, "_command_hud_mode", "")
                self._command_hud_mode = modes[(modes.index(current)+1) % len(modes)] if current in modes else modes[0]
        elif bid == "hud_cmd_reset":
            options = self._command_reset_options()
            if options:
                old = getattr(self, "_command_hud_reset", None)
                i = options.index(old) if old in options else -1
                self._command_hud_reset = options[(i+1) % len(options)]
        elif bid == "hud_cmd_cast":
            key = self._command_hud_key
            if key in r.loadout:
                error = self.pve.activate_interior_command(key, **self._command_hud_args(key))
                if error:
                    self.show_message(error)
                else:
                    self.show_message(command_room.COMMANDS[key].label.upper()+" · AKTIV")
                    self._command_hud_key = None

    def _draw_command_world(self, combat, scale, ox, oy):
        r = getattr(combat, "command_room", None)
        if not r or scale <= 0:
            return
        def pos(x, y):
            return round(ox+x*scale), round(oy+y*scale)
        for key, a in r.active.items():
            if key == "barrage" and a.point:
                center = pos(*a.point)
                pygame.draw.circle(SCREEN, (63, 180, 218), center,
                                   max(2, round(command_room.ZONE_RADIUS*scale)), 1)
            elif key in ("focus", "breach", "counter", "analysis") and a.target:
                center = pos(a.target.x, a.target.y)
                pygame.draw.circle(SCREEN, (98, 225, 247), center, max(4, round(18*scale)), 1)
        if "decoy" in r.active and combat._last_combat_center:
            x, y = combat._last_combat_center
            center = pos(x, y-command_room.DECOY_OFFSET if y >= 205 else y+command_room.DECOY_OFFSET)
            pygame.draw.circle(SCREEN, (112, 220, 247), center, max(3, round(12*scale)), 1)
            pygame.draw.line(SCREEN, (112, 220, 247), (center[0]-5, center[1]), (center[0]+5, center[1]), 1)

    def _interior_hangar_slot_count(self):
        fleet = getattr(self.pve, "drone_runtime", None)
        if fleet:
            return fleet.stats.count
        return pve_sys.hangar_drone_count(self.modules.get("hangar").level,
                                         self.pve.mod("extra_drones", 0))

    def _layout_interior_hangar(self, ui):
        W, H = ui_kit.W, ui_kit.H
        m, gap = margin(), u(6)
        count = self._interior_hangar_slot_count()
        rank = self.modules.hangar_interior_rank
        selected = min(5, max(0, getattr(self, "_hangar_ui_slot", 0)))
        self._hangar_ui_slot = selected
        sw = (W - 2*m - 5*gap) // 6
        for i in range(6):
            role = self.modules.interior_hangar_slots[i]
            ui[f"hangar_slot_{i}"] = Btn(f"hangar_slot_{i}",
                pygame.Rect(m + i*(sw+gap), int(H*.16), sw, int(H*.095)),
                f"PLATZ {i+1}", hangar.LABELS[role] if i < count else "INAKTIV",
                CYAN if selected == i else MUTED, enabled=i < count)
            ui[f"hangar_slot_{i}"].active = selected == i
        rw = (W - 2*m - 2*gap) // 3
        for i, role in enumerate(hangar.ROLES):
            available = rank >= hangar.UNLOCK[role]
            slots = self.modules.interior_hangar_slots
            loan = self.modules.get("hangar").level == 1
            allowed = (not loan or role == "hunter") and hangar.slot_allowed(slots, selected, role, rank, count)
            swap = allowed and sum(r == role for i, r in enumerate(slots) if i != selected) >= hangar.LIMIT[role]
            label = ("AB HANGAR 2" if loan and role != "hunter" else
                     "RUMPF " + str(hangar.HULLS[hangar.UNLOCK[role]-1]) if not available else
                     "TAUSCHEN" if swap else "WÄHLEN" if allowed else "LIMIT ERREICHT")
            ui["hangar_role_" + role] = Btn("hangar_role_" + role,
                pygame.Rect(m + (i % 3)*(rw+gap), int(H*(.29 + .105*(i//3))), rw, int(H*.092)),
                hangar.LABELS[role], label, CYAN if allowed else MUTED)
            ui["hangar_role_" + role].active = self.modules.interior_hangar_slots[selected] == role
        q = self.modules.hangar_interior_quote()
        ready = bool(q and self.modules.ship_hull_level >= q["hull"]
                     and self.modules.credits >= q["credits"] and self.modules.data_cores >= q["cores"])
        ui["hangar_buy"] = Btn("hangar_buy",
            pygame.Rect(W//2-min(u(220), W//3)//2, H-u(112), min(u(220), W//3), u(44)),
            "HANGAR AUSBAUEN" if q else "MAXIMAL AUSGEBAUT",
            (f"{q['credits']:,} CR · {q['cores']} CORES · R{q['hull']}" if q else ""),
            GREEN, enabled=ready)
        return ui

    def _draw_interior_hangar(self):
        W, H = ui_kit.W, ui_kit.H
        rank = self.modules.hangar_interior_rank
        count = self._interior_hangar_slot_count()
        slot = min(5, max(0, getattr(self, "_hangar_ui_slot", 0)))
        role = getattr(self, "_hangar_ui_preview", self.modules.interior_hangar_slots[slot])
        ui_kit.heading_text(SCREEN, "INTERIOR · HANGAR", 16, CYAN, (W//2, u(22)), "midtop", int(W*.72))
        subtitle = f"RANG {rank}/5 · {count}/6 PLÄTZE · {self.modules.credits:,} CR / {self.modules.data_cores} CORES"
        text(SCREEN, subtitle, fit_font(subtitle, 9, W-2*margin()), ICE, (W//2, u(52)), "midtop")
        for bid, button in self._ui.items():
            if bid.startswith(("hangar_slot_", "hangar_role_")) or bid in ("hangar_buy", "room_exit"):
                draw_compact_btn(SCREEN, button, pressed=self._pressed(bid))
        panel = pygame.Rect(margin(), int(H*.53), W-2*margin(), int(H*.225))
        glass_panel(SCREEN, panel, accent=CYAN, radius=8, alpha=218)
        lines = [f"PLATZ {slot+1} · {hangar.LABELS[role].upper()}", hangar.DESCRIPTIONS[role],
                 "FREI UMRÜSTBAR AUSSERHALB DES KAMPFES"]
        q = self.modules.hangar_interior_quote()
        if q:
            lines[-1] = (f"NÄCHSTER RANG {q['rank']} · RUMPF {q['hull']} · "
                         f"{q['credits']:,} CR / {q['cores']} CORES")
        else:
            lines[-1] = "HANGAR VOLLSTÄNDIG AUSGEBAUT"
        detail = (f"FREISCHALTUNG · RANG {hangar.UNLOCK[role]} / R{hangar.HULLS[hangar.UNLOCK[role]-1]}"
                  if rank < hangar.UNLOCK[role] else hangar.DETAILS[role])
        lines.insert(2, detail)
        for i, line in enumerate(lines):
            text(SCREEN, line, fit_font(line, 9, panel.w-u(24)),
                 (ICE, CYAN, ICE, MUTED)[i], (panel.x+u(12), panel.y+u(5)+i*(panel.h-u(8))//4))

    def _research_room_state(self):
        return (getattr(self, "_research_tab", "research"), getattr(self, "_research_choice", "F01"),
                getattr(self, "_research_slot", "weapon"))

    def _research_room_action(self, bid):
        import interior_research as tech
        if bid == "research_open":
            self._research_panel = True
            self._research_page = 0
            self._research_tab, self._research_choice, self._research_slot = (
                ("research", "F01", "weapon") if self.selected_deck_id == "lab"
                else ("craft", "F01", "weapon"))
            self._research_confirm = False
        elif bid == "research_close":
            self._research_panel = False
        elif bid.startswith("research_tab_"):
            self._research_tab = bid[len("research_tab_"):]
            self._research_page = 0
            self._research_choice = "F01"
            self._research_confirm = False
        elif bid.startswith("research_slot_"):
            self._research_slot = bid[len("research_slot_"):]
            self._research_page = 0
            self._research_choice = "standard" if self._research_slot == "weapon" else "none"
        elif bid.startswith("research_pick_page_"):
            delta = -1 if bid.endswith("_0") else 1
            self._research_page = max(0, getattr(self, "_research_page", 0) + delta)
            keys = list(tech.TECH) if self._research_tab != "equip" else (
                ["standard" if self._research_slot == "weapon" else "none"] + [
                    k for k in self.modules.research_view()["inventory"]
                    if tech.TECH[k].slot == self._research_slot and not tech.TECH[k].deferred])
            self._research_choice = keys[min(len(keys)-1, self._research_page*3)]
        elif bid.startswith("research_pick_"):
            self._research_choice = bid[len("research_pick_"):]
            self._research_confirm = False
        elif bid == "research_cancel":
            if not getattr(self, "_research_confirm", False):
                self._research_confirm = True
                self.show_message("Abbruch erneut wählen, um anteilige Erstattung zu bestätigen.")
                return
            self._research_confirm = False
            try:
                self.modules.research_action("cancel")
            except (ValueError, OSError) as exc:
                self.show_message(str(exc))
        elif bid in ("research_start", "research_pause", "research_craft", "research_equip", "research_unequip"):
            tab, key, slot = self._research_room_state()
            action = bid[len("research_"):]
            try:
                if action == "equip":
                    self.modules.research_action("equip", None if key == "none" else key, slot)
                elif action == "unequip":
                    self.modules.research_action("equip", "standard" if slot == "weapon" else None, slot)
                elif action == "pause":
                    self.modules.research_action("pause")
                else:
                    self.modules.research_action(action, key)
                self.show_message("Forschung und Ausrüstung gespeichert.")
            except (ValueError, KeyError, OSError) as exc:
                self.show_message(str(exc))

    def _research_room_layout(self):
        import interior_research as tech
        W, H = ui_kit.W, ui_kit.H
        m, gap = margin(), u(7)
        tab, choice, slot = self._research_room_state()
        state = self.modules.research_view()
        ui = {}
        ui["research_close"] = Btn("research_close", pygame.Rect(m, m, icon_touch(), icon_touch()),
                                   icon="back", accent=CYAN)
        tw = (W - 2*m - 2*gap) // 3
        for i, (key, label) in enumerate((("research", "FORSCHUNG"), ("craft", "FERTIGUNG"),
                                          ("equip", "AUSRÜSTUNG"))):
            bid = "research_tab_" + key
            ui[bid] = Btn(bid, pygame.Rect(m+i*(tw+gap), u(65), tw, u(36)), label, "",
                          CYAN, active=tab == key)
        top = u(112)
        if tab == "equip":
            sw = (W-2*m-2*gap)//3
            for i, key in enumerate(tech.SLOTS):
                bid = "research_slot_" + key
                ui[bid] = Btn(bid, pygame.Rect(m+i*(sw+gap), top, sw, u(32)),
                              tech.SLOT_NAMES[key].upper(), "", VIOLET, active=slot == key)
            top += u(40)
        if tab == "equip":
            keys = (["standard"] if slot == "weapon" else ["none"]) + [
                k for k in state["inventory"] if tech.TECH[k].slot == slot and not tech.TECH[k].deferred]
            if choice not in keys:
                choice = keys[0]
                self._research_choice = choice
        else:
            keys = list(tech.TECH)
        # A compact selector with scrolling pages keeps all eleven projects reachable.
        page_size = 3
        if choice not in keys and choice == "none":
            choice = keys[0]
        page = max(0, min((len(keys)-1)//page_size, getattr(self, "_research_page", 0)))
        self._research_page = page
        width = max(u(115), int((W-2*m)*.34))
        row_h = min(u(51), max(u(32), int(H*.095)))
        for i, key in enumerate(keys[page*page_size:page*page_size+page_size]):
            bid = "research_pick_" + key
            if key in ("standard", "none"):
                name = "Standardkanone" if key == "standard" else "Kein Gerät"
            else:
                name = tech.TECH[key].name
            status = ("GELERNT" if key in state["researched"] else
                      "VORHANDEN" if key in state["inventory"] else key if key in tech.TECH else "BASIS")
            ui[bid] = Btn(bid, pygame.Rect(m, top+i*(row_h+gap), width, row_h),
                          name.upper(), status, VIOLET, active=choice == key)
        page_y = top+3*(row_h+gap)
        half = (width-gap)//2
        for i, (delta, label) in enumerate(((-1, "ZURÜCK"), (1, "WEITER"))):
            bid = "research_pick_page_" + str(delta+1)
            ui[bid] = Btn(bid, pygame.Rect(m+i*(half+gap), page_y, half, u(32)),
                          label, f"SEITE {page+1}/{max(1,(len(keys)+2)//3)}", CYAN,
                          enabled=0 <= page+delta < max(1,(len(keys)+2)//3))
        rx, rw = m+width+gap, W-m-(m+width+gap)
        detail = pygame.Rect(rx, top, max(1,rw), max(u(92), H-top-u(125)))
        self._research_detail_rect = detail
        bottom = H-u(55)
        bw = (W-2*m-gap)//2
        issue = ""
        if tab in ("research", "craft", "equip"):
            action = {"research":"start", "craft":"craft", "equip":"equip"}[tab]
            chosen = None if choice == "none" else choice
            issue = tech.action_issue(action, chosen, slot, state, self.modules.ship_hull_level,
                self.modules.fortress_rooms, self.modules.hangar_interior_rank,
                self.modules.credits, self.modules.data_cores)
        self._research_action_issue = issue
        if tab == "research":
            ui["research_start"] = Btn("research_start", pygame.Rect(m,bottom,bw,u(40)),
                                       "FORSCHEN", "", GREEN, enabled=not issue)
            ui["research_pause"] = Btn("research_pause", pygame.Rect(m+bw+gap,bottom,bw,u(40)),
                                       "PAUSE / WEITER", "", CYAN, enabled=bool(state["project"]))
            if state["project"]:
                ui["research_cancel"] = Btn("research_cancel", pygame.Rect(rx, detail.bottom-u(38), rw, u(34)),
                    "ABBRUCH BESTÄTIGEN" if getattr(self,"_research_confirm",False) else "FORSCHUNG ABBRECHEN",
                    "", AMBER)
        elif tab == "craft":
            ui["research_craft"] = Btn("research_craft", pygame.Rect(m,bottom,W-2*m,u(40)),
                                       "FERTIGEN", "", GREEN, enabled=not issue)
        else:
            ui["research_equip"] = Btn("research_equip", pygame.Rect(m,bottom,bw,u(40)),
                                       "AUSRÜSTEN", "", GREEN, enabled=not issue and chosen != state["loadout"].get(slot))
            ui["research_unequip"] = Btn("research_unequip", pygame.Rect(m+bw+gap,bottom,bw,u(40)),
                                         "ABLEGEN", "", MUTED)
        return ui

    def _draw_research_room(self):
        import interior_research as tech
        W, H = ui_kit.W, ui_kit.H
        tab, key, slot = self._research_room_state()
        state = self.modules.research_view()
        SCREEN.fill((5, 10, 20))
        grid_bg(SCREEN, self.elapsed)
        ui_kit.heading_text(SCREEN, "FORSCHUNG & FERTIGUNG", 15, CYAN, (W//2, u(14)), "midtop", int(W*.72))
        status = f"{self.modules.credits:,} CR · {self.modules.data_cores} CORES"
        text(SCREEN, status, F(12), ICE, (W//2,u(43)), "midtop")
        panel = self._research_detail_rect
        glass_panel(SCREEN, panel, accent=CYAN, radius=8, alpha=232)
        lines = []
        if key in tech.TECH:
            t = tech.TECH[key]
            lines.extend([f"{key} · {t.name.upper()}", t.effect])
            if tab == "research":
                missing = tech.requirements(key, state, self.modules.ship_hull_level,
                    self.modules.fortress_rooms, self.modules.hangar_interior_rank)
                lines += [f"STUFE {t.tier} · {t.minutes} MIN · {t.credits:,} CR / {t.cores} C",
                          "Erforscht" if key in state["researched"] else
                          " · ".join(missing) if missing else "Voraussetzungen erfüllt"]
                project = state["project"]
                if project:
                    pct = min(100, int(100*project["elapsed"]/tech.duration(project["id"])))
                    lines.append(f"Aktiv: {project['id']} · {pct}% · {int(max(0,tech.duration(project['id'])-project['elapsed']))} s"
                                 + f" · {len(project['missions'])}/5 Missionen"
                                 + (" · PAUSE" if project["paused"] else ""))
            elif tab == "craft":
                lines += [f"FERTIGUNG {t.craft_credits:,} CR / {t.craft_cores} C",
                          "Bauplan vorhanden" if key in state["researched"] else "Bauplan fehlt",
                          "Verbraucht: " + (", ".join(t.ingredients) or "keine Geräte")]
            else:
                lines += ["Platz: " + tech.SLOT_NAMES[t.slot]]
        else:
            lines = ["STANDARDKANONE" if key == "standard" else "KEIN GERÄT",
                     "Aktuell: " + str(state["loadout"].get(slot) or "Keines")]
        if tab == "equip":
            lines.append("Ausgerüstet: " + str(state["loadout"].get(slot) or "Keines"))
        issue = getattr(self, "_research_action_issue", "")
        if issue:
            lines.append("GESPERRT · " + issue)
        x, y = panel.x+u(12), panel.y+u(10)
        maxw = max(10, panel.w-u(20))
        bottom = panel.bottom - (u(42) if tab == "research" and state["project"] else u(5))
        for i, line in enumerate(lines):
            font = F(14 if i == 0 else 12)
            words, row = str(line).split(), ""
            for word in words + [""]:
                candidate = (row+" "+word).strip()
                if row and (font.size(candidate)[0] > maxw or not word):
                    if y+font.get_height() > bottom:
                        break
                    text(SCREEN, row, font, CYAN if i == 0 else ICE, (x,y))
                    y += font.get_height()+u(3)
                    row = word
                else:
                    row = candidate
            y += u(3)
        for bid, button in self._ui.items():
            if bid == "research_close":
                ui_kit.draw_compact_icon_btn(SCREEN, button, pressed=self._pressed(bid))
            else:
                draw_compact_btn(SCREEN, button, pressed=self._pressed(bid))

    def _layout_fortress_rooms(self):
        W, H = ui_kit.W, ui_kit.H
        m, isz = margin(), icon_touch()
        ui = {
            "res_back": Btn("res_back", pygame.Rect(m, m, isz, isz), icon="back", accent=CYAN),
            "snd_res": Btn("snd_res", pygame.Rect(W - m - isz, m, isz, isz),
                           icon=("sound_off" if SFX.muted else "sound_on"), accent=MUTED),
        }
        if not self._interior_available():
            return ui
        if self._room_entered and self.selected_deck_id in OPS_ROOMS:
            return {**ui, **self._ops_room_layout()}
        if self._room_entered and getattr(self, "_energy_room_open", False) and self.selected_deck_id in (energy_room.REACTOR, energy_room.DEFENSE):
            return self._energy_room_layout()
        if self._room_entered and self.selected_deck_id in ("lab", "production") and getattr(self, "_research_panel", False):
            return self._research_room_layout()
        if not self._room_entered:
            ui["room_ship"] = Btn("room_ship", pygame.Rect(m + isz + u(10), m + u(4), u(118), u(34)),
                                  "AUSSENHÜLLE", "WERFT", CYAN)
            ui.update(fortress_map.buttons(self._fortress_map_rect(),
                                           self.modules.ship_hull_level,
                                           self.modules.fortress_rooms,
                                           self._fortress_map_area()))
        else:
            room_id = self.selected_deck_id
            button_w = min(u(340), W - 2 * m)
            ui["room_exit"] = Btn("room_exit", pygame.Rect(
                W // 2 - button_w // 2, H - u(58), button_w, u(42)),
                "ZUR SCHIFFSMAP", "ZURÜCK ZUM INTERIOR", CYAN)
            if self.selected_deck_id == "hangar_deck":
                self._layout_interior_hangar(ui)
            if room_id == "command":
                self._layout_command_room(ui)
                return ui
            if room_id in fortress_room_system.ROOMS:
                action_w = min(u(360), max(u(180), (W - 3 * m) // 2))
                ui[f"room_upgrade_{room_id}"] = Btn(
                    f"room_upgrade_{room_id}", pygame.Rect(
                        W - m - action_w, H - u(112), action_w, u(44)),
                    "AUSBAUEN", "", CYAN,
                    enabled=self._room_upgrade_display_state(room_id)["enabled"])
                if room_id in (energy_room.REACTOR, energy_room.DEFENSE) and self.modules.fortress_rooms.get(room_id, 0):
                    ui["energy_ui_open"] = Btn("energy_ui_open", pygame.Rect(m, H-u(204),
                        min(u(310), W-2*m), u(36)), "KONFIGURIEREN", "RAUMEFFEKTE", VIOLET)
                if room_id in ("lab", "production"):
                    ui["research_open"] = Btn("research_open",
                        pygame.Rect(m, H-u(204), min(u(310), W-2*m), u(36)),
                        "FORSCHUNG / AUSRÜSTUNG" if room_id == "lab" else "FERTIGUNG / AUSRÜSTUNG",
                        "TECHNOLOGIEN", VIOLET)
                if room_id == "production":
                    ui["room_craft"] = Btn("room_craft", pygame.Rect(
                        m, H - u(112), action_w, u(44)),
                        "REPARATURZELLE FERTIGEN", "", GREEN)
        return ui

    def _room_upgrade_display_state(self, room_id):
        """Return the existing room progression facts in a UI-ready form."""
        quote = self.modules.room_upgrade_quote(room_id)
        level = int(self.modules.fortress_rooms.get(room_id, 0))
        current = fortress_room_system.room_effect(self.modules.fortress_rooms,
                                                   room_id)
        if quote is None:
            return {"quote": None, "level": level, "current": current,
                    "next": "Keine weitere Wirkung", "enabled": False,
                    "resource_line": "MAXIMALSTUFE · KEIN WEITERER AUSBAU",
                    "requirement_line": "Alle verfügbaren Ausbaustufen erreicht"}

        credits, cores = int(self.modules.credits), int(self.modules.data_cores)
        hull = int(self.modules.ship_hull_level)
        campaign = int(self.modules.highest_campaign)
        missing = []
        for key, current, required in self.modules.room_upgrade_requirements(quote):
            missing.append({
                "hull": "Rumpf-Freischaltung",
                "campaign": "Kampagnen-Freischaltung",
                "credits": f"{required - current} CR",
                "cores": f"{required - current} CORE",
            }[key])
        requirements = (f"RUMPF {hull}/{quote['hull']} · "
                        f"KAMPAGNE {campaign}/{quote['campaign']}")
        status = ("BEREIT" if not missing else "FEHLT: " + " · ".join(missing))
        return {
            "quote": quote, "level": level, "current": current,
            "next": quote["effect"], "enabled": not missing,
            "resource_line": (f"KOSTEN {quote['credits']:,} CR / {quote['cores']} CORE"
                              f" · VERFÜGBAR {credits:,} CR / {cores} CORE"),
            "requirement_line": f"{requirements} · {status}",
        }

    def draw_fortress_rooms(self):
        W, H = ui_kit.W, ui_kit.H
        self._ui = self._layout_fortress_rooms()
        if self._room_entered and self.selected_deck_id in OPS_ROOMS:
            self._ops_draw_room(SCREEN)
            return
        if (self._room_entered and getattr(self, "_energy_room_open", False)
                and self.selected_deck_id in (energy_room.REACTOR, energy_room.DEFENSE)):
            self._energy_room_draw(SCREEN)
            return
        if self._room_entered and self.selected_deck_id in ("lab", "production") and getattr(self, "_research_panel", False):
            self._draw_research_room()
            return
        location_id = self.selected_deck_id
        room_id = fortress_interior.LOCATIONS.get(location_id, {}).get("room_id")
        level = (self.modules.command_interior_rank if room_id == "command" else
                 self.modules.fortress_rooms.get(room_id, 0) if room_id else 0)
        if self._room_entered:
            fortress_interior.draw_entered_room(SCREEN, location_id, level, self.elapsed)
            shade = pygame.Surface((W, H), pygame.SRCALPHA)
            shade.fill((2, 8, 15, 42))
            SCREEN.blit(shade, (0, 0))
        else:
            SCREEN.fill((5, 10, 20))
            grid_bg(SCREEN, self.elapsed)
            map_rect = self._fortress_map_rect()
            map_area = self._fortress_map_area()
            hovered_room = fortress_map.room_at(map_rect, self.modules.ship_hull_level,
                self.modules.fortress_rooms, map_area, self._hover_pos)
            fortress_map.draw_map(SCREEN, map_rect,
                self.modules.ship_hull_level, self.modules.fortress_rooms,
                modular_ships, self.elapsed, area=map_area,
                hovered=hovered_room.key if hovered_room else None,
                selected=getattr(self, "_fortress_last_room", None))
        ui_kit.draw_compact_icon_btn(SCREEN, self._ui["res_back"],
                                     pressed=self._pressed("res_back"))
        ui_kit.draw_compact_icon_btn(SCREEN, self._ui["snd_res"],
                                     pressed=self._pressed("snd_res"))
        if not self._room_entered:
            draw_compact_btn(SCREEN, self._ui["room_ship"], pressed=self._pressed("room_ship"))
            ui_kit.heading_text(SCREEN, "INTERIOR · SCHIFFSMAP", 16, CYAN,
                                (W // 2, u(20)), "midtop", int(W * .52))
            hull = self.modules.ship_hull_level
            status = (f"RUMPF {hull}/12 · PLANANSICHT R8" if hull < 8 else
                      f"RUMPF {hull}/12 · RAUMZUGANG")
            text(SCREEN, status, F(9), ICE, (W // 2, u(52)), "midtop")
            if hovered_room:
                unlocked = fortress_map.accessible(hovered_room.key, hull, self.modules.fortress_rooms)
                legend = hovered_room.label.upper() + ("  ·  ZUGANG" if unlocked else
                                                       f"  ·  RUMPF {hovered_room.hull} ERFORDERLICH")
            else:
                legend = "RAUM WÄHLEN  ·  GEDÄMPFT = RUMPF ERFORDERLICH"
            text(SCREEN, legend, fit_font(legend, 8, W - 2 * margin()),
                 MUTED, (W // 2, H - u(20)), "center")
            return

        if location_id == "hangar_deck":
            self._draw_interior_hangar()
            return
        if location_id == "command":
            self._draw_command_room()
            return

        info = fortress_interior.LOCATIONS.get(location_id, {})
        location_title = info.get("label", "INNENDECK")
        if room_id:
            room = fortress_room_system.ROOMS[room_id]
            title = "KOMMANDOZENTRALE" if room_id == "command" else room["name"].upper()
            accent = fortress_interior.ACCENTS[room_id]
            description = room["description"]
        else:
            title = location_title.upper()
            accent = info.get("accent", CYAN)
            description = "RÄUMLICHER NAVIGATIONSPUNKT · KEINE AUSBAUSTUFEN"
        ui_kit.heading_text(SCREEN, title, 16, accent, (W // 2, u(22)), "midtop",
                            int(W * .75))
        if room_id:
            text(SCREEN, f"RANG {level}/{len(fortress_room_system.ROOMS[room_id]['ranks'])}  ·  "
                         f"CREDITS {self.modules.credits:,}  ·  DATA CORES {self.modules.data_cores}",
                 F(9), ICE, (W // 2, u(52)), "midtop")
        else:
            text(SCREEN, "FORTRESS · ZENTRALE JUNCTION", F(9), ICE,
                 (W // 2, u(52)), "midtop")
        if room_id:
            display = self._room_upgrade_display_state(room_id)
            quote = display["quote"]
            build = self._ui[f"room_upgrade_{room_id}"]
            if "energy_ui_open" in self._ui:
                draw_compact_btn(SCREEN, self._ui["energy_ui_open"], pressed=self._pressed("energy_ui_open"))
            if "research_open" in self._ui:
                draw_compact_btn(SCREEN, self._ui["research_open"], pressed=self._pressed("research_open"))
            info_rect = pygame.Rect(margin(), u(68), W - 2 * margin(), u(74))
            glass_panel(SCREEN, info_rect, accent=accent, radius=8, alpha=218)
            info_x = info_rect.x + u(12)
            line_w = info_rect.w - 2 * u(24)
            text(SCREEN, f"JETZT · {display['current']}",
                 fit_font(f"JETZT · {display['current']}", 9, line_w),
                 ICE, (info_x, info_rect.y + u(8)))
            next_line = (f"NÄCHSTE STUFE · {display['next']}" if quote else
                         "NÄCHSTE STUFE · MAXIMAL AUSGEBAUT")
            text(SCREEN, next_line, fit_font(next_line, 9, line_w),
                 accent, (info_x, info_rect.y + u(28)))
            text(SCREEN, description, fit_font(description, 8, line_w),
                 MUTED, (info_x, info_rect.y + u(50)))

            resource_y = H - u(166)
            requirement_y = H - u(146)
            text(SCREEN, display["resource_line"],
                 fit_font(display["resource_line"], 8, W - 2 * margin()),
                 ICE, (W // 2, resource_y), "midtop")
            text(SCREEN, display["requirement_line"],
                 fit_font(display["requirement_line"], 8, W - 2 * margin()),
                 GREEN if display["enabled"] else AMBER,
                 (W // 2, requirement_y), "midtop")
            if quote is None:
                build.label, build.sub, build.enabled = "MAXIMAL AUSGEBAUT", "", False
            else:
                build.label = f"AUSBAUEN · RANG {level + 1}"
                build.sub = (f"{quote['credits']:,} CR · {quote['cores']} DATA CORES · "
                             f"RUMPF {quote['hull']} · KAMPAGNE {quote['campaign']}")
                build.enabled = display["enabled"]
            draw_compact_btn(SCREEN, build, pressed=self._pressed(build.id))
            if room_id == "production":
                craft = self._ui["room_craft"]
                capacity = fortress_room_system.repair_capacity(self.modules.fortress_rooms)
                craft.enabled = bool(capacity and self.modules.repair_cells < capacity and
                    self.modules.credits >= fortress_room_system.REPAIR_CELL_CREDIT_COST and
                    self.modules.data_cores >= fortress_room_system.REPAIR_CELL_CORE_COST)
                craft.sub = (f"VORRAT {self.modules.repair_cells}/{capacity} · "
                             f"{fortress_room_system.REPAIR_CELL_CREDIT_COST} CR + "
                             f"{fortress_room_system.REPAIR_CELL_CORE_COST} CORE")
                draw_compact_btn(SCREEN, craft, pressed=self._pressed("room_craft"))
        else:
            text(SCREEN, description, fit_font(description, 10, W - u(40)),
                 WHITE, (W // 2, H - u(132)), "center")
        draw_compact_btn(SCREEN, self._ui["room_exit"],
                         pressed=self._pressed("room_exit"))

    # ---------------- PAKET 7B: Werft - Schiff als interaktives Objekt ----------------
    # Modul-Hotspots als UV relativ zur Schiffsbild-Box. Zeichnung und
    # Hit-Test nutzen DIESELBE Quelle (_werft_hotspots).
    # AUFTRAG WERFT-INTEGRATION: die Anker kommen jetzt aus WERFT_LAYOUT
    # (je Schiffsstufe) und sitzen damit AUF den gezeichneten Modulgrafiken
    # (Antrieb am Heckblock, Radar auf dem Heckaufbau, Kanone an der
    # Waffenposition aus CANNON_OFFSETS, Hangar in der Rumpf-Aussparung).
    # Das alte Klassen-Diktat bleibt als Fallback fuer unbekannte Stufen
    # erhalten; die Hit-Test-Logik ist unveraendert.
    SHIP_HOTSPOTS = {
        "radar": (0.90, 0.42),
        "kanonen": (0.50, 0.16),
        "reaktor": (0.62, 0.60),
        "antrieb": (0.04, 0.32),
        "schild": (0.20, 0.68),
        "huelle": (0.34, 0.40),      # PAKET 7C: Schiffshuelle (Rumpf-Mitte)
        "hangar": (0.44, 0.86),
        "reparatur": (0.06, 0.89),
    }
    HOTSPOT_COL = {
        "kanonen": MAGENTA, "schild": CYAN, "huelle": ICE,
        "reaktor": VIOLET, "antrieb": AMBER, "hangar": GREEN,
        "radar": (168, 196, 232), "reparatur": WHITE,
    }
    MOD_SHORT = {"kanonen": "Waffen", "schild": "Schild", "huelle": "Hülle",
                 "reaktor": "Reaktor", "antrieb": "Antrieb", "hangar": "Hangar",
                 "radar": "Radar", "reparatur": "Reparatur"}

    def _werft_layout(self):
        """AUFTRAG WERFT-INTEGRATION: Layout der Modulgrafiken/Hotspots
        fuer die GELADENE Schiffsstufe (fortress.level - naechstniedrigere
        vorhandene ship_lvl_N.png). Alle Werte sind UV relativ zum
        Schiffsrechteck; unbekannte Stufen fallen auf die Defaults."""
        lvl = max(1, int(getattr(self.fortress, "level", 1) or 1))
        lay = WERFT_LAYOUT.get(lvl)
        if lay is None:
            return dict(WERFT_LAYOUT_DEFAULT)
        return lay

    def _engine_anchor_offset(self):
        """Automatischer Heckanker des Antriebs als Offset vom Schiffszentrum
        in Welt-Einheiten (unrotiert). Quelle ist die Heck-UV desselben
        WERFT_LAYOUT, das die Werft nutzt -> Antrieb sitzt in Werft, Idle
        und Kampagne identisch am Heck, skalisiert mit der Schiffsbox und
        ohne hartcodierte Bildschirmkoordinaten. Ohne Schiffs-Bild liefert
        die Methode das Debug-Delta (Legacy-Fallback)."""
        base = getattr(self.fortress, "_base_image", None)
        if base is None:
            return tuple(self.debug_engine_offset)
        iw, ih = base.get_size()
        uvx, uvy = self._werft_layout().get(
            "engine", WERFT_LAYOUT_DEFAULT["engine"])
        return ((uvx - 0.5) * iw, (uvy - 0.5) * ih)

    def _ship_art_levels(self, combat=None):
        """Use the equipped profile, or the isolated arena's explicit equipment."""
        if combat is not None and getattr(combat, "arsenal_runtime", None):
            return int(combat.ship_level), int(combat.dmg_level), int(combat.speed_level)
        return (int(self.modules.ship_hull_level), int(self.modules.get("kanonen").level),
                int(self.modules.get("antrieb").level))

    def _weapon_mount_poses(self, combat, center, hull_angle):
        """Resolve the installed cannon and its firing muzzle in hull coordinates."""
        hull_level, level, engine = self._ship_art_levels(combat)
        modular = modular_ships.ready(hull_level, level, engine)
        view = player_weapon_art.view_for(hull_level)
        if modular:
            try:
                hull_size = modular_ships.hull_dimensions(hull_level, self.fortress.target_width)
                scale = modular_ships.gun_scale(hull_level, level, hull_size[0])
            except (AssetError, KeyError, ValueError, pygame.error):
                modular = False
        if not modular:
            base = getattr(self.fortress, "_base_image", None)
            source_hull = load_werft_hull_image(hull_level, self.fortress.image_folder)
            hull_size = base.get_size() if base else (160, 80)
            if getattr(combat, "arsenal_runtime", None) and source_hull:
                hull_size = (self.fortress.target_width, max(1, round(
                    self.fortress.target_width * source_hull.get_height() / source_hull.get_width())))
            source_width = source_hull.get_width() if source_hull else 0
            scale = player_weapon_art.hull_scale(level, hull_level, hull_size[0], source_width)
        mounts = ship_hardpoints.active_mounts(hull_level, 1, "cannon")
        if modular:
            mounts = [dict(m, uv=modular_ships.hull_uv(hull_level, "main_cannon"),
                           rotation_deg=modular_ships.gun_angle(hull_level, level)) for m in mounts]
        if getattr(combat, "arsenal_runtime", None):
            muzzle_x = float(center[0]) + (mounts[0]["uv"][0] - .5) * hull_size[0] if mounts else float(center[0])
            visible = combat._arsenal_targets(muzzle_x)
        else:
            visible = [e for e in getattr(combat, "enemies", ())
                       if getattr(e, "hp", 0) > 0 and combat._in_player_range(e)]
        priority = getattr(combat, "manual_target", None)
        if priority not in visible:
            priority = None
        target = priority or (min(visible, key=lambda e: e.x) if visible else None)
        dodge_y = (0.0 if getattr(combat, "is_idle", False) else
                   float(getattr(combat, "dodge_offset_y", 0.0) or 0.0))
        result = []
        for index, mount in enumerate(mounts):
            local = ship_hardpoints.hull_local_offset(mount["uv"], hull_size)
            rotated = ship_hardpoints.rotate_hull_offset(local, hull_angle)
            anchor = (float(center[0]) + rotated[0], float(center[1]) + rotated[1] + dodge_y)
            width = hull_size[0] * mount["scale"]
            if not modular and not scale:
                scale = player_weapon_art.art_scale(level, view, width)
            barrel = getattr(self, "_weapon_next_barrel", {}).get(mount["id"], 0)
            aim = float(mount["rotation_deg"]) + (-1 if modular else 1) * float(hull_angle)
            if target is not None:
                module = getattr(combat, "manual_module", None) if target is priority else None
                if module is not None and not module.destroyed and module.attackable:
                    tx, ty = module.world_position(target, center[0])
                else:
                    tx, ty = float(target.x), float(target.y)
                aim = math.degrees(math.atan2(ty - anchor[1], tx - anchor[0]))
            if modular:
                gm = modular_ships.gun_meta(hull_level, level)
                def muzzle_delta(a):
                    return modular_ships.gun_delta(hull_level, level, scale, a, barrel, gm["emit_frame"])
            else:
                def muzzle_delta(a):
                    return player_weapon_art.muzzle_delta(level, view, scale, a, barrel)
            delta = muzzle_delta(aim)
            if delta is None:
                weapon = load_kanonen_crop(level) or load_kanonen_image(level)
                height = width * weapon.get_height() / max(1, weapon.get_width())
                delta = ship_hardpoints.rotate_weapon_offset(ship_hardpoints.muzzle_offset(
                    (width, height), mount["weapon_anchor_uv"], mount["muzzle_uv"]), aim)
            if target is not None:
                aim = math.degrees(math.atan2(ty - anchor[1] - delta[1],
                                               tx - anchor[0] - delta[0]))
                revised = muzzle_delta(aim)
                if revised is not None:
                    delta = revised
            recoil_t = self._weapon_recoil.get(mount["id"], 0.0)
            # Modular fire frames already move the barrel under its fixed housing.
            recoil = (0.0 if modular else
                      mount["recoil_px"] * min(1.0, max(0.0, recoil_t / 0.11)))
            rad = math.radians(aim)
            pivot = (anchor[0] - math.cos(rad) * recoil,
                     anchor[1] - math.sin(rad) * recoil)
            data = player_weapon_art.view_data(level, view) if not modular else None
            frame_size = (gm["frame_px"] if modular else
                          data["assets"]["cannon_idle.png"]["frame_px"] if data else (width, width))
            weapon_size = tuple(value * scale for value in frame_size) if data or modular else frame_size
            modular_fx = modular and modular_weapon_fx.ready(level)
            result.append({"hardpoint": mount, "index": index, "mount_world": pivot,
                           "muzzle_world": (pivot[0] + delta[0], pivot[1] + delta[1]),
                           "rotation_deg": aim, "weapon_size": weapon_size,
                           "weapon_level": level, "weapon_view": view,
                           "art_scale": scale, "barrel": barrel, "recoil_px": recoil,
                           "effect_scale": (scale * 2.7 if modular_fx else
                                            player_weapon_art.art_scale(level, view, width)
                                            if modular else scale),
                           "modular_cannon": modular, "modular_fx": modular_fx,
                           "hull_level": hull_level})
        return result

    def _modular_gun_pose(self, poses, hull, level, transform):
        if (not poses or not poses[0].get("modular_cannon")
                or poses[0].get("hull_level") != hull or poses[0]["weapon_level"] != level):
            return None
        pose = poses[0]
        anchor = transform(*pose["mount_world"])
        anim = self._weapon_animations.get(pose["hardpoint"]["id"])
        frame = None
        if (anim and anim[2:] == (level, pose["weapon_view"])
                and self._weapon_animation_hulls.get(pose["hardpoint"]["id"], hull) == hull):
            frame = modular_ships.gun_frame(hull, level, anim[0])
        return {"anchor": anchor, "aim": pose["rotation_deg"], "frame": frame}

    def _apply_weapon_shot_feedback(self, combat, poses, before_items):
        """Start the matching visual firing clip only for newly fired shots."""
        self._weapon_runtime_mounts = poses
        before_ids = {id(item) for item in before_items}
        fresh = [item for item in getattr(combat, "muzzle_flashes", ())
                 if id(item) not in before_ids]
        fired_mounts = set()
        for flash in fresh:
            if len(flash) < 4 or float(flash[3]) <= 0.0 or not poses:
                continue
            fx, fy = float(flash[0]), float(flash[1])
            pose = min(poses, key=lambda p: (p["muzzle_world"][0] - fx) ** 2
                       + (p["muzzle_world"][1] - fy) ** 2)
            mount_id = pose["hardpoint"]["id"]
            self._weapon_recoil[mount_id] = 0.11
            if len(flash) == 4 and pose["art_scale"] > 0:
                flash[3] = (modular_weapon_fx.flash_duration(pose["weapon_level"])
                            if pose["modular_fx"] else 6 / 32)
                flash.extend((pose["weapon_level"], pose["weapon_view"], pose["effect_scale"]))
                if pose["modular_fx"]:
                    flash.append(True)
            if mount_id not in fired_mounts:
                level, view, barrel = pose["weapon_level"], pose["weapon_view"], pose["barrel"]
                data = player_weapon_art.view_data(level, view)
                if pose.get("modular_cannon"):
                    gm = modular_ships.gun_meta(pose["hull_level"], level)
                    count = len(gm["muzzles_idle_px"])
                    start_age = gm["emit_frame"] / gm["fps"]
                else:
                    count = len(data["clips"]) if data else 0
                    start_age = 0.0
                if count:
                    self._weapon_animations[mount_id] = (start_age, barrel, level, view)
                    if pose.get("modular_cannon"):
                        self._weapon_animation_hulls[mount_id] = pose["hull_level"]
                    else:
                        self._weapon_animation_hulls.pop(mount_id, None)
                    self._weapon_next_barrel[mount_id] = (barrel + 1) % count
                fired_mounts.add(mount_id)

    def _advance_weapon_recoil(self, dt):
        """Advance the visual firing clips on simulation time."""
        step = max(0.0, float(dt))
        for mount_id, remaining in tuple(self._weapon_recoil.items()):
            remaining = max(0.0, float(remaining) - step)
            if remaining <= 0.0:
                self._weapon_recoil.pop(mount_id, None)
            else:
                self._weapon_recoil[mount_id] = remaining
        for mount_id, (age, barrel, level, view) in tuple(self._weapon_animations.items()):
            age += step
            hull = self._weapon_animation_hulls.get(mount_id)
            finished = (modular_ships.gun_frame(hull, level, age) is None if hull else
                        player_weapon_art.fire_frame(level, view, barrel, age) is None)
            if finished:
                self._weapon_animations.pop(mount_id, None)
                self._weapon_animation_hulls.pop(mount_id, None)
            else:
                self._weapon_animations[mount_id] = (age, barrel, level, view)

    def _draw_player_cannon(self, surface, level, view, mount, anchor, aim, hull_width,
                            firing=False, art_scale=None):
        if art_scale is None:
            hull_level = self.modules.ship_hull_level
            hull = load_werft_hull_image(hull_level, self.fortress.image_folder)
            art_scale = player_weapon_art.hull_scale(
                level, hull_level, hull_width, hull.get_width() if hull else 0)
        scale = art_scale or player_weapon_art.art_scale(level, view, hull_width * mount["scale"])
        name, frame = "cannon_idle.png", 0
        anim = self._weapon_animations.get(mount["id"]) if firing else None
        if anim and anim[2:] == (level, view):
            shot = player_weapon_art.fire_frame(level, view, anim[1], anim[0])
            if shot is not None:
                name, frame = "cannon_fire_sheet.png", shot[0]
        if scale > 0:
            if player_weapon_art.draw(surface, level, view, name, frame, anchor, scale, aim):
                return True
        image = load_kanonen_crop(level) or load_kanonen_image(level)
        return self._draw_weapon_at_mount(surface, image, mount, anchor, aim, hull_width,
                                          cache_key=("fallback-cannon", level))

    def _draw_weapon_at_mount(self, surface, image, mount, anchor, angle_deg,
                              hull_width, scale_factor=1.0, recoil_px=0.0,
                              cache_key="weapon"):
        """Draw one existing weapon sprite around its authored hull pivot."""
        if image is None:
            return None
        width = max(2, int(round(float(hull_width) * mount["scale"]
                                 * scale_factor)))
        height = max(2, int(round(width * image.get_height()
                                  / max(1, image.get_width()))))
        scaled = _werft_scaled(image, (cache_key, mount["id"]), (width, height))
        rotated = pygame.transform.rotate(scaled, -float(angle_deg))
        ax, ay = mount["weapon_anchor_uv"]
        pivot_delta = ship_hardpoints.rotate_weapon_offset(
            ((ax - 0.5) * width, (ay - 0.5) * height), angle_deg)
        recoil_len = max(0.0, float(recoil_px))
        recoil_delta = (-math.cos(math.radians(angle_deg)) * recoil_len,
                        -math.sin(math.radians(angle_deg)) * recoil_len)
        pivot_x = float(anchor[0]) + recoil_delta[0]
        pivot_y = float(anchor[1]) + recoil_delta[1]
        rotated_anchor_x = rotated.get_width() * 0.5 + pivot_delta[0]
        rotated_anchor_y = rotated.get_height() * 0.5 + pivot_delta[1]
        top_left = (int(round(pivot_x - rotated_anchor_x)),
                    int(round(pivot_y - rotated_anchor_y)))
        surface.blit(rotated, top_left)
        muzzle = ship_hardpoints.muzzle_offset(
            (width, height), mount["weapon_anchor_uv"], mount["muzzle_uv"])
        muzzle = ship_hardpoints.rotate_weapon_offset(muzzle, angle_deg)
        return (int(round(pivot_x + muzzle[0])),
                int(round(pivot_y + muzzle[1])))

    def _werft_cannon_uv(self):
        """Primary weapon hardpoint shared with the combat renderer."""
        hull, gun, engine = self._ship_art_levels()
        if modular_ships.ready(hull, gun, engine):
            return modular_ships.hull_uv(hull, "main_cannon")
        return ship_hardpoints.hull_config(
            self.modules.ship_hull_level)["primary_uv"]

    def _werft_ship_rect(self, stage):
        """Box des Schiffsbildes in der Buehne (gecacht pro Groesse)."""
        hull, gun, engine = self._ship_art_levels()
        modular = modular_ships.ready(hull, gun, engine)
        if modular:
            iw, ih = modular_ships.hull_dimensions(hull, self.fortress.target_width)
        else:
            base = load_werft_hull_image(hull, self.fortress.image_folder)
            if base is None:
                base = getattr(self.fortress, "_base_image", None)
            iw, ih = base.get_size() if base is not None else (160, 80)
        key = ("werftrect", tuple(stage), hull, gun, engine, iw, ih, modular)
        r = self._fit_cache.get(key)
        if r is None:
            if modular:
                area = pygame.Rect(stage.x + u(10), stage.y + u(26),
                                   stage.w - u(20), stage.h - u(32))
                center, tw = modular_ships.fit_composition(hull, gun, engine, area,
                                                          max_width=stage.w*.8)
                r = pygame.Rect(0, 0, max(2, round(tw)), max(2, round(ih*tw/iw)))
                r.center = tuple(round(v) for v in center)
            else:
                tw = int(stage.w * .80)
                th = int(ih * tw / iw)
                maxh = int(stage.h * .68)
                if th > maxh:
                    th, tw = maxh, int(iw * maxh / ih)
                r = pygame.Rect(0, 0, tw, th)
                r.center = (stage.centerx, stage.centery-u(8))
            self._fit_cache[key] = r
        return r

    def _werft_hotspots(self):
        """Screen-Positionen der Modul-Hotspots (EINZIGE Quelle fuer Zeichnen
        und Hit-Test - wie bei der Galaxiekarte). Quelle ist das stufen-
        abhaengige WERFT_LAYOUT; Hotspots sitzen damit auf den Modulgrafiken."""
        stage = self._werft_stage
        ship = self._werft_ship_rect(stage)
        hs = self._werft_layout().get("hotspots") or self.SHIP_HOTSPOTS
        points = dict(hs)
        points["kanonen"] = self._werft_cannon_uv()
        hull, gun, engine = self._ship_art_levels()
        if modular_ships.ready(hull, gun, engine):
            points["antrieb"] = modular_ships.hull_uv(hull, "engine_body")
        return {key: (ship.x + int(ux * ship.w), ship.y + int(uy * ship.h))
                for key, (ux, uy) in points.items()}

    def _werft_hit(self, pos):
        """Modul unter dem Finger (Kreis-Hit) oder None. Radius adaptiv:
        skaliert mit dem Schiff, damit die Touch-Kreise auch auf kleinen
        Aufloesungen nicht ueberlappen (bei Mehrfach-Treffer zaehlt der
        naechstgelegene Hotspot)."""
        ship = self._werft_ship_rect(self._werft_stage)
        rad = min(u(30), max(14, int(ship.w * 0.07)))
        best, bd = None, 1e18
        for key, (x, y) in self._werft_hotspots().items():
            d = (pos[0] - x) ** 2 + (pos[1] - y) ** 2
            if d <= rad * rad and d < bd:
                best, bd = key, d
        return best

    def _layout_stages(self):
        """PAKET 7A: Karte liefert Objekt-Hits selbst; hier nur Header-Icons,
        Panel-Buttons (Rechtecke aus world_map) und das Stufen-Sheet."""
        W, H = ui_kit.W, ui_kit.H
        ui = {}
        isz = icon_touch()
        ui["stg_back"] = Btn("stg_back", pygame.Rect(margin(), margin(), isz, isz),
                             icon="back", accent=CYAN)
        ui["snd_stg"] = Btn("snd_stg", pygame.Rect(W - margin() - isz, margin(), isz, isz),
                            icon=("sound_off" if SFX.muted else "sound_on"), accent=MUTED)
        if self.selected_sector > 0:
            landscape = W > H
            if landscape:
                sw = min(W - u(24), u(980))
                sw = min(int(W * 0.48), u(620))
                sh = min(int(H * 0.88), u(640))
                rect = pygame.Rect(W - margin() - sw, (H - sh) // 2, sw, sh)
                cols, rows = 3, 5
            else:
                rect = pygame.Rect(u(8), int(H * 0.12), W - u(16), int(H * 0.84))
                cols, rows = 3, 5
            head = u(82)
            footer = u(34)
            ui["stg_close"] = Btn("stg_close",
                                  pygame.Rect(rect.right - u(40) - u(10), rect.y + u(8),
                                              u(40), u(40)),
                                  icon="close", accent=RED)
            gap = u(8)
            cw = (rect.w - u(24) - gap * (cols - 1)) // cols
            ch = (rect.h - head - footer - u(14) - gap * (rows - 1)) // rows
            for i in range(15):
                stage = i + 1
                rr = pygame.Rect(rect.x + u(12) + (i % cols) * (cw + gap),
                                 rect.y + head + (i // cols) * (ch + gap), cw, ch)
                ui[f"stage_{stage}"] = Btn(f"stage_{stage}", rr, accent=VIOLET)
            self._stage_sheet_rect = rect
        else:
            # PAKET 7F: im Szenen-Modus die Szenen-Buttons, sonst die
            # Karten-Panel-Buttons (werden von world_map gezeichnet)
            src = (self.map_scene.button_rects() if self.map_scene.active
                   else self.gmap.button_rects())
            for rid, rr in src.items():
                ui[rid] = Btn(rid, rr, accent=CYAN)
            if not self.map_scene.active:
                tw, th = min(u(250), W - u(110)), compact_btn_h()
                label, sub = (("FORTRESS", "SCHIFFSKAMPAGNE")
                              if self.campaign_track == "planet"
                              else ("STERNENKARTE", "PLANETENKAMPAGNE"))
                ui["map_track"] = Btn(
                    "map_track",
                    pygame.Rect((W - tw) // 2, margin(), tw, th),
                    label, sub,
                    CYAN if self.campaign_track == "planet" else VIOLET)
        return ui

    def _nex_area(self):
        """Bereich des Nexus-Netzwerks (unter Header, ohne Sheet-Zone im Portrait)."""
        W, H = ui_kit.W, ui_kit.H
        m = margin()
        isz = icon_touch()
        top = m + isz + btn_h() + u(24)
        if W > H:
            bottom = H - u(12)          # Landscape: volle Hoehe, Sheet rechts
        else:
            bottom = H - int(H * 0.24) - u(14)
        return top, bottom

    def _layout_skilltree(self):
        W, H = ui_kit.W, ui_kit.H
        m = margin()
        ui = {}
        if self._skill_migration_open:
            panel = pygame.Rect(W//2-u(180), H//2-u(110), u(360), u(220))
            ui["nex_migrate_cancel"] = Btn("nex_migrate_cancel",
                pygame.Rect(panel.x+u(12), panel.bottom-u(48), u(155), u(38)), "Zurück", accent=VIOLET)
            if self._skill_migration_plan and self._skill_migration_plan.ready:
                ui["nex_migrate_confirm"] = Btn("nex_migrate_confirm",
                    pygame.Rect(panel.right-u(167), panel.bottom-u(48), u(155), u(38)),
                    "Übernehmen", accent=GREEN)
            return ui
        isz = icon_touch()
        ui["nex_back"] = Btn("nex_back", pygame.Rect(m, m, isz, isz), icon="back", accent=AMBER)
        ui["nex_migrate"] = Btn("nex_migrate",
            pygame.Rect(m, m+isz+u(5), min(u(180), W//3), btn_h()),
            "V2-ÜBERNAHME", "Vorschau", VIOLET)
        reset_w = min(u(210), W - 2 * m - isz - u(10))
        ui["nex_respec"] = Btn(
            "nex_respec",
            pygame.Rect(W - m - reset_w, m + isz + u(5), reset_w, btn_h()),
            f"SKILLS NEU  ·  {rpg_config.QUANTUM_SKILL_RESET_COST} Q",
            "Cores werden erstattet", VIOLET,
            enabled=bool(self.skills.levels)
                and self.rpg.quantum >= rpg_config.QUANTUM_SKILL_RESET_COST)
        top, bottom = self._nex_area()
        for nid, rect in self.nexus.hitmap.items():
            ui["node_" + nid] = Btn("node_" + nid, rect, accent=AMBER)
        if self.nexus.selected:
            if self.nexus.train_rect:
                ui["nex_train"] = Btn("nex_train", self.nexus.train_rect, accent=AMBER)
            if self.nexus.close_rect:
                ui["nex_close"] = Btn("nex_close", self.nexus.close_rect, accent=MUTED)
        return ui

    def _layout_settings(self):
        W, H = ui_kit.W, ui_kit.H
        m = margin()
        ui = {}
        isz = icon_touch()
        ui["set_back"] = Btn("set_back", pygame.Rect(m, m, isz, isz), icon="back", accent=VIOLET)
        bh = int(btn_h() * 1.15)
        y = m + isz + u(40)
        rows = [("set_sound", "SOUND", "Effekte & Sieg-Musik")]
        if not IS_ANDROID:
            rows.append(("set_full", "VOLLBILD", "Fenster / Vollbild umschalten"))
        rows.append(("set_debug", "DEBUG MODUS", "Entwicklerwerkzeuge (Desktop)"))
        if combat_test_arena.ENABLED and self.debug_mode:
            rows.append(("set_test_arena", "TESTARENA",
                         "Gegner, Bosse, Assets und Kampfmechaniken prüfen"))
        rw = min(W - 2 * m, u(560))
        rx = (W - rw) // 2
        for bid, lab, sub in rows:
            ui[bid] = Btn(bid, pygame.Rect(rx, y, rw, bh), lab, sub, VIOLET)
            y += bh + u(12)
        self._settings_rows_end = y
        return ui

    def _layout_pause(self):
        W, H = ui_kit.W, ui_kit.H
        m = margin()
        ui = {}
        if self._v2_actions_page and self.skill_v2_profile is not None and not self.idle_mode:
            ranks = dict(self.skill_v2_profile.ranks)
            labels = [("pau_v2_back", "ZURÜCK", VIOLET)]
            for skill, key, label in (
                    ("A10", "overdrive", "ÜBERTAKTUNG"),
                    ("D5", "formation", "DROHNENFORMATION"),
                    ("B5", "discharge", "ABSORPTION ENTLADE(N)"),
                    ("L2", "logistics", "SCHROTTVERWERTUNG"),
                    ("K6", "emp", "EMP"),
                    ("K3", "dodge_up", "AUSWEICHEN OBEN"),
                    ("K3", "dodge_down", "AUSWEICHEN UNTEN")):
                if ranks.get(skill, 0):
                    labels.append(("pau_v2_" + key, label, CYAN))
            pw = min(W - 2*m, u(500))
            bh = min(btn_h(), max(u(30), (H-u(90)) // len(labels) - u(5)))
            gap = u(5)
            ph = u(56) + len(labels)*(bh+gap) + u(12)
            px, py = (W-pw)//2, (H-ph)//2
            for i, (bid, label, color) in enumerate(labels):
                ui[bid] = Btn(bid, pygame.Rect(px+u(16), py+u(48)+i*(bh+gap),
                    pw-u(32), bh), label, accent=color)
            self._pause_rect = pygame.Rect(px, py, pw, ph)
            return ui
        pw = min(W - 2 * m, u(430))
        bh = btn_h()
        gap = u(12)
        head = u(56)
        labels = [
            ("pau_resume", "FORTSETZEN", "", GREEN),
            ("pau_settings", "EINSTELLUNGEN", "", VIOLET),
            ("pau_sound", "SOUND: " + ("AUS" if SFX.muted else "AN"), "", CYAN),
            ("pau_giveup", "ZUM HAUPTMENÜ" if self.idle_mode else "AUFGEBEN", "", RED),
        ]
        if self.skill_v2_profile is not None and self.skill_v2_profile.ranks and not self.idle_mode:
            labels.insert(1, ("pau_v2", "SKILL-FÄHIGKEITEN", "Aktive Fähigkeiten", VIOLET))
        ph = head + len(labels) * bh + (len(labels)+1) * gap
        px, py = (W - pw) // 2, (H - ph) // 2
        for i, (bid, lab, sub, acc) in enumerate(labels):
            ui[bid] = Btn(bid, pygame.Rect(px + u(20), py + head + i * (bh + gap), pw - u(40), bh),
                          lab, sub, acc)
        self._pause_rect = pygame.Rect(px, py, pw, ph)
        return ui

    def _layout_defeat(self):
        """Unsichtbare Touch-/Maus-Hitboxen direkt ueber den Aktionsfeldern
        im Defeat-Video. Die Videobeschriftungen bleiben die einzige UI;
        die Btn-Objekte dienen ausschliesslich dem vorhandenen Hit-Testing."""
        W, H = ui_kit.W, ui_kit.H
        bw = int(W * 0.40)
        gap = u(16)
        bh = int(btn_h() * 1.25)
        x0 = (W - (bw * 2 + gap)) // 2
        y = int(H * 0.78)
        return {
            "def_restart": Btn("def_restart",
                               pygame.Rect(x0, y, bw, bh)),
            "def_home": Btn("def_home",
                            pygame.Rect(x0 + bw + gap, y, bw, bh)),
        }

    def _next_stage_target(self):
        """AUFTRAG 20 (PUNKT 3): Ziel des NAECHSTE-Buttons nach einem
        Etappensieg - Stufe+1 im selben Sektor, oder nach Stufe 15 die
        Stufe 1 des eben freigeschalteten Folgesektors. Liefert
        (campaign, stage, button_label) oder None, wenn es keinen
        freigeschalteten Folgeeinsatz gibt (Kampagnen-Finale laeuft
        ueber den VICTORY-Screen, Sperrfall bleibt eindeutig)."""
        campaign = self.selected_sector if self.selected_sector > 0 \
            else self.pve.campaign_id
        stage = int(self.pve.stage_id)
        if stage < 15:
            nxt = stage + 1
        else:
            if campaign >= rpg_config.CAMPAIGN_COUNT:
                return None          # Finale: VICTORY-Screen + NG+ uebernimmt
            campaign += 1
            nxt = 1
        unlocked = (campaign < self.modules.highest_campaign
                    or (campaign == self.modules.highest_campaign
                        and nxt <= self.modules.highest_stage))
        if not unlocked:
            return None
        label = "NÄCHSTE KAMPAGNE" if stage >= 15 else "NÄCHSTE STUFE"
        return (campaign, nxt, label)

    def _layout_clear(self):
        W, H = ui_kit.W, ui_kit.H
        ui = {}
        ended = (not self.victory_frames) or self.victory_timer >= _sequence_duration(self.victory_frames)
        if not ended:
            ui["vic_skip"] = Btn("vic_skip", pygame.Rect(0, 0, W, H))
            return ui
        # AUFTRAG 20 (PUNKT 3): ZWEI Buttons - "NÄCHSTE STUFE" startet die
        # Folgetage direkt aus dem Sieg-Screen heraus (Spielfluss, keine
        # Rückkehr zur Karte nötig), "ZUR KARTE" bleibt wie bisher
        # erreichbar. Ohne Folgeeinsatz nur der Karten-Button (wie vorher).
        nxt = self._next_stage_target()
        if nxt is not None:
            bw = int(W * 0.44)
            gap = u(12)
            x0 = (W - (bw * 2 + gap)) // 2
            y = int(H * 0.66)
            bh = int(btn_h() * 1.25)
            ui["vic_next"] = Btn("vic_next", pygame.Rect(x0, y, bw, bh),
                                 nxt[2], "", VIOLET)
            ui["vic_continue"] = Btn("vic_continue",
                                     pygame.Rect(x0 + bw + gap, y, bw, bh),
                                     "ZUR KARTE", "", CYAN)
        else:
            bw = int(W * 0.62)
            bh = int(btn_h() * 1.25)
            ui["vic_continue"] = Btn("vic_continue",
                                     pygame.Rect((W - bw) // 2, int(H * 0.66), bw, bh),
                                     "ZUR KARTE", "", CYAN)
        return ui

    def _layout_intro(self):
        W, H = ui_kit.W, ui_kit.H
        return {"intro_skip": Btn("intro_skip", pygame.Rect(0, 0, W, H))}

    def _pressed(self, bid):
        # Pointer payloads are tagged unions: scroll drags have no button id.
        pointer = self._ptr
        return bool(pointer and pointer.get("kind") == "btn"
                    and pointer["id"] == bid)

    def _campaign_font(self, family, pt, bold=True):
        px = ui_kit.fs(pt)
        key = (family, px, bold)
        font = self._campaign_font_cache.get(key)
        if font is None:
            font = pygame.font.SysFont(family, px, bold=bold)
            self._campaign_font_cache[key] = font
        return font

    # ---------------- Zeichnen ----------------
    def _draw_menu_backdrop(self, overlay_alpha=96, use_menu_asset=True):
        W, H = ui_kit.W, ui_kit.H
        if use_menu_asset and self.menu_gif is not None:
            # Composite the alpha GIF and darkening once per frame, then use
            # an opaque blit on subsequent draws. Keep only two frames.
            idx = self.menu_gif.frame_index(self.elapsed)
            key = (self.menu_gif, idx, W, H, overlay_alpha, SCREEN.get_bitsize())
            backdrop = self._menu_backdrop_cache.get(key)
            if backdrop is None:
                _frame_idx, img = self.menu_gif.surface_at(self.elapsed, (W, H))
                backdrop = pygame.Surface((W, H)).convert(SCREEN)
                backdrop.fill(VOID)
                backdrop.blit(img, (0, 0))
                overlay(backdrop, overlay_alpha)
                self._menu_backdrop_cache[key] = backdrop
                if len(self._menu_backdrop_cache) > 2:
                    self._menu_backdrop_cache.popitem(last=False)
            else:
                self._menu_backdrop_cache.move_to_end(key)
            SCREEN.blit(backdrop, (0, 0))
        elif use_menu_asset and self.menu_bg is not None:
            SCREEN.fill(VOID)
            img = self._fit_surf(self.menu_bg, "menu_bg", brighten=14)   # 7C: heller
            SCREEN.blit(img, ((W - img.get_width()) // 2, (H - img.get_height()) // 2))
            overlay(SCREEN, overlay_alpha)
        else:
            SCREEN.fill(VOID)
            grid_bg(SCREEN, self.elapsed)
            overlay(SCREEN, 40)
        # Driftende Staub-Partikel (dezente Hintergrund-Animation)
        if self._motes is None:
            rnd = random.Random(77)
            self._motes = [(rnd.random(), rnd.random(),
                            0.006 + rnd.random() * 0.014,
                            rnd.random() * 6.28,
                            rnd.choice((1, 1, 2))) for _ in range(18)]
        for nx, ny, sp, ph, rad in self._motes:
            y = ((ny - self.elapsed * sp * 0.06) % 1.0) * H
            x = ((nx + 0.03 * math.sin(self.elapsed * 0.25 + ph)) % 1.0) * W
            k = 0.35 + 0.35 * math.sin(self.elapsed * 1.4 + ph)
            pygame.draw.circle(SCREEN, _mote_col(k), (int(x), int(y)), rad)

    def _draw_werft_backdrop(self):
        """Use a neutral technical stage until a dedicated dock art exists."""
        # Keep the common menu backdrop rendering path, but explicitly omit
        # menu/interior artwork that does not depict a shipyard.
        self._draw_menu_backdrop(overlay_alpha=28, use_menu_asset=False)

    def _draw_menu_campaign_card(self, top):
        """Story-led campaign feature panel; all routes remain in the nav."""
        W, H = ui_kit.W, ui_kit.H
        m = margin()
        sector = max(1, min(rpg_config.CAMPAIGN_COUNT,
                            int(getattr(self.modules, "highest_campaign", 1))))
        stage = max(1, min(15, int(getattr(self.modules, "highest_stage", 1))))
        profile = campaign_system.planet_profile(sector) or {}
        bar_top = getattr(self, "_menu_bar_rect", pygame.Rect(0, H - u(60), W, u(50))).top
        card = pygame.Rect(m, top, W - 2 * m,
                           min(u(430), bar_top - top - u(24)))
        if card.h < u(210):
            return
        pygame.draw.rect(SCREEN, (4, 10, 22, 185), card, border_radius=u(18))
        img = self._campaign_background(sector, stage, card.size)
        if img is not None:
            old_clip = SCREEN.get_clip()
            SCREEN.set_clip(card)
            SCREEN.blit(img, card.topleft)
            shade = pygame.Surface(card.size, pygame.SRCALPHA)
            shade.fill((3, 8, 18, 174))
            SCREEN.blit(shade, card.topleft)
            SCREEN.set_clip(old_clip)
        pygame.draw.rect(SCREEN, (88, 194, 179), card, 1, border_radius=u(18))
        left_w = int(card.w * 0.53)
        hull, gun, engine = self._ship_art_levels()
        max_w, max_h = int(card.w * .47), int(card.h * .67)
        hcx, hcy = card.right - int(card.w * .26), card.y + int(card.h * .47)
        modular_hero = False
        if modular_ships.ready(hull, gun, engine):
            mw, mh = modular_ships.hull_dimensions(hull, 1)
            hero_w = min(max_w, max_h * mw / mh)
            hero_area = pygame.Rect(0, 0, max_w, max_h)
            hero_area.center = (hcx, hcy)
            hero_center, hero_w = modular_ships.fit_composition(
                hull, gun, engine, hero_area, max_width=hero_w)
            glow = radial_glow_k(CYAN, max(u(70), int(card.h * .48)), 0.18)
            SCREEN.blit(glow, glow.get_rect(center=(hcx, hcy)), special_flags=pygame.BLEND_ADD)
            modular_hero = modular_ships.draw(SCREEN, hull=hull, gun=gun, engine=engine,
                center=hero_center, width=hero_w, time_s=self.elapsed)
        hull_img = None if modular_hero else load_werft_hull_image(hull, self.fortress.image_folder)
        if hull_img is not None:
            max_w, max_h = int(card.w * 0.47), int(card.h * 0.67)
            scale = min(max_w / hull_img.get_width(), max_h / hull_img.get_height())
            hw, hh = max(2, int(hull_img.get_width() * scale)), max(2, int(hull_img.get_height() * scale))
            hkey = ("bridge-hull", self.modules.ship_hull_level, hw, hh)
            hero = self._fit_cache.get(hkey)
            if hero is None:
                hero = pygame.transform.smoothscale(hull_img, (hw, hh))
                self._fit_cache[hkey] = hero
            hcx, hcy = card.right - int(card.w * .26), card.y + int(card.h * .47)
            glow = radial_glow_k(CYAN, max(u(70), int(card.h * .48)), 0.18)
            SCREEN.blit(glow, glow.get_rect(center=(hcx, hcy)), special_flags=pygame.BLEND_ADD)
            SCREEN.blit(hero, hero.get_rect(center=(hcx, hcy)))
        text(SCREEN, "KOMMANDOBRÜCKE  /  EINSATZBEREIT", F(9), ICE,
             (card.x + u(22), card.y + u(24)))
        title = profile.get("name", f"SEKTOR {sector}")
        text(SCREEN, title, fit_font(title, 23, left_w - u(44)), WHITE,
             (card.x + u(22), card.y + u(62)))
        text(SCREEN, f"SEKTOR {sector:02d}   ·   STUFE {stage:02d} / 15",
             F(11), CYAN_SOFT, (card.x + u(22), card.y + u(100)))
        story_font = F(10)
        y = card.y + u(140)
        story_limit = 2 if card.h < u(300) else 3
        for line in wrap_text(profile.get("story", ""), story_font,
                              left_w - u(44))[:story_limit]:
            text(SCREEN, line, story_font, WHITE, (card.x + u(22), y))
            y += u(16)
        bar = pygame.Rect(card.x + u(22), card.bottom - u(78),
                          card.w - u(44), u(5))
        pygame.draw.rect(SCREEN, (33, 52, 69), bar, border_radius=u(3))
        progress = max(0.0, min(1.0, (stage - 1) / 15.0))
        if progress:
            pygame.draw.rect(SCREEN, GREEN,
                             pygame.Rect(bar.x, bar.y, int(bar.w * progress), bar.h),
                             border_radius=u(3))
        text(SCREEN, f"FORTSCHRITT  {stage - 1} / 15 MISSIONEN",
             F(8), MUTED, (bar.x, bar.bottom + u(6)))
        action = self._ui.get("menu_campaign")
        if action is not None:
            action.rect = pygame.Rect(card.x + u(18), card.bottom - u(48),
                                      max(u(150), left_w - u(36)), u(38))
            draw_compact_btn(SCREEN, action, pressed=self._pressed(action.id))

    def _draw_header(self, title, title_color=WHITE):
        """Titel + Icons sind Teil der Layouts; hier nur der Titeltext (kompakt)."""
        W, H = ui_kit.W, ui_kit.H
        isz = icon_touch()
        ui_kit.heading_text(SCREEN, title, 14, title_color,
                            (W // 2, margin() + isz // 2), "center",
                            max(1, W - 2 * (margin() + isz + u(12))))

    def draw_menu(self):
        """Atmosphärischer Home-Screen mit Hintergrund als primärem Inhalt."""
        W, H = ui_kit.W, ui_kit.H
        if self._idle_report:
            self._draw_menu_backdrop()
            self._draw_idle_report()
            return
        self._draw_menu_backdrop(overlay_alpha=42)
        self._ui = self._layout_menu()
        bar = self._menu_bar_rect
        action = self._ui["menu_campaign"]
        action.rect = pygame.Rect(W // 2 - u(132), bar.y - u(100), u(264), u(42))
        ui_kit.heading_text(SCREEN, "CORRIDOR SLAYER", 20, ui_kit.HOT_PINK,
                            (margin(), margin()), "topleft", int(W * .34))
        # A compact mission entry is the sole central callout, with no status dashboard.
        draw_compact_btn(SCREEN, action, pressed=self._pressed(action.id))
        ui_kit.draw_action_bar(SCREEN, bar, ui_kit.NEON_PINK, self.elapsed)
        prev_clip = SCREEN.get_clip()
        SCREEN.set_clip(bar)
        order = ["btn_idle", "btn_research", "btn_skills", "btn_stages", "btn_modes",
                 "btn_daily", "btn_weekly", "btn_summon", "btn_milestones",
                 "btn_settings", "btn_quit"]
        for bid in order:
            button = self._ui.get(bid)
            if button is None:
                continue
            ui_kit.draw_nav_btn(SCREEN, button, pressed=self._pressed(bid))
            rect = button.rect
            ready = ((bid == "btn_daily" and self.quests.claimable_count("daily") > 0) or
                     (bid == "btn_weekly" and self.quests.claimable_count("weekly") > 0) or
                     (bid == "btn_milestones" and self.milestones.claimable_count() > 0))
            if ready:
                pygame.draw.circle(SCREEN, ui_kit.HOT_PINK,
                                   (rect.right - u(6), rect.top + u(6)), max(2, u(3)))
        SCREEN.set_clip(prev_clip)
        if self._menu_overflow:
            for bid in ("menu_left", "menu_right"):
                button = self._ui.get(bid)
                if button is not None:
                    ui_kit.draw_compact_icon_btn(SCREEN, button,
                                                 pressed=self._pressed(bid))
        draw_compact_icon_btn(SCREEN, self._ui["snd_menu"],
                              pressed=self._pressed("snd_menu"))
        draw_compact_btn(SCREEN, self._ui["btn_saves"], pressed=self._pressed("btn_saves"))

    def _draw_module_card(self, rect, key, pressed=False, big=False):
        """PAKET 7A: kompaktere Karten (duenne Kontur, engere Typo).
        PAKET 7D: transparent-getoente Flaeche statt Schwarz (Glas)."""
        mod = self.modules.get(key)
        _card = pygame.Surface((max(2, rect.w), max(2, rect.h)), pygame.SRCALPHA)
        _card.fill((*((26, 62, 92) if pressed else (16, 40, 62)), 150 if pressed else 110))
        SCREEN.blit(_card, rect.topleft)
        pygame.draw.rect(SCREEN, CYAN if pressed else CYAN_SOFT, rect,
                         2 if pressed else 1, border_radius=u(8))
        img = load_module_image(key, mod.level)
        isz = u(38) if big else u(30)
        img_s = _scaled(_module_scaled, (key, mod.level, isz), img, isz / max(1, img.get_width()))
        SCREEN.blit(img_s, img_s.get_rect(center=(rect.centerx, rect.y + u(8) + isz // 2)))
        y = rect.y + u(10) + isz + u(3)
        text(SCREEN, mod.name.upper(), F(10), WHITE, (rect.centerx, y), "midtop")
        text(SCREEN, f"LVL {mod.level}", F(10), CYAN, (rect.centerx, y + u(15)), "midtop")
        if mod.level >= mod.max_level:
            text(SCREEN, "MAX", F(10), AMBER, (rect.centerx, y + u(28)), "midtop")
        else:
            quote = self.modules.upgrade_quote("module", key)
            label = f"{quote.credits} Cr" if quote.ready else "GESPERRT"
            text(SCREEN, label, F(10), GREEN if quote.ready else VIOLET,
                 (rect.centerx, y + u(28)), "midtop")

    def _draw_werft_ship(self, ship, ship_draw):
        """Draw the hull, equipped drive and cannon in the shipyard."""
        lay = self._werft_layout()

        def P(uv):
            return (ship_draw.x + int(uv[0] * ship_draw.w),
                    ship_draw.y + int(uv[1] * ship_draw.h))

        # Recessed service deck under the hull: two short industrial rails
        # and a dim center strip anchor the ship in the hangar stage.
        deck_y = min(self._werft_stage.bottom - u(48), ship_draw.bottom - u(9))
        deck_w = int(ship_draw.w * .94)
        deck = pygame.Surface((deck_w, u(42)), pygame.SRCALPHA)
        deck_pts = [(u(10), u(17)), (deck_w - u(10), u(17)),
                    (deck_w - u(54), u(39)), (u(54), u(39))]
        pygame.draw.polygon(deck, (5, 20, 34, 155), deck_pts)
        pygame.draw.line(deck, (40, 194, 219, 115), deck_pts[0], deck_pts[1], 2)
        pygame.draw.line(deck, (101, 67, 190, 90), deck_pts[3], deck_pts[2], 1)
        SCREEN.blit(deck, (ship_draw.centerx - deck_w // 2, deck_y))
        hull, gun, engine = self._ship_art_levels()
        if modular_ships.draw(SCREEN, hull=hull, gun=gun, engine=engine,
                              center=ship_draw.center, width=ship_draw.w, time_s=self.elapsed):
            return
        base = load_werft_hull_image(hull, self.fortress.image_folder)
        if base is None:
            base = getattr(self.fortress, "_base_image", None)

        # --- 1) ANTRIEB: Glow + Flamme + Gehaeuse HINTER dem Rumpf ---
        # Drei Ebenen teilen denselben metadata-definierten Heckanker
        # (Koerper-Anker aus meta.json, siehe draw_engine_sprites).
        # Der Rumpf wird danach darueber gezeichnet und verdeckt den
        # Montageflansch; Flamme/Glow bleiben als Animation sichtbar.
        # WICHTIG: dieselbe Skalierungsformel wie im Gefecht/Idle
        # (_draw_world) - der Antrieb ist in allen drei Modi GLEICH GROSS
        # relativ zum Schiff. Die Engine-Layer werden separat und deutlich
        # groesser skaliert, damit auch niedrige Antriebsstufen sichtbar sind.
        ex, ey = P(lay.get("engine", WERFT_LAYOUT_DEFAULT["engine"]))
        engine_level = self.modules.get("antrieb").level
        engine_data = _load_engine_sprite_data(engine_level)
        if engine_data is not None:
            base_scale = float(engine_data["info"].get("scale", 0.2635))
            engine_scale = max(0.02, min(2.0,
                base_scale * ENGINE_SHIP_SCALE * ship_draw.w / FORTRESS_NORM_W
            )) * 0.46
            engine_angle = float(lay.get(
                "engine_angle", WERFT_LAYOUT_DEFAULT["engine_angle"]
            ))
            draw_engine_sprites(
                SCREEN, engine_level, (ex, ey),
                scale=engine_scale, angle=engine_angle,
                # The atlas contains long exhaust trails. Keep them inside
                # the hangar stage while retaining the equipped engine body.
                flame_scale=.30, glow_scale=.38
            )
        else:
            # Sicherheitsnetz: Neue Sprites nicht ladbar (Ordner fehlt,
            # defekte PNGs) -> bisherige generische Antriebs-PNGs aus
            # antrieb/ verwenden. Gleiches Zeichenprinzip: HINTER dem
            # Rumpf, am Heckanker, Breite aus engine_w.
            legacy = load_antrieb_image(engine_level)
            if legacy is not None:
                lw = max(2, int(lay.get("engine_w", 0.30) * ship_draw.w))
                lh = max(2, int(lw * legacy.get_height() / legacy.get_width()))
                leg_s = pygame.transform.smoothscale(legacy, (lw, lh))
                SCREEN.blit(leg_s, leg_s.get_rect(center=(ex, ey)))

        # --- 2) SCHIFFSRUMPF (verdeckt den vorderen Antriebsteil) ---
        if base is not None:
            # PAKET 7E: Cache-Key mit Schiffs-Stufe - nach einem Upgrade
            # erscheint das neue Schiffsbild sofort (kein altes Caching).
            lvl_now = self.modules.ship_hull_level
            img = self._fit_cache.get(("werftship", lvl_now, ship.w, ship.h))
            if img is None:
                img = pygame.transform.smoothscale(base, (ship.w, ship.h))
                self._fit_cache[("werftship", lvl_now, ship.w, ship.h)] = img
            SCREEN.blit(img, ship_draw.topleft)
        else:
            ox, oy = self.fortress.x, self.fortress.y
            self.fortress.x, self.fortress.y = ship_draw.center
            self.fortress.draw(SCREEN)
            self.fortress.x, self.fortress.y = ox, oy

        # --- 6) WAFFEN: dieselben Hardpoints, Anker und Sprite wie im Kampf ---
        weapon_level = self.modules.get("kanonen").level
        view = player_weapon_art.view_for(self.modules.ship_hull_level)
        for mount in ship_hardpoints.active_mounts(self.modules.ship_hull_level, 1, "cannon"):
            self._draw_player_cannon(SCREEN, weapon_level, view, mount, P(mount["uv"]),
                                     mount["rotation_deg"], ship_draw.w)

    def _draw_shipyard_comparison_art(self, area, key, target):
        """Draw both configurations at the same hull scale in separate cells."""
        hull, gun, engine = self._ship_art_levels()
        configurations = ((hull, gun, engine),
            (target if key == "ship" else hull, target if key == "kanonen" else gun,
             target if key == "antrieb" else engine))
        label = "R" if key == "ship" else "K" if key == "kanonen" else "A"
        current = hull if key == "ship" else gun if key == "kanonen" else engine
        gap = u(6)
        cell_w = (area.w - gap) // 2
        label_h = min(u(18), max(1, area.h // 3))
        cells = [pygame.Rect(area.x + i * (cell_w + gap), area.y, cell_w, area.h)
                 for i in range(2)]
        image_areas = []
        for cell, caption in zip(cells, (f"AKTUELL · {label}{current:02d}",
                                          f"DANACH · {label}{target:02d}")):
            label_rect = pygame.Rect(cell.x, cell.y, cell.w, label_h)
            font = fit_font_box(caption, 11, label_rect.w, max(1, label_rect.h - 2))
            text(SCREEN, caption, font, CYAN, label_rect.center, "center")
            image_areas.append(pygame.Rect(cell.x + u(3), cell.y + label_h,
                max(2, cell.w - u(6)), max(2, cell.h - label_h)))
        if not all(modular_ships.ready(*config) for config in configurations):
            return
        widths = [modular_ships.fit_composition(*config, box)[1]
                  for config, box in zip(configurations, image_areas)]
        common_width = min(widths)
        for config, box in zip(configurations, image_areas):
            center, width = modular_ships.fit_composition(*config, box, max_width=common_width)
            modular_ships.draw(SCREEN, hull=config[0], gun=config[1], engine=config[2],
                               center=center, width=width, time_s=self.elapsed)

    def _draw_shipyard_details(self, panel):
        glass_panel(SCREEN, panel, accent=CYAN, radius=u(12), alpha=216, width=2)
        key = self.sel_module
        kind = "ship" if key == "ship" else "module"
        quote = self.modules.upgrade_quote(kind, None if kind == "ship" else key)
        level = self.modules.ship_hull_level if kind == "ship" else self.modules.get(key).level
        maximum = SHIP_MAX_LEVEL if kind == "ship" else self.modules.get(key).max_level
        name = "Schiffsrumpf" if kind == "ship" else self.modules.get(key).name
        metrics = shipyard_preview.comparison(self, kind, None if kind == "ship" else key)
        requirements = tuple(row for row in quote.requirements
                             if row.label not in ("Credits", "Data Cores")) if quote else ()
        visual = quote is not None and key in ("ship", "kanonen", "antrieb")
        layout = shipyard_preview.panel_layout(panel, self._ui["res_upgrade"].rect,
            len(metrics), len(requirements), quote is not None, bool(quote and quote.cores), visual, u)

        def fitted(value, rect, color=WHITE, pt=11, centered=False):
            font = fit_font_box(value, pt, max(1, rect.w - u(2)), max(1, rect.h - 2))
            text(SCREEN, value, font, color, rect.center if centered else (rect.x, rect.centery),
                 "center" if centered else "midleft")

        fitted(name.upper(), layout["title"], CYAN, 15)
        if quote is None:
            status, color = "MAXIMAL AUSGEBAUT", GREEN
        elif quote.ready:
            status, color = "UPGRADE VERFÜGBAR", GREEN
        elif any(not row.met for row in requirements):
            status, color = "VORAUSSETZUNGEN FEHLEN", VIOLET
        else:
            status, color = "RESSOURCEN FEHLEN", VIOLET
        fitted(f"STUFE {level} / {maximum} · {status}", layout["status"], color, 12)
        col_rect = layout["columns"]
        label_w = int(col_rect.w * .38)
        col_w = (col_rect.w - label_w) // 3
        def columns(rect):
            return [pygame.Rect(rect.x + label_w + i * col_w, rect.y, col_w, rect.h)
                    for i in range(3)]
        for rect, label in zip(columns(col_rect), ("AKTUELL", "DANACH", "ÄNDERUNG")):
            fitted(label, rect, MUTED, 10, True)
        for metric, rect in zip(metrics, layout["metrics"]):
            pygame.draw.line(SCREEN, CYAN_SOFT, rect.topleft, rect.topright, 1)
            fitted(metric.label, pygame.Rect(rect.x, rect.y, label_w - u(3), rect.h), WHITE, 11)
            delta = None if metric.following is None else metric.following - metric.current
            for cell, value, color in zip(columns(rect),
                    (metric.format(metric.current), metric.format(metric.following),
                     metric.format(delta, delta=True)),
                    (WHITE, CYAN, GREEN if metric.improved(delta) else MUTED)):
                fitted(value, cell, color, 11, True)
        if quote is None:
            fitted("Keine weitere Ausbaustufe", layout["maximum"], GREEN)
        else:
            costs = [(f"Kosten: {quote.credits:,} Cr · Guthaben: {self.modules.credits:,} Cr"
                      .replace(",", "."), self.modules.credits >= quote.credits)]
            if quote.cores:
                costs.append((f"Data Cores: {self.modules.data_cores} / {quote.cores}",
                              self.modules.data_cores >= quote.cores))
            for rect, (value, met) in zip(layout["costs"], costs):
                fitted(value, rect, GREEN if met else RED)
            fitted("VORAUSSETZUNGEN", layout["requirements_heading"], CYAN)
            for rect, row in zip(layout["requirements"], requirements):
                fitted(row.text(), rect, GREEN if row.met else RED)
        if layout["visual"]:
            self._draw_shipyard_comparison_art(layout["visual"], key, quote.target)
        elif layout["hint"]:
            fitted("Außenansicht bleibt unverändert", layout["hint"], MUTED)

    def draw_research(self):
        """Render the existing ship and a comparison of actual combat values."""
        if getattr(self, "_werft_view", "ship") == "rooms":
            if self._interior_available():
                self.draw_fortress_rooms()
                return
            self._fortress_navigate("ship")
        self._draw_werft_backdrop()
        self._ui = self._layout_research()
        self._draw_header("SCHIFFS-WERFT", CYAN)
        stage, panel = self._werft_stage, self._werft_panel
        glass_panel(SCREEN, stage, accent=CYAN_SOFT, radius=u(12), alpha=110, width=1)
        ship = self._werft_ship_rect(stage)
        shx, shy = self.upgrade_fx.shake()
        self._draw_werft_ship(ship, ship.move((shx, shy)))
        hull, gun, engine = self._ship_art_levels()
        caption = f"AUSSENANSICHT · R{hull:02d} / K{gun:02d} / A{engine:02d}"
        caption_font = fit_font_box(caption, 11, stage.w - u(24), u(16))
        text(SCREEN, caption, caption_font, CYAN_SOFT, (stage.x + u(12), stage.y + u(8)))
        for key, (x, y) in self._werft_hotspots().items():
            selected = key == self.sel_module
            color = self.HOTSPOT_COL.get(key, CYAN)
            if key == "kanonen":
                # Keep the actual barrel and mount unobscured by the selector.
                if selected:
                    pygame.draw.circle(SCREEN, color, (x - u(16), y + u(14)), max(2, u(3)), 1)
                continue
            if selected:
                pygame.draw.circle(SCREEN, color, (x, y), u(8), 2)
                pygame.draw.circle(SCREEN, color, (x, y), max(2, u(3)))
            elif key != "kanonen":
                pygame.draw.circle(SCREEN, _mix_col(color, (10, 20, 34), .45),
                                   (x, y), u(4), 1)
        for bid, button in self._ui.items():
            if bid != "res_upgrade":
                draw_compact_btn(SCREEN, button, pressed=self._pressed(bid))
        self._draw_shipyard_details(panel)
        draw_compact_btn(SCREEN, self._ui["res_upgrade"],
                         pressed=self._pressed("res_upgrade"))
        self.upgrade_fx.draw(SCREEN)

    def draw_stages(self):
        """Draw the star chart and its retro arcade mission terminal."""
        W, H = ui_kit.W, ui_kit.H
        states = self._map_states()
        if self.map_scene.active:
            # PAKET 7F: Zoom-/Szenen-Ansicht ersetzt die Kartenansicht
            self.map_scene.draw(SCREEN, self.world_bg, self.elapsed,
                                self._map_panel_info())
        else:
            info = self._map_panel_info()
            hover_id = (self.gmap.hit(self._hover_pos)
                        if self._hover_pos and self.selected_sector <= 0 else None)
            self.gmap.set_hover(hover_id)
            self.gmap.draw(SCREEN, self.world_bg, self.elapsed, states, info)
        if self.debug_mode and not self.map_scene.in_scene:
            self.gmap.draw_debug(SCREEN)
        self._ui = self._layout_stages()
        draw_compact_icon_btn(SCREEN, self._ui["stg_back"], pressed=self._pressed("stg_back"))
        draw_compact_icon_btn(SCREEN, self._ui["snd_stg"], pressed=self._pressed("snd_stg"))
        if "map_track" in self._ui:
            draw_compact_btn(SCREEN, self._ui["map_track"],
                             pressed=self._pressed("map_track"))
        if self.selected_sector > 0:
            overlay(SCREEN, 58)
            rect = self._stage_sheet_rect
            terminal = self._stage_terminal_cache.get(rect.size)
            if terminal is None:
                terminal = pygame.Surface(rect.size, pygame.SRCALPHA)
                terminal.fill((5, 12, 26, 205))
                pygame.draw.rect(terminal, (100, 175, 188, 78),
                                 terminal.get_rect(), 1,
                                 border_radius=u(18))
                self._stage_terminal_cache[rect.size] = terminal
            SCREEN.blit(terminal, rect.topleft)
            profile = campaign_system.planet_profile(self.selected_sector) or {}
            planet_name = profile.get("name", SECTOR_DATA[self.selected_sector]["name"])
            neon_text(SCREEN, "KAMPAGNE  ·  EINSATZPLAN",
                      self._campaign_font("bahnschrift", 9), CYAN_SOFT,
                      (rect.x + u(18), rect.y + u(8)), "topleft", 1)
            ui_kit.heading_text(SCREEN, planet_name, 16, WHITE,
                                (rect.x + u(18), rect.y + u(24)), "topleft", rect.w - u(36))
            unlocked_count = (15 if self.selected_sector < self.modules.highest_campaign
                              else min(15, self.modules.highest_stage)
                              if self.selected_sector == self.modules.highest_campaign else 0)
            text(SCREEN, f"OPS {unlocked_count:02d}/15  ·  ELITE 05/10  ·  COMMAND 15",
                 self._campaign_font("consolas", 8), MUTED,
                 (rect.right - u(58), rect.y + u(18)), "midright")
            intel = self._room_campaign_intel(self.selected_sector)
            if intel:
                text(SCREEN, intel,
                     fit_font(intel, 8, rect.w - u(28)), CYAN_SOFT,
                     (rect.x + u(18), rect.y + u(50)), "topleft")
            for bid, b in self._ui.items():
                if bid.startswith("stage_"):
                    hovered = bool(self._hover_pos and b.rect.collidepoint(self._hover_pos))
                    self._draw_stage_cell(b.rect, int(bid[6:]),
                                          pressed=self._pressed(bid), hovered=hovered)
            footer_y = rect.bottom - u(24)
            technical = self._campaign_font("consolas", 8)
            text(SCREEN, "EINSATZ", technical, CYAN, (rect.x + u(18), footer_y), "midleft")
            text(SCREEN, "ELITE", technical, VIOLET, (rect.x + u(98), footer_y), "midleft")
            text(SCREEN, "BOSS", technical, AMBER, (rect.x + u(158), footer_y), "midleft")
            text(SCREEN, "MISSION AUSWÄHLEN", self._campaign_font("bahnschrift", 8),
                 MUTED, (rect.right - u(18), footer_y), "midright")
            draw_compact_icon_btn(SCREEN, self._ui["stg_close"],
                                  pressed=self._pressed("stg_close"))

    def _draw_stage_cell(self, rect, stage, pressed=False, hovered=False):
        sector = self.selected_sector
        is_completed = (sector, stage) in self.modules.completed_stages
        is_unlocked = (sector < self.modules.highest_campaign or
                       (sector == self.modules.highest_campaign and stage <= self.modules.highest_stage))
        is_boss = stage == 15
        is_semi = stage in (5, 10)
        category = (ui_kit.HOT_PINK if is_boss else ui_kit.NEON_VIOLET
                    if is_semi else ui_kit.ELECTRIC_PURPLE)
        if not is_unlocked:
            category = MUTED
        elif pressed:
            category = WHITE
        x, y, w, h = rect
        state = ("disabled" if not is_unlocked else "pressed" if pressed
                 else "hover" if hovered else "idle")
        ui_kit.draw_neon_skin(SCREEN, rect, category, state)
        mission_kind = "BOSS" if is_boss else "ELITE" if is_semi else "STANDARD"
        text(SCREEN, f"OP-{stage:02d}  //  {mission_kind}",
             self._campaign_font("consolas", 8), category,
             (x + u(12), y + u(8)), "topleft")
        number_col = WHITE if is_unlocked else MUTED
        text(SCREEN, f"{stage:02d}",
             self._campaign_font("bahnschrift", 22 if w > u(140) else 18),
             number_col, (x + u(14), y + h // 2 + u(2)), "midleft")
        status = ("CLEARED" if is_completed else
                  "READY" if is_unlocked and stage == self.modules.highest_stage
                  and sector == self.modules.highest_campaign else
                  "REPLAY" if is_unlocked else "LOCKED")
        status_col = GREEN if is_completed else category if is_unlocked else MUTED
        text(SCREEN, status, self._campaign_font("consolas", 8), status_col,
             (x + w - u(10), y + h // 2 + u(2)), "midright")
        reward = pve_sys.stage_nominal_reward(
            stage, self.modules.ship_hull_level, sector)
        text(SCREEN, f"REWARD  ~{reward:,} CR", self._campaign_font("consolas", 8),
             AMBER if is_unlocked else MUTED,
             (x + u(14), y + h - u(18)), "midleft")
        # Type-coded telemetry glyph: square / twin chevrons / command reticle.
        gx, gy = x + w - u(19), y + u(14)
        if is_boss:
            pygame.draw.circle(SCREEN, category, (gx, gy), u(5), 1)
            pygame.draw.line(SCREEN, category, (gx - u(8), gy), (gx + u(8), gy), 1)
            pygame.draw.line(SCREEN, category, (gx, gy - u(8)), (gx, gy + u(8)), 1)
        elif is_semi:
            pygame.draw.polygon(SCREEN, category,
                                [(gx, gy - u(6)), (gx + u(6), gy),
                                 (gx, gy + u(6)), (gx - u(6), gy)], 1)

    def draw_skill_tree(self):
        if self.skill_v2_profile is not None:
            view = self._live_skill_view()
            buttons = view.draw(SCREEN, self._live_skill_preview)
            self._ui = {key: Btn(key, rect) for key, rect in buttons.items()}
            return
        if self._skill_migration_open:
            self._draw_menu_backdrop()
            W, H = ui_kit.W, ui_kit.H
            panel = pygame.Rect(W//2-u(180), H//2-u(110), u(360), u(220))
            glass_panel(SCREEN, panel, accent=VIOLET, radius=u(12), alpha=235, width=2)
            plan = self._skill_migration_plan
            text(SCREEN, "SKILLTREE-V2 · ÜBERNAHME", F(15), VIOLET,
                 (panel.centerx, panel.y+u(23)), "center")
            if plan and plan.ready:
                text(SCREEN, f"Erstattung: {plan.refund} Cores", F(12), WHITE,
                     (panel.centerx, panel.y+u(58)), "center")
                text(SCREEN, f"Wallet: {plan.before} → {plan.after}", F(12), WHITE,
                     (panel.centerx, panel.y+u(84)), "center")
                text(SCREEN, f"Freie SP: {live_profile.service().free_points(plan.profile)}", F(12), GREEN,
                     (panel.centerx, panel.y+u(110)), "center")
            elif plan:
                from skilltree_v2.arena_view import wrap, font
                for i, line in enumerate(wrap(plan.reason, font(u(14)), panel.w-u(24))):
                    text(SCREEN, line, F(11), WHITE, (panel.x+u(12), panel.y+u(52)+i*u(17)))
            self._ui = self._layout_skilltree()
            for key, button in self._ui.items():
                draw_compact_btn(SCREEN, button, pressed=self._pressed(key))
            return
        W, H = ui_kit.W, ui_kit.H
        m = margin()
        isz = icon_touch()
        top, bottom = self._nex_area()
        cores = self.modules.data_cores
        self.nexus.draw(SCREEN, self.elapsed, self.skills, cores, SKILL_TREE,
                        top, bottom, bg=self.nexus_bg)
        self._ui = self._layout_skilltree()
        draw_compact_icon_btn(SCREEN, self._ui["nex_back"], pressed=self._pressed("nex_back"))
        draw_compact_btn(SCREEN, self._ui["nex_respec"],
                         pressed=self._pressed("nex_respec"))
        draw_compact_btn(SCREEN, self._ui["nex_migrate"], pressed=self._pressed("nex_migrate"))
        ui_kit.heading_text(SCREEN, "SKILL-NEXUS", 15, AMBER,
                            (W // 2, m + isz // 2), "center", int(W * .48))
        text(SCREEN, f"DATA CORES: {cores}", F(11), GREEN if cores > 0 else RED,
             (W - m - u(6), m + isz // 2), "midright")

    def draw_settings(self):
        W, H = ui_kit.W, ui_kit.H
        m = margin()
        self._draw_menu_backdrop()
        self._ui = self._layout_settings()
        self._draw_header("EINSTELLUNGEN", VIOLET)
        toggles = {"set_sound": not SFX.muted,
                   "set_full": bool(pygame.display.is_fullscreen()),
                   "set_debug": self.debug_mode}
        for bid, b in self._ui.items():
            if bid.startswith("set_") and bid != "set_back":
                draw_compact_btn(SCREEN, b, pressed=self._pressed(bid))
                if bid in toggles:
                    trect = pygame.Rect(b.rect.right - u(66) - u(12), b.rect.centery - u(14), u(56), u(28))
                    draw_toggle(SCREEN, trect, toggles.get(bid, False))
        draw_compact_icon_btn(SCREEN, self._ui["set_back"], pressed=self._pressed("set_back"))
        info_y = getattr(self, "_settings_rows_end", H // 2) + u(10)
        info = [VERSION,
                "Optimiert für Touch: alle Funktionen komplett antippbar."]
        if ui_kit.ROTATED:
            info.append("Rotationsschicht aktiv: Ausgabe immer im Querformat.")
        f = F(10)
        y = info_y
        for ln in info:
            text(SCREEN, ln, f, MUTED, (W // 2, y), "midtop")
            y += int(f.get_height() * 1.4)

    def draw_pause_menu(self):
        overlay(SCREEN, 185)
        self._ui = self._layout_pause()
        rect = self._pause_rect
        glass_panel(SCREEN, rect, accent=CYAN, radius=u(12), alpha=228, width=2)
        neon_text(SCREEN, "SKILL-FÄHIGKEITEN" if self._v2_actions_page else "PAUSIERT",
                  F(17), WHITE, (rect.centerx, rect.y + u(12)), "midtop", 1)
        for bid, b in self._ui.items():
            draw_compact_btn(SCREEN, b, pressed=self._pressed(bid))

    def _view(self):
        W, H = ui_kit.W, ui_kit.H
        m = margin()
        if W > H:
            # LANDSCAPE: 16:9-Welt nahezu randlos (nur hauchduenner Inset)
            inset = u(6)
            avail_w = W - 2 * inset
            avail_h = H - 2 * inset
            s = min(avail_w / WORLD_W, avail_h / WORLD_H)
            aw, ah = int(WORLD_W * s), int(WORLD_H * s)
            ox, oy = (W - aw) // 2, (H - ah) // 2
            return s, ox, oy, aw, ah
        isz = max(u(40), min(W, H) // 14)
        top = m + isz + u(12)
        if not self.idle_mode:
            top += u(18) + u(10)
        deck = btn_h() + m + u(16)
        avail_w = W - u(10)
        avail_h = max(50, H - top - deck)
        s = min(avail_w / WORLD_W, avail_h / WORLD_H)
        aw, ah = int(WORLD_W * s), int(WORLD_H * s)
        ox, oy = (W - aw) // 2, top + (avail_h - ah) // 2
        return s, ox, oy, aw, ah

    def draw_playing(self):
        W, H = ui_kit.W, ui_kit.H
        m = margin()
        SCREEN.fill(VOID)          # Full-Flush: keine Restpixel aus dem Vorbild-Screen
        combat = self.idle_combat if self.idle_mode else self.pve
        landscape = W > H
        s, ox, oy, aw, ah = self._view()
        shake_x, shake_y = ((0., 0.) if getattr(combat, "v2_reduced_effects", False)
                            else _combined_arena_shake(self.fx, self.damage_fx))
        ox += int(shake_x)           # Einzelner, begrenzter Arena-Shake
        oy += int(shake_y)
        rect = pygame.Rect(ox, oy, aw, ah)
        if not self.idle_mode:
            size = (W, H) if landscape else (aw, ah)
            # The background stays fixed while the combat world shakes.
            origin = (0, 0) if landscape else ((W - aw) // 2, self._view()[2])
            if not self._draw_campaign_background(
                    SCREEN, combat.campaign_id, combat.stage_id, size, origin) and landscape:
                grid_bg(SCREEN, self.elapsed)
        elif landscape:
            grid_bg(SCREEN, self.elapsed)
        if self.idle_mode and not landscape:
            SCREEN.set_clip(rect)
            grid_bg(SCREEN, self.elapsed)
            SCREEN.set_clip(None)
        SCREEN.set_clip(rect)
        try:
            self._draw_world(combat, s, ox, oy)
            if not self.idle_mode and getattr(self, "_expedition", None):
                self._ops_world(SCREEN, combat_render_view(s, ox, oy))
            if not self.idle_mode:
                self._draw_command_world(combat, s, ox, oy)
        finally:
            SCREEN.set_clip(None)
        col = (30, 60, 88)
        cl, lw = u(16), max(2, u(2))
        for (cx, cy, dx, dy) in ((rect.left, rect.top, 1, 1), (rect.right, rect.top, -1, 1),
                                 (rect.left, rect.bottom, 1, -1), (rect.right, rect.bottom, -1, -1)):
            pygame.draw.line(SCREEN, col, (cx, cy + dy * cl), (cx, cy), lw)
            pygame.draw.line(SCREEN, col, (cx, cy), (cx + dx * cl, cy), lw)
        # PAKET 8.3: rote Rand-Vignette nach Treffern / kritischer Huelle
        self.damage_fx.draw_vignette(SCREEN)
        isz = max(u(40), min(W, H) // 14)
        if not self.idle_mode:
            hp_ratio = combat.player_hp / max(1.0, combat.max_player_hp)
            if landscape:
                bar = pygame.Rect(int(W * 0.5 - u(215)), m + u(2), u(430), u(16))
            else:
                bar = pygame.Rect(m, m + isz + u(10), W - 2 * m, u(16))
            pygame.draw.rect(SCREEN, (20, 30, 45), bar, border_radius=u(8))
            hpc = GREEN if hp_ratio > 0.3 else RED
            pygame.draw.rect(SCREEN, hpc, (bar.x, bar.y, int(bar.w * hp_ratio), bar.h),
                             border_radius=u(8))
            # Segment-Markierungen (10% Raster)
            for i in range(1, 10):
                tx = bar.x + int(bar.w * i / 10)
                pygame.draw.line(SCREEN, (14, 22, 32), (tx, bar.y + 1), (tx, bar.bottom - 1), 1)
            border_c = CYAN_SOFT
            if hp_ratio <= 0.3:
                k = 0.5 + 0.5 * math.sin(self.elapsed * 7.0)
                border_c = (int(120 + 135 * k), int(30 + 20 * k), int(45 + 30 * k))
                glow = radial_glow(RED, 26)
                SCREEN.blit(glow, glow.get_rect(center=bar.center),
                            special_flags=pygame.BLEND_ADD)
            pygame.draw.rect(SCREEN, border_c, bar, 2, border_radius=u(8))
            text(SCREEN, f"HÜLLE {int(combat.player_hp)} / {int(combat.max_player_hp)}",
                 F(10), WHITE, bar.center, "center")
            neon_text(SCREEN, f"CREDITS: {combat.credits:,}", F(12), GREEN,
                      (W - m, m + u(2)), "topright")
            neon_text(SCREEN, f"SEKTOR {combat.campaign_id} · STUFE {combat.stage_id:02d}",
                      F(10), AMBER, (W - m, m + u(24)), "topright")
        else:
            state = self._idle_state()
            grace = max(0, int(idle_economy.GRACE - state["grace_seconds"]))
            remaining = max(0, int(idle_economy.PAID_LIMIT - state["paid_seconds"]))
            neon_text(SCREEN, f"IDLE: {int(state['credits_used']):,} Cr · {int(state['cores_used'])}/5 Cores",
                      F(10), GREEN, (W - m, m + u(2)), "topright")
            neon_text(SCREEN, f"ANLAUF {grace // 3600:02d}:{grace % 3600 // 60:02d}:{grace % 60:02d}",
                      F(10), MUTED, (W - m, m + u(24)), "topright")
            label = ("TAGESLIMIT ERREICHT" if not remaining else
                     f"VERGÜTBAR {remaining // 3600:02d}:{remaining % 3600 // 60:02d}:{remaining % 60:02d}")
            neon_text(SCREEN, label, F(10), RED if not remaining else AMBER,
                      (W - m, m + u(44)), "topright")
            if state["credit_cap"] > 0 and state["credits_used"] >= state["credit_cap"]:
                neon_text(SCREEN, "CREDIT-TAGESLIMIT ERREICHT", F(10), RED,
                          (W - m, m + u(64)), "topright")
        self._ui = self._layout_hud()
        if getattr(self, "_energy_hud", False) and not self.idle_mode:
            self._energy_hud_draw(SCREEN)
        if getattr(self, "_command_hud_key", None) is not None and not self.idle_mode:
            self._draw_command_hud()
        if getattr(self, "_research_hud", False) and not self.idle_mode:
            r = self._research_hud_rect()
            glass_panel(SCREEN, r, accent=VIOLET, radius=10, alpha=245)
            rt = self.pve.research
            status = f"GERÄTE · {rt.ammo_left} MUNITION · {rt.field_hp:.0f} FELD"
            text(SCREEN, status, fit_font(status, 10, r.w-u(16)), ICE, (r.centerx,r.y+u(9)), "midtop")
            if rt.secondary:
                text(SCREEN, rt.secondary.enemy_type, F(8), VIOLET, (r.centerx,r.y+u(24)), "midtop")
        draw_action_bar(SCREEN, self._hud_bar_rect, CYAN, self.elapsed)
        if getattr(self, "_hangar_tech_open", False) and not self.idle_mode:
            panel = pygame.Rect(ui_kit.W//2-min(u(190), ui_kit.W//2-u(8)), int(ui_kit.H*.35)-u(38),
                                min(u(380), ui_kit.W-u(16)), u(230))
            glass_panel(SCREEN, panel, accent=CYAN, radius=12, alpha=245)
            text(SCREEN, "TECHNIK · SYSTEMIMPULS", F(11), CYAN,
                 (panel.centerx, panel.y+u(8)), "midtop")
        for bid, b in self._ui.items():
            draw_compact_btn(SCREEN, b, pressed=self._pressed(bid))
        # Uebertaktungs-Cooldown: duenne Fortschrittslinie im Button
        od = self._ui.get("hud_overdrive")
        if od is not None and not self.idle_mode:
            cd = float(getattr(self.pve, "overdrive_cd", 0.0) or 0.0)
            if cd > 0:
                prog = 1.0 - min(1.0, cd / 45.0)
                lr = od.rect.inflate(-u(16), -u(16))
                pygame.draw.line(SCREEN, VIOLET, (lr.x, lr.bottom - u(3)),
                                 (lr.x + int(lr.w * prog), lr.bottom - u(3)), max(2, u(2)))
        for bid, count, color in (
                ("hud_scan", getattr(self.pve, "room_scan_charges", 0), VIOLET),
                ("hud_repair", getattr(self.modules, "repair_cells", 0), GREEN)):
            action = self._ui.get(bid)
            if action is not None:
                text(SCREEN, f"×{count}", F(8), color,
                     (action.rect.centerx, action.rect.top - u(2)), "midbottom")
        guard = self._ui.get("hud_guard")
        if guard is not None and not self.idle_mode:
            cd = float(getattr(self.pve, "shield_guard_cd", 0.0) or 0.0)
            active = float(getattr(self.pve, "shield_guard_timer", 0.0) or 0.0)
            if active > 0.0:
                state_label, state_color = "AKTIV", CYAN
            elif cd <= 0.0:
                state_label, state_color = "BEREIT", GREEN
            else:
                state_label, state_color = f"{cd:.1f}s", MUTED
            text(SCREEN, state_label, F(9), state_color,
                 (guard.rect.centerx, guard.rect.top - u(2)), anchor="midbottom")
            if cd > 0:
                prog = 1.0 - min(1.0, cd / 5.0)
                lr = guard.rect.inflate(-u(10), -u(10))
                pygame.draw.line(SCREEN, CYAN, (lr.x, lr.bottom - u(3)),
                                 (lr.x + int(lr.w * prog), lr.bottom - u(3)), max(2, u(2)))
        for bid, cooldown, duration, color in (
                ("hud_emp", getattr(self.pve, "emp_cd", 0.0), 20.0, VIOLET),
                ("hud_dodge_up", getattr(self.pve, "dodge_cd", 0.0), 8.0, CYAN),
                ("hud_dodge_down", getattr(self.pve, "dodge_cd", 0.0), 8.0, CYAN)):
            action = self._ui.get(bid)
            if action is None:
                continue
            label = "BEREIT" if cooldown <= 0 else f"{cooldown:.1f}s"
            text(SCREEN, label, F(8), color if cooldown <= 0 else MUTED,
                 (action.rect.centerx, action.rect.top - u(2)), "midbottom")
            if cooldown > 0:
                lr = action.rect.inflate(-u(8), -u(8))
                pygame.draw.line(SCREEN, color, (lr.x, lr.bottom - u(3)),
                    (lr.x + int(lr.w * (1.0 - cooldown / duration)), lr.bottom - u(3)),
                    max(2, u(2)))
        # AUFTRAG 8: Champion-Abklingzeiten als duenne Fortschrittslinie
        if not self.idle_mode:
            _sks = getattr(self.pve, "champ_skills", [])
            _cds = getattr(self.pve, "champ_cd", [])
            for ci in range(rpg_config.CHAMPION_HUD_BUTTONS):
                b = self._ui.get(f"hud_champ{ci}")
                if b is None or ci >= len(_cds) or _cds[ci] <= 0.0:
                    continue
                total = max(0.1, float(_sks[ci].get("cd", 10.0))) \
                    if ci < len(_sks) else 1.0
                prog = 1.0 - min(1.0, _cds[ci] / total)
                lr = b.rect.inflate(-u(10), -u(10))
                pygame.draw.line(SCREEN, AMBER, (lr.x, lr.bottom - u(3)),
                                 (lr.x + int(lr.w * prog), lr.bottom - u(3)),
                                 max(2, u(2)))
        if self.show_upgrades:
            overlay(SCREEN, 185)
            ui_sheet, sheet_rect = self._layout_upgrades()
            self._ui = ui_sheet
            glass_panel(SCREEN, sheet_rect, accent=MAGENTA, radius=u(12), alpha=226, width=2)
            neon_text(SCREEN, "MODULE & UPGRADES", F(13), MAGENTA,
                      (sheet_rect.centerx, sheet_rect.y + u(10)), "midtop", 1)
            text(SCREEN, f"CREDITS: {self.credits_display():,} Cr", F(10), GREEN,
                 (sheet_rect.x + u(14), sheet_rect.y + u(14)))
            for bid, b in ui_sheet.items():
                if bid.startswith("upg_") and bid != "upg_close":
                    self._draw_module_card(b.rect, bid[4:], pressed=self._pressed(bid))
            draw_compact_icon_btn(SCREEN, ui_sheet["upg_close"], pressed=self._pressed("upg_close"))
            self.upgrade_fx.draw(SCREEN)   # PAKET 7C: Upgrade-Animation auf der Karte

    def _draw_world(self, combat, s, ox, oy):
        s, ox, oy = combat_render_view(s, ox, oy)
        def T(x, y):
            return (ox + x * s, oy + y * s)

        ship_x, ship_y = self.movement.get_position(self.fortress.x, self.fortress.y)
        if not self.idle_mode:
            ship_y += float(getattr(combat, "dodge_offset_y", 0.0))
        self._combat_target_hitboxes = []
        angle = self.movement.get_angle()
        # Antriebsanker: AUTOMATISCH aus der Heck-UV desselben WERFT_LAYOUT,
        # das auch die Werft nutzt (relative Position zur Schiffsbox - keine
        # hartcodierten Offsets mehr). Der Anker rotiert MIT dem Schiff, und
        # das Desktop-Debug-Delta (debug_engine_offset) bleibt wirksam.
        adx, ady = self._engine_anchor_offset()
        _rad = math.radians(angle)
        adx, ady = (math.cos(_rad) * adx + math.sin(_rad) * ady,
                    -math.sin(_rad) * adx + math.cos(_rad) * ady)
        ex, ey = T(ship_x + adx + self.debug_engine_offset[0],
                   ship_y + ady + self.debug_engine_offset[1])
        self.engine_effect.set_position(ex, ey)
        # PUNKT-6-WIEDERHERSTELLUNG (Triebwerk): gezeichnet wird der Strahl
        # erst NACH dem Schildring - die Schild-PNGs der Stufen 1-8 tragen
        # ein im Alpha-Kanal eingebettetes Schachbrett (Exportfehler der
        # Paket-Grafik) und wuerden den additiven Triebwerks-Glow sonst
        # grau ueberdecken (Nutzer: "Verschwundene Triebwerkseffekte").
        # Die Position bleibt hier gesetzt; das draw() folgt unten nach
        # dem Schild-Blit.

        sx, sy = T(ship_x, ship_y)
        schild_lvl = self.modules.get("schild").level
        if schild_lvl > 1:
            rad = (60 + schild_lvl * 5) * s
            pulse = math.sin(self.elapsed * 4) * 3
            # PAKET 8.7: EIGENE Schild-Grafik (z. B. DS4/schilder/schild_3.png)
            # verwenden, sobald sie vorhanden ist - die Kreise bleiben als
            # funktionaler Basis-Ring (Treffer-Feedback, immer lesbar).
            d = max(4, int((rad + pulse) * 2.12))
            sh_img = self._shgfx_scaled(schild_lvl, d)
            if sh_img is not None:
                SCREEN.blit(sh_img, sh_img.get_rect(center=(int(sx), int(sy))))
            pygame.draw.circle(SCREEN, (0, 255, 255), (int(sx), int(sy)), int(rad + pulse), 2)
            pygame.draw.circle(SCREEN, (0, 180, 200), (int(sx), int(sy)), int(rad + pulse + 5 * s), 1)

        hull_level, gun_level, engine_lvl = self._ship_art_levels(combat)
        poses = self._weapon_runtime_mounts if self.debug_mode else []
        if not poses:
            # Dodge displacement and targets can change during the PvE update.
            # Resolve the visible mount against the current rendered ship position.
            poses = self._weapon_mount_poses(
                combat, (ship_x, ship_y - (0.0 if self.idle_mode else float(
                    getattr(combat, "dodge_offset_y", 0.0)))), angle)
        gun_pose = self._modular_gun_pose(poses, hull_level, gun_level, T)
        profile = ("dodge" if not self.idle_mode and getattr(combat, "dodge_timer", 0) > 0
                   else "normal" if self.idle_mode else "movement")
        modular_drawn = modular_ships.draw(SCREEN, hull=hull_level, gun=gun_level,
            engine=engine_lvl, center=(sx, sy), width=self.fortress.target_width * s,
            angle=angle, time_s=self.elapsed, profile=profile, gun_pose=gun_pose,
            profile_time_s=getattr(combat, "dodge_elapsed", 0.) if profile == "dodge" else None)
        if not modular_drawn:
            # Neue levelgenaue Triebwerksgrafik in Idle UND Kampagne.
            # Sie sitzt hinter dem Rumpf; der Rumpf wird direkt danach darueber
            # gezeichnet. Der prozedurale Effekt bleibt als sicherer Fallback.
            # Die Engine-Layer werden separat skaliert; auch niedrige Stufen
            # sollen im Kampf klar als Antrieb erkennbar sein.
            engine_lvl = self.modules.get("antrieb").level
            engine_data = _load_engine_sprite_data(engine_lvl)
            engine_info = (engine_data or {}).get("info", {})
            engine_scale = float(engine_info.get("scale", 0.2635)) \
                * ENGINE_SHIP_SCALE * s
            if not draw_engine_sprites(
                SCREEN, engine_lvl, (ex, ey),
                scale=engine_scale, angle=angle
            ):
                self.engine_effect.draw(SCREEN)

            base = getattr(self.fortress, "_base_image", None)
            hull_level = self.modules.ship_hull_level
            if getattr(combat, "arsenal_runtime", None):
                hull_level = combat.ship_level
                raw_hull = load_werft_hull_image(hull_level, self.fortress.image_folder)
                if raw_hull:
                    base = _werft_scaled(raw_hull, ("arena-hull", hull_level),
                        (self.fortress.target_width, max(1, round(self.fortress.target_width *
                            raw_hull.get_height() / raw_hull.get_width()))))
            if base:
                # PAKET 7E: Cache-Key mit Schiffs-Stufe (neues Bild nach Upgrade)
                img = _scaled(_ship_scaled, ("ship", hull_level), base, s)
                rot = pygame.transform.rotate(img, angle)
                SCREEN.blit(rot, rot.get_rect(center=(int(sx), int(sy))))
            else:
                orig = (self.fortress.x, self.fortress.y)
                self.fortress.x, self.fortress.y = sx, sy
                self.fortress.draw(SCREEN)
                self.fortress.x, self.fortress.y = orig

        guard_timer = float(getattr(combat, "shield_guard_timer", 0.0) or 0.0)
        guard_feedback = float(getattr(combat, "shield_guard_feedback_timer", 0.0) or 0.0)
        if not self.idle_mode and (guard_timer > 0.0 or guard_feedback > 0.0):
            _draw_shield_guard_fx(
                SCREEN, (int(sx), int(sy)), s, guard_timer, guard_feedback,
                int(getattr(combat, "shield_guard_feedback_amount", 0) or 0),
                self.elapsed)
        if getattr(combat, "bastion_runtime", None) and not self.idle_mode:
            from skilltree_v2 import bastion_fx
            bastion_fx.draw_ship(SCREEN, combat.bastion_runtime, (sx, sy), s, guard_timer,
                                 combat.max_player_hp)
        if getattr(combat, "survival_runtime", None) and not self.idle_mode:
            from skilltree_v2 import survival_fx
            survival_fx.draw_ship(SCREEN, combat.survival_runtime, (sx, sy), s)

        _now_ms = pygame.time.get_ticks()
        for death in getattr(combat, "normal_deaths", ()):
            image, index = normal_art.frame(death["kind"], "death", death["age"],
                                             facing_right=death["right"])
            image = normal_art.scaled_frame(death["kind"], "death", index, death["right"], s)
            dx, dy = T(death["x"], death["y"])
            SCREEN.blit(image, image.get_rect(center=(round(dx), round(dy))))
        for enemy in combat.enemies:
            _boss_v3_active = False
            new_normal_art = not enemy.is_boss and enemy.enemy_type in normal_art.PROFILES
            # PAKET 8.8c: Maul-Zustand des Drachen - GESCHLOSSEN im
            # Normalflug, OFFEN nur beim Angriff (Atem-Telegraf/Strahl,
            # Bomben-/Spiess-Telegraf). Der breath_phase-Check ist das
            # Sicherheitsnetz, falls mouth_open fehlt.
            phase_view = (pve_sys.phase_config(enemy) and
                          (pve_sys.phase_locked(enemy) or enemy.boss_phase == 2))
            _v3_animation = (boss_v3_art.animation(enemy, BOSS_VISIBLE_W.get(
                enemy.enemy_type, ENEMY_IMG_W.get(enemy.enemy_type, 70))) if enemy.is_boss else None)
            if _v3_animation:
                _boss_v3_active = True
                _boss_state, _boss_frames, _boss_fps, _boss_loop = _v3_animation
                _fi = _boss_animation_index(enemy, _boss_state, len(_boss_frames), _boss_loop, _boss_fps)
                enemy.anim_frame_index = _fi
                enemy.anim_render_state = _boss_state
                img0 = _boss_frames[_fi]
                ckey = f"{enemy.enemy_type}#{_boss_state}#{_fi}"
            elif (enemy.enemy_type == "dragon" and not phase_view
                    and not pve_sys.authored_bosses.owns_sequences(enemy)) and (
                    load_enemy_anim("dragon")
                    or load_enemy_anim("dragon", "attack")
                    or load_enemy_anim("dragon", "attack2")
                    or load_enemy_anim("dragon", "hurt")):
                # DRACHEN-ANIMATIONEN (Pfade wie im Repo):
                #   Normalflug    -> idle/enemy_dragon_idle_<n>.png
                #   Telegraf      -> attack-Frames 0-1 (Maul laedt auf)
                #   Strahl aktiv  -> attack-Frames 2-5 (PNG-Strahl brennt)
                #   GLUTBOMBEN    -> attack2-Sequenz (2. Angriff, Sheet
                #                    in attack2/ - wird automatisch in
                #                    Frames zerlegt), kurz nach dem Wurf
                #                    nachlaufend, dann zurueck ins Idle
                #   EISSPIESSE    -> attack3-Sequenz, falls vorhanden
                #   Schaden       -> hurt-Sequenz (Sheet in hurt/ - wird
                #                    automatisch in Frames zerlegt),
                #                    spielt EINMAL durch, dann zurueck
                #                    ins Idle. Nur im Normalflug -
                #                  waehrend Telegraf/Strahl bleibt es
                #                    beim Attack-Sprite (der Strahl
                #                    haengt geometrisch daran).
                # ALLE Zustaende sind auf die GLEICHE SICHTBARE Hoehe
                # skaliert -> der Drache schrumpft nirgends (ATTACK2).
                # AUFTRAG STRAHL-FIX: Teilmengen statt des vollen 8er-
                # Loops - vorher "blinzelte" der eingebaute PNG-Strahl
                # 8x pro Sekunde und lief schon im Telegraf. Beide
                # Zustaende sind auf die GLEICHE Frame-Hoehe skaliert
                # -> kein Groessen-Sprung beim Wechsel. Cache-Key MIT
                # Teilmenge + Frame-Index, sonst friert der _scaled-
                # Cache den ersten Frame ein.
                _sub = _dragon_atk_state(enemy)
                _frames_atk = load_enemy_anim("dragon", "attack")
                _frames_hurt = load_enemy_anim("dragon", "hurt")
                if _sub and _frames_atk:
                    _fi = _dragon_atk_frame_idx(_sub, enemy)
                    img0 = _frames_atk[DRAGON_ATTACK_SUBSETS[_sub][_fi]]
                    ckey = f"dragon#{_sub}#{_fi}"
                elif getattr(enemy, "hurt_t", 0.0) > 0.0 and _frames_hurt:
                    _fi = _hurt_frame_idx(enemy, len(_frames_hurt))
                    img0 = _frames_hurt[_fi]
                    ckey = f"dragon#hurt#{_fi}"
                else:
                    # AUFTRAG ATTACK2: 2. (und 3.) Angriff - ZUSATZ-
                    # ANGRIFFE zeigen ihre eigene Sequenz statt Idle.
                    _clock_ms = getattr(combat, "combat_time", 0.0) * 1000
                    _ex = _dragon_extra_state(enemy, _clock_ms)
                    if _ex and len(_frames_atk) >= 2:
                        # The attack2 sheet depicts an ice beam, whereas these
                        # actions throw bombs or raise ground spikes. Keep the
                        # body in its charge/return poses; the existing combat
                        # effects depict the released attack.
                        _part, _fi = _dragon_extra_body_frame(enemy, _frames_atk, _clock_ms)
                        img0 = _frames_atk[_fi]
                        ckey = f"dragon#{_part}#{_fi}"
                    else:
                        img0 = load_enemy_image("dragon")
                        ckey = _enemy_ckey("dragon")
            elif (enemy.enemy_type == "dragon" and not phase_view
                  and not pve_sys.authored_bosses.owns_sequences(enemy)):
                _fr_hurt = load_enemy_anim("dragon", "hurt")
                maw = (getattr(enemy, "mouth_open", False)
                       or getattr(enemy, "breath_phase", 0) > 0)
                if getattr(enemy, "hurt_t", 0.0) > 0.0 and _fr_hurt \
                        and not maw:
                    _fi = _hurt_frame_idx(enemy, len(_fr_hurt))
                    img0 = _fr_hurt[_fi]
                    ckey = f"dragon#hurt#{_fi}"
                elif maw:
                    img0 = load_enemy_image("dragon")
                    ckey = enemy.enemy_type
                else:
                    img0 = load_enemy_variant("dragon", "_closed")
                    ckey = "dragon_closed"   # eigener Cache-Key!
            elif new_normal_art:
                state = enemy.anim_state
                elapsed = (normal_art.HURT_SECONDS - enemy.hurt_t if state == "hurt"
                           else enemy.anim_elapsed)
                right = (enemy.normal_action.facing_right if enemy.normal_action
                         else ship_x > enemy.x)
                img0, index = normal_art.frame(enemy.enemy_type, state, elapsed,
                                                facing_right=right)
                enemy.anim_frame_index = index
                enemy.anim_render_state = state
                ckey = f"normal#{enemy.enemy_type}#{state}#{index}#{right}"
            elif enemy.is_boss:
                _boss_visual = getattr(enemy, "visual_type", "") or enemy.enemy_type
                # Campaign bosses with an authored locomotion atlas (currently
                # Brute and Interceptor) use it only while they are actually
                # approaching. Attack/hurt states retain priority. Other bosses
                # honestly fall back to their idle body until move art exists.
                _phase_still = (pve_sys.phase_config(enemy) and
                                (pve_sys.phase_locked(enemy) or enemy.boss_phase == 2))
                _locomotion = (None if _phase_still or boss_action_locked(enemy) else
                               _boss_locomotion_animation(enemy, _boss_visual))
                if _locomotion:
                    _boss_frames, _boss_fps, _boss_state = _locomotion
                    _boss_loop = True
                else:
                    _boss_state, _boss_frames, _boss_fps, _boss_loop = _boss_animation_frames(
                        enemy, _boss_visual)
                if not _boss_frames:
                    if (pve_sys.phase_config(enemy) and
                            (enemy.boss_phase == 2 or enemy.boss_phase_state == "transforming")):
                        # No first-form fallback for a transformed boss.
                        continue
                    _boss_visual = enemy.enemy_type
                    _boss_state = "idle"
                    _boss_frames = load_enemy_anim(_boss_visual, "idle")
                    _boss_fps, _boss_loop = ANIM_FPS, True
                if _boss_frames:
                    _fi = _boss_animation_index(
                        enemy, _boss_state, len(_boss_frames), _boss_loop, _boss_fps)
                    enemy.anim_frame_index = _fi
                    enemy.anim_render_state = _boss_state
                    img0 = _boss_frames[_fi]
                    ckey = f"{_boss_visual}#{_boss_state}#{_fi}"
                else:
                    img0 = load_enemy_image(enemy.enemy_type)
                    ckey = _enemy_ckey(enemy.enemy_type)
            else:
                # Use the new authored atlas state when present; old sprite
                # animation and static artwork remain honest fallbacks.
                _anim_state = getattr(enemy, "anim_state", "idle")
                if getattr(enemy, "hurt_t", 0.0) <= 0 and getattr(enemy, "anim_attack_t", 0.0) > 0:
                    _anim_state = "attack"
                _anim_frames = load_enemy_anim(enemy.enemy_type, _anim_state)
                if not _anim_frames and _anim_state != "idle":
                    _anim_state = "idle"
                    _anim_frames = load_enemy_anim(enemy.enemy_type, "idle")
                if _anim_frames:
                    _fi = (grounded_enemy_frame(enemy, len(_anim_frames))
                           if _anim_state == "move" else None)
                    if _anim_state == "attack" and getattr(enemy, "anim_attack_t", 0.0) > 0:
                        # The combat simulation keeps the attack visible for .55 s.
                        progress = 1.0 - enemy.anim_attack_t / .55
                        _fi = min(len(_anim_frames) - 1, max(0, int(progress * len(_anim_frames))))
                    if _fi is None:
                        _fi = _state_anim_idx(
                            enemy, len(_anim_frames), loop=_anim_state in ("idle", "move"),
                            fps=_enemy_anim_fps(enemy.enemy_type, _anim_state))
                    enemy.anim_frame_index = _fi
                    enemy.anim_render_state = _anim_state
                    img0 = _anim_frames[_fi]
                    ckey = f"{enemy.enemy_type}#{_anim_state}#{_fi}"
                else:
                    _fr_hurt = load_enemy_anim(enemy.enemy_type, "hurt")
                    if getattr(enemy, "hurt_t", 0.0) > 0.0 and _fr_hurt:
                        _fi = _hurt_frame_idx(enemy, len(_fr_hurt))
                        img0 = _fr_hurt[_fi]
                        ckey = f"{enemy.enemy_type}#hurt#{_fi}"
                    else:
                        img0 = load_enemy_image(enemy.enemy_type)
                        ckey = _enemy_ckey(enemy.enemy_type)
            if not new_normal_art and not enemy.is_boss and enemy.enemy_type == "shard" and ckey.startswith("shard#attack#"):
                idle = load_enemy_anim("shard", "idle")
                if idle:
                    img0 = align_shard_attack(img0, idle[0])
                    ckey += "#aligned"
            img = (normal_art.scaled_frame(enemy.enemy_type, state, index, right, s)
                   if new_normal_art else _scaled(_enemy_scaled, ckey, img0, s))
            if not enemy.is_boss and enemy.enemy_type == "eye" and ckey.startswith("eye#attack#"):
                # The frontal body stays upright. Only the baked beam points
                # toward the player during this attack.
                if ship_x < enemy.x:
                    img = pygame.transform.flip(img, True, False)
            # AUFTRAG 15 (2. DURCHLAUF): Ausrichtung zentral über
            # enemy_rotated() - Nase jedes Gegnertyps zeigt zum Schiff,
            # einheitlich in Kampagne und Idle (siehe Tabellen oben).
            _rotation_type = (getattr(enemy, "visual_type", "") or enemy.enemy_type) \
                if enemy.is_boss else enemy.enemy_type
            new_enemy_art = (enemy.is_boss and _rotation_type in NEW_ENEMY_ANIMATIONS
                             and any(key[0] == _rotation_type and frames is _boss_frames
                                     for key, frames in _new_enemy_clip_cache.items()))
            boss_pivot = None
            if _boss_v3_active:
                _v3_size, _v3_pivot, _v3_ref, _v3_idle_anchor, _, _ = boss_v3_art.layout(
                    enemy.enemy_type, BOSS_VISIBLE_W.get(enemy.enemy_type, ENEMY_IMG_W.get(enemy.enemy_type, 70)))
                _v3_anchor = (_v3_pivot[0] / _v3_size[0], _v3_pivot[1] / _v3_size[1])
                img = transition_sprite(enemy, img, _boss_state, getattr(combat, "combat_time", None),
                                        _v3_anchor, ("v3", img.get_size()),
                                        form=(enemy.boss_phase, enemy.boss_phase_state),
                                        protected=boss_action_locked(enemy))
            elif new_normal_art:
                pass  # The atlas already has a stable anchor and faces left.
            elif new_enemy_art:
                reference = _load_new_enemy_clip(_rotation_type, "idle")
                if reference:
                    bucket = max(1, int(round(s * 8)))
                    reference_size = (max(2, reference[0].get_width() * bucket // 8),
                                      max(2, reference[0].get_height() * bucket // 8))
                    anchor = NEW_ENEMY_ANIMATIONS[_rotation_type]["anchor"]
                    img = transition_sprite(
                        enemy, img, _boss_state, getattr(combat, "combat_time", None),
                        anchor, reference_size,
                        form=(enemy.boss_phase, enemy.boss_phase_state),
                        protected=boss_action_locked(enemy))
                    boss_pivot = reference_size, anchor
            else:
                # Legacy sprites already use their centered, aligned canvases.
                # Use the same short transition without changing their pivot.
                parts = ckey.split("#")
                clip = parts[1] if len(parts) > 1 else "idle"
                visual_state = "attack" if "attack" in clip else clip
                elapsed = getattr(enemy, "boss_anim_elapsed" if enemy.is_boss
                                  else "anim_elapsed", 0.0)
                if not enemy.is_boss and clip == "attack" and getattr(enemy, "anim_attack_t", 0.0) > 0:
                    elapsed = .55 - enemy.anim_attack_t
                img = transition_sprite(
                    enemy, img, clip, getattr(combat, "combat_time", None),
                    (.5, .5), (max(1, int(round(s * 8))), "center"),
                    animation_state=visual_state, elapsed=elapsed,
                    form=((enemy.boss_phase, enemy.boss_phase_state) if enemy.is_boss else None),
                    protected=(boss_action_locked(enemy) if enemy.is_boss else False))
            facing_right = getattr(enemy, "boss_sequence_facing_right", None)
            facing_x = (enemy.x + (1 if facing_right else -1)
                        if facing_right is not None else ship_x)
            rot = img if (new_normal_art or _boss_v3_active) else orient_enemy_sprite(
                img, _rotation_type, enemy.x, enemy.y, facing_x, ship_y,
                anim_state=getattr(enemy, "anim_state", "idle"),
                new_enemy_art=new_enemy_art)
            if _boss_v3_active and facing_x > enemy.x:
                rot = pygame.transform.flip(rot, True, False)
            phase_cfg = pve_sys.phase_config(enemy) if enemy.is_boss else None
            if (not _boss_v3_active and phase_cfg and phase_cfg.phase2_visual
                    and enemy.boss_phase_state == "transforming"):
                # This form has no transformation sheet. Crossfade the two
                # registered forms without changing either source image.
                target_frames = load_enemy_anim(phase_cfg.phase2_visual, "idle")
                if target_frames:
                    ti = _state_anim_idx(enemy, len(target_frames), loop=True)
                    target = _scaled(_enemy_scaled,
                                     f"{phase_cfg.phase2_visual}#idle#{ti}",
                                     target_frames[ti], s)
                    target = orient_enemy_sprite(
                        target, phase_cfg.phase2_visual, enemy.x, enemy.y, ship_x, ship_y)
                    progress = 1.0 - enemy.boss_phase_timer / max(.001, enemy.boss_phase_duration)
                    rot = blend_phase_forms(rot, target, progress, (.5, .5))
            if (getattr(enemy, "boss_phase_state", "") == "dying"
                    and _boss_state not in ("phase2_death", "death")):
                rot = rot.copy()
                rot.set_alpha(round(255 * max(0.0, enemy.boss_phase_timer)
                                    / max(.001, enemy.boss_phase_duration)))
            ex, ey = T(enemy.x, enemy.y)
            if enemy.is_boss or not self.idle_mode:
                for l, t, r, b in pve_sys.enemy_body_shape(enemy, ship_x):
                    x0, y0 = T(enemy.x + l, enemy.y + t)
                    x1, y1 = T(enemy.x + r, enemy.y + b)
                    body_rect = pygame.Rect(round(x0), round(y0),
                                            max(1, round(x1-x0)), max(1, round(y1-y0)))
                    self._combat_target_hitboxes.append((body_rect, id(enemy)))
                for module in getattr(enemy, "boss_modules", []):
                    if module.destroyed or not module.attackable:
                        continue
                    mx, my = module.world_position(enemy, ship_x)
                    mpx, mpy = T(mx, my)
                    mr = max(8, int(module.radius * s))
                    mrect = pygame.Rect(int(mpx - mr), int(mpy - mr), mr * 2, mr * 2)
                    self._combat_target_hitboxes.append((mrect, (id(enemy), module.component_id)))
            # PAKET 8.8a: BOSS-PRAESENZ - pulsierende Aura in Boss-Farbe
            # plus langsames Schweben. Nur ZEICHNUNG: Position/Kollision/
            # Logik bleiben unangetastet. Aura-Groesse haengt am
            # unrotierten Sprite (stabil -> Cache-Treffer, keine
            # Smoothscale-Last pro Frame).
            if enemy.is_boss:
                glow = _boss_glow(enemy.boss_col)
                gr = int(max(img.get_width(), img.get_height()) * 0.78)
                if gr > 10:
                    gk = (enemy.boss_col, gr)
                    gs = _boss_glow_scaled.get(gk)
                    if gs is None:
                        gs = pygame.transform.smoothscale(glow, (gr, gr))
                        if len(_boss_glow_scaled) > 24:
                            _boss_glow_scaled.clear()
                        _boss_glow_scaled[gk] = gs
                    gs.set_alpha(int(150 + 70 * math.sin(_now_ms * 0.0032)))
                    SCREEN.blit(gs, gs.get_rect(center=(int(ex), int(ey))))
                ey += math.sin(_now_ms * 0.0021 + enemy.x * 0.13) * 4.0 * s
            else:
                # AUFTRAG 21: PROZEDURALE TYP-ANIMATIONEN (nur Zeichnung -
                # Position/Kollision bleiben exakt an e.x/e.y; die Bewegung
                # selbst laeuft in der pve-Logik). Keine neuen Grafiken:
                # Alpha-Puls via Kopie, Taumel via Nach-Rotation, Glow wie
                # bei der Boss-Aura (gepoolt).
                _et = enemy.enemy_type
                if _et == "hive":
                    # biolumineszenter Puls-Glow hinter dem Bio-Traeger
                    glow = _boss_glow((120, 255, 140))
                    gr = int(max(img.get_width(), img.get_height()) * 0.55)
                    if gr > 10:
                        gk = ("hive", gr)
                        gs = _boss_glow_scaled.get(gk)
                        if gs is None:
                            gs = pygame.transform.smoothscale(glow, (gr, gr))
                            if len(_boss_glow_scaled) > 24:
                                _boss_glow_scaled.clear()
                            _boss_glow_scaled[gk] = gs
                        gs.set_alpha(int(80 + 60 * math.sin(_now_ms * 0.004 + enemy.x * 0.1)))
                        SCREEN.blit(gs, gs.get_rect(center=(int(ex), int(ey))))
                if _et in ("wraith", "shard"):
                    # Constant translucency keeps both silhouettes readable;
                    # frame-rate independent alpha flashing caused visible flicker.
                    _a = 218 if _et == "wraith" else 238
                    rot = rot.copy()
                    rot.set_alpha(_a)
            if _boss_v3_active:
                # Place the shared V3 pivot at the idle body's world-space anchor.
                bucket = max(1, int(round(s * 8))) / 8.0
                ax, ay = _v3_idle_anchor
                px, py = _v3_pivot
                if facing_x > enemy.x:
                    ax, px = 1.0 - ax, _v3_size[0] - px
                pivot_x = ex + (ax - .5) * _v3_ref[0] * bucket
                pivot_y = ey + (ay - .5) * _v3_ref[1] * bucket
                dest = rot.get_rect(topleft=(round(pivot_x - px * rot.get_width() / _v3_size[0]),
                                             round(pivot_y - py * rot.get_height() / _v3_size[1])))
            elif boss_pivot:
                reference_size, anchor = boss_pivot
                dest = sprite_rect(rot, (ex, ey), reference_size, anchor)
            else:
                dest = rot.get_rect(center=(int(ex), int(ey)))
            if enemy.is_boss and not pve_sys.phase_locked(enemy):
                rot = hit_flash_sprite(rot, getattr(enemy, "hit_flash", 0.))
            SCREEN.blit(rot, dest)
            tactical_attack = getattr(enemy, "active_attack", None)
            if (isinstance(tactical_attack, pve_sys.InterruptibleAttack)
                    and tactical_attack.state == "windup"):
                tr = pygame.Rect(int(ex - 27 * s), int(ey - 44 * s),
                                 max(8, int(54 * s)), max(3, int(5 * s)))
                in_window = tactical_attack.can_interrupt_now
                color = (74, 236, 255) if in_window else (255, 166, 70)
                pygame.draw.rect(SCREEN, (17, 26, 34), tr, border_radius=max(1, int(2 * s)))
                pygame.draw.rect(SCREEN, color, tr, max(1, int(1 * s)),
                                 border_radius=max(1, int(2 * s)))
                ratio = min(1.0, tactical_attack.elapsed / max(.001, tactical_attack.release_at))
                pygame.draw.rect(SCREEN, color,
                                 (tr.x + 1, tr.y + 1, max(1, int((tr.w - 2) * ratio)),
                                  max(1, tr.h - 2)))
            if enemy.is_boss or not self.idle_mode:
                if getattr(combat, "manual_target", None) is enemy and getattr(combat, "manual_module", None) is None:
                    pygame.draw.circle(SCREEN, (255, 216, 92), (int(ex), int(ey)),
                                       max(18, int((pve_sys.BOSS_HIT_R.get(enemy.enemy_type, 30)
                                                    if enemy.is_boss else 26) * s)) + max(3, int(5 * s)),
                                       max(2, int(2 * s)))
                for module in getattr(enemy, "boss_modules", []):
                    spire_module = (enemy.enemy_type == "spire_walker"
                                    and module.component_id.startswith("spire_generator_"))
                    if (module.destroyed or not module.attackable) and not spire_module:
                        continue
                    mx, my = module.world_position(enemy, ship_x)
                    mpx, mpy = T(mx, my)
                    mr = max(8, int(module.radius * s))
                    color = (255, 218, 90) if getattr(combat, "manual_module", None) is module else (70, 235, 255)
                    if spire_module and module.destroyed:
                        pygame.draw.circle(SCREEN, (104, 119, 130),
                                           (int(mpx), int(mpy)), mr, max(2, int(2 * s)))
                        pygame.draw.line(SCREEN, (116, 87, 80),
                                         (int(mpx - mr * .55), int(mpy - mr * .55)),
                                         (int(mpx + mr * .55), int(mpy + mr * .55)),
                                         max(2, int(2 * s)))
                        pygame.draw.line(SCREEN, (116, 87, 80),
                                         (int(mpx + mr * .55), int(mpy - mr * .55)),
                                         (int(mpx - mr * .55), int(mpy + mr * .55)),
                                         max(2, int(2 * s)))
                    else:
                        pygame.draw.circle(SCREEN, color, (int(mpx), int(mpy)), mr,
                                           max(2, int(2 * s)))
                        pygame.draw.circle(SCREEN, (192, 250, 255),
                                           (int(mpx), int(mpy)), max(3, mr // 3))
                        pygame.draw.line(SCREEN, color, (int(mpx - mr), int(mpy + mr + 2)),
                            (int(mpx - mr + 2 * mr * module.hp / max(1, module.max_hp)),
                             int(mpy + mr + 2)), max(2, int(2 * s)))
                    if spire_module:
                        index = "1" if module.component_id.endswith("left") else "2"
                        mark = f"G{index}{' ×' if module.destroyed else ''}"
                        text(SCREEN, mark, F(max(8, fs(9))), color,
                             (mpx, mpy - mr - max(2, int(3 * s))), anchor="midbottom")
            # PAKET 8.3: ENT-Ueberladung - der HP-Balken steht nicht mehr
            # permanent ueber JEDEM Gegner (Dauer-Unruhe), sondern nur noch
            # bei beschädigten Gegnern, und dann schmaler/dezenter.
            # PAKET 8.8a: Bosse gar nicht - sie haben den grossen
            # Namensbalken oben, der Mini-Balken klebt sonst in der Grafik.
            if enemy.hp < enemy.max_hp and not enemy.is_boss:
                bw, bh = 34 * s, 3 * s
                bar = pygame.Rect(int(ex - bw / 2), int(ey - 32 * s),
                                  max(2, int(bw)), max(2, int(bh)))
                pygame.draw.rect(SCREEN, (24, 26, 30), bar,
                                 border_radius=max(1, int(bh / 2)))
                pygame.draw.rect(SCREEN, GREEN,
                                 (bar.x, bar.y,
                                  max(0, int(bar.w * enemy.hp / max(1, enemy.max_hp))),
                                  bar.h), border_radius=max(1, int(bh / 2)))

        # PAKET 8.8b: FLAMMEN-ATEM des Eisdrachen zeichnen (Telegraf /
        # Strahl). Nach der Gegner-Schleife, damit der Strahl aus dem
        # Maul zu brennen scheint.
        _db = getattr(combat, "boss_ref", None)
        if (_db is not None and _db.hp > 0
                and getattr(_db, "breath_phase", 0) > 0
                and _db.enemy_type == "dragon"):
            _draw_dragon_breath(SCREEN, _db, T, s, ship_x, ship_y, _now_ms)
        # PAKET 8.8c: Zusatz-Angriffe (GLUTBOMBEN / EISSPIESSE) rendern -
        # ebenfalls nach der Gegner-Schleife, ueber dem Hintergrund.
        v2_warning_layer = bool(getattr(combat, "arsenal_runtime", None))
        if not v2_warning_layer:
            _draw_boss_attacks(SCREEN, combat, T, s, _now_ms,
                               ship_x=ship_x, ship_y=ship_y)

        if getattr(combat, "emp_feedback_timer", 0.0) > 0.0 and combat.emp_feedback_pos:
            # Keep the pulse on the player ship so boss telegraph graphics
            # remain unobstructed; color communicates success versus miss.
            exs, eys = T(ship_x, ship_y)
            progress = 1.0 - combat.emp_feedback_timer / .65
            radius = max(4, int((12 + 46 * progress) * s))
            color = (90, 245, 255) if combat.emp_last_result == "interrupted" else (255, 115, 145)
            pygame.draw.circle(SCREEN, color, (int(exs), int(eys)), radius, max(2, int(3 * s)))
            pygame.draw.circle(SCREEN, color, (int(exs), int(eys)), max(2, int(radius * .58)), 1)

        target = (combat.manual_target if (getattr(combat, "manual_target", None) in combat.enemies
                                           and combat._in_player_range(combat.manual_target))
                  else (min(combat.enemies, key=lambda e: e.x) if combat.enemies else None))
        combat.weapon_flash_anchor = None
        for pose in poses:
            mount_id = pose["hardpoint"]["id"]
            anim = self._weapon_animations.get(mount_id)
            if (anim and anim[2:] == (pose["weapon_level"], pose["weapon_view"])
                    and self._weapon_animation_hulls.get(mount_id, hull_level) == hull_level):
                age, barrel, level, view = anim
                if modular_drawn and pose.get("modular_cannon"):
                    frame = modular_ships.gun_frame(hull_level, level, age)
                    delta = (modular_ships.gun_delta(hull_level, level, pose["art_scale"],
                             pose["rotation_deg"], barrel, frame) if frame is not None else None)
                else:
                    shot = player_weapon_art.fire_frame(level, view, barrel, age)
                    delta = (player_weapon_art.muzzle_delta(level, view, pose["art_scale"],
                             pose["rotation_deg"], barrel, shot[1]) if shot is not None else None)
                if delta is not None:
                    px, py = pose["mount_world"]
                    combat.weapon_flash_anchor = (px + delta[0], py + delta[1],
                                                  math.radians(pose["rotation_deg"]))
            if not modular_drawn:
                self._draw_player_cannon(SCREEN, pose["weapon_level"], pose["weapon_view"],
                    pose["hardpoint"], T(*pose["mount_world"]), pose["rotation_deg"],
                    self.fortress.target_width * s, firing=True, art_scale=pose["art_scale"] * s)

        # --- PAKET 7C: gezielte Upgrade-Optiken (NUR das jeweilige Modul
        # veraendert sichtbar etwas - keine automatische Gesamtaufwertung) ---
        rea_l = self.modules.get("reaktor").level
        if rea_l > 1:
            # Reaktor: pulsierender Energiekern im Schiffs-Zentrum
            k = 0.5 + 0.5 * math.sin(self.elapsed * 3.0 + 0.4)
            g = radial_glow_k(VIOLET, int(u(12) + rea_l * 2), 0.14 + 0.16 * k)
            SCREEN.blit(g, g.get_rect(center=(int(sx), int(sy))),
                        special_flags=pygame.BLEND_ADD)
        hul_l = self.modules.get("huelle").level
        if hul_l > 1:
            # Schiffshuelle: verstaerkte Platten (zwei helle Kiel-Linien)
            a = 80 + int(60 * (0.5 + 0.5 * math.sin(self.elapsed * 2.2)))
            pl1 = pygame.Surface((max(2, int(56 * s)), max(2, int(3 * s))), pygame.SRCALPHA)
            pl1.fill((150, 190, 235, a))
            SCREEN.blit(pl1, (int(sx - 30 * s), int(sy + 6 * s)))
            pl2 = pygame.Surface((max(2, int(40 * s)), max(2, int(2 * s))), pygame.SRCALPHA)
            pl2.fill((150, 190, 235, int(a * 0.7)))
            SCREEN.blit(pl2, (int(sx - 22 * s), int(sy + 12 * s)))
        rad_l = self.modules.get("radar").level
        if rad_l > 1:
            # Radar: rotierender Erfassungsstrahl um das Schiff
            ang = self.elapsed * 1.6
            rr = (52 + rad_l * 2.5) * s
            pygame.draw.arc(SCREEN, (168, 196, 232),
                            (int(sx - rr), int(sy - rr), int(rr * 2), int(rr * 2)),
                            ang, ang + 1.0, 1)
        # --- PAKET 7C: HANGAR-DROHNEN SICHTBAR (echte Einheiten um das
        # Schiff; reagieren auf Hangar-Stufe: Anzahl, Groesse, Ringe) ---
        hang_l = self.modules.get("hangar").level
        if hang_l > 1 or getattr(combat, "drone_runtime", None):
            for d in getattr(combat, "drones", []):
                if getattr(combat, "drone_runtime", None) and d.spawn_t <= 0:
                    continue
                dx, dy = T(d.x, d.y)
                sc = 0.55 + 0.45 * d.spawn_t        # gestaffelter Einflug
                _draw_drone_sprite(SCREEN, int(dx), int(dy), d.angle,
                                   scale=sc * s * 1.15, level=hang_l,
                                   role=getattr(d, "hangar_role", "hunter"))

        # Kampfeffekte: Projektiloptik, Spuren, Treffer, Explosionen, Muzzle
        # PAKET A3: Wirft combat_fx einen Fehler, schaltet der Schutzschalter
        # dauerhaft auf den eingebauten Notfall-Renderer um und zeichnet
        # sofort - Schuesse/Partikel bleiben sichtbar, kein stummer Defekt.
        try:
            self.fx.draw(SCREEN, combat, T, s, self.elapsed)
        except Exception:
            self._fx_broken("draw")
            self.fx.draw(SCREEN, combat, T, s, self.elapsed)
        if not self.idle_mode:
            self._draw_research_world(combat, T, s)
        for shot in getattr(combat, "projectiles", ()):
            role = getattr(shot, "hangar_role", "hunter")
            if role in ("bomber", "siege", "jammer"):
                px, py = T(shot.x, shot.y)
                color = {"bomber": (255, 166, 70), "siege": (255, 83, 91),
                         "jammer": (195, 115, 255)}[role]
                pygame.draw.circle(SCREEN, color, (int(px), int(py)), max(2, int(4*s)), 1)
        hr = getattr(combat, "interior_hangar", None)
        if hr:
            for kind, pos, started, duration in hr.effects:
                px, py = T(*pos)
                progress = max(0., min(1., (hr.clock-started)/duration))
                radius = (hangar.SPLASH_RADIUS if kind == "splash" else 24.) * s * (.35 + .65*progress)
                color = ((255, 166, 70) if kind == "splash" else
                         (195, 115, 255) if kind == "jam" else (107, 255, 162))
                pygame.draw.circle(SCREEN, color, (int(px), int(py)), max(2, int(radius)), max(1, int(2*s)))
        if hr and hr.barrier_hp > 0:
            sx, sy = T(ship_x, ship_y)
            pygame.draw.ellipse(SCREEN, (73, 226, 255),
                (int(sx-43*s), int(sy-27*s), max(2, int(86*s)), max(2, int(54*s))), 2)
        if v2_warning_layer:
            # Keep authored enemy warnings above the optional player effects.
            _draw_boss_attacks(SCREEN, combat, T, s, _now_ms,
                               ship_x=ship_x, ship_y=ship_y)
        # PAKET 8.3: Einschlags-Explosion am Schiff (Ringe, Funken, Flash)
        self.damage_fx.draw_world(SCREEN, T, self.elapsed)
        # PAKET 8.7: Feuer/Rauch/Funken am angeschlagenen Schiff (< 50 % HP)
        self.burn_fx.draw(SCREEN, T, s, self.elapsed)

        # -------------------------------------------------------------
        # PAKET 8.8: Boss-HUD - Lebensbalken oben mittig + Einzugs-Banner
        # -------------------------------------------------------------
        if not self.idle_mode:
            boss = getattr(combat, "boss_ref", None)
            if boss is not None and (boss.hp > 0 or pve_sys.phase_locked(boss)):
                # The player HP bar is drawn by draw_playing. Keep the boss
                # label and bar in screen space below it to avoid overlap at
                # larger scales and preserve room for attack telegraphs.
                bx = ui_kit.W // 2
                name_y = margin() + u(26)
                fnt = F(max(11, fs(14)))
                text(SCREEN, boss.name, fnt, (238, 243, 250),
                     (bx, name_y), anchor="midtop")
                bw = int(min(u(430), ui_kit.W * 0.55))
                bh = max(6, u(9))
                rad = max(1, bh // 2)
                bar_y = name_y + fnt.get_height() + u(3)
                bar = pygame.Rect(int(bx - bw / 2), int(bar_y), bw, bh)
                pygame.draw.rect(SCREEN, (14, 17, 24), bar, border_radius=rad)
                fill_w = int(bw * max(0.0, min(1.0, boss.hp / max(1.0, boss.max_hp))))
                if fill_w > 0:
                    pygame.draw.rect(SCREEN, boss.boss_col,
                                     (bar.x, bar.y, fill_w, bar.h),
                                     border_radius=rad)
                pygame.draw.rect(SCREEN, (205, 220, 240), bar, 1,
                                 border_radius=rad)
                special = getattr(boss, "dreadmaw_state", None)
                if special and special.action == "absorb":
                    fraction = special.energy_fraction(boss.max_hp)
                    energy_bar = pygame.Rect(bar.x, bar.bottom + u(3), bar.w, max(4, u(5)))
                    pygame.draw.rect(SCREEN, (24, 39, 20), energy_bar)
                    pygame.draw.rect(SCREEN, (163, 226, 65),
                                     (energy_bar.x, energy_bar.y,
                                      int(energy_bar.w * fraction), energy_bar.h))
                    text(SCREEN, f"ABSORPTION · {fraction:.0%}", F(max(9, fs(10))),
                         (187, 241, 95), (energy_bar.centerx, energy_bar.bottom + u(2)),
                         anchor="midtop")
                text(SCREEN, "BOSS", F(max(9, fs(10))), boss.boss_col,
                     (bar.x - max(6, int(u(7))), bar.y + bar.h // 2),
                     anchor="midright")
                if pve_sys.phase_config(boss):
                    phase_label = f"PHASE {boss.boss_phase}"
                    if boss.boss_phase_state == "transforming":
                        phase_label += " · TRANSFORMATION"
                    elif boss.boss_phase_state == "dying":
                        phase_label += " · BESIEGT"
                    text(SCREEN, phase_label, F(max(9, fs(10))), (220, 235, 250),
                         (bar.right + max(6, int(u(7))), bar.centery), anchor="midleft")
                if boss.enemy_type == "spire_walker":
                    generators = pve_sys.spire_generator_count(boss)
                    power = pve_sys.spire_weapon_damage_multiplier(boss)
                    if generators == 2:
                        power_text = "Hauptwaffe 100 %"
                    elif generators == 1:
                        power_text = "Hauptwaffe 60 %"
                    else:
                        power_text = "Hauptwaffe deaktiviert · Körper verwundbarer"
                    attack = getattr(boss, "active_attack", None)
                    emp_window = bool(attack and attack.can_interrupt_now)
                    state_text = {
                        "charging": ("LADUNG · EMP-FENSTER OFFEN" if emp_window
                                     else "HAUPTWAFFE LÄDT"),
                        "firing": "ENERGIESTRAHL",
                        "stomp_telegraph": "MECHANISCHER STOSS · Ausweichzone",
                        "recovery": "ERHOLUNG",
                    }.get(getattr(boss, "spire_state", "rest"), "Systeme stabil")
                    modules = getattr(boss, "boss_modules", [])
                    gen_hp = "  ".join(
                        f"G{i + 1} {'×' if m.destroyed else f'{m.hp:.0f}/{m.max_hp:.0f}'}"
                        for i, m in enumerate(m for m in modules
                            if m.component_id.startswith("spire_generator_")))
                    hud_color = (113, 226, 242) if generators else (255, 190, 132)
                    text(SCREEN, f"{gen_hp}   ·   {power_text}", F(max(8, fs(10))),
                         hud_color,
                         (bx, bar.bottom + max(3, u(4))), anchor="midtop")
                    text(SCREEN, state_text, F(max(8, fs(9))), hud_color,
                         (bx, bar.bottom + max(14, u(16))), anchor="midtop")
            bbt = getattr(combat, "boss_banner_t", 0.0)
            if bbt > 0:
                fade = max(0.0, min(1.0, bbt / 0.6))
                bx, by = T(WORLD_W * 0.5, WORLD_H * 0.40)
                col = boss.boss_col if boss is not None else AMBER
                fnt = F(max(20, fs(32)))
                img = fnt.render(getattr(combat, "boss_name", "BOSS"),
                                 True, (12, 14, 18))
                img.set_alpha(int(210 * fade))
                SCREEN.blit(img, img.get_rect(center=(int(bx) + 2, int(by) + 2)))
                img = fnt.render(getattr(combat, "boss_name", "BOSS"),
                                 True, col)
                img.set_alpha(int(255 * fade))
                SCREEN.blit(img, img.get_rect(center=(int(bx), int(by))))
                sfnt = F(max(11, fs(14)))
                sub = sfnt.render("BOSSGEFECHT", True, (235, 240, 248))
                sub.set_alpha(int(235 * fade))
                SCREEN.blit(sub, sub.get_rect(center=(int(bx), int(by) + int(fs(26)))))

        for dn in getattr(combat, "damage_numbers", []):
            alpha = max(0, min(255, int(255 * dn.life / max(0.001, dn.max_life))))
            dx, dy = T(dn.x, dn.y)
            ui_kit.damage_text(SCREEN, dn.value, (20 if dn.big else 14) * s,
                               dn.color, (int(dx), int(dy)), alpha)

    def draw_test_arena(self):
        if not self.test_arena:
            self.state = self.SETTINGS
            return
        buttons = self.test_arena.draw(SCREEN, self)
        self._ui = {key: Btn(key, rect) for key, rect in buttons.items()}

    def _test_arena_draw_world(self, combat, viewport):
        old_clip = SCREEN.get_clip()
        old_idle = self.idle_mode
        SCREEN.set_clip(viewport)
        self.idle_mode = False
        try:
            s = min((viewport.w - u(16)) / WORLD_W,
                    (viewport.h - u(16)) / WORLD_H)
            ox = viewport.x + (viewport.w - WORLD_W * s) / 2
            oy = viewport.y + (viewport.h - WORLD_H * s) / 2
            self._draw_world(combat, s, ox, oy)
            rs, rx, ry = combat_render_view(s, ox, oy)
            self.test_arena.debug_draw(
                SCREEN, lambda x, y: (int(rx + x * rs), int(ry + y * rs)))
        finally:
            self.idle_mode = old_idle
            SCREEN.set_clip(old_clip)

    def _test_arena_load_animation(self, enemy_id, state):
        if (self.test_arena and self.test_arena.selected_kind == "normal"
                and enemy_id in normal_art.PROFILES):
            aliases = {"anticipation": ("attack", 0, 4), "impact": ("attack", 7, 10),
                       "recovery": ("attack", 10, 16)}
            clip, first, last = aliases.get(state, (state, 0, None))
            if clip not in ("idle", "move", "attack", "hurt", "death"):
                return (), "Keine zugeordnete Animation", ANIM_FPS
            frames = normal_art.clip(enemy_id, clip)[first:last]
            source = os.path.join("new_normal_enemy_assets", "enemy_" + enemy_id,
                                  normal_art.FILES.get(clip, clip) + ".png")
            fps = (16. / normal_art.PROFILES[enemy_id].duration if clip == "attack"
                   else 16. if clip == "move" else 8.)
            return frames, source, fps
        record = combat_test_arena.ASSET_REGISTRY.get(enemy_id, {})
        source = (record.get("animation_states", {}).get(state, {}).get("source")
                  or record.get("animation_states", {}).get(state, {}).get("fallback")
                  or "Nicht integriert")
        fps = ANIM_FPS
        boss_like = bool(self.test_arena and self.test_arena.selected_kind in ("boss", "phase"))
        frames = []
        if state in ("skill1", "skill2") and boss_like:
            data = boss_v3_art.manifest(enemy_id)
            actions = data["planned_actions"].get("1", []) if data else []
            index = 0 if state == "skill1" else 1
            if len(actions) > index:
                key = "phase1/" + actions[index]["key"]
                frames = boss_v3_art.body_frames(enemy_id, key, BOSS_VISIBLE_W.get(
                    enemy_id, ENEMY_IMG_W.get(enemy_id, 70)))
                if frames:
                    return frames, os.path.join("boss_battle_spritesheets", "bosses_V3", enemy_id,
                        data["clips"][key]["sheet"]), 6.
            frames = _load_boss_art_frames(enemy_id, state)
        elif boss_like:
            test_enemy = pve_sys.Enemy(
                name=enemy_id.upper(), hp=100.0, max_hp=100.0, damage=1,
                speed=0.0, reward=0, enemy_type=enemy_id, is_boss=True)
            test_enemy.visual_type = enemy_id
            test_enemy.boss_anim_state = "idle" if state == "phase2" else state
            test_enemy.enraged = state == "phase2"
            if state == "phase2_transform" and not pve_sys.phase_config(test_enemy) and boss_v3_art.has_boss(enemy_id):
                test_enemy.boss_phase_state = "transforming"
                test_enemy.boss_phase_duration = test_enemy.boss_phase_timer = 1.
            if pve_sys.phase_config(test_enemy):
                if state == "phase2":
                    test_enemy.boss_phase = 2
                    test_enemy.visual_type = (pve_sys.phase_config(test_enemy).phase2_visual
                                              or enemy_id)
                elif state == "phase2_transform":
                    test_enemy.boss_phase_state = "transforming"
                    test_enemy.boss_phase_duration = (
                        pve_sys.phase_config(test_enemy).transform_seconds
                        or phase_transition_duration(test_enemy.enemy_type) or 1.0)
                    test_enemy.boss_phase_timer = test_enemy.boss_phase_duration
            if state == "attack":
                attacks = pve_sys.BOSS_ATTACKS.get(enemy_id, ())
                if attacks:
                    index = int(getattr(self.test_arena,
                                        "boss_attack_index", 0)) % len(attacks)
                    test_enemy.boss_attack_key = attacks[index]["name"]
            if state in ("anticipation", "attack", "impact", "recovery"):
                profiles = pve_sys.authored_bosses.sequences_for(test_enemy)
                if profiles:
                    index = int(getattr(self.test_arena, "boss_attack_index", 0)) % len(profiles)
                    action = profiles[index]
                    test_enemy.boss_sequence_key = action.key
                    frame = {"anticipation": action.first,
                             "attack": action.active_start,
                             "impact": action.active_end - 1,
                             "recovery": action.active_end}[state]
                    test_enemy.boss_sequence_elapsed = (frame - action.first) / action.fps
            requested_state = ("phase2_idle" if state == "phase2" else state)
            clip = resolve_clip(enemy_id, requested_state,
                                getattr(test_enemy, "boss_attack_key", ""))
            if clip:
                config, spec, _resolved_name = clip
                source_path = os.path.join("new_enemy_asstes",
                                           config["folder"], spec.file)
                source = source_path
                issue = _new_enemy_animation_issues.get(
                    (enemy_id, spec.file))
                if issue:
                    source += f" (Fallback: {issue})"
            if state in ("anticipation", "attack", "impact", "recovery"):
                test_enemy.boss_attack_phase = {
                    "anticipation": "telegraph", "attack": "fire",
                    "impact": "fire", "recovery": "recovery"}[state]
            if state in ("move", "walk", "run", "fly"):
                test_enemy.vx = -max(5., test_enemy.speed)
            elif state == "death":
                test_enemy.boss_phase_state = "dying"
                test_enemy.boss_phase_duration = test_enemy.boss_phase_timer = 1.
            elif state == "hurt":
                test_enemy.hurt_t = pve_sys.HURT_T_S
            _v3 = boss_v3_art.animation(test_enemy, BOSS_VISIBLE_W.get(enemy_id, ENEMY_IMG_W.get(enemy_id, 70)))
            if _v3:
                _resolved, frames, fps, _loop = _v3
                _clip = _resolved[len(boss_v3_art.PREFIX):]
                source = os.path.join("boss_battle_spritesheets", "bosses_V3", enemy_id,
                                      boss_v3_art.manifest(enemy_id)["clips"][_clip]["sheet"])
            else:
                _resolved, frames, fps, _loop = _boss_animation_frames(test_enemy, enemy_id)
            if state != "phase2":
                config = NEW_ENEMY_ANIMATIONS.get(enemy_id, {})
                resolved_spec = config.get("states", {}).get(_resolved)
                if resolved_spec:
                    source = os.path.join("new_enemy_asstes", config["folder"], resolved_spec.file)
        elif state in ("idle", "move", "attack", "hurt", "death"):
            frames = load_enemy_anim(enemy_id, state)
            fps = _enemy_anim_fps(enemy_id, state)
        if not frames and state == "idle":
            static = load_enemy_image(enemy_id)
            if static is not None:
                frames = [static]
                source = f"Statischer Fallback: {source}"
        return frames, source, fps

    def _draw_debug(self):
        s, ox, oy, aw, ah = self._view()
        s, ox, oy = combat_render_view(s, ox, oy)
        cx, cy = ox + (self.fortress.x + 0) * s, oy + self.fortress.y * s
        ship_x, ship_y = self.movement.get_position(self.fortress.x, self.fortress.y)
        cx, cy = ox + ship_x * s, oy + ship_y * s
        pygame.draw.line(SCREEN, RED, (cx - 20, cy), (cx + 20, cy), 2)
        pygame.draw.line(SCREEN, RED, (cx, cy - 20), (cx, cy + 20), 2)
        tx, ty = ox + (ship_x + self.debug_cannon_offset[0]) * s, oy + (ship_y + self.debug_cannon_offset[1]) * s
        pygame.draw.circle(SCREEN, GREEN, (int(tx), int(ty)), 20, 1)
        text(SCREEN, "DEBUG: TAB = Ziel · Pfeile = justieren", F(9), RED,
             (ui_kit.W // 2, ui_kit.H - btn_h() - margin() - u(26)), "midtop")

    def _video_overlay(self, frames, timer, speed=1.0):
        """Zeichnet das aktuelle Videoframe; True, wenn beendet.
        PAKET 8.8b: Frame wird auf "cover" skaliert (füllt den Screen
        immer ganz) - eingebrannte UI-Elemente der Animation liegen dann
        garantiert am Screen-Rand und werden vom End-Vorhang verdeckt."""
        W, H = ui_kit.W, ui_kit.H
        if not frames:
            return True
        full = _sequence_duration(frames)
        idx = _sequence_index(frames, timer)
        frame = self._video_frame(frames, idx)
        SCREEN.fill((0, 0, 0))
        fw, fh = frame.get_size()
        if fw < W or fh < H:                     # cover-fit (8.8b)
            k = max(W / fw, H / fh)
            frame = pygame.transform.scale(frame, (int(fw * k) + 1,
                                                   int(fh * k) + 1))
        SCREEN.blit(frame, ((W - frame.get_width()) // 2,
                            (H - frame.get_height()) // 2))
        return timer >= full

    def draw_defeat(self):
        """Defeat-Video mit unsichtbaren Aktions-Hitboxen; keine Buttons zeichnen."""
        self._ui = self._layout_defeat()
        full = _sequence_duration(self.defeat_frames) if self.defeat_frames else 0.0

        if self.defeat_frames:
            self._video_overlay(self.defeat_frames,
                                min(self.defeat_timer, full))
        else:
            SCREEN.fill((5, 7, 18))

    def draw_stage_clear(self):
        """AUFTRAG 20 (PUNKT 3): Sieg-Screen mit ETAPPEN-UEBERSICHT -
        Sektor/Stufe eindeutig identifiziert, Belohnung (Credits, XP,
        Levelaufstieg) sichtbar, und die Folgetage DIREKT startbar
        (NÄCHSTE STUFE / NÄCHSTE KAMPAGNE) ohne Rückkehr zur Karte;
        "ZUR KARTE" bleibt daneben erreichbar. Der Spielstand wurde
        bereits in complete_stage gesichert."""
        W, H = ui_kit.W, ui_kit.H
        self._ui = self._layout_clear()
        if self.victory_frames:
            ended = self._video_overlay(self.victory_frames, self.victory_timer)
            if not ended:
                self._draw_skip_hint()
                return
            overlay(SCREEN, 90)
        else:
            overlay(SCREEN, 150)
        sector = self.selected_sector if self.selected_sector > 0 \
            else self.pve.campaign_id
        sdata = SECTOR_DATA.get(sector, {"name": "UNBEKANNT"})
        neon_text(SCREEN, "STUFE GESCHAFFT!", F(24), GREEN, (W // 2, int(H * 0.44)), "midtop", 2)
        neon_text(SCREEN, f"SEKTOR {sector} · {sdata['name']}  ·  STUFE {self.pve.stage_id}",
                  F(12), CYAN, (W // 2, int(H * 0.44) + u(22)), "midtop", 1)
        neon_text(SCREEN, f"+{self.last_stage_reward:,} CREDITS", F(15), WHITE,
                  (W // 2, int(H * 0.44) + u(44)), "midtop", 1)
        # PAKET 8: Spieler-XP fuer die Mission + Levelaufstiege anzeigen
        if self.last_xp_gain > 0:
            col = CYAN if self.last_levelups <= 0 else GREEN
            msg = f"+{self.last_xp_gain} XP  ·  SPIELER LVL {self.rpg.level}"
            if self.last_levelups > 0:
                cores = self.last_levelups * rpg_config.LEVEL_REWARD_CORES
                msg = (f"+{self.last_xp_gain} XP  ·  LEVELAUFSTIEG: LVL "
                       f"{self.rpg.level}  ·  +{cores} CORES")
            neon_text(SCREEN, msg, F(13), col,
                      (W // 2, int(H * 0.44) + u(70)), "midtop", 1)
        for bid, b in self._ui.items():
            draw_compact_btn(SCREEN, b, pressed=self._pressed(bid))

    def draw_victory(self):
        """AUFTRAG 6: Endscreen nach der LETZTEN Kampagne (Sektor
        rpg_config.CAMPAIGN_COUNT, Stufe 15).
        Nutzt dasselbe Victory-Video + die gleichen Buttons wie STAGE_CLEAR,
        zeigt aber das Kampagnen-Finale und den freigeschalteten NG+-Grad.
        ZUR KARTE fuehrt zurueck zur Karte - der naechste Einsatz laeuft
        mit skalierten Gegnern (rpg_config.NG_*)."""
        W, H = ui_kit.W, ui_kit.H
        self._ui = self._layout_clear()
        if self.victory_frames:
            ended = self._video_overlay(self.victory_frames, self.victory_timer)
            if not ended:
                self._draw_skip_hint()
                return
            overlay(SCREEN, 110)
        else:
            overlay(SCREEN, 170)
        gold = (255, 190, 76)
        neon_text(SCREEN, f"KAMPAGNE {rpg_config.CAMPAIGN_COUNT} ABGESCHLOSSEN!", F(23), gold,
                  (W // 2, int(H * 0.36)), "midtop", 2)
        ng = int(getattr(self.modules, "ng_plus", 0))
        neon_text(SCREEN, f"DIE GALAXIE IST BEFREIT  ·  NEW GAME+ {ng} AKTIV",
                  F(15), WHITE, (W // 2, int(H * 0.36) + u(46)), "midtop", 1)
        neon_text(SCREEN, "Gegner und Bosse sind staerker - Beute und Cores "
                          "sind es auch.",
                  F(11), CYAN, (W // 2, int(H * 0.36) + u(80)), "midtop", 1)
        if self.last_xp_gain > 0:
            msg = f"+{self.last_xp_gain} XP  ·  SPIELER LVL {self.rpg.level}"
            neon_text(SCREEN, msg, F(13), CYAN,
                      (W // 2, int(H * 0.36) + u(106)), "midtop", 1)
        for bid, b in self._ui.items():
            draw_compact_btn(SCREEN, b, pressed=self._pressed(bid))

    # ================= PAKET 8: RPG-SCREENS =================

    @staticmethod
    def _reward_text(rw):
        """Kompakte Belohnungs-Anzeige aus einem Reward-Dict."""
        parts = []
        if rw.get("xp"):
            parts.append(f"+{rw['xp']} XP")
        if rw.get("credits"):
            parts.append(f"+{rw['credits']:,} Cr")
        if rw.get("quantum"):
            parts.append(f"+{rw['quantum']} {rpg_config.QUANTUM_NAME}")
        if rw.get("cores"):
            parts.append(f"+{rw['cores']} CORES")
        return "  ".join(parts)

    def _apply_rewards(self, rw, source=""):
        """Belohnungen gutschreiben (XP/QUANTUM -> rpg, Credits/Cores ->
        modules) und als Nachricht zusammenfassen. Einzige Gutschreib-
        stelle - damit bleiben alle Werte ueberall gleich."""
        if not rw:
            return
        parts = []
        if rw.get("xp"):
            ups, gained = self.rpg.add_xp(rw["xp"])
            if hasattr(self, "milestones"):
                self.milestones.set_level(self.rpg.level)
            parts.append(f"+{gained} XP")
            if ups:
                parts.append(f"LEVEL {self.rpg.level}!")
                cores = self._award_level_cores(ups)
                parts.append(f"LEVELBONUS +{cores} CORES")
                if hasattr(self, "_sync_modules_to_combat") and hasattr(self, "pve"):
                    self._sync_modules_to_combat()
        if rw.get("credits"):
            self.modules.credits += int(rw["credits"])
            parts.append(f"+{rw['credits']:,} Cr")
        if rw.get("quantum"):
            self.rpg.add_quantum(rw["quantum"])
            parts.append(f"+{rw['quantum']} {rpg_config.QUANTUM_NAME}")
        if rw.get("cores"):
            self.modules.data_cores += int(rw["cores"])
            parts.append(f"+{rw['cores']} CORES")
        self._save_modules()
        self.show_message((source + ": " if source else "") + "  ".join(parts))

    def _draw_rpg_chips(self, y, extra=None):
        """PAKET 8: zentrale Ressourcen-Anzeige - Level (mit XP-Balken),
        CREDITS, DATA CORES, QUANTUM (+ optionaler Extra-Chip)."""
        W = ui_kit.W
        f = F(9)
        lvl_stats = self.rpg.stat_bonuses()
        lvl_label = (f"LVL {self.rpg.level} · D+"
                     f"{int(round(lvl_stats['dmg_pct'] * 100))}% H+"
                     f"{int(round(lvl_stats['hp_pct'] * 100))}%")
        chips = [(lvl_label, CYAN, self.rpg.xp_ratio()),
                 (f"CREDITS {self.credits_display():,}", GREEN, None),
                 (f"DATA CORES {self.modules.data_cores}", AMBER, None),
                 (f"{rpg_config.QUANTUM_NAME} {self.rpg.quantum}", VIOLET, None)]
        if extra:
            chips.append((extra[0], extra[1], None))
        widths = [f.size(c)[0] + u(18) for c, _col, _r in chips]
        total = sum(widths) + u(6) * (len(chips) - 1)
        if total > W - u(12):      # sehr schmale Screens: Extra-Chip weglassen
            chips = chips[:4]
            widths = widths[:4]
            total = sum(widths) + u(6) * 3
        x = (W - total) // 2
        for (c, col, ratio), wch in zip(chips, widths):
            crect = pygame.Rect(x, y, wch, u(20))
            glass_panel(SCREEN, crect, accent=col, radius=u(5), alpha=160, width=1)
            text(SCREEN, c, f, WHITE, (crect.centerx, crect.centery - u(2)), "center")
            if ratio is not None:
                br = crect.inflate(-u(8), 0)
                br.y = crect.bottom - u(4)
                br.height = u(2)
                pygame.draw.rect(SCREEN, DIM, br, border_radius=1)
                fill = pygame.Rect(br.x, br.y, int(br.w * max(0.0, min(1.0, ratio))), br.height)
                if fill.w > 0:
                    pygame.draw.rect(SCREEN, col, fill, border_radius=1)
            x += wch + u(6)

    # ---------------- PAKET 8: QUESTS (DAILY / WEEKLY) ----------------
    def _layout_quests(self):
        W, H = ui_kit.W, ui_kit.H
        m = margin()
        ui = {}
        isz = icon_touch()
        ui["q_back"] = Btn("q_back", pygame.Rect(m, m, isz, isz), icon="back", accent=CYAN)
        ui["snd_q"] = Btn("snd_q", pygame.Rect(W - m - isz, m, isz, isz),
                          icon=("sound_off" if SFX.muted else "sound_on"), accent=MUTED)
        tabw = min(u(260), W - 2 * m - 2 * isz - u(20))
        taby = m + (isz - u(30)) // 2
        ui["q_tab_d"] = Btn("q_tab_d", pygame.Rect((W - tabw) // 2, taby, tabw // 2, u(30)),
                            "DAILY", "", CYAN)
        ui["q_tab_w"] = Btn("q_tab_w", pygame.Rect((W - tabw) // 2 + tabw // 2, taby,
                                                   tabw - tabw // 2, u(30)),
                            "WEEKLY", "", VIOLET)
        scope_key = "daily" if self.state == self.QUESTS_DAILY else "weekly"
        accent = CYAN if scope_key == "daily" else VIOLET   # 8.7: fuer qcard
        defs = self.quests.active_defs(scope_key)
        y = u(104)
        gap = u(5)
        banner_h = u(52)
        bonus_y = H - m - banner_h
        card_area_bottom = bonus_y - u(6)
        card_gaps = max(0, len(defs) - 1) * gap
        available_h = max(1, card_area_bottom - y - card_gaps)
        ch = max(u(58), min(u(76), available_h // max(1, len(defs))))
        cards = []
        for q in defs:
            rect = pygame.Rect(m, y, W - 2 * m, ch)
            cards.append((q["id"], rect))
            # PAKET 8: Abhol-Button je Quest (rechts in der Karte,
            # PAKET 8.7: daumenfreundlich vergroessert)
            ui["q_claim_" + q["id"]] = Btn("q_claim_" + q["id"],
                                           pygame.Rect(rect.right - u(126) - u(10),
                                                       rect.centery - u(19), u(126), u(38)),
                                           "ABHOLEN", "", GREEN, enabled=False)
            # PAKET 8.7: GANZE Karte als Touch-Ziel (muss NACH dem Claim-
            # Button in der Reihenfolge stehen - first_hit gewinnt sonst)
            ui["qcard_" + q["id"]] = Btn("qcard_" + q["id"], rect,
                                         "", "", accent, enabled=False)
            y += ch + gap
        # Abschlussbonus-Banner + Abhol-Button
        ui["q_bonus"] = Btn("q_bonus", pygame.Rect(m, bonus_y, W - 2 * m, banner_h),
                            "", "", AMBER)
        ui["q_bonus_go"] = Btn("q_bonus_go",
                               pygame.Rect(m + W - 2 * m - u(126) - u(10), bonus_y + u(6),
                                           u(126), u(38)),
                               "ABHOLEN", "", AMBER, enabled=False)
        self._quest_cards = cards
        return ui

    def _layout_milestones(self):
        W, H = ui_kit.W, ui_kit.H
        m, isz = margin(), icon_touch()
        ui = {
            "ms_back": Btn("ms_back", pygame.Rect(m, m, isz, isz),
                           icon="back", accent=CYAN),
            "snd_ms": Btn("snd_ms", pygame.Rect(W - m - isz, m, isz, isz),
                          icon=("sound_off" if SFX.muted else "sound_on"), accent=MUTED),
        }
        viewport = self._milestone_viewport()
        cols = 4 if W > H else 2
        gap_x, gap_y = u(10), u(15)
        # Reserve a separate row for each piece of card information so the
        # reward and progress bar never collide at compact resolutions.
        card_h = max(u(80), min(u(88), int(viewport.h * 0.20)))
        cw = max(u(105), (viewport.w - gap_x * (cols - 1)) // cols)
        rows = (len(milestone_system.MILESTONES) + cols - 1) // cols
        content_h = rows * card_h + max(0, rows - 1) * gap_y
        self._milestone_content_h = max(0, content_h)
        self._milestone_scroll = self._clamp_milestone_scroll(self._milestone_scroll)
        self._milestone_nodes = []
        for i, item in enumerate(milestone_system.MILESTONES):
            row, col = divmod(i, cols)
            if row % 2:
                col = cols - 1 - col
            x = viewport.x + col * (cw + gap_x)
            y = viewport.y + row * (card_h + gap_y) - self._milestone_scroll
            rect = pygame.Rect(x, y, cw, card_h)
            self._milestone_nodes.append(rect)
            if rect.colliderect(viewport):
                ui["ms_claim_" + item["id"]] = Btn(
                    "ms_claim_" + item["id"], rect, "", "", AMBER, enabled=False)
        return ui

    def _milestone_viewport(self):
        return pygame.Rect(margin(), u(106),
                           ui_kit.W - 2 * margin(), max(1, ui_kit.H - u(118)))

    def _clamp_milestone_scroll(self, value):
        viewport = self._milestone_viewport()
        content_h = getattr(self, "_milestone_content_h", 0)
        return max(0, min(max(0, content_h - viewport.h), int(value)))

    def draw_milestones(self):
        W, H = ui_kit.W, ui_kit.H
        self._ui = self._layout_milestones()
        band = pygame.Surface((W, u(100)), pygame.SRCALPHA)
        band.fill((4, 9, 18, 205))
        SCREEN.blit(band, (0, 0))
        ui_kit.heading_text(SCREEN, "MEILENSTEINE", 14, AMBER,
                            (margin() + icon_touch() + u(12), margin() + icon_touch() // 2),
                            "midleft", int(W * .32))
        self._draw_rpg_chips(u(64))
        ready_count = self.milestones.claimable_count()
        text(SCREEN, (f"{ready_count} BELONUNG{'EN' if ready_count != 1 else ''} BEREIT"
                      if ready_count else "DAUERHAFTE ZIELE · EINMALIGE BELOHNUNGEN"),
             F(9), GREEN if ready_count else MUTED, (W // 2, u(91)), "center")
        viewport = self._milestone_viewport()
        SCREEN.set_clip(viewport)
        nodes = getattr(self, "_milestone_nodes", [])
        for a, b in zip(nodes, nodes[1:]):
            if a.centery == b.centery:
                start = (a.right if a.centerx < b.centerx else a.left, a.centery)
                end = (b.left if a.centerx < b.centerx else b.right, b.centery)
            else:
                start = (a.centerx, a.bottom if a.centery < b.centery else a.top)
                end = (b.centerx, b.top if a.centery < b.centery else b.bottom)
            pygame.draw.line(SCREEN, (63, 101, 133), start, end, max(1, u(2)))
            pygame.draw.circle(SCREEN, (116, 161, 197), start, u(3))
            pygame.draw.circle(SCREEN, (116, 161, 197), end, u(3))
        for item in milestone_system.MILESTONES:
            btn = self._ui.get("ms_claim_" + item["id"])
            if btn is None:
                continue
            claimed = self.milestones.is_claimed(item["id"])
            progress = self.milestones.progress_of(item)
            complete = progress >= item["goal"]
            ready = complete and not claimed
            btn.enabled = ready
            accent = GREEN if claimed else (AMBER if ready else CYAN)
            # Faceted constellation node, visually distinct by claim state.
            glass_panel(SCREEN, btn.rect, accent=accent, radius=u(14),
                        alpha=228 if ready else (218 if claimed else 205), width=1)
            pygame.draw.circle(SCREEN, accent, (btn.rect.x + u(12), btn.rect.centery), u(4))
            state = "ERHALTEN" if claimed else ("ABHOLEN" if ready else
                                                  f"{progress}/{item['goal']}")
            state_font = fit_font(state, 7, max(u(34), btn.rect.w // 3))
            title_font = fit_font(item["name"], 9,
                                  max(u(28), btn.rect.w - u(18) - state_font.size(state)[0]))
            text(SCREEN, item["name"], title_font, accent,
                 (btn.rect.x + u(8), btn.rect.y + u(5)), "topleft")
            text(SCREEN, state, state_font, accent,
                 (btn.rect.right - u(8), btn.rect.y + u(6)), "topright")
            desc_font = fit_font(item["desc"], 8, btn.rect.w - u(22))
            text(SCREEN, item["desc"], desc_font, WHITE if complete else MUTED,
                 (btn.rect.x + u(8), btn.rect.y + u(28)), "topleft")
            reward = self._reward_text(item["rewards"])
            reward_font = fit_font(reward, 7, btn.rect.w - u(22))
            text(SCREEN, reward, reward_font, GREEN if ready or claimed else DIM,
                 (btn.rect.x + u(8), btn.rect.y + u(49)), "topleft")
            bar = pygame.Rect(btn.rect.x + u(8), btn.rect.bottom - u(8),
                              btn.rect.w - u(16), u(4))
            pygame.draw.rect(SCREEN, DIM, bar, border_radius=1)
            if progress:
                fill = pygame.Rect(bar.x, bar.y,
                                   int(bar.w * min(1.0, progress / item["goal"])), bar.h)
                pygame.draw.rect(SCREEN, accent, fill, border_radius=1)
        SCREEN.set_clip(None)
        if self._milestone_content_h > viewport.h:
            track = pygame.Rect(viewport.right - u(3), viewport.y, u(2), viewport.h)
            pygame.draw.rect(SCREEN, DIM, track, border_radius=u(1))
            thumb_h = max(u(24), int(track.h * viewport.h / self._milestone_content_h))
            travel = track.h - thumb_h
            denom = max(1, self._milestone_content_h - viewport.h)
            thumb_y = track.y + int(travel * self._milestone_scroll / denom)
            pygame.draw.rect(SCREEN, AMBER,
                             pygame.Rect(track.x, thumb_y, track.w, thumb_h),
                             border_radius=u(1))
        for bid in ("ms_back", "snd_ms"):
            draw_compact_icon_btn(SCREEN, self._ui[bid], pressed=self._pressed(bid))

    def draw_quests(self):
        W, H = ui_kit.W, ui_kit.H
        self.quests.refresh()
        self._ui = self._layout_quests()
        # Lesbarkeits-Band hinter der Kopfzeile (Backdrop-Logo abdunkeln)
        band = pygame.Surface((W, u(100)), pygame.SRCALPHA)
        band.fill((4, 9, 18, 205))
        SCREEN.blit(band, (0, 0))
        scope_key = "daily" if self.state == self.QUESTS_DAILY else "weekly"
        accent = CYAN if scope_key == "daily" else VIOLET
        title = "TAGESAUFGABEN" if scope_key == "daily" else "WOCHENAUFGABEN"
        # Titel links neben dem Zurueck-Button (Tabs sitzen zentriert)
        ui_kit.heading_text(SCREEN, title, 14, accent,
                            (margin() + icon_touch() + u(12), margin() + icon_touch() // 2),
                            "midleft", int(W * .34))
        self._draw_rpg_chips(u(64))
        # Tab-Umschalter (aktiv-Zustand je Bereich)
        for bid in ("q_tab_d", "q_tab_w"):
            b = self._ui[bid]
            b.active = (bid == "q_tab_d") == (scope_key == "daily")
            ui_kit.draw_mini_btn(SCREEN, b, pressed=self._pressed(bid))
        # Reset-Hinweis (lokale Systemzeit)
        now = datetime.datetime.now()
        if scope_key == "daily":
            nxt = (now + datetime.timedelta(days=1)).replace(hour=0, minute=0,
                                                             second=0, microsecond=0)
            left = int((nxt - now).total_seconds())
            info = f"RESET UM 00:00 LOKAL - IN {left // 3600}:{(left % 3600) // 60:02d} H"
        else:
            days = (7 - now.isoweekday()) % 7
            when = "HEUTE" if days == 0 else f"IN {days} TAGEN"
            info = f"RESET MONTAG 00:00 LOKAL ({when})"
        text(SCREEN, info, F(9), MUTED, (W // 2, u(94)), "center")
        # Quest-Karten
        for qid, rect in self._quest_cards:
            q = next((x for x in self.quests.active_defs(scope_key) if x["id"] == qid),
                     None)
            if q is None:
                continue
            prog = self.quests.progress_of(scope_key, qid)
            claimed = self.quests.is_claimed(scope_key, qid)
            complete = prog >= q["goal"]
            glass_panel(SCREEN, rect, accent=accent, radius=u(6),
                        alpha=150 if not claimed else 90, width=1)
            status = f"{prog}/{q['goal']}"
            reward = self._reward_text(q["rewards"])
            layout = _quest_card_layout(rect, q["name"], q["desc"],
                                        status, reward)
            text(SCREEN, q["name"], layout["title_font"],
                 MUTED if claimed else (accent if complete else WHITE),
                 layout["title_pos"], "topleft")
            text(SCREEN, q["desc"], layout["desc_font"],
                 DIM if claimed else WHITE, layout["desc_pos"], "topleft")
            # Progress occupies its own row; reward text has a separate row
            # below it. The status column is reserved before sizing the bar.
            br = layout["bar"]
            pygame.draw.rect(SCREEN, (14, 24, 38), br, border_radius=3)
            k = max(0.0, min(1.0, prog / float(q["goal"])))
            fill = pygame.Rect(br.x, br.y, int(br.w * k), br.height)
            if fill.w > 0:
                pygame.draw.rect(SCREEN, GREEN if complete else accent, fill, border_radius=3)
            text(SCREEN, status, layout["status_font"], MUTED,
                 layout["status_pos"], "midleft")
            text(SCREEN, reward, layout["reward_font"], AMBER,
                 layout["reward_pos"], "midleft")
            # Abhol-Button rechts (PAKET 8.7: ganze Karte antippbar)
            cb = self._ui.get("q_claim_" + qid)
            card_btn = self._ui.get("qcard_" + qid)
            claimable = complete and not claimed
            if cb is not None:
                cb.enabled = claimable
            if card_btn is not None:
                card_btn.enabled = claimable
            if claimed:
                text(SCREEN, "ERHALTEN", F(11), GREEN,
                     (cb.rect.centerx, cb.rect.centery), "center")
            elif complete:
                k = 0.5 + 0.5 * math.sin(self.elapsed * 4.0)
                glow = radial_glow_k(GREEN, u(46), 0.10 + 0.08 * k)
                SCREEN.blit(glow, glow.get_rect(center=cb.rect.center),
                            special_flags=pygame.BLEND_ADD)
                ui_kit.draw_mini_btn(SCREEN, cb, pressed=self._pressed(cb.id))
            else:
                ui_kit.draw_mini_btn(SCREEN, cb, pressed=self._pressed(cb.id))
        # Abschlussbonus
        scope = self.quests.daily if scope_key == "daily" else self.quests.weekly
        bb = self._ui["q_bonus"]
        ready = self.quests.all_complete(scope_key) and not scope["bonus_claimed"]
        bonus = rpg_config.DAILY_BONUS if scope_key == "daily" else rpg_config.WEEKLY_BONUS
        glass_panel(SCREEN, bb.rect, accent=AMBER,
                    radius=u(6), alpha=150 if ready else 90, width=1)
        bonus_left_w = max(u(60), bb.rect.w - self._ui["q_bonus_go"].rect.w - u(34))
        bonus_title = self.quests.bonus_ready(scope_key)
        text(SCREEN, bonus_title, fit_font_box(bonus_title, 11, bonus_left_w,
                                               u(16)),
             AMBER if ready else MUTED, (bb.rect.x + u(10), bb.rect.y + u(10)), "topleft")
        bonus_detail = self._reward_text(bonus) + ("  - ALLE AUFGABEN ERFUELLT" if ready
                                                   else "  - ERFUELLE ALLE AUFGABEN")
        text(SCREEN, bonus_detail, fit_font_box(bonus_detail, 9, bonus_left_w,
                                                u(14)),
             DIM if not ready else WHITE, (bb.rect.x + u(10), bb.rect.y + u(27)), "topleft")
        if scope["bonus_claimed"]:
            text(SCREEN, "ERHALTEN", F(10), GREEN, (bb.rect.right - u(60), bb.rect.centery), "center")
        else:
            bb.enabled = ready
            self._ui["q_bonus_go"].enabled = ready
            ui_kit.draw_mini_btn(SCREEN, self._ui["q_bonus_go"],
                                 pressed=self._pressed("q_bonus_go"))
        # Zurueck + Sound
        for bid in ("q_back", "snd_q"):
            draw_compact_icon_btn(SCREEN, self._ui[bid], pressed=self._pressed(bid))

    # ---------------- PAKET 8: BESCHWOERUNG ----------------
    def _layout_summon(self):
        W, H = ui_kit.W, ui_kit.H
        m = margin()
        ui = {}
        isz = icon_touch()
        ui["sm_back"] = Btn("sm_back", pygame.Rect(m, m, isz, isz), icon="back", accent=CYAN)
        ui["snd_s"] = Btn("snd_s", pygame.Rect(W - m - isz, m, isz, isz),
                          icon=("sound_off" if SFX.muted else "sound_on"), accent=MUTED)
        tabw = min(u(320), W - 2 * m - 2 * isz - u(20))
        taby = m + (isz - u(30)) // 2
        ui["sm_tab_sum"] = Btn("sm_tab_sum", pygame.Rect((W - tabw) // 2, taby, tabw // 2, u(30)),
                               "BESCHWOEREN", "", MAGENTA)
        ui["sm_tab_col"] = Btn("sm_tab_col", pygame.Rect((W - tabw) // 2 + tabw // 2, taby,
                                                         tabw - tabw // 2, u(30)),
                               "SAMMLUNG", "", AMBER)
        if self._summon_tab == "summon":
            bw2 = min(u(190), (W - 2 * m - u(24)) // 2)
            ui["sm_pull1"] = Btn("sm_pull1", pygame.Rect(m, H - u(66), bw2, u(40)),
                                 f"BESCHWOEREN 1x", f"{summon_system.SummonSystem.cost('single')} CORES",
                                 MAGENTA)
            ui["sm_pull10"] = Btn("sm_pull10", pygame.Rect(W - m - bw2, H - u(66), bw2, u(40)),
                                  f"BESCHWOEREN 10x", f"{summon_system.SummonSystem.cost('multi')} CORES",
                                  VIOLET)
        if self._summon_result:
            ui["sm_close"] = Btn("sm_close", pygame.Rect(W - m - u(34), u(100), u(34), u(34)),
                                 icon="close", accent=RED)
        return ui

    def _do_summon(self, kind):
        """Beschwörung ausfuehren: Cores abziehen, Ergebnis vorbereiten,
        Duplikat-Credits gutschreiben. Kosten/Kanzahlen kommen aus rpg_config."""
        try:
            res = self.summon.pull(self.modules.data_cores, kind)
        except ValueError as e:
            self.show_message(str(e))
            return
        self.modules.data_cores -= res["spent"]
        if res["credits_back"]:
            self.modules.credits += res["credits_back"]
        self.milestones.record("summons", len(res["results"]))
        self.milestones.record("champion_ranks", sum(
            item.get("champion_levelups", 0) for item in res["results"]))
        self._save_modules()
        self._summon_result = res
        self._summon_tab = "summon"
        # PAKET 8.5/8.6: Zeremonie-Tier nach bester Seltenheit der Ziehung;
        # fuer die Offenbarung wird die beste Einheit gross inszeniert.
        order = rpg_config.RARITY_ORDER
        best_item = max(res["results"],
                        key=lambda i: order.index(
                            rpg_config.UNITS_BY_KEY[i["key"]]["rarity"]))
        best_r = rpg_config.UNITS_BY_KEY[best_item["key"]]["rarity"]
        self._ceremony = {"t0": pygame.time.get_ticks(),
                          "tier": "epic" if order.index(best_r) >= 2
                          else "normal",
                          "best_key": best_item["key"],
                          "count": len(res["results"]),
                          "new": bool(best_item["new"]),
                          "sc": {}}   # Scale-Cache (Smoothscale ist teuer)
        SFX.play("upgrade")

    # ---------------- PAKET 8.6: BESCHWOERUNGS-ZEREMONIE ----------------
    # Fuenf inszenierte Phasen: KONVERGENZ (dunkle Kammer, Energie
    # sammelt sich) -> MATERIALISIERUNG (die Kapsel flickert auf das
    # Podest - vorher ist sie bewusst NICHT sichtbar) -> AUFLADUNG
    # (Streifen glimmen, Zittern steigt) -> BURST (Energie-Blitz aus dem
    # Nutzer-Sheet, Kapsel loest sich auf) -> OFFENBARUNG (die beste
    # gezogene Einheit steigt auf, Banner mit Name + Seltenheit).

    def _ceremony_ms(self, tier):
        return (rpg_config.CEREMONY_MS_EPIC if tier == "epic"
                else rpg_config.CEREMONY_MS_NORMAL)

    def _cs_scaled(self, img, w, h):
        """Smoothscale mit Cache pro Zeremonie (sonst 60x/s neu skalieren)."""
        key = (id(img), w, h)
        c = self._ceremony["sc"]
        out = c.get(key)
        if out is None:
            if len(c) > 96:
                c.clear()
            out = pygame.transform.smoothscale(img, (max(2, w), max(2, h)))
            c[key] = out
        return out

    def _draw_summon_ceremony(self):
        """PAKET 8.6: Inszenierte Zeremonie nach jeder Ziehung. Liefert
        True, solange sie laeuft - danach erscheint die normale
        Ergebnis-Ansicht. Beliebiger Tipp ueberspringt."""
        if not self._ceremony:
            return False
        W, H = ui_kit.W, ui_kit.H
        self._ui = {}          # keine Buttons klickbar waehrend der Zeremonie
        tier = self._ceremony["tier"]
        total = self._ceremony_ms(tier)
        t = pygame.time.get_ticks() - self._ceremony["t0"]
        if self._ceremony.get("skip"):
            t = total
        if t >= total:
            self._ceremony = None
            return False
        cs = summon_system.ceremony_assets(tier, (W, H))
        prog = t / total
        accent = cs["accent"]
        epic = (tier == "epic")
        P1, P2, P3, P4 = (rpg_config.CEREMONY_P1_KONVERGENZ,
                          rpg_config.CEREMONY_P2_MATERIAL,
                          rpg_config.CEREMONY_P3_AUFLADUNG,
                          rpg_config.CEREMONY_P4_BURST)

        # Ankerpunkte: Kapsel-Podest (normal) bzw. Portal-Mitte (epic)
        if epic:
            ax, ay = int(W * 0.503), int(H * 0.46)
            floor_y = int(H * 0.625)
        else:
            ax, ay = W // 2, int(H * 0.545)
            floor_y = int(H * 0.615)

        def put(img, center, w, h, alpha=255, additive=False):
            if img is None or alpha <= 0 or w < 3 or h < 3:
                return
            s = self._cs_scaled(img, int(w), int(h))
            if alpha < 255:
                s = s.copy()
                s.set_alpha(int(max(0, min(255, alpha))))
            SCREEN.blit(s, s.get_rect(center=(int(center[0]), int(center[1]))),
                        special_flags=pygame.BLEND_ADD if additive else 0)

        # --- Screen-Shake (steigt bis zum Burst, klingt danach ab) ---
        if prog < P3:
            shake = 0.0
        elif prog < P4:
            shake = 3.0 * (prog - P3) / max(0.0001, P4 - P3)
        else:
            shake = 7.0 * max(0.0, 1.0 - (prog - P4)
                              / max(0.0001, 1.0 - P4))
        ox = int(random.uniform(-shake, shake))
        oy = int(random.uniform(-shake, shake))

        # --- Kulisse + Dunkelheits-Regie (Kapsel bleibt zuerst verborgen) ---
        if epic:
            if prog < P2:
                dark = int(228 - 92 * (prog / P2))
            elif prog < P3:
                dark = int(136 - 58 * ((prog - P2) / max(0.0001, P3 - P2)))
            else:
                dark = int(78 - 78 * min(1.0, (prog - P3)
                                         / max(0.0001, 1.0 - P3)))
        else:
            if prog < P1:
                dark = int(215 - 30 * (prog / P1))
            elif prog < P2:
                dark = 185
            elif prog < P3:
                dark = int(185 - 150 * ((prog - P2) / max(0.0001, P3 - P2)))
            else:
                dark = int(35 * max(0.0, 1.0 - (prog - P3)
                                    / max(0.0001, 1.0 - P3)))
        SCREEN.blit(cs["backdrop"], (ox, oy))
        if dark > 0:
            dk = pygame.Surface((W, H), pygame.SRCALPHA)
            dk.fill((2, 4, 9, dark))
            SCREEN.blit(dk, (0, 0))

        # --- Boden-Glow + rotierender Runenring (Phasen 1-3) ---
        if prog < P4:
            rg = prog / P4
            put(cs["glow"], (ax, floor_y - u(6)), u(220 + 60 * rg),
                u(110 + 30 * rg), alpha=int(70 + 60 * rg), additive=True)
            ring_r = u(150)
            rr = pygame.Rect(0, 0, ring_r, int(ring_r * 0.42))
            rr.center = (ax, floor_y - u(4))
            pygame.draw.arc(SCREEN, accent, rr, t / 300.0,
                            t / 300.0 + 1.9, max(2, u(2)))
            pygame.draw.arc(SCREEN, accent, rr.inflate(u(46), u(20)),
                            -t / 230.0, -t / 230.0 + 1.2,
                            max(1, u(1) + 1))

        # --- Funken: konvergieren in Phase 1, kreisen danach ---
        embers = cs["embers"]
        n_e = min(11, max(6, W // 110))
        for k in range(n_e):
            base_a = k * (2 * math.pi / n_e) + t / 900.0
            if prog < P2:
                # spiralförmig nach innen
                kph = min(1.0, prog / P2)
                rad = W * (0.46 - 0.38 * kph) * (0.85 + 0.15 * math.sin(k * 2.1))
                alpha = int(80 + 130 * kph)
                sp_scale = 0.30 + 0.16 * math.sin(t / 170.0 + k)
                ex = ax + math.cos(base_a * 2.2) * rad
                ey = floor_y - u(10) + math.sin(base_a * 2.2) * rad * 0.42 \
                     - u(60) * kph
            else:
                rad = u(92 + 22 * math.sin(t / 260.0 + k))
                ang = base_a + t / (340.0 + 12.0 * (k % 3))
                ex = ax + math.cos(ang) * rad
                ey = ay + math.sin(ang) * rad * (0.55 if epic else 0.62)
                alpha = 120 if prog < P4 else int(120 * max(
                    0.0, 1.0 - (prog - P4) / max(0.0001, 1.0 - P4)))
                sp_scale = 0.30 + 0.16 * math.sin(t / 150.0 + k)
            sp = embers[(t // 150 + k) % len(embers)]
            sw = sp.get_width() * sp_scale
            sh = sp.get_height() * sw / max(1, sp.get_width())
            put(sp, (ex, ey), sw, sh, alpha=alpha)

        # --- Phasen 2/3: Kapsel (normal) bzw. Portal-Swirl (epic) ---
        if epic:
            e_frames = cs["energy_pm"]      # praemultipliziert (BLEND_ADD)
            if prog < P2:
                kph = prog / P2
                put(e_frames[0], (ax, ay), W * (0.16 + 0.10 * kph),
                    W * (0.16 + 0.10 * kph) * 1.25,
                    alpha=int(90 + 110 * kph), additive=True)
            elif prog < P4:
                kph = (prog - P2) / max(0.0001, P4 - P2)
                idx = (t // 160) % len(e_frames)
                sc = 0.34 + 0.34 * kph + 0.05 * math.sin(t / 110.0)
                put(e_frames[idx], (ax, ay), W * sc, W * sc * 1.22,
                    alpha=int(170 + 70 * math.sin(t / 90.0)), additive=True)
                # Blitz-Bögen (zitternde Polylinien)
                if prog > P3:
                    for b in range(3):
                        sxp = ax + random.uniform(-W * 0.16, W * 0.16)
                        syp = ay - random.uniform(H * 0.10, H * 0.24)
                        pts = [(sxp, syp)]
                        for seg in range(4):
                            fseg = (seg + 1) / 4.0
                            pts.append((sxp + (ax - sxp) * fseg
                                        + random.uniform(-14, 14),
                                        syp + (ay - syp) * fseg
                                        + random.uniform(-10, 10)))
                        pygame.draw.lines(SCREEN, accent, False, pts, 2)
        else:
            caps = cs["capsules"]
            cap = caps[(t // 210) % len(caps)]
            cap_h = u(270)
            cap_w = cap_h * cap.get_width() / max(1, cap.get_height())
            cap_c = (ax, floor_y - u(6) - cap_h * 0.5)   # steht AUF dem Podest
            if prog >= P2 and prog < P4:
                kph = (prog - P2) / max(0.0001, P4 - P2)
                if prog < P3:
                    # Materialisierung: Flicker + leichtes Jitter
                    flick = ((t / 1000.0 * 9.0) % 1.0) < 0.72 or kph > 0.55
                    ca = int(200 * min(1.0, kph * 2.4)) if flick else 30
                    cs_scale = 0.92 + 0.08 * min(1.0, kph * 1.6)
                    jx = random.uniform(-2.5, 2.5) if not flick else 0
                    put(cap, (cap_c[0] + jx, cap_c[1]), cap_w * cs_scale,
                        cap_h * cs_scale, alpha=ca)
                    put(cs["glow"], (ax, floor_y - u(20)), u(180),
                        u(90), alpha=int(50 + 60 * kph), additive=True)
                else:
                    # Aufladung: Streifen glimmen, Kapsel zittert
                    j = 1.0 + 0.06 * math.sin(t / 45.0)
                    put(cap, (ax + random.uniform(-3, 3),
                              cap_c[1] + random.uniform(-2, 2)),
                        cap_w * j, cap_h * j, alpha=255)
                    put(cs["glow"], (cap_c[0], cap_c[1]), u(230 + 60 * math.sin(t / 80.0)),
                        u(150), alpha=int(90 + 70 * math.sin(t / 90.0)),
                        additive=True)
            elif prog >= P4:
                # Burst: Kapsel loest sich auf (schneller Alpha-Abfall)
                kph = (prog - P4) / max(0.0001, 1.0 - P4)
                put(cap, (cap_c[0], cap_c[1] - u(30) * kph), cap_w,
                    cap_h, alpha=int(255 * max(0.0, 1.0 - kph * 3.0)))

        # --- Burst (Phase 4): Nutzer-Flash + Weissblende ---
        if P4 <= prog < 1.0:
            kph = (prog - P4) / max(0.0001, 1.0 - P4)
            fp = min(1.0, kph / 0.35)
            fw = W * (0.30 + 1.15 * fp)
            fh = fw * cs["flash_pm"].get_height() / max(1, cs["flash_pm"].get_width())
            put(cs["flash_pm"], (ax, ay), fw, fh,
                alpha=int(250 * (1.0 - abs(fp * 2 - 1))) if fp < 1.0 else 0,
                additive=True)
            white = int(215 * math.sin(min(1.0, kph / 0.45) * math.pi))
            if white > 0:
                ws = pygame.Surface((W, H), pygame.SRCALPHA)
                ws.fill((238, 244, 255, white))
                SCREEN.blit(ws, (0, 0))

        # --- Offenbarung (ab P4-Grenze): Einheit steigt auf ---
        if prog >= P4:
            kph = (prog - P4) / max(0.0001, 1.0 - P4)          # 0..1
            unit = rpg_config.UNITS_BY_KEY.get(self._ceremony["best_key"])
            rcol = rpg_config.RARITY_INFO[unit["rarity"]]["color"] \
                if unit else accent
            spr = self.summon.sprite(self._ceremony["best_key"], u(320))
            if spr is not None:
                sh = u(290)
                sw = sh * spr.get_width() / max(1, spr.get_height())
                rise = (1.0 - min(1.0, kph / 0.42)) ** 2        # ease-out
                rc = (ax, floor_y - u(4) - sh * 0.5 + u(46) * rise)
                # Rarity-Strahlen hinter der Einheit
                rays_a = int(70 * min(1.0, kph * 2.5))
                if rays_a > 0:
                    ray_s = pygame.Surface((W, H), pygame.SRCALPHA)
                    rcx, rcy = int(rc[0]), int(rc[1])
                    for i in range(10):
                        a = t / 2600.0 + i * math.pi / 5.0
                        ln = int(max(W, H) * 0.42)
                        dx, dy = math.cos(a), math.sin(a)
                        pygame.draw.line(ray_s, (*rcol, rays_a),
                                         (rcx - dx * ln, rcy - dy * ln),
                                         (rcx + dx * ln, rcy + dy * ln),
                                         max(2, u(3)))
                    SCREEN.blit(ray_s, (0, 0),
                                special_flags=pygame.BLEND_ADD)
                rg = cs["glow"]
                put(rg, (rc[0], rc[1] + u(30)), u(430), u(240),
                    alpha=int(90 * min(1.0, kph * 2.0)), additive=True)
                put(spr, (rc[0], rc[1] + u(30) * rise), sw, sh,
                    alpha=int(255 * min(1.0, kph * 3.0)))
            # Banner mit Name + Seltenheit
            if unit is not None:
                bw = min(W - 2 * margin(), u(400))
                brect = pygame.Rect((W - bw) // 2, H - u(120), bw, u(58))
                ba = int(235 * min(1.0, max(0.0, (kph - 0.25) / 0.3)))
                if ba > 0:
                    panel_s = pygame.Surface(brect.size, pygame.SRCALPHA)
                    panel_s.fill((6, 10, 18, ba))
                    pygame.draw.rect(panel_s, (*rcol, ba),
                                     panel_s.get_rect(), 2,
                                     border_radius=u(8))
                    SCREEN.blit(panel_s, brect.topleft)
                    nf = fit_font(unit["name"], 13, brect.w - u(20))
                    text(SCREEN, unit["name"], nf, rcol,
                         (brect.centerx, brect.y + u(17)), "center")
                    sub = rpg_config.RARITY_INFO[unit["rarity"]]["label"]
                    if self._ceremony["count"] > 1:
                        sub += f"  ·  BESTE VON {self._ceremony['count']} ZIEHUNGEN"
                    if self._ceremony["new"]:
                        sub += "  ·  NEU!"
                    sf = fit_font(sub, 9, brect.w - u(16))
                    text(SCREEN, sub, sf, WHITE if not self._ceremony["new"]
                         else GREEN, (brect.centerx, brect.y + u(40)), "center")

        text(SCREEN, "TIPPEN = ÜBERSPRINGEN", F(9), ICE,
             (W // 2, H - u(26)), "center")
        return True

    # ---------------- AUFTRAG 8: CHAMPION-AUSRUESTUNG (SAMMLUNG) --------
    def _collection_viewport(self):
        W, H = ui_kit.W, ui_kit.H
        left = int(W * 0.33) if W > H else margin()
        return pygame.Rect(left, u(202), max(1, W - left - margin()),
                           max(1, H - u(218)))

    def _collection_max_scroll(self, area=None):
        area = area or self._collection_viewport()
        count = len(self.summon.collection())
        cols = max(2, area.w // u(190))
        rows = (count + cols - 1) // cols
        card_h = min(u(116), area.h)
        content_h = rows * card_h + max(0, rows - 1) * u(8)
        return max(0, content_h - area.h)

    def _collection_card_rects(self):
        """Fixed-height cards in a clipped, scrollable collection viewport."""
        area = self._collection_viewport()
        col = self.summon.collection()
        rarity_order = {key: i for i, key in enumerate(rpg_config.RARITY_ORDER)}
        col.sort(key=lambda entry: (
            not (entry["owned"] and bool(entry["unit"].get("hero"))),
            not entry["owned"],
            -rarity_order.get(entry["unit"].get("rarity"), 0),
            entry["unit"].get("name", "")))
        cols = max(2, area.w // u(190))
        cw = (area.w - u(8) * (cols - 1)) // cols
        ch = min(u(116), area.h)
        out = []
        scroll = max(0, min(self._collection_max_scroll(area), int(getattr(self, "_collection_scroll", 0))))
        for i, entry in enumerate(col):
            cx = area.x + (i % cols) * (cw + u(8))
            cy = area.y + (i // cols) * (ch + u(8)) - scroll
            out.append((entry, pygame.Rect(cx, cy, cw, ch)))
        return out

    def _collection_hero_hit(self, pos):
        """AUFTRAG 8: Key der angetippten, besessenen HELDEN-Karte
        (Sammlung) oder None. Drohnen und unbekannte Karten sind keine
        Ziele."""
        area = self._collection_viewport()
        for entry, rect in self._collection_card_rects():
            unit = entry["unit"]
            if area.collidepoint(pos) and rect.collidepoint(pos) and entry["owned"] and unit.get("hero"):
                return unit["key"]
        return None

    def _draw_champion_team_strip(self):
        """Show equipped heroes as an explicit squad, ahead of the roster."""
        W = ui_kit.W
        rect = pygame.Rect(margin(), u(116), W - 2 * margin(), u(76))
        equipped = list(getattr(self.summon, "equipped", ()))
        capacity = max(1, int(rpg_config.CHAMPION_HUD_BUTTONS))
        glass_panel(SCREEN, rect, accent=AMBER, radius=u(14), alpha=118, width=1)
        active_count = sum(bool(hero_key) for hero_key in equipped[:capacity])
        text(SCREEN, f"AKTIVES TEAM  ·  {active_count}/{capacity}",
             F(8), AMBER, (rect.x + u(12), rect.y + u(7)))
        gap = u(6)
        slot_w = (rect.w - u(24) - gap * (capacity - 1)) // capacity
        y = rect.y + u(22)
        for i in range(capacity):
            x = rect.x + u(12) + i * (slot_w + gap)
            hero_key = equipped[i] if i < len(equipped) else None
            if not hero_key:
                text(SCREEN, f"SLOT {i + 1}  ·  FREI", F(8), DIM,
                     (x + slot_w // 2, y + u(16)), "center")
                continue
            unit = rpg_config.UNITS_BY_KEY.get(hero_key, {})
            rarity = rpg_config.RARITY_INFO.get(unit.get("rarity"), {})
            portrait = summon_system.SummonSystem.portrait(hero_key, u(36))
            if portrait is None:
                portrait = self.summon.sprite(hero_key, u(34))
            if portrait is not None:
                SCREEN.blit(portrait, portrait.get_rect(midleft=(x, y + u(17))))
            label_x = x + u(40)
            max_label_w = max(1, slot_w - u(42))
            name = unit.get("name", hero_key)
            text(SCREEN, name, fit_font(name, 9, max_label_w), WHITE,
                 (label_x, y + u(3)))
            skill = rpg_config.CHAMPION_SKILLS.get(hero_key, {}).get("name", "AUSGERÜSTET")
            text(SCREEN, skill, fit_font(skill, 7, max_label_w),
                 rarity.get("color", CYAN), (label_x, y + u(19)))

    def _draw_champion_spotlight(self):
        W, H = ui_kit.W, ui_kit.H
        rect = pygame.Rect(margin(), u(202), self._collection_viewport().x - margin() - u(10),
                           max(1, H - u(218)))
        if rect.w <= u(120):
            return
        panel = pygame.Surface(rect.size, pygame.SRCALPHA)
        panel.fill((4, 12, 24, 178))
        SCREEN.blit(panel, rect.topleft)
        pygame.draw.line(SCREEN, (168, 126, 255, 170),
                         (rect.x + u(14), rect.y + u(2)),
                         (rect.right - u(18), rect.y + u(2)), max(1, u(2)))
        heroes = [(entry["unit"], entry["count"]) for entry in self.summon.collection()
                  if entry["owned"] and entry["unit"].get("hero")]
        if not heroes:
            neon_text(SCREEN, "CHAMPION-KADER", F(12), AMBER,
                      (rect.centerx, rect.y + u(14)), "midtop", 1)
            text(SCREEN, "NOCH KEIN CHAMPION", F(9), MUTED,
                 (rect.centerx, rect.centery), "center")
            text(SCREEN, "BESCHWÖRE EINEN HELDEN, UM IHN HIER ZU SEHEN",
                 fit_font("BESCHWÖRE EINEN HELDEN, UM IHN HIER ZU SEHEN", 8, rect.w - u(24)),
                 DIM, (rect.centerx, rect.centery + u(20)), "center")
            return
        unit, _count = next(((unit, count) for unit, count in heroes
                             if unit["key"] in self.summon.equipped), heroes[0])
        key = unit["key"]
        rarity = rpg_config.RARITY_INFO[unit["rarity"]]
        portrait = summon_system.SummonSystem.portrait(key, min(u(250), rect.w - u(18)))
        if portrait is None:
            portrait = self.summon.sprite(key, min(u(220), rect.w - u(18)))
        if portrait is not None:
            max_h = max(u(80), int(rect.h * .55))
            scale = min((rect.w - u(20)) / portrait.get_width(), max_h / portrait.get_height())
            pw, ph = max(2, int(portrait.get_width() * scale)), max(2, int(portrait.get_height() * scale))
            portrait = pygame.transform.smoothscale(portrait, (pw, ph))
            glow = radial_glow_k(rarity["color"], max(u(38), pw // 2), 0.16)
            SCREEN.blit(glow, glow.get_rect(center=(rect.centerx, rect.y + ph // 2 + u(12))),
                        special_flags=pygame.BLEND_ADD)
            SCREEN.blit(portrait, portrait.get_rect(midtop=(rect.centerx, rect.y + u(8))))
        name_y = rect.y + int(rect.h * .58)
        text(SCREEN, unit["name"], fit_font(unit["name"], 16, rect.w - u(20)),
             rarity["color"], (rect.centerx, name_y), "center")
        rank = int(self.summon.champion_levels.get(key, 1))
        xp = int(self.summon.champion_xp.get(key, 0))
        need = rpg_config.champion_xp_for_level(rank)
        progress = "MAX RANG" if need is None else f"RANG {rank}  ·  {xp}/{need} XP"
        text(SCREEN, progress, F(9), CYAN, (rect.centerx, name_y + u(20)), "center")
        skill = rpg_config.CHAMPION_SKILLS.get(key, {})
        skill_name = skill.get("name", "KAMPFCHAMPION")
        text(SCREEN, skill_name, fit_font(skill_name, 9, rect.w - u(20)), WHITE,
             (rect.centerx, name_y + u(41)), "center")
        stat_line = summon_system.SummonSystem.champion_stats_text(unit)
        text(SCREEN, stat_line, fit_font(stat_line, 8, rect.w - u(20)), GREEN,
             (rect.centerx, name_y + u(58)), "center")

    def _toggle_equip(self, key):
        """AUFTRAG 8: Helden an-/ablegen (Tap auf die Sammlungs-Karte).
        Freier Slot = erster leerer; bereits ausgeruestet = ablegen.
        Danach Sync (aktive Stats/Faehigkeiten) + Spielstand sichern."""
        einheiten = rpg_config.UNITS_BY_KEY
        slot = next((i for i, k in enumerate(self.summon.equipped)
                     if k == key), None)
        if slot is not None:
            self.summon.unequip(slot)
            self.show_message(f"{einheiten[key]['name']} ABGERÜSTET")
        else:
            freie = next((i for i, k in enumerate(self.summon.equipped)
                          if k is None), None)
            if freie is None:
                self.show_message("ALLE CHAMPION-SLOTS BESETZT "
                                  "- erst einen Helden ablegen")
                return
            try:
                self.summon.equip(freie, key)
            except ValueError as e:
                self.show_message(str(e))
                return
            st = einheiten[key].get("stats") or {}
            msg = (f"{einheiten[key]['name']} AUSGERÜSTET (SLOT {freie + 1})"
                   f"  ·  Schaden +{int((float(st.get('dmg_mult', 1.0)) - 1.0) * 100)}%"
                   f"  ·  +{int(float(st.get('hp', 0.0)))} Huelle")
            sk = rpg_config.CHAMPION_SKILLS.get(key)
            if sk:
                msg += f"  ·  {sk['name']}"
            self.show_message(msg)
        self._sync_modules_to_combat()
        self._save_modules()               # equipped landet im RPG-Block
        SFX.play("click", 0.5)

    def draw_summon(self):
        W, H = ui_kit.W, ui_kit.H
        if self._draw_summon_ceremony():
            return
        self._ui = self._layout_summon()
        # Lesbarkeits-Band hinter der Kopfzeile (Backdrop-Logo abdunkeln)
        band = pygame.Surface((W, u(100)), pygame.SRCALPHA)
        band.fill((4, 9, 18, 205))
        SCREEN.blit(band, (0, 0))
        self._draw_rpg_chips(u(64))
        # Der bestehende Beschwörungsbildschirm ist auch aus der Kammer erreichbar.
        title = "BESCHWÖRUNGSKAMMER" if self._summon_from_interior else "BESCHWOERUNG"
        ui_kit.heading_text(SCREEN, title, 14, MAGENTA,
                            (margin() + icon_touch() + u(12), margin() + icon_touch() // 2),
                            "midleft", int(W * .32))
        for bid in ("sm_tab_sum", "sm_tab_col"):
            b = self._ui[bid]
            b.active = (bid == ("sm_tab_sum" if self._summon_tab == "summon"
                                else "sm_tab_col"))
            ui_kit.draw_mini_btn(SCREEN, b, pressed=self._pressed(bid))
        m = margin()
        if self._summon_tab == "summon":
            # Kosten + transparente Chancen (aus rpg_config)
            text(SCREEN, f"KOSTEN: {summon_system.SummonSystem.cost('single')} DATA CORES JE ZIEHUNG"
                         f"  ·  10x FUER {summon_system.SummonSystem.cost('multi')} CORES",
                 F(10), WHITE, (W // 2, u(96)), "center")
            rates = "  ·  ".join(f"{rpg_config.RARITY_INFO[r]['label']} {int(k * 100)}%"
                                 for r, k in summon_system.SummonSystem.rates())
            text(SCREEN, "CHANCEN: " + rates, F(9), MUTED, (W // 2, u(112)), "center")
            text(SCREEN,
                 f"GARANTIE: EPISCH+ {self.summon.pity_epic}/{rpg_config.SUMMON_EPIC_PITY}"
                 f"  ·  LEGENDÄR {self.summon.pity_legendary}/"
                 f"{rpg_config.SUMMON_LEGENDARY_PITY}",
                 F(8), AMBER, (W // 2, u(126)), "center")
            # Ergebnisbereich
            area = pygame.Rect(m, u(138), W - 2 * m, H - u(138) - u(78))
            res = self._summon_result
            if res:
                n = len(res["results"])
                cols = max(1, min(n, area.w // u(96)))
                cw = area.w // cols - u(6)
                ch = u(96)
                for i, item in enumerate(res["results"]):
                    cx = area.x + (i % cols) * (cw + u(6))
                    cy = area.y + (i // cols) * (ch + u(6))
                    card = pygame.Rect(cx, cy, cw, ch)
                    unit = rpg_config.UNITS_BY_KEY[item["key"]]
                    rar = rpg_config.RARITY_INFO[unit["rarity"]]
                    glass_panel(SCREEN, card, accent=rar["color"], radius=u(6),
                                alpha=170 if item["new"] else 120, width=1)
                    # PAKET 8.5: Helden bekommen ihr Kopfbild, Drohnen den Sprite
                    port = summon_system.SummonSystem.portrait(item["key"], u(52))
                    if port is not None:
                        img = port
                        if img.get_width() > card.w - u(8):
                            img = pygame.transform.smoothscale(
                                img, (card.w - u(8), u(52)))
                        SCREEN.blit(img, img.get_rect(
                            center=(card.centerx, card.y + u(30))))
                    else:
                        spr = self.summon.sprite(item["key"], u(46))
                        if spr:
                            SCREEN.blit(spr, spr.get_rect(
                                center=(card.centerx, card.y + u(30))))
                    nf = fit_font(unit["name"], 9, card.w - u(8))
                    text(SCREEN, unit["name"], nf, rar["color"],
                         (card.centerx, card.y + u(56)), "center")
                    # SCHRITT 2: Passiv-Bonus der Einheit auf der Karte
                    _pull_line = (f"RANG L{item['champion_level']}"
                                  if unit.get("hero") else
                                  summon_system.SummonSystem.passiv_label(unit["rarity"]))
                    pf = fit_font(_pull_line,
                                  8, card.w - u(6))
                    text(SCREEN, _pull_line,
                         pf, GREEN, (card.centerx, card.y + u(68)), "center")
                    if item["new"]:
                        text(SCREEN, "NEU!", F(9), GREEN, (card.centerx, card.bottom - u(9)), "center")
                    elif item["dup_credits"]:
                        df = fit_font(f"DUPLIKAT +{item['dup_credits']:,} Cr",
                                      8, card.w - u(6))
                        text(SCREEN, f"DUPLIKAT +{item['dup_credits']:,} Cr", df, MUTED,
                             (card.centerx, card.bottom - u(9)), "center")
                if res["credits_back"]:
                    text(SCREEN, f"DUPLIKAT-ENTSCHAEDIGUNG: +{res['credits_back']:,} CREDITS",
                         F(9), GREEN, (W // 2, area.bottom + u(4)), "center")
            else:
                text(SCREEN, "ZIEHE EINHEITEN, UM DEINE SAMMLUNG ZU ERWEITERN.",
                     F(10), MUTED, (area.centerx, area.centery - u(20)), "center")
                text(SCREEN, "DUPLIKATE WERDEN ALS CREDITS ERSATZ AUSGEZAHLT.",
                     F(9), DIM, (area.centerx, area.centery + u(2)), "center")
            # Zieh-Buttons
            for bid in ("sm_pull1", "sm_pull10"):
                b = self._ui.get(bid)
                if b is not None:
                    b.enabled = self.modules.data_cores >= summon_system.SummonSystem.cost(
                        "single" if bid == "sm_pull1" else "multi")
                    ui_kit.draw_mini_btn(SCREEN, b, pressed=self._pressed(bid))
        else:
            # Sammlung
            col = self.summon.collection()
            owned_unique = self.summon.unique_owned()
            text(SCREEN, f"SAMMLUNG: {owned_unique}/{len(rpg_config.ALL_PULLABLE)} EINHEITEN"
                         f"  ·  {self.summon.total_owned()} GEZOGEN",
                 F(10), WHITE, (W // 2, u(96)), "center")
            self._draw_champion_team_strip()
            self._draw_champion_spotlight()
            # AUFTRAG 8: Kartengeometrie geteilt mit der Tap-Auswertung
            # (_collection_card_rects) - Zeichnen und Ausruesten rechnen
            # identisch.
            collection_area = self._collection_viewport()
            old_clip = SCREEN.get_clip()
            SCREEN.set_clip(collection_area)
            for entry, card in self._collection_card_rects():
                if not card.colliderect(collection_area):
                    continue
                unit, count = entry["unit"], entry["count"]
                rar = rpg_config.RARITY_INFO[unit["rarity"]]
                glass_panel(SCREEN, card, accent=rar["color"] if entry["owned"] else DIM,
                            radius=u(6), alpha=170 if entry["owned"] else 80, width=1)
                # AUFTRAG 8: Helden-Karten - Status und Ausruestung sichtbar
                ist_held = bool(unit.get("hero")) and entry["owned"]
                slot_nr = (self.summon.equipped.index(unit["key"]) + 1
                           if unit["key"] in self.summon.equipped else 0)
                if ist_held and slot_nr:
                    pygame.draw.rect(SCREEN, AMBER, card, 2, border_radius=u(6))
                spr = self.summon.sprite(unit["key"], u(44))
                if spr:
                    img = spr
                    if not entry["owned"]:
                        img = spr.copy()
                        img.set_alpha(60)   # dunkle Silhouette (unbekannt)
                    SCREEN.blit(img, img.get_rect(center=(card.centerx, card.y + u(28))))
                    if not entry["owned"]:
                        text(SCREEN, "?", F(14), MUTED, (card.centerx, card.y + u(28)), "center")
                nf = fit_font(unit["name"], 9, card.w - u(8))
                text(SCREEN, unit["name"] if entry["owned"] else "UNBEKANNT", nf,
                     rar["color"] if entry["owned"] else MUTED,
                     (card.centerx, card.y + u(54)), "center")
                if ist_held:
                    # AUFTRAG 8: Seltenheitszeile zeigt die Faehigkeit
                    _sk = rpg_config.CHAMPION_SKILLS.get(unit["key"])
                    _lab = (f'{rar["label"]} · {_sk["name"]}'
                            if _sk else rar["label"])
                    _f = fit_font(_lab, 8, card.w - u(6))
                    text(SCREEN, _lab, _f, rar["color"],
                         (card.centerx, card.y + u(66)), "center")
                else:
                    text(SCREEN, rar["label"], F(8),
                         rar["color"] if entry["owned"] else DIM,
                         (card.centerx, card.y + u(66)), "center")
                # SCHRITT 2: Passiv-Bonus je Karte (auch bei unbekannten
                # Einheiten sichtbar - die Seltenheit ist ja sichtbar).
                # AUFTRAG 8: Helden zeigen stattdessen ihre aktiven Stats.
                _zeile = (summon_system.SummonSystem.champion_stats_text(unit)
                          if ist_held
                          else summon_system.SummonSystem.passiv_label(unit["rarity"]))
                pf = fit_font(_zeile, 8, card.w - u(6))
                if ist_held:
                    rank = max(1, int(self.summon.champion_levels.get(unit["key"], 1)))
                    xp = max(0, int(self.summon.champion_xp.get(unit["key"], 0)))
                    needed = rpg_config.champion_xp_for_level(rank)
                    rank_text = (f"RANG L{rank} · MAX" if needed is None
                                 else f"RANG L{rank} · {xp}/{needed} XP")
                    text(SCREEN, rank_text, fit_font(rank_text, 8, card.w - u(6)), CYAN,
                         (card.centerx, card.y + u(78)), "center")
                    text(SCREEN, _zeile, pf, GREEN, (card.centerx, card.y + u(89)), "center")
                    if needed is not None and card.h >= u(108):
                        xpbar = pygame.Rect(card.x + u(10), card.y + u(98),
                                            card.w - u(20), u(3))
                        pygame.draw.rect(SCREEN, DIM, xpbar, border_radius=2)
                        xpfill = pygame.Rect(xpbar.x, xpbar.y,
                                             int(xpbar.w * min(1.0, xp / needed)), xpbar.h)
                        if xpfill.w:
                            pygame.draw.rect(SCREEN, CYAN, xpfill, border_radius=2)
                else:
                    text(SCREEN, _zeile, pf,
                         GREEN if entry["owned"] else DIM,
                         (card.centerx, card.y + u(78)), "center")
                if ist_held and slot_nr:
                    _bl = f"SLOT {slot_nr} · AKTIV"
                    _bf = fit_font(_bl, 8, card.w - u(6))
                    text(SCREEN, _bl, _bf, AMBER,
                         (card.centerx, card.bottom - u(9)), "center")
                elif ist_held:
                    _bl = "TIPPEN = AUSRÜSTEN"
                    _bf = fit_font(_bl, 8, card.w - u(6))
                    text(SCREEN, _bl, _bf, MUTED,
                         (card.centerx, card.bottom - u(9)), "center")
                elif entry["owned"]:
                    text(SCREEN, f"x{count}", F(9), WHITE,
                         (card.centerx, card.bottom - u(9)), "center")
            SCREEN.set_clip(old_clip)
        cb = self._ui.get("sm_close")
        if cb is not None:
            draw_compact_icon_btn(SCREEN, cb, pressed=self._pressed("sm_close"))
        for bid in ("sm_back", "snd_s"):
            draw_compact_icon_btn(SCREEN, self._ui[bid], pressed=self._pressed(bid))

    def draw_intro(self):
        W, H = ui_kit.W, ui_kit.H
        self._ui = self._layout_intro()
        ended = self._video_overlay(self.intro_frames, self.intro_timer)
        if not ended:
            self._draw_skip_hint()

    def _draw_skip_hint(self):
        W, H = ui_kit.W, ui_kit.H
        f = F(11)
        label = "TIPPEN = ÜBERSPRINGEN"
        rect = f.size(label)
        bar = pygame.Rect((W - rect[0]) // 2 - u(14), H - u(54) - u(10), rect[0] + u(28), u(34))
        pygame.draw.rect(SCREEN, (0, 0, 0), bar, border_radius=u(8))
        pygame.draw.rect(SCREEN, (60, 80, 100), bar, 1, border_radius=u(8))
        text(SCREEN, label, f, ICE, bar.center, "center")

    def draw_loading(self):
        W, H = ui_kit.W, ui_kit.H
        m = margin()
        pw = min(W - 2 * m, u(460))
        rect = pygame.Rect((W - pw) // 2, int(H * 0.38), pw, u(120))
        panel(SCREEN, rect, fill=(3, 8, 17), border=(16, 42, 60), radius=u(12))
        neon_text(SCREEN, "SYSTEM INITIALIZATION", F(14), WHITE,
                  (rect.centerx, rect.y + u(14)), "midtop", 1)
        prog = min(1.0, self.loading_time / 2.5)
        bar = pygame.Rect(rect.x + u(30), rect.y + u(64), pw - u(60), u(14))
        pygame.draw.rect(SCREEN, (10, 25, 40), bar, border_radius=u(6))
        pygame.draw.rect(SCREEN, CYAN, (bar.x, bar.y, int(bar.w * prog), bar.h), border_radius=u(6))
        pygame.draw.rect(SCREEN, LINE, bar, 2, border_radius=u(6))
        text(SCREEN, f"LOADING… {int(prog * 100)}%", F(10), CYAN,
             (rect.centerx, rect.y + u(90)), "midtop")
        if ui_kit.ROTATED:
            text(SCREEN, "QUERFORMAT AKTIV - GERÄT GEBENENFALLS DREHEN", F(9), MUTED,
                 (W // 2, H - u(30)), "midtop")

    def _draw_message(self):
        W, H = ui_kit.W, ui_kit.H
        if self.message_timer <= 0 or not self.message:
            return
        f = F(12)
        lines = wrap_text(self.message, f, W - 2 * margin() - u(30))
        h = int(f.get_height() * 1.3) * len(lines) + u(18)
        rect = pygame.Rect(0, 0, W - 2 * margin(), h)
        rect.center = (W // 2, H - bar_h() - margin() - u(36))
        panel(SCREEN, rect, fill=(5, 10, 21), border=AMBER, radius=u(10))
        y = rect.y + u(9)
        for ln in lines:
            text(SCREEN, ln, f, WHITE, (rect.centerx, y), "midtop")
            y += int(f.get_height() * 1.3)

    def draw(self):
        # Landscape-Layer: liefert die Zeichen-Surface (real oder virtuell gedreht)
        surf = ui_kit.begin_frame()
        global SCREEN
        SCREEN = surf
        st = self.state
        if st not in (self.MENU, self.PLAYING, self.PAUSED, self.STAGE_CLEAR, self.VICTORY):
            self.campaign_backgrounds.close()
        if self._prev_state != st:
            self._prev_state = st
            self._fade = 0.0 if st == self.TEST_ARENA else 1.0
        if st == self.INTRO:
            self.draw_intro()
        elif st == self.DEFEAT:
            self.draw_defeat()
        elif st == self.TEST_ARENA and self.test_arena:
            self.draw_test_arena()
        else:
            if st == self.SUMMON and self._summon_from_interior:
                fortress_map.draw_summoning_chamber(SCREEN, self.elapsed)
            elif st in (self.SKILLTREE, self.LOADING, self.QUESTS_DAILY,
                        self.QUESTS_WEEKLY, self.SUMMON, self.MILESTONES):
                self._draw_menu_backdrop()
            if st == self.LOADING:
                self.draw_loading()
            elif st in (self.TITLE, self.SLOTS, self.CONFIRM):
                self.draw_save_screen()
            elif st == self.MENU:
                self.draw_menu()
            elif st == self.MODES:
                self.draw_modes()
            elif st == self.RESEARCH:
                self.draw_research()
            elif st == self.SETTINGS:
                self.draw_settings()
            elif st == self.STAGES:
                self.draw_stages()
            elif st == self.SKILLTREE:
                self.draw_skill_tree()
            elif st in (self.QUESTS_DAILY, self.QUESTS_WEEKLY):   # PAKET 8
                self.draw_quests()
            elif st == self.MILESTONES:
                self.draw_milestones()
            elif st == self.SUMMON:                               # PAKET 8
                self.draw_summon()
            elif st in (self.PLAYING, self.PAUSED) \
                    or (st in (self.STAGE_CLEAR, self.VICTORY) and not self.victory_frames):
                self.draw_playing()
            if st == self.PAUSED:
                self.draw_pause_menu()
            if st == self.STAGE_CLEAR:
                self.draw_stage_clear()
            elif st == self.VICTORY:                     # AUFTRAG 6
                self.draw_victory()
            if self.debug_mode and st == self.PLAYING:
                self._draw_debug()
            self._draw_message()
            if getattr(self, "_upgrade_panel", None):
                if st in (self.RESEARCH, self.PLAYING):
                    self._draw_upgrade_requirements()
                else:
                    self._upgrade_panel = None
        if self._fade > 0.01 and st != self.TEST_ARENA:
            ui_kit.overlay(surf, int(170 * self._fade))
        ui_kit.end_frame()
        pygame.display.flip()


_ship_scaled = {}


def _draw_drone_sprite(surface, x, y, angle, scale=1.0, ghost=False, level=1, role="hunter"):
    """PAKET 7C: Zeichnet eine Hangar-Drohne als EIGENE kleine Einheit:
    pfeilfoermiger Koerper in Flugrichtung, Gluehkern, Triebwerksspur.
    ghost=True  : blass (Werft-Vorschau, kein Glow/keine Ringe)
    level       : Hangar-Stufe -> ab 4 weisser Ring, ab 7 Doppelring
                  ('verbesserte Drohnen' auf hoeheren Stufen sichtbar)."""
    scale = max(0.15, min(2.4, scale))
    r = max(3, int(u(7) * scale))
    if ghost:
        body, glow = (150, 220, 208), (96, 170, 158)
    else:
        body, glow = (255, 96, 198), (255, 62, 177)     # Magenta-Werksfarbe
    if role != "hunter":
        body = glow = {"bomber": (255, 166, 70), "siege": (255, 83, 91),
                       "shield": (73, 226, 255), "jammer": (195, 115, 255),
                       "tech": (107, 255, 162)}.get(role, glow)
    ca, sa = math.cos(angle), math.sin(angle)
    # Triebwerksspur (hinter der Drohne)
    pygame.draw.line(surface, glow,
                     (x - ca * r * 0.9, y - sa * r * 0.9),
                     (x - ca * r * 1.9, y - sa * r * 1.9), max(1, u(1)))
    # Koerper: Pfeilform (Nase in Flugrichtung)
    pts = [(x + ca * r * 1.5, y + sa * r * 1.5),
           (x - ca * r * 0.8 - sa * r * 0.9, y - sa * r * 0.8 + ca * r * 0.9),
           (x - ca * r * 0.35, y - sa * r * 0.35),
           (x - ca * r * 0.8 + sa * r * 0.9, y - sa * r * 0.8 - ca * r * 0.9)]
    pygame.draw.polygon(surface, (10, 18, 30), pts)
    pygame.draw.polygon(surface, body, pts, max(1, int(u(1.4))))
    # Gluehkern + additiver Glow (nur im Gefecht)
    pygame.draw.circle(surface, glow, (int(x), int(y)), max(1, int(r * 0.34)))
    if role != "hunter":
        if role == "bomber":
            pygame.draw.circle(surface, glow, (int(x-ca*r*.5), int(y-sa*r*.5)), max(2, int(r*.6)), 1)
        elif role == "siege":
            pygame.draw.line(surface, glow, (x, y), (x+ca*r*2.1, y+sa*r*2.1), max(1, int(r*.3)))
        elif role == "shield":
            pygame.draw.circle(surface, glow, (int(x), int(y)), int(r*1.65), 2)
        elif role == "jammer":
            pygame.draw.line(surface, glow, (x-sa*r*1.4, y+ca*r*1.4),
                             (x+sa*r*1.4, y-ca*r*1.4), 2)
        elif role == "tech":
            pygame.draw.rect(surface, glow, (int(x-r*.6), int(y-r*.6), max(2, int(r*1.2)), max(2, int(r*1.2))), 1)
    if not ghost:
        g = radial_glow_k(glow, int(r * 2.3), 0.32)
        surface.blit(g, g.get_rect(center=(int(x), int(y))),
                     special_flags=pygame.BLEND_ADD)
        if level >= 4:
            pygame.draw.circle(surface, WHITE, (int(x), int(y)), int(r * 1.1), 1)
        if level >= 7:
            pygame.draw.circle(surface, glow, (int(x), int(y)), int(r * 1.45), 1)


def _mote_col(k):
    """Farbe der Hintergrund-Partikel (dezentes Cyan-Grau, k = 0..1)."""
    v = int(40 + 110 * k)
    return (int(v * 0.55), int(v * 0.85), v)


if __name__ == "__main__":
    Game().run()
