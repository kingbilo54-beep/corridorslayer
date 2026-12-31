"""Access large Android assets in the installed APK, leaving ordinary paths intact."""
from functools import lru_cache
from io import BytesIO
import os
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
APK = os.environ.get("CS_ANDROID_APK")
PREFIX = "assets/cs/"


@lru_cache(maxsize=1)
def _archive():
    return ZipFile(APK)


def _key(path):
    if not APK:
        return None
    file = Path(path)
    try:
        name = file.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return None
    archive = _archive()
    if PREFIX + name not in archive.NameToInfo:
        return None
    return PREFIX + name


def source(path):
    name = _key(path)
    if not name:
        return path
    from time import perf_counter
    from beta_diagnostics import record
    start = perf_counter()
    data = _archive().read(name)
    record("image", start)
    return BytesIO(data)


def open_pack(path):
    name = _key(path)
    return _archive().open(name) if name else Path(path).open("rb")


def load_image(path):
    import pygame
    file = source(path)
    if isinstance(file, BytesIO):
        return pygame.image.load(file, Path(path).name)
    return pygame.image.load(str(path))
