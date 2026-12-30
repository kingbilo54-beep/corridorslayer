"""Entry from the star map and isolated mission settlement."""
from copy import deepcopy
import time

import pygame
import ui_kit as ui

import endgame as eg
from endgame_combat import Director


class EndgameUI:
    ENDGAME = "bruchgalaxie"
    _end_director = None

    def _end_open(self):
        self._end_area = 1
        self._end_grade = self._end_ng = 0
        self._end_note = ""
        self._end_champion = 0
        self._end_precision = False
        self.state = self.ENDGAME

    def _end_mission(self, number):
        return eg.Mission(self._end_area, number, self._end_grade, self._end_ng,
                          bool(number == 6 and self._end_grade and self._end_precision))

    def _end_action(self, bid):
        self._end_note = ""
        if bid == "end_back":
            self.state = self.STAGES
        elif bid == "end_grade":
            self._end_grade = 1 - self._end_grade
        elif bid == "end_ng":
            self._end_ng = (self._end_ng + 1) % (min(10, self.modules.ng_plus) + 1)
        elif bid == "end_precision":
            self._end_precision = not self._end_precision
        elif bid == "end_champion":
            self._end_champion = (self._end_champion + 1) % len(self.summon.v2.shards)
        elif bid == "end_claim":
            champion = list(self.summon.v2.shards)[self._end_champion]
            key = self._end_pending()
            if key:
                eg.claim(self.modules.endgame, champion, key, self.summon.v2.shards)
                if self._save_modules():
                    self._end_note = f"2 Shards · {champion.title()}"
                else:
                    del self.modules.endgame["claims"][key]
                    self.summon.v2.shards[champion] -= 2
                    self._end_note = "Speichern fehlgeschlagen"
        elif bid.startswith("end_area_"):
            self._end_area = int(bid[-1])
            self._end_note = eg.lock_reason(self.modules, self._end_mission(1))
        elif bid.startswith("end_stage_"):
            mission = self._end_mission(int(bid[-1]))
            self._end_note = eg.lock_reason(self.modules, mission)
            if not self._end_note:
                self._end_start(mission)

    def _end_pending(self):
        data = self.modules.endgame
        return next((k for k in data["seals"] if k not in data["claims"]), None)

    def _end_start(self, mission):
        self._collect_idle_loot()
        self._endless_setup_combat(dict(sector=15, ng=0))
        self.quests.begin_mission()
        self._reset_idle_grace()
        self._end_director = Director(mission)
        self._end_director.start(self.pve)
        self._end_kills = dict(self.pve.kill_stats)
        self.state = self.PLAYING

    def _end_return(self, note):
        self._end_director = None
        self._command_hud_key = None
        self._command_aiming = False
        self._end_note = note
        self.state = self.ENDGAME

    def _end_advance(self):
        c = self.pve
        for kind, metric in (("normal", "kills"), ("elite", "elite_kills"), ("boss", "boss_kills")):
            delta = c.kill_stats[kind] - self._end_kills[kind]
            if delta > 0:
                self.quests.record(metric, delta)
                self._record_kill_milestones(metric, delta)
                self._end_kills[kind] = c.kill_stats[kind]
        if c.is_defeated:
            self.quests.note_loss()
            self._end_return("Niederlage · Mission erneut starten")
        elif c.stage_cleared:
            wallet = self.modules.credits, self.modules.data_cores, self.rpg.quantum
            old = deepcopy(self.modules.endgame)
            research = deepcopy(self.modules.interior_research)
            mission = self._end_director.mission
            plan = {1: "F12", 3: "F13", 5: "F14"}.get(mission.area)
            if plan and mission.boss and not mission.grade and plan not in self.modules.interior_research["plans"]:
                self.modules.interior_research["plans"].append(plan)
            self.modules.research_mission_win(f"end/{mission.area}", mission.number)
            credits, cores, jewels = eg.award(self.modules, mission, c.combat_time,
                100 * c.player_hp / c.max_player_hp, int(time.time()),
                self._end_director.precision_passed and
                (mission.area != 5 or c.player_hp >= .4 * c.max_player_hp))
            self.rpg.add_quantum(jewels)
            milestones = self.milestones.serialize()
            self.milestones.sync_profile(self.modules, self.summon, self.skill_v2_profile)
            if not self._save_modules():
                self.modules.credits, self.modules.data_cores, self.rpg.quantum = wallet
                self.milestones.restore(milestones)
                self.modules.endgame = old
                self.modules.interior_research = research
                self.show_message("Speichern fehlgeschlagen · erneuter Versuch")
                return
            self._end_return(f"Sieg · {credits:,} CR · {cores} Cores · {jewels} Juwelen")

    def draw_endgame(self, surface, button, draw):
        w, h = surface.get_size()
        surface.fill((10, 8, 24))
        self._ui = {}

        def row(index, cells):
            for i, (key, text, active) in enumerate(cells):
                left = round(w * i / len(cells))
                right = round(w * (i + 1) / len(cells))
                rect = pygame.Rect(left + 5, round(h * index / 9) + 4,
                                   right - left - 10, round(h / 9) - 8)
                color = (255, 75, 204) if active else (132, 117, 170)
                item = button(key, rect, text, "", color)
                self._ui[key] = item
                draw(surface, item, pressed=self._pressed(key))

        def label(y, text):
            bounds = (w-24, max(14, h//11))
            pos = (w//2, round(y*h/9))
            if y == 1.5:
                ui.heading_text(surface, text, 17, ui.HOT_PINK, pos, "center", bounds[0])
            else:
                font = ui.fit_font_box(text, 14, *bounds)
                ui.text(surface, text, font, ui.ICE, pos, "center")

        row(0, [("end_back", "Zurück", True), ("end_grade", eg.GRADES[self._end_grade], True),
                ("end_ng", f"NG+{self._end_ng}", True)])
        count = len(self.modules.endgame["wins"])
        seals = len(self.modules.endgame["seals"])
        label(1.5, f"BRUCHGALAXIE · {eg.AREAS[self._end_area - 1]} · {count}/60 · Präzision {seals}/5")
        for i in range(1, 5):
            pygame.draw.line(surface, (126, 85, 197), (w*i//5-w//10, h*5//18),
                             (w*i//5+w//10, h*5//18), 3)
        wins = self.modules.endgame["wins"]
        area_cells = []
        for i, name in enumerate(eg.AREAS, 1):
            first = eg.Mission(i, 1, self._end_grade)
            cleared = eg.Mission(i, 6, self._end_grade).key in wins
            symbol = "✓ " if cleared else "– " if eg.lock_reason(self.modules, first) else ""
            area_cells.append((f"end_area_{i}", symbol + (name if w >= 700 else str(i)),
                               i == self._end_area))
        row(2, area_cells)
        for index, names in enumerate((("Einführung", *eg.ROUTES[self._end_area-1]),
                                       ("Kombination", "Elite", "Boss"))):
            cells = []
            for j, name in enumerate(names):
                mission = self._end_mission(index*3+j+1)
                locked = eg.lock_reason(self.modules, mission)
                done = mission.key in self.modules.endgame["wins"]
                prefix = "✓ " if done else "– " if locked else ""
                cells.append((f"end_stage_{mission.number}", prefix + name, not locked))
            row(3+index, cells)
        record = self.modules.endgame["records"].get(self._end_mission(6).record_key)
        label(5.5, f"Boss · {record['ms']/1000:.1f} s · {record['hull']/100:.1f} % Hülle"
              if record else "Für den Boss genügt eine der beiden Routen.")
        if self._end_grade:
            label(6.1, eg.OBJECTIVES[self._end_area-1])
        credits, cores = eg.remaining(self.modules.endgame, int(time.time()))
        label(6.5, f"Wiederholungen · {credits:,} CR / {cores} Cores verfügbar")
        options = []
        if self._end_grade:
            options.append(("end_precision", "Präzision · " + ("AN" if self._end_precision else "AUS"),
                            self._end_precision))
        if self._end_pending():
            champion = list(self.summon.v2.shards)[self._end_champion]
            options.extend([("end_champion", champion.title(), True), ("end_claim", "2 Shards abholen", True)])
        if options:
            row(7, options)
        if self._end_ng:
            mission = self._end_mission(6)
            label(8.2, f"Boss · HP +{6*mission.ng} % · Schaden +{35*mission.ng} % · "
                       f"Rissstoß alle {mission.rift_interval:g} s")
        else:
            label(8.2, eg.STORIES[self._end_area-1])
        label(8.7, self._end_note or "Eine Route genügt · gesperrte Ziele zeigen die Voraussetzung")

    def _end_overlay(self, surface, transform, scale):
        d = self._end_director
        if not d:
            return
        s = d.special
        font = ui.F(12)
        color = (255, 116, 95)
        zone = None
        if d.mission.precision:
            objective = "Erfüllt" if d.precision_passed else "Verfehlt" if d.failed else eg.OBJECTIVES[d.mission.area-1]
            surface.blit(font.render("Präzision · " + objective, True, color), transform(24, 136))
        if s and s.owner.hp > 0:
            e = s.owner
            text = e.name + (f" · {s.remaining:.1f}s" if s.remaining > 0 else "")
            image = font.render(text, True, color)
            surface.blit(image, image.get_rect(center=transform(e.x, e.y-60)))
            if s.remaining > 0 and s.area in (3, 5):
                zone = s.zone
            if s.link and d.protected(s.link):
                pygame.draw.line(surface, (98, 220, 255), transform(e.x, e.y),
                                 transform(s.link.x, s.link.y), 3)
        pulse = d.phase_pressure or d.rift_pressure
        if pulse:
            zone = pulse[1]
            name = "Phasenstoß" if d.phase_pressure else "Rissstoß"
            surface.blit(font.render(f"{name} · {pulse[0]:.1f}s", True, color),
                         transform(24, 160))
        if zone:
            pygame.draw.circle(surface, color, transform(*zone), round(68*scale), 3)
        if d.disrupted or getattr(d, "blocked_until", 0.) > self.pve.combat_time:
            surface.blit(font.render("Störung · nächste Fähigkeit +1 s", True, color),
                         transform(24, 160))
