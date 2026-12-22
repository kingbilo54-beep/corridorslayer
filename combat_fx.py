"""CORRIDOR SLAYER | Combat FX: Sichtbare Gefechts-Effekte.

PAKET A2 (WIEDERHERSTELLUNG): Diese Datei wurde im Paket A1 versehentlich
als Test-Stub (ohne Zeichnung) ausgeliefert - dadurch waren Schuesse,
Partikel, Treffer-Optiken und Schadenszahlen unsichtbar (Nutzer:
"Die Schuesse vom Schiff sind komplett verschwunden"). Diese Version
zeichnet ALLES wieder und behaelt dabei die unveraenderte Schnittstelle:

    fx = CombatFX()
    fx.update(dt, combat, center)     # combat darf None sein (kein Gefecht)
    fx.draw(surface, combat, T, s, elapsed)
    fx.shake_x / fx.shake_y           # Screen-Shake auf der Arena

Gezeichnet werden (Daten liegen unveraendert in pve_system.PvECombat):
    * combat.particles        - Explosionen/Glut/Funken (bewegt pve_system)
    * combat.projectiles      - Kanonen-/Gegner-/Drohnen-Schuesse mit
                                Leuchtspur, Glow-Kern und Farbkennung
                                (Spieler = p.color, Gegner = p.color)
    * combat.muzzle_flashes   - Muendungsfeuer der Kanonen [x, y, winkel, t]
Schadenszahlen zeichnet main.py SELBST (_draw_world, seit Paket 4) -
hier NICHT nochmal, sonst erscheinen sie doppelt. Die Bewegung/Lebenszeit
aller Objekte bleibt in pve_system - hier steht nur die Darstellung
(keine Logik, keine Werte).
"""
import math
import random

import pygame
import boss_fx
import normal_enemy_assets as normal_art
import player_weapon_art
import modular_weapon_fx

# Versions-Kennung: main.py prueft diese Konstante. Fehlt sie (alter
# Stand, Test-Stub wie in Paket A1 oder beschaedigte Datei), schaltet
# main.py automatisch auf den eingebauten Notfall-Renderer um - Schuesse
# und Partikel bleiben so IMMER sichtbar, egal was in dieser Datei steht.
FX_VERSION = "A2"

# Kleiner Glow-Cache (additive Leuchtflecken). Begrenzt, damit der
# Speicher auf Android ruhig bleibt.
_GLOW_CACHE = {}


def _glow(color, radius):
    """Weiches, additive-faehiges Leuchtfleck-Surface (gecacht)."""
    key = (color, radius)
    g = _GLOW_CACHE.get(key)
    if g is None:
        g = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        stufen = ((0.30, 1.00), (0.55, 0.62), (0.85, 0.30))
        for k, a in stufen:
            r = max(1, int(radius * k))
            pygame.draw.circle(g, (*color, int(90 * a)), (radius, radius), r)
        pygame.draw.circle(g, (*color, 150), (radius, radius),
                           max(1, int(radius * 0.42)))
        if len(_GLOW_CACHE) > 48:
            _GLOW_CACHE.clear()
        _GLOW_CACHE[key] = g
    return g


def _fade(color, k):
    """Farbe Richtung Schwarz abdunkeln (k = 0..1)."""
    return (int(color[0] * k), int(color[1] * k), int(color[2] * k))


class CombatFX:
    """Zeichnet Projektile/Partikel/Muzzle/Schadenszahlen + Arena-Shake."""

    def __init__(self):
        self.shake_x = 0.0
        self.shake_y = 0.0
        self._amp = 0.0                       # aktuelle Shake-Amplitude
        self._trails = {}                     # id(proj) -> letzte Welt-Punkte
        self._rng = random.Random(20477)

    # ---------------- Update (kein Zeichnen) ----------------
    def update(self, dt, combat=None, center=(0, 0)):
        # Arena-Shake abklingen lassen (Eigenschwingung der Kanonen bleibt
        # dezent - der harte Treffer-Shake am Schiff liegt in damage_fx).
        self._amp = max(0.0, self._amp - dt * 10.0)
        if self._amp > 0.05:
            self.shake_x = self._rng.uniform(-self._amp, self._amp)
            self.shake_y = self._rng.uniform(-self._amp, self._amp) * 0.7
        else:
            self.shake_x = 0.0
            self.shake_y = 0.0

        if combat is None:
            # Kein Gefecht (Menue/Pause): Spuren verwerfen.
            self._trails.clear()
            return

        # Leuchtschlangen je Projektil mitfuehren (nur Positionspuffer -
        # Bewegung bleibt in pve_system).
        alive = set()
        for p in combat.projectiles:
            alive.add(id(p))
            pts = self._trails.get(id(p))
            if pts is None:
                pts = []
                self._trails[id(p)] = pts
            pts.append((p.x, p.y))
            while len(pts) > 7:
                pts.pop(0)
        for k in list(self._trails.keys()):
            if k not in alive:
                del self._trails[k]

        # Eigenes Feuer regt den Shake ganz leicht an (Gefuehl der Wucht).
        if getattr(combat, "muzzle_flashes", None):
            self._amp = min(2.0, self._amp + dt * 5.0)

    # ---------------- Zeichnen ----------------
    def draw(self, surface, combat, T, s, elapsed):
        reduced = bool(getattr(combat, "v2_reduced_effects", False))
        from skilltree_v2.visual_budget import visible_particles
        # ---- 1) Partikel (Explosionen, Glut, Funken) ----
        for pt in visible_particles(combat.particles, reduced):
            k = pt.life / pt.max_life if pt.max_life > 0 else 0.0
            if k <= 0.0:
                continue
            x, y = T(pt.x, pt.y)
            r = max(1, int(pt.size * s * (0.5 + 0.5 * k)))
            col = _fade(pt.color, 0.35 + 0.65 * k)
            shape = getattr(pt, "shape", "orb")
            if shape == "ring":
                radius = max(2, int(pt.size * s * (1.0 + (1.0 - k) * 1.8)))
                pygame.draw.circle(surface, col, (int(x), int(y)), radius,
                                   max(1, int(1.5 * s)))
            elif shape == "shard":
                speed = math.hypot(pt.vx, pt.vy) or 1.0
                ux, uy = pt.vx / speed, pt.vy / speed
                px, py = -uy, ux
                length = max(4.0, pt.size * s * (1.6 + 0.8 * k))
                half = max(1.0, pt.size * s * 0.42)
                tip = (int(x + ux * length), int(y + uy * length))
                base = (x - ux * length * 0.62, y - uy * length * 0.62)
                points = [tip, (int(base[0] + px * half), int(base[1] + py * half)),
                          (int(base[0] - px * half), int(base[1] - py * half))]
                pygame.draw.polygon(surface, col, points)
                pygame.draw.line(surface, _fade(pt.color, 1.0),
                                 (int(base[0]), int(base[1])), tip,
                                 max(1, int(s)))
            elif shape == "spark":
                speed = math.hypot(pt.vx, pt.vy) or 1.0
                ux, uy = pt.vx / speed, pt.vy / speed
                tail = (int(x - ux * max(3.0, pt.size * 2.4 * s)),
                        int(y - uy * max(3.0, pt.size * 2.4 * s)))
                pygame.draw.line(surface, col, tail, (int(x), int(y)),
                                 max(1, int(pt.size * s * 0.55)))
                pygame.draw.circle(surface, (245, 250, 255),
                                   (int(x), int(y)), max(1, r // 2))
            elif shape == "spore":
                pygame.draw.circle(surface, col, (int(x), int(y)), r)
                speed = math.hypot(pt.vx, pt.vy) or 1.0
                side_x, side_y = (-pt.vy / speed, pt.vx / speed)
                lobe_r = max(1, int(r * 0.48))
                for sign in (-1, 1):
                    pygame.draw.circle(
                        surface, _fade(pt.color, 0.7),
                        (int(x + side_x * r * 0.9 * sign),
                         int(y + side_y * r * 0.9 * sign)), lobe_r)
            else:
                pygame.draw.circle(surface, col, (int(x), int(y)), r)
                if r >= 3 and k > 0.45:
                    pygame.draw.circle(surface, _fade(pt.color, 1.0),
                                       (int(x), int(y)), max(1, r // 2))

        # ---- 2) Projektile mit Leuchtspur ----
        for fx in getattr(combat, "boss_sequence_fx", ()):
            boss_fx.draw(surface, fx["key"], T(fx["x"], fx["y"]),
                         (fx["width"] * s, fx["height"] * s),
                         fx["age"] / max(.001, fx["duration"]), right=fx["right"])
        for fx in getattr(combat, "boss_live_fx", ()):
            boss_fx.draw(surface, fx["key"], T(fx["x"], fx["y"]),
                         (fx["width"] * s, fx["height"] * s), fx["progress"])
        for beam in getattr(combat, "boss_active_beams", ()):
            (ax, ay), (bx, by) = beam["start"], beam["end"]
            x, y = T((ax + bx) / 2, (ay + by) / 2)
            right = bx > ax
            angle = (math.degrees(math.atan2(ay-by, bx-ax)) if right else
                     math.degrees(math.atan2(by-ay, ax-bx)))
            boss_fx.draw(surface, beam["key"], (x, y),
                         (math.hypot(bx-ax, by-ay) * s, beam["radius"] * 2 * s),
                         beam["progress"], right=right, angle=angle)
        for effect in getattr(combat, "normal_impacts", ()):
            normal_art.draw_fx(surface, effect["kind"], "fx_impact",
                               T(effect["x"], effect["y"]), effect["age"],
                               effect["duration"], s)
        boss_owners = {id(e): e for e in combat.enemies if e.is_boss}
        for e in boss_owners.values():
            special = getattr(e, "dreadmaw_state", None)
            if (e.enemy_type == "dreadmaw_behemoth" and special
                    and special.action == "absorb" and special.stage == "active"):
                boss_fx.draw(surface, "dreadmaw_absorption", T(e.x, e.y),
                             (100 * s, 90 * s), (special.elapsed * 2.) % 1.)
        for p in combat.projectiles:
            if (getattr(p, "kind", "") == "player" and not p.is_drone
                    and getattr(p, "weapon_modular_fx", False)):
                if modular_weapon_fx.draw_projectile(surface, p, T(p.x, p.y), s):
                    continue
            if (getattr(p, "kind", "") == "player" and not p.is_drone
                    and player_weapon_art.draw_projectile(surface, p, T(p.x, p.y), s)):
                continue
            if p.is_drone and getattr(combat, "drone_runtime", None):
                from skilltree_v2 import drone_fx
                drone_fx.draw_projectile(surface, p, T, s)
                continue
            if getattr(p, "arsenal_salvo", None) is not None and getattr(combat, "arsenal_runtime", None):
                from skilltree_v2 import arsenal_fx
                arsenal_fx.draw_projectile(surface, p, T, s, combat.arsenal_runtime.stats)
                continue
            if getattr(p, "normal_fx_kind", ""):
                # The authored projectile points left. Rotate its flight axis.
                angle = math.degrees(math.atan2(p.vy, -p.vx))
                if p.vx > 0:
                    angle = 180. - angle
                normal_art.draw_fx(surface, p.normal_fx_kind, "fx_projectile",
                                   T(p.x, p.y), p.age % .4, .4, s, angle)
                continue
            fx_key = getattr(p, "boss_fx", "") or boss_fx.projectile_key(
                p, boss_owners.get(getattr(p, "hostile_owner_id", None)))
            if fx_key:
                right = p.vx > 0
                angle = (math.degrees(math.atan2(-p.vy, p.vx)) if right else
                         math.degrees(math.atan2(p.vy, -p.vx)))
                boss_fx.draw(surface, fx_key, T(p.x, p.y), (52*s, 30*s),
                             (p.age * 2.) % 1., right=right, angle=angle)
                continue
            col = p.color if isinstance(p.color, tuple) else (255, 255, 255)
            x, y = T(p.x, p.y)
            r = max(2, int(p.size * s))
            ux, uy = p.vx, p.vy
            tail = (int(x - ux * (p.size * 3.5) * s),
                    int(y - uy * (p.size * 3.5) * s))
            pts = self._trails.get(id(p))
            if pts and len(pts) >= 2:
                for i in range(len(pts) - 1):
                    k = (i + 1) / len(pts)
                    a, b = T(*pts[i]), T(*pts[i + 1])
                    pygame.draw.line(surface, _fade(col, 0.25 + 0.55 * k),
                                     (int(a[0]), int(a[1])),
                                     (int(b[0]), int(b[1])),
                                     max(1, int(p.size * s * 0.55)))
            glow = _glow(col, max(4, r * 2))
            surface.blit(glow, glow.get_rect(center=(int(x), int(y))),
                         special_flags=pygame.BLEND_ADD)
            if p.projectile_type in ("laser", "astral_lance"):
                end = (int(x + ux * (28 + p.size * 2) * s),
                       int(y + uy * (28 + p.size * 2) * s))
                pygame.draw.line(surface, _fade(col, .48), tail, end, max(3, r * 3))
                pygame.draw.line(surface, (235, 250, 255), tail, end, max(1, r // 2))
            elif p.projectile_type == "lightning":
                # Short branching bolts keep the crystal's authored storm
                # visually distinct from the ordinary ice shard projectiles.
                length = (20 + p.size * 1.5) * s
                end_x, end_y = x + ux * length, y + uy * length
                perp_x, perp_y = -uy, ux
                phase = float(getattr(p, "age", 0.0)) * 18.0
                points = [(x - ux * length * .5, y - uy * length * .5)]
                for index, fraction in enumerate((.28, .55, .78)):
                    jitter = math.sin(phase + index * 2.1) * (4 + r) * s
                    points.append((x + ux * length * (fraction - .5) + perp_x * jitter,
                                   y + uy * length * (fraction - .5) + perp_y * jitter))
                points.append((end_x, end_y))
                pygame.draw.lines(surface, _fade(col, .58), False,
                                  [(int(px), int(py)) for px, py in points],
                                  max(2, r))
                pygame.draw.lines(surface, (235, 250, 255), False,
                                  [(int(px), int(py)) for px, py in points],
                                  max(1, r // 2))
                for index in (1, 2):
                    px, py = points[index]
                    fork = (int(px + perp_x * (7 + r) * s),
                            int(py + perp_y * (7 + r) * s))
                    pygame.draw.line(surface, col, (int(px), int(py)), fork,
                                     max(1, r // 2))
            elif p.projectile_type in ("rocket", "explosive"):
                pygame.draw.line(surface, _fade(col, .7), tail, (int(x), int(y)), max(2, r))
                body = [(int(x + ux * r * 1.8), int(y + uy * r * 1.8)),
                        (int(x - uy * r * .8), int(y + ux * r * .8)),
                        (int(x - ux * r * 1.4), int(y - uy * r * 1.4)),
                        (int(x + uy * r * .8), int(y - ux * r * .8))]
                pygame.draw.polygon(surface, col, body)
                if p.impact_radius > 0:
                    pygame.draw.circle(surface, _fade(col, .35), (int(x), int(y)),
                                       max(r + 2, int(p.impact_radius * s)), 1)
            elif p.projectile_type in ("shard", "ice"):
                tip = (int(x + ux * r * 2.2), int(y + uy * r * 2.2))
                side1 = (int(x - uy * r), int(y + ux * r))
                side2 = (int(x + uy * r), int(y - ux * r))
                pygame.draw.polygon(surface, col, [tip, side1, side2])
                pygame.draw.line(surface, (235, 250, 255), side1, side2, 1)
            elif p.projectile_type in ("needle", "phase"):
                pygame.draw.line(surface, col, tail, (int(x), int(y)), max(2, r))
                pygame.draw.circle(surface, (245, 250, 255), (int(x), int(y)), max(1, r // 2))
            elif p.projectile_type == "pulse":
                pygame.draw.circle(surface, col, (int(x), int(y)), r + 2, max(1, r // 2))
                pygame.draw.circle(surface, _fade(col, .5), (int(x), int(y)), max(1, r - 1), 1)
            elif p.projectile_type == "orb":
                pygame.draw.circle(surface, col, (int(x), int(y)), r + 1, max(1, r // 2))
                pygame.draw.circle(surface, (245, 245, 255), (int(x), int(y)), max(1, r // 3))
            else:
                pygame.draw.circle(surface, col, (int(x), int(y)), r)
                pygame.draw.circle(surface, (255, 255, 255), (int(x), int(y)), max(1, r // 2))

        if getattr(combat, "arsenal_runtime", None):
            from skilltree_v2 import arsenal_fx
            arsenal_fx.draw_effects(surface, combat.arsenal_runtime, T, s, reduced,
                                    hide_muzzle=bool(getattr(combat, "weapon_art_scale", 0)))
            arsenal_fx.draw_indicators(surface, combat.arsenal_runtime, combat, T, s)
        if getattr(combat, "drone_runtime", None):
            from skilltree_v2 import drone_fx
            drone_fx.draw_effects(surface, combat.drone_runtime, T, s, reduced)
            drone_fx.draw_formation(surface, combat.drone_runtime, combat.drones, T, s)
        if getattr(combat, "bastion_runtime", None):
            from skilltree_v2 import bastion_fx
            bastion_fx.draw_effects(surface, combat.bastion_runtime, T, s, reduced)
        if getattr(combat, "survival_runtime", None):
            from skilltree_v2 import survival_fx
            survival_fx.draw_effects(surface, combat.survival_runtime, T, s, reduced)
        if getattr(combat, "commander_runtime", None):
            from skilltree_v2 import commander_fx
            commander_fx.draw_effects(surface, combat, T, s, reduced)
        if getattr(combat, "logistics_runtime", None):
            from skilltree_v2 import logistics_fx
            logistics_fx.draw_effects(surface, combat.logistics_runtime, T, s, reduced)
            logistics_fx.draw_supply_links(surface, combat.logistics_runtime, combat, T, s)
            center = combat._last_combat_center or (100., 270.)
            logistics_fx.draw_indicators(surface, combat.logistics_runtime, center, T, s)

        # ---- 3) Muendungsfeuer der Kanonen ----
        for impact in getattr(combat, "player_weapon_impacts", ()):
            pos = T(impact[0], impact[1])
            if len(impact) > 7 and impact[7] and modular_weapon_fx.draw_impact(surface, impact, pos, s):
                continue
            player_weapon_art.draw_impact(surface, impact[:7], pos, s)
        for mf in getattr(combat, "muzzle_flashes", []):
            visual = getattr(combat, "weapon_flash_anchor", None)
            flash = mf
            if visual and mf is combat.muzzle_flashes[-1] and len(mf) >= 7:
                flash = [*visual, *mf[3:]]
            if (len(flash) > 7 and flash[7]
                    and modular_weapon_fx.draw_flash(surface, flash, T(flash[0], flash[1]), s)):
                continue
            if player_weapon_art.draw_flash(surface, flash[:7], T(flash[0], flash[1]), s):
                continue
            mx, my, ang, t = mf[0], mf[1], mf[2], mf[3]
            if t <= 0:
                continue
            k = max(0.0, min(1.0, t / 0.08))
            x, y = T(mx, my)
            laenge = (10 + 26 * k) * s
            breite = max(1, int(3.2 * s * (0.5 + k)))
            dx = math.cos(ang)
            dy = math.sin(ang)           # Welt-/Screen-Y zeigt nach unten
            sp = (int(x + dx * laenge), int(y + dy * laenge))
            # Strahlkeil + heller Kern + Glow
            pygame.draw.line(surface, (255, 210, 120),
                             (int(x), int(y)), sp, breite)
            pygame.draw.line(surface, (255, 255, 220),
                             (int(x), int(y)),
                             (int(x + dx * laenge * 0.55),
                              int(y + dy * laenge * 0.55)),
                             max(1, breite // 2))
            if not reduced:
                g = _glow((255, 200, 110), max(4, int(9 * s * (0.5 + k))))
                surface.blit(g, g.get_rect(center=(int(x), int(y))),
                             special_flags=pygame.BLEND_ADD)
        # Schadenszahlen: zeichnet main._draw_world selbst -> hier bewusst
        # NICHT (sonst doppelt).
