"""Optional beta overlay and bounded diagnostic log. No gameplay input or saves."""
import ctypes
import logging
from logging.handlers import RotatingFileHandler
import os
from pathlib import Path
import time
from collections import deque


def resident_mib():
    if os.name == "nt":
        from ctypes import wintypes

        class Counters(ctypes.Structure):
            _fields_ = [("size", wintypes.DWORD), ("faults", wintypes.DWORD)] + [
                (key, ctypes.c_size_t) for key in ("peak", "current", "peak_pool", "pool",
                                                    "peak_nonpaged", "nonpaged", "page", "peak_page")]
        counters = Counters()
        counters.size = ctypes.sizeof(counters)
        process = ctypes.windll.kernel32.GetCurrentProcess
        process.restype = wintypes.HANDLE
        get_memory = ctypes.windll.psapi.GetProcessMemoryInfo
        get_memory.argtypes = (wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD)
        if get_memory(process(), ctypes.byref(counters), counters.size):
            return counters.current / 1048576
    else:
        try:
            with open("/proc/self/status", encoding="ascii", errors="replace") as stream:
                for line in stream:
                    if line.startswith("VmRSS:"):
                        return int(line.split()[1]) / 1024
        except (OSError, ValueError):
            pass
    return None


def configure_log(directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("corridor_slayer.beta")
    logger.setLevel(logging.INFO)
    handler = RotatingFileHandler(directory / "beta.log", maxBytes=1024**2, backupCount=2,
                                  encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    logging.getLogger("corridor_slayer").addHandler(handler)
    logger.propagate = False
    return logger


_timings = {name: deque(maxlen=300) for name in
            ("update", "render", "present", "animation", "audio", "image")}
_started = time.perf_counter()


def record(name, start):
    _timings[name].append((time.perf_counter() - start) * 1000)


def timed_audio(render, *args):
    start = time.perf_counter()
    try:
        return render(*args)
    finally:
        record("audio", start)


class Diagnostics:
    def __init__(self):
        self.enabled = os.getenv("CS_DIAGNOSTICS") == "1"
        self.samples = deque(maxlen=180)
        self.last = self.updated = self.logged = 0.
        self.image = self.font = None
        self.reported = self.previous_frame = 0.
        self.frame_times = deque(maxlen=512)
        self.peak_counts = [0, 0, 0]
        self.gc_count = None
        self.cpu_start = time.process_time()

    def frame(self, state, started, updated, combat=None):
        now = time.perf_counter()
        if not self.reported:
            import pygame
            logging.getLogger("corridor_slayer.beta").info(
                "first_frame python_ms=%.1f android_bootstrap_ms=%s logical=%s window=%s driver=%s",
                (now - _started) * 1000, os.environ.get("CS_ANDROID_UNPACK_MS", "n/a"),
                pygame.display.get_surface().get_size(), pygame.display.get_window_size(),
                pygame.display.get_driver())
            self.reported = now
            self.cpu_start = time.process_time()
        if self.previous_frame:
            self.frame_times.append((now - self.previous_frame) * 1000)
        self.previous_frame = now
        if combat is not None:
            for index, name in enumerate(("enemies", "projectiles", "particles")):
                self.peak_counts[index] = max(self.peak_counts[index], len(getattr(combat, name, ())))
        _timings["update"].append((updated - started) * 1000)
        _timings["render"].append((now - updated) * 1000 - _timings["present"][-1])
        if now - self.reported < 5 or not self.frame_times:
            return
        cpu = time.process_time()
        usage = 100 * (cpu - self.cpu_start) / (now - self.reported)
        self.cpu_start = cpu
        self.reported = now
        samples = sorted(self.frame_times)
        self.frame_times.clear()
        import gc
        import math
        collections = sum(row["collections"] for row in gc.get_stats())
        gc_delta = collections - self.gc_count if self.gc_count is not None else 0
        self.gc_count = collections
        count = len(samples)
        tail = samples[-math.ceil(count / 100):]
        fields = [f"gc={gc_delta}", "peak_enemies_projectiles_particles=" +
                  "/".join(str(value) for value in self.peak_counts)]
        self.peak_counts[:] = [0, 0, 0]
        for name, window in _timings.items():
            timings = sorted(window.copy())
            window.clear()
            if timings:
                fields.append(f"{name}_ms={sum(timings)/len(timings):.2f}/{max(timings):.2f} n={len(timings)}")
        logging.getLogger("corridor_slayer.beta").info(
            "state=%s fps=%.1f low1=%.1f frame_p95_ms=%.1f frame_p99_ms=%.1f "
            "max_ms=%.1f cpu_core_pct=%.1f rss_mib=%s mean/max %s",
            state, 1000 * count / sum(samples), 1000 * len(tail) / sum(tail),
            samples[math.ceil(.95 * count)-1], samples[math.ceil(.99 * count)-1],
            samples[-1], usage, resident_mib(), " ".join(fields))

    def toggle(self):
        self.enabled = not self.enabled
        self.samples.clear()
        self.last = self.updated = self.logged = 0.
        self.image = None

    def draw(self, surface, state):
        import pygame
        now = time.perf_counter()
        if self.last and now - self.last < 1:
            self.samples.append((now - self.last) * 1000)
        self.last = now
        if self.samples and now - self.updated >= .5:
            self.updated = now
            mean = sum(self.samples) / len(self.samples)
            p95 = sorted(self.samples)[int(.95 * (len(self.samples) - 1))]
            rss = resident_mib()
            memory = f"{rss:.0f} MiB" if rss is not None else "n/a"
            text = f"{1000/mean:.1f} FPS  {mean:.1f} ms  P95 {p95:.1f}  RAM {memory}"
            if self.font is None:
                self.font = pygame.font.Font(None, 17)
            self.image = self.font.render(text, True, (210, 255, 246), (9, 6, 16))
            if now - self.logged >= 5:
                logging.getLogger("corridor_slayer.beta").info("%s %s", state, text)
                self.logged = now
        if self.image is not None:
            surface.blit(self.image, self.image.get_rect(midtop=(surface.get_width()//2, 2)))
