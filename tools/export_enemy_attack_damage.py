"""Export configured raw damage per attack before and after the boss curve.

Totals assume every contact or projectile connects. They are upper bounds for
spreads, not measured damage. Beams show the full active-window damage.
"""
import argparse
import csv
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("CS_DATA_DIR", tempfile.mkdtemp(prefix="cs_attack_table_"))
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import campaign_system
import enemy_damage_balance as balance
import normal_enemy_combat as normal
import boss_attack_sequences as sequences
import pve_system as pve
import boss_progression as boss_curve
import dreadmaw_mechanics as dreadmaw


def boss_bases(sector, stage, phase):
    cfg = pve.boss_cfg_for(sector, stage)
    before = int(boss_curve.ENCOUNTERS[f"{sector}/{stage}"]["previous"][1])
    after = round(pve.boss_stats_for_stage(stage, sector)[1])
    if phase == 2:
        before = int(before * balance.phase_damage_multiplier(cfg["type"]))
        after = int(after * balance.phase_damage_multiplier(cfg["type"]))
    return before, after


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    rows = []
    def add(group, kind, sector, stage, phase, key, mode, old, new, units=1):
        rows.append(dict(group=group, kind=kind, sector=sector, stage=stage, phase=phase,
                         attack=key, unit=mode, raw_before=round(old, 3),
                         raw_after=round(new, 3), max_units=units,
                         total_before=round(old * units, 3), total_after=round(new * units, 3)))

    for kind, profile in normal.PROFILES.items():
        sector = next(s for s, planet in campaign_system.PLANETS.items()
                      if kind in planet["roster"])
        for stage in (4, 9, 14):
            data = pve.ENEMY_DATA[kind]
            old = int((data.get("Base_Damage", 5) + stage * data.get("Damage_Add_Per_Stage", 2))
                      * pve.BAL_ENEMY_DMG * pve.stage_late_dmg_factor(stage)
                      * pve.campaign_dmg_mult(sector))
            add("normal", kind, sector, stage, 1, profile.attack,
                "projectile" if profile.projectile else "contact", old,
                balance.normal_hit_damage(kind, old))

    for sector, planet in sorted(campaign_system.PLANETS.items()):
        for stage, kind in sorted(planet["bosses"].items()):
            if kind is None:
                continue
            for phase in (1, 2):
                old, new = boss_bases(sector, stage, phase)
                authored = sequences.BOSS_SEQUENCES.get(kind, {}).get(
                    1 if kind == "dragon" else phase, ())
                for action in authored:
                    if kind == "spire_walker" and action.key in ("spire_beam", "spire_stomp"):
                        continue  # dedicated controller below
                    scale = balance.boss_hit_scale(action.kind, action.key,
                                                   bool(action.hits or action.releases))
                    units = (len(action.hits) if action.hits else
                             len(action.releases) if action.releases else 1)
                    mode = "full_beam" if action.kind == "beam" else action.kind
                    add("boss", kind, sector, stage, phase, action.key, mode,
                        old, new * scale, units)
                if kind in ("interceptor", "brute"):
                    for action in pve.BOSS_ATTACKS[kind]:
                        mult = action["damage_mult"] * (1.12 if phase == 2 else 1.)
                        scale = balance.boss_hit_scale(
                            "ground" if action["damage_mult"] >= 1.1 else "projectile")
                        units = (action["count"] + (2 if phase == 2 and
                                 action["pattern"] in ("fan", "radial") else 0)) * action["waves"]
                        add("boss", kind, sector, stage, phase, action["name"], "projectile",
                            int(old * mult), int(new * scale * mult), units)
                    extra = pve.BOMB_DMG if kind == "brute" else pve.SPIKE_DMG
                    config = pve.boss_cfg_for(sector, stage)
                    old_base = boss_curve.ENCOUNTERS[f"{sector}/{stage}"]["previous"][1]
                    new_base = pve.boss_stats_for_stage(stage, sector)[1]
                    phase_scale = 1.2 * balance.BOSS_PHASE_ESCALATION if phase == 2 else 1.
                    old_extra = extra * old_base / config["damage"] * 1.25 * phase_scale
                    new_extra = extra * new_base / config["damage"] * 1.25 * phase_scale
                    add("boss", kind, sector, stage, phase,
                        "fire_bombs" if kind == "brute" else "ice_spikes",
                        "impact_before_falloff", old_extra, new_extra)
                if kind == "colossal_armadillo" and phase == 1:
                    add("boss", kind, sector, stage, phase, "armadillo_roll", "contact",
                        old, new * balance.boss_hit_scale("contact"))
                if kind == "spire_walker":
                    cfg = pve.SPIRE_WALKER_COMBAT
                    add("boss", kind, sector, stage, phase, "spire_main_weapon", "beam_hit",
                        old * cfg["weapon_damage_multiplier"],
                        new * cfg["weapon_damage_multiplier"] * balance.boss_hit_scale("beam"))
                    add("boss", kind, sector, stage, phase, "spire_leg_stomp", "ground",
                        old * cfg["stomp_damage_multiplier"],
                        new * cfg["stomp_damage_multiplier"] * balance.boss_hit_scale("ground"))
                if kind == "dreadmaw_behemoth":
                    if phase == 1:
                        add("boss", kind, sector, stage, phase, "absorption_discharge_max",
                            "projectile", old * dreadmaw.CONFIG.discharge_max_multiplier,
                            new * 1.25 * dreadmaw.CONFIG.discharge_max_multiplier)
                    else:
                        factor = dreadmaw.CONFIG.drain_damage_per_second_multiplier * dreadmaw.CONFIG.drain_active
                        add("boss", kind, sector, stage, phase, "life_drain", "full_beam",
                            old * factor, new * 1.125 * factor)
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} rows written to {args.out}")


if __name__ == "__main__":
    main()
