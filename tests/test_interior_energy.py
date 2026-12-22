"""Reactor, defense, research reserves and isolated PvE regressions."""
import itertools
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import interior_energy as energy
import interior_research as tech
from module_system import FortressModules
from tests.test_arsenal_v2 import combat, enemy, step
from tests.test_interior_research import rich
import pve_system as pve


class EnergyRules(unittest.TestCase):
    def test_all_allocations_and_transfer_limits(self):
        for rank, budget in ((1, 6), (2, 8)):
            for allocation in itertools.product(range(5), repeat=3):
                if sum(allocation) != budget:
                    continue
                config = energy.clean_config({"allocation": allocation}, rank, 3)
                self.assertEqual(config["allocation"], list(allocation))
                energy.validate_config(config, rank, 3)
                r = energy.EnergyRuntime(rank, 3, config)
                self.assertEqual(r.factors(), (1+.08*(allocation[0]-2),
                    1+.08*(allocation[1]-2), 1-.06*(allocation[2]-2)))
        r = energy.EnergyRuntime(1, 1)
        self.assertTrue(r.transfer(2, 0))
        self.assertEqual(r.allocation, [3, 2, 1])
        self.assertFalse(r.transfer(1, 0))
        r.advance(2)
        self.assertTrue(r.transfer(1, 0))
        r.advance(2)
        self.assertFalse(r.transfer(2, 0))
        self.assertEqual(energy.clean_config({"allocation": [2, 2, 2]}, 2, 1)["allocation"], [3, 3, 2])
        for bad in ([5, 1, 0], [1, 1, 1], [True, 3, 2]):
            with self.assertRaises(ValueError):
                energy.validate_config({"allocation":bad, "defense":["kinetic"],
                                       "reserve_mode":"field"}, 1, 1)
        self.assertFalse(energy.EnergyRuntime().transfer(0, 1))

    def test_defense_direction_class_caps_and_cooldowns(self):
        r = energy.EnergyRuntime(2, 3, {"allocation":[2,2,4], "defense":["kinetic","beam"]})
        self.assertTrue(r.activate("kinetic", 100000))
        self.assertFalse(r.activate("beam", 100000))
        self.assertEqual(r.mitigate(1000, "projectile", (1, 0)), 880)
        self.assertEqual(r.mitigate(1000, "beam", (-1, 0)), 880)
        self.assertEqual(r.mitigate(1000, "projectile", (-1, 0)), 660)
        self.assertAlmostEqual(r.mitigate(40000, "projectile", (-1, 0)), 35200-3780)
        self.assertEqual(r.active["limit"], 0)
        r.advance(3)
        self.assertTrue(r.activate("beam", 100000))
        self.assertFalse(r.activate("kinetic", 100000))
        r.advance(3)
        self.assertEqual(r.mitigate(1000, "beam", duration=1), 880)
        self.assertEqual(r.metrics["prevented_kinetic"], 4000)
        r.advance(20)
        self.assertTrue(r.activate("kinetic", 100000))
        self.assertFalse(r.activate("shock", 100000))

    def test_continuous_overlap_and_shared_cap(self):
        for fps in (30, 60, 144):
            r = energy.EnergyRuntime(1, 2, {"allocation":[2,2,2], "defense":["beam","kinetic"]})
            r.advance(1)
            r.activate("beam", 100000)
            total = 0.
            for _ in range(3*fps):
                r.advance(1/fps)
                total += r.mitigate(1000/fps, "beam", duration=1/fps)
            self.assertAlmostEqual(total, 2400, places=5)
        r = energy.EnergyRuntime(0, 3, {"defense":["shock","beam"]})
        self.assertTrue(r.activate("shock", 100000))
        self.assertEqual(r.mitigate(1000, "contact"), 650)
        self.assertEqual(r.mitigate(1000, "area"), 650)
        self.assertEqual(r.mitigate(1000, "debt"), 1000)
        self.assertFalse(r.activate("beam", 100000))

    def test_reserve_once_and_exclusions(self):
        r = energy.EnergyRuntime(2, 3, {"reserve_mode":"command"}, "F11")
        self.assertTrue(r.can_reserve("command"))
        self.assertFalse(r.can_reserve("field"))
        self.assertTrue(r.consume_reserve("command"))
        self.assertFalse(r.consume_reserve("command"))
        self.assertFalse(energy.EnergyRuntime(2, 3, {}, "F05").can_reserve("field"))


class EnergyIntegration(unittest.TestCase):
    def test_rooms_purchase_save_and_legacy(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"slot.json"
            m = rich(path)
            m.highest_campaign = 4
            m.save()
            for room in (energy.REACTOR, energy.DEFENSE):
                while m.fortress_rooms.get(room, 0) < (2 if room == energy.REACTOR else 3):
                    m.upgrade_room(room)
            m.configure_interior_energy({"allocation":[4,2,2], "defense":["shock","beam"],
                                         "reserve_mode":"command"})
            n = FortressModules(save_path=path)
            self.assertEqual(n.interior_energy_config["allocation"], [4,2,2])
            self.assertEqual(n.interior_energy_config["defense"], ["shock","beam"])
            before = n.interior_energy_config.copy()
            with patch.object(n, "save", return_value=False):
                with self.assertRaises(OSError):
                    n.configure_interior_energy({"allocation":[2,2,4], "defense":["kinetic","beam"],
                                                 "reserve_mode":"field"})
            self.assertEqual(n.interior_energy_config, before)
            with self.assertRaises(ValueError):
                n.configure_interior_energy({"allocation":[4,4,4], "defense":["kinetic","beam"],
                                             "reserve_mode":"field"})

    def test_research_gates_and_conversion(self):
        m = rich()
        m.interior_research["researched"] = ["F05"]
        m.research_action("craft", "F05", now=100)
        with self.assertRaises(ValueError):
            m.research_action("start", "F08", now=100)
        m.fortress_rooms.update(reactor_chamber=2, defense_center=2)
        m.research_action("start", "F08", now=100)
        m.interior_research = m.research_view(3100)
        self.assertIn("F08", m.interior_research["researched"])
        m.research_action("craft", "F08", now=3100)
        self.assertNotIn("F05", m.interior_research["inventory"])
        m.research_action("equip", "F08", "aux", now=3100)
        m.fortress_rooms["defense_center"] = 1
        with self.assertRaises(ValueError):
            m.research_action("start", "F11", now=3100)
        m.fortress_rooms["defense_center"] = 2
        m.research_action("start", "F11", now=3100)
        m.interior_research = m.research_view(8500)
        m.research_action("equip", None, "aux", now=8500)
        m.research_action("craft", "F11", now=8500)
        m.research_action("equip", "F11", "aux", now=8500)
        self.assertNotIn("F08", m.interior_research["inventory"])
        self.assertEqual(m.interior_research["loadout"]["aux"], "F11")

    def test_outgoing_and_incoming_apply_once(self):
        c = combat({}, enemy(350))
        cannon, drone = c.cannon_dps(), c.drone_dps()
        c.configure_interior_energy(2, 3, {"allocation":[4,2,2], "defense":["kinetic","beam"]})
        self.assertAlmostEqual(c.cannon_dps(), cannon*1.16)
        self.assertAlmostEqual(c.drone_dps(), drone)
        base = c.arsenal_runtime.stats.main_damage
        c._fire_arsenal_salvo((155,270), c.enemies, 100)
        self.assertAlmostEqual(c.projectiles[0].damage, base*1.16)
        c.max_player_hp = c.player_hp = 100000
        with patch.object(c, "mod", return_value=0):
            self.assertTrue(c.energy_activate("kinetic"))
            self.assertAlmostEqual(c._apply_player_damage(1000, 100, 270,
                projectile_direction=(-1,0), attack_kind="projectile"), 750)
            self.assertAlmostEqual(c._apply_player_damage(1000, 100, 270, attack_kind="area"), 1000)
            self.assertAlmostEqual(c._apply_player_damage(1000, 100, 270, hostile=False), 1000)

    def test_shield_field_and_bastion_debt_use_one_damage_path(self):
        c = combat({}, enemy())
        from skilltree_v2 import arsenal
        c.enable_arsenal({}, arsenal.Loadout(), bastion_ranks={})
        c.gear_mods["dr_pct"] = .2
        c.max_player_hp, c.player_hp = 100000, 40000
        c.configure_research({"weapon":"standard", "ammo":None, "aux":"F08"})
        c.configure_interior_energy(2, 3, {"allocation":[2,2,4], "defense":["kinetic","beam"]})
        c.configure_interior_command(5, ["bastion"])
        self.assertEqual(c.activate_interior_command("bastion"), "")
        self.assertTrue(c.activate_shield_guard())
        self.assertTrue(c.research_action("field"))
        self.assertTrue(c.energy_activate("kinetic"))
        hit = lambda: c._apply_player_damage(60000, 100, 270,
                                            projectile_direction=(-1,0), attack_kind="projectile")
        self.assertAlmostEqual(hit(), 0)
        self.assertAlmostEqual(c.research.field_hp, 80)
        self.assertAlmostEqual(hit(), 3648)
        self.assertAlmostEqual(c.command_room.debt, 5472)
        self.assertAlmostEqual(c.energy_room.metrics["prevented_kinetic"], 4000)

    def test_beam_and_shock_in_central_damage_path(self):
        from skilltree_v2 import arsenal
        for fps in (30, 60, 144):
            c = combat({}, enemy())
            c.enable_arsenal({}, arsenal.Loadout(), bastion_ranks={})
            c.max_player_hp = c.player_hp = 100000
            c.gear_mods["dr_pct"] = 0.
            c.configure_interior_energy(2, 3, {"allocation":[3,3,2], "defense":["beam","shock"]})
            self.assertTrue(c.energy_activate("beam"))
            dt, total = 1./fps, 0.
            for _ in range(3*fps):
                c.energy_room.advance(dt)
                c.bastion_runtime.advance(dt, False)
                total += c._apply_player_damage(1000*dt, 100, 270, continuous=True,
                                                 duration=dt, attack_kind="beam")
            self.assertAlmostEqual(total, 2400, places=5)
            self.assertTrue(c.energy_activate("shock"))
            self.assertAlmostEqual(c._apply_player_damage(1000, 100, 270, attack_kind="area"), 650)

    def test_projectile_keeps_source_factor_after_transfer(self):
        c = combat({}, enemy())
        c.configure_interior_energy(1, 0, {"allocation":[4,2,0]})
        c._fire_arsenal_salvo((155,270), c.enemies, 100)
        damage = c.projectiles[0].damage
        self.assertTrue(c.energy_transfer(0, 2))
        self.assertEqual(c.projectiles[0].damage, damage)
        self.assertAlmostEqual(c._energy_factor(0), 1.08)

    def test_command_reserve_is_spent_only_on_success(self):
        target = enemy(350, boss=True)
        c = combat({}, target)
        c.configure_research({"weapon":"standard", "ammo":None, "aux":"F11"})
        c.configure_interior_energy(2, 2, {"reserve_mode":"command"})
        c.configure_interior_command(5, ["focus", "total", "bastion"])
        c.command_room.points = 20
        self.assertTrue(c.activate_interior_command("focus", target=target, preview=True))
        self.assertEqual(c.activate_interior_command("focus", target=target, use_reserve=True, preview=True), "")
        self.assertTrue(c.energy_room.reserve_available)
        self.assertTrue(c.activate_interior_command("total", use_reserve=True))
        self.assertTrue(c.energy_room.reserve_available)
        self.assertEqual(c.activate_interior_command("focus", target=target, use_reserve=True), "")
        self.assertEqual(c.command_room.points, 0)
        self.assertFalse(c.energy_room.reserve_available)
        self.assertTrue(c.activate_interior_command("focus", target=target, use_reserve=True))

    def test_field_reserve_does_not_duplicate_charges(self):
        c = combat({}, enemy())
        c.configure_research({"weapon":"standard", "ammo":None, "aux":"F08"})
        c.configure_interior_energy(1, 1, {"reserve_mode":"field"})
        self.assertFalse(c.research_action("reserve_field"))
        self.assertTrue(c.research_action("field"))
        step(c, 18)
        self.assertTrue(c.research_action("field"))
        step(c, 18)
        self.assertTrue(c.research_action("reserve_field"))
        self.assertFalse(c.research_action("reserve_field"))
        self.assertFalse(c.energy_room.reserve_available)


if __name__ == "__main__":
    unittest.main()
