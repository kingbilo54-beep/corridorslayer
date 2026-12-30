"""Original robotic station calls. No recorded speech or external voice model."""
from functools import lru_cache

import numpy as np


# Brief spoken calls and their associated dispatches. Each vowel has a pair
# of formants. The consonants use voiced pulses or shaped noise.
CALLS = {
    "Neon City": ("Neon City", "n e o n _ s i t i",
                  "Erde · Die Flotte hält die erste Verteidigungslinie."),
    "Dark Circuit": ("Alarm", "a l a r m",
                     "Karthax · Im Trümmerring sammelt sich die Invasionsflotte."),
    "Deep Orbit": ("Orbit", "o r b i t",
                   "Nyx · Ein besetzter Militärkomplex liegt im Schatten des Mondes."),
    "rift": ("Der Riss", "d e r _ r i s",
             "Thronmond · Hinter dem Astralkentaur öffnet sich die Bruchgalaxie."),
}
FORMANTS = {"a": (780, 1250), "e": (470, 2110), "i": (310, 2380), "o": (480, 850),
            "r": (420, 1350), "n": (280, 1650), "m": (250, 980), "l": (380, 1250),
            "d": (320, 1750), "b": (260, 850)}


@lru_cache(maxsize=2)
def call(key, rate):
    phones = CALLS[key][1].split()
    output = []
    rng = np.random.default_rng(128)
    for index, phone in enumerate(phones):
        duration = .18 if phone in "aeio" else .09
        t = np.arange(round(rate*duration), dtype=np.float32)/rate
        if phone == "_":
            signal = np.zeros_like(t)
        elif phone in ("s", "t"):
            noise = rng.standard_normal(len(t), dtype=np.float32)
            signal = .18*np.diff(noise, prepend=0.)
            if phone == "t":
                signal *= np.exp(-t*48)
        else:
            f1, f2 = FORMANTS[phone]
            pitch = 122 + 24*np.sin(np.pi*index/len(phones))
            signal = np.zeros_like(t)
            for harmonic in range(1, 25):
                hz = pitch*harmonic
                strength = np.exp(-((hz-f1)/145)**2) + .55*np.exp(-((hz-f2)/230)**2)
                signal += strength*np.sin(2*np.pi*hz*t)
            signal *= .18 if phone in "aeio" else .11
        envelope = np.minimum(1, np.minimum(t*110, (duration-t)*95))
        output.append(np.tanh(signal*envelope))
    return np.concatenate(output)
