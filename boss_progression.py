"""Fixed campaign boss values. No runtime player state enters this calculation.

The reference builds were frozen by tools/build_boss_hull_progression.py. NG can
advance by replaying the finale, so its reference never assumes another full clear.
"""
import json
from pathlib import Path

_DATA = json.loads(Path(__file__).with_name("boss_progression_data.json").read_text(encoding="utf-8"))
ENCOUNTERS = _DATA["encounters"]
MAX_REFERENCE_NG = _DATA["max_reference_ng"]

def _ng_factor(ng, step, late_step):
    ng = max(0, int(ng))
    return 1 + step * min(ng, 20) + late_step * max(0, ng - 20)


def hp_factor(ng):
    return _ng_factor(ng, .01, .002)


def damage_factor(ng):
    return _ng_factor(ng, .004, .0005)


def reference(sector, stage, ng=0):
    row = ENCOUNTERS.get(f"{int(sector)}/{int(stage)}")
    if row is None:
        return None
    return row["references"][min(MAX_REFERENCE_NG, max(0, int(ng)))]


def stats(sector, stage, ng=0):
    """Return the first pool and base attack damage for this encounter and NG."""
    ng = max(0, int(ng))
    ref = reference(sector, stage, ng)
    if ref is None:
        return None
    modeled_ng = min(ng, MAX_REFERENCE_NG)
    return (ref[0] * hp_factor(ng) / hp_factor(modeled_ng),
            ref[1] * damage_factor(ng) / damage_factor(modeled_ng))
