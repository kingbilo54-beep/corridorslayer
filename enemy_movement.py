"""Central, delta-time driven locomotion profiles for campaign enemies.

Combat owns position and collision coordinates.  This module supplies only
locomotion tuning and small integration helpers; it has no rendering,
damage, attack, or progression rules.
"""

from __future__ import annotations

import math


# Profile values describe the whole-body path, not synthetic limb animation.
# `bob_amp` is deliberately small for grounded bodies; flyers/void entities
# may use a larger vertical drift.  `approach_tau` smooths starts/stops.
MOVEMENT_PROFILES = {
    # Twelve campaign roster entries. Their established ENEMY_BEHAVIOR bob
    # and sway values remain the source of their path shape.
    "skitter": {"kind": "scuttling", "approach_tau": .12,
                "bob_amp": 9.0, "bob_f": 2.3, "sway_amp": 6.0, "sway_f": 2.0},
    "lancer": {"kind": "cruising", "approach_tau": .24,
               "bob_amp": 5.0, "bob_f": 1.1, "sway_amp": 4.0, "sway_f": 1.0},
    "interceptor": {"kind": "fighter_flight", "approach_tau": .14,
                    "bob_amp": 7.0, "bob_f": 2.0, "sway_amp": 10.0, "sway_f": 2.6},
    "shard": {"kind": "erratic_flight", "approach_tau": .10,
              "bob_amp": 14.0, "bob_f": 3.4, "sway_amp": 10.0, "sway_f": 3.0},
    "eye": {"kind": "stationary_hover", "approach_tau": .22,
            "bob_amp": 5.0, "bob_f": 1.5, "sway_amp": 6.0, "sway_f": 1.4},
    "husk": {"kind": "direct_charge", "approach_tau": .10,
             "bob_amp": 4.0, "bob_f": 1.0, "sway_amp": 3.0, "sway_f": .7},
    "carrier": {"kind": "heavy_flight", "approach_tau": .40,
                "bob_amp": 3.0, "bob_f": .8, "sway_amp": 2.0, "sway_f": .6},
    "stalker": {"kind": "stalking", "approach_tau": .18,
                "bob_amp": 8.0, "bob_f": 2.6, "sway_amp": 8.0, "sway_f": 2.4},
    "medusa": {"kind": "hovering", "approach_tau": .22,
               "bob_amp": 6.0, "bob_f": 1.3, "sway_amp": 4.0, "sway_f": .9},
    "crystal": {"kind": "levitating_construct", "approach_tau": .28,
                "bob_amp": 3.0, "bob_f": .8, "sway_amp": 2.0, "sway_f": .6},
    "hive": {"kind": "swarm_carrier", "approach_tau": .22,
             "bob_amp": 5.0, "bob_f": .9, "sway_amp": 3.0, "sway_f": .8},
    "wraith": {"kind": "phase_dash", "approach_tau": .10,
               "bob_amp": 6.0, "bob_f": 1.8, "sway_amp": 6.0, "sway_f": 1.6},
    "bomber": {"kind": "heavy_flight", "approach_tau": .36,
               "bob_amp": 4.0, "bob_f": .9, "sway_amp": 3.0, "sway_f": .8},
    "frigate": {"kind": "heavy_flight", "approach_tau": .42,
                "bob_amp": 5.0, "bob_f": 1.0, "sway_amp": 5.0, "sway_f": 1.1},
    "destroyer": {"kind": "heavy_flight", "approach_tau": .50,
                  "bob_amp": 3.0, "bob_f": .7, "sway_amp": 2.0, "sway_f": .5},

    # Campaign bosses: restrained body drift appropriate to their silhouette.
    "brute": {"kind": "heavy_mechanical", "approach_tau": .48,
              "bob_amp": 2.5, "bob_f": .55, "sway_amp": 1.0, "sway_f": .3},
    "dragon": {"kind": "winged_flight", "approach_tau": .24,
               "bob_amp": 16.0, "bob_f": .50, "sway_amp": 3.0, "sway_f": .32},
    "astral_centaur": {"kind": "grounded_quadruped", "approach_tau": .32,
                       "bob_amp": 3.5, "bob_f": .62, "sway_amp": 2.0, "sway_f": .35},
    "colossal_armadillo": {"kind": "armored_roller", "approach_tau": .62,
                           "bob_amp": 2.0, "bob_f": .38, "sway_amp": .8, "sway_f": .22},
    "corrupted_gryphon": {"kind": "winged_glide", "approach_tau": .26,
                           "bob_amp": 15.0, "bob_f": .64, "sway_amp": 6.0, "sway_f": .48},
    "dreadmaw_behemoth": {"kind": "heavy_quadruped", "approach_tau": .60,
                          "bob_amp": 2.5, "bob_f": .46, "sway_amp": 1.0, "sway_f": .24},
    "obsidian_mantis": {"kind": "precise_mechanical_stride", "approach_tau": .24,
                        "bob_amp": 3.0, "bob_f": .8, "sway_amp": 1.4, "sway_f": .4},
    "primordial_serpent": {"kind": "serpentine_glide", "approach_tau": .34,
                           "bob_amp": 6.0, "bob_f": .42, "sway_amp": 4.0, "sway_f": .32},
    "shadow_weave": {"kind": "arachnid_phase_glide", "approach_tau": .20,
                     "bob_amp": 8.0, "bob_f": .72, "sway_amp": 5.0, "sway_f": .62},
    "spire_walker": {"kind": "heavy_walker", "approach_tau": .68,
                     "bob_amp": 1.8, "bob_f": .32, "sway_amp": .7, "sway_f": .18},
    "void_lurker": {"kind": "void_hover", "approach_tau": .25,
                    "bob_amp": 19.0, "bob_f": .59, "sway_amp": 8.0, "sway_f": .39},
    "lich_dragon": {"kind": "undead_winged_flight", "approach_tau": .28,
                    "bob_amp": 13.0, "bob_f": .46, "sway_amp": 3.5, "sway_f": .28},
}


def profile_for(enemy_type: str) -> dict:
    """Return a defensive copy, with conservative defaults for legacy IDs."""
    return dict(MOVEMENT_PROFILES.get(str(enemy_type), {
        "kind": "cruising", "approach_tau": .24,
    }))


def approach_velocity(current_speed: float, desired_speed: float,
                      dt: float, tau: float) -> float:
    """Exponential acceleration/deceleration that is stable across frame rates."""
    current = max(0.0, float(current_speed))
    desired = max(0.0, float(desired_speed))
    dt = max(0.0, float(dt))
    tau = max(.001, float(tau))
    if dt == 0.0:
        return current
    blend = 1.0 - math.exp(-dt / tau)
    result = current + (desired - current) * blend
    return 0.0 if result < 1e-6 else result


