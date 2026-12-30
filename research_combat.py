"""Combat-local state for crafted equipment. No save data or skill bonuses live here."""
from collections import Counter
import math
import random

AMMO = {"F03": ("adhesive",), "F06": ("ricochet",),
        "F09": ("adhesive", "ricochet", "hybrid")}
MODE_LIMIT = {"adhesive": 3, "ricochet": 3, "hybrid": 2}


def owner(target):
    return id(target)


class ResearchCombat:
    def __init__(self, loadout=None):
        self.loadout = dict(loadout or {"weapon": "standard", "ammo": None, "aux": None})
        self.clock = 0.
        self.metrics = Counter()
        self.muzzle_pulse = None
        self.effects = []
        self.pending = []
        self.mine = None
        self.mine_order = None
        self.secondary = None
        self.beam = None
        self.beam_target = None
        self.beam_contact = 0.
        self.beam_tick = 0.
        self.beam_event = 0.
        self.relay_until = 0.
        self.relay_anchor_until = 0.
        self.relay_link = None
        self.relay_ready = 0.
        self.mine_ready = 0.
        self.impulse_hits = 0
        self.field_ready = 0.
        self.field_until = 0.
        self.field_hp = 0.
        self.ammo_ready = 0.
        self.ammo_armed = None
        self.arm_until = 0.
        self.mode_ready = 0.
        self.mode_counts = Counter()
        self.mode = (AMMO.get(self.loadout.get("ammo")) or ("adhesive",))[0]
        self.ammo_left = 4 if self.loadout.get("ammo") == "F09" else 3
        aux = self.loadout.get("aux")
        self.field_left = 2 if aux in ("F05", "F08", "F11", "F13") else 0
        self.relay_left = 3 if aux in ("F04", "F10") else 0
        self.mine_left = 2 if aux in ("F07", "F10") else 0
        self.shared_left = 3 if aux == "F10" else 0

    @property
    def weapon(self):
        return self.loadout.get("weapon", "standard")

    @property
    def aux(self):
        return self.loadout.get("aux")

    @property
    def interval_factor(self):
        return 1.65 if self.weapon == "F01" else 1.

    def direct_hit(self, projectile, module):
        """Return the direct multiplier and whether this hit bypasses a relay."""
        factor = 1.
        if self.weapon == "F14":
            factor = 1.2 if module is not None else .8
        bypass = False
        if (self.loadout.get("ammo") == "F12" and not projectile.is_drone
                and projectile.arsenal_lane == 0 and not getattr(projectile, "impulse_counted", False)):
            projectile.impulse_counted = True
            self.impulse_hits += 1
            bypass = self.impulse_hits % 4 == 0
        return factor, bypass

    def arm(self):
        if (self.loadout.get("ammo") not in AMMO or self.weapon != "F01"
                or self.ammo_left <= 0 or self.ammo_ready > self.clock
                or self.mode_ready > self.clock or self.mode_counts[self.mode] >= MODE_LIMIT[self.mode]):
            return False
        self.ammo_armed = self.mode
        self.arm_until = self.clock + 3.
        return True

    def change_mode(self):
        modes = AMMO.get(self.loadout.get("ammo"), ())
        if len(modes) < 2 or self.mode_ready > self.clock:
            return False
        self.mode = modes[(modes.index(self.mode) + 1) % len(modes)]
        self.mode_ready = self.clock + 2.
        self.ammo_armed = None
        return True

    def shot_effect(self, muzzle, ammo):
        if self.weapon == "F01" or ammo:
            self.muzzle_pulse = (muzzle, self.clock, bool(ammo))

    def fire_ammo(self):
        if (not self.ammo_armed or self.clock > self.arm_until
                or self.ammo_ready > self.clock or self.ammo_left <= 0):
            self.ammo_armed = None
            return None
        mode, self.ammo_armed = self.ammo_armed, None
        self.ammo_left -= 1
        self.mode_counts[mode] += 1
        self.ammo_ready = self.clock + 10.
        self.metrics["ammo_fired"] += 1
        return mode

    @staticmethod
    def direct_factor(mode):
        return {"adhesive": .65, "ricochet": 1., "hybrid": .50}.get(mode, 1.)

    @staticmethod
    def valid(combat, target):
        return (target is not None and any(e is target for e in combat.enemies)
                and target.hp > 0 and not getattr(target, "boss_phase_state", "")
                in ("transforming", "dying", "dead")
                and not (getattr(target, "defense_state", None)
                         and target.defense_state.invulnerable))

    def candidates(self, combat):
        return [e for e in combat.enemies if self.valid(combat, e) and combat._in_player_range(e)]

    def cycle_secondary(self, combat):
        primary = self.beam_target or combat.manual_target
        targets = [e for e in self.candidates(combat) if e is not primary]
        targets.sort(key=lambda e: (e.x, e.y))
        if not targets:
            self.secondary = None
            return False
        i = next((i for i, e in enumerate(targets) if e is self.secondary), -1)
        self.secondary = targets[(i + 1) % len(targets)]
        return True

    def has_role(self, combat, roles):
        count = combat._hangar_count()
        return any(role in roles for role in combat._hangar_roles(count))

    def relay_drone(self, combat, secondary):
        if (not self.valid(combat, self.beam_target) or not self.valid(combat, secondary)
                or secondary is self.beam_target or not combat._in_player_range(secondary)):
            return None
        candidates = [d for d in combat.drones if d.spawn_t > 0
                      and d.hangar_role in ("hunter", "bomber", "siege")
                      and math.hypot(d.x-self.beam_target.x, d.y-self.beam_target.y) <= 450.
                      and math.hypot(d.x-secondary.x, d.y-secondary.y) <= 450.]
        return min(candidates, key=lambda d: math.hypot(d.x-secondary.x, d.y-secondary.y)) if candidates else None

    def relay_valid(self, combat, secondary):
        return self.relay_drone(combat, secondary) is not None

    def activate(self, action, combat, *, reserve=False):
        if combat.is_idle:
            return False
        if action == "arm":
            return self.arm()
        if action == "mode":
            return self.change_mode()
        if action == "secondary":
            return self.cycle_secondary(combat)
        if action == "field":
            if (self.aux not in ("F05", "F08", "F11", "F13") or self.field_ready > self.clock + 1e-9
                    or (reserve and (self.aux not in ("F08", "F11") or self.field_left != 0))
                    or (not reserve and self.field_left <= 0)):
                return False
            if not reserve:
                self.field_left -= 1
            self.field_ready = self.clock + (20. if self.aux == "F13" else 18.)
            self.field_until = self.clock + 2.
            self.field_hp = .08 * combat.max_player_hp
            self.metrics["field_uses"] += 1
            return True
        if action == "relay":
            if (self.aux not in ("F04", "F10") or self.weapon != "F02" or not self.relay_left
                    or self.relay_ready > self.clock or self.beam_contact < 1.5
                    or not self.relay_valid(combat, self.secondary)
                    or (self.aux == "F10" and self.shared_left < 1)):
                return False
            self.relay_left -= 1
            if self.aux == "F10":
                self.shared_left -= 1
            self.relay_ready = self.clock + 10.
            self.relay_until = self.clock + 4.
            self.metrics["relay_uses"] += 1
            return True
        if action in ("mine", "hybrid_mine"):
            hybrid = action == "hybrid_mine"
            if (self.aux not in ("F07", "F10") or (hybrid and
                    (self.aux != "F10" or self.weapon != "F02" or self.shared_left < 2
                     or self.relay_ready > self.clock))
                    or (self.aux == "F10" and self.shared_left < (2 if hybrid else 1))
                    or not self.mine_left or self.mine_ready > self.clock or self.mine
                    or self.mine_order or not self.has_role(combat, ("bomber",))):
                return False
            target = combat.manual_target
            if not self.valid(combat, target):
                candidates = self.candidates(combat)
                target = min(candidates, key=lambda e: e.x) if candidates else None
            if target is None:
                return False
            if hybrid and not self.relay_valid(combat, self.secondary):
                return False
            module = combat.manual_module if target is combat.manual_target else None
            if module and (module.destroyed or not module.attackable):
                module = None
            cx = (combat._last_combat_center or (100., 270.))[0]
            tx, ty = module.world_position(target, cx) if module else (target.x, target.y)
            self.mine_order = (tx, ty, hybrid, target, module)
            return True
        return False

    def launch_mine(self, combat, x, y, target, base):
        if not self.mine_order or self.mine or self.mine_ready > self.clock:
            return False
        tx, ty, hybrid, intended, module = self.mine_order
        self.mine_order = None
        if self.aux == "F10" and (self.shared_left < (2 if hybrid else 1)
                or (hybrid and self.relay_ready > self.clock)):
            return False
        if not self.valid(combat, target) or not self.valid(combat, intended) or math.hypot(tx-x, ty-y) > 450.:
            return False
        self.mine_left -= 1
        self.mine_ready = self.clock + 20.
        if self.aux == "F10":
            self.shared_left -= 2 if hybrid else 1
        if hybrid:
            self.relay_ready = self.clock + 10.
        self.mine = {"x": x, "y": y, "sx": x, "sy": y, "tx": tx, "ty": ty, "base": base,
                     "age": 0., "travel": math.hypot(tx-x, ty-y) / 450., "hybrid": hybrid,
                     "intended": intended, "module": module}
        self.metrics["mines_launched"] += 1
        return True

    def field_absorb(self, amount, direction):
        if not direction or self.field_until <= self.clock or self.field_hp <= 0:
            return amount
        vx, vy = direction
        if vx >= 0 or abs(vy) > -vx:
            return amount
        absorbed = min(max(0., amount), self.field_hp)
        self.field_hp -= absorbed
        self.metrics["field_absorbed"] += absorbed
        return amount - absorbed

    @staticmethod
    def phase(target):
        return getattr(target, "boss_phase", 1)

    def on_hit(self, combat, mode, target, module, raw_critical, x, y):
        """Queue only non-recursive effects. Store object and phase to reject transformations."""
        if mode in ("adhesive", "hybrid") and self.valid(combat, target):
            self.pending.append((self.clock + 1., target, module, self.phase(target),
                                 raw_critical * (1.25 if mode == "adhesive" else .80)))
        if mode in ("ricochet", "hybrid"):
            candidates = [e for e in combat.enemies if e is not target and self.valid(combat, e)
                          and math.hypot(e.x-x, e.y-y) <= 130.]
            if candidates:
                return min(candidates, key=lambda e: math.hypot(e.x-x, e.y-y)), raw_critical * .60
        return None

    def _apply(self, combat, target, module, raw, source, *, direct=False):
        if not self.valid(combat, target) or (module and (module.destroyed or not module.attackable)):
            return 0.
        before = module.hp if module else target.hp
        applied = combat._apply_enemy_damage(target, raw, source, module=module, command_direct=direct)
        if applied:
            self.metrics[source + "_damage"] += min(before, applied)
            combat._spawn_damage(target.x, target.y - 20, applied, (163, 120, 255))
            if source != "research_beam":
                self.effects.append((target.x, target.y, self.clock, source))
                del self.effects[:-32]
            removed = set()
            combat._arsenal_finish_target(target, removed, None)
            if removed:
                combat.enemies[:] = [e for e in combat.enemies if id(e) not in removed]
        return applied

    def end_beam(self):
        self.beam = self.beam_target = None
        self.beam_contact = self.beam_tick = self.beam_event = 0.
        self.relay_until = self.relay_anchor_until = 0.
        self.relay_link = None

    def advance(self, combat, dt, muzzle):
        dt = max(0., float(dt))
        self.clock += dt
        self.effects[:] = [e for e in self.effects if self.clock - e[2] < .45]
        if self.ammo_armed and self.clock > self.arm_until:
            self.ammo_armed = None
        due, self.pending = ([p for p in self.pending if p[0] <= self.clock],
                             [p for p in self.pending if p[0] > self.clock])
        for _, target, module, phase, raw in due:
            if self.phase(target) == phase:
                self._apply(combat, target, module, raw, "research_delayed")
        if self.mine:
            m = self.mine
            m["age"] += dt
            if m["age"] >= m["travel"] + .8 + 4.:
                self.mine = None
            else:
                f = min(1., m["age"] / max(1e-9, m["travel"]))
                m["x"] = m["sx"] + (m["tx"] - m["sx"]) * f
                m["y"] = m["sy"] + (m["ty"] - m["sy"]) * f
                if m["age"] >= m["travel"] + .8:
                    targets = sorted((math.hypot(e.x-m["tx"], e.y-m["ty"]), i, e)
                        for i, e in enumerate(combat.enemies) if self.valid(combat, e)
                        and math.hypot(e.x-m["tx"], e.y-m["ty"]) <= 70.)
                    if targets:
                        self.mine = None
                        self.metrics["mine_detonations"] += 1
                        for i, (_, _, target) in enumerate(targets[:3]):
                            module = m["module"] if i == 0 and target is m["intended"] else None
                            if module and (module.destroyed or not module.attackable):
                                module = None
                            raw = (6*m["base"] + (0. if module else .04*target.max_hp) if i == 0 else
                                   1.5*m["base"] + .01*target.max_hp)
                            self._apply(combat, target, module, raw, "research_mine")
                        if (m["hybrid"] and self.beam_contact >= 1.5
                                and self.beam_target is m["intended"]
                                and self.relay_valid(combat, self.secondary)):
                            self.relay_anchor_until = self.clock + 4.
        if self.weapon != "F02" or not combat.main_fire_enabled or not muzzle:
            self.end_beam()
            return
        mx, my = muzzle
        if combat.arsenal_runtime:
            targets = combat._arsenal_targets(mx)
        else:
            targets = [e for e in self.candidates(combat) if e.x >= mx]
        if not targets:
            self.end_beam()
            return
        primary = next((e for e in (combat.manual_target,
                       combat.commander_runtime.mark if combat.commander_runtime else None)
                        if any(t is e for t in targets)), None) or min(targets, key=lambda e: e.x)
        primary, module = combat._command_primary(primary, combat.manual_module
                                                    if primary is combat.manual_target else None)
        if module and (module.destroyed or not module.attackable):
            module = None
        pos = module.world_position(primary, mx) if module else (primary.x, primary.y)
        if primary is not self.beam_target:
            self.end_beam()
        self.beam_target = primary
        self.beam_contact += dt
        self.beam = ((mx, my), pos)
        relay_drone = self.relay_drone(combat, self.secondary) if (self.relay_until > self.clock or self.relay_anchor_until > self.clock) else None
        self.relay_link = (relay_drone.x, relay_drone.y) if relay_drone else None
        self.beam_tick += dt
        self.beam_event += dt
        while self.beam_tick + 1e-9 >= .25 and self.valid(combat, primary):
            self.beam_tick -= .25
            raw = .90 * combat.cannon_damage * getattr(combat, "_energy_factor", lambda _: 1.)(0) / combat.attack_rate * .25
            ar = combat.arsenal_runtime
            chance = (ar.stats.crit_chance if ar else combat.mod("crit_chance", 0.))
            chance += combat.crit_buff_pct if combat.crit_buff_t > 0 else 0.
            if random.random() < min(.95 if ar else 1., chance):
                raw *= ar.stats.crit_multiplier if ar else combat.mod("crit_mult", 2.)
            bonus = (ar.stats.boss_bonus if ar and primary.is_boss else 0.)
            c = combat.commander_runtime
            if c:
                bonus += c.bonus(primary, module)
            primary_raw = raw * (1. + min(.60, bonus) + combat._command_bonus(primary, module, position=pos))
            relay = (self.relay_until > self.clock or self.relay_anchor_until > self.clock)
            secondary = self.secondary
            if relay and self.relay_valid(combat, secondary) and secondary is not primary:
                applied = self._apply(combat, primary, module, primary_raw*.60, "research_beam", direct=True)
                self._apply(combat, secondary, None, raw*.40, "research_beam_secondary")
                self.metrics["relay_ticks"] += 1
            else:
                applied = self._apply(combat, primary, module, primary_raw, "research_beam", direct=True)
            interval = max(.05, combat.attack_rate)
            if applied and self.beam_event + 1e-9 >= interval:
                self.beam_event %= interval
                combat.interior_hangar.direct_hit(primary, module, combat._hangar_count())
                if c and primary.hp > 0 and not (module and module.destroyed):
                    extra = c.chain_hit(primary, module)
                    if extra:
                        combat._commander_strike(primary, extra, "chain", module)

        if self.beam_tick < 0:
            self.beam_tick = 0.
