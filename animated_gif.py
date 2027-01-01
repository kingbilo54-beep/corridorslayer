"""One-time GIF decoding and duration-aware Pygame playback."""

from __future__ import annotations

from bisect import bisect_right
from pathlib import Path
from threading import Event, Lock, Thread
import zlib

import pygame


class AnimatedGifBackground:
    def __init__(self, frames, durations):
        if not frames or len(frames) != len(durations):
            raise ValueError("GIF needs at least one frame and matching durations")
        self.frames = tuple(frames)
        self.durations = tuple(max(0.01, float(d)) for d in durations)
        total = 0.0
        self.ends = []
        for duration in self.durations:
            total += duration
            self.ends.append(total)
        self.duration = total
        self._scaled_key = None
        self._scaled_surface = None

    @classmethod
    def load(cls, path):
        """Decode all frames once with Pillow, preserving per-frame delays."""
        try:
            from PIL import Image, ImageSequence
        except ImportError as exc:
            raise RuntimeError("Pillow is required for animated GIF playback") from exc

        frames, durations = [], []
        with Image.open(path) as gif:
            for frame in ImageSequence.Iterator(gif):
                rgba = frame.convert("RGBA")
                frames.append(pygame.image.fromstring(
                    rgba.tobytes(), rgba.size, "RGBA").copy())
                durations.append(max(10, int(frame.info.get("duration", 100))) / 1000.0)
        return cls(frames, durations)

    @classmethod
    def load_buffered(cls, path, max_size=(1600, 900), *, target_size=None):
        """Play a large GIF without retaining every frame as a Pygame surface."""
        return BufferedGif(path, max_size, target_size)

    def frame_index(self, elapsed):
        t = float(elapsed) % self.duration
        return min(len(self.frames) - 1, bisect_right(self.ends, t))

    def source(self, index):
        return self.frames[index]

    def surface_at(self, elapsed, target_size):
        """Cover-scale the current frame, caching only the active scaled frame."""
        idx = self.frame_index(elapsed)
        key = (idx, tuple(map(int, target_size)))
        if key != self._scaled_key:
            source = self.source(idx)
            width, height = key[1]
            scale = max(width / source.get_width(), height / source.get_height())
            scaled = pygame.transform.smoothscale(
                source, (max(1, round(source.get_width() * scale)),
                         max(1, round(source.get_height() * scale))))
            x = (scaled.get_width() - width) // 2
            y = (scaled.get_height() - height) // 2
            self._scaled_surface = scaled.subsurface((x, y, width, height)).copy()
            self._scaled_key = key
        return idx, self._scaled_surface


class PackedGif:
    """Play build-time converted loops using bounded background prefetch."""

    def __init__(self, path):
        self.path = Path(path)
        self.worker = self.last = None
        self.last_index = -1

    @property
    def error(self):
        return self.worker and self.worker.error

    def close(self):
        if self.worker:
            self.worker.stop()
        self.worker = self.last = None
        self.last_index = -1

    def frame_index(self, elapsed):
        return self.worker.index_at(elapsed * 1000) if self.worker else 0

    def surface_at(self, elapsed, target_size, *, darken=0):
        from campaign_backgrounds import _Playback
        if not self.worker or self.worker.size != target_size or self.worker.darken != darken:
            self.close()
            self.worker = _Playback(self.path, target_size, elapsed * 1000,
                                    background_first=True, darken=darken)
        index = self.frame_index(elapsed)
        pixels = self.worker.request(index)
        if pixels is not None:
            self.last_index, self.last = index, pixels
        return self.last_index, self.last


class MenuGif(AnimatedGifBackground):
    """Keep the original GIF canvas and only the currently requested RGBA frame."""
    def __init__(self, path):
        from PIL import Image
        self.gif = Image.open(path)
        self.durations = _gif_durations(path)
        self.ends = []
        total = 0.
        for value in self.durations:
            total += value
            self.ends.append(total)
        self.duration = total
        self._scaled_key = self._scaled_surface = None

    def frame_index(self, elapsed):
        return min(len(self.ends)-1, bisect_right(self.ends, float(elapsed) % self.duration))

    def source(self, index):
        self.gif.seek(index)
        frame = self.gif.convert("RGBA")
        return pygame.image.frombytes(frame.tobytes(), frame.size, "RGBA")

    def close(self):
        if getattr(self, "gif", None) is not None:
            self.gif.close()
            self.gif = None
        self._scaled_surface = None

    def __del__(self):
        self.close()


def _gif_durations(path):
    """Read GIF graphic-control delays without decoding image data."""
    data = Path(path).read_bytes()
    if data[:6] not in (b"GIF87a", b"GIF89a") or len(data) < 13:
        raise ValueError("Invalid GIF header")
    pos = 13 + (3 * (2 ** ((data[10] & 7) + 1)) if data[10] & 128 else 0)
    delay, durations = 0.1, []

    def skip_blocks(index):
        while index < len(data):
            length = data[index]
            index += 1
            if not length:
                return index
            index += length
        raise ValueError("Truncated GIF")

    while pos < len(data):
        marker = data[pos]
        pos += 1
        if marker == 0x3B:
            break
        if marker == 0x21:
            if pos >= len(data):
                raise ValueError("Truncated GIF extension")
            kind = data[pos]
            pos += 1
            if kind == 0xF9 and pos + 5 < len(data) and data[pos] == 4:
                delay = max(0.01, int.from_bytes(data[pos+2:pos+4], "little") / 100)
            pos = skip_blocks(pos)
        elif marker == 0x2C:
            if pos + 9 > len(data):
                raise ValueError("Truncated GIF image")
            flags = data[pos+8]
            pos += 9 + (3 * (2 ** ((flags & 7) + 1)) if flags & 128 else 0)
            pos = skip_blocks(pos + 1)
            durations.append(delay)
            delay = 0.1
        else:
            raise ValueError("Invalid GIF block")
    if not durations:
        raise ValueError("GIF has no frames")
    return tuple(durations)


class BufferedGif:
    """Decode in the background, storing lossless RGB deltas and periodic keys.

    Playback uses the original delays. Until decoding catches up, the latest
    available frame is displayed. Only the current view needs a buffer.
    """

    KEY_INTERVAL = 20

    def __init__(self, path, max_size, target_size=None):
        self.path = Path(path)
        self.durations = _gif_durations(self.path)
        self.ends = []
        total = 0.0
        for duration in self.durations:
            total += duration
            self.ends.append(total)
        self.duration = total
        self.max_size = max_size
        self.target_size = target_size
        self._frames = []
        self._lock, self._stop = Lock(), Event()
        self._pixels = self._image_index = None
        self._scaled_key = self._scaled_surface = None
        self.error = None
        self._thread = Thread(target=self._decode, daemon=True, name="nexus-gif")
        self._thread.start()

    def _decode(self):
        try:
            from PIL import Image, ImageChops
            with Image.open(self.path) as gif:
                previous = None
                for index in range(len(self.durations)):
                    if self._stop.is_set():
                        break
                    gif.seek(index)
                    frame = gif.convert("RGB")
                    if self.target_size:
                        size = self.target_size
                    else:
                        scale = min(1.0, self.max_size[0]/frame.width,
                                    self.max_size[1]/frame.height)
                        size = (round(frame.width*scale), round(frame.height*scale))
                    if frame.size != size:
                        frame = frame.resize(size, Image.Resampling.BILINEAR)
                    key = index % self.KEY_INTERVAL == 0
                    delta = frame if key else ImageChops.subtract_modulo(frame, previous)
                    packed = (key, frame.size, zlib.compress(delta.tobytes(), 1))
                    with self._lock:
                        self._frames.append(packed)
                    previous = frame
        except Exception as exc:
            self.error = exc

    def close(self):
        self._stop.set()

    def surface_at(self, elapsed, target_size):
        import numpy as np
        requested = min(len(self.ends)-1, bisect_right(self.ends, float(elapsed) % self.duration))
        with self._lock:
            index = min(requested, len(self._frames)-1)
            if index < 0:
                return -1, None
            start = (index // self.KEY_INTERVAL) * self.KEY_INTERVAL
            if self._image_index is not None and start <= self._image_index <= index:
                start = self._image_index + 1
            frames = self._frames[start:index+1]
        for offset, (key, size, packed) in enumerate(frames):
            data = np.frombuffer(zlib.decompress(packed), dtype=np.uint8)
            if key:
                self._pixels = data.copy()
            else:
                np.add(self._pixels, data, out=self._pixels)
            self._image_index = start + offset
        key = (index, tuple(map(int, target_size)))
        if key != self._scaled_key:
            # The decoder can scale to the viewport in advance. Share the
            # reconstructed pixel buffer with Pygame to avoid per-frame copies.
            size = self._frames[index][1]
            source = pygame.image.frombuffer(self._pixels, size, "RGB")
            self._scaled_surface = (source if size == key[1] else
                                    pygame.transform.smoothscale(source, key[1]))
            self._scaled_key = key
        return index, self._scaled_surface
