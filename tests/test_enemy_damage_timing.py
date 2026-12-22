import os
import random
import tempfile
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("CS_DATA_DIR", tempfile.mkdtemp(prefix="cs_hit_timing_"))

import pve_system as pve
import boss_attack_sequences as sequences
import dreadmaw_mechanics as dreadmaw
import mantis_mechanics as mantis


class EnemyDamageTimingTests(unittest.TestCase):
    def make_combat(self):
        combat = pve.PvECombat(False)
        combat.spawn_queue = 0
        combat.spawn_timer = 10000
        combat.enemy_attacks_enabled = True
        combat.max_player_hp = combat.player_hp = 100000
        return combat

    def normal_run(self, kind, *, avoid=False, shield=False):
        import normal_enemy_combat as normal
        combat = self.make_combat()
        combat.shield_guard_timer = 10 if shield else 0
        enemy = pve.Enemy(kind, 100000, 100000, 20, 600, 0, kind,
                          x=400, y=270, attack_cooldown=0)
        enemy.base_y = 270
        combat.enemies = [enemy]
        hits = []
        combat.record_player_damage_taken = lambda raw, applied: hits.append((raw, applied))
        released = False
        for _ in range(240):
            action = enemy.normal_action
            if action and action.stage == "attack":
                enemy.attack_cooldown = 10000
                if normal.PROFILES[kind].projectile:
                    released = action.released
                else:
                    released = True
            y = 480 if avoid and released else 270
            combat.update(1 / 60, (100, y), [])
        return released, hits

    def test_all_normal_attacks_hit_miss_and_respect_shield(self):
        import normal_enemy_combat as normal
        for kind in normal.PROFILES:
            with self.subTest(kind=kind):
                released, hits = self.normal_run(kind)
                missed, misses = self.normal_run(kind, avoid=True)
                guarded, shielded = self.normal_run(kind, shield=True)
                self.assertTrue(released and missed and guarded)
                self.assertEqual(hits, [(20, 20)])
                self.assertEqual(misses, [])
                self.assertEqual(shielded, [(20, 5)])

    def test_husk_ram_never_hits_outside_its_active_window(self):
        combat = self.make_combat()
        enemy = pve.Enemy("husk", 100, 100, 20, 600, 0, "husk",
                          x=400, y=270, attack_cooldown=0)
        enemy.base_y = 270
        combat.enemies = [enemy]
        hits = []
        combat.record_player_damage_taken = lambda raw, applied: hits.append(
            (enemy.normal_action.elapsed, raw))
        for _ in range(180):
            combat.update(1 / 60, (100, 270), [])
            if enemy.normal_action and enemy.normal_action.stage == "attack":
                enemy.attack_cooldown = 10000
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0][1], 20)
        self.assertLess(hits[0][0], .55 * 10 / 16)

    def test_carrier_rocket_hits_once_and_can_miss(self):
        self.assertEqual(self.normal_run("carrier")[1], [(20, 20)])
        self.assertEqual(self.normal_run("carrier", avoid=True)[1], [])

    def authored_run(self, kind, phase, index, *, avoid=False, shield=False):
        random.seed(421)
        combat = self.make_combat()
        combat.shield_guard_timer = 10 if shield else 0
        enemy = pve.Enemy(kind, 100000, 100000, 20, 0, 0, kind,
                          x=pve.BOSS_HOLD_X.get(kind, 400), y=270,
                          is_boss=True, boss_phase=phase)
        enemy.base_y = 270
        enemy.boss_sequence_cursor = index
        enemy.boss_sequence_wait = 0
        if kind == "dreadmaw_behemoth":
            enemy.dreadmaw_state = dreadmaw.DreadmawState()
            enemy.dreadmaw_state.absorb_cd = enemy.dreadmaw_state.drain_cd = 10000
        if kind == "obsidian_mantis":
            enemy.mantis_state = mantis.MantisState()
            enemy.mantis_state.cooldown = 10000
        if kind == "spire_walker":
            pve.configure_spire_generators(enemy)
            enemy.spire_extra_due = True
            enemy.spire_attack_cooldown = 0
        combat.enemies = [enemy]
        hits = []
        combat.record_player_damage_taken = lambda raw, applied: hits.append((raw, applied))
        action = sequences.BOSS_SEQUENCES[kind][phase][index]
        for frame in range(round((action.duration + 3) * 60)):
            if frame and not enemy.boss_sequence_key:
                enemy.boss_sequence_wait = 10000
                if enemy.mantis_state:
                    enemy.mantis_state.follow_up = False
            combat.update(1 / 60, (100, 450 if avoid and frame else 270), [])
            if kind == "spire_walker" and frame == 0:
                enemy.spire_attack_cooldown = 10000
        return hits

    def test_authored_campaign_attacks_hit_miss_and_respect_shield(self):
        for kind, phases in sequences.BOSS_SEQUENCES.items():
            if kind == "lich_dragon":
                continue  # Not a campaign boss.
            for phase, actions in phases.items():
                for index, action in enumerate(actions):
                    if action.kind == "dash" or action.key in ("spire_beam", "spire_stomp"):
                        continue  # Dedicated movement or Spire controllers are tested separately.
                    with self.subTest(kind=kind, phase=phase, attack=action.key):
                        hits = self.authored_run(kind, phase, index)
                        misses = self.authored_run(kind, phase, index, avoid=True)
                        guarded = self.authored_run(kind, phase, index, shield=True)
                        self.assertTrue(hits, "attack failed to hit in its intended lane")
                        self.assertFalse(misses, "attack hit outside its lane")
                        self.assertEqual(len(hits), len(guarded))
                        # Continuous beams retain fractional damage; other hits use integer rounding.
                        expected = sum(raw * .25 if action.kind == "beam"
                                       else max(1, int(raw * .25)) for raw, _ in hits)
                        self.assertAlmostEqual(sum(applied for _, applied in guarded), expected, places=5)

    def test_spire_dedicated_beam_and_stomp(self):
        def run(stomp=False, avoid=False, shield=False):
            combat = self.make_combat()
            combat.shield_guard_timer = 10 if shield else 0
            enemy = pve.Enemy("spire", 100000, 100000, 20, 0, 0, "spire_walker",
                              x=pve.BOSS_HOLD_X["spire_walker"], y=270, is_boss=True)
            enemy.base_y = 270
            pve.configure_spire_generators(enemy)
            if stomp:
                for module in enemy.boss_modules:
                    module.destroyed = True
                enemy.spire_secondary_cooldown = 0
            else:
                enemy.spire_attack_cooldown = 0
            combat.enemies = [enemy]
            hits = []
            combat.record_player_damage_taken = lambda raw, applied: hits.append((raw, applied))
            for frame in range(150):
                combat.update(1 / 60, (100, 450 if avoid and frame else 270), [])
            return hits

        for stomp in (False, True):
            with self.subTest(stomp=stomp):
                hits, guarded, misses = run(stomp), run(stomp, shield=True), run(stomp, avoid=True)
                self.assertEqual(len(hits), 1)
                self.assertEqual(len(guarded), 1)
                self.assertFalse(misses)
                self.assertEqual(guarded[0][1], max(1, int(hits[0][0] * .25)))

    def test_armadillo_roll_hits_once_and_can_be_avoided(self):
        def run(avoid=False, shield=False):
            combat = self.make_combat()
            combat.shield_guard_timer = 10 if shield else 0
            enemy = pve.Enemy("armadillo", 100000, 100000, 20, 0, 0, "colossal_armadillo",
                              x=pve.BOSS_HOLD_X["colossal_armadillo"], y=270, is_boss=True)
            enemy.base_y = 270
            combat.enemies = [enemy]
            hits = []
            combat.record_player_damage_taken = lambda raw, applied: hits.append((raw, applied))
            for frame in range(350):
                combat.update(1 / 60, (100, 450 if avoid and frame > 240 else 270), [])
            return hits

        self.assertEqual(run(), [(22.5, 22)])
        self.assertEqual(run(shield=True), [(22.5, 5)])
        self.assertFalse(run(avoid=True))

    def test_legacy_campaign_boss_volleys(self):
        def run(kind, index, avoid=False, shield=False):
            combat = self.make_combat()
            combat.shield_guard_timer = 10 if shield else 0
            enemy = pve.Enemy(kind, 100000, 100000, 20, 0, 0, kind,
                              x=pve.BOSS_HOLD_X[kind], y=270, is_boss=True)
            enemy.base_y = 270
            enemy.boss_attack_index = index
            enemy.boss_attack_timer = 0
            enemy.atk_cd = 10000
            combat.enemies = [enemy]
            hits = []
            combat.record_player_damage_taken = lambda raw, applied: hits.append((raw, applied))
            finished = False
            for frame in range(360):
                if enemy.boss_attack_phase == "recovery":
                    finished = True
                if finished and enemy.boss_attack_phase == "rest":
                    enemy.boss_attack_timer = 10000
                combat.update(1 / 60, (100, 50 if avoid and finished else 270), [])
            return hits

        for kind in ("interceptor", "brute"):
            for index, attack in enumerate(pve.BOSS_ATTACKS[kind]):
                with self.subTest(kind=kind, attack=attack["name"]):
                    hits = run(kind, index)
                    guarded = run(kind, index, shield=True)
                    self.assertTrue(hits)
                    self.assertFalse(run(kind, index, avoid=True))
                    self.assertEqual(len(hits), len(guarded))
                    self.assertEqual(sum(a for _, a in guarded),
                                     sum(max(1, int(raw * .25)) for raw, _ in hits))

    def test_legacy_bombs_and_spikes_use_marked_areas(self):
        def run(kind, avoid=False, shield=False):
            random.seed(421)
            combat = self.make_combat()
            combat.shield_guard_timer = 10 if shield else 0
            enemy = pve.Enemy(kind, 100000, 100000, 20, 0, 0, kind,
                              x=pve.BOSS_HOLD_X[kind], y=270, is_boss=True)
            enemy.base_y = 270
            enemy.boss_attack_timer = 10000
            enemy.atk_cd = 0
            combat.enemies = [enemy]
            hits = []
            combat.record_player_damage_taken = lambda raw, applied: hits.append((raw, applied))
            combat.update(1 / 60, (100, 270), [])
            if kind == "brute":
                target = enemy.bomb_marks[0]
                outside = (600, 50)
            else:
                target = (enemy.spike_marks[0], 270)
                outside = (1000, 270)
            for _ in range(140):
                combat.update(1 / 60, outside if avoid else target, [])
                if enemy.atk_kind == 0:
                    enemy.atk_cd = 10000
            return hits

        for kind in ("brute", "interceptor"):
            with self.subTest(kind=kind):
                hits, guarded = run(kind), run(kind, shield=True)
                self.assertTrue(hits)
                self.assertFalse(run(kind, avoid=True))
                self.assertEqual(sum(a for _, a in guarded),
                                 sum(max(1, int(raw * .25)) for raw, _ in hits))

    def test_dreadmaw_drain_requires_beam_contact_and_respects_interrupt(self):
        def run(avoid=False, shield=False):
            combat = self.make_combat()
            combat.shield_guard_timer = 10 if shield else 0
            enemy = pve.Enemy("dreadmaw", 90000, 100000, 20, 0, 0, "dreadmaw_behemoth",
                              x=pve.BOSS_HOLD_X["dreadmaw_behemoth"], y=270,
                              is_boss=True, boss_phase=2)
            enemy.base_y = 270
            state = enemy.dreadmaw_state = dreadmaw.DreadmawState(
                action="drain", stage="prepare", target=(100, 270),
                origin=pve.enemy_muzzle(enemy, 100))
            combat.enemies = [enemy]
            hits = []
            combat.record_player_damage_taken = lambda raw, applied: hits.append((raw, applied))
            for frame in range(280):
                combat.update(1 / 60, (100, 450 if avoid and frame > 5 else 270), [])
            return hits, enemy.hp

        hits, hp = run()
        self.assertAlmostEqual(sum(raw for raw, _ in hits), 20 * 1.125 * .35 * 3, places=5)
        self.assertAlmostEqual(hp - 90000, sum(a for _, a in hits) * .5, places=5)
        self.assertEqual(run(avoid=True), ([], 90000))
        self.assertEqual(run(shield=True), ([], 90000))

    def test_mantis_counter_hits_only_through_its_blade(self):
        def run(avoid=False, shield=False):
            combat = self.make_combat()
            combat.shield_guard_timer = 10 if shield else 0
            enemy = pve.Enemy("mantis", 100000, 100000, 20, 0, 0, "obsidian_mantis",
                              x=pve.BOSS_HOLD_X["obsidian_mantis"], y=270, is_boss=True)
            enemy.base_y = 270
            combat.enemies = [enemy]
            enemy.mantis_state.begin_guard()
            for _ in range(64):
                combat.update(1 / 60, (100, 270), [])
            self.assertEqual(enemy.mantis_state.stage, "hold")
            combat.projectiles.append(pve.Projectile(enemy.x - 110, enemy.y, 1, 0, 20,
                                      (0, 255, 255), 4, speed=600, kind="player"))
            hits = []
            combat.record_player_damage_taken = lambda raw, applied: hits.append((raw, applied))
            triggered = False
            for _ in range(180):
                combat.update(1 / 60, (100, 450 if avoid and triggered else 270), [])
                triggered |= enemy.boss_sequence_key == "mantis_counter"
                enemy.mantis_state.cooldown = 10000
            self.assertTrue(triggered)
            self.assertFalse(any(p.kind == "enemy" for p in combat.projectiles))
            return hits

        self.assertEqual(run(), [(22.5, 22)])
        self.assertEqual(run(shield=True), [(22.5, 5)])
        self.assertFalse(run(avoid=True))

    def test_dreadmaw_absorbed_discharge_hits_as_a_projectile(self):
        def run(avoid=False, shield=False):
            combat = self.make_combat()
            combat.shield_guard_timer = 10 if shield else 0
            enemy = pve.Enemy("dreadmaw", 100000, 100000, 20, 0, 0, "dreadmaw_behemoth",
                              x=pve.BOSS_HOLD_X["dreadmaw_behemoth"], y=270, is_boss=True)
            enemy.base_y = 270
            state = enemy.dreadmaw_state
            state.action, state.stage = "absorb", "discharge"
            state.energy = enemy.max_hp * dreadmaw.CONFIG.energy_capacity_hp_fraction
            combat.enemies = [enemy]
            hits = []
            combat.record_player_damage_taken = lambda raw, applied: hits.append((raw, applied))
            released = False
            for _ in range(240):
                if not state.action:
                    enemy.boss_sequence_wait = 10000
                combat.update(1 / 60, (100, 50 if avoid and released else 270), [])
                released |= any(p.kind == "enemy" for p in combat.projectiles)
            self.assertTrue(released)
            return hits

        self.assertEqual(run(), [(50, 50)])
        self.assertEqual(run(shield=True), [(50, 12)])
        self.assertFalse(run(avoid=True))

    def test_all_campaign_transformations_suppress_new_attacks(self):
        from boss_phases import BOSS_PHASES
        import campaign_system
        active = {kind for planet in campaign_system.PLANETS.values()
                  for kind in planet["bosses"].values()}
        for kind in sorted(active & BOSS_PHASES.keys()):
            with self.subTest(kind=kind):
                combat = self.make_combat()
                enemy = pve.Enemy(kind, 1000, 1000, 20, 0, 0, kind,
                                  x=pve.BOSS_HOLD_X.get(kind, 400), y=270, is_boss=True)
                enemy.base_y = 270
                combat.enemies = [enemy]
                combat._apply_enemy_damage(enemy, 1000000)
                self.assertEqual(enemy.boss_phase_state, "transforming")
                self.assertEqual(combat._apply_enemy_damage(enemy, 1000000), 0)
                events = len(enemy.animation_event_log)
                hits = []
                combat.record_player_damage_taken = lambda raw, applied: hits.append((raw, applied))
                combat.update(min(.1, enemy.boss_phase_duration / 2), (100, 270), [])
                self.assertEqual(enemy.boss_phase_state, "transforming")
                self.assertFalse(hits)
                self.assertEqual(len(enemy.animation_event_log), events)
                self.assertFalse(combat.boss_active_beams)

    def beam_run(self, *, shield=False, leave_at=None, fps=60, dodge_at=None):
        combat = pve.PvECombat(False)
        combat.spawn_queue = 0
        combat.spawn_timer = 10000
        combat.max_player_hp = combat.player_hp = 100000
        combat.shield_guard_timer = 10 if shield else 0
        boss = pve.Enemy("dragon", 100000, 100000, 20, 0, 0, "dragon",
                         x=pve.BOSS_HOLD_X["dragon"], y=270, is_boss=True)
        boss.base_y = 270
        boss.boss_sequence_cursor = 3  # ice_breath
        boss.boss_sequence_wait = 0
        combat.enemies = [boss]
        hits = []
        combat.record_player_damage_taken = lambda raw, applied: hits.append((raw, applied))
        combat.arena_tactical_enabled = True
        dt = 1 / fps
        for frame in range(2 * fps):
            if frame == dodge_at:
                self.assertTrue(combat.activate_dodge(-1))
            center = (100, 450 if leave_at is not None and frame >= leave_at else 270)
            if frame > 0 and not boss.boss_sequence_key:
                boss.boss_sequence_wait = 10000
            combat.update(dt, center, [])
        return hits

    def test_sustained_beam_deals_damage_over_active_window(self):
        hits = self.beam_run()
        self.assertGreater(len(hits), 1)
        self.assertAlmostEqual(sum(raw for raw, _ in hits), 22.5, places=5)
        self.assertAlmostEqual(sum(applied for _, applied in hits), 22.5, places=5)

    def test_beam_respects_shield_and_leaving_the_lane(self):
        full = self.beam_run()
        guarded = self.beam_run(shield=True)
        avoided = self.beam_run(leave_at=5)
        self.assertAlmostEqual(sum(x[1] for x in guarded),
                               sum(x[1] for x in full) * .25, places=5)
        self.assertEqual(avoided, [])

    def test_beam_damage_is_frame_rate_independent_and_dodge_reduces_exposure(self):
        for fps in (15, 30, 60, 120):
            with self.subTest(fps=fps):
                self.assertAlmostEqual(sum(raw for raw, _ in self.beam_run(fps=fps)), 22.5, places=5)
        dodged = self.beam_run(dodge_at=8)
        self.assertLess(sum(raw for raw, _ in dodged), 22.5)

    def test_contact_sweeps_player_motion_only_during_active_frames(self):
        combat = self.make_combat()
        enemy = pve.Enemy("dragon", 100000, 100000, 20, 0, 0, "dragon",
                          x=pve.BOSS_HOLD_X["dragon"], y=270, is_boss=True)
        enemy.base_y = 270
        enemy.boss_sequence_wait = 0
        combat.enemies = [enemy]
        hits = []
        combat.record_player_damage_taken = lambda raw, applied: hits.append((raw, applied))
        combat.update(.01, (100, 270), [])  # Lock the target before the attack.
        combat.update(.5, (100, 100), [])  # Move outside the lane during preparation.
        self.assertFalse(hits)
        combat.update(.33, (100, 440), [])  # Cross the strike during its active window.
        self.assertEqual(hits, [(22.5, 22)])


if __name__ == "__main__":
    unittest.main()
