import unittest

import endgame as eg
from module_system import FortressModules


class Progression(unittest.TestCase):
    def setUp(self):
        self.m = FortressModules(persistence_enabled=False)

    def test_middle(self):
        m = self.m
        self.assertTrue(eg.lock_reason(m, eg.Mission(1, 1)))
        m.completed_stages = [(15, 15)]
        for area in range(1, 6):
            self.assertTrue(eg.lock_reason(m, eg.Mission(area, 6)))
            for number in (1, 2, 4, 5, 6):
                mission = eg.Mission(area, number)
                self.assertTrue(eg.record_win(m, mission))
                self.assertFalse(eg.record_win(m, mission))
            self.assertFalse(eg.lock_reason(m, eg.Mission(area, 3)))
        self.assertEqual(len(m.endgame["wins"]), 25)
        self.assertEqual(eg.clean(m.endgame), m.endgame)
        self.assertEqual(m.completed_stages, [(15, 15)])

    def test_high(self):
        self.m.ng_plus = 1
        self.assertTrue(eg.lock_reason(self.m, eg.Mission(1, 1, 1)))
        for grade in (0, 1):
            for area in range(1, 6):
                for number in (1, 3, 4, 5, 6):
                    eg.record_win(self.m, eg.Mission(area, number, grade))
        self.assertEqual(eg.Mission(5, 6, 1).boss_stats(), (825000, 8200))
        self.assertEqual(eg.Mission(1, 5, 1).normal_stats(1000, 100), (1725, 150))

    def test_ng(self):
        m = self.m
        m.ng_plus = 9
        mission = eg.Mission(1, 1, 0, 10)
        self.assertTrue(eg.lock_reason(m, mission))
        m.ng_plus = 11
        self.assertTrue(eg.record_win(m, mission, 15, 75))
        self.assertFalse(eg.record_win(m, eg.Mission(1, 1), 12, 50))
        self.assertEqual(len(m.endgame["records"]), 2)
        self.assertEqual(eg.Mission(5, 6, 1, 10).boss_stats(), (1320000, 36900))
        self.assertEqual(m.ng_plus, 11)

    def test_director(self):
        from endgame_combat import Director
        from pve_system import PvECombat
        for area, name in enumerate(("obsidian_mantis", "spire_walker", "dreadmaw_behemoth",
                                     "colossal_armadillo", "astral_centaur"), 1):
            c = PvECombat(is_idle=False)
            d = Director(eg.Mission(area, 6, 1, 10))
            d.start(c)
            c.update(1/30, (120, 270), [(150, 270)])
            self.assertEqual(c.boss_ref.enemy_type, name)
            self.assertEqual(c.boss_ref.max_hp, d.mission.boss_stats()[0])

    def test_specials(self):
        from endgame_combat import Director
        from pve_system import PvECombat
        for area in range(1, 6):
            c = PvECombat(is_idle=False)
            d = Director(eg.Mission(area, 1))
            d.start(c)
            c.main_fire_enabled = False
            c.update(1/30, (120, 270), [(150, 270)])
            s = d.special
            s.owner.x = 400
            c.update(1/30, (120, 270), [(150, 270)])
            self.assertEqual(s.remaining, s.warning)
            if area == 2:
                c._spawn_single_enemy(forced_type="husk")
            s.advance(c, s.warning, 120, 270)
            if area == 1:
                self.assertEqual(len(c.enemies), 4)
            elif area == 2:
                self.assertTrue(d.protected(c.enemies[-1]))
            elif area == 3:
                self.assertFalse(c.activate_shield_guard())
                self.assertTrue(d.blocked_until > c.combat_time)
            elif area == 4:
                self.assertEqual(len(c.projectiles), 3)
            else:
                self.assertTrue(c.hit_events)

    def test_equipment(self):
        import interior_research as tech
        from research_combat import ResearchCombat
        from pve_system import Projectile
        state = tech.empty()
        state["researched"] = ["F03"]
        self.assertTrue(tech.requirements("F12", state, 12, {"lab": 4}, 5))
        state["plans"] = ["F12"]
        self.assertFalse(tech.requirements("F12", state, 12, {"lab": 4}, 5))
        state["inventory"] = ["F12", "F14"]
        tech.equip(state, "weapon", "F14")
        tech.equip(state, "ammo", "F12")
        combat = ResearchCombat(tech.clean(state)["loadout"])
        for i in range(4):
            shot = Projectile(0, 0, 1, 0, 100, (), 4)
            self.assertEqual(combat.direct_hit(shot, None), (.8, i == 3))
            self.assertEqual(combat.direct_hit(shot, object()), (1.2, False))

    def test_rewards(self):
        m = self.m
        m.ng_plus = 10
        total = [0, 0, 0]
        for grade in (0, 1):
            for area in range(1, 6):
                for number in range(1, 7):
                    mission = eg.Mission(area, number, grade, 0, bool(grade and number == 6))
                    award = eg.award(m, mission, 10, 90, 100, True)
                    total = [x+y for x, y in zip(total, award)]
        self.assertEqual(total, [200000, 25, 65])
        mission = eg.Mission(5, 6, 1, 10, True)
        for i in range(15):
            amount = eg.award(m, mission, 10, 90, 200, True)
            self.assertEqual(amount[2], 0)
        self.assertEqual(eg.remaining(m.endgame, 200), (0, 0))
        self.assertEqual(eg.remaining(m.endgame, 86600), (30000, 5))
        shards = {"nova": 0}
        eg.claim(m.endgame, "nova", mission.key, shards)
        with self.assertRaises(ValueError):
            eg.claim(eg.clean(m.endgame), "nova", mission.key, shards)
        self.assertEqual(shards["nova"], 2)

    def test_precision_cannot_be_bypassed(self):
        from endgame_combat import Director
        from pve_system import PvECombat
        c = PvECombat(is_idle=False)
        d = Director(eg.Mission(5, 6, 1, 0, True))
        d.start(c)
        c.update(1/30, (120, 270), [(150, 270)])
        boss = c.boss_ref
        self.assertEqual(c._apply_enemy_damage(boss, 1e9), 0)
        boss.x = 400
        boss.boss_sequence_key = "centaur_charge"
        d.observe(c, boss)
        d.contact(c, boss)
        self.assertTrue(d.failed)
        self.assertFalse(d.precision_passed)
        self.assertGreater(c._apply_enemy_damage(boss, 10), 0)

    def test_ng_challenge_and_heavy_attack_scope(self):
        from endgame_combat import Director
        from pve_system import PvECombat
        from unittest.mock import patch
        self.assertEqual(eg.Mission(5, 6, 0).heavy_multiplier, 1)
        self.assertEqual(eg.Mission(4, 6, 1).heavy_multiplier, 1)
        self.assertEqual(eg.Mission(5, 5, 1).heavy_multiplier, 1)
        self.assertEqual(eg.Mission(5, 6, 1).heavy_multiplier, 3)
        self.assertEqual(eg.Mission(1, 1, 1, 10).normal_stats(1000, 100), (1840, 350))
        for ng in (0, 10):
            c = PvECombat(False)
            d = Director(eg.Mission(5, 6, 1, ng))
            d.start(c)
            c.update(1/30, (120, 270), [(150, 270)])
            boss = c.boss_ref
            boss.x = 400
            with patch.object(c, "_ship_damage") as hit:
                d.advance(c, 2.1, 120, 270)
                self.assertEqual(d.rift_pressure is not None, bool(ng))
                d.advance(c, 1.6, 120, 270)
                self.assertEqual(hit.call_count, int(bool(ng)))
                if ng:
                    self.assertEqual(hit.call_args.args[0], 36900 * 3)
                    self.assertEqual(d.rift_count, 1)
                boss.boss_phase = 2
                d.advance(c, .1, 120, 270)
                d.advance(c, 1.5, 120, 270)
                self.assertEqual(hit.call_args.args[0], boss.damage * 3)
                self.assertEqual(d.pressure_hits, 1)
                d.advance(c, .1, 120, 270)
                self.assertEqual(hit.call_count, 1 + int(bool(ng)))

    def test_nullpoint_charge_is_triple_only_on_high(self):
        from endgame_combat import Director
        import enemy_damage_balance as balance
        import pve_system as pve
        from unittest.mock import patch
        for grade in (0, 1):
            for phase in (1, 2):
                c = pve.PvECombat(False)
                d = Director(eg.Mission(5, 6, grade))
                d.start(c)
                c.update(1/30, (120, 270), [(150, 270)])
                boss = c.boss_ref
                if phase == 2:
                    c._apply_enemy_damage(boss, 1e9)
                    c._advance_boss_phases(boss.boss_phase_duration + .01)
                boss.x, boss.y = 390., 270.
                boss.boss_sequence_wait = 0.
                boss.boss_sequence_cursor = 1
                with patch.object(pve.hit_geometry, "bodies_touch", return_value=True), \
                        patch.object(c, "_apply_player_damage", return_value=0.) as hit:
                    c._update_authored_boss(boss, 100., 270., .7)
                self.assertEqual(boss.boss_sequence_key, "centaur_charge")
                hit.assert_called_once()
                expected = boss.damage * balance.boss_hit_scale("contact", "centaur_charge") * 1.85
                self.assertAlmostEqual(hit.call_args.args[0], expected * (3 if grade else 1))

    def test_phase_pulse(self):
        from endgame_combat import Director
        from pve_system import PvECombat
        c = PvECombat(is_idle=False)
        d = Director(eg.Mission(5, 6, 1))
        d.start(c)
        c.update(1/30, (120, 270), [(150, 270)])
        boss = c.boss_ref
        boss.boss_phase = 2
        boss.x = 400
        d.advance(c, .1, 120, 270)
        self.assertTrue(d.protected_body(boss))
        d.advance(c, 1.5, 120, 400)
        self.assertFalse(d.protected_body(boss))
        self.assertEqual(d.pressure_hits, 0)
        self.assertEqual(c.dodge_avoided_hits, 1)

    def test_map_and_recovery(self):
        import os
        import tempfile
        from unittest.mock import patch
        import pygame
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp, patch.dict(
                os.environ, {"CS_DATA_DIR": temp}):
            import main
            pygame.init()
            pygame.display.set_mode((960, 540))
            game = main.Game()
            game.modules.persistence_enabled = False
            game.modules.ng_plus = 1
            game.state = game.STAGES
            game.draw_stages()
            self.assertIn("map_end", game._ui)
            game._fire("map_end")
            for size in ((960, 540), (540, 960)):
                game.draw_endgame(pygame.Surface(size), main.Btn, main.draw_compact_btn)
                self.assertIn("end_stage_1", game._ui)
            game._fire("end_stage_1")
            game.update(1/30)
            game.draw_playing()
            self.assertEqual(game.pve.enemies[0].name, "Splitterträger")
            game.pve.stage_cleared = True
            credits = game.modules.credits
            with patch.object(game, "_save_modules", return_value=False):
                game._end_advance()
            self.assertEqual(game.modules.credits, credits)
            self.assertEqual(game.modules.endgame["wins"], [])
            game._end_advance()
            self.assertEqual(game.modules.credits, credits + 2000)
            self.assertEqual(game.state, game.ENDGAME)
            self.assertEqual(game.modules.ng_plus, 1)
            self.assertEqual(game.modules.completed_stages, [])
            game._fire("end_grade")
            game._fire("end_stage_1")
            self.assertEqual(game.state, game.ENDGAME)
