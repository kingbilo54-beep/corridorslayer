"""Authored boss action timelines. Frame numbers are zero-based, end-exclusive.

The same clock selects the body frame and opens the damage window. A phase
must have an explicit entry; there is no fallback to the legacy attack table.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class BossSequence:
    key: str
    clip: str
    kind: str
    frames: int = 16
    fps: float = 12.0
    first: int = 0
    active_start: int = 7
    active_end: int = 11
    end: int | None = None
    projectile: str = ""
    fx: str = ""
    impact_fx: str = ""
    strike: str = "front"
    hits: tuple[int, ...] = ()
    releases: tuple[int, ...] = ()

    @property
    def last(self):
        return self.frames if self.end is None else self.end

    @property
    def duration(self):
        return (self.last - self.first) / self.fps

    def frame(self, elapsed):
        return min(self.last - 1, self.first + max(0, int(elapsed * self.fps)))

    def stage(self, elapsed):
        frame = self.frame(elapsed)
        if elapsed >= self.duration:
            return "complete"
        if frame < self.active_start:
            return "prepare"
        if frame < self.active_end:
            return "active"
        return "recovery"


def seq(key, clip, kind, **kwargs):
    return BossSequence(key, clip, kind, **kwargs)


# Separate body clips where the source set supplies matching preparation or
# recovery. Unlisted stages use the corresponding part of the attack sheet.
SUPPORT_CLIPS = {
    "astral_lances": ("", "recovery"),
    "centaur_charge": ("", "recovery"),
    "centaur_sweep": ("", "recovery"),
    "talon_dive": ("anticipation", "landing"),
    "wing_sweep": ("", "recovery"),
    "talon_sweep": ("", "recovery"),
    "dreadmaw_bite": ("anticipation", "recovery"),
    "dreadmaw_claw": ("anticipation", "recovery"),
    "dreadmaw_slam": ("anticipation", "recovery"),
    "dreadmaw_discharge": ("anticipation", "recovery"),
    "blade_slash_1": ("", "recovery"),
    "blade_slash_2": ("", "recovery"),
    "piercing_attack": ("", "recovery"),
    "cross_slash": ("", "recovery"),
    "mantis_combo": ("", "recovery"),
    "mantis_counter": ("", "recovery"),
    "lich_bite": ("roar", "recovery"),
    "lich_claw": ("", "recovery"),
    "lich_tail": ("", "recovery"),
    "lich_dive": ("dive_prepare", "recovery"),
    "lich_breath": ("necrotic_breath_prepare", "necrotic_breath_recovery"),
    "lich_soul": ("roar", "recovery"),
    "ice_bite": ("roar", "recovery"),
    "ice_claw": ("", "recovery"),
    "ice_tail": ("", "recovery"),
    "ice_breath": ("roar", "recovery"),
    "ice_beam": ("roar", "recovery"),
}


def visual_clip(action, elapsed):
    if action.kind == "teleport":
        frame = action.frame(elapsed)
        prefix = "phase2_" if action.key.startswith("void_p2") else ""
        if frame < 3 or frame >= action.last - 3:
            return prefix + ("teleport_out" if frame < 3 else "teleport_in")
        if frame < 6 or frame >= action.last - 6:
            return prefix + ("teleport_in" if frame < 6 else "teleport_out")
    prepare, recovery = SUPPORT_CLIPS.get(action.key, ("", ""))
    stage = action.stage(elapsed)
    if stage == "prepare" and prepare:
        return prepare
    if stage == "recovery" and recovery:
        return recovery
    return action.clip


def visual_frame(action, elapsed, clip, count):
    stage = action.stage(elapsed)
    if action.kind == "teleport" and clip in ("teleport_in", "teleport_out",
                                               "phase2_teleport_in", "phase2_teleport_out"):
        frame = action.frame(elapsed)
        start = (0 if frame < 3 else 3 if frame < 6 else
                 action.last - 6 if frame < action.last - 3 else action.last - 3)
        return min(count - 1, max(0, int((frame - start) * count / 3)))
    if clip != action.clip:
        frame = action.first + elapsed * action.fps
        if stage == "prepare":
            progress = (frame - action.first) / max(1, action.active_start-action.first)
        else:
            progress = (frame-action.active_end) / max(1, action.last-action.active_end)
        return min(count-1, max(0, int(progress * count)))
    return min(count-1, action.frame(elapsed))


# Phase two is listed separately. Centaur and Gryphon retain their configured
# actions, but the renderer keeps the second-form body when action art is absent.
BOSS_SEQUENCES = {
    "dragon": {
        1: (
            seq("ice_bite", "bite", "contact"),
            seq("ice_claw", "claw_attack", "contact"),
            seq("ice_tail", "tail_whip", "contact", frames=24, strike="tail",
                active_start=10, active_end=16),
            seq("ice_breath", "ice_breath", "beam", active_start=5, active_end=12,
                fx="ice_breath", impact_fx="ice_breath_impact"),
            seq("ice_beam", "ice_beam", "beam", active_start=6, active_end=12,
                fx="ice_beam", impact_fx="ice_beam_impact"),
        ),
    },
    "astral_centaur": {
        1: (
            seq("astral_lances", "ranged_attack", "projectile", projectile="astral_lance"),
            seq("centaur_charge", "charge_attack", "contact"),
            seq("centaur_sweep", "meele_attack", "contact"),
        ),
        2: (
            seq("astral_lances", "ranged_attack", "projectile", projectile="astral_lance"),
            seq("centaur_charge", "charge_attack", "contact"),
            seq("centaur_sweep", "meele_attack", "contact"),
        ),
    },
    "colossal_armadillo": {
        # Phase one uses the existing dedicated curl/roll/recovery controller.
        1: (),
        2: (seq("armadillo_shell_bash", "phase2_attack", "contact", active_start=7,
                active_end=10),),
    },
    "corrupted_gryphon": {
        1: (
            seq("talon_dive", "dive_attack", "dive", active_start=8, active_end=12),
            seq("wing_sweep", "attack2", "contact", strike="wing", active_start=7, active_end=11),
            seq("talon_sweep", "attack1", "contact", active_start=7, active_end=11),
        ),
        2: (
            seq("talon_dive", "dive_attack", "dive", active_start=8, active_end=12),
            seq("wing_sweep", "attack2", "contact", strike="wing", active_start=7, active_end=11),
            seq("talon_sweep", "attack1", "contact", active_start=7, active_end=11),
        ),
    },
    "dreadmaw_behemoth": {
        1: (
            seq("dreadmaw_bite", "bite_attack", "contact", active_start=6, active_end=10),
            seq("dreadmaw_claw", "claw_attack", "contact"),
            seq("dreadmaw_slam", "ground_attack", "ground", active_start=8, active_end=10),
            seq("dreadmaw_discharge", "energy_discharge", "projectile",
                projectile="energy_wave", fx="dreadmaw_wave", impact_fx="dreadmaw_impact"),
        ),
        2: (
            seq("dreadmaw_p2_slam", "phase2_attack", "ground", frames=32, first=0,
                active_start=15, active_end=19, end=20),
            seq("dreadmaw_p2_discharge", "phase2_attack", "projectile", frames=32,
                first=20, active_start=24, active_end=28, projectile="energy_wave",
                fx="dreadmaw_wave", impact_fx="dreadmaw_impact"),
        ),
    },
    "obsidian_mantis": {
        1: (
            seq("blade_slash_1", "blade_slash_1", "contact", active_start=6,
                active_end=9, fx="mantis_blade"),
            seq("blade_slash_2", "blade_slash_2", "contact", active_start=5,
                active_end=12, hits=(5, 10), fx="mantis_blade"),
            seq("piercing_attack", "piercing_attack", "contact", active_start=7, active_end=10),
            seq("cross_slash", "cross_slash", "contact", frames=24, active_start=10,
                active_end=16, fx="mantis_cross"),
            seq("mantis_combo", "blade_combo", "contact", frames=32, active_start=6,
                active_end=24, hits=(6, 14, 22), fx="mantis_blade"),
            seq("mantis_dash", "dash", "dash", frames=24, active_start=6, active_end=16),
        ),
        2: (
            seq("mantis_p2_slash", "phase2_attack", "contact", frames=32,
                active_start=8, active_end=25, hits=(8, 12, 20), fx="mantis_cross"),
            seq("mantis_p2_dash", "phase2_dash", "dash", frames=24,
                active_start=6, active_end=16),
        ),
    },
    "void_lurker": {
        # The first form has no authored new body set. Its existing controller
        # remains in charge until the Lich transformation completes.
        2: (
            seq("lich_bite", "bite_attack", "contact"),
            seq("lich_claw", "claw_attack", "contact"),
            seq("lich_tail", "tail_whip", "contact", frames=24, strike="tail",
                active_start=10, active_end=16),
            seq("lich_dive", "dive_attack", "dive", frames=24,
                active_start=11, active_end=17),
            seq("lich_breath", "necrotic_breath_attack", "beam",
                active_start=4, active_end=12, fx="lich_breath"),
            seq("lich_soul", "soul_projectile_attack", "projectile",
                projectile="soul_orb", fx="lich_soul", impact_fx="lich_impact"),
        ),
    },
}

# The counter is released only by an intercepted cannon round.
MANTIS_COUNTER = seq("mantis_counter", "counter_attack", "contact", frames=24,
                     active_start=7, active_end=11, fx="mantis_blade")


# Dedicated sets use their own phase-specific body clips and effects.
BOSS_SEQUENCES["lich_dragon"] = {
    1: BOSS_SEQUENCES["void_lurker"][2],
    2: (seq("lich_p2_attack", "phase2_attack", "contact", frames=32,
            active_start=12, active_end=20),),
}
SUPPORT_CLIPS.update({
    "serpent_breath": ("energy_breath_prepare", "energy_breath_recovery"),
    "serpent_bolt": ("", "recovery"), "serpent_bite": ("", "recovery"),
    "serpent_double": ("", "recovery"), "serpent_tail": ("", "recovery"),
    "serpent_coil": ("coil_prepare", "recovery"),
    "web_shot": ("web_shot_prepare", "recovery"),
    "web_barrage": ("web_shot_prepare", "recovery"),
    "web_ambush": ("ambush_prepare", "recovery"),
    "web_fang": ("", "recovery"), "web_leg": ("", "recovery"),
    "web_combo": ("", "recovery"),
    "spire_beam": ("beam_charge", "beam_recovery"),
    "spire_melee": ("", "recovery"), "spire_bolt": ("", "recovery"),
    "spire_barrage": ("", "recovery"), "spire_stomp": ("", "recovery"),
    "spire_p2_beam": ("phase2_beam_charge", "phase2_beam_recovery"),
    "void_bolt": ("void_projectile_prepare", "recovery"),
    "void_beam": ("void_beam_prepare", "void_beam_recovery"),
    "void_p2_beam": ("phase2_beam_prepare", "phase2_beam_recovery"),
    "void_p2_rift": ("", "phase2_recovery"),
    "void_p2_beam": ("phase2_beam_prepare", "phase2_beam_recovery"),
    "void_p2_combo": ("", "phase2_recovery"),
})
BOSS_SEQUENCES.update({
    "primordial_serpent": {
        1: (
            seq("serpent_bite", "bite_attack", "contact", active_start=7, active_end=10),
            seq("serpent_double", "double_bite", "contact", frames=24,
                active_start=7, active_end=19, hits=(7, 16)),
            seq("serpent_tail", "tail_whip", "contact", frames=24, strike="tail",
                active_start=10, active_end=15),
            seq("serpent_coil", "coil_strike", "contact", frames=24,
                active_start=10, active_end=16),
            seq("serpent_breath", "energy_breath_attack", "beam", active_start=4,
                active_end=12, fx="serpent_beam", impact_fx="serpent_impact"),
            seq("serpent_bolt", "energy_projectile_attack", "projectile",
                projectile="serpent_bolt", fx="serpent_projectile", impact_fx="serpent_impact"),
        ),
        2: (seq("serpent_p2_discharge", "phase2_attack", "beam", frames=32,
                active_start=9, active_end=23, fx="serpent_beam", impact_fx="serpent_impact"),),
    },
    "shadow_weave": {
        1: (
            seq("web_ambush", "ambush_attack", "dive", frames=24, active_start=9, active_end=15),
            seq("web_fang", "fang_attack", "contact"),
            seq("web_leg", "leg_pierce_attack", "contact"),
            seq("web_combo", "leg_combo", "contact", frames=32,
                active_start=7, active_end=25, hits=(7, 15, 23)),
            seq("web_shot", "web_shot_attack", "projectile", projectile="web",
                fx="web_projectile", impact_fx="web_impact"),
            seq("web_barrage", "web_barrage", "projectile", frames=24,
                active_start=11, active_end=16, projectile="web",
                fx="web_projectile", impact_fx="web_impact"),
        ),
        2: (seq("web_p2_attack", "phase2_attack", "contact", frames=32,
                active_start=10, active_end=18, end=28),),
    },
    "spire_walker": {
        1: (
            seq("spire_melee", "heavy_melee_attack", "contact", frames=24,
                active_start=10, active_end=15),
            seq("spire_bolt", "energy_projectile_attack", "projectile",
                projectile="spire_bolt", fx="spire_projectile", impact_fx="spire_impact"),
            seq("spire_barrage", "energy_barrage", "projectile", frames=32,
                active_start=8, active_end=26, releases=(8, 16, 24), projectile="spire_bolt",
                fx="spire_projectile", impact_fx="spire_impact"),
            seq("spire_beam", "beam_attack", "beam", frames=24, active_start=5,
                active_end=18, fx="spire_beam", impact_fx="spire_impact"),
            seq("spire_stomp", "heavy_stomp", "ground", frames=24, active_start=12,
                active_end=15, fx="spire_shockwave"),
        ),
        2: (
            seq("spire_p2_beam", "phase2_beam_attack", "beam", frames=24,
                active_start=5, active_end=18, fx="spire_p2_beam", impact_fx="spire_impact"),
            seq("spire_p2_discharge", "phase2_attack", "projectile", frames=32,
                active_start=10, active_end=17, projectile="spire_bolt",
                fx="spire_projectile", impact_fx="spire_impact"),
        ),
    },
    "void_lurker": {
        1: (
            seq("void_melee", "melee_attack", "contact", active_start=7, active_end=10),
            seq("void_combo", "melee_combo", "contact", frames=32, active_start=6,
                active_end=24, hits=(6, 14, 22)),
            seq("void_teleport", "teleport_attack", "teleport", frames=24,
                active_start=14, active_end=18),
            seq("void_bolt", "void_projectile_attack", "projectile", active_start=7,
                active_end=11, projectile="void_bolt", fx="void_projectile", impact_fx="void_impact"),
            seq("void_beam", "void_beam_attack", "beam", frames=24, active_start=4,
                active_end=20, fx="void_beam", impact_fx="void_impact"),
            seq("void_rift", "dimensional_rift_cast", "ground", frames=24,
                active_start=15, active_end=19, fx="void_rift"),
            seq("void_gravity", "gravity_distortion_cast", "ground", frames=24,
                active_start=15, active_end=19, fx="void_gravity"),
        ),
        2: (
            seq("void_p2_combo", "phase2_attack", "contact", frames=32,
                active_start=9, active_end=23, hits=(9, 13, 21)),
            seq("void_p2_teleport", "phase2_teleport_attack", "teleport", frames=24,
                active_start=14, active_end=18),
            seq("void_p2_beam", "phase2_beam_attack", "beam", frames=24,
                active_start=4, active_end=20, fx="void_p2_beam", impact_fx="void_impact"),
            seq("void_p2_rift", "phase2_rift_cast", "ground", frames=24,
                active_start=15, active_end=19, fx="void_p2_rift"),
        ),
    },
})


def owns_sequences(enemy):
    return (getattr(enemy, "is_boss", False)
            and enemy.enemy_type != "spire_walker"
            and getattr(enemy, "boss_phase", 1) in BOSS_SEQUENCES.get(enemy.enemy_type, {}))


def sequence_asset(enemy):
    return enemy.enemy_type


def sequences_for(enemy):
    return BOSS_SEQUENCES.get(enemy.enemy_type, {}).get(getattr(enemy, "boss_phase", 1), ())


def current_sequence(enemy):
    key = getattr(enemy, "boss_sequence_key", "")
    if enemy.enemy_type == "obsidian_mantis" and key == "mantis_counter":
        return MANTIS_COUNTER
    return next((s for s in sequences_for(enemy) if s.key == key), None)
