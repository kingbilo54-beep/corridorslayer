"""Read-only shipyard comparisons using the same configuration as combat."""
from copy import copy
from dataclasses import dataclass

import pve_system
from rpg_config import repair_regeneration


@dataclass(frozen=True)
class Metric:
    label: str
    current: float
    following: float | None
    unit: str
    precision: int = 1

    def format(self, value, delta=False):
        if value is None:
            return "—"
        sign = "+" if delta and value > 0 else ""
        number = f"{value:,.{self.precision}f}".translate(str.maketrans(",.", ".,"))
        unit = "%-Pkt." if delta and self.unit == "%" else self.unit
        return f"{sign}{number} {unit}".strip()

    def improved(self, delta):
        return delta is not None and (delta < 0 if self.unit == "s" else delta > 0)


def _combat_view(game, kind=None, key=None):
    """Run the real equipment synchronization on isolated shallow copies."""
    view = copy(game)
    view.modules = copy(game.modules)
    view.modules.modules = dict(game.modules.modules)
    if kind == "ship":
        view.modules.cosmetic_hull += 1
    elif kind == "module":
        view.modules.modules[key] = copy(game.modules.get(key))
        view.modules.get(key).level += 1
    view.pve = copy(game.pve)
    view.idle_combat = copy(game.idle_combat)
    # Enabling v2 clears drone lists and may update existing runtimes. Keep the
    # preview's simulation state independent of both live combat instances.
    view.pve.drones = []
    view.idle_combat.drones = []
    view.idle_combat.arsenal_runtime = None
    view._sync_modules_to_combat(new_round=True, prepare_visuals=False)
    combat = view.pve
    # Compare permanent values at full hull, without temporary combat buffs.
    combat.overdrive_timer = 0.0
    combat.crit_buff_t = 0.0
    combat.player_hp = combat.max_player_hp
    return combat


def _values(combat, kind, key):
    def crit():
        return min(1.0, max(0.0, combat.mod("crit_chance", 0.0))) * 100

    if kind == "ship":
        return (("Max. Hülle", combat.max_player_hp, "HP", 0),
                ("Hauptwaffen-DPS", combat.cannon_dps(), "", 1),
                ("Drohnen-DPS", combat.drone_dps(), "", 1))
    if key == "kanonen":
        return (("Schaden / Projektil", combat.cannon_damage, "", 1),
                ("Hauptwaffen-DPS", combat.cannon_dps(), "", 1),
                ("Drohnen-DPS", combat.drone_dps(), "", 1))
    if key == "antrieb":
        return (("Feuerintervall", combat.attack_rate, "s", 3),
                ("Salven / Sekunde", 1.0 / combat.attack_rate, "", 2),
                ("Hauptwaffen-DPS", combat.cannon_dps(), "", 1))
    if key == "schild":
        return (("Schadensreduktion", combat.mod("dr_pct", 0.0) * 100, "%", 1),)
    if key == "huelle":
        return (("Max. Hülle", combat.max_player_hp, "HP", 0),)
    if key == "reaktor":
        return (("Krit-Chance", crit(), "%", 1),
                ("Hauptwaffen-DPS", combat.cannon_dps(), "", 1),
                ("Drohnen-DPS", combat.drone_dps(), "", 1))
    if key == "hangar":
        count = (combat.drone_runtime.stats.count if combat.drone_runtime else
                 pve_system.hangar_drone_count(combat.hangar_level, combat.mod("extra_drones", 0)))
        return (("Drohnen", count, "", 0),
                ("Drohnen-DPS", combat.drone_dps(), "", 1),
                ("Hangar-Schadensbonus", (combat.hangar_drone_damage_mult() - 1) * 100, "%", 1))
    if key == "radar":
        return (("Credit-Bonus", combat.mod("credit_pct", 0.0) * 100, "%", 1),
                ("Core-Chancenbonus", combat.mod("core_chance", 0.0) * 100, "%", 1))
    if key == "reparatur":
        regen = repair_regeneration(combat.repair_level,
                                    float(pve_system.PLAYER_DATA.get("repair_per_level", 2.0)))
        regen += combat.mod("regen", 0.0)
        return (("Regeneration", regen, "HP/s", 1),)
    raise ValueError(f"Unbekanntes Werftmodul: {key}")


def comparison(game, kind, key=None):
    quote = game.modules.upgrade_quote(kind, key)
    profile = getattr(game, "skill_v2_profile", None)
    state = (game.modules.ship_hull_level,
             tuple((k, m.level) for k, m in game.modules.modules.items()),
             tuple(game.modules.interior_hangar_slots), game.modules.hangar_interior_rank,
             game.rpg.level, repr(game.rpg.stat_bonuses()),
             repr(getattr(profile, "ranks", None)),
             repr(game.summon.equipped_heroes()), repr(game.summon.collection_mods()))
    cache = getattr(game, "_shipyard_comparison_cache", None)
    if cache is None or cache[0] != state:
        cache = (state, {})
        game._shipyard_comparison_cache = cache
    cache_key = (kind, key, quote is not None)
    if cache_key in cache[1]:
        return cache[1][cache_key]
    current = _values(_combat_view(game), kind, key)
    following = (_values(_combat_view(game, kind, key), kind, key)
                 if quote is not None else None)
    result = tuple(Metric(label, value, following[i][1] if following else None, unit, precision)
                   for i, (label, value, unit, precision) in enumerate(current))
    cache[1][cache_key] = result
    return result


def panel_layout(panel, action, metric_count, requirement_count, has_cost, has_cores, visual, unit):
    """Allocate non-overlapping rows above the purchase button at the UI scale."""
    import pygame
    pad = unit(12)
    left, width = panel.x + pad, panel.w - 2 * pad
    top, bottom = panel.y + unit(8), action.top - unit(6)
    sizes = [22, 18, 3, 18] + [22] * metric_count + [4]
    if has_cost:
        sizes += [19] * (1 + int(has_cores)) + [4, 18] + [18] * requirement_count + [4]
    else:
        sizes += [20, 4]
    available = max(1, bottom - top)
    desired = sum(unit(n) for n in sizes)
    reserve = min(unit(64), max(0, available // 4)) if visual else 0
    factor = min(1., (available - reserve) / max(1, desired))
    def row(height):
        nonlocal top
        h = max(1, round(unit(height) * factor))
        result = pygame.Rect(left, top, width, h)
        top += h
        return result
    layout = {"title": row(22), "status": row(18)}
    row(3)
    layout["columns"] = row(18)
    layout["metrics"] = [row(22) for _ in range(metric_count)]
    row(4)
    layout["costs"] = []
    layout["requirements"] = []
    layout["requirements_heading"] = None
    if has_cost:
        layout["costs"] = [row(19) for _ in range(1 + int(has_cores))]
        row(4)
        layout["requirements_heading"] = row(18)
        layout["requirements"] = [row(18) for _ in range(requirement_count)]
        row(4)
    else:
        layout["maximum"] = row(20)
        row(4)
    layout["visual"] = None
    if visual and bottom > top:
        h = min(unit(120), bottom - top)
        layout["visual"] = pygame.Rect(left, bottom - h, width, h)
    layout["hint"] = None
    if has_cost and not visual and bottom - top >= unit(22):
        layout["hint"] = pygame.Rect(left, bottom - unit(22), width, unit(22))
    return layout
