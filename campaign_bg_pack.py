"""Portable indexed, independently decodable campaign background frames."""
from dataclasses import dataclass
import struct

MAGIC = b"CSBGv001"
HEADER = struct.Struct("<8sHHIQQ32s")
ENTRY = struct.Struct("<QII")
PACK_WIDTH = 1280


@dataclass(frozen=True)
class FrameInfo:
    offset: int
    length: int
    duration_ms: int


@dataclass(frozen=True)
class PackInfo:
    size: tuple
    source_size: int
    source_mtime_ns: int
    source_sha256: str
    frames: tuple
    ends_ms: tuple


def read_index(stream):
    header = stream.read(HEADER.size)
    if len(header) != HEADER.size:
        raise ValueError("Incomplete background pack header")
    magic, width, height, count, source_size, mtime_ns, digest = HEADER.unpack(header)
    if magic != MAGIC or not (1 <= width <= 4096 and 1 <= height <= 4096 and 1 <= count <= 10000):
        raise ValueError("Invalid background pack header")
    entries, ends, total = [], [], 0
    for _ in range(count):
        raw = stream.read(ENTRY.size)
        if len(raw) != ENTRY.size:
            raise ValueError("Incomplete background pack index")
        offset, length, duration = ENTRY.unpack(raw)
        if not length or not duration:
            raise ValueError("Invalid background frame")
        entries.append(FrameInfo(offset, length, duration))
        total += duration
        ends.append(total)
    return PackInfo((width, height), source_size, mtime_ns, digest.hex(),
                    tuple(entries), tuple(ends))


def read_frame(stream, info, index):
    frame = info.frames[index]
    stream.seek(frame.offset)
    data = stream.read(frame.length)
    if len(data) != frame.length:
        raise ValueError("Incomplete background frame")
    return data
