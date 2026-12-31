"""Runtime adapter for the V3 boss art. Combat clocks remain the source of truth."""
from collections import OrderedDict
from functools import lru_cache
import json
import logging
from pathlib import Path

import pygame
import mobile_assets
import boss_v3_motion as motion

ROOT = Path(__file__).parent / "boss_battle_spritesheets" / "bosses_V3"
POSE_ROOT = ROOT.parent / "bosses_V3_motion_poses"
PREFIX = "v3:"
CACHE_BYTES = 64 * 1024 * 1024
_cache = OrderedDict()
_cache_bytes = 0
_log = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def _index():
    try:
        return json.loads((ROOT / "manifest.json").read_text(encoding="utf-8-sig"))["bosses"]
    except (OSError, ValueError, KeyError):
        return {}


@lru_cache(maxsize=16)
def manifest(boss):
    if boss not in _index():
        return None
    try:
        return json.loads((ROOT / boss / "manifest.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None


def has_boss(boss):
    return manifest(boss) is not None


def _phase(enemy):
    # Legacy bosses use the existing rage state to change their appearance.
    legacy_rage = getattr(enemy, "enemy_type", "") in ("dragon", "brute", "interceptor")
    return 2 if (getattr(enemy, "boss_phase", 1) == 2 or
                 (legacy_rage and getattr(enemy, "enraged", False))) else 1


def _progress(elapsed, duration):
    return min(.999999, max(0., float(elapsed) / max(.001, float(duration))))


def _sequence_progress(sequence, elapsed, count):
    """Place the strike pose in the combat contact window, playing forward once."""
    if count <= 1:
        return 0.
    frame = sequence.first + max(0., elapsed) * sequence.fps
    strike = max(1, count // 2)
    recovery = min(count, strike + max(1, count // 4))
    if frame < sequence.active_start:
        progress = (frame - sequence.first) / max(1, sequence.active_start - sequence.first)
        pose = progress * strike
    elif frame < sequence.active_end:
        progress = (frame - sequence.active_start) / max(1, sequence.active_end - sequence.active_start)
        pose = strike + progress * (recovery - strike)
    else:
        progress = (frame - sequence.active_end) / max(1, sequence.last - sequence.active_end)
        pose = recovery + progress * (count - recovery)
    return min(.999999, max(0., pose / count))


def selection(enemy):
    """Return a V3 clip key, optional one-shot progress, and loop flag."""
    boss = getattr(enemy, "enemy_type", "")
    data = manifest(boss)
    if not data:
        return None
    clips = data["clips"]
    phase = _phase(enemy)
    root = f"phase{phase}/"
    lifecycle = getattr(enemy, "boss_phase_state", "combat")
    if lifecycle == "transforming":
        return ("transition/transformation", _progress(
            getattr(enemy, "boss_phase_duration", 1.) - getattr(enemy, "boss_phase_timer", 0.),
            getattr(enemy, "boss_phase_duration", 1.)), False)
    if lifecycle in ("dying", "dead"):
        return (root + "death", _progress(
            getattr(enemy, "boss_phase_duration", 1.) - getattr(enemy, "boss_phase_timer", 0.),
            getattr(enemy, "boss_phase_duration", 1.)), False)

    special = getattr(enemy, "dreadmaw_state", None)
    if boss == "dreadmaw_behemoth" and special and special.action:
        import dreadmaw_mechanics as dreadmaw
        stage = special.stage
        if special.action == "absorb" and stage == "active":
            return root + "absorption", None, True
        if special.action == "drain" and stage in ("prepare", "active"):
            return root + ("attack_prepare" if stage == "prepare" else "life_drain"), _progress(
                special.elapsed, dreadmaw.stage_duration(special, phase)), False
        if stage == "discharge":
            return root + ("dreadmaw_p2_discharge" if phase == 2 else "dreadmaw_discharge"), _progress(
                special.elapsed, dreadmaw.stage_duration(special, phase)), False
        key = "attack_prepare" if stage == "prepare" else "recovery"
        return root + key, _progress(special.elapsed, dreadmaw.stage_duration(special, phase)), False

    mantis = getattr(enemy, "mantis_state", None)
    if boss == "obsidian_mantis" and mantis and mantis.stage in ("prepare", "hold", "recovery"):
        key = {"prepare": "attack_prepare", "hold": "counter_hold", "recovery": "recovery"}[mantis.stage]
        if root + key not in clips:
            key = "idle"
        import mantis_mechanics
        duration = (mantis_mechanics.CONFIG.counter_prepare if mantis.stage == "prepare"
                    else mantis_mechanics.CONFIG.counter_recovery)
        return root + key, None if mantis.stage == "hold" else _progress(mantis.elapsed, duration), mantis.stage == "hold"

    from boss_attack_sequences import current_sequence
    sequence = current_sequence(enemy)
    if sequence:
        elapsed = getattr(enemy, "boss_sequence_elapsed", 0.)
        keys = (root + sequence.key, root + sequence.key + "_phase2")
        key = next((k for k in keys if k in clips), None)
        if key:
            return key, _sequence_progress(sequence, elapsed, clips[key]["frame_count"]), False
        # A missing authored action stays within the current form.
        stage = sequence.stage(getattr(enemy, "boss_sequence_elapsed", 0.))
        key = root + ("attack_prepare" if stage == "prepare" else "recovery" if stage == "recovery" else "idle")
        return key, None if key.endswith("/idle") else _progress(
            getattr(enemy, "boss_sequence_elapsed", 0.), sequence.duration), key.endswith("/idle")

    if boss == "colossal_armadillo" and phase == 1:
        state = getattr(enemy, "armadillo_state", "")
        if state in ("windup", "rolling", "recovery", "guarded"):
            from pve_system import ARMADILLO_COMBAT
            key, duration_key = {
                "windup": ("attack_prepare", "windup_duration"),
                "rolling": ("armadillo_roll", "roll_duration"),
                "recovery": ("recovery", "recovery_duration"),
                "guarded": ("armor_close", "closed_duration"),
            }[state]
            duration = ARMADILLO_COMBAT[duration_key]
            return root + key, _progress(duration - getattr(enemy, "armadillo_timer", 0.), duration), False

    if boss == "spire_walker":
        state = getattr(enemy, "spire_state", "rest")
        if state in ("charging", "firing", "stomp_telegraph", "recovery"):
            from pve_system import SPIRE_WALKER_COMBAT
            cfg = SPIRE_WALKER_COMBAT
            if state == "stomp_telegraph":
                key, duration = "spire_stomp", cfg["stomp_telegraph_seconds"]
                offset, span = 0., .45
            elif state == "recovery":
                key, duration = "recovery", cfg["weapon_recovery_seconds"]
                offset, span = 0., 1.
            else:
                key = "spire_p2_beam" if phase == 2 else "spire_beam"
                duration = cfg["charge_seconds" if state == "charging" else "weapon_active_seconds"]
                offset, span = (0., .35) if state == "charging" else (.35, .65)
            if root + key not in clips:
                key = "attack_prepare" if state == "charging" else "idle"
            if key == "idle":
                return root + key, None, True
            progress = _progress(duration - getattr(enemy, "spire_timer", duration), duration)
            return root + key, offset + span * progress, False

    state = getattr(enemy, "boss_attack_phase", "rest")
    if state in ("telegraph", "fire", "recovery"):
        attack = getattr(enemy, "boss_attack_key", "")
        if boss in ("interceptor", "brute"):
            from pve_system import BOSS_ATTACKS
            config = next((a for a in BOSS_ATTACKS[boss] if a["name"] == attack), None)
            key = next((k for k in (root + attack, root + attack + "_phase2") if k in clips), None)
            if config and key:
                windup = max(.18, config["windup"] * (.78 if getattr(enemy, "enraged", False) else 1.))
                gap = max(.001, config["wave_gap"])
                waves = config["waves"] + int(getattr(enemy, "enraged", False) and config["waves"] > 1)
                recovery = max(.001, config["recovery"])
                remaining = max(0., getattr(enemy, "boss_attack_timer", 0.))
                if state == "telegraph":
                    elapsed = windup - remaining
                elif state == "fire":
                    fired = getattr(enemy, "boss_attack_waves_fired", 1)
                    elapsed = windup + fired * gap - remaining
                else:
                    elapsed = windup + max(0, waves - 1) * gap + recovery - remaining
                duration = windup + max(0, waves - 1) * gap + recovery
                return key, _progress(elapsed, duration), False
        if state == "telegraph":
            key = root + "attack_prepare"
        elif state == "recovery":
            key = root + "recovery"
        else:
            key = next((k for k in (root + attack, root + attack + "_phase2") if k in clips), root + "attack_prepare")
        return key, _progress(getattr(enemy, "boss_anim_elapsed", 0.), .6), False
    if getattr(enemy, "hurt_t", 0.) > 0. and root + "hurt" in clips:
        from pve_system import HURT_T_S
        return root + "hurt", _progress(HURT_T_S - enemy.hurt_t, HURT_T_S), False
    if motion.visible(enemy) and root + "locomotion" in clips:
        return root + "locomotion", None, True
    return root + "idle", None, True


@lru_cache(maxsize=32)
def layout(boss, visible_width):
    """Scale each clip to the idle art and align all bodies on one canvas."""
    data = manifest(boss)
    if not data:
        raise ValueError("unknown boss")
    clips = data["clips"]
    idle = clips["phase1/idle"]
    iw, ih = idle["frame_size"]
    sheet = mobile_assets.load_image(ROOT / boss / idle["sheet"])
    bounds = None
    for i in range(idle["frame_count"]):
        box = sheet.subsurface((i * iw, 0, iw, ih)).get_bounding_rect(min_alpha=128)
        if box.width:
            bounds = box.copy() if bounds is None else bounds.union(box)
    if bounds is None:
        raise ValueError("empty idle")
    base = max(1, visible_width) / bounds.width
    # Native sheets have different cell sizes. Normalize against the idle cell.
    left = top = right = bottom = 0
    for key, clip in clips.items():
        if key.startswith("effects/"):
            continue
        _, clip = _body_clip(boss, key)
        w, h = clip["frame_size"]
        ax, ay = clip["anchor_px"]
        scale = base * iw / clip.get("scale_width", w)
        left = max(left, round(ax * scale))
        top = max(top, round(ay * scale))
        right = max(right, round((w - ax) * scale))
        bottom = max(bottom, round((h - ay) * scale))
    margin = 2
    pivot = (left + margin, top + margin)
    size = (left + right + 2 * margin, top + bottom + 2 * margin)
    ref = (round(iw * base), round(ih * base))
    idle_anchor = (idle["anchor_px"][0] / iw, idle["anchor_px"][1] / ih)
    return size, pivot, ref, idle_anchor, base, iw


def _remember(key, frames):
    global _cache_bytes
    cost = sum(f.get_pitch() * f.get_height() for f in frames)
    if cost > CACHE_BYTES:
        return
    while _cache and _cache_bytes + cost > CACHE_BYTES:
        _, (_, old_cost) = _cache.popitem(last=False)
        _cache_bytes -= old_cost
    _cache[key] = (frames, cost)
    _cache_bytes += cost


@lru_cache(maxsize=16)
def _motion_poses(boss):
    result = {}
    for name in ("locomotion_manifest.json", "idle_manifest.json", "transformation_manifest.json", "death_manifest.json", "breathing_manifest.json"):
        try:
            result.update(json.loads((POSE_ROOT / boss / name).read_text(encoding="utf-8")))
        except (OSError, ValueError):
            pass
    return result


def _body_clip(boss, key):
    original = manifest(boss)
    clip = original and original["clips"].get(key)
    replacement = _motion_poses(boss).get(key)
    if replacement and clip and replacement.get("scale_width", 0) > 0:
        return POSE_ROOT / boss, replacement
    return ROOT / boss, clip


def body_frames(boss, key, visible_width):
    cache_key = (boss, key, visible_width)
    if cache_key in _cache:
        _cache.move_to_end(cache_key)
        return _cache[cache_key][0]
    folder, clip = _body_clip(boss, key)
    if not clip or key.startswith("effects/"):
        return ()
    try:
        size, pivot, _, _, base, iw = layout(boss, visible_width)
        sheet = mobile_assets.load_image(folder / clip["sheet"])
        w, h = clip["frame_size"]
        ax, ay = clip["anchor_px"]
        scale = base * iw / clip.get("scale_width", w)
        dest_size = (max(2, round(w * scale)), max(2, round(h * scale)))
        pos = (pivot[0] - round(ax * scale), pivot[1] - round(ay * scale))
        frames = []
        for i in range(clip["frame_count"]):
            frame = sheet.subsurface((i * w, 0, w, h))
            frame = pygame.transform.smoothscale(frame, dest_size)
            canvas = pygame.Surface(size, pygame.SRCALPHA, 32)
            canvas.blit(frame, pos)
            frames.append(canvas)
        frames = tuple(frames)
        _remember(cache_key, frames)
        return frames
    except (OSError, ValueError, KeyError, pygame.error) as exc:
        _log.warning("V3 body unavailable %s/%s: %s", boss, key, exc)
        return ()


def locomotion_frames(boss, key, visible_width):
    return body_frames(boss, key, visible_width)


def animation(enemy, visible_width):
    choice = selection(enemy)
    if not choice:
        return None
    key, _, loop = choice
    boss = enemy.enemy_type
    frames = (locomotion_frames(boss, key, visible_width) if key.endswith("/locomotion")
              else body_frames(boss, key, visible_width))
    if not frames:
        return None
    _, clip = _body_clip(boss, key)
    frame_ms = max(1., float(clip.get("preview_frame_ms", 125)))
    return PREFIX + key, frames, 1000. / frame_ms, loop


def frame_index(enemy, state, count, fps):
    if count <= 1:
        return 0
    choice = selection(enemy)
    if not choice:
        return 0
    key, progress, loop = choice
    if progress is not None and not loop:
        return min(count - 1, max(0, int(progress * count)))
    if key.endswith("/locomotion"):
        return motion.sample_index(motion.phase(enemy), count)
    return int(max(0., float(getattr(enemy, "boss_anim_elapsed", 0.))) * fps) % count


@lru_cache(maxsize=6)
def effect_frames(boss, name):
    data = manifest(boss)
    clip = data and data["clips"].get("effects/" + name)
    if not clip:
        return ()
    try:
        sheet = mobile_assets.load_image(ROOT / boss / clip["sheet"])
        w, h = clip["frame_size"]
        return tuple(sheet.subsurface((i * w, 0, w, h)).copy()
                     for i in range(clip["frame_count"]))
    except (OSError, ValueError, KeyError, pygame.error) as exc:
        _log.warning("V3 effect unavailable %s/%s: %s", boss, name, exc)
        return ()

