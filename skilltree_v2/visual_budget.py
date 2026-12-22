"""Cosmetic rendering limits. Combat events and persistent indicators are untouched."""

COSMETIC = frozenset(("muzzle",))


def visible_particles(particles, reduced):
    """Limit drawn cosmetic particles without modifying the simulation."""
    return particles[-24:] if reduced else particles


def visible_effects(effects, reduced, kind):
    if not reduced:
        return effects
    # Keep every meaningful state change, and the newest four decorative cues.
    decorative = [i for i, effect in enumerate(effects) if kind(effect) in COSMETIC]
    keep = set(decorative[-4:])
    return [effect for i, effect in enumerate(effects) if kind(effect) not in COSMETIC or i in keep]
