"""Controlled two-phase probes supplementing earned campaign profiles."""
import json
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def probe(gear, sector, tree, seed, guard):
    from tools import tec11_compare as model
    combat = model.pve.PvECombat
    update = combat.update
    hit = combat._apply_enemy_damage
    counts = dict(phases=[], attacks=0, contacts=0, lethal_first_hit=False)
    previous = None

    def trace(self, *args, **kwargs):
        nonlocal previous
        result = update(self, *args, **kwargs)
        boss = self.boss_ref
        if boss:
            phase = boss.boss_phase
            if phase not in counts["phases"]:
                counts["phases"].append(phase)
            state = boss.boss_attack_phase
            if state == "fire" and previous != state:
                counts["attacks"] += 1
            previous = state
        return result

    def damage(self, enemy, *args, **kwargs):
        before = enemy.hp
        result = hit(self, enemy, *args, **kwargs)
        if enemy is self.boss_ref and enemy.hp < before:
            counts["contacts"] += 1
            if counts["contacts"] == 1:
                counts["lethal_first_hit"] = enemy.hp <= 0
        return result

    with patch.object(combat, "update", trace), patch.object(combat, "_apply_enemy_damage", damage):
        values = model.run(getattr(model, gear), sector, tree, seed=seed, guard=guard)
    return dict(gear=gear, sector=sector, tree=tree, seed=seed, guard=guard,
                hp=values[0], shot=values[1], drone=values[2], time=values[3], result=values[4],
                remaining=values[5], taken=values[6], prevented=values[7], **counts)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        os.environ.update(CS_DATA_DIR=tmp, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy",
                          PYGAME_HIDE_SUPPORT_PROMPT="1")
        from tools.probe_mod01_concept import TREES
        rows = [probe("R9", 15, tree, seed, guard)
                for tree in TREES for seed in (1901, 1902, 1903) for guard in (True, False)]
        rows += [probe("MAX", sector, "A", seed, True)
                 for sector in (1, 11, 15) for seed in (1901, 1902, 1903)]
        print(json.dumps(rows, indent=2))
