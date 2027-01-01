"""Bounded, asynchronous playback of indexed campaign background packs."""
from bisect import bisect_right
from collections import OrderedDict
from io import BytesIO
import logging
import math
from pathlib import Path
import threading
import time

import pygame
import mobile_assets

from campaign_bg_pack import read_frame, read_index

FRAME_CACHE_BYTES = 32 * 1024 * 1024
MAX_CACHED_FRAMES = 8


def _fit_surface(image, size):
    """Cover the viewport while preserving the original image proportions."""
    if image.get_size() == size:
        return image
    width, height = image.get_size()
    scale = max(size[0] / width, size[1] / height)
    scaled = (max(size[0], math.ceil(width * scale)),
              max(size[1], math.ceil(height * scale)))
    image = pygame.transform.smoothscale(image, scaled)
    x, y = (scaled[0] - size[0]) // 2, (scaled[1] - size[1]) // 2
    return image.subsurface((x, y, *size)).copy()


def _decode(stream, info, index, size, darken=0):
    data = read_frame(stream, info, index)
    if mobile_assets.APK:
        from PIL import Image, ImageOps
        with Image.open(BytesIO(data)) as frame:
            image = frame if frame.size == size else ImageOps.fit(
                frame, size, method=Image.Resampling.BILINEAR)
            pixels = image.tobytes()
            if darken:
                # Match SDL's black SRCALPHA overlay, outside the render thread.
                table = bytes((value * (256 - darken)) >> 8 for value in range(256))
                pixels = pixels.translate(table)
            # Match the 32-bit display once, instead of converting every blit.
            return pygame.image.frombuffer(pixels, image.size, "RGB").convert(32)
    image = pygame.image.load(BytesIO(data), "frame.jpg")
    return _fit_surface(image, size)


def _surface_bytes(surface):
    return surface.get_pitch() * surface.get_height()


class _Playback:
    def __init__(self, path, size, elapsed_ms, *, background_first=False, darken=0):
        self.path = Path(path)
        self.darken = darken
        self.size = size
        self.condition = threading.Condition()
        self.cache = OrderedDict()
        self.limit = max(1, min(MAX_CACHED_FRAMES, FRAME_CACHE_BYTES // (size[0] * size[1] * 4)))
        self.stopped = False
        self.error = None
        self.decoded = 0
        self.peak_bytes = 0
        with mobile_assets.open_pack(self.path) as stream:
            self.info = read_index(stream)
            self.wanted = self.index_at(elapsed_ms)
            if not background_first:
                self.cache[self.wanted] = _decode(stream, self.info, self.wanted, size)
                self.decoded = 1
                self.peak_bytes = _surface_bytes(self.cache[self.wanted])
        self.worker = threading.Thread(target=self._prefetch, name="campaign-background", daemon=True)
        self.worker.start()

    def index_at(self, elapsed_ms):
        t = int(max(0, elapsed_ms)) % self.info.ends_ms[-1]
        return min(len(self.info.frames) - 1, bisect_right(self.info.ends_ms, t))

    def _prefetch(self):
        try:
            with mobile_assets.open_pack(self.path) as stream:
                while True:
                    with self.condition:
                        if self.stopped:
                            return
                        count = len(self.info.frames)
                        window = [(self.wanted + n) % count for n in range(min(count, self.limit))]
                        index = next((i for i in window if i not in self.cache), None)
                        if index is None:
                            self.condition.wait()
                            continue
                    start = time.perf_counter()
                    if self.darken:
                        pixels = _decode(stream, self.info, index, self.size, self.darken)
                    else:
                        pixels = _decode(stream, self.info, index, self.size)
                    if mobile_assets.APK:
                        from beta_diagnostics import record
                        record("animation", start)
                    with self.condition:
                        if self.stopped:
                            return
                        window = [(self.wanted + n) % count for n in range(min(count, self.limit))]
                        if index not in window:
                            continue
                        self.decoded += 1
                        self.cache[index] = pixels
                        self.cache.move_to_end(index)
                        while len(self.cache) > self.limit:
                            victim = next((i for i in self.cache if i not in window), next(iter(self.cache)))
                            del self.cache[victim]
                        self.peak_bytes = max(self.peak_bytes, sum(map(_surface_bytes, self.cache.values())))
                        self.condition.notify_all()
        except (OSError, ValueError, pygame.error) as exc:
            with self.condition:
                self.error = exc
                self.condition.notify_all()

    def request(self, index):
        with self.condition:
            self.wanted = index
            pixels = self.cache.get(index)
            self.condition.notify()
            return pixels

    def stop(self, wait=False):
        with self.condition:
            self.stopped = True
            self.cache.clear()
            self.condition.notify_all()
        if wait:
            self.worker.join(timeout=1.0)


class CampaignBackgroundRenderer:
    """One active pack and a bounded decoded look-ahead window."""
    def __init__(self):
        self.playback = None
        self.path = None
        self.size = None
        self.started = 0.0
        self.last_index = None
        self.last_pixels = None
        self.last_surface = None
        self.fallback_key = None
        self.fallback_surface = None
        self.failed = set()
        self.held_frames = 0
        self.last_open_ms = 0.0

    def __del__(self):
        # A discarded game instance must not leave its prefetch thread running.
        playback = getattr(self, "playback", None)
        if playback is not None:
            playback.stop()

    def _stop(self, wait=False):
        if self.playback:
            self.playback.stop(wait)
        self.playback = None
        self.last_index = self.last_pixels = self.last_surface = None

    def close(self):
        self._stop(wait=True)
        self.path = self.size = self.fallback_key = self.fallback_surface = None

    def surface(self, pack_path, fallback_path, elapsed, size, source_path=None):
        size = tuple(max(1, int(n)) for n in size)
        path = str(pack_path)
        changed = path != self.path
        if changed or size != self.size:
            self._stop()
            if changed:
                self.started = float(elapsed)
            self.path, self.size = path, size
            self.fallback_key = self.fallback_surface = None
            if path not in self.failed:
                start = time.perf_counter()
                try:
                    self.playback = _Playback(path, size, (float(elapsed) - self.started) * 1000,
                                              background_first=bool(mobile_assets.APK))
                    if source_path and Path(source_path).is_file():
                        if Path(source_path).stat().st_size != self.playback.info.source_size:
                            raise ValueError("Source GIF changed; rebuild background pack")
                except (OSError, ValueError, pygame.error) as exc:
                    self._stop()
                    self.failed.add(path)
                    logging.warning("Campaign background pack unavailable %s: %s", path, exc)
                self.last_open_ms = (time.perf_counter() - start) * 1000
        if self.playback:
            index = self.playback.index_at((float(elapsed) - self.started) * 1000)
            pixels = self.playback.request(index)
            if pixels is not None:
                if index != self.last_index or pixels is not self.last_pixels:
                    self.last_pixels = pixels
                    self.last_surface = pixels
                    self.last_index = index
            elif self.last_surface is not None:
                self.held_frames += 1
            if self.playback.error:
                logging.warning("Campaign background decode failed %s: %s", path, self.playback.error)
                self.failed.add(path)
                self._stop()
            elif self.last_surface is not None or mobile_assets.APK:
                # The worker is already preparing the first frame. Avoid loading
                # and resizing a full-resolution fallback on the render thread.
                return self.last_surface
        key = (str(fallback_path), size)
        if key != self.fallback_key:
            self.fallback_key, self.fallback_surface = key, None
            try:
                image = mobile_assets.load_image(fallback_path)
                self.fallback_surface = _fit_surface(image, size)
            except (OSError, ValueError, TypeError, pygame.error):
                pass
        return self.fallback_surface
