#!/usr/bin/env python3
"""Generateur d'effets sonores 'retro' pour jeux (facon sfxr), 100 % gratuit.

Seul numpy est requis (ecriture WAV via la librairie standard).
    pip install numpy

Exemples :
    python sfx_gen.py --preset saut --out sons/saut.wav
    python sfx_gen.py --preset piece --seed 3 --out sons/piece.wav
    python sfx_gen.py --all --out-dir sons/        # genere tous les presets
    python sfx_gen.py --preset explosion --variants 5 --out-dir sons/explosions/

Presets : saut, piece, laser, explosion, degat, powerup, clic, pas
Sortie : WAV mono 16 bits 44,1 kHz, normalise a -1 dBFS, fondu de fin (pas de 'clic').
Convertir en OGG pour le jeu :  ffmpeg -i saut.wav -c:a libvorbis -q:a 5 saut.ogg
"""
import argparse
import os
import wave

import numpy as np

SR = 44100


def osc(kind, freq, t, rng):
    phase = np.cumsum(freq) / SR
    if kind == "sine":
        return np.sin(2 * np.pi * phase)
    if kind == "square":
        return np.sign(np.sin(2 * np.pi * phase))
    if kind == "saw":
        return 2 * (phase % 1.0) - 1
    if kind == "noise":
        # bruit 'echantillonne-bloque' dont la hauteur suit freq
        step = np.maximum(1, (SR / np.maximum(freq, 1)).astype(int))
        out = np.empty_like(t)
        i, val = 0, 0.0
        while i < len(t):
            val = rng.uniform(-1, 1)
            j = min(len(t), i + step[i])
            out[i:j] = val
            i = j
        return out
    raise ValueError(kind)


def envelope(n, attack, decay_power):
    env = np.ones(n)
    a = max(1, int(attack * SR))
    env[:a] = np.linspace(0, 1, a)
    tail = np.linspace(1, 0, n - a) ** decay_power
    env[a:] = tail
    return env


def synth(preset, rng):
    j = lambda x, pct=0.12: x * (1 + rng.uniform(-pct, pct))  # variation aleatoire
    if preset == "saut":
        d = j(0.28); t = np.arange(int(d * SR)) / SR
        f = j(260) + j(520) * (t / d) ** 0.7
        return osc("square", f, t, rng) * envelope(len(t), 0.005, 1.5) * 0.5
    if preset == "piece":
        d = j(0.35); t = np.arange(int(d * SR)) / SR
        f = np.where(t < 0.07, j(988), j(1319))
        return osc("square", f, t, rng) * envelope(len(t), 0.002, 2.0) * 0.45
    if preset == "laser":
        d = j(0.25); t = np.arange(int(d * SR)) / SR
        f = j(1800) * np.exp(-t * j(14))
        return osc("saw", f + 80, t, rng) * envelope(len(t), 0.001, 1.2) * 0.5
    if preset == "explosion":
        d = j(0.9); t = np.arange(int(d * SR)) / SR
        f = j(900) * np.exp(-t * 4) + 40
        return osc("noise", f, t, rng) * envelope(len(t), 0.003, 2.5)
    if preset == "degat":
        d = j(0.22); t = np.arange(int(d * SR)) / SR
        f = j(420) * np.exp(-t * 9) + 60
        s = osc("square", f, t, rng) * 0.6 + osc("noise", f * 4, t, rng) * 0.4
        return s * envelope(len(t), 0.001, 1.3) * 0.6
    if preset == "powerup":
        d = j(0.6); t = np.arange(int(d * SR)) / SR
        steps = np.floor(t / (d / 8))
        f = j(330) * (2 ** (steps / 6)) * (1 + 0.02 * np.sin(2 * np.pi * 30 * t))
        return osc("square", f, t, rng) * envelope(len(t), 0.005, 0.8) * 0.4
    if preset == "clic":
        d = 0.05; t = np.arange(int(d * SR)) / SR
        f = np.full_like(t, j(2200))
        return osc("sine", f, t, rng) * envelope(len(t), 0.0005, 3) * 0.6
    if preset == "pas":
        d = j(0.12); t = np.arange(int(d * SR)) / SR
        f = np.full_like(t, j(1400))
        return osc("noise", f, t, rng) * envelope(len(t), 0.002, 4) * 0.5
    raise ValueError(preset)


PRESETS = ["saut", "piece", "laser", "explosion", "degat", "powerup", "clic", "pas"]


def finalize(x):
    fade = min(len(x), int(0.01 * SR))
    x[-fade:] *= np.linspace(1, 0, fade)
    peak = np.max(np.abs(x)) or 1.0
    return x / peak * (10 ** (-1 / 20))  # -1 dBFS


def write_wav(path, x):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    data = (finalize(x) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(data.tobytes())
    print(f"OK {path}  ({len(data) / SR:.2f} s)")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--preset", choices=PRESETS)
    p.add_argument("--all", action="store_true")
    p.add_argument("--variants", type=int, default=1)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--out", default="sfx.wav")
    p.add_argument("--out-dir", default=None)
    a = p.parse_args()
    presets = PRESETS if a.all else [a.preset or "saut"]
    for pr in presets:
        for v in range(a.variants):
            rng = np.random.default_rng(a.seed + v)
            if a.out_dir or a.all or a.variants > 1:
                name = f"{pr}.wav" if a.variants == 1 else f"{pr}_{v + 1:02d}.wav"
                path = os.path.join(a.out_dir or ".", name)
            else:
                path = a.out
            write_wav(path, synth(pr, rng))


if __name__ == "__main__":
    main()
