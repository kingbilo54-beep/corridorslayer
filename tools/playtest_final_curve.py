"""Start the regular finale with an isolated reference profile."""
import argparse
import logging
import os
from pathlib import Path
import random
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True


def configure_game(game, cannon, hull):
    from dataclasses import replace
    from skilltree_v2 import live_profile
    from skilltree_v2.arsenal import PRESETS
    from skilltree_v2.service import ProgressEvidence

    game.modules.cosmetic_hull = hull
    levels = {"kanonen": cannon, "antrieb": 10, "huelle": 10, "schild": 9,
              "reaktor": 10, "hangar": 10, "radar": 10, "reparatur": 10}
    for key, level in levels.items():
        game.modules.get(key).level = level
    game.rpg.level = 52
    game.modules.highest_campaign = game.modules.highest_stage = 15
    game.modules.completed_stages = [(s, t) for s in range(1, 16) for t in range(1, 16)
                                     if (s, t) != (15, 15)]
    game.modules.completed_campaigns = list(range(1, 15))
    game.modules.ng_plus = 0
    state = live_profile.new_state("finale-comparison")
    service = live_profile.service()
    profile = replace(service.new_profile("finale-comparison"), progress=ProgressEvidence(level=52))
    game.skill_v2_profile = service.commit_draft(profile, PRESETS[6])
    game.modules.skilltree_state = live_profile.with_profile(state, game.skill_v2_profile)
    game.modules.skilltree_state_present = True
    game._v2_core_budget = live_profile.core_budget(game.modules.skilltree_state)
    game.fortress.set_level(hull)
    game.selected_sector = 15
    game._try_enter_stage(15)
    if game.state != game.PLAYING or (game.pve.campaign_id, game.pve.stage_id, game.pve.ng_plus) != (15, 15, 0):
        raise RuntimeError("Das Finale konnte nicht gestartet werden.")


def check(game):
    import pve_system as pve
    import shipyard_preview
    previews = []
    for cannon, expected in ((11, 5494), (12, 10659)):
        configure_game(game, cannon, 12)
        combat = game.pve
        assert combat.max_player_hp == combat.player_hp
        assert round(combat.max_player_hp) == 59894, combat.max_player_hp
        preview = shipyard_preview.comparison(game, "module", "kanonen")[0]
        assert abs(preview.current - combat.cannon_damage) < 1e-8
        previews.append((preview, combat.cannon_damage))
        combat.enemy_attacks_enabled = False
        combat.enemy_movement_enabled = False
        combat.spawn_queue = 0
        combat._spawn_single_enemy()
        boss = combat.boss_ref
        assert boss and boss.enemy_type == "astral_centaur"
        assert (boss.max_hp, boss.damage) == (383126, 1919)
        center = game.movement.get_position(game.fortress.x, game.fortress.y)
        boss.x, boss.y, boss.base_y = 350., center[1], center[1]
        numbers = []
        original_hit = combat._arsenal_hit

        def capture(projectile, enemy, module, *args):
            normal = (projectile.arsenal_lane == 0 and not projectile.hit_targets
                      and not projectile.arsenal_salvo.critical)
            before = len(combat.damage_numbers)
            result = original_hit(projectile, enemy, module, *args)
            if normal:
                numbers.extend(int(n.value) for n in combat.damage_numbers[before:])
            return result

        with patch.object(combat, "_arsenal_hit", capture), patch.object(random, "random", return_value=.999):
            for _ in range(600):
                mounts = game._weapon_mount_poses(combat, center, 0)
                combat.update(1 / 60, center, [m["muzzle_world"] for m in mounts])
                if numbers:
                    break
        assert numbers and numbers[0] == expected, (cannon, numbers[:3])
        combat._apply_enemy_damage(boss, 1e9)
        assert boss.boss_phase_state == "transforming"
        combat._advance_boss_phases(boss.boss_phase_duration + .01)
        assert (boss.boss_phase, boss.hp, boss.max_hp) == (2, 383126, 383126)
        print(f"Rumpf 12, Kanone {cannon}: {combat.max_player_hp:,.0f} HP, normaler Treffer {numbers[0]}")
    assert abs(previews[0][0].following - previews[1][1]) < 1e-8


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cannon", type=int, choices=range(1, 16), default=11)
    parser.add_argument("--hull", type=int, choices=range(1, 13), default=12)
    parser.add_argument("--check", action="store_true", help="Prüft Referenzwerte über den Kampagnenstart")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="cs_final_curve_") as data:
        os.environ["CS_DATA_DIR"] = data
        os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
        os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
        if args.check:
            os.environ["SDL_VIDEODRIVER"] = "dummy"
            os.environ["SDL_AUDIODRIVER"] = "dummy"
        try:
            import main as game_module
            game = game_module.Game()
            try:
                if args.check:
                    check(game)
                else:
                    configure_game(game, args.cannon, args.hull)
                    print(f"Rumpf {args.hull}, Kanone {args.cannon}, maximale Hülle {game.pve.max_player_hp:,.0f} HP")
                    print("6 SP Arsenal, Astralkentaur 15/15 NG+0. Temporäre Daten.")
                    game.run()
            finally:
                game.campaign_backgrounds.close()
                game_module.pygame.quit()
        finally:
            logging.shutdown()


if __name__ == "__main__":
    main()
