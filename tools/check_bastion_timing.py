"""Compare identical shield and damage times in the real PvE update path."""
import argparse
import csv
import math
import os
import sys
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pve_system as pve
from combat_test_arena import ArenaCombat
from skilltree_v2 import arsenal as a


def run(fps):
    c = ArenaCombat(is_idle=False)
    c.spawn_queue = 0
    c.spawn_timer = 100000
    c.enemy_attacks_enabled = c.enemy_movement_enabled = c.auto_fire_enabled = False
    e = pve.Enemy("Test", 1e9, 1e9, 0, 0, 0, "dreadmaw_behemoth", x=390, y=270, is_boss=True)
    c.enemies = [e]
    c.enable_arsenal({}, a.Loadout(shield=8), bastion_ranks=a.BASTION_PRESETS[36])
    c.main_fire_enabled = False
    cycles, period, events, windows = 3, 6.2, {}, []
    def event(t, value):
        events.setdefault(round(t, 9), []).append(value)
    for i in range(cycles):
        base = i * period
        event(base, ("shield", i))
        for offset in (.10, .26, 1.44, 1.46, 2.0):
            event(base + offset, ("hit", (i, offset)))
        windows.append((round(base+.05, 9), round(base+1.65, 9), i))
    end = round(cycles*period, 9)
    times = {round(j/fps, 9) for j in range(math.ceil(end*fps)+1) if j/fps < end}
    times.update(events)
    times.update(t for lo, hi, _ in windows for t in (lo, hi))
    times.add(end)
    previous = 0.
    with patch.object(pve.SFX, "play"):
        for t in sorted(times):
            if t > previous:
                dt = t - previous
                c.update(dt, (100, 270), [(155, 270)])
                for lo, hi, i in windows:
                    if previous >= lo-1e-9 and t <= hi+1e-9:
                        c._apply_player_damage(30*dt, 100, 270, continuous=True,
                            duration=dt, source=e, attack_id=("beam", i))
            for kind, key in events.get(t, ()):
                if kind == "shield":
                    assert c.activate_shield_guard()
                else:
                    c._apply_player_damage(20, 100, 270, source=e,
                        attack_id=("hit", key), event_id=("hit", key))
            previous = t
    m = c.bastion_runtime.metrics
    return dict(fps=fps, **{k: round(m[k], 7) for k in (
        "raw", "prevented", "absorbed", "barrier_absorbed", "hp_lost",
        "reflection_requested", "reflection_damage", "precision_blocks", "shield_activations")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--replace-qa-output", action="store_true")
    args = parser.parse_args()
    rows = [run(fps) for fps in (30, 60, 144)]
    with args.output.open("w" if args.replace_qa_output else "x", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(row)
