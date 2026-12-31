"""Visual-only effects attached to authored boss actions."""
from functools import lru_cache
from pathlib import Path
import pygame
import mobile_assets

ROOT = Path(__file__).parent / "new_enemy_asstes"
SHEETS = {
    "dreadmaw_wave": ("dreadmaw_behemoth/effects/energy_discharge_wave_fx.png", 4, 4),
    "dreadmaw_impact": ("dreadmaw_behemoth/effects/energy_discharge_impact_fx.png", 4, 4),
    "dreadmaw_drain_beam": ("dreadmaw_behemoth/effects/life_drain_beam_fx.png", 4, 4),
    "dreadmaw_drain_ship": ("dreadmaw_behemoth/effects/life_drain_ship_fx.png", 4, 4),
    "mantis_blade": ("obsidian_mantis/effects/fx_blade_slash.png", 4, 4),
    "mantis_cross": ("obsidian_mantis/effects/fx_cross_slash.png", 4, 4),
    "mantis_impact": ("obsidian_mantis/effects/fx_blade_impact.png", 4, 4),
    "lich_breath": ("lich_dragon/effects/fx_necrotic_breath.png", 6, 4),
    "lich_soul": ("lich_dragon/effects/fx_soul_projectile.png", 4, 4),
    "lich_impact": ("lich_dragon/effects/fx_soul_impact.png", 4, 4),
    "ice_breath": ("ice_dragon/effects/ice_breath_beam_fx.png", 4, 4),
    "ice_beam": ("ice_dragon/effects/ice_ream_beam_fx.png.png", 4, 4),
    "ice_breath_impact": ("ice_dragon/effects/ice_breath_impact_fx.png", 4, 4),
    "ice_beam_impact": ("ice_dragon/effects/ice_beam_impact_fx.png", 4, 4),
}

SHEETS.update({
    "serpent_beam": ("primordial_serpent/effects/fx_primordial_beam.png", 6, 4),
    "serpent_projectile": ("primordial_serpent/effects/fx_primordial_projectile.png", 4, 4),
    "serpent_impact": ("primordial_serpent/effects/fx_primordial_impact.png", 4, 4),
    "serpent_regeneration": ("primordial_serpent/effects/fx_regeneration_pulse.png", 6, 4),
    "web_projectile": ("shadow_weave_arachnid/effects/fx_web_projectile.png", 4, 4),
    "web_impact": ("shadow_weave_arachnid/effects/fx_web_impact.png", 6, 4),
    "shadow_projectile": ("shadow_weave_arachnid/effects/fx_shadow_projectile.png", 4, 4),
    "shadow_impact": ("shadow_weave_arachnid/effects/fx_shadow_impact.png", 4, 4),
    "shadow_portal": ("shadow_weave_arachnid/effects/fx_shadow_portal.png", 6, 4),
    "shadow_eruption": ("shadow_weave_arachnid/effects/fx_shadow_eruption.png", 6, 4),
    "spire_beam": ("spire_walker/effects/fx_primary_beam.png", 6, 4),
    "spire_p2_beam": ("spire_walker/effects/fx_phase2_beam.png", 6, 4),
    "spire_projectile": ("spire_walker/effects/fx_energy_projectile.png", 4, 4),
    "spire_impact": ("spire_walker/effects/fx_energy_impact.png", 4, 4),
    "spire_shockwave": ("spire_walker/effects/fx_ground_shockwave.png", 6, 4),
    "spire_generator": ("spire_walker/effects/fx_generator_destruction.png", 6, 4),
    "spire_overload": ("spire_walker/effects/fx_reactor_overload.png", 8, 4),
    "void_projectile": ("void_lurker/effects/fx_void_projectile.png", 4, 4),
    "void_impact": ("void_lurker/effects/fx_void_impact.png", 4, 4),
    "void_beam": ("void_lurker/effects/fx_void_beam.png", 6, 4),
    "void_p2_beam": ("void_lurker/effects/fx_phase2_void_beam.png", 6, 4),
    "void_portal": ("void_lurker/effects/fx_teleport_portal.png", 6, 4),
    "void_rift": ("void_lurker/effects/fx_dimensional_rift.png", 8, 4),
    "void_gravity": ("void_lurker/effects/fx_gravity_distortion.png", 6, 4),
    "void_p2_rift": ("void_lurker/effects/fx_phase2_rift.png", 8, 4),
    "void_collapse": ("void_lurker/effects/fx_dimensional_collapse.png", 8, 4),
})


@lru_cache(maxsize=12)
def frames(key):
    from PIL import Image
    path, cols, rows = SHEETS[key]
    with Image.open(mobile_assets.source(ROOT / path)) as source:
        image = source.convert("RGBA")
        result = []
        for i in range(cols * rows):
            x, y = i % cols, i // cols
            cell = image.crop((round(x * image.width / cols), round(y * image.height / rows),
                               round((x+1) * image.width / cols),
                               round((y+1) * image.height / rows)))
            if key == "dreadmaw_wave":
                # This export contains a translucent neutral matte. Remove
                # it from the runtime copy while preserving the green wave.
                import numpy as np
                rgba = np.array(cell)
                rgb = rgba[:, :, :3].astype(np.int16)
                chroma = rgb.max(axis=2) - rgb.min(axis=2)
                rgba[:, :, 3] = (rgba[:, :, 3] *
                    np.clip((chroma - 6) / 18., 0., 1.)).astype(np.uint8)
                cell = Image.fromarray(rgba)
            result.append(pygame.image.frombytes(cell.tobytes(), cell.size, "RGBA"))
    return tuple(result)


# V3 aliases retain the combat event keys used by existing encounters.
V3_EFFECTS = {
    "astral_lance": ("astral_centaur", "astral_lance"),
    "interceptor_laser": ("interceptor", "laser"),
    "interceptor_plasma": ("interceptor", "plasma"),
    "brute_rocket": ("brute", "rocket"),
    "brute_plasma": ("brute", "plasma_ring"),
    "dreadmaw_wave": ("dreadmaw_behemoth", "dreadmaw_wave"),
    "dreadmaw_impact": ("dreadmaw_behemoth", "dreadmaw_impact"),
    "dreadmaw_drain_beam": ("dreadmaw_behemoth", "life_drain_beam_fx"),
    "dreadmaw_drain_ship": ("dreadmaw_behemoth", "life_drain_ship_fx"),
    "dreadmaw_absorption": ("dreadmaw_behemoth", "absorption_vortex"),
    "mantis_blade": ("obsidian_mantis", "mantis_blade"),
    "mantis_cross": ("obsidian_mantis", "mantis_cross"),
    "mantis_impact": ("obsidian_mantis", "mantis_cross"),
    "ice_breath": ("dragon", "ice_breath"),
    "ice_breath_impact": ("dragon", "ice_breath_impact"),
    "ice_beam": ("dragon", "ice_beam"),
    "ice_beam_impact": ("dragon", "ice_beam_impact"),
    "serpent_beam": ("primordial_serpent", "serpent_beam"),
    "serpent_projectile": ("primordial_serpent", "serpent_projectile"),
    "serpent_impact": ("primordial_serpent", "serpent_impact"),
    "web_projectile": ("shadow_weave", "web_projectile"),
    "web_impact": ("shadow_weave", "web_impact"),
    "spire_beam": ("spire_walker", "spire_beam"),
    "spire_p2_beam": ("spire_walker", "spire_p2_beam"),
    "spire_projectile": ("spire_walker", "spire_projectile"),
    "spire_impact": ("spire_walker", "spire_impact"),
    "spire_shockwave": ("spire_walker", "spire_shockwave"),
    "spire_generator": ("spire_walker", "spire_impact"),
    "spire_overload": ("spire_walker", "spire_shockwave"),
    "void_projectile": ("void_lurker", "void_projectile"),
    "void_impact": ("void_lurker", "void_impact"),
    "void_beam": ("void_lurker", "void_beam"),
    "void_p2_beam": ("void_lurker", "void_p2_beam"),
    "void_rift": ("void_lurker", "void_rift"),
    "void_gravity": ("void_lurker", "void_gravity"),
    "void_p2_rift": ("void_lurker", "void_p2_rift"),
    "void_portal": ("void_lurker", "void_rift"),
    "void_collapse": ("void_lurker", "void_p2_rift"),
}

_PROJECTILE_V3 = {
    "astral_centaur": {"astral_lance": "astral_lance"},
    "interceptor": {"laser": "interceptor_laser", "plasma": "interceptor_plasma"},
    "brute": {"rocket": "brute_rocket", "plasma": "brute_plasma"},
}


def projectile_key(projectile, owner):
    if not owner:
        return ""
    return _PROJECTILE_V3.get(owner.enemy_type, {}).get(projectile.projectile_type, "")


@lru_cache(maxsize=24)
def visual_frames(key):
    if key in V3_EFFECTS:
        from boss_v3_art import effect_frames
        result = effect_frames(*V3_EFFECTS[key])
        if result:
            return result
    return frames(key) if key in SHEETS else ()


@lru_cache(maxsize=256)
def _scaled(key, frame, width, height, angle, right):
    image = visual_frames(key)[frame]
    image = pygame.transform.smoothscale(image, (width, height))
    if right:
        image = pygame.transform.flip(image, True, False)
    if angle:
        image = pygame.transform.rotate(image, angle)
    return image


def draw(surface, key, center, size, progress, *, right=False, angle=0):
    images = visual_frames(key)
    if not images:
        return
    count = len(images)
    index = min(count - 1, max(0, int(progress * count)))
    image = _scaled(key, index, max(2, round(size[0])), max(2, round(size[1])),
                    round(angle / 5) * 5, right)
    surface.blit(image, image.get_rect(center=(round(center[0]), round(center[1]))))
