import unittest
from unittest.mock import patch
from combat_test_arena import ArenaCombat
from tests.test_arsenal_v2 import enemy
from tools.champion_balance_sandbox import SandboxAction, TEST_ONLY


class ChampionSandboxTests(unittest.TestCase):
    def combat(self):
        c = ArenaCombat(is_idle=False)
        c.spawn_queue = 0
        c.enemies = [enemy()]
        c.enemies[0].hp = c.enemies[0].max_hp = 1000000
        return c

    def test_all_proposals_fire_once_and_only_after_contact(self):
        for key, spec in TEST_ONLY.items():
            with self.subTest(key=key):
                c = self.combat()
                action = SandboxAction(key, c, c.enemies[0], 100)
                self.assertEqual(action.advance(spec.events[0].time-.01), 0)
                action.advance(spec.duration)
                hp = c.enemies[0].hp
                self.assertGreater(action.damage, 0)
                self.assertEqual(action.advance(20), 0)
                self.assertEqual(c.enemies[0].hp, hp)
                self.assertTrue(action.finished)

    def test_moonfall_caps_hits_per_target(self):
        c = self.combat()
        action = SandboxAction("moonfall", c, c.enemies[0], 100)
        action.advance(5)
        self.assertEqual(action.hit_counts[id(c.enemies[0])], 2)

    def test_eclipse_does_not_mark_boss_for_slow(self):
        c = self.combat()
        c.enemies[0].is_boss = True
        action = SandboxAction("eclipse", c, c.enemies[0], 100)
        action.advance(4)
        self.assertFalse(action.controls)

    def test_production_registry_remains_unchanged(self):
        from champion_catalog import production_ids
        self.assertEqual(production_ids(), {"ingenieur", "lyra", "nova", "kuroi", "lunara", "solaris"})


    def test_kuroi_buff_is_single_use_and_expires(self):
        c = self.combat()
        action = SandboxAction("kuroi", c, c.enemies[0], 100)
        self.assertAlmostEqual(action.consume_main_salvo(100), 110)
        self.assertEqual(action.consume_main_salvo(100), 100)
        late = SandboxAction("kuroi", c, c.enemies[0], 100)
        late.advance(4.1)
        self.assertEqual(late.consume_main_salvo(100), 100)
