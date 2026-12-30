"""Touch-friendly radio console using the shared UI components."""
import pygame

import corridor_fm as fm
import corridor_score as score
import ui_kit as ui
from radio_covers import cover
from sound_system import SFX


class RadioUI:
    RADIO = "corridor_fm"

    def _radio_open(self):
        self.radio_return = self.state
        self.state = self.RADIO

    def _radio_action(self, bid):
        radio = self.radio
        if bid == "fm_back":
            self.state = self.radio_return
            return
        if bid.startswith("fm_station_"):
            radio.select(tuple(fm.STATIONS)[int(bid[-1])])
            self.prefs["station"] = radio.station
            self.prefs["radio"] = radio.enabled
        elif bid.startswith("fm_track_"):
            key = bid[9:]
            if key not in radio.playlist:
                self.show_message(fm.requirements(key))
                return
            radio.play_track(key)
            self.prefs["radio"] = True
        elif bid == "fm_host":
            radio.host = not radio.host
            radio.pending_call = radio.host
            self.prefs["radio_host"] = radio.host
        elif bid == "fm_dynamic":
            radio.dynamic = not radio.dynamic
            self.prefs["dynamic_music"] = radio.dynamic
        elif bid == "fm_power":
            radio.enabled = not radio.enabled
            radio.error = ""
            self.prefs["radio"] = radio.enabled
        elif bid.startswith("fm_level_"):
            _, _, field, sign = bid.split("_")
            delta = -10 if sign == "down" else 10
            if field == "volume":
                SFX.set_volume(SFX.volume + delta)
                self.prefs[field] = SFX.volume
            else:
                attr = "volume" if field == "music" else "voice_volume"
                value = max(0, min(100, getattr(radio, attr) + delta))
                setattr(radio, attr, value)
                self.prefs[field+"_volume"] = value
        else:
            return
        self._save_prefs()

    def draw_radio(self, surface):
        w, h = surface.get_size()
        radio = self.radio
        pad = max(6, ui.u(10))
        self._ui = {}
        surface.fill(ui.DEEP_BLACK)
        line = h // 9

        def button(key, rect, title, sub="", active=False, enabled=True):
            b = ui.Btn(key, rect, title, sub, ui.CYAN if active else ui.VIOLET, enabled=enabled, active=active)
            self._ui[key] = b
            ui.draw_compact_btn(surface, b, pressed=self._pressed(key))

        def cell(x, y, width, height=1):
            return pygame.Rect(round(x*w)+pad, round(y*line)+3, round(width*w)-2*pad, round(height*line)-6)

        button("fm_back", cell(0, 0, .22), "Zurück")
        ui.heading_text(surface, "CORRIDOR FM", 22, ui.HOT_PINK, (w//2, line//2), "center", w//2)
        button("fm_power", cell(.78, 0, .22), "Radio an" if radio.enabled else "Radio aus", active=radio.enabled)
        for i, name in enumerate(fm.STATIONS):
            button(f"fm_station_{i}", cell(i/3, 1, 1/3), name, active=radio.station == name)
        area = cell(0, 2, .5, 3)
        size = min(area.h, area.w//2)
        key = radio.current
        artwork = cover(key, size) if key in score.SCORES else cover(fm.STATIONS[radio.station][0], size)
        surface.blit(artwork, (area.x, area.y))
        left = area.x + size + pad
        width = area.right - left
        tint = score.SCORES[key].tint if key in score.SCORES else ui.CYAN
        ui.text(surface, radio.title, ui.fit_font(radio.title, 16, width), ui.WHITE,
                (left, area.y+pad))
        levels = radio.levels if radio.enabled and not SFX.muted and radio.volume else ()
        if not self.prefs.get("reduce_motion"):
            for i, value in enumerate(levels):
                x = left + i*width//24
                height = round(value*area.h*.65)
                pygame.draw.rect(surface, tint, (x, area.bottom-height, max(1, width//24-2), height))
        tracks = fm.STATIONS[radio.station]
        if radio.imports:
            imports = tuple(k for k in radio.playlist if k in radio.imports)
            if imports:
                next_index = (imports.index(key)+1) % len(imports) if key in imports else 0
                tracks = (tracks[0], imports[next_index])
        for i, track in enumerate(tracks):
            unlocked = track in radio.playlist
            title = (radio.imports[track]["title"] if track in radio.imports else
                     score.SCORES[track].title if unlocked else "Gesperrt")
            sub = "Aktiv" if track == key else "Abspielen" if unlocked else fm.requirements(track)
            button("fm_track_"+track, cell(.5, 2+i, .5), title, sub, active=track == key, enabled=unlocked)
        button("fm_dynamic", cell(0, 8, .5), "Kampfmusik", "Dynamisch" if radio.dynamic else "Konstant",
               active=radio.dynamic)
        button("fm_host", cell(.5, 8, .5), "Moderation", "An" if radio.host else "Aus", active=radio.host)
        status = "Audio nicht verfügbar" if radio.error else "Stumm" if SFX.muted else radio.station
        if radio.caption and not SFX.muted:
            font = ui.F(11, False)
            lines = ui.wrap_text(radio.caption, font, w//2-pad*2)
            for i, text in enumerate(lines[:2]):
                ui.text(surface, text, font, ui.ICE, (w//2+pad, line*4+4+i*font.get_linesize()))
        else:
            ui.text(surface, status, ui.fit_font(status, 12, w//2-pad*2), ui.ICE,
                    (w*3//4, line*9//2), "center")
        for i, (field, text, value) in enumerate((
                ("music", "Musik", radio.volume), ("volume", "Effekte", SFX.volume),
                ("voice", "Moderation", radio.voice_volume))):
            y = 5+i
            button(f"fm_level_{field}_down", cell(.16, y, .14), "−", enabled=value > 0)
            button(f"fm_level_{field}_up", cell(.7, y, .14), "+", enabled=value < 100)
            title = f"{text} · {value} %"
            ui.text(surface, title, ui.fit_font(title, 14, w*.36), ui.WHITE, (w//2, line*y+line//3), "center")
            bar = pygame.Rect(w*31//100, line*y+line*2//3, w*38//100, max(3, ui.u(5)))
            pygame.draw.rect(surface, ui.DIM, bar)
            bar.width = bar.width*value//100
            pygame.draw.rect(surface, ui.HOT_PINK, bar)
