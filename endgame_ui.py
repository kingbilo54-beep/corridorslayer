"""Entry from the star map and isolated mission settlement."""
from copy import deepcopy

import pygame

import endgame as eg
from endgame_combat import Director


class EndgameUI:
    ENDGAME = "bruchgalaxie"
    _end_director = None

    def _end_open(self):
        self._end_area = 1
        self._end_grade = self._end_ng = 0
        self._end_note = ""
        self.state = self.ENDGAME

    def _end_mission(self, number):
        return eg.Mission(self._end_area, number, self._end_grade, self._end_ng)

    def _end_action(self, bid):
        self._end_note = ""
        if bid == "end_back":
            self.state = self.STAGES
        elif bid == "end_grade":
            self._end_grade = 1 - self._end_grade
        elif bid == "end_ng":
            self._end_ng = (self._end_ng + 1) % (min(10, self.modules.ng_plus) + 1)
        elif bid.startswith("end_area_"):
            self._end_area = int(bid[-1])
        elif bid.startswith("end_stage_"):
            mission = self._end_mission(int(bid[-1]))
            self._end_note = eg.lock_reason(self.modules, mission)
            if not self._end_note:
                self._end_start(mission)

    def _end_start(self, mission):
        self._collect_idle_loot()
        self._endless_setup_combat(dict(sector=15, ng=0))
        self.quests.begin_mission()
        self._reset_idle_grace()
        self._end_director = Director(mission)
        self._end_director.start(self.pve)
        self.state = self.PLAYING

    def _end_return(self, note):
        self._end_director = None
        self._command_hud_key = None
        self._command_aiming = False
        self._end_note = note
        self.state = self.ENDGAME

    def _end_advance(self):
        c = self.pve
        if c.is_defeated:
            self.quests.note_loss()
            self._end_return("Niederlage · Mission erneut starten")
        elif c.stage_cleared:
            old = deepcopy(self.modules.endgame)
            research = deepcopy(self.modules.interior_research)
            mission = self._end_director.mission
            plan = {1: "F12", 3: "F13", 5: "F14"}.get(mission.area)
            if plan and mission.boss and not mission.grade and plan not in self.modules.interior_research["plans"]:
                self.modules.interior_research["plans"].append(plan)
            self.modules.research_mission_win(f"end/{mission.area}", mission.number)
            eg.record_win(self.modules, self._end_director.mission, c.combat_time,
                          100 * c.player_hp / c.max_player_hp)
            if not self._save_modules():
                self.modules.endgame = old
                self.modules.interior_research = research
                self.show_message("Speichern fehlgeschlagen · erneuter Versuch")
                return
            self._end_return("Mission abgeschlossen")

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
            font = pygame.font.Font(None, max(14, min(30, h // 22)))
            while font.size(text)[0] > w - 24 and font.get_height() > 10:
                font = pygame.font.Font(None, font.get_height() - 2)
            glyph = font.render(text, True, (230, 222, 255))
            surface.blit(glyph, glyph.get_rect(center=(w // 2, round(y * h / 9))))

        row(0, [("end_back", "Zurück", True), ("end_grade", eg.GRADES[self._end_grade], True),
                ("end_ng", f"NG+{self._end_ng}", True)])
        label(1.5, "BRUCHGALAXIE · " + eg.AREAS[self._end_area - 1])
        for i in range(1, 5):
            pygame.draw.line(surface, (126, 85, 197), (w*i//5-w//10, h*5//18),
                             (w*i//5+w//10, h*5//18), 3)
        row(2, [(f"end_area_{i}", str(i), i == self._end_area) for i in range(1, 6)])
        for index, names in enumerate((("Einführung", "Route A", "Route B"),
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
        label(6.5, "Empfohlen · R11–12" if self._end_grade else "Empfohlen · R8–10")
        label(8.5, self._end_note or "Mission antippen · gesperrte Ziele zeigen die Voraussetzung")

    def _end_overlay(self, surface, transform, scale):
        d = self._end_director
        if not d:
            return
        s = d.special
        font = pygame.font.Font(None, max(14, round(20*scale)))
        color = (255, 116, 95)
        zone = None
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
        if d.phase_pressure:
            zone = d.phase_pressure[1]
        if zone:
            pygame.draw.circle(surface, color, transform(*zone), round(68*scale), 3)
        if d.disrupted or getattr(d, "blocked_until", 0.) > self.pve.combat_time:
            surface.blit(font.render("Störung · nächste Fähigkeit +1 s", True, color),
                         transform(24, 160))
