"""One continuous music transport for the entire game session."""
import os
import logging
from concurrent.futures import ThreadPoolExecutor
import wave

import numpy as np
import pygame

import corridor_score as score
import radio_voice


STATIONS = {
    "Neon City": ("neon", "relay"),
    "Dark Circuit": ("eclipse", "rift"),
    "Deep Orbit": ("orbit", "drift"),
}


UNLOCKS = {"relay": (1, 5), "drift": (1, 15), "rift": (15, 15)}


def requirements(key):
    if key in UNLOCKS:
        sector, stage = UNLOCKS[key]
        return f"Sektor {sector} · Mission {stage} abschließen"
    return ""


class Radio:
    def __init__(self, prefs=None):
        prefs = prefs or {}
        self.enabled = bool(prefs.get("radio", True))
        self.volume = self.level(prefs.get("music_volume"), 65)
        self.voice_volume = self.level(prefs.get("voice_volume"), 75)
        self.levels = ()
        self.dynamic = bool(prefs.get("dynamic_music", False))
        self.host = bool(prefs.get("radio_host", False))
        self.voice = None
        self.caption = ""
        self.pending_call = True
        self.fighting = False
        self.mix = self.target = 0.
        self._meter = {}
        self._worker = None
        self._pending = None
        self._voice_pending = None
        station = prefs.get("station")
        self.station = station if station in STATIONS else next(iter(STATIONS))
        self.current = STATIONS[self.station][0]
        self.unlocked = set(score.SCORES) - set(UNLOCKS)
        self.beat = 0
        self.channel = None
        self.format = None
        self.paused = False
        self.error = ""
        self.blocks = 0
        self.rate = 44100
        self.imports = {}
        try:
            self.imports = score.imported()
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            logging.warning("CORRIDOR FM · Import übersprungen: %s", exc)

    @staticmethod
    def level(value, default):
        return min(100, max(0, value)) if type(value) is int else default

    @property
    def title(self):
        if self.current in self.imports:
            return self.imports[self.current]["title"]
        return score.SCORES[self.current].title

    def close(self):
        if self.channel is not None and pygame.mixer.get_init():
            self.channel.set_volume(0)
            self.channel.stop()
        if self.voice is not None and pygame.mixer.get_init():
            self.voice.stop()
        if self._worker:
            self._worker.shutdown(wait=False, cancel_futures=True)
            self._worker = None
        self._pending = self._voice_pending = None
        self.voice = None
        self.caption = ""
        self.pending_call = True
        self.channel = None
        self.format = None
        self.paused = False
        self._meter.clear()
        self.mix = 0.
        self.levels = ()

    def _open(self):
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        self.format = pygame.mixer.get_init()
        self.rate, fmt, channels = self.format
        if fmt != -16 or channels not in (1, 2):
            raise ValueError("PCM16 erforderlich")
        self._worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="corridor-fm")
        pygame.mixer.set_reserved(2)
        self.voice = pygame.mixer.Channel(1)
        self.channel = pygame.mixer.Channel(0)
        self.channel.set_volume(self.volume / 100)
        self._started = False

    def scene(self, combat=False, boss=False):
        self.fighting = combat
        self.target = (1. if boss else .5 if combat else 0.) if self.dynamic else 0.

    def _block_request(self):
        if self.current in self.imports:
            entry = self.imports[self.current]
            return score.read_beat, (entry, self.beat, self.rate), entry["bars"]
        track = score.SCORES[self.current]
        return score.render, (track, self.beat, self.rate, self.mix, self.target), track.bars

    def _commit_block(self, bars):
        self.mix = self.target
        self.beat += 1
        if self.beat >= bars * 4:
            self.advance()

    def next_block(self):
        """Offline rendering for tools. Live playback schedules the same request."""
        render, args, bars = self._block_request()
        samples = render(*args)
        self._commit_block(bars)
        return samples

    def bind_profile(self, modules):
        completed = set(modules.completed_stages)
        sectors = set(modules.completed_campaigns)
        self.unlocked = {key for key in score.SCORES if key not in UNLOCKS or
                         UNLOCKS[key] in completed or UNLOCKS[key][0] in sectors or modules.ng_plus > 0}
        if self.current not in self.playlist:
            self.close()
            self.current = self.playlist[0]
            self.beat = 0

    @property
    def playlist(self):
        available = tuple(k for k in STATIONS[self.station] if k in self.unlocked)
        return available + tuple(key for key, entry in self.imports.items()
                                 if entry.get("station") == self.station)

    def select(self, station):
        if station not in STATIONS:
            raise ValueError("Unbekannter Sender")
        if station != self.station:
            self.pending_call = True
            self._discard_pending()
            self.station = station
            self.current = self.playlist[0]
            self.beat = 0

    def play_track(self, key):
        if key in self.playlist:
            self.pending_call = True
            self._discard_pending()
            self.current = key
            self.beat = 0
            self.enabled = True
            self.error = ""

    def advance(self):
        self.pending_call = True
        playlist = self.playlist
        self.current = playlist[(playlist.index(self.current)+1) % len(playlist)]
        self.beat = 0

    def _discard_pending(self):
        for future in (self._pending, self._voice_pending):
            if future:
                future.cancel()
        self._pending = self._voice_pending = None

    def _prefetch(self):
        if self._pending is None:
            render, args, self._bars = self._block_request()
            if os.environ.get("CS_ANDROID_APK"):
                from beta_diagnostics import timed_audio
                self._pending = self._worker.submit(timed_audio, render, *args)
            else:
                self._pending = self._worker.submit(render, *args)
            self._scheduled_mix = self.target

    def _pump(self):
        self._prefetch()
        busy = self._started and self.channel.get_busy()
        if busy and self.channel.get_queue() is not None:
            return
        if not self._pending.done():
            return
        samples = self._pending.result()
        self._pending = None
        self._commit_block(self._bars)
        self.mix = self._scheduled_mix
        self.blocks += 1
        sound = self._pcm(samples)
        self._meter[sound] = tuple(float(np.max(abs(chunk))) for chunk in np.array_split(samples, 24))
        if busy:
            self.channel.queue(sound)
        else:
            self.channel.play(sound)
            self._started = True
        self._prefetch()

    def _moderate(self):
        if not self.host or self.fighting or not self.voice_volume:
            if self.voice.get_busy():
                self.voice.stop()
            self.caption = ""
            if self._voice_pending:
                self._voice_pending.cancel()
                self._voice_pending = None
            return
        self.voice.set_volume(self.voice_volume / 100)
        if self.pending_call:
            key = "rift" if self.current == "rift" else self.station
            title, _, story = radio_voice.CALLS[key]
            self.caption = f"{title} · {story}"
            self._voice_pending = self._worker.submit(radio_voice.call, key, self.rate)
            self.pending_call = False
        if self._voice_pending and self._voice_pending.done():
            self.voice.play(self._pcm(self._voice_pending.result()))
            self._voice_pending = None

    def _pcm(self, samples):
        pcm = (np.clip(samples, -1, 1) * 32767).astype(np.int16)
        if self.format[2] == 2:
            pcm = np.repeat(pcm[:, None], 2, axis=1)
        return pygame.sndarray.make_sound(pcm)

    def update(self, muted=False):
        if not self.enabled or self.error:
            if self.channel is not None:
                self.close()
            return
        if muted:
            if self.channel is not None and pygame.mixer.get_init() and not self.paused:
                self.channel.pause()
                self.voice.pause()
                self.paused = True
            return
        try:
            opening = self.format != pygame.mixer.get_init() or self.channel is None
            if opening:
                self.close()
                self._open()
                self.channel.stop()
                self._prefetch()
            if self.paused:
                self.voice.unpause()
                self.channel.unpause()
                self.paused = False
            self._moderate()
            duck = .45 if self.voice.get_busy() else 1.
            self.channel.set_volume(self.volume * duck / 100)
            self._pump()
            current = self.channel.get_sound()
            queued = self.channel.get_queue()
            self.levels = self._meter.get(current, ())
            self._meter = {s: self._meter[s] for s in (current, queued) if s in self._meter}
        except (OSError, ValueError, pygame.error, wave.Error, EOFError) as exc:
            self.close()
            self.error = str(exc)
            logging.warning("CORRIDOR FM · %s", exc)
