"""
Generates art-directed, hand-painted watercolor/gouache architectural textures
matching Look-Dev Image 2 (Strixhaven sunlit illustrated style).
Runs using Blender's bundled Python + numpy (no external packages required).
"""

import math
import os
import numpy as np
import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TEX_DIR = os.path.join(SCRIPT_DIR, "textures")
os.makedirs(TEX_DIR, exist_ok=True)


def save_png(arr_rgb, filename):
    """arr_rgb: float32 numpy array (H, W, 3) in [0, 1] sRGB."""
    h, w, _ = arr_rgb.shape
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(arr_rgb, 0.0, 1.0)
    # Blender image pixels are bottom-to-top flat float list
    flat = np.flipud(rgba).ravel()
    img = bpy.data.images.new(filename, width=w, height=h, alpha=False)
    img.pixels.foreach_set(flat)
    out_path = os.path.join(TEX_DIR, filename)
    img.filepath_raw = out_path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    return out_path


def tile_noise(h, w, scale_x, scale_y, seed=0):
    """Smooth tileable 2D value noise via bilinear interpolation."""
    rng = np.random.default_rng(seed)
    grid = rng.random((scale_y, scale_x)).astype(np.float32)
    ys = np.linspace(0, scale_y, h, endpoint=False)
    xs = np.linspace(0, scale_x, w, endpoint=False)
    y0 = np.floor(ys).astype(int) % scale_y
    x0 = np.floor(xs).astype(int) % scale_x
    y1 = (y0 + 1) % scale_y
    x1 = (x0 + 1) % scale_x
    fy = (ys - np.floor(ys))[:, None]
    fx = (xs - np.floor(xs))[None, :]
    # Smoothstep
    fy = fy * fy * (3 - 2 * fy)
    fx = fx * fx * (3 - 2 * fx)
    v00 = grid[y0[:, None], x0[None, :]]
    v10 = grid[y0[:, None], x1[None, :]]
    v01 = grid[y1[:, None], x0[None, :]]
    v11 = grid[y1[:, None], x1[None, :]]
    return (v00 * (1 - fx) + v10 * fx) * (1 - fy) + (v01 * (1 - fx) + v11 * fx) * fy


def fbm(h, w, octaves=(4, 8, 16, 32), weights=(0.5, 0.28, 0.14, 0.08), seed=1):
    out = np.zeros((h, w), dtype=np.float32)
    for i, (sc, wt) in enumerate(zip(octaves, weights)):
        out += tile_noise(h, w, sc, sc, seed=seed + i * 17) * wt
    return out / sum(weights)


def voronoi_stone(h, w, num_pts=28, seed=10):
    """Tileable Voronoi F1 and edge-distance (F2 - F1) for fractured stylized rock."""
    rng = np.random.default_rng(seed)
    pts = rng.random((num_pts, 2)).astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    yy /= h
    xx /= w
    d1 = np.full((h, w), 10.0, dtype=np.float32)
    d2 = np.full((h, w), 10.0, dtype=np.float32)
    cell_id = np.zeros((h, w), dtype=np.int32)
    for idx, (px, py) in enumerate(pts):
        dx = np.abs(xx - px)
        dx = np.minimum(dx, 1.0 - dx)
        dy = np.abs(yy - py)
        dy = np.minimum(dy, 1.0 - dy)
        dist = np.sqrt(dx * dx + dy * dy)
        mask1 = dist < d1
        d2 = np.where(mask1, d1, np.minimum(d2, dist))
        d1 = np.where(mask1, dist, d1)
        cell_id = np.where(mask1, idx, cell_id)
    edge = np.clip((d2 - d1) * 14.0, 0.0, 1.0)
    return d1, edge, cell_id


def make_limestone_masonry(size=512):
    """Warm sunlit cream-ochre ashlar stone blocks with subtle hand-inked mortar."""
    rng = np.random.default_rng(101)
    rows, cols = 10, 5
    img = np.zeros((size, size, 3), dtype=np.float32)
    wash = fbm(size, size, (4, 8, 16, 32), seed=11)
    grain = fbm(size, size, (16, 32, 64), (0.5, 0.3, 0.2), seed=23)

    base = np.array([0.93, 0.89, 0.80], dtype=np.float32)
    warm = np.array([0.85, 0.78, 0.67], dtype=np.float32)
    mortar_col = np.array([0.56, 0.51, 0.44], dtype=np.float32)

    row_h = size / rows
    col_w = size / cols
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    r_idx = np.floor(yy / row_h).astype(int)
    shift = (r_idx % 2) * (col_w * 0.5)
    c_idx = np.floor(((xx + shift) % size) / col_w).astype(int)

    # Subtle per-block color warmth
    block_tone = rng.uniform(0.0, 1.0, (rows, cols)).astype(np.float32)
    bt = block_tone[r_idx % rows, c_idx % cols]
    for k in range(3):
        img[:, :, k] = base[k] * (1 - bt * 0.45) + warm[k] * (bt * 0.45)

    # Watercolor pigment wash & grain
    img *= (0.93 + 0.12 * wash[:, :, None])
    img += (grain[:, :, None] - 0.5) * 0.05

    # Soft hand-drawn mortar lines
    ly = (yy % row_h) / row_h
    lx = ((xx + shift) % col_w) / col_w
    mortar = (ly < 0.065) | (ly > 0.96) | (lx < 0.032) | (lx > 0.98)
    # Soft bevel highlight along upper edge of each block
    hl = (ly >= 0.065) & (ly < 0.14)
    img[hl] = np.minimum(1.0, img[hl] * 1.045)
    img[mortar] = img[mortar] * 0.55 + mortar_col * 0.45
    save_png(img, "tex_limestone_masonry.png")


def make_slate_shingles(size=512):
    """Deep collegiate cobalt-slate roof tiles with painted highlights."""
    rng = np.random.default_rng(202)
    rows, cols = 14, 10
    wash = fbm(size, size, (4, 8, 16), (0.5, 0.3, 0.2), seed=31)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    row_h = size / rows
    col_w = size / cols
    r_idx = np.floor(yy / row_h).astype(int)
    shift = (r_idx % 2) * (col_w * 0.5)
    c_idx = np.floor(((xx + shift) % size) / col_w).astype(int)
    tone = rng.uniform(0.0, 1.0, (rows, cols)).astype(np.float32)[r_idx % rows, c_idx % cols]

    c_dark = np.array([0.21, 0.30, 0.43], dtype=np.float32)
    c_mid  = np.array([0.33, 0.45, 0.59], dtype=np.float32)
    c_edge = np.array([0.52, 0.64, 0.76], dtype=np.float32)

    img = np.zeros((size, size, 3), dtype=np.float32)
    for k in range(3):
        img[:, :, k] = c_dark[k] * (1 - tone) + c_mid[k] * tone
    img *= (0.88 + 0.24 * wash[:, :, None])

    ly = (yy % row_h) / row_h
    lx = ((xx + shift) % col_w) / col_w
    seam = (ly < 0.09) | (lx < 0.045)
    lip = (ly > 0.84) & (ly <= 0.94)
    img[lip] = img[lip] * 0.55 + c_edge * 0.45
    img[seam] *= 0.62
    save_png(img, "tex_slate_shingles.png")


def make_terracotta_tiles(size=512):
    """Warm Mediterranean coral-terracotta roof tiles for Firejolt Cafe."""
    rng = np.random.default_rng(303)
    rows, cols = 12, 10
    wash = fbm(size, size, (4, 8, 16), (0.5, 0.3, 0.2), seed=41)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    row_h = size / rows
    col_w = size / cols
    r_idx = np.floor(yy / row_h).astype(int)
    shift = (r_idx % 2) * (col_w * 0.5)
    c_idx = np.floor(((xx + shift) % size) / col_w).astype(int)
    tone = rng.uniform(0.0, 1.0, (rows, cols)).astype(np.float32)[r_idx % rows, c_idx % cols]

    c1 = np.array([0.68, 0.34, 0.25], dtype=np.float32)
    c2 = np.array([0.86, 0.52, 0.38], dtype=np.float32)
    img = np.zeros((size, size, 3), dtype=np.float32)
    for k in range(3):
        img[:, :, k] = c1[k] * (1 - tone) + c2[k] * tone
    img *= (0.90 + 0.18 * wash[:, :, None])
    ly = (yy % row_h) / row_h
    lx = ((xx + shift) % col_w) / col_w
    seam = (ly < 0.1) | (lx < 0.06)
    img[seam] *= 0.66
    save_png(img, "tex_terracotta_tiles.png")


def make_dawnbow_rock(size=512):
    """Natural weathered ancient granite/cliff rock with stratified chisel grain & subtle mineral speckles."""
    n_warp_x = fbm(size, size, (4, 8, 16), (0.55, 0.3, 0.15), seed=51)
    n_warp_y = fbm(size, size, (4, 8, 16), (0.55, 0.3, 0.15), seed=52)
    base_n = fbm(size, size, (6, 12, 24, 48), (0.42, 0.28, 0.18, 0.12), seed=55)
    fine_n = fbm(size, size, (24, 48, 96), (0.45, 0.35, 0.20), seed=59)

    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    # Natural diagonal rock cleavage & geological bedding planes
    strata = np.sin((yy * 18.0 + xx * 5.0 + n_warp_x * 2.4) * math.pi) * 0.5 + 0.5
    fracture = np.abs(np.sin((yy * 7.0 - xx * 9.0 + n_warp_y * 2.2) * math.pi))
    cracks = np.clip((fracture - 0.05) / 0.12, 0.0, 1.0)

    c_crevice = np.array([0.23, 0.25, 0.28], dtype=np.float32)
    c_mid     = np.array([0.44, 0.46, 0.49], dtype=np.float32)
    c_warm    = np.array([0.58, 0.56, 0.52], dtype=np.float32)
    c_light   = np.array([0.70, 0.71, 0.69], dtype=np.float32)

    t1 = np.clip(base_n * 0.65 + strata * 0.35, 0.0, 1.0)
    img = np.zeros((size, size, 3), dtype=np.float32)
    for k in range(3):
        img[:, :, k] = c_mid[k] * (1.0 - t1) + c_warm[k] * t1

    # Sunlit chiseled high spots & fine stone grain
    hl = np.clip((fine_n - 0.52) * 2.5, 0.0, 1.0) * 0.45
    for k in range(3):
        img[:, :, k] = img[:, :, k] * (1.0 - hl) + c_light[k] * hl
    img += (fine_n[:, :, None] - 0.5) * 0.09

    # Subtle weathered crevices
    img = img * (0.55 + 0.45 * cracks[:, :, None]) + c_crevice[None, None, :] * (1.0 - cracks[:, :, None]) * 0.35
    save_png(img, "tex_dawnbow_rock.png")


def make_half_timber(size=512):
    """Cozy European-fantasy half-timbered plaster & dark oak beams for Bow's End Tavern."""
    wash = fbm(size, size, (4, 8, 16, 32), seed=71)
    plaster = np.array([0.92, 0.87, 0.77], dtype=np.float32)
    timber  = np.array([0.33, 0.24, 0.18], dtype=np.float32)
    img = np.ones((size, size, 3), dtype=np.float32) * plaster[None, None, :]
    img *= (0.91 + 0.14 * wash[:, :, None])

    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    # Horizontal & vertical oak framing + diagonal cross-braces
    beam = (
        (yy < 0.08) | (yy > 0.92) | (np.abs(yy - 0.5) < 0.045)
        | (xx < 0.06) | (xx > 0.94) | (np.abs(xx - 0.5) < 0.045)
        | (np.abs((xx % 0.5) - (yy % 0.5)) < 0.032)
    )
    wood_grain = 0.88 + 0.22 * fbm(size, size, (8, 32), (0.6, 0.4), seed=77)
    for k in range(3):
        img[:, :, k] = np.where(beam, timber[k] * wood_grain, img[:, :, k])
    save_png(img, "tex_half_timber.png")


def make_cliff_and_meadow_detail(size=512):
    """Subtle painterly brushstroke detail map multiplied over terrain vertex colors."""
    d1, edge, _ = voronoi_stone(size, size, num_pts=36, seed=88)
    brush = fbm(size, size, (6, 12, 24, 48), (0.4, 0.3, 0.2, 0.1), seed=89)
    val = 0.84 + 0.22 * brush - (1.0 - edge) * 0.10
    img = np.repeat(np.clip(val[:, :, None], 0.65, 1.05), 3, axis=2)
    save_png(img, "tex_terrain_painterly.png")


def main():
    make_limestone_masonry(512)
    make_slate_shingles(512)
    make_terracotta_tiles(512)
    make_dawnbow_rock(512)
    make_half_timber(512)
    make_cliff_and_meadow_detail(512)
    print(f"[Strixhaven] Generated 6 hand-painted textures -> {TEX_DIR}")


if __name__ == "__main__":
    main()
