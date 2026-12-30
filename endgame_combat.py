"""Mission-specific PvE director. The original campaign supplies art and combat profiles."""
from endgame import Mission

BOSS_SECTORS = (14, 10, 5, 13, 15)
ESCORTS = (("skitter", "hive"), ("crystal", "husk"), ("eye", "wraith"),
           ("carrier", "lancer"), ("shard", "medusa"))


class Director:
    def __init__(self, mission: Mission):
        self.mission = mission
        self.rules = {"boss": mission.boss}
        self.index = 0
        self.next_attack = 0.
        self.roster = self.encounter()

    def encounter(self):
        m = self.mission
        if m.boss:
            return [(None, False)]
        a, b = ESCORTS[m.area - 1]
        groups = ((a, b), (a, a, a, b), (b, b, a), (a, b, a, b), (b, a))
        return [(kind, False) for kind in groups[m.number - 1]]

    def start(self, combat):
        combat.endgame_director = self
        combat.expedition_mode = True
        combat.spawn_queue = len(self.roster)
        combat.spawn_timer = 0.
        combat.stage_id = 15 if self.mission.boss else 3
        combat.campaign_id = BOSS_SECTORS[self.mission.area - 1] if self.mission.boss else 15

    def can_spawn(self, combat):
        return len(combat.enemies) < (5 if self.mission.grade else 4)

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
        enemy.max_hp = enemy.hp

    def attack_enabled(self, combat):
        return combat.combat_time >= self.next_attack

    def attack_started(self, combat):
        self.next_attack = combat.combat_time + self.mission.pause
