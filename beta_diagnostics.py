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


class Diagnostics:
    def __init__(self):
        self.enabled = os.getenv("CS_DIAGNOSTICS") == "1"
        self.samples = deque(maxlen=180)
        self.last = self.updated = self.logged = 0.
        self.image = self.font = None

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
