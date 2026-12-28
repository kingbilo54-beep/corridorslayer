"""Production slot entry points, using temporary data exclusively."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import main
import idle_economy
from module_system import module_upgrade_cost
from save_slots import SaveSlots, SlotBusyError
from save_store import read_json, write_json
from skilltree_v2 import live_profile
from skilltree_v2.migration import current_legacy_reference
from tests.test_arsenal_v2 import enemy


class LiveSkillTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for patch in (
            mock.patch.dict(os.environ, {"CS_DATA_DIR": self.tmp.name}),
            mock.patch.object(main, "load_video_any", return_value=[]),
            mock.patch.object(main, "load_frame_folder", return_value=[]),
            mock.patch.object(main.Game, "_try_img", return_value=None),
            mock.patch.object(main.AnimatedGifBackground, "load", return_value=mock.Mock(frames=[])),
        ):
            patch.start()
            self.addCleanup(patch.stop)
        self.game = main.Game()
        self.addCleanup(self.close_game)
        self.game.menu_gif = None
        self.game._fire("skip")

    def close_game(self):
        if self.game._slot_lock:
            self.game._slot_lock.close()
            self.game._slot_lock = None

    def new(self, slot):
        self.game._fire("slot_new")
        self.game._fire(f"slot_choose_{slot}")
        self.assertEqual(self.game.active_slot, slot, self.game._slot_error)

    def buy(self, *skills):
        g = self.game
        g._fire("btn_skills")
        view = g._live_skill_view()
        for sid in skills:
            skill = view.editor.catalog.skills[sid]
            view.editor.select_tree(skill.tree)
            view.editor.select(sid)
            g._fire("v2_plus")
        g._fire("v2_apply")
        g._fire("v2_back")

    def legacy_fixture(self, slot=2, with_ledger=True):
        slots = self.game.save_slots
        slots.create(slot, main.Game._initialize_slot)
        mp, sp = slots.paths(slot)
        modules, skills = read_json(mp), {"levels": {"waffen_dmg": 2, "waffen_salve": 1}}
        modules.pop("skilltree_state")
        modules.pop("save_schema_version", None)
        modules.update(data_cores=16, completed_stages=[[1, 5]], completed_campaigns=[],
                       ng_plus=0, legacy_profile_id="fixture-profile")
        modules["rpg"] = {"progress": {"level": 3, "xp": 0, "progression_version": 2}}
        skills["profile_id"] = "fixture-profile"
        prices = current_legacy_reference()
        purchases = [{"skill_id": sid, "rank": rank, "paid_cores": prices[sid][rank-1],
                      "transaction_id": f"{sid}-{rank}", "tariff": "reference-v1"}
                     for sid, count in skills["levels"].items() for rank in range(1, count+1)]
        if with_ledger:
            modules["legacy_skill_ledger"] = {"schema_version": 1, "profile_id": "fixture-profile",
                "levels_sha256": live_profile.digest(skills["levels"]), "purchases": purchases}
        write_json(mp, modules)
        write_json(sp, skills)
        return mp, sp

    def test_new_purchase_mission_restart_and_four_stat_paths(self):
        g = self.game
        self.new(1)
        self.assertEqual(live_profile.service().free_points(g.skill_v2_profile), 1)
        base_damage = g.pve.cannon_damage
        g._fire("btn_skills")
        g.draw_skill_tree()
        g._fire("v2_back")
        self.buy("A1")
        self.assertGreater(g.pve.cannon_damage, base_damage)
        g.selected_sector = 1
        g._try_enter_stage(1)
        self.assertEqual(g.state, g.PLAYING)
        self.assertGreater(g.pve.cannon_damage, base_damage)
        g.pve.enemies = [enemy()]
        g.pve.spawn_queue = 0
        g.pve.update(1/60, (100, 270), [(150, 270)])
        self.assertTrue(g.pve.projectiles)
        g._return_to_title()
        g._fire("slot_continue")
        self.assertEqual(dict(g.skill_v2_profile.ranks), {"A1": 1})
        # A progressed fixture represents the other legal ranks.
        g.rpg.level = 8
        g.skill_v2_profile = live_profile.service().record_level(g.skill_v2_profile, 8)
        self.buy("D1", "B1", "L1", "L2", "L3")
        self.assertEqual(g.pve.drone_runtime.stats.count, 1)
        g.pve.update(1/60, (100, 270), [(150, 270)])
        self.assertEqual(len(g.pve.drones), 1)
        self.assertGreater(g.pve.max_player_hp, 700)
        self.assertGreater(g._v2_idle_rate(), 1)
        self.assertIsNotNone(g.modules.module_price_transform)
        target = enemy()
        target.reward = 100
        g.pve._grant_kill_rewards(target)
        self.assertGreaterEqual(g.pve.logistics_runtime.charges, 1)
        self.assertTrue(g._save_modules())

    def test_migration_atomic_retry_and_unproven_legacy(self):
        g = self.game
        mp, sp = self.legacy_fixture()
        original_modules, original_skills = mp.read_bytes(), sp.read_bytes()
        g._fire("slot_load")
        g._fire("slot_choose_2")
        self.assertEqual(g.state, g.CONFIRM)
        self.assertIsNone(g.active_slot)
        self.assertIsNone(g.skill_v2_profile)
        preview = g._slot_migration
        self.assertTrue(preview.ready, preview.reason)
        self.assertEqual((preview.plan.refund, preview.plan.before, preview.plan.after), (162, 16, 178))
        self.assertEqual(live_profile.service().free_points(preview.plan.profile), 6)
        with mock.patch("save_store.os.replace", side_effect=OSError("interrupted")):
            g._fire("slot_yes")
        self.assertEqual(mp.read_bytes(), original_modules)
        self.assertEqual(sp.read_bytes(), original_skills)
        self.assertIsNone(g.active_slot)
        g._fire("slot_yes")
        self.assertEqual(g.active_slot, 2, g._slot_error)
        self.assertEqual(g.modules.data_cores, 178)
        self.assertEqual(sp.read_bytes(), original_skills)
        self.assertTrue(any((g.save_slots.root / ".migration_backups").rglob("manifest.json")))
        g._return_to_title()
        g._fire("slot_continue")
        self.assertEqual(g.modules.data_cores, 178)
        self.assertEqual(live_profile.service().free_points(g.skill_v2_profile), 6)
        g._fire("slot_yes")
        self.assertEqual(g.modules.data_cores, 178)
        g._return_to_title()
        mp, sp = self.legacy_fixture(3, with_ledger=False)
        before = (mp.read_bytes(), sp.read_bytes())
        g._fire("slot_load")
        g._fire("slot_choose_3")
        self.assertEqual(g.state, g.CONFIRM)
        self.assertFalse(g._slot_migration.ready)
        g._fire("slot_yes")
        self.assertIsNone(g.active_slot)
        self.assertEqual((mp.read_bytes(), sp.read_bytes()), before)
        g._fire("slot_cancel")
        self.assertIsNone(g._slot_lock)

    def test_slot_lock_blocks_another_process_and_reset_is_idempotent(self):
        self.new(1)
        g = self.game
        with self.assertRaises(SlotBusyError):
            g.save_slots.acquire(1)
        code = ("from save_slots import SaveSlots,SlotBusyError; import sys; "
                "s=SaveSlots(sys.argv[1]); "
                "\ntry: s.acquire(1)\nexcept SlotBusyError: sys.exit(0)\nelse: sys.exit(1)")
        proc = subprocess.run([sys.executable, "-B", "-c", code, str(self.root)], capture_output=True)
        self.assertEqual(proc.returncode, 0, proc.stderr.decode(errors="replace"))
        self.buy("A1")
        g.modules.data_cores = 100
        g._fire("btn_skills")
        g._fire("v2_reset")
        g._fire("v2_reset_yes")
        self.assertEqual(g.modules.data_cores, 73)
        g._fire("v2_reset_yes")
        self.assertEqual(g.modules.data_cores, 73)
        self.assertFalse(g.skill_v2_profile.ranks)

    def test_progress_awarded_once_in_real_mission(self):
        g = self.game
        self.new(1)
        g.selected_sector = 1
        g.modules.highest_stage = 5
        for _ in range(2):
            g._try_enter_stage(5)
            g.pve.enemies.clear()
            g.pve.spawn_queue = 0
            g.pve.normal_deaths.clear()
            g.pve.stage_cleared = True
            g.update(1/60)
            self.assertIn(g.state, (g.STAGE_CLEAR, g.VICTORY))
            self.assertEqual(g.skill_v2_profile.progress.boss_wins, frozenset({(1, 5)}))
        g._return_to_title()
        g._fire("slot_continue")
        self.assertEqual(g.skill_v2_profile.progress.boss_wins, frozenset({(1, 5)}))

    def test_logistics_quote_purchase_and_shared_idle_cap(self):
        g = self.game
        self.new(1)
        svc = live_profile.service()
        profile = svc.record_level(g.skill_v2_profile, 60)
        for sector in range(1, 16):
            profile = svc.record_sector(profile, sector)
        for sector, stage in svc.catalog.awards.bosses:
            profile = svc.record_boss(profile, sector, stage)
        g.modules.skilltree_state["stage_records"] = [list(r) for r in sorted(live_profile.stage_records({}, profile))]
        g.rpg.level = 60
        g.skill_v2_profile = profile
        g._fire("btn_skills")
        e = g._live_skill_view().editor
        for sid, rank in (("L1", 3), ("L2", 3), ("L3", 3), ("L4", 2),
                          ("L5", 2), ("L6", 2), ("L7", 1)):
            e.select_tree(e.catalog.skills[sid].tree)
            e.select(sid)
            for _ in range(rank):
                g._fire("v2_plus")
        g._fire("v2_apply")
        g._fire("v2_back")
        g.modules.credits = 10000000
        g.modules.cosmetic_hull = 2  # Cannon 2 requires hull 2.
        listed = module_upgrade_cost("kanonen", g.modules.get("kanonen").level)
        quote = g.modules.upgrade_quote("module", "kanonen")
        self.assertEqual(quote.credits, g.pve.logistics_runtime.stats.price(listed))
        self.assertLess(quote.credits, listed)
        if not quote.ready:
            g.modules.highest_stage = 15
            g.modules.completed_stages = [(1, n) for n in range(1, 16)]
            quote = g.modules.upgrade_quote("module", "kanonen")
        self.assertTrue(quote.ready, quote.requirements)
        before = g.modules.credits
        g.modules.upgrade("kanonen")
        self.assertEqual(before - g.modules.credits, quote.credits)
        state = idle_economy.initial_state(1000)
        state["grace_seconds"] = idle_economy.GRACE
        state["paid_seconds"] = idle_economy.PAID_LIMIT
        with mock.patch.object(g, "_idle_state", return_value=state), \
                mock.patch.object(main.time, "time", return_value=2000):
            g._idle_live_at = 1000
            before = g.idle_combat.credits
            g._advance_live_idle()
            self.assertEqual(g.idle_combat.credits, before)
            self.assertEqual(state["paid_seconds"], idle_economy.PAID_LIMIT)


if __name__ == "__main__":
    unittest.main()
