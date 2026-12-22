"""Incoming PvE damage tuning. Values are applied once at their source."""

# Relative to the pre-balance boss base damage. Existing attack-specific
# multipliers and the existing phase increase remain in effect.
BOSS_BASE_SCALE = 4.0
# The first two encounters have no earlier sector in which to earn upgrades.
# Full PvE fights at their unlock levels failed even with timed shield use.
BOSS_ENCOUNTER_SCALES = {(1, 5): 0.40, (1, 10): 0.50}
# Later boss encounters use their archetype's damage reference. The last three
# sectors increase the boss curve independently of the normal-enemy curve.
BOSS_LATE_CAMPAIGN_MULT = {13: 3.85, 14: 4.25, 15: 4.65}
# Later encounters retain part of the old slot baseline to avoid abrupt jumps
# when restoring the archetype-specific damage values.
BOSS_ARCHETYPE_REFERENCE_WEIGHT = 0.5
# These forms have lower measured stationary-target pressure than their first
# forms because their attack sets contain fewer damaging contacts.
BOSS_PHASE_FORM_FACTORS = {"primordial_serpent": 1.20, "shadow_weave": 1.20,
                           "spire_walker": 1.20}


def late_boss_base_damage(slot_reference, archetype_reference):
    return (slot_reference * (1.0 - BOSS_ARCHETYPE_REFERENCE_WEIGHT)
            + archetype_reference * BOSS_ARCHETYPE_REFERENCE_WEIGHT)
BOSS_PHASE_BASE = 1.15
BOSS_PHASE_ESCALATION = 1.20

# Multi-contact actions retain their individual contact windows and receive
# the base increase per hit. Their total exposure is checked in the audit.
BOSS_KIND_SCALE = {
    "projectile": 1.0,
    "contact": 1.125,
    "dive": 1.125,
    "teleport": 1.125,
    "dash": 1.0,
    "ground": 1.25,
    "beam": 1.125,
}
HEAVY_ATTACKS = frozenset({
    "dreadmaw_discharge", "dreadmaw_p2_discharge", "spire_bolt",
    "spire_p2_discharge", "lich_soul",
})

# Body-contact attacks now close the distance and reliably hit a stationary
# target. Reduce their per-hit pressure, particularly the rushing attacks.
NORMAL_CONTACT_SCALE = 0.85
NORMAL_RUSH_SCALE = 0.80
NORMAL_RUSH = frozenset({"hive", "husk", "wraith"})


def normal_hit_damage(kind, damage):
    if kind in NORMAL_RUSH:
        scale = NORMAL_RUSH_SCALE
    elif kind in {"carrier", "shard"}:
        scale = 1.0
    else:
        scale = NORMAL_CONTACT_SCALE
    return max(1, round(damage * scale))


def boss_base_scale(campaign_id, stage_id):
    return BOSS_ENCOUNTER_SCALES.get((int(campaign_id), int(stage_id)), BOSS_BASE_SCALE)


def boss_campaign_mult(campaign_id, default):
    return BOSS_LATE_CAMPAIGN_MULT.get(int(campaign_id), float(default))


def boss_hit_scale(kind, key="", multiple=False):
    # A sequence with several contacts must not also receive the heavy bonus.
    if multiple:
        return 1.0
    if key in HEAVY_ATTACKS:
        return 1.25
    return BOSS_KIND_SCALE.get(kind, 1.0)


def phase_damage_multiplier(kind=None):
    return BOSS_PHASE_BASE * BOSS_PHASE_ESCALATION * BOSS_PHASE_FORM_FACTORS.get(kind, 1.0)


def legacy_boss_effect_scale(enraged=False, base_scale=None):
    scale = BOSS_BASE_SCALE if base_scale is None else base_scale
    return scale * BOSS_KIND_SCALE["ground"] * (
        BOSS_PHASE_ESCALATION if enraged else 1.0)
