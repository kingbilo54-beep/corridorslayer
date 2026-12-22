"""Read-only slot snapshots and render observations for the S11/S12 audit."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile
import time

from save_slots import MODULES, SKILLS


@contextmanager
def snapshot_slot(data_root, slot):
    """Copy a stable pair of slot files without opening either for writing."""
    if slot not in (1, 2, 3):
        raise ValueError("Slot muss 1, 2 oder 3 sein")
    source = Path(data_root) / "saves" / f"slot_{slot}"
    paths = [source / name for name in (MODULES, SKILLS)]
    for _ in range(3):
        first = [p.read_bytes() for p in paths]
        if first == [p.read_bytes() for p in paths]:
            break
        time.sleep(.1)
    else:
        raise ValueError("Slot änderte sich während der Kopie")
    with tempfile.TemporaryDirectory(prefix="cs_readonly_slot_") as tmp:
        copied = [Path(tmp) / p.name for p in paths]
        try:
            for dest, raw in zip(copied, first):
                dest.write_bytes(raw)
                dest.chmod(stat.S_IREAD)
            yield Path(tmp)
        finally:
            # Only the temporary copies are made writable for cleanup on Windows.
            for dest in copied:
                if dest.exists():
                    dest.chmod(stat.S_IREAD | stat.S_IWRITE)


def slot_summary(snapshot):
    raw = json.loads((snapshot / MODULES).read_text(encoding="utf-8-sig"))
    legacy = json.loads((snapshot / SKILLS).read_text(encoding="utf-8-sig"))
    rpg = raw.get("rpg") or {}
    summons = rpg.get("summon") or {}
    return {
        "player": (rpg.get("progress") or {}).get("level", 1),
        "hull": raw.get("cosmetic_hull", 1), "modules": raw.get("levels", {}),
        "ng_plus": raw.get("ng_plus", 0), "highest_campaign": raw.get("highest_campaign", 1),
        "highest_stage": raw.get("highest_stage", 1),
        "skill_system": "v2" if "skilltree_state" in raw else "legacy",
        "legacy_ranks": legacy.get("levels", {}) if "skilltree_state" not in raw else {},
        "v2_ranks": ((raw.get("skilltree_state") or {}).get("profile") or {}).get("ranks", {}),
        "equipped_champions": summons.get("equipped", []),
        "champion_levels": summons.get("champion_levels", {}),
        "owned_collection": len(summons.get("owned", {})),
    }


def slot_view(snapshot, sector):
    """Recreate the same in-memory combat setup as Game._try_enter_stage."""
    import main as game
    import pve_system as pve
    from module_system import FortressModules
    from skill_tree import SkillTree
    from rpg_progression import PlayerProgress
    from summon_system import SummonSystem
    from skilltree_v2 import live_profile

    view = game.Game.__new__(game.Game)
    view.modules = FortressModules(save_path=snapshot / MODULES)
    if view.modules.load_error:
        raise ValueError(view.modules.load_error)
    state = view.modules.skilltree_state
    view.skill_v2_profile = (live_profile.load_state(state)
                             if view.modules.skilltree_state_present else None)
    view.skills = SkillTree(save_path=snapshot / SKILLS,
                            persistence_enabled=view.skill_v2_profile is None)
    if view.skills.load_error:
        raise ValueError(view.skills.load_error)
    raw = view.modules.rpg_raw or {}
    view.rpg = PlayerProgress()
    view.rpg.restore(raw.get("progress"))
    view.summon = SummonSystem()
    view.summon.restore(raw.get("summon"))
    view._v2_core_budget = live_profile.core_budget(state) if view.skill_v2_profile else None
    repeat = (sector, 5) in view.modules.completed_stages
    view.pve = pve.PvECombat(False, campaign_id=sector, stage_id=5,
                            ship_level=view.modules.ship_level, is_repeat=repeat,
                            ng_plus=view.modules.ng_plus)
    view.idle_combat = pve.PvECombat(True, campaign_id=sector, stage_id=5,
                                    ship_level=view.modules.ship_level, ng_plus=view.modules.ng_plus)
    view._prepare_room_loadout(view.pve)
    view._sync_modules_to_combat(new_round=True)
    view.fortress = game.Fortress(*game.FORTRESS_POS, level=view.modules.ship_hull_level)
    view.movement = game.ShipMovement()
    view._weapon_recoil = {}
    view._weapon_runtime_mounts = []
    return view.pve, view


def guard_due(combat):
    """Only request the shield. No dodge, EMP or other defensive input."""
    boss = combat.boss_ref
    if boss is None:
        return False
    if boss.armadillo_state == "windup":
        return boss.armadillo_timer <= .25
    from boss_attack_sequences import current_sequence
    action = current_sequence(boss)
    return bool(action and 0 <= (action.active_start - action.first) / action.fps
                - boss.boss_sequence_elapsed <= .22)


class WarningProbe:
    """Observe the actual sprite selection and the actual warning overlay."""
    def __init__(self):
        import main as game
        import pygame
        self.game, self.pg = game, pygame
        self.idle_hashes = {}
        self.frame_hashes = {}
        self.overlay = pygame.Surface((960, 600), pygame.SRCALPHA)
        self.no_warning = pygame.Surface((960, 600), pygame.SRCALPHA)

    def frame_hash(self, frame):
        rect = frame.get_bounding_rect()
        if not rect.width or not rect.height:
            return b""
        data = self.pg.image.tobytes(frame.subsurface(rect), "RGBA")
        return hashlib.sha256(str(rect.size).encode() + data).digest()

    def sample(self, combat, boss, record, now, center):
        if record.get("warning_seconds") is not None:
            return
        from boss_attack_sequences import current_sequence
        action = current_sequence(boss)
        if not action or action.stage(boss.boss_sequence_elapsed) != "prepare":
            return
        # Compare the real overlay with the same draw without its telegraph.
        if boss.boss_attack_phase == "telegraph":
            self.overlay.fill((0, 0, 0, 0))
            self.no_warning.fill((0, 0, 0, 0))
            transform = lambda x, y: (x, y)
            args = (combat, transform, 1., int(now * 1000))
            kwargs = {"ship_x": center[0], "ship_y": center[1]}
            self.game._draw_boss_attacks(self.overlay, *args, **kwargs)
            saved = boss.boss_attack_phase
            try:
                boss.boss_attack_phase = "rest"
                self.game._draw_boss_attacks(self.no_warning, *args, **kwargs)
            finally:
                boss.boss_attack_phase = saved
            if self.pg.image.tobytes(self.overlay, "RGBA") != self.pg.image.tobytes(self.no_warning, "RGBA"):
                record.update(warning_seconds=now, warning_source="overlay")
                return
        clip, frames, fps, loop = self.game._boss_animation_frames(boss, boss.enemy_type)
        if not frames or clip in ("idle", "phase2_idle"):
            return
        phase = boss.boss_phase
        if phase not in self.idle_hashes:
            idle = self.game._load_new_enemy_clip(
                boss.enemy_type, "phase2_idle" if phase == 2 else "idle")
            self.idle_hashes[phase] = {self.frame_hash(f) for f in idle}
        index = self.game._boss_animation_index(boss, clip, len(frames), loop, fps)
        key = (phase, clip, index)
        if key not in self.frame_hashes:
            self.frame_hashes[key] = self.frame_hash(frames[index])
        if self.frame_hashes[key] not in self.idle_hashes[phase] and self.frame_hashes[key]:
            record.update(warning_seconds=now, warning_source=f"body:{clip}:{index}")


def inspect_gryphon_renderer(snapshot, fps):
    """Inspect all phase-two warning frames on an isolated render-only enemy."""
    import copy
    import math
    from boss_attack_sequences import BOSS_SEQUENCES
    import pve_system as pve

    combat, _ = slot_view(snapshot, 12)
    combat._spawn_single_enemy()
    original = combat.enemies[0]
    original.x, original.y = pve.BOSS_HOLD_X["corrupted_gryphon"], 270.
    probe = WarningProbe()
    result = []
    for phase in (1, 2):
        for action in BOSS_SEQUENCES["corrupted_gryphon"][phase]:
            boss = copy.copy(original)
            boss.boss_phase = phase
            boss.boss_phase_state = "combat"
            boss.boss_sequence_key = boss.boss_attack_key = action.key
            boss.boss_attack_phase = "telegraph"
            boss.boss_anim_state = "anticipation"
            combat.enemies = [boss]
            combat.boss_ref = boss
            record = {"warning_seconds": None, "warning_source": None}
            window = (action.active_start - action.first) / action.fps
            for tick in range(1, math.ceil(window * fps)):
                elapsed = tick / fps
                boss.boss_sequence_elapsed = elapsed
                boss.boss_attack_timer = action.duration - elapsed
                probe.sample(combat, boss, record, elapsed, (100., 270.))
            warning = record["warning_seconds"]
            result.append({"phase": phase, "attack": action.key, **record,
                           "window_seconds": round(math.ceil(window * fps - 1e-9) / fps, 3),
                           "warning_to_window_s": (round(math.ceil(window * fps - 1e-9) / fps - warning, 3)
                                                   if warning is not None else None)})
    return result
