"""Arena drafts, real button input and Logistics event regressions."""
import os
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame
import main
import pve_system as pve
import ui_kit
from combat_tactics import InterruptibleAttack, BossDefenseState
from combat_test_arena import CombatTestArena
from skilltree_v2 import arsenal
from skilltree_v2.arena_editor import ArenaBuildEditor
from skilltree_v2.arena_view import ArenaSkillView, wrap, font
from skilltree_v2.logistics import LogisticsRuntime, LogisticsStats, LOGISTICS_PRESETS
from skilltree_v2.visual_budget import visible_effects, visible_particles
from tests.test_logistics_v2 import enemy, fight, step


class LogisticsEventProof(unittest.TestCase):
    def test_targetable_tick_and_companion_kill_share_one_gain(self):
        r = LogisticsRuntime(LogisticsStats.resolve(LOGISTICS_PRESETS[36], 100))
        r.advance(3.99, targetable_boss=True)
        self.assertEqual(r.charges, 0)
        r.advance(20, targetable_boss=False)
        self.assertEqual(r.charges, 0)
        r.advance(.01, targetable_boss=True)
        self.assertEqual(r.charges, 1)
        r.advance(8, targetable_boss=True)
        self.assertEqual(r.charges, 3)
        r.kill("companion kill")
        self.assertEqual(r.charges, 3)
        damage, heal, spent = r.spend(valid=True, telegraph=True)
        self.assertAlmostEqual(damage, 100*(3*.35+.45))
        self.assertEqual((heal, spent, r.charges), (.035, 3, 0))
        self.assertTrue(r.supply_active)
        self.assertEqual(r.metrics["salvage_windows"], 1)
        self.assertEqual(r.metrics["charges_gained"], 3)
        self.assertEqual(r.metrics["charges_spent"], 3)

    def test_earliest_supply_and_no_bonus_after_interruption(self):
        boss = enemy(boss=True)
        c = fight(boss)
        with patch.object(pve.SFX, "play"):
            step(c, 11.9)
            self.assertEqual(c.logistics_runtime.charges, 2)
            step(c, .1)
        attack = InterruptibleAttack("test", interruptible=True)
        attack.start()
        attack.elapsed = .4
        self.assertTrue(attack.interrupt())
        boss.active_attack, boss.boss_attack_phase = attack, "telegraph"
        self.assertTrue(c.activate_logistics())
        l = c.logistics_runtime
        self.assertEqual(l.metrics["charges_spent"], 3)
        self.assertEqual(l.metrics["salvage_windows"], 0)
        self.assertEqual(l.metrics["supply_activations"], 1)
        self.assertTrue(l.supply_active)

    def test_invulnerability_and_adds_do_not_change_targetable_clock(self):
        boss, add = enemy(boss=True), enemy(380)
        c = fight(boss, add)
        with patch.object(pve.SFX, "play"):
            step(c, 3)
            boss.defense_state = BossDefenseState(invulnerable=True)
            step(c, 5)
            self.assertEqual(c.logistics_runtime.charges, 0)
            boss.defense_state = None
            step(c, 1)
        self.assertEqual(c.logistics_runtime.charges, 1)

    def test_live_telegraph_bonus_once_and_full_storage(self):
        boss = enemy(boss=True)
        boss.boss_attack_phase = "telegraph"
        c = fight(boss)
        r = c.logistics_runtime
        r.charges = 2
        self.assertTrue(c.activate_logistics())
        self.assertEqual(r.metrics["salvage_windows"], 1)
        self.assertFalse(c.activate_logistics())
        self.assertEqual(r.metrics["supply_activations"], 0)
        r.charges = r.stats.capacity
        self.assertFalse(r._charge())
        r.charges = 0
        self.assertTrue(r._charge())


class EditorRules(unittest.TestCase):
    def test_draft_preview_apply_once_and_discard(self):
        e = ArenaBuildEditor()
        self.assertTrue(e.set_budget(6))
        self.assertTrue(e.edit("A1", 1))
        self.assertEqual(dict(e.profile.ranks), {})
        self.assertEqual(e.free, 5)
        before = e.resolve({}, arsenal.Loadout(), base_damage=12, cannon_mult=1.2, base_interval=.8)
        after = e.resolve(e.draft, arsenal.Loadout(), base_damage=12, cannon_mult=1.2, base_interval=.8)
        self.assertGreater(after.main_damage, before.main_damage)
        self.assertTrue(e.apply())
        self.assertFalse(e.apply())
        self.assertFalse(e.edit("A1", -1))
        self.assertTrue(e.edit("A1", 1))
        e.discard()
        self.assertEqual(e.draft, {"A1": 1})
        fee = e.service.reset_fee(e.spent())
        e.reset()
        self.assertEqual(e.sandbox_cores, 1000-fee)
        self.assertEqual(e.draft, {})

    def test_gates_and_exact_missing_requirements(self):
        e = ArenaBuildEditor()
        self.assertFalse(e.edit("A10", 1))
        self.assertTrue(any(have < need for _, have, need in e.requirements("A10")))
        e.set_budget(0)
        self.assertEqual(e.quote("A1").reason, "insufficient_sp")
        self.assertFalse(e.edit("A1", 1))
        self.assertEqual(e.status("A1"), "GESPERRT")

    def test_mixed_90_sp_survives_tree_switch(self):
        ranks = dict(arsenal.PRESETS[36])
        ranks.update(arsenal.DRONE_PRESETS[36])
        e = ArenaBuildEditor(ranks)
        for sid in ("B1",)*3 + ("B2",)*2 + ("B3",)*2 + ("B4",)*2 + ("B5",)*2 + ("B6", "B2"):
            self.assertTrue(e.edit(sid, 1))
        self.assertEqual(e.spent(), 90)
        self.assertTrue(e.apply())
        for tree in e.catalog.trees:
            e.select_tree(tree)
            self.assertEqual(e.free, 0)
            self.assertEqual(e.spent(), 90)
        self.assertFalse(e.set_budget(72))

    def test_dependent_draft_cannot_be_removed(self):
        e = ArenaBuildEditor()
        self.assertTrue(e.edit("A1", 1))
        self.assertTrue(e.edit("A1", 1))
        self.assertTrue(e.edit("A2", 1))
        self.assertTrue(e.edit("A2", 1))
        self.assertTrue(e.edit("A4", 1))
        self.assertFalse(e.edit("A1", -1))
        self.assertEqual(e.draft["A1"], 2)

    def test_cosmetic_budget_keeps_all_critical_events(self):
        effects = ["muzzle"]*15 + ["splash", "interrupt", "precision", "supply"]
        limited = visible_effects(effects, True, lambda x: x)
        self.assertEqual(limited.count("muzzle"), 4)
        self.assertTrue(all(k in limited for k in ("splash", "interrupt", "precision", "supply")))
        self.assertEqual(visible_effects(effects, False, lambda x: x), effects)
        particles = list(range(80))
        self.assertEqual(len(visible_particles(particles, True)), 24)
        self.assertEqual(len(visible_particles(particles, False)), 80)
        self.assertEqual(len(particles), 80)


class ArenaUIInput(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="cs_ui_stage8_")
        self.addCleanup(temp.cleanup)
        env = patch.dict(os.environ, {"CS_DATA_DIR": temp.name})
        env.start()
        self.addCleanup(env.stop)
        sound = patch.object(main.SFX, "play")
        sound.start()
        self.addCleanup(sound.stop)
        pygame.font.init()
        self.game = main.Game()
        self.game.test_arena = CombatTestArena(self.game)
        self.game.state = self.game.TEST_ARENA

    def draw(self, size):
        surface = pygame.Surface(size)
        with patch.object(main, "SCREEN", surface):
            self.game.draw_test_arena()
        return surface

    def click(self, key):
        p = self.game._ui[key].rect.center
        self.game._press(p)
        self.game._release(p)

    def test_touchable_layouts_and_apply_are_isolated(self):
        before = self.game.modules.credits
        for size in ((960, 540), (360, 640), (640, 360)):
            with self.subTest(size=size):
                self.game.test_arena.skill_view = None
                self.game.test_arena.open_skill_editor()
                self.draw(size)
                for key in ("v2_back", "v2_apply", "v2_plus", "v2_minus",
                            "v2_node_A1", "v2_tree_5"):
                    rect = self.game._ui[key].rect
                    self.assertTrue(pygame.Rect((0, 0), size).contains(rect), key)
                self.click("v2_tree_5")
                self.draw(size)
                self.click("v2_node_L2")
                self.draw(size)
                self.click("v2_plus")
                self.assertEqual(self.game.test_arena.skill_view.editor.draft.get("L2"), 1)
                self.assertFalse(self.game.test_arena.logistics_enabled)
                self.draw(size)
                self.click("v2_discard")
                self.assertEqual(self.game.test_arena.skill_view.editor.draft, {})
                self.draw(size)
                self.click("v2_back")
                self.assertIsNone(self.game.test_arena.skill_view)
        self.assertEqual(self.game.modules.credits, before)

    def test_apply_and_back_navigation(self):
        self.game.test_arena.open_skill_editor()
        self.draw((640, 360))
        self.click("v2_plus")
        self.draw((640, 360))
        self.click("v2_apply")
        self.assertEqual(self.game.test_arena.arsenal_ranks, {"A1": 1})
        combat = self.game.test_arena.combat
        self.draw((640, 360))
        self.click("v2_apply")
        self.assertIs(self.game.test_arena.combat, combat)
        self.game._key(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_AC_BACK))
        self.assertIsNone(self.game.test_arena.skill_view)
        self.assertEqual(self.game.state, self.game.TEST_ARENA)

    def test_long_words_wrap_and_scroll(self):
        lines = wrap("Taktische Überlegenheit " + "Donaudampfschifffahrt"*3, font(15), 70)
        self.assertTrue(all(font(15).size(line)[0] <= 70 for line in lines))
        self.game.test_arena.open_skill_editor()
        self.game.test_arena.skill_view.editor.select_tree("Kommandant")
        self.game.test_arena.skill_view.editor.select("K10")
        self.draw((640, 360))
        view = self.game.test_arena.skill_view
        self.assertGreater(view.max_scroll, 0)
        self.game.test_arena.handle_scroll(-10)
        self.assertGreater(view.editor.scroll, 0)

    def test_mouse_and_rotated_touch_events_apply_draft(self):
        pygame.display.init()
        def restore_display():
            pygame.display.set_mode((960, 540))
            ui_kit.begin_frame()
        self.addCleanup(restore_display)
        for size, touch in (((960, 540), False), ((640, 360), True), ((360, 640), True)):
            with self.subTest(size=size, touch=touch):
                pygame.display.set_mode(size)
                surface = ui_kit.begin_frame()
                self.game.test_arena.skill_view = None
                self.game.test_arena.open_skill_editor()
                with patch.object(main, "SCREEN", surface):
                    self.game.draw_test_arena()
                logical = self.game._ui["v2_plus"].rect.center
                if ui_kit.rotated():
                    if ui_kit._ROTATE == 90:
                        physical = (logical[1], surface.get_width()-1-logical[0])
                    else:
                        physical = (surface.get_height()-1-logical[1], logical[0])
                else:
                    physical = logical
                pygame.event.clear()
                self.game._touch_guard = 0
                if touch:
                    x, y = (physical[0]+.5)/size[0], (physical[1]+.5)/size[1]
                    for kind in (pygame.FINGERDOWN, pygame.FINGERUP):
                        pygame.event.post(pygame.event.Event(kind, x=x, y=y, dx=0., dy=0.,
                                                             touch_id=1, finger_id=1))
                else:
                    for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
                        pygame.event.post(pygame.event.Event(kind, pos=physical, button=1))
                self.game.handle_events()
                self.assertEqual(self.game.test_arena.skill_view.editor.draft, {"A1": 1})
                self.assertEqual(self.game.test_arena.arsenal_ranks, {})

    def test_preview_uses_combat_loadout_and_does_not_apply(self):
        arena = self.game.test_arena
        arena.commander_champions = "all"
        arena.skill_view = ArenaSkillView(ArenaBuildEditor({"K1": 1, "A1": 1}))
        arena._apply_skill_editor()
        editor = arena.skill_view.editor
        base = dict(base_damage=float(pve.PLAYER_DATA.get("base_cannon_damage", 12.0)),
                    cannon_mult=float(pve.PLAYER_DATA.get("cannon_dmg_mult", 1.2)),
                    base_interval=float(pve.PLAYER_DATA.get("base_fire_rate", .8))*pve.BAL_PLAYER_RATE)
        preview = editor.resolve(editor.draft, arena._resolved_arena_loadout(True), **base)
        self.assertEqual(preview, arena.combat.arsenal_runtime.stats)
        self.assertTrue(editor.edit("A1", 1))
        self.assertEqual(arena.arsenal_ranks, {"A1": 1})

    def test_first_rank_preview_for_each_tree(self):
        arena = self.game.test_arena
        arena.open_skill_editor()
        editor = arena.skill_view.editor
        for tree in editor.catalog.trees:
            editor.select_tree(tree)
            skill = editor.catalog.skills[editor.selected]
            candidate = editor.candidate(skill.id)
            self.assertIsNotNone(candidate, tree)
            self.assertTrue(arena._skill_preview({}, candidate, skill), tree)
            self.assertEqual(editor.draft, {})

    def test_preview_all_sixty_skills_in_legal_builds(self):
        arena = self.game.test_arena
        arena.open_skill_editor()
        editor = arena.skill_view.editor
        checked = set()
        for tree in editor.catalog.trees:
            editor.discard()
            editor.select_tree(tree)
            skills = editor.catalog.tree_skills(tree)
            while True:
                available = next((s for s in skills if editor.quote(s.id).allowed), None)
                if available is None:
                    break
                if available.id not in checked:
                    self.assertTrue(arena._skill_preview(editor.draft,
                        editor.candidate(available.id), available), available.id)
                    checked.add(available.id)
                self.assertTrue(editor.edit(available.id, 1))
            self.assertEqual(editor.spent(tree=tree), 36)
        self.assertEqual(len(checked), 60)


if __name__ == "__main__":
    unittest.main()
