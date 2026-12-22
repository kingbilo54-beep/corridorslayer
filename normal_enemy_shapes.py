"""Collision strips generated from the normal enemy atlases."""
from functools import lru_cache
import json
from pathlib import Path

with Path(__file__).with_name("normal_enemy_hitboxes.json").open(encoding="utf-8") as source:
    SHAPES = json.load(source)


@lru_cache(maxsize=2048)
def shape(kind, state="idle", frame=0, right=False):
    rows = SHAPES[kind][state]
    key = str(frame) if str(frame) in rows else "0"
    values = tuple(tuple(row) for row in rows[key])
    return tuple((-r, t, -l, b) for l, t, r, b in values) if right else values
