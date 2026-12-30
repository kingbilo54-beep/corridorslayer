"""CORRIDOR SLAYER | PvE Combat & Dynamic Upgrade Engine."""
import math
import random
from economy_pricing import ACTIVE_CREDIT_SCALE, REPEAT_CREDIT_SCALE, REGULAR_CORE_DROP_SCALE
import openpyxl
import os
from pathlib import Path   # SCHRITT 1c: Excel-Pfad unabhaengig vom Arbeitsordner
from dataclasses import dataclass, field
from sound_system import SFX
import campaign_system
from boss_animation import advance_boss_animation, request_boss_hurt
import combat_hit_geometry as hit_geometry
import boss_attack_sequences as authored_bosses
import enemy_damage_balance as damage_balance
import dreadmaw_mechanics as dreadmaw
import mantis_mechanics as mantis
import normal_enemy_combat as normal_enemies
import normal_enemy_shapes as normal_shapes
from main_cannon import cannon_type
from skilltree_v2 import arsenal
from skilltree_v2.drones import FleetRuntime
import interior_hangar as hangar
from research_combat import ResearchCombat
import interior_command as command_room
import interior_energy as energy_room
from skilltree_v2.bastion import BastionRuntime

BREATH_CORE_RADIUS = 8.0
NORMAL_ATTACK_DURATION = .55
def normal_release_remaining(enemy_type):
    """Midpoint for legacy non-campaign projectile enemies."""
    return NORMAL_ATTACK_DURATION * .5


def dragon_beam_points(enemy):
    """World-space centerline shared by the breath effect and collision."""
    direction = -1.0 if math.cos(enemy.breath_ang) < 0 else 1.0
    return ((enemy.x + direction * 110.4, enemy.y),
            (enemy.x + direction * 230.0, enemy.y - 9.5),
            (enemy.x + math.cos(enemy.breath_ang) * BREATH_RANGE,
             enemy.y + math.sin(enemy.breath_ang) * BREATH_RANGE))


def projectile_core(p):
    """Offsets and radius of the visible projectile core in world pixels."""
    size = max(1., float(p.size))
    if p.projectile_type in ("energy_wave", "soul_orb"):
        return -12., 12., 8.
    if p.projectile_type == "astral_lance":
        return -3.5 * size, 28. + 2. * size, max(1., size // 2) * .5
    if p.projectile_type == "laser":
        return -3.5 * size, 28. + 2. * size, max(1., size // 2) * .5
    if p.projectile_type == "lightning":
        length = 20. + 1.5 * size
        return -length * .5, length, max(1., size // 2) * .5
    if p.projectile_type in ("shard", "ice"):
        return 0., 2.2 * size, size * .5
    if p.projectile_type in ("rocket", "explosive"):
        return -1.4 * size, 1.8 * size, size * .8
    return 0., 0., size


def spike_polygon(spike_x, elapsed):
    progress = max(0., min(1., elapsed / SPIKE_RISE_S))
    ease = 1. - (1. - progress) ** 3
    tip = 545. - 600. * ease
    half = 26. * (.55 + .45 * min(1., ease * 2.))
    mid = 545. + (tip - 545.) * .45
    return [(spike_x-half, 545.), (spike_x-half*.55, mid), (spike_x, tip),
            (spike_x+half*.55, mid), (spike_x+half, 545.)]


def enemy_body_shape(enemy, player_x):
    if not enemy.is_boss and enemy.enemy_type in normal_enemies.PROFILES:
        action = enemy.normal_action
        right = action.facing_right if action else player_x > enemy.x
        if enemy.anim_state == "attack":
            duration = normal_enemies.PROFILES[enemy.enemy_type].duration
            frame = min(15, max(0, int(enemy.anim_elapsed / duration * 16)))
            return normal_shapes.shape(enemy.enemy_type, "attack", frame, right)
        return normal_shapes.shape(enemy.enemy_type, "idle", 0, right)
    kind = (enemy.visual_type if enemy.is_boss and enemy.visual_type in hit_geometry.SHAPES
            else enemy.enemy_type)
    if (enemy.is_boss and enemy.enemy_type == "colossal_armadillo"
            and enemy.boss_phase == 1 and enemy.armadillo_state == "rolling"):
        distance = enemy.armadillo_roll_target_x - enemy.armadillo_roll_start_x
        progress = ((enemy.x - enemy.armadillo_roll_start_x) / distance
                    if abs(distance) > 1e-6 else 0.)
        frame = max(0, min(31, int(progress * 32)))
        key = f"colossal_armadillo_roll_{frame}"
        if key in hit_geometry.SHAPES:
            kind = key
    facing_right = getattr(enemy, "boss_sequence_facing_right", None)
    return hit_geometry.strips(kind, player_x > enemy.x if facing_right is None
                               else facing_right)


def authored_strike_shape(enemy, player_x, zone, hit_frame=None):
    """Clip the visible body strips to the part used by this strike."""
    if enemy.enemy_type == "obsidian_mantis":
        right = getattr(enemy, "boss_sequence_facing_right", None)
        return mantis.blade_shape(enemy.boss_sequence_key,
                                  player_x > enemy.x if right is None else right, hit_frame)
    shape = enemy_body_shape(enemy, player_x)
    l, t, r, b = hit_geometry._bounds(shape)
    w, h = r - l, b - t
    right = getattr(enemy, "boss_sequence_facing_right", None)
    if right is None:
        right = player_x > enemy.x
    if zone == "tail":
        bounds = (l, t, l + w * .36, b) if right else (r - w * .36, t, r, b)
    elif zone == "wing":
        bounds = (l, t, r, t + h * .55)
    else:
        bounds = ((r - w * .38, t + h * .22, r, t + h * .78) if right else
                  (l, t + h * .22, l + w * .38, t + h * .78))
    clipped = []
    for x0, y0, x1, y1 in shape:
        rect = (max(x0, bounds[0]), max(y0, bounds[1]),
                min(x1, bounds[2]), min(y1, bounds[3]))
        if rect[0] < rect[2] and rect[1] < rect[3]:
            clipped.append(rect)
    return tuple(clipped)


def enemy_muzzle(enemy, target_x):
    """Front edge of the visible body at its centerline."""
    right = target_x > enemy.x
    strips = enemy_body_shape(enemy, target_x)
    middle = [rect for rect in strips if rect[1] <= 0 <= rect[3]]
    if not middle:
        return enemy.x, enemy.y
    edge = max(r[2] for r in middle) if right else min(r[0] for r in middle)
    return enemy.x + edge, enemy.y
from boss_phases import BOSS_PHASES, phase_config, phase_locked, begin_depletion, advance_phase
from enemy_animation_system import (NEW_ENEMY_ANIMATIONS, begin_attack_occurrence,
                                    emit_combat_event,
                                    phase_transition_duration)
from enemy_movement import MOVEMENT_PROFILES, approach_velocity
from combat_tactics import (BossDefenseState, BossModule, InterruptibleAttack,
                            segment_circle_time)
from hull_progression import BASE_HP
import boss_progression
# SCHRITT 3: Globale BAL_*-Koeffizienten liegen zentral im BALANCE-Block
# von rpg_config.py und werden nur noch importiert (Werte identisch).
from rpg_config import (BAL_PLAYER_DMG, BAL_PLAYER_RATE,
                        drive_fire_rate_multiplier, cannon_base_damage, support_cannon_base_damage,
                        hangar_drone_count, hangar_damage_multiplier,
                        repair_regeneration, EMERGENCY_COOLING_INTERVAL_FACTOR,
                        BAL_ENEMY_HP, BAL_ENEMY_DMG, BAL_BOSS_HP,
                        BAL_CREDITS, BAL_IDLE_CREDITS,
                        BAL_LATE_STAGE_HP, BAL_LATE_STAGE_DMG,
                        ng_hp_mult, ng_dmg_mult, ng_reward_mult,   # AUFTRAG 6: NG+
                        CAMPAIGN_HP_MULT, CAMPAIGN_DMG_MULT,       # AUFTRAG 16b
                        CAMPAIGN_REWARD_MULT, CAMPAIGN_SPAWN_SPD,
                        IDLE_LIVE_CORE_CAP, TACTICAL_ABILITY_UNLOCKS) # AUFTRAG 22

ENEMY_DATA = {}
PLAYER_DATA = {}

try:
    # SCHRITT 1c: game_data.xlsx liegt neben dieser Datei - nicht mehr im
    # Arbeitsverzeichnis. So laedt das Spiel die Werte auch, wenn es aus
    # einem anderen Ordner (anderes CWD) gestartet wurde.
    wb = openpyxl.load_workbook(str(Path(__file__).parent / "game_data.xlsx"))
    ws_e = wb["Enemies"]
    headers_e = [cell.value for cell in ws_e[1]]
    for row in ws_e.iter_rows(min_row=2, values_only=True):
        if row[0]: ENEMY_DATA[row[0].lower()] = dict(zip(headers_e, row))
            
    ws_p = wb["Player"]
    for row in ws_p.iter_rows(min_row=2, values_only=True):
        if row[0]: PLAYER_DATA[row[0]] = row[1]
except Exception as e:
    print(f"⚠️ Fehler beim Laden der Excel-Datei: {e}")

# PAKET 8.2: Asset-Ordner erst neben dieser Datei, dann alter Hartpfad
# (gleiche Logik wie main._folder) - damit die lokalen Gegnerbilder in
# enemys/ greifen und der Spawn-Pool sie findet.
_BASE = os.path.dirname(os.path.abspath(__file__))


def _folder(name, old_abs):
    p = os.path.join(_BASE, name)
    if os.path.isdir(p):
        return p
    if os.path.isdir(old_abs):
        return old_abs
    return p


ENEMY_FOLDER = _folder("enemys",
                       r"C:\Users\bsahi\Desktop\corridorSlayers\DS4\enemys")

# AUFTRAG DRACHEN-HURT: Dauer der Verletz-Animation (Sekunden). Wird bei
# JEDEM Schaden auf e.hurt_t gesetzt und dort pro Frame runtergezaehlt;
# main.py spielt in der Zeit die "hurt"-Frame-Sequenz einmal durch
# (Sheet in enemys/enemy_<typ>/hurt/ oder enemys/enemy_<typ>_hurt.png).
# 0.72 s = snappy Flinzer bei typischen 8-Frame-Sheets (~11 fps effektiv).
HURT_T_S = 0.72

# PAKET 8.2 + PUNKT-4-ABGLEICH: Eingebauter Gegner-Roster als Fallback,
# falls game_data.xlsx fehlt (Distribution ohne Excel). Seit dem Abgleich
# ist er 1:1 deckungsgleich mit dem Sheet "Enemies" der game_data.xlsx -
# dieselben 16 Typen, dieselben Werte, inkl. Min_Ship_Level. Excel bleibt
# Vorrang, sobald sie existiert; der PVE88-Merge unten ist bei der
# abgeglichenen Excel eine No-Op und schuetzt nur noch gegen AELTERE
# Excel-Dateien (ohne die Spalte Min_Ship_Level / neue Typen).
# Pool-Regeln (unveraendert): Nur wer Min_Ship_Level <= Schiffslevel und
# Spawn_Weight > 0 hat UND eine Datei enemys/enemy_<key>.png besitzt,
# kommt in den Spawn-Pool (Pruefung in _spawn_single_enemy).
#   shard/husk/wraith/hive : GEPARKT (Min_Ship_Level 99 haelt sie aus
#     jedem Pool heraus - Grafiken vorhanden, Freischaltung ist eine
#     spaetere Balancing-Entscheidung, hier nur Datensatz wie zuvor im
#     alten Fallback).
#   destroyer/bomber/frigate/boss : Alt-Excel-Datensaetze OHNE Grafik -
#     spawnen nie, zaehlen aber weiterhin im nominalen Beute-Mittel
#     (stage_nominal_reward), genau wie vor dem Abgleich.
#   Idle_HP_Mult/Idle_Speed_Mult sind Alt-Excel-Datenbestand und werden
#     im Code nicht gelesen (bei carrier + allen 8 neuen Typen undefiniert).
# Skalierung: HP(w) = (Base_HP + w*HP_Add) * HP_Mult^w * BAL_ENEMY_HP
#             DMG(w) = (Base_Damage + w*Dmg_Add) * BAL_ENEMY_DMG
if not ENEMY_DATA:
    ENEMY_DATA = {
        # Swarman-Droene (magenta) - Startgegner, schnell & schwach
        "skitter": {"Base_HP": 20, "Base_Speed": 60, "Base_Damage": 5,
                    "Base_Reward": 10, "Min_Ship_Level": 1,
                    "Spawn_Weight": 60, "HP_Add_Per_Stage": 15,
                    "HP_Mult_Per_Stage": 1.08, "Speed_Add_Per_Stage": 2,
                    "Damage_Add_Per_Stage": 2, "Idle_HP_Mult": 0.3,
                    "Idle_Speed_Mult": 0.5, "Idle_Reward_Mult": 1.0},
        # Void Lancer - normaler Gegner (Excel-Stand; der ALTE Fallback
        # behandelte lancer als Stufe-15-Boss, seit PAKET 8.8 laufen die
        # Bosse ueber BOSS_DATA - lancer ist seitdem wieder regulier).
        "lancer": {"Base_HP": 80, "Base_Speed": 30, "Base_Damage": 15,
                   "Base_Reward": 25, "Min_Ship_Level": 1,
                   "Spawn_Weight": 20, "HP_Add_Per_Stage": 40,
                   "HP_Mult_Per_Stage": 1.1, "Speed_Add_Per_Stage": 1,
                   "Damage_Add_Per_Stage": 3, "Idle_HP_Mult": 0.4,
                   "Idle_Speed_Mult": 0.6, "Idle_Reward_Mult": 1.2},
        # Interceptor - basis der Boss-Stufe 5 (TARNJAEGER, eigene Werte
        # in BOSS_DATA); hier die regulier-Excel-Zeile
        "interceptor": {"Base_HP": 40, "Base_Speed": 80, "Base_Damage": 8,
                        "Base_Reward": 15, "Min_Ship_Level": 1,
                        "Spawn_Weight": 10, "HP_Add_Per_Stage": 20,
                        "HP_Mult_Per_Stage": 1.09, "Speed_Add_Per_Stage": 3,
                        "Damage_Add_Per_Stage": 2, "Idle_HP_Mult": 0.35,
                        "Idle_Speed_Mult": 0.6, "Idle_Reward_Mult": 1.1},
        # Alt-Excel-Datensatz OHNE Grafik (spawn nie, nur Beute-Mittel)
        "destroyer": {"Base_HP": 150, "Base_Speed": 20, "Base_Damage": 25,
                      "Base_Reward": 50, "Min_Ship_Level": 1,
                      "Spawn_Weight": 5, "HP_Add_Per_Stage": 60,
                      "HP_Mult_Per_Stage": 1.12, "Speed_Add_Per_Stage": 0.5,
                      "Damage_Add_Per_Stage": 5, "Idle_HP_Mult": 0.3,
                      "Idle_Speed_Mult": 0.4, "Idle_Reward_Mult": 1.5},
        # Gruener Kreuzer - schwerer Trefferblock (Elite-Gegner, PVE88)
        "carrier": {"Base_HP": 190, "Base_Speed": 22, "Base_Damage": 15,
                    "Base_Reward": 58, "Min_Ship_Level": 8,
                    "Spawn_Weight": 8, "HP_Add_Per_Stage": 24,
                    "HP_Mult_Per_Stage": 1.06, "Speed_Add_Per_Stage": 0.15,
                    "Damage_Add_Per_Stage": 2.0, "Idle_Reward_Mult": 1.15},
        # Alt-Excel-Datensatz OHNE Grafik (spawn nie, nur Beute-Mittel)
        "bomber": {"Base_HP": 60, "Base_Speed": 40, "Base_Damage": 20,
                   "Base_Reward": 30, "Min_Ship_Level": 1,
                   "Spawn_Weight": 8, "HP_Add_Per_Stage": 30,
                   "HP_Mult_Per_Stage": 1.09, "Speed_Add_Per_Stage": 1,
                   "Damage_Add_Per_Stage": 4, "Idle_HP_Mult": 0.35,
                   "Idle_Speed_Mult": 0.5, "Idle_Reward_Mult": 1.2},
        # Alt-Excel-Datensatz OHNE Grafik (spawn nie, nur Beute-Mittel)
        "frigate": {"Base_HP": 100, "Base_Speed": 35, "Base_Damage": 12,
                    "Base_Reward": 40, "Min_Ship_Level": 1,
                    "Spawn_Weight": 6, "HP_Add_Per_Stage": 50,
                    "HP_Mult_Per_Stage": 1.11, "Speed_Add_Per_Stage": 1.5,
                    "Damage_Add_Per_Stage": 3, "Idle_HP_Mult": 0.3,
                    "Idle_Speed_Mult": 0.5, "Idle_Reward_Mult": 1.4},
        # Alt-Excel-Datensatz OHNE Grafik; ECHTE Bosse laufen ueber
        # BOSS_DATA (Stufe 5/10/15), dieser Schluessel ist nur Reserve
        "boss": {"Base_HP": 500, "Base_Speed": 15, "Base_Damage": 50,
                 "Base_Reward": 150, "Min_Ship_Level": 1,
                 "Spawn_Weight": 1, "HP_Add_Per_Stage": 200,
                 "HP_Mult_Per_Stage": 1.15, "Speed_Add_Per_Stage": 0.5,
                 "Damage_Add_Per_Stage": 10, "Idle_HP_Mult": 0.1,
                 "Idle_Speed_Mult": 0.3, "Idle_Reward_Mult": 2.0},
        # PVE88-TYPEN (steht 1:1 auch in game_data.xlsx):
        # Insektenbrut - flotter Nahkaempfer, mittlere Huelle
        "stalker": {"Base_HP": 48, "Base_Speed": 78, "Base_Damage": 9,
                    "Base_Reward": 24, "Min_Ship_Level": 4,
                    "Spawn_Weight": 15, "HP_Add_Per_Stage": 11,
                    "HP_Mult_Per_Stage": 1.05, "Speed_Add_Per_Stage": 0.5,
                    "Damage_Add_Per_Stage": 1.5, "Idle_Reward_Mult": 1.0},
        # Qualle - langsam, tanky, treibt heran
        "medusa": {"Base_HP": 110, "Base_Speed": 30, "Base_Damage": 11,
                   "Base_Reward": 38, "Min_Ship_Level": 6,
                   "Spawn_Weight": 11, "HP_Add_Per_Stage": 17,
                   "HP_Mult_Per_Stage": 1.06, "Speed_Add_Per_Stage": 0.2,
                   "Damage_Add_Per_Stage": 1.7, "Idle_Reward_Mult": 1.1},
        # Cthulhu-Auge - spaeter Haertling, hoher Schaden
        "eye": {"Base_HP": 150, "Base_Speed": 42, "Base_Damage": 17,
                "Base_Reward": 52, "Min_Ship_Level": 10,
                "Spawn_Weight": 8, "HP_Add_Per_Stage": 22,
                "HP_Mult_Per_Stage": 1.06, "Speed_Add_Per_Stage": 0.3,
                "Damage_Add_Per_Stage": 2.3, "Idle_Reward_Mult": 1.15},
        # Kristallkluft - sehr tanky, sehr langsam (Endgame-Block)
        "crystal": {"Base_HP": 260, "Base_Speed": 16, "Base_Damage": 13,
                    "Base_Reward": 70, "Min_Ship_Level": 12,
                    "Spawn_Weight": 6, "HP_Add_Per_Stage": 30,
                    "HP_Mult_Per_Stage": 1.07, "Speed_Add_Per_Stage": 0.1,
                    "Damage_Add_Per_Stage": 2.0, "Idle_Reward_Mult": 1.2},
        # AUFTRAG 21: FREIGESCHALTET (waren geparkt mit Min_Ship_Level 99).
        # Sektor-10-13-Gate = sie erscheinen natuerlich im Endgame
        # (Sektor 5-8); Sektor 1-4-Erst-Spiele (Schiff < 10) bleiben
        # unveraendert - Pool und Seed-Paarungen identisch zum Vorbild.
        # Kristall-Abfangjaeger (gruen, Asteroidenguertel-Palette)
        "shard": {"Base_HP": 30, "Base_Speed": 72, "Base_Damage": 6,
                  "Base_Reward": 26, "Min_Ship_Level": 10,
                  "Spawn_Weight": 20, "HP_Add_Per_Stage": 8,
                  "HP_Mult_Per_Stage": 1.05, "Speed_Add_Per_Stage": 0.5,
                  "Damage_Add_Per_Stage": 1.4, "Idle_Reward_Mult": 1.0},
        # Tarnkopf-Dart (violett, Dunkler-Sektor-Palette)
        "wraith": {"Base_HP": 40, "Base_Speed": 95, "Base_Damage": 8,
                   "Base_Reward": 32, "Min_Ship_Level": 11,
                   "Spawn_Weight": 14, "HP_Add_Per_Stage": 9,
                   "HP_Mult_Per_Stage": 1.05, "Speed_Add_Per_Stage": 0.6,
                   "Damage_Add_Per_Stage": 1.6, "Idle_Reward_Mult": 1.1},
        # Panzerkanonenboot (magenta-rot, Raumstation-Palette)
        "husk": {"Base_HP": 64, "Base_Speed": 36, "Base_Damage": 10,
                 "Base_Reward": 40, "Min_Ship_Level": 12,
                 "Spawn_Weight": 16, "HP_Add_Per_Stage": 14,
                 "HP_Mult_Per_Stage": 1.06, "Speed_Add_Per_Stage": 0.3,
                 "Damage_Add_Per_Stage": 1.8, "Idle_Reward_Mult": 1.05},
        # Bio-Traeger (biolumineszent gruen, Feindsignale-Palette)
        "hive": {"Base_HP": 130, "Base_Speed": 24, "Base_Damage": 13,
                 "Base_Reward": 60, "Min_Ship_Level": 13,
                 "Spawn_Weight": 8, "HP_Add_Per_Stage": 20,
                 "HP_Mult_Per_Stage": 1.07, "Speed_Add_Per_Stage": 0.2,
                 "Damage_Add_Per_Stage": 2.2, "Idle_Reward_Mult": 1.15},
    }


# PAKET 8.8: NEUE GEGNER AUS DEN ALTEN BOSS-GRAFIKEN DES NUTZERS.
# Die Grafiken (enemys/enemy_<key>.png) liefert der Nutzer - sie waren
# bisher nirgends registriert. PUNKT-4-ABGLEICH: Diese 5 Typen stehen
# jetzt 1:1 auch in game_data.xlsx (Sheet Enemies, inkl. carrier auf
# diesem Stand statt der alten Alt-Excel-Zeile) - bei der abgeglichenen
# Excel ist der update() unten eine No-Op (Werte identisch); er bleibt
# als Schutz aktiv, falls eine AELTERE game_data.xlsx (ohne die Spalte
# Min_Ship_Level oder ohne diese Zeilen) eingesetzt wird.
PVE88_ROSTER = {
    # Insektenbrut - flotter Nahkaempfer, mittlere Huelle
    "stalker": {"Base_HP": 48, "Base_Speed": 78, "Base_Damage": 9,
                "Base_Reward": 24, "Min_Ship_Level": 4,
                "Spawn_Weight": 15, "HP_Add_Per_Stage": 11,
                "HP_Mult_Per_Stage": 1.05, "Speed_Add_Per_Stage": 0.5,
                "Damage_Add_Per_Stage": 1.5, "Idle_Reward_Mult": 1.0},
    # Qualle - langsam, tanky, treibt heran
    "medusa": {"Base_HP": 110, "Base_Speed": 30, "Base_Damage": 11,
               "Base_Reward": 38, "Min_Ship_Level": 6,
               "Spawn_Weight": 11, "HP_Add_Per_Stage": 17,
               "HP_Mult_Per_Stage": 1.06, "Speed_Add_Per_Stage": 0.2,
               "Damage_Add_Per_Stage": 1.7, "Idle_Reward_Mult": 1.1},
    # Gruener Kreuzer - schwerer Trefferblock (Elite-Gegner)
    "carrier": {"Base_HP": 190, "Base_Speed": 22, "Base_Damage": 15,
                "Base_Reward": 58, "Min_Ship_Level": 8,
                "Spawn_Weight": 8, "HP_Add_Per_Stage": 24,
                "HP_Mult_Per_Stage": 1.06, "Speed_Add_Per_Stage": 0.15,
                "Damage_Add_Per_Stage": 2.0, "Idle_Reward_Mult": 1.15},
    # Cthulhu-Auge - spaeter Haertling, hoher Schaden
    "eye": {"Base_HP": 150, "Base_Speed": 42, "Base_Damage": 17,
            "Base_Reward": 52, "Min_Ship_Level": 10,
            "Spawn_Weight": 8, "HP_Add_Per_Stage": 22,
            "HP_Mult_Per_Stage": 1.06, "Speed_Add_Per_Stage": 0.3,
            "Damage_Add_Per_Stage": 2.3, "Idle_Reward_Mult": 1.15},
    # Kristallkluft - sehr tanky, sehr langsam (Endgame-Block)
    "crystal": {"Base_HP": 260, "Base_Speed": 16, "Base_Damage": 13,
                "Base_Reward": 70, "Min_Ship_Level": 12,
                "Spawn_Weight": 6, "HP_Add_Per_Stage": 30,
                "HP_Mult_Per_Stage": 1.07, "Speed_Add_Per_Stage": 0.1,
                "Damage_Add_Per_Stage": 2.0, "Idle_Reward_Mult": 1.2},
}
ENEMY_DATA.update(PVE88_ROSTER)

# ----------------------------------------------------------------------
# AUFTRAG 21: Angriffstuning und Spezialmuster der Normalgegner.
# Bewegungsarten und Bewegungsparameter sind getrennt und zentral in
# enemy_movement.py abgelegt; diese Tabelle enthält nur Feuerwerte/Muster.
#   * die vier neu freigeschalteten Typen je ein EIGENES Angriffs-
#     muster: shard = Zickzack + Doppelschuss, wraith = Phasen-DASH,
#     husk = KAMIKAZE-Rammstoss (fliegt bis zur Festung durch),
#     hive = Faecher-Salve (3 Projektile).
# Bestandstypen bleiben bewusst NAH am bisherigen Charakter (Feuerraten
# um den alten 1.5-3.0 s-Band), damit die
# Sektor 1-5-Balance nicht kippt (Simulation beweist es).
ENEMY_BEHAVIOR = {
    #            cooldown range    projectile speed/size
    "skitter":     dict(cd=(1.1, 2.0), proj_speed=270.0, proj_size=4),
    "lancer":      dict(cd=(1.6, 3.0), proj_speed=240.0, proj_size=5),
    "interceptor": dict(cd=(1.3, 2.4), proj_speed=300.0, proj_size=4),
    "bomber":      dict(cd=(1.8, 3.2), proj_speed=210.0, proj_size=7),
    "frigate":     dict(cd=(1.7, 3.1), proj_speed=250.0, proj_size=5),
    "destroyer":   dict(cd=(2.0, 3.4), proj_speed=230.0, proj_size=7),
    "stalker":     dict(cd=(1.2, 2.3), proj_speed=280.0, proj_size=4),
    "medusa":      dict(cd=(1.5, 2.9), proj_speed=220.0, proj_size=5),
    "carrier":     dict(cd=(1.9, 3.3), proj_speed=240.0, proj_size=6),
    "eye":         dict(cd=(1.4, 2.7), proj_speed=290.0, proj_size=5),
    "crystal":     dict(cd=(1.8, 3.2), proj_speed=230.0, proj_size=6),
    # --- AUFTRAG 21: die vier freigeschalteten Typen mit EIGENEM Muster ---
    "shard":       dict(cd=(1.0, 1.8), proj_speed=330.0, proj_size=4,
                        pattern="zigzag"),     # Zickzack + Doppelschuss
    "wraith":      dict(cd=(1.3, 2.5), proj_speed=310.0, proj_size=4,
                        pattern="dash"),       # Phasen-DASH Richtung Festung
    "husk":        dict(cd=(1.7, 3.0), proj_speed=250.0, proj_size=6,
                        pattern="kamikaze"),   # Rammt bis zur Festung
    "hive":        dict(cd=(2.2, 3.6), proj_speed=230.0, proj_size=5,
                        pattern="fan"),        # 3er-Faecher-Salve
}

# Legacy non-campaign projectile types. Active normal enemies are owned by
# normal_enemy_combat and never run this volley path.
ENEMY_ATTACKS = {
    "bomber": dict(projectile="rocket", count=1, spread=0, motion="straight", impact=34),
    "frigate": dict(projectile="plasma", count=3, spread=16, motion="straight"),
    "destroyer": dict(projectile="rocket", count=2, spread=12, motion="straight", impact=42),
}

# FX-Palette je Typ (Treffer-Glitzer + Explosionsfarbe) - passend zur
# vorhandenen Sprite-Palette, keine neuen Assets:
ENEMY_FX_COL = {
    "skitter": (170, 255, 120), "lancer": (255, 210, 90),
    "interceptor": (130, 200, 255), "bomber": (255, 120, 60),
    "frigate": (150, 220, 170), "destroyer": (255, 90, 70),
    "stalker": (200, 255, 110), "medusa": (255, 140, 220),
    "carrier": (120, 255, 150), "eye": (255, 70, 110),
    "crystal": (110, 220, 255), "shard": (140, 255, 190),
    "husk": (255, 110, 200), "wraith": (190, 120, 255),
    "hive": (120, 255, 140), "boss": (255, 170, 0),
}

# PAKET 8.8: BOSSE. Vorher gab es nur DEN Einen Boss (Stufe 15, lancer,
# HP x0.7 abgeschwaecht, EIN gezielter Schuss alle 1,5-3 s) - bei
# Endgame-DPS tot in Sekunden ("Der Boss ist viel zu einfach"). Jetzt:
#   Stufe 5  - TARNJAEGER   (interceptor, 3er-Fächer, schnell)
#   Stufe 10 - SCHLACHTSCHIFF (brute, 5er-Fächer + Schwerer Schuss)
#   Stufe 15 - EISDRACHE    (dragon, 5er-Fächer, WUT-Phase unter 50 %)
# Jeder Boss: Panzerung (dr = prozentuale Schadensreduktion), eigenes
# Feuer-Muster (_boss_shoot), hoher Schaden, fette Beute.
BOSS_DATA = {
    # AUFTRAG 16 (2. DURCHLAUF): KAMPAGNE 1 MIT SCHIFF L4-5 SCHAFFBAR.
    # Nutzer: "Bereits Kampagne 1 verlangt praktisch ein Schiff auf
    # Level 7 und vergleichbar hoch gelevelte Module." Ursache: die
    # Boss-HP wuchsen mit hp_mult^Stufe unabhaengig vom Sektor - Stufe
    # 10/15 verlangten Schiff L8-12 (siehe alte Simulator-Profile).
    # Neu (Simulation tools/simulate_boss.py + simulate_campaign.py,
    # passives Ausweich-Modell):
    #   Stufe 5  TARNJAEGER    : unveraendert - Schiff 4 gewinnt sicher
    #   Stufe 10 SCHLACHTSCHIFF: HP 2600->1500, dmg 42->26
    #                            Schiff 4-5 gewinnt, knapp-Prof. "hart"
    #   Stufe 15 EISDRACHE     : HP 2600-> 700, dmg 55->28
    #                            Schiff 4-5 gewinnt (Finale ~25-30 s TTK)
    # Zusaetzlich unterliegen Atem/Bomben/Spiesse jetzt BAL_ENEMY_DMG
    # (siehe _boss_fx_dmg) und Sektor 2-5 skalieren mit CAMPAIGN_*_MULT
    # (rpg_config) - jede weitere Kampagne wird spuerbar schwerer.
    5:  {"type": "interceptor", "name": "TARNJÄGER",
         "base_hp": 950, "hp_mult": 1.18, "dr": 0.10, "speed": 34,
         "damage": 24, "reward": 200, "col": (176, 120, 255)},
    10: {"type": "brute", "name": "SCHLACHTSCHIFF",
         "base_hp": 1500, "hp_mult": 1.18, "dr": 0.15, "speed": 26,
         "damage": 26, "reward": 400, "col": (255, 80, 60)},
    15: {"type": "dragon", "name": "EISDRACHE",
         "base_hp": 700, "hp_mult": 1.18, "dr": 0.20, "speed": 30,
         "damage": 26, "reward": 750, "col": (130, 225, 255)},
}

# Feuer-Muster je Boss-TYP (Typen sind exklusiv den Bossen vorbehalten):
#   fan      : Projektile je Salve (Winkel-Fächer um das Schiff)
#   spread   : Fächer-Gesamtwinkel in Grad
#   cadence  : Sekunden pro Salve (Zufall zwischen min/max)
#   b_speed  : Projektil-Tempo (normal: 250)
#   heavy    : jeder 3. Salve zusaetzlich ein SCHWERER gezielter Schuss
BOSS_TYPE_CFG = {
    "interceptor": {"pattern": "fan", "fan": 3, "spread": 26.0,
                    "cadence": (1.15, 1.6), "b_speed": 290.0,
                    "size": 6, "heavy": False,
                    "extra_attacks": (3,), "attack_range": 720.0},
    # AUFTRAG 16b: SCHLACHTSCHIFF/EISDRACHE - Salvenpausen vergroessert
    # (vorher 1.5-2.1 / 1.5-2.0). Grund: im passiven Ausweich-Modell lag
    # die erlittene Dauerlast knapp ueber der Ueberlebenszeit von
    # Schiff-4-Profilen; mit laengeren Pausen gewinnt Reaktivieren
    # (Reparatur-Drohnen) die Kante zurueck, das Angriffsmuster bleibt.
    "brute":        {"pattern": "fan", "fan": 5, "spread": 55.0,
                     "cadence": (1.9, 2.6), "b_speed": 265.0,
                     "size": 7, "heavy": True,
                     "extra_attacks": (2,), "attack_range": 720.0},
    "dragon":       {"pattern": "fan", "fan": 5, "spread": 60.0,
                     "cadence": (1.9, 2.5), "b_speed": 275.0,
                     "size": 7, "heavy": True,
                     "extra_attacks": (2, 3), "attack_range": 760.0},
    # Neue Boss-Archetypen: jeder verwendet ein eigenes Projektilmuster,
    # Tempo und Zusatzangriff. Die drei Legacy-Archetypen bleiben erhalten.
    "astral_centaur": {"pattern": "fan", "fan": 4, "spread": 34.0,
        "cadence": (1.7, 2.2), "b_speed": 260.0, "size": 6,
        "heavy": False, "extra_attacks": (), "attack_range": 700.0},
    "colossal_armadillo": {"pattern": "aimed", "fan": 1, "spread": 12.0,
        "cadence": (2.5, 3.2), "b_speed": 205.0, "size": 11,
        "heavy": True, "extra_attacks": (), "attack_range": 620.0},
    "corrupted_gryphon": {"pattern": "fan", "fan": 3, "spread": 22.0,
        "cadence": (1.05, 1.45), "b_speed": 330.0, "size": 5,
        "heavy": True, "extra_attacks": (), "attack_range": 720.0},
    "dreadmaw_behemoth": {"pattern": "fan", "fan": 7, "spread": 68.0,
        "cadence": (2.4, 3.0), "b_speed": 220.0, "size": 8,
        "heavy": True, "extra_attacks": (2,), "attack_range": 680.0},
    "obsidian_mantis": {"pattern": "cross", "fan": 4, "spread": 90.0,
        "cadence": (1.8, 2.4), "b_speed": 300.0, "size": 6,
        "heavy": False, "extra_attacks": (3,), "attack_range": 700.0},
    "primordial_serpent": {"pattern": "wave", "fan": 5, "spread": 52.0,
        "cadence": (1.45, 1.95), "b_speed": 250.0, "size": 6,
        "heavy": False, "extra_attacks": (), "attack_range": 740.0},
    "shadow_weave": {"pattern": "spiral", "fan": 6, "spread": 360.0,
        "cadence": (1.65, 2.1), "b_speed": 275.0, "size": 5,
        "heavy": False, "extra_attacks": (3,), "attack_range": 680.0},
    # Spire Walker is driven by its dedicated charged-weapon state machine.
    # Generic salvos and legacy ice spikes are intentionally disabled here.
    "spire_walker": {"pattern": "aimed", "fan": 1, "spread": 8.0,
        "cadence": (2.8, 3.5), "b_speed": 185.0, "size": 12,
        "heavy": False, "extra_attacks": (), "attack_range": 640.0},
    "void_lurker": {"pattern": "radial", "fan": 8, "spread": 360.0,
        "cadence": (2.25, 2.8), "b_speed": 235.0, "size": 6,
        "heavy": False, "extra_attacks": (2,), "attack_range": 720.0},
}


def _boss_attack(name, pattern, projectile, count, spread, windup,
                 waves, wave_gap, recovery, cooldown, damage_mult=1.0,
                 speed_mult=1.0, size_add=0, motion="straight"):
    return {"name": name, "pattern": pattern, "projectile": projectile,
            "count": count, "spread": spread, "windup": windup,
            "waves": waves, "wave_gap": wave_gap, "recovery": recovery,
            "cooldown": cooldown, "damage_mult": damage_mult,
            "speed_mult": speed_mult, "size_add": size_add,
            "motion": motion}


# Two visibly telegraphed primary attacks per non-dragon boss. These are
# executed by PvECombat.update; `pattern` selects projectile trajectories,
# while timing fields define wind-up, repeated active waves, recovery and rest.
BOSS_ATTACKS = {
    "interceptor": (
        _boss_attack("target_lances", "aimed", "laser", 1, 0, .42, 3, .24, .55, (1.15, 1.5), .72, 1.2),
        _boss_attack("violet_fan", "fan", "plasma", 5, 42, .66, 1, .1, .65, (1.65, 2.0), .78),
    ),
    "brute": (
        _boss_attack("siege_rockets", "aimed", "rocket", 2, 10, .9, 2, .48, .85, (1.8, 2.2), 1.2, .78, 3),
        _boss_attack("heavy_ring", "radial", "plasma", 8, 360, .72, 1, .1, .9, (2.0, 2.4), .92, .86, 2),
    ),
    "astral_centaur": (
        _boss_attack("astral_lances", "aimed", "laser", 1, 0, .52, 3, .26, .55, (1.25, 1.6), .74, 1.25),
        _boss_attack("starfall_fan", "fan", "ice", 7, 80, .78, 1, .1, .72, (1.8, 2.2), .82, .92),
    ),
    # This archetype has a body-driven, telegraphed roll instead of the
    # generic projectile salvos used by the other bosses.
    "colossal_armadillo": (),
    "corrupted_gryphon": (
        _boss_attack("talon_dive", "aimed", "needle", 3, 12, .34, 2, .2, .45, (1.05, 1.35), .68, 1.25),
        _boss_attack("wing_sweep", "fan", "plasma", 9, 104, .6, 1, .1, .55, (1.45, 1.8), .62, 1.08),
    ),
    "dreadmaw_behemoth": (
        _boss_attack("maw_barrage", "fan", "rocket", 5, 44, .78, 2, .42, .9, (1.8, 2.2), .95, .78, 2),
        _boss_attack("shock_ring", "radial", "pulse", 9, 360, .66, 1, .1, .85, (2.1, 2.5), .9, .8, 2),
    ),
    "obsidian_mantis": (
        _boss_attack("cross_lasers", "cross", "laser", 4, 90, .62, 2, .38, .62, (1.55, 1.9), .74, 1.05),
        _boss_attack("scissor_shards", "fan", "shard", 6, 58, .48, 2, .3, .65, (1.8, 2.2), .8, 1.0),
    ),
    "primordial_serpent": (
        _boss_attack("serpent_wave", "wave", "plasma", 7, 74, .58, 2, .34, .62, (1.45, 1.8), .7, .92, 0, "sine"),
        _boss_attack("coil_orbs", "aimed", "orb", 3, 16, .72, 1, .1, .7, (1.7, 2.1), .86, .78, 1, "homing"),
    ),
    "shadow_weave": (
        _boss_attack("web_spiral", "spiral", "shard", 9, 360, .55, 2, .34, .68, (1.45, 1.8), .65, .95),
        _boss_attack("void_mines", "fan", "orb", 5, 62, .8, 1, .1, .8, (1.9, 2.3), .96, .7, 2, "sine"),
    ),
    "spire_walker": (),
    "void_lurker": (
        _boss_attack("seeking_void", "aimed", "orb", 4, 22, .72, 2, .4, .8, (1.75, 2.1), .76, .72, 2, "homing"),
        _boss_attack("eclipse_burst", "radial", "ice", 10, 360, .58, 2, .42, .75, (1.95, 2.35), .72, .95),
    ),
}

# AUFTRAG 19 (PUNKT 2): Eigenstaendige Boss-Belegung der SEKTOREN 6-8.
# Sektor 1-5 bleiben bei BOSS_DATA (unveraendert). Fuer 6-8 wird dieselbe
# Drei-Bosse-Struktur (Stufe 5/10/15) mit den VORHANDENEN drei Boss-Typen
# (interceptor/brute/dragon, gleiche Grafiken und Feuer-Muster) in neuer
# Reihenfolge und mit eigenen Namen/Werten gefuert - keine neuen Assets.
# Die HP stehen in boss_progression_data.json. Die alten Basiswerte bleiben
# als Referenz fuer den Vergleich mit der vorherigen Kurve erhalten.
#   Sektor 6 "DER RISS":     St5 SPLITTERJAEGER / St10 RINGKREUZER /
#                            St15 ABYSSDRACHE
#   Sektor 7 "NEBELKERN":    St5 NEBELBOLLWERK / St10 NEBELDRACHE /
#                            St15 SPLITTERKOENIG (schnelles Finale)
#   Sektor 8 "KERNWELT":     St5 KERNBRUT / St10 SCHWARMHEROLD /
#                            St15 KERNHERRSCHER (gepanzertes Finale)
BOSS_SECTOR_DATA = {
    6: {
        5:  {"type": "astral_centaur", "name": "ASTRALKENTAUR",
             "base_hp": 1050, "hp_mult": 1.18, "dr": 0.12, "speed": 30,
             "damage": 28, "reward": 300, "col": (110, 190, 255)},
        10: {"type": "colossal_armadillo", "name": "KOLLOSS-PANZER",
             "base_hp": 850, "hp_mult": 1.18, "dr": 0.22, "speed": 21,
             "damage": 34, "reward": 620, "col": (180, 210, 110)},
        15: {"type": "corrupted_gryphon", "name": "KORRUPTER GREIF",
             "base_hp": 900, "hp_mult": 1.18, "dr": 0.24, "speed": 38,
             "damage": 34, "reward": 1100, "col": (190, 110, 245)},
    },
    7: {
        5:  {"type": "dreadmaw_behemoth", "name": "DREADMAW",
             "base_hp": 1100, "hp_mult": 1.18, "dr": 0.16, "speed": 22,
             "damage": 32, "reward": 380, "col": (220, 105, 65)},
        10: {"type": "obsidian_mantis", "name": "OBSIDIANMANTIS",
             "base_hp": 800, "hp_mult": 1.18, "dr": 0.22, "speed": 36,
             "damage": 34, "reward": 720, "col": (190, 90, 130)},
        15: {"type": "primordial_serpent", "name": "UR-SERPENT",
             "base_hp": 1050, "hp_mult": 1.18, "dr": 0.25, "speed": 28,
             "damage": 36, "reward": 1250, "col": (120, 220, 165)},
    },
    8: {
        5:  {"type": "shadow_weave", "name": "SCHATTENWEBER",
             "base_hp": 850, "hp_mult": 1.18, "dr": 0.18, "speed": 34,
             "damage": 35, "reward": 460, "col": (185, 120, 245)},
        10: {"type": "spire_walker", "name": "TURMWANDLER",
             "base_hp": 750, "hp_mult": 1.18, "dr": 0.24, "speed": 20,
             "damage": 40, "reward": 900, "col": (255, 185, 85)},
        15: {"type": "void_lurker",
             "name": "LEERENHERRSCHER",
             "base_hp": 950, "hp_mult": 1.18, "dr": 0.30, "speed": 28,
             "damage": 42, "reward": 1700, "col": (140, 185, 255)},
    },
}

# Sectors 9–15 reuse the earlier encounter slots. Blend the slot value with
# the assigned boss's established damage reference.
BOSS_ARCHETYPE_DAMAGE = {
    cfg["type"]: cfg["damage"]
    for sector in (6, 7, 8) for cfg in BOSS_SECTOR_DATA[sector].values()
}


def _with_boss_damage_reference(cfg, campaign, reference_type=None):
    # Keep the frozen slot's original damage reference when its archetype changes.
    reference_type = reference_type or cfg["type"]
    if campaign >= 9 and reference_type in BOSS_ARCHETYPE_DAMAGE:
        damage = damage_balance.late_boss_base_damage(
            BOSS_DATA[15]["damage"], BOSS_ARCHETYPE_DAMAGE[reference_type])
        return dict(cfg, damage=damage)
    return cfg


def boss_cfg_for(campaign_id, stage_id):
    """Resolve the planet's boss archetype while retaining its tuned stats."""
    st = int(stage_id)
    campaign = max(1, int(campaign_id))
    sec = BOSS_SECTOR_DATA.get(campaign)
    base = sec.get(st) if sec and st in sec else BOSS_DATA.get(st)
    if not base:
        return base
    assigned_type = campaign_system.boss_type_for(campaign, st)
    if not assigned_type:
        return None
    row = boss_progression.ENCOUNTERS.get(f"{campaign}/{st}", {})
    reference_type = row.get("balance_reference_type", assigned_type)
    if assigned_type == base["type"]:
        return _with_boss_damage_reference(base, campaign, reference_type)
    labels = {
        "astral_centaur": "ASTRALKENTAUR", "colossal_armadillo": "KOLLOSS-PANZER",
        "corrupted_gryphon": "KORRUPTER GREIF", "dreadmaw_behemoth": "DREADMAW",
        "obsidian_mantis": "OBSIDIANMANTIS", "primordial_serpent": "UR-SERPENT",
        "shadow_weave": "SCHATTENWEBER", "spire_walker": "TURMWANDLER",
        "void_lurker": "LEERENHERRSCHER", "dragon": "EISDRACHE",
    }
    tuned = dict(base)
    tuned.update(type=assigned_type, name=labels.get(assigned_type, assigned_type.upper()),
                 col=ENEMY_FX_COL.get(assigned_type, base["col"]))
    tuned["dr"] = {"interceptor": .10, "brute": .15, "astral_centaur": .17, "colossal_armadillo": .31,
                   "corrupted_gryphon": .12, "dreadmaw_behemoth": .24,
                   "obsidian_mantis": .19, "primordial_serpent": .22,
                   "shadow_weave": .15, "spire_walker": .33,
                   "void_lurker": .28, "dragon": .20}.get(assigned_type, base["dr"])
    tuned["speed"] = {"interceptor": 24, "brute": 26, "astral_centaur": 34, "colossal_armadillo": 22,
                      "corrupted_gryphon": 40, "dreadmaw_behemoth": 24,
                      "obsidian_mantis": 37, "primordial_serpent": 29,
                      "shadow_weave": 35, "spire_walker": 21,
                      "void_lurker": 29, "dragon": 30}.get(assigned_type, base["speed"])
    return _with_boss_damage_reference(tuned, campaign, reference_type)

# PAKET 8.8a: TREFFERRADIUS der Bosse. Die Bosse sind fuer die Praesenz
# deutlich groesser gezeichnet (ENEMY_IMG_W in main.py: 150/195/235) -
# die alte Starre-Zone von 30 waere nur noch ein Punkt in der Mitte.
# Die Trefferzone waechst mit: groesseres Ziel, fairer Treffwechsel.
# Normal-Gegner bleiben bei 30.
# HOTFIX A2 (nachgezogen): Der Eisdrache wurde auf 300 Pixel Breite
# vergroessert (ENEMY_IMG_W dragon 235 -> 300 in main.py). Damit die
# Trefferzone mitwaechst, gilt der A2-Wert 75 (statt 60).
# AUFTRAG DRACHE-GROSS: Eisdrache 300 -> 460 in main.py (neue Idle-
# Animation aus enemys/enemy_dragon/idle/). Trefferzone waechst
# proportional mit: 75 -> 110 (gleiches Verhaeltnis zur Breite).
BOSS_HIT_R = {"interceptor": 46, "brute": 54, "dragon": 110,
              "astral_centaur": 80, "colossal_armadillo": 90,
              "corrupted_gryphon": 82, "dreadmaw_behemoth": 100,
              "obsidian_mantis": 84, "primordial_serpent": 105,
              "shadow_weave": 84, "spire_walker": 84,
              "void_lurker": 94, "lich_dragon": 105}

# Colossal Armadillo's attack cycle is authored independently of the generic
# projectile boss tables.  Damage multipliers are applied after its existing
# archetype DR and other boss defenses in _apply_enemy_damage.
ARMADILLO_COMBAT = {
    "closed_damage_multiplier": 0.35,
    "rolling_damage_multiplier": 0.65,
    "recovery_damage_multiplier": 1.5,
    "closed_duration": 2.2,
    "windup_duration": 1.5,
    "roll_duration": 0.9,
    "recovery_duration": 3.0,
    "return_speed": 300.0,
    "target_offset": 110.0,
    "contact_radius_x": BOSS_HIT_R["colossal_armadillo"] + 30.0,
    "contact_radius_y": 92.0,
}

# Spire Walker's fixed encounter HP is used only when these components are
# configured at spawn.  They are independent hit pools; they never consume
# body HP and their destruction permanently changes this encounter's weapon.
SPIRE_WALKER_COMBAT = {
    "module_hp_fraction": 0.10,
    # Idle frame 313x389: the two visible ball-joints center at about
    # (-67,+14), y=-83 from the canvas center. Runtime art width is 135 px.
    "generator_left_offset_x": -29.0,
    "generator_right_offset_x": 6.0,
    "generator_offset_y": -36.0,
    "module_radius": 15.0,
    "single_generator_weapon_multiplier": 0.60,
    "depowered_body_damage_multiplier": 1.25,
    "charge_seconds": 2.0,
    "emp_window_start": 0.45,
    "emp_window_end": 1.55,
    "weapon_damage_multiplier": 1.55,
    "weapon_length": 760.0,
    "weapon_width": 22.0,
    "weapon_active_seconds": 0.32,
    "weapon_recovery_seconds": 1.25,
    "weapon_cooldown_seconds": 3.0,
    "first_weapon_delay": 0.65,
    "stomp_telegraph_seconds": 0.85,
    "stomp_radius": 62.0,
    "stomp_damage_multiplier": 0.55,
    "stomp_recovery_seconds": 1.35,
    "stomp_cooldown_seconds": 3.8,
    "player_collision_radius": 24.0,
}


def spire_generator_count(enemy):
    return sum(1 for module in getattr(enemy, "boss_modules", ())
               if module.component_id.startswith("spire_generator_")
               and not module.destroyed and module.attackable)


def spire_weapon_damage_multiplier(enemy):
    count = spire_generator_count(enemy)
    return (1.0 if count >= 2 else
            SPIRE_WALKER_COMBAT["single_generator_weapon_multiplier"] if count == 1
            else 0.0)


def configure_spire_generators(enemy, encounter_hp=None):
    """Install the same two movable, targetable relays in campaign and arena."""
    if enemy.enemy_type != "spire_walker":
        return ()
    existing = {m.component_id: m for m in getattr(enemy, "boss_modules", [])}
    fixed_hp = float(enemy.max_hp if encounter_hp is None else encounter_hp)
    hp = max(1.0, fixed_hp * SPIRE_WALKER_COMBAT["module_hp_fraction"])
    modules = []
    for component_id, offset_x in (("spire_generator_left",
                                    SPIRE_WALKER_COMBAT["generator_left_offset_x"]),
                                   ("spire_generator_right",
                                    SPIRE_WALKER_COMBAT["generator_right_offset_x"])):
        module = existing.get(component_id)
        if module is None:
            module = BossModule(
                component_id=component_id, boss_id="spire_walker",
                offset_x=offset_x,
                offset_y=SPIRE_WALKER_COMBAT["generator_offset_y"],
                radius=SPIRE_WALKER_COMBAT["module_radius"],
                hp=hp, max_hp=hp, dr=None, destroy_behavior="disable",
                mirror_with_facing=False)
        modules.append(module)
    enemy.boss_modules = [m for m in getattr(enemy, "boss_modules", [])
                          if not m.component_id.startswith("spire_generator_")]
    enemy.boss_modules.extend(modules)
    return tuple(modules)


def _distance_to_segment(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    denom = dx * dx + dy * dy
    if denom <= 1e-12:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / denom))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def armadillo_incoming_damage_multiplier(state):
    state = str(state)
    if state in ("approach", "guarded", "windup"):
        return ARMADILLO_COMBAT["closed_damage_multiplier"]
    if state == "rolling":
        return ARMADILLO_COMBAT["rolling_damage_multiplier"]
    if state == "recovery":
        return ARMADILLO_COMBAT["recovery_damage_multiplier"]
    return 1.0


def armadillo_roll_intersects(start_x, end_x, player_x, player_y, lane_y):
    """Test the rolled shell's swept horizontal corridor against the ship."""
    radius_x = ARMADILLO_COMBAT["contact_radius_x"]
    radius_y = ARMADILLO_COMBAT["contact_radius_y"]
    return (min(float(start_x), float(end_x)) - radius_x
            <= float(player_x) <= max(float(start_x), float(end_x)) + radius_x
            and abs(float(player_y) - float(lane_y)) <= radius_y)

# Large idle populations need a broad phase before exact projectile collision
# checks. Keep separate normal/boss grids because their collision radii differ.
PLAYER_COLLISION_GRID_THRESHOLD = 32
PLAYER_COLLISION_GRID_CELL = 16.0
PLAYER_BOSS_COLLISION_GRID_CELL = 64.0
PLAYER_COLLISION_RADIUS = max(30., hit_geometry.extent(ENEMY_DATA))
PLAYER_BOSS_COLLISION_RADIUS = max(max(BOSS_HIT_R.values(), default=30),
                                   hit_geometry.extent(BOSS_HIT_R))


def _enemy_collision_candidates(normal_grid, boss_grid, x, y,
                                end_x=None, end_y=None,
                                projectile_radius=0.0):
    """Return indexed enemies near a projectile segment, in list order.

    The grid only excludes enemies that cannot possibly intersect the
    projectile's swept segment. The caller performs the exact relative-motion
    segment test.
    """
    if end_x is None:
        end_x = x
    if end_y is None:
        end_y = y
    candidate_indexes = {}
    for grid, radius, cell_size in (
            (normal_grid, PLAYER_COLLISION_RADIUS,
             PLAYER_COLLISION_GRID_CELL),
            (boss_grid, PLAYER_BOSS_COLLISION_RADIUS,
             PLAYER_BOSS_COLLISION_GRID_CELL)):
        if not grid:
            continue
        padding = radius + max(0.0, float(projectile_radius))
        min_x = math.floor((min(x, end_x) - padding) / cell_size)
        max_x = math.floor((max(x, end_x) + padding) / cell_size)
        min_y = math.floor((min(y, end_y) - padding) / cell_size)
        max_y = math.floor((max(y, end_y) + padding) / cell_size)
        for cell_x in range(min_x, max_x + 1):
            for cell_y in range(min_y, max_y + 1):
                for enemy_index, enemy in grid.get((cell_x, cell_y), ()):
                    candidate_indexes[enemy_index] = enemy
    return tuple((index, candidate_indexes[index])
                 for index in sorted(candidate_indexes))


def _moving_circle_segment_time(projectile_start, projectile_end,
                                target_start, target_end, radius):
    """Earliest impact fraction for two bodies moving during the same tick.

    Transforming to relative motion reduces the continuous collision query to
    the existing segment/circle routine. This avoids endpoint-only misses when
    an enemy crosses a fast projectile between rendered frames.
    """
    px0, py0 = projectile_start
    px1, py1 = projectile_end
    tx0, ty0 = target_start
    tx1, ty1 = target_end
    return segment_circle_time(px0 - tx0, py0 - ty0,
                               px1 - tx1, py1 - ty1,
                               0.0, 0.0, radius)

# AUFTRAG RANGE-FIX (Nutzer: "die Range der Gegner sollte erhoeht
# werden", "der Drache kommt nicht einmal zum angreifen", "der Strahl
# muss bis zum Schiff reichen"):
#   ENEMY_ATTACK_RANGE : ab welcher Distanz (Schiffmitte -> Gegner)
#     UEBERHAUPT angegriffen wird - EINHEITLICH fuer Normalgegner UND
#     Bosse (vorher 550). 720 = Gegner feuern schon im Anflug, bevor
#     sie ihre Halteposition erreicht haben. Bosse sind langsam
#     (Speed 26-34) und starben vorher oft, bevor sie je schossen.
#   BREATH_START_RANGE : interne Zusatz-Schwelle des Atem-Starts
#     (vorher 560 - war wirkungslos, weil der aeussere Gate kleiner
#     war). Liegt jetzt bewusst ueber ENEMY_ATTACK_RANGE.
#   BREATH_RANGE       : 640 -> 720. Der Strahl reicht damit vom Maul
#     IMMER bis zum Schiff: selbst am aeussersten Rand der Angriffs-
#     range sitzt das Maul ~200 px naeher am Schiff als die Drachen-
#     Mitte (Maul->Schiff ~470-520 < 720).
ENEMY_ATTACK_RANGE = 720.0
# Idle is visual AFK farming: regular enemies only play their attack when
# they have approached the Fortress, while kill/reward rules stay separate.
IDLE_ENEMY_ATTACK_RANGE = 340.0
BREATH_START_RANGE = 760.0
# PAKET 8.8b: FLAMMENDER ATEM des EISDRACHEN. Der Drache benutzt KEINE
# Kugel-Projektile mehr (Nutzerwunsch: "Ein Strahl waere richtig hammer.
# Oder ein flammender Atem. aber nicht diese Kugeln."). Ablauf:
#   Telegraf (~0,6 s): Mund glimmt auf, Ziellinie folgt noch dem Schiff
#   Zuendung: Richtung FRIEREN eingefroren - wer sich bewegt, weicht aus
#   Strahl (~1 s): Schaden pro Tick im Kegel, Glut-Partikel, Impact-FX
# Danach Pause (BREATH_CD), in der Wut-Phase kuerzer/staerker/laenger.
BREATH_TELEGRAPH_S = 0.62   # Mund glimmt, Ziel folgt dem Schiff
BREATH_ACTIVE_S = 0.95      # Strahl brennt (normal)
BREATH_ACTIVE_RAGE_S = 1.25 # Strahl brennt laenger in der Wut-Phase
BREATH_RANGE = 720.0        # Reichweite in Welt-px (RANGE-FIX 640 -> 720:
                            # Strahl erreicht das Schiff immer)
BREATH_HALF_ANGLE = 0.32    # Kegel-Halbwinkel in rad (~18 Grad)
BREATH_DPS = 46.0           # Schaden pro Sekunde im Strahl
BREATH_DPS_RAGE_MULT = 1.3  # ... in der Wut-Phase
BREATH_TICK_S = 0.25        # Schadens-Tick alle 0,25 s
BREATH_CD = (2.6, 3.4)      # Pause zwischen zwei Atem-Attacken (s)
BREATH_CD_RAGE = (1.7, 2.3) # ... in der Wut-Phase

# PAKET 8.8c: BOSS-REPERTOIRE & ABSTAND. Nutzerfeedback: "Der Boss kommt
# jedoch viel zu nahe zum Schluss. Der Kampf ist auch viel zu monoton.
# Der Boss sollte eine Bandbreite an verschiedenen Angriffen haben,
# zumindest 2 weitere. der Boss sollte auch etwas mehr nach oben und
# unten sich bewegen."
#   BOSS_HOLD_X : AUFTRAG BOSS-ABSTAND (Nutzer: "Der Boss kommt auch
#                 VIEL ZU NAHE, der bedeckt sogar ein Teil vom Schiff"):
#                 DRACHE 445 -> 640. Die neuen Drachen-Sprites sind
#                 breit (Idle 460 px, Attack-Frame 567 px, zentriert
#                 gezeichnet) - bei 445 reichte der Attack-Frame bis
#                 x=161 und lag AUF dem Schiff (Festung ~40..200).
#                 Bei 640 spannt der Drache 357..923: klarer Abstand,
#                 kein Ueberlapp mehr. Der Drache greift ab
#                 BREATH_START_RANGE 760 schon im Anflug an und ist
#                 trotzdem nie schutzlos, bevor er zuschlaegt.
#                 Targeting: erst an der jeweils konfigurierten
#                 Halteposition (_in_player_range unten).
#                 interceptor/brute: 440/445 (schmale Sprites 150/195
#                 px, kein Ueberlapp - kein Grund zu aendern).
#   BOSS_MOVE_* : echte Auf/Ab-Bewegung (vorher nur 4 px Zeichnungs-Bob):
#                 zwei ueberlagerte, langsame Sinuswellen wirken majestaetisch
#                 und lassen den Atem manchmal am Schiff vorbei ziehen.
#   BOMB_*      : GLUTBOMBEN - bogenfliegende Feuerbomben mit AoE-Explosion
#                 (EISDRACHE + SCHLACHTSCHIFF).
#   SPIKE_*     : EISSPIESSE - telegrafierte Eruptionen aus dem Untergrund
#                 (EISDRACHE + TARNJAEGER).
BOSS_HOLD_X = {"interceptor": 440.0, "brute": 445.0, "dragon": 640.0,
               "astral_centaur": 610.0, "colossal_armadillo": 620.0,
               "corrupted_gryphon": 620.0, "dreadmaw_behemoth": 650.0,
               "obsidian_mantis": 600.0, "primordial_serpent": 650.0,
               "shadow_weave": 610.0, "spire_walker": 620.0,
               "void_lurker": 630.0, "lich_dragon": 630.0}
BOSS_Y_MIN, BOSS_Y_MAX = 150.0, 390.0

# Player targetability is locked to the configured encounter position.
# The previous absolute BOSS_TARGET_X line allowed fire during the approach.
BOSS_APPROACH_BOOST = 2.4
BOSS_APPROACH_SLOWDOWN = 90.0

# Desired actual fight duration before the campaign progression factor.
BOSS_TARGET_FIGHT_SECONDS = {5: 42.0, 10: 65.0, 15: 90.0}
BOSS_SECTOR_TTK_STEP = 0.045

# Fixed first-sector wave adjustments measured with reachable early-game builds.
CAMPAIGN_WAVE_HP_SCALES = {
    (1, 7): 0.50, (1, 9): 0.40, (1, 12): 0.50,
    (1, 13): 0.40, (1, 14): 0.40, (2, 14): 0.82,
}
CAMPAIGN_WAVE_DAMAGE_SCALES = {(1, 13): 0.45}

BOMB_TELEGRAPH_S = 0.55      # Mund gloht, Zielmarken pulsieren (s)
BOMB_COUNT = 3               # +2 in der Wut-Phase
BOMB_ARC_T = (0.85, 1.10)    # Flugzeit je Bombe (s)
BOMB_ARC_H = 150.0           # Bogenhoehe (px)
BOMB_DMG = 34.0              # Schaden je Explosion (vor Modul-DR)
BOMB_AOE_R = 95.0            # Explosions-Radius
BOMB_CD = (2.2, 3.0)         # eigener Rhythmus (neben Atem/Faecher)
BOMB_CD_RAGE = (1.6, 2.2)

SPIKE_TELEGRAPH_S = 0.70     # Warnringe + Spalten-Markierung (s)
SPIKE_RISE_S = 0.40          # Ausbruchsdauer (s)
SPIKE_COUNT = 3              # +1 in der Wut-Phase
SPIKE_DMG = 30.0             # Schaden je Spitze (vor Modul-DR)
SPIKE_R = 52.0               # Treffer-Halbbreite der Spalte
SPIKE_HIT_CHANCE = 0.45      # Chance, dass eine Spitze die Schiffs-Spalte trifft
SPIKE_CD = (2.4, 3.2)
SPIKE_CD_RAGE = (1.7, 2.3)

# SCHRITT 3: Die BAL_*-Koeffizienten (PAKET 4/8.4/8.7: Spieler-/Gegner-
# Skalierung, Oekonomie-Bremskloetze, Fahrendaempfung) stehen jetzt im
# BALANCE-Block von rpg_config.py und werden oben importiert. Die
# ERKLAERUNGSDOKUMENTATION dazu steht dort mit.

# PAKET 8.7: KAMPAGNE-FAHRENDAEMPFUNG (Nutzer-Feedback: "Obwohl alles
# auf Lvl 3/4 und Kanonen Lvl 7, schaffe ich Stufe 12/13 nicht").
# Die Gegner skalierten hart weiter (Stufe 12: 14 Gegner, Stufe 13: 15),
# waehrend die Preise die Upgrades drosseln. Zwei Stellschrauben:
#   1. Weniger Gegner je Stufe: count = 2 + max(1, round(stage * 0.72))
#      (Stufe 1 -> 3, Stufe 5 -> 6, Stufe 8 -> 8, Stufe 10 -> 9,
#       Stufe 12/13 -> 11 statt 14/15)
#   2. Daempfung von HP (+Schaden) ab Stufe 9, kumulativ je Stufe:
#      (BAL_LATE_STAGE_* aus rpg_config)
# Fruehe Stufen (1-8) bleiben unveraendert - dort war das Gefuehl gut.
ENEMY_COUNT_PER_STAGE = 0.72     # Gegner = 2 + max(1, round(stage * dies))


def stage_enemy_count(stage_id):
    """PAKET 8.7: Gegnerzahl einer aktiven Kampagnen-Stufe (kein Boss)."""
    return 2 + max(1, int(round(max(1, int(stage_id)) * ENEMY_COUNT_PER_STAGE)))


# AUFTRAG 16b: KAMPAGNEN-SKALIERUNG - kleine Lesehelfer (Sektor 1-5).
def campaign_hp_mult(campaign_id):
    return float(CAMPAIGN_HP_MULT.get(max(1, int(campaign_id)), 1.0))


def campaign_dmg_mult(campaign_id):
    return float(CAMPAIGN_DMG_MULT.get(max(1, int(campaign_id)), 1.0))


def boss_campaign_dmg_mult(campaign_id):
    return damage_balance.boss_campaign_mult(campaign_id, campaign_dmg_mult(campaign_id))


def campaign_reward_mult(campaign_id):
    campaign = max(1, int(campaign_id))
    profile = campaign_system.planet_profile(campaign)
    return float(CAMPAIGN_REWARD_MULT.get(campaign, 1.0)) * float(
        profile.get("reward_profile", 1.0) if profile else 1.0)


def campaign_spawn_mult(campaign_id):
    """Faktor auf das Spawn-Intervall (kleiner = Gegner kommen schneller)."""
    return float(CAMPAIGN_SPAWN_SPD.get(max(1, int(campaign_id)), 1.0))


# Manual-test tuning for the first campaign finale only.
ASTRAL_CENTAUR_FINALE_NG0_PHASE_HP = 383_126.0
ASTRAL_CENTAUR_FINALE_NG0_BASE_DAMAGE = 1_919.0
ASTRAL_CENTAUR_FINALE_NG0_CHARGE_MULT = 1.85


def is_astral_centaur_finale(campaign_id, stage_id, ng_plus, boss_type):
    return (campaign_id, stage_id, ng_plus, boss_type) == (15, 15, 0, "astral_centaur")


def encounter_stats_for_stage(stage_id, campaign_id=1, ng_plus=0):
    """Fixed slot values for a boss or an early elite, independent of the build."""
    cfg = boss_cfg_for(campaign_id, stage_id)
    if cfg is None and not campaign_system.elite_type_for(campaign_id, stage_id):
        return None
    values = boss_progression.stats(campaign_id, stage_id, ng_plus)
    if values is None:
        raise ValueError(f"Missing boss progression for {campaign_id}/{stage_id}")
    hp, dmg = values
    # A reassigned encounter retains its original total health budget even if
    # the new archetype has a different number of forms.
    row = boss_progression.ENCOUNTERS[f"{int(campaign_id)}/{int(stage_id)}"]
    original = row.get("balance_reference_type", row["type"])
    current = cfg["type"] if cfg else ""
    old_form = BOSS_PHASES.get(original)
    new_form = BOSS_PHASES.get(current)
    hp *= ((1 + old_form.phase2_hp_multiplier) if old_form else 1) / (
        (1 + new_form.phase2_hp_multiplier) if new_form else 1)
    if cfg and is_astral_centaur_finale(campaign_id, stage_id, ng_plus, cfg["type"]):
        hp = ASTRAL_CENTAUR_FINALE_NG0_PHASE_HP
        dmg = ASTRAL_CENTAUR_FINALE_NG0_BASE_DAMAGE
    reward_cfg = cfg or BOSS_DATA[int(stage_id)]
    reward = int(round(float(reward_cfg["reward"]) * campaign_reward_mult(campaign_id)))
    if ng_plus > 0:
        reward = int(round(reward * ng_reward_mult(ng_plus)))
    return hp, dmg, reward


def boss_stats_for_stage(stage_id, campaign_id=1, ng_plus=0):
    """Return boss values only for actual boss encounters."""
    if boss_cfg_for(campaign_id, stage_id) is None:
        return None
    return encounter_stats_for_stage(stage_id, campaign_id, ng_plus)


def boss_target_fight_seconds(stage_id, campaign_id=1):
    """Target TTK, increasing across both boss tiers and campaign sectors."""
    base = BOSS_TARGET_FIGHT_SECONDS.get(int(stage_id), 60.0)
    return base * (1.0 + max(0, int(campaign_id) - 1) * BOSS_SECTOR_TTK_STEP)


def stage_late_hp_factor(stage_id):
    return BAL_LATE_STAGE_HP ** max(0, int(stage_id) - 8)


def stage_late_dmg_factor(stage_id):
    return BAL_LATE_STAGE_DMG ** max(0, int(stage_id) - 8)


def normal_spawn_pool(campaign_id, stage_id, ship_level):
    """The actual two-family pool for a normal campaign wave."""
    planet = campaign_system.planet_profile(campaign_id) or {}
    roster = set(planet.get("roster", ()))
    pool = [(key, data.get("Spawn_Weight", 10)) for key, data in ENEMY_DATA.items()
            if (not roster or key in roster)
            and ship_level >= int(data.get("Min_Ship_Level", 1))
            and (key in normal_enemies.PROFILES or os.path.exists(os.path.join(ENEMY_FOLDER, f"enemy_{key}.png")))]
    if not pool:
        return [("skitter", 100)]
    if len(pool) > 2:
        indices = list(range(len(pool)))
        random.Random(f"pool::{campaign_id}::{stage_id}").shuffle(indices)
        pool = [pool[i] for i in sorted(indices[:2])]
    return pool

def idle_nominal_reward(stage_id, ship_level=1, campaign_id=1):
    """Mean reward of eligible normal enemies in the sector's actual spawn pool."""
    profile = campaign_system.planet_profile(campaign_id)
    if not profile:
        return 0
    roster = set(profile.get("roster", ()))
    # A normal Excel row can share an archetype name with a boss. The
    # sector roster selects normal rows; the generic boss row is never eligible.
    pool = [(key, data) for key, data in ENEMY_DATA.items()
            if key in roster and key != "boss"
            and ship_level >= int(data.get("Min_Ship_Level", 1))
            and float(data.get("Spawn_Weight", 10)) > 0
            and os.path.exists(os.path.join(ENEMY_FOLDER, f"enemy_{key}.png"))]
    if not pool:
        fallback = ENEMY_DATA.get("skitter")
        if (not fallback or float(fallback.get("Spawn_Weight", 10)) <= 0
                or not os.path.exists(os.path.join(ENEMY_FOLDER, "enemy_skitter.png"))):
            return 0
        pool = [("skitter", fallback)]
    # Match the deterministic two-type selection used by _spawn_single_enemy.
    if len(pool) > 2:
        indices = list(range(len(pool)))
        random.Random(f"pool::{campaign_id}::{max(1, int(stage_id))}").shuffle(indices)
        pool = [pool[i] for i in sorted(indices[:2])]
    weight = sum(float(data.get("Spawn_Weight", 10)) for _, data in pool)
    mean = sum(float(data.get("Spawn_Weight", 10)) *
               int((float(data.get("Base_Reward", 10)) + 2 * max(1, int(stage_id)))
                   * float(data.get("Idle_Reward_Mult", 1)))
               for _, data in pool) / weight
    return int(mean * campaign_reward_mult(campaign_id))


def stage_nominal_reward(stage_id, ship_level=12, campaign_id=1):
    """SCHRITT 3b: Nominaler Kill-Ertrag einer Stufe (VOR allen
    Multiplikatoren wie BAL_CREDITS/idle_pct). Gewichtetes Mittel des
    Spawn-Pools (Min_Ship_Level-Gate + Spawn_Weight, ohne PNG-Pruefung
    - deterministisch), mit derselben Reward-Formel wie
    _spawn_single_enemy: (Base_Reward + Stufe*2) * Idle_Reward_Mult,
    AUFTRAG 16b: x Kampagnen-Beute-Faktor. Das neue Idle-Einkommen nutzt
    idle_nominal_reward() fuer den gefilterten Sektorpool. Diese allgemeine
    Variante bleibt fuer alte Simulatoren und Preis-/HUD-Vergleiche erhalten."""
    stage_id = max(1, int(stage_id))
    ship_level = max(1, int(ship_level))
    pool = [d for d in ENEMY_DATA.values()
            if ship_level >= int(d.get("Min_Ship_Level", 1))
            and float(d.get("Spawn_Weight", 10)) > 0]
    if not pool:
        pool = [{"Base_Reward": 10, "Idle_Reward_Mult": 1.0}]
    total_w = sum(float(d.get("Spawn_Weight", 10)) for d in pool)
    avg = 0.0
    for d in pool:
        w = float(d.get("Spawn_Weight", 10)) / total_w
        r = (float(d.get("Base_Reward", 10)) + stage_id * 2) \
            * float(d.get("Idle_Reward_Mult", 1.0))
        avg += w * r
    avg *= campaign_reward_mult(campaign_id)   # AUFTRAG 16b
    return int(avg)

@dataclass
class Enemy:
    name: str
    hp: float
    max_hp: float
    damage: int
    speed: float
    reward: int
    enemy_type: str
    x: float = 0.0
    y: float = 0.0
    attack_cooldown: float = 2.0
    hit_flash: float = 0.0
    # AUFTRAG DRACHEN-HURT: Restzeit der Verletz-Animation. pve setzt
    # sie bei JEDEM Schadens-Treffer; die Zeichnung (main.py) spielt
    # solange die "hurt"-Frame-Sequenz des Typs einmal durch (Sheet in
    # enemys/enemy_<typ>/hurt/ oder enemys/enemy_<typ>_hurt.png).
    # 0.72 s passt zu ~8-Frame-Sheets bei snappy ~11 fps Effektiv-Tempo.
    hurt_t: float = 0.0
    anim_state: str = "idle"
    anim_elapsed: float = 0.0
    anim_attack_t: float = 0.0
    pending_enemy_shot: bool = False
    # PAKET 8.8: Boss-Felder (nur bei Bossen gesetzt)
    is_boss: bool = False
    is_elite: bool = False
    dr: float = 0.0            # Panzerung: 0..0.5 Schadensreduktion
    boss_cd: float = 0.0       # Salven-Timer
    volley: int = 0            # Salven-Zaehler (Schwerer Schuss je 3.)
    enraged: bool = False      # Eisdrache: Wut-Phase unter 50 % HP
    boss_col: tuple = (255, 60, 60)
    # PAKET 8.8b: Flammen-Atem des Eisdrachen (ersetzt Kugel-Faecher)
    breath_phase: int = 0      # 0 = Pause, 1 = Telegraf, 2 = Strahl aktiv
    breath_t: float = 0.0      # Restzeit der aktuellen Phase
    breath_ang: float = 0.0    # Strahl-Richtung (bei Zuendung FEST)
    breath_tick: float = 0.0   # Schadens-Tick-Timer im Strahl
    breath_dodge_avoid_recorded: bool = False
    # PAKET 8.8c: Angriffs-Bandbreite + Bewegung (nur Bosse gesetzt)
    atk_cd: float = 3.5        # Timer der ZUSATZ-Angriffe (Bomben/Spiesse)
    atk_kind: int = 0          # laufender Zusatz-Angriff: 2 = Bomben, 3 = Spiesse
    atk_t: float = 0.0         # Restzeit des Telegrafen
    last_atk: int = -1         # letzter Zusatz-Angriff (keine Sofort-Wiederholung)
    bomb_marks: list = None    # geplante Einschlag-Ziele (waehrend Telegraf)
    spike_marks: list = None   # geplante Eruption-Spalten (waehrend Telegraf)
    base_y: float = 270.0      # Ruhelage der Vertikalbewegung
    move_phase: float = 0.0    # Phasenversatz der Sinuswellen
    mouth_open: bool = False   # Maul-Zustand (Drachen-Sprite offen/geschlossen)
    visual_type: str = ""     # Boss-Phase kann eigenes Sprite verwenden
    phase_visual: str = ""    # Sprite nach Erreichen der Rage-Phase
    boss_attack_phase: str = "rest"  # rest -> telegraph -> fire -> recovery
    boss_attack_key: str = ""
    boss_attack_index: int = 0
    boss_attack_timer: float = 0.0
    boss_attack_waves_left: int = 0
    boss_attack_waves_fired: int = 0
    boss_sequence_key: str = ""
    boss_sequence_elapsed: float = 0.0
    boss_sequence_wait: float = 0.35
    boss_sequence_cursor: int = 0
    boss_sequence_origin: tuple = (0.0, 0.0)
    boss_sequence_target: tuple = (0.0, 0.0)
    boss_sequence_destination: tuple = (0.0, 0.0)
    boss_sequence_hit: bool = False
    boss_sequence_released: bool = False
    boss_sequence_hits: set = field(default_factory=set)
    boss_sequence_beam_pending: float = 0.0
    boss_sequence_beam_feedback_time: float = 0.0
    # Render state is derived from combat state and advances only with combat dt.
    boss_anim_state: str = "idle"
    boss_anim_elapsed: float = 0.0
    boss_anim_attack_t: float = 0.0
    boss_anim_impact_t: float = 0.0
    boss_hurt_quiet_t: float = 0.0
    boss_phase: int = 1
    boss_phase_damage_multiplier: float | None = None
    boss_phase_state: str = "combat"
    boss_phase_timer: float = 0.0
    boss_phase_duration: float = 0.0
    boss_phase1_max_hp: float = 0.0
    boss_phase_transition_t: float = 0.0
    # Colossal Armadillo's dedicated grounded-roller attack cycle.
    armadillo_state: str = "approach"
    armadillo_timer: float = 0.0
    armadillo_roll_start_x: float = 0.0
    armadillo_roll_target_x: float = 0.0
    armadillo_roll_start_y: float = 270.0
    armadillo_roll_lane_y: float = 270.0
    armadillo_contact_done: bool = False
    armadillo_dodge_recorded: bool = False
    # Spire Walker: generator-powered, locked-line charge attack and one
    # anatomical leg-stomp fallback after both relays are destroyed.
    spire_state: str = "rest"
    spire_timer: float = 0.0
    spire_attack_cooldown: float = 0.0
    spire_secondary_cooldown: float = 2.0
    spire_aim_angle: float = 0.0
    spire_aim_x: float = 0.0
    spire_aim_y: float = 270.0
    spire_beam_hit: bool = False
    spire_attack_damage: float = 0.0
    spire_stomp_x: float = 0.0
    spire_stomp_y: float = 270.0
    spire_stomp_flash_t: float = 0.0
    spire_emp_cancelled: bool = False
    spire_extra_due: bool = False
    spire_forced_sequence: bool = False
    spire_power_failure_t: float = 0.
    spire_module_reaction_t: float = 0.
    # AUFTRAG 21: Typ-eigene Bewegung & Angriffsmuster (Normal-Gegner)
    mv_phase: float = 0.0      # Phasenversatz Bob/Sway (Random je Spawn)
    pattern: str = "shot"      # "shot" (klassisch) | "zigzag" | "dash" | "kamikaze" | "fan"
    dash_t: float = 0.0        # wraith: Rest-Dauer des laufenden Dash
    dash_cd: float = 0.0       # wraith: Cooldown bis zum naechsten Dash
    kamikaze_hit: bool = False # husk: Kontakt-Schaden bereits ausgeloesst
    move_velocity: float = 0.0
    vx: float = 0.0
    vy: float = 0.0
    defense_state: BossDefenseState | None = None
    boss_modules: list = field(default_factory=list)
    active_attack: InterruptibleAttack | None = None
    dreadmaw_state: dreadmaw.DreadmawState | None = None
    mantis_state: mantis.MantisState | None = None
    normal_action: normal_enemies.Action | None = None

    def __post_init__(self):
        if self.is_boss and self.enemy_type == "dreadmaw_behemoth" and self.dreadmaw_state is None:
            self.dreadmaw_state = dreadmaw.DreadmawState()
        if self.is_boss and self.enemy_type == "obsidian_mantis" and self.mantis_state is None:
            self.mantis_state = mantis.MantisState()

@dataclass
class Projectile:
    x: float
    y: float
    vx: float
    vy: float
    damage: float
    color: tuple
    size: int
    speed: float = 550.0
    kind: str = "player"
    is_drone: bool = False
    projectile_type: str = "plasma"
    motion: str = "straight"
    age: float = 0.0
    origin_y: float = 0.0
    amplitude: float = 0.0
    impact_radius: float = 0.0
    impact_distance: float = 0.0
    travel_distance: float = 0.0
    split_after: float = 0.0
    has_split: bool = False
    # Player cannon rounds can pierce when DURCHSCHLAG is unlocked.
    # Retain impacted entities by identity so a piercing round cannot hit
    # the same target repeatedly on later frames.
    piercing: bool = False
    hit_targets: list = field(default_factory=list)
    target_module_id: str | None = None
    target_module_owner: int | None = None
    target_owner_id: int | None = None
    debug_segment: tuple | None = None
    dodge_avoid_checked: bool = False
    commander_dodge_id: int = 0
    tactical_pause: float = 0.
    boss_fx: str = ""
    impact_fx: str = ""
    cancelled: bool = False
    boss_owner_id: int | None = None
    normal_fx_kind: str = ""
    birth_delay: float = 0.
    arsenal_salvo: object | None = None
    arsenal_lane: int = 0
    arsenal_max_x: float | None = None
    fleet_wedge: bool = False
    fleet_packet: bool = False
    interceptable: bool = False
    hostile_owner_id: int | None = None
    hostile_occurrence: int | None = None
    weapon_level: int = 0
    weapon_view: str = "standard"
    weapon_art_scale: float = 0.0
    weapon_modular_fx: bool = field(default=False, compare=False)
    hangar_role: str = ""
    hangar_base: float = 0.
    hangar_dodge_id: int = 0
    research_weapon: str = ""
    research_ammo: str = ""
    research_special_salvo: bool = False
    research_secondary: bool = False
    energy_factor: float = 1.
    damage_event_key: object = field(default_factory=object, repr=False, compare=False)

@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    color: tuple
    size: float
    life: float
    max_life: float
    shape: str = "orb"  # orb | spark | shard | spore | ring

@dataclass
class DamageNumber:
    """NEU PAKET 4: Schwebende Schadenszahl am Trefferpunkt."""
    x: float
    y: float
    value: str
    color: tuple
    life: float = 0.9
    max_life: float = 0.9
    vy: float = -46.0
    big: bool = False

@dataclass
class BossBomb:
    """PAKET 8.8c: bogenfliegende GLUTBOMBE eines Bosses. Fliegt auf einer
    quadratischen Kurve vom Maul zum Einschlag und explodiert mit AoE-
    Schaden (faellt gegen die Entfernung ab). main.py zeichnet Komet +
    Glut-Schweif + Impact; Logik/Schaden liegen hier."""
    sx: float
    sy: float
    tx: float
    ty: float
    T: float = 1.0             # Flugzeit (s)
    t: float = 0.0
    damage: float = 34.0
    col: tuple = (255, 120, 40)
    hostile_owner_id: int | None = None
    hostile_occurrence: int | None = None
    damage_event_key: object = field(default_factory=object, repr=False, compare=False)

@dataclass
class BossSpike:
    """PAKET 8.8c: EISSPIESS-Eruption aus dem Untergrund. Die Spalte bei
    x wird telegrafiert (Warnring + gestrichelte Linie, main.py), dann
    bricht die Saeule hoch und trifft EINMAL, wenn sie die Schiffs-Spalte
    durchstoessen wuerde (|Schiff.x - x| < SPIKE_R)."""
    x: float
    t: float = 0.0
    damage: float = 30.0
    col: tuple = (130, 225, 255)
    hit_done: bool = False
    hostile_owner_id: int | None = None
    hostile_occurrence: int | None = None
    damage_event_key: object = field(default_factory=object, repr=False, compare=False)

@dataclass
class DroneUnit:
    """PAKET 7C: Echte Hangar-Drohne als eigene Einheit.
    Kreist um das Schiff, zielt selbststaendig und feuert magenta Projektile
    (is_drone=True). main.py zeichnet sie sichtbar - sie sind keine blossen
    Zahlen/Icons mehr. spawn_t (0..1) steuert den Einflug/Scale-In."""
    idx: int
    x: float
    y: float
    phase: float
    fire_cd: float
    spawn_t: float = 0.0
    angle: float = 0.0
    hangar_role: str = "hunter"

class PvECombat:
    def __init__(self, is_idle=True, campaign_id=1, stage_id=1, ship_level=1,
                 is_repeat=False, ng_plus=0):
        self.is_idle = is_idle
        self.campaign_id = campaign_id
        self.stage_id = stage_id
        self.ship_level = ship_level
        # PAKET 7C: True = Stufe wurde bereits mindestens einmal beendet
        # (Main setzt das anhand completed_stages). Steuert die Core-Vergabe.
        self.is_repeat = bool(is_repeat)
        # AUFTRAG 6: NEW GAME+ Grad (0 = erster Durchlauf). Skaliert Gegner,
        # Bosse und Beute (rpg_config.NG_*); main.py setzt ihn beim Sync.
        self.ng_plus = max(0, int(ng_plus))
        
        self.credits = 0
        self.idle_loot_earned = 0 
        self.stage_cleared = False # NEU: Flag für abgeschlossene Stufe
        
        self.enemies: list[Enemy] = []
        self.projectiles: list[Projectile] = []
        self.normal_deaths = []
        self.normal_impacts = []
        self.collision_debug_enabled = False
        self.collision_debug_events = []
        self._last_combat_center = None
        self.ship_collision_level = 1
        self.ship_collision_angle = 0.0
        self.particles: list[Particle] = []
        self.damage_numbers: list[DamageNumber] = []   # NEU PAKET 4
        self.muzzle_flashes = []
        self.player_weapon_impacts = []
        self.weapon_art_scale = 0.0
        self.weapon_art_view = "standard"
        self.weapon_modular_fx = False
        # PAKET 8.3: Treffer-AUF-DAS-SCHIFF als Ereignisliste (Welt-Koordinaten
        # + Schaden). main.py uebergibt sie an effects/damage_fx.py, das die
        # Einschlags-Explosion am Schiff zeichnet. Hauptgame bleibt unberuehrt.
        self.hit_events = []
        
        self.max_player_hp = float(BASE_HP)
        self.player_hp = self.max_player_hp
        
        self.dmg_level = 1
        self.speed_level = 1
        self.cannon_count_level = 1  # Legacy runtime field, no longer a gun count.
        self.hangar_level = 1
        self.repair_level = 1
        
        self.arsenal_runtime = None  # Explicit arena opt-in.
        self.drone_runtime = None
        self.interior_hangar = hangar.HangarRuntime()
        self.research = ResearchCombat()
        self.command_room = None
        self.crew_room = None
        self.expedition_mode = False
        self.energy_room = None
        self._command_barrage_index = 0
        self.bastion_runtime = None
        self.survival_runtime = None
        self.commander_runtime = None
        self.logistics_runtime = None
        self.skill_mods = {}          # NEU PAKET 4: Modifikatoren aus dem Skill-Tree
        self.gear_mods = {}           # NEU PAKET 7B: Modifikatoren der Schiffs-Module
        self._last_stand_used = False # NEU PAKET 7B: LETZTER WILLE (1x pro Gefecht)
        self.retaliate_timer = 0.0    # NEU PAKET 4: PULSGENERATOR
        self.retaliate_tick = 0.0     # NEU PAKET 4
        self.overdrive_timer = 0.0    # NEU PAKET 4: UEBERTAKTUNG
        self.overdrive_cd = 0.0       # NEU PAKET 4
        self.shield_guard_timer = 0.0 # Aktiver Defensivimpuls, nur fuer dieses Gefecht
        self.shield_guard_cd = 0.0
        self.shield_guard_feedback_timer = 0.0  # Kurzes Feedback nach abgewehrtem Schaden
        self.shield_guard_feedback_amount = 0
        self.emp_cd = 0.0
        self.tactical_abilities_enabled = bool(
            TACTICAL_ABILITY_UNLOCKS.get("emp") or TACTICAL_ABILITY_UNLOCKS.get("dodge"))
        self.emp_feedback_timer = 0.0
        self.emp_feedback_pos = None
        self.emp_last_result = "none"
        self.manual_target = None
        self.manual_module = None
        self.dodge_cd = 0.0
        self.dodge_timer = 0.0
        self.dodge_duration = 0.6
        self.dodge_distance = 132.0
        self.dodge_direction = 0
        self.dodge_elapsed = 0.0
        self.dodge_offset_y = 0.0
        self.dodge_avoided_hits = 0
        self._dodge_base_center = None
        self.module_damage_dealt = 0.0
        self.modules_destroyed = 0
        self.defense_damage_reduced = 0.0
        # AUFTRAG 8: CHAMPIONS - aktive Faehigkeiten. main.py befuellt
        # champ_skills beim Sync (HUD-Limit kommt aus rpg_config):
        # Eintraege {"key","hero","name","cd","desc",...Effektfelder}.
        # champ_cd[i] = Rest-Abklingzeit von Slot i (Sekunden).
        self.champ_skills: list = []
        self.champ_cd: list = []
        self.champion_actions = []
        self.champion_v2_runtime = None
        self._captain_hull_factor = 1.
        self.crit_buff_t = 0.0        # LYRA ZIEL-OVERLAY: Restzeit
        self.crit_buff_pct = 0.0      # LYRA ZIEL-OVERLAY: Krit-Bonus
        self.idle_kill_counter = 0    # NEU PAKET 4: Idle liefert Data Cores
        # PAKET 8.8b: IDLE-MAXIMUM - main.py friert das Idle-Einkommen ein,
        # sobald die Idle-Sitzung 8 h erreicht hat (AFK-Profit-Bremse).
        self.income_frozen = False
        # PAKET 9.2: 2-h-Anlaufphase ohne Credits oder Data Cores.
        self.income_delay_remaining_s = 0.0
        # AUFTRAG 22: Live-Idle-Cores je FENSTER deckeln (wie der Offline-
        # Bericht: IDLE_LIVE_CORE_CAP). main.py spiegelt den Zaehler in den
        # Spielstand (Neustart-resistent) und setzt ihn beim Laden zurueck.
        self.idle_cores_used = 0
        # PAKET 8.8c: Zusatz-Angriffe der Bosse (Bandbreite gegen Monotonie)
        self.boss_bombs: list = []   # fliegende GLUTBOMBEN
        self.boss_spikes: list = []  # aktive EISSPIESS-Eruptionen
        self.area_impacts = []
        self.boss_sequence_fx = []
        self.boss_active_beams = []
        self.boss_live_fx = []
        self.main_fire_enabled = True
        # PAKET 8: Kill-Statistik fuer Quests (echte Gameplay-Ereignisse).
        # 'normal' zaehlt ALLE Abschuesse, 'elite'/'boss' zusaetzlich die
        # Spezialkaempfe - main.py leitet Deltas ans Quest-System weiter.
        self.kill_stats = {"normal": 0, "elite": 0, "boss": 0}
        # PAKET 8.8: Boss-Anzeige (main.py liest das fuer Balken/Banner)
        self.boss_ref = None          # aktiver Boss (Enemy) oder None
        self.boss_name = ""
        self.boss_banner_t = 0.0      # Einzugs-Banner-Restzeit (Sekunden)
        self.auto_fire_timer = 0.0
        self.drone_timer = 0.0
        
        self.spawn_queue = 0
        self.spawn_timer = 0.0
        self.data_cores_earned = 0
        # PAKET 7C: sichtbare Hangar-Drohnen (Einheiten, keine Zahlen mehr)
        self.drones: list[DroneUnit] = []
        self.combat_time = 0.0
        # Room-unlocked tactical abilities are initialized by Game at mission start.
        self.room_scan_charges = 0
        self.room_scan_timer = 0.0
        self.repair_uses_left = 0
        self.spawn_stage()

    def enable_arsenal(self, ranks, loadout, *, drone_ranks=None, bastion_ranks=None, survival_ranks=None,
                       commander_ranks=None, logistics_ranks=None, preserve_runtime=False, captain_hull_factor=1.):
        """Opt in with clean equipment values, without legacy skill modifiers."""
        stats = arsenal.resolve(ranks, loadout,
            base_damage=float(PLAYER_DATA.get("base_cannon_damage", 12.0)),
            cannon_mult=float(PLAYER_DATA.get("cannon_dmg_mult", 1.2)),
            base_interval=float(PLAYER_DATA.get("base_fire_rate", 0.8)) * BAL_PLAYER_RATE,
            drone_ranks=drone_ranks, bastion_ranks=bastion_ranks, survival_ranks=survival_ranks,
            commander_ranks=commander_ranks, logistics_ranks=logistics_ranks)
        self.skill_mods = {}
        self.gear_mods = {"dr_pct": min(0.45, 0.03 * (loadout.shield - 1)),
            "drone_dmg_pct": 0.06 * (loadout.reactor - 1) + loadout.collection}
        self.dmg_level, self.speed_level = loadout.cannon, loadout.drive
        self.ship_level, self.hangar_level, self.repair_level = loadout.hull, loadout.hangar, loadout.repair
        self.ship_collision_level = loadout.hull
        from rpg_config import player_level_bonuses
        from hull_progression import maximum_hp
        hull_rank = stats.bastion.rank(1) if stats.bastion else 0
        champion_hp = loadout.champion_hp
        if stats.commander and champion_hp > 0:
            champion_hp *= stats.commander.champion_factor
        hp = maximum_hp(loadout.hull, loadout.hull_module,
                        player_level_bonuses(loadout.player)["hp_pct"] + .06 * hull_rank,
                        champion_hp=champion_hp) * captain_hull_factor
        from skilltree_v2.commander import CommanderRuntime
        from skilltree_v2.logistics import LogisticsRuntime
        from skilltree_v2.survival import SurvivalRuntime
        if preserve_runtime and self.arsenal_runtime is not None:
            ratio = self.player_hp / self.max_player_hp if self.max_player_hp > 0 else 0.
            self.max_player_hp = hp
            if captain_hull_factor != self._captain_hull_factor:
                self.player_hp = max(0., min(hp, hp*ratio))
            else:
                self.player_hp = min(self.player_hp, hp)
            self._captain_hull_factor = captain_hull_factor
            self.arsenal_runtime.stats = stats
            for name, value, factory in (
                    ("commander_runtime", stats.commander, CommanderRuntime),
                    ("logistics_runtime", stats.logistics, LogisticsRuntime),
                    ("drone_runtime", stats.drone, FleetRuntime),
                    ("bastion_runtime", stats.bastion, BastionRuntime),
                    ("survival_runtime", stats.survival, SurvivalRuntime)):
                current = getattr(self, name)
                if value is None:
                    setattr(self, name, None)
                elif current is None:
                    setattr(self, name, factory(value))
                else:
                    current.stats = value
            return
        self.max_player_hp = self.player_hp = hp
        self._captain_hull_factor = captain_hull_factor
        self.cannon_mode_override = None
        self.arsenal_runtime = arsenal.ArsenalRuntime(stats)
        self.commander_runtime = CommanderRuntime(stats.commander) if stats.commander else None
        self.logistics_runtime = LogisticsRuntime(stats.logistics) if stats.logistics else None
        self.drone_runtime = FleetRuntime(stats.drone) if stats.drone is not None else None
        self.bastion_runtime = BastionRuntime(stats.bastion) if stats.bastion is not None else None
        self.survival_runtime = SurvivalRuntime(stats.survival) if stats.survival is not None else None
        self.drones.clear()
        self.overdrive_timer = self.overdrive_cd = 0.0
        self.retaliate_timer = self.retaliate_tick = 0.0
        self.shield_guard_timer = self.shield_guard_cd = 0.0
        self.shield_guard_feedback_timer = 0.0
        self.crit_buff_t = self.crit_buff_pct = 0.0
        self.main_fire_enabled = True
        self.auto_fire_timer = 0.0

    @property
    def support_cannon_damage(self):
        runtime = self.arsenal_runtime
        if runtime:
            return runtime.stats.support_damage
        base = float(PLAYER_DATA.get("base_cannon_damage", 12.0))
        mult = float(PLAYER_DATA.get("cannon_dmg_mult", 1.2))
        raw = support_cannon_base_damage(self.dmg_level, base, mult)
        return raw * (1.0 + self.mod("dmg_pct", 0.0)) * self._missing_hp_factor()

    @property
    def cannon_damage(self):
        if self.arsenal_runtime:
            return self.arsenal_runtime.stats.main_damage
        base = float(PLAYER_DATA.get("base_cannon_damage", 12.0))
        mult = float(PLAYER_DATA.get("cannon_dmg_mult", 1.2))
        raw = cannon_base_damage(self.dmg_level, base, mult)
        raw *= 1.0 + self.mod("dmg_pct", 0.0)          # NEU PAKET 4: GEWEHRVERSTÄRKER
        return raw * self._missing_hp_factor()

    def _missing_hp_factor(self):
        """NEU PAKET 4: ADRENALIN-KERN - mehr Schaden, je niedriger die Huelle.
        AUFTRAG 2 + 4: (a) dezimalstetige Rechnung statt Ganzzahl-Trunkierung
        - vorher int(missing*10): jede Stufe unter 10 % fehlender Huelle gab
        0 Bonus und 47 % fehlende Huelle wirkten wie 40 %. Jetzt stetig.
        (b) Modifikator heisst jetzt "adrenaline_dmg" (statt "adrenalin_dmg")
        - eindeutig getrennt von "adrenaline_cool" (NOTKUEHLUNG)."""
        if self.max_player_hp <= 0:
            return 1.0
        missing = 1.0 - max(0.0, min(1.0, self.player_hp / self.max_player_hp))
        return 1.0 + self.mod("adrenaline_dmg", 0.0) * (missing * 10.0)

    # NEU PAKET 7B: Schluessel, die als Multiplikatoren (nicht Summanden) wirken
    _MULT_KEYS = ("rate_mult", "proj_speed_mult", "drone_rate_mult")

    def mod(self, key, default=0.0):
        """PAKET 4/7B: Modifikator lesen.
        Quelle 1: skill_mods (Skill-Tree via apply_to_combat).
        Quelle 2: gear_mods (Schiffs-Module via _sync_modules_to_combat).
        Multiplikative Schluessel werden verkettet, additive summiert."""
        try:
            v = self.skill_mods.get(key, default)
        except AttributeError:
            v = default
        gear = getattr(self, "gear_mods", None) or {}
        g = gear.get(key)
        if g is None or not isinstance(v, (int, float)) or not isinstance(g, (int, float)):
            return v
        if key in self._MULT_KEYS:
            return v * g
        return v + g

    def _end_blocked(self):
        director = getattr(self, "endgame_director", None)
        return bool(director and director.block_ability(self))

    def activate_overdrive(self):
        if self._end_blocked():
            return False
        """NEU PAKET 4: UEBERTAKTUNG (Spezialsparte) - 8s doppelte Feuerrate, 45s CD."""
        if self.arsenal_runtime:
            if self.is_idle or not self.arsenal_runtime.activate():
                return False
            x, y = self._last_combat_center or (100.0, 270.0)
            self.arsenal_runtime.effect("overdrive", x, y, 0.7, 45.0)
            return True
        if self.is_idle or self.mod("overdrive", 0) < 1:
            return False
        if self.overdrive_cd > 0 or self.overdrive_timer > 0:
            return False
        self.overdrive_timer = 8.0
        self.overdrive_cd = 45.0
        return True

    def activate_shield_guard(self, *, manual=True):
        if self._end_blocked():
            return False
        """Briefly reduce incoming combat damage; never persists to a save."""
        if self.is_idle or self.shield_guard_cd > 0.0:
            return False
        bastion = self.bastion_runtime
        self.shield_guard_timer = bastion.stats.shield_duration if bastion else 1.15
        self.shield_guard_cd = bastion.stats.shield_ready if bastion else 5.0
        self._shield_manual = manual
        self.interior_hangar.begin_defense("shield", manual)
        if self.commander_runtime:
            self.commander_runtime.metrics['manual_inputs' if manual else 'assist_inputs'] += 1
        if bastion:
            bastion.shield_started()
        boss = self.boss_ref
        if (boss is not None and boss.enemy_type == "dreadmaw_behemoth"
                and boss.dreadmaw_state and boss.dreadmaw_state.action == "drain"
                and boss.dreadmaw_state.stage in ("prepare", "active")):
            self._interrupt_dreadmaw(boss)
        return True

    def set_manual_target(self, enemy):
        self._command_manual_target()
        if enemy is None:
            self.manual_target = self.manual_module = None
            self.interior_hangar.select(None)
            return True
        if enemy not in self.enemies or enemy.hp <= 0:
            return False
        if self.manual_target is enemy:
            self.manual_target = self.manual_module = None
        else:
            self.manual_target, self.manual_module = enemy, None
        self.interior_hangar.select(self.manual_target, self.manual_module)
        return True

    def toggle_main_fire(self):
        if self.is_idle:
            return self.main_fire_enabled
        self.main_fire_enabled = not self.main_fire_enabled
        # Preserve the remaining cooldown across rapid toggles. Paused time
        # drains it to zero in update(), without accumulating future shots.
        return self.main_fire_enabled

    def _main_fire_salvos_due(self, dt):
        """Consume elapsed firing time while retaining fractional intervals."""
        self.auto_fire_timer -= max(0.0, dt)
        if self.auto_fire_timer > 0.0:
            return 0
        interval = self.attack_rate
        if not math.isfinite(interval) or interval <= 0.0:
            raise ValueError("Das Feuerintervall muss positiv und endlich sein.")
        count = 1 + math.floor(-self.auto_fire_timer / interval)
        self.auto_fire_timer += count * interval
        return count

    def set_manual_module(self, enemy, module):
        self._command_manual_target()
        if enemy not in self.enemies or module not in getattr(enemy, "boss_modules", []):
            return False
        if module.destroyed or not module.attackable:
            return False
        if self.manual_module is module:
            self.manual_target = self.manual_module = None
        else:
            self.manual_target, self.manual_module = enemy, module
        self.interior_hangar.select(self.manual_target, self.manual_module)
        return True

    def _dodge_offset(self, dt):
        self.dodge_cd = max(0.0, self.dodge_cd - dt)
        self.emp_cd = max(0.0, self.emp_cd - dt)
        self.emp_feedback_timer = max(0.0, self.emp_feedback_timer - dt)
        if self.dodge_timer <= 0.0:
            return 0.0
        self.dodge_elapsed = min(self.dodge_duration, self.dodge_elapsed + max(0.0, dt))
        phase = self.dodge_elapsed / max(.001, self.dodge_duration)
        self.dodge_offset_y = self.dodge_direction * self.dodge_distance * math.sin(math.pi * phase)
        self.dodge_timer = max(0.0, self.dodge_duration - self.dodge_elapsed)
        if self.dodge_timer <= 0.0:
            self.dodge_offset_y = 0.0
        return self.dodge_offset_y

    def activate_dodge(self, direction):
        if self._end_blocked():
            return False
        if (self.is_idle or not (TACTICAL_ABILITY_UNLOCKS.get("dodge", False)
                or getattr(self, "arena_tactical_enabled", False)
                or (self.commander_runtime and self.commander_runtime.stats.rank(3)))
                or self.dodge_cd > 0.0 or self.dodge_timer > 0.0):
            return False
        self.dodge_direction = -1 if int(direction) < 0 else 1
        commander = getattr(self, "commander_runtime", None)
        if commander and not commander.stats.rank(3):
            return False
        from skilltree_v2.commander import DODGE_CD
        duration = .6  # Keep the existing lateral movement and return trajectory.
        self.dodge_duration, self.dodge_timer, self.dodge_elapsed = duration, duration, 0.0
        self.dodge_cd = DODGE_CD if commander else 8.0
        self.interior_hangar.begin_defense("dodge", not getattr(self, "_assisted_action", False))
        if commander:
            commander.begin_dodge(not getattr(self, "_assisted_action", False))
            commander.fx("dodge", self._last_combat_center or (100., 270.), duration=.45)
        return True

    def _record_dodge_avoid(self, source=None, raw=0., *, eligible=None, hangar_eligible=True):
        if self.command_room and source is not None:
            self.command_room.counter(source, "dodge")
        self.dodge_avoided_hits += 1
        if hangar_eligible:
            self.interior_hangar.defense_success("dodge", self._hangar_count())
        recorder = getattr(self, "record_dodge_avoided", None)
        if callable(recorder): recorder()
        c = getattr(self, "commander_runtime", None)
        if eligible is None:
            eligible = c and self.dodge_elapsed <= c.stats.dodge_window + 1e-9
        if c and eligible and c.dodge_success():
            c.metrics['dodge_prevented'] += max(0., raw * (1. - self.mod('dr_pct', 0.))
                                                * (.25 if self.shield_guard_timer > 0 else 1.))
            if c.stats.rank(9):
                targets = self._commander_targets()
                target = next((e for e in (source, c.mark, self.manual_target) if any(t is e for t in targets)), None)
                if target is None and targets:
                    target = min(targets, key=lambda e: e.x)
                if target:
                    self._commander_strike(target, .75 * c.stats.reference_dps, 'counter')
            self._commander_defense(c.dodge_manual)

    def activate_emp(self, target=None, *, manual=True):
        if self._end_blocked():
            return False
        if self.commander_runtime:
            return self._commander_emp(target, manual)
        if (self.is_idle or not (TACTICAL_ABILITY_UNLOCKS.get("emp", False)
                or getattr(self, "arena_tactical_enabled", False)) or self.emp_cd > 0.0):
            return False
        target = target or self.manual_target or self.boss_ref
        if target not in self.enemies:
            self.emp_last_result = "no_target"
            return False
        attack = getattr(target, "active_attack", None)
        success = isinstance(attack, InterruptibleAttack) and attack.interrupt()
        if success:
            self._hangar_cancel_jam(target)
            if target.enemy_type == "dreadmaw_behemoth" and target.dreadmaw_state:
                self._interrupt_dreadmaw(target)
            emit_combat_event(target, "interrupted",
                              attack=getattr(attack, "attack_id", ""))
            target.boss_anim_interrupted_t = .35
        self.emp_cd = 20.0
        self.emp_last_result = "interrupted" if success else "failed"
        self.emp_feedback_timer = .65
        self.emp_feedback_pos = (float(target.x), float(target.y))
        recorder = getattr(self, "record_emp_result", None)
        if callable(recorder): recorder(success)
        return success

    @staticmethod
    def _logistics_salvage_window(target):
        attack = getattr(target, "active_attack", None)
        return (target.is_boss and target.hp > 0 and not phase_locked(target)
                and target.boss_attack_phase == "telegraph"
                and (attack is None or attack.result not in ("interrupted", "released")))

    def _commander_targets(self):
        return self._arsenal_targets((self.arsenal_runtime.muzzle or (100., 270.))[0])

    def activate_logistics(self):
        if self._end_blocked():
            return False
        l = self.logistics_runtime
        if not l or self.is_idle:
            return False
        targets = self._commander_targets()
        if not targets:
            return False
        target = next((e for e in targets if e is self.manual_target), None)
        target = target or min(targets, key=lambda e: (e.x, e.y))
        telegraph = self._logistics_salvage_window(target)
        prior_supply = l.metrics["supply_activations"]
        result = l.spend(valid=True, telegraph=telegraph)
        if result is None:
            return False
        damage, heal, charges = result
        before = target.hp
        applied = self._apply_enemy_damage(target, damage, "logistics")
        l.metrics["damage"] += min(before, applied)
        l.effect("spend", self._last_combat_center or (100., 270.), (target.x, target.y))
        if telegraph and l.stats.rank(8):
            l.effect("salvage", (target.x, target.y))
        if heal:
            actual_heal = self._heal_player(heal * self.max_player_hp, "logistics")
            l.metrics["healing"] += actual_heal
            if actual_heal > 0:
                l.effect("repair", self._last_combat_center or (100., 270.))
        if l.metrics["supply_activations"] > prior_supply:
            l.effect("supply", self._last_combat_center or (100., 270.))
        if target.hp <= 0 and not phase_locked(target):
            removed = set()
            self._arsenal_finish_target(target, removed, None)
            if id(target) in removed:
                self.enemies[:] = [e for e in self.enemies if e is not target]
        return True

    def _commander_strike(self, target, amount, kind, module=None, finalize=True):
        c = self.commander_runtime
        if (not c or target is None or target.hp <= 0 or phase_locked(target)
                or not any(e is target for e in self.enemies)):
            return 0.
        applied = self._apply_enemy_damage(target, amount, "commander", module=module)
        if applied:
            c.metrics[kind + "_damage"] += applied
            c.fx(kind, self._last_combat_center or (100., 270.), (target.x, target.y))
        if finalize and target.hp <= 0 and not phase_locked(target):
            removed = set()
            self._arsenal_finish_target(target, removed, None)
            if id(target) in removed:
                self.enemies[:] = [e for e in self.enemies if e is not target]
        return applied

    def _commander_defense(self, manual):
        c = self.commander_runtime
        if (c and c.valid_mark(self._commander_targets())):
            target, module = c.mark, c.module
            amount = c.defense(manual)
            if amount:
                self._commander_strike(target, amount * getattr(self, "_hangar_chain_ratio", 1.), "superiority", module)

    def _commander_assist(self, center, targets):
        c = self.commander_runtime
        if not c:
            return
        if c.stats.rank(6) and self.emp_cd <= 0:
            interruptible = next((e for e in targets if self._commander_can_interrupt(e)
                                  and id(e) not in c.immune), None)
            nearby = False
            for p in self.projectiles:
                if (p.kind != 'enemy' or not p.interceptable or p.cancelled or
                        math.hypot(p.x-center[0], p.y-center[1]) > 120.):
                    continue
                rear, front, radius = projectile_core(p)
                end = (p.x + p.vx*p.speed*.6, p.y + p.vy*p.speed*.6)
                if hit_geometry.moving_capsule_time((p.x,p.y), end, center, center,
                        self.ship_shape(), (p.vx,p.vy), rear, front, radius, self.ship_collision_angle) is not None:
                    nearby = True
                    break
            if (interruptible and c.stats.rank(7)) or nearby:
                self.activate_emp(interruptible, manual=False)
                return
        if (self.shield_guard_timer > 0 or not c.stats.rank(3)
                or self.dodge_cd > 0 or self.dodge_timer > 0):
            return
        horizon = c.stats.dodge_window
        threats = []
        for p in self.projectiles:
            if p.kind != 'enemy' or p.cancelled or p.tactical_pause > 0 or self.room_scan_timer > 0:
                continue
            rear, front, radius = projectile_core(p)
            end = (p.x + p.vx*p.speed*horizon, p.y + p.vy*p.speed*horizon)
            t = hit_geometry.moving_capsule_time((p.x, p.y), end, center, center,
                self.ship_shape(), (p.vx, p.vy), rear, front, radius, self.ship_collision_angle)
            if t is not None:
                threats.append(p)
        if threats:
            direction = -1 if center[1] > 420 else 1 if center[1] < 120 else (
                1 if sum(p.y for p in threats)/len(threats) < center[1] else -1)
            self._assisted_action = True
            try:
                self.activate_dodge(direction)
            finally:
                self._assisted_action = False

    @staticmethod
    def _commander_can_interrupt(target):
        attack = getattr(target, 'active_attack', None)
        telegraph = (target.boss_attack_phase == 'telegraph'
                     or getattr(target, 'spire_state', '') == 'charging')
        return telegraph and isinstance(attack, InterruptibleAttack) and attack.can_interrupt_now

    @staticmethod
    def _commander_protected_telegraph(target):
        attack = getattr(target, 'active_attack', None)
        if isinstance(attack, InterruptibleAttack):
            return (not attack.interruptible and attack.state == 'windup'
                    and (target.boss_attack_phase == 'telegraph'
                         or getattr(target, 'spire_state', '') == 'charging'))
        if target.is_boss:
            return (target.boss_attack_phase == 'telegraph'
                    and authored_bosses.current_sequence(target) is not None)
        action = target.normal_action
        spec = normal_enemies.PROFILES.get(target.enemy_type)
        return bool(action and spec and action.stage == 'attack'
                    and action.elapsed < spec.duration * spec.release_frame / normal_enemies.FRAME_COUNT)

    def _commander_emp(self, target, manual):
        from skilltree_v2.commander import EMP_CD, EMP_RADIUS, INTERRUPT_IMMUNITY
        c = self.commander_runtime
        if self.is_idle or not c.stats.rank(6) or self.emp_cd > 0:
            return False
        c.metrics['manual_inputs' if manual else 'assist_inputs'] += 1
        c.emp_id += 1
        c.emp_ready = self.emp_cd = EMP_CD
        pos = self._last_combat_center or (100., 270.)
        c.fx('emp', pos, duration=.7)
        paused = 0
        for p in self.projectiles:
            if (p.kind == 'enemy' and p.interceptable and not p.cancelled
                    and math.hypot(p.x-pos[0], p.y-pos[1]) <= EMP_RADIUS):
                p.tactical_pause = max(p.tactical_pause, .30 * c.stats.rank(6), self.room_scan_timer)
                paused += 1
        c.metrics['paused_projectiles'] += paused
        targets = self._commander_targets()
        target = next((e for e in (target, self.manual_target, c.mark, self.boss_ref)
                       if any(t is e for t in targets)), None)
        success = False
        if target and c.stats.rank(7):
            attack = getattr(target, 'active_attack', None)
            if (id(target) not in c.immune and self._commander_can_interrupt(target)
                    and attack.interrupt()):
                success = True
                self._hangar_cancel_jam(target)
                c.immune[id(target)] = (target, INTERRUPT_IMMUNITY)
                if target.enemy_type == 'dreadmaw_behemoth' and target.dreadmaw_state:
                    self._interrupt_dreadmaw(target)
                emit_combat_event(target, 'interrupted', attack=attack.attack_id)
                target.boss_anim_interrupted_t = .35
                c.metrics['interruptions'] += 1
                c.fx('interrupt', (target.x, target.y))
                self._commander_strike(target, .8 * c.stats.reference_dps, 'signal')
            elif self._commander_protected_telegraph(target):
                self._commander_strike(target, .4 * c.stats.reference_dps, 'signal')
                success = True
        contact = success or paused > 0
        c.metrics['tactical_success' if contact else 'tactical_failure'] += 1
        self.emp_last_result = 'interrupted' if success and id(target) in c.immune else 'contact' if contact else 'failed'
        self.emp_feedback_timer, self.emp_feedback_pos = .65, pos
        if contact:
            self._commander_defense(manual)
        recorder = getattr(self, 'record_emp_result', None)
        if callable(recorder): recorder(contact)
        return contact

    def activate_room_scan(self):
        if self._end_blocked():
            return False
        import fortress_room_system
        if self.is_idle or self.room_scan_charges <= 0 or self.room_scan_timer > 0:
            return False
        self.room_scan_charges -= 1
        self.room_scan_timer = fortress_room_system.SCAN_SECONDS
        c = self.commander_runtime
        if c:
            for p in self.projectiles:
                if p.kind == 'enemy':
                    p.tactical_pause = max(p.tactical_pause, self.room_scan_timer)
            c.scan()
        return True

    def _resolve_boss_depletion(self, enemy):
        state = begin_depletion(enemy)
        if state:
            if self.champion_v2_runtime:
                self.champion_actions.clear()
                self.champion_v2_runtime.clear_transients()
            self._hangar_cancel_jam(enemy)
            if enemy.enemy_type == "obsidian_mantis" and enemy.mantis_state:
                enemy.mantis_state.reset()
                enemy.boss_sequence_key = ""
                enemy.boss_sequence_facing_right = None
                self.boss_sequence_fx[:] = [fx for fx in self.boss_sequence_fx
                    if fx.get("mantis_owner") != id(enemy)]
            if enemy.enemy_type == "dreadmaw_behemoth" and enemy.dreadmaw_state:
                enemy.dreadmaw_state.reset()
                self.boss_active_beams[:] = [b for b in self.boss_active_beams
                    if b.get("owner") is not enemy]
                self.boss_live_fx[:] = [fx for fx in self.boss_live_fx
                                        if fx.get("owner") is not enemy]
                self.boss_sequence_fx[:] = [fx for fx in self.boss_sequence_fx
                    if fx.get("boss_owner_id") != id(enemy)]
                for p in self.projectiles:
                    if p.kind == "enemy" and p.boss_owner_id == id(enemy):
                        p.cancelled = True
            emit_combat_event(enemy, "phase_start" if state == "transforming" else "death",
                              payload={"phase": 2} if state == "transforming" else None)
            if state == "dying" and enemy.enemy_type == "void_lurker":
                self.boss_sequence_fx.append({"key": "void_collapse", "x": enemy.x,
                    "y": enemy.y, "age": 0., "duration": enemy.boss_phase_duration,
                    "width": 180., "height": 180., "right": False})
        return state

    def _advance_boss_phases(self, dt):
        finished = []
        for enemy in self.enemies:
            if not phase_locked(enemy):
                continue
            event = advance_phase(enemy, dt)
            if event == "phase_complete":
                emit_combat_event(enemy, event, payload={"phase": 2})
            elif event == "death_complete":
                self._grant_kill_rewards(enemy)
                self._spawn_explosion(enemy.x, enemy.y, enemy.enemy_type, is_boss=True)
                self._quest_kill_book()
                finished.append(enemy)
                if self.boss_ref is enemy:
                    self.boss_ref = None
        for enemy in finished:
            self.enemies.remove(enemy)

    def _queue_normal_death(self, enemy):
        if not enemy.is_boss and enemy.enemy_type in normal_enemies.PROFILES:
            self.normal_deaths.append({
                "kind": enemy.enemy_type, "x": enemy.x, "y": enemy.y, "age": 0.,
                "duration": normal_enemies.DEATH_SECONDS,
                "right": bool(enemy.normal_action and enemy.normal_action.facing_right)})

    def _arsenal_targets(self, muzzle_x):
        runtime = self.arsenal_runtime
        targets = []
        for enemy in self.enemies:
            if enemy.hp <= 0 or phase_locked(enemy):
                continue
            defense = getattr(enemy, "defense_state", None)
            if defense and defense.invulnerable:
                continue
            if enemy.is_boss and not self._in_player_range(enemy):
                continue
            limit = BOSS_HOLD_X.get(enemy.enemy_type, 400.0) if enemy.is_boss else 450.0
            if muzzle_x <= enemy.x <= runtime.range_limit(muzzle_x, limit):
                targets.append(enemy)
        return targets

    def _fire_arsenal_salvo(self, muzzle, targets, cx):
        runtime = self.arsenal_runtime
        c = self.commander_runtime
        primary = next((e for e in (self.manual_target, c.mark if c else None)
                        if any(t is e for t in targets)), None) or min(targets, key=lambda e: e.x)
        selected_module = self.manual_module if primary is self.manual_target else None
        primary, selected_module = self._command_primary(primary, selected_module)
        others = sorted((e for e in targets if e is not primary), key=lambda e: (e.x, e.y))
        kx, ky = muzzle
        runtime.muzzle = (kx, ky)
        runtime.target_id = id(primary)
        ammo = self.research.fire_ammo()
        self.research.shot_effect((kx, ky), ammo)
        salvo = runtime.new_salvo(random.random(),
            (self._champion_v2().crit_bonus(self, primary) if any(s.get("kind") for s in self.champ_skills)
             else self.crit_buff_pct if self.crit_buff_t > 0 else 0.0), special=bool(ammo))
        energy_factor = self._energy_factor(0)
        salvo.main_value *= energy_factor
        salvo.champion_bonus = (self._champion_v2().main_salvo_bonus(self, salvo.id)
                                if any(s.get("kind") for s in self.champ_skills) else 0.)
        for lane in range(1 + runtime.stats.side_count):
            target = primary if lane == 0 or lane > len(others) else others[lane - 1]
            module = selected_module if target is primary else None
            if module is not None and (module.destroyed or not module.attackable):
                module = None
            tx, ty = module.world_position(target, cx) if module else (target.x, target.y)
            angle = math.atan2(ty - ky, tx - kx)
            if lane and target is primary:
                spread = 2.0 if runtime.stats.side_count == 1 else 4.0
                angle += math.radians(-spread if lane == 1 else spread)
            limit = BOSS_HOLD_X.get(target.enemy_type, 400.0) if target.is_boss else 450.0
            projectile = Projectile(kx, ky, math.cos(angle), math.sin(angle),
                runtime.stats.main_damage * energy_factor * (1.55 if self.research.weapon == "F01" else 1.) *
                (1.0 if lane == 0 else arsenal.SIDE_FACTOR),
                (0, 255, 255) if lane == 0 else (110, 215, 255), 4,
                speed=runtime.stats.projectile_speed * (.8 if self.research.weapon == "F01" else 1.), kind="player",
                piercing=runtime.stats.pierce_rank > 0 and not ammo, arsenal_salvo=salvo,
                arsenal_lane=lane, arsenal_max_x=runtime.range_limit(kx, limit))
            projectile.research_weapon = self.research.weapon
            projectile.research_ammo = ammo if lane == 0 and ammo else ""
            projectile.research_special_salvo = bool(ammo)
            projectile.target_module_id = module.component_id if module else None
            projectile.target_module_owner = id(target) if module else None
            projectile.target_owner_id = id(target)
            projectile.weapon_level = self.dmg_level
            projectile.weapon_view = self.weapon_art_view
            projectile.weapon_art_scale = self.weapon_art_scale
            projectile.weapon_modular_fx = self.weapon_modular_fx
            self.projectiles.append(projectile)
            self._record_arena_projectile("player", False)
        aim = math.atan2(primary.y - ky, primary.x - kx)
        self.muzzle_flashes.append([kx, ky, aim, 0.08])
        muzzle_strength = max(0.0, runtime.stats.main_damage / runtime.stats.support_damage - 1.0)
        runtime.effect("cadence" if salvo.cadence_bonus else "muzzle",
                       kx, ky, 0.16, 8.0 + runtime.stats.side_count * 2 + 16 * muzzle_strength)
        SFX.play("shoot", 0.3)

    def _arsenal_finish_target(self, enemy, removed, active_ids):
        if (enemy.hp > 0 or phase_locked(enemy) or id(enemy) in removed
                or (active_ids is not None and id(enemy) not in active_ids)):
            return
        self._grant_kill_rewards(enemy)
        self._spawn_explosion(enemy.x, enemy.y, enemy.enemy_type, is_boss=enemy.is_boss)
        self._quest_kill_book()
        removed.add(id(enemy))
        if active_ids is not None:
            active_ids.discard(id(enemy))

    def _arsenal_secondary(self, enemy, raw, kind, removed, active_ids):
        if enemy.hp <= 0 or phase_locked(enemy) or id(enemy) in removed:
            return
        before = enemy.hp
        applied = self._apply_enemy_damage(enemy, raw, kind)
        self.arsenal_runtime.metrics[kind + "_damage"] += min(before, applied)
        self._arsenal_finish_target(enemy, removed, active_ids)

    def _arsenal_hit(self, p, enemy, module, x, y, removed, active_ids):
        """Resolve one physical contact. Return whether this projectile may continue."""
        runtime, salvo = self.arsenal_runtime, p.arsenal_salvo
        follow = len(p.hit_targets)
        p.hit_targets.append(enemy)
        if follow:
            if follow > runtime.stats.pierce_rank:
                return False
            raw = runtime.reserve_secondary(salvo, p.damage * salvo.crit_factor *
                                             arsenal.PIERCE_FACTORS[follow - 1])
            if raw > 0:
                self._arsenal_secondary(enemy, raw, "arsenal_pierce", removed, active_ids)
                runtime.effect("pierce", x, y, 0.24, 12.0)
        else:
            c = self.commander_runtime
            mark_bonus = c.bonus(enemy, module) if c else 0.
            bonus = self._command_bonus(enemy, module, position=(x, y))
            raw = (p.damage * salvo.crit_factor *
                   (runtime.primary_bonus(salvo, enemy.is_boss, mark_bonus) + bonus
                    + getattr(salvo, "champion_bonus", 0.)) *
                   self.research.direct_factor(p.research_ammo))
            if self.champion_v2_runtime and self.champion_v2_runtime.captain(self, "solaris"):
                raw *= 1.12
            before = module.hp if module is not None else enemy.hp
            factor, bypass = self.research.direct_hit(p, module)
            applied = self._apply_enemy_damage(enemy, raw * factor, "cannon", module=module,
                                               command_direct=True, bypass_relay=bypass)
            if applied > 0 and self.champion_v2_runtime:
                self.champion_v2_runtime.direct_hit(self, enemy, salvo.id)
            if applied > 0 and p.arsenal_lane == 0:
                self.interior_hangar.direct_hit(enemy, module, self._hangar_count())
            if applied <= 0:
                return False
            if p.research_ammo:
                self._research_contact(p.research_ammo, enemy, module, p.damage * salvo.crit_factor, x, y)
            if applied > 0:
                if self.survival_runtime and self.survival_runtime.stats.rank(7) and p.arsenal_lane == 0:
                    u = self.survival_runtime
                    event = ("leech", salvo.id)
                    if event not in u.events:
                        healing = u.leech(min(before, applied), self.max_player_hp,
                                          self.max_player_hp - self.player_hp)
                        restored = self._heal_player(healing, "leech", event)
                        if restored > 0:
                            u.effect("leech", (x, y), self._last_combat_center or (100., 270.))
                runtime.confirm_primary(salvo)
                lane = "main" if p.arsenal_lane == 0 else "side"
                runtime.metrics[lane + "_hits"] += 1
                runtime.metrics[lane + "_damage"] += min(before, applied)
                runtime.metrics["critical_hits"] += int(salvo.critical)
                if c and enemy.hp > 0 and not phase_locked(enemy) and (module is None or not module.destroyed):
                    extra = c.chain_hit(enemy, module)
                    if extra:
                        self._hangar_chain_ratio = 1.
                    if extra and enemy.hp > 0 and not phase_locked(enemy):
                        self._commander_strike(enemy, extra, 'chain', module, finalize=False)
                if salvo.critical:
                    runtime.effect("critical", x, y, 0.25, 16.0)
                if runtime.stats.splash and not p.research_special_salvo and not salvo.splash_checked:
                    salvo.splash_checked = True
                    candidates = sorted((math.hypot(o.x-x, o.y-y), i, o)
                        for i, o in enumerate(self.enemies) if o is not enemy and o.hp > 0
                        and id(o) not in removed and not phase_locked(o)
                        and not (o.defense_state and o.defense_state.invulnerable)
                        and math.hypot(o.x-x, o.y-y) <= arsenal.SPLASH_RADIUS)
                    candidates = candidates[:2]
                    if candidates:
                        total = runtime.reserve_secondary(salvo, arsenal.SPLASH_FACTOR * salvo.main_value)
                        runtime.effect("splash", x, y, 0.45, arsenal.SPLASH_RADIUS)
                        for _, _, other in candidates:
                            self._arsenal_secondary(other, total / len(candidates), "arsenal_splash",
                                                   removed, active_ids)
                self._spawn_damage(x, y - 15, applied, (255, 190, 76) if salvo.critical
                                   else (0, 255, 255), big=salvo.critical)
            self._arsenal_finish_target(enemy, removed, active_ids)
        return (p.piercing and follow < runtime.stats.pierce_rank
                and salvo.secondary_used < arsenal.SECONDARY_CAP * salvo.main_value)

    def _apply_enemy_damage(self, enemy, raw, source="cannon", module=None, *, command_direct=False, bypass_relay=False):
        raw = max(0.0, float(raw))
        director = getattr(self, "series_director", None)
        if director and director.mode.KEY == "anomalies":
            raw *= director.mode.outgoing(director, source, self.combat_time)
        galaxy = getattr(self, "endgame_director", None)
        if galaxy and module is None and galaxy.protected_body(enemy):
            return 0
        if galaxy and not bypass_relay and galaxy.protected(enemy):
            raw *= .5
        if not enemy.is_boss and enemy.enemy_type in normal_enemies.PROFILES and enemy.hp <= 0:
            return 0
        if phase_locked(enemy):
            return 0
        if enemy.is_boss and enemy.defense_state and enemy.defense_state.invulnerable:
            return 0
        if galaxy and enemy.is_boss and raw > 0 and module is None:
            galaxy.strike(enemy)
        if module is not None:
            if module.destroyed or not module.attackable:
                return 0
            dr = module.dr if module.dr is not None else (enemy.dr if enemy.is_boss else 0.0)
            applied = min(module.hp,
                          max(1, int(raw * (1.0 - max(0.0, min(.95, dr)))))
                          if raw > 0 else 0)
            if self.crew_room and source == "drone" and not self.is_idle:
                applied += min(module.hp - applied, self.crew_room.drone_bonus(enemy, applied, module))
            module.hp = max(0.0, module.hp - applied)
            if enemy.enemy_type == "spire_walker" and applied:
                enemy.spire_module_reaction_t = .35
            self.module_damage_dealt += applied
            director = getattr(self, "series_director", None)
            if director:
                director.module_hit(enemy, source, applied)
            recorder = getattr(self, "record_module_damage", None)
            if callable(recorder): recorder(applied)
            if module.hp <= 0:
                module.destroyed = True
                self.modules_destroyed += 1
                if enemy.enemy_type == "spire_walker":
                    self.boss_sequence_fx.append({"key": "spire_generator",
                        "x": enemy.x + module.offset_x, "y": enemy.y + module.offset_y,
                        "age": 0., "duration": .6, "width": 55., "height": 55.,
                        "right": False})
                    if spire_generator_count(enemy) <= 0:
                        enemy.spire_power_failure_t = 2.
                if module.destroy_behavior == "open_armor":
                    enemy.defense_state = enemy.defense_state or BossDefenseState()
                    enemy.defense_state.armor_state = "open"
                elif module.destroy_behavior == "disable_shield":
                    enemy.defense_state = enemy.defense_state or BossDefenseState()
                    enemy.defense_state.shield_active = False
                elif module.destroy_behavior == "vulnerable":
                    enemy.defense_state = enemy.defense_state or BossDefenseState()
                    enemy.defense_state.vulnerable = True
                recorder = getattr(self, "record_module_destroyed", None)
                if callable(recorder): recorder()
            return applied
        state = enemy.defense_state if enemy.is_boss else None
        if state and state.invulnerable:
            applied = 0
        else:
            multiplier = 1.0
            if enemy.is_boss:
                multiplier *= 1.0 - enemy.dr
                if source != "champion_v2" and (not source.startswith("research_") or source == "research_beam"):
                    multiplier *= 1.0 + self.mod("boss_dmg_pct", 0.0)
            if state:
                if state.armor_state == "closed":
                    armor = max(0.0, min(.95, state.closed_armor_dr))
                    if command_direct and self.command_room:
                        armor = self.command_room.armor(enemy, module, armor)
                    multiplier *= 1.0 - armor
                if state.shield_active:
                    multiplier *= 1.0 - max(0.0, min(.95, state.shield_dr))
                if state.vulnerable:
                    multiplier *= max(0.0, state.vulnerability_multiplier)
                multiplier *= max(0.0, state.damage_multiplier)
            if enemy.is_boss and enemy.enemy_type == "colossal_armadillo":
                shell = armadillo_incoming_damage_multiplier(enemy.armadillo_state)
                # The armadillo's shell is a separate, authored defense layer.
                if (command_direct and self.command_room
                        and not (state and state.armor_state == "closed")
                        and enemy.armadillo_state in ("approach", "guarded", "windup")):
                    shell = 1. - self.command_room.armor(enemy, None, 1. - shell)
                multiplier *= shell
            if enemy.is_boss and enemy.enemy_type == "spire_walker":
                if spire_generator_count(enemy) <= 0:
                    multiplier *= SPIRE_WALKER_COMBAT[
                        "depowered_body_damage_multiplier"]
            if source != "champion_v2" and (not source.startswith("research_") or source == "research_beam") and self.mod("bully", 0.0) > 0 and enemy.hp < enemy.max_hp * .5:
                multiplier *= 1.0 + self.mod("bully", 0.0)
            applied = (max(0., raw * multiplier) if source.startswith("research_") or source in ("bastion", "survival", "commander", "logistics")
                       else max(1, int(raw * multiplier)))
            if self.crew_room and source == "drone" and not self.is_idle:
                applied += min(max(0., enemy.hp - applied), self.crew_room.drone_bonus(enemy, applied))
            director = getattr(self, "series_director", None)
            if director:
                director.body_hit(enemy, min(enemy.hp, applied), self.combat_time, source)
            enemy.hp = max(0.0, enemy.hp - applied)
            if self.logistics_runtime and enemy.hp <= 0 and applied > 0:
                enemy._logistics_recursive = source == "logistics"
            if state:
                self.defense_damage_reduced += max(0.0, raw - applied)
        recorder = getattr(self, "record_arena_damage", None)
        if callable(recorder): recorder(source, raw, applied)
        enemy.hit_flash = .15
        if enemy.is_boss:
            if applied > 0:
                request_boss_hurt(enemy, HURT_T_S)
        elif enemy.enemy_type not in normal_enemies.PROFILES or enemy.hurt_t <= 0:
            enemy.hurt_t = HURT_T_S
        if applied > 0:
            emit_combat_event(enemy, "damage_taken", payload={"source": source})
        if enemy.hp <= 0 and not self._resolve_boss_depletion(enemy):
            self._queue_normal_death(enemy)
            emit_combat_event(enemy, "death")
        return applied

    def activate_champ_skill(self, idx: int) -> bool:
        if self._end_blocked():
            return False
        """Activate once; Nova's damage resolves at the animated contact."""
        from champion_combat_visuals import ChampionAction
        if self.is_idle or not (0 <= int(idx) < len(self.champ_skills)):
            return False
        i = int(idx)
        if i >= len(self.champ_cd) or self.champ_cd[i] > 0:
            return False
        sk = self.champ_skills[i]
        key = sk.get("key")
        if sk.get("kind") and "stars" in sk and "level" in sk:
            return self._champion_v2().start(self, i)
        if key == "nova":
            target = self.manual_target if (
                self.manual_target in self.enemies and self.manual_target.is_boss
                and self.manual_target.enemy_type == "spire_walker"
                and self._in_player_range(self.manual_target)) else None
            if target is None:
                target = min((e for e in self.enemies if e.hp > 0 and self._in_player_range(e)),
                             key=lambda e: e.x, default=None)
            if target is None:
                return False
            module = (self.manual_module if self.manual_target is target
                      and self.manual_module is not None
                      and not self.manual_module.destroyed else None)
            self.champion_actions.append(ChampionAction(key, target, module))
            c = self.commander_runtime
            base = float(sk.get("cd", 10.0))
            self.champ_cd[i] = c.stats.champion_cd(base) if c else base
            if c:
                c.metrics["champion_activations"] += 1
                c.metrics["champion_cooldown_total"] += self.champ_cd[i]
            return True
        if not self._resolve_champ_skill(i):
            return False
        if key in ("ingenieur", "lyra"):
            target = self.manual_target or min(
                (e for e in self.enemies if e.hp > 0), key=lambda e: e.x, default=None)
            self.champion_actions.append(ChampionAction(key, target, resolved=True))
        return True

    def _champion_v2(self):
        if self.champion_v2_runtime is None:
            from champion_combat_v2 import ChampionRuntime
            self.champion_v2_runtime = ChampionRuntime()
        return self.champion_v2_runtime

    def advance_champion_actions(self, dt):
        if self.is_defeated or self.stage_cleared:
            self.champion_actions.clear()
            if self.champion_v2_runtime:
                self.champion_v2_runtime.clear()
            return
        if self.champion_v2_runtime:
            self.champion_v2_runtime.advance(self, dt)
        from champion_combat_visuals import ChampionAction, NOVA_CONTACT
        for action in self.champion_actions:
            if not isinstance(action, ChampionAction):
                continue
            action.age += max(0.0, float(dt))
            if action.key == "nova" and not action.resolved and action.age >= NOVA_CONTACT:
                action.resolved = True
                idx = next((i for i, sk in enumerate(self.champ_skills)
                            if sk.get("key") == action.key), None)
                if (idx is not None and action.target in self.enemies
                        and action.target.hp > 0 and not phase_locked(action.target)):
                    self._resolve_champ_skill(idx, scheduled=True, target=action.target,
                                              module=action.module)
        self.champion_actions[:] = [a for a in self.champion_actions if a.age < a.duration]

    def _resolve_champ_skill(self, idx: int, scheduled=False, target=None, module=None) -> bool:
        """AUFTRAG 8: Aktive Faehigkeit eines ausgeruesteten Champions.
        idx = Index in champ_skills (Reihenfolge der HUD-Buttons). Wirkt
        nur im aktiven Gefecht (is_idle -> False). Liefert True, wenn die
        Faehigkeit ausgeloest wurde; False bei Abklingzeit/ohne Ziel.
        Effektwerte (mult/crit_pct/dur/heal_pct) stehen in
        rpg_config.CHAMPION_SKILLS und werden von main.py mitgeliefert."""
        if self.is_idle or not (0 <= int(idx) < len(self.champ_skills)):
            return False
        i = int(idx)
        sk = self.champ_skills[i]
        if not scheduled and self.champ_cd[i] > 0.0:
            return False
        key = sk.get("key")

        if key == "nova":
            # PLASMASTOSS: ein Schlag mit 4x Kanonenschaden aufs vorderste
            # Ziel (das dem Schiff am naechsten steht). Boss-Panzerung und
            # BOSS-JAEGER wirken wie bei normalen Projektil-Treffern; Krit
            # ist bewusst ausgenommen (Spezialfaehigkeit, kein Schuss).
            ziel = (self.manual_target if self.manual_target in self.enemies
                    and self.manual_target.is_boss
                    and self.manual_target.enemy_type == "spire_walker"
                    and self._in_player_range(self.manual_target) else None)
            if scheduled:
                ziel = target
            if ziel is None:
                for e in self.enemies:
                    if (e.hp > 0 and self._in_player_range(e)
                            and (ziel is None or e.x < ziel.x)):
                        ziel = e
            if ziel is None:
                return False
            dmg = self.support_cannon_damage * float(sk.get("mult", 4.0))
            pre_defense_dmg = dmg
            if not scheduled:
                module = (self.manual_module if self.manual_target is ziel
                          and self.manual_module is not None
                          and not self.manual_module.destroyed else None)
            elif module is not None and (module.destroyed or not module.attackable):
                module = None
            dmg = self._apply_enemy_damage(ziel, pre_defense_dmg, "champion",
                                           module=module)
            ziel.hit_flash = 0.15
            hit_x, hit_y = module.world_position(ziel, self._dodge_base_center[0]) \
                if module and self._dodge_base_center else (ziel.x, ziel.y)
            self._spawn_damage(hit_x, hit_y - 34, dmg, (255, 190, 76), big=True)
            for _a in range(16):                 # Einschlags-Partikel
                self.particles.append(Particle(
                    hit_x + random.uniform(-14, 14),
                    hit_y + random.uniform(-14, 14),
                    random.uniform(-140, 140), random.uniform(-140, 60),
                    (176, 120, 255), random.uniform(2.0, 5.5), 0.4, 0.4))
            if ziel.hp <= 0 and not phase_locked(ziel) and ziel in self.enemies:
                # gleiche Abwicklung wie ein Projektil-Kill (SCHRITT 1a):
                # Belohnungen + Explosion + Quest-Buchung.
                self._grant_kill_rewards(ziel)
                self._spawn_explosion(ziel.x, ziel.y, ziel.enemy_type,
                                      is_boss=getattr(ziel, "is_boss", False))
                self._quest_kill_book()
                self.enemies.remove(ziel)
            SFX.play("explosion", 0.35)

        elif key == "lyra":
            # ZIEL-OVERLAY: zeitlich begrenzter Krit-Bonus (wirkt in der
            # Projektil-Treffer-Schleife, siehe crit_chance dort).
            self.crit_buff_pct = float(sk.get("crit_pct", 0.25))
            self.crit_buff_t = max(self.crit_buff_t, float(sk.get("dur", 6.0)))
            SFX.play("upgrade", 0.4)

        elif key == "ingenieur":
            # FELD-REPARATUR: sofortige Heilung (% der max. Huille).
            heal = self.max_player_hp * float(sk.get("heal_pct", 0.12))
            vor = self.player_hp
            self._heal_player(heal, "engineer")
            geheilt = int(self.player_hp - vor)
            if geheilt > 0:
                self._spawn_damage(100, 210, f"+{geheilt}", (0, 255, 130),
                                   big=True)
            SFX.play("upgrade", 0.5)

        else:
            return False

        if scheduled:
            return True
        base_cd = float(sk.get("cd", 10.0))
        c = self.commander_runtime
        self.champ_cd[i] = c.stats.champion_cd(base_cd) if c else base_cd
        if c:
            c.metrics['champion_activations'] += 1
            c.metrics['champion_cooldown_total'] += self.champ_cd[i]
            if c.stats.rank(2):
                c.fx('champion', self._last_combat_center or (100., 270.), key)
        return True

    def _spawn_damage(self, x, y, value, color, big=False):
        """NEU PAKET 4: schwebende Schadenszahl am Trefferpunkt."""
        try:
            self.damage_numbers.append(DamageNumber(x=x, y=y, value=str(value), color=color, big=big))
        except AttributeError:
            pass
    
    @property
    def attack_rate(self):
        if self.arsenal_runtime:
            return self.arsenal_runtime.stats.interval(self.arsenal_runtime.active_left > 0,
                bool(self.logistics_runtime and self.logistics_runtime.supply_active)) * self.research.interval_factor
        base = float(PLAYER_DATA.get("base_fire_rate", 0.8))
        drive_rate = drive_fire_rate_multiplier(self.speed_level)
        rate = base * BAL_PLAYER_RATE / drive_rate
        rate *= self.mod("rate_mult", 1.0)          # NEU PAKET 4: SCHNELLFEUER
        if self.overdrive_timer > 0:                # NEU PAKET 4: UEBERTAKTUNG (x2)
            rate *= 0.5
        # AUFTRAG 4: Modifikator "adrenaline" -> "adrenaline_cool"
        # (kein Namenskonflikt mehr mit "adrenaline_dmg")
        if self.mod("adrenaline_cool", 0) >= 1 and self.player_hp < self.max_player_hp * 0.3:
            rate *= EMERGENCY_COOLING_INTERVAL_FACTOR
        return rate * self.research.interval_factor
    
    @property
    def cannon_count(self):
        return 1

    @property
    def main_cannon_type(self):
        override = getattr(self, "cannon_mode_override", None)
        if override is not None:
            return cannon_type(override)
        # Older runtime builds may still supply extra_cannons. Skill levels
        # remain stored under waffen_salve and require no save migration.
        level = self.mod("cannon_multilauf", self.mod("extra_cannons", 0))
        return cannon_type(level)

    # ------------------------------------------------------------------
    # PUNKT 3 (AUFTRAG): EINE Berechnungsgrundlage fuer Spiel + Simulatoren.
    # tools/simulate_boss / simulate_economy / simulate_campaign rufen
    # nur noch total_dps() auf - die Formeln stehen GENAU HIER und nicht
    # mehr kopiert in den Tools. Der echte Treffer-Pfad (Projektil-Schleife,
    # Krit-Wurf unten bei ~Z.1317) hat denselben Erwartungswert wie
    # expected_crit_mult(); salvo_damage() ist exakt die Summe der
    # Projectile.damage-Werte, die eine Salve erzeugt (Krit erst auf Hit).
    # ------------------------------------------------------------------
    def expected_crit_mult(self, include_lyra=True):
        """Erwartungswert-Multiplikator kritischer Treffer.
        include_lyra=False: Basis ohne zeitweises Lyra-Ziel-Overlay."""
        if self.arsenal_runtime:
            stats = self.arsenal_runtime.stats
            ch = min(arsenal.CRIT_CAP, stats.crit_chance +
                     (self.crit_buff_pct if include_lyra and self.crit_buff_t > 0 else 0))
            return 1.0 + ch * (stats.crit_multiplier - 1.0)
        ch = self.mod("crit_chance", 0.0)
        if include_lyra and self.crit_buff_t > 0.0:
            ch += self.crit_buff_pct          # LYRA ZIEL-OVERLAY (AUFTRAG 8)
        ch = max(0.0, min(1.0, ch))
        return 1.0 + ch * (self.mod("crit_mult", 2.0) - 1.0)

    def salvo_damage(self):
        """Expected damage of one main-cannon attack or beam interval."""
        if self.research.weapon == "F02":
            return .90 * self.cannon_damage * self.expected_crit_mult()
        if self.research.weapon == "F01":
            factor = 1.55
        elif self.research.weapon == "F14":
            factor = .8
        else:
            factor = 1.
        if self.arsenal_runtime:
            return factor * self.cannon_damage * (1 + arsenal.SIDE_FACTOR *
                self.arsenal_runtime.stats.side_count) * self.expected_crit_mult()
        return (factor * len(self.main_cannon_type.projectile_angles) * self.cannon_damage
                * self.expected_crit_mult())

    def cannon_dps(self, boss=False):
        result = self.salvo_damage() / max(0.05, self.attack_rate)
        if self.arsenal_runtime:
            stats = self.arsenal_runtime.stats
            z = stats.boss_bonus if boss else 0.0
            normal = 1.0 + min(arsenal.SITUATION_CAP, z)
            charged = 1.0 + min(arsenal.SITUATION_CAP, z + 0.20)
            result *= (0.75 * normal + 0.25 * charged) if stats.cadence and self.research.weapon != "F02" else normal
        return result * self._energy_factor(0)

    def configure_interior_energy(self, reactor_rank, defense_rank, config):
        self.energy_room = (energy_room.EnergyRuntime(reactor_rank, defense_rank, config,
                            self.research.aux) if not self.is_idle and (reactor_rank or defense_rank) else None)

    def _energy_factor(self, channel):
        return self.energy_room.factors()[channel] if self.energy_room else 1.

    def energy_transfer(self, src, dst):
        return bool(self.energy_room and not self.is_idle and not self.is_defeated
                    and not self.stage_cleared and self.energy_room.transfer(src, dst))

    def energy_activate(self, key):
        return bool(self.energy_room and not self.is_idle and not self.is_defeated
                    and not self.stage_cleared and self.energy_room.activate(key, self.max_player_hp))

    def configure_interior_crew(self, assignments, rank):
        import interior_crew
        self.crew_room = interior_crew.CrewRuntime(assignments, rank) if rank else None
        if self.crew_room and self.command_room:
            self.command_room.points = min(100., self.command_room.points + self.crew_room.command_bonus)

    def try_crew_repair(self, consume):
        crew = self.crew_room
        if (not self.is_idle and crew and not self.is_defeated and not self.stage_cleared
                and crew.should_repair(self.player_hp, self.max_player_hp)):
            if crew.free_repair:
                self.player_hp = min(self.max_player_hp, self.player_hp + crew.repair_fraction * self.max_player_hp)
            elif self.repair_uses_left <= 0 or not consume(crew.repair_fraction):
                return False
            crew.repaired_cell()
            return True
        return False

    def configure_interior_command(self, rank, loadout):
        self.command_room = command_room.CommandRuntime(rank, loadout) if rank else None
        self._command_barrage_index = 0

    def _command_targets(self):
        return [e for e in self.enemies if command_room.alive(e) and not phase_locked(e)
                and self._in_player_range(e)]

    @staticmethod
    def _command_closed_armor(enemy):
        if not enemy or not enemy.is_boss:
            return None
        state = enemy.defense_state
        if state and state.armor_state == "closed":
            return max(0., min(.95, state.closed_armor_dr))
        if (enemy.enemy_type == "colossal_armadillo"
                and enemy.armadillo_state in ("approach", "guarded", "windup")):
            return 1. - armadillo_incoming_damage_multiplier(enemy.armadillo_state)
        return None

    def _command_protection(self, enemy, module=None):
        if not command_room.alive(enemy, module) or phase_locked(enemy):
            return 0.
        if module is not None:
            dr = module.dr if module.dr is not None else (enemy.dr if enemy.is_boss else 0.)
            return max(0., 1. - max(0., min(.95, dr)))
        m = 1. - enemy.dr if enemy.is_boss else 1.
        state = enemy.defense_state if enemy.is_boss else None
        if state:
            if state.armor_state == "closed": m *= 1. - max(0., min(.95, state.closed_armor_dr))
            if state.shield_active: m *= 1. - max(0., min(.95, state.shield_dr))
            if state.vulnerable: m *= max(0., state.vulnerability_multiplier)
            m *= max(0., state.damage_multiplier)
        if enemy.is_boss and enemy.enemy_type == "colossal_armadillo":
            m *= armadillo_incoming_damage_multiplier(enemy.armadillo_state)
        return max(0., m)

    def activate_interior_command(self, key, *, target=None, module=None, alternate=None,
                                  alternate_module=None, point=None, mode="", reset_key=None, preview=False, use_reserve=False):
        if not preview and self._end_blocked():
            return "Störimpuls · 1 s Sperre"
        r = self.command_room
        if not r or self.is_idle or self.is_defeated or self.stage_cleared:
            return "Kommandozentrale nicht verfügbar"
        targets = self._command_targets()
        if target is None and key in ("decoy", "focus", "breach", "counter", "analysis", "fleet"):
            target, module = self.manual_target, self.manual_module
        if target is None and key in ("decoy", "focus", "breach", "counter", "analysis", "fleet"):
            target = targets[0] if targets else None
        valid = target is not None and any(e is target for e in targets)
        if not valid:
            target = module = None
        if alternate is not None and not any(e is alternate for e in targets):
            alternate = alternate_module = None
        if key == "decoy":
            eligible = self._command_decoy_eligible(target)
        elif key == "breach":
            eligible = self._command_closed_armor(target) is not None
        elif key == "barrage":
            eligible = point is not None and len(point) == 2 and all(math.isfinite(v) for v in point)
        else:
            eligible = True
        kw = dict(hp=self.player_hp, max_hp=self.max_player_hp, target=target, module=module,
                  alternate=alternate, alternate_module=alternate_module, point=point, mode=mode,
                  reset_key=reset_key, eligible=eligible, roles=self._hangar_roles())
        if use_reserve:
            if (not self.energy_room or not self.energy_room.can_reserve("command")
                    or key in energy_room.COMMAND_EXCLUDED):
                return "Kommandoreserve nicht verfügbar"
            kw["cost_discount"] = energy_room.RESERVE_DISCOUNT
        if preview:
            return r.reason(key, **kw)
        result = r.cast(key, **kw)
        if not result and self.crew_room and not self.is_idle:
            self.crew_room.enhance_command(r, key)
        if not result and use_reserve:
            self.energy_room.consume_reserve("command")
        return result

    def _command_protect_threshold(self):
        r = self.command_room
        a = r.active.get("fleet") if r else None
        return command_room.PROTECT_THRESHOLD if a and a.mode == "protect" else 0.

    def _command_pay(self, amount):
        # Debt bypasses all shields and hit-triggered systems.
        if amount <= 0 or self.player_hp <= 0:
            return
        before = self.player_hp
        self.player_hp = max(0., before - amount)
        if self.player_hp <= 0:
            self._survival_rescue(True)
        if self.player_hp <= 0 and self.mod("last_stand", 0) >= 1 and not self._last_stand_used:
            self._last_stand_used = True
            self.player_hp = max(1., self.max_player_hp * .30)

    def _command_bonus(self, enemy, module=None, drone=False, position=None):
        if not self.command_room:
            return 0.
        targets = self._command_targets() if "barrage" in self.command_room.active else ()
        return self.command_room.direct_bonus(enemy, module, drone=drone,
                                             targets=targets, position=position or (enemy.x, enemy.y))

    @staticmethod
    def _command_decoy_eligible(enemy):
        if enemy is None:
            return False
        if not enemy.is_boss:
            return bool(getattr(normal_enemies.PROFILES.get(enemy.enemy_type), "projectile", ""))
        return any(s.kind == "projectile" and len(s.releases) <= 1
                   for s in authored_bosses.sequences_for(enemy))

    def _command_aim(self, enemy, origin, destination):
        if not self.command_room or not self._command_decoy_eligible(enemy):
            return destination
        return self.command_room.decoy(enemy, origin, destination)

    def _command_primary(self, fallback, module=None):
        r = self.command_room
        if not r:
            return fallback, module
        if "analysis" in r.active:
            return r.analysis_target(fallback, self._command_protection)
        if "barrage" in r.active:
            candidates = r.barrage_targets(self._command_targets())
            if len(candidates) >= 2:
                target = candidates[self._command_barrage_index % len(candidates)]
                self._command_barrage_index += 1
                return target, None
        return fallback, module

    def _command_manual_target(self):
        if self.command_room:
            self.command_room.active.pop("analysis", None)
            self.command_room.active.pop("barrage", None)

    def configure_research(self, loadout):
        self.research = ResearchCombat(loadout if not self.is_idle else None)

    def research_action(self, action):
        if self.is_idle or self.is_defeated or self.stage_cleared:
            return False
        if action == "reserve_field":
            if not self.energy_room or not self.energy_room.can_reserve("field"):
                return False
            if self.research.activate("field", self, reserve=True):
                self.energy_room.consume_reserve("field")
                return True
            return False
        return self.research.activate(action, self)

    def _research_contact(self, mode, target, module, raw, x, y):
        if not mode:
            return
        bounce = self.research.on_hit(self, mode, target, module, raw, x, y)
        if bounce:
            other, damage = bounce
            dx, dy = other.x-x, other.y-y
            distance = math.hypot(dx, dy) or 1.
            self.projectiles.append(Projectile(x, y, dx/distance, dy/distance, damage,
                (176, 112, 255), 3, speed=480., kind="player",
                target_owner_id=id(other), research_secondary=True))

    def configure_interior_hangar(self, rank, slots):
        self.interior_hangar.configure(rank, slots)

    def _hangar_count(self):
        return sum(d.spawn_t > 0 for d in self.drones)

    def _hangar_roles(self, count=None):
        count = self._hangar_count() if count is None else count
        return self.interior_hangar.roles(count, loan=self.hangar_level == 1)

    def _hangar_offensive_ratio(self):
        roles = self._hangar_roles()
        return sum(r in hangar.OFFENSIVE for r in roles) / len(roles) if roles else 1.

    def activate_hangar_tech(self, mode):
        if self._end_blocked():
            return False
        if self.is_idle:
            return False
        unlocked = (bool(self.commander_runtime.stats.rank(3)) if self.commander_runtime else
                    bool(TACTICAL_ABILITY_UNLOCKS.get("dodge", False)
                         or getattr(self, "arena_tactical_enabled", False)))
        effect = self.interior_hangar.tech_use(mode, self._hangar_count(),
            self.shield_guard_cd, self.dodge_cd, unlocked, self.player_hp, self.max_player_hp)
        if effect is None:
            return False
        if mode == "shield":
            self.shield_guard_cd -= effect
        elif mode == "dodge":
            self.dodge_cd -= effect
        else:
            self.player_hp = min(self.max_player_hp, self.player_hp + effect)
        self.interior_hangar.effect("tech_" + mode, self._last_combat_center or (100., 270.))
        return True

    def _hangar_module(self, target):
        if not target or not target.is_boss:
            return None
        return next((m for m in getattr(target, "boss_modules", ())
                     if not m.destroyed and m.attackable), None)

    def _hangar_jam_timer(self, enemy):
        """Only timers which precede a not-yet-announced attack are eligible."""
        if (enemy.hp <= 0 or phase_locked(enemy)
                or (enemy.defense_state and enemy.defense_state.invulnerable)):
            return None
        attack = getattr(enemy, "active_attack", None)
        if isinstance(attack, InterruptibleAttack) and attack.state not in ("idle", "complete"):
            return None
        c = self.commander_runtime
        if c and id(enemy) in c.immune:
            return None
        if not enemy.is_boss:
            action = enemy.normal_action
            return "attack_cooldown" if action and action.stage == "approach" else None
        if enemy.boss_attack_phase != "rest":
            return None
        if enemy.enemy_type == "colossal_armadillo" and enemy.boss_phase == 1:
            return "armadillo_timer" if enemy.armadillo_state == "guarded" else None
        if enemy.enemy_type == "spire_walker":
            return None  # Multiple independent weapon timers; no single safe next attack.
        if authored_bosses.owns_sequences(enemy):
            if (not enemy.boss_sequence_key and not (enemy.mantis_state and
                    (enemy.mantis_state.follow_up or enemy.mantis_state.stage == "triggered"))
                    and not (enemy.dreadmaw_state and enemy.dreadmaw_state.action)):
                return "boss_sequence_wait"
            return None
        if enemy.enemy_type == "dragon":
            return None
        return "boss_attack_timer" if enemy.enemy_type in BOSS_ATTACKS else None

    def _hangar_can_jam(self, enemy):
        lock = self.interior_hangar.jam_locks.get(id(enemy))
        return (not lock or self.interior_hangar.clock + 1e-9 >= lock[1]) and bool(
            self._hangar_jam_timer(enemy))

    def _hangar_jam(self, enemy):
        if not self._hangar_can_jam(enemy):
            return False
        timer = self._hangar_jam_timer(enemy)
        delay = hangar.JAM_DELAY[int(enemy.is_boss)]
        setattr(enemy, timer, max(0., getattr(enemy, timer)) + delay)
        self.interior_hangar.jam_locks[id(enemy)] = (
            enemy, self.interior_hangar.clock + hangar.JAM_LOCK[int(enemy.is_boss)],
            timer, delay, enemy.boss_phase)
        self.interior_hangar.effect("jam", (enemy.x, enemy.y))
        self.interior_hangar.metrics["jams"] += 1
        self.interior_hangar.metrics["delay_seconds"] += delay
        return True

    def _hangar_cancel_jam(self, enemy):
        record = self.interior_hangar.jam_locks.get(id(enemy))
        if record:
            _, until, timer, delay, phase = record
            if phase == enemy.boss_phase and self._hangar_jam_timer(enemy) == timer:
                setattr(enemy, timer, max(0., getattr(enemy, timer) - delay))
            self.interior_hangar.jam_locks[id(enemy)] = (enemy, until, "", 0., phase)

    def _hangar_jammer_shot(self, dt, targets):
        h = self.interior_hangar
        if not self._hangar_roles().count("jammer") or h.clock < h.jam_ready:
            return
        drone = next((d for d in self.drones if d.spawn_t > 0 and
                      self._hangar_roles()[d.idx] == "jammer"), None)
        order = self.command_room.active.get("fleet") if self.command_room else None
        preferred = order.target if order and order.mode == "jam" else None
        target = (preferred if any(e is preferred and self._hangar_can_jam(e) for e in targets)
                  else next((e for e in targets if self._hangar_can_jam(e)), None))
        if drone is None or target is None:
            return
        dx, dy = target.x - drone.x, target.y - drone.y
        dist = math.hypot(dx, dy) or 1.
        self.projectiles.append(Projectile(drone.x, drone.y, dx / dist, dy / dist, 0.,
            (198, 108, 255), 4, speed=hangar.JAM_SPEED, kind="player", is_drone=True,
            target_owner_id=id(target), hangar_role="jammer"))
        h.jam_ready = h.clock + hangar.JAM_CD
        h.metrics["jam_shots"] += 1

    def _hangar_splash(self, primary, x, y, base, removed, active_ids):
        self.interior_hangar.effect("splash", (x, y), .45)
        candidates = sorted((math.hypot(e.x-x, e.y-y), i, e)
            for i, e in enumerate(self.enemies) if e is not primary and e.hp > 0
            and id(e) not in removed and not phase_locked(e)
            and not (e.defense_state and e.defense_state.invulnerable)
            and math.hypot(e.x-x, e.y-y) <= hangar.SPLASH_RADIUS)
        for _, _, target in candidates[:hangar.SPLASH_COUNT]:
            before = target.hp
            applied = self._apply_enemy_damage(target, base * hangar.SPLASH_FACTOR, "drone_splash")
            self.interior_hangar.metrics["splash_damage"] += min(before, applied)
            self._spawn_damage(target.x, target.y - 20, applied, (255, 166, 70))
            self._arsenal_finish_target(target, removed, active_ids)

    def hangar_drone_damage_mult(self):
        """Hangarstufen 8-15 geben kumulativ jeweils +4% Schaden."""
        return hangar_damage_multiplier(self.hangar_level)

    def _update_fleet(self, dt, cx, cy, visible):
        """Opt-in fleet movement, targeting and scheduled shots on the PvE path."""
        fleet = self.drone_runtime
        fleet.reconcile()
        count = fleet.stats.count
        del self.drones[count:]
        while len(self.drones) < count:
            i = len(self.drones)
            self.drones.append(DroneUnit(i, cx + 20, cy, 0.0, 0.0))
        valid = [e for e in visible if not phase_locked(e)
                 and not (e.defense_state and e.defense_state.invulnerable)]
        valid.sort(key=lambda e: (math.hypot(e.x - cx, e.y - cy), e.x, e.y))
        if self.crew_room and self.crew_room.fleet:
            valid.sort(key=lambda e: not bool(self._hangar_module(e)))
        marked = getattr(self, "drone_marked_target", None)
        c = self.commander_runtime
        requested = (next((e for e in (self.manual_target, marked, c.mark)
                           if any(t is e for t in valid)), None) if c else
                     marked if any(e is marked for e in valid) else self.manual_target)
        fleet.advance_targets(dt, requested, valid)
        roles = self._hangar_roles(count)
        offensive = {i for i, role in enumerate(roles) if role in hangar.OFFENSIVE}
        events = fleet.schedule(dt, bool(valid) and getattr(self, "auto_fire_enabled", True),
                                logistics=bool(self.logistics_runtime and self.logistics_runtime.supply_active),
                                offensive_indices=offensive,
                                interval_scales={i: hangar.INTERVAL.get(r, 1.) for i, r in enumerate(roles)})
        leader = fleet.leader
        others = [e for e in valid if e is not leader]
        targets = ([leader] + others) if leader is not None else valid
        wedge = fleet.formation == "wedge"
        target_by_index = {}
        for d in self.drones:
            d.hangar_role = roles[d.idx]
            launch = fleet.launches[d.idx]
            d.spawn_t = min(1.0, max(0.0, (fleet.clock - launch) * 1.7))
            if d.spawn_t <= 0:
                continue
            target = (leader if wedge else targets[d.idx % len(targets)]) if targets else None
            if d.hangar_role == "siege" and not requested and not wedge:
                target = next((e for e in valid if self._hangar_module(e)), target)
            target_by_index[d.idx] = target
            if wedge:
                row = (d.idx + 1) // 2
                side = 0 if d.idx == 0 else (-1 if d.idx % 2 else 1)
                tx, ty = cx + 40 - 18 * row, cy + side * row * 22
            else:
                side = 0 if d.idx == 0 else (-1 if d.idx % 2 else 1)
                row = (d.idx + 1) // 2
                tx, ty = cx - 28 - 8 * row, cy + side * (28 + 22 * row)
            k = -math.expm1(-5.0 * max(0.0, dt))
            d.x += (tx - d.x) * k
            d.y += (ty - d.y) * k
            angle = math.atan2(target.y - d.y, target.x - d.x) if target else 0.0
            delta = (angle - d.angle + math.pi) % math.tau - math.pi
            d.angle += delta * k
        for offset, index, sync, strike in events:
            if index >= len(self.drones):
                continue
            d = self.drones[index]
            target = target_by_index.get(index)
            if target is None:
                continue
            module = (self.manual_module if target is self.manual_target else None)
            if not requested and (d.hangar_role == "siege" or
                                  (self.crew_room and self.crew_room.fleet and d.hangar_role in hangar.OFFENSIVE)):
                module = self._hangar_module(target)
            if module and (module.destroyed or not module.attackable):
                module = None
            tx, ty = module.world_position(target, cx) if module else (target.x, target.y)
            dx, dy = tx - d.x, ty - d.y
            dist = math.hypot(dx, dy) or 1.0
            base = fleet.stats.damage * self._energy_factor(1)
            if d.hangar_role == "bomber" and self.research.launch_mine(self, d.x, d.y, target, base):
                continue
            shot = Projectile(d.x, d.y, dx / dist, dy / dist, base * hangar.DAMAGE[d.hangar_role],
                              (255, 62, 177), 3, speed=700., kind="player", is_drone=True,
                              target_owner_id=id(target), fleet_wedge=wedge and fleet.active_count > 1,
                              birth_delay=offset, hangar_role=d.hangar_role, hangar_base=base)
            if module:
                shot.target_module_id, shot.target_module_owner = module.component_id, id(target)
            self.projectiles.append(shot)
            fleet.metrics["shots"] += 1
            fleet.metrics[f"shots_{index}"] += 1
            self._record_arena_projectile("player", True)
            if fleet.stats.rank(1) or fleet.stats.rank(2) or fleet.stats.rank(8):
                fleet.effect("muzzle", (d.x, d.y), duration=.16)
            if sync:
                fleet.effect("sync", (d.x, d.y), (tx, ty), .30)
            if strike and leader is not None:
                sm = (self.manual_module if leader is self.manual_target else None)
                if sm and (sm.destroyed or not sm.attackable):
                    sm = None
                sx, sy = sm.world_position(leader, cx) if sm else (leader.x, leader.y)
                vx, vy = sx - cx, sy - cy
                length = math.hypot(vx, vy) or 1.0
                packet = Projectile(cx, cy, vx / length, vy / length,
                                    .70 * fleet.stats.reference_dps * self._hangar_offensive_ratio() * self._energy_factor(1), (120, 236, 255), 5,
                                    speed=700., kind="player", is_drone=True, fleet_packet=True,
                                    target_owner_id=id(leader), birth_delay=offset)
                if sm:
                    packet.target_module_id, packet.target_module_owner = sm.component_id, id(leader)
                self.projectiles.append(packet)
                fleet.effect("strike", (cx, cy), (sx, sy), .55)
        if getattr(self, "auto_fire_enabled", True):
            self._hangar_jammer_shot(dt, valid)

    def toggle_fleet_formation(self):
        return bool(self.drone_runtime and self.drone_runtime.toggle_formation())

    def drone_dps(self):
        """Hangar-Drohnen (PAKET 7C): Anzahl + Feuerraten wie update()."""
        if self.drone_runtime:
            fleet = self.drone_runtime
            stats = fleet.stats
            z = stats.situation(fleet.formation == "wedge" and stats.count > 1,
                                fleet.focus is not None)
            crit = min(arsenal.CRIT_CAP, stats.crit_chance +
                       (self.crit_buff_pct if self.crit_buff_t > 0 else 0.0))
            roles = self._hangar_roles(stats.count)
            return self._energy_factor(1) * sum(stats.damage * hangar.DAMAGE[r] * (1 + crit) * (1 + z) /
                       (stats.interval(i) * hangar.INTERVAL[r])
                       for i, r in enumerate(roles) if r in hangar.OFFENSIVE)
        n = hangar_drone_count(self.hangar_level, self.mod("extra_drones", 0))
        if n <= 0:
            return 0.0
        drone_dmg = self.support_cannon_damage * float(PLAYER_DATA.get("drone_damage_mult", 0.5)) \
            * (1.0 + self.mod("drone_dmg_pct", 0.0)) \
            * self.hangar_drone_damage_mult()
        rate_mult = max(0.4, self.mod("drone_rate_mult", 1.0))
        # Each drone fires on its own interval in update(). Sum its rate;
        # dividing by the mean interval underestimates the combined DPS.
        shots_per_second = sum(hangar.DAMAGE[r] / max(0.05, (1.15 + 0.18 * (i % 3)) * rate_mult * hangar.INTERVAL[r])
                               for i, r in enumerate(self._hangar_roles(n)) if r in hangar.OFFENSIVE)
        return drone_dmg * self.expected_crit_mult() * shots_per_second * self._energy_factor(1)

    def total_dps(self, boss_dr=0.0):
        """Gesamt-DPS auf ein Ziel mit Panzerung boss_dr
        (Kanonen + Drohnen, inkl. Boss-JAEGER-Bonus)."""
        if self.arsenal_runtime:
            return (self.cannon_dps(boss=True) + self.drone_dps()) * (1.0 - boss_dr)
        return (self.cannon_dps() + self.drone_dps()) \
            * (1.0 - boss_dr) * (1.0 + self.mod("boss_dmg_pct", 0.0))

    def spawn_stage(self):
        self.research = ResearchCombat(self.research.loadout)
        self.command_room = None
        self._command_barrage_index = 0
        self.interior_hangar = hangar.HangarRuntime(rank=self.interior_hangar.rank,
            slots=list(self.interior_hangar.slots))
        self.enemies.clear()
        self.projectiles.clear()
        self.normal_deaths.clear()
        self.normal_impacts.clear()
        self.particles.clear()
        self.muzzle_flashes.clear()
        self.player_weapon_impacts.clear()
        self.hit_events.clear()   # PAKET 8.3: keine alten Einschlaege uebernehmen
        self.area_impacts.clear()
        self.stage_cleared = False
        
        # PAKET 8.8: Boss-Logik - Stufe 5/10/15 sind Bossgefechte
        if not self.is_idle and self.stage_id in BOSS_DATA:
            self.spawn_queue = 1
        else:
            # PAKET 8.7: Gegnerzahl ueber stage_enemy_count (daempft das
            # fruehere 2 + stage, das auf Stufe 12/13 14-15 Gegner bedeutete)
            self.spawn_queue = 999 if self.is_idle else stage_enemy_count(self.stage_id)
            
        self.spawn_timer = 2.0

    def _in_player_range(self, e):
        """Shared target gate for cannon, drone, retaliation and active skills.

        Normal enemies retain their existing x-based gate. A boss is
        targetable only after its own movement has reached BOSS_HOLD_X.
        This deliberately uses the encounter position, not a global world-X
        threshold or a separate rule per weapon source.
        """
        if e.is_boss:
            hold_x = BOSS_HOLD_X.get(e.enemy_type, 400.0)
            return e.x <= hold_x + 0.5
        return e.x < 450.0

    def _spawn_single_enemy(self, forced_type=None):
        # PAKET 8.8: Boss-Logik ueber BOSS_DATA (Stufe 5/10/15)
        # AUFTRAG 19: Boss-Belegung ueber die EINE Zuordnung (Sektor 1-5
        # historische Tabelle, 6-8 eigene Tabellen - siehe boss_cfg_for).
        boss_cfg = boss_cfg_for(self.campaign_id, self.stage_id) \
            if not self.is_idle else None
        elite_type = (campaign_system.elite_type_for(self.campaign_id, self.stage_id)
                      if not self.is_idle else None)
        if forced_type is not None:
            boss_cfg = elite_type = None
        if boss_cfg or elite_type:
            if elite_type:
                e_type = elite_type
            else:
                e_type = boss_cfg["type"]
            # AUFTRAG 16b: Boss-Werte ueber die EINE Quelle (inkl.
            # Kampagnen-Skalierung - Sektor 2-5 Bosse sind jetzt spuerbar
            # staerker als Sektor 1).
            _ng = max(0, int(getattr(self, "ng_plus", 0)))
            b_hp, b_dmg, b_reward = encounter_stats_for_stage(self.stage_id, self.campaign_id, _ng)
            hp = b_hp
            if elite_type:
                data = ENEMY_DATA[e_type]
                speed = float(data.get("Base_Speed", 50) + self.stage_id * data.get("Speed_Add_Per_Stage", 0))
            else:
                speed = float(boss_cfg["speed"])
            damage = round(b_dmg)
            reward = b_reward
            lane_y = 270
        else:
            if forced_type is None:
                available_enemies, weights = zip(*normal_spawn_pool(
                    self.campaign_id, self.stage_id, self.ship_level))
                e_type = random.choices(available_enemies, weights=weights, k=1)[0]
            else:
                e_type = forced_type
            data = ENEMY_DATA.get(e_type, {"Base_HP": 20, "Base_Speed": 50, "Base_Damage": 5, "Base_Reward": 10})
            
            lane_y = random.choice([200, 270, 340]) + random.uniform(-30, 30)
            
            # PAKET 8.7: spaete Stufen daempfen (siehe Konstanten oben)
            late_hp = stage_late_hp_factor(self.stage_id)
            late_dmg = stage_late_dmg_factor(self.stage_id)
            hp = (float(data.get("Base_HP", 20)) + (self.stage_id * float(data.get("HP_Add_Per_Stage", 10)))) * (float(data.get("HP_Mult_Per_Stage", 1.05)) ** self.stage_id) * BAL_ENEMY_HP * late_hp   # 8.7: + late_hp
            speed = float(data.get("Base_Speed", 50)) + (self.stage_id * float(data.get("Speed_Add_Per_Stage", 0)))
            damage = (float(data.get("Base_Damage", 5)) + (self.stage_id * float(data.get("Damage_Add_Per_Stage", 2)))) * BAL_ENEMY_DMG * late_dmg   # 8.7: + late_dmg
            reward = int((float(data.get("Base_Reward", 10)) + (self.stage_id * 2)) * float(data.get("Idle_Reward_Mult", 1.0)))
            # AUFTRAG 16b: KAMPAGNEN-SKALIERUNG - Sektor 2-5 Gegner sind
            # spuerbar staerker/begehrenswerter als Sektor 1 (Sektor 1 = x1.0,
            # Schiff L4-5 muessen dort bestehen koennen).
            hp *= campaign_hp_mult(self.campaign_id)
            hp *= CAMPAIGN_WAVE_HP_SCALES.get((self.campaign_id, self.stage_id), 1.0)
            damage *= campaign_dmg_mult(self.campaign_id)
            reward = int(round(reward * campaign_reward_mult(self.campaign_id)))
            # AUFTRAG 6: NG+-Skalierung (VOR dem Idle-One-Shot, damit das
            # Idle bei hp=1 bleibt - nur Beute/Schaden skalieren mit).
            _ng = max(0, int(getattr(self, "ng_plus", 0)))
            if _ng > 0:
                hp *= ng_hp_mult(_ng)
                damage *= ng_dmg_mult(_ng)
                reward = int(round(reward * ng_reward_mult(_ng)))

            if self.is_idle:
                hp = 1.0 # One-Shot im Idle
                speed *= 0.4 
                
        is_b = bool(boss_cfg)
        e = Enemy(
            name=("ELITE · " if elite_type else "") + e_type.upper(), hp=hp, max_hp=hp,
            damage=(damage_balance.normal_hit_damage(e_type, int(damage))
                    if not is_b and not elite_type and e_type in normal_enemies.PROFILES else int(damage)),
            speed=speed, reward=reward,
            x=1000.0, y=lane_y,
            attack_cooldown=random.uniform(1.0, 3.0),
            enemy_type=e_type, is_elite=bool(elite_type)
        )
        if not is_b and not elite_type:
            scale = CAMPAIGN_WAVE_DAMAGE_SCALES.get((self.campaign_id, self.stage_id), 1.0)
            if scale != 1.0:
                e.damage = max(1, round(e.damage * scale))
        if is_b:                          # PAKET 8.8: Boss-Metadaten
            e.is_boss = True
            e.boss_phase_damage_multiplier = damage_balance.phase_damage_multiplier(e_type)
            if e_type == "obsidian_mantis":
                e.mantis_state = mantis.MantisState()
            if e_type == "dreadmaw_behemoth":
                e.dreadmaw_state = dreadmaw.DreadmawState()
            e.dr = float(boss_cfg["dr"])
            e.boss_cd = 0.25              # erster Angriff kurz nach Einzug
            e.boss_attack_phase = "rest"
            e.boss_attack_timer = 0.35
            e.boss_col = boss_cfg["col"]
            e.visual_type = e_type
            e.phase_visual = str(boss_cfg.get("phase_type", ""))
            # PAKET 8.8c: Bewegungs-Ruhelage, Phasenversetzter Auf/Ab-Drift
            # und Start-Timer fuer die Zusatz-Angriffe.
            e.base_y = float(lane_y)
            e.move_phase = random.uniform(0.0, math.tau)
            e.atk_cd = 3.5
            if e_type == "spire_walker":
                configure_spire_generators(e)
                e.spire_attack_cooldown = SPIRE_WALKER_COMBAT["first_weapon_delay"]
            self.boss_ref = e
            self.boss_name = boss_cfg["name"]
            self.boss_banner_t = 3.0
        else:
            # AUFTRAG 21: Typ-eigene Verhalten (Bewegung + Muster) setzen.
            # base_y dient als Ruhelage der Typ-Bewegung (Bob um die Spawn-
            # Spur); Kollisionen/Targeting folgen e.x/e.y unveraendert.
            e.base_y = float(lane_y)
            bh = ENEMY_BEHAVIOR.get(e.enemy_type)
            if bh:
                e.pattern = bh.get("pattern", "shot")
                e.mv_phase = random.uniform(0.0, math.tau)
                e.dash_cd = random.uniform(2.0, 4.0)
        self.enemies.append(e)

    def _record_arena_projectile(self, kind, is_drone=False):
        recorder = getattr(self, "record_arena_projectile", None)
        if callable(recorder):
            recorder(kind, is_drone)

    def _record_collision_debug(self, event, **details):
        if not self.collision_debug_enabled:
            return
        self.collision_debug_events.append({"event": event, "time": self.combat_time, **details})
        if len(self.collision_debug_events) > 64:
            del self.collision_debug_events[:-64]

    def _record_arena_attack(self):
        recorder = getattr(self, "record_arena_attack", None)
        if callable(recorder):
            recorder()

    def _interrupt_dreadmaw(self, enemy):
        state = enemy.dreadmaw_state
        if not state or state.stage not in ("prepare", "active"):
            return
        director = getattr(self, "series_director", None)
        if director and state.action == "absorb":
            director.precision.passed = True
        state.interrupt()
        enemy.active_attack = None
        enemy.boss_attack_phase = "recovery"
        self.boss_active_beams[:] = [b for b in self.boss_active_beams
                                     if b.get("owner") is not enemy]
        self.boss_live_fx[:] = [fx for fx in self.boss_live_fx
                                if fx.get("owner") is not enemy]

    def _start_dreadmaw_special(self, enemy, cx, cy):
        state = enemy.dreadmaw_state
        if state.rotation < (1 if getattr(enemy, "rush_grade", 0) >= 2 else dreadmaw.CONFIG.attacks_between_specials):
            return False
        available = []
        if enemy.boss_phase == 1 and state.absorb_cd <= 0:
            available.append("absorb")
        if enemy.boss_phase == 2 and state.drain_cd <= 0:
            available.append("drain")
        if not available:
            return False
        action = next((a for a in available if a != state.last_special), available[0])
        state.clear_action()
        state.action = state.last_special = action
        state.stage = "prepare"
        state.rotation = 0
        state.target = (cx, cy)
        state.origin = enemy_muzzle(enemy, cx)
        if action == "absorb":
            state.absorb_cd = dreadmaw.CONFIG.absorb_cooldown
            prepare, active = dreadmaw.CONFIG.absorb_prepare, dreadmaw.CONFIG.absorb_active
        else:
            state.drain_cd = dreadmaw.CONFIG.drain_cooldown
            prepare, active = dreadmaw.CONFIG.drain_prepare, dreadmaw.CONFIG.drain_active
        # EMP may interrupt throughout preparation and the active channel.
        attack = InterruptibleAttack("dreadmaw_" + action, interruptible=True,
            windup=prepare + active, window_start=0., window_end=prepare + active,
            release_at=prepare + active, recovery=dreadmaw.CONFIG.recovery)
        attack.start()
        enemy.active_attack = attack
        enemy.boss_attack_key = "dreadmaw_" + action
        enemy.boss_attack_phase = "telegraph"
        begin_attack_occurrence(enemy, enemy.boss_attack_key)
        self._record_arena_attack()
        return True

    def _update_dreadmaw_special(self, enemy, cx, cy, dt):
        state = enemy.dreadmaw_state
        if (enemy.active_attack and enemy.active_attack.result == "interrupted"):
            self._interrupt_dreadmaw(enemy)
        if (state.action == "drain" and state.stage in ("prepare", "active")
                and self.shield_guard_timer > 0):
            self._interrupt_dreadmaw(enemy)
        remaining = max(0., dt)
        while state.action and remaining > 1e-9:
            duration = max(.001, dreadmaw.stage_duration(state, enemy.boss_phase))
            step = min(remaining, max(0., duration - state.elapsed))
            if state.draining and step > 0 and self.player_hp > 0:
                origin, target = state.origin, state.target
                if self.ship_hits_segment((cx, cy), origin, target, dreadmaw.CONFIG.drain_radius):
                    before = self.player_hp
                    applied = self._apply_player_damage(enemy.damage * damage_balance.boss_hit_scale("beam") *
                        dreadmaw.CONFIG.drain_damage_per_second_multiplier * step,
                        cx, cy, continuous=True, duration=step, source=enemy, attack_kind="beam")
                    actual = min(before, applied)
                    heal = (min(max(0., enemy.max_hp - enemy.hp),
                                state.heal_from_damage(actual, enemy.max_hp))
                            if enemy.hp > 0 and not phase_locked(enemy) else 0.)
                    enemy.hp += heal
                    state.healed += heal
            state.elapsed += step
            remaining -= step
            if state.stage == "discharge" and not state.released:
                seq = dreadmaw.discharge_sequence(enemy.boss_phase)
                if state.elapsed >= (seq.active_start - seq.first) / seq.fps:
                    state.released = True
                    mx, my = enemy_muzzle(enemy, cx)
                    dx, dy = cx - mx, cy - my
                    length = math.hypot(dx, dy) or 1.
                    self.projectiles.append(Projectile(mx, my, dx / length, dy / length,
                        enemy.damage * damage_balance.boss_hit_scale("projectile", "dreadmaw_discharge")
                        * state.discharge_multiplier(enemy.max_hp), enemy.boss_col, 6,
                        speed=BOSS_TYPE_CFG[enemy.enemy_type]["b_speed"], kind="enemy",
                        projectile_type="energy_wave", boss_fx="dreadmaw_wave",
                        impact_fx="dreadmaw_impact", boss_owner_id=id(enemy), **self._hostile_stamp(enemy)))
                    self._record_arena_projectile("enemy")
            if state.elapsed < duration - 1e-9:
                break
            if state.stage == "prepare":
                state.stage = "active"
                if state.action == "absorb":
                    state.target = (cx, cy)
                enemy.boss_attack_phase = "fire"
            elif state.stage == "active":
                enemy.active_attack = None
                state.stage = "discharge" if state.action == "absorb" else "recovery"
                enemy.boss_attack_phase = "fire" if state.stage == "discharge" else "recovery"
            elif state.stage == "discharge":
                state.stage = "recovery"
                enemy.boss_attack_phase = "recovery"
            else:
                state.clear_action()
                enemy.active_attack = None
                enemy.boss_attack_phase = "rest"
                enemy.boss_sequence_wait = self._sequence_delay(enemy)
                break
            state.elapsed = 0.
        if state.draining:
            progress = (state.elapsed / dreadmaw.CONFIG.drain_active) % 1.
            self.boss_active_beams.append({"key": "dreadmaw_drain_beam", "owner": enemy,
                "start": state.origin, "end": state.target, "radius": dreadmaw.CONFIG.drain_radius,
                "progress": progress})
            if self.ship_hits_segment((cx, cy), state.origin, state.target, dreadmaw.CONFIG.drain_radius):
                self.boss_live_fx.append({"key": "dreadmaw_drain_ship", "owner": enemy,
                    "x": cx, "y": cy, "width": 70., "height": 65., "progress": progress})

    def _update_mantis_guard(self, e, dt):
        state = e.mantis_state
        if not state or state.stage not in ("prepare", "hold", "recovery", "retreat"):
            return False
        if state.stage == "retreat":
            home = state.home
            if home is None:
                state.stage = ""
                e.boss_sequence_facing_right = None
                return False
            dx, dy = home[0] - e.x, home[1] - e.y
            distance = math.hypot(dx, dy)
            step = mantis.CONFIG.retreat_speed * max(0., dt)
            if distance <= step:
                e.x, e.y = home
                state.home = None
                state.stage = ""
                e.boss_sequence_facing_right = None
                e.vx = e.vy = 0.
                e.boss_sequence_wait = self._sequence_delay(e)
            else:
                e.x += dx / distance * step
                e.y += dy / distance * step
                e.vx, e.vy = dx / distance * mantis.CONFIG.retreat_speed, dy / distance * mantis.CONFIG.retreat_speed
                e.boss_sequence_facing_right = dx > 0
            return True
        duration = {"prepare": mantis.CONFIG.counter_prepare,
                    "hold": mantis.CONFIG.counter_hold,
                    "recovery": mantis.CONFIG.counter_recovery}
        remaining = max(0., dt)
        while state.stage in duration:
            step = min(remaining, max(0., duration[state.stage] - state.elapsed))
            state.elapsed += step
            remaining -= step
            if state.elapsed < duration[state.stage] - 1e-9:
                break
            state.elapsed = 0.
            if state.stage == "prepare":
                state.stage = "hold"
                e.boss_attack_phase = "fire"
            elif state.stage == "hold":
                state.stage = "recovery"
                e.boss_attack_phase = "recovery"
            else:
                state.stage = ""
                e.boss_attack_phase = "rest"
                e.boss_sequence_wait = self._sequence_delay(e)
                break
            if remaining <= 1e-9:
                break
        return True

    @staticmethod
    def _sequence_delay(enemy):
        delay = random.uniform(*BOSS_TYPE_CFG.get(enemy.enemy_type, {}).get("cadence", (1.5, 2.0)))
        return delay * getattr(enemy, "rush_pause", 1.)

    def _update_authored_boss(self, e, cx, cy, dt):
        """Advance the body clip and its one associated combat action."""
        if phase_locked(e) or e.hp <= 0 or not getattr(self, "enemy_attacks_enabled", True):
            return
        ms = e.mantis_state if e.enemy_type == "obsidian_mantis" else None
        if ms:
            ms.cooldown = max(0., ms.cooldown - dt)
            if self._update_mantis_guard(e, dt):
                return
        special = e.dreadmaw_state if e.enemy_type == "dreadmaw_behemoth" else None
        if special:
            special.absorb_cd = max(0., special.absorb_cd - dt)
            special.drain_cd = max(0., special.drain_cd - dt)
            if special.action:
                self._update_dreadmaw_special(e, cx, cy, dt)
                return
        if e.enemy_type == "dragon" and not e.enraged and e.hp < e.max_hp * .5:
            # Preserve the dragon's existing rage bonus.
            e.enraged = True
            e.damage = int(e.damage * damage_balance.phase_damage_multiplier(e.enemy_type))
            e.speed += 8.
            emit_combat_event(e, "phase_start", payload={"phase": 2})
        profiles = authored_bosses.sequences_for(e)
        if getattr(e, "rush_grade", 0):
            import boss_rush
            profiles = boss_rush.sequence_order(e, e.rush_grade)
        if not profiles:
            return
        action = authored_bosses.current_sequence(e)
        if action is None:
            e.boss_sequence_wait = max(0., e.boss_sequence_wait - dt)
            if ((e.boss_sequence_wait > 0 and not (ms and (ms.stage == "triggered" or ms.follow_up)))
                    or not self._in_player_range(e)):
                return
            if (ms and e.boss_phase == 1 and not ms.follow_up and ms.stage != "triggered"
                    and ms.cooldown <= 0 and ms.attacks >= (1 if getattr(e, "rush_grade", 0) >= 2 else mantis.CONFIG.attacks_before_counter)):
                ms.begin_guard()
                e.boss_attack_phase = "telegraph"
                return
            if special and self._start_dreadmaw_special(e, cx, cy):
                return
            if ms and ms.stage == "triggered":
                action = authored_bosses.MANTIS_COUNTER
                ms.stage = "attack"
            elif ms and ms.follow_up:
                action = next(a for a in profiles if a.key == (
                    "mantis_p2_slash" if e.boss_phase == 2 else "mantis_combo"))
                ms.follow_up = False
            else:
                action = profiles[e.boss_sequence_cursor % len(profiles)]
                e.boss_sequence_cursor += 1
                if ms and action.kind == "dash" and e.x - cx < mantis.CONFIG.dash_distance * .65:
                    action = next(a for a in profiles if a.key == (
                        "mantis_p2_slash" if e.boss_phase == 2 else "mantis_combo"))
            if ms and action.kind != "dash" and action.key != "mantis_counter":
                ms.attacks += 1
            if special:
                special.rotation += 1
            e.boss_sequence_key = e.boss_attack_key = action.key
            e.boss_sequence_elapsed = 0.
            e.boss_sequence_origin = (e.x, e.y)
            e.boss_sequence_target = (self._command_aim(e, (e.x, e.y), (cx, cy))
                                      if action.kind == "projectile" and len(action.releases) <= 1 else (cx, cy))
            e.boss_sequence_facing_right = (False if ms else
                cx > e.x if action.strike == "tail" else None)
            e.boss_sequence_hit = e.boss_sequence_released = False
            e.boss_sequence_hits.clear()
            e.boss_sequence_beam_pending = 0.
            e.boss_sequence_beam_feedback_time = (action.active_start - action.first) / action.fps
            l, t, r, b = hit_geometry._bounds(enemy_body_shape(e, cx))
            # Move the striking end of the body toward the locked target.
            if action.kind == "dash" and ms:
                ms.home = (e.x, e.y)
                e.boss_sequence_destination = (max(cx + (r-l)*.28 + self.ship_shape_extent_x()*.65,
                                                   e.x - mantis.CONFIG.dash_distance), e.y)
            elif action.kind in ("contact", "dive", "ground", "teleport"):
                reach = (r - l) * .28 + self.ship_shape_extent_x() * .65
                dest_x = min(e.x, cx + reach) if cx < e.x else max(e.x, cx - reach)
                dest_y = cy - (b * .65 if action.kind == "ground" else 0.)
                if action.strike == "tail":
                    sl, st, sr, sb = hit_geometry._bounds(authored_strike_shape(e, cx, "tail"))
                    # The tail follows the body past the target. Keep the
                    # original facing throughout the pass and return.
                    dest_x = max(0., cx - (sl + sr) / 2)
                    dest_y = cy - (st + sb) / 2
                e.boss_sequence_destination = (dest_x, dest_y)
            else:
                e.boss_sequence_destination = (e.x, e.y)
            e.boss_attack_phase = "telegraph"
            self._record_arena_attack()
            begin_attack_occurrence(e, action.key)
        strike_damage = e.damage * damage_balance.boss_hit_scale(
            action.kind, action.key, bool(action.hits or action.releases))
        if (action.key == "centaur_charge" and (getattr(self, "endgame_director", None)
                or is_astral_centaur_finale(self.campaign_id, self.stage_id, self.ng_plus, e.enemy_type))):
            strike_damage *= ASTRAL_CENTAUR_FINALE_NG0_CHARGE_MULT
        old = e.boss_sequence_elapsed
        new = min(action.duration, old + max(0., dt))
        old_frame = action.first + old * action.fps
        new_frame = action.first + new * action.fps
        e.boss_sequence_elapsed = new
        origin, dest = e.boss_sequence_origin, e.boss_sequence_destination

        def position(frame):
            if action.kind == "dash" and ms:
                q = max(0., min(1., (frame - action.active_start) /
                                   max(1., action.active_end - action.active_start)))
                q = q*q*(3.-2.*q)
                return (origin[0] + (dest[0]-origin[0])*q, origin[1] + (dest[1]-origin[1])*q)
            if action.key in ("void_rift", "void_gravity", "void_p2_rift", "spire_stomp"):
                return origin
            if action.kind == "teleport":
                return dest if 3 <= frame < action.last - 3 else origin
            if action.kind not in ("contact", "dive", "ground"):
                return origin
            launch = max(action.first, action.active_start - 3)
            if frame < launch:
                q = 0.
            elif frame < action.active_start + 1:
                q = (frame - launch) / max(1., action.active_start + 1 - launch)
            elif frame < action.active_end:
                q = 1.
            else:
                q = max(0., (action.last - frame) / max(1., action.last - action.active_end))
            q = max(0., min(1., q))
            q = q * q * (3. - 2. * q)
            return (origin[0] + (dest[0] - origin[0]) * q,
                    origin[1] + (dest[1] - origin[1]) * q)

        def player_at(frame):
            previous = getattr(self, "_previous_combat_center", (cx, cy))
            span = max(0., dt) * action.fps
            t = max(0., min(1., (frame - old_frame) / span)) if span else 1.
            return (previous[0] + (cx - previous[0]) * t,
                    previous[1] + (cy - previous[1]) * t)

        e.x, e.y = position(new_frame)
        e.move_velocity = 0.
        stage = action.stage(new)
        e.boss_attack_phase = {"prepare": "telegraph", "active": "fire",
                               "recovery": "recovery", "complete": "rest"}[stage]
        e.boss_anim_elapsed = new
        e.boss_attack_timer = max(0., action.duration - new)
        releases = action.releases or (action.active_start,)
        if action.kind == "teleport":
            for frame, point in ((3, dest), (action.last - 3, origin)):
                if old_frame < frame <= new_frame:
                    self.boss_sequence_fx.append({"key": "void_portal", "x": point[0],
                        "y": point[1], "age": 0., "duration": 3 / action.fps,
                        "width": 90., "height": 110., "right": False})
        void_field = action.key in ("void_rift", "void_gravity", "void_p2_rift")
        if void_field and old_frame < 7 <= new_frame:
            self.boss_sequence_fx.append({"key": action.fx,
                "x": e.boss_sequence_target[0], "y": e.boss_sequence_target[1],
                "age": 0., "duration": (action.last - 7) / action.fps,
                "width": 100., "height": 100., "right": False})
        for release_frame in releases:
            if not old_frame < release_frame <= new_frame:
                continue
            if not e.boss_sequence_released:
                e.boss_sequence_released = True
                emit_combat_event(e, "attack_active", attack=action.key)
            if action.kind == "beam":
                emit_combat_event(e, "beam_activate", attack=action.key)
            px, py = position(release_frame)
            if action.kind == "projectile":
                mx, my = enemy_muzzle(e, e.boss_sequence_target[0])
                dx, dy = e.boss_sequence_target[0] - mx, e.boss_sequence_target[1] - my
                length = math.hypot(dx, dy) or 1.
                self.projectiles.append(Projectile(
                    mx, my, dx / length, dy / length, strike_damage, e.boss_col, 6,
                    speed=BOSS_TYPE_CFG.get(e.enemy_type, {}).get("b_speed", 250.),
                    kind="enemy", projectile_type=action.projectile,
                    boss_fx=action.fx, impact_fx=action.impact_fx,
                    boss_owner_id=id(e) if e.enemy_type == "dreadmaw_behemoth" else None,
                    **self._hostile_stamp(e)))
                self._record_arena_projectile("enemy")
                emit_combat_event(e, "projectile_release", attack=action.key,
                                  repeatable=len(releases) > 1)
            elif action.kind == "ground":
                l, t, r, b = hit_geometry._bounds(enemy_body_shape(e, cx))
                direction = -1. if cx < px else 1.
                if action.key in ("void_rift", "void_gravity", "void_p2_rift", "spire_stomp"):
                    gx, gy = e.boss_sequence_target
                else:
                    gx, gy = px + direction * (r - l) * .30, py + b * .65
                radius = (r - l) * .55
                self.area_impacts.append((gx, gy, radius, .3))
                if action.fx and not void_field:
                    self.boss_sequence_fx.append({"key": action.fx, "x": gx, "y": gy,
                        "age": 0., "duration": .55, "width": radius * 2,
                        "height": radius * 2, "right": direction > 0})
                if self.ship_hits_area(player_at(release_frame), (gx, gy), radius):
                    e.boss_sequence_hit = True
                    applied = self._apply_player_damage(strike_damage, gx, gy, source=e, attack_kind="area")
                    self._spawn_damage(cx, cy - 20, applied, (210, 235, 130))
                    emit_combat_event(e, "hitbox_contact", attack=action.key)
            elif action.fx and not (ms and action.hits) and action.kind in ("contact", "dive", "teleport"):
                l, t, r, b = hit_geometry._bounds(enemy_body_shape(e, cx))
                direction = -1. if cx < px else 1.
                self.boss_sequence_fx.append({
                    "key": action.fx, "x": px + direction * (r-l) * .38,
                    "mantis_owner": id(e) if ms else None,
                    "y": py, "age": 0., "duration": (action.active_end-action.active_start)/action.fps,
                    "width": (r-l)*.8, "height": (b-t)*.8, "right": direction > 0})

        # Sweep only the active portion, including when a long tick skips it.
        a = max(old_frame, action.active_start)
        z = min(new_frame, action.active_end)
        if action.hits and action.kind == "contact":
            l, t, r, b = hit_geometry._bounds(enemy_body_shape(e, cx))
            # Each authored strike gets its own collision window, even on a long tick.
            for frame in action.hits:
                if (ms and action.fx and old_frame < frame <= new_frame):
                    self.boss_sequence_fx.append({"key": mantis.swing_fx(action.key, frame, action.fx),
                        "mantis_owner": id(e),
                        "x": position(frame)[0] - (r-l)*.38, "y": position(frame)[1],
                        "age": 0., "duration": 2/action.fps, "width": (r-l)*.8,
                        "height": (b-t)*.8, "right": False})
                if (frame in e.boss_sequence_hits or new_frame < frame
                        or old_frame >= frame + 2):
                    continue
                start_frame = max(old_frame, frame)
                end_frame = min(new_frame, frame + 2)
                start, finish = position(start_frame), position(end_frame)
                if hit_geometry.bodies_touch(start, finish, player_at(start_frame), player_at(end_frame),
                        authored_strike_shape(e, cx, action.strike, frame),
                        self.ship_shape(), self.ship_collision_angle):
                    e.boss_sequence_hits.add(frame)
                    applied = self._apply_player_damage(strike_damage, cx, cy, source=e, attack_kind="contact")
                    self._spawn_damage(cx, cy - 20, applied, (255, 170, 90))
                    self.hit_events.append((float(cx), float(cy), float(applied)))
                    emit_combat_event(e, "hitbox_contact", attack=action.key,
                                      payload={"frame": frame}, repeatable=True)
                    if ms:
                        self.boss_sequence_fx.append({"key": "mantis_impact", "mantis_owner": id(e),
                            "x": cx, "y": cy, "age": 0., "duration": mantis.CONFIG.impact_seconds,
                            "width": 55., "height": 40., "right": False})
            if len(self.hit_events) > 32:
                del self.hit_events[:-16]
        if (not action.hits and action.kind in ("contact", "dive", "teleport") and not e.boss_sequence_hit and z >= a
                and new_frame >= action.active_start and old_frame < action.active_end):
            p0, p1 = position(a), position(z)
            strike = authored_strike_shape(e, cx, action.strike)
            if hit_geometry.bodies_touch(p0, p1, player_at(a), player_at(z), strike,
                                         self.ship_shape(), self.ship_collision_angle):
                e.boss_sequence_hit = True
                applied = self._apply_player_damage(strike_damage, cx, cy, source=e, attack_kind="contact")
                self._spawn_damage(cx, cy - 20, applied, (255, 170, 90))
                self.hit_events.append((float(cx), float(cy), float(applied)))
                if e.enemy_type == "obsidian_mantis":
                    self.boss_sequence_fx.append({
                        "key": "mantis_impact", "mantis_owner": id(e), "x": cx, "y": cy, "age": 0.,
                        "duration": mantis.CONFIG.impact_seconds, "width": 55., "height": 40., "right": cx > e.x})
                if len(self.hit_events) > 32:
                    del self.hit_events[:-16]
                emit_combat_event(e, "hitbox_contact", attack=action.key)
        if (action.kind == "beam" and z > a and new_frame >= action.active_start
                and old_frame < action.active_end):
            mx, my = enemy_muzzle(e, e.boss_sequence_target[0])
            dx, dy = e.boss_sequence_target[0] - mx, e.boss_sequence_target[1] - my
            length = math.hypot(dx, dy) or 1.
            end = (mx + dx / length * BREATH_RANGE, my + dy / length * BREATH_RANGE)
            radius = 10.
            if action.stage(new) == "active":
                self.boss_active_beams.append({
                    "key": action.fx, "start": (mx, my), "end": end, "radius": radius,
                    "progress": (new_frame-action.active_start)
                                / (action.active_end-action.active_start)})
            if self.ship_hits_segment((cx, cy), (mx, my), end, radius):
                # The authored damage is the total for a full beam exposure.
                # Integrate only the active frames covered by this update.
                fraction = (z - a) / (action.active_end - action.active_start)
                applied = self._apply_player_damage(strike_damage * fraction, cx, cy, continuous=True,
                    duration=(z-a) / action.fps, source=e, attack_kind="beam")
                e.boss_sequence_beam_pending += applied
                if not e.boss_sequence_hit:
                    e.boss_sequence_hit = True
                    if action.impact_fx:
                        self.boss_sequence_fx.append({
                            "key": action.impact_fx, "x": cx, "y": cy, "age": 0.,
                            "duration": .3, "width": 64., "height": 40., "right": cx > e.x})
                    emit_combat_event(e, "hitbox_contact", attack=action.key)
            elapsed = (z - action.first) / action.fps
            if (elapsed - e.boss_sequence_beam_feedback_time >= BREATH_TICK_S
                    or new_frame >= action.active_end):
                if e.boss_sequence_beam_pending > 0:
                    self._spawn_damage(cx, cy - 20, round(e.boss_sequence_beam_pending, 1),
                                       (255, 170, 90))
                e.boss_sequence_beam_pending = 0.
                e.boss_sequence_beam_feedback_time = elapsed
        if action.kind == "beam" and old_frame < action.active_end <= new_frame:
            emit_combat_event(e, "beam_deactivate", attack=action.key)
        if stage == "complete":
            if ms and action.kind == "dash":
                e.x, e.y = dest
                ms.follow_up = True
            else:
                e.x, e.y = origin
            if ms and ms.home and action.kind != "dash":
                ms.stage = "retreat"
                e.boss_sequence_facing_right = True
            elif ms and ms.stage == "attack":
                ms.stage = ""
            e.boss_sequence_key = ""
            if not (ms and ms.stage == "retreat"):
                e.boss_sequence_facing_right = None
            e.boss_attack_phase = "rest"
            e.boss_sequence_wait = (0. if ms and (ms.follow_up or ms.stage == "retreat") else
                self._sequence_delay(e))
            if ms and e.boss_phase == 2:
                e.boss_sequence_wait *= mantis.CONFIG.phase2_cadence_multiplier
            emit_combat_event(e, "attack_complete", attack=action.key)

    def ship_shape_extent_x(self):
        l, _, r, _ = hit_geometry._bounds(self.ship_shape())
        return max(abs(l), abs(r))

    def ship_shape(self):
        return hit_geometry.strips(f"ship_{self.ship_collision_level}")

    def ship_hits_area(self, center, point, radius):
        return hit_geometry.segment_hits_shape(point, point, center, self.ship_shape(),
                                              radius, self.ship_collision_angle)

    def ship_hits_segment(self, center, start, end, radius):
        return hit_geometry.segment_hits_shape(start, end, center, self.ship_shape(),
                                              radius, self.ship_collision_angle)

    def _normal_cooldown(self, kind):
        bounds = ENEMY_BEHAVIOR.get(kind, {}).get("cd", (1.5, 3.0))
        return random.uniform(*bounds)

    def _begin_normal_attack(self, enemy):
        begin_attack_occurrence(enemy, normal_enemies.PROFILES[enemy.enemy_type].attack)
        self._record_arena_attack()

    def _normal_attack_event(self, enemy, attack):
        emit_combat_event(enemy, "attack_active", attack=attack)

    def _fire_normal_projectile(self, enemy, kind, origin, target, delay=0.):
        self._normal_attack_event(enemy, normal_enemies.PROFILES[enemy.enemy_type].attack)
        emit_combat_event(enemy, "projectile_release", attack=enemy.enemy_type)
        right = target[0] > origin[0]
        # Use the visible muzzle on the release frame, including its offset.
        frame = normal_enemies.PROFILES[enemy.enemy_type].release_frame
        body = normal_shapes.shape(enemy.enemy_type, "attack", frame, right)
        edge = max(r[2] for r in body) if right else min(r[0] for r in body)
        tips = [r for r in body if abs((r[2] if right else r[0]) - edge) <= 3.]
        tip = min(tips, key=lambda r: abs((r[1] + r[3]) * .5))
        mx, my = origin[0] + edge, origin[1] + (tip[1] + tip[3]) * .5
        target = self._command_aim(enemy, (mx, my), target)
        dx, dy = target[0] - mx, target[1] - my
        distance = math.hypot(dx, dy) or 1.
        vx, vy = dx / distance, dy / distance
        behavior = ENEMY_BEHAVIOR.get(enemy.enemy_type, {})
        self.projectiles.append(Projectile(
            x=mx, y=my, vx=vx, vy=vy, damage=enemy.damage,
            color=ENEMY_FX_COL.get(enemy.enemy_type, (170, 255, 120)),
            size=behavior.get("proj_size", 5), speed=behavior.get("proj_speed", 250.),
            kind="enemy", projectile_type=kind, normal_fx_kind=enemy.enemy_type,
            impact_distance=distance, birth_delay=delay, interceptable=True, **self._hostile_stamp(enemy)))
        self._record_arena_projectile("enemy")

    def _fire_normal_attack(self, e, cx, cy):
        """Release the existing volley at the attack strip's emission frame."""
        emit_combat_event(e, "projectile_release", attack=e.enemy_type)
        self._record_arena_attack()
        bh = ENEMY_BEHAVIOR.get(e.enemy_type)
        p_speed = bh["proj_speed"] if bh else 250.0
        p_size = bh["proj_size"] if bh else 5
        p_col = ENEMY_FX_COL.get(e.enemy_type, (255, 0, 0))
        attack = ENEMY_ATTACKS.get(e.enemy_type,
                                  dict(projectile="plasma", count=1, spread=0, motion="straight"))
        mx, my = enemy_muzzle(e, cx)
        aim_x, aim_y = (self._command_aim(e, (mx, my), (cx, cy))
                        if attack["count"] == 1 and self._command_decoy_eligible(e) else (cx, cy))
        dx, dy = aim_x - e.x, aim_y - e.y
        dist = math.hypot(dx, dy) or 1
        bx, by = dx / dist, dy / dist
        for i in range(attack["count"]):
            off = math.radians(attack["spread"]) * (i / max(1, attack["count"] - 1) - .5)
            ca, sa = math.cos(off), math.sin(off)
            self.projectiles.append(Projectile(
                x=mx, y=my, vx=bx * ca - by * sa, vy=bx * sa + by * ca,
                damage=e.damage, color=p_col, size=p_size, speed=p_speed,
                kind="enemy", projectile_type=attack["projectile"],
                motion=attack.get("motion", "straight"), impact_radius=attack.get("impact", 0),
                impact_distance=math.hypot(cx - mx, cy - my) if attack.get("impact", 0) else 0.,
                split_after=attack.get("split", 0), **self._hostile_stamp(e)))
            self._record_arena_projectile("enemy")

    def _record_armadillo_event(self, event):
        recorder = getattr(self, "record_armadillo_event", None)
        if callable(recorder):
            recorder(event)

    def _begin_spire_weapon(self, enemy, cx, cy):
        if phase_locked(enemy):
            return False
        power = spire_weapon_damage_multiplier(enemy)
        if power <= 0.0 or enemy.hp <= 0:
            return False
        cfg = SPIRE_WALKER_COMBAT
        muzzle_x = enemy.x + (-1.0 if cx < enemy.x else 1.0) * 28.0
        muzzle_y = enemy.y - 12.0
        enemy.spire_aim_x, enemy.spire_aim_y = float(cx), float(cy)
        enemy.spire_aim_angle = math.atan2(cy - muzzle_y, cx - muzzle_x)
        enemy.spire_attack_damage = max(1.0, enemy.damage * damage_balance.boss_hit_scale("beam")
            * cfg["weapon_damage_multiplier"] * power)
        enemy.spire_beam_hit = False
        enemy.spire_beam_avoided = False
        attack = InterruptibleAttack(
            "spire_main_weapon", interruptible=True,
            windup=cfg["charge_seconds"],
            window_start=cfg["emp_window_start"],
            window_end=cfg["emp_window_end"],
            release_at=cfg["charge_seconds"],
            recovery=cfg["weapon_recovery_seconds"],
            damage=enemy.spire_attack_damage)
        attack.start()
        begin_attack_occurrence(enemy, attack.attack_id)
        enemy.active_attack = attack
        enemy.spire_state = "charging"
        enemy.spire_timer = cfg["charge_seconds"]
        enemy.move_velocity = 0.0
        self._record_arena_attack()
        recorder = getattr(self, "record_spire_main_attack", None)
        if callable(recorder): recorder()
        return True

    def _resolve_spire_beam(self, enemy, cx, cy):
        if (enemy.spire_state != "firing" or enemy.spire_beam_hit
                or phase_locked(enemy)):
            return 0
        cfg = SPIRE_WALKER_COMBAT
        direction = -1.0 if enemy.spire_aim_x < enemy.x else 1.0
        muzzle_x, muzzle_y = enemy.x + direction * 28.0, enemy.y - 12.0
        end_x = muzzle_x + math.cos(enemy.spire_aim_angle) * cfg["weapon_length"]
        end_y = muzzle_y + math.sin(enemy.spire_aim_angle) * cfg["weapon_length"]
        radius = cfg["weapon_width"] * 0.5
        start, end = (muzzle_x, muzzle_y), (end_x, end_y)
        if not self.ship_hits_segment((cx, cy), start, end, radius):
            base = self._dodge_base_center
            if (self.dodge_offset_y and base
                    and self.ship_hits_segment(base, start, end, radius)
                    and not getattr(enemy, "spire_beam_avoided", False)):
                enemy.spire_beam_avoided = True
                self._record_dodge_avoid(enemy, enemy.spire_attack_damage)
                self._record_spire_event("dodge_avoids")
            return 0
        applied = self._apply_player_damage(enemy.spire_attack_damage, cx, cy, source=enemy, attack_kind="beam")
        self._spawn_damage(cx, cy - 36, applied, (102, 226, 255), big=True)
        self.hit_events.append((float(cx), float(cy), float(applied)))
        if len(self.hit_events) > 32:
            del self.hit_events[:-16]
        enemy.spire_beam_hit = True
        emit_combat_event(enemy, "hitbox_contact",
                          attack="spire_main_weapon")
        self._record_spire_event("beam_hits", applied)
        return applied

    def _update_spire_walker(self, enemy, cx, cy, dt):
        if phase_locked(enemy) or enemy.hp <= 0 or not getattr(self, "enemy_attacks_enabled", True):
            return
        enemy.spire_module_reaction_t = max(0., enemy.spire_module_reaction_t - dt)
        enemy.spire_power_failure_t = max(0., enemy.spire_power_failure_t - dt)
        if enemy.boss_sequence_key:
            action = authored_bosses.current_sequence(enemy)
            if (action and action.kind in ("beam", "projectile")
                    and spire_generator_count(enemy) <= 0):
                enemy.boss_sequence_key = ""
                enemy.boss_sequence_wait = .35
                enemy.boss_attack_phase = "rest"
                enemy.spire_extra_due = False
                return
            self._update_authored_boss(enemy, cx, cy, dt)
            return
        if enemy.spire_forced_sequence:
            enemy.spire_forced_sequence = False
            self._update_authored_boss(enemy, cx, cy, dt)
            return
        if (enemy.spire_state == "rest" and enemy.spire_extra_due
                and spire_generator_count(enemy) > 0 and enemy.boss_phase == 1):
            enemy.spire_attack_cooldown = max(0., enemy.spire_attack_cooldown - dt)
            if enemy.spire_attack_cooldown > 0:
                return
        if (enemy.spire_state == "rest" and spire_generator_count(enemy) > 0
                and (enemy.boss_phase == 2 or enemy.spire_extra_due)
                and enemy.spire_attack_cooldown <= 0 and self._in_player_range(enemy)):
            profiles = authored_bosses.sequences_for(enemy)
            choices = [i for i, a in enumerate(profiles)
                       if a.key not in ("spire_beam", "spire_stomp")]
            if choices:
                enemy.boss_sequence_cursor = choices[enemy.boss_sequence_cursor % len(choices)]
                enemy.boss_sequence_wait = 0.
                self._update_authored_boss(enemy, cx, cy, dt)
                enemy.spire_extra_due = False
                enemy.spire_attack_cooldown = SPIRE_WALKER_COMBAT["weapon_cooldown_seconds"]
                return
        if enemy.boss_phase == 2 and spire_generator_count(enemy) > 0:
            enemy.spire_attack_cooldown = max(0., enemy.spire_attack_cooldown - dt)
            return
        enemy.spire_stomp_flash_t = max(0., enemy.spire_stomp_flash_t - dt)
        cfg = SPIRE_WALKER_COMBAT
        active = getattr(enemy, "active_attack", None)
        if (isinstance(active, InterruptibleAttack)
                and active.state not in ("idle", "complete")
                and active.attack_id != "spire_main_weapon"):
            return
        if enemy.spire_state == "charging":
            if spire_generator_count(enemy) <= 0:
                if isinstance(active, InterruptibleAttack):
                    active.effect_emitted = True
                    active.result = "power_lost"
                    active.state = "recovery"
                    active.recovery_left = cfg["weapon_recovery_seconds"]
                enemy.spire_state = "recovery"
                enemy.spire_timer = cfg["weapon_recovery_seconds"]
                enemy.spire_attack_cooldown = getattr(enemy, "rush_reload", cfg["weapon_cooldown_seconds"])
                return
            if isinstance(active, InterruptibleAttack) and active.result == "interrupted":
                enemy.spire_state = "recovery"
                enemy.spire_timer = cfg["weapon_recovery_seconds"]
                enemy.spire_attack_cooldown = getattr(enemy, "rush_reload", cfg["weapon_cooldown_seconds"])
                enemy.spire_emp_cancelled = True
                return
            if isinstance(active, InterruptibleAttack) and active.result == "released":
                enemy.spire_state = "firing"
                enemy.spire_timer = cfg["weapon_active_seconds"]
                emit_combat_event(enemy, "beam_activate",
                                  attack=active.attack_id)
                self._resolve_spire_beam(enemy, cx, cy)
                return
        elif enemy.spire_state in ("firing", "stomp_telegraph", "recovery"):
            if enemy.spire_state == "firing" and not enemy.spire_beam_hit:
                self._resolve_spire_beam(enemy, cx, cy)
            enemy.spire_timer = max(0.0, enemy.spire_timer - dt)
            if enemy.spire_state == "stomp_telegraph" and enemy.spire_timer <= 0.0:
                enemy.spire_stomp_flash_t = .18
                point = (enemy.spire_stomp_x, enemy.spire_stomp_y)
                self.boss_sequence_fx.append({"key": "spire_shockwave",
                    "x": point[0], "y": point[1], "age": 0., "duration": .5,
                    "width": cfg["stomp_radius"] * 2, "height": cfg["stomp_radius"] * 2,
                    "right": False})
                player_in_zone = self.ship_hits_area((cx, cy), point, cfg["stomp_radius"])
                base = self._dodge_base_center
                if (not player_in_zone and self.dodge_offset_y and base
                        and self.ship_hits_area(base, point, cfg["stomp_radius"])):
                    self._record_dodge_avoid(enemy, enemy.damage * cfg["stomp_multiplier"] if "stomp_multiplier" in cfg else enemy.damage)
                    self._record_spire_event("dodge_avoids")
                if player_in_zone:
                    emit_combat_event(enemy, "hitbox_contact",
                                      attack="spire_leg_stomp")
                    raw = enemy.damage * damage_balance.boss_hit_scale("ground") * cfg["stomp_damage_multiplier"]
                    applied = self._apply_player_damage(raw, cx, cy, source=enemy, attack_kind="area")
                    self._spawn_damage(cx, cy - 24, applied,
                                       (255, 174, 102), big=True)
                    self.hit_events.append((float(cx), float(cy), float(applied)))
                    if len(self.hit_events) > 32:
                        del self.hit_events[:-16]
                enemy.spire_state = "recovery"
                enemy.spire_timer = cfg["stomp_recovery_seconds"]
                enemy.spire_attack_cooldown = getattr(enemy, "rush_reload", cfg["weapon_cooldown_seconds"])
            elif enemy.spire_timer <= 0.0:
                if enemy.spire_state == "recovery":
                    enemy.spire_state = "rest"
                    enemy.active_attack = None
                    enemy.spire_extra_due = spire_generator_count(enemy) > 0
                else:
                    enemy.spire_state = "recovery"
                    enemy.spire_timer = cfg["weapon_recovery_seconds"]
                    enemy.spire_attack_cooldown = getattr(enemy, "rush_reload", cfg["weapon_cooldown_seconds"])
        elif enemy.spire_state == "rest":
            enemy.spire_attack_cooldown = max(0.0, enemy.spire_attack_cooldown - dt)
            enemy.spire_secondary_cooldown = max(0.0, enemy.spire_secondary_cooldown - dt)
            generators = spire_generator_count(enemy)
            if generators and enemy.spire_attack_cooldown <= 0.0 \
                    and self._in_player_range(enemy):
                self._begin_spire_weapon(enemy, cx, cy)
            elif not generators and enemy.spire_secondary_cooldown <= 0.0 \
                    and self._in_player_range(enemy):
                enemy.spire_state = "stomp_telegraph"
                begin_attack_occurrence(enemy, "spire_leg_stomp")
                enemy.spire_timer = cfg["stomp_telegraph_seconds"]
                enemy.spire_stomp_x, enemy.spire_stomp_y = float(cx), float(cy)
                enemy.spire_secondary_cooldown = getattr(enemy, "rush_stomp", cfg["stomp_cooldown_seconds"])
                self._record_arena_attack()

    def _record_spire_event(self, event, amount=0.0):
        recorder = getattr(self, "record_spire_event", None)
        if callable(recorder):
            recorder(event, amount)

    def _boss_shoot(self, e, cx, cy):
        if authored_bosses.owns_sequences(e) or e.enemy_type == "spire_walker":
            return
        """PAKET 8.8: Boss-Salve - Winkel-Faecher um das Schiff, jeder 3.
        Salve zusaetzlich ein SCHWERER gezielter Schuss.
        PAKET 8.8b: Der EISDRACHE wird hier NICHT mehr bedient - er hat
        jetzt den Flammen-Atem (_dragon_breath, kein Kugel-Projektil mehr).
        Die Wut-Phase des Drachen wanderte dorthin."""
        self._record_arena_attack()
        cfg = BOSS_TYPE_CFG.get(e.enemy_type)
        if cfg is None or e.enemy_type == "dragon":   # 8.8b: Drache ausgenommen
            e.boss_cd = random.uniform(1.5, 3.0)
            return
        dx, dy = cx - e.x, cy - e.y
        base = math.atan2(dy, dx)
        pattern = cfg.get("pattern", "fan")
        count = cfg["fan"] + (2 if e.enraged and pattern == "fan" else 0)
        spread = cfg["spread"] + (14.0 if e.enraged and pattern == "fan" else 0.0)
        for i in range(count):
            if pattern == "cross":
                ang = base + (i % 4) * math.pi / 2
            elif pattern in ("radial", "spiral"):
                ang = (math.tau * i / count
                       + (e.volley * 0.22 if pattern == "spiral" else base))
            elif pattern == "wave":
                ang = base + math.radians(spread) * (i / max(1, count - 1) - 0.5)
                if i % 2:
                    ang += math.radians(8.0)
            elif count <= 1:
                ang = base
            else:
                ang = base + math.radians(spread) * (i / (count - 1) - 0.5)
            self.projectiles.append(Projectile(
                x=e.x, y=e.y, vx=math.cos(ang), vy=math.sin(ang),
                damage=e.damage, color=e.boss_col, size=cfg["size"],
                speed=cfg["b_speed"], kind="enemy", **self._hostile_stamp(e)))
            self._record_arena_projectile("enemy")
        e.volley += 1
        if cfg["heavy"] and e.volley % 3 == 0:
            self.projectiles.append(Projectile(
                x=e.x, y=e.y, vx=math.cos(base), vy=math.sin(base),
                damage=int(e.damage * 1.5), color=(255, 240, 160),
                size=cfg["size"] + 2, speed=cfg["b_speed"] * 1.12,
                kind="enemy", **self._hostile_stamp(e)))
            self._record_arena_projectile("enemy")
        e.boss_cd = random.uniform(*cfg["cadence"]) * (0.72 if e.enraged else 1.0)

    def _fire_boss_attack(self, e, attack, cx, cy):
        if phase_locked(e) or authored_bosses.owns_sequences(e) or e.enemy_type == "spire_walker":
            return
        """Emit one authored wave for the boss attack currently in `fire`."""
        e.boss_anim_attack_t = 0.18
        # Each wave starts its own visual action, even when the previous
        # wave left the animation state unchanged. Combat timing is unchanged.
        if e.enemy_type in NEW_ENEMY_ANIMATIONS:
            e.boss_anim_elapsed = 0.0
        emit_combat_event(e, "projectile_release", attack=attack["name"],
                          repeatable=True)
        self._record_arena_attack()
        e.boss_anim_impact_t = 0.0
        dx, dy = cx - e.x, cy - e.y
        aim = math.atan2(dy, dx)
        count = int(attack["count"] + (2 if e.enraged and attack["pattern"] in ("fan", "radial") else 0))
        pattern = attack["pattern"]
        mx, my = ((e.x, e.y) if pattern in ("radial", "spiral", "cross")
                  else enemy_muzzle(e, cx))
        for i in range(count):
            if pattern == "radial":
                angle = math.tau * i / count + e.boss_attack_waves_fired * 0.12
            elif pattern == "spiral":
                angle = math.tau * i / count + e.volley * 0.28
            elif pattern == "cross":
                angle = aim + math.pi * 0.5 * i
            elif pattern == "wave":
                angle = aim + math.radians(attack["spread"]) * (i / max(1, count - 1) - .5)
                if i % 2:
                    angle += math.radians(9)
            elif pattern == "fan":
                angle = aim + math.radians(attack["spread"]) * (i / max(1, count - 1) - .5)
            else:
                angle = aim + math.radians(attack["spread"]) * (i / max(1, count - 1) - .5)
            self.projectiles.append(Projectile(
                x=mx, y=my, vx=math.cos(angle), vy=math.sin(angle),
                damage=max(1, int(e.damage * damage_balance.boss_hit_scale(
                    "ground" if attack["damage_mult"] >= 1.1 else "projectile") * attack["damage_mult"]
                                  * (1.12 if e.enraged else 1.0))),
                color=e.boss_col, size=max(3, BOSS_TYPE_CFG.get(e.enemy_type, {}).get("size", 6)
                                           + attack["size_add"]),
                speed=BOSS_TYPE_CFG.get(e.enemy_type, {}).get("b_speed", 250.0)
                      * attack["speed_mult"] * (1.12 if e.enraged else 1.0),
                kind="enemy", projectile_type=attack["projectile"], **self._hostile_stamp(e),
                motion=attack["motion"], impact_radius=18.0 if attack["projectile"] == "rocket" else 0.0,
                impact_distance=(math.hypot(cx - mx, cy - my)
                                 if attack["projectile"] == "rocket" else 0.),
                split_after=.9 if attack["projectile"] == "shard" else 0.0))
            self._record_arena_projectile("enemy")
        e.volley += 1
        e.boss_attack_waves_fired += 1
        e.boss_attack_waves_left -= 1
        e.boss_attack_phase = "fire" if e.boss_attack_waves_left > 0 else "recovery"
        e.boss_attack_timer = (attack["wave_gap"] if e.boss_attack_waves_left > 0
                               else attack["recovery"])

    def _update_boss_attack(self, e, cx, cy, dt):
        if phase_locked(e) or authored_bosses.owns_sequences(e) or e.enemy_type == "spire_walker":
            return
        """Telegraphed, multi-wave boss attack state machine."""
        attacks = BOSS_ATTACKS.get(e.enemy_type)
        if not attacks:
            e.boss_cd = max(0.0, e.boss_cd - dt)
            if e.boss_cd <= 0:
                self._boss_shoot(e, cx, cy)
            return
        e.boss_attack_timer -= dt
        if e.boss_attack_phase == "rest":
            if e.boss_attack_timer <= 0:
                e.boss_attack_index = (e.boss_attack_index + (1 if e.boss_attack_key else 0)) % len(attacks)
                attack = attacks[e.boss_attack_index]
                e.boss_attack_key = attack["name"]
                begin_attack_occurrence(e, attack["name"])
                e.boss_attack_phase = "telegraph"
                e.boss_attack_timer = max(.18, attack["windup"] * (.78 if e.enraged else 1.0))
                e.boss_attack_waves_left = attack["waves"] + (1 if e.enraged and attack["waves"] > 1 else 0)
                e.boss_attack_waves_fired = 0
        elif e.boss_attack_phase == "telegraph" and e.boss_attack_timer <= 0:
            self._fire_boss_attack(e, attacks[e.boss_attack_index], cx, cy)
        elif e.boss_attack_phase == "fire" and e.boss_attack_timer <= 0:
            self._fire_boss_attack(e, attacks[e.boss_attack_index], cx, cy)
        elif e.boss_attack_phase == "recovery" and e.boss_attack_timer <= 0:
            attack = attacks[e.boss_attack_index]
            lo, hi = attack["cooldown"]
            scale = .78 if e.enraged else 1.0
            e.boss_attack_phase = "rest"
            e.boss_attack_timer = random.uniform(lo, hi) * scale

    def _dragon_breath(self, e, cx, cy, dt, dist_to_ship):
        """PAKET 8.8b: FLAMMENDER ATEM des Eisdrachen. Kein Kugel-Projektil
        mehr - stattdessen ein telegrafierter Flammenstrahl:
          Phase 1 (Telegraf): Mund glimmt, Ziel folgt noch dem Schiff
          Phase 2 (Strahl): Richtung eingefroren, Schaden pro Tick im
            Kegel, Glut-Partikel entlang des Strahls, Impact am Schiff.
        Die Wut-Phase (< 50 % HP) ist hierher umgezogen: laengerer Strahl,
        mehr Schaden, kuerzere Pause."""
        # Wut-Phase (ehemals in _boss_shoot)
        if phase_locked(e):
            return
        if not phase_config(e) and not e.enraged and e.hp < e.max_hp * 0.5:
            e.enraged = True
            e.boss_phase_transition_t = phase_transition_duration(e.enemy_type)
            emit_combat_event(e, "phase_start", payload={"phase": 2})
            e.damage = int(e.damage * damage_balance.phase_damage_multiplier(e.enemy_type))
            e.speed += 8.0
            self._spawn_damage(e.x, e.y - 46, "WUT!", (130, 225, 255), big=True)

        if e.breath_phase == 0 and e.atk_kind == 0:
            e.boss_cd -= dt
            if e.boss_cd <= 0 and dist_to_ship < BREATH_START_RANGE:
                e.breath_phase = 1                      # Telegraf startet
                begin_attack_occurrence(e, "dragon_breath")
                self._record_arena_attack()
                e.breath_t = BREATH_TELEGRAPH_S
                e.breath_ang = math.atan2(cy - e.y, cx - e.x)
                if not self.is_idle:
                    SFX.play("explosion", 0.22)         # dumpfes Aufheulen
        elif e.breath_phase == 1:
            # Telegraf: Richtung verfolgt das Schiff noch (ausweichbar)
            e.breath_ang = math.atan2(cy - e.y, cx - e.x)
            e.breath_t -= dt
            if e.breath_t <= 0:
                e.breath_phase = 2                      # ZUENDUNG: Richtung fix
                emit_combat_event(e, "beam_activate", attack="dragon_breath")
                e.breath_dodge_avoid_recorded = False
                e.breath_t = BREATH_ACTIVE_RAGE_S if e.enraged else BREATH_ACTIVE_S
                e.breath_tick = 0.0
        else:
            e.breath_t -= dt
            points = dragon_beam_points(e)
            touches = any(self.ship_hits_segment((cx, cy), a, b, BREATH_CORE_RADIUS)
                          for a, b in zip(points, points[1:]))
            e.breath_tick -= dt
            if touches:
                if e.breath_tick <= 0:
                    e.breath_tick = BREATH_TICK_S
                    dps = BREATH_DPS * (BREATH_DPS_RAGE_MULT * damage_balance.BOSS_PHASE_ESCALATION if e.enraged else 1.0) \
                        * self._boss_fx_dmg()   # AUFTRAG 16b: globale Koeffizienten
                    # PUNKT-4-AUFTRAG: Schadensrechnung (dr_pct, Idle-Schutz,
                    # LETZTER WILLE) zentral - vorher ging der Atem am
                    # Last-Stand-Skill vorbei.
                    applied = self._apply_player_damage(
                        dps * BREATH_TICK_S, cx, cy, continuous=bool(self.bastion_runtime or self.energy_room),
                        duration=BREATH_TICK_S if self.energy_room else None, source=e, attack_kind="beam")
                    # EIS-Strahl -> Eis-blaue Schadenszahlen (vorher orange)
                    self._spawn_damage(cx + random.uniform(-34, 34), cy - 62,
                                       applied, (140, 215, 255))
                    # Impact am Schiff buchen (Damage-FX zeichnet Einschlag)
                    self.hit_events.append((float(cx), float(cy - 20), float(applied)))
                    if len(self.hit_events) > 32:
                        del self.hit_events[:-16]
                    if not self.is_idle:
                        SFX.play("hit", 0.3)
            elif self.dodge_offset_y and self._dodge_base_center:
                bx, by = self._dodge_base_center
                if (any(self.ship_hits_segment((bx, by), a, b, BREATH_CORE_RADIUS)
                        for a, b in zip(points, points[1:]))
                        and not e.breath_dodge_avoid_recorded):
                    self._record_dodge_avoid(e, e.damage)
                    e.breath_dodge_avoid_recorded = True
            # EIS-Partikel entlang des Strahls (Welt-Koordinaten).
            # AUFTRAG STRAHL-FIX: vorher glut-orange Funken (255,x,30)
            # in einem EIS-Strahl - jetzt Eisglitzer in den PNG-Farben.
            for _ in range(2):
                tt = random.uniform(0.12, 1.0)
                px = e.x + math.cos(e.breath_ang) * BREATH_RANGE * tt
                py = e.y + math.sin(e.breath_ang) * BREATH_RANGE * tt
                self.particles.append(Particle(
                    px, py, random.uniform(-30, 30), random.uniform(-70, -10),
                    (random.randint(170, 220), random.randint(228, 248), 255),
                    random.uniform(2.5, 6.0), 0.45, 0.45))
            if e.breath_t <= 0:
                e.breath_phase = 0
                emit_combat_event(e, "beam_deactivate",
                                  attack="dragon_breath")
                emit_combat_event(e, "attack_complete",
                                  attack="dragon_breath")
                emit_combat_event(e, "attack_complete", attack="dragon_breath")
                lo, hi = BREATH_CD_RAGE if e.enraged else BREATH_CD
                e.boss_cd = random.uniform(lo, hi)

    # ---------------- PAKET 8.8c: GLUTBOMBEN & EISSPIESSE ----------------
    def _hostile_source(self, owner_id):
        if owner_id is None or not (self.bastion_runtime or self.command_room or getattr(self, "series_director", None)):
            return None
        return next((e for e in self.enemies if id(e) == owner_id and e.hp > 0), None)

    @staticmethod
    def _hostile_stamp(enemy):
        return {"hostile_owner_id": id(enemy),
                "hostile_occurrence": int(getattr(enemy, "animation_attack_occurrence", 0))}

    def _hostile_context(self, obj):
        owner = getattr(obj, "hostile_owner_id", None)
        occurrence = getattr(obj, "hostile_occurrence", None)
        return {"source": self._hostile_source(owner),
                "attack_id": (owner if owner is not None else id(obj), occurrence),
                "event_id": getattr(obj, "damage_event_key", None)}

    def _terminal_skill_hit(self, enemy, raw, source):
        """Terminal damage. It never enters projectile, crit or incoming-hit paths."""
        if (enemy is None or raw <= 0 or enemy.hp <= 0 or phase_locked(enemy)
                or (enemy.defense_state and enemy.defense_state.invulnerable)):
            return 0.
        before = enemy.hp
        applied = min(before, self._apply_enemy_damage(enemy, raw, source))
        if enemy.hp <= 0 and not phase_locked(enemy):
            removed = set()
            self._arsenal_finish_target(enemy, removed, None)
            if id(enemy) in removed:
                self.enemies[:] = [e for e in self.enemies if e is not enemy]
        return applied

    def _bastion_hit(self, enemy, raw):
        return self._terminal_skill_hit(enemy, raw, "bastion")

    def _heal_player(self, amount, source, event_id=None):
        """Only explicit healing sources enter the overflow ledger."""
        if self.player_hp <= 0:
            return 0.
        u = self.survival_runtime
        if u:
            previous_energy = u.energy
            if event_id is None:
                event_id = u.new_event(source)
            actual = u.heal(amount, self.player_hp, self.max_player_hp, source, event_id)
        else:
            actual = min(max(0., amount), max(0., self.max_player_hp - self.player_hp))
        self.player_hp += actual
        if u and (actual > 0 or source == "regen") and (
                source != "regen" or u.clock - u.last_regen_fx >= .8):
            pos = self._last_combat_center or (100., 270.)
            if actual > 0 and ((source == "regen" and u.stats.rank(1))
                               or (source == "cell" and u.stats.rank(4))
                               or (source == "drone" and u.stats.rank(2))):
                u.effect("heal", pos)
            if source == "regen":
                u.last_regen_fx = u.clock
        if u and u.energy > previous_energy and u.clock - u.last_overflow_fx >= .8:
            u.effect("overflow", self._last_combat_center or (100., 270.))
            u.last_overflow_fx = u.clock
        return actual

    def activate_repair_cell(self):
        if self.is_idle or self.repair_uses_left <= 0 or self.player_hp >= self.max_player_hp:
            return False
        import fortress_room_system
        fraction = fortress_room_system.REPAIR_CELL_HULL_FRACTION
        u = self.survival_runtime
        amount = u.stats.cell_heal(self.max_player_hp, fraction) if u else fraction * self.max_player_hp
        self.repair_uses_left -= 1
        self._heal_player(amount, "cell")
        return True

    def _survival_update(self, dt):
        u = self.survival_runtime
        if not u or self.is_idle or self.player_hp <= 0:
            return
        while u.next_tick <= u.clock + 1e-9:
            tick = u.next_tick
            u.next_tick += 4.
            if u.stats.rank(2):
                triage = u.stats.rank(5) and self.player_hp < .35 * self.max_player_hp
                amount = u.stats.drone_heal(self.max_player_hp, self.player_hp)
                self._heal_player(amount, "drone", ("drone", tick))
                u.effect("drone", self._last_combat_center or (100., 270.))
                if triage:
                    u.effect("triage", self._last_combat_center or (100., 270.))
            targets = self._arsenal_targets((self.arsenal_runtime.muzzle or (100., 270.))[0])
            target = min(targets, key=lambda e: e.x) if targets else None
            if target and u.stats.rank(8):
                amount = .32 * u.stats.reference_dps
                dealt = self._survival_strike(target, amount, "bridge", tick)
                u.metrics["bridge_damage"] += dealt
                if dealt:
                    u.effect("bridge", self._last_combat_center or (100., 270.), (target.x, target.y))
            if u.stats.rank(3):
                targets = self._arsenal_targets((self.arsenal_runtime.muzzle or (100., 270.))[0])
                target = min(targets, key=lambda e: e.x) if targets else None
                if target:
                    amount = u.payout(self.player_hp, self.max_player_hp)
                    if amount > 0:
                        dealt = self._survival_strike(target, amount, "pulse", tick)
                        u.metrics["pulse_damage"] += dealt
                        if dealt:
                            u.effect("pulse" if u.stats.rank(10) else "bridge",
                                     self._last_combat_center or (100., 270.), (target.x, target.y))

    def _survival_strike(self, target, amount, kind, tick):
        """Independent terminal packets, identified by source and service tick."""
        u = self.survival_runtime
        if not u or not u.claim(("offense", kind, tick)):
            return 0.
        return self._terminal_skill_hit(target, amount, "survival")

    def activate_bastion_discharge(self, target=None):
        if self._end_blocked():
            return False
        runtime = self.bastion_runtime
        if not runtime or self.is_idle:
            return False
        valid = self._arsenal_targets((self.arsenal_runtime.muzzle or (100., 270.))[0])
        target = target or self.manual_target or (min(valid, key=lambda e: e.x) if valid else None)
        if not any(e is target for e in valid):
            return False
        amount = runtime.discharge()
        if amount <= 0:
            return False
        neighbors = sorted((e for e in valid if e is not target and
                            math.hypot(e.x-target.x, e.y-target.y) <= 100.),
                           key=lambda e: math.hypot(e.x-target.x, e.y-target.y))[:2]
        nova = bool(runtime.stats.rank(10))
        primary = amount * (.70 if nova and neighbors else 1.)
        dealt = self._bastion_hit(target, primary)
        runtime.metrics['discharge_damage'] += dealt
        runtime.effect('nova' if nova else 'discharge', self._last_combat_center or (100., 270.),
                       (target.x, target.y), 100. if nova else 0., .65)
        if nova and neighbors:
            for other in neighbors:
                runtime.metrics['discharge_damage'] += self._bastion_hit(other, amount * .30 / len(neighbors))
        return True

    def _survival_rescue(self, hostile):
        u = self.survival_runtime
        if not u or not hostile or self.is_idle or self.player_hp > 0:
            return False
        restored = u.rescue(self.max_player_hp)
        if not restored:
            return False
        self.player_hp = restored
        u.effect("rescue", self._last_combat_center or (100., 270.), duration=.9)
        return True

    def _apply_player_damage(self, raw_amount, x, y, *, continuous=False, source=None,
                             attack_id=None, event_id=None, hostile=True, duration=None,
                             _shield_at=None, _interval=None, projectile_direction=None,
                             attack_kind=None, _energy_end=None):
        """PUNKT-4-AUFTRAG: EIN zentraler Schadenspfad am Schiff, den jetzt
        ALLE Schadensquellen benutzen (Gegner-/Boss-Projektile, Drachen-
        Atem, GLUTBOMBEN/EISSPIESSE). Reihenfolge wie im bisherigen
        Projektil-Pfad (PAKET 8.8c):
          1. Modul-Panzerung (dr_pct, ABFANG-FELD)
          2. min 1 - auch ein durchgekommenes Beispiel trifft mindestens 1
          3. Idle-Schutz: Huelle bleibt bei min. 1 HP (Idle verliert nie)
          4. Gefecht: Huelle kann auf 0 fallen; LETZTER WILLE (PAKET 7B,
             Skill last_stand) rettet EINMAL pro Gefecht mit 30 % max HP -
             JETZT fuer alle Pfade, vorher nur fuer Projektile.
        Die schwebenden Schadenszahlen/Impact-Events bleiben beim Aufrufer
        (unterschiedliche Anzeige-Positionen/Farben). Liefert den
        angewendeten Schaden zurueck."""
        galaxy = getattr(self, "endgame_director", None)
        if galaxy and source is self.boss_ref and source is not None and attack_kind == "contact":
            galaxy.contact(self, source)
        bastion = self.bastion_runtime
        u = self.survival_runtime
        # A continuous packet can straddle the precision or shield expiry boundary.
        # Integrate each part using its own time instead of the frame-end state.
        if bastion and continuous and duration and duration > 0 and _shield_at is None:
            end = bastion.shield_elapsed
            start = end - duration
            cuts = [start] + [v for v in (.25, bastion.stats.shield_duration) if start < v < end] + [end]
            applied = 0.
            for a, b in zip(cuts, cuts[1:]):
                applied += PvECombat._apply_player_damage(self, raw_amount * (b-a) / duration, x, y,
                    continuous=True, source=source, attack_id=attack_id, duration=b-a,
                    projectile_direction=projectile_direction, attack_kind=attack_kind,
                    _energy_end=(self.energy_room.clock - (end-b)) if self.energy_room else None,
                    event_id=(event_id, a) if event_id is not None else None,
                    hostile=hostile, _shield_at=(a+b)*.5,
                    _interval=(bastion.clock - (end-a), bastion.clock - (end-b)))
            return applied
        director = getattr(self, "series_director", None)
        if director and director.mode.KEY == "anomalies" and hostile:
            director.current = director.mode.field(director, self.combat_time)
            raw_amount *= director.mode.incoming(director, self.combat_time)
        if u and not bastion and not u.claim(("damage", event_id) if event_id is not None else None):
            return 0.
        debt = self.command_room.debt if director and self.command_room else 0.
        if bastion:
            if attack_id is None and source is not None:
                attack_id = (id(source), int(getattr(source, "animation_attack_occurrence", 0)))
            before = self.player_hp
            saved_elapsed = bastion.shield_elapsed
            if _shield_at is not None:
                bastion.shield_elapsed = _shield_at
            shield_active = (not self.is_idle and self.shield_guard_timer > 0.)
            if _shield_at is not None:
                shield_active = (not self.is_idle and bastion.metrics['shield_activations'] > 0
                                 and 0 <= _shield_at < bastion.stats.shield_duration)
            hit = bastion.resolve_hit(raw_amount, self.mod("dr_pct", 0.),
                shield_active, before, self.max_player_hp,
                hostile=hostile and not self.is_idle, attack_id=attack_id, event_id=event_id,
                reflectable=source is not None and hostile, continuous=continuous, interval=_interval)
            bastion.shield_elapsed = saved_elapsed
            loss = hit.hp_loss
            if hostile and (self.energy_room or self.command_room and "bastion" in self.command_room.active):
                loss = max(0., hit.raw - hit.prevented - hit.absorbed - hit.barrier)
            if hostile and not self.is_idle:
                loss = self.interior_hangar.protect(loss, self.max_player_hp, self._hangar_count(),
                    threshold=self._command_protect_threshold())
                if hit.absorbed > 0:
                    self.interior_hangar.defense_success("shield", self._hangar_count())
                    if self.command_room:
                        self.command_room.counter(source, "shield")
                if self.energy_room:
                    loss = self.energy_room.mitigate(loss, attack_kind or ("projectile" if projectile_direction else None),
                        projectile_direction, duration if continuous else None, _energy_end)
                loss = self.research.field_absorb(loss, projectile_direction)
                if self.command_room:
                    loss = self.command_room.defer(loss, self.max_player_hp)
            if self.champion_v2_runtime and hostile and not self.is_idle:
                loss = self.champion_v2_runtime.guard(self, loss, source, continuous)
            self.player_hp = max(1. if self.is_idle else 0., before - loss)
            after_damage = self.player_hp
            rescued = self._survival_rescue(hostile) if before > 0 and hit.hp_loss > 0 else False
            if u:
                u.metrics["incoming_raw"] += hit.raw
                u.metrics["hp_lost"] += max(0., before - after_damage)
            if hit.absorbed:
                self.shield_guard_feedback_timer = .42
                self.shield_guard_feedback_amount = int(hit.absorbed)
                if self.commander_runtime and hostile:
                    self._commander_defense(getattr(self, '_shield_manual', True))
            if hostile and raw_amount > 0 and (shield_active or bastion.stats.capacity
                                               or bastion.stats.rank(3)):
                bastion.effect('precision' if hit.precision else 'hit', (x, y),
                               value=1000. * (hit.absorbed or hit.hp_loss) / max(1., self.max_player_hp), duration=.35)
            if hit.reflected:
                reflected = self._bastion_hit(source, hit.reflected)
                bastion.metrics['reflection_damage'] += reflected
                if reflected:
                    bastion.effect('reflect', (x, y), (source.x, source.y), reflected, .4)
            if hostile and not rescued and bastion.after_hit(before, self.player_hp, self.max_player_hp):
                bastion.effect('barrier', (x, y), value=bastion.barrier_hp, duration=.6)
            bastion.metrics['hp_lost'] += max(0., before - after_damage)
            if director:
                director.incoming(loss, source, debt, self.command_room, attack_kind, shield_active)
            recorder = getattr(self, "record_player_damage_taken", None)
            if callable(recorder): recorder(raw_amount, loss)
            self._record_collision_debug("player_damage", x=float(x), y=float(y), damage=float(loss))
            return loss
        applied = raw_amount * (1.0 - self.mod("dr_pct", 0.0))
        if not self.is_idle and self.shield_guard_timer > 0.0:
            reduced = applied * 0.75
            applied *= 0.25
            if hostile and reduced > 0:
                self.interior_hangar.defense_success("shield", self._hangar_count())
                if self.command_room:
                    self.command_room.counter(source, "shield")
            if raw_amount > 0:
                self.shield_guard_feedback_timer = 0.42
                self.shield_guard_feedback_amount = max(1, int(reduced))
                if self.commander_runtime and hostile and reduced > 0:
                    self._commander_defense(getattr(self, '_shield_manual', True))
        applied = max(0., applied) if continuous else max(1, int(applied))
        before = self.player_hp
        if hostile and not self.is_idle and raw_amount > 0:
            applied = self.interior_hangar.protect(applied, self.max_player_hp, self._hangar_count(),
                threshold=self._command_protect_threshold())
            if self.energy_room:
                applied = self.energy_room.mitigate(applied, attack_kind or ("projectile" if projectile_direction else None),
                    projectile_direction, duration if continuous else None, _energy_end)
            applied = self.research.field_absorb(applied, projectile_direction)
            if self.command_room:
                applied = self.command_room.defer(applied, self.max_player_hp)
        if self.champion_v2_runtime and hostile and not self.is_idle:
            applied = self.champion_v2_runtime.guard(self, applied, source, continuous)
        if self.is_idle:
            self.player_hp = max(1.0, self.player_hp - applied)
        else:
            self.player_hp = max(0.0, self.player_hp - applied)
            after_damage = self.player_hp
            if before > 0 and applied > 0:
                self._survival_rescue(hostile)
            if u:
                u.metrics["incoming_raw"] += max(0., raw_amount)
                u.metrics["hp_lost"] += max(0., before - after_damage)
            # NEU PAKET 7B / PUNKT-4: LETZTER WILLE - einmal pro Gefecht
            # 30 % HP zurueck, jetzt in ALLEN Schadenspfaden.
            if (self.player_hp <= 0 and self.mod("last_stand", 0) >= 1
                    and not self._last_stand_used):
                self._last_stand_used = True
                self.player_hp = max(1.0, self.max_player_hp * 0.30)
                self._spawn_damage(x, y - 80, "LETZTER WILLE!", (77, 255, 181), big=True)
                SFX.play("upgrade", 0.6)
        if director:
            director.incoming(applied, source, debt, self.command_room, attack_kind, self.shield_guard_timer > 0)
        recorder = getattr(self, "record_player_damage_taken", None)
        if callable(recorder):
            recorder(raw_amount, applied)
        self._record_collision_debug("player_damage", x=float(x), y=float(y),
                                     damage=float(applied))
        return applied

    def _ship_damage(self, amount, x, y, **damage_context):
        """PAKET 8.8c: Schaden am Schiff buchen (AoE der Boss-Zusatz-
        angriffe): schwebende Schadenszahl, Impact-FX am Schiff. Die
        Schadensrechnung (dr_pct, Idle-Schutz, LETZTER WILLE) laeuft
        PUNKT-4-AUFTRAG zentral ueber _apply_player_damage - der LETZTE
        WILLE greift damit auch bei Bomben/Spiessen."""
        applied = self._apply_player_damage(amount, x, y, **damage_context)
        self._spawn_damage(x, y - 15, applied, (255, 77, 100))
        self.hit_events.append((float(x), float(y), float(applied)))
        if len(self.hit_events) > 32:
            del self.hit_events[:-16]

    def _boss_fx_dmg(self):
        """Apply the fixed encounter curve to legacy beam and area constants."""
        values = boss_stats_for_stage(self.stage_id, self.campaign_id, self.ng_plus)
        if getattr(self, "endgame_director", None):
            values = self.endgame_director.mission.boss_stats()
        config = boss_cfg_for(self.campaign_id, self.stage_id)
        return (values[1] / float(config["damage"]) * damage_balance.BOSS_KIND_SCALE["ground"]
                if values and config else 1.0)

    def _bombs_target(self, e, cx, cy):
        """Ziele des GLUTBOMBEN-Telegrafen: die Haelfte zielt aufs Schiff
        (leicht streuend), der Rest verteilt sich im Schiffs-Viertel. Die
        Marken pulsieren schon VOR dem Abschuss (main.py zeichnet sie)."""
        n = BOMB_COUNT + (2 if e.enraged else 0)
        marks = []
        for i in range(n):
            if i < max(1, n // 2):
                tx = cx + random.uniform(-70.0, 70.0)
                ty = cy + random.uniform(-55.0, 45.0)
            else:
                tx = random.uniform(80.0, 380.0)
                ty = random.uniform(150.0, 400.0)
            marks.append((tx, ty))
        e.bomb_marks = marks

    def _bombs_launch(self, e):
        """Abschuss aus dem Maul (der Drache schaut immer zum Schiff ->
        Mund links). Danach eigener Cooldown - der Faecher/Atem laeuft
        unveraendert daneben weiter."""
        mx, my = e.x - 100.0, e.y + 6.0
        rage = bool(getattr(e, "enraged", False))
        for (tx, ty) in (e.bomb_marks or []):
            self.boss_bombs.append(BossBomb(
                sx=mx, sy=my, tx=tx, ty=ty,
                T=random.uniform(*BOMB_ARC_T),
                damage=BOMB_DMG * (1.2 * damage_balance.BOSS_PHASE_ESCALATION if rage else 1.0) * self._boss_fx_dmg(),   # AUFTRAG 16b
                col=e.boss_col, **self._hostile_stamp(e)))
        e.bomb_marks = None
        emit_combat_event(e, "projectile_release", attack="fire_bombs",
                          repeatable=True)
        e.boss_anim_attack_t = 0.18
        e.boss_anim_impact_t = 0.0
        e.atk_kind = 0
        lo, hi = BOMB_CD_RAGE if rage else BOMB_CD
        e.atk_cd = random.uniform(lo, hi)

    def _spikes_target(self, e, cx, cy):
        """Spalten fuer den EISSPIESS-Telegrafen waehlen. Mit einer
        Wahrscheinlichkeit von SPIKE_HIT_CHANCE (Wut: 80 %) liegt eine
        Spitze direkt in der Schiffs-Spalte - sonst daneben (dann zeigt
        der Angriff nur, was haette kommen koennen)."""
        n = SPIKE_COUNT + (1 if e.enraged else 0)
        xs = []
        if random.random() < (0.8 if e.enraged else SPIKE_HIT_CHANCE):
            xs.append(cx + random.uniform(-14.0, 14.0))
        pool = [210.0, 330.0, 450.0, 570.0, 90.0]
        random.shuffle(pool)
        for x in pool:
            if len(xs) >= n:
                break
            if all(abs(x - u) > 70.0 for u in xs):
                xs.append(x)
        e.spike_marks = xs[:n]

    def _spikes_launch(self, e):
        for x in (e.spike_marks or []):
            self.boss_spikes.append(BossSpike(
                x=x, damage=SPIKE_DMG * (1.2 * damage_balance.BOSS_PHASE_ESCALATION if e.enraged else 1.0)
                   * self._boss_fx_dmg(),   # AUFTRAG 16b: globale Koeffizienten
                col=e.boss_col, **self._hostile_stamp(e)))
        e.spike_marks = None
        emit_combat_event(e, "hitbox_activate", attack="ice_spikes")
        e.boss_anim_attack_t = 0.18
        e.boss_anim_impact_t = 0.0
        e.atk_kind = 0
        lo, hi = SPIKE_CD_RAGE if e.enraged else SPIKE_CD
        e.atk_cd = random.uniform(lo, hi)

    def _boss_extra_attack(self, e, cx, cy, dt, dist):
        if authored_bosses.owns_sequences(e) or e.enemy_type == "spire_walker":
            return
        """PAKET 8.8c: die ZUSATZ-ANGRIFFE der Bosse im EIGENEN Rhythmus -
        sie laufen NEBEN dem bisherigen Muster (Faecher/Atem) und brechen
        die Monotonie. Alles telegrafiert, damit es lesbar bleibt:
          GLUTBOMBEN (2): Mund gloht, Einschlags-Marken pulsieren, dann
                          bogenfliegende Feuerbomben mit AoE-Explosion.
          EISSPIESSE (3): Warnringe am Boden + Spalten-Markierung, dann
                          brechen Eissäulen hoch (Schaden bei Durchstossen
                          der Schiffs-Spalte).
        Drache: beide, Schlachtschiff: Bomben, Tarnjaeger: Spiesse.
        Kein Sofort-Wiederholen desselben Angriffs."""
        # laufenden Telegraf weiterschreiben
        if e.atk_kind == 2:
            e.atk_t -= dt
            if e.atk_t <= 0:
                self._bombs_launch(e)
            return
        if e.atk_kind == 3:
            e.atk_t -= dt
            if e.atk_t <= 0:
                self._spikes_launch(e)
            return

        # Maul-Zustand (Drache): offen bei Atem ODER laufendem Zusatz-Angriff
        e.mouth_open = getattr(e, "breath_phase", 0) > 0
        e.atk_cd -= dt
        attack_range = BOSS_TYPE_CFG.get(e.enemy_type, {}).get(
            "attack_range", ENEMY_ATTACK_RANGE)
        if e.atk_cd > 0 or dist > attack_range:
            return
        if getattr(e, "breath_phase", 0) > 0:   # nicht mitten in den Atem hinein
            return
        menu = BOSS_TYPE_CFG.get(e.enemy_type, {}).get("extra_attacks", ())
        if not menu:
            return
        opts = [k for k in menu if k != e.last_atk] or menu
        kind = random.choice(opts)
        e.last_atk = kind
        if kind == 2:
            e.atk_kind = 2
            begin_attack_occurrence(e, "fire_bombs")
            e.atk_t = BOMB_TELEGRAPH_S
            self._bombs_target(e, cx, cy)
        else:
            e.atk_kind = 3
            begin_attack_occurrence(e, "ice_spikes")
            e.atk_t = SPIKE_TELEGRAPH_S
            self._spikes_target(e, cx, cy)
        self._record_arena_attack()
        if not self.is_idle:
            SFX.play("explosion", 0.18)      # kurzes Aufheulen vor dem Angriff

    def _spawn_explosion(self, x, y, enemy_type, is_boss=False):
        """Make a bounded burst whose motion and silhouette match the enemy."""
        primary = ENEMY_FX_COL.get(enemy_type, (255, 170, 0))
        organic = enemy_type in ("eye", "medusa", "hive")
        crystalline = enemy_type in ("crystal", "shard")
        phase = enemy_type in ("wraith", "void_lurker", "shadow_weave")
        heavy = enemy_type in ("carrier", "destroyer", "brute", "husk")
        boss = bool(is_boss)
        hot = (255, 235, 190) if boss or heavy else (255, 194, 119)
        ice = (170, 235, 255)
        violet = (204, 139, 255)

        def burst(count, shape, speed, size_range, life_range, palette,
                  spread=None):
            for i in range(count):
                if spread is None:
                    angle = math.tau * ((i + random.random() * 0.55) / count)
                else:
                    center, half_width = spread[i % len(spread)]
                    angle = random.uniform(center - half_width, center + half_width)
                velocity = random.uniform(0.55, 1.3) * speed
                vx, vy = math.cos(angle) * velocity, math.sin(angle) * velocity
                size = random.uniform(*size_range)
                life = random.uniform(*life_range)
                color = palette[i % len(palette)]
                self.particles.append(Particle(
                    x, y, vx, vy, color, size, life, life, shape=shape))

        if boss:
            # Three-stage read: broad pulse, heavy fragments, then hot sparks.
            for radius, color, life in ((24, primary, 0.92), (13, hot, 0.62)):
                self.particles.append(Particle(
                    x, y, 0.0, 0.0, color, radius, life, life, shape="ring"))
            burst(12, "shard", 142, (7, 13), (0.62, 0.92),
                  (primary, hot, ice))
            burst(6, "spark", 205, (2, 5), (0.28, 0.48), (hot, primary))
        elif organic:
            # Lobed spores leave the body in short clustered tendrils.
            burst(9, "spore", 108, (3, 7), (0.48, 0.78),
                  (primary, hot), spread=((0.0, 0.72), (2.1, 0.72), (4.2, 0.72)))
            burst(3, "spark", 175, (2, 4), (0.25, 0.42), (hot, primary))
            self.particles.append(Particle(
                x, y, 0.0, 0.0, primary, 12, 0.46, 0.46, shape="ring"))
        elif crystalline:
            # Fast angular shards fan out in six principal directions.
            burst(10, "shard", 210, (4, 9), (0.42, 0.68),
                  (primary, ice, (235, 250, 255)))
            burst(4, "spark", 245, (2, 4), (0.22, 0.38), (ice, primary))
        elif phase:
            # A dark implosion cue followed by offset, expanding void rings.
            for radius, offset, life in ((16, 0.0, 0.72), (8, 0.32, 0.48)):
                angle = random.uniform(0.0, math.tau)
                px, py = x + math.cos(angle) * offset, y + math.sin(angle) * offset
                self.particles.append(Particle(
                    px, py, 0.0, 0.0, violet, radius, life, life, shape="ring"))
            burst(8, "spore", 92, (3, 6), (0.48, 0.78),
                  (violet, primary), spread=((0.0, 1.0), (2.1, 1.0), (4.2, 1.0)))
        elif heavy:
            # Chunky wreckage travels slowly; sparks peel away faster.
            burst(8, "shard", 86, (8, 14), (0.72, 1.02),
                  (primary, (165, 170, 181), hot))
            burst(4, "spark", 195, (2, 5), (0.25, 0.48), (hot, primary))
        else:
            burst(8, "spark", 172, (2, 5), (0.30, 0.55), (primary, hot))
            burst(3, "shard", 138, (4, 7), (0.42, 0.66), (primary, hot))

    def _update_armadillo_cycle(self, enemy, cx, cy, dt, previous_x, previous_y):
        """Advance the Colossal Armadillo's telegraphed body-roll cycle.

        Return True when this boss's movement is owned by the custom cycle;
        approach still uses the shared boss locomotion path.
        """
        state = enemy.armadillo_state
        if enemy.hp <= 0:
            return False
        if state == "approach":
            hold_x = BOSS_HOLD_X["colossal_armadillo"]
            if enemy.x > hold_x + 0.5:
                return False
            enemy.x = hold_x
            enemy.move_velocity = 0.0
            enemy.armadillo_state = "guarded"
            enemy.armadillo_timer = ARMADILLO_COMBAT["closed_duration"]
            return True
        # The developer arena's movement/attack switches pause this mechanic
        # too; campaign PvE has no such gates and remains fully active.
        if (not getattr(self, "enemy_movement_enabled", True)
                or not getattr(self, "enemy_attacks_enabled", True)):
            enemy.x = previous_x
            enemy.y = previous_y
            return True

        cfg = ARMADILLO_COMBAT
        hold_x = BOSS_HOLD_X["colossal_armadillo"]
        if state == "guarded":
            enemy.x = hold_x
            enemy.y = enemy.base_y + math.sin(
                self.combat_time * .38 + enemy.move_phase) * 2.0
            enemy.armadillo_timer = max(0.0, enemy.armadillo_timer - dt)
            if enemy.armadillo_timer <= 1e-6:
                enemy.armadillo_state = "windup"
                begin_attack_occurrence(enemy, "armadillo_roll")
                enemy.armadillo_timer = cfg["windup_duration"]
                enemy.armadillo_roll_start_x = enemy.x
                enemy.armadillo_roll_target_x = max(
                    180.0, float(cx) + cfg["target_offset"])
                enemy.armadillo_roll_start_y = enemy.y
                enemy.armadillo_roll_lane_y = float(cy)
                enemy.armadillo_contact_done = False
                enemy.armadillo_dodge_recorded = False
                self._record_arena_attack()
                self._record_armadillo_event("rolls")
            return True

        if state == "windup":
            enemy.armadillo_timer = max(0.0, enemy.armadillo_timer - dt)
            progress = 1.0 - enemy.armadillo_timer / cfg["windup_duration"]
            eased = progress * progress * (3.0 - 2.0 * progress)
            enemy.x = enemy.armadillo_roll_start_x
            enemy.y = (enemy.armadillo_roll_start_y
                       + (enemy.armadillo_roll_lane_y
                          - enemy.armadillo_roll_start_y) * eased)
            if enemy.armadillo_timer <= 1e-6:
                enemy.armadillo_state = "rolling"
                emit_combat_event(enemy, "attack_active", attack="armadillo_roll")
                enemy.armadillo_timer = cfg["roll_duration"]
                enemy.x = enemy.armadillo_roll_start_x
                enemy.y = enemy.armadillo_roll_lane_y
            return True

        if state == "rolling":
            enemy.armadillo_timer = max(0.0, enemy.armadillo_timer - dt)
            progress = 1.0 - enemy.armadillo_timer / cfg["roll_duration"]
            eased = progress * progress * (3.0 - 2.0 * progress)
            enemy.x = (enemy.armadillo_roll_start_x
                       + (enemy.armadillo_roll_target_x
                          - enemy.armadillo_roll_start_x) * eased)
            enemy.y = enemy.armadillo_roll_lane_y
            if not enemy.armadillo_contact_done and hit_geometry.bodies_touch(
                    (previous_x, previous_y), (enemy.x, enemy.y),
                    self._previous_combat_center, (cx, cy),
                    enemy_body_shape(enemy, cx),
                    self.ship_shape(), self.ship_collision_angle):
                enemy.armadillo_contact_done = True
                emit_combat_event(enemy, "hitbox_contact",
                                  attack="armadillo_roll")
                self._record_armadillo_event("hits")
                applied = self._apply_player_damage(enemy.damage * damage_balance.boss_hit_scale("contact"), cx, cy, source=enemy, attack_kind="contact")
                self._spawn_damage(cx, cy - 15, applied, (210, 235, 130))
                self.hit_events.append((float(cx), float(cy), float(applied)))
                if len(self.hit_events) > 32:
                    del self.hit_events[:-16]
                self._spawn_explosion(enemy.x, enemy.y, enemy.enemy_type,
                                      is_boss=True)
                if not self.is_idle:
                    SFX.play("hit", 0.4)
            elif (not enemy.armadillo_dodge_recorded
                  and min(previous_x, enemy.x) - cfg["contact_radius_x"] <= cx
                  <= max(previous_x, enemy.x) + cfg["contact_radius_x"]
                  and abs(cy - enemy.armadillo_roll_lane_y)
                  > cfg["contact_radius_y"]):
                enemy.armadillo_dodge_recorded = True
                self._record_dodge_avoid(enemy, enemy.damage)
                self._record_armadillo_event("dodges")
            if enemy.armadillo_timer <= 1e-6:
                enemy.armadillo_state = "recovery"
                emit_combat_event(enemy, "attack_recovery",
                                  attack="armadillo_roll")
                enemy.armadillo_timer = getattr(enemy, "rush_opening", cfg["recovery_duration"])
                enemy.x = enemy.armadillo_roll_target_x
            return True

        if state == "recovery":
            enemy.x = enemy.armadillo_roll_target_x
            enemy.y = enemy.armadillo_roll_lane_y
            enemy.armadillo_timer = max(0.0, enemy.armadillo_timer - dt)
            if enemy.armadillo_timer <= 1e-6:
                enemy.armadillo_state = "returning"
            return True

        if state == "returning":
            enemy.x = min(hold_x, enemy.x + cfg["return_speed"] * dt)
            enemy.y += (enemy.base_y - enemy.y) * min(1.0, 3.0 * dt)
            if enemy.x >= hold_x:
                enemy.x = hold_x
                enemy.armadillo_state = "guarded"
                enemy.armadillo_timer = cfg["closed_duration"]
            return True

        # Unknown transient state: recover safely into the intended guard.
        enemy.armadillo_state = "guarded"
        enemy.armadillo_timer = cfg["closed_duration"]
        enemy.x = hold_x
        return True

    def update(self, dt: float, center=(100, 270), cannon_positions=None):
        if self.logistics_runtime and not self.is_idle:
            muzzle = (self.arsenal_runtime.muzzle or center)[0]
            targets = self._arsenal_targets(muzzle)
            targetable_boss = any(e.is_boss for e in targets)
            before_charges = self.logistics_runtime.charges
            self.logistics_runtime.advance(dt, targetable_boss=targetable_boss)
            if self.logistics_runtime.charges > before_charges:
                boss = next(e for e in targets if e.is_boss)
                self.logistics_runtime.effect("gain", (boss.x, boss.y), self._last_combat_center or center)
            if getattr(self, "logistics_auto", False) and (
                    self.logistics_runtime.charges >= 3 or
                    any(self._logistics_salvage_window(e) for e in targets)):
                self.activate_logistics()
        if self.arsenal_runtime:
            self.arsenal_runtime.advance(dt)
        if self.bastion_runtime:
            muzzle = (self.arsenal_runtime.muzzle or (float(center[0]), float(center[1])))[0]
            self.bastion_runtime.advance(dt, not self.is_idle and bool(self._arsenal_targets(muzzle)))
        if self.survival_runtime and not self.is_idle:
            self.survival_runtime.advance(dt)
        base_cx, base_cy = center
        previous_player_center = (self._last_combat_center
                                  or (float(base_cx), float(base_cy)))
        self._previous_combat_center = previous_player_center
        dodge_y = self._dodge_offset(dt) if not self.is_idle else 0.0
        if not self.is_idle:
            dodge_y = max(55.0 - float(base_cy), min(485.0 - float(base_cy), dodge_y))
            self.dodge_offset_y = dodge_y
        cx, cy = float(base_cx), float(base_cy) + dodge_y
        self._dodge_base_center = (float(base_cx), float(base_cy))
        self._last_combat_center = (cx, cy)
        if cannon_positions and dodge_y:
            cannon_positions = [(x, y + dodge_y) for x, y in cannon_positions]
        if self.arsenal_runtime and cannon_positions:
            self.arsenal_runtime.muzzle = tuple(cannon_positions[0])
        c = self.commander_runtime
        if c and not self.is_idle:
            c.advance(dt)
            targets = self._commander_targets()
            fleet = self.drone_runtime
            old_mark = c.mark_id
            c.update_mark(targets, self.manual_target, self.manual_module, fleet.leader if fleet else None)
            if c.mark_id != old_mark and c.mark:
                c.fx('acquire', (cx, cy), (c.mark.x, c.mark.y), .35)
            if c.assist:
                self._commander_assist((float(base_cx), float(base_cy)), targets)
        self.combat_time += dt
        if not self.is_idle:
            self.advance_champion_actions(dt)
        if self.crew_room and not self.is_idle:
            self.crew_room.advance(dt)
        if self.energy_room and not self.is_idle:
            self.energy_room.advance(dt)
        if self.command_room and not self.is_idle:
            self.command_room.advance(dt, bool(self._command_targets()), self._command_pay)
            self.command_room.prune(self._command_targets())
            if self.is_defeated:
                return
        self.interior_hangar.advance(dt, self.enemies)
        for effects in (self.normal_deaths, self.normal_impacts):
            for effect in effects:
                effect["age"] += dt
            effects[:] = [effect for effect in effects
                          if effect["age"] < effect["duration"]]
        self._advance_boss_phases(dt)
        self.room_scan_timer = max(0.0, self.room_scan_timer - dt)
        if self.boss_banner_t > 0:    # PAKET 8.8: Banner ausblenden
            self.boss_banner_t = max(0.0, self.boss_banner_t - dt)

        # AUFTRAG 8: Champion-Faehigkeiten - Abklingzeiten + Krit-Buff
        # laufen mit der Gefechtszeit.
        for _ci in range(len(self.champ_cd)):
            if self.champ_cd[_ci] > 0.0:
                self.champ_cd[_ci] = max(0.0, self.champ_cd[_ci] - dt)
        if self.crit_buff_t > 0.0:
            self.crit_buff_t = max(0.0, self.crit_buff_t - dt)
        if self.manual_target not in self.enemies or getattr(self.manual_target, "hp", 0) <= 0:
            self.manual_target = self.manual_module = None
        elif self.manual_module is not None and (self.manual_module.destroyed
                                                  or not self.manual_module.attackable):
            self.manual_module = None
        for enemy in self.enemies:
            if phase_locked(enemy):
                continue
            state = enemy.defense_state
            if enemy.is_boss and state:
                state.advance(dt)
                if state.regeneration_per_second > 0.0:
                    enemy.hp = min(enemy.max_hp, enemy.hp + state.regeneration_per_second * dt)
            attack = enemy.active_attack
            if isinstance(attack, InterruptibleAttack):
                if (enemy.enemy_type == "spire_walker"
                        and not getattr(self, "enemy_attacks_enabled", True)):
                    continue
                released = attack.advance(dt)
                if released and attack.attack_id == "arena_test_charge":
                    self.projectiles.append(Projectile(
                        x=enemy.x - 25.0, y=enemy.y, vx=-1.0, vy=0.0,
                        damage=float(attack.damage), color=(255, 90, 90), size=7,
                        speed=280.0, kind="enemy", projectile_type="emp_test", **self._hostile_stamp(enemy)))
                    self._record_arena_projectile("enemy")
        
        particle_write = 0
        for p in self.particles:
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.life -= dt
            if p.life > 0:
                self.particles[particle_write] = p
                particle_write += 1
        del self.particles[particle_write:]

        for impact in self.player_weapon_impacts:
            impact[6] += dt
        if self.player_weapon_impacts:
            from player_weapon_art import impact_duration
            from modular_weapon_fx import impact_duration as modular_impact_duration
            self.player_weapon_impacts[:] = [i for i in self.player_weapon_impacts
                                             if i[6] < (modular_impact_duration(i[3])
                                                 if len(i) > 7 and i[7] else impact_duration(i[3], i[4]))]

        flash_write = 0
        for mf in self.muzzle_flashes:
            mf[3] -= dt
            if mf[3] > 0:
                self.muzzle_flashes[flash_write] = mf
                flash_write += 1
        del self.muzzle_flashes[flash_write:]


        number_write = 0
        for dn in self.damage_numbers:   # NEU PAKET 4: Schadenszahlen
            dn.y += dn.vy * dt
            dn.vy *= (1.0 - 1.5 * dt)
            dn.life -= dt
            if dn.life > 0:
                self.damage_numbers[number_write] = dn
                number_write += 1
        del self.damage_numbers[number_write:]

        # PAKET 8.8c: GLUTBOMBEN fliegen (Bezier-Bogen) und schlagen ein;
        # EISSPIESSE brechen aus und treffen einmal pro Spalte.
        self.area_impacts[:] = [(x, y, r, life-dt) for x, y, r, life in self.area_impacts
                                if life > dt]
        for fx in self.boss_sequence_fx:
            fx["age"] += dt
        self.boss_sequence_fx[:] = [fx for fx in self.boss_sequence_fx
                                    if fx["age"] < fx["duration"]]
        self.boss_active_beams.clear()
        self.boss_live_fx.clear()
        for b in list(self.boss_bombs):
            b.t += dt
            if b.t >= b.T:
                self.area_impacts.append((b.tx, b.ty, BOMB_AOE_R, .3))
                d = math.hypot(cx - b.tx, cy - b.ty)
                if self.ship_hits_area((cx, cy), (b.tx, b.ty), BOMB_AOE_R):
                    self._ship_damage(b.damage * (1.0 - 0.45 * min(d, BOMB_AOE_R) / BOMB_AOE_R),
                                      b.tx, b.ty, attack_kind="area", **self._hostile_context(b))
                elif dodge_y and self.ship_hits_area((base_cx, base_cy),
                                                      (b.tx, b.ty), BOMB_AOE_R):
                    self._record_dodge_avoid(self._hostile_source(b.hostile_owner_id), b.damage)
                for _ in range(14):
                    ang = random.uniform(0, math.tau)
                    spd = random.uniform(40.0, 210.0)
                    self.particles.append(Particle(
                        b.tx, b.ty,
                        math.cos(ang) * spd, math.sin(ang) * spd - 40.0,
                        (255, random.randint(120, 190), 30),
                        random.uniform(2.5, 6.5), 0.55, 0.55))
                if not self.is_idle:
                    SFX.play("explosion", 0.42)
                self.boss_bombs.remove(b)
            elif random.random() < 0.6:
                # Glut-Schweif entlang der Flugbahn
                k = b.t / b.T
                px_ = b.sx + (b.tx - b.sx) * k
                py_ = b.sy + (b.ty - b.sy) * k - BOMB_ARC_H * 4.0 * k * (1.0 - k)
                self.particles.append(Particle(
                    px_, py_, random.uniform(-20, 20), random.uniform(-30, 10),
                    (255, random.randint(100, 170), 20),
                    random.uniform(2.0, 4.5), 0.35, 0.35))
        for s in list(self.boss_spikes):
            s.t += dt
            if not s.hit_done and s.t >= SPIKE_RISE_S * 0.35:
                progress = min(1.0, s.t / SPIKE_RISE_S)
                polygon = spike_polygon(s.x, s.t)
                if hit_geometry.polygon_hits_shape(polygon, (cx, cy), self.ship_shape(),
                                                   self.ship_collision_angle):
                    s.hit_done = True
                    self._ship_damage(s.damage, s.x, cy, attack_kind="area", **self._hostile_context(s))
                    if not self.is_idle:
                        SFX.play("hit", 0.4)
                elif progress >= 1.0:
                    s.hit_done = True
            if s.t < SPIKE_RISE_S:
                # Frostpartikel an der aufsteigenden Spitze
                p = s.t / SPIKE_RISE_S
                tip_y = 540.0 - 600.0 * (1.0 - (1.0 - p) ** 3)
                for _ in range(2):
                    self.particles.append(Particle(
                        s.x + random.uniform(-16, 16), tip_y,
                        random.uniform(-60, 60), random.uniform(-120, -30),
                        (170, random.randint(220, 245), 255),
                        random.uniform(2.0, 4.0), 0.4, 0.4))
            if s.t > SPIKE_RISE_S + 0.45:
                self.boss_spikes.remove(s)

        rep_val = float(PLAYER_DATA.get("repair_per_level", 2.0))
        base_regen = repair_regeneration(self.repair_level, rep_val) + self.mod("regen", 0.0)
        if self.logistics_runtime and not self.is_idle:
            base_regen += self.logistics_runtime.stats.repair_bonus(
                repair_regeneration(self.repair_level, rep_val))
        if self.survival_runtime and not self.is_idle:
            u = self.survival_runtime
            base_regen += u.stats.regeneration_bonus(self.repair_uses_left > 0)
            remaining = max(0., dt)
            while remaining > 1e-9 and self.player_hp > 0:
                step = min(remaining, 1. - u.regen_elapsed)
                self._heal_player(base_regen * step, "regen")
                u.finish_regen_slice(step, self.max_player_hp)
                remaining -= step
            self._survival_update(dt)
        elif self.player_hp < self.max_player_hp:
            self.player_hp += base_regen * dt
        if self.is_idle and self.player_hp < self.max_player_hp:
            self.player_hp += 20 * dt
        self.player_hp = min(self.max_player_hp, self.player_hp)

        # NEU PAKET 4: Uebertaktungs-Timer + Vergeltungs-Pulse
        if self.overdrive_cd > 0:
            self.overdrive_cd = max(0.0, self.overdrive_cd - dt)
        if self.overdrive_timer > 0:
            self.overdrive_timer = max(0.0, self.overdrive_timer - dt)
        if self.shield_guard_cd > 0.0:
            self.shield_guard_cd = max(0.0, self.shield_guard_cd - dt)
        if self.shield_guard_timer > 0.0:
            self.shield_guard_timer = max(0.0, self.shield_guard_timer - dt)
        if self.shield_guard_feedback_timer > 0.0:
            self.shield_guard_feedback_timer = max(
                0.0, self.shield_guard_feedback_timer - dt)
            if self.shield_guard_feedback_timer <= 0.0:
                self.shield_guard_feedback_amount = 0
        if self.retaliate_timer > 0 and not self.is_idle:
            self.retaliate_timer -= dt
            self.retaliate_tick -= dt
            if self.retaliate_tick <= 0 and self.enemies:
                self.retaliate_tick = 0.5
                # BOSS-FEUERFERNHE: auch der Vergeltungs-Puls respektiert
                # die Zielrange (_in_player_range) - kein Beschuss aus
                # dem Nichts auf einen Boss am rechten Bildschirmrand.
                _ret = sorted((t for t in self.enemies
                               if self._in_player_range(t)),
                              key=lambda en: en.x)[:2]
                for tgt in _ret:
                    dx, dy = tgt.x - cx, tgt.y - cy
                    dist = math.hypot(dx, dy) or 1
                    retaliation = Projectile(
                        x=cx, y=cy - 40, vx=dx / dist, vy=dy / dist,
                        damage=self.cannon_damage * 0.4, color=(153, 94, 255),
                        size=3, speed=650.0, kind="player", is_drone=True)
                    retaliation.target_owner_id = id(tgt)
                    self.projectiles.append(retaliation)
                    self._record_arena_projectile("player", True)
            
        director = (getattr(self, "endless_director", None) or getattr(self, "series_director", None)
                    or getattr(self, "endgame_director", None))
        if getattr(self, "endgame_director", None):
            director.advance(self, dt, cx, cy)
        if self.spawn_queue > 0:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0 and (not director or director.can_spawn(self)):
                if director:
                    director.spawn(self)
                else:
                    self._spawn_single_enemy()
                self.spawn_queue -= 1
                # AUFTRAG 16b: Spawn-Rate skaliert mit der Kampagne
                # (Sektor 2-5 lassen Gegner schneller nachruecken).
                _spd = 1.0 if self.is_idle else campaign_spawn_mult(self.campaign_id)
                if not director:
                    self.spawn_timer = random.uniform(2.5, 5.0) * _spd if self.is_idle \
                        else random.uniform(1.0, 2.5) * _spd

        removed_enemy_ids = None
        enemy_motion_segments = {}
        for e in list(self.enemies):
            if phase_locked(e):
                continue
            previous_x, previous_y = e.x, e.y
            e.hit_flash = max(0.0, e.hit_flash - dt)
            # AUFTRAG DRACHEN-HURT: Verletz-Animation runterzaehlen
            e.hurt_t = max(0.0, e.hurt_t - dt)
            if not e.is_boss and e.enemy_type in normal_enemies.PROFILES:
                was_approaching = not e.normal_action or e.normal_action.stage == "approach"
                normal_enemies.advance(
                    self, e, cx, cy, dt, (cx, cy) if dodge_y else previous_player_center,
                    attacks_enabled=(not getattr(e, "end_special", None)
                                     and getattr(self, "enemy_attacks_enabled", True)
                                     and (not director or director.attack_enabled(self)
                                          or not was_approaching)),
                    movement_enabled=getattr(self, "enemy_movement_enabled", True))
                if director and was_approaching and e.normal_action and e.normal_action.stage == "attack":
                    director.attack_started(self)
                if dt > 0.:
                    e.vx, e.vy = (e.x - previous_x) / dt, (e.y - previous_y) / dt
                enemy_motion_segments[id(e)] = ((previous_x, previous_y), (e.x, e.y))
                continue
            if not e.is_boss:
                attack_before = e.anim_attack_t
                e.anim_attack_t = max(0.0, e.anim_attack_t - dt)
                release_remaining = normal_release_remaining(e.enemy_type)
                if (e.pending_enemy_shot and attack_before > release_remaining
                        >= e.anim_attack_t):
                    e.pending_enemy_shot = False
                    if getattr(self, "enemy_attacks_enabled", True):
                        self._fire_normal_attack(e, cx, cy)
                # The Eye deliberately sways around its hold point. Its tiny
                # x oscillation must not restart approach/move animation.
                visual_move_threshold = 412.0 if e.enemy_type == "eye" else 400.5
                desired_anim = ("attack" if e.anim_attack_t > 0 else
                                "hurt" if e.hurt_t > 0 else
                                "move" if (e.move_velocity > 4.0
                                           and e.x > visual_move_threshold
                                           or e.dash_t > 0) else "idle")
                if desired_anim != e.anim_state:
                    e.anim_state = desired_anim
                    e.anim_elapsed = 0.0
                    emit_combat_event(e, "animation_state",
                                      payload={"state": desired_anim},
                                      repeatable=True)
                else:
                    e.anim_elapsed += dt

            if e.is_boss:
                if (not phase_config(e) and not e.enraged and e.enemy_type != "dragon"
                        and e.hp < e.max_hp * 0.5):
                    e.enraged = True
                    e.boss_phase_transition_t = phase_transition_duration(e.enemy_type)
                    emit_combat_event(e, "phase_start",
                                      payload={"phase": 2})
                    e.damage = int(e.damage * damage_balance.phase_damage_multiplier(e.enemy_type))
                    e.speed += 8.0
                    if e.phase_visual:
                        e.visual_type = e.phase_visual
                    self._spawn_damage(e.x, e.y - 46, "WUT!",
                                       (130, 225, 255), big=True)
                # RANGE-FIX: Bosse halten bei 440-445 - etwas weiter
                # draussen als Normalgegner (400), aber INNERHALB der
                # Zielrange 450, damit Schiff/Drohnen sie wie jeden
                # anderen Gegner behandeln (keine Bonus-Reichweite mehr).
                spire_locked = (e.enemy_type == "spire_walker"
                                and (bool(e.boss_sequence_key) or e.spire_state in
                                     ("charging", "firing", "stomp_telegraph", "recovery")))
                mantis_locked = bool(e.enemy_type == "obsidian_mantis" and e.mantis_state
                                     and e.mantis_state.home is not None)
                if mantis_locked:
                    e.move_velocity = 0.
                    stop_x = e.x
                elif spire_locked:
                    e.move_velocity = 0.0
                    e.y = e.base_y
                    stop_x = BOSS_HOLD_X.get(e.enemy_type, 400.0)
                    e.x = max(stop_x, e.x)
                else:
                    stop_x = BOSS_HOLD_X.get(e.enemy_type, 400.0)
                profile_key = (e.visual_type if e.visual_type in MOVEMENT_PROFILES
                               else e.enemy_type)
                profile = MOVEMENT_PROFILES.get(profile_key, {})
                approach_tau = profile.get("approach_tau", .30)
                distance = max(0.0, e.x - stop_x)
                cruise = (BOSS_APPROACH_BOOST
                          if distance > BOSS_APPROACH_SLOWDOWN else 1.0)
                brake_accel = profile.get("brake_accel", 180.0)
                desired_speed = min(e.speed * cruise,
                                    math.sqrt(2.0 * brake_accel * distance)) \
                    if distance > 0.0 else 0.0
                if not spire_locked and not mantis_locked:
                    previous_move_velocity = e.move_velocity
                    e.move_velocity = approach_velocity(
                        e.move_velocity, desired_speed, dt, approach_tau)
                    step_x = (previous_move_velocity + e.move_velocity) * 0.5 * dt
                    if step_x >= distance:
                        e.x = stop_x
                        e.move_velocity = 0.0
                    else:
                        e.x -= step_x
                # Individual low-amplitude body drift replaces the previous
                # identical 55px bob on every boss. This is path movement,
                # not a substitute for missing gait/wing animation.
                if not spire_locked and not mantis_locked:
                    bob_amp = profile.get("bob_amp", 4.0)
                    bob_f = profile.get("bob_f", .5)
                    sway_amp = profile.get("sway_amp", 1.5)
                    sway_f = profile.get("sway_f", .3)
                    e.y = e.base_y + math.sin(self.combat_time * bob_f + e.move_phase) * bob_amp \
                        + math.sin(self.combat_time * sway_f + e.move_phase * 1.7) * sway_amp
                    if e.y < BOSS_Y_MIN:
                        e.y = BOSS_Y_MIN
                    elif e.y > BOSS_Y_MAX:
                        e.y = BOSS_Y_MAX
            else:
                # AUFTRAG 21: TYP-EIGENE BEWEGUNG (Logik, nicht nur Zeichnung).
                bh = ENEMY_BEHAVIOR.get(e.enemy_type)
                move_profile = MOVEMENT_PROFILES.get(e.enemy_type, {})
                approach_tau = move_profile.get("approach_tau", .24)
                dash_boost = 0.0
                if e.pattern == "kamikaze":
                    # HUSK: Rammt bis zur Festung durch (kein Stop bei 400).
                    desired_speed = e.speed if e.x > cx - 20.0 else 0.0
                else:
                    stop_x = 400.0
                    distance = max(0.0, e.x - stop_x)
                    desired_speed = min(
                        e.speed, math.sqrt(2.0 * 260.0 * distance)
                    ) if distance > 0.0 else 0.0
                    if e.x <= stop_x:
                        e.x = stop_x
                # Phasen-DASH des WRAITH: alle 3.5-5.5 s ein kurzer
                # Vorstoss (0.35 s), danach wieder normale Annaeherung.
                if e.pattern == "dash":
                    if e.dash_t > 0.0:
                        e.dash_t -= dt
                        dash_boost = 260.0
                    else:
                        e.dash_cd -= dt
                        if e.dash_cd <= 0.0:
                            e.dash_t = 0.35
                            e.dash_cd = random.uniform(3.5, 5.5)
                previous_move_velocity = e.move_velocity
                e.move_velocity = approach_velocity(
                    e.move_velocity, desired_speed, dt, approach_tau)
                if desired_speed > 0.0:
                    step_x = ((previous_move_velocity + e.move_velocity) * 0.5
                              + dash_boost) * dt
                    if self.champion_v2_runtime:
                        step_x *= self.champion_v2_runtime.speed_factor(e)
                    if e.pattern != "kamikaze" and step_x >= max(0.0, e.x - 400.0):
                        e.x = 400.0
                        e.move_velocity = 0.0
                    else:
                        e.x -= step_x
                # Individual locomotion values are centralized independently
                # from attack cadence/projectile tuning.
                e.y = e.base_y + math.sin(
                    self.combat_time * move_profile.get("bob_f", .8) + e.mv_phase) \
                    * move_profile.get("bob_amp", 4.0)
                e.x += math.sin(
                    self.combat_time * move_profile.get("sway_f", .6)
                    + e.mv_phase * 1.3) * move_profile.get("sway_amp", 0.0) * dt

            if (not e.is_boss and e.pattern == "kamikaze" and not e.kamikaze_hit
                    and hit_geometry.bodies_touch(
                        (previous_x, previous_y), (e.x, e.y), previous_player_center,
                        (cx, cy), hit_geometry.strips(e.enemy_type, cx > e.x),
                        self.ship_shape(), self.ship_collision_angle)):
                e.kamikaze_hit = True
                applied = self._apply_player_damage(e.damage * 1.5, e.x, e.y, source=e, attack_kind="area")
                self._spawn_damage(cx, cy - 40, int(applied), (255, 110, 200))
                self._spawn_explosion(e.x, e.y, e.enemy_type)
                if not self.is_idle:
                    SFX.play("explosion", 0.4)
                if removed_enemy_ids is None:
                    removed_enemy_ids = set()
                removed_enemy_ids.add(id(e))
                continue

            if authored_bosses.owns_sequences(e) and e.boss_sequence_key:
                # The action owns the body until recovery has returned it.
                e.x, e.y = previous_x, previous_y
                e.move_velocity = 0.
            if (e.is_boss and e.enemy_type == "colossal_armadillo"
                    and e.boss_phase == 1):
                self._update_armadillo_cycle(
                    e, cx, cy, dt, previous_x, previous_y)

            if dt > 0.0:
                e.vx = (e.x - previous_x) / dt
                e.vy = (e.y - previous_y) / dt
            enemy_motion_segments[id(e)] = (
                (float(previous_x), float(previous_y)),
                (float(e.x), float(e.y)))
            dist_to_ship = math.hypot(cx - e.x, cy - e.y)
            # Boss combat starts at its actual encounter position. Normal
            # enemies retain their previous attack-range behavior.
            if authored_bosses.owns_sequences(e):
                if (e.enemy_type != "colossal_armadillo" or e.boss_phase != 1) and not (
                        getattr(self, "endgame_director", None) and director.phase_pressure):
                    self._update_authored_boss(e, cx, cy, dt)
                    if dt > 0.:
                        e.vx, e.vy = (e.x - previous_x) / dt, (e.y - previous_y) / dt
                    enemy_motion_segments[id(e)] = ((previous_x, previous_y), (e.x, e.y))
                # Never run legacy salvos or bonus attacks for an owned boss.
            elif (e.is_boss and e.enemy_type == "colossal_armadillo"
                    and not self.is_idle):
                # The dedicated rolling-body state machine owns this boss's
                # attacks; generic salvos and bonus attacks stay disabled.
                pass
            elif e.is_boss and e.enemy_type == "spire_walker" and not self.is_idle:
                # The dedicated charge/beam/leg-stomp state machine owns all
                # Spire attacks. The legacy aimed volley and ice spikes stay off.
                pass
            elif e.is_boss and self._in_player_range(e):
                # PAKET 8.8: Bosse feuern Faecher-Salven (_boss_shoot),
                # Normalgegner wie gehabt einen gezielten Schuss.
                # Opt-in tactical test attacks are isolated from the boss's
                # ordinary attack state machine until their recovery ends.
                test_attack = getattr(e, "active_attack", None)
                tactical_busy = (isinstance(test_attack, InterruptibleAttack)
                                 and test_attack.state not in ("idle", "complete"))
                if not tactical_busy:
                    # PAKET 8.8b: Der EISDRACHE hat den FLAMMEN-ATEM statt
                    # Kugel-Faechern (Strahl, telegrafiert, Schaden pro Tick).
                    # PAKET 8.8c: ZUSAETZLICH im eigenen Rhythmus GLUTBOMBEN
                    # bzw. EISSPIESSE (_boss_extra_attack) -> keine Monotonie.
                    if e.enemy_type == "dragon":
                        self._dragon_breath(e, cx, cy, dt, dist_to_ship)
                    else:
                        self._update_boss_attack(e, cx, cy, dt)
                    self._boss_extra_attack(e, cx, cy, dt, dist_to_ship)
            elif dist_to_ship < (IDLE_ENEMY_ATTACK_RANGE if self.is_idle
                                 else ENEMY_ATTACK_RANGE):
                e.attack_cooldown -= dt
                if e.attack_cooldown <= 0:
                    e.anim_attack_t = NORMAL_ATTACK_DURATION
                    e.pending_enemy_shot = True
                    begin_attack_occurrence(e, e.enemy_type)
                    bh = ENEMY_BEHAVIOR.get(e.enemy_type)
                    cd_band = bh["cd"] if bh else (1.5, 3.0)
                    e.attack_cooldown = random.uniform(*cd_band)

            if e.is_boss:
                # Run after combat updates so rendering sees the exact attack
                # phase that emitted (or is about to emit) its projectiles.
                # Paused combat does not call update, so this clock pauses too.
                advance_boss_animation(e, dt)

        # AUFTRAG BOSS-ABSTAND: Der Drache haelt bei 640 (BOSS_HOLD_X)
        # - ausserhalb der Normal-Zielrange 450, aber ohne Ueberlapp
        # mit dem Schiff (Festung ~40..200).
        # Boss, Drohnen und Vergeltungspulse verwenden alle dieselbe
        # encounter-basierte Zielbarkeit aus _in_player_range(). Bosse
        # beginnen ihre eigenen Angriffe erst an ihrer Halteposition.
        # Normalgegner bleiben bei x < 450.
        if removed_enemy_ids:
            self.enemies[:] = [e for e in self.enemies
                               if id(e) not in removed_enemy_ids]
        if not self.is_idle:
            self.research.advance(self, dt, cannon_positions[0] if cannon_positions else None)
        visible_enemies = [e for e in self.enemies
                           if e.hp > 0 and self._in_player_range(e)]
        if not self.main_fire_enabled:
            self.auto_fire_timer = max(0.0, self.auto_fire_timer - max(0.0, dt))
        if self.research.weapon == "F02" and not self.is_idle:
            pass  # The beam integrates contact time in ResearchCombat.
        elif self.arsenal_runtime and cannon_positions and self.main_fire_enabled:
            targets = self._arsenal_targets(cannon_positions[0][0])
            if targets:
                for _ in range(self._main_fire_salvos_due(dt)):
                    self._fire_arsenal_salvo(cannon_positions[0], targets, cx)
        elif visible_enemies and cannon_positions and self.main_fire_enabled:
            # One timer, one muzzle, one target. The cannon type determines
            # how many projectiles are released together.
            priority = self.manual_target if self.manual_target in visible_enemies else None
            target = priority if priority is not None else min(visible_enemies, key=lambda e: e.x)
            for _ in range(self._main_fire_salvos_due(dt)):
                target, selected_module = self._command_primary(target, self.manual_module if target is self.manual_target else None)
                SFX.play("shoot", 0.3)
                kx, ky = cannon_positions[0]
                module = selected_module
                if module is not None and (module.destroyed or not module.attackable):
                    module = None
                tx, ty = module.world_position(target, cx) if module else (target.x, target.y)
                aim = math.atan2(ty - ky, tx - kx)
                ammo = self.research.fire_ammo()
                self.research.shot_effect((kx, ky), ammo)
                angles = self.main_cannon_type.projectile_angles
                main_lane = min(range(len(angles)), key=lambda i: abs(angles[i]))
                for lane, offset in enumerate(angles):
                    angle = aim + math.radians(offset)
                    projectile = Projectile(
                        x=kx, y=ky, vx=math.cos(angle), vy=math.sin(angle),
                                   damage=self.cannon_damage * self._energy_factor(0) * (1.55 if self.research.weapon == "F01" else 1.), color=(0, 255, 255),
                                   size=4, kind="player", is_drone=False,
                                   speed=600.0 * max(0.5, self.mod("proj_speed_mult", 1.0)) *
                                         (.8 if self.research.weapon == "F01" else 1.),
                                   piercing=(not self.is_idle and not ammo
                                             and self.mod("pierce", 0) > 0))
                    projectile.arsenal_lane = 0 if lane == main_lane else 1
                    projectile.energy_factor = self._energy_factor(0)
                    projectile.research_weapon = self.research.weapon
                    projectile.research_ammo = ammo if lane == main_lane and ammo else ""
                    projectile.research_special_salvo = bool(ammo)
                    projectile.target_module_id = module.component_id if module else None
                    projectile.target_module_owner = id(target) if module else None
                    projectile.target_owner_id = id(target)
                    projectile.weapon_level = self.dmg_level
                    projectile.weapon_view = self.weapon_art_view
                    projectile.weapon_art_scale = self.weapon_art_scale
                    projectile.weapon_modular_fx = self.weapon_modular_fx
                    self.projectiles.append(projectile)
                    self._record_arena_projectile("player", False)
                self.muzzle_flashes.append([kx, ky, aim, 0.08])

        # -------------------------------------------------------------
        # PAKET 7C: HANGAR-DROHNEN als sichtbare Einheiten (ersetzt die
        # alte Volley-Logik, gleiche Schadensformel -> ENERGIELEITUNG,
        # REAKTOR und TEMPFELD wirken weiter). Anzahl = (hangar-1) +
        # HANGAR-TAKTIK, gedeckelt auf 6 (Performance).
        # -------------------------------------------------------------
        if self.drone_runtime:
            self._update_fleet(dt, cx, cy, visible_enemies)
        elif self.hangar_level > 1:
            desired = hangar_drone_count(self.hangar_level, self.mod("extra_drones", 0))
            if len(self.drones) < desired:
                self.drone_timer -= dt
                if self.drone_timer <= 0:
                    # Nachschub startet gestaffelt durch (KUEHLSYSTEM beschl.
                    # den Einflug, drone_rate_mult < 1 = schneller)
                    self.drone_timer = 0.85 * max(0.4, self.mod("drone_rate_mult", 1.0))
                    i = len(self.drones)
                    self.drones.append(DroneUnit(
                        idx=i, x=cx + 26.0, y=cy - 44.0,
                        phase=i * (math.tau / max(1, desired)) ,
                        fire_cd=0.7 + 0.25 * i, spawn_t=0.0))
            drone_dmg = (self.support_cannon_damage * float(PLAYER_DATA.get("drone_damage_mult", 0.5))
                         * (1.0 + self.mod("drone_dmg_pct", 0.0))
                         * self.hangar_drone_damage_mult() * self._energy_factor(1))
            rate_mult = max(0.4, self.mod("drone_rate_mult", 1.0))
            roles = self._hangar_roles(len(self.drones))
            for d in self.drones:
                d.hangar_role = roles[d.idx]
                d.spawn_t = min(1.0, d.spawn_t + dt * 1.7)
                # Orbit um das Schiff (Ellipse, Staffel-Positionen via idx)
                n = max(1, len(self.drones))
                orb = self.combat_time * 0.85 + d.idx * (math.tau / n)
                radius = 58.0 + 16.0 * (d.idx % 2)
                tx = cx + math.cos(orb) * radius
                ty = cy + math.sin(orb) * radius * 0.60 - 12.0
                k = min(1.0, dt * 3.4)
                prev_x, prev_y = d.x, d.y
                d.x += (tx - d.x) * k
                d.y += (ty - d.y) * k
                if visible_enemies and d.hangar_role in hangar.OFFENSIVE:
                    module = None
                    if (self.manual_target in visible_enemies
                            and self.manual_module is not None
                            and self.manual_target.enemy_type == "spire_walker"
                            and not self.manual_module.destroyed):
                        tgt, module = self.manual_target, self.manual_module
                    else:
                        tgt = min(visible_enemies,
                                  key=lambda e: math.hypot(e.x - d.x, e.y - d.y))
                    if (self.crew_room and self.crew_room.fleet and self.manual_target is None
                            and not self.is_idle):
                        preferred = next((e for e in visible_enemies if self._hangar_module(e)), None)
                        if preferred:
                            tgt, module = preferred, self._hangar_module(preferred)
                    if d.hangar_role == "siege" and self.manual_target is None:
                        tgt = next((e for e in visible_enemies if self._hangar_module(e)), tgt)
                        module = self._hangar_module(tgt)
                    target_x, target_y = (module.world_position(tgt, cx)
                                          if module else (tgt.x, tgt.y))
                    d.angle = math.atan2(target_y - d.y, target_x - d.x)
                    d.fire_cd -= dt
                    if d.fire_cd <= 0:
                        d.fire_cd = (1.15 + 0.18 * (d.idx % 3)) * rate_mult * hangar.INTERVAL[d.hangar_role]
                        dx, dy = target_x - d.x, target_y - d.y
                        dist = math.hypot(dx, dy) or 1
                        if d.hangar_role == "bomber" and self.research.launch_mine(self, d.x, d.y, tgt, drone_dmg):
                            continue
                        projectile = Projectile(x=d.x, y=d.y, vx=dx / dist, vy=dy / dist,
                                       damage=drone_dmg * hangar.DAMAGE[d.hangar_role], color=(255, 62, 177),
                                       size=3, speed=700.0, kind="player",
                                       is_drone=True, hangar_role=d.hangar_role, hangar_base=drone_dmg)
                        projectile.target_module_id = module.component_id if module else None
                        projectile.target_module_owner = id(tgt) if module else None
                        projectile.target_owner_id = id(tgt)
                        self.projectiles.append(projectile)
                        self._record_arena_projectile("player", True)
                else:
                    d.angle = math.atan2(d.y - prev_y, d.x - prev_x + 1e-6)
            if getattr(self, "auto_fire_enabled", True):
                self._hangar_jammer_shot(dt, visible_enemies)

        collision_index = None
        active_enemy_ids = None
        if len(self.enemies) >= PLAYER_COLLISION_GRID_THRESHOLD:
            normal_grid = {}
            boss_grid = {}
            for enemy_index, enemy in enumerate(self.enemies):
                grid = boss_grid if enemy.is_boss else normal_grid
                cell_size = (PLAYER_BOSS_COLLISION_GRID_CELL if enemy.is_boss
                             else PLAYER_COLLISION_GRID_CELL)
                start, end = enemy_motion_segments.get(
                    id(enemy), ((enemy.x, enemy.y), (enemy.x, enemy.y)))
                min_x = math.floor(min(start[0], end[0]) / cell_size)
                max_x = math.floor(max(start[0], end[0]) / cell_size)
                min_y = math.floor(min(start[1], end[1]) / cell_size)
                max_y = math.floor(max(start[1], end[1]) / cell_size)
                for cell_x in range(min_x, max_x + 1):
                    for cell_y in range(min_y, max_y + 1):
                        grid.setdefault((cell_x, cell_y), []).append(
                            (enemy_index, enemy))
            collision_index = (normal_grid, boss_grid)
            active_enemy_ids = {id(enemy) for enemy in self.enemies}

        projectile_removal_ids = set() if self.projectiles else None
        enemy_removal_ids = set() if self.enemies else None
        for p in list(self.projectiles):
            if p.cancelled:
                projectile_removal_ids.add(id(p))
                continue
            # A lab scan suspends hostile shots without deleting them.
            paused_for = 0.
            if p.kind == "enemy":
                paused_for = min(dt, p.tactical_pause)
                p.tactical_pause = max(0., p.tactical_pause - dt)
                if self.room_scan_timer > 0. or (paused_for > 0 and paused_for >= dt):
                    continue
            birth_delay = min(dt, p.birth_delay) if p.birth_delay else 0.
            p.birth_delay = 0.
            step_dt = max(0., dt - max(birth_delay, paused_for))
            p.age += step_dt
            if p.kind == "enemy" and p.motion == "homing":
                dx, dy = cx - p.x, cy - p.y
                target_ang = math.atan2(dy, dx)
                current_ang = math.atan2(p.vy, p.vx)
                delta = (target_ang - current_ang + math.pi) % math.tau - math.pi
                turn_dt = step_dt if paused_for else dt
                turn = max(-1.8 * turn_dt, min(1.8 * turn_dt, delta))
                current_ang += turn
                p.vx, p.vy = math.cos(current_ang), math.sin(current_ang)
            prev_x, prev_y = p.x, p.y
            flight_dt = step_dt
            detonated = False
            if (p.kind == "enemy" and (p.impact_radius > 0 or p.normal_fx_kind)
                    and p.impact_distance > 0 and p.speed > 0):
                remaining = max(0., p.impact_distance - p.travel_distance)
                flight_dt = min(step_dt, remaining / p.speed)
                p.travel_distance += p.speed * flight_dt
                detonated = p.travel_distance >= p.impact_distance - 1e-8
            range_expired = False
            if p.arsenal_max_x is not None and p.vx * p.speed > 0:
                remaining = max(0.0, (p.arsenal_max_x - p.x) / (p.vx * p.speed))
                if remaining <= flight_dt:
                    flight_dt, range_expired = remaining, True
            p.x += p.vx * p.speed * flight_dt
            p.y += p.vy * p.speed * flight_dt
            if self.collision_debug_enabled:
                p.debug_segment = ((float(prev_x), float(prev_y)),
                                   (float(p.x), float(p.y)))
            if p.motion == "sine":
                if p.age == dt:
                    p.origin_y = p.y
                p.y = p.origin_y + math.sin(p.age * 8.0) * 22.0
            if (p.kind == "enemy" and p.split_after > 0 and not p.has_split
                    and p.age >= p.split_after):
                p.has_split = True
                base = math.atan2(p.vy, p.vx)
                for offset in (-.28, .28):
                    angle = base + offset
                    self.projectiles.append(Projectile(
                        x=p.x, y=p.y, vx=math.cos(angle), vy=math.sin(angle),
                        damage=max(1, int(p.damage * .62)), color=p.color,
                        size=max(2, p.size - 1), speed=p.speed * 1.08,
                        kind="enemy", projectile_type="shard", motion="straight",
                        hostile_owner_id=p.hostile_owner_id, hostile_occurrence=p.hostile_occurrence))
                    self._record_arena_projectile("enemy")
                self._record_collision_debug(
                    "removed", reason="split", x=float(p.x), y=float(p.y),
                    projectile_type=p.projectile_type)
                projectile_removal_ids.add(id(p))
                continue
            
            if p.kind == "player":
                rear, front, core_radius = projectile_core(p)
                if collision_index is None:
                    candidates = ((None, enemy) for enemy in list(self.enemies))
                else:
                    candidates = _enemy_collision_candidates(
                        collision_index[0], collision_index[1],
                        prev_x, prev_y, p.x, p.y,
                        projectile_radius=max(abs(rear), abs(front)) + core_radius)
                segment_x = p.x - prev_x
                segment_y = p.y - prev_y
                intersections = []
                for candidate in candidates:
                    if collision_index is None:
                        e = candidate[1]
                    else:
                        _enemy_index, e = candidate
                        if id(e) not in active_enemy_ids:
                            self._record_collision_debug(
                                "ignored", reason="inactive", target_id=id(e),
                                projectile_type=p.projectile_type)
                            continue
                    if (p.fleet_packet or p.research_secondary or p.hangar_role == "jammer") and id(e) != p.target_owner_id:
                        continue
                    if enemy_removal_ids is not None and id(e) in enemy_removal_ids:
                        self._record_collision_debug(
                            "ignored", reason="already_destroyed",
                            target_id=id(e), projectile_type=p.projectile_type)
                        continue
                    # Target acquisition and collision are separate: once
                    # launched, a shot can hit any live body it physically
                    # crosses even if that body is outside acquisition range.
                    target_start, target_end = enemy_motion_segments.get(
                        id(e), ((e.x, e.y), (e.x, e.y)))
                    # PAKET 8.8a: Boss-Trefferzone waechst mit der Groesse
                    if any(hit is e for hit in p.hit_targets):
                        self._record_collision_debug(
                            "ignored", reason="already_hit_this_projectile",
                            target_id=id(e), projectile_type=p.projectile_type)
                        continue
                    body_t = hit_geometry.moving_capsule_time(
                        (prev_x, prev_y), (p.x, p.y), target_start, target_end,
                        enemy_body_shape(e, cx), (p.vx, p.vy),
                        rear, front, core_radius)
                    module_hit = None
                    if e.is_boss and p.target_module_id and id(e) == p.target_module_owner:
                        for mod in e.boss_modules:
                            if mod.destroyed or not mod.attackable:
                                continue
                            if mod.component_id != p.target_module_id:
                                continue
                            mx, my = mod.world_position(e, cx)
                            module_start = (mx + target_start[0] - target_end[0],
                                            my + target_start[1] - target_end[1])
                            mt = _moving_circle_segment_time(
                                (prev_x, prev_y), (p.x, p.y), module_start,
                                (mx, my), mod.radius + max(1, p.size))
                            if mt is not None and (module_hit is None or mt < module_hit[0]):
                                module_hit = (mt, mod)
                    if module_hit and (p.target_module_id or body_t is None
                                       or module_hit[0] <= body_t):
                        intersections.append((module_hit[0], e, module_hit[1]))
                    elif (not p.target_module_id or id(e) != p.target_module_owner) and body_t is not None:
                        intersections.append((body_t, e, None))

                # Resolve impacts in flight order so a single-target round
                # stops at its first contact and a piercing round continues.
                intersections.sort(key=lambda hit: hit[0])
                for _along, e, module in intersections:
                    if enemy_removal_ids is not None and id(e) in enemy_removal_ids:
                        continue
                    if p.hangar_role == "jammer":
                        self._hangar_jam(e)
                        projectile_removal_ids.add(id(p))
                        break
                    if (e.enemy_type == "obsidian_mantis" and e.is_boss and e.mantis_state
                            and not p.is_drone and e.mantis_state.intercept()):
                        projectile_removal_ids.add(id(p))
                        self.boss_sequence_fx.append({"key": "mantis_impact", "mantis_owner": id(e),
                            "x": prev_x + segment_x * _along, "y": prev_y + segment_y * _along,
                            "age": 0., "duration": mantis.CONFIG.impact_seconds, "width": 55., "height": 40., "right": False})
                        break
                    if (e.enemy_type == "dreadmaw_behemoth" and e.is_boss
                            and e.dreadmaw_state and e.dreadmaw_state.absorbing
                            and not p.is_drone):
                        e.dreadmaw_state.energy += max(0., p.damage)
                        projectile_removal_ids.add(id(p))
                        self.boss_sequence_fx.append({"key": "dreadmaw_impact",
                            "boss_owner_id": id(e),
                            "x": prev_x + segment_x * _along,
                            "y": prev_y + segment_y * _along, "age": 0.,
                            "duration": dreadmaw.CONFIG.impact_fx_seconds, "width": 48., "height": 38.,
                            "right": p.vx > 0})
                        break
                    if p.weapon_level and p.weapon_art_scale > 0 and not p.is_drone:
                        self.player_weapon_impacts.append([
                            prev_x + segment_x * _along, prev_y + segment_y * _along,
                            math.degrees(math.atan2(p.vy, p.vx)), p.weapon_level,
                            p.weapon_view, p.weapon_art_scale, 0.0])
                        if p.weapon_modular_fx:
                            self.player_weapon_impacts[-1].append(True)
                        if len(self.player_weapon_impacts) > 128:
                            del self.player_weapon_impacts[:-128]
                    if p.research_secondary:
                        self.research._apply(self, e, module, p.damage, "research_ricochet")
                        projectile_removal_ids.add(id(p))
                        break
                    if p.arsenal_salvo is not None and self.arsenal_runtime:
                        x = prev_x + segment_x * _along
                        y = prev_y + segment_y * _along
                        if not self._arsenal_hit(p, e, module, x, y, enemy_removal_ids, active_enemy_ids):
                            projectile_removal_ids.add(id(p))
                            break
                        continue
                    p.hit_targets.append(e)
                    if not p.piercing:
                        projectile_removal_ids.add(id(p))
                    dmg = p.damage
                    if p.hangar_role == "siege" and module is not None and not module.destroyed and module.attackable:
                        dmg *= hangar.SIEGE_MODULE_FACTOR
                    impact_x = prev_x + segment_x * _along
                    impact_y = prev_y + segment_y * _along
                    # AUFTRAG 8: LYRA ZIEL-OVERLAY addiert zeitweise
                    # Krit-Chance (crit_buff_pct, siehe activate_champ_skill).
                    crit_chance = (self.arsenal_runtime.stats.support_crit_chance
                                   if self.arsenal_runtime else self.mod("crit_chance", 0.0))
                    fleet = self.drone_runtime if p.is_drone else None
                    c = self.commander_runtime
                    direct = (not p.fleet_packet and
                              (p.hangar_role in hangar.OFFENSIVE if p.is_drone else p.weapon_level > 0))
                    command_bonus = (self._command_bonus(e, module, drone=p.is_drone,
                                     position=(impact_x, impact_y)) if direct else 0.)
                    if fleet and not p.fleet_packet:
                        z = fleet.stats.situation(p.fleet_wedge and e is fleet.leader,
                                                  e is fleet.focus)
                        dmg *= (1.0 + min(arsenal.SITUATION_CAP, z + (c.bonus(e, module) if c else 0.))
                                + command_bonus)
                    else:
                        dmg *= 1.0 + command_bonus
                    crit = (False if p.fleet_packet else random.random() < min(
                        arsenal.CRIT_CAP if self.arsenal_runtime else 1.0,
                        crit_chance + (self.crit_buff_pct if self.crit_buff_t > 0 else 0.0)))
                    if crit:
                        dmg *= 2.0 if self.arsenal_runtime else self.mod("crit_mult", 2.0)   # NEU PAKET 4: ZIELRECHNER/PANZERBRECHER
                    raw_critical = dmg
                    dmg *= self.research.direct_factor(p.research_ammo)
                    bypass = False
                    if not p.is_drone and p.weapon_level > 0:
                        factor, bypass = self.research.direct_hit(p, module)
                        dmg *= factor
                    hangar_before = (module.hp if module is not None else e.hp)
                    dmg = self._apply_enemy_damage(e, dmg,
                        "drone_strike" if p.fleet_packet else "drone" if p.is_drone else "cannon",
                        module=module, command_direct=direct, bypass_relay=bypass)
                    if dmg > 0 and self.champion_v2_runtime and direct:
                        self.champion_v2_runtime.direct_hit(self, e, None, drone=p.is_drone)
                    if dmg > 0 and p.research_ammo:
                        self._research_contact(p.research_ammo, e, module,
                            p.damage * (self.mod("crit_mult", 2.0) if crit else 1.),
                            prev_x + segment_x * _along, prev_y + segment_y * _along)
                    if (dmg > 0 and not p.is_drone and p.weapon_level > 0
                            and (p.arsenal_salvo is None or p.arsenal_lane == 0)):
                        self.interior_hangar.direct_hit(e, module, self._hangar_count())
                    if dmg > 0 and p.is_drone and p.hangar_role == "bomber" and enemy_removal_ids is not None:
                        self._hangar_splash(e, impact_x, impact_y, p.hangar_base, enemy_removal_ids, active_enemy_ids)
                    if p.is_drone and p.hangar_role in hangar.OFFENSIVE and not p.fleet_packet and dmg > 0:
                        self.interior_hangar.metrics[p.hangar_role + "_damage"] += min(hangar_before, dmg)
                    if (c and fleet and not p.fleet_packet and dmg > 0 and e.hp > 0 and not phase_locked(e)
                            and (module is None or not module.destroyed)):
                        extra = c.chain_hit(e, module)
                        if extra:
                            self._hangar_chain_ratio = self._hangar_offensive_ratio()
                            self._commander_strike(e, extra * self._hangar_offensive_ratio(), 'chain', module, finalize=False)
                    if fleet and dmg > 0:
                        fleet.metrics["strike_hits" if p.fleet_packet else "hits"] += 1
                        fleet.metrics["strike_damage" if p.fleet_packet else "damage"] += dmg
                    self._record_collision_debug(
                        "hit", target_id=id(e), target=e.enemy_type,
                        aimed_target_id=p.target_owner_id,
                        module=(module.component_id if module else None),
                        x=float(impact_x), y=float(impact_y),
                        projectile_type=p.projectile_type, damage=float(dmg),
                        removal_reason="hit" if not p.piercing else None)
                    if module is not None:
                        self._spawn_damage(impact_x, impact_y, dmg, (255, 210, 100), big=True)
                        if not p.piercing: projectile_removal_ids.add(id(p))
                        continue
                    e.hit_flash = 0.15
                    # AUFTRAG 21: Treffer-Glitzer in der Typ-Farbe
                    _fx = ENEMY_FX_COL.get(e.enemy_type, (0, 255, 255))
                    self.particles.append(Particle(
                        impact_x, impact_y,
                        random.uniform(-50, 50), random.uniform(-50, 50),
                        _fx, random.uniform(2.0, 4.0), 0.28, 0.28))
                    if crit:
                        self._spawn_damage(e.x, e.y - 30, dmg, (255, 190, 76), big=True)
                    else:
                        self._spawn_damage(e.x, e.y - 30, dmg, (0, 255, 255))
                    if (self.mod("execute_chance", 0.0) > 0 and 0 < e.hp <= e.max_hp * 0.2
                            and random.random() < self.mod("execute_chance", 0.0)):
                        self._queue_normal_death(e)
                        e.hp = 0    # NEU PAKET 4: EXEKUTOR
                        self._resolve_boss_depletion(e)
                        self._spawn_damage(e.x, e.y - 55, "EXEK!", (255, 77, 100), big=True)
                    enemy_is_active = (id(e) in active_enemy_ids
                                       if active_enemy_ids is not None
                                       else id(e) not in enemy_removal_ids)
                    if e.hp <= 0 and not phase_locked(e) and enemy_is_active:
                        # SCHRITT 1a: Belohnung (Credits/Salvage/Cores)
                        # jetzt gebuendelt im Helper - identisch zum
                        # Kettenkill unten.
                        self._grant_kill_rewards(e)
                        self._spawn_explosion(e.x, e.y, e.enemy_type,
                                          is_boss=getattr(e, "is_boss", False))
                        SFX.play("explosion", 0.5)
                        # PAKET 8: Abschuss fuer Quest-Fortschritt buchen
                        self._quest_kill_book()
                        if self.mod("explosive", 0) >= 1 and not self.is_idle and not p.research_special_salvo:
                            for o in list(self.enemies):   # NEU PAKET 4: SPRENGSPITZE
                                if o is e or (enemy_removal_ids is not None
                                              and id(o) in enemy_removal_ids):
                                    continue
                                if math.hypot(o.x - e.x, o.y - e.y) < 90:
                                    self._apply_enemy_damage(o, self.cannon_damage * p.energy_factor * 0.3,
                                                             "cannon")
                                    self._spawn_damage(o.x, o.y - 30, int(self.cannon_damage * p.energy_factor * 0.3), (255, 190, 76))
                                    other_is_active = (
                                        id(o) in active_enemy_ids
                                        if active_enemy_ids is not None
                                        else id(o) not in enemy_removal_ids)
                                    if o.hp <= 0 and not phase_locked(o) and other_is_active:
                                        # SCHRITT 1a: Kettenabschuss bekommt
                                        # jetzt dieselbe Belohnung wie der
                                        # Hauptkill (Credits + Core-Wurf),
                                        # nicht nur die Quest-Buchung.
                                        self._grant_kill_rewards(o)
                                        self._spawn_explosion(o.x, o.y, o.enemy_type,
                                                      is_boss=getattr(o, "is_boss", False))
                                        enemy_removal_ids.add(id(o))
                                        if active_enemy_ids is not None:
                                            active_enemy_ids.discard(id(o))
                                        # PAKET 8: Kettenabschuss zaehlt mit
                                        self._quest_kill_book()
                        enemy_removal_ids.add(id(e))
                        if active_enemy_ids is not None:
                            active_enemy_ids.discard(id(e))
                    if not p.piercing:
                        break
            
            elif p.kind == "enemy":
                rear, front, core_radius = projectile_core(p)
                player_start = (cx, cy) if dodge_y else previous_player_center
                if birth_delay and dt > 0:
                    fraction = birth_delay / dt
                    player_start = (player_start[0] + (cx - player_start[0]) * fraction,
                                    player_start[1] + (cy - player_start[1]) * fraction)
                fraction = min(1., flight_dt / step_dt) if step_dt > 0 else 1.
                player_end = (player_start[0] + (cx - player_start[0]) * fraction,
                              player_start[1] + (cy - player_start[1]) * fraction)
                enemy_hit_t = hit_geometry.moving_capsule_time(
                    (prev_x, prev_y), (p.x, p.y),
                    player_start, player_end, self.ship_shape(), (p.vx, p.vy), rear, front, core_radius,
                    self.ship_collision_angle)
                if (self.drone_runtime and p.interceptable and self._hangar_offensive_ratio() > 0
                        and self.drone_runtime.can_intercept()):
                    intercept_t = _moving_circle_segment_time(
                        (prev_x, prev_y), (p.x, p.y), player_start, player_end, 70.0)
                    # Counterfactual at interception time, before any later shield changes.
                    dr = self.mod("dr_pct", 0.0)
                    if self.bastion_runtime:
                        br = self.bastion_runtime
                        dr = min(.60, dr + br.stats.reduction_bonus)
                        fraction = (.90 if br.stats.rank(9) and br.shield_elapsed < .25
                                    else .75 + .02 * br.stats.rank(2))
                        mitigated = p.damage * (1. - dr)
                        if not self.is_idle and self.shield_guard_timer > 0:
                            mitigated *= 1. - fraction
                        mitigated = max(0., mitigated - br.barrier_hp)
                        effective = 0. if getattr(self, "invulnerable", False) else mitigated
                    else:
                        mitigated = p.damage * (1.0 - dr)
                        if not self.is_idle and self.shield_guard_timer > 0:
                            mitigated *= .25
                        effective = (0 if getattr(self, "invulnerable", False)
                                     else max(1, int(mitigated)))
                    if (intercept_t is not None and (enemy_hit_t is None or intercept_t <= enemy_hit_t)
                            and self.drone_runtime.intercept(
                                prev_x + (p.x-prev_x)*intercept_t,
                                prev_y + (p.y-prev_y)*intercept_t, p.damage, effective)):
                        projectile_removal_ids.add(id(p))
                        continue
                if (dodge_y and not p.dodge_avoid_checked
                        and enemy_hit_t is None):
                    avoided = hit_geometry.moving_capsule_time(
                        (prev_x, prev_y), (p.x, p.y), (base_cx, base_cy),
                        (base_cx, base_cy), self.ship_shape(), (p.vx, p.vy),
                        rear, front, core_radius, self.ship_collision_angle) is not None
                    if avoided:
                        p.dodge_avoid_checked = True
                        if self.commander_runtime:
                            k = self.commander_runtime
                            if self.dodge_elapsed <= k.stats.dodge_window + 1e-9:
                                p.commander_dodge_id = k.dodge_id
                        else:
                            p.hangar_dodge_id = self.interior_hangar.dodge_token
                            self._record_dodge_avoid(self._hostile_source(p.hostile_owner_id), p.damage,
                                                     hangar_eligible=False)
                        if self.commander_runtime:
                            p.hangar_dodge_id = self.interior_hangar.dodge_token
                if (p.hangar_dodge_id and p.hangar_dodge_id == self.interior_hangar.dodge_token
                        and enemy_hit_t is None and not detonated):
                    l, top, r, bottom = hit_geometry._bounds(self.ship_shape())
                    bound = math.hypot(max(abs(l), abs(r)), max(abs(top), abs(bottom)))
                    if (p.x-base_cx)*p.vx + (p.y-base_cy)*p.vy > bound + max(rear, front) + core_radius:
                        p.hangar_dodge_id = 0
                        if self.command_room:
                            self.command_room.counter(self._hostile_source(p.hostile_owner_id), "dodge")
                        self.interior_hangar.defense_success("dodge", self._hangar_count())
                # Confirm that the shot has passed the whole ship before paying K9.
                if (self.commander_runtime and p.commander_dodge_id > 0
                        and p.commander_dodge_id == self.commander_runtime.dodge_id
                        and enemy_hit_t is None and not detonated):
                    l, top, r, bottom = hit_geometry._bounds(self.ship_shape())
                    bound = math.hypot(max(abs(l), abs(r)), max(abs(top), abs(bottom)))
                    away = (p.x-base_cx)*p.vx + (p.y-base_cy)*p.vy
                    if away > bound + max(rear, front) + core_radius:
                        p.commander_dodge_id = 0
                        self._record_dodge_avoid(self._hostile_source(p.hostile_owner_id), p.damage,
                                                 eligible=True)
                if enemy_hit_t is not None or detonated:
                    # PUNKT-4-AUFTRAG: Schadensrechnung (ABFANG-FELD dr_pct,
                    # Idle-Schutz, LETZTER WILLE) zentral - Verhalten
                    # identisch zum bisherigen Projektil-Pfad (PAKET 7B).
                    impact_t = enemy_hit_t if enemy_hit_t is not None else 1.
                    impact_x = prev_x + (p.x - prev_x) * impact_t
                    impact_y = prev_y + (p.y - prev_y) * impact_t
                    if p.normal_fx_kind:
                        self.normal_impacts.append({"kind": p.normal_fx_kind,
                            "x": impact_x, "y": impact_y, "age": 0.,
                            "duration": normal_enemies.IMPACT_SECONDS})
                    hits_ship = (enemy_hit_t is not None or self.ship_hits_area(
                        player_end, (impact_x, impact_y), p.impact_radius))
                    if p.impact_radius > 0:
                        self.area_impacts.append((impact_x, impact_y, p.impact_radius, .3))
                    if p.impact_fx:
                        self.boss_sequence_fx.append({
                            "key": p.impact_fx, "x": impact_x, "y": impact_y,
                            "boss_owner_id": p.boss_owner_id,
                            "age": 0., "duration": .35, "width": 64.,
                            "height": 40., "right": p.vx > 0})
                    if hits_ship:
                        applied = self._apply_player_damage(p.damage, cx, cy,
                            attack_kind="area" if p.impact_radius else "projectile",
                            projectile_direction=(p.vx, p.vy) if enemy_hit_t is not None and not p.impact_radius else None,
                            **self._hostile_context(p))
                        self._spawn_damage(impact_x, impact_y - 15, applied, (255, 77, 100))
                        self.hit_events.append((float(impact_x), float(impact_y), float(applied)))
                        if len(self.hit_events) > 32:
                            del self.hit_events[:-16]
                        if self.mod("retaliate", 0) > 0:
                            self.retaliate_timer = 2.0 + 0.5 * self.mod("retaliate", 0)
                    projectile_removal_ids.add(id(p))
                    self._record_collision_debug(
                        "removed", reason="player_impact" if hits_ship else "detonation", x=float(p.x),
                        y=float(p.y), projectile_type=p.projectile_type)
                    if not self.is_idle:
                        SFX.play("explosion" if p.impact_radius else "hit", 0.5)

            if range_expired:
                projectile_removal_ids.add(id(p))
            if (p.x > 650 or p.x < -100 or p.y < 0 or p.y > 600):
                if (p.kind == "player" and projectile_removal_ids is not None
                        and id(p) not in projectile_removal_ids):
                    self._record_collision_debug(
                        "removed", reason="world_bounds", x=float(p.x),
                        y=float(p.y), projectile_type=p.projectile_type,
                        aimed_target_id=p.target_owner_id)
                projectile_removal_ids.add(id(p))

        if projectile_removal_ids:
            self.projectiles[:] = [
                projectile for projectile in self.projectiles
                if id(projectile) not in projectile_removal_ids and not projectile.cancelled]
        if enemy_removal_ids:
            self.enemies[:] = [
                enemy for enemy in self.enemies
                if id(enemy) not in enemy_removal_ids]

        # Resolve the Spire state machine after this frame's incoming player
        # projectiles. If the last relay is hit on the charge's release frame,
        # power loss wins and the pending beam is discarded.
        if not self.is_idle:
            for enemy in self.enemies:
                if enemy.is_boss and enemy.enemy_type == "spire_walker" and not (
                        getattr(self, "endgame_director", None) and director.phase_pressure):
                    self._update_spire_walker(enemy, cx, cy, dt)

        # NEU: Stufe abgeschlossen, aber NICHT automatisch die nächste starten!
        if (not self.is_idle and not self.enemies and self.spawn_queue == 0
                and not self.normal_deaths):
            if self.command_room and (not director or director.rules["boss"]):
                self.command_room.settle(self._command_pay)
            self.stage_cleared = not self.is_defeated
        if getattr(self, "series_director", None):
            self.series_director.observe(self)

    # ---------------- SCHRITT 1a: Kill-Belohnung gebuendelt ------------
    def _grant_kill_rewards(self, enemy):
        """Vollstaendige Belohnung fuer EINEN Abschuss buchen: Credits
        (inkl. Frost-Pruefung, credit_pct/idle_pct, BAL_CREDITS),
        SCHROTTBERGUNG und Data-Core-Wurf. Wird vom Hauptkill UND vom
        SPRENGSPITZE-Kettenkill benutzt, damit beide identisch entlohnt
        werden (SCHRITT 1a). Quest-Buchung bleibt beim Aufrufer."""
        # Idle income is accounted for by the shared persistent time ledger.
        if getattr(self,"endless_director",None):
            logistics = self.logistics_runtime
            if logistics:
                director = self.endless_director
                logistics.kill((director.run["id"],director.run["next_wave"],
                                getattr(enemy,"_endless_spawn_index",id(enemy))),
                               boss=enemy.is_boss, eligible=enemy.reward > 0,
                               recursive=getattr(enemy,"_logistics_recursive",False))
            return
        if getattr(self, "series_director", None):
            if self.logistics_runtime:
                self.logistics_runtime.kill((self.series_director.position, enemy._endless_spawn_index),
                                            boss=enemy.is_boss, eligible=enemy.reward > 0,
                                            recursive=getattr(enemy, "_logistics_recursive", False))
            return
        if getattr(self, "endgame_director", None):
            if self.logistics_runtime:
                self.logistics_runtime.kill((self.endgame_director.mission.key, enemy._endless_spawn_index),
                                            boss=enemy.is_boss, eligible=enemy.reward > 0,
                                            recursive=getattr(enemy, "_logistics_recursive", False))
            return
        if self.is_idle or self.expedition_mode:
            return
        logistics = self.logistics_runtime
        if logistics:
            if getattr(enemy, "_v2_reward_booked", False):
                return
            enemy._v2_reward_booked = True
            _, total = logistics.stats.credits(enemy.reward, getattr(self, "v2_radar_level", 1))
            raw_credit = total * BAL_CREDITS
        else:
            raw_credit = enemy.reward * (1.0 + self.mod("credit_pct", 0.0)) * BAL_CREDITS
        reward = int(raw_credit * ACTIVE_CREDIT_SCALE) + int(self.mod("salvage_flat", 0))
        if self.is_repeat:
            reward = int(reward * REPEAT_CREDIT_SCALE)
        self.credits += reward
        # Unabhängige Würfe für Grundchance und Radar. Garantierte
        # Boss-Cores bleiben von der Reduktion für normale Gegner unberührt.
        if enemy.is_boss:
            base = 1.0 if self.is_repeat and self.stage_id == 15 else (0.10 if self.is_repeat else 0.30)
            bonus = max(0.0, self.mod("core_chance", 0.0))
        else:
            base = (0.25 if self.stage_id in (5, 10) else 0.10) if self.is_repeat else 0.30
            base *= REGULAR_CORE_DROP_SCALE
            bonus = max(0.0, self.mod("core_chance", 0.0)) * REGULAR_CORE_DROP_SCALE
        cores = int(random.random() < base) + int(random.random() < bonus)
        self.data_cores_earned += cores
        if logistics:
            before = logistics.charges
            bonus = logistics.kill(id(enemy), boss=enemy.is_boss, eligible=enemy.reward > 0,
                recursive=getattr(enemy, "_logistics_recursive", False),
                roll=random.random if logistics.stats.rank(4) else None)
            self.data_cores_earned += bonus
            if logistics.charges > before:
                logistics.effect("gain", (enemy.x, enemy.y), self._last_combat_center or (100., 270.))

    # ---------------- PAKET 8: Quest-Buchung ----------------
    def _quest_kill_book(self):
        """Abschuss klassifizieren und in kill_stats buchen (kein direkter
        Rückgriff auf das Quest-System - main.py polls die Deltas)."""
        if self.stage_id == 15:
            self.kill_stats["boss"] += 1
        elif self.stage_id in (5, 10):
            self.kill_stats["elite"] += 1
        self.kill_stats["normal"] += 1

    def get_result(self):
        """Gibt das Ergebnis der Stufe zurück, damit main.py es verarbeiten kann."""
        return {
            "won": not self.is_defeated and self.stage_cleared,
            "credits_earned": self.credits
        }

    @property
    def is_defeated(self):
        director = getattr(self, "series_director", None)
        return not self.is_idle and (self.player_hp <= 0 or
            (director is not None and getattr(director, "integrity", 1) <= 0))
