"""Short, anchored sprite transitions. No combat state is changed here."""

import numpy as np
import pygame
from functools import lru_cache


@lru_cache(maxsize=128)
def align_shard_attack(surface, idle):
    """Move the detached baked flash to the Shard's forward side.

    The attack strip extends left of the idle silhouette, while the body
    points right in the source. Keep the body intact and relocate only that
    outside strip before the usual facing transform.
    """
    w, h = surface.get_size()
    margin = round(w * idle.get_bounding_rect().left / idle.get_width())
    if margin <= 0 or margin * 2 >= w:
        return surface
    rect = pygame.Rect(0, 0, margin, h)
    flash = pygame.transform.flip(surface.subsurface(rect), True, False)
    result = surface.copy()
    result.fill((0, 0, 0, 0), rect)
    result.blit(flash, (w - margin, 0))
    return result


def sprite_rect(surface, center, reference_size, anchor):
    """Keep the authored pivot fixed when clips have different canvas sizes."""
    ax, ay = anchor
    rw, rh = reference_size
    w, h = surface.get_size()
    return surface.get_rect(topleft=(
        round(center[0] + (ax - .5) * rw - ax * w),
        round(center[1] + (ay - .5) * rh - ay * h),
    ))


def _padded(surface, size, anchor):
    canvas = pygame.Surface(size, pygame.SRCALPHA, 32)
    ax, ay = anchor
    canvas.blit(surface, (round(ax * (size[0] - surface.get_width())),
                          round(ay * (size[1] - surface.get_height()))))
    return canvas


def _blend(old, new, amount, anchor):
    """Blend premultiplied colors so overlapping bodies do not fade away."""
    if amount <= 0.0:
        return old
    if amount >= 1.0:
        return new
    size = (max(old.get_width(), new.get_width()),
            max(old.get_height(), new.get_height()))
    a, b = _padded(old, size, anchor), _padded(new, size, anchor)
    aa = pygame.surfarray.array_alpha(a).astype(np.float32) / 255.0
    ba = pygame.surfarray.array_alpha(b).astype(np.float32) / 255.0
    wa, wb = aa * (1.0 - amount), ba * amount
    alpha = wa + wb
    rgb = (pygame.surfarray.array3d(a) * wa[:, :, None]
           + pygame.surfarray.array3d(b) * wb[:, :, None])
    rgb /= np.maximum(alpha[:, :, None], 1e-6)
    result = pygame.Surface(size, pygame.SRCALPHA, 32)
    pygame.surfarray.blit_array(result, np.clip(rgb, 0, 255).astype(np.uint8))
    pixels = pygame.surfarray.pixels_alpha(result)
    pixels[:] = np.clip(alpha * 255, 0, 255).astype(np.uint8)
    del pixels
    return result


def transition_sprite(enemy, surface, clip, clock, anchor, size_token, *,
                      animation_state=None, elapsed=None, form=None, protected=False):
    """Blend only clip changes, using the simulation clock so pauses freeze it."""
    if clock is None:
        return surface
    if elapsed is None:
        elapsed = float(getattr(enemy, "boss_anim_elapsed", 0.0))
    if animation_state is None:
        animation_state = getattr(enemy, "boss_anim_state", "")
    state = getattr(enemy, "_visual_sprite_transition", None)
    if (state is None or state["size"] != size_token or state.get("form") != form
            or (protected and not state.get("protected", False))
            or clock < state["time"] or clock - state["time"] > .2):
        state = {"clip": clip, "time": clock, "elapsed": elapsed, "form": form,
                 "protected": protected,
                 "size": size_token, "shown": surface, "source": None}
        enemy._visual_sprite_transition = state
        return surface

    restarted = (clip == state["clip"] and animation_state == "attack"
                 and elapsed + .025 < state["elapsed"])
    if clip != state["clip"] or restarted:
        state["source"] = state["shown"]
        state["start"] = clock
        state["duration"] = .045 if animation_state == "attack" else .075

    source = state["source"]
    shown = surface
    if source is not None:
        t = min(1.0, max(0.0, (clock - state["start"]) / state["duration"]))
        if t < 1.0:
            t = t * t * (3.0 - 2.0 * t)
            shown = _blend(source, surface, t, anchor)
        else:
            state["source"] = None
    state.update(clip=clip, time=clock, elapsed=elapsed, shown=shown, protected=protected)
    return shown


def hit_flash_sprite(surface, remaining):
    """Tint a runtime copy while preserving the original sprite's alpha."""
    if remaining <= 0:
        return surface
    strength = min(1., remaining / .15)
    result = surface.copy()
    result.fill((round(42 * strength), round(48 * strength), round(58 * strength), 0),
                special_flags=pygame.BLEND_RGBA_ADD)
    return result
