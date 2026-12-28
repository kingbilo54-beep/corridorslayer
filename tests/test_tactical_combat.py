"""Focused regression coverage for tactical combat primitives and integration."""
import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("CS_DATA_DIR", tempfile.mkdtemp(prefix="cs_tactics_"))

import pygame

import pve_system as pve
from combat_tactics import BossDefenseState, BossModule, InterruptibleAttack


class TacticalCombatTests(unittest.TestCase):
    def setUp(self):
        if not pygame.get_init():
            pygame.init()
        if not pygame.display.get_init():
            pygame.display.init()
        if pygame.display.get_surface() is None:
            pygame.display.set_mode((960, 540))
        self.combat = pve.PvECombat(is_idle=False, campaign_id=1, stage_id=1)
        self.combat.arena_tactical_enabled = True
        self.combat.enemies.clear()
        self.combat.projectiles.clear()
        self.combat.spawn_queue = 0
        self.enemy = pve.Enemy("test boss", 1000, 1000, 10, 0, 0,
                               "dreadmaw_behemoth", x=430, y=270, is_boss=True, dr=.2)
        self.combat.enemies.append(self.enemy)
        self.combat.boss_ref = self.enemy

    def test_emp_interrupt_window_recovers_without_touching_existing_projectiles(self):
        attack = InterruptibleAttack("test", True, window_start=.2,
                                     window_end=.8, release_at=1.0, recovery=.5)
        attack.start()
        attack.advance(.3)
        existing = pve.Projectile(100, 100, -1, 0, 10, (255, 0, 0), 3,
                                  kind="enemy")
        self.combat.projectiles.append(existing)
        self.enemy.active_attack = attack
        self.assertTrue(self.combat.activate_emp())
        self.assertEqual(self.combat.emp_cd, 20.0)
        self.assertIs(self.combat.projectiles[0], existing)
        self.assertEqual(attack.state, "recovery")
        self.assertEqual(self.combat.arena_tactical_enabled, True)

    def test_emp_only_interrupts_selected_enemy_and_released_projectile_remains(self):
        other = pve.Enemy("other", 100, 100, 1, 0, 0, "husk", x=390, y=270)
        other.active_attack = InterruptibleAttack("other", True)
        other.active_attack.start(); other.active_attack.advance(.3)
        self.enemy.active_attack = InterruptibleAttack("first", True)
        self.enemy.active_attack.start(); self.enemy.active_attack.advance(.3)
        self.combat.enemies.append(other)
        self.combat.set_manual_target(self.enemy)
        self.assertTrue(self.combat.activate_emp())
        self.assertEqual(other.active_attack.state, "windup")
        first = self.enemy.active_attack
        first = InterruptibleAttack("released", True, release_at=1.0)
        first.start(); first.advance(.9)
        self.enemy.active_attack = first
        self.combat.update(.2, center=(100, 270), cannon_positions=[])
        self.assertEqual(first.result, "released")
        before = len(self.combat.projectiles)
        self.assertFalse(self.combat.activate_emp())
        self.assertEqual(len(self.combat.projectiles), before)

    def test_emp_fails_outside_window_and_does_not_cancel_noninterruptible_attack(self):
        attack = InterruptibleAttack("test", True, release_at=1.0)
        attack.start(); attack.advance(.1)
        self.enemy.active_attack = attack
        self.assertFalse(self.combat.activate_emp())
        self.assertEqual(attack.state, "windup")
        self.combat.emp_cd = 0
        attack.interruptible = False
        attack.advance(.3)
        self.assertFalse(self.combat.activate_emp())
        self.assertEqual(attack.state, "windup")

    def test_manual_target_toggle_and_invalid_target_fallback(self):
        second = pve.Enemy("second", 10, 10, 1, 0, 0, "husk", x=390, y=270)
        self.combat.enemies.append(second)
        self.assertTrue(self.combat.set_manual_target(self.enemy))
        self.assertIs(self.combat.manual_target, self.enemy)
        self.assertTrue(self.combat.set_manual_target(self.enemy))
        self.assertIsNone(self.combat.manual_target)
        self.assertTrue(self.combat.set_manual_target(self.enemy))
        self.enemy.hp = 0
        self.combat.update(1 / 60, center=(100, 270), cannon_positions=[(104, 256)])
        self.assertIsNone(self.combat.manual_target)

    def test_module_damage_is_separate_and_destroy_behavior_applies(self):
        self.enemy.defense_state = BossDefenseState(shield_active=True, shield_dr=.5)
        module = BossModule("generator", self.enemy.enemy_type, 20, -10,
                            12, 50, 50, dr=0, destroy_behavior="disable_shield")
        self.enemy.boss_modules.append(module)
        boss_hp = self.enemy.hp
        self.assertEqual(self.combat._apply_enemy_damage(self.enemy, 60,
                         module=module), 50)
        self.assertEqual(self.enemy.hp, boss_hp)
        self.assertTrue(module.destroyed)
        self.assertFalse(self.enemy.defense_state.shield_active)
        self.assertEqual(self.combat.modules_destroyed, 1)

    def test_projectile_targeting_module_hits_only_component(self):
        module = BossModule("target", self.enemy.enemy_type, 20, -24,
                            12, 100, 100, dr=0)
        self.enemy.enemy_type = "interceptor"
        self.enemy.x = 440
        self.enemy.boss_modules.append(module)
        mx, my = module.world_position(self.enemy, 100)
        shot = pve.Projectile(mx, my, 1, 0, 25, (0, 255, 255), 4,
                              speed=0, kind="player", target_module_id="target",
                              target_module_owner=id(self.enemy))
        self.combat.projectiles.append(shot)
        boss_hp = self.enemy.hp
        self.combat.update(0, center=(100, 270), cannon_positions=[])
        self.assertEqual(module.hp, 75)
        self.assertEqual(self.enemy.hp, boss_hp)
        self.assertNotIn(shot, self.combat.projectiles)

    def test_defense_states_flow_through_single_boss_damage_path(self):
        self.enemy.defense_state = BossDefenseState(armor_state="closed",
            closed_armor_dr=.5, shield_active=True, shield_dr=.5)
        dealt = self.combat._apply_enemy_damage(self.enemy, 100, "drone")
        self.assertEqual(dealt, 20)  # .8 native armor × .5 armor × .5 shield
        self.enemy.defense_state.invulnerable = True
        before = self.enemy.hp
        self.assertEqual(self.combat._apply_enemy_damage(self.enemy, 100), 0)
        self.assertEqual(self.enemy.hp, before)
        self.enemy.defense_state.invulnerable = False
        self.enemy.defense_state.vulnerable = True
        self.enemy.defense_state.vulnerability_multiplier = 1.5
        self.assertEqual(self.combat._apply_enemy_damage(self.enemy, 100), 30)

    def test_temporary_defense_state_expires_and_regeneration_caps_at_max(self):
        state = BossDefenseState(shield_active=True, shield_duration=.2,
                                 regeneration_per_second=100.0)
        self.enemy.defense_state = state
        self.enemy.hp = 990
        self.combat.update(.25, center=(100, 270), cannon_positions=[])
        self.assertFalse(state.shield_active)
        self.assertEqual(self.enemy.hp, self.enemy.max_hp)

    def test_dodge_moves_collision_center_and_returns_with_eight_second_cooldown(self):
        self.assertTrue(self.combat.activate_dodge(-1))
        self.combat.update(.15, center=(100, 270), cannon_positions=[(104, 256)])
        self.assertLess(self.combat.dodge_offset_y, -90)
        self.assertFalse(self.combat.activate_dodge(1))
        self.combat.update(.5, center=(100, 270), cannon_positions=[(104, 256)])
        self.assertEqual(self.combat.dodge_offset_y, 0)
        self.assertGreater(self.combat.dodge_cd, 7.0)

    def test_dodge_can_avoid_a_projectile_at_the_original_hit_center(self):
        self.combat.activate_dodge(-1)
        hostile = pve.Projectile(100, 270, 0, 0, 30, (255, 0, 0), 4,
                                 kind="enemy")
        self.combat.projectiles.append(hostile)
        hp = self.combat.player_hp
        self.combat.update(.15, center=(100, 270), cannon_positions=[])
        self.assertEqual(self.combat.player_hp, hp)
        self.assertTrue(hostile.dodge_avoid_checked)

    def test_dodge_moves_away_from_bomb_aoe_using_real_player_center(self):
        self.combat.activate_dodge(-1)
        self.combat.boss_bombs.append(pve.BossBomb(100, 100, 100, 310,
                                                   T=.1, damage=40))
        hp = self.combat.player_hp
        self.combat.update(.25, center=(100, 270), cannon_positions=[])
        self.assertEqual(self.combat.player_hp, hp)
        self.assertEqual(self.combat.dodge_avoided_hits, 1)

    def test_dodge_avoids_projectile_volley_and_wide_laser_zone(self):
        self.combat.activate_dodge(-1)
        volley = [pve.Projectile(100, 270, 0, 0, 20, (255, 0, 0), 4,
                                 speed=0, kind="enemy") for _ in range(3)]
        laser_zone = pve.Projectile(100, 270, 0, 0, 30, (255, 80, 20), 8,
                                    speed=0, kind="enemy", impact_radius=120)
        self.combat.projectiles.extend(volley + [laser_zone])
        hp = self.combat.player_hp
        self.combat.update(.25, center=(100, 270), cannon_positions=[])
        self.assertEqual(self.combat.player_hp, hp)
        self.assertEqual(self.combat.dodge_avoided_hits, 4)

    def test_homing_projectile_tracks_the_dodged_position(self):
        self.combat.activate_dodge(-1)
        homing = pve.Projectile(500, 270, -1, 0, 20, (255, 0, 0), 4,
                                speed=120, kind="enemy", motion="homing")
        self.combat.projectiles.append(homing)
        self.combat.update(.25, center=(100, 270), cannon_positions=[])
        self.assertLess(homing.vy, 0)

    def test_vertical_dodge_does_not_fake_evade_x_lane_spike(self):
        self.combat.activate_dodge(-1)
        spike = pve.BossSpike(x=100, t=pve.SPIKE_RISE_S * .34, damage=20)
        self.combat.boss_spikes.append(spike)
        hp = self.combat.player_hp
        self.combat.update(.01, center=(100, 270), cannon_positions=[])
        self.assertLess(self.combat.player_hp, hp)

    def test_dodge_leaves_the_frozen_dragon_beam_lane(self):
        self.combat.activate_dodge(-1)
        offset = self.combat._dodge_offset(.25)
        self.combat.dodge_offset_y = offset
        self.combat._dodge_base_center = (100.0, 270.0)
        self.enemy.enemy_type = "dragon"
        self.enemy.x, self.enemy.y = 300.0, 270.0
        self.enemy.breath_phase = 2
        self.enemy.breath_ang = 3.141592653589793
        self.enemy.breath_tick = 0.0
        self.enemy.breath_t = 2.0
        self.combat._dragon_breath(self.enemy, 100.0, 270.0 + offset,
                                   .05, 200.0)
        self.assertEqual(self.combat.dodge_avoided_hits, 1)

    def test_regular_boss_defense_defaults_preserve_existing_reduction(self):
        self.assertIsNone(self.enemy.defense_state)
        before = self.enemy.hp
        dealt = self.combat._apply_enemy_damage(self.enemy, 100, "cannon")
        self.assertEqual(dealt, 80)
        self.assertEqual(self.enemy.hp, before - 80)

    def test_unlocked_tactical_hud_fits_landscape_and_rotated_portrait(self):
        import main
        import ui_kit

        fake = SimpleNamespace(
            idle_mode=False,
            modules=SimpleNamespace(fortress_rooms={"lab": 1}, repair_cells=1),
            pve=SimpleNamespace(room_scan_charges=1, repair_uses_left=1,
                player_hp=100, max_player_hp=200, shield_guard_cd=0,
                overdrive_cd=0, emp_cd=0, dodge_cd=0,
                champ_skills=[], champ_cd=[], arsenal_runtime=None),
            skills=SimpleNamespace(level_of=lambda _key: 0),
        )
        with patch.dict("rpg_config.TACTICAL_ABILITY_UNLOCKS",
                        {"emp": True, "dodge": True}):
            sizes = ((960, 540), (1280, 720), (540, 960))
            for real_size in sizes:
                if real_size[0] < real_size[1]:
                    pygame.display.set_mode(real_size)
                    ui_kit.begin_frame()  # app renders this as 960 × 540 landscape
                else:
                    ui_kit.set_screen(*real_size)
                buttons = main.Game._layout_hud(fake)
                self.assertTrue({"hud_emp", "hud_dodge_up", "hud_dodge_down"}
                                <= set(buttons))
                for button in buttons.values():
                    self.assertGreaterEqual(button.rect.left, 0)
                    self.assertGreaterEqual(button.rect.top, 0)
                    self.assertLessEqual(button.rect.right, ui_kit.W)
                    self.assertLessEqual(button.rect.bottom, ui_kit.H)
                rects = list(button.rect for button in buttons.values())
                for index, rect in enumerate(rects):
                    for other in rects[index + 1:]:
                        self.assertFalse(rect.colliderect(other),
                                         f"HUD overlap at {real_size}: {rect}, {other}")


if __name__ == "__main__":
    unittest.main()
