import random
import unittest
from unittest.mock import patch

from champion_v2 import ChampionState, RARITY, SKILLS, CAPS, XP, available
from champion_combat_v2 import ChampionRuntime
from summon_system import SummonSystem
from tests.test_arsenal_v2 import combat, enemy


class ChampionV2Tests(unittest.TestCase):
    def test_progression_caps_and_storage(self):
        s = ChampionState()
        s.add_mission_xp(10)
        self.assertTrue(all(v == 2 for v in s.xp.values()))
        s.shards["lunara"] = 180
        s.fuse("lunara")
        s.xp["lunara"] = XP[80]
        for star in range(6):
            self.assertEqual(s.level("lunara"), CAPS[star])
            self.assertEqual(len(available("lunara",star)), 1+int(star>=2)+int(star>=4))
            if star < 5: s.upgrade("lunara")
        self.assertEqual(s.shards["lunara"], 0)
        self.assertEqual(ChampionState.restore(s.serialize()).serialize(), s.serialize())

    def test_fixed_guarantee_and_cost(self):
        s = ChampionState()
        s.draws = 69
        result = s.roll(random.Random(4))
        self.assertTrue(result["kind"].startswith("guarantee"))
        self.assertEqual((result["rarity"], result["amount"], s.draws), ("L", 30, 70))
        sys = SummonSystem()
        with self.assertRaises(ValueError): sys.pull(35, "multi")
        self.assertEqual(sys.pull(36, "multi", random.Random(1))["spent"], 36)

    def test_milestones_and_captain_exclusivity(self):
        s = ChampionState()
        s.claim(15, "lunara", 15)
        with self.assertRaises(ValueError): s.claim(15, "solaris", 15)
        s.shards["lunara"] += 30
        s.fuse("lunara")
        s.shards["ingenieur"] = 30
        s.fuse("ingenieur")
        with self.assertRaises(ValueError): s.equip(0, "ingenieur")
        s.equip(0, "lunara")
        s.equip(1, "lunara")
        self.assertEqual(s.equipped[:2], [None, "lunara"])

    def test_legacy_migration_preserves_and_rejects_unknown(self):
        sys = SummonSystem()
        old = {"owned":{"ingenieur":3,"lunara":1}, "equipped":["ingenieur","lunara",None],
               "champion_levels":{"ingenieur":8}, "champion_xp":{"ingenieur":5},
               "pity_legendary":3}
        sys.restore(old)
        self.assertEqual(sys.v2.shards["ingenieur"], 0)
        self.assertEqual(sys.v2.equipped[:2], ["lunara","ingenieur"])
        self.assertEqual(sys.v2.draws, 4)
        snapshot = sys.serialize()
        sys.restore(snapshot)
        self.assertEqual(sys.serialize(), snapshot)
        with self.assertRaises(ValueError): sys.restore({"owned":{"unknown":1}})

    def test_schema_two_preserves_earned_levels_above_first_cap(self):
        sys = SummonSystem()
        old = {"champion_schema": 2, "owned": {"nova": 2},
               "equipped": ["nova", None, None], "champion_levels": {"nova": 71},
               "champion_xp": {"nova": 17}, "pity_legendary": 2}
        sys.restore(old)
        self.assertEqual((sys.v2.level("nova"), sys.v2.stars["nova"]), (71, 4))
        self.assertEqual(sys.v2.legacy, old)
        import rpg_config
        expected = 17*(XP[72]-XP[71])//rpg_config.legacy_champion_xp_for_level(71)
        self.assertEqual(sys.v2.xp["nova"], XP[71]+expected)

    def test_unknown_v2_fields_and_bad_claims_are_rejected(self):
        state=ChampionState().serialize()
        with self.assertRaises(ValueError):
            ChampionState.restore(dict(state, future_progress=1))
        with self.assertRaises(ValueError):
            ChampionState.restore(dict(state, claimed=[[]]))
        sys=SummonSystem()
        with self.assertRaises(ValueError):
            sys.restore({"champion_schema":2, "owned":{"ingenieur":1},
                         "legacy_snapshot":{"owned":{"unbekannt":2}}})

    def test_legacy_partial_xp_uses_historical_level_cost(self):
        sys=SummonSystem()
        sys.restore({"champion_schema":2, "owned":{"nova":1}, "equipped":[None,"nova",None],
                     "champion_levels":{"nova":10}, "champion_xp":{"nova":200}})
        self.assertEqual(sys.v2.level("nova"),10)
        self.assertEqual(sys.v2.xp["nova"], XP[10]+200*(XP[11]-XP[10])//415)

    def setup_combat(self, key, variant=0, stars=5, boss=False):
        e = enemy(x=350, boss=boss, kind="astral_centaur" if boss else "eye")
        c = combat({}, e)
        s = SummonSystem()
        s.v2.stars[key] = stars
        s.v2.selected[key] = variant
        c.champ_skills = [s.skill(key)]
        c.champ_cd = [0.]
        c._last_combat_center = (100.,270.)
        return c,e

    @patch("pve_system.SFX.play")
    def test_each_damage_ability_and_no_early_hits(self, _sound):
        for key, variant in (("nova",0),("kuroi",0),("lunara",0),("lunara",1),
                             ("lunara",2),("solaris",0),("solaris",1),("solaris",2)):
            with self.subTest(key=key,variant=variant):
                c,e = self.setup_combat(key,variant)
                hp=e.hp
                self.assertTrue(c.activate_champ_skill(0))
                c.advance_champion_actions(.1)
                self.assertEqual(e.hp,hp)
                for _ in range(400): c.advance_champion_actions(1/30)
                self.assertLess(e.hp,hp)
                self.assertFalse(c.champion_actions)

    @patch("pve_system.SFX.play")
    def test_heal_and_crit_only_after_cast(self, _sound):
        c,e = self.setup_combat("ingenieur")
        c.player_hp=c.max_player_hp*.4
        c.activate_champ_skill(0)
        c.advance_champion_actions(1.)
        self.assertAlmostEqual(c.player_hp,c.max_player_hp*.4)
        c.advance_champion_actions(1.)
        self.assertGreater(c.player_hp,c.max_player_hp*.4)
        c,e = self.setup_combat("lyra")
        c.activate_champ_skill(0)
        c.advance_champion_actions(2.)
        self.assertAlmostEqual(c._champion_v2().crit_bonus(c,e),.23)

    @patch("pve_system.SFX.play")
    def test_projectile_misses_and_transformation_cleans(self, _sound):
        c,e = self.setup_combat("nova")
        c.activate_champ_skill(0)
        c.advance_champion_actions(2.5625)
        self.assertEqual(len(c._champion_v2().shots),1)
        hp=e.hp
        e.y += 300
        c.advance_champion_actions(2)
        self.assertEqual(e.hp,hp)
        c.player_hp=0
        c.advance_champion_actions(1)
        self.assertFalse(c.champion_actions)
        self.assertFalse(c._champion_v2().shots)

    def test_captain_limits(self):
        c,e = self.setup_combat("lunara",boss=True)
        c.champ_skills[0]["captain"]=True
        r=c._champion_v2()
        self.assertEqual(r.guard(c,100,e,False), 100-min(20,c.max_player_hp*.04))
        self.assertEqual(r.guard(c,100,e,False),100)
        c.champ_skills[0]["key"]="solaris"
        self.assertEqual(r.main_salvo_bonus(c,0),0.)
        r.clock=10.
        self.assertEqual(r.main_salvo_bonus(c,1),.25)
        self.assertEqual(r.main_salvo_bonus(c,1),.25)
        self.assertEqual(r.main_salvo_bonus(c,2),0.)

    @patch("pve_system.SFX.play")
    def test_all_abilities_in_pve_update(self, _sound):
        for key, variant in (("ingenieur",0),("lyra",0),("nova",0),("kuroi",0),
                             ("lunara",0),("lunara",1),("lunara",2),
                             ("solaris",0),("solaris",1),("solaris",2)):
            with self.subTest(key=key, variant=variant):
                c,e = self.setup_combat(key,variant,boss=True)
                c.auto_fire_enabled = False
                c.player_hp = c.max_player_hp*.4
                self.assertTrue(c.activate_champ_skill(0))
                for _ in range(330):
                    c.update(1/30, (100,270), [(155,270)])
                r = c._champion_v2()
                self.assertFalse(c.champion_actions)
                self.assertEqual(r.metrics["activations"], 1)
                if key == "ingenieur":
                    self.assertGreater(r.metrics["healing"], 0)
                elif key == "lyra":
                    self.assertGreater(r.crit_until, 0)
                else:
                    self.assertGreater(r.metrics["damage"], 0)

    def test_radiance_requires_clear_line_and_slows_do_not_stack(self):
        c,e = self.setup_combat("solaris",1)
        blocker=enemy(x=220)
        c.enemies.append(blocker)
        r=c._champion_v2()
        self.assertFalse(r.clear_beam(c,e))
        c.enemies.remove(blocker)
        self.assertTrue(r.clear_beam(c,e))
        r.slow(e,.25,3)
        r.slow(e,.1,1)
        self.assertAlmostEqual(r.speed_factor(e),.75)
        r.clock=4
        r.slow(e,.1,1)
        self.assertAlmostEqual(r.speed_factor(e),.9)

    @patch("pve_system.SFX.play")
    def test_moonfall_keeps_all_four_events_after_cast(self, _sound):
        c,e = self.setup_combat("lunara",2,boss=True)
        other=enemy(x=360, y=270)
        c.enemies.append(other)
        self.assertTrue(c.activate_champ_skill(0))
        c.advance_champion_actions(2.1)
        r=c._champion_v2()
        self.assertEqual(r.metrics["contacts"], 2)
        c.advance_champion_actions(.7)
        self.assertEqual(r.metrics["contacts"], 4)
        self.assertFalse(c.champion_actions)

    @patch("pve_system.SFX.play")
    def test_projectile_hits_intervening_enemy_first(self, _sound):
        c,e = self.setup_combat("nova")
        blocker=enemy(x=225)
        c.enemies.append(blocker)
        c.manual_target=e
        hp, blocked_hp=e.hp,blocker.hp
        self.assertTrue(c.activate_champ_skill(0))
        c.advance_champion_actions(4.5)
        self.assertEqual(e.hp,hp)
        self.assertLess(blocker.hp,blocked_hp)
