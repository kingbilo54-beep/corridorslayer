"""Compact configuration and live controls for the reactor and defense rooms."""
import pygame
import ui_kit as ui
import interior_energy as energy


class EnergyUI:
    def _energy_button(self, buttons, key, rect, label, sub="", enabled=True, active=False):
        buttons[key] = ui.Btn(key, pygame.Rect(rect), label, sub, ui.CYAN,
                              enabled=enabled, active=active)

    def _energy_room_layout(self):
        w, h = ui.W, ui.H
        m, gap = ui.margin(), ui.u(8)
        out = {}
        def add(key, x, y, width, height, label, sub="", enabled=True):
            self._energy_button(out, key, (x, y, width, height), label, sub, enabled)
        bw = (w-2*m-2*gap)//3
        draft = self._energy_draft
        room = self.selected_deck_id
        if room == energy.REACTOR:
            for i, (src, dst) in enumerate(((0,1),(0,2),(1,0),(1,2),(2,0),(2,1))):
                names = ("W", "D", "V")
                a = draft["allocation"]
                add("energy_ui_move_%d_%d" % (src,dst), m+(i%3)*(bw+gap),
                    int(h*(.27+.13*(i//3))), bw, int(h*.105),
                    names[src]+" > "+names[dst], "1 EINHEIT",
                    a[src] > 0 and a[dst] < 4)
            add("energy_ui_mode", m, int(h*.56), w-2*m, int(h*.10), "RESERVEMODUS",
                "KOMMANDO" if draft["reserve_mode"] == "command" else "FELD")
        else:
            for i, key in enumerate(draft["defense"]):
                spec = energy.SYSTEMS[key]
                add("energy_ui_slot_"+str(i), m, int(h*(.27+.15*i)), w-2*m,
                    int(h*.12), spec.label.upper(), "PLATZ %d · WÄHLEN" % (i+1))
        half = (w-2*m-gap)//2
        add("energy_ui_close", m, int(h*.82), half, int(h*.10), "ZURÜCK")
        add("energy_ui_save", m+half+gap, int(h*.82), half, int(h*.10), "SPEICHERN")
        return out

    def _energy_room_draw(self, surface):
        surface.fill((5, 10, 20))
        ui.grid_bg(surface, self.elapsed)
        w, h = ui.W, ui.H
        title = "REAKTORKONFIGURATION" if self.selected_deck_id == energy.REACTOR else "VERTEIDIGUNGSLEITSTAND"
        ui.heading_text(surface, title, 15, ui.CYAN, (w//2, ui.u(15)), "midtop", int(w*.90))
        d = self._energy_draft
        if self.selected_deck_id == energy.REACTOR:
            rank = self.modules.fortress_rooms[energy.REACTOR]
            factors = energy.EnergyRuntime(rank, 0, d).factors()
            label = "W %d · D %d · V %d  |  %.0f%% / %.0f%% / %.0f%%" % (
                *d["allocation"], *(100*x for x in factors))
        else:
            label = "Tippen, um einen Platz neu zu belegen."
        ui.text(surface, label, ui.fit_font(label, 11, w-2*ui.margin()), ui.ICE,
                (w//2, int(h*.17)), "midtop")
        if self.selected_deck_id == energy.REACTOR:
            lines = ("W · WAFFEN  /  D · DROHNEN  /  V · VERTEIDIGUNG",
                     "Im Kampf wird je Transfer eine Einheit verschoben · 2 s Sperre.")
        else:
            lines = tuple("%s · %d × %.0f s · %.0f%% Schutz · Limit %.0f%% Hülle" %
                (energy.SYSTEMS[k].label, energy.SYSTEMS[k].charges, energy.SYSTEMS[k].cooldown,
                 100*energy.SYSTEMS[k].fraction, 100*energy.SYSTEMS[k].cap) for k in d["defense"])
        for i, line in enumerate(lines):
            ui.text(surface, line, ui.fit_font(line, 11, w-2*ui.margin()), ui.ICE,
                    (w//2, int(h*((.70 if self.selected_deck_id == energy.REACTOR else .65)+.055*i))), "midtop")
        for key, button in self._ui.items():
            ui.draw_compact_btn(surface, button, pressed=self._pressed(key))

    def _energy_room_action(self, bid):
        d = self._energy_draft
        if bid == "energy_ui_close":
            self._energy_room_open = False
        elif bid == "energy_ui_save":
            try:
                self.modules.configure_interior_energy(d)
                self._energy_room_open = False
                self.show_message("RAUMKONFIGURATION GESPEICHERT")
            except (ValueError, OSError) as exc:
                self.show_message(str(exc))
        elif bid.startswith("energy_ui_move_"):
            _, _, _, a, b = bid.split("_")
            a, b = int(a), int(b)
            if a != b and d["allocation"][a] > 0 and d["allocation"][b] < 4:
                d["allocation"][a] -= 1
                d["allocation"][b] += 1
        elif bid == "energy_ui_mode":
            d["reserve_mode"] = "field" if d["reserve_mode"] == "command" else "command"
        elif bid.startswith("energy_ui_slot_"):
            i = int(bid.rsplit("_", 1)[1])
            rank = self.modules.fortress_rooms.get(energy.DEFENSE, 0)
            available = [k for k,s in energy.SYSTEMS.items() if s.rank <= rank]
            current = d["defense"][i]
            options = [k for k in available if k == current or k not in d["defense"]]
            d["defense"][i] = options[(options.index(current)+1) % len(options)]

    def _energy_hud_rect(self):
        w, h = ui.W, ui.H
        e = self.pve.energy_room
        pw = min(ui.u(620), w-2*ui.margin())
        ph = ui.u(177 if e and e.reactor_rank else 110)
        return pygame.Rect(w-ui.margin()-pw, ui.action_bar_rect().top-ui.u(8)-ph, pw, ph)

    def _energy_hud_layout(self):
        r, out = self._energy_hud_rect(), {}
        e = self.pve.energy_room
        if not e:
            return out
        g, pad = ui.u(5), ui.u(10)
        width = r.w-2*pad
        def add(key, rect, title, sub="", enabled=True):
            self._energy_button(out, key, rect, title, sub, enabled)
        if e.reactor_rank:
            bw = (width-2*g)//3
            for i, (a,b) in enumerate(((0,1),(0,2),(1,0),(1,2),(2,0),(2,1))):
                names = ("W", "D", "V")
                alloc = e.allocation
                add("hud_energy_move_%d_%d" % (a,b),
                    (r.x+pad+(i%3)*(bw+g), r.y+ui.u(32+29*(i//3)), bw, ui.u(28)),
                    names[a]+" > "+names[b], "",
                    e.clock+1e-9 >= e.transfer_ready and alloc[a] > 0 and alloc[b] < 4)
        keys = e.config["defense"]
        bw = (width-max(0,len(keys)-1)*g)//max(1,len(keys))
        y = r.y+ui.u(92 if e.reactor_rank else 32)
        for i,k in enumerate(keys):
            ready = max(0., e.ready.get(k, 0.)-e.clock, e.global_ready-e.clock)
            add("hud_energy_def_"+k, (r.x+pad+i*(bw+g), y, bw, ui.u(34)),
                energy.SYSTEMS[k].label.upper(),
                "%d · %.1f s" % (e.charges[k], ready), e.charges[k] > 0 and ready <= 1e-9)
        add("hud_energy_close", (r.right-ui.u(82), r.y+ui.u(2), ui.u(76), ui.u(26)), "ZURÜCK")
        return out

    def _energy_hud_draw(self, surface):
        r = self._energy_hud_rect()
        e = self.pve.energy_room
        if not e:
            return
        ui.glass_panel(surface, r, accent=ui.CYAN, radius=12, alpha=245)
        factors = e.factors()
        label = ("ENERGIE %d/%d/%d · %.0f%% / %.0f%% / %.0f%%" %
                 (*e.allocation, *(100*x for x in factors))) if e.reactor_rank else "VERTEIDIGUNG"
        ui.text(surface, label, ui.fit_font(label, 11, r.w-ui.u(105)), ui.CYAN,
                (r.x+ui.u(12), r.y+ui.u(8)), "topleft")
        active = e.active
        label = ("AKTIV · %s · %.1f s · LIMIT %.0f" % (energy.SYSTEMS[active["key"]].label,
                 max(0., active["end"]-e.clock), active["limit"])) if active and active["end"] > e.clock else (
                 "RESERVE · "+(e.reserve_mode.upper() if e.reserve_available else "VERBRAUCHT / NICHT AUSGERÜSTET"))
        ui.text(surface, label, ui.fit_font(label, 9, r.w-ui.u(20)), ui.ICE,
                (r.centerx, r.bottom-ui.u(8)), "midbottom")

    def _energy_hud_action(self, bid):
        if bid == "hud_energy":
            self._energy_hud = True
        elif bid == "hud_energy_close":
            self._energy_hud = False
        elif bid.startswith("hud_energy_move_"):
            a,b = map(int, bid.rsplit("_",2)[1:])
            if not self.pve.energy_transfer(a,b):
                self.show_message("ENERGIEÜBERTRAGUNG NICHT VERFÜGBAR")
        elif bid.startswith("hud_energy_def_"):
            if not self.pve.energy_activate(bid[len("hud_energy_def_"):]):
                self.show_message("VERTEIDIGUNG NICHT BEREIT")
