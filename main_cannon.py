"""Projectile patterns for the ship's single main cannon."""
from dataclasses import dataclass


@dataclass(frozen=True)
class CannonType:
    name: str
    projectile_angles: tuple[float, ...]


# The existing Mehrfachlauf skill changes the firing pattern of the one
# installed cannon. Angles are offsets in degrees around its aim direction.
CANNON_TYPES = (
    CannonType("standard", (0.,)),
    CannonType("double", (-2., 2.)),
    CannonType("triple", (-4., 0., 4.)),
)


def cannon_type(multilauf_level):
    return CANNON_TYPES[max(0, min(len(CANNON_TYPES) - 1, int(multilauf_level)))]
