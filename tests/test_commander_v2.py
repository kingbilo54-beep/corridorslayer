"""Commander integration on the isolated PvE path."""
import os
import unittest
from unittest.mock import patch
from types import SimpleNamespace

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')

import pve_system as pve
from combat_tactics import InterruptibleAttack, BossModule
from combat_test_arena import ArenaCombat, CombatTestArena
from skilltree_v2 import arsenal as a
from tests.test_arsenal_v2 import enemy, step

FULL = a.COMMANDER_PRESETS[36]


def fight(ranks=FULL, *targets, load=None, arsenal=None, drones=None, bastion=None, survival=None):
    c = ArenaCombat(is_idle=False)
    c.spawn_queue = 0
    c.spawn_timer = 100000
    c.enemy_attacks_enabled = c.enemy_movement_enabled = c.main_fire_enabled = False
    c.enemies = list(targets)
    c.enable_arsenal(arsenal or {}, load or a.Loadout(), drone_ranks=drones,
                     bastion_ranks=bastion, survival_ranks=survival, commander_ranks=ranks)
    return c


def attack(target, interruptible=True):
    t = InterruptibleAttack('test', interruptible, window_start=.2, window_end=.8, release_at=1.)
    t.start(); t.advance(.3)
    target.active_attack = t
    target.boss_attack_phase = 'telegraph'
    return t


class CommanderTests(unittest.TestCase):
    def test_presets_and_budget(self):
        catalog = a.load_catalog()
        for cost, ranks in a.COMMANDER_PRESETS.items():
            a.validate_commander_build(ranks)
            self.assertEqual(sum(sum(catalog.skills[k].costs[:v]) for k,v in ranks.items()), cost)
        for ranks in ({'K4': 1}, {'K10': 1}, {'K1': 4}, {'A1': 1}):
            with self.assertRaises(ValueError): a.validate_commander_build(ranks)
        arena = CombatTestArena(SimpleNamespace())
        arena.commander_enabled = arena.arsenal_enabled = arena.drone_enabled = True
        arena.commander_ranks = FULL
        self.assertTrue(arena.set_arsenal_build(a.PRESETS[36]))
        self.assertFalse(arena.set_drone_build(a.DRONE_PRESETS[36]))
        arena.reset()
        self.assertIsNotNone(arena.combat.commander_runtime)
        self.assertIsNone(pve.PvECombat(is_idle=False).commander_runtime)

    def test_mark_priority_lifetime_and_loss(self):
        front, manual, leader = enemy(300), enemy(360), enemy(390)
        c = fight({'K1': 3}, front, manual, leader).commander_runtime
        c.update_mark([front, manual, leader], manual, None, leader)
        self.assertIs(c.mark, manual)
        self.assertAlmostEqual(c.bonus(manual), .09)
        c.update_mark([front, leader], front)
        self.assertIsNone(c.mark)
        c.advance(11.9); c.update_mark([front], front)
        self.assertIsNone(c.mark)
        c.advance(.1); c.update_mark([front], front)
        self.assertIs(c.mark, front)

    def test_module_mark_and_target_loss(self):
        e = enemy(390, boss=True)
        m = BossModule('m', 'eye', 0, 0, 12, 100, 100)
        c = fight(FULL, e).commander_runtime
        c.update_mark([e], e, m)
        self.assertEqual(c.bonus(e), 0)
        self.assertAlmostEqual(c.bonus(e, m), .09)
        m.destroyed = True
        c.update_mark([e], e, m)
        self.assertIsNone(c.mark)

    def test_champion_positive_excess_and_fixed_reference(self):
        load = a.Loadout(champions=((1.7, 1/1.2), (1., 1.)), champion_hp=120, hangar=4)
        kw = dict(base_damage=12, cannon_mult=1.2, base_interval=.8)
        base = a.resolve({}, load, **kw)
        zero = a.resolve({}, load, commander_ranks={}, **kw)
        skilled = a.resolve({}, load, commander_ranks={'K2': 3}, **kw)
        self.assertAlmostEqual(base.base_frequency, zero.base_frequency)
        import rpg_config as cfg
        self.assertAlmostEqual(skilled.support_damage / cfg.cannon_base_damage(1,12,1.2), 1 + .7*1.12)
        self.assertGreater(skilled.base_frequency, zero.base_frequency)
        self.assertEqual(base.drone.reference_dps, skilled.commander.reference_dps)
        c0, c3 = fight({}, load=load), fight({'K2': 3}, load=load)
        self.assertAlmostEqual(c3.max_player_hp-c0.max_player_hp, 120*.12)

    def test_arena_champion_frequency_is_independent_of_commander_toggle(self):
        arena = CombatTestArena(SimpleNamespace())
        arena.arsenal_enabled = True
        loadout = a.Loadout(champions=((1.7, 1.2),))
        with patch.object(arena, '_arsenal_loadout', return_value=loadout):
            arena.reset()
            without = arena.combat.arsenal_runtime.stats.base_frequency
            arena.commander_enabled = True
            arena.reset()
            with_zero = arena.combat.arsenal_runtime.stats.base_frequency
        self.assertAlmostEqual(without, with_zero)
        self.assertAlmostEqual(without, 1.2 / (pve.PLAYER_DATA['base_fire_rate'] * pve.BAL_PLAYER_RATE))

    def test_scan_requires_real_charge_and_extends_once(self):
        e = enemy(390); c = fight(FULL, e); k = c.commander_runtime
        k.update_mark([e]); self.assertFalse(c.activate_room_scan())
        c.room_scan_charges = 2
        self.assertTrue(c.activate_room_scan())
        self.assertEqual(k.mark_left, 6.)
        self.assertFalse(c.activate_room_scan())
        c.room_scan_timer = 0
        self.assertTrue(c.activate_room_scan()); self.assertEqual(k.mark_left, 6.)
        self.assertEqual(k.metrics['scan_extensions'], 1)

    def test_champion_cooldown_and_no_free_champions(self):
        c = fight(FULL); self.assertFalse(c.activate_champ_skill(0))
        c.champ_skills = [{'key':'lyra','cd':18.,'dur':6.,'crit_pct':.25}]; c.champ_cd = [0.]
        with patch.object(pve.SFX, 'play'):
            self.assertTrue(c.activate_champ_skill(0))
        self.assertAlmostEqual(c.champ_cd[0], 18/1.16)
        self.assertFalse(c.activate_champ_skill(0))
        self.assertEqual(c.commander_runtime.metrics['champion_activations'], 1)

    def test_emp_only_pauses_interceptable_in_radius_and_never_stacks(self):
        c = fight(FULL, enemy(390)); c.room_scan_timer = .8
        p = pve.Projectile(150,270,-1,0,10,(255,0,0),3,kind='enemy',interceptable=True)
        q = pve.Projectile(150,270,-1,0,10,(255,0,0),3,kind='enemy')
        r = pve.Projectile(300,270,-1,0,10,(255,0,0),3,kind='enemy',interceptable=True)
        c.projectiles = [p,q,r]
        self.assertTrue(c.activate_emp())
        self.assertEqual(p.tactical_pause, .8)
        self.assertEqual(q.tactical_pause, 0)
        self.assertEqual(r.tactical_pause, 0)
        self.assertEqual(c.emp_cd, 18)
        self.assertFalse(c.activate_emp())
        step(c, .4); self.assertEqual(p.x, 150)

    def test_interrupt_and_protected_telegraph(self):
        e = enemy(390, boss=True); c = fight(FULL, e); t = attack(e)
        before = e.hp
        self.assertTrue(c.activate_emp(e)); self.assertEqual(t.state, 'recovery')
        self.assertAlmostEqual(before-e.hp, .8*c.commander_runtime.stats.reference_dps)
        self.assertEqual(c.commander_runtime.metrics['interruptions'], 1)
        c.emp_cd = 0; t = attack(e)
        self.assertFalse(c.activate_emp(e)); self.assertEqual(t.state, 'windup')
        c.emp_cd = 0; t = attack(e, False); before = e.hp
        self.assertTrue(c.activate_emp(e)); self.assertEqual(t.state, 'windup')
        self.assertAlmostEqual(before-e.hp, .4*c.commander_runtime.stats.reference_dps)
        c.emp_cd = 0; t = attack(e); e.boss_attack_phase = 'fire'
        self.assertFalse(c.activate_emp(e))
        self.assertEqual(t.state, 'windup')

    def test_direct_chain_once_and_manual_superiority(self):
        e = enemy(350); c = fight(FULL, e); k = c.commander_runtime
        k.update_mark([e]); c._fire_arsenal_salvo((155,270), [e], 100)
        p = c.projectiles[-1]
        c._arsenal_hit(p,e,None,e.x,e.y,set(),None)
        self.assertEqual(k.metrics['chain_triggers'], 1)
        self.assertAlmostEqual(k.metrics['chain_damage'], .75*k.stats.reference_dps)
        self.assertTrue(c.activate_shield_guard())
        c._apply_player_damage(10,100,270,source=e)
        self.assertEqual(k.metrics['superiority_triggers'], 1)
        self.assertAlmostEqual(k.metrics['superiority_damage'], 1.4*k.stats.reference_dps)
        c._apply_player_damage(10,100,270,source=e)
        self.assertEqual(k.metrics['superiority_triggers'], 1)

    def test_dodge_requires_actual_avoidance_and_counter_once(self):
        e = enemy(390); c = fight(FULL, e); k = c.commander_runtime
        k.update_mark([e])
        self.assertTrue(c.activate_dodge(1)); step(c, .7)
        self.assertEqual(k.metrics['dodges'], 0)
        self.assertEqual(k.metrics['counter_damage'], 0)
        c.dodge_cd = 0
        c.projectiles = [pve.Projectile(200,270,-1,0,25,(255,0,0),3,kind='enemy',
                                          speed=500, hostile_owner_id=id(e))]
        self.assertTrue(c.activate_dodge(1)); step(c,.5)
        self.assertEqual(k.metrics['dodges'], 1)
        self.assertAlmostEqual(k.metrics['counter_damage'], .75*k.stats.reference_dps)
        self.assertEqual(c.dodge_cd > 0, True)

    def test_assisted_superiority_shares_latch(self):
        e = enemy(390); c = fight(FULL, e); k = c.commander_runtime
        k.update_mark([e]); k.chain_hit(e)
        c.activate_shield_guard(manual=False)
        c._apply_player_damage(20,100,270,source=e)
        c._commander_defense(True)
        self.assertAlmostEqual(k.metrics['superiority_damage'], .8*k.stats.reference_dps)

    def test_assist_emp_can_run_during_shield_but_dodge_waits(self):
        e = enemy(390, boss=True); c = fight(FULL, e)
        c.enemy_attacks_enabled = True
        c.commander_runtime.assist = True
        self.assertTrue(c.activate_shield_guard())
        t = attack(e)
        step(c, .05)
        self.assertEqual(t.state, 'recovery')
        self.assertGreater(c.emp_cd, 0)
        self.assertEqual(c.dodge_timer, 0)

    def test_frame_rates_and_no_recursive_secondary(self):
        for fps in (30,60,144):
            e = enemy(350); c = fight(FULL,e); k = c.commander_runtime
            c.main_fire_enabled = True
            with patch.object(pve.SFX, 'play'):
                step(c, 15, fps)
            self.assertEqual(k.metrics['marks'], 2)
            self.assertLessEqual(k.metrics['chain_triggers'], 2)
            self.assertEqual(k.metrics['superiority_triggers'], 0)

    def test_phase_lock_and_module_chain(self):
        e = enemy(390, boss=True); c = fight(FULL,e); k = c.commander_runtime
        m = BossModule('m','eye',0,0,12,100000,100000)
        e.boss_modules = [m]; c.manual_target, c.manual_module = e,m
        k.update_mark([e],e,m)
        c._fire_arsenal_salvo((155,270),[e],100); p = c.projectiles[-1]
        c._arsenal_hit(p,e,m,e.x,e.y,set(),None)
        self.assertEqual(k.metrics['chain_triggers'], 1)
        self.assertEqual(e.hp, e.max_hp)
        self.assertLess(m.hp, m.max_hp)

    def test_formation_and_combined_budget(self):
        e = enemy(390); c = fight({'K1': 2, 'K2': 2, 'K3': 2},e,
                                  drones=a.DRONE_PRESETS[36], load=a.Loadout(hangar=7))
        step(c,.1); self.assertIs(c.commander_runtime.mark,e)
        self.assertTrue(c.toggle_fleet_formation())
        step(c,1); self.assertIs(c.drone_runtime.leader,e)

    def test_no_production_activation_or_free_lab(self):
        c = pve.PvECombat(is_idle=False)
        self.assertIsNone(c.commander_runtime)
        arena = CombatTestArena(SimpleNamespace()); arena.commander_enabled = True
        arena.commander_champions = 'none'; arena.commander_lab = 0; arena.reset()
        self.assertEqual(arena.combat.room_scan_charges, 0)
        arena.commander_lab = 3; arena.commander_champions = 'nova'; arena.reset()
        self.assertEqual(arena.combat.room_scan_charges, 3)
        self.assertEqual(arena.combat.champ_skills[0]['key'], 'nova')

    def test_scan_warning_uses_only_committed_attacks(self):
        from skilltree_v2.commander_fx import warning
        from normal_enemy_combat import Action
        e = enemy(400, kind='carrier'); c = fight(FULL, e)
        c.enemy_attacks_enabled = True
        c._last_combat_center = (100., 270.)
        self.assertIsNone(warning(c))
        e.normal_action = Action(stage='approach')
        e.attack_cooldown = .15
        self.assertIs(warning(c)[0], e)
        c.room_scan_charges = 1
        self.assertIsNone(warning(c))
        c.room_scan_charges = 0
        e.normal_action.stage = 'attack'
        self.assertIsNone(warning(c))
        boss = enemy(350, boss=True, kind='dreadmaw_behemoth')
        c.enemies = [boss]; boss.boss_sequence_wait = .15
        self.assertIs(warning(c)[0], boss)
        boss.boss_attack_phase = 'telegraph'
        self.assertIsNone(warning(c))

    def test_immune_and_failed_actions_do_not_trigger_superiority(self):
        e = enemy(390, boss=True); c = fight(FULL, e); k = c.commander_runtime
        k.update_mark([e]); k.chain_hit(e)
        attack(e, True); k.immune[id(e)] = (e, 12.)
        self.assertFalse(c.activate_emp(e))
        self.assertEqual(k.metrics['superiority_triggers'], 0)
        self.assertEqual(k.metrics['tactical_failure'], 1)
        self.assertFalse(c.activate_emp(e))

    def test_scan_and_emp_do_not_add_pause(self):
        for fps in (30,60,144):
            c = fight(FULL, enemy(390)); c.room_scan_charges = 1
            p = pve.Projectile(180,210,-1,0,10,(255,0,0),3,kind='enemy',interceptable=True)
            c.projectiles = [p]
            self.assertTrue(c.activate_room_scan())
            self.assertTrue(c.activate_emp())
            self.assertAlmostEqual(p.tactical_pause, .8)
            step(c, .8, fps)
            self.assertLess(abs(p.x-180), 550/fps + 1e-6)
            step(c, .2, fps)
            self.assertLess(p.x, 120)

    def test_drone_chain_is_direct_only(self):
        e = enemy(390); c = fight(FULL, e, load=a.Loadout(hangar=2))
        k = c.commander_runtime; k.update_mark([e])
        c.projectiles.append(pve.Projectile(355,270,1,0,20,(255,0,0),3,kind='player',
                                           is_drone=True, speed=600))
        step(c, .2)
        self.assertEqual(k.metrics['chain_triggers'], 1)
        c.projectiles.append(pve.Projectile(355,270,1,0,20,(255,0,0),3,kind='player',
                                           is_drone=True, fleet_packet=True, speed=600))
        step(c, .2)
        self.assertEqual(k.metrics['chain_triggers'], 1)

    def test_touch_controls_have_distinct_rectangles_at_resolutions(self):
        import pygame
        pygame.font.init()
        game = SimpleNamespace()
        arena = CombatTestArena(game); arena.commander_enabled = True
        arena.commander_ranks = FULL; arena.reset()
        for size in ((960,540),(1280,720),(540,960)):
            surface = pygame.Surface(size)
            buttons = arena.draw(surface, game)
            rects = [buttons[k] for k in ('commander_action','commander_tactic','commander_shield','commander_scan')]
            self.assertTrue(all(surface.get_rect().contains(r) for r in rects))
            self.assertTrue(all(not a.colliderect(b) for i,a in enumerate(rects) for b in rects[i+1:]))
        arena.handle_click('commander_action')
        self.assertEqual(arena.commander_action, 'emp')
