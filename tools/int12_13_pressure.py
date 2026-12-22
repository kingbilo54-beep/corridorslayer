"""Exercise each defense class through real authored PvE attacks."""
import csv
import os
from pathlib import Path
import random
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pve_system as pve
from boss_attack_sequences import BOSS_SEQUENCES


def run(kind, guarded, fps):
    random.seed(421)
    c = pve.PvECombat(False)
    c.spawn_queue, c.spawn_timer = 0, 10000
    c.enemy_attacks_enabled = True
    c.max_player_hp = c.player_hp = 100000
    c.gear_mods["dr_pct"] = 0.
    c.main_fire_enabled = False
    if guarded:
        c.configure_interior_energy(0, 3, {"defense": [kind, next(
            key for key in ("kinetic", "beam", "shock") if key != kind)]})
    if kind == "kinetic":
        e = pve.Enemy("carrier", 100000, 100000, 20, 600, 0, "carrier",
                      x=400, y=270, attack_cooldown=0)
        attack_key = None
    else:
        boss = "void_lurker"
        key = "void_beam" if kind == "beam" else "void_rift"
        index = next(i for i, a in enumerate(BOSS_SEQUENCES[boss][1]) if a.key == key)
        e = pve.Enemy(boss, 100000, 100000, 20, 0, 0, boss,
                      x=pve.BOSS_HOLD_X.get(boss, 400), y=270, is_boss=True, boss_phase=1)
        e.boss_sequence_cursor, e.boss_sequence_wait = index, 0
        attack_key = key
    e.base_y = 270
    c.enemies = [e]
    hits = []
    c.record_player_damage_taken = lambda raw, applied: hits.append((raw, applied))
    started = False
    activated = False
    with patch.object(pve.SFX, "play"):
        for frame in range(6*fps):
            if kind == "kinetic":
                ready = bool(e.normal_action and e.normal_action.released)
                if e.normal_action and e.normal_action.stage == "attack":
                    e.attack_cooldown = 10000
            else:
                ready = e.boss_sequence_key == attack_key
                started = started or ready
                if started and not e.boss_sequence_key:
                    e.boss_sequence_wait = 10000
            if guarded and ready and not activated:
                activated = c.energy_activate(kind)
            c.update(1/fps, (100, 270), [])
    return {"system": kind, "guarded": guarded, "fps": fps, "activated": activated,
            "hits": len(hits), "raw": round(sum(r for r, _ in hits), 4),
            "applied": round(sum(a for _, a in hits), 4),
            "prevented": round(c.energy_room.metrics["prevented_"+kind], 4)
                         if c.energy_room else 0}


if __name__ == "__main__":
    rows = [run(kind, guarded, fps) for kind in ("kinetic", "beam", "shock")
            for fps in (30, 60, 144) for guarded in (False, True)]
    out = ROOT/"artifacts/INT12_13/pve_pressure.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(row)
