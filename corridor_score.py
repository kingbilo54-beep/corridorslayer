"""Original CORRIDOR FM scores. Synthesize one beat at a time, never an entire song."""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import wave

import numpy as np


@dataclass(frozen=True)
class Track:
    title: str
    bpm: int
    root: int
    chords: tuple
    bass: tuple
    melody: tuple
    tint: tuple
    bars: int = 48

    def frames(self, rate):
        return round(rate * 60 / self.bpm)


SCORES = {
    "neon": Track("Neon Transit", 116, 38, (0, 3, -2, -5), (0, 12, 0, 7, 0, 0, 10, 7),
                  (12, 19, 15, 14, 17, 15, 10, 12), (255, 54, 203)),
    "relay": Track("Relay 09", 122, 40, (0, -5, -2, 3), (0, 0, 7, 12, 0, 10, 7, 0),
                   (19, 15, 12, 14, 22, 19, 17, 15), (90, 225, 255)),
    "eclipse": Track("Eclipse Drive", 128, 36, (0, 5, 3, -2), (0, 7, 12, 0, 7, 0, 3, 10),
                     (12, 15, 22, 19, 24, 19, 17, 10), (255, 141, 63)),
    "orbit": Track("Slow Orbit", 86, 41, (0, -2, -5, 3), (0, 0, 0, 7, 0, 0, 0, 12),
                   (19, 17, 15, 12, 10, 15, 14, 12), (137, 106, 255)),
    "drift": Track("Ion Drift", 94, 43, (0, 3, 5, -2), (0, 0, 7, 0, 0, 12, 7, 0),
                   (15, 19, 22, 24, 19, 17, 10, 14), (87, 255, 178)),
    "rift": Track("Beyond the Rift", 100, 39, (0, -5, 3, -2), (0, 7, 0, 12, 0, 0, 10, 0),
                  (12, 10, 15, 19, 22, 17, 15, 14), (207, 165, 255)),
}


def frequency(note):
    return 440 * 2 ** ((note - 69) / 12)


def render(track, beat, rate, intensity=0., target=0.):
    """Four-bar progression, alternating breaks and layered synth phrases."""
    bar, step = divmod(beat, 4)
    root = track.root + track.chords[bar % 4]
    frames = track.frames(rate)
    t = np.arange(frames, dtype=np.float32) / rate
    duration = frames / rate
    phase = t / duration
    section = bar // 8
    signal = np.zeros(frames, dtype=np.float32)
    for offset in (12, 15, 19, 26):
        hz = frequency(root + offset)
        angle = 2*np.pi*hz*t
        signal += .047 * (np.sin(angle) + .42*np.sin(angle*1.004))
    signal *= np.sqrt(np.maximum(0, np.sin(np.pi*phase)))
    for part in range(2):
        start = part * (frames//2)
        stop = frames//2 if not part else frames
        time = t[:stop-start]
        index = 2*step+part
        bass = frequency(root + track.bass[index])
        angle = 2*np.pi*bass*time
        envelope = np.exp(-time*7)
        if section not in (0, 4) or step == 0:
            signal[start:stop] += .28 * np.tanh(1.7*np.sin(angle)) * envelope
        if section in (1, 2, 3, 5) and (not part or section in (2, 5)):
            melody = frequency(root + track.melody[(index + bar//4) % 8])
            carrier = 2*np.pi*melody*time
            signal[start:stop] += .14 * np.sin(carrier + .65*np.sin(2*carrier)) * np.exp(-time*10)
    if section != 4:
        signal += .34*np.sin(2*np.pi*(48*t + 1.8*(1-np.exp(-43*t)))) * np.exp(-t*14)
        noise = np.random.default_rng(beat+track.root).standard_normal(frames, dtype=np.float32)
        if step % 2:
            signal += .105*noise*np.exp(-t*18)
        signal += .055*noise*np.exp(-np.abs(t-duration/2)*85)
    if intensity or target:
        mix = np.linspace(intensity, target, frames, dtype=np.float32)
        pulse = np.exp(-np.mod(t, duration/4)*24)
        chord = 2*np.pi*frequency(root+7)*t
        drive = np.tanh(2.4*np.sin(chord) + .5*np.sin(chord*2.01))
        signal += mix * (.15*drive*pulse + .08*np.sin(chord/2))
        if max(intensity, target) > .5:
            high = np.clip(2*mix-1, 0, 1)
            signal += high * .16*np.sin(2*np.pi*frequency(root+24)*t + 1.8*np.sin(chord))*pulse
    edge = min(frames//4, max(1, rate//200))
    ramp = np.linspace(0, 1, edge, dtype=np.float32)
    signal[:edge] *= ramp
    signal[-edge:] *= ramp[::-1]
    return np.tanh(signal)


ROOT = Path(__file__).resolve().parent / "audio"


def imported(root=ROOT):
    """Only explicit records with a local rights document and matching checksum."""
    entries = json.loads((root / "catalog.json").read_text(encoding="utf-8"))
    result = {}
    for entry in entries:
        name = entry["id"]
        if (type(entry["bpm"]) is not int or not 60 <= entry["bpm"] <= 180
                or type(entry["bars"]) is not int or not 1 <= entry["bars"] <= 1024
                or not entry["title"].strip()):
            raise ValueError("Ungültige Partitur")
        if name in SCORES or name in result or not name.isidentifier():
            raise ValueError("Ungültige Audio-ID")
        for field in ("file", "rights"):
            value = entry[field]
            if Path(value).name != value or not (root/value).resolve().is_relative_to(root.resolve()):
                raise ValueError("Ungültiger Audiopfad")
        if not entry["author"].strip() or not (root/entry["rights"]).read_text(encoding="utf-8").strip():
            raise ValueError("Rechtenachweis fehlt")
        with (root/entry["file"]).open("rb") as stream:
            if sha256_stream(stream) != entry["sha256"]:
                raise ValueError("Falsche Prüfsumme")
        with wave.open(str(root/entry["file"]), "rb") as audio:
            frames = round(audio.getframerate() * 60 / entry["bpm"])
            if (audio.getsampwidth() != 2 or audio.getnchannels() != 1
                    or audio.getnframes() != frames * entry["bars"] * 4):
                raise ValueError("Format oder Länge ungültig")
        result[name] = entry
    return result


def sha256_stream(stream):
    digest = sha256()
    for block in iter(lambda: stream.read(65536), b""):
        digest.update(block)
    return digest.hexdigest()


def read_beat(entry, beat, rate, root=ROOT):
    with wave.open(str(root/entry["file"]), "rb") as stream:
        if (stream.getframerate(), stream.getsampwidth(), stream.getnchannels()) != (rate, 2, 1):
            raise ValueError("PCM16 mono in Mixerfrequenz erforderlich")
        frames = round(rate * 60 / entry["bpm"])
        stream.setpos(beat * frames)
        block = stream.readframes(frames)
        if len(block) != frames*2:
            raise ValueError("Unvollständiger Takt")
        return np.frombuffer(block, dtype="<i2").astype(np.float32) / 32768
