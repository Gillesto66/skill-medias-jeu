#!/usr/bin/env python3
"""Generateur de textures procedurales TUILABLES (seamless) pour jeux.

Aucune API, aucun cout : numpy + Pillow uniquement.
    pip install numpy pillow

Exemples :
    python texture_gen.py --type pierre --size 512 --out textures/pierre.png
    python texture_gen.py --type herbe --size 256 --seed 7 --normal --out textures/herbe.png
    python texture_gen.py --type bois --size 512 --palette "#3b2414,#7a4a26,#b07a45" --out bois.png

Types : pierre, herbe, sable, bois, lave, eau, metal, nuage
--normal genere aussi une normal map (<nom>_normal.png) a partir du relief.
Les textures sont tuilables : collees bord a bord, aucune couture visible.
"""
import argparse
import os

import numpy as np
from PIL import Image

PALETTES = {
    "pierre": ["#2b2b2e", "#55555a", "#8a8a8f", "#b9b9bd"],
    "herbe": ["#1f3d14", "#2f5e1c", "#4f8a2b", "#8fbf4a"],
    "sable": ["#9c7a45", "#c9a465", "#e3c98f", "#f3e2b8"],
    "bois": ["#3b2414", "#5e3a1f", "#8a5a31", "#b58050"],
    "lave": ["#1a0500", "#6b0f00", "#e0400a", "#ffd23f"],
    "eau": ["#06243f", "#0d4a73", "#1f7fb3", "#7fd3f0"],
    "metal": ["#3a3f45", "#6b737c", "#a3acb5", "#d9e0e6"],
    "nuage": ["#6d88a8", "#a9bfd6", "#dfe8f2", "#ffffff"],
}


def periodic_noise(size, cell, rng):
    """Value noise periodique : la grille de valeurs 'boucle' donc la texture est tuilable."""
    n = max(1, size // cell)
    grid = rng.random((n, n))
    coords = np.arange(size) / cell
    i0 = np.floor(coords).astype(int) % n
    i1 = (i0 + 1) % n
    t = coords - np.floor(coords)
    t = t * t * (3 - 2 * t)  # smoothstep
    ty, tx = np.meshgrid(t, t, indexing="ij")
    y0, x0 = np.meshgrid(i0, i0, indexing="ij")
    y1, x1 = np.meshgrid(i1, i1, indexing="ij")
    a = grid[y0, x0] * (1 - tx) + grid[y0, x1] * tx
    b = grid[y1, x0] * (1 - tx) + grid[y1, x1] * tx
    return a * (1 - ty) + b * ty


def fbm(size, rng, octaves=5, base_cell=None):
    base_cell = base_cell or max(4, size // 4)
    total = np.zeros((size, size))
    amp, norm, cell = 1.0, 0.0, base_cell
    for _ in range(octaves):
        if cell < 1:
            break
        total += amp * periodic_noise(size, cell, rng)
        norm += amp
        amp *= 0.5
        cell //= 2
    return total / norm


def normalize(a):
    a = a - a.min()
    return a / (a.max() + 1e-9)


def hex_to_rgb(h):
    h = h.strip().lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def colorize(field, palette):
    cols = np.array([hex_to_rgb(c) for c in palette], dtype=float)
    pos = np.linspace(0, 1, len(cols))
    out = np.zeros(field.shape + (3,))
    for ch in range(3):
        out[..., ch] = np.interp(field, pos, cols[:, ch])
    return out.clip(0, 255).astype(np.uint8)


def height_field(kind, size, rng):
    if kind == "bois":
        y = np.arange(size) / size
        warp = fbm(size, rng, 4) * 2.0
        rings = np.sin((np.tile(y[:, None], (1, size)) * 12 + warp) * 2 * np.pi)
        return normalize(rings * 0.6 + fbm(size, rng, 5, size // 16) * 0.4)
    if kind == "lave":
        f = fbm(size, rng, 6)
        return normalize(np.abs(f - 0.5) * -1 + 0.5) ** 3
    if kind == "eau":
        return normalize(np.abs(fbm(size, rng, 5) - 0.5))
    if kind == "metal":
        streak = fbm(size, rng, 3, size // 2)
        fine = periodic_noise(size, 2, rng)
        return normalize(streak * 0.8 + fine * 0.2)
    if kind == "herbe":
        return normalize(fbm(size, rng, 6, size // 8) ** 1.2)
    if kind == "nuage":
        return normalize(fbm(size, rng, 6)) ** 1.5
    return normalize(fbm(size, rng, 6))  # pierre, sable


def normal_map(h, strength=4.0):
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * strength
    nz = np.ones_like(h)
    length = np.sqrt(dx * dx + dy * dy + nz * nz)
    n = np.stack([-dx / length, -dy / length, nz / length], axis=-1)
    return ((n * 0.5 + 0.5) * 255).astype(np.uint8)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--type", default="pierre", choices=sorted(PALETTES))
    p.add_argument("--size", type=int, default=512, help="puissance de 2 conseillee : 64..2048")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--palette", help="couleurs hex separees par des virgules (sombre -> clair)")
    p.add_argument("--normal", action="store_true", help="genere aussi une normal map")
    p.add_argument("--out", default="texture.png")
    a = p.parse_args()

    rng = np.random.default_rng(a.seed)
    h = height_field(a.type, a.size, rng)
    palette = a.palette.split(",") if a.palette else PALETTES[a.type]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    Image.fromarray(colorize(h, palette)).save(a.out)
    print(f"OK texture -> {a.out}")
    if a.normal:
        root, ext = os.path.splitext(a.out)
        Image.fromarray(normal_map(h)).save(f"{root}_normal{ext}")
        print(f"OK normal map -> {root}_normal{ext}")


if __name__ == "__main__":
    main()
