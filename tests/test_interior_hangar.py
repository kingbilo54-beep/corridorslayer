"""Interior hangar persistence, limits and real PvE interactions."""
import os
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import interior_hangar as h
import pve_system as p
from combat_tactics import BossModule
from module_system import FortressModules
from normal_enemy_combat import Action
from tests.test_arsenal_v2 import enemy, step
from tests.test_drones_v2 import make_fleet


def support(role):
    c = p.PvECombat(is_idle=False)
    c.spawn_queue = 0
    c.hangar_level = 2
    c.max_player_hp = c.player_hp = 1000.
    c.configure_interior_hangar(5, [role] + ["hunter"] * 5)
    c.drones = [p.DroneUnit(0, 100, 270, 0, 0, spawn_t=1)]
    return c


class HangarStorageTests(unittest.TestCase):
    def test_free_entry_and_prices(self):
        for hull in range(1, 13):
            self.assertEqual(h.rank_for_hull(0, hull), int(hull >= 8))
        self.assertEqual(h.PRICES, ((0, 0), (15000, 5), (45000, 12),
                                    (120000, 25), (300000, 50)))
        self.assertIsNone(h.next_rank_quote(5, 12))

    def test_sequential_purchase_and_missing_hull(self):
        m = FortressModules(persistence_enabled=False)
        m.cosmetic_hull = 8
        m.credits, m.data_cores = 480000, 92
        with self.assertRaises(ValueError):
            m.upgrade_interior_hangar()
        for rank in range(2, 6):
            m.cosmetic_hull = rank + 7
            self.assertEqual(m.upgrade_interior_hangar()["rank"], rank)
        self.assertEqual((m.credits, m.data_cores), (0, 0))
        with self.assertRaises(ValueError):
            m.upgrade_interior_hangar()

    def test_save_roundtrip_and_legacy_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "slot.json"
            m = FortressModules(save_path=path)
            m.cosmetic_hull = 12
            m.credits, m.data_cores = 500000, 100
            for _ in range(4):
                m.upgrade_interior_hangar()
            m.get("hangar").level = 7
            m.configure_interior_hangar(0, "tech")
            m.configure_interior_hangar(1, "siege")
            n = FortressModules(save_path=path)
            self.assertEqual(n.hangar_interior_rank, 5)
            self.assertEqual(n.interior_hangar_slots[:2], ["tech", "siege"])
            self.assertEqual((n.credits, n.data_cores), (20000, 8))
        self.assertEqual(h.clean_slots(None), ["hunter"] * 6)

    def test_inactive_role_can_be_swapped_into_active_fleet(self):
        slots = ["hunter", "hunter", "hunter", "hunter", "hunter", "tech"]
        self.assertTrue(h.slot_allowed(slots, 0, "tech", 5, active_count=2))
        updated = h.assign_slot(slots, 0, "tech", 5, active_count=2)
        self.assertEqual(updated, ["tech"] + ["hunter"] * 5)
        self.assertEqual(slots[-1], "tech")
        self.assertFalse(h.slot_allowed(slots, 5, "hunter", 5, active_count=2))
        self.assertEqual(h.clean_slots(updated), updated)

    def test_purchase_and_configuration_rollback(self):
        m = FortressModules(persistence_enabled=False)
        m.cosmetic_hull = 12
        m.get("hangar").level = 7
        m.credits, m.data_cores = 20000, 5
        with patch.object(m, "save", return_value=False):
            with self.assertRaises(OSError):
                m.upgrade_interior_hangar()
            with self.assertRaises(OSError):
                m.configure_interior_hangar(0, "bomber")
        self.assertEqual((m.credits, m.data_cores, m.interior_hangar_rank), (20000, 5, 0))
        self.assertEqual(m.interior_hangar_slots, ["hunter"] * 6)

    def test_limits_and_loan(self):
        slots = ["hunter"] * 6
        for role in h.ROLES:
            for rank in range(6):
                self.assertEqual(h.slot_allowed(slots, 0, role, rank), rank >= h.UNLOCK[role])
        for role in h.ROLES[1:]:
            filled = [role] * h.LIMIT[role] + ["hunter"] * (6-h.LIMIT[role])
            self.assertFalse(h.slot_allowed(filled, h.LIMIT[role], role, 5))
        r = h.HangarRuntime(rank=5, slots=["tech"] + ["hunter"] * 5)
        self.assertEqual(r.roles(1, loan=True), ["hunter"])
        self.assertEqual(r.roles(1), ["tech"])
        m = FortressModules(persistence_enabled=False)
        m.cosmetic_hull = 12
        m.interior_hangar_rank = 5
        with self.assertRaises(ValueError):
            m.configure_interior_hangar(0, "bomber")


class HangarUITests(unittest.TestCase):
    def test_new_round_closes_tech_panel(self):
        import main
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"CS_DATA_DIR": tmp}):
            game = main.Game()
            game._hangar_tech_open = True
            game._sync_modules_to_combat(new_round=True, prepare_visuals=False)
            self.assertFalse(game._hangar_tech_open)


class HangarCombatTests(unittest.TestCase):
    def test_protection_after_existing_shield_and_no_stacking(self):
        c = support("shield")
        c.activate_shield_guard()
        loss = c._apply_player_damage(100, 100, 270)
        self.assertEqual(loss, 0)  # 25 after shield, absorbed by 60 barrier
        self.assertEqual(c.interior_hangar.barrier_hp, 35)
        self.assertEqual(c._apply_player_damage(100, 100, 270), 0)
        self.assertEqual(c._apply_player_damage(100, 100, 270), 15)
        self.assertEqual(c.interior_hangar.metrics["barriers"], 1)
        c.interior_hangar.advance(8)
        c.shield_guard_timer = 0
        self.assertEqual(c._apply_player_damage(100, 100, 270), 40)
        self.assertEqual(c.interior_hangar.metrics["barriers"], 2)

    def test_no_barrier_for_fully_blocked_or_nonhostile_damage(self):
        c = support("shield")
        c._apply_player_damage(0, 100, 270)
        c._apply_player_damage(10, 100, 270, hostile=False)
        self.assertEqual(c.interior_hangar.metrics["barriers"], 0)

    def test_tech_manual_shield_and_repair_limits(self):
        c = support("tech")
        c.activate_shield_guard(manual=False)
        c._apply_player_damage(40, 100, 270)
        self.assertEqual(c.interior_hangar.charges, 1)
        c.shield_guard_cd = 0
        c.activate_shield_guard(manual=True)
        c._apply_player_damage(40, 100, 270)
        c._apply_player_damage(40, 100, 270)
        self.assertEqual(c.interior_hangar.charges, 2)
        before = c.shield_guard_cd
        self.assertTrue(c.activate_hangar_tech("shield"))
        self.assertLess(c.shield_guard_cd, before)
        self.assertGreaterEqual(c.shield_guard_cd, 3.5)
        self.assertFalse(c.activate_hangar_tech("repair"))
        c.interior_hangar.advance(16)
        c.player_hp = 850
        self.assertTrue(c.activate_hangar_tech("repair"))
        self.assertEqual(c.interior_hangar.healed, 30)
        c.interior_hangar.advance(16)
        c.interior_hangar.gain("test")
        c.interior_hangar.gain_ready = 0
        if not c.interior_hangar.charges:
            c.interior_hangar.gain("test")
        self.assertTrue(c.activate_hangar_tech("repair"))
        c.interior_hangar.advance(16)
        c.interior_hangar.gain("test")
        self.assertFalse(c.activate_hangar_tech("repair"))
        self.assertEqual(c.interior_hangar.healed, 60)

    def test_tech_target_and_dodge_gain_once(self):
        c = support("tech")
        r = c.interior_hangar
        e = enemy()
        c.enemies = [e]
        c.set_manual_target(e)
        r.direct_hit(e, None, 1)
        self.assertEqual(r.charges, 2)
        r.tech_use("repair", 1, 0, 0, False, 900, 1000)
        r.advance(5)
        r.direct_hit(e, None, 1)
        self.assertEqual(r.charges, 1)
        c.activate_dodge(-1)  # only when unlocked
        r.begin_defense("dodge", True)
        r.defense_success("dodge", 1)
        r.defense_success("dodge", 1)
        self.assertEqual(r.charges, 2)
        self.assertEqual(r.metrics["gain_dodge"], 1)

    def test_jam_only_pending_attacks_and_shared_boss_lock(self):
        c = support("jammer")
        normal = enemy()
        normal.normal_action = Action()
        normal.attack_cooldown = 1
        self.assertTrue(c._hangar_jam(normal))
        self.assertEqual(normal.attack_cooldown, 3)
        self.assertFalse(c._hangar_jam(normal))
        c._hangar_cancel_jam(normal)
        self.assertEqual(normal.attack_cooldown, 1)
        boss = enemy(400, boss=True, kind="astral_centaur")
        boss.boss_sequence_wait = 1
        self.assertTrue(c._hangar_jam(boss))
        self.assertAlmostEqual(boss.boss_sequence_wait, 2.2)
        boss.boss_phase = 2
        c.interior_hangar.advance(10)
        self.assertFalse(c._hangar_jam(boss))
        c.interior_hangar.advance(8)
        boss.boss_attack_phase = "telegraph"
        self.assertFalse(c._hangar_jam(boss))
        boss.boss_attack_phase = "rest"
        self.assertTrue(c._hangar_jam(boss))

    def test_splash_excludes_primary_and_invulnerable(self):
        c = support("bomber")
        first, second, third, far = enemy(350), enemy(360), enemy(370), enemy(500)
        c.enemies = [first, second, third, far]
        before = [e.hp for e in c.enemies]
        c._hangar_splash(first, 350, 270, 100, set(), None)
        self.assertEqual([a-e.hp for a, e in zip(before, c.enemies)], [0, 55, 55, 0])

    @patch.object(p.SFX, "play")
    def test_real_v2_fleet_shots_and_support_never_fire(self, _sound):
        c = make_fleet({}, enemy(350), hangar=7)
        c.configure_interior_hangar(5, ["bomber", "siege", "shield", "jammer", "tech", "hunter"])
        step(c, 12)
        self.assertGreater(c.interior_hangar.metrics["bomber_damage"], 0)
        self.assertGreater(c.interior_hangar.metrics["siege_damage"], 0)
        self.assertGreater(c.interior_hangar.metrics["hunter_damage"], 0)
        self.assertEqual(c.drone_runtime.metrics["shots_2"], 0)
        self.assertEqual(c.drone_runtime.metrics["shots_3"], 0)
        self.assertEqual(c.drone_runtime.metrics["shots_4"], 0)

    @patch.object(p.SFX, "play")
    def test_real_siege_module_and_bomber_splash(self, _sound):
        boss = enemy(400, boss=True, kind="spire_walker")
        module = BossModule("relay", "spire_walker", 0, 0, 30, 100000, 100000)
        boss.boss_modules = [module]
        c = make_fleet({}, boss, hangar=3)
        c.configure_interior_hangar(5, ["siege", "bomber"] + ["hunter"] * 4)
        step(c, 8)
        self.assertLess(module.hp, module.max_hp)
        self.assertGreater(c.interior_hangar.metrics["siege_damage"], 0)

    @patch.object(p.SFX, "play")
    def test_default_fleet_and_fps_remain_unchanged(self, _sound):
        counts = []
        for fps in (30, 60, 144):
            c = make_fleet({}, enemy(), hangar=7)
            step(c, 10, fps)
            counts.append(c.drone_runtime.metrics["shots"])
        self.assertLessEqual(max(counts)-min(counts), 2)

    @patch.object(p.SFX, "play")
    def test_jammer_projectile_delays_only_once_in_pve(self, _sound):
        e = enemy(350)
        e.normal_action = Action()
        e.attack_cooldown = 10
        c = make_fleet({}, e, hangar=2)
        c.configure_interior_hangar(5, ["jammer"] + ["hunter"] * 5)
        step(c, 4)
        self.assertEqual(c.interior_hangar.metrics["jam_shots"], 1)
        self.assertEqual(c.interior_hangar.metrics["jams"], 1)
        self.assertEqual(c.interior_hangar.metrics["jammer_damage"], 0)

    @patch.object(p.SFX, "play")
    def test_manual_cannon_hit_awards_tech_charge(self, _sound):
        e = enemy(350)
        c = make_fleet({}, e, hangar=2)
        c.configure_interior_hangar(5, ["tech"] + ["hunter"] * 5)
        c.set_manual_target(e)
        step(c, 3)
        self.assertEqual(c.interior_hangar.charges, 2)
        self.assertEqual(c.interior_hangar.metrics["gain_target"], 1)

    @patch.object(p.SFX, "play")
    def test_bomber_hits_group_without_recursive_splash(self, _sound):
        group = [enemy(350, y) for y in (245, 270, 295)]
        c = make_fleet({}, *group, hangar=2)
        c.main_fire_enabled = False
        c.configure_interior_hangar(5, ["bomber"] + ["hunter"] * 5)
        step(c, 4)
        self.assertGreater(c.interior_hangar.metrics["splash_damage"], 0)
        self.assertGreater(c.interior_hangar.metrics["bomber_damage"], 0)

    @patch.object(p.SFX, "play")
    def test_fleet_packet_is_not_counted_as_hunter_damage(self, _sound):
        e = enemy(350)
        c = support("hunter")
        c.hangar_level = 1
        c.drones.clear()
        c.main_fire_enabled = False
        c.enemies = [e]
        c.projectiles.append(p.Projectile(290, 270, 1, 0, 50, (255, 255, 255), 3,
            speed=700, kind="player", is_drone=True, fleet_packet=True, target_owner_id=id(e)))
        step(c, 1)
        self.assertLess(e.hp, e.max_hp)
        self.assertEqual(c.interior_hangar.metrics["hunter_damage"], 0)
        c.projectiles.append(p.Projectile(290, 270, 1, 0, 50, (255, 255, 255), 3,
            speed=700, kind="player", is_drone=True, target_owner_id=id(e)))
        step(c, 1)
        self.assertEqual(c.interior_hangar.metrics["hunter_damage"], 0)

    @patch.object(p.SFX, "play")
    def test_skill_projectile_cannot_generate_tech_charge(self, _sound):
        e = enemy(350)
        c = make_fleet({}, e, hangar=2)
        c.configure_interior_hangar(5, ["tech"] + ["hunter"] * 5)
        c.main_fire_enabled = False
        c.set_manual_target(e)
        c.projectiles.append(p.Projectile(290, 270, 1, 0, 50, (255, 255, 255), 3,
                                          speed=700, kind="player", target_owner_id=id(e)))
        step(c, 1)
        self.assertEqual(c.interior_hangar.metrics["gain_target"], 0)

    @patch.object(p.SFX, "play")
    def test_legacy_fleet_uses_bomber_and_jammer(self, _sound):
        c = support("bomber")
        c.hangar_level = 3
        c.main_fire_enabled = False
        c.configure_interior_hangar(5, ["bomber", "jammer"] + ["hunter"] * 4)
        group = [enemy(350, y) for y in (245, 270, 295)]
        c.enemies = group
        for e in group:
            e.normal_action = Action()
            e.attack_cooldown = 10
        step(c, 8)
        self.assertGreater(c.interior_hangar.metrics["bomber_damage"], 0)
        self.assertGreater(c.interior_hangar.metrics["splash_damage"], 0)
        self.assertGreater(c.interior_hangar.metrics["jams"], 0)

    def test_runtime_releases_finished_targets_and_expired_locks(self):
        r = h.HangarRuntime(rank=5, slots=["tech"] + ["hunter"] * 5)
        alive, gone = enemy(), enemy()
        r.select(alive)
        r.direct_hit(alive, None, 1)
        r.advance(5)
        r.select(gone)
        r.direct_hit(gone, None, 1)
        r.jam_locks = {id(alive): (alive, 3., "timer", 1., 1),
                       id(gone): (gone, 30., "timer", 1., 1)}
        r.advance(1, [alive])
        self.assertEqual(r.jam_locks, {})
        self.assertEqual(set(r.confirmed), {(id(alive), None)})
        self.assertIsNone(r.selected)
        r.select(alive)
        r.direct_hit(alive, None, 1)
        self.assertEqual(r.metrics["gain_target"], 1)

    def test_restart_clears_combat_state_preserves_configuration(self):
        c = support("tech")
        c.interior_hangar.charges = 0
        c.interior_hangar.healed = 60
        c.spawn_stage()
        self.assertEqual(c.interior_hangar.charges, 1)
        self.assertEqual(c.interior_hangar.healed, 0)
        self.assertEqual(c.interior_hangar.slots[0], "tech")


if __name__ == "__main__":
    unittest.main()
