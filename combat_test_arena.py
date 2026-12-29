"""Isolated developer combat arena built on the live PvE combat pipeline.

The arena owns a disposable combat object. It reuses PvECombat's movement,
attack, projectile, collision and damage routines and deliberately suppresses
all progression/reward callbacks.
"""

from __future__ import annotations

import copy
import json
import math
import os
import random
import time
from collections import defaultdict

import pygame

import campaign_system
import pve_system as pve
import rpg_config
from skilltree_v2 import arsenal
from skilltree_v2.logistics import (CoreBudget, LogisticsStats, LogisticsEconomy,
                                    LOGISTICS_PRESETS, validate_logistics_build)


ENABLED = __debug__ and os.environ.get("CS_ENABLE_TEST_ARENA", "1") != "0"
# Historical comparison only. Kept in the developer arena so the production
# combat module cannot accidentally reintroduce DPS-based boss HP scaling.
HISTORICAL_BOSS_DPS_FLOOR_FACTOR = 0.65
REGISTRY_PATH = os.path.join(os.path.dirname(__file__), "enemy_asset_registry.json")
CAMPAIGN_BOSS_IDS = {
    str(boss) for planet in campaign_system.PLANETS.values()
    for boss in planet.get("bosses", {}).values()
    if boss is not None
}
ACTIVE_NORMAL_IDS = {
    str(enemy) for planet in campaign_system.PLANETS.values()
    for enemy in planet.get("roster", ())
}


def load_asset_registry(path=REGISTRY_PATH):
    try:
        with open(path, "r", encoding="utf-8") as source:
            data = json.load(source)
        return {str(row.get("id")): row for row in data.get("enemies", [])
                if isinstance(row, dict) and row.get("id")}
    except (OSError, ValueError, TypeError):
        return {}


ASSET_REGISTRY = load_asset_registry()


def display_name(enemy_id):
    row = ASSET_REGISTRY.get(str(enemy_id), {})
    name = row.get("display_name")
    if name:
        return str(name)
    return str(enemy_id).replace("_", " ").title()


def encounter_catalog():
    """Return active campaign enemies, active bosses, and separate legacy IDs."""
    known = set(ASSET_REGISTRY) | set(pve.ENEMY_DATA) | CAMPAIGN_BOSS_IDS
    known.add("lich_dragon")
    active = ACTIVE_NORMAL_IDS | CAMPAIGN_BOSS_IDS
    legacy = sorted(key for key in known - active - {"lich_dragon"}
                    if ASSET_REGISTRY.get(key, {}).get("classification")
                    == "legacy_record_without_image")
    return {
        "normal": sorted(ACTIVE_NORMAL_IDS),
        "boss": sorted(CAMPAIGN_BOSS_IDS),
        "phase_visual": ["lich_dragon"],
        "legacy": legacy,
    }


def representative_encounter(enemy_id):
    """Find a real campaign slot for an archetype; fall back to a safe slot."""
    # campaign boss. Its combat behavior intentionally uses the stage-5 slot.
    if enemy_id == "lich_dragon":
        return 1, 5
    for campaign, planet in sorted(campaign_system.PLANETS.items()):
        for stage, boss_id in sorted(planet.get("bosses", {}).items()):
            if boss_id == enemy_id:
                return int(campaign), int(stage)
    return 1, 5 if enemy_id in CAMPAIGN_BOSS_IDS else 1


class ArenaCombat(pve.PvECombat):
    """PvECombat variant that cannot book campaign progress or rewards."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.arena_metrics = defaultdict(float)
        self.invulnerable = False
        self.arena_tactical_enabled = True
        self.auto_fire_enabled = True
        self.enemy_attacks_enabled = True
        self.enemy_movement_enabled = True
        self.test_player_dps = None
        self.economy_stats = LogisticsStats((0,) * 10, 0., 0)
        self.economy_radar = 1
        self.economy_rng = random.Random(1729)
        self.economy_base_rng = random.Random(1730)
        self.economy_metrics = defaultdict(float)

    def _grant_kill_rewards(self, enemy):
        # A separate simulated ledger. No campaign wallet or save is touched.
        self.arena_metrics["suppressed_rewards"] += 1
        l = self.logistics_runtime
        if getattr(enemy, "_arena_reward_booked", False):
            return
        enemy._arena_reward_booked = True
        if getattr(enemy, "is_summon", False):
            return
        baseline, total = self.economy_stats.credits(enemy.reward, self.economy_radar)
        self.economy_metrics["baseline_kill_credits"] += int(baseline * pve.BAL_CREDITS)
        self.economy_metrics["kill_credits"] += int(total * pve.BAL_CREDITS)
        self.economy_metrics["eligible_kills"] += 1
        if self.is_repeat:
            base_core = (1 if self.stage_id == 15 else
                         int(self.economy_base_rng.random() < (.25 if self.stage_id in (5, 10) else .10)))
        else:
            base_core = int(self.economy_base_rng.random() < .30)
        radar_core = int(self.economy_base_rng.random() < .02 * max(0, self.economy_radar - 1))
        self.economy_metrics["base_cores"] += base_core
        self.economy_metrics["radar_cores"] += radar_core
        self.economy_metrics["total_cores"] += base_core + radar_core
        if l:
            if total > baseline + 1e-9:
                l.effect("credit", (enemy.x, enemy.y), self._last_combat_center or (100., 270.))
            before = l.charges
            l.metrics["booked_sequence"] += 1
            core = l.kill(l.metrics["booked_sequence"], boss=enemy.is_boss,
                          recursive=getattr(enemy, "_logistics_recursive", False),
                          roll=self.economy_rng.random)
            self.economy_metrics["bonus_cores"] += core
            self.economy_metrics["total_cores"] += core
            if l.charges > before:
                l.effect("gain", (enemy.x, enemy.y), self._last_combat_center or (100., 270.))
            if core:
                l.effect("core", self._last_combat_center or (100., 270.))

    def _quest_kill_book(self):
        # Deliberately do not modify campaign quest counters.
        self.arena_metrics["suppressed_quest_events"] += 1

    def _apply_player_damage(self, raw_amount, x, y, *, continuous=False, **context):
        raw = max(0.0, float(raw_amount))
        if self.invulnerable:
            self.arena_metrics["damage_taken_raw"] += raw
            self.arena_metrics["damage_prevented_invulnerable"] += raw
            return 0
        before = float(self.player_hp)
        shield_before = self.bastion_runtime.metrics['absorbed'] if self.bastion_runtime else 0.
        applied = super()._apply_player_damage(raw_amount, x, y, continuous=continuous, **context)
        self.arena_metrics["damage_taken"] += max(0.0, before - self.player_hp)
        after_gear = raw * (1.0 - self.mod("dr_pct", 0.0))
        self.arena_metrics["shield_damage_prevented"] += (self.bastion_runtime.metrics['absorbed'] - shield_before
            if self.bastion_runtime else max(0.0, after_gear - float(applied)))
        return applied

    def record_player_damage_taken(self, raw, applied):
        self.arena_metrics["damage_taken_raw"] += max(0.0, float(raw))

    def record_arena_projectile(self, kind, is_drone=False):
        self.arena_metrics["projectiles_fired"] += 1
        if kind == "enemy":
            self.arena_metrics["enemy_projectiles_fired"] += 1
        elif is_drone:
            self.arena_metrics["drone_projectiles_fired"] += 1
        else:
            self.arena_metrics["cannon_projectiles_fired"] += 1

    def record_arena_attack(self):
        self.arena_metrics["attacks"] += 1

    def record_arena_damage(self, source, before_defense, applied):
        before_defense = max(0.0, float(before_defense))
        applied = max(0.0, float(applied))
        self.arena_metrics["damage_before_boss_dr"] += before_defense
        self.arena_metrics["damage_dealt"] += applied
        self.arena_metrics[f"{source}_damage"] += applied
        self.arena_metrics["projectile_hits"] += 1
        self.arena_metrics["defense_damage_reduced"] += max(0.0, before_defense - applied)

    def record_emp_result(self, success):
        self.arena_metrics["emp_success" if success else "emp_failed"] += 1

    def record_module_damage(self, amount):
        self.arena_metrics["module_damage"] += max(0.0, float(amount))

    def record_module_destroyed(self):
        self.arena_metrics["modules_destroyed"] += 1

    def record_armadillo_event(self, event):
        self.arena_metrics[f"armadillo_{event}"] += 1

    def record_spire_main_attack(self):
        self.arena_metrics["spire_main_attacks"] += 1

    def record_spire_event(self, event, amount=0.0):
        self.arena_metrics[f"spire_{event}"] += 1
        if event == "beam_hits":
            self.arena_metrics["spire_beam_damage"] += max(0.0, float(amount))

    def record_dodge_avoided(self):
        self.arena_metrics["dodge_avoided_hits"] += 1

    def total_dps(self, boss_dr=0.0):
        if self.test_player_dps is not None:
            return max(0.0, float(self.test_player_dps)) \
                * (1.0 - float(boss_dr)) \
                * (1.0 + self.mod("boss_dmg_pct", 0.0))
        return super().total_dps(boss_dr)

    def _boss_fx_dmg(self):
        return super()._boss_fx_dmg() * float(
            getattr(self, "arena_enemy_damage_scale", 1.0))

    @property
    def attack_rate(self):
        value = getattr(self, "_arena_attack_rate", None)
        return max(.05, float(value)) if value is not None \
            else pve.PvECombat.attack_rate.fget(self)

    @property
    def cannon_damage(self):
        target = getattr(self, "test_player_dps", None)
        if target is None:
            return pve.PvECombat.cannon_damage.fget(self)
        interval = max(.05, self.attack_rate)
        cannon_factor = (len(self.main_cannon_type.projectile_angles)
                         * self.expected_crit_mult() / interval)
        count = max(0, min(6, int(getattr(self, "_arena_drone_count", 0))))
        drone_rate_mult = max(.4, self.mod("drone_rate_mult", 1.0))
        mean_interval = (sum(1.15 + .18 * (i % 3) for i in range(count))
                         / max(1, count)) * drone_rate_mult
        drone_factor = (count * float(pve.PLAYER_DATA.get("drone_damage_mult", .5))
                        * (1.0 + self.mod("drone_dmg_pct", 0.0))
                        * self.hangar_drone_damage_mult()
                        / max(.05, mean_interval)) if count else 0.0
        return max(0.0, float(target)) / max(.001, cannon_factor + drone_factor)

    def update(self, dt, center=(100, 270), cannon_positions=None):
        # The flags are implemented as temporary simulation gates. This keeps
        # normal combat methods intact and prevents skipped mechanics from
        # advancing their timers while disabled.
        saved = []
        if not self.auto_fire_enabled:
            saved.append((self, "auto_fire_timer", self.auto_fire_timer))
            self.auto_fire_timer = 1e9
            for drone in self.drones:
                saved.append((drone, "fire_cd", drone.fire_cd))
                drone.fire_cd = 1e9
        for enemy in self.enemies:
            if not self.enemy_movement_enabled:
                saved.append((enemy, "speed", enemy.speed))
                saved.append((enemy, "move_velocity", enemy.move_velocity))
                enemy.speed = 0.0
                enemy.move_velocity = 0.0
            if not self.enemy_attacks_enabled:
                for name in ("attack_cooldown", "boss_cd", "atk_cd"):
                    if hasattr(enemy, name):
                        saved.append((enemy, name, getattr(enemy, name)))
                        setattr(enemy, name, 1e9)
                for name in ("boss_attack_timer", "boss_attack_phase",
                             "breath_phase", "breath_t", "atk_kind", "atk_t",
                             "spire_attack_cooldown", "spire_secondary_cooldown",
                             "spire_timer", "spire_state"):
                    if hasattr(enemy, name):
                        saved.append((enemy, name, getattr(enemy, name)))
                        if (name.endswith("_phase") or name.endswith("_kind")
                                or name == "spire_state"):
                            setattr(enemy, name, 0 if name != "boss_attack_phase" else "rest")
                        else:
                            setattr(enemy, name, 1e9)
        started = time.perf_counter()
        try:
            super().update(dt, center, cannon_positions)
        finally:
            self.arena_metrics["frame_samples"] += 1
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            self.arena_metrics["frame_ms_sum"] += elapsed_ms
            self.arena_metrics["frame_ms_max"] = max(
                self.arena_metrics["frame_ms_max"], elapsed_ms)
            for target, name, value in reversed(saved):
                setattr(target, name, value)


class CombatTestArena:
    TABS = ("KAMPF", "ANIMATION", "DEBUG", "MESSWERTE")
    SPEEDS = (0.25, 0.5, 1.0, 2.0)
    STATES = ("idle", "move", "anticipation", "attack", "impact",
              "recovery", "hurt", "death", "skill1", "skill2", "attack2",
              "attack3", "phase2", "phase2_transform")
    PARAMS = ("Gegnerzahl", "Gegner-HP", "Gegner-Schaden", "Boss-DR",
              "Spieler-HP", "Spieler-DPS", "Projektile je Angriff", "Feuerintervall",
              "Drohnen")

    def __init__(self, game):
        self.game = game
        self.catalog = encounter_catalog()
        self.ids = ([ ("normal", enemy) for enemy in self.catalog["normal"] ]
                    + [("boss", enemy) for enemy in self.catalog["boss"]]
                    + [("phase", "lich_dragon")])
        self.selected_kind, self.selected_id = ("boss", "interceptor")
        self.campaign, self.stage = representative_encounter(self.selected_id)
        self.ng_plus = 0
        self.enemy_count = 1
        self.enemy_hp_scale = 1.0
        self.enemy_damage_scale = 1.0
        self.dr_override = None
        self.player_hp_override = None
        self.player_dps_override = 100.0
        self.projectiles_override = 1
        self.fire_interval_override = 0.8
        self.drone_count_override = 0
        self.boss_attack_index = 0
        self.profile = "current"
        self.arsenal_enabled = False
        self.arsenal_ranks = {}
        self.arsenal_preset = 0
        self.arsenal_skill = 1
        self.arsenal_equipment = "current"
        self.arsenal_message = ""
        self.arsenal_catalog = arsenal.load_catalog()
        self.drone_enabled = False
        self.drone_ranks = {}
        self.drone_preset = 0
        self.drone_skill = 1
        self.drone_message = ""
        self.bastion_enabled = False
        self.bastion_ranks = {}
        self.bastion_preset = 0
        self.bastion_skill = 1
        self.bastion_message = ""
        self.survival_enabled = False
        self.survival_ranks = {}
        self.survival_preset = 0
        self.survival_skill = 1
        self.survival_message = ""
        self.survival_hp_index = 0
        self.commander_enabled = False
        self.commander_ranks = {}
        self.commander_preset = 0
        self.commander_skill = 1
        self.commander_message = ""
        self.commander_assist = False
        self.commander_action = "dodge"
        self.commander_champions = "current"
        self.commander_lab = 0
        self.logistics_enabled = False
        self.logistics_ranks = {}
        self.logistics_preset = 0
        self.logistics_skill = 1
        self.logistics_message = ""
        self.logistics_auto = False
        self.logistics_price_index = 0
        self.logistics_price_level = 1
        self.logistics_budget = CoreBudget()
        self.logistics_rng = random.Random(1729)
        self.logistics_base_rng = random.Random(1730)
        self.skill_view = None
        self.reduced_skill_effects = False
        self._v2_arena_active = False
        # The production combat uses fixed campaign values. Dynamic HP is
        # retained only as a historical comparison in this developer tool.
        self.scaling = "fixed"
        self.speed = 1.0
        self.paused = True
        self.tab = "KAMPF"
        self.param_index = 0
        self.scroll = 0
        self.animation_state = "idle"
        self.animation_index = 0
        self.animation_speed = 1.0
        self.animation_playing = False
        self.animation_timer = 0.0
        self.animation_flip = False
        self.animation_frames = []
        self.animation_source = ""
        self.animation_fps = 12.0
        self.debug = {name: False for name in (
            "Gegner-Hitbox", "Spieler-Hitbox", "Projektil-Hitbox",
            "Projektil-Richtung", "Austrittspunkte", "Strahl/Fläche",
            "Ankerpunkte", "Bewegungsziel", "Angriffs-/Animzustand",
            "Cooldowns", "Kollisionsverlauf")}
        self.elapsed = 0.0
        self.hit_count = 0
        self.projectile_count = 0
        self.attacks_count = 0
        self._prev_projectile_count = 0
        self._buttons = {}
        self.combat = None
        self.reset()

    def _copy_current_build(self, target):
        source = getattr(self.game, "pve", None)
        if source is None:
            return
        for name, value in copy.deepcopy(source.__dict__).items():
            setattr(target, name, value)

    def _build_combat(self):
        combat = ArenaCombat(is_idle=False, campaign_id=self.campaign,
                             stage_id=self.stage,
                             ship_level=getattr(getattr(self.game, "modules", None),
                                                "ship_level", 1),
                             ng_plus=self.ng_plus)
        if self.profile == "current":
            self._copy_current_build(combat)
        else:
            combat.skill_mods = {}
            combat.gear_mods = {}
            combat.dmg_level = 1
            combat.speed_level = 1
            combat.cannon_mode_override = max(0, min(2, self.projectiles_override - 1))
            combat.hangar_level = max(1, min(7, self.drone_count_override + 1))
            combat.test_player_dps = max(0.0, self.player_dps_override)
            combat.max_player_hp = max(1.0, float(
                self.player_hp_override if self.player_hp_override is not None else 700.0))
            combat.player_hp = combat.max_player_hp
            combat._arena_attack_rate = max(0.05, self.fire_interval_override)
            combat._arena_drone_count = max(0, min(6, self.drone_count_override))
            combat.drones = []
            source = getattr(self.game, "pve", None)
            if source:
                combat.champ_skills = copy.deepcopy(getattr(source, "champ_skills", []))
                combat.champ_cd = [0.0] * len(combat.champ_skills)
        combat.is_idle = False
        combat.campaign_id = self.campaign
        combat.stage_id = self.stage
        combat.ng_plus = self.ng_plus
        combat.credits = 0
        combat.idle_loot_earned = 0
        combat.data_cores_earned = 0
        combat.kill_stats = {"normal": 0, "elite": 0, "boss": 0}
        combat.arena_metrics = defaultdict(float)
        combat.arena_enemy_damage_scale = self.enemy_damage_scale
        combat.auto_fire_enabled = True
        combat.enemy_attacks_enabled = True
        combat.enemy_movement_enabled = True
        combat.invulnerable = False
        combat.arena_tactical_enabled = True
        if (self._v2_arena_active or self.arsenal_enabled or self.drone_enabled or self.bastion_enabled or self.survival_enabled
                or self.commander_enabled or self.logistics_enabled):
            combat.test_player_dps = None
            combat._arena_attack_rate = None
            loadout = self._resolved_arena_loadout()
            if self.commander_enabled:
                if self.commander_champions == 'current' and self.arsenal_equipment != 'current':
                    combat.champ_skills, combat.champ_cd = [], []
                if self.commander_champions != 'current':
                    from champion_v2 import RARITY, CAPTAINS, SKILLS
                    keys = ([k for k in RARITY if k != "ingenieur"] if self.commander_champions == 'all'
                            else [self.commander_champions])
                    captain = next((k for k in keys if k in CAPTAINS), None)
                    combat.champ_skills = [dict(SKILLS[k][0], key=k, hero=k, variant=0,
                                                level=80, stars=5, captain=k==captain)
                                           for k in keys if k in SKILLS]
                    combat.champ_cd = [0.] * len(combat.champ_skills)
            combat.enable_arsenal(self.arsenal_ranks if self.arsenal_enabled else {},
                loadout, drone_ranks=self.drone_ranks if self.drone_enabled else None,
                bastion_ranks=self.bastion_ranks if self.bastion_enabled else None,
                survival_ranks=self.survival_ranks if self.survival_enabled else None,
                commander_ranks=self.commander_ranks if self.commander_enabled else None,
                logistics_ranks=self.logistics_ranks if self.logistics_enabled else None,
                captain_hull_factor=1.12 if any(s.get("captain") and s.get("key")=="lunara"
                                                for s in combat.champ_skills) else 1.)
            combat.economy_stats = (combat.logistics_runtime.stats if combat.logistics_runtime
                                   else LogisticsStats((0,) * 10, 0., 0))
            combat.economy_radar = loadout.radar
            combat.economy_rng = self.logistics_rng
            combat.economy_base_rng = self.logistics_base_rng
            if combat.logistics_runtime:
                combat.logistics_runtime.budget = self.logistics_budget
                combat.logistics_auto = self.logistics_auto
            if self.commander_enabled:
                import fortress_room_system
                combat.commander_runtime.assist = self.commander_assist
                combat.room_scan_charges = fortress_room_system.scan_capacity({'lab': self.commander_lab})
            if self.survival_enabled:
                combat.repair_uses_left = 3  # Arena supply, independent of production inventory.
        combat.v2_reduced_effects = self.reduced_skill_effects
        return combat

    def _arsenal_loadout(self):
        if self.arsenal_equipment == "early":
            return arsenal.Loadout()
        if self.arsenal_equipment == "mid":
            return arsenal.Loadout(cannon=7, drive=7, hull=6, reactor=6, player=30,
                                   hangar=4, shield=5, hull_module=5, repair=5, radar=5)
        if self.arsenal_equipment == "late":
            return arsenal.Loadout(cannon=15, drive=15, hull=12, reactor=15, player=60,
                                   hangar=15, shield=15, hull_module=15, repair=15, radar=15)
        modules = getattr(self.game, "modules", None)
        if modules is None:
            return arsenal.Loadout()
        def level(key):
            return modules.get(key).level
        summon = getattr(self.game, "summon", None)
        heroes = [h.get("stats") or {} for _, h in summon.equipped_heroes()] if summon else []
        collection = float(summon.collection_mods().get("drone_dmg_pct", 0)) if summon else 0.0
        return arsenal.Loadout(cannon=level("kanonen"), drive=level("antrieb"),
            hull=modules.ship_hull_level, reactor=level("reaktor"),
            player=getattr(getattr(self.game, "rpg", None), "level", 1),
            champions=tuple((h.get("dmg_mult", 1.0), h.get("rate_mult", 1.0)) for h in heroes),
            collection=collection, hangar=level("hangar"), shield=level("schild"),
            hull_module=level("huelle"), repair=level("reparatur"), radar=level("radar"),
            champion_hp=sum(float(h.get("hp", 0)) for h in heroes))

    def _resolved_arena_loadout(self, commander=None):
        from dataclasses import replace
        loadout = self._arsenal_loadout()
        commander = self.commander_enabled if commander is None else commander
        if commander and self.commander_champions != "current":
            heroes = [h for h in rpg_config.HEROES if self.commander_champions == "all"
                      or h["key"] == self.commander_champions]
            loadout = replace(loadout, champions=tuple((h["stats"]["dmg_mult"], h["stats"]["rate_mult"])
                              for h in heroes), champion_hp=sum(h["stats"]["hp"] for h in heroes))
        # Registry values are frequency multipliers. The resolver uses intervals.
        return replace(loadout, champions=tuple((d, 1./r if r > .5 else 1.)
                                                for d, r in loadout.champions))

    def open_skill_editor(self):
        from skilltree_v2.arena_editor import ArenaBuildEditor
        from skilltree_v2.arena_view import ArenaSkillView
        ranks = {}
        for enabled, group in ((self.arsenal_enabled, self.arsenal_ranks),
                (self.drone_enabled, self.drone_ranks), (self.bastion_enabled, self.bastion_ranks),
                (self.survival_enabled, self.survival_ranks), (self.commander_enabled, self.commander_ranks),
                (self.logistics_enabled, self.logistics_ranks)):
            if enabled:
                ranks.update(group)
        self.skill_view = ArenaSkillView(ArenaBuildEditor(ranks))
        self.skill_view.reduced = self.reduced_skill_effects

    def _apply_skill_editor(self):
        ranks = self.skill_view.editor.profile.ranks
        ranks = dict(ranks)
        for prefix, attr in (("A", "arsenal"), ("D", "drone"), ("B", "bastion"),
                             ("U", "survival"), ("K", "commander"), ("L", "logistics")):
            group = {k: v for k, v in ranks.items() if k.startswith(prefix)}
            setattr(self, attr + "_ranks", group)
            setattr(self, attr + "_enabled", bool(group))
        self._v2_arena_active = True
        self.reset()

    def _skill_preview(self, current, following, skill):
        editor = self.skill_view.editor
        base = dict(base_damage=float(pve.PLAYER_DATA.get("base_cannon_damage", 12.0)),
                    cannon_mult=float(pve.PLAYER_DATA.get("cannon_dmg_mult", 1.2)),
                    base_interval=float(pve.PLAYER_DATA.get("base_fire_rate", .8)) * pve.BAL_PLAYER_RATE)
        loadout = lambda ranks: self._resolved_arena_loadout(any(k.startswith("K") for k in ranks))
        before = editor.resolve(current, loadout(current), include=skill.id[0], **base)
        after = editor.resolve(following, loadout(following), include=skill.id[0], **base)
        from skilltree_v2.arena_editor import preview_values
        a = preview_values(skill.id, before, loadout(current))
        b = preview_values(skill.id, after, loadout(following))
        changed = [f"Testschiff · {k}: {v:.2f} → {b[k]:.2f}" for k, v in a.items()
                   if abs(v-b[k]) > 1e-8]
        if not changed:
            changed = ["Bedingte Wirkung beim beschriebenen Ereignis."]
        return changed

    def _budget_ok(self, tree, ranks):
        trees = {"arsenal": (self.arsenal_enabled, self.arsenal_ranks),
                 "drone": (self.drone_enabled, self.drone_ranks),
                 "bastion": (self.bastion_enabled, self.bastion_ranks),
                 "survival": (self.survival_enabled, self.survival_ranks),
                 "commander": (self.commander_enabled, self.commander_ranks),
                 "logistics": (self.logistics_enabled, self.logistics_ranks)}
        trees[tree] = (True, ranks)
        return sum(sum(self.arsenal_catalog.skills[k].costs[:v])
                   for enabled, build in trees.values() if enabled for k, v in build.items()) <= 90

    def set_bastion_build(self, ranks):
        try:
            validated = arsenal.validate_bastion_build(ranks)
        except ValueError:
            self.bastion_message = "Rang oder Voraussetzungen nicht erfüllt"
            return False
        if not self._budget_ok("bastion", validated):
            self.bastion_message = "Gesamtbudget von 90 SP überschritten"
            return False
        self.bastion_ranks = validated
        self.bastion_message = "Gültige Verteilung"
        return True

    def set_commander_build(self, ranks):
        try:
            validated = arsenal.validate_commander_build(ranks)
        except ValueError:
            self.commander_message = "Rang oder Voraussetzungen nicht erfüllt"
            return False
        if not self._budget_ok("commander", validated):
            self.commander_message = "Gesamtbudget von 90 SP überschritten"
            return False
        self.commander_ranks = validated
        self.commander_message = "Gültige Verteilung"
        return True

    def set_logistics_build(self, ranks):
        try:
            validated = validate_logistics_build(ranks)
        except ValueError:
            self.logistics_message = "Rang oder Voraussetzungen nicht erfüllt"
            return False
        if not self._budget_ok("logistics", validated):
            self.logistics_message = "Gesamtbudget von 90 SP überschritten"
            return False
        self.logistics_ranks = validated
        self.logistics_message = "Gültige Verteilung"
        return True

    def edit_logistics_rank(self, direction):
        ranks = dict(self.logistics_ranks)
        key = f"L{self.logistics_skill}"
        rank = ranks.get(key, 0) + direction
        if rank < 0:
            return False
        if rank:
            ranks[key] = rank
        else:
            ranks.pop(key, None)
        return self.set_logistics_build(ranks)

    def edit_commander_rank(self, direction):
        ranks = dict(self.commander_ranks)
        key = f"K{self.commander_skill}"
        rank = ranks.get(key, 0) + direction
        if rank < 0:
            return False
        if rank:
            ranks[key] = rank
        else:
            ranks.pop(key, None)
        return self.set_commander_build(ranks)

    def set_survival_build(self, ranks):
        try:
            validated = arsenal.validate_survival_build(ranks)
        except ValueError:
            self.survival_message = "Rang oder Voraussetzungen nicht erfüllt"
            return False
        if not self._budget_ok("survival", validated):
            self.survival_message = "Gesamtbudget von 90 SP überschritten"
            return False
        self.survival_ranks = validated
        self.survival_message = "Gültige Verteilung"
        return True

    def edit_survival_rank(self, direction):
        ranks = dict(self.survival_ranks)
        key = f"U{self.survival_skill}"
        rank = ranks.get(key, 0) + direction
        if rank < 0:
            return False
        if rank:
            ranks[key] = rank
        else:
            ranks.pop(key, None)
        return self.set_survival_build(ranks)

    def edit_bastion_rank(self, direction):
        ranks = dict(self.bastion_ranks)
        key = f"B{self.bastion_skill}"
        rank = ranks.get(key, 0) + direction
        if rank < 0:
            return False
        if rank: ranks[key] = rank
        else: ranks.pop(key, None)
        return self.set_bastion_build(ranks)

    def set_arsenal_build(self, ranks):
        # Validation is atomic. Invalid edits leave the previous legal build intact.
        try:
            validated = arsenal.validate_build(ranks)
        except ValueError:
            self.arsenal_message = "Rang oder Voraussetzungen nicht erfüllt"
            return False
        if not self._budget_ok("arsenal", validated):
            self.arsenal_message = "Gesamtbudget von 90 SP überschritten"
            return False
        self.arsenal_ranks = validated
        self.arsenal_message = "Gültige Verteilung"
        return True

    def edit_arsenal_rank(self, direction):
        ranks = dict(self.arsenal_ranks)
        key = "A" + str(self.arsenal_skill)
        rank = ranks.get(key, 0) + direction
        if rank < 0:
            return False
        if rank:
            ranks[key] = rank
        else:
            ranks.pop(key, None)
        return self.set_arsenal_build(ranks)

    def set_drone_build(self, ranks):
        try:
            validated = arsenal.validate_drone_build(ranks)
        except ValueError:
            self.drone_message = "Rang oder Voraussetzungen nicht erfüllt"
            return False
        if not self._budget_ok("drone", validated):
            self.drone_message = "Gesamtbudget von 90 SP überschritten"
            return False
        self.drone_ranks = validated
        self.drone_message = "Gültige Verteilung"
        return True

    def edit_drone_rank(self, direction):
        ranks = dict(self.drone_ranks)
        key = f"D{self.drone_skill}"
        rank = ranks.get(key, 0) + direction
        if rank < 0:
            return False
        if rank:
            ranks[key] = rank
        else:
            ranks.pop(key, None)
        return self.set_drone_build(ranks)

    def _effective_enemy_ids(self):
        return self.ids

    def reset(self):
        self.combat = self._build_combat()
        self.combat.enemies.clear()
        self.combat.projectiles.clear()
        self.combat.normal_deaths.clear()
        self.combat.normal_impacts.clear()
        self.combat.particles.clear()
        self.combat.damage_numbers.clear()
        self.combat.drones.clear()
        self.combat.spawn_queue = 0
        self.combat.spawn_timer = 0.0
        self.combat.stage_cleared = False
        self.combat.boss_ref = None
        self.elapsed = 0.0
        self.hit_count = 0
        self.projectile_count = 0
        self.attacks_count = 0
        self._prev_projectile_count = 0
        self.paused = True
        self.spawn()
        self._load_animation()

    def _set_enemy_stats(self, enemy):
        if self.dr_override is not None:
            enemy.dr = max(0.0, min(0.95, float(self.dr_override)))
        if self.selected_id == "lich_dragon":
            enemy.visual_type = "lich_dragon"
        if enemy.is_boss:
            target = pve.boss_target_fight_seconds(self.stage, self.campaign)
            boss_stage = self.stage if self.stage in (5, 10, 15) else \
                representative_encounter(self.selected_id)[1]
            raw, _, _ = pve.encounter_stats_for_stage(boss_stage, self.campaign, self.ng_plus)
            raw *= self.enemy_hp_scale
            live = self.combat.total_dps(enemy.dr)
            dynamic_floor = (live * target * HISTORICAL_BOSS_DPS_FLOOR_FACTOR
                             * rpg_config.ng_hp_mult(self.ng_plus)
                             * self.enemy_hp_scale)
            self.combat.arena_metrics["boss_regular_hp"] = raw
            self.combat.arena_metrics["boss_dynamic_floor"] = dynamic_floor
            enemy.hp = enemy.max_hp = (max(raw, dynamic_floor)
                                       if self.scaling == "dynamic" else raw)
        else:
            self.combat.arena_metrics["boss_regular_hp"] = 0.0
            self.combat.arena_metrics["boss_dynamic_floor"] = 0.0
        if enemy.is_boss:
            self.combat.arena_metrics["boss_spawn_hp"] = enemy.max_hp
            self.combat.arena_metrics["boss_dr"] = enemy.dr
            self.combat.arena_metrics["boss_theoretical_ttk"] = (
                enemy.max_hp / max(0.001, live))

    def spawn(self):
        self.combat = self.combat or self._build_combat()
        if self.combat.logistics_runtime:
            from skilltree_v2.logistics import LogisticsRuntime
            old = self.combat.logistics_runtime
            self.combat.logistics_runtime = LogisticsRuntime(old.stats, old.budget)
        if self.combat.commander_runtime:
            from skilltree_v2.commander import CommanderRuntime
            old = self.combat.commander_runtime
            self.combat.commander_runtime = CommanderRuntime(old.stats, assist=self.commander_assist)
            self.combat.dodge_timer = self.combat.dodge_cd = self.combat.emp_cd = 0.
            self.combat.dodge_elapsed = self.combat.dodge_offset_y = 0.
        if self.combat.survival_runtime:
            from skilltree_v2.survival import SurvivalRuntime
            self.combat.survival_runtime = SurvivalRuntime(self.combat.survival_runtime.stats)
            self.combat.repair_uses_left = 3
        if self.combat.bastion_runtime:
            from skilltree_v2.bastion import BastionRuntime
            self.combat.bastion_runtime = BastionRuntime(self.combat.bastion_runtime.stats)
            self.combat.shield_guard_timer = self.combat.shield_guard_cd = 0.
        self.combat.enemies.clear()
        self.combat.projectiles.clear()
        self.combat.normal_deaths.clear()
        self.combat.normal_impacts.clear()
        self.combat.particles.clear()
        self.combat.damage_numbers.clear()
        self.combat.boss_bombs.clear()
        self.combat.boss_spikes.clear()
        self.combat.area_impacts.clear()
        self.combat.boss_sequence_fx.clear()
        self.combat.boss_active_beams.clear()
        self.combat.boss_ref = None
        self.combat.stage_cleared = False
        self.combat.spawn_queue = 0
        self.combat.campaign_id = self.campaign
        self.combat.stage_id = self.stage
        self.combat.ng_plus = self.ng_plus
        count = max(1, min(30, int(self.enemy_count)))
        enemy_id = self.selected_id
        is_boss = self.selected_kind in ("boss", "phase")
        if is_boss:
            cfg = pve.boss_cfg_for(self.campaign, self.stage)
            if cfg is None:
                _, fallback_stage = representative_encounter(enemy_id)
                cfg = pve.boss_cfg_for(self.campaign, fallback_stage)
            if cfg is None:
                cfg = pve.BOSS_DATA.get(5)
            boss_stage = self.stage if self.stage in (5, 10, 15) else \
                representative_encounter(enemy_id)[1]
            raw, base_damage, reward = pve.encounter_stats_for_stage(boss_stage, self.campaign, self.ng_plus)
            cfg = dict(cfg or {})
            cfg["type"] = enemy_id
            configured_dr = self.dr_override if self.dr_override is not None else \
                self._boss_dr(enemy_id, cfg.get("dr", 0.0))
            for index in range(count):
                hp = raw
                live = self.combat.total_dps(configured_dr)
                floor = (live * pve.boss_target_fight_seconds(
                    self.stage, self.campaign) * HISTORICAL_BOSS_DPS_FLOOR_FACTOR
                         * rpg_config.ng_hp_mult(self.ng_plus))
                if self.scaling == "dynamic":
                    hp = max(hp, floor)
                hp *= self.enemy_hp_scale
                enemy = pve.Enemy(
                    name=display_name(enemy_id), hp=hp, max_hp=hp,
                    damage=max(1, int(round(base_damage * self.enemy_damage_scale))),
                    speed=float(cfg.get("speed", 28.0)),
                    reward=reward,
                    enemy_type=cfg["type"], x=640.0 + index * 65.0,
                    y=270.0 + ((index % 3) - 1) * 44.0, is_boss=True,
                    dr=float(configured_dr), boss_cd=0.25,
                    boss_col=tuple(cfg.get("col", (180, 110, 255))))
                enemy.boss_attack_phase = "rest"
                enemy.boss_attack_timer = 0.35
                enemy.visual_type = "lich_dragon" if enemy_id == "lich_dragon" else enemy_id
                enemy.phase_visual = ""
                enemy.base_y = enemy.y
                enemy.move_phase = 0.0
                enemy.atk_cd = 1.0
                if enemy.enemy_type == "spire_walker":
                    pve.configure_spire_generators(enemy)
                    enemy.spire_attack_cooldown = pve.SPIRE_WALKER_COMBAT[
                        "first_weapon_delay"]
                self.combat.enemies.append(enemy)
                if index == 0:
                    self.combat.boss_ref = enemy
        else:
            data = pve.ENEMY_DATA.get(enemy_id, {})
            stage = max(1, int(self.stage))
            hp = ((float(data.get("Base_HP", 20))
                   + stage * float(data.get("HP_Add_Per_Stage", 10)))
                  * float(data.get("HP_Mult_Per_Stage", 1.05)) ** stage
                  * pve.BAL_ENEMY_HP * pve.stage_late_hp_factor(stage)
                  * pve.campaign_hp_mult(self.campaign)
                  * rpg_config.ng_hp_mult(self.ng_plus)
                  * self.enemy_hp_scale)
            damage = ((float(data.get("Base_Damage", 5))
                       + stage * float(data.get("Damage_Add_Per_Stage", 2)))
                      * pve.BAL_ENEMY_DMG * pve.stage_late_dmg_factor(stage)
                      * pve.campaign_dmg_mult(self.campaign)
                      * rpg_config.ng_dmg_mult(self.ng_plus)
                      * self.enemy_damage_scale)
            speed = float(data.get("Base_Speed", 50)) + stage * float(
                data.get("Speed_Add_Per_Stage", 0))
            reward = int((float(data.get("Base_Reward", 10)) + stage * 2)
                         * float(data.get("Idle_Reward_Mult", 1.0)))
            reward = round(reward * pve.campaign_reward_mult(self.campaign))
            if self.ng_plus:
                reward = round(reward * rpg_config.ng_reward_mult(self.ng_plus))
            for index in range(count):
                enemy = pve.Enemy(
                    name=display_name(enemy_id), hp=max(1.0, hp),
                    max_hp=max(1.0, hp), damage=max(1, int(damage)),
                    speed=speed, reward=reward, enemy_type=enemy_id,
                    x=750.0 + index * 48.0,
                    y=200.0 + (index % 4) * 58.0)
                enemy.base_y = enemy.y
                self.combat.enemies.append(enemy)
        self.combat.spawn_queue = 0
        self.combat.stage_cleared = False
        self.combat.player_hp = min(self.combat.max_player_hp,
                                    self.combat.player_hp)
        self.elapsed = 0.0
        self.hit_count = 0
        self.projectile_count = 0
        self.attacks_count = 0
        self._prev_projectile_count = 0
        self.combat.arena_metrics.clear()
        if self.combat.boss_ref:
            self._set_enemy_stats(self.combat.boss_ref)

    @staticmethod
    def _boss_dr(enemy_id, fallback):
        for campaign, planet in sorted(campaign_system.PLANETS.items()):
            for stage, boss in planet.get("bosses", {}).items():
                if boss == enemy_id:
                    cfg = pve.boss_cfg_for(campaign, stage)
                    if cfg and cfg.get("type") == enemy_id:
                        return float(cfg.get("dr", fallback))
        return float(fallback)

    def reset_cooldowns(self):
        combat = self.combat
        combat.overdrive_cd = combat.shield_guard_cd = 0.0
        combat.emp_cd = combat.dodge_cd = 0.0
        combat.champ_cd = [0.0] * len(combat.champ_skills)
        for enemy in combat.enemies:
            enemy.boss_cd = enemy.atk_cd = enemy.attack_cooldown = 0.0
            enemy.boss_attack_timer = 0.0

    def trigger_enemy_attack(self):
        enemy = self.combat.boss_ref or (self.combat.enemies[0]
                                         if self.combat.enemies else None)
        if enemy is None:
            return False
        if pve.phase_locked(enemy):
            return False
        if enemy.enemy_type == "spire_walker":
            if enemy.spire_state != "rest" or not pve.spire_generator_count(enemy):
                return False
            enemy.boss_sequence_key = ""
            enemy.boss_sequence_cursor = self.boss_attack_index
            enemy.boss_sequence_wait = 0.
            enemy.spire_forced_sequence = True
            return True
        if pve.authored_bosses.owns_sequences(enemy):
            actions = pve.authored_bosses.sequences_for(enemy)
            if actions:
                enemy.boss_sequence_key = ""
                enemy.boss_sequence_cursor = self.boss_attack_index % len(actions)
                enemy.boss_sequence_wait = 0.0
                return True
        if enemy.enemy_type == "colossal_armadillo":
            if enemy.armadillo_state in ("approach", "guarded"):
                enemy.armadillo_state = "guarded"
                enemy.armadillo_timer = 0.0
            else:
                return False
        elif enemy.enemy_type == "dragon":
            enemy.breath_phase = 0
            enemy.boss_cd = 0.0
        elif enemy.is_boss and pve.BOSS_ATTACKS.get(enemy.enemy_type):
            attacks = pve.BOSS_ATTACKS[enemy.enemy_type]
            enemy.boss_attack_index = (self.boss_attack_index - 1) % len(attacks)
            enemy.boss_attack_key = "forced"
            enemy.boss_attack_phase = "rest"
            enemy.boss_attack_timer = 0.0
        elif enemy.is_boss:
            enemy.boss_cd = 0.0
        else:
            enemy.attack_cooldown = 0.0
            enemy.anim_attack_t = 0.0
        return True

    def start_interruptible_test_attack(self):
        return self._start_emp_test_attack(True)

    def start_uninterruptible_test_attack(self):
        return self._start_emp_test_attack(False)

    def _start_emp_test_attack(self, interruptible):
        enemy = self.combat.boss_ref
        if enemy is None:
            return False
        enemy.active_attack = pve.InterruptibleAttack(
            "arena_test_charge", interruptible=bool(interruptible), windup=1.2,
            window_start=.25, window_end=.85, release_at=1.0,
            recovery=1.1, damage=24.0)
        enemy.active_attack.start()
        self.attacks_count += 1
        self.combat.record_arena_attack()
        return True

    def add_test_module(self):
        enemy = self.combat.boss_ref
        if enemy is None:
            return False
        enemy.boss_modules = [m for m in enemy.boss_modules
                              if m.component_id != "arena_test_generator"]
        enemy.boss_modules.append(pve.BossModule(
            component_id="arena_test_generator", boss_id=enemy.enemy_type,
            offset_x=20.0, offset_y=-24.0, radius=18.0,
            hp=120.0, max_hp=120.0, dr=.1,
            destroy_behavior="disable_shield"))
        return True

    def damage_spire_generator(self, component_id):
        enemy = self.combat.boss_ref
        module = next((m for m in getattr(enemy, "boss_modules", [])
                       if m.component_id == component_id), None) if enemy else None
        if module is None or module.destroyed:
            return False
        raw_to_destroy = module.hp / max(.05, 1.0 - enemy.dr) + 1.0
        self.combat._apply_enemy_damage(enemy, raw_to_destroy, "arena", module=module)
        return True

    def select_spire_target(self, component_id=None):
        enemy = self.combat.boss_ref
        if enemy is None or enemy.enemy_type != "spire_walker":
            return False
        if component_id is None:
            return self.combat.set_manual_target(enemy)
        module = next((m for m in enemy.boss_modules
                       if m.component_id == component_id), None)
        return bool(module and self.combat.set_manual_module(enemy, module))

    def cycle_test_defense(self):
        enemy = self.combat.boss_ref
        if enemy is None:
            return False
        state = enemy.defense_state or pve.BossDefenseState()
        modes = ("open", "closed", "shield", "vulnerable", "invulnerable", "regen")
        current = getattr(enemy, "arena_defense_mode", "open")
        mode = modes[(modes.index(current) + 1) % len(modes)]
        enemy.arena_defense_mode = mode
        state.armor_state = "closed" if mode == "closed" else "open"
        state.closed_armor_dr = .45
        state.shield_active = mode == "shield"
        state.shield_dr = .55
        state.shield_duration = 5.0 if mode == "shield" else 0.0
        state.vulnerable = mode == "vulnerable"
        state.vulnerability_multiplier = 1.5
        state.vulnerability_duration = 5.0 if mode == "vulnerable" else 0.0
        state.invulnerable = mode == "invulnerable"
        state.invulnerable_duration = 5.0 if mode == "invulnerable" else 0.0
        state.regeneration_per_second = 15.0 if mode == "regen" else 0.0
        enemy.defense_state = state
        return True

    def trigger_boss_extra(self, kind):
        enemy = self.combat.boss_ref
        if (enemy is None or pve.authored_bosses.owns_sequences(enemy)
                or enemy.enemy_type == "spire_walker" or pve.phase_locked(enemy)):
            return False
        enemy.atk_kind = int(kind)
        enemy.atk_cd = 0.0
        enemy.atk_t = (pve.BOMB_TELEGRAPH_S if kind == 2
                       else pve.SPIKE_TELEGRAPH_S)
        cx, cy = 100.0, 270.0
        if kind == 2:
            self.combat._bombs_target(enemy, cx, cy)
        elif kind == 3:
            self.combat._spikes_target(enemy, cx, cy)
        self.attacks_count += 1
        self.combat.record_arena_attack()
        return True

    def force_phase_two(self):
        enemy = self.combat.boss_ref
        if (not enemy or not pve.phase_config(enemy) or enemy.boss_phase != 1
                or pve.phase_locked(enemy)):
            return False
        self.combat._apply_enemy_damage(enemy, enemy.max_hp * 1000, "arena")
        return enemy.boss_phase_state == "transforming"

    def select_attack(self, delta):
        enemy = self.combat.boss_ref
        attacks = self._attack_choices(enemy)
        self.boss_attack_index = (self.boss_attack_index + delta) % max(1, len(attacks))

    @staticmethod
    def _attack_choices(enemy):
        if not enemy:
            return ()
        if pve.authored_bosses.owns_sequences(enemy) or enemy.enemy_type == "spire_walker":
            return tuple({"name": a.key} for a in pve.authored_bosses.sequences_for(enemy))
        return pve.BOSS_ATTACKS.get(enemy.enemy_type, ())

    def fire_champion_skill(self, index=0):
        return self.combat.activate_champ_skill(index)

    def _load_animation(self):
        loader = getattr(self.game, "_test_arena_load_animation", None)
        if loader:
            frames, source, fps = loader(self.selected_id, self.animation_state)
        else:
            frames, source, fps = [], "Lader nicht verfügbar", 12.0
        self.animation_frames = list(frames or [])
        self.animation_source = source or "Nicht integriert"
        self.animation_fps = max(1.0, float(fps or 12.0))
        self.animation_index = min(self.animation_index,
                                   max(0, len(self.animation_frames) - 1))

    def set_enemy(self, delta):
        if not self.ids:
            return
        current = (self.selected_kind, self.selected_id)
        selected = self.ids[(self.ids.index(current) + delta) % len(self.ids)]
        self.selected_kind, self.selected_id = selected
        self.campaign, self.stage = representative_encounter(self.selected_id)
        self.reset()

    def adjust(self, bid):
        if self.skill_view:
            if bid.startswith("v2_"):
                result = self.skill_view.action(bid[3:])
                if result == "back":
                    self.skill_view = None
                elif result in ("apply", "reset"):
                    self._apply_skill_editor()
                elif result == "effects":
                    self.reduced_skill_effects = self.skill_view.reduced
                    self.combat.v2_reduced_effects = self.reduced_skill_effects
            return
        if bid == "skilltree_open":
            self.open_skill_editor()
            return
        if bid.startswith("enemy_"):
            self.set_enemy(-1 if bid.endswith("prev") else 1)
            return
        if bid.startswith("anim_state_"):
            self.animation_state = self.STATES[(self.STATES.index(self.animation_state)
                                      + (-1 if bid.endswith("prev") else 1)) % len(self.STATES)]
            self.animation_index = 0
            self._load_animation()
            return
        if bid.startswith("anim_frame_"):
            if self.animation_frames:
                self.animation_index = (self.animation_index
                    + (-1 if bid.endswith("prev") else 1)) % len(self.animation_frames)
            return
        if bid.startswith("tab_"):
            self.tab = self.TABS[int(bid[4:])]
            self.scroll = 0
            return
        if bid.startswith("param_"):
            self.param_index = int(bid[6:]) % len(self.PARAMS)
            return
        if bid in ("campaign_minus", "campaign_plus"):
            self.campaign = max(1, min(rpg_config.CAMPAIGN_COUNT,
                                       self.campaign + (-1 if bid.endswith("minus") else 1)))
            self.reset(); return
        if bid in ("stage_minus", "stage_plus"):
            if self.selected_kind in ("boss", "phase"):
                stages = (5, 10, 15)
                index = stages.index(self.stage) if self.stage in stages else 0
                self.stage = stages[(index + (-1 if bid.endswith("minus") else 1)) % 3]
            else:
                self.stage = max(1, min(15, self.stage + (-1 if bid.endswith("minus") else 1)))
            self.reset(); return
        if bid in ("ng_minus", "ng_plus"):
            self.ng_plus = max(0, min(99, self.ng_plus + (-1 if bid.endswith("minus") else 1)))
            self.reset(); return
        if bid == "arsenal_toggle":
            if not self.arsenal_enabled and not self._budget_ok("arsenal", self.arsenal_ranks):
                self.arsenal_message = "Gesamtbudget von 90 SP überschritten"; return
            self.arsenal_enabled = not self.arsenal_enabled
            self.reset(); return
        if bid == "drone_toggle":
            if not self.drone_enabled and not self._budget_ok("drone", self.drone_ranks):
                self.drone_message = "Gesamtbudget von 90 SP überschritten"; return
            self.drone_enabled = not self.drone_enabled
            self.reset(); return
        if bid == "bastion_toggle":
            if not self.bastion_enabled and not self._budget_ok("bastion", self.bastion_ranks):
                self.bastion_message = "Gesamtbudget von 90 SP überschritten"; return
            self.bastion_enabled = not self.bastion_enabled
            self.reset(); return
        if bid == "survival_toggle":
            if not self.survival_enabled and not self._budget_ok("survival", self.survival_ranks):
                self.survival_message = "Gesamtbudget von 90 SP überschritten"; return
            self.survival_enabled = not self.survival_enabled
            self.reset(); return
        if bid == "commander_toggle":
            if not self.commander_enabled and not self._budget_ok("commander", self.commander_ranks):
                self.commander_message = "Gesamtbudget von 90 SP überschritten"; return
            self.commander_enabled = not self.commander_enabled
            self.reset(); return
        if bid == "logistics_toggle":
            if not self.logistics_enabled and not self._budget_ok("logistics", self.logistics_ranks):
                self.logistics_message = "Gesamtbudget von 90 SP überschritten"; return
            self.logistics_enabled = not self.logistics_enabled
            self.reset(); return
        if bid.startswith("logistics_preset_"):
            options = tuple(LOGISTICS_PRESETS)
            index = (self.logistics_preset + (-1 if bid.endswith("minus") else 1)) % len(options)
            if self.set_logistics_build(LOGISTICS_PRESETS[options[index]]):
                self.logistics_preset = index
                self.reset()
            return
        if bid.startswith("logistics_skill_"):
            self.logistics_skill = (self.logistics_skill - 1 + (-1 if bid.endswith("minus") else 1)) % 10 + 1
            return
        if bid.startswith("logistics_rank_"):
            if self.edit_logistics_rank(-1 if bid.endswith("minus") else 1):
                self.logistics_preset = -1
                self.reset()
            return
        if bid == "logistics_auto":
            self.logistics_auto = not self.logistics_auto
            self.combat.logistics_auto = self.logistics_auto
            return
        if bid == "logistics_spend":
            self.combat.activate_logistics()
            return
        if bid == "logistics_test_charge":
            l = self.combat.logistics_runtime
            if l and l.stats.capacity:
                l.charges = (l.charges + 1) % (l.stats.capacity + 1)
            return
        if bid == "logistics_price_module":
            self.logistics_price_index = (self.logistics_price_index + 1) % len(self.LOGISTICS_MODULES)
            return
        if bid == "logistics_price_level":
            self.logistics_price_level = self.logistics_price_level % 14 + 1
            return
        if bid.startswith("commander_preset_"):
            options = tuple(arsenal.COMMANDER_PRESETS)
            index = (self.commander_preset + (-1 if bid.endswith("minus") else 1)) % len(options)
            if self.set_commander_build(arsenal.COMMANDER_PRESETS[options[index]]):
                self.commander_preset = index
                self.reset()
            return
        if bid.startswith("commander_skill_"):
            self.commander_skill = (self.commander_skill - 1 + (-1 if bid.endswith("minus") else 1)) % 10 + 1
            return
        if bid.startswith("commander_rank_"):
            if self.edit_commander_rank(-1 if bid.endswith("minus") else 1):
                self.commander_preset = -1
                self.reset()
            return
        if bid == "commander_assist":
            self.commander_assist = not self.commander_assist
            if self.combat.commander_runtime:
                self.combat.commander_runtime.assist = self.commander_assist
            return
        if bid == "commander_champions":
            options = ('current', 'none', *(h['key'] for h in rpg_config.HEROES), 'all')
            self.commander_champions = options[(options.index(self.commander_champions)+1) % len(options)]
            self.reset(); return
        if bid == "commander_lab":
            self.commander_lab = (self.commander_lab + 1) % 4
            self.reset(); return
        if bid == "commander_action":
            self.commander_action = "emp" if self.commander_action == "dodge" else "dodge"
            return
        if bid == "commander_tactic":
            if self.commander_action == "emp": self.combat.activate_emp()
            else: self.combat.activate_dodge(-1 if self.combat._last_combat_center and
                                               self.combat._last_combat_center[1] > 420 else 1)
            return
        if bid == "commander_shield":
            self.combat.activate_shield_guard(); return
        if bid == "commander_scan":
            self.combat.activate_room_scan(); return
        if bid.startswith("survival_preset_"):
            options = tuple(arsenal.SURVIVAL_PRESETS)
            index = (self.survival_preset + (-1 if bid.endswith("minus") else 1)) % len(options)
            if self.set_survival_build(arsenal.SURVIVAL_PRESETS[options[index]]):
                self.survival_preset = index
                self.reset()
            return
        if bid.startswith("survival_skill_"):
            self.survival_skill = (self.survival_skill - 1 + (-1 if bid.endswith("minus") else 1)) % 10 + 1
            return
        if bid.startswith("survival_rank_"):
            if self.edit_survival_rank(-1 if bid.endswith("minus") else 1):
                self.survival_preset = -1
                self.reset()
            return
        if bid == "survival_hp":
            self.survival_hp_index = (self.survival_hp_index + 1) % 3
            self.combat.player_hp = self.combat.max_player_hp * (1., .60, .20)[self.survival_hp_index]
            return
        if bid == "survival_cells":
            self.combat.repair_uses_left = 0 if self.combat.repair_uses_left else 3
            return
        if bid.startswith("bastion_preset_"):
            options = tuple(arsenal.BASTION_PRESETS)
            index = (self.bastion_preset + (-1 if bid.endswith("minus") else 1)) % len(options)
            if self.set_bastion_build(arsenal.BASTION_PRESETS[options[index]]):
                self.bastion_preset = index
                self.reset()
            return
        if bid.startswith("bastion_skill_"):
            self.bastion_skill = (self.bastion_skill - 1 + (-1 if bid.endswith("minus") else 1)) % 10 + 1
            return
        if bid.startswith("bastion_rank_"):
            if self.edit_bastion_rank(-1 if bid.endswith("minus") else 1):
                self.bastion_preset = -1
                self.reset()
            return
        if bid == "bastion_discharge":
            self.combat.activate_bastion_discharge(); return
        if bid.startswith("drone_preset_"):
            options = tuple(arsenal.DRONE_PRESETS)
            step = -1 if bid.endswith("minus") else 1
            index = (self.drone_preset + step) % len(options)
            if self.set_drone_build(arsenal.DRONE_PRESETS[options[index]]):
                self.drone_preset = index
                self.reset()
            return
        if bid.startswith("drone_skill_"):
            step = -1 if bid.endswith("minus") else 1
            self.drone_skill = (self.drone_skill - 1 + step) % 10 + 1
            return
        if bid.startswith("drone_rank_"):
            if self.edit_drone_rank(-1 if bid.endswith("minus") else 1):
                self.drone_preset = -1
                self.reset()
            return
        if bid == "drone_formation":
            self.combat.toggle_fleet_formation()
            return
        if bid.startswith("arsenal_preset_"):
            options = tuple(arsenal.PRESETS)
            step = -1 if bid.endswith("minus") else 1
            index = (self.arsenal_preset + step) % len(options)
            if self.set_arsenal_build(arsenal.PRESETS[options[index]]):
                self.arsenal_preset = index
                self.reset()
            return
        if bid.startswith("arsenal_skill_"):
            step = -1 if bid.endswith("minus") else 1
            self.arsenal_skill = (self.arsenal_skill - 1 + step) % 10 + 1
            return
        if bid.startswith("arsenal_rank_"):
            if self.edit_arsenal_rank(-1 if bid.endswith("minus") else 1):
                self.arsenal_preset = -1
                self.reset()
            return
        if bid == "arsenal_equipment":
            options = ("current", "early", "mid", "late")
            self.arsenal_equipment = options[(options.index(self.arsenal_equipment) + 1) % len(options)]
            self.reset(); return
        if bid == "profile":
            self.profile = "custom" if self.profile == "current" else "current"
            self.reset()
            return
        if bid == "scale":
            self.scaling = "fixed" if self.scaling == "dynamic" else "dynamic"
            self.spawn()
            return
        if bid == "start_pause":
            self.paused = not self.paused
            return
        if bid == "reset": self.reset(); return
        if bid == "spawn": self.spawn(); return
        if bid == "clear":
            self.combat.enemies.clear(); self.combat.projectiles.clear()
            self.combat.boss_bombs.clear(); self.combat.boss_spikes.clear()
            self.combat.boss_ref = None
            return
        if bid == "invulnerable":
            self.combat.invulnerable = not self.combat.invulnerable; return
        if bid == "autofire":
            self.combat.auto_fire_enabled = not self.combat.auto_fire_enabled; return
        if bid == "attacks":
            self.combat.enemy_attacks_enabled = not self.combat.enemy_attacks_enabled; return
        if bid == "movement":
            self.combat.enemy_movement_enabled = not self.combat.enemy_movement_enabled; return
        if bid == "heal_player":
            self.combat.player_hp = self.combat.max_player_hp; return
        if bid == "heal_enemy":
            for enemy in self.combat.enemies:
                if not pve.phase_locked(enemy):
                    enemy.hp = enemy.max_hp
            return
        if bid == "cooldowns": self.reset_cooldowns(); return
        if bid == "attack": self.trigger_enemy_attack(); return
        if bid == "spire_body_target": self.select_spire_target(); return
        if bid == "spire_gen_left": self.select_spire_target("spire_generator_left"); return
        if bid == "spire_gen_right": self.select_spire_target("spire_generator_right"); return
        if bid == "spire_destroy_left": self.damage_spire_generator("spire_generator_left"); return
        if bid == "spire_destroy_right": self.damage_spire_generator("spire_generator_right"); return
        if bid == "spire_emp_last":
            enemy = self.combat.boss_ref
            if enemy and enemy.spire_state == "rest":
                alive = [m for m in enemy.boss_modules
                         if m.component_id.startswith("spire_generator_")
                         and not m.destroyed]
                if len(alive) == 2:
                    raw = alive[0].hp / max(.05, 1.0 - enemy.dr) + 1.0
                    self.combat._apply_enemy_damage(
                        enemy, raw, "arena", module=alive[0])
                self.trigger_enemy_attack()
            if enemy and isinstance(enemy.active_attack, pve.InterruptibleAttack):
                enemy.active_attack.elapsed = pve.SPIRE_WALKER_COMBAT["emp_window_start"]
                target = next((m for m in enemy.boss_modules
                               if not m.destroyed and m.attackable), None)
                if target:
                    raw = target.hp / max(.05, 1.0 - enemy.dr) + 1.0
                    self.combat._apply_enemy_damage(enemy, raw, "arena", module=target)
            return
        if bid == "test_interruptible": self.start_interruptible_test_attack(); return
        if bid == "test_uninterruptible": self.start_uninterruptible_test_attack(); return
        if bid == "emp": self.combat.activate_emp(); return
        if bid == "dodge_up": self.combat.activate_dodge(-1); return
        if bid == "dodge_down": self.combat.activate_dodge(1); return
        if bid == "test_module": self.add_test_module(); return
        if bid == "defense_cycle": self.cycle_test_defense(); return
        if bid == "attack_prev": self.select_attack(-1); return
        if bid == "attack_next": self.select_attack(1); return
        if bid == "bombs": self.trigger_boss_extra(2); return
        if bid == "spikes": self.trigger_boss_extra(3); return
        if bid == "phase2": self.force_phase_two(); return
        if bid == "champion": self.fire_champion_skill(0); return
        if bid.startswith("champion_"):
            try: self.fire_champion_skill(int(bid.split("_")[1]))
            except (ValueError, IndexError): pass
            return
        if bid == "shield": self.combat.activate_shield_guard(); return
        if bid == "overdrive": self.combat.activate_overdrive(); return
        if bid == "scan":
            if self.combat.commander_runtime:
                self.combat.activate_room_scan()
                return
            import fortress_room_system
            self.combat.room_scan_charges = max(1, self.combat.room_scan_charges)
            self.combat.room_scan_charges -= 1
            self.combat.room_scan_timer = fortress_room_system.SCAN_SECONDS
            return
        if bid == "repair":
            if self.combat.survival_runtime:
                self.combat.activate_repair_cell()
                return
            import fortress_room_system
            missing = max(0.0, self.combat.max_player_hp - self.combat.player_hp)
            if missing > 0.5:
                self.combat.player_hp = min(
                    self.combat.max_player_hp,
                    self.combat.player_hp + self.combat.max_player_hp
                    * fortress_room_system.REPAIR_CELL_HULL_FRACTION)
                self.combat.repair_uses_left = max(
                    0, self.combat.repair_uses_left - 1)
            return
        if bid == "speed":
            self.speed = self.SPEEDS[(self.SPEEDS.index(self.speed) + 1) % len(self.SPEEDS)]
            return
        if bid == "anim_play": self.animation_playing = not self.animation_playing; return
        if bid == "anim_flip": self.animation_flip = not self.animation_flip; return
        if bid == "anim_speed":
            self.animation_speed = {0.25: 0.5, 0.5: 1.0, 1.0: 2.0,
                                    2.0: 0.25}[self.animation_speed]
            return
        if bid.startswith("debug_"):
            key = list(self.debug)[int(bid[6:])]
            self.debug[key] = not self.debug[key]
            return
        if bid.startswith("value_"):
            _, _, index, direction = bid.split("_")
            self._change_parameter(int(index), -1 if direction == "minus" else 1)

    def _change_parameter(self, index, direction):
        name = self.PARAMS[index]
        if name == "Gegnerzahl": self.enemy_count = max(1, min(30, self.enemy_count + direction))
        elif name == "Gegner-HP": self.enemy_hp_scale = max(.1, min(10.0, self.enemy_hp_scale + direction * .25))
        elif name == "Gegner-Schaden": self.enemy_damage_scale = max(.1, min(10.0, self.enemy_damage_scale + direction * .25))
        elif name == "Boss-DR":
            self.dr_override = max(0.0, min(.95, (self.dr_override if self.dr_override is not None else .2) + direction * .05))
        elif name == "Spieler-HP":
            base = self.player_hp_override or self.combat.max_player_hp
            self.player_hp_override = max(1.0, base + direction * 100.0)
        elif name == "Spieler-DPS": self.player_dps_override = max(0.0, min(10000.0, self.player_dps_override + direction * 25.0))
        elif name == "Projektile je Angriff": self.projectiles_override = max(1, min(3, self.projectiles_override + direction))
        elif name == "Feuerintervall": self.fire_interval_override = max(.05, min(5.0, self.fire_interval_override + direction * .05))
        elif name == "Drohnen": self.drone_count_override = max(0, min(6, self.drone_count_override + direction))
        self.reset()

    def update(self, dt, ship_center=(100.0, 270.0), cannon_positions=None):
        if self.animation_playing and self.animation_frames:
            self.animation_timer += dt * self.animation_speed
            frame_time = 1.0 / self.animation_fps
            while self.animation_timer >= frame_time:
                self.animation_timer -= frame_time
                self.animation_index += 1
                if self.animation_index >= len(self.animation_frames):
                    self.animation_index = 0
        if self.paused or self.skill_view:
            return
        sim_dt = max(0.0, min(float(dt), 0.1)) * self.speed
        self.elapsed += sim_dt
        before_ids = {id(projectile) for projectile in self.combat.projectiles}
        before_hits = self.combat.arena_metrics["projectile_hits"]
        before_attacks = self.combat.arena_metrics["attacks"]
        before_damage = self.combat.arena_metrics["damage_dealt"]
        phase_before = [(getattr(e, "boss_attack_phase", ""),
                         getattr(e, "boss_attack_waves_fired", 0),
                         getattr(e, "breath_phase", 0),
                         getattr(e, "atk_kind", 0),
                         getattr(e, "anim_attack_t", 0.0))
                        for e in self.combat.enemies]
        self.combat.collision_debug_enabled = bool(
            self.debug.get("Kollisionsverlauf", False))
        self.combat.update(sim_dt, ship_center, cannon_positions)
        new_projectiles = [p for p in self.combat.projectiles if id(p) not in before_ids]
        self.projectile_count += len(new_projectiles)
        self.hit_count += int(self.combat.arena_metrics["projectile_hits"] - before_hits)
        self.attacks_count += int(self.combat.arena_metrics["attacks"] - before_attacks)
        self.combat.arena_metrics["frame_damage_delta"] = max(
            0.0, self.combat.arena_metrics["damage_dealt"] - before_damage)
        if self.combat.stage_cleared and self.combat.arena_metrics["completion_time"] <= 0:
            self.combat.arena_metrics["completion_time"] = self.elapsed

    def _button(self, surface, key, rect, label, active=False, accent=(35, 185, 210)):
        rect = pygame.Rect(rect)
        self._buttons[key] = rect
        fill = (15, 35, 52) if not active else (30, 66, 78)
        pygame.draw.rect(surface, fill, rect, border_radius=6)
        pygame.draw.rect(surface, accent, rect, max(1, int(min(rect.w, rect.h) * .025)),
                         border_radius=6)
        size = max(10, min(17, int(rect.h * .40)))
        font = pygame.font.Font(None, size)
        img = font.render(str(label), True, (225, 238, 248))
        surface.blit(img, img.get_rect(center=rect.center))
        return rect

    def handle_click(self, button_id):
        if button_id == "exit":
            return "exit"
        self.adjust(button_id)
        return None

    def handle_scroll(self, amount):
        if self.skill_view:
            self.skill_view.scroll(amount)
            return
        self.scroll = max(0, self.scroll - int(amount))

    def ui_layout(self, width, height, scale=1.0):
        self._buttons = {}
        pad = max(6, int(10 * scale))
        header_h = max(30, int(42 * scale))
        panel_w = max(int(width * .36), min(int(width * .44), int(440 * scale)))
        panel = pygame.Rect(width - panel_w - pad, header_h + pad,
                            panel_w, height - header_h - 2 * pad)
        self.last_panel = panel
        world = pygame.Rect(pad, header_h + pad,
                            width - panel_w - 3 * pad, height - header_h - 2 * pad)
        if self.commander_enabled:
            world.height = max(40, world.height - max(82, int(88 * scale)))
        row_h = max(24, min(38, int((panel.h - 105) / 10)))
        btn_h = max(22, row_h - 3)
        x, y, gap = panel.x + pad, panel.y + pad, max(4, int(5 * scale))
        self._button(self.game._screen_surface, "exit",
                     (width - pad - int(86 * scale), pad, int(86 * scale), int(30 * scale)),
                     "ZURÜCK", accent=(255, 110, 130))
        self.last_panel = panel
        tabs_y = y
        tab_w = (panel.w - 2 * pad - 3 * gap) // 4
        for i, tab in enumerate(self.TABS):
            self._button(self.game._screen_surface, f"tab_{i}",
                         (x + i * (tab_w + gap), tabs_y, tab_w, btn_h), tab,
                         self.tab == tab)
        y += btn_h + gap
        return panel, world, (x, y, row_h, btn_h, gap)

    def draw(self, surface, game):
        if self.skill_view:
            game._screen_surface = surface
            self.last_panel = surface.get_rect()
            self._buttons = dict(self.skill_view.draw(surface, self._skill_preview))
            return self._buttons
        width, height = surface.get_size()
        scale = max(.7, min(width, height) / 540.0)
        surface.fill((4, 9, 18))
        title_font = pygame.font.Font(None, max(18, int(24 * scale)))
        title = title_font.render("TESTARENA" if width < 600 else "ENTWICKLER-TESTARENA",
                                  True, (205, 244, 255))
        surface.blit(title, (max(8, int(12 * scale)), max(5, int(9 * scale))))
        # Create screen rectangles through this method so hit-testing uses
        # the same geometry that is drawn.
        game._screen_surface = surface
        panel, world, metrics = self.ui_layout(width, height, scale)
        self._button(surface, "skilltree_open", (width//2-56, 4, 112, 28), "SKILLTREE V2")
        pygame.draw.rect(surface, (6, 14, 25), world, border_radius=8)
        pygame.draw.rect(surface, (28, 73, 100), world, 1, border_radius=8)
        if self.combat.enemies:
            renderer = getattr(game, "_test_arena_draw_world", None)
            if renderer:
                renderer(self.combat, world)
                if self.combat.logistics_runtime:
                    logistics_fx.draw_arena_status(surface, self.combat.logistics_runtime, world)
        else:
            self._label(surface, "Keine Gegner im Testfeld", world.center,
                        max(14, int(18 * scale)), centered=True)
        if self.commander_enabled:
            gap = max(3, int(4 * scale))
            h = max(27, int(29 * scale))
            w = (world.w - gap) // 2
            y = world.bottom + gap
            c = self.combat
            cd = c.emp_cd if self.commander_action == 'emp' else c.dodge_cd
            action = 'EMP' if self.commander_action == 'emp' else 'AUSWEICHEN'
            available = c.commander_runtime and c.commander_runtime.stats.rank(6 if self.commander_action == 'emp' else 3)
            for key, label, col, row, active in (
                ('commander_action', f'{action} ↔', 0, 0, False),
                ('commander_tactic', f'AUSLÖSEN {cd:.1f}s' if available else 'GESPERRT', 1, 0, available and cd <= 0),
                ('commander_shield', f'SCHILD {c.shield_guard_cd:.1f}s', 0, 1, c.shield_guard_cd <= 0),
                ('commander_scan', f'SCAN · {c.room_scan_charges}', 1, 1, c.room_scan_charges > 0)):
                self._button(surface, key, (world.x + col*(w+gap), y + row*(h+gap), w, h), label, active)
            k = c.commander_runtime
            if k:
                mark = f'{k.mark_left:.1f}s' if k.mark else f'CD {k.mark_ready:.1f}s' if k.stats.rank(1) else 'aus'
                champ = min(c.champ_cd, default=0.)
                pulse = next((fx for fx in reversed(k.effects) if fx[0] == 'champion'), None)
                if pulse:
                    badge = pygame.Rect(world.x, y + 2*(h+gap), world.w, max(14, int(18*scale)))
                    pygame.draw.rect(surface, (255,191,82), badge, 1, border_radius=4)
                    status = f'CH {pulse[2]} · {champ:.1f}s'
                else:
                    status = f'MARKE {mark} · CH {champ:.1f}s · {"AUTO" if k.assist else "MANUELL"}'
                self._label(surface, status, (world.x + 3, y + 2*(h+gap)),
                            max(10, int(14*scale)), color=(255,191,82) if pulse else (90,235,240))
        pygame.draw.rect(surface, (8, 17, 30), panel, border_radius=8)
        pygame.draw.rect(surface, (38, 95, 125), panel, 1, border_radius=8)
        x, y, row_h, btn_h, gap = metrics
        clip = surface.get_clip()
        surface.set_clip(panel)
        active = self.tab
        if active == "KAMPF":
            self._draw_combat(surface, panel, x, y, row_h, btn_h, gap, scale)
        elif active == "ANIMATION":
            self._draw_animation(surface, panel, x, y, row_h, btn_h, gap, scale)
        elif active == "DEBUG":
            self._draw_debug(surface, panel, x, y, row_h, btn_h, gap, scale)
        else:
            self._draw_metrics(surface, panel, x, y, row_h, btn_h, gap, scale)
        surface.set_clip(clip)
        return self._buttons

    @staticmethod
    def _label(surface, value, pos, size=13, centered=False, color=(210, 225, 238)):
        font = pygame.font.Font(None, size)
        img = font.render(str(value), True, color)
        surface.blit(img, img.get_rect(center=pos) if centered else pos)

    def _row(self, surface, x, y, width, row_h, label, value=""):
        self._label(surface, label, (x, y + 3), max(11, min(16, int(row_h * .48))))
        if value:
            self._label(surface, value, (x + width, y + 3),
                        max(10, min(15, int(row_h * .42))), color=(80, 225, 240))

    LOGISTICS_MODULES = ("kanonen", "antrieb", "schild", "huelle", "reaktor", "hangar", "radar", "reparatur")

    def _draw_combat(self, surface, panel, x, y, rh, bh, gap, scale):
        full = panel.w - 2 * (x - panel.x)
        controls = []
        def btn(key, label, active=False, width=None):
            nonlocal y
            w = width or full
            controls.append((key, label, active, w))
        btn("enemy_prev", "‹ GEGNER", width=full // 2 - gap // 2)
        btn("enemy_next", f"{self.selected_kind.upper()} · {display_name(self.selected_id)}  ›",
            width=full // 2 - gap // 2)
        btn("arsenal_toggle", "ARSENAL V2: " + self._on(self.arsenal_enabled), self.arsenal_enabled)
        btn("drone_toggle", "DROHNENKOMMANDO: " + self._on(self.drone_enabled), self.drone_enabled)
        btn("bastion_toggle", "BASTION: " + self._on(self.bastion_enabled), self.bastion_enabled)
        btn("survival_toggle", "ÜBERLEBEN: " + self._on(self.survival_enabled), self.survival_enabled)
        btn("commander_toggle", "KOMMANDANT: " + self._on(self.commander_enabled), self.commander_enabled)
        btn("logistics_toggle", "LOGISTIK: " + self._on(self.logistics_enabled), self.logistics_enabled)
        if self.logistics_enabled:
            half = full // 2 - gap // 2
            preset = tuple(LOGISTICS_PRESETS)[self.logistics_preset] if self.logistics_preset >= 0 else "Eigen"
            btn("logistics_preset_minus", "‹ LOGISTIK", width=half)
            btn("logistics_preset_plus", f"{preset} SP ›", width=half)
            k = self.logistics_skill
            btn("logistics_skill_minus", f"‹ L{k}", width=half)
            btn("logistics_skill_plus", f"L{k} R{self.logistics_ranks.get('L'+str(k), 0)} ›", width=half)
            btn("logistics_rank_minus", "− RANG", width=half)
            btn("logistics_rank_plus", "+ RANG", width=half)
            spent = sum(sum(self.arsenal_catalog.skills[key].costs[:v]) for key, v in self.logistics_ranks.items())
            btn("logistics_info", f"{self.arsenal_catalog.skills[f'L{k}'].name} · {spent}/36 SP")
            l = self.combat.logistics_runtime
            if l:
                btn("logistics_spend", f"VERWERTEN {l.charges}/{l.stats.capacity} · CD {max(0., l.spend_ready-l.clock):.1f}s")
                btn("logistics_test_charge", "TEST: SCHROTT FÜLLEN")
                btn("logistics_auto", "AUTO-VERWERTUNG: " + self._on(self.logistics_auto), self.logistics_auto)
                btn("logistics_price_module", f"PREIS · {self.LOGISTICS_MODULES[self.logistics_price_index].upper()}")
                btn("logistics_price_level", f"PREISSTUFE {self.logistics_price_level} ›")
                listed, final = LogisticsEconomy(l.stats).quote(
                    self.LOGISTICS_MODULES[self.logistics_price_index], self.logistics_price_level)
                btn("logistics_price_info", f"{listed} → {final} CR · +{int(self.combat.economy_metrics['kill_credits'])} CR")
                em = self.combat.economy_metrics
                btn("logistics_economy_info", f"BONUS +{int(em['kill_credits']-em['baseline_kill_credits'])} CR · {int(em['bonus_cores'])} KERNE")
                btn("logistics_idle_info", f"IDLE-RATE ×{l.stats.passive_rate():.3f} · LIMIT UNVERÄNDERT")
                if l.stats.rank(6):
                    gear = self._arsenal_loadout()
                    regen = rpg_config.repair_regeneration(gear.repair, pve.PLAYER_DATA.get("repair_per_level", 2.))
                    radar = .04 * max(0, gear.radar-1) * (1+.03*l.stats.rank(6))
                    btn("logistics_system_info", f"RADAR +{100*radar:.1f}% · REPARATUR +{l.stats.repair_bonus(regen):.2f}/s")
            if self.logistics_message:
                btn("logistics_status", self.logistics_message)
        if self.commander_enabled:
            preset = tuple(arsenal.COMMANDER_PRESETS)[self.commander_preset] if self.commander_preset >= 0 else "Eigen"
            half = full // 2 - gap // 2
            btn("commander_preset_minus", "‹ KOMMANDANT", width=half)
            btn("commander_preset_plus", f"{preset} SP ›", width=half)
            k = self.commander_skill
            btn("commander_skill_minus", f"‹ K{k}", width=half)
            btn("commander_skill_plus", f"K{k} R{self.commander_ranks.get('K'+str(k), 0)} ›", width=half)
            btn("commander_rank_minus", "− RANG", width=half)
            btn("commander_rank_plus", "+ RANG", width=half)
            spent = sum(sum(self.arsenal_catalog.skills[key].costs[:v]) for key, v in self.commander_ranks.items())
            btn("commander_info", f"{self.arsenal_catalog.skills[f'K{k}'].name} · {spent}/36 SP")
            btn("commander_champions", f"CHAMPIONS: {self.commander_champions}")
            btn("commander_lab", f"FORSCHUNGSLABOR: {self.commander_lab}")
            btn("commander_assist", "ASSISTENZ: " + self._on(self.commander_assist), self.commander_assist)
            if self.commander_message:
                btn("commander_status", self.commander_message)
        if self.survival_enabled:
            preset = tuple(arsenal.SURVIVAL_PRESETS)[self.survival_preset] if self.survival_preset >= 0 else "Eigen"
            btn("survival_preset_minus", "‹ ÜBERLEBEN", width=full // 2 - gap // 2)
            btn("survival_preset_plus", f"{preset} SP ›", width=full // 2 - gap // 2)
            skill = self.survival_skill
            btn("survival_skill_minus", f"‹ U{skill}", width=full // 2 - gap // 2)
            btn("survival_skill_plus", f"U{skill} R{self.survival_ranks.get('U'+str(skill), 0)} ›", width=full // 2 - gap // 2)
            btn("survival_rank_minus", "− RANG", width=full // 2 - gap // 2)
            btn("survival_rank_plus", "+ RANG", width=full // 2 - gap // 2)
            spent = sum(sum(self.arsenal_catalog.skills[k].costs[:v]) for k, v in self.survival_ranks.items())
            btn("survival_info", f"{self.arsenal_catalog.skills[f'U{skill}'].name} · {spent}/36 SP")
            btn("survival_hp", "TEST: HÜLLE 100 / 60 / 20 %")
            btn("survival_cells", f"TEST: ZELLEN {self.combat.repair_uses_left}")
            if not (self.arsenal_enabled or self.drone_enabled or self.bastion_enabled):
                btn("arsenal_equipment", f"AUSRÜSTUNG: {self.arsenal_equipment}")
            if self.survival_message:
                btn("survival_status", self.survival_message)
        if self.bastion_enabled:
            preset = tuple(arsenal.BASTION_PRESETS)[self.bastion_preset] if self.bastion_preset >= 0 else "Eigen"
            btn("bastion_preset_minus", "‹ BASTION-VORLAGE", width=full // 2 - gap // 2)
            btn("bastion_preset_plus", f"{preset} SP ›", width=full // 2 - gap // 2)
            skill = self.bastion_skill
            btn("bastion_skill_minus", f"‹ B{skill}", width=full // 2 - gap // 2)
            btn("bastion_skill_plus", f"B{skill} R{self.bastion_ranks.get('B'+str(skill), 0)} ›", width=full // 2 - gap // 2)
            btn("bastion_rank_minus", "− RANG", width=full // 2 - gap // 2)
            btn("bastion_rank_plus", "+ RANG", width=full // 2 - gap // 2)
            spent = sum(sum(self.arsenal_catalog.skills[k].costs[:v]) for k, v in self.bastion_ranks.items())
            btn("bastion_info", f"{self.arsenal_catalog.skills[f'B{skill}'].name} · {spent}/36 SP")
            bastion = getattr(self.combat, "bastion_runtime", None)
            if bastion:
                btn("bastion_discharge", f"ENTLADEN · {bastion.energy:.2f}/{bastion.stats.capacity:.1f} s · CD {bastion.discharge_cd:.1f}s")
            if self.bastion_message:
                btn("bastion_status", self.bastion_message)
            if not self.arsenal_enabled and not self.drone_enabled:
                btn("arsenal_equipment", f"AUSRÜSTUNG: {self.arsenal_equipment}")
        if self.drone_enabled:
            preset = tuple(arsenal.DRONE_PRESETS)[self.drone_preset] if self.drone_preset >= 0 else "Eigen"
            btn("drone_preset_minus", "‹ DROHNEN-VORLAGE", width=full // 2 - gap // 2)
            btn("drone_preset_plus", f"{preset} SP ›", width=full // 2 - gap // 2)
            skill = self.drone_skill
            btn("drone_skill_minus", f"‹ D{skill}", width=full // 2 - gap // 2)
            btn("drone_skill_plus", f"D{skill} R{self.drone_ranks.get('D'+str(skill), 0)} ›", width=full // 2 - gap // 2)
            btn("drone_rank_minus", "− RANG", width=full // 2 - gap // 2)
            btn("drone_rank_plus", "+ RANG", width=full // 2 - gap // 2)
            definition = self.arsenal_catalog.skills[f"D{skill}"]
            spent = sum(sum(self.arsenal_catalog.skills[k].costs[:v]) for k, v in self.drone_ranks.items())
            btn("drone_info", f"{definition.name} · {spent}/36 SP")
            fleet = getattr(self.combat, "drone_runtime", None)
            if fleet:
                btn("drone_formation", f"FORMATION: {'KEIL' if fleet.formation == 'wedge' else 'FÄCHER'} · "
                    f"{max(0., fleet.formation_ready-fleet.clock):.1f}s", fleet.formation == "wedge")
            if self.drone_message:
                btn("drone_info_status", self.drone_message)
            if not self.arsenal_enabled:
                btn("arsenal_equipment", f"AUSRÜSTUNG: {self.arsenal_equipment}")
        if self.arsenal_enabled:
            preset = tuple(arsenal.PRESETS)[self.arsenal_preset] if self.arsenal_preset >= 0 else "Eigen"
            btn("arsenal_preset_minus", "‹ VORLAGE", width=full // 2 - gap // 2)
            btn("arsenal_preset_plus", f"{preset} SP ›", width=full // 2 - gap // 2)
            btn("arsenal_equipment", f"AUSRÜSTUNG: {self.arsenal_equipment}")
            skill = self.arsenal_skill
            btn("arsenal_skill_minus", f"‹ A{skill}", width=full // 2 - gap // 2)
            btn("arsenal_skill_plus", f"A{skill} R{self.arsenal_ranks.get('A'+str(skill), 0)} ›", width=full // 2 - gap // 2)
            btn("arsenal_rank_minus", "− RANG", width=full // 2 - gap // 2)
            btn("arsenal_rank_plus", "+ RANG", width=full // 2 - gap // 2)
            definition = self.arsenal_catalog.skills["A" + str(skill)]
            spent = sum(sum(self.arsenal_catalog.skills[k].costs[:v])
                        for k, v in self.arsenal_ranks.items())
            btn("arsenal_info", f"{definition.name} · {spent}/36 SP")
            if self.arsenal_message:
                btn("arsenal_info_status", self.arsenal_message)
        btn("profile", "BUILD: AKTUELL" if self.profile == "current" else "BUILD: BENUTZERDEFINIERT", self.profile == "custom")
        btn("scale", f"BOSS-HP: {'HISTORISCH DYN.' if self.scaling == 'dynamic' else 'FEST'}", self.scaling == "dynamic")
        btn("campaign_minus", f"KAMPAGNE {self.campaign}  ‹", width=full)
        btn("campaign_plus", "KAMPAGNE WEITER ›", width=full)
        btn("stage_minus", f"STUFE {self.stage}  −", width=full // 2 - gap // 2)
        btn("stage_plus", f"STUFE {self.stage}  +", width=full // 2 - gap // 2)
        btn("ng_minus", f"NG+ {self.ng_plus}  −", width=full // 2 - gap // 2)
        btn("ng_plus", f"NG+ {self.ng_plus}  +", width=full // 2 - gap // 2)
        for i, name in enumerate(self.PARAMS):
            marker = "› " if i == self.param_index else "  "
            val = self._param_value(name)
            btn(f"param_{i}", f"{marker}{name}: {val}")
        btn(f"value_{self.param_index}_minus", "− WERT", width=full // 2 - gap // 2)
        btn(f"value_{self.param_index}_plus", "+ WERT", width=full // 2 - gap // 2)
        btn("start_pause", "FORTSETZEN" if self.paused else "PAUSE", not self.paused)
        btn("reset", "KAMPF ZURÜCKSETZEN")
        btn("spawn", "GEGNER NEU ERSCHEINEN")
        btn("clear", "GEGNER SOFORT ENTFERNEN")
        btn("invulnerable", "UNVERWUNDBAR: " + self._on(self.combat.invulnerable), self.combat.invulnerable)
        btn("autofire", "SPIELERFEUER: " + self._on(self.combat.auto_fire_enabled), self.combat.auto_fire_enabled)
        btn("attacks", "GEGNERANGRIFFE: " + self._on(self.combat.enemy_attacks_enabled), self.combat.enemy_attacks_enabled)
        btn("movement", "GEGNERBEWEGUNG: " + self._on(self.combat.enemy_movement_enabled), self.combat.enemy_movement_enabled)
        btn("speed", f"KAMPFTEMPO: {self.speed:g}×")
        btn("heal_player", "SPIELER-HP WIEDERHERSTELLEN")
        btn("heal_enemy", "GEGNER-HP WIEDERHERSTELLEN")
        btn("cooldowns", "COOLDOWNS ZURÜCKSETZEN")
        btn("attack", "NÄCHSTEN ANGRIFF AUSLÖSEN")
        enemy = self.combat.boss_ref
        if enemy and enemy.enemy_type == "spire_walker":
            btn("spire_body_target", "ZIEL: HAUPTKÖRPER")
            btn("spire_gen_left", "ZIEL: GENERATOR LINKS",
                bool(self.combat.manual_module and self.combat.manual_module.component_id
                     == "spire_generator_left"))
            btn("spire_gen_right", "ZIEL: GENERATOR RECHTS",
                bool(self.combat.manual_module and self.combat.manual_module.component_id
                     == "spire_generator_right"))
            btn("spire_destroy_left", "GENERATOR LINKS ZERSTÖREN")
            btn("spire_destroy_right", "GENERATOR RECHTS ZERSTÖREN")
            btn("spire_emp_last", "LADEPHASE + LETZTEN GENERATOR ZERSTÖREN")
        btn("test_interruptible", "TEST: UNTERBRECHBAREN ANGRIFF STARTEN")
        btn("test_uninterruptible", "TEST: NICHT UNTERBRECHBAREN ANGRIFF STARTEN")
        btn("emp", f"EMP-IMPULS · {self.combat.emp_cd:.1f}s")
        btn("dodge_up", f"AUSWEICHEN NACH OBEN · {self.combat.dodge_cd:.1f}s")
        btn("dodge_down", "AUSWEICHEN NACH UNTEN")
        btn("test_module", "TEST-BOSSMODUL ERZEUGEN")
        btn("defense_cycle", "VERTEIDIGUNG: " + getattr(
            self.combat.boss_ref, "arena_defense_mode", "offen"))
        enemy = self.combat.boss_ref
        boss_attacks = self._attack_choices(enemy)
        if boss_attacks:
            self.boss_attack_index %= len(boss_attacks)
            btn("attack_prev", "‹ " + boss_attacks[(self.boss_attack_index - 1) % len(boss_attacks)]["name"],
                width=full // 2 - gap // 2)
            btn("attack_next", boss_attacks[self.boss_attack_index]["name"] + " ›",
                width=full // 2 - gap // 2)
        btn("bombs", "BOSS-BOMBEN AUSLÖSEN")
        btn("spikes", "EISSTACHELN AUSLÖSEN")
        btn("phase2", "PHASE 2 ERZWINGEN")
        for i, skill in enumerate(self.combat.champ_skills[:3]):
            btn(f"champion_{i}", f"CHAMPION {i + 1}: {skill.get('name', skill.get('hero', '?'))}")
        btn("shield", "SCHILDIMPULS AUSLÖSEN")
        runtime = getattr(self.combat, "arsenal_runtime", None)
        if runtime:
            btn("overdrive", f"A10 {runtime.active_left:.1f}s / CD {runtime.cooldown_left:.1f}s")
        else:
            btn("overdrive", "UEBERTAKTUNG AUSLOESEN")
        btn("scan", "LABOR-SCAN AUSLÖSEN")
        btn("repair", "REPARATURZELLE AUSLÖSEN")
        self._draw_button_list(surface, controls, x, y, full, bh, gap, panel)

    @staticmethod
    def _on(value): return "AN" if value else "AUS"

    def _param_value(self, name):
        values = {"Gegnerzahl": self.enemy_count, "Gegner-HP": f"{self.enemy_hp_scale:.2f}×",
                  "Gegner-Schaden": f"{self.enemy_damage_scale:.2f}×",
                  "Boss-DR": ("Typwert" if self.dr_override is None else f"{self.dr_override:.0%}"),
                  "Spieler-HP": self.player_hp_override or int(self.combat.max_player_hp),
                  "Spieler-DPS": self.player_dps_override, "Projektile je Angriff": self.projectiles_override,
                  "Feuerintervall": f"{self.fire_interval_override:.2f}s",
                  "Drohnen": self.drone_count_override}
        return values[name]

    def _draw_button_list(self, surface, controls, x, y, full, bh, gap, panel):
        row_step = bh + gap
        visible = max(0, (panel.bottom - y - gap) // row_step)
        max_scroll = max(0, len(controls) - visible)
        self.scroll = max(0, min(self.scroll, max_scroll))
        for i, (key, label, active, width) in enumerate(controls[self.scroll:self.scroll + visible]):
            rect = pygame.Rect(x + (full - width) // 2, y + i * row_step, width, bh)
            self._button(surface, key, rect, label, active)
        if max_scroll:
            self._label(surface, f"Scroll {self.scroll + 1}–{min(len(controls), self.scroll + visible)} / {len(controls)}",
                        (panel.centerx, panel.bottom - gap - 5), max(9, int(11 * min(surface.get_size()) / 540)),
                        centered=True, color=(105, 145, 170))

    def _draw_animation(self, surface, panel, x, y, rh, bh, gap, scale):
        pad = max(8, int(12 * scale)); inner = panel.w - 2 * pad
        buttons = [("enemy_prev", "Gegner ‹", False, inner // 2 - gap // 2),
                   ("enemy_next", f"{display_name(self.selected_id)} ›", False, inner // 2 - gap // 2),
                   ("anim_state_prev", f"Zustand: {self.animation_state}   ‹", False, inner // 2 - gap // 2),
                   ("anim_state_next", "Nächster Zustand ›", False, inner // 2 - gap // 2),
                   ("anim_frame_prev", "Frame ‹", False, inner // 3 - gap),
                   ("anim_play", "STOP" if self.animation_playing else "PLAY", self.animation_playing, inner // 3 - gap),
                   ("anim_frame_next", "Frame ›", False, inner // 3 - gap),
                   ("anim_speed", f"Tempo {self.animation_speed:g}×", False, inner // 2 - gap // 2),
                   ("anim_flip", "Spiegelvergleich: " + self._on(self.animation_flip), self.animation_flip, inner // 2 - gap // 2)]
        self._draw_button_list(surface, buttons, x, y, inner, bh, gap, panel)
        frame = self.animation_frames[self.animation_index] if self.animation_frames else None
        preview = pygame.Rect(panel.x + pad, panel.y + int(panel.h * .38), inner,
                              int(panel.h * .36))
        pygame.draw.rect(surface, (14, 23, 36), preview, border_radius=6)
        pygame.draw.rect(surface, (36, 74, 95), preview, 1, border_radius=6)
        if frame:
            image = frame
            max_dim = max(1, min(preview.w - 16, preview.h - 16))
            factor = min((preview.w - 16) / image.get_width(),
                         (preview.h - 16) / image.get_height(), 1.0)
            target = (max(1, int(image.get_width() * factor)),
                      max(1, int(image.get_height() * factor)))
            if self.animation_flip:
                image = pygame.transform.flip(image, True, False)
            if image.get_size() != target:
                image = pygame.transform.smoothscale(image, target)
            surface.blit(image, image.get_rect(center=preview.center))
        else:
            self._label(surface, "Animation fehlt / nicht integriert", preview.center,
                        max(12, int(15 * scale)), centered=True, color=(255, 180, 125))
        record = ASSET_REGISTRY.get(self.selected_id, {})
        state_meta = record.get("animation_states", {}).get(self.animation_state, {})
        source = state_meta.get("source") or state_meta.get("fallback") or self.animation_source
        info_y = preview.bottom + gap
        direction = record.get("visual_orientation", {}).get("source_facing", "nicht dokumentiert")
        info = [f"Quelle: {source}",
                f"Zustand: {self.animation_state}  Frames: {len(self.animation_frames)}  "
                f"Frame: {self.animation_index + 1 if self.animation_frames else 0}",
                f"Quelle blickt {direction}; Anzeige: {'gespiegelt' if self.animation_flip else 'Original'}  FPS: {self.animation_fps:g}"]
        for line in info:
            self._label(surface, line, (panel.x + pad, info_y), max(10, int(12 * scale)), color=(178, 202, 220))
            info_y += max(18, int(22 * scale))

    def _draw_debug(self, surface, panel, x, y, rh, bh, gap, scale):
        full = panel.w - 2 * (x - panel.x)
        controls = [(f"debug_{i}", f"{name}: {self._on(self.debug[name])}",
                     self.debug[name], full) for i, name in enumerate(self.debug)]
        self._draw_button_list(surface, controls, x, y, full, bh, gap, panel)

    def _draw_metrics(self, surface, panel, x, y, rh, bh, gap, scale):
        m = self.combat.arena_metrics
        boss = self.combat.boss_ref
        samples = int(m["frame_samples"])
        runtime = getattr(self.combat, "arsenal_runtime", None)
        fleet = getattr(self.combat, "drone_runtime", None)
        bastion = getattr(self.combat, "bastion_runtime", None)
        survival = getattr(self.combat, "survival_runtime", None)
        if survival:
            a, d, u = runtime.metrics, fleet.metrics, survival.metrics
            seconds = max(.001, self.elapsed)
            main_damage = sum(a[k] for k in ('main_damage', 'side_damage', 'arsenal_pierce_damage', 'arsenal_splash_damage'))
            lines = [
                f"HP {self.combat.player_hp:.1f}/{self.combat.max_player_hp:.1f} · {seconds:.1f}s",
                f"DPS Haupt/Drohnen/Überleben: {main_damage/seconds:.1f} / {(d['damage']+d['strike_damage'])/seconds:.1f} / {(u['bridge_damage']+u['pulse_damage'])/seconds:.1f}",
                f"Schaden roh / verloren: {u['incoming_raw']:.1f} / {u['hp_lost']:.1f}",
                f"Heilung angefordert / echt / Überschuss: {u['requested']:.1f} / {u['actual']:.1f} / {u['excess']:.1f}",
                f"Heilung/s: {u['actual']/seconds:.2f} · Entzug: {u['leech_actual']:.1f}",
                f"Entzug verworfen: {u['leech_discarded']:.1f}",
                f"Energie {survival.energy:.2f}/2 s · gespeichert {u['energy_stored']:.2f}",
                f"Ausgezahlt {u['energy_paid']:.2f} · verworfen {(u['energy_overflow']+u['energy_discarded']):.2f}",
                f"Brücke / Impuls: {u['bridge_damage']:.1f} / {u['pulse_damage']:.1f}",
                f"Rettungen: {u['rescues']:.0f} · Kaskaden: {u['cascade_triggers']:.0f}",
            ]
            if bastion:
                lines.append(f"Bastion-Reflexion / Entladung: {bastion.metrics['reflection_damage']:.1f} / {bastion.metrics['discharge_damage']:.1f}")
            self._draw_button_list(surface, [("noop", line, False, panel.w - 24) for line in lines],
                                   x, y, panel.w - 24, bh, gap, panel)
            return
        if bastion:
            a, b = runtime.metrics, bastion.metrics
            d = fleet.metrics if fleet else {}
            seconds = max(.001, self.elapsed)
            main_damage = sum(a[k] for k in ('main_damage', 'side_damage', 'arsenal_pierce_damage', 'arsenal_splash_damage'))
            drone_damage = d.get('damage', 0.) + d.get('strike_damage', 0.)
            lines = [
                f"Bastion: {bastion.energy:.2f}/{bastion.stats.capacity:.1f} s · CD {bastion.discharge_cd:.1f}s",
                f"DPS Haupt/Drohnen/Bastion: {main_damage/seconds:.1f} / {drone_damage/seconds:.1f} / {(b['reflection_damage']+b['discharge_damage'])/seconds:.1f}",
                f"HP: {self.combat.player_hp:.1f}/{self.combat.max_player_hp:.1f} · {seconds:.2f}s",
                f"Roh / verhindert / Schild: {b['raw']:.1f} / {b['prevented']:.1f} / {b['absorbed']:.1f}",
                f"Hüllenverlust / Barriere: {b['hp_lost']:.1f} / {b['barrier_absorbed']:.1f}",
                f"Energie gespeichert / bezahlt / verworfen: {b['energy_stored']:.2f} / {b['energy_paid']:.2f} / {(b['energy_overflow']+b['energy_discarded_on_discharge']):.2f}",
                f"Reflexion / Entladung: {b['reflection_damage']:.1f} / {b['discharge_damage']:.1f}",
                f"Impulse / Präzisionsblocks: {b['shield_activations']:.0f} / {b['precision_blocks']:.0f}",
                f"Notbarriere: {b['barrier_activations']:.0f} · {bastion.barrier_left:.1f}s",
                f"Entladungen: {b['discharges']:.0f} · Sieg: {self.combat.stage_cleared}",
            ]
            self._draw_button_list(surface, [("noop", line, False, panel.w - 24) for line in lines],
                                   x, y, panel.w - 24, bh, gap, panel)
            return
        if fleet:
            a, d = runtime.metrics, fleet.metrics
            seconds = max(.001, self.elapsed)
            lines = [
                f"Drohnen: {fleet.active_count}/{fleet.stats.count} · {'Keil' if fleet.formation == 'wedge' else 'Fächer'}",
                f"Theorie Haupt/Drohnen DPS: {self.combat.cannon_dps(boss=bool(boss)):.2f} / {self.combat.drone_dps():.2f}",
                f"Gemessen Haupt/Drohnen DPS: {(a['main_damage'] + a['side_damage'] + a['arsenal_pierce_damage'] + a['arsenal_splash_damage'])/seconds:.2f} / {(d['damage']+d['strike_damage'])/seconds:.2f}",
                f"Drohnen-Treffer: {d['hits']}/{d['shots']} · {d['hits']/max(1,d['shots']):.1%}",
                "Schüsse/s je Drohne: " + ", ".join(f"{d[f'shots_{i}']/seconds:.2f}" for i in range(fleet.stats.count)),
                f"Abgefangen: {d['intercepts']} · Roh/eff. geschätzt: {d['prevented_raw']:.1f}/{d['prevented_effective_estimate']:.1f}",
                f"Synchron: {d['sync_salvos']} · Staffelschlag: {d['strike_triggers']}/{d['strike_hits']}",
                f"Staffelschlag-Schaden: {d['strike_damage']:.1f}",
                f"Spieler-HP: {self.combat.player_hp:.1f} · Zeit: {self.elapsed:.2f}s",
                f"Arsenal: {'an' if self.arsenal_enabled else 'aus'} · Drohnen-SP: "
                f"{sum(sum(self.arsenal_catalog.skills[k].costs[:v]) for k,v in self.drone_ranks.items())}",
            ]
            self._draw_button_list(surface, [("noop", line, False, panel.w - 24) for line in lines],
                                   x, y, panel.w - 24, bh, gap, panel)
            return
        if runtime:
            a = runtime.metrics
            seconds = max(0.001, self.elapsed)
            lines = [f"Arsenal: {self.arsenal_ranks}",
                f"Theoretischer DPS (Boss): {self.combat.total_dps(boss.dr if boss else 0):.2f}",
                f"Direkter DPS: {(a['main_damage'] + a['side_damage']) / seconds:.2f}",
                f"Salven/s: {a['salvos']/seconds:.2f}",
                f"Projektile/s: {(a['main_fired']+a['side_fired'])/seconds:.2f}",
                f"Haupttreffer: {a['main_hits']:.0f}/{a['main_fired']:.0f}",
                f"Seitentreffer: {a['side_hits']:.0f}/{a['side_fired']:.0f}",
                f"Durchschlag: {a['arsenal_pierce_damage']:.1f}",
                f"Fläche: {a['arsenal_splash_damage']:.1f}",
                f"Kritische Salven/Treffer: {a['critical_salvos']:.0f}/{a['critical_hits']:.0f}",
                f"Erfolgreiche Salven: {a['successful_salvos']:.0f}",
                f"Spieler-HP: {self.combat.player_hp:.1f}",
                f"Zeit bis Sieg: {m['completion_time']:.2f} s" if self.combat.stage_cleared else "Kampf läuft",
                f"A10: {runtime.active_left:.1f}s / CD {runtime.cooldown_left:.1f}s"]
            self._draw_button_list(surface, [("noop", line, False, panel.w - 24) for line in lines],
                                   x, y, panel.w - 24, bh, gap, panel)
            return
        lines = [
            f"Simulationszeit: {self.elapsed:.2f} s",
            f"Boss HP regulär: {m['boss_regular_hp']:.1f}",
            f"Historische dynamische HP-Untergrenze: {m['boss_dynamic_floor']:.1f}",
            f"Spawn-HP: {m['boss_spawn_hp']:.1f}",
            f"Schadensreduktion: {m['boss_dr']:.1%}",
            f"Theoretische TTK: {m['boss_theoretical_ttk']:.2f} s",
            f"Gemessene Kampfzeit: {m['completion_time'] or self.elapsed:.2f} s",
            f"Gesamtschaden (gemessen): {m['damage_dealt']:.1f}",
            f"Schaden vor Boss-DR: {m['damage_before_boss_dr']:.1f}",
            f"Kanonen-Schaden: {m['cannon_damage']:.1f}",
            f"Drohnen-Schaden: {m['drone_damage']:.1f}",
            f"Champion-Schaden: {m['champion_damage']:.1f}",
            f"Spieler-DPS gemessen: {m['damage_dealt'] / max(.001, m['completion_time'] or self.elapsed):.2f}",
            f"Spieler-DPS theoretisch: {self.combat.total_dps(boss.dr if boss else 0):.2f}",
            f"Projektile abgefeuert: {m['projectiles_fired']:.0f}  Treffer: {self.hit_count}",
            f"Gegnerangriffe: {self.attacks_count}",
            f"Gegner-Schaden vor DR: {m['damage_taken_raw']:.1f}",
            f"Erlittener Schaden: {m['damage_taken']:.1f}",
            f"Schildimpuls verhindert: {m['shield_damage_prevented']:.1f}",
            f"EMP erfolgreich/fehlgeschlagen: {m['emp_success']:.0f}/{m['emp_failed']:.0f}",
            f"Ausweichen vermiedene Treffer: {m['dodge_avoided_hits']:.0f}",
            f"Bossmodul-Schaden/Zerstörungen: {m['module_damage']:.1f}/{m['modules_destroyed']:.0f}",
            (f"Spire: {getattr(boss, 'spire_state', '—')} · Generatoren: "
             f"{pve.spire_generator_count(boss) if boss and boss.enemy_type == 'spire_walker' else 0}/2 · "
             f"Waffenleistung: {pve.spire_weapon_damage_multiplier(boss):.0%} · "
             f"Ladungen/Treffer: {m['spire_main_attacks']:.0f}/{m['spire_beam_hits']:.0f} · "
             f"Strahlschaden: {m['spire_beam_damage']:.1f}"
             if boss and boss.enemy_type == "spire_walker" else ""),
            (f"Armadillo: {getattr(boss, 'armadillo_state', '—')} · "
             f"Rolls/Treffer: {m['armadillo_rolls']:.0f}/{m['armadillo_hits']:.0f}"
             if boss and boss.enemy_type == "colossal_armadillo" else ""),
            f"Verteidigung reduzierte Schaden: {m['defense_damage_reduced']:.1f}",
            f"Unverwundbarkeit verhindert: {m['damage_prevented_invulnerable']:.1f}",
            f"Ø Framezeit (Update): {m['frame_ms_sum'] / max(1, samples):.3f} ms",
            f"Max. Framezeit (Update): {m['frame_ms_max']:.3f} ms",
            f"Projektile aktuell: {len(self.combat.projectiles)}  Gegner: {len(self.combat.enemies)}",
            f"Unterdrückte Rewards/Quest-Events: {m['suppressed_rewards']:.0f}/"
            f"{m['suppressed_quest_events']:.0f}",
        ]
        for i, line in enumerate(lines):
            yy = y + i * max(19, bh + 2)
            if yy + bh >= panel.bottom:
                break
            self._label(surface, line, (x, yy), max(10, min(14, int(12 * scale))), color=(190, 215, 232))

    def debug_draw(self, surface, transform=lambda x, y: (x, y)):
        if not any(self.debug.values()):
            return
        def draw_shape(center, shape, color, angle=0.):
            c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
            for l, t, r, b in shape:
                points = [transform(center[0]+c*x+s*y, center[1]-s*x+c*y)
                          for x, y in ((l,t), (r,t), (r,b), (l,b))]
                pygame.draw.polygon(surface, color, points, 1)
        for enemy in self.combat.enemies:
            x, y = transform(enemy.x, enemy.y)
            if self.debug["Gegner-Hitbox"]:
                center = self.combat._last_combat_center or (100., 270.)
                draw_shape((enemy.x, enemy.y), pve.enemy_body_shape(enemy, center[0]),
                           (255, 90, 90))
            if self.debug["Ankerpunkte"]:
                pygame.draw.line(surface, (255, 210, 70), (x - 6, y), (x + 6, y), 1)
                pygame.draw.line(surface, (255, 210, 70), (x, y - 6), (x, y + 6), 1)
            if self.debug["Bewegungsziel"]:
                tx = pve.BOSS_HOLD_X.get(enemy.enemy_type, 400) if enemy.is_boss else 400
                target = transform(tx, enemy.y)
                pygame.draw.line(surface, (100, 240, 180), (int(x), int(y)), target, 1)
            if self.debug["Bewegungsziel"] and (abs(enemy.vx) + abs(enemy.vy)) > .1:
                end = transform(enemy.x + enemy.vx * .08, enemy.y + enemy.vy * .08)
                pygame.draw.line(surface, (255, 210, 80), (int(x), int(y)), end, 2)
            if self.debug["Angriffs-/Animzustand"]:
                state = enemy.boss_anim_state if enemy.is_boss else enemy.anim_state
                attack = getattr(enemy, "boss_attack_key", "") or getattr(
                    getattr(enemy, "active_attack", None), "attack_id", "")
                phase = (f"P{enemy.boss_phase} {enemy.boss_phase_state}"
                         if enemy.is_boss and pve.phase_config(enemy) else
                         "P2" if getattr(enemy, "enraged", False) else "P1")
                frame_clock = float(getattr(enemy, "boss_anim_elapsed", 0.0)
                                    if enemy.is_boss else
                                    getattr(enemy, "anim_elapsed", 0.0))
                frame_index = int(getattr(enemy, "anim_frame_index", 0))
                self._label(surface,
                            f"{getattr(enemy,'boss_attack_phase',enemy.anim_state)} / {state} {phase} F{frame_index} {frame_clock:.2f}s {attack}",
                            (int(x), int(y - 30)), 12, centered=True)
                active = getattr(enemy, "active_attack", None)
                if active is not None:
                    window = ("EMP-Fenster" if getattr(active,
                               "can_interrupt_now", False) else
                              "Effekt aktiv" if getattr(active,
                               "effect_emitted", False) else "Windup")
                    self._label(surface, window,
                                (int(x), int(y + 42)), 10, centered=True,
                                color=(255, 195, 115))
                history = list(getattr(enemy, "animation_event_log", ()))
                if history:
                    recent = ", ".join(str(item.get("event", ""))
                                        for item in history[-3:])
                    self._label(surface, recent[:52],
                                (int(x), int(y - 15)), 10, centered=True,
                                color=(150, 225, 245))
            if self.debug["Cooldowns"]:
                cd = (getattr(enemy, "boss_attack_timer", 0.0)
                      if enemy.is_boss else enemy.attack_cooldown)
                self._label(surface, f"CD {max(0.0, cd):.2f}s",
                            (int(x), int(y + 28)), 12, centered=True,
                            color=(255, 210, 100))
        for projectile in self.combat.projectiles:
            x, y = transform(projectile.x, projectile.y)
            if self.debug["Projektil-Hitbox"]:
                rear, front, radius = pve.projectile_core(projectile)
                a = transform(projectile.x + projectile.vx*rear, projectile.y + projectile.vy*rear)
                b = transform(projectile.x + projectile.vx*front, projectile.y + projectile.vy*front)
                x2, _ = transform(projectile.x + radius, projectile.y)
                r = max(1, abs(int(x2-x)))
                if rear != front:
                    pygame.draw.line(surface, (255, 80, 80), a, b, max(1, r*2))
                else:
                    pygame.draw.circle(surface, (255, 80, 80), (int(x), int(y)), r, 1)
            if self.debug["Projektil-Richtung"]:
                end = transform(projectile.x + projectile.vx * 18,
                                projectile.y + projectile.vy * 18)
                pygame.draw.line(surface, (255, 220, 100), (int(x), int(y)), end, 1)
            if self.debug["Kollisionsverlauf"]:
                if projectile.debug_segment:
                    a = transform(*projectile.debug_segment[0])
                    b = transform(*projectile.debug_segment[1])
                    pygame.draw.line(surface, (100, 235, 255),
                                     (int(a[0]), int(a[1])),
                                     (int(b[0]), int(b[1])), 1)
                aimed = next((enemy for enemy in self.combat.enemies
                              if id(enemy) == projectile.target_owner_id), None)
                if aimed is not None:
                    tx, ty = transform(aimed.x, aimed.y)
                    pygame.draw.circle(surface, (100, 255, 140),
                                       (int(tx), int(ty)), 12, 1)
        if self.debug["Kollisionsverlauf"]:
            for event in self.combat.collision_debug_events[-12:]:
                if "x" not in event or "y" not in event:
                    continue
                x, y = transform(event["x"], event["y"])
                color = ((255, 220, 70) if event["event"] in ("hit", "player_damage")
                         else (255, 100, 120))
                pygame.draw.line(surface, color, (int(x) - 5, int(y)),
                                 (int(x) + 5, int(y)), 2)
                pygame.draw.line(surface, color, (int(x), int(y) - 5),
                                 (int(x), int(y) + 5), 2)
                label = (f"{event.get('time', 0):.2f}s {event.get('event')}:"
                         f"{event.get('target', event.get('reason', ''))} "
                         f"{event.get('projectile_type', '')} {event.get('damage', '')}")
                self._label(surface, label, (int(x) + 7, int(y) - 12), 10,
                            color=color)
        if self.debug["Spieler-Hitbox"]:
            center = self.combat._last_combat_center or (100., 270.)
            draw_shape(center, self.combat.ship_shape(), (100, 255, 180),
                       self.combat.ship_collision_angle)
        if self.debug["Austrittspunkte"]:
            x, y = transform(104, 256)
            pygame.draw.circle(surface, (80, 240, 255), (int(x), int(y)), 4, 1)
            for drone in self.combat.drones:
                x, y = transform(drone.x, drone.y)
                pygame.draw.circle(surface, (255, 90, 210), (int(x), int(y)), 4, 1)
        for boss in self.combat.enemies:
            if not boss.is_boss or not self.debug["Strahl/Fläche"]:
                continue
            if boss.breath_phase:
                points = [transform(*p) for p in pve.dragon_beam_points(boss)]
                x0, _ = transform(0, 0)
                x1, _ = transform(pve.BREATH_CORE_RADIUS * 2, 0)
                pygame.draw.lines(surface, (255, 90, 100) if boss.breath_phase == 2
                                  else (255, 190, 90), False, points, max(1, abs(int(x1-x0))))
            if boss.enemy_type == "spire_walker" and boss.spire_state in ("charging", "firing"):
                cfg = pve.SPIRE_WALKER_COMBAT
                sx = boss.x + (-28 if boss.spire_aim_x < boss.x else 28)
                sy = boss.y - 12
                a = transform(sx, sy)
                b = transform(sx + math.cos(boss.spire_aim_angle)*cfg["weapon_length"],
                              sy + math.sin(boss.spire_aim_angle)*cfg["weapon_length"])
                x0, _ = transform(0, 0)
                x1, _ = transform(cfg["weapon_width"], 0)
                pygame.draw.line(surface, (255, 90, 100) if boss.spire_state == "firing"
                                 else (255, 190, 90), a, b, max(1, abs(int(x1-x0))))
            if boss.enemy_type == "spire_walker" and boss.spire_state == "stomp_telegraph":
                x, y = transform(boss.spire_stomp_x, boss.spire_stomp_y)
                x0, _ = transform(0, 0)
                x1, _ = transform(pve.SPIRE_WALKER_COMBAT["stomp_radius"], 0)
                pygame.draw.circle(surface, (255, 190, 90), (int(x), int(y)), abs(int(x1-x0)), 1)
            for mark in boss.bomb_marks or []:
                x, y = transform(mark[0], mark[1])
                x0, _ = transform(0, 0)
                x1, _ = transform(pve.BOMB_AOE_R, 0)
                pygame.draw.circle(surface, (255, 150, 70), (int(x), int(y)), max(1, abs(int(x1-x0))), 1)
            for mark in boss.spike_marks or []:
                x, y = transform(mark, 270.0)
                pygame.draw.circle(surface, (130, 210, 255), (int(x), int(y)), int(pve.SPIKE_R), 1)
        if self.debug["Strahl/Fläche"]:
            for spike in self.combat.boss_spikes:
                pygame.draw.polygon(surface, (255, 90, 100),
                                    [transform(*p) for p in pve.spike_polygon(spike.x, spike.t)], 1)
            for x, y, radius, _ in self.combat.area_impacts:
                px, py = transform(x, y)
                x0, _ = transform(0, 0)
                x1, _ = transform(radius, 0)
                pygame.draw.circle(surface, (255, 90, 100), (int(px), int(py)),
                                   max(1, abs(int(x1-x0))), 1)

