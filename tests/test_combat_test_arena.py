import os
import tempfile
import unittest
from types import SimpleNamespace

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("CS_DATA_DIR", tempfile.mkdtemp(prefix="cs_test_arena_"))

import pygame

import combat_test_arena as arena_module
import pve_system as pve
import rpg_config


class CombatTestArenaTests(unittest.TestCase):
    def setUp(self):
        if not pygame.get_init():
            pygame.init()
        if not pygame.display.get_init():
            pygame.display.init()
        pygame.display.set_mode((960, 540))
        self.source = pve.PvECombat(is_idle=False, campaign_id=1, stage_id=1)
        self.source.dmg_level = 4
        self.source.player_hp = 137.0
        self.fake_game = SimpleNamespace(
            pve=self.source,
            modules=SimpleNamespace(ship_level=4),
            _screen_surface=pygame.Surface((960, 540)),
        )
        self.arena = arena_module.CombatTestArena(self.fake_game)

    def test_catalog_discovers_all_campaign_normal_and_boss_types(self):
        self.assertEqual(len(self.arena.catalog["normal"]), 12)
        self.assertEqual(len(self.arena.catalog["boss"]), 12)
        self.assertEqual(self.arena.catalog["phase_visual"], ["lich_dragon"])
        self.assertTrue({"bomber", "destroyer", "frigate", "boss"}
                        <= set(self.arena.catalog["legacy"]))

    def test_shared_id_can_be_selected_as_normal_or_boss(self):
        self.arena.selected_kind, self.arena.selected_id = "normal", "interceptor"
        self.arena.reset()
        self.assertFalse(self.arena.combat.enemies[0].is_boss)
        self.arena.selected_kind, self.arena.selected_id = "boss", "interceptor"
        self.arena.reset()
        self.assertTrue(self.arena.combat.enemies[0].is_boss)

    def test_every_registered_active_entry_can_spawn_in_the_arena(self):
        for kind, enemy_id in self.arena.ids:
            self.arena.selected_kind, self.arena.selected_id = kind, enemy_id
            self.arena.campaign, self.arena.stage = arena_module.representative_encounter(enemy_id)
            self.arena.reset()
            self.assertTrue(self.arena.combat.enemies, (kind, enemy_id))
            self.assertEqual(self.arena.combat.enemies[0].is_boss,
                             kind in ("boss", "phase"), (kind, enemy_id))

    def test_manual_boss_attack_runs_through_combat_state_machine(self):
        self.arena.selected_kind, self.arena.selected_id = "boss", "dreadmaw_behemoth"
        self.arena.campaign, self.arena.stage = 2, 5
        self.arena.reset()
        boss = self.arena.combat.boss_ref
        boss.x = pve.BOSS_HOLD_X[boss.enemy_type]
        self.arena.boss_attack_index = 3  # energy discharge, one projectile
        self.assertTrue(self.arena.trigger_enemy_attack())
        self.arena.paused = False
        for _ in range(120):
            self.arena.update(1 / 60)
        self.assertGreater(self.arena.combat.arena_metrics["attacks"], 0)
        self.assertGreater(self.arena.combat.arena_metrics["enemy_projectiles_fired"], 0)

    def test_direct_champion_damage_is_included_in_arena_metrics(self):
        self.arena.selected_kind, self.arena.selected_id = "boss", "interceptor"
        self.arena.reset()
        self.arena.combat.champ_skills = [{"key": "nova", "mult": 4.0,
                                           "cd": 12.0, "name": "Plasmastoß"}]
        self.arena.combat.champ_cd = [0.0]
        boss = self.arena.combat.boss_ref
        boss.x = 440.0
        before_hp = boss.hp
        self.assertTrue(self.arena.fire_champion_skill(0))
        self.assertEqual(self.arena.combat.arena_metrics["champion_damage"], 0)
        self.assertEqual(boss.hp, before_hp)
        from champion_combat_visuals import NOVA_CONTACT
        self.arena.combat.advance_champion_actions(NOVA_CONTACT)
        self.assertGreater(self.arena.combat.arena_metrics["champion_damage"], 0)
        self.assertLess(boss.hp, before_hp)

    def test_current_build_is_copied_and_not_mutated(self):
        original = (self.source.dmg_level, self.source.player_hp,
                    self.source.credits, self.source.data_cores_earned)
        self.assertEqual(self.arena.combat.dmg_level, 4)
        self.arena.combat.dmg_level = 99
        self.arena.combat.player_hp = 1
        self.arena.combat._grant_kill_rewards(self.arena.combat.enemies[0])
        self.arena.combat._quest_kill_book()
        self.assertEqual((self.source.dmg_level, self.source.player_hp,
                          self.source.credits, self.source.data_cores_earned), original)
        self.assertEqual(self.arena.combat.credits, 0)
        self.assertEqual(self.arena.combat.data_cores_earned, 0)

    def test_dynamic_and_fixed_boss_hp_modes_use_same_encounter_inputs(self):
        self.arena.selected_kind, self.arena.selected_id = "boss", "dreadmaw_behemoth"
        self.arena.campaign, self.arena.stage = 2, 5
        self.arena.profile = "custom"
        self.arena.player_dps_override = 1000.0
        self.arena.scaling = "dynamic"
        self.arena.reset()
        dynamic_hp = self.arena.combat.boss_ref.max_hp
        regular_hp = self.arena.combat.arena_metrics["boss_regular_hp"]
        floor = self.arena.combat.arena_metrics["boss_dynamic_floor"]
        self.assertGreaterEqual(dynamic_hp, floor)
        self.assertGreater(dynamic_hp, regular_hp)
        self.arena.scaling = "fixed"
        self.arena.spawn()
        self.assertAlmostEqual(self.arena.combat.boss_ref.max_hp, regular_hp)

    def test_fixed_scaling_is_the_default_and_dynamic_mode_is_historical(self):
        self.assertEqual(self.arena.scaling, "fixed")
        self.assertFalse(hasattr(pve, "BOSS_RUNTIME_DPS_FACTOR"))
        self.assertEqual(arena_module.HISTORICAL_BOSS_DPS_FLOOR_FACTOR, 0.65)
        self.arena.selected_kind, self.arena.selected_id = "boss", "dreadmaw_behemoth"
        self.arena.campaign, self.arena.stage = 2, 5
        self.arena.profile = "custom"
        self.arena.player_dps_override = 10000.0
        self.arena.reset()
        regular_hp = self.arena.combat.arena_metrics["boss_regular_hp"]
        historical_floor = self.arena.combat.arena_metrics["boss_dynamic_floor"]
        self.assertEqual(self.arena.combat.boss_ref.max_hp, regular_hp)
        self.assertGreater(historical_floor, regular_hp)
        self.arena.scaling = "dynamic"
        self.arena.reset()
        self.assertEqual(self.arena.combat.boss_ref.max_hp, historical_floor)

    def test_boss_ng_plus_damage_matches_regular_spawn_without_double_scaling(self):
        self.arena.selected_kind, self.arena.selected_id = "boss", "primordial_serpent"
        self.arena.campaign, self.arena.stage = 7, 15
        self.arena.ng_plus = 3
        self.arena.profile = "custom"
        self.arena.scaling = "fixed"
        self.arena.reset()
        expected = pve.boss_stats_for_stage(15, 7, 3)
        self.assertAlmostEqual(self.arena.combat.boss_ref.max_hp, expected[0])
        self.assertEqual(self.arena.combat.boss_ref.damage, round(expected[1]))

    def test_spire_generators_follow_the_actual_scaled_pool(self):
        self.arena.selected_kind, self.arena.selected_id = "boss", "spire_walker"
        self.arena.campaign, self.arena.stage = 12, 15
        self.arena.ng_plus = 3
        self.arena.enemy_hp_scale = 0.5
        self.arena.scaling = "fixed"
        self.arena.reset()
        boss = self.arena.combat.boss_ref
        expected = boss.max_hp * pve.SPIRE_WALKER_COMBAT["module_hp_fraction"]
        self.assertEqual(len(boss.boss_modules), 2)
        for module in boss.boss_modules:
            self.assertAlmostEqual(module.max_hp, expected)

    def test_custom_build_dps_matches_configured_average(self):
        self.arena.profile = "custom"
        self.arena.player_dps_override = 250.0
        self.arena.projectiles_override = 3
        self.arena.fire_interval_override = 0.6
        self.arena.drone_count_override = 2
        self.arena.reset()
        self.assertAlmostEqual(self.arena.combat.total_dps(), 250.0, places=5)
        self.assertEqual(self.arena.combat.cannon_count, 1)
        self.assertEqual(len(self.arena.combat.main_cannon_type.projectile_angles), 3)

    def test_controls_are_isolated_and_change_only_arena_copy(self):
        self.arena.adjust("invulnerable")
        self.arena.adjust("autofire")
        self.arena.adjust("attacks")
        self.arena.adjust("movement")
        self.arena.adjust("speed")
        self.assertTrue(self.arena.combat.invulnerable)
        self.assertFalse(self.arena.combat.auto_fire_enabled)
        self.assertFalse(self.arena.combat.enemy_attacks_enabled)
        self.assertFalse(self.arena.combat.enemy_movement_enabled)
        self.assertEqual(self.arena.speed, 2.0)
        self.assertFalse(hasattr(self.source, "invulnerable"))

    def test_all_combat_modes_render_compact_interactive_layout(self):
        for tab in self.arena.TABS:
            self.arena.tab = tab
            buttons = self.arena.draw(self.fake_game._screen_surface, self.fake_game)
            self.assertIn("exit", buttons)
            self.assertTrue(buttons)
            self.assertTrue(self.arena.last_panel.width > 0)

    def test_tactical_arena_controls_and_metrics_render_at_supported_sizes(self):
        for size in ((960, 540), (1280, 720), (540, 960)):
            surface = pygame.Surface(size)
            self.fake_game._screen_surface = surface
            self.arena.tab = "KAMPF"
            buttons = {}
            for scroll in range(50):
                self.arena.scroll = scroll
                buttons.update(self.arena.draw(surface, self.fake_game))
            self.assertTrue({"test_interruptible", "test_uninterruptible", "emp", "dodge_up",
                             "dodge_down", "test_module", "defense_cycle"}
                            <= set(buttons))
            self.arena.tab = "MESSWERTE"
            self.arena.draw(surface, self.fake_game)

    def test_tactical_controls_record_metrics_without_touching_source_build(self):
        self.arena.adjust("test_interruptible")
        self.arena.combat.boss_ref.active_attack.advance(.3)
        self.arena.adjust("emp")
        self.assertEqual(self.arena.combat.arena_metrics["emp_success"], 1)
        self.arena.adjust("test_interruptible")
        self.arena.combat.boss_ref.active_attack.advance(.1)
        self.arena.combat.emp_cd = 0
        self.arena.adjust("emp")
        self.assertEqual(self.arena.combat.arena_metrics["emp_failed"], 1)
        self.arena.adjust("dodge_up")
        self.assertEqual(self.arena.combat.dodge_cd, 8.0)
        self.arena.adjust("test_module")
        module = self.arena.combat.boss_ref.boss_modules[0]
        module.hp = 5
        boss_hp = self.arena.combat.boss_ref.hp
        self.arena.combat._apply_enemy_damage(self.arena.combat.boss_ref, 10,
                                               "cannon", module=module)
        self.assertEqual(self.arena.combat.boss_ref.hp, boss_hp)
        self.assertEqual(self.arena.combat.arena_metrics["modules_destroyed"], 1)
        self.arena.adjust("defense_cycle")
        self.assertEqual(self.arena.combat.boss_ref.arena_defense_mode, "closed")
        self.assertFalse(hasattr(self.source, "arena_tactical_enabled"))


if __name__ == "__main__":
    unittest.main()
