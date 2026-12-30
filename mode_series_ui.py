"""Shared interface for finite combat series and their atomic checkpoints."""
from copy import deepcopy
import time

import pygame

import endless_combat as combat
import mode_series as series
import ui_kit as ui


class SeriesUI:
    SERIES = "series"
    _series_director = None

    def _series_open(self, key):
        self._series_mode = series.MODES[key]
        self._series_route = self._series_grade = 0
        pending = self.modules.series["pending"]
        if pending and pending["mode"] == key:
            self._series_route, self._series_grade = pending["route"], pending["grade"]
        self._series_page = "start"
        self._series_result = None
        self.state = self.SERIES

    def _series_save(self, action):
        ledger = deepcopy(self.modules.series)
        quests = self.quests.serialize()
        wallet = self.modules.credits, self.modules.data_cores, self.rpg.quantum, self.modules.repair_cells
        try:
            result = action()
            if not self._save_modules():
                raise OSError(self.modules.save_error or "Speichern fehlgeschlagen.")
            return result
        except (ValueError, KeyError, TypeError, OSError):
            self.modules.series = ledger
            self.quests.restore(quests)
            self.modules.credits, self.modules.data_cores, self.rpg.quantum, self.modules.repair_cells = wallet
            raise

    def _series_signature(self):
        import hashlib
        import json
        v2 = self.summon.v2
        data = (self._ops_signature(), v2.stars, v2.xp, v2.selected)
        return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()

    def _series_snapshot(self):
        data = self._endless_snapshot()
        data["signature"] = self._series_signature()
        return data

    def _series_prepare(self, run):
        if run["signature"] != self._series_signature():
            raise ValueError("Ausrüstung geändert. Ausrüstung wiederherstellen oder Lauf beenden.")
        self.selected_sector = 0
        self._endless_setup_combat(dict(sector=run["sector"], ng=0))
        combat.restore(self.pve, run["snapshot"], run["signature"])
        self.movement.time = run["snapshot"]["movement_time"]
        self.movement.update(0)
        self.pve.repair_uses_left = max(0, self.pve.repair_uses_left-run["spent"])

    def _series_start(self):
        mode = self._series_mode
        route, grade = self._series_route, self._series_grade
        sector = mode.ROUTES[route][1]
        self.selected_sector = 0
        self._endless_setup_combat(dict(sector=sector, ng=0))
        bonus = self._endless_log_bonus(dict(sector=sector))
        self._series_save(lambda: series.begin(self.modules.series, mode, route, grade,
            series.sectors(self.modules), self._series_signature(), self._series_snapshot(), bonus))
        self._series_play()

    def _series_play(self):
        run = self.modules.series["pending"]
        self._series_prepare(run)
        def mark_started():
            if run.get("started"):
                run["resumed"] = True
            run["started"] = True
        self._series_save(mark_started)
        director = series.Director(run)
        director.start(self.pve)
        self._series_director = director
        self.state = self.PLAYING

    def _series_suspend(self):
        director = self._series_director
        run = self.modules.series["pending"]
        def suspend():
            run["resumed"] = True
            run["elapsed"] += director.elapsed
        self._series_save(suspend)
        director.stop(self.pve)
        self._series_director = None
        self._series_page = "start"
        self.state = self.SERIES

    def _series_cell(self, fraction):
        run = self.modules.series["pending"]
        c = self.pve
        if c.repair_uses_left <= 0 or c.player_hp >= c.max_player_hp or self.modules.repair_cells <= 0:
            return False
        def consume():
            self.modules.repair_cells -= 1
            run["spent"] += 1
        self._series_save(consume)
        c.repair_uses_left -= 1
        c._heal_player(c.max_player_hp * fraction, "repair_cell")
        return True

    def _series_bank(self, run, final):
        credits, cores, jewels = series.bank(self.modules.series, run, time.time(), final)
        if final:
            self.quests.record_mode(run["mode"])
        self.modules.credits += credits
        self.modules.data_cores += cores
        self.rpg.add_quantum(jewels)
        if final:
            return series.finish(self.modules.series, run, "win")

    def _series_advance(self):
        c = self.pve
        if not (c.is_defeated or c.stage_cleared):
            return
        director = self._series_director
        run = self.modules.series["pending"]
        def settle():
            won = not c.is_defeated
            row = director.result_row(c, won)
            run["elapsed"] += director.elapsed
            run["fights"].append(row)
            if row["integrity"] is not None:
                run["integrity"] = row["integrity"]
            run["spent"] = 0
            run["started"] = False
            if not won:
                return series.finish(self.modules.series, run, "loss")
            run["seals"] += int(row["seal"])
            run["state"] = "choice"
            run["position"] += 1
            run["snapshot"] = self._series_snapshot()
            if len(run["fights"]) == len(self._series_mode.ROUTES[run["route"]][4]):
                run["kept"] += int(row["seal"])
                return self._series_bank(run, True)
            if self._series_mode is not series.rush or not row["seal"]:
                self._series_choose(run, "keep" if row["seal"] else "none")
        try:
            result = self._series_save(settle)
        except (ValueError, OSError, TypeError, KeyError) as exc:
            self.show_message(str(exc))
            return
        director.stop(c)
        self._series_director = None
        self._series_result = result
        self._series_page = "result" if result else "checkpoint"
        self.state = self.SERIES

    def _series_options(self, run):
        choices = {"keep": "PRÄMIE BEHALTEN"}
        if run["supplies"] >= run["route"]+1:
            return choices
        if self.pve.player_hp < self.pve.max_player_hp:
            choices["repair"] = "HÜLLE +6 %"
        room = self.pve.energy_room
        if room and not run["restored"]:
            from interior_energy import SYSTEMS
            for key, value in room.charges.items():
                if value < SYSTEMS[key].charges:
                    choices[key] = SYSTEMS[key].name.upper() + " +1"
        return choices

    def _series_choose(self, run, choice):
        if run["state"] != "choice":
            raise ValueError("Bereits entschieden.")
        if choice == "keep":
            run["kept"] += 1
        elif choice != "none":
            if choice not in self._series_options(run):
                raise ValueError("Versorgung nicht verfügbar.")
            run["supplies"] += 1
            if choice == "repair":
                restored = self.pve._heal_player(.06*self.pve.max_player_hp, "checkpoint")
                run["fights"][-1]["healing"] += restored
            else:
                self.pve.energy_room.charges[choice] += 1
                run["restored"] = True
            run["snapshot"] = self._series_snapshot()
        run["fights"][-1]["choice"] = choice
        if len(run["fights"]) % 2 == 0:
            self._series_bank(run, False)
        else:
            run["state"] = "fight"

    def _series_action(self, bid):
        ledger = self.modules.series
        run = ledger["pending"]
        try:
            if bid == "series_back":
                if self._series_page in ("records", "confirm"):
                    self._series_page = "start"
                else:
                    self.state = self.MODES
            elif bid == "series_route" and not run and self._series_page == "start":
                self._series_route = (self._series_route+1) % len(self._series_mode.ROUTES)
                self._series_grade = 0
            elif bid == "series_grade" and not run and self._series_page == "start":
                self._series_grade = (self._series_grade+1) % len(self._series_mode.GRADES)
            elif bid == "series_records":
                self._series_page = "records"
            elif bid == "series_start" and run is None and self._series_page == "start":
                self._series_start()
            elif bid == "series_resume" and run and run["mode"] == self._series_mode.KEY and self._series_page == "start":
                if run["state"] == "fight":
                    self._series_play()
                else:
                    self._series_prepare(run)
                    self._series_page = "checkpoint"
            elif bid == "series_discard" and run and run["mode"] == self._series_mode.KEY:
                self._series_page = "confirm"
            elif bid in ("series_exit", "series_confirm") and run and run["mode"] == self._series_mode.KEY:
                if bid == "series_confirm" and self._series_page != "confirm":
                    return
                if bid == "series_exit" and run["state"] != "stop":
                    raise ValueError("Keine sichere Ausfahrt.")
                reason = "exit" if bid == "series_exit" else "abandoned"
                self._series_result = self._series_save(lambda: series.finish(ledger, run, reason))
                self._series_page = "result"
            elif bid.startswith("series_choice_") and run and self._series_page == "checkpoint":
                choice = bid.removeprefix("series_choice_")
                if run["state"] != "choice" or not run["fights"][-1]["seal"] or choice not in self._series_options(run):
                    return
                try:
                    self._series_save(lambda: self._series_choose(run, choice))
                except (ValueError, OSError, TypeError, KeyError):
                    self._series_prepare(self.modules.series["pending"])
                    raise
            elif bid == "series_continue" and run and self._series_page == "checkpoint" and run["state"] in ("stop", "fight"):
                if run["state"] == "stop":
                    self._series_save(lambda: run.update(state="fight"))
                self._series_play()
        except (ValueError, KeyError, TypeError, OSError) as exc:
            self.show_message(str(exc))

    def _series_menu(self):
        mode = self._series_mode
        ledger = self.modules.series
        run = ledger["pending"]
        route, grade = self._series_route, self._series_grade
        if run and run["mode"] == mode.KEY:
            route, grade = run["route"], run["grade"]
        name, _, _, _, refs = mode.ROUTES[route]
        title = f"{mode.TITLE} · {name} · {mode.GRADES[grade].name}"
        seal_name = getattr(mode, "SEAL_NAME", "Siegel")
        names = self._series_names(refs) if mode is series.rush else " → ".join(refs)
        record_key = series.record_key(mode, route, grade)
        lines, buttons = [], []
        def add(key, label, subtitle="", enabled=True):
            buttons.append(("series_"+key, label, subtitle, enabled))
        if self._series_page == "result":
            result = self._series_result
            lines.append(f"{result.get('medal', {'loss':'Niederlage','exit':'Ausfahrt','abandoned':'Aufgabe'}.get(result['outcome'],'Sieg'))} · {result['wins']} Siege · {result['seals']} Siegel · {result['seconds']:.1f} s")
            lines.append(f"+{result['credits']} Credits · +{result['cores']} DC · +{result['jewels']} Juwelen")
            if result["capped_credits"] or result["capped_cores"]:
                lines.append(f"24-h-Limit · {result['capped_credits']} Credits · {result['capped_cores']} DC gekappt")
            if mode is series.defense:
                lines.append(f"Kern · {result['fights'][-1]['integrity']:.0f}/100" if result["fights"] else "Kern · 100/100")
            for fight in result["fights"]:
                lines.append(f"{fight['position']} · {fight['seconds']:.1f} s · {fight['damage']:.0f} Schaden · {'Siegel' if fight['seal'] else '–'}")
        elif self._series_page == "records":
            records = ledger["records"].get(f"{record_key}/v{mode.VERSION}", {})
            for key, label in (("time", "Tempo"), ("precision", "Präzision"), ("hull", "Hüllenschutz"), ("progress", "Fortschritt")):
                row = records.get(key)
                if row:
                    lines.append(f"{label} · {row['wins']} Siege · {row['seals']} Siegel · {100*row['loss']:.1f} % Verlust · {row['seconds']:.1f} s")
            if records.get("medal"):
                lines.append(("Bronze", "Silber", "Gold")[records["medal"]-1])
            if not lines:
                lines.append("Noch kein Rekord")
        elif self._series_page == "confirm":
            add("confirm", "LAUF AUFGEBEN", "Ungesicherte Erträge verfallen")
        elif self._series_page == "checkpoint":
            lines.append(f"Hülle {100*self.pve.player_hp/self.pve.max_player_hp:.1f} % · {run['seals']} Siegel · {run['credits']} Credits gesichert")
            if mode is series.rush:
                lines.append("Nächster Gegner · "+self._series_names(refs[run["position"]-1:run["position"]]))
            else:
                next_group = f"Nächste Gruppe · {refs[run['position']-1]}"
                if mode is series.defense:
                    next_group += f" · Kern {run.get('integrity',100):.0f}/100"
                lines.append(next_group)
            pending = mode.credits(route, grade, len(run["fights"]), run["kept"],run["bonus"]) - run["banked"]
            info = f"Ungesichert · {pending} Credits · Zellen {self.modules.repair_cells}"
            if mode is series.rush:
                info += f" · Versorgung {route+1-run['supplies']}"
            lines.append(info)
            if self.pve.energy_room:
                lines.append("Ladungen · " + " / ".join(f"{key} {n}" for key,n in self.pve.energy_room.charges.items()))
            if run["state"] == "choice":
                for choice, label in self._series_options(run).items():
                    add("choice_"+choice, label, "Ein Siegel einsetzen" if choice!="keep" else "Credits sichern")
            else:
                add("continue", "WEITER")
                if run["state"] == "stop":
                    add("exit", "SICHERE AUSFAHRT")
        elif run:
            if run["mode"] == mode.KEY:
                add("resume", "FORTSETZEN", f"Kampf {run['position']} / {len(refs)}")
                if run["state"] == "stop":
                    add("exit", "SICHERE AUSFAHRT")
                add("discard", "AUFGEBEN", "Bestätigung erforderlich")
            else:
                lines.append("Aktiver Einsatz · "+series.MODES[run["mode"]].TITLE)
                lines.append("Dort fortsetzen oder beenden")
        else:
            error = mode.unlock(ledger, route, grade, series.sectors(self.modules))
            add("route", "ROUTE · "+name, "Wechseln")
            add("grade", "GRAD · "+mode.GRADES[grade].name, "Wechseln")
            lines.append(names)
            if mode is not series.rush:
                lines.append(mode.GOAL)
            if mode is series.anomalies:
                lines.append(f"Wechsel alle {mode.GRADES[grade].seconds} s · Kanone → Drohnen → Schutz → Überladung")
            hints = {
                series.rush: "Belagerung gegen Generatoren · EMP für Absorption · Feuerpause beim Konter",
                series.defense: "Schutzdrohnen und Schildimpuls schützen den Kern · Bomber gegen Gruppen",
                series.anomalies: "Kanone und Drohnen im Wechsel nutzen · Schild bei Überladung",
            }
            lines.append(hints[mode])
            free = series.remaining(ledger, mode, time.time())
            lines.append(f"24 h verfügbar · {free[0]} Credits · {free[1]} DC")
            count = ledger["clears"].get(record_key, 0)
            first = mode.FIRST[route][grade]
            if not count:
                lines.append(f"Erstabschluss · {first[0]} Credits · {first[1]} DC · {first[2]} Juwelen")
            low = mode.credits(route,grade,len(refs),0,0)
            high = mode.credits(route,grade,len(refs),len(refs),0)
            add("start", "START", error or f"{low}–{high} Credits vor Logistik · {mode.cores(route,grade,count+1)} DC", not error)
            add("records", "REKORDE")
        add("back", "ZURÜCK")
        return title, [line.replace("Siegel", seal_name) for line in lines], buttons

    @staticmethod
    def _series_names(refs):
        from pve_system import boss_cfg_for
        return " → ".join(boss_cfg_for(*ref)["name"] for ref in refs)

    def draw_series(self, surface):
        surface.fill(ui.VOID)
        title, lines, buttons = self._series_menu()
        width = min(ui.u(700), ui.W-2*ui.margin())
        ui.heading_text(surface, title, 16, ui.CYAN, (ui.W//2, ui.u(15)), "midtop", width)
        top = ui.u(65)
        for line in lines:
            ui.text(surface, line, ui.fit_font(line, 10, width), ui.AMBER, (ui.W//2, top), "midtop")
            top += ui.u(24)
        self._ui = {}
        height = min(ui.u(47), (ui.H-top-ui.margin())//len(buttons)-ui.u(5))
        for key, label, subtitle, enabled in buttons:
            rect = pygame.Rect((ui.W-width)//2, top, width, height)
            button = ui.Btn(key, rect, label, subtitle, ui.CYAN, enabled=enabled)
            self._ui[key] = button
            ui.draw_compact_btn(surface, button, pressed=self._pressed(key))
            top += height+ui.u(5)

    def draw_series_hud(self, surface):
        director = self._series_director
        if not director:
            return
        objective = director.precision
        label = f"{director.mode.ROUTES[director.route][0]} · {director.mode.GRADES[director.grade].name} · {director.position}/{len(director.mode.ROUTES[director.route][4])}"
        if director.mode is not series.rush:
            label += " · " + director.mode.label(director)
        if objective:
            label += " · " + objective.label
            if objective.passed and objective.drain <= .01*objective.maximum:
                label += " ✓"
            elif objective.failed:
                label += " ×"
        ui.text(surface, label, ui.fit_font(label, 9, int(ui.W*.48)), ui.AMBER,
                (ui.u(10),ui.u(8)), "topleft")
