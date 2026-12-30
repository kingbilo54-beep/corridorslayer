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
        self.pressure_done = False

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
        if not self.mission.grade or not boss or boss.hp <= 0 or boss.boss_phase != 2:
            return
        if not self.pressure_done and not self.phase_pressure and c._in_player_range(boss):
            self.phase_pressure = [self.mission.warning, (x, y)]
        if self.phase_pressure:
            self.phase_pressure[0] -= dt
            if self.phase_pressure[0] <= 0:
                if math.dist((x, y), self.phase_pressure[1]) <= 68:
                    c._ship_damage(boss.damage, x, y, source=boss, attack_kind="area",
                                   event_id=("end_phase", id(boss)))
                else:
                    c._record_dodge_avoid(boss, boss.damage)
                self.pressure_done = True
                self.phase_pressure = None

    def attack_enabled(self, combat):
        return combat.combat_time >= self.next_attack

    def attack_started(self, combat):
        self.next_attack = combat.combat_time + self.mission.pause
