"""Champion V2 combat timelines. Events are resolved on the simulation clock."""
from dataclasses import dataclass, field
from math import hypot
from champion_v2 import damage_factor
from boss_phases import phase_locked


def alive(c, e):
    return e is not None and e in c.enemies and e.hp > 0 and not phase_locked(e)


def center(c, e, module=None):
    if module and not module.destroyed and module.attackable:
        return module.world_position(e, (c._last_combat_center or (100., 270.))[0])
    return e.x, e.y


def segment_hits(a, b, point, rx, ry):
    # Transform an ellipse to a unit circle before testing the swept segment.
    x, y = (a[0]-point[0])/rx, (a[1]-point[1])/ry
    dx, dy = (b[0]-a[0])/rx, (b[1]-a[1])/ry
    t = max(0., min(1., -(x*dx+y*dy)/(dx*dx+dy*dy))) if dx or dy else 0.
    return (x+t*dx)**2 + (y+t*dy)**2 <= 1.


@dataclass
class Action:
    key: str
    spec: dict
    target: object
    module: object
    age: float = 0.
    event_index: int = 0
    @property
    def duration(self):
        return max(self.spec["duration"], max((t for t, _ in self.spec["events"]), default=0.))


@dataclass
class Shot:
    key: str
    kind: str
    target: object
    module: object
    pos: tuple
    velocity: tuple
    raw: float
    age: float = 0.


class ChampionRuntime:
    def __init__(self):
        self.clock = 0.
        self.shots = []
        self.effects = []
        self.lunara_next = self.guard_next = 0.
        self.solar_next = 10.
        self.kuroi_target = None
        self.kuroi_hits = 0
        self.kuroi_bonus_until = 0.
        self.salvo_bonuses = {}
        self.heal_ticks = []
        self.slows = {}
        self.crit_until = 0.
        self.crit_amount = 0.
        self.crit_target = None
        self.metrics = dict(activations=0, contacts=0, damage=0., healing=0.)

    def clear(self):
        self.__init__()

    def clear_transients(self):
        self.shots.clear()
        self.effects.clear()
        self.heal_ticks.clear()
        self.slows.clear()
        self.salvo_bonuses.clear()
        self.crit_until = self.crit_amount = self.kuroi_bonus_until = 0.
        self.crit_target = None
        self.kuroi_target, self.kuroi_hits = None, 0

    def captain(self, c, key):
        return any(s.get("key") == key and s.get("captain") for s in c.champ_skills)

    def targets(self, c, origin, radius, limit):
        return sorted((e for e in c.enemies if alive(c, e)
                       and hypot(e.x-origin[0], e.y-origin[1]) <= radius),
                      key=lambda e: hypot(e.x-origin[0], e.y-origin[1]))[:limit]

    def start(self, c, index):
        sk = c.champ_skills[index]
        key, kind = sk["key"], sk["kind"]
        target = c.manual_target if alive(c, c.manual_target) else min(
            (e for e in c.enemies if alive(c, e) and c._in_player_range(e)),
            key=lambda e:e.x, default=None)
        if kind not in ("heal", "crit") and target is None:
            return False
        module = (c.manual_module if target is c.manual_target and c.manual_module
                  and not c.manual_module.destroyed and c.manual_module.attackable else None)
        c.champion_actions.append(Action(key, dict(sk), target, module))
        cd = c.commander_runtime.stats.champion_cd(sk["cd"]) if c.commander_runtime else sk["cd"]
        c.champ_cd[index] = cd + sk["duration"]
        self.metrics["activations"] += 1
        if c.commander_runtime:
            c.commander_runtime.metrics["champion_activations"] += 1
            c.commander_runtime.metrics["champion_cooldown_total"] += cd
        return True

    def hit(self, c, e, raw, module=None):
        if not alive(c, e) or raw <= 0:
            return 0.
        if module and (module.destroyed or not module.attackable):
            return 0.
        before = module.hp if module else e.hp
        dealt = c._apply_enemy_damage(e, raw, "champion_v2", module=module)
        self.metrics["contacts"] += int(dealt > 0)
        self.metrics["damage"] += min(before, dealt)
        c._spawn_damage(*center(c, e, module), dealt, (255, 190, 76), big=True)
        if e.hp <= 0 and not phase_locked(e):
            removed = set()
            c._arsenal_finish_target(e, removed, None)
            if id(e) in removed and e in c.enemies:
                c.enemies.remove(e)
        return dealt

    def fire(self, c, action, target, raw, kind, module=None):
        if not alive(c, target):
            return
        start = c._last_combat_center or (100., 270.)
        dest = center(c, target, module)
        dx, dy = dest[0]-start[0], dest[1]-start[1]
        dist = max(1., hypot(dx, dy))
        speed = 340.
        self.shots.append(Shot(action.key, kind, target, module, start,
                               (dx/dist*speed, dy/dist*speed), raw))

    def event(self, c, a, event):
        sk, kind = a.spec, a.spec["kind"]
        stars, level = sk["stars"], sk["level"]
        from rpg_config import cannon_base_damage
        from pve_system import PLAYER_DATA
        b = cannon_base_damage(c.dmg_level, PLAYER_DATA["base_cannon_damage"],
                               PLAYER_DATA["cannon_dmg_mult"]) * damage_factor(level, stars)
        e, m = a.target, a.module
        if event == "heal":
            amount = c.max_player_hp * .08 * (1+.002*(level-1)) * (1+.08*stars)
            amount = min(amount, c.max_player_hp*.16)
            before = c.player_hp
            c._heal_player(amount, "champion")
            healed = c.player_hp-before
            self.metrics["healing"] += max(0., healed)
            if healed > 0:
                self.effects.append(["ingenieur", "repair_impact", c._last_combat_center or (100.,270.), 0., 1.5])
            if stars >= 1 and healed > 0 and self.clock >= getattr(self, "repair_next", 0.):
                self.heal_ticks.append([2., c.max_player_hp*.01])
                self.repair_next = self.clock+20
        elif event == "crit":
            self.crit_amount = .08+.02*stars
            self.crit_until = self.clock+6
            self.crit_target = e
        elif kind == "plasma":
            self.fire(c, a, e, 3*b*(1.1 if stars >= 1 and m else 1.), "plasma", m)
        elif kind == "blade":
            if not alive(c, e):
                return
            # The blade travels with the dash; contact requires the target to remain in reach.
            initial = getattr(a, "blade_anchor", None)
            if initial is None:
                a.blade_anchor = (e.x, e.y)
                initial = a.blade_anchor
            if hypot(e.x-initial[0], e.y-initial[1]) > 45:
                return
            isolated = not any(o is not e and alive(c, o) and hypot(o.x-e.x, o.y-e.y) <= 120
                               for o in c.enemies)
            raw = b * (1.35*(1.65 if isolated else 1.) if event == "finish" else .55)
            dealt = self.hit(c, e, raw, m)
            if dealt > 0:
                self.effects.append(["kuroi", "attack_impact", center(c,e,m), 0., .6])
            if dealt > 0 and stars >= 1:
                if self.kuroi_target is not e:
                    self.kuroi_target, self.kuroi_hits = e, 0
                self.kuroi_hits += 1
                if self.kuroi_hits >= 4:
                    self.kuroi_bonus_until = self.clock+3
                    self.kuroi_hits = 0
        elif kind == "crescent":
            self.fire(c, a, e, .6*b, "crescent", m)
        elif kind == "eclipse":
            self.fire(c, a, e, 1.4*b, "eclipse", m)
        elif kind == "moonfall":
            if not hasattr(a, "hits"):
                a.hits = {}
            if alive(c, e):
                for o in self.targets(c, (e.x, e.y), 85, 2):
                    if a.hits.get(id(o), 0) < 2:
                        a.hits[id(o)] = a.hits.get(id(o), 0)+1
                        self.hit(c, o, 1.15*b, m if o is e else None)
                self.effects.append(["lunara", "moonfall_impact", (e.x,e.y), 0., 1.5])
        elif kind == "solar":
            self.fire(c, a, e, 2.8*b, "solar", m)
        elif kind == "radiance":
            if alive(c, e) and self.clear_beam(c, e, m):
                self.hit(c, e, b, m)
                self.effects.append(["solaris", "divine_radiance_beam", center(c,e,m), 0., .3])
                self.effects.append(["solaris", "divine_radiance_impact", center(c,e,m), 0., .6])
        elif kind == "arsenal" and alive(c, e):
            targets = self.targets(c, (e.x,e.y), 80, 3)
            targets = [e] + [o for o in targets if o is not e][:2]
            index = a.event_index-1
            if index < len(targets)*2:
                target = targets[index % len(targets)]
                mod = m if target is e else None
                self.fire(c, a, target, b*(1.6 if mod else 1.), "arsenal", mod)
            if index == len(sk["events"])-1:
                self.effects.append(["solaris", "heavens_arsenal_final_burst",
                                     c._last_combat_center or (100.,270.), 0., .6])

    def impact(self, c, shot, point):
        e, m = shot.target, shot.module
        if shot.kind in ("solar", "eclipse"):
            radius, limit = (100, 3) if shot.kind == "solar" else (90, 3)
            targets = [e] + [o for o in self.targets(c, point, radius, limit) if o is not e][:limit-1]
            stars = next((s.get("stars", 0) for s in c.champ_skills if s.get("key")==shot.key), 0)
            for o in targets:
                self.hit(c, o, shot.raw*(1.1 if shot.kind=="solar" and stars>=1 and len(targets)>=2 else 1.),
                         m if o is e else None)
                if shot.kind=="eclipse" and not o.is_boss:
                    self.slow(o, .2, 1.5)
            clip = "solar_explosion" if shot.kind=="solar" else "eclipse_implosion"
        else:
            dealt = self.hit(c, e, shot.raw, m)
            if shot.key == "lunara" and dealt > 0 and not e.is_boss and self.clock >= self.lunara_next:
                self.slow(e, .1, 1.)
                self.lunara_next = self.clock+10
            clip = {"plasma":"attack_impact", "crescent":"lunar_crescent_impact",
                    "arsenal":"celestial_spear_impact"}.get(shot.kind)
        if clip:
            self.effects.append([shot.key, clip, point, 0., 1.5])

    def clear_beam(self, c, target, module=None):
        from pve_system import enemy_body_shape
        from combat_hit_geometry import segment_hits_shape
        start = c._last_combat_center or (100., 270.)
        end = center(c, target, module)
        return not any(o is not target and alive(c, o) and segment_hits_shape(
            start, end, (o.x, o.y), enemy_body_shape(o, start[0]), 3.)
            for o in c.enemies)

    def slow(self, enemy, amount, duration):
        old = self.slows.get(id(enemy))
        if old and old[2] > self.clock:
            if old[1] > amount:
                return
            if old[1] == amount:
                duration = max(duration, old[2]-self.clock)
        self.slows[id(enemy)] = (enemy, amount, self.clock+duration)

    def speed_factor(self, enemy):
        row = self.slows.get(id(enemy))
        return 1.-row[1] if row and row[2] > self.clock else 1.

    def advance(self, c, dt):
        # Split at authored event times so a late frame never moves a newly
        # released projectile through time before its release.
        remaining = max(0., float(dt))
        while True:
            actions = [a for a in c.champion_actions if isinstance(a, Action)]
            waits = [max(0., a.spec["events"][a.event_index][0]-a.age)
                     for a in actions if a.event_index < len(a.spec["events"])]
            step = min(remaining, min(waits, default=remaining))
            self.clock += step
            for a in actions:
                a.age += step
            self.advance_effects(c, step)
            for a in actions:
                if a not in c.champion_actions:
                    continue
                while (a.event_index < len(a.spec["events"]) and
                       a.spec["events"][a.event_index][0] <= a.age + 1e-9):
                    _, event = a.spec["events"][a.event_index]
                    a.event_index += 1
                    if not c.is_defeated and not c.stage_cleared:
                        self.event(c, a, event)
                if a.age + 1e-9 >= a.duration and a in c.champion_actions:
                    c.champion_actions.remove(a)
            remaining = max(0., remaining-step)
            if remaining <= 1e-9:
                break

    def advance_effects(self, c, dt):
        for shot in list(self.shots):
            if shot not in self.shots:
                continue
            if not alive(c, shot.target) or shot.module and (shot.module.destroyed or not shot.module.attackable):
                self.shots.remove(shot)
                continue
            old = shot.pos
            shot.pos = (old[0]+shot.velocity[0]*dt, old[1]+shot.velocity[1]*dt)
            shot.age += dt
            from pve_system import enemy_body_shape
            import combat_hit_geometry as geometry
            contacts = []
            player_x = (c._last_combat_center or (100.,270.))[0]
            for other in c.enemies:
                if not alive(c, other):
                    continue
                mod = shot.module if other is shot.target else None
                point = center(c, other, mod)
                if mod:
                    from combat_tactics import segment_circle_time
                    t = segment_circle_time(*old, *shot.pos, *point, max(5., mod.radius))
                else:
                    t = geometry.moving_shape_time(old, shot.pos, point, point,
                                                   enemy_body_shape(other, player_x), 5.)
                if t is not None:
                    contacts.append((t, other, mod))
            if contacts:
                t, other, mod = min(contacts, key=lambda row: row[0])
                shot.target, shot.module = other, mod
                point = (old[0]+(shot.pos[0]-old[0])*t, old[1]+(shot.pos[1]-old[1])*t)
                self.shots.remove(shot)
                self.impact(c, shot, point)
            elif shot.age > 5.:
                self.shots.remove(shot)
        for tick in list(self.heal_ticks):
            n = min(dt, tick[0])
            before = c.player_hp
            c._heal_player(n*tick[1]*c.max_player_hp, "champion")
            self.metrics["healing"] += max(0., c.player_hp-before)
            tick[0] -= n
            if tick[0] <= 0:
                self.heal_ticks.remove(tick)
        self.effects[:] = [[k, clip, p, t+dt, end] for k,clip,p,t,end in self.effects if t+dt<end]
        self.slows = {k:v for k,v in self.slows.items() if v[2]>self.clock and alive(c,v[0])}
        self.salvo_bonuses = {k:v for k,v in self.salvo_bonuses.items() if v[1]>self.clock}

    def crit_bonus(self, c, enemy=None):
        bonus = self.crit_amount if self.clock < self.crit_until else 0.
        if enemy is not None and any(s.get("key")=="lyra" and s.get("stars",0)>=1
                                     for s in c.champ_skills):
            bonus += .05
        return bonus

    def direct_hit(self, c, e, salvo_id, drone=False):
        if not alive(c,e):
            return
        if self.captain(c, "lunara") and not e.is_boss and self.clock >= self.lunara_next:
            self.slow(e, .25, 3)
            self.lunara_next = self.clock+10
            self.effects.append(["lunara", "lunar_aura", (e.x,e.y), 0., .6])

    def main_salvo_bonus(self, c, salvo_id):
        if salvo_id in self.salvo_bonuses:
            return self.salvo_bonuses[salvo_id][0]
        bonus = 0.
        if self.kuroi_bonus_until > self.clock:
            bonus += .15
            self.kuroi_bonus_until = 0.
        if self.captain(c, "solaris") and self.clock >= self.solar_next:
            bonus += .25
            self.solar_next = self.clock+10
            self.effects.append(["solaris", "solar_aura",
                                 c._last_combat_center or (100.,270.), 0., .6])
        bonus = min(.40, bonus)
        self.salvo_bonuses[salvo_id] = (bonus, self.clock+5)
        return bonus

    def guard(self, c, loss, source, continuous):
        if (loss > 0 and not continuous and source is not None and getattr(source,"is_boss",False)
                and self.captain(c,"lunara") and self.clock >= self.guard_next):
            self.guard_next = self.clock+20
            return loss-min(loss*.20, c.max_player_hp*.04)
        return loss
