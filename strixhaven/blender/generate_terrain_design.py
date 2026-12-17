"""
Strixhaven University — Full 6-Region Master Terrain & Hydrology Design Generator
=================================================================================
Engineers a unified, geologically & hydrologically coherent 480m x 480m terrain
for the ENTIRE Strixhaven University grounds (Central Campus + 5 Colleges) in
our Dark-Academia High-Fantasy palette.

Hydrological Flow (High -> Low):
  - SW Prismari Crags (+26..+54m) & NW Lorehold Red Canyon (+16..+36m)
    -> roaring mountain/canyon rivers plunge as dramatic waterfalls into:
  - Center Biblioplex Chasm Lagoon (-12m) surrounding the Central Island (+3m)
    -> drains NE through Quandrix stepped fractal canals into the Coastal Bay (-10m)
    -> drains SE into Witherbloom's sunken Sedgemoor Bayou wetlands (-11.5m..-4m)
  - Due North Silverquill Acropolis Bluff (+14..+24m) overlooks the chasm from the north.

Outputs:
  - strixhaven/assets/terrain/terrain_heightmap.png     (1024x1024 normalized heightmap)
  - strixhaven/assets/terrain/terrain_biome_map.png     (1024x1024 antique shaded relief)
  - strixhaven/assets/terrain/terrain_design_sheet.png  (2x2 studio Terrain Design Board)
  - strixhaven/blender/strixhaven_full_terrain.blend    (editable 3D terrain relief in Blender)
  - strixhaven/assets/terrain/full_campus_terrain.glb   (Draco-compressed 3D terrain for terrain.html)
"""

import math
import os
import numpy as np
import bpy
import bmesh

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
OUT_DIR = os.path.join(PROJECT_DIR, "assets", "terrain")
ARTIFACT_DIR = "/Users/changshuang/.gemini/antigravity/brain/f87d6211-ec6a-4005-96a5-8fbb200ebf7a"
BLEND_OUT = os.path.join(SCRIPT_DIR, "strixhaven_full_terrain.blend")
GLB_OUT = os.path.join(OUT_DIR, "full_campus_terrain.glb")
os.makedirs(OUT_DIR, exist_ok=True)

WORLD_HALF = 240.0  # Total campus span: 480m x 480m (-240..+240)
WATER_LEVEL = -9.0  # Lagoon, coastal sea & bayou baseline water elevation

# ---------------------------------------------------------------------------
# Precision Buildable Landmark Terraces (Guaranteed flat engineering pads!)
# (name, x, y, target_z, flat_radius, blend_radius, color_hex)
# ---------------------------------------------------------------------------
PADS = [
    # Central Campus
    ("Biblioplex",       0.0,     0.0,   3.0,  22.0, 10.0, "#d8b25c"),
    ("ArchwayCommons",   0.0,   -64.0,   5.5,  17.0, 10.0, "#e2c478"),
    ("Stadium",         66.0,     4.0,   7.5,  18.0, 11.0, "#68c7d4"),
    ("FirejoltCafe",   -32.0,   -52.0,   5.5,   9.0,  7.0, "#c97654"),
    ("BowsEndTavern",  -58.0,   -10.0,   7.5,  10.0,  8.0, "#9d8064"),
    # 1. North: Silverquill Acropolis Bluff
    ("GrandloftHall",    0.0,   148.0,  18.0,  24.0, 18.0, "#dedbd2"),
    ("RoseStage",       52.0,   118.0,  14.0,  15.0, 12.0, "#474d59"),
    # 2. Northeast: Quandrix Fractal Coast
    ("FractalGardens", 118.0,    96.0,   4.5,  24.0, 14.0, "#4ea89b"),
    ("TorusBay",       168.0,   142.0, -13.5,  26.0, 18.0, "#2f788a"),
    # 3. Southeast: Witherbloom Sedgemoor Bayou
    ("WiddershinsHall",136.0,  -118.0,  -6.8,  22.0, 16.0, "#4a8057"),
    ("DetentionBog",   172.0,   -64.0, -10.8,  22.0, 16.0, "#2e5948"),
    # 4. Southwest: Prismari Elemental Peaks
    ("ConjurotHall",  -142.0,  -108.0,  16.0,  22.0, 16.0, "#c9624c"),
    ("OpusWalk",       -96.0,   -84.0,  10.5,  16.0, 12.0, "#5c9bc4"),
    # 5. Northwest: Lorehold Red Canyon
    ("KollemaHall",   -156.0,   128.0,  22.0,  22.0, 16.0, "#b86446"),
    ("PillardropRim", -104.0,    88.0,  17.0,  14.0, 10.0, "#9e5138"),
]


# ---------------------------------------------------------------------------
# Vectorized Noise & Distance Helpers (NumPy — runs in < 1s at 1024x1024!)
# ---------------------------------------------------------------------------
def value_noise_2d(xx, yy, freq, seed=0):
    rng = np.random.default_rng(seed)
    n = 128
    grid = rng.random((n, n)).astype(np.float32)
    u = (xx * freq + 1000.0) % n
    v = (yy * freq + 1000.0) % n
    x0 = np.floor(u).astype(np.int32) % n
    y0 = np.floor(v).astype(np.int32) % n
    x1 = (x0 + 1) % n
    y1 = (y0 + 1) % n
    fx = u - np.floor(u)
    fy = v - np.floor(v)
    fx = fx * fx * (3.0 - 2.0 * fx)
    fy = fy * fy * (3.0 - 2.0 * fy)
    return (
        (grid[y0, x0] * (1.0 - fx) + grid[y0, x1] * fx) * (1.0 - fy)
        + (grid[y1, x0] * (1.0 - fx) + grid[y1, x1] * fx) * fy
    )


def fbm_2d(xx, yy, freqs=(0.012, 0.028, 0.065, 0.14), weights=(0.50, 0.28, 0.14, 0.08), seed=10):
    out = np.zeros_like(xx, dtype=np.float32)
    for i, (f, w) in enumerate(zip(freqs, weights)):
        out += value_noise_2d(xx, yy, f, seed=seed + i * 31) * w
    return out / sum(weights)


def smoothstep(edge0, edge1, x):
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def dist_to_polyline(xx, yy, pts):
    """Minimum Euclidean distance from grid (xx, yy) to a 2D polyline."""
    dmin = np.full_like(xx, 1e6, dtype=np.float32)
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        vx, vy = bx - ax, by - ay
        l2 = vx * vx + vy * vy + 1e-6
        t = np.clip(((xx - ax) * vx + (yy - ay) * vy) / l2, 0.0, 1.0)
        px = ax + t * vx
        py = ay + t * vy
        d = np.hypot(xx - px, yy - py)
        dmin = np.minimum(dmin, d)
    return dmin


# ---------------------------------------------------------------------------
# Master Strixhaven Heightfield & Biome Weight Evaluator
# ---------------------------------------------------------------------------
def evaluate_terrain(xx, yy):
    """
    Returns:
      z          : elevation in meters (-15m .. +56m)
      biome_w    : dict of smooth spatial weights for the 6 regions
      river_mask : hydrological channel mask [0..1]
      gorge_mask : Lorehold Pillardrop gorge mask [0..1]
    """
    r = np.hypot(xx, yy)
    ang = np.arctan2(yy, xx)  # radians: E=0, N=pi/2, W=pi/-pi, S=-pi/2

    n_macro = fbm_2d(xx, yy, (0.008, 0.018, 0.042), (0.55, 0.30, 0.15), seed=11) - 0.5
    n_ridge = 1.0 - np.abs(fbm_2d(xx, yy, (0.014, 0.032, 0.075), (0.50, 0.32, 0.18), seed=47) * 2.0 - 1.0)
    n_detail = fbm_2d(xx, yy, (0.045, 0.10), (0.65, 0.35), seed=93) - 0.5

    # --- 1. Directional Biome Weights (Exact Canonical Compass Ring!) ---
    def angular_sector(target_deg, width_rad):
        target = math.radians(target_deg)
        diff = np.arctan2(np.sin(ang - target), np.cos(ang - target))
        return np.exp(-(diff * diff) / (width_rad * width_rad))

    outer_ring = smoothstep(58.0, 108.0, r)
    w_silver = angular_sector(90.0,  0.48) * outer_ring   # Due North
    w_quand  = angular_sector(32.0,  0.46) * outer_ring   # Northeast
    w_wither = angular_sector(-38.0, 0.50) * outer_ring   # Southeast
    w_prism  = angular_sector(-142.0,0.48) * outer_ring   # Southwest
    w_lore   = angular_sector(146.0, 0.48) * outer_ring   # Northwest
    w_central = 1.0 - smoothstep(46.0, 92.0, r)

    # --- 2. Base Campus Elevation (Undulating Highland Rim around Central Chasm) ---
    z = np.full_like(xx, 6.2, dtype=np.float32) + n_macro * 7.5 + n_detail * 1.4

    # A. NORTH: Silverquill Acropolis Bluff — elevated stately terraced plateau (+14..+24m)
    sq_plateau = 14.5 + smoothstep(100.0, 170.0, r) * 7.5 + n_macro * 4.0
    # Crisp stepped monumental limestone terrace shelves
    sq_stepped = np.floor(sq_plateau / 4.0) * 4.0 + smoothstep(0.15, 0.85, (sq_plateau % 4.0) / 4.0) * 4.0
    z = z * (1.0 - w_silver * 0.92) + sq_stepped * (w_silver * 0.92)

    # B. NORTHWEST: Lorehold Red Sandstone Mesas (+18..+36m, terraced desert canyons!)
    lh_raw = 19.0 + smoothstep(95.0, 215.0, r) * 16.0 + n_macro * 11.0
    # Geological mesa stratification (stepped flat red sandstone cliff ledges!)
    lh_mesa = np.floor(lh_raw / 5.5) * 5.5 + smoothstep(0.25, 0.75, (lh_raw % 5.5) / 5.5) * 5.5
    z = z * (1.0 - w_lore * 0.94) + lh_mesa * (w_lore * 0.94)

    # Carve Pillardrop Deep Gorge with dramatic organic canyon bends slicing through Lorehold!
    pillardrop_pts = [(-235, 175), (-188, 148), (-162, 108), (-124, 102), (-96, 70), (-64, 54), (-40, 26)]
    d_pillar = dist_to_polyline(xx, yy, pillardrop_pts) + n_macro * 14.0 + n_detail * 5.0
    gorge_mask = (1.0 - smoothstep(6.5, 18.0, d_pillar)) * smoothstep(38.0, 62.0, r)
    z -= gorge_mask * 24.0

    # C. SOUTHWEST: Prismari Jagged Elemental Peaks (+20..+54m, highest watershed!)
    pr_peaks = 15.0 + smoothstep(85.0, 225.0, r) * 34.0 * (0.45 + 0.85 * (n_ridge ** 1.6)) + n_macro * 10.0
    z = z * (1.0 - w_prism * 0.95) + pr_peaks * (w_prism * 0.95)

    # D. NORTHEAST: Quandrix Fractal Stepped Coastline descending organically into Azure Bay (-14m)
    coast_r = r + n_macro * 48.0 + n_detail * 12.0
    qd_coast = 7.5 - smoothstep(118.0, 178.0, coast_r) * 21.5 + n_macro * 3.5
    qd_step = np.where(qd_coast > -2.0, np.round(qd_coast / 2.5) * 2.5 * 0.45 + qd_coast * 0.55, qd_coast)
    z = z * (1.0 - w_quand * 0.94) + qd_step * (w_quand * 0.94)

    # E. SOUTHEAST: Witherbloom Sunken Sedgemoor Bayou — sprawling organic marsh delta & hummocks!
    wb_swamp = -9.6 - smoothstep(105.0, 195.0, coast_r) * 3.2 + n_macro * 7.8 + n_detail * 2.4
    wb_hummocks = smoothstep(0.05, 0.38, n_macro + 0.08) * 6.2
    wb_final = wb_swamp + wb_hummocks
    z = z * (1.0 - w_wither * 0.96) + wb_final * (w_wither * 0.96)

    # --- 3. Organic Meandering Hydrological Network (Natural S-bends, NOT straight X spokes!) ---
    # River 1: Prismari S-curving Mountain River cascading down into Central Chasm
    riv_prism  = [(-235, -148), (-190, -155), (-155, -118), (-118, -108), (-82, -62), (-54, -46), (-36, -24)]
    # River 2: Quandrix stepped canal bending gently NE into Torus Bay
    riv_quand  = [(36, 20), (68, 32), (92, 66), (124, 78), (154, 118), (195, 165)]
    # River 3: Witherbloom wide meandering swamp outflow widening into Sedgemoor Delta
    riv_wither = [(34, -22), (66, -34), (88, -68), (122, -78), (146, -112), (188, -142)]
    # River 4: Northern arched ravine/moat beneath Silverquill Acropolis bridge
    riv_north  = [(-84, 58), (-46, 82), (0, 88), (48, 80), (90, 54)]

    d_r1 = dist_to_polyline(xx, yy, riv_prism)  + n_macro * 12.0 + n_detail * 4.5
    d_r2 = dist_to_polyline(xx, yy, riv_quand)  + n_macro * 6.0  + n_detail * 2.5
    d_r3 = dist_to_polyline(xx, yy, riv_wither) + n_macro * 16.0 + n_detail * 5.5
    d_r4 = dist_to_polyline(xx, yy, riv_north)  + n_macro * 8.0  + n_detail * 3.0

    # Widen Witherbloom bayou channel organically downstream!
    wb_width = 7.5 + smoothstep(55.0, 145.0, r) * 18.0
    m_r1 = (1.0 - smoothstep(5.5, 14.5, d_r1)) * smoothstep(32.0, 52.0, r)
    m_r2 = (1.0 - smoothstep(5.0, 12.0, d_r2)) * smoothstep(32.0, 52.0, r)
    m_r3 = (1.0 - smoothstep(wb_width, wb_width + 14.0, d_r3)) * smoothstep(34.0, 54.0, r)
    m_r4 = (1.0 - smoothstep(4.5, 11.5, d_r4)) * smoothstep(52.0, 74.0, r)

    # Carve river channels cleanly into elevation
    z = z * (1.0 - m_r1 * 0.75) + np.minimum(z, -4.5) * (m_r1 * 0.75)  # High mountain cascade
    z = z * (1.0 - m_r2 * 0.88) + (-12.2) * (m_r2 * 0.88)              # NE canal to sea
    z = z * (1.0 - m_r3 * 0.88) + (-12.5) * (m_r3 * 0.88)              # SE swamp bayou outflow
    z = z * (1.0 - m_r4 * 0.82) + (-11.5) * (m_r4 * 0.82)              # N moat beneath Silverquill bridge

    river_mask = np.clip(m_r1 + m_r2 + m_r3 + m_r4, 0.0, 1.0)

    # --- 4. CENTRAL CHASM & MONOLITHIC BIBLIOPLEX ISLAND (The Iconic Heart!) ---
    island_r = 24.0 + np.cos(ang * 4.0) * 1.8 + n_detail * 3.0
    chasm_rim_r = 49.0 + np.sin(ang * 3.0 + 0.4) * 2.8 + n_detail * 4.0

    # Deep turquoise chasm ring plunging to -13.5m
    in_chasm = smoothstep(island_r - 2.0, island_r + 4.5, r) * (1.0 - smoothstep(chasm_rim_r - 4.0, chasm_rim_r + 5.5, r))
    z = z * (1.0 - in_chasm) + (-13.5 + n_detail * 1.2) * in_chasm

    # Central Island rocky pedestal cleanly flat at +3.0m
    on_island = 1.0 - smoothstep(island_r - 4.0, island_r + 2.0, r)
    z = z * (1.0 - on_island) + (3.0 + n_detail * 0.35) * on_island

    # --- 5. Enforce Precision Flat Buildable Terraces for All Major Landmarks ---
    for _, px, py, tz, frad, brad, _ in PADS:
        d = np.hypot(xx - px, yy - py)
        w_pad = 1.0 - smoothstep(frad, frad + brad, d)
        z = z * (1.0 - w_pad) + tz * w_pad

    # --- 6. Organic Jagged Northern & Eastern Coastal Fjord Drop-off (NO circular pizza rim!) ---
    jagged_r = r + n_macro * 64.0 + n_detail * 18.0 + np.sin(ang * 5.0) * 18.0 + np.cos(ang * 9.0) * 9.0
    far_sea = smoothstep(182.0, 232.0, jagged_r) * smoothstep(-0.15, 0.65, np.sin(ang - 0.30))
    z = z * (1.0 - far_sea) + (-14.0) * far_sea

    biome_w = {
        "central": w_central,
        "silverquill": w_silver,
        "quandrix": w_quand,
        "witherbloom": w_wither,
        "prismari": w_prism,
        "lorehold": w_lore,
    }
    return z, biome_w, river_mask, gorge_mask


# ---------------------------------------------------------------------------
# Color & Image Saving Helpers
# ---------------------------------------------------------------------------
def hex_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0], dtype=np.float32)


def save_png(arr_rgb, out_path):
    h, w, _ = arr_rgb.shape
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(arr_rgb, 0.0, 1.0)
    flat = np.flipud(rgba).ravel()
    img = bpy.data.images.new(os.path.basename(out_path), width=w, height=h, alpha=False)
    img.pixels.foreach_set(flat)
    img.filepath_raw = out_path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def compute_dark_academia_relief(z, biome_w, xx, yy):
    """Paints an antique Mystical-Archive Dark-Academia shaded relief map from heightfield."""
    # Compute surface slope & hillshade from NW golden dusk-dawn sun
    dz_dy, dz_dx = np.gradient(z, (2.0 * WORLD_HALF) / z.shape[0])
    slope = np.hypot(dz_dx, dz_dy)
    nx, ny, nz = -dz_dx, -dz_dy, np.ones_like(z)
    nlen = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    nx, ny, nz = nx / nlen, ny / nlen, nz / nlen

    # Dramatic late-afternoon chiaroscuro sun from W-SW
    lx, ly, lz = -0.62, -0.45, 0.64
    shade = np.clip(nx * lx + ny * ly + nz * lz, 0.0, 1.0)
    hillshade = 0.52 + 0.62 * shade

    # Base antique highland sage-olive (muted scholarly tone, NOT bright neon green!)
    col = np.ones((*z.shape, 3), dtype=np.float32) * hex_rgb("#4d5d48")[None, None, :]

    # Blend 5 college biomes in rich Dark-Academia jewel tones!
    biome_colors = [
        (biome_w["silverquill"], hex_rgb("#9a978c")),  # Pale aged marble & charcoal bluff
        (biome_w["lorehold"],    hex_rgb("#8c4d39")),  # Sun-baked terracotta red sandstone
        (biome_w["quandrix"],    hex_rgb("#2f6b67")),  # Deep emerald-teal fractal forest
        (biome_w["witherbloom"], hex_rgb("#2a4534")),  # Moody damp Sedgemoor bog-moss
        (biome_w["prismari"],    hex_rgb("#48556b")),  # Stormy volcanic basalt crags
    ]
    for w, c in biome_colors:
        ww = np.clip(w * 0.92, 0.0, 0.92)[:, :, None]
        col = col * (1.0 - ww) + c[None, None, :] * ww

    # Steep cliff rock exposure (aged travertine/basalt cliff strata)
    cliff_w = smoothstep(0.42, 0.95, slope)[:, :, None]
    cliff_col = (
        hex_rgb("#5a5146")[None, None, :] * (1.0 - biome_w["lorehold"][:, :, None] * 0.7)
        + hex_rgb("#733b2c")[None, None, :] * (biome_w["lorehold"][:, :, None] * 0.7)
    )
    col = col * (1.0 - cliff_w * 0.78) + cliff_col * (cliff_w * 0.78)

    # Apply dramatic chiaroscuro hillshade + warm parchment ridge highlights
    col *= hillshade[:, :, None]
    peak_hl = smoothstep(26.0, 48.0, z)[:, :, None]
    col = col * (1.0 - peak_hl * 0.35) + hex_rgb("#c7b9a1")[None, None, :] * (peak_hl * 0.35)

    # Deep mystical lagoon, coastal bay & bioluminescent swamp waters below WATER_LEVEL (-9.0m)
    underwater = z < WATER_LEVEL
    depth = np.clip((WATER_LEVEL - z) / 6.0, 0.0, 1.0)
    w_shallow = hex_rgb("#357a82")
    w_deep    = hex_rgb("#16394a")
    w_swamp   = hex_rgb("#1d453b")
    water_col = w_shallow[None, None, :] * (1.0 - depth[:, :, None]) + w_deep[None, None, :] * depth[:, :, None]
    # Tint SE Witherbloom waters dark emerald-peat
    wb_wt = np.clip(biome_w["witherbloom"] * 0.85, 0.0, 0.85)[:, :, None]
    water_col = water_col * (1.0 - wb_wt) + w_swamp[None, None, :] * wb_wt
    # Soft shoreline highlight ring right at water edge
    shore = np.exp(-((z - WATER_LEVEL) / 0.55) ** 2)[:, :, None]
    col = np.where(underwater[:, :, None], water_col, col)
    col = np.clip(col + shore * hex_rgb("#8ec8c4")[None, None, :] * 0.45, 0.0, 1.0)
    return col, slope


def draw_line_on_img(img, p0, p1, color, thickness=2):
    h, w, _ = img.shape
    x0, y0 = p0
    x1, y1 = p1
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 1.5) + 1
    xs = np.linspace(x0, x1, steps).astype(int)
    ys = np.linspace(y0, y1, steps).astype(int)
    c = np.array(color, dtype=np.float32)
    for dx in range(-thickness, thickness + 1):
        for dy in range(-thickness, thickness + 1):
            if dx * dx + dy * dy <= thickness * thickness:
                xi = np.clip(xs + dx, 0, w - 1)
                yi = np.clip(ys + dy, 0, h - 1)
                img[yi, xi] = c


def draw_circle_ring(img, cx, cy, rad, color, thickness=2):
    h, w, _ = img.shape
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - cx, yy - cy)
    mask = np.abs(d - rad) <= thickness
    img[mask] = np.array(color, dtype=np.float32)


def generate_design_sheets():
    size = 1024
    # World coordinates: top of image = North (+Y), bottom = South (-Y)
    xs = np.linspace(-WORLD_HALF, WORLD_HALF, size, dtype=np.float32)
    ys = np.linspace(WORLD_HALF, -WORLD_HALF, size, dtype=np.float32)
    xx, yy = np.meshgrid(xs, ys)

    z, biome_w, river_mask, gorge_mask = evaluate_terrain(xx, yy)
    relief, slope = compute_dark_academia_relief(z, biome_w, xx, yy)

    # 1. Save Raw Normalized Heightmap (for Blender / Three.js)
    z_min, z_max = -15.0, 55.0
    h_norm = np.clip((z - z_min) / (z_max - z_min), 0.0, 1.0)
    h_rgb = np.repeat(h_norm[:, :, None], 3, axis=2)
    save_png(h_rgb, os.path.join(OUT_DIR, "terrain_heightmap.png"))

    # 2. Save Shaded Relief Biome Map
    save_png(relief, os.path.join(OUT_DIR, "terrain_biome_map.png"))

    # 3. Build 2x2 Studio Terrain Design Sheet (1024x1024 combined board!)
    p = 480
    pad = 22
    step = np.linspace(0, size - 1, p).astype(int)
    z_s = z[step[:, None], step[None, :]]
    rel_s = relief[step[:, None], step[None, :]].copy()
    slp_s = slope[step[:, None], step[None, :]]
    h_s = h_rgb[step[:, None], step[None, :]].copy()

    def w2p(wx, wy):
        px = int((wx + WORLD_HALF) / (2.0 * WORLD_HALF) * (p - 1))
        py = int((WORLD_HALF - wy) / (2.0 * WORLD_HALF) * (p - 1))
        return px, py

    # Panel 1 (Top-Left): Dark-Academia Shaded Relief + 5 Golden Torch Avenues + Waterfall Points
    p1 = rel_s.copy()
    cx, cy = w2p(0, 0)
    for deg in [90, 32, -38, -142, 146]:
        rad_a = math.radians(deg)
        ex, ey = w2p(math.cos(rad_a) * 190, math.sin(rad_a) * 190)
        draw_line_on_img(p1, (cx, cy), (ex, ey), hex_rgb("#e8be5a"), thickness=1)
    # Mark buildable pads gently in antique gold
    for _, px, py, _, frad, _, col_h in PADS:
        gx, gy = w2p(px, py)
        pr = max(4, int(frad / (2.0 * WORLD_HALF) * p))
        draw_circle_ring(p1, gx, gy, pr, hex_rgb("#f0cf78"), thickness=1)

    # Panel 2 (Top-Right): Precision Topographic Contour & Buildable Flat-Pad Engineering Map
    # Dark parchment slate bg + warm gold contour lines every 4m + teal water + bright buildable pads
    p2 = np.ones((p, p, 3), dtype=np.float32) * hex_rgb("#1a202b")[None, None, :]
    p2[z_s < WATER_LEVEL] = hex_rgb("#1c4554")
    # Highlight steep cliffs (>0.55 slope) in dusty terracotta
    p2[slp_s > 0.55] = hex_rgb("#5e3c34")
    # Topographic contour lines every 4m (gold major every 12m, muted parchment minor every 4m)
    mod4 = np.abs((z_s + 40.0) % 4.0)
    mod12 = np.abs((z_s + 40.0) % 12.0)
    minor_c = (mod4 < 0.28) & (z_s >= WATER_LEVEL)
    major_c = (mod12 < 0.36) & (z_s >= WATER_LEVEL)
    p2[minor_c] = hex_rgb("#5d6878")
    p2[major_c] = hex_rgb("#d6ae58")
    for _, px, py, _, frad, _, col_h in PADS:
        gx, gy = w2p(px, py)
        pr = max(4, int(frad / (2.0 * WORLD_HALF) * p))
        draw_circle_ring(p2, gx, gy, pr, hex_rgb(col_h), thickness=2)

    # Panel 3 (Bottom-Left): Raw Precision Heightmap + Cross-Section Cut Lines (W-E & S-N)
    p3 = h_s.copy()
    draw_line_on_img(p3, (0, p // 2), (p - 1, p // 2), hex_rgb("#e8a848"), thickness=1)  # W -> E cut
    draw_line_on_img(p3, (p // 2, 0), (p // 2, p - 1), hex_rgb("#5fd3de"), thickness=1)  # N -> S cut

    # Panel 4 (Bottom-Right): Geological Elevation Cross-Sections (Top half = W->E, Bottom half = S->N)
    p4 = np.ones((p, p, 3), dtype=np.float32) * hex_rgb("#151a24")[None, None, :]
    # Subtle horizontal elevation grid lines every 10m
    for half_idx, (prof, col_fill, col_line) in enumerate([
        (z[size // 2, step], hex_rgb("#7a5c44"), hex_rgb("#e8b658")),        # W -> E profile (Lorehold/Center/Stadium/Bay)
        (z[step[::-1], size // 2], hex_rgb("#486966"), hex_rgb("#6cd8e0")),  # S -> N profile (Commons/Center/Silverquill)
    ]):
        y_base = (p // 2 - 18) if half_idx == 0 else (p - 18)
        y_top  = 24 if half_idx == 0 else (p // 2 + 24)
        span_y = y_base - y_top
        # Water level line (-9m)
        wy = int(y_base - ((WATER_LEVEL - z_min) / (z_max - z_min)) * span_y)
        p4[wy:wy + 2, 16:p - 16] = hex_rgb("#2a6f82")
        for gx in range(p):
            zv = prof[gx]
            py_v = int(np.clip(y_base - ((zv - z_min) / (z_max - z_min)) * span_y, y_top, y_base))
            # Fill water column if terrain dips below water level
            if py_v > wy:
                p4[wy:py_v, gx] = hex_rgb("#1c4d5e")
            p4[py_v:y_base, gx] = col_fill
            p4[max(y_top, py_v - 2):py_v + 1, gx] = col_line

    # Assemble clean 2x2 studio board
    bw = p * 2 + pad * 3
    bh = p * 2 + pad * 3
    board = np.ones((bh, bw, 3), dtype=np.float32) * hex_rgb("#0f131b")[None, None, :]
    board[pad:pad + p, pad:pad + p] = p1
    board[pad:pad + p, pad * 2 + p:pad * 2 + p * 2] = p2
    board[pad * 2 + p:pad * 2 + p * 2, pad:pad + p] = p3
    board[pad * 2 + p:pad * 2 + p * 2, pad * 2 + p:pad * 2 + p * 2] = p4

    save_png(board, os.path.join(OUT_DIR, "terrain_design_sheet.png"))
    save_png(board, os.path.join(ARTIFACT_DIR, "terrain_design_sheet.png"))
    print(f"[Strixhaven] Generated 1024px heightmap, relief map & 2x2 Terrain Design Sheet -> {OUT_DIR}")


# ---------------------------------------------------------------------------
# Export Real 3D Sculpted Full-Campus Terrain Relief (.blend + Draco .glb)
# ---------------------------------------------------------------------------
def build_3d_terrain_mesh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"

    grid_n = 160
    xs = np.linspace(-WORLD_HALF, WORLD_HALF, grid_n + 1, dtype=np.float32)
    ys = np.linspace(-WORLD_HALF, WORLD_HALF, grid_n + 1, dtype=np.float32)
    xx, yy = np.meshgrid(xs, ys)
    z, biome_w, _, _ = evaluate_terrain(xx, yy)
    relief_col, _ = compute_dark_academia_relief(z, biome_w, xx, yy)

    bm = bmesh.new()
    vgrid = []
    for iy in range(grid_n + 1):
        row = []
        for ix in range(grid_n + 1):
            row.append(bm.verts.new((float(xx[iy, ix]), float(yy[iy, ix]), float(z[iy, ix]))))
        vgrid.append(row)

    for iy in range(grid_n):
        for ix in range(grid_n):
            bm.faces.new((vgrid[iy][ix], vgrid[iy][ix + 1], vgrid[iy + 1][ix + 1], vgrid[iy + 1][ix]))

    bm.normal_update()
    for f in bm.faces:
        if f.normal.z < 0.0:
            f.normal_flip()
    bm.normal_update()

    mesh = bpy.data.meshes.new("Strixhaven_Full_Terrain")
    bm.to_mesh(mesh)
    bm.free()

    for p in mesh.polygons:
        p.use_smooth = True

    # Bake Dark-Academia biome colors directly into vertex colors (sRGB -> linear)
    def s2l(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    attr = mesh.color_attributes.new(name="Col", type="BYTE_COLOR", domain="CORNER")
    mesh.color_attributes.active_color = attr
    verts = mesh.vertices
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            vi = mesh.loops[li].vertex_index
            iy, ix = divmod(vi, grid_n + 1)
            c = relief_col[iy, ix]
            attr.data[li].color = (s2l(float(c[0])), s2l(float(c[1])), s2l(float(c[2])), 1.0)

    mat = bpy.data.materials.new("Mat_Terrain_Relief")
    if hasattr(mat, "use_nodes") and not mat.use_nodes:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    vcol = nt.nodes.new("ShaderNodeVertexColor")
    vcol.layer_name = "Col"
    bsdf.inputs["Roughness"].default_value = 0.90
    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    obj = bpy.data.objects.new("Strixhaven_Full_Terrain", mesh)
    obj.data.materials.append(mat)
    scene.collection.objects.link(obj)

    # Add water plane at WATER_LEVEL (-9.0m)
    bm_w = bmesh.new()
    bmesh.ops.create_grid(bm_w, x_segments=1, y_segments=1, size=WORLD_HALF)
    w_mesh = bpy.data.meshes.new("Hydrology_Water_Plane")
    bm_w.to_mesh(w_mesh)
    bm_w.free()
    w_obj = bpy.data.objects.new("Hydrology_Water_Plane", w_mesh)
    w_obj.location = (0, 0, WATER_LEVEL)
    scene.collection.objects.link(w_obj)

    # Add buildable pad anchor empties so Three.js & Blender share exact landmark coordinates
    for name, px, py, tz, frad, _, _ in PADS:
        e = bpy.data.objects.new(f"PAD_{name}", None)
        e.location = (px, py, tz)
        e.empty_display_size = frad
        e.empty_display_type = "CIRCLE"
        scene.collection.objects.link(e)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    export_kwargs = dict(
        filepath=GLB_OUT,
        export_format="GLB",
        use_selection=False,
        export_apply=True,
        export_yup=True,
    )
    try:
        bpy.ops.export_scene.gltf(**export_kwargs, export_draco_mesh_compression_enable=True)
    except TypeError:
        bpy.ops.export_scene.gltf(**export_kwargs)

    print(f"[Strixhaven] Saved 3D Full Terrain -> {BLEND_OUT} & {GLB_OUT}")


def main():
    generate_design_sheets()
    build_3d_terrain_mesh()


if __name__ == "__main__":
    main()
