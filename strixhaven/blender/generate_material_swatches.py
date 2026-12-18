"""
Generates 6 Strixhaven Antique-Fantasy Dark-Academia Stylized Material Swatches
(Albedo + Tangent-Space Normal + Packed Roughness/AO preview) + a combined
Material Swatch Board PNG for the Moodboard & Trim-Sheet architecture.

Design Philosophy:
- NO modern crisp brick wallpaper, NO bright plastic colors!
- Low-frequency hand-painted parchment/gouache stone washes, aged patina bronze,
  carved basalt runes, mossy dark-academia stonework, and gilded Mystical Archive trim!
"""

import math
import os
import numpy as np
import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
OUT_DIR = os.path.join(PROJECT_DIR, "assets", "materials")
ARTIFACT_DIR = "/Users/changshuang/.gemini/antigravity/brain/f87d6211-ec6a-4005-96a5-8fbb200ebf7a"
os.makedirs(OUT_DIR, exist_ok=True)


def save_png(arr_rgb, out_path):
    h, w, _ = arr_rgb.shape
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(arr_rgb, 0.0, 1.0)
    flat = np.flipud(rgba).ravel()
    name = os.path.basename(out_path)
    img = bpy.data.images.new(name, width=w, height=h, alpha=False)
    img.pixels.foreach_set(flat)
    img.filepath_raw = out_path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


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


def fbm(size, octaves=(4, 8, 16, 32), weights=(0.50, 0.26, 0.15, 0.09), seed=1):
    out = np.zeros((size, size), dtype=np.float32)
    for i, (sc, wt) in enumerate(zip(octaves, weights)):
        out += tile_noise(size, size, sc, sc, seed=seed + i * 23) * wt
    return out / sum(weights)


def height_to_normal(height_map, strength=2.6):
    """Converts a tileable 2D height field [0..1] into a tangent-space RGB normal map."""
    dx = (np.roll(height_map, -1, axis=1) - np.roll(height_map, 1, axis=1)) * strength
    dy = (np.roll(height_map, -1, axis=0) - np.roll(height_map, 1, axis=0)) * strength
    nz = np.ones_like(height_map)
    norm = np.sqrt(dx * dx + dy * dy + nz * nz) + 1e-6
    r = (-dx / norm) * 0.5 + 0.5
    g = ( dy / norm) * 0.5 + 0.5
    b = ( nz / norm) * 0.5 + 0.5
    return np.stack([r, g, b], axis=-1)


def mix_col(c1, c2, t):
    a = np.array(c1, dtype=np.float32)[None, None, :]
    b = np.array(c2, dtype=np.float32)[None, None, :]
    tt = np.clip(t, 0.0, 1.0)[:, :, None]
    return a * (1.0 - tt) + b * tt


# ---------------------------------------------------------------------------
# 6 Strixhaven Antique-Fantasy Stylized Material Swatches (Albedo + Normal + Height)
# ---------------------------------------------------------------------------
def mat_01_aged_biblioplex_trim(size=512):
    """1. Aged Vellum-Limestone & Embossed Mystical-Archive Gold Filigree Trim Sheet."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    w1 = fbm(size, (3, 6, 12, 24), (0.48, 0.28, 0.15, 0.09), seed=101)
    grain = fbm(size, (16, 32, 64), (0.5, 0.3, 0.2), seed=119)

    # Warm antique travertine/parchment stone (muted, scholarly, NOT bright white!)
    albedo = mix_col([0.58, 0.53, 0.44], [0.78, 0.72, 0.60], w1 * 0.75 + grain * 0.25)
    # Subtle antique soot/tea weathering at bottom & cornice seams
    height = w1 * 0.35 + grain * 0.15 + 0.35

    # Horizontal Trim-Sheet architectural bands (cornice bevel + gold filigree inlay strip + carved frieze!)
    cornice = np.exp(-((yy - 0.16) / 0.025) ** 2) + np.exp(-((yy - 0.84) / 0.025) ** 2)
    groove = np.exp(-((yy - 0.21) / 0.010) ** 2) + np.exp(-((yy - 0.79) / 0.010) ** 2)
    # Ornate Mystical Archive gold diamond-arc filigree band across middle (yy in 0.42..0.58)
    in_band = (yy > 0.43) & (yy < 0.57)
    wave_a = np.abs(np.sin(xx * 6.0 * math.pi) * 0.055 - (yy - 0.50)) < 0.011
    wave_b = np.abs(-np.sin(xx * 6.0 * math.pi) * 0.055 - (yy - 0.50)) < 0.011
    border = (np.abs(yy - 0.43) < 0.009) | (np.abs(yy - 0.57) < 0.009)
    filigree = (in_band & (wave_a | wave_b)) | border

    height += cornice * 0.28 - groove * 0.25 + filigree.astype(np.float32) * 0.24
    albedo *= (1.0 - groove[:, :, None] * 0.38)
    albedo = np.clip(albedo + cornice[:, :, None] * 0.08, 0, 1)

    gold_col = mix_col([0.66, 0.49, 0.20], [0.92, 0.76, 0.38], w1 * 0.6 + grain * 0.4)
    albedo = np.where(filigree[:, :, None], gold_col, albedo)
    return albedo, height_to_normal(height, 3.2), height


def mat_02_star_arch_basalt(size=512):
    """2. Ancient Carved Basalt Star-Arch Rock with Weathered Strata & Subtle Arcane Gold Veins."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    warp = fbm(size, (4, 8, 16), (0.55, 0.3, 0.15), seed=201)
    rock = fbm(size, (6, 12, 24, 48), (0.45, 0.28, 0.17, 0.10), seed=211)
    strata = np.sin((yy * 10.0 + xx * 2.5 + warp * 2.2) * math.pi) * 0.5 + 0.5

    # Deep moody slate-basalt with warm bronze-umber mineral weathering
    albedo = mix_col([0.19, 0.21, 0.25], [0.40, 0.42, 0.45], rock * 0.65 + strata * 0.35)
    warm_dust = np.clip((warp - 0.52) * 1.8, 0, 0.45)
    albedo = mix_col(albedo.mean(axis=(0, 1)), [0.48, 0.43, 0.36], warm_dust * 0.0) * 0 + albedo * (1 - warm_dust[:, :, None] * 0.3) + np.array([0.46, 0.41, 0.35])[None, None, :] * (warm_dust[:, :, None] * 0.3)

    # Fine ancient carved fracture & thin gold-leyline inlay
    crack_val = np.abs(np.sin((xx * 3.0 - yy * 2.0 + warp * 1.9) * math.pi))
    fissure = crack_val < 0.032
    gold_vein = crack_val < 0.011
    height = rock * 0.55 + strata * 0.35 - fissure.astype(np.float32) * 0.28

    albedo = np.where(fissure[:, :, None], albedo * 0.42, albedo)
    albedo = np.where(gold_vein[:, :, None], np.array([0.94, 0.76, 0.36])[None, None, :], albedo)
    return albedo, height_to_normal(height, 4.0), height


def mat_03_verdigris_patina_bronze(size=512):
    """3. Clean Oxidized Verdigris Cathedral Roof Patina (Exclusively for The Biblioplex!)."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    w1 = fbm(size, (3, 6, 12), (0.55, 0.30, 0.15), seed=301)
    # Clean architectural standing-seam cathedral copper ribs (low-frequency, crisp & refined!)
    ribs = np.exp(-(((xx * 6.0) % 1.0 - 0.5) / 0.042) ** 2)
    rib_shadow = np.exp(-(((xx * 6.0 - 0.03) % 1.0 - 0.5) / 0.05) ** 2)

    # Pure painterly oxidized teal-verdigris wash (NO muddy brown cow-spots!)
    patina = mix_col([0.17, 0.35, 0.34], [0.33, 0.57, 0.52], w1 * 0.75 + (1.0 - yy) * 0.25)
    # Whisper of warm antique bronze sheen along vertical seam highlights only
    albedo = patina * (1.0 - rib_shadow[:, :, None] * 0.16) + np.array([0.46, 0.66, 0.58])[None, None, :] * (ribs[:, :, None] * 0.22)
    albedo = np.clip(albedo, 0.0, 1.0)
    height = w1 * 0.14 + ribs * 0.38
    return albedo, height_to_normal(height, 2.4), height


def mat_04_silverquill_obsidian_marble(size=512):
    """4. Silverquill Refined Architectural Honed Obsidian & Fine-Veined Carrara Ivory Marble."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    # Fine-scale, delicate high-frequency marble veining (subtle palace stone, NOT giant bold stripes!)
    warp_broad = fbm(size, (6, 12, 24), (0.55, 0.30, 0.15), seed=401)
    warp_fine  = fbm(size, (14, 28, 56), (0.50, 0.32, 0.18), seed=409)
    vein1 = np.abs(np.sin((xx * 11.0 + yy * 9.0 + warp_fine * 3.8) * math.pi))
    vein2 = np.abs(np.sin((xx * 18.0 - yy * 14.0 + warp_broad * 4.2) * math.pi))
    fine_vein = np.exp(-((vein1) / 0.032) ** 2) * 0.65 + np.exp(-((vein2) / 0.025) ** 2) * 0.35

    # Upper half: honed obsidian-ink slate with only a whisper (12%) of delicate silver veining
    obs = mix_col([0.13, 0.14, 0.18], [0.19, 0.21, 0.25], warp_broad * 0.7 + warp_fine * 0.3)
    obs = obs * (1.0 - fine_vein[:, :, None] * 0.12) + np.array([0.56, 0.56, 0.58])[None, None, :] * (fine_vein[:, :, None] * 0.12)

    # Lower half: luminous Carrara ivory marble with whisper-soft (13%) pale grey mineral hairlines
    marb = mix_col([0.78, 0.77, 0.74], [0.87, 0.85, 0.82], warp_broad * 0.7 + warp_fine * 0.3)
    marb = marb * (1.0 - fine_vein[:, :, None] * 0.13) + np.array([0.52, 0.53, 0.56])[None, None, :] * (fine_vein[:, :, None] * 0.13)

    band = np.abs(yy - 0.50) < 0.024
    albedo = np.where((yy < 0.50)[:, :, None], obs, marb)
    albedo = np.where(band[:, :, None], np.array([0.82, 0.73, 0.48])[None, None, :], albedo)
    height = warp_broad * 0.08 + fine_vein * 0.04 + band.astype(np.float32) * 0.22
    return albedo, height_to_normal(height, 1.15), height


def mat_05_lorehold_red_sandstone(size=512):
    """5. Lorehold Ancient Canyon Red Sandstone & Weathered Ruin Carving (Pillardrop / Kollema)."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    warp = fbm(size, (3, 6, 12, 24), (0.48, 0.28, 0.15, 0.09), seed=501)
    strata = np.sin((yy * 14.0 + warp * 2.0) * math.pi) * 0.5 + 0.5
    albedo = mix_col([0.48, 0.25, 0.19], [0.76, 0.52, 0.37], strata * 0.55 + warp * 0.45)
    # Warm dusty highlights on horizontal wind-carved ledges
    ledge = np.clip((strata - 0.65) * 2.5, 0, 1)
    albedo = np.clip(albedo + ledge[:, :, None] * 0.10, 0, 1)
    height = strata * 0.55 + warp * 0.45
    return albedo, height_to_normal(height, 3.6), height


def mat_06_witherbloom_moss_timber(size=512):
    """6. Witherbloom Moss-Draped Swamp Stone, Bog Timber & Subtle Bioluminescent Lichen."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    w1 = fbm(size, (4, 8, 16, 32), (0.46, 0.28, 0.16, 0.10), seed=601)
    w2 = fbm(size, (6, 12, 24), (0.5, 0.3, 0.2), seed=623)
    # Damp dark bog-wood & mossy stone
    bark = mix_col([0.16, 0.14, 0.12], [0.29, 0.25, 0.20], w1)
    moss = mix_col([0.15, 0.29, 0.21], [0.32, 0.50, 0.31], w2)
    moss_mask = np.clip((w1 * 0.7 + (1.0 - yy) * 0.35 - 0.38) * 2.2, 0.0, 0.9)
    albedo = bark * (1 - moss_mask[:, :, None]) + moss * moss_mask[:, :, None]
    # Tiny bioluminescent emerald spore veins tucked into mossy hollows
    bio = (w2 > 0.73) & (moss_mask > 0.55)
    albedo = np.where(bio[:, :, None], np.array([0.46, 0.88, 0.64])[None, None, :], albedo)
    height = w1 * 0.5 + moss_mask * 0.35
    return albedo, height_to_normal(height, 3.8), height


def main():
    specs = [
        ("01_biblioplex_trim",     mat_01_aged_biblioplex_trim),
        ("02_star_arch_basalt",    mat_02_star_arch_basalt),
        ("03_verdigris_bronze",    mat_03_verdigris_patina_bronze),
        ("04_silverquill_marble",  mat_04_silverquill_obsidian_marble),
        ("05_lorehold_sandstone",  mat_05_lorehold_red_sandstone),
        ("06_witherbloom_moss",    mat_06_witherbloom_moss_timber),
    ]

    tile = 320
    pad = 24
    # Combined 3x2 showcase board (each cell shows 65% Albedo + 35% Normal Map split!)
    cols, rows = 3, 2
    board_w = cols * tile + (cols + 1) * pad
    board_h = rows * tile + (rows + 1) * pad
    board = np.ones((board_h, board_w, 3), dtype=np.float32) * np.array([0.11, 0.13, 0.16], dtype=np.float32)

    for idx, (slug, fn) in enumerate(specs):
        albedo, normal, _ = fn(512)
        save_png(albedo, os.path.join(OUT_DIR, f"{slug}_albedo.png"))
        save_png(normal, os.path.join(OUT_DIR, f"{slug}_normal.png"))

        # Downsample cleanly for the combined board preview (split diagonal/vertical Albedo | Normal)
        step_idx = np.linspace(0, 511, tile).astype(int)
        a_sm = albedo[step_idx[:, None], step_idx[None, :]]
        n_sm = normal[step_idx[:, None], step_idx[None, :]]
        split_x = int(tile * 0.70)
        cell = a_sm.copy()
        cell[:, split_x:, :] = n_sm[:, split_x:, :]
        # Thin gold divider line between Albedo and Normal preview
        cell[:, split_x - 1:split_x + 1, :] = np.array([0.88, 0.72, 0.36], dtype=np.float32)

        r, c = divmod(idx, cols)
        y0 = pad + r * (tile + pad)
        x0 = pad + c * (tile + pad)
        board[y0:y0 + tile, x0:x0 + tile, :] = cell

    board_out_proj = os.path.join(OUT_DIR, "material_swatch_board.png")
    board_out_art  = os.path.join(ARTIFACT_DIR, "material_swatch_board.png")
    save_png(board, board_out_proj)
    save_png(board, board_out_art)
    print(f"[Strixhaven] Generated 6 antique-fantasy material swatch sets + board -> {OUT_DIR}")


if __name__ == "__main__":
    main()
