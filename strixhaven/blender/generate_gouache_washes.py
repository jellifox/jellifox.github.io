"""
Generates ultra-clean, low-frequency gouache / watercolor wash textures
(ZERO repeating brick lines, ZERO roof tile grids, ZERO noisy wallpaper!)
matching the approved Monument Valley x Tiny Glade x Ghibli look-dev studies.
"""

import math
import os
import numpy as np
import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TEX_DIR = os.path.join(SCRIPT_DIR, "textures")
os.makedirs(TEX_DIR, exist_ok=True)


def save_png(arr_rgb, filename):
    h, w, _ = arr_rgb.shape
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(arr_rgb, 0.0, 1.0)
    flat = np.flipud(rgba).ravel()
    img = bpy.data.images.new(filename, width=w, height=h, alpha=False)
    img.pixels.foreach_set(flat)
    out_path = os.path.join(TEX_DIR, filename)
    img.filepath_raw = out_path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    return out_path


def tile_noise(h, w, sx, sy, seed=0):
    rng = np.random.default_rng(seed)
    grid = rng.random((sy, sx)).astype(np.float32)
    ys = np.linspace(0, sy, h, endpoint=False)
    xs = np.linspace(0, sx, w, endpoint=False)
    y0 = np.floor(ys).astype(int) % sy
    x0 = np.floor(xs).astype(int) % sx
    y1 = (y0 + 1) % sy
    x1 = (x0 + 1) % sx
    fy = (ys - np.floor(ys))[:, None]
    fx = (xs - np.floor(xs))[None, :]
    fy = fy * fy * (3.0 - 2.0 * fy)
    fx = fx * fx * (3.0 - 2.0 * fx)
    return ((grid[y0[:, None], x0[None, :]] * (1 - fx) + grid[y0[:, None], x1[None, :]] * fx) * (1 - fy)
            + (grid[y1[:, None], x0[None, :]] * (1 - fx) + grid[y1[:, None], x1[None, :]] * fx) * fy)


def broad_gouache(size, seed=1):
    """Very broad, smooth, low-frequency watercolor pigment cloud — no high-frequency clutter."""
    n1 = tile_noise(size, size, 3, 3, seed=seed)
    n2 = tile_noise(size, size, 6, 6, seed=seed + 13)
    n3 = tile_noise(size, size, 12, 12, seed=seed + 29)
    return n1 * 0.55 + n2 * 0.30 + n3 * 0.15


def make_wash(filename, col_a, col_b, col_accent=None, size=512, seed=1, paper_amt=0.022):
    w1 = broad_gouache(size, seed=seed)
    w2 = broad_gouache(size, seed=seed + 71)
    # Subtle cold-press watercolor paper tooth (very gentle)
    tooth = tile_noise(size, size, 48, 48, seed=seed + 99) - 0.5
    c_a = np.array(col_a, dtype=np.float32)
    c_b = np.array(col_b, dtype=np.float32)
    img = c_a[None, None, :] * (1.0 - w1[:, :, None]) + c_b[None, None, :] * w1[:, :, None]
    if col_accent is not None:
        c_acc = np.array(col_accent, dtype=np.float32)
        amt = np.clip((w2 - 0.45) * 0.7, 0.0, 0.35)[:, :, None]
        img = img * (1.0 - amt) + c_acc[None, None, :] * amt
    img = np.clip(img + tooth[:, :, None] * paper_amt, 0.0, 1.0)
    save_png(img, filename)


def make_granite_wash(size=512):
    """Broad painterly sculpted stone wash for the Dawnbow cliff megaliths (clean, non-noisy!)."""
    w1 = broad_gouache(size, seed=501)
    w2 = broad_gouache(size, seed=523)
    yy = np.linspace(0, 1, size, endpoint=False)[:, None]
    strata = np.sin((yy * 8.0 + w2 * 1.4) * math.pi) * 0.5 + 0.5
    c_cool = np.array([0.52, 0.55, 0.58], dtype=np.float32)
    c_warm = np.array([0.69, 0.68, 0.64], dtype=np.float32)
    c_hi   = np.array([0.78, 0.77, 0.73], dtype=np.float32)
    t = np.clip(w1 * 0.65 + strata * 0.35, 0.0, 1.0)[:, :, None]
    img = c_cool[None, None, :] * (1.0 - t) + c_warm[None, None, :] * t
    hi = np.clip((w2 - 0.58) * 1.4, 0.0, 0.35)[:, :, None]
    img = img * (1.0 - hi) + c_hi[None, None, :] * hi
    save_png(img, "wash_granite_stone.png")


def make_cafe_awning(size=256):
    """Charming warm coral-and-cream striped canvas awning for Firejolt Cafe."""
    xx = np.linspace(0, 1, size, endpoint=False)[None, :]
    stripe = (np.floor(xx * 10.0) % 2 == 0)
    w = broad_gouache(size, seed=808)[:, :, None]
    c_cream = np.array([0.97, 0.94, 0.86], dtype=np.float32)
    c_coral = np.array([0.84, 0.44, 0.33], dtype=np.float32)
    img = np.where(stripe[:, :, None], c_cream[None, None, :], c_coral[None, None, :])
    img = np.clip(img * (0.94 + 0.10 * w), 0.0, 1.0)
    save_png(img, "wash_cafe_awning.png")


def main():
    # 1. Warm sunlit alabaster-limestone gouache wash (zero brick lines!)
    make_wash("wash_alabaster.png", [0.89, 0.85, 0.77], [0.97, 0.94, 0.88], [0.92, 0.86, 0.75], seed=101)
    # 2. Painterly cobalt-slate roof wash (zero shingle grids!)
    make_wash("wash_cobalt_roof.png", [0.27, 0.38, 0.53], [0.43, 0.55, 0.69], [0.35, 0.48, 0.60], seed=202)
    # 3. Warm Mediterranean terracotta roof wash (zero tile grids!)
    make_wash("wash_terracotta.png", [0.72, 0.39, 0.28], [0.88, 0.56, 0.41], [0.82, 0.48, 0.34], seed=303)
    # 4. Warm cream plaster wash for Bow's End Tavern & Firejolt Cafe
    make_wash("wash_plaster.png", [0.91, 0.86, 0.76], [0.98, 0.95, 0.89], [0.94, 0.87, 0.74], seed=404)
    # 5. Soft painterly granite stone wash for Dawnbow monoliths
    make_granite_wash(512)
    # 6. Gentle low-frequency meadow/cliff painterly brush modulator (multiplied over terrain VC)
    make_wash("wash_terrain_mod.png", [0.90, 0.91, 0.88], [1.00, 1.00, 0.98], [0.96, 0.97, 0.92], seed=606, paper_amt=0.018)
    # 7. Striped canvas awning for Firejolt Cafe
    make_cafe_awning(256)
    print(f"[Strixhaven] Generated 7 zero-grid gouache wash textures -> {TEX_DIR}")


if __name__ == "__main__":
    main()
