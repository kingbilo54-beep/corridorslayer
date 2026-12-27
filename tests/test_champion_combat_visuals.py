import unittest
from unittest.mock import patch
from combat_test_arena import ArenaCombat
from tests.test_arsenal_v2 import enemy
from champion_combat_visuals import NOVA_CONTACT, NOVA_RELEASE, body_clip


class ChampionCombatVisualTests(unittest.TestCase):
    def make_combat(self):
        c = ArenaCombat(is_idle=False)
        c.spawn_queue = 0
        c.enemies = [enemy()]
        c._dodge_base_center = (100., 270.)
        c.champ_skills = [{"key": "nova", "cd": 12., "mult": 4.},
                          {"key": "lyra", "cd": 18., "dur": 6., "crit_pct": .25}]
        c.champ_cd = [0., 0.]
        return c

    @patch("pve_system.SFX.play")
    def test_nova_contact_once_and_cooldown_begins_at_activation(self, _sound):
        c = self.make_combat()
        hp = c.enemies[0].hp
        self.assertTrue(c.activate_champ_skill(0))
        self.assertFalse(c.activate_champ_skill(0))
        self.assertEqual(c.champ_cd[0], 12.)
        self.assertEqual(body_clip(c.champion_actions[0])[0], "ascend")
        c.advance_champion_actions(NOVA_RELEASE)
        self.assertEqual(c.enemies[0].hp, hp)
        c.advance_champion_actions(NOVA_CONTACT-NOVA_RELEASE)
        after = c.enemies[0].hp
        self.assertLess(after, hp)
        c.advance_champion_actions(2)
        self.assertEqual(c.enemies[0].hp, after)
        self.assertFalse(c.champion_actions)

    @patch("pve_system.SFX.play")
    def test_simultaneous_actions_and_defeat_cleanup(self, _sound):
        c = self.make_combat()
        self.assertTrue(c.activate_champ_skill(0))
        self.assertTrue(c.activate_champ_skill(1))
        self.assertEqual(len(c.champion_actions), 2)
        self.assertEqual(c.crit_buff_t, 6.)
        c.player_hp = 0
        c.advance_champion_actions(5)
        self.assertFalse(c.champion_actions)
