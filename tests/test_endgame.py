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
