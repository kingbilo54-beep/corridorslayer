import math
import unittest

import campaign_system
import combat_test_arena
import pve_system as pve


def make_spire(hp=1000.0, dr=0.2, x=620.0, y=270.0):
    enemy = pve.Enemy(
        name="TURMWANDLER", hp=hp, max_hp=hp, damage=100, speed=0,
        reward=0, x=x, y=y, enemy_type="spire_walker", is_boss=True, dr=dr)
    enemy.base_y = y
    pve.configure_spire_generators(enemy)
    return enemy


class SpireWalkerTests(unittest.TestCase):
    def setUp(self):
        self.combat = combat_test_arena.ArenaCombat(is_idle=False)
        self.boss = make_spire()
        self.combat.enemies = [self.boss]
        self.combat.boss_ref = self.boss
        self.combat.max_player_hp = self.combat.player_hp = 1000.0
        self.combat._dodge_base_center = (100.0, 270.0)

    def test_all_campaign_encounters_spawn_fixed_hp_generators(self):
        encounters = [(c, s) for c, planet in campaign_system.PLANETS.items()
                      for s, boss in planet.get("bosses", {}).items()
                      if boss == "spire_walker"]
        self.assertEqual(encounters, [(10, 15), (14, 10)])
        for campaign, stage in encounters:
            expected_hp, _, _ = pve.boss_stats_for_stage(stage, campaign)
            spawned = make_spire(expected_hp)
            self.assertEqual(len(spawned.boss_modules), 2)
            self.assertAlmostEqual(spawned.boss_modules[0].max_hp, expected_hp * .1)
            self.assertAlmostEqual(spawned.boss_modules[1].max_hp, expected_hp * .1)
            self.assertEqual(spawned.hp, expected_hp)
            campaign_combat = pve.PvECombat(False, campaign, stage)
            campaign_combat._spawn_single_enemy()
            campaign_boss = campaign_combat.boss_ref
            self.assertEqual(campaign_boss.enemy_type, "spire_walker")
            self.assertAlmostEqual(campaign_boss.boss_modules[0].max_hp,
                                   campaign_boss.max_hp * .1)

    def test_modules_follow_boss_and_body_hit_does_not_spill(self):
        before = [(m.world_position(self.boss, 100.0)) for m in self.boss.boss_modules]
        self.boss.x += 40
        self.boss.y += 15
        after = [m.world_position(self.boss, 100.0) for m in self.boss.boss_modules]
        for (x0, y0), (x1, y1) in zip(before, after):
            self.assertEqual((x1 - x0, y1 - y0), (40.0, 15.0))
        left_pos = self.boss.boss_modules[0].world_position(self.boss, 100.0)
        right_pos = self.boss.boss_modules[1].world_position(self.boss, 100.0)
        self.assertAlmostEqual(left_pos[0] - self.boss.x,
                               pve.SPIRE_WALKER_COMBAT["generator_left_offset_x"])
        self.assertAlmostEqual(right_pos[0] - self.boss.x,
                               pve.SPIRE_WALKER_COMBAT["generator_right_offset_x"])
        body_hp = self.boss.hp
        module = self.boss.boss_modules[0]
        dealt = self.combat._apply_enemy_damage(self.boss, 100000, "cannon", module)
        self.assertGreater(dealt, 0)
        self.assertTrue(module.destroyed)
        self.assertEqual(self.boss.hp, body_hp)
        self.assertEqual(pve.spire_generator_count(self.boss), 1)

    def test_both_generators_independent_in_one_encounter(self):
        first, second = self.boss.boss_modules
        self.assertNotEqual(first.component_id, second.component_id)
        hp = self.boss.hp
        for target, other in ((first, second), (second, first)):
            other_hp = other.hp
            self.assertTrue(self.combat.set_manual_module(self.boss, target))
            self.combat._apply_enemy_damage(self.boss, target.hp * 2, "cannon", target)
            self.assertTrue(target.destroyed)
            self.assertEqual(other.hp, other_hp)
            self.assertEqual(self.boss.hp, hp)

    def test_module_targeting_and_invalid_target_falls_back_to_body(self):
        module = self.boss.boss_modules[1]
        self.assertTrue(self.combat.set_manual_module(self.boss, module))
        self.assertIs(self.combat.manual_target, self.boss)
        self.assertIs(self.combat.manual_module, module)
        self.combat._apply_enemy_damage(self.boss, module.hp * 2, "cannon", module)
        self.combat.update(.01, (100, 270), [])
        self.assertIs(self.combat.manual_target, self.boss)
        self.assertIsNone(self.combat.manual_module)

    def test_cannons_drones_and_nova_follow_selected_generator(self):
        module = self.boss.boss_modules[0]
        self.assertTrue(self.combat.set_manual_module(self.boss, module))
        self.combat.auto_fire_timer = 0.0
        self.combat.update(.01, (100, 270), [(120, 270)])
        cannon_shot = next(p for p in self.combat.projectiles if not p.is_drone)
        self.assertEqual(cannon_shot.target_module_id, module.component_id)
        self.assertEqual(cannon_shot.target_module_owner, id(self.boss))

        self.combat.champ_skills = [{"key": "nova", "mult": 4, "cd": 10}]
        self.combat.champ_cd = [0.0]
        module_hp = module.hp
        body_hp = self.boss.hp
        self.assertTrue(self.combat.activate_champ_skill(0))
        self.assertEqual(module.hp, module_hp)
        self.combat.advance_champion_actions(4.0625)
        self.assertLess(module.hp, module_hp)
        self.assertEqual(self.boss.hp, body_hp)

        self.combat.manual_module = self.boss.boss_modules[1]
        self.combat.hangar_level = 2
        self.combat.drones = [pve.DroneUnit(idx=0, x=120, y=270,
                                            phase=0.0, fire_cd=0.0)]
        self.combat.update(.01, (100, 270), [])
        drone_shot = next(p for p in self.combat.projectiles if p.is_drone)
        self.assertEqual(drone_shot.target_module_id, "spire_generator_right")

    def test_generator_states_change_weapon_output_and_defense(self):
        modules = self.boss.boss_modules
        self.assertEqual(pve.spire_weapon_damage_multiplier(self.boss), 1.0)
        normal = self.combat._apply_enemy_damage(self.boss, 100, "cannon")
        self.boss.hp = self.boss.max_hp
        self.combat._apply_enemy_damage(self.boss, modules[0].hp * 2, "cannon", modules[0])
        self.assertEqual(pve.spire_weapon_damage_multiplier(self.boss), .6)
        one_generator = self.combat._apply_enemy_damage(self.boss, 100, "cannon")
        self.assertEqual(one_generator, normal)
        self.assertTrue(self.combat._begin_spire_weapon(self.boss, 100, 270))
        self.assertEqual(self.boss.spire_attack_damage, 104.625)
        self.boss.active_attack = None
        self.boss.spire_state = "rest"
        self.combat._apply_enemy_damage(self.boss, modules[1].hp * 2, "cannon", modules[1])
        self.assertEqual(pve.spire_weapon_damage_multiplier(self.boss), 0.0)
        self.boss.hp = self.boss.max_hp
        vulnerable = self.combat._apply_enemy_damage(self.boss, 100, "cannon")
        self.assertGreater(vulnerable, normal)
        self.assertEqual(self.boss.hp, self.boss.max_hp - vulnerable)
        self.assertEqual(len(self.boss.boss_modules), 2)
        self.assertTrue(all(m.destroyed for m in self.boss.boss_modules))

    def test_main_weapon_locks_aim_and_collision_matches_beam(self):
        self.assertTrue(self.combat._begin_spire_weapon(self.boss, 100, 270))
        self.assertEqual(self.boss.spire_attack_damage, 174.375)
        locked = self.boss.spire_aim_angle
        self.combat._update_spire_walker(self.boss, 100, 270, .1)
        self.assertAlmostEqual(self.boss.spire_aim_angle, locked)
        self.assertEqual(self.combat._resolve_spire_beam(self.boss, 100, 270), 0)
        self.boss.active_attack.advance(pve.SPIRE_WALKER_COMBAT["charge_seconds"])
        self.combat._update_spire_walker(self.boss, 100, 270, .01)
        self.assertTrue(self.boss.spire_beam_hit)
        self.assertEqual(self.combat._resolve_spire_beam(self.boss, 100, 270), 0)
        self.boss.spire_beam_hit = False
        self.assertEqual(self.combat._resolve_spire_beam(self.boss, 100, 420), 0)

    def test_vertical_dodge_avoids_and_records_locked_beam(self):
        self.combat._begin_spire_weapon(self.boss, 100, 270)
        self.boss.active_attack.advance(pve.SPIRE_WALKER_COMBAT["charge_seconds"])
        self.combat._update_spire_walker(self.boss, 100, 420, .01)
        self.combat.dodge_offset_y = 150.0
        hp = self.combat.player_hp
        self.assertEqual(self.combat._resolve_spire_beam(self.boss, 100, 420), 0)
        self.assertEqual(self.combat.player_hp, hp)
        self.assertEqual(self.combat.dodge_avoided_hits, 1)

    def test_vertical_dodge_avoids_and_records_locked_leg_stomp(self):
        for module in self.boss.boss_modules:
            self.combat._apply_enemy_damage(self.boss, module.hp * 2,
                                            "arena", module)
        self.boss.spire_state = "stomp_telegraph"
        self.boss.spire_timer = .1
        self.boss.spire_stomp_x, self.boss.spire_stomp_y = 100.0, 270.0
        self.combat.dodge_offset_y = 150.0
        hp = self.combat.player_hp
        self.combat._update_spire_walker(self.boss, 100, 420, .2)
        self.assertEqual(self.combat.player_hp, hp)
        self.assertEqual(self.combat.dodge_avoided_hits, 1)

    def test_one_generator_reduces_weapon_damage_to_configured_fraction(self):
        module = self.boss.boss_modules[0]
        self.combat._apply_enemy_damage(self.boss, module.hp * 2, "arena", module)
        self.assertTrue(self.combat._begin_spire_weapon(self.boss, 100, 270))
        self.assertEqual(self.boss.spire_attack_damage, 104.625)

    def test_emp_interrupt_cancels_pending_beam_and_enters_recovery(self):
        self.combat._begin_spire_weapon(self.boss, 100, 270)
        self.boss.active_attack.elapsed = 1.0
        hp = self.combat.player_hp
        self.assertTrue(self.combat.activate_emp(self.boss))
        self.combat._update_spire_walker(self.boss, 100, 270, .01)
        self.assertEqual(self.boss.spire_state, "recovery")
        self.assertEqual(self.boss.active_attack.result, "interrupted")
        self.assertEqual(self.combat.player_hp, hp)
        self.assertFalse(self.combat.activate_emp(self.boss))

    def test_last_generator_destroyed_during_charge_cancels_weapon(self):
        first, last = self.boss.boss_modules
        self.combat._apply_enemy_damage(self.boss, first.hp * 2, "arena", first)
        self.combat._begin_spire_weapon(self.boss, 100, 270)
        self.boss.active_attack.elapsed = 1.0
        self.combat._apply_enemy_damage(self.boss, last.hp * 2, "arena", last)
        hp = self.combat.player_hp
        self.combat._update_spire_walker(self.boss, 100, 270, .01)
        self.assertEqual(self.boss.spire_state, "recovery")
        self.assertEqual(self.boss.active_attack.result, "power_lost")
        self.assertEqual(self.combat.player_hp, hp)

    def test_last_generator_hit_on_release_frame_cancels_pending_beam(self):
        left, right = self.boss.boss_modules
        self.combat._apply_enemy_damage(self.boss, left.hp * 2, "arena", left)
        self.combat._begin_spire_weapon(self.boss, 100, 270)
        self.boss.active_attack.elapsed = 1.9
        self.combat.projectiles.append(pve.Projectile(
            x=590.0, y=234.0, vx=1.0, vy=0.0, damage=200.0,
            color=(255, 255, 255), size=5, speed=360.0, kind="player",
            target_module_id=right.component_id,
            target_module_owner=id(self.boss)))
        hp = self.combat.player_hp
        self.combat.update(.1, (100.0, 270.0), [])
        self.assertTrue(right.destroyed)
        self.assertEqual(self.boss.spire_state, "recovery")
        self.assertEqual(self.boss.active_attack.result, "power_lost")
        self.assertEqual(self.combat.player_hp, hp)

    def test_boss_death_during_charge_never_resolves_attack(self):
        self.combat._begin_spire_weapon(self.boss, 100, 270)
        self.boss.active_attack.elapsed = pve.SPIRE_WALKER_COMBAT["charge_seconds"]
        self.boss.hp = 0.0
        hp = self.combat.player_hp
        self.combat._update_spire_walker(self.boss, 100, 270, .01)
        self.assertEqual(self.boss.spire_state, "charging")
        self.assertEqual(self.combat.player_hp, hp)

    def test_disabled_weapon_leaves_telegraphed_dodgeable_stomp(self):
        for module in self.boss.boss_modules:
            self.combat._apply_enemy_damage(self.boss, module.hp * 2, "arena", module)
        self.assertFalse(self.combat._begin_spire_weapon(self.boss, 100, 270))
        self.boss.spire_secondary_cooldown = 0
        self.combat._update_spire_walker(self.boss, 100, 270, .01)
        self.assertEqual(self.boss.spire_state, "stomp_telegraph")
        # A ship that moves outside the locked zone before impact is safe.
        self.combat._update_spire_walker(self.boss, 100, 420,
            pve.SPIRE_WALKER_COMBAT["stomp_telegraph_seconds"] + .01)
        self.assertEqual(self.boss.spire_state, "recovery")
        self.assertEqual(self.combat.player_hp, 1000.0)

    def test_legacy_generic_spire_projectile_attacks_are_disabled(self):
        self.assertEqual(pve.BOSS_ATTACKS["spire_walker"], ())
        self.assertEqual(pve.BOSS_TYPE_CFG["spire_walker"]["extra_attacks"], ())
        # Neighboring archetypes and ordinary enemy patterns remain present.
        self.assertEqual(len(pve.BOSS_ATTACKS["colossal_armadillo"]), 0)
        import normal_enemy_combat as normal
        self.assertEqual(normal.PROFILES["skitter"].attack, "sting")
        self.assertNotIn("skitter", pve.ENEMY_ATTACKS)

    def test_arena_has_no_campaign_reward_side_effects(self):
        self.assertTrue(self.combat._begin_spire_weapon(self.boss, 100, 270))
        self.assertGreaterEqual(self.combat.arena_metrics["spire_main_attacks"], 1)
        self.combat._grant_kill_rewards(self.boss)
        self.assertEqual(self.combat.arena_metrics["suppressed_rewards"], 1)


if __name__ == "__main__":
    unittest.main()
