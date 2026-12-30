"""Mission-specific PvE director. The original campaign supplies art and combat profiles."""
import math

from endgame import Mission

BOSS_SECTORS = (14, 10, 5, 13, 15)
ESCORTS = (("skitter", "hive"), ("crystal", "husk"), ("eye", "wraith"),
           ("carrier", "lancer"), ("shard", "medusa"))


SPECIALS = (("Splitterträger", "carrier"), ("Relais", "hive"), ("Störsender", "eye"),
            ("Glutwerfer", "shard"), ("Anker", "crystal"))


class Special:
    def __init__(self, owner, area, warning):
        self.owner = owner
        self.area = area
        self.warning = 3. if area == 5 else warning
        self.remaining = 0.
        self.ready = 0.
        self.zone = None
        self.link = None
        self.shield = 0.
        self.used = False

    def advance(self, c, dt, x, y):
        e = self.owner
        self.shield = max(0., self.shield - dt)
        if e.hp <= 0 or self.used or not c._in_player_range(e):
            return
        if self.remaining > 0:
            self.remaining -= dt
            if self.remaining <= 0:
                self.fire(c, x, y)
            return
        self.ready -= dt
        if self.ready <= 0:
            self.remaining = self.warning
            self.zone = (x, y)
            c._begin_normal_attack(e)

    def fire(self, c, x, y):
        e = self.owner
        self.ready = 8.
        if self.area == 1:
            self.used = True
            for i in range(3):
                c._spawn_single_enemy(forced_type="skitter")
                child = c.enemies[-1]
                child.x, child.y = e.x + 30, e.y + 35 * (i-1)
                child.base_y = child.y
                child.hp = child.max_hp = max(1, round(e.max_hp * .2))
                child.damage = max(1, round(e.damage * .5))
                child._logistics_recursive = True
                child._endless_spawn_index = -1-i
        elif self.area == 2:
            self.link = next((other for other in c.enemies if other is not e and other.hp > 0), None)
            self.shield = 4. if self.link else 0.
            self.ready = 10.
        elif self.area == 4:
            for i in range(3):
                c._fire_normal_projectile(e, "shot", (e.x, e.y), self.zone, delay=i*.28)
        elif math.dist((x, y), self.zone) <= 68:
            if self.area == 3:
                c.endgame_director.disrupt(c)
            else:
                c._ship_damage(e.damage, x, y, source=e, attack_kind="area",
                               event_id=("anchor", id(e), e.animation_attack_occurrence))
        else:
            c._record_dodge_avoid(e, e.damage)


class Director:
    def __init__(self, mission: Mission):
        self.mission = mission
        self.rules = {"boss": mission.boss}
        self.index = 0
        self.next_attack = 0.
        self.roster = self.encounter()
        self.special = None
        self.disrupted = False
        self.phase_pressure = None
        self.rift_pressure = None
        self.rift_timer = 2.0
        self.rift_count = 0
        self.pressure_done = False
        self.pressure_hits = 0
        self.precision_passed = False
        self.failed = False
        self.windows = set()
        self.guarded = set()
        self.opening = None
        self.protected_phase = 0

    def encounter(self):
        m = self.mission
        if m.boss:
            return [(None, False)]
        a, b = ESCORTS[m.area - 1]
        groups = ((a, b), (a, a, a, b), (b, b, a), (a, b, a, b), (b, a))
        group = [(kind, False) for kind in groups[m.number - 1]]
        if m.number != 2 or m.grade:
            group.insert(0, (SPECIALS[m.area-1][1], True))
        return group

    def start(self, combat):
        combat.endgame_director = self
        combat.expedition_mode = True
        combat.spawn_queue = len(self.roster)
        combat.spawn_timer = 0.
        combat.stage_id = 15 if self.mission.boss else 3
        combat.campaign_id = BOSS_SECTORS[self.mission.area - 1] if self.mission.boss else 15

    def can_spawn(self, combat):
        limit = 5 if self.mission.grade else 4
        if self.special and self.special.area == 1 and not self.special.used and self.special.owner.hp > 0:
            return False
        return len(combat.enemies) < limit

    def spawn(self, combat):
        kind, special = self.roster[self.index]
        combat._spawn_single_enemy(forced_type=kind)
        enemy = combat.enemies[-1]
        enemy._endless_spawn_index = self.index
        self.index += 1
        combat.spawn_timer = .35
        m = self.mission
        if m.boss:
            enemy.hp, enemy.damage = m.boss_stats()
            if m.grade:
                enemy.rush_pause = .8
                enemy.rush_reload = 2.4
                enemy.rush_opening = 2.4
            if m.precision:
                self.prepare(enemy)
            for module in enemy.boss_modules:
                module.hp = module.max_hp = enemy.hp * .1
        else:
            enemy.hp, enemy.damage = m.normal_stats(enemy.hp, enemy.damage)
            enemy.is_elite = m.number == 5
            if special:
                enemy.name = SPECIALS[m.area-1][0]
                self.special = Special(enemy, m.area, m.warning)
                enemy.end_special = self.special
            elif enemy.is_elite:
                enemy.name = "ELITE · " + enemy.name
        enemy.max_hp = enemy.hp

    def prepare(self, boss):
        """Reserve the first opportunity for the selected objective, per form."""
        self.protected_phase = boss.boss_phase
        if self.mission.area == 1:
            boss.mantis_state.attacks = 100
        elif self.mission.area == 3:
            boss.dreadmaw_state.rotation = 100
        elif self.mission.area == 5:
            boss.boss_sequence_cursor = 1

    def protected_body(self, enemy):
        return (enemy.is_boss and
                ((self.mission.grade and enemy.boss_phase == 2 and not self.pressure_done)
                 or (self.mission.precision and not self.failed and self.protected_phase == enemy.boss_phase)))

    def contact(self, c, boss):
        if not self.mission.precision:
            return
        if self.mission.area == 5 and boss.boss_sequence_key == "centaur_charge":
            if c.shield_guard_timer > 0:
                self.guarded.add(boss.boss_phase)
            else:
                self.failed = True
        if self.mission.area == 4 and boss.armadillo_state == "rolling" and c.shield_guard_timer > 0:
            self.guarded.add(boss.animation_attack_occurrence)

    def strike(self, boss):
        if not self.mission.precision or self.failed:
            return
        if self.mission.area == 1 and self.opening == "recovery":
            self.precision_passed = True
        elif self.mission.area == 4 and self.opening == "recovery":
            self.windows.add(boss.animation_attack_occurrence)
            if len(self.windows) == 1:
                self.protected_phase = 1
            self.precision_passed = len(self.windows) >= 2 and bool(self.guarded)

    def observe(self, c, boss):
        area = self.mission.area
        if self.failed or self.precision_passed or boss.hp <= 0:
            return
        if area == 5 and boss.boss_phase == 2 and self.protected_phase == 0 and 2 not in self.windows:
            self.prepare(boss)
        if area == 1:
            stage = boss.mantis_state.stage
            if stage in ("triggered", "attack"):
                self.failed = True
            if stage == "recovery":
                self.protected_phase = 0
            if self.opening == "recovery" and stage != "recovery":
                self.failed = True
            self.opening = stage
        elif area == 2:
            if all(e.destroyed for e in boss.boss_modules):
                self.precision_passed = True
                self.protected_phase = 0
            elif boss.spire_state == "active":
                self.failed = True
        elif area == 3:
            state = boss.dreadmaw_state
            if state.action == "absorb" and state.energy > 0:
                self.failed = True
            if state.action == "absorb" and state.stage == "discharge":
                self.precision_passed = not self.failed
                self.protected_phase = 0
            elif self.opening == "absorb" and state.action != "absorb":
                self.failed = True
            self.opening = state.action
        elif area == 4:
            stage = boss.armadillo_state
            if stage == "recovery" and self.opening != "recovery":
                if boss.armadillo_dodge_recorded:
                    self.guarded.add(boss.animation_attack_occurrence)
                self.protected_phase = 0
            if self.opening == "recovery" and stage != "recovery" and len(self.windows) < 2:
                self.protected_phase = 1
            if len(self.windows) >= 2 and not self.guarded:
                self.failed = True
            self.opening = stage
        elif area == 5:
            if boss.boss_sequence_key == "centaur_charge":
                self.opening = "charge"
            elif self.opening == "charge":
                self.windows.add(boss.boss_phase)
                self.protected_phase = 0
                self.opening = None
                if boss.boss_phase not in self.guarded:
                    self.failed = True
                self.precision_passed = not self.failed and len(self.guarded) == 2

    def disrupt(self, combat):
        field = combat.research
        if (field.aux == "F13" and field.field_until > field.clock and field.field_hp > 0
                and self.special.owner.x > combat._last_combat_center[0]
                and abs(self.special.owner.y - combat._last_combat_center[1]) <=
                self.special.owner.x - combat._last_combat_center[0]):
            field.field_hp = 0.
            field.field_until = field.clock
            field.metrics["disruptions_blocked"] += 1
            return
        self.disrupted = True

    def block_ability(self, combat):
        if self.disrupted:
            self.disrupted = False
            self.blocked_until = combat.combat_time + 1.
        return combat.combat_time < getattr(self, "blocked_until", 0.)

    def protected(self, enemy):
        s = self.special
        return bool(s and s.owner.hp > 0 and s.shield > 0 and s.link is enemy)

    def advance(self, c, dt, x, y):
        if self.special:
            self.special.advance(c, dt, x, y)
        boss = c.boss_ref
        if boss and self.mission.precision and boss.hp > 0:
            self.observe(c, boss)
        if not boss or boss.hp <= 0:
            self.rift_pressure = None
            return
        if self.mission.ng:
            self._rift_pulse(c, boss, dt, x, y)
        if not self.mission.grade or boss.boss_phase != 2:
            return
        if not self.pressure_done and not self.phase_pressure and c._in_player_range(boss):
            self.phase_pressure = [self.mission.warning, (x, y)]
        if self.phase_pressure:
            self.phase_pressure[0] -= dt
            if self.phase_pressure[0] <= 0:
                damage = boss.damage * self.mission.heavy_multiplier
                if math.dist((x, y), self.phase_pressure[1]) <= 68:
                    self.pressure_hits += 1
                    c._ship_damage(damage, x, y, source=boss, attack_kind="area",
                                   event_id=("end_phase", id(boss)))
                else:
                    c._record_dodge_avoid(boss, damage)
                self.pressure_done = True
                self.phase_pressure = None

    def _rift_pulse(self, c, boss, dt, x, y):
        """An independent, dodgeable hazard for optional NG+ bosses."""
        if boss.boss_phase_state == "transforming":
            self.rift_pressure = None
            return
        if self.phase_pressure or (self.mission.grade and boss.boss_phase == 2 and not self.pressure_done):
            self.rift_pressure = None
            return
        self.rift_timer -= dt
        if self.rift_pressure is None:
            if self.rift_timer <= 0:
                self.rift_pressure = [self.mission.warning, (x, y)]
                self.rift_timer = self.mission.rift_interval
            return
        self.rift_pressure[0] -= dt
        if self.rift_pressure[0] > 0:
            return
        self.rift_count += 1
        damage = self.mission.boss_stats()[1] * 3.0
        if math.dist((x, y), self.rift_pressure[1]) <= 68:
            c._ship_damage(damage, x, y, source=boss, attack_kind="area",
                           event_id=("end_rift", id(boss), self.rift_count))
        else:
            c._record_dodge_avoid(boss, damage)
        self.rift_pressure = None

    def attack_enabled(self, combat):
        return combat.combat_time >= self.next_attack

    def attack_started(self, combat):
        self.next_attack = combat.combat_time + self.mission.pause
