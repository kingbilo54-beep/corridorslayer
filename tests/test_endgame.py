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
        self.assertEqual(eg.Mission(5, 6, 1, 10).boss_stats(), (907500, 8528))
        self.assertEqual(m.ng_plus, 11)
