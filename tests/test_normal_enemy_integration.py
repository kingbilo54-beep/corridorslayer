import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("CS_DATA_DIR", tempfile.mkdtemp(prefix="cs_normal_tests_"))

from PIL import Image
import campaign_system
import combat_test_arena
import normal_enemy_assets as art
import normal_enemy_combat as normal
import normal_enemy_shapes as shapes
import pve_system as pve


class NormalEnemyIntegrationTests(unittest.TestCase):
    def test_complete_source_inventory_and_grids(self):
        roster = {kind for planet in campaign_system.PLANETS.values()
                  for kind in planet["roster"]}
        self.assertEqual(set(normal.PROFILES), roster)
        paths = []
        for kind, profile in normal.PROFILES.items():
            states = ["idle", "move", "attack", "hurt", "death"]
            if profile.projectile:
                states += ["fx_projectile", "fx_impact"]
            for state in states:
                path = art.ROOT / ("enemy_" + kind) / (art.FILES.get(state, state) + ".png")
                paths.append(path)
                with self.subTest(kind=kind, state=state), Image.open(path) as image:
                    cols, rows = art.GRIDS[state]
                    self.assertEqual((image.width % cols, image.height % rows), (0, 0))
                    self.assertIn("A", image.getbands())
        self.assertEqual(len(set(paths)), 64)

    def test_all_normal_types_spawn_in_real_campaigns(self):
        spawned = set()
        for campaign in campaign_system.PLANETS:
            for stage in range(1, 16):
                if (pve.boss_cfg_for(campaign, stage)
                        or campaign_system.elite_type_for(campaign, stage)):
                    continue
                combat = pve.PvECombat(False, campaign_id=campaign, stage_id=stage,
                                       ship_level=99)
                for _ in range(4):
                    combat.enemies.clear()
                    combat._spawn_single_enemy()
                    for enemy in combat.enemies:
                        self.assertFalse(enemy.is_boss)
                        spawned.add(enemy.enemy_type)
        self.assertEqual(spawned, set(normal.PROFILES))

    def test_rendered_frames_fit_their_common_canvas(self):
        for kind in normal.PROFILES:
            for state in ("idle", "move", "attack", "hurt", "death"):
                with self.subTest(kind=kind, state=state):
                    frames = art.clip(kind, state)
                    cols, rows = art.GRIDS[state]
                    self.assertEqual(len(frames), cols * rows)
                    self.assertEqual(len({f.get_size() for f in frames}), 1)
                    for frame in frames:
                        rect = frame.get_bounding_rect()
                        self.assertTrue(rect.width and rect.height)
                        self.assertTrue(frame.get_rect().contains(rect))
                        self.assertGreater(rect.left, 0)
                        self.assertLess(rect.right, frame.get_width())
                        self.assertGreater(rect.top, 0)
                        self.assertLess(rect.bottom, frame.get_height())

    def test_contact_and_projectile_release_at_authored_frame(self):
        for kind, profile in normal.PROFILES.items():
            with self.subTest(kind=kind):
                combat = pve.PvECombat(False)
                combat.spawn_queue = 0
                combat.max_player_hp = combat.player_hp = 100000
                enemy = pve.Enemy(kind, 1000, 1000, 20, 10000, 0, kind,
                                  x=400, y=270, attack_cooldown=0)
                enemy.base_y = 270
                combat.enemies = [enemy]
                for _ in range(60):
                    combat.update(.001, (100, 270), [])
                    if enemy.normal_action.stage == "attack":
                        break
                self.assertEqual(enemy.normal_action.stage, "attack")
                enemy.attack_cooldown = 1000
                release = profile.duration * profile.release_frame / normal.FRAME_COUNT
                combat.update(release - .001, (100, 270), [])
                self.assertFalse(enemy.normal_action.released)
                self.assertFalse(combat.projectiles)
                combat.update(.002, (100, 270), [])
                self.assertTrue(enemy.normal_action.released)
                self.assertEqual(len(combat.projectiles), int(bool(profile.projectile)))
                if profile.projectile:
                    self.assertEqual(combat.projectiles[0].normal_fx_kind, kind)
                else:
                    self.assertTrue(shapes.shape(kind, "contact", 7))
                combat.update(1., (100, 270), [])
                self.assertEqual(enemy.normal_action.stage, "approach")

    def test_death_is_played_once_and_stage_waits_for_it(self):
        combat = pve.PvECombat(False)
        combat.spawn_queue = 0
        enemy = pve.Enemy("test", 10, 10, 10, 0, 1, "skitter",
                          x=400, y=270, attack_cooldown=100)
        enemy.base_y = 270
        combat.enemies = [enemy]
        combat.projectiles = [pve.Projectile(
            300, 270, 1, 0, 50, (100, 240, 255), 3, speed=600, kind="player")]
        combat.update(.2, (100, 270), [])
        self.assertNotIn(enemy, combat.enemies)
        self.assertEqual(len(combat.normal_deaths), 1)
        self.assertFalse(combat.stage_cleared)
        self.assertEqual(combat._apply_enemy_damage(enemy, 50), 0)
        self.assertEqual(len(combat.normal_deaths), 1)
        credits = combat.credits
        combat.update(normal.DEATH_SECONDS + .01, (100, 270), [])
        self.assertFalse(combat.normal_deaths)
        self.assertTrue(combat.stage_cleared)
        self.assertEqual(combat.credits, credits)

    def test_arena_uses_same_controller_and_reset_clears_effects(self):
        source = pve.PvECombat(False)
        game = SimpleNamespace(pve=source, modules=SimpleNamespace(ship_level=1))
        arena = combat_test_arena.CombatTestArena(game)
        arena.selected_kind, arena.selected_id = "normal", "husk"
        arena.enemy_count = 1
        arena.spawn()
        enemy = arena.combat.enemies[0]
        enemy.x, enemy.y, enemy.speed = 400, 270, 10000
        enemy.base_y, enemy.attack_cooldown = 270, 0
        arena.combat.update(.1, (100, 270), [])
        self.assertIsNotNone(enemy.normal_action)
        arena.combat._apply_enemy_damage(enemy, enemy.max_hp * 2)
        self.assertTrue(arena.combat.normal_deaths)
        arena.combat.normal_impacts.append({"kind": "carrier", "age": 0.})
        arena.spawn()
        self.assertFalse(arena.combat.normal_deaths)
        self.assertFalse(arena.combat.normal_impacts)
        arena.reset()
        self.assertFalse(arena.combat.normal_deaths)


if __name__ == "__main__":
    unittest.main()
