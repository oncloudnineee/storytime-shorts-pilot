"""Synthesize a few simple sound effects (no downloads, no licences to worry about).

Usage: python -I make_sfx.py <out dir>  -> whoosh.wav, pop.wav, ding.wav, thud.wav
"""
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 44100
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(7)


def env(n, attack, release):
    e = np.ones(n)
    a, r = int(attack * SR), int(release * SR)
    e[:a] = np.linspace(0, 1, a) ** 2
    e[-r:] = np.linspace(1, 0, r) ** 2
    return e


def save(name, x, gain=0.8):
    x = x / (np.abs(x).max() + 1e-9) * gain
    sf.write(out / name, x.astype(np.float32), SR)


# whoosh: noise through a sweeping one-pole low-pass, swelling then fading
n = int(0.45 * SR)
noise = rng.standard_normal(n)
cut = np.linspace(0.02, 0.35, n) ** 1.5
y = np.zeros(n)
for i in range(1, n):
    y[i] = y[i - 1] + cut[i] * (noise[i] - y[i - 1])
y -= np.convolve(y, np.ones(64) / 64, mode="same")  # take out rumble
save("whoosh.wav", y * env(n, 0.25, 0.2), 0.5)

# pop: short pitched blip for graphics appearing
n = int(0.09 * SR)
t = np.arange(n) / SR
f = 900 * np.exp(-t * 25) + 300
save("pop.wav", np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 45), 0.5)

# ding: bell-ish partials for the name-tag reveal
n = int(1.2 * SR)
t = np.arange(n) / SR
bell = sum(a * np.sin(2 * np.pi * fr * t) * np.exp(-t * d) for fr, a, d in ((1320, 1, 3.5), (2640, 0.5, 5), (3960, 0.25, 7), (1980, 0.3, 4)))
save("ding.wav", bell * env(n, 0.002, 0.3), 0.55)

# thud: low hit for the reaction shot
n = int(0.35 * SR)
t = np.arange(n) / SR
f = 120 * np.exp(-t * 8) + 45
thud = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12) + 0.15 * rng.standard_normal(n) * np.exp(-t * 60)
save("thud.wav", thud, 0.7)
print("sfx written to", out)
