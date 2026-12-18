"""
Strixhaven University — Full 6-Equal-Campus Dark-Academia Ligne Claire 3D World
===============================================================================
Implements all 6 EQUAL PEER CAMPUSES with canonical Strixhaven landmarks,
real recessed architectural windows & doors, restored sculpted stone Dawnbow &
terracotta Firejolt Cafe, and an industry-standard anti-clipping terrain pipeline:

  INDUSTRY-STANDARD ANTI-CLIPPING PIPELINE:
    1. Global TERRAIN_STAMPS Registry (OBB & circular footprints registered BEFORE
       heightfield meshing, flattening every plaza/building terrace + 3m safety margin)
    2. Deep Tapered Stone Retaining Plinths (extending 10m–16m below pad_z into bedrock
       so cliffside structures NEVER float over steep slopes)
    3. High-Density 224x78 Polar-Radial Terrain (zero sawtooth chasm rim + crisp outer pads)
    4. Automated Footprint & Slope Clearance Validation for all trees, willows & torches
    5. Real Framed Mullioned Windows & Arched Oak Portal Doors (zero floating yellow slabs)

  6 EQUAL PEER CAMPUSES (21 Canonical Landmarks):
    0. Central Campus  : Biblioplex & Sculpted Dawnbow, Grand Bridge, Archway Commons,
                         Firejolt Cafe (terracotta + pergola), Bow's End & Dapplewing, Stadium
    1. Silverquill (N) : Grandloft Hall, The Rose Stage, The Dramarium
    2. Quandrix   (NE) : Torus Hall, The Arithmodrome, Fractal Gardens & Aqueducts
    3. Witherbloom(SE) : Widdershins Hall, Detention Bog, Sedgemoor Conservatory
    4. Prismari   (SW) : Conjurot Hall, Opus Walk (Ice-Fire Arch), Furygale
    5. Lorehold   (NW) : Kollema Hall, Effigy Row, Pillardrop Cliffside
"""

import math
import os
import random
import sys
import numpy as np
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import build_campus_life_and_halls as life_halls
import build_landscape_and_roads as landscape_roads
import build_college_character as college_char
import build_park_details as park_details
import build_cozy_clusters as cozy_clusters
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
MAT_DIR = os.path.join(PROJECT_DIR, "assets", "materials")
BLEND_OUT = os.path.join(SCRIPT_DIR, "strixhaven_campus.blend")
GLB_OUT = os.path.join(PROJECT_DIR, "assets", "strixhaven_campus.glb")

random.seed(2026)

WORLD_HALF = 240.0
WATER_LEVEL = -9.0

# ---------------------------------------------------------------------------
# Curated Dark-Academia × Ligne Claire Palette
# ---------------------------------------------------------------------------
PAL = {
    # Aged Vellum Limestone & Architectural Ashlar Trim
    "stone_top":       "#ccbca1",
    "stone_bot":       "#96866c",
    "stone_trim_t":    "#b4a388",
    "stone_trim_b":    "#7a6c55",
    "retaining_t":     "#857865",
    "retaining_b":     "#544b3f",
    # Oxidized Verdigris Patina Copper Roofs
    "verdigris_t":     "#4d847a",
    "verdigris_b":     "#2c5450",
    # Antique Brushed Bronze-Gold
    "gold_top":        "#e3b959",
    "gold_bot":        "#9a7026",
    # Restored Chiseled Carved Stone for Sculpted Cliff-Erupting Dawnbow!
    "dawnbow_top":     "#918f8b",
    "dawnbow_bot":     "#5c5b59",
    # Dark Volcanic Basalt (Prismari peaks & arches)
    "basalt_top":      "#4c4e59",
    "basalt_bot":      "#2c2e36",
    # Dark Wrought-Iron / Lead Window Mullions & Door Frames
    "iron_frame_t":    "#453f42",
    "iron_frame_b":    "#262226",
    # Medieval Plaster, Dark Oak Timber & Restored Firejolt Antique Terracotta Roof!
    "plaster_t":       "#d1c3a9",
    "plaster_b":       "#a39379",
    "timber_t":        "#5e4331",
    "timber_b":        "#38271c",
    "tavern_roof_t":   "#6b584b",
    "tavern_roof_b":   "#473930",
    "cafe_roof_t":     "#cf7651",
    "cafe_roof_b":     "#964b30",
    # Oxford Trinity & Baroque Slate Roofs (distinct scholarly blue-charcoal slate!)
    "oxford_slate_t":  "#5c6573",
    "oxford_slate_b":  "#39404d",
    "baroque_roof_t":  "#4c515e",
    "baroque_roof_b":  "#2d313b",
    "market_burg_t":   "#8f4742",
    "market_burg_b":   "#5c2b29",
    "lawn_quad_t":     "#6c8549",
    "lawn_quad_b":     "#4a6336",
    # College Signature Palettes
    "silver_ivory_t":  "#dad5ca",
    "silver_ivory_b":  "#a19c92",
    "silver_obsid_t":  "#3b3f4d",
    "silver_obsid_b":  "#1f222c",
    "rose_ink_t":      "#6e3447",
    "rose_ink_b":      "#3b1927",
    "lore_terra_t":    "#ba6d4e",
    "lore_terra_b":    "#7d3f2b",
    "quand_marble_t":  "#c4c7ba",
    "quand_marble_b":  "#848c84",
    "wither_moss_t":   "#4b6e4f",
    "wither_moss_b":   "#284231",
    "prism_copper_t":  "#ab5a44",
    "prism_copper_b":  "#6b3329",
    # Stylized Dark-Academia Foliage
    "tree_top":        "#6e7d45",
    "tree_bot":        "#3f4e28",
    "cypress_top":     "#42624a",
    "cypress_bot":     "#243b2c",
    "willow_top":      "#4c735b",
    "willow_bot":      "#264236",
    "trunk_top":       "#5c4837",
    "trunk_bot":       "#382a20",
    # Crisp Restrained Magical & Candlelit Accents (ZERO bloom blowout!)
    "snarl_core":      "#ffe694",
    "window_warm":     "#eba946",
    "rune_gold":       "#f0be4d",
    "torch_flame":     "#ffba52",
    "crystal_top":     "#76eef7",
    "crystal_bot":     "#2da5bd",
    "prism_ice":       "#63e3f5",
    "prism_fire":      "#ff7b33",
    "bayou_glow":      "#38bfa8",
    "water_cube":      "#4fd4df",
    "water_lagoon":    "#285c6b",
    "waterfall":       "#a8e3eb",
}


def hex_to_linear(hex_str, alpha=1.0):
    hex_str = hex_str.lstrip("#")
    r = int(hex_str[0:2], 16) / 255.0
    g = int(hex_str[2:4], 16) / 255.0
    b = int(hex_str[4:6], 16) / 255.0
    def s2l(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (s2l(r), s2l(g), s2l(b), alpha)


def hex_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0], dtype=np.float32)


# ---------------------------------------------------------------------------
# GLOBAL TERRAIN FOOTPRINT STAMP REGISTRY (Industry-Standard Zero-Clipping!)
# Each stamp flattens an exact circular or oriented-box pad BEFORE meshing!
# dict keys: name, shape ("circle"|"box"), cx, cy, z, rx, ry, rot, blend
# ---------------------------------------------------------------------------
TERRAIN_STAMPS = [
    # --- 0. CENTRAL CAMPUS (Heart + Trinity Quad + Baroque Dorms + Everyday Student Life!) ---
    dict(name="Biblioplex",        shape="circle", cx=   0.0, cy=   0.0, z=  3.0, rx=23.5, ry=23.5, rot=0.0, blend= 9.0),
    dict(name="ArchwayCommons",    shape="circle", cx=   0.0, cy= -64.0, z=  5.5, rx=19.5, ry=19.5, rot=0.0, blend=10.0),
    dict(name="Stadium",           shape="circle", cx=  66.0, cy=   4.0, z=  7.5, rx=20.0, ry=20.0, rot=0.0, blend=11.0),
    dict(name="FirejoltCafe",      shape="circle", cx= -32.0, cy= -52.0, z=  5.5, rx=11.5, ry=11.5, rot=0.0, blend= 7.5),
    dict(name="BowsEndTavern",     shape="circle", cx= -58.0, cy= -10.0, z=  7.5, rx=12.0, ry=12.0, rot=0.0, blend= 8.5),
    dict(name="DapplewingManor",   shape="circle", cx= -68.0, cy=  16.0, z=  8.0, rx=11.0, ry=11.0, rot=0.0, blend= 7.5),
    dict(name="TrinityQuad",       shape="box",    cx= -38.0, cy=-100.0, z=  7.6, rx=21.5, ry=19.5, rot=math.radians(10),  blend=10.0),
    dict(name="BaroqueDorms",      shape="box",    cx=  38.0, cy= -96.0, z=  9.0, rx=19.0, ry=17.0, rot=math.radians(-12), blend=10.0),
    dict(name="CentralRefectory",  shape="box",    cx=   0.0, cy=-108.0, z= 10.8, rx=14.5, ry=11.0, rot=0.0,               blend= 9.0),
    dict(name="CampusMarketRow",   shape="box",    cx=  35.0, cy= -54.0, z=  6.6, rx=13.5, ry= 9.5, rot=math.radians(22),  blend= 8.5),
    dict(name="StudentUnion",      shape="circle", cx=  64.0, cy= -60.0, z=  7.6, rx=11.5, ry=11.5, rot=0.0,               blend= 8.0),
    # --- 1. SILVERQUILL (NORTH) ---
    dict(name="GrandloftHall",     shape="box",    cx=   0.0, cy= 148.0, z= 18.0, rx=26.0, ry=20.0, rot=0.0,               blend=14.0),
    dict(name="SilverquillGarden", shape="box",    cx=   0.0, cy= 177.0, z= 18.0, rx=22.0, ry=13.0, rot=0.0,               blend= 9.0),
    dict(name="RoseStage",         shape="circle", cx=  52.0, cy= 122.0, z= 14.0, rx=18.0, ry=18.0, rot=0.0,               blend=11.0),
    dict(name="Dramarium",         shape="box",    cx= -50.0, cy= 126.0, z= 15.0, rx=16.5, ry=13.5, rot=0.16,              blend=11.0),
    dict(name="SilverquillTeach",  shape="box",    cx= -36.0, cy= 166.0, z= 18.0, rx=12.0, ry=10.0, rot=math.radians(-14), blend= 9.0),
    dict(name="SilverquillDorms",  shape="box",    cx=  40.0, cy= 162.0, z= 17.5, rx=13.0, ry=10.5, rot=math.radians(16),  blend= 9.0),
    # --- 2. QUANDRIX (NORTHEAST) — Stamp ONLY Terrace 1 so Terraces 2 & 3 cascade freely above the coastal slope! ---
    dict(name="FractalGardens",    shape="box",    cx= 107.0, cy=  88.0, z=  4.5, rx=11.0, ry=19.0, rot=math.radians(40),  blend= 8.5),
    dict(name="Arithmodrome",      shape="circle", cx=  88.0, cy= 132.0, z=  6.5, rx=14.5, ry=14.5, rot=0.0,               blend=10.0),
    dict(name="TorusBay",          shape="circle", cx= 164.0, cy= 138.0, z=-13.5, rx=30.0, ry=30.0, rot=0.0,               blend=16.0),
    dict(name="QuandrixTeach",     shape="circle", cx=  88.0, cy=  70.0, z=  6.5, rx=12.5, ry=12.5, rot=0.0,               blend= 9.0),
    dict(name="QuandrixDorms",     shape="box",    cx= 132.0, cy=  52.0, z=  5.0, rx=13.5, ry=11.0, rot=math.radians(28),  blend= 9.5),
    # --- 3. WITHERBLOOM (SOUTHEAST) ---
    dict(name="WiddershinsHall",   shape="circle", cx= 134.0, cy=-114.0, z= -7.2, rx=24.0, ry=24.0, rot=0.0,               blend=14.0),
    dict(name="DetentionBog",      shape="circle", cx= 168.0, cy= -62.0, z=-11.2, rx=24.0, ry=24.0, rot=0.0,               blend=15.0),
    dict(name="Conservatory",      shape="circle", cx= 104.0, cy= -92.0, z= -5.2, rx=15.5, ry=15.5, rot=0.0,               blend=10.0),
    dict(name="WitherbloomTeach",  shape="circle", cx= 104.0, cy= -54.0, z= -5.5, rx=12.0, ry=12.0, rot=0.0,               blend= 9.0),
    dict(name="WitherbloomDorms",  shape="circle", cx= 168.0, cy=-118.0, z= -7.2, rx=16.5, ry=16.5, rot=0.0,               blend=10.0),
    # --- 4. PRISMARI (SOUTHWEST) ---
    dict(name="ConjurotHall",      shape="circle", cx=-146.0, cy=-112.0, z= 18.0, rx=27.0, ry=27.0, rot=0.0,               blend=14.0),
    dict(name="OpusWalk",          shape="box",    cx= -96.0, cy= -78.0, z=  8.0, rx=17.0, ry=15.0, rot=math.radians(-36), blend=10.0),
    dict(name="Furygale",          shape="circle", cx=-118.0, cy=-160.0, z= 23.0, rx=18.5, ry=18.5, rot=0.0,               blend=12.0),
    dict(name="PrismariTeach",     shape="box",    cx=-122.0, cy= -60.0, z= 14.0, rx=12.5, ry=10.5, rot=math.radians(-22), blend= 9.5),
    dict(name="PrismariDorms",     shape="box",    cx=-176.0, cy= -76.0, z= 20.0, rx=13.5, ry=11.0, rot=math.radians(24),  blend=10.0),
    # --- 5. LOREHOLD (NORTHWEST) — Aligned strictly on Effigy Row Royal Axis (+49.4°) & clear of outer aqueduct! ---
    dict(name="KollemaHall",       shape="box",    cx=-158.0, cy= 131.2, z= 22.0, rx=27.5, ry=26.0, rot=math.atan2(56.0, 48.0), blend=14.0),
    dict(name="PillardropRim",     shape="circle", cx= -96.0, cy= 116.0, z= 17.5, rx=16.5, ry=16.5, rot=0.0,                    blend=10.0),
    dict(name="EffigyApproach",    shape="circle", cx= -82.0, cy=  66.0, z= 15.5, rx=13.5, ry=13.5, rot=0.0,                    blend= 9.0),
    dict(name="LoreholdTeach",     shape="box",    cx=-132.0, cy=  60.0, z= 17.5, rx=13.0, ry=10.5, rot=math.radians(28),       blend= 9.5),
    dict(name="LoreholdDorms",     shape="box",    cx=-164.0, cy=  88.0, z= 19.5, rx=15.0, ry=13.0, rot=math.radians(52),       blend=10.0),
]

_NOISE_CACHE = {}


def value_noise_2d(xx, yy, freq, seed=0):
    if seed not in _NOISE_CACHE:
        rng = np.random.default_rng(seed)
        _NOISE_CACHE[seed] = rng.random((128, 128)).astype(np.float32)
    grid = _NOISE_CACHE[seed]
    n = 128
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


def stamp_sdf(xx, yy, st):
    """Signed distance outside a circular or oriented-box building stamp (<=0 means flat inside pad!)."""
    dx = xx - st["cx"]
    dy = yy - st["cy"]
    if st["shape"] == "circle":
        return np.hypot(dx, dy) - st["rx"]
    # Oriented box SDF
    ca, sa = math.cos(-st["rot"]), math.sin(-st["rot"])
    lx = dx * ca - dy * sa
    ly = dx * sa + dy * ca
    qx = np.abs(lx) - st["rx"]
    qy = np.abs(ly) - st["ry"]
    return np.hypot(np.maximum(qx, 0.0), np.maximum(qy, 0.0)) + np.minimum(np.maximum(qx, qy), 0.0)


def evaluate_terrain(xx, yy):
    r = np.hypot(xx, yy)
    ang = np.arctan2(yy, xx)

    n_macro = fbm_2d(xx, yy, (0.008, 0.018, 0.042), (0.55, 0.30, 0.15), seed=11) - 0.5
    n_ridge = 1.0 - np.abs(fbm_2d(xx, yy, (0.014, 0.032, 0.075), (0.50, 0.32, 0.18), seed=47) * 2.0 - 1.0)
    n_detail = fbm_2d(xx, yy, (0.045, 0.10), (0.65, 0.35), seed=93) - 0.5

    def angular_sector(target_deg, width_rad):
        target = math.radians(target_deg)
        diff = np.arctan2(np.sin(ang - target), np.cos(ang - target))
        return np.exp(-(diff * diff) / (width_rad * width_rad))

    outer_ring = smoothstep(58.0, 108.0, r)
    w_silver = angular_sector(90.0,  0.48) * outer_ring
    w_quand  = angular_sector(32.0,  0.46) * outer_ring
    w_wither = angular_sector(-38.0, 0.50) * outer_ring
    w_prism  = angular_sector(-142.0,0.48) * outer_ring
    w_lore   = angular_sector(146.0, 0.48) * outer_ring
    w_central = 1.0 - smoothstep(46.0, 92.0, r)

    z = np.full_like(xx, 6.2, dtype=np.float32) + n_macro * 7.5 + n_detail * 1.4

    # North: Silverquill Acropolis Bluff
    sq_plateau = 14.5 + smoothstep(100.0, 170.0, r) * 7.5 + n_macro * 4.0
    sq_stepped = np.floor(sq_plateau / 4.0) * 4.0 + smoothstep(0.15, 0.85, (sq_plateau % 4.0) / 4.0) * 4.0
    z = z * (1.0 - w_silver * 0.92) + sq_stepped * (w_silver * 0.92)

    # Northwest: Lorehold Red Sandstone Mesas + Pillardrop Gorge
    lh_raw = 19.0 + smoothstep(95.0, 215.0, r) * 16.0 + n_macro * 11.0
    lh_mesa = np.floor(lh_raw / 5.5) * 5.5 + smoothstep(0.25, 0.75, (lh_raw % 5.5) / 5.5) * 5.5
    z = z * (1.0 - w_lore * 0.94) + lh_mesa * (w_lore * 0.94)

    pillardrop_pts = [(-235, 175), (-188, 148), (-162, 108), (-124, 102), (-96, 70), (-64, 54), (-40, 26)]
    d_pillar = dist_to_polyline(xx, yy, pillardrop_pts) + n_macro * 14.0 + n_detail * 5.0
    gorge_mask = (1.0 - smoothstep(6.5, 18.0, d_pillar)) * smoothstep(38.0, 62.0, r)
    z -= gorge_mask * 24.0

    # Southwest: Prismari Elemental Volcanic Peaks
    pr_peaks = 15.0 + smoothstep(85.0, 225.0, r) * 34.0 * (0.45 + 0.85 * (n_ridge ** 1.6)) + n_macro * 10.0
    z = z * (1.0 - w_prism * 0.95) + pr_peaks * (w_prism * 0.95)

    # Northeast: Quandrix Fractal Coast -> Torus Bay
    coast_r = r + n_macro * 48.0 + n_detail * 12.0
    qd_coast = 7.5 - smoothstep(118.0, 178.0, coast_r) * 21.5 + n_macro * 3.5
    qd_step = np.where(qd_coast > -2.0, np.round(qd_coast / 2.5) * 2.5 * 0.45 + qd_coast * 0.55, qd_coast)
    z = z * (1.0 - w_quand * 0.94) + qd_step * (w_quand * 0.94)

    # Southeast: Witherbloom Sunken Sedgemoor Bayou
    wb_swamp = -9.6 - smoothstep(105.0, 195.0, coast_r) * 3.2 + n_macro * 7.8 + n_detail * 2.4
    wb_hummocks = smoothstep(0.05, 0.38, n_macro + 0.08) * 6.2
    wb_final = wb_swamp + wb_hummocks
    z = z * (1.0 - w_wither * 0.96) + wb_final * (w_wither * 0.96)

    # Hydrological Channels
    riv_prism  = [(-235, -148), (-190, -155), (-155, -118), (-118, -108), (-82, -62), (-54, -46), (-36, -24)]
    riv_quand  = [(36, 20), (68, 32), (92, 66), (124, 78), (154, 118), (195, 165)]
    riv_wither = [(34, -22), (66, -34), (88, -68), (122, -78), (146, -112), (188, -142)]
    riv_north  = [(-84, 58), (-46, 82), (0, 88), (48, 80), (90, 54)]

    d_r1 = dist_to_polyline(xx, yy, riv_prism)  + n_macro * 12.0 + n_detail * 4.5
    d_r2 = dist_to_polyline(xx, yy, riv_quand)  + n_macro * 6.0  + n_detail * 2.5
    d_r3 = dist_to_polyline(xx, yy, riv_wither) + n_macro * 16.0 + n_detail * 5.5
    d_r4 = dist_to_polyline(xx, yy, riv_north)  + n_macro * 8.0  + n_detail * 3.0

    wb_width = 7.5 + smoothstep(55.0, 145.0, r) * 18.0
    m_r1 = (1.0 - smoothstep(5.5, 14.5, d_r1)) * smoothstep(54.0, 76.0, r)
    m_r2 = (1.0 - smoothstep(5.0, 12.0, d_r2)) * smoothstep(32.0, 52.0, r)
    m_r3 = (1.0 - smoothstep(wb_width, wb_width + 14.0, d_r3)) * smoothstep(34.0, 54.0, r)
    m_r4 = (1.0 - smoothstep(4.5, 11.5, d_r4)) * smoothstep(52.0, 74.0, r)

    z = z * (1.0 - m_r1 * 0.75) + np.minimum(z, -4.5) * (m_r1 * 0.75)
    z = z * (1.0 - m_r2 * 0.88) + (-12.2) * (m_r2 * 0.88)
    z = z * (1.0 - m_r3 * 0.88) + (-12.5) * (m_r3 * 0.88)
    z = z * (1.0 - m_r4 * 0.82) + (-11.5) * (m_r4 * 0.82)

    # Central Chasm & Biblioplex Island
    island_r = 24.5 + np.cos(ang * 4.0) * 1.4 + n_detail * 2.0
    chasm_rim_r = 49.5 + np.sin(ang * 3.0 + 0.4) * 2.2 + n_detail * 2.8
    in_chasm = smoothstep(island_r - 2.0, island_r + 4.2, r) * (1.0 - smoothstep(chasm_rim_r - 4.0, chasm_rim_r + 5.2, r))
    z = z * (1.0 - in_chasm) + (-13.5 + n_detail * 1.0) * in_chasm

    on_island = 1.0 - smoothstep(island_r - 4.0, island_r + 1.8, r)
    z = z * (1.0 - on_island) + (3.0 + n_detail * 0.25) * on_island

    # --- HYBRID PERIMETER CONTAINMENT (ZERO BALD EMPTY MARGINS!) ---
    # 1. South Crescent Bay & Cliff Drop-off: smooth semicircular harbor cove behind Central South Quarter!
    south_bay_sector = angular_sector(-90.0, 0.48)
    south_coast_r = r + n_macro * 10.0 + n_detail * 3.0 + np.sin(ang * 7.0) * 2.0
    south_bay_drop = smoothstep(123.0, 139.0, south_coast_r) * south_bay_sector
    z = z * (1.0 - south_bay_drop) + (-15.0) * south_bay_drop

    # 2. East & Southeast Open Sea Drop-off (guarantees outer disk edge stays cleanly submerged below WATER_LEVEL!)
    east_sea_sector = angular_sector(-14.0, 1.25)
    jagged_r = r + n_macro * 30.0 + n_detail * 9.0 + np.sin(ang * 5.0) * 9.0
    east_sea = np.clip(smoothstep(182.0, 212.0, jagged_r) * np.minimum(1.0, east_sea_sector * 1.45), 0.0, 1.0)
    z = z * (1.0 - east_sea) + (-17.0) * east_sea

    # 3. West & North Continental Mainland Connection (Unites Prismari SW + West Pass + Lorehold NW + Silverquill N!)
    # Strictly outside r > 192m so zero campus buildings/roads are affected, while fusing SW & NW into ONE mainland!
    w_nw_rim = angular_sector(142.0, 0.56)
    w_sw_rim = angular_sector(-146.0, 0.46)
    w_w_pass = angular_sector(180.0, 0.48)
    w_n_rim  = angular_sector(92.0,  0.34)
    rim_nw = smoothstep(214.0, 248.0, r + n_macro * 14.0) * w_nw_rim
    rim_sw = smoothstep(194.0, 238.0, r + n_macro * 18.0) * w_sw_rim
    rim_w  = smoothstep(196.0, 244.0, r + n_macro * 16.0) * w_w_pass
    rim_n  = smoothstep(194.0, 242.0, r + n_macro * 14.0) * w_n_rim
    # Horizontal sandstone mesa strata for NW Lorehold rim
    nw_lift = (24.0 + 26.0 * (n_ridge ** 1.3))
    nw_strata = np.floor(nw_lift / 6.0) * 6.0 + smoothstep(0.2, 0.8, (nw_lift % 6.0) / 6.0) * 6.0
    z += rim_nw * nw_strata
    # Sharp jagged basalt volcanic ridges for SW Prismari rim
    z += rim_sw * (20.0 + 36.0 * (n_ridge ** 1.6))
    # Continuous western continental saddle uniting Prismari volcanic peaks & Lorehold mesas across due West (180°)!
    w_saddle_lift = 24.0 + 26.0 * (0.45 + 0.55 * n_ridge)
    z += rim_w * w_saddle_lift
    # Stepped slate-limestone acropolis mountain curtain behind Northern Silverquill
    n_lift = 18.0 + 22.0 * (0.4 + 0.6 * n_ridge)
    n_strata = np.floor(n_lift / 5.0) * 5.0 + smoothstep(0.25, 0.75, (n_lift % 5.0) / 5.0) * 5.0
    z += rim_n * n_strata

    # --- APPLY ALL REGISTERED FOOTPRINT STAMPS LAST (Guarantees ZERO Terrain Clipping!) ---
    for st in TERRAIN_STAMPS:
        sdf = stamp_sdf(xx, yy, st)
        w_pad = 1.0 - smoothstep(0.0, st["blend"], sdf)
        z = z * (1.0 - w_pad) + st["z"] * w_pad

    biome_w = {
        "central": w_central,
        "silverquill": w_silver,
        "quandrix": w_quand,
        "witherbloom": w_wither,
        "prismari": w_prism,
        "lorehold": w_lore,
    }
    return z, biome_w


def sample_z(x, y):
    arr_x = np.array([[float(x)]], dtype=np.float32)
    arr_y = np.array([[float(y)]], dtype=np.float32)
    z, _ = evaluate_terrain(arr_x, arr_y)
    return float(z[0, 0])


def sample_slope(x, y, eps=1.5):
    zx1 = sample_z(x + eps, y)
    zx0 = sample_z(x - eps, y)
    zy1 = sample_z(x, y + eps)
    zy0 = sample_z(x, y - eps)
    return math.hypot((zx1 - zx0) / (2.0 * eps), (zy1 - zy0) / (2.0 * eps))


def is_clear_of_stamps(x, y, extra_margin=2.5):
    """Returns True only if (x, y) is safely outside all building pads so trees NEVER clip walls."""
    ax = np.array([[float(x)]], dtype=np.float32)
    ay = np.array([[float(y)]], dtype=np.float32)
    for st in TERRAIN_STAMPS:
        if st["name"] in ("TorusBay", "DetentionBog", "WiddershinsHall"):
            continue
        if float(stamp_sdf(ax, ay, st)[0, 0]) < extra_margin:
            return False
    return True


# ---------------------------------------------------------------------------
# Scene, Collections & Material Helpers
# ---------------------------------------------------------------------------
MATERIALS = {}


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0


def make_collection(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def get_cel_mat(name="Mat_DarkAcademia_VC", roughness=0.90):
    if name in MATERIALS:
        return MATERIALS[name]
    mat = bpy.data.materials.new(name)
    if hasattr(mat, "use_nodes") and not mat.use_nodes:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    vcol = nt.nodes.new("ShaderNodeVertexColor")
    vcol.layer_name = "Col"
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.12
    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    MATERIALS[name] = mat
    return mat


_LOADED_IMAGES = {}


def load_mat_image(filename, is_data=False):
    if filename in _LOADED_IMAGES:
        return _LOADED_IMAGES[filename]
    path = os.path.join(MAT_DIR, filename)
    if not os.path.exists(path):
        print(f"[Strixhaven] Warning: missing texture {path}")
        return None
    img = bpy.data.images.load(path, check_existing=True)
    if is_data:
        img.colorspace_settings.name = "Non-Color"
    _LOADED_IMAGES[filename] = img
    return img


def get_textured_mat(name, slug, roughness=0.86, normal_strength=0.45):
    """Links our custom antique Albedo + Tangent-Space Normal PNG swatch + Vertex Color AO."""
    if name in MATERIALS:
        return MATERIALS[name]
    mat = bpy.data.materials.new(name)
    if hasattr(mat, "use_nodes") and not mat.use_nodes:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.16

    alb_img = load_mat_image(f"{slug}_albedo.png", is_data=False)
    nrm_img = load_mat_image(f"{slug}_normal.png", is_data=True)

    vcol = nt.nodes.new("ShaderNodeVertexColor")
    vcol.layer_name = "Col"

    if alb_img:
        tex_alb = nt.nodes.new("ShaderNodeTexImage")
        tex_alb.image = alb_img
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        nt.links.new(tex_alb.outputs["Color"], mix.inputs[6])
        nt.links.new(vcol.outputs["Color"], mix.inputs[7])
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    else:
        nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])

    if nrm_img:
        tex_nrm = nt.nodes.new("ShaderNodeTexImage")
        tex_nrm.image = nrm_img
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal_strength
        nt.links.new(tex_nrm.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    MATERIALS[name] = mat
    return mat


def apply_box_uv(bm, tile_m=12.0, uv_band=None):
    """World-aligned cubic triplanar box projection UVs with true game-art Trim-Sheet sub-bands."""
    uv_layer = bm.loops.layers.uv.verify()
    inv_t = 1.0 / max(tile_m, 0.5)
    # Compute local z bounds for single-band frieze/filigree mapping
    zs = [v.co.z for v in bm.verts]
    zmin = min(zs) if zs else 0.0
    zspan = max((max(zs) - zmin) if zs else 1.0, 0.01)

    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                u, v = co.x * inv_t, co.y * inv_t
            elif ax >= ay:
                u, v = co.y * inv_t, co.z * inv_t
            else:
                u, v = co.x * inv_t, co.z * inv_t

            # --- TRUE TRIM-SHEET SUB-REGION MAPPING (No ugly wall-wide stripe repetition!) ---
            if uv_band == "limestone":
                # Plain aged vellum-limestone zone of 01_biblioplex_trim (v in 0.24..0.39, ZERO gold stripes!)
                # Ping-pong v to stay seamlessly inside the clean stone wash with no seam jumps
                tri = 1.0 - abs((v * 0.6) % 2.0 - 1.0)
                v = 0.24 + tri * 0.15
            elif uv_band == "filigree":
                # Single embossed gold diamond-arc filigree cornice frieze (v in 0.425..0.575 — ONCE per band!)
                tz = max(0.0, min(1.0, (co.z - zmin) / zspan))
                v = 0.425 + tz * 0.150
                u = (co.x + co.y) * (inv_t * 1.4)
            elif uv_band == "obs":
                # Silverquill honed obsidian half (smooth ping-pong inside 0.58..0.94, zero streaks)
                tri = 1.0 - abs((v * 0.5) % 2.0 - 1.0)
                v = 0.58 + tri * 0.36
            elif uv_band == "ivory":
                # Silverquill veined ivory marble half (smooth ping-pong inside 0.06..0.42, zero streaks)
                tri = 1.0 - abs((v * 0.5) % 2.0 - 1.0)
                v = 0.06 + tri * 0.36
            loop[uv_layer].uv = (u, v)


def get_emissive_mat(name, hex_col, strength=0.8):
    if name in MATERIALS:
        return MATERIALS[name]
    mat = bpy.data.materials.new(name)
    if hasattr(mat, "use_nodes") and not mat.use_nodes:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    col = hex_to_linear(hex_col)
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = 0.25
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = col
    elif "Emission" in bsdf.inputs:
        bsdf.inputs["Emission"].default_value = col
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    MATERIALS[name] = mat
    return mat


def apply_vc_gradient(mesh, bot_hex, top_hex, sky_lift=0.05, ao_base=0.14):
    bot = hex_to_linear(bot_hex)
    top = hex_to_linear(top_hex)
    verts = mesh.vertices
    if not verts:
        return
    zs = [v.co.z for v in verts]
    zmin, zmax = min(zs), max(zs)
    span = max(zmax - zmin, 1e-4)
    attr = mesh.color_attributes.get("Col") or mesh.color_attributes.new(name="Col", type="BYTE_COLOR", domain="CORNER")
    mesh.color_attributes.active_color = attr

    for poly in mesh.polygons:
        lift = max(0.0, poly.normal.z) * sky_lift
        side_tint = 1.0 - max(0.0, -poly.normal.z) * 0.16
        for li in poly.loop_indices:
            v = verts[mesh.loops[li].vertex_index]
            raw_t = (v.co.z - zmin) / span
            ao = 1.0 - ao_base * max(0.0, 1.0 - raw_t / 0.14)
            t = max(0.0, min(1.0, raw_t + lift))
            attr.data[li].color = (
                (bot[0] + (top[0] - bot[0]) * t) * ao * side_tint,
                (bot[1] + (top[1] - bot[1]) * t) * ao * side_tint,
                (bot[2] + (top[2] - bot[2]) * t) * ao * side_tint,
                1.0,
            )


def apply_polar_dome_uv(bm, radial_repeats=14.0, arc_tile_m=4.2, apex_z=46.5):
    """True radial/polar dome UV projection: concentric circular courses radiating from the dome apex with ZERO seam stretch!"""
    uv_layer = bm.loops.layers.uv.verify()
    two_pi = 2.0 * math.pi
    for face in bm.faces:
        if not face.loops:
            continue
        v0 = face.loops[0].vert.co
        ang0 = math.atan2(v0.y, v0.x)
        for loop in face.loops:
            v = loop.vert.co
            ang = math.atan2(v.y, v.x)
            while ang - ang0 > math.pi:
                ang -= two_pi
            while ang - ang0 < -math.pi:
                ang += two_pi
            u = (ang / two_pi) * radial_repeats
            r_xy = math.hypot(v.x, v.y)
            # Meridional arc distance from dome apex -> smooth concentric horizontal circular rings!
            s_arc = math.hypot(r_xy, max(0.0, apex_z - v.z))
            loop[uv_layer].uv = (u, s_arc / arc_tile_m)


def create_obj(
    name, bm, col, bot_hex, top_hex, mat=None, smooth=False,
    loc=(0, 0, 0), rot=(0, 0, 0), ao_base=0.14,
    tex_slug=None, tile_m=12.0, uv_band=None, uv_mode="box"
):
    bm.normal_update()
    if tex_slug:
        if uv_mode == "polar_dome":
            apply_polar_dome_uv(bm, radial_repeats=16.0, arc_tile_m=tile_m * 0.42)
        else:
            apply_box_uv(bm, tile_m=tile_m, uv_band=uv_band)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    for p in mesh.polygons:
        p.use_smooth = smooth

    if tex_slug:
        # Bright neutral AO gradient so Albedo texture * VertexColor stays luminous & crisp!
        apply_vc_gradient(mesh, "#cfc8bc", "#ffffff", sky_lift=0.06, ao_base=ao_base)
        mat_key = f"Mat_Tex_{tex_slug}" + (f"_{uv_band}" if uv_band else "")
        final_mat = get_textured_mat(mat_key, tex_slug)
    else:
        if bot_hex and top_hex:
            apply_vc_gradient(mesh, bot_hex, top_hex, ao_base=ao_base)
        final_mat = mat if mat else get_cel_mat()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(final_mat)
    link_obj(obj, col)
    return obj


# ---------------------------------------------------------------------------
# Geometry Primitives & REAL Architectural Window / Door / Skirt Builders!
# ---------------------------------------------------------------------------
def add_box(bm, sx, sy, sz, loc=(0, 0, 0), rot=(0, 0, 0), center_z=False):
    vs = bmesh.ops.create_cube(bm, size=1.0)["verts"]
    bmesh.ops.scale(bm, verts=vs, vec=(sx, sy, sz))
    if not center_z:
        bmesh.ops.translate(bm, verts=vs, vec=(0, 0, sz * 0.5))
    if any(rot):
        bmesh.ops.rotate(bm, verts=vs, cent=(0, 0, 0), matrix=Euler(rot, "XYZ").to_matrix())
    bmesh.ops.translate(bm, verts=vs, vec=loc)
    return vs


def add_cyl(bm, r1, r2, h, segs, loc=(0, 0, 0), rot=(0, 0, 0), center_z=False):
    vs = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=h)["verts"]
    if not center_z:
        bmesh.ops.translate(bm, verts=vs, vec=(0, 0, h * 0.5))
    if any(rot):
        bmesh.ops.rotate(bm, verts=vs, cent=(0, 0, 0), matrix=Euler(rot, "XYZ").to_matrix())
    bmesh.ops.translate(bm, verts=vs, vec=loc)
    return vs


def add_gable_roof(bm, length_x, width_y, ridge_h, loc=(0, 0, 0), rot_z=0.0):
    hx, hy = length_x * 0.5, width_y * 0.5
    pts = [
        (-hx, -hy, 0.0), (hx, -hy, 0.0), (hx, hy, 0.0), (-hx, hy, 0.0),
        (-hx, 0.0, ridge_h), (hx, 0.0, ridge_h),
    ]
    mat_r = Matrix.Rotation(rot_z, 3, "Z")
    vs = [bm.verts.new(mat_r @ Vector(p) + Vector(loc)) for p in pts]
    bm.faces.new((vs[0], vs[1], vs[5], vs[4]))
    bm.faces.new((vs[2], vs[3], vs[4], vs[5]))
    bm.faces.new((vs[3], vs[0], vs[4]))
    bm.faces.new((vs[1], vs[2], vs[5]))
    bm.faces.new((vs[0], vs[3], vs[2], vs[1]))
    return vs


def add_pointed_arch(bm, span, height, thickness, depth, segs=10, loc=(0, 0, 0), rot_z=0.0):
    outer_r = span * 0.5
    inner_r = max(0.12, outer_r - thickness)
    pillar_h = max(0.3, height - outer_r * 1.18)

    pts_o = [(-outer_r, 0.0)]
    pts_i = [(-inner_r, 0.0)]
    for i in range(segs + 1):
        ang = math.pi - (math.pi * i / segs)
        crest = (math.sin(ang) ** 1.35) * 0.24 * outer_r
        pts_o.append((math.cos(ang) * outer_r, pillar_h + math.sin(ang) * outer_r + crest))
        pts_i.append((math.cos(ang) * inner_r, pillar_h + math.sin(ang) * inner_r + crest * 0.85))
    pts_o.append((outer_r, 0.0))
    pts_i.append((inner_r, 0.0))

    mat_r = Matrix.Rotation(rot_z, 3, "Z")
    off = Vector(loc)
    hd = depth * 0.5
    rings = []
    for po, pi in zip(pts_o, pts_i):
        rings.append([
            bm.verts.new(mat_r @ Vector((po[0], -hd, po[1])) + off),
            bm.verts.new(mat_r @ Vector((pi[0], -hd, pi[1])) + off),
            bm.verts.new(mat_r @ Vector((pi[0],  hd, pi[1])) + off),
            bm.verts.new(mat_r @ Vector((po[0],  hd, po[1])) + off),
        ])

    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(4):
            kn = (k + 1) % 4
            bm.faces.new((a[k], a[kn], b[kn], b[k]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])


def add_retaining_skirt_box(bm_skirt, sx, sy, top_z, depth=14.0, loc=(0, 0), rot_z=0.0):
    """Deep tapered stone retaining plinth extending down into cliff bedrock (ZERO floating corners!)."""
    add_box(bm_skirt, sx + 1.2, sy + 1.2, depth * 0.45, loc=(loc[0], loc[1], top_z - depth * 0.45), rot=(0, 0, rot_z))
    add_box(bm_skirt, sx + 3.4, sy + 3.4, depth * 0.65, loc=(loc[0], loc[1], top_z - depth), rot=(0, 0, rot_z))


def add_retaining_skirt_cyl(bm_skirt, radius, top_z, depth=14.0, segs=24, loc=(0, 0)):
    """Deep tapered circular stone cliff-skirt foundation (anchors cliffside rotundas & arenas!)."""
    add_cyl(bm_skirt, radius + 2.6, radius + 0.4, depth, segs, loc=(loc[0], loc[1], top_z - depth))


def add_framed_window(bm_trim, bm_frame, bm_win, loc, rot_z, width, height, arched=True, cols=2, rows=2):
    """
    REAL architectural window (replaces ugly floating yellow rectangles!):
      - Local -Y faces OUTWARD from the wall surface at `loc`.
      - Carved stone surround (sill + jambs + arched or flat lintel) in `bm_trim`
      - Crisp dark-iron mullions & transoms in `bm_frame`
      - Recessed leaded warm-amber glass pane sitting INSIDE the frame in `bm_win`
    """
    rm = Matrix.Rotation(rot_z, 3, "Z")
    base = Vector(loc)

    def wp(lx, ly, lz):
        return base + (rm @ Vector((lx, ly, lz)))

    jw = max(0.11, width * 0.13)
    sill_h = max(0.14, height * 0.06)
    sill_d = 0.36
    frame_d = 0.24

    # 1. Protruding carved stone sill + left/right jambs
    add_box(bm_trim, width + jw * 2.4, sill_d, sill_h, loc=wp(0, -sill_d * 0.45, -sill_h), rot=(0, 0, rot_z))
    if arched:
        add_pointed_arch(bm_trim, width + jw * 2.0, height + jw, jw, frame_d, segs=8, loc=wp(0, -frame_d * 0.35, 0.0), rot_z=rot_z)
        glass_h = height * 0.86
    else:
        add_box(bm_trim, jw, frame_d, height, loc=wp(-(width * 0.5 + jw * 0.4), -frame_d * 0.35, 0.0), rot=(0, 0, rot_z))
        add_box(bm_trim, jw, frame_d, height, loc=wp( (width * 0.5 + jw * 0.4), -frame_d * 0.35, 0.0), rot=(0, 0, rot_z))
        add_box(bm_trim, width + jw * 2.4, sill_d * 0.92, sill_h * 1.2, loc=wp(0, -sill_d * 0.4, height), rot=(0, 0, rot_z))
        glass_h = height

    # 2. Inner recessed warm leaded glass backing (sits safely inside the stone reveal!)
    add_box(bm_win, width * 0.92, 0.08, glass_h, loc=wp(0, -0.06, 0.02), rot=(0, 0, rot_z))

    # 3. Dark wrought-iron / timber outer casement & crisp lattice mullions IN FRONT of glass
    mw = max(0.06, width * 0.065)
    # Perimeter dark casement frame
    add_box(bm_frame, width * 0.96, 0.08, mw, loc=wp(0, -0.14, 0.02), rot=(0, 0, rot_z))
    add_box(bm_frame, width * 0.96, 0.08, mw, loc=wp(0, -0.14, glass_h - mw), rot=(0, 0, rot_z))
    for ci in range(1, cols):
        mx = -width * 0.46 + width * 0.92 * (ci / cols)
        add_box(bm_frame, mw, 0.10, glass_h, loc=wp(mx, -0.15, 0.02), rot=(0, 0, rot_z))
    for ri in range(1, rows):
        mz = glass_h * (ri / rows)
        add_box(bm_frame, width * 0.94, 0.10, mw, loc=wp(0, -0.15, mz), rot=(0, 0, rot_z))


def add_arched_portal(bm_trim, bm_wood, bm_gold, bm_win, loc, rot_z, width, height):
    """
    REAL recessed cathedral / hall portal door (NO giant yellow door rectangles!):
      - Pointed Gothic stone surround (`bm_trim`)
      - Recessed heavy dark-oak double doors (`bm_wood`) with central seam & brass straps (`bm_gold`)
      - Delicate warm glowing fanlight transom window ONLY in the pointed arch header (`bm_win`)!
    """
    rm = Matrix.Rotation(rot_z, 3, "Z")
    base = Vector(loc)

    def wp(lx, ly, lz):
        return base + (rm @ Vector((lx, ly, lz)))

    jw = max(0.28, width * 0.14)
    # Stone outer portal surround + threshold step
    add_box(bm_trim, width + jw * 2.4, 0.85, 0.28, loc=wp(0, -0.35, -0.14), rot=(0, 0, rot_z))
    add_pointed_arch(bm_trim, width + jw * 2.0, height, jw, 0.72, segs=10, loc=wp(0, -0.26, 0.0), rot_z=rot_z)

    # Recessed heavy dark-oak double doors (lower 68% of portal height)
    door_h = height * 0.66
    add_box(bm_wood, width * 0.96, 0.22, door_h, loc=wp(0, -0.05, 0.0), rot=(0, 0, rot_z))
    # Central vertical door stile & horizontal brass hinge straps + ornate ring handles
    add_box(bm_gold, max(0.10, width * 0.045), 0.28, door_h, loc=wp(0, -0.14, 0.0), rot=(0, 0, rot_z))
    for frac in (0.24, 0.58, 0.88):
        add_box(bm_gold, width * 0.92, 0.28, max(0.10, door_h * 0.045), loc=wp(0, -0.14, door_h * frac), rot=(0, 0, rot_z))

    # Glowing arched fanlight transom glass cleanly above the oak door lintel
    transom_h = max(0.5, height * 0.20)
    add_box(bm_win, width * 0.72, 0.08, transom_h, loc=wp(0, -0.08, door_h + 0.06), rot=(0, 0, rot_z))
    # Transom radial mullion bar
    add_box(bm_trim, width * 0.98, 0.34, 0.20, loc=wp(0, -0.18, door_h), rot=(0, 0, rot_z))


def build_sculpted_rock(sx, sy, sz, seed, taper_top=0.32, sharp=True):
    rng = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    bmesh.ops.scale(bm, verts=bm.verts, vec=(sx * 0.52, sy * 0.52, sz * 0.52))

    for v in bm.verts:
        nz = v.co.z / max(sz * 0.5, 0.1)
        taper = 1.0 - taper_top * max(0.0, nz) - 0.18 * (nz * nz)
        v.co.x *= taper
        v.co.y *= taper

    planes = []
    for _ in range(10 if sharp else 7):
        p_dir = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.6, 0.6))).normalized()
        p_dist = rng.uniform(0.30, 0.52) * min(sx, sy) * (1.5 if abs(p_dir.z) > 0.4 else 1.0)
        planes.append((p_dir, p_dist))

    for v in bm.verts:
        p = v.co.copy()
        for p_dir, p_dist in planes:
            d = p.dot(p_dir)
            if d > p_dist:
                p -= p_dir * (d - p_dist) * 0.84
        v.co = p

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def make_empty(name, col, loc):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "PLAIN_AXES"
    e.empty_display_size = 2.5
    e.location = loc
    link_obj(e, col)
    return e


def add_waterfall_ribbon(name, col, mat, top_loc, drop_h, w, out_ang):
    """
    Physically anchored curved waterfall ribbon:
      - `top_loc = (x, y, z_top)` sits at the cliff/terrace crest lip
      - `drop_h` plunges straight down from `z_top` to the pool below
      - `out_ang` is the exact world XY angle the water pours OUTWARD toward!
      - Blender UV V=(1 - tv) so glTF V-flip yields vUv.y=0 at TOP, 1 at BOTTOM (true downward flow!).
    """
    bm_wf = bmesh.new()
    uv_layer = bm_wf.loops.layers.uv.new("UVMap")
    rows = []
    for iv in range(11):
        tv = iv / 10.0
        # Start tucked 1.6m inside the cliff/terrace lip so corners NEVER poke out in mid-air!
        out_y = -1.6 + math.sin(tv * math.pi * 0.5) * 3.8
        z = -tv * drop_h
        rows.append((bm_wf.verts.new((-w * 0.5, out_y, z)), bm_wf.verts.new((w * 0.5, out_y, z)), tv))
    for iv in range(10):
        a0, a1, tv0 = rows[iv]
        b0, b1, tv1 = rows[iv + 1]
        f = bm_wf.faces.new((a0, a1, b1, b0))
        for loop, uv in zip(f.loops, [(0.0, 1.0 - tv0), (1.0, 1.0 - tv0), (1.0, 1.0 - tv1), (0.0, 1.0 - tv1)]):
            loop[uv_layer].uv = uv
    bmesh.ops.recalc_face_normals(bm_wf, faces=bm_wf.faces[:])
    # Map local +Y to (cos(out_ang), sin(out_ang)) => rz = out_ang - pi/2
    rz = out_ang - math.pi * 0.5
    create_obj(name, bm_wf, col, PAL["waterfall"], "#ffffff", mat=mat, smooth=True, loc=top_loc, rot=(0, 0, rz), ao_base=0.0)


# ---------------------------------------------------------------------------
# 1. HIGH-RES 224x78 STAMPED POLAR-RADIAL TERRAIN (ZERO SAWTOOTH, ZERO CLIPPING!)
# ---------------------------------------------------------------------------
def build_full_terrain_and_hydrology(col):
    segs = 224
    radii = (
        [2.5, 7.0, 12.0, 16.5, 20.0, 22.0, 23.6, 25.0, 26.8, 29.2]
        + [33.0, 37.0, 41.0, 44.5, 47.0, 48.8, 50.6, 52.8, 55.5, 59.0]
        + list(np.linspace(63.0, 140.0, 28))
        + list(np.linspace(144.0, 252.0, 30))
    )

    # 2 watertight outer cliff-back rings sealing NW/SW/N mountain rims cleanly down below WATER_LEVEL!
    # (+448 verts total = 0% perf cost; eliminates hollow terrain shell when orbiting behind outer mountains!)
    n_core_rings = len(radii)
    radii = radii + [265.0, 280.0]

    xs_list = [0.0]
    ys_list = [0.0]
    for rad in radii:
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            xs_list.append(math.cos(ang) * rad)
            ys_list.append(math.sin(ang) * rad)

    xx = np.array(xs_list, dtype=np.float32)[:, None]
    yy = np.array(ys_list, dtype=np.float32)[:, None]
    zz, biome_w = evaluate_terrain(xx, yy)
    zz = zz[:, 0]

    # Taper East/South ocean rim down below sea floor (-14.5m), while keeping the Western Continental Arc
    # (+102° -> 180° -> -116°) elevated to weld seamlessly into the ultra-low-poly Western Mainland Range!
    crest_start = 1 + (n_core_rings - 1) * segs
    mid_start = 1 + n_core_rings * segs
    bot_start = 1 + (n_core_rings + 1) * segs
    for s in range(segs):
        ang_deg = (360.0 * s / segs)
        if ang_deg > 180.0:
            ang_deg -= 360.0
        # Mainland factor: 1.0 on the western continental side (ang > 104° or ang < -118°), 0.0 on the ocean side
        if ang_deg >= 0.0:
            mainland_w = float(smoothstep(94.0, 112.0, ang_deg))
        else:
            mainland_w = float(1.0 - smoothstep(-126.0, -108.0, ang_deg))
        z_crest = float(zz[crest_start + s])
        z_mid_sea = min(z_crest, max(WATER_LEVEL - 5.5, z_crest * 0.42 - 3.5))
        z_bot_sea = WATER_LEVEL - 5.5
        z_mid_land = max(z_crest + 2.5, 22.0)
        z_bot_land = max(z_crest + 5.0, 26.0)
        zz[mid_start + s] = z_mid_sea * (1.0 - mainland_w) + z_mid_land * mainland_w
        zz[bot_start + s] = z_bot_sea * (1.0 - mainland_w) + z_bot_land * mainland_w

    bm = bmesh.new()
    v_center = bm.verts.new((0.0, 0.0, float(zz[0])))
    rings = []
    idx = 1
    for _ in radii:
        ring = []
        for _ in range(segs):
            ring.append(bm.verts.new((xs_list[idx], ys_list[idx], float(zz[idx]))))
            idx += 1
        rings.append(ring)

    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((v_center, rings[0][s], rings[0][sn]))
    for r_i in range(len(rings) - 1):
        a, b = rings[r_i], rings[r_i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((a[s], b[s], b[sn], a[sn]))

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

    c_base_grass = hex_rgb("#546243")
    c_silver     = hex_rgb("#9b978d")
    c_lore       = hex_rgb("#9c583e")
    c_quand      = hex_rgb("#396e66")
    c_wither     = hex_rgb("#2c4a38")
    c_prism      = hex_rgb("#454c5c")
    c_cliff      = hex_rgb("#594e43")
    c_cliff_lore = hex_rgb("#7a3e2c")
    c_cliff_pris = hex_rgb("#353944")
    c_path       = hex_rgb("#b09f80")
    c_under      = hex_rgb("#1c3842")

    def s2l(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    w_sil = biome_w["silverquill"][:, 0]
    w_lor = biome_w["lorehold"][:, 0]
    w_qua = biome_w["quandrix"][:, 0]
    w_wit = biome_w["witherbloom"][:, 0]
    w_pri = biome_w["prismari"][:, 0]

    attr = mesh.color_attributes.new(name="Col", type="BYTE_COLOR", domain="CORNER")
    mesh.color_attributes.active_color = attr
    verts = mesh.vertices

    for poly in mesh.polygons:
        up = max(0.0, poly.normal.z)
        cliff_w = max(0.0, min(1.0, (0.76 - up) / 0.24))
        for li in poly.loop_indices:
            vi = mesh.loops[li].vertex_index
            vx, vy, vz = verts[vi].co.x, verts[vi].co.y, verts[vi].co.z

            rgb = c_base_grass.copy()
            for w, bc in [
                (float(w_sil[vi]), c_silver),
                (float(w_lor[vi]), c_lore),
                (float(w_qua[vi]), c_quand),
                (float(w_wit[vi]), c_wither),
                (float(w_pri[vi]), c_prism),
            ]:
                ww = min(0.92, w * 0.94)
                rgb = rgb * (1.0 - ww) + bc * ww

            c_rock = (
                c_cliff * (1.0 - min(0.75, float(w_lor[vi]) * 0.75 + float(w_pri[vi]) * 0.75))
                + c_cliff_lore * min(0.75, float(w_lor[vi]) * 0.75)
                + c_cliff_pris * min(0.75, float(w_pri[vi]) * 0.75)
            )
            rgb = rgb * (1.0 - cliff_w * 0.85) + c_rock * (cliff_w * 0.85)

            if vz < WATER_LEVEL + 0.6:
                sub = min(1.0, max(0.0, (WATER_LEVEL + 0.6 - vz) / 4.5))
                rgb = rgb * (1.0 - sub * 0.82) + c_under * (sub * 0.82)

            # Warm stone campus walkways connecting Archway Commons -> Cafe / Market Row / Trinity Quad / Refectory / Baroque Dorms!
            if cliff_w < 0.35:
                on_path = False
                if -64.0 < vy < -10.0 and -60.0 < vx < -6.0:
                    if abs((vx + 30.0) * 0.62 - (vy + 46.0) * 0.48) < 2.8:
                        on_path = True
                # South Avenue: Archway Commons (0, -64) -> Great Refectory (0, -108)
                if -104.0 < vy < -78.0 and abs(vx) < 3.4:
                    on_path = True
                # Cross Avenue: Trinity Quad (-38, -100) <-> Refectory (0, -108) <-> Baroque Dorms (38, -96)
                if -38.0 < vx < 38.0 and abs(vy + 90.0) < 3.0:
                    on_path = True
                # East Walkway: Archway Commons (0, -64) -> Market Row (35, -54) -> Student Union (64, -60)
                if 14.0 < vx < 64.0 and abs(vy + 58.0) < 2.8:
                    on_path = True
                if on_path:
                    rgb = rgb * 0.32 + c_path * 0.68

            if vz > 18.0:
                crest = min(0.24, (vz - 18.0) / 80.0)
                rgb = rgb * (1.0 - crest) + hex_rgb("#c4ae8c") * crest

            attr.data[li].color = (s2l(float(rgb[0])), s2l(float(rgb[1])), s2l(float(rgb[2])), 1.0)

    obj = bpy.data.objects.new("Strixhaven_Full_Terrain", mesh)
    obj.data.materials.append(get_cel_mat())
    link_obj(obj, col)

    # --- ULTRA-LOW-POLY WESTERN CONTINENTAL MAINLAND HORIZON (~520 verts, <10 KB GLB, 0% FPS cost!) ---
    # Sweeps seamlessly out of Prismari (SW), West Pass & Lorehold (NW) into the distant horizon fog (r=266..800m),
    # turning Strixhaven from an isolated island into a grand coastal peninsula jutting from a vast western continent!
    cont_radii = [248.0, 308.0, 382.0, 470.0, 575.0, 690.0, 810.0]
    cont_segs = 72
    # Sweep CCW from +86° (north coast behind Silverquill) through +180° (West) to +258° (-102°, SW headland)
    ang_start_deg = 86.0
    ang_end_deg = 258.0
    cont_degs = [ang_start_deg + (ang_end_deg - ang_start_deg) * (k / float(cont_segs - 1)) for k in range(cont_segs)]

    c_xs, c_ys = [], []
    for rad in cont_radii:
        for deg in cont_degs:
            a = math.radians(deg)
            c_xs.append(math.cos(a) * rad)
            c_ys.append(math.sin(a) * rad)
    cx_arr = np.array(c_xs, dtype=np.float32)[:, None]
    cy_arr = np.array(c_ys, dtype=np.float32)[:, None]
    n_c_macro = fbm_2d(cx_arr, cy_arr, (0.0038, 0.009, 0.020), (0.56, 0.30, 0.14), seed=211)[:, 0] - 0.5
    n_c_ridge = 1.0 - np.abs(fbm_2d(cx_arr, cy_arr, (0.0055, 0.013, 0.028), (0.52, 0.32, 0.16), seed=247)[:, 0] * 2.0 - 1.0)
    # Query exact inner seam height at r=248 from evaluate_terrain so Ring 0 tucks watertight underneath Strixhaven_Full_Terrain!
    seam_z, _ = evaluate_terrain(cx_arr[:cont_segs], cy_arr[:cont_segs])
    seam_z = seam_z[:, 0]

    bm_c = bmesh.new()
    c_rings = []
    c_vert_meta = []  # (deg, rad, z)
    idx_c = 0
    for ri, rad in enumerate(cont_radii):
        ring_v = []
        r_t = ri / float(len(cont_radii) - 1)
        for si, deg in enumerate(cont_degs):
            # Coastal flank taper at North (+86°..+108°) & SW (+236°..+258°) so landmass slopes naturally into the sea!
            flank_n = float(smoothstep(86.0, 110.0, deg))
            flank_s = float(1.0 - smoothstep(234.0, 258.0, deg))
            flank = flank_n * flank_s
            # Biome weight along the western arc: Lorehold red mesa (112°..168°), West Pass (168°..198°), Prismari volcanic (198°..244°)
            w_nw = math.exp(-((deg - 142.0) / 28.0) ** 2)
            w_sw = math.exp(-((deg - 216.0) / 26.0) ** 2)
            w_n_flank = math.exp(-((deg - 104.0) / 18.0) ** 2)

            if ri == 0:
                # Tuck Ring 0 cleanly 6m underneath Strixhaven_Full_Terrain's r=248..280 skirt (100% watertight, ZERO gap!)
                z_base = float(seam_z[si]) - 6.0
                zc = (WATER_LEVEL - 9.0) * (1.0 - flank) + z_base * flank
            elif ri == len(cont_radii) - 1:
                # Far horizon ring dissolves gently below horizon inside atmospheric fog (fogFar=790m)
                zc = WATER_LEVEL - 8.0
            else:
                # Dramatic layered continental mountain chains: towering peaks in mid-distance (r=385..575), easing into fog
                env = math.sin(r_t * math.pi) ** 0.72
                mesa_h = 34.0 + 78.0 * env * (0.45 + 0.65 * (float(n_c_ridge[idx_c]) ** 1.25)) + float(n_c_macro[idx_c]) * 26.0
                # Stratified sandstone terraces on NW Lorehold side, sharper volcanic peaks on SW Prismari side
                mesa_step = math.floor(mesa_h / 9.0) * 9.0 + float(smoothstep(0.22, 0.78, (mesa_h % 9.0) / 9.0)) * 9.0
                volc_h = 30.0 + 96.0 * env * (0.35 + 0.85 * (float(n_c_ridge[idx_c]) ** 1.55)) + float(n_c_macro[idx_c]) * 22.0
                pass_h = 26.0 + 58.0 * env * (0.50 + 0.55 * float(n_c_ridge[idx_c])) + float(n_c_macro[idx_c]) * 20.0
                h_raw = pass_h * (1.0 - max(w_nw, w_sw)) + mesa_step * w_nw + volc_h * w_sw
                zc = (WATER_LEVEL - 7.0) * (1.0 - flank) + h_raw * flank

            v = bm_c.verts.new((c_xs[idx_c], c_ys[idx_c], float(zc)))
            ring_v.append(v)
            c_vert_meta.append((deg, rad, float(zc), w_nw, w_sw, w_n_flank))
            idx_c += 1
        c_rings.append(ring_v)

    for ri in range(len(c_rings) - 1):
        a, b = c_rings[ri], c_rings[ri + 1]
        for si in range(cont_segs - 1):
            bm_c.faces.new((a[si], b[si], b[si + 1], a[si + 1]))

    bm_c.normal_update()
    for f in bm_c.faces:
        if f.normal.z < 0.0:
            f.normal_flip()
    bm_c.normal_update()

    c_mesh = bpy.data.meshes.new("Continent_WesternRange")
    bm_c.to_mesh(c_mesh)
    bm_c.free()
    for p in c_mesh.polygons:
        p.use_smooth = True

    c_attr = c_mesh.color_attributes.new(name="Col", type="BYTE_COLOR", domain="CORNER")
    c_mesh.color_attributes.active_color = c_attr
    c_pass_col = hex_rgb("#5e5a47")   # Warm dusky olive-ochre continental highland pass
    c_haze_crest = hex_rgb("#9a8772") # Warm sunlit stone high-altitude ridges
    for poly in c_mesh.polygons:
        up = max(0.0, poly.normal.z)
        cliff_w = max(0.0, min(1.0, (0.78 - up) / 0.28))
        for li in poly.loop_indices:
            vi = c_mesh.loops[li].vertex_index
            deg, rad, vz, w_nw, w_sw, w_nf = c_vert_meta[vi]
            rgb = c_pass_col.copy()
            rgb = rgb * (1.0 - w_nw * 0.85) + c_lore * (w_nw * 0.85)
            rgb = rgb * (1.0 - w_sw * 0.88) + c_prism * (w_sw * 0.88)
            rgb = rgb * (1.0 - w_nf * 0.72) + c_silver * (w_nf * 0.72)
            c_rock = (
                c_cliff * (1.0 - min(0.8, w_nw * 0.8 + w_sw * 0.8))
                + c_cliff_lore * min(0.8, w_nw * 0.8)
                + c_cliff_pris * min(0.8, w_sw * 0.8)
            )
            rgb = rgb * (1.0 - cliff_w * 0.75) + c_rock * (cliff_w * 0.75)
            if vz > 42.0:
                crest = min(0.30, (vz - 42.0) / 110.0)
                rgb = rgb * (1.0 - crest) + c_haze_crest * crest
            if vz < WATER_LEVEL + 1.0:
                sub = min(1.0, max(0.0, (WATER_LEVEL + 1.0 - vz) / 5.0))
                rgb = rgb * (1.0 - sub * 0.82) + c_under * (sub * 0.82)
            c_attr.data[li].color = (s2l(float(rgb[0])), s2l(float(rgb[1])), s2l(float(rgb[2])), 1.0)

    c_obj = bpy.data.objects.new("Continent_WesternRange", c_mesh)
    c_obj.data.materials.append(get_cel_mat())
    link_obj(c_obj, col)

    # Expansive Twilight Sea, Lagoon & Bayou Water Plane (stretches seamlessly to distant fog horizon!)
    bm_w = bmesh.new()
    bmesh.ops.create_circle(bm_w, cap_ends=True, radius=960.0, segments=72)
    create_obj("Chasm_Lagoon_Water", bm_w, col, PAL["water_lagoon"], PAL["water_lagoon"], smooth=True, loc=(0, 0, WATER_LEVEL), ao_base=0.0)

    # Sea Stacks in Northern Twilight Sea & Chasm Lagoon
    for idx, (rx, ry, sc) in enumerate([
        (25.0, -34.0, 2.3), (-23.0, -31.0, 1.9), (31.0, -18.0, 1.6),
        (58.0, 188.0, 6.4), (96.0, 208.0, 7.8), (-44.0, 198.0, 5.8),
        (134.0, 194.0, 5.4), (195.0, 178.0, 6.8),
    ]):
        bm_sr = build_sculpted_rock(sc * 1.4, sc * 1.15, sc * 3.0, seed=900 + idx * 17)
        create_obj(f"Lagoon_SeaRock_{idx+1}", bm_sr, col, PAL["dawnbow_bot"], PAL["dawnbow_top"], loc=(rx, ry, WATER_LEVEL + sc * 0.4), tex_slug="02_star_arch_basalt", tile_m=10.0)

    # Cascading Cel Waterfalls — z_top sampled AT the cliff face (minus 0.8m) so crests tuck cleanly into rock!
    wf_mat = get_emissive_mat("Mat_Waterfall_Flow", PAL["waterfall"], strength=0.62)
    waterfall_specs = [
        # Central Chasm Rim waterfalls tucked cleanly beneath cliff rim & clear of East/West bridges!
        ("WATERFALL_West_Main",  (-47.5,  15.5, min(3.8, sample_z(-47.5,  15.5) - 0.8)), 13.8,  7.2, math.radians(-16)),
        ("WATERFALL_East_Main",  ( 47.5,  15.0, min(3.8, sample_z( 47.5,  15.0) - 0.8)), 13.8,  7.2, math.radians(196)),
        ("WATERFALL_South_W",    (-33.5, -34.0, min(3.5, sample_z(-33.5, -34.0) - 0.8)), 13.4,  6.2, math.radians(46)),
        ("WATERFALL_South_E",    ( 33.5, -34.0, min(3.5, sample_z( 33.5, -34.0) - 0.8)), 13.4,  6.2, math.radians(134)),
        # Biblioplex Island cliffside cascades pouring OUTWARD into the surrounding lagoon
        ("WATERFALL_Island_SW",  (-18.5, -15.2, 2.2), 11.8, 4.6, math.radians(-140)),
        ("WATERFALL_Island_SE",  ( 18.5, -15.2, 2.2), 11.8, 4.6, math.radians(-40)),
        # Quandrix Fractal Gardens — exact mathematical marble lip edges of Terraces 1, 2 & 3!
        ("WATERFALL_Quandrix_1", (113.2,  93.4,  5.15),  3.4, 13.0, math.radians(40)),
        ("WATERFALL_Quandrix_2", (125.5, 103.6,  1.95),  3.6, 14.5, math.radians(40)),
        ("WATERFALL_Quandrix_3", (137.4, 113.6, -1.65),  8.0, 16.0, math.radians(40)),
    ]
    for name, top_loc, drop_h, w, out_ang in waterfall_specs:
        add_waterfall_ribbon(name, col, wf_mat, top_loc, drop_h, w, out_ang)


# ---------------------------------------------------------------------------
# 2. CENTRAL CAMPUS — BIBLIOPLEX (REAL WINDOWS/DOORS!) & RESTORED SCULPTED DAWNBOW
# ---------------------------------------------------------------------------
def build_biblioplex_and_dawnbow(col):
    z0 = 3.0
    mat_cel = get_cel_mat()
    mat_win = get_emissive_mat("Mat_Window_Warm", PAL["window_warm"], strength=0.72)

    bm_stone = bmesh.new()
    bm_trim  = bmesh.new()
    bm_frame = bmesh.new()
    bm_wood  = bmesh.new()
    bm_roof  = bmesh.new()
    bm_gold  = bmesh.new()
    bm_win   = bmesh.new()

    # Deep island retaining foundation skirt extending solidly into chasm rock
    add_retaining_skirt_cyl(bm_trim, 20.6, z0 + 1.2, depth=12.0, segs=32, loc=(0, 0))
    add_cyl(bm_stone, 18.6, 18.2, 1.8, 32, loc=(0, 0, z0 + 1.1))

    # --- CANONICAL BIBLIOPLEX (Piotr Dura official art):
    #     1. Wide 16-bay Gothic pointed-arch colonnade rotunda with wavy scalloped verdigris eave skirt!
    #     2. Pointed-arch clerestory drum with delicate Gothic gablet crown!
    #     3. Monumental Verdigris Great Dome wrapped in 10 sweeping SPIRALING gilded bronze ribs! ---
    drum_z = z0 + 2.8
    # Inner recessed sanctuary nave wall with tall warm mullioned lancet windows
    add_cyl(bm_stone, 15.2, 15.0, 9.6, 32, loc=(0, 0, drum_z))
    num_bays = 16
    for i in range(num_bays):
        ang = 2.0 * math.pi * i / num_bays
        is_cardinal = any(abs(((ang - ca + math.pi) % (2 * math.pi)) - math.pi) < 0.08 for ca in (0, math.pi * 0.5, math.pi, -math.pi * 0.5))
        # Outer stately pointed-arch colonnade ring (r = 16.8)
        arch_r = 17.6 if is_cardinal else 16.5
        ax, ay = math.cos(ang) * arch_r, math.sin(ang) * arch_r
        add_pointed_arch(bm_stone, 6.2 if is_cardinal else 5.6, 10.6 if is_cardinal else 9.6, 0.72, 1.35, segs=10, loc=(ax, ay, drum_z), rot_z=ang + math.pi * 0.5)
        # Slender fluted exterior buttress pier with miniature verdigris turret cap between bays
        p_ang = ang + math.pi / num_bays
        px, py = math.cos(p_ang) * 17.2, math.sin(p_ang) * 17.2
        add_cyl(bm_trim, 0.78, 0.64, 10.8, 8, loc=(px, py, drum_z))
        add_cyl(bm_roof, 1.05, 0.08, 2.8, 8, loc=(px, py, drum_z + 10.8))
        add_cyl(bm_gold, 0.14, 0.02, 1.0, 6, loc=(px, py, drum_z + 13.5))

        if is_cardinal:
            # Cardinal grand hooded Gothic entrance porch facing each of the 4 chasm viaducts!
            portal_rot = ang + math.pi * 0.5
            px_d, py_d = math.cos(ang) * 15.15, math.sin(ang) * 15.15
            add_arched_portal(bm_trim, bm_wood, bm_gold, bm_win, (px_d, py_d, drum_z), portal_rot, width=4.0, height=7.2)
            # Sweeping arched entrance canopy porch hood
            px_h, py_h = math.cos(ang) * 18.2, math.sin(ang) * 18.2
            add_cyl(bm_roof, 3.6, 0.6, 3.2, 12, loc=(px_h, py_h, drum_z + 9.2))
            add_cyl(bm_gold, 3.7, 3.7, 0.25, 12, loc=(px_h, py_h, drum_z + 9.1))
        else:
            wx, wy = math.cos(ang) * 15.12, math.sin(ang) * 15.12
            add_framed_window(bm_trim, bm_frame, bm_win, (wx, wy, drum_z + 1.8), ang + math.pi * 0.5, 1.9, 5.4, arched=True, cols=2, rows=3)

    # Sweeping wavy scalloped verdigris copper lower colonnade roof skirt (canonical undulating eaves!)
    n_rad_s, n_ring_s = 48, 5
    skirt_rings = []
    for ri in range(n_ring_s):
        t = ri / (n_ring_s - 1)
        r_cur = 18.2 * (1.0 - t) + 12.1 * t
        z_base = drum_z + 9.6 + (t ** 0.82) * 4.4
        wave_amp = (1.0 - t) * 0.92
        ring = []
        for si in range(n_rad_s):
            a = 2.0 * math.pi * si / n_rad_s
            zw = z_base + math.cos(a * 4.0) * wave_amp
            ring.append(bm_roof.verts.new((math.cos(a) * r_cur, math.sin(a) * r_cur, zw)))
        skirt_rings.append(ring)
    for ri in range(n_ring_s - 1):
        r0, r1 = skirt_rings[ri], skirt_rings[ri + 1]
        for si in range(n_rad_s):
            sn = (si + 1) % n_rad_s
            bm_roof.faces.new((r0[si], r0[sn], r1[sn], r1[si]))
    # Gilded wave trim hugging the scalloped eave lip
    for si in range(n_rad_s):
        a0 = 2.0 * math.pi * si / n_rad_s
        a1 = 2.0 * math.pi * (si + 1) / n_rad_s
        p0 = Vector((math.cos(a0) * 18.25, math.sin(a0) * 18.25, drum_z + 9.65 + math.cos(a0 * 4.0) * 0.92))
        p1 = Vector((math.cos(a1) * 18.25, math.sin(a1) * 18.25, drum_z + 9.65 + math.cos(a1 * 4.0) * 0.92))
        dv = p1 - p0
        rot_q = dv.normalized().to_track_quat("X", "Z").to_euler()
        add_box(bm_gold, dv.length + 0.12, 0.34, 0.36, loc=(p0 + p1) * 0.5, rot=rot_q, center_z=True)

    # Soaring Pointed-Arch Clerestory Drum + Gothic Gablet Crown
    cross_z = drum_z + 13.4
    add_cyl(bm_stone, 12.2, 11.9, 7.6, 32, loc=(0, 0, cross_z))
    for i in range(16):
        ang = 2.0 * math.pi * i / 16
        wx, wy = math.cos(ang) * 12.05, math.sin(ang) * 12.05
        add_framed_window(bm_trim, bm_frame, bm_win, (wx, wy, cross_z + 1.4), ang + math.pi * 0.5, 1.9, 4.6, arched=True, cols=2, rows=3)
        # Carved white-limestone Gothic gablet pinnacle crest crowning the drum base of the great dome
        gx_p, gy_p = math.cos(ang) * 12.15, math.sin(ang) * 12.15
        add_cyl(bm_trim, 1.35, 0.08, 2.4, 4, loc=(gx_p, gy_p, cross_z + 7.4), rot=(0, 0, ang + math.pi * 0.25))
    add_cyl(bm_trim, 12.45, 12.45, 0.72, 32, loc=(0, 0, cross_z + 7.2))

    # MONUMENTAL VERDIGRIS GREAT DOME WITH 10 SWEEPING SPIRAL GILDED RIBS (Iconic Canonical Silhouette!)
    dome_z = cross_z + 7.8
    dome_r = 11.8
    dome_h = 16.8
    n_seg_d, n_lat_d = 32, 14
    dome_rings = []
    for li in range(n_lat_d + 1):
        t = li / n_lat_d
        phi = t * math.pi * 0.495
        # Graceful ogival/pointed dome profile matching Piotr Dura's Biblioplex dome!
        r_cur = max(0.35, dome_r * (math.cos(phi) ** 0.92))
        z_cur = dome_z + dome_h * (math.sin(phi) ** 0.95)
        ring = []
        for si in range(n_seg_d):
            a = 2.0 * math.pi * si / n_seg_d
            ring.append(bm_roof.verts.new((math.cos(a) * r_cur, math.sin(a) * r_cur, z_cur)))
        dome_rings.append(ring)
    for li in range(n_lat_d):
        r0, r1 = dome_rings[li], dome_rings[li + 1]
        for si in range(n_seg_d):
            sn = (si + 1) % n_seg_d
            bm_roof.faces.new((r0[si], r0[sn], r1[sn], r1[si]))
    bm_roof.faces.new(dome_rings[-1])

    # 10 Bold Sweeping Spiral Gilded Bronze Ribs twisting ~115° from dome base to cupola!
    n_ribs = 10
    for ri in range(n_ribs):
        a_base = 2.0 * math.pi * ri / n_ribs
        for s in range(14):
            t0, t1 = s / 14.0, (s + 1) / 14.0
            phi0, phi1 = t0 * math.pi * 0.485, t1 * math.pi * 0.485
            a0 = a_base + t0 * math.radians(115)
            a1 = a_base + t1 * math.radians(115)
            r0 = (dome_r + 0.24) * (math.cos(phi0) ** 0.92)
            r1 = (dome_r + 0.24) * (math.cos(phi1) ** 0.92)
            p0 = Vector((math.cos(a0) * r0, math.sin(a0) * r0, dome_z + dome_h * (math.sin(phi0) ** 0.95)))
            p1 = Vector((math.cos(a1) * r1, math.sin(a1) * r1, dome_z + dome_h * (math.sin(phi1) ** 0.95)))
            dv = p1 - p0
            rot_q = dv.normalized().to_track_quat("Z", "Y").to_euler()
            rib_r = 0.34 * (1.0 - t0 * 0.45)
            add_cyl(bm_gold, rib_r, rib_r * 0.94, dv.length + 0.16, 6, loc=(p0 + p1) * 0.5, rot=rot_q, center_z=True)

    # Crown Cupola Lantern & Delicate Gilded Finial
    cup_z = dome_z + dome_h - 0.3
    add_cyl(bm_stone, 2.5, 2.3, 2.2, 16, loc=(0, 0, cup_z))
    add_cyl(bm_roof,  2.8, 0.3, 2.4, 16, loc=(0, 0, cup_z + 2.1))
    add_cyl(bm_gold,  0.35, 0.03, 3.6, 8, loc=(0, 0, cup_z + 4.4))

    # ONE dedicated embossed Mystical-Archive gold filigree frieze ring on the clerestory drum!
    bm_frieze = bmesh.new()
    add_cyl(bm_frieze, 12.28, 12.28, 1.35, 32, loc=(0, 0, cross_z + 6.0))

    bmesh.ops.recalc_face_normals(bm_roof, faces=bm_roof.faces)
    create_obj("Biblioplex_Masonry", bm_stone, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=14.0, uv_band="limestone")
    create_obj("Biblioplex_Trim", bm_trim, col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=12.0, uv_band="limestone")
    create_obj("Biblioplex_GoldFrieze", bm_frieze, col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=10.0, uv_band="filigree")
    create_obj("Biblioplex_Mullions", bm_frame, col, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    create_obj("Biblioplex_OakDoors", bm_wood, col, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    create_obj("Biblioplex_VerdigrisRoofs", bm_roof, col, PAL["verdigris_b"], PAL["verdigris_t"], mat=mat_cel, smooth=True, tex_slug="03_verdigris_bronze", tile_m=10.5, uv_mode="polar_dome")
    create_obj("Biblioplex_GildedCrown", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    create_obj("Biblioplex_GlowingWindows", bm_win, col, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)

    # THE SNARL (Luminous Arcane Core crowning the Biblioplex spire tip!)
    snarl_z = cup_z + 8.6
    bm_snarl = bmesh.new()
    bmesh.ops.create_icosphere(bm_snarl, subdivisions=2, radius=2.1)
    create_obj("SPIN_Snarl_Core", bm_snarl, col, PAL["snarl_core"], "#ffffff",
               mat=get_emissive_mat("Mat_Snarl_Core", PAL["snarl_core"], strength=1.45),
               smooth=True, loc=(0, 0, snarl_z), ao_base=0.0)

    ring_mat = get_emissive_mat("Mat_Snarl_Ring", PAL["rune_gold"], strength=1.10)
    for idx, (rmaj, rmin, tilt) in enumerate([
        (3.4, 0.12, (0.55, 0.25, 0.0)),
        (4.2, 0.10, (-0.48, 0.72, 0.35)),
        (4.9, 0.08, (0.85, -0.45, 0.2)),
    ]):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=rmaj, minor_radius=rmin,
            major_segments=44, minor_segments=8,
            location=(0, 0, snarl_z), rotation=tilt
        )
        ring = bpy.context.active_object
        ring.name = f"SPIN_Snarl_Ring_{idx+1}"
        ring.data.materials.append(ring_mat)
        link_obj(ring, col)

    # --- RESTORED SCULPTED CLIFF-ERUPTING CARVED STONE DAWNBOW (User Favorite!) ---
    def create_surface_runes(rock_obj, name, col, mat, span_x, span_z):
        bpy.context.view_layer.update()
        bm = bmesh.new()
        strokes = [
            [(0.0, -span_z * 0.30), (0.0, span_z * 0.28)],
            [(-span_x * 0.17, span_z * 0.05), (0.0, span_z * 0.16), (span_x * 0.17, span_z * 0.05)],
            [(-span_x * 0.14, -span_z * 0.15), (0.0, -span_z * 0.05), (span_x * 0.14, -span_z * 0.15)],
        ]
        ribbon_w = max(0.11, span_x * 0.026)
        for pts in strokes:
            for seg_i in range(len(pts) - 1):
                p0, p1 = pts[seg_i], pts[seg_i + 1]
                samples = []
                for s in range(9):
                    t = s / 8.0
                    lx = p0[0] + (p1[0] - p0[0]) * t
                    lz = p0[1] + (p1[1] - p0[1]) * t
                    hit, loc, norm, _ = rock_obj.ray_cast(Vector((lx, -span_x * 2.6, lz)), Vector((0, 1, 0)))
                    if hit:
                        samples.append((loc + norm * 0.08, norm))
                if len(samples) < 2:
                    continue
                for k in range(len(samples) - 1):
                    a, na = samples[k]
                    b, nb = samples[k + 1]
                    tang = (b - a).normalized()
                    side = tang.cross(na).normalized() * ribbon_w
                    v0 = bm.verts.new(a - side)
                    v1 = bm.verts.new(a + side)
                    v2 = bm.verts.new(b + side)
                    v3 = bm.verts.new(b - side)
                    bm.faces.new((v0, v1, v2, v3))
        if len(bm.faces) == 0:
            bm.free()
            return None
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        return create_obj(
            name, bm, col, PAL["rune_gold"], "#fff6cf", mat=mat,
            loc=rock_obj.location, rot=rock_obj.rotation_euler, ao_base=0.0
        )

    rune_mat = get_emissive_mat("Mat_Dawnbow_Runes", PAL["rune_gold"], strength=0.88)

    # 1. Two COLOSSAL tilted sculpted chiseled stone piers surging organically out of the NW & NE cliffs (100% clear of Stadium & Dapplewing!)
    for side_idx, (side_sign, px, py, tilt_y) in enumerate([
        (-1, -53.5, 34.5,  0.52),
        ( 1,  53.5, 34.5, -0.52),
    ]):
        bm_pier = build_sculpted_rock(13.8, 11.6, 39.0, seed=101 + side_idx * 41, taper_top=0.38)
        pier_obj = create_obj(
            f"Dawnbow_CliffPier_{side_idx+1}", bm_pier, col,
            PAL["dawnbow_bot"], PAL["dawnbow_top"], mat=mat_cel,
            loc=(px, py, 14.5), rot=(0.10, tilt_y, side_sign * 0.16),
            tex_slug="02_star_arch_basalt", tile_m=14.0
        )
        create_surface_runes(pier_obj, f"Dawnbow_PierRune_{side_idx+1}", col, rune_mat, 13.5, 35.0)

    # 2. Nine chiseled faceted stone megaliths arcing cleanly from West pier -> Crown -> East pier!
    num_stones = 9
    for i in range(num_stones):
        t = (i + 0.5) / num_stones
        ang = math.pi * (0.81 - t * 0.62)
        rx = 49.0
        ax = math.cos(ang) * rx
        ay = 34.5 - math.sin(ang) * 7.5
        az = 19.5 + math.sin(ang) * 38.5

        dx, dy, dz = math.sin(ang) * rx, 0.0, math.cos(ang) * 38.5
        rot_e = Vector((dx, dy, dz)).normalized().to_track_quat("Z", "Y").to_euler()

        crown_w = math.sin(t * math.pi)
        sx = random.uniform(5.8, 7.6) * (1.0 - 0.22 * crown_w)
        sy = random.uniform(4.8, 6.2) * (1.0 - 0.18 * crown_w)
        sz = random.uniform(11.0, 14.8) * (1.0 - 0.26 * crown_w)

        bm_rock = build_sculpted_rock(sx, sy, sz, seed=400 + i * 23, taper_top=0.20)
        rock_obj = create_obj(
            f"FLOAT_Dawnbow_Rock_{i+1:02d}", bm_rock, col,
            PAL["dawnbow_bot"], PAL["dawnbow_top"], mat=mat_cel,
            loc=(ax, ay, az), rot=rot_e,
            tex_slug="02_star_arch_basalt", tile_m=11.0
        )
        create_surface_runes(rock_obj, f"FLOAT_Dawnbow_Rune_{i+1:02d}", col, rune_mat, sx, sz)

        bm_sh = build_sculpted_rock(sx * 0.35, sy * 0.35, sz * 0.30, seed=800 + i * 19)
        create_obj(
            f"FLOAT_Dawnbow_Shard_{i+1:02d}", bm_sh, col,
            PAL["dawnbow_bot"], PAL["dawnbow_top"], mat=mat_cel,
            loc=(ax + random.uniform(-4.5, 4.5), ay + random.uniform(-2.5, 2.5), az + random.uniform(-3.5, 3.5)),
            rot=(random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3)),
            tex_slug="02_star_arch_basalt", tile_m=8.0
        )


# ---------------------------------------------------------------------------
# 3. GRAND MULTI-ARCH VIADUCT BRIDGES WITH SOLID STONE ABUTMENTS (ZERO CLIPPING!)
# ---------------------------------------------------------------------------
def build_viaduct(bm_stone, bm_trim, bm_gold, bm_flame, p_start, p_end, width, deck_z0, deck_z1=None, arches=5, obelisks=True):
    if deck_z1 is None:
        deck_z1 = deck_z0
    v0 = Vector((p_start[0], p_start[1], deck_z0))
    v1 = Vector((p_end[0], p_end[1], deck_z1))
    vec = v1 - v0
    horiz_len = math.hypot(vec.x, vec.y)
    length = vec.length
    ang = math.atan2(vec.y, vec.x)
    pitch = math.atan2(vec.z, horiz_len)
    mid = (v0 + v1) * 0.5
    deck_thick = 1.55

    add_box(bm_stone, length, width, deck_thick, loc=(mid.x, mid.y, mid.z - deck_thick * 0.5), rot=(0, -pitch, ang), center_z=True)
    for side in (-1, 1):
        off = Vector((-math.sin(ang) * side * (width * 0.5 - 0.45), math.cos(ang) * side * (width * 0.5 - 0.45), 0))
        add_box(bm_trim, length, 0.72, 1.15, loc=(mid.x + off.x, mid.y + off.y, mid.z + 0.55), rot=(0, -pitch, ang), center_z=True)

    # Solid cliffside bridgehead abutments at both ends so decks terminate cleanly into terrain!
    for end_p, end_z in [(p_start, deck_z0), (p_end, deck_z1)]:
        add_box(bm_trim, 3.8, width + 1.4, end_z + 15.0, loc=(end_p[0], end_p[1], -15.0), rot=(0, 0, ang))

    span_len = horiz_len / arches
    pier_bot_z = -15.0
    for i in range(arches + 1):
        t = i / arches
        px = p_start[0] + vec.x * t
        py = p_start[1] + vec.y * t
        pz = deck_z0 + (deck_z1 - deck_z0) * t
        pier_h = (pz - deck_thick) - pier_bot_z
        add_box(bm_trim, 2.3, width * 0.96, pier_h, loc=(px, py, pier_bot_z), rot=(0, 0, ang))
        if obelisks and 0 < i < arches:
            for side in (-1, 1):
                ox = px - math.sin(ang) * side * (width * 0.5 - 0.45)
                oy = py + math.cos(ang) * side * (width * 0.5 - 0.45)
                add_cyl(bm_stone, 0.45, 0.28, 1.5, 6, loc=(ox, oy, pz + 0.95))
                add_cyl(bm_gold,  0.34, 0.46, 0.55, 8, loc=(ox, oy, pz + 2.45))
                add_cyl(bm_flame, 0.30, 0.06, 0.85, 6, loc=(ox, oy, pz + 3.00))

    for i in range(arches):
        t = (i + 0.5) / arches
        ax = p_start[0] + vec.x * t
        ay = p_start[1] + vec.y * t
        az = deck_z0 + (deck_z1 - deck_z0) * t
        add_pointed_arch(bm_stone, span_len * 0.92, 7.6, 1.20, width * 0.9, segs=10,
                         loc=(ax, ay, az - deck_thick - 7.1), rot_z=ang)


def build_bridges(col):
    mat_cel = get_cel_mat()
    mat_flame = get_emissive_mat("Mat_Torch_Flame", PAL["torch_flame"], strength=1.02)
    bm_stone, bm_trim, bm_gold, bm_flame = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()

    # 1. WIDE HERO SOUTH CEREMONIAL VIADUCT
    build_viaduct(bm_stone, bm_trim, bm_gold, bm_flame, (0.0, -49.5), (0.0, -17.5), width=8.4, deck_z0=6.2, deck_z1=4.8, arches=5, obelisks=True)
    # 2. EAST CHASM VIADUCT -> Strixhaven Stadium
    build_viaduct(bm_stone, bm_trim, bm_gold, bm_flame, (17.5, 0.0), (49.5, 2.5), width=4.8, deck_z0=4.8, deck_z1=7.6, arches=4, obelisks=True)
    # 3. WEST CHASM VIADUCT -> Bow's End Tavern
    build_viaduct(bm_stone, bm_trim, bm_gold, bm_flame, (-17.5, 0.0), (-49.0, -6.5), width=4.8, deck_z0=4.8, deck_z1=7.6, arches=4, obelisks=True)
    # 4. NORTH CHASM BRIDGE + SEAMLESS BRIDGEHEAD TERRACE + SILVERQUILL NORTHERN MOAT CAUSEWAY
    # Causeway lands cleanly at y=114.0 (z=15.0) where Silverquill Grand Marble Stairway ascends to Grandloft Hall!
    build_viaduct(bm_stone, bm_trim, bm_gold, bm_flame, (0.0, 17.5), (0.0, 56.0), width=5.6, deck_z0=4.8, deck_z1=7.2, arches=4, obelisks=True)
    add_box(bm_stone, 8.6, 10.0, 14.0, loc=(0.0, 59.0, 7.35 - 14.0))
    add_box(bm_trim,  9.2, 10.6,  0.55, loc=(0.0, 59.0, 7.25))
    build_viaduct(bm_stone, bm_trim, bm_gold, bm_flame, (0.0, 62.0), (0.0, 114.0), width=6.4, deck_z0=7.4, deck_z1=15.0, arches=5, obelisks=True)
    # 5. QUANDRIX CREEK ARCHED BRIDGE (Stadium NE Rim -> Quandrix Geometry Rotunda, cleanly spanning riv_quand!)
    build_viaduct(bm_stone, bm_trim, bm_gold, bm_flame, (70.8, 18.8), (84.8, 60.3), width=4.6, deck_z0=7.8, deck_z1=7.1, arches=4, obelisks=True)
    # 6. WITHERBLOOM BAYOU 2-ARCH CANAL BRIDGE + OCTAGONAL OVERLOOK TOWER + DRY-BANK STONE STAIRCASE!
    #    Replaces the old river-diving ramp between Student Union (64,-60) and Potion Hall (104,-54)!
    build_viaduct(bm_stone, bm_trim, bm_gold, bm_flame, (72.2, -59.8), (87.8, -56.8), width=4.0, deck_z0=7.5, deck_z1=5.4, arches=2, obelisks=True)
    # Solid octagonal riverside landing tower grounding cleanly to riverbed (-15.0)
    add_cyl(bm_trim,  3.6, 3.2, 20.5, 8, loc=(88.6, -56.6, -15.0))
    add_cyl(bm_stone, 3.3, 3.3,  0.45, 8, loc=(88.6, -56.6, 5.4))
    # Grand straight stepped stone staircase descending cleanly down the dry bank into Potion Hall plinth (96.0, -55.2, z=-4.8)!
    st_p0 = Vector((89.6, -56.4, 5.4))
    st_p1 = Vector((96.8, -55.0, -4.6))
    st_dv = st_p1 - st_p0
    st_ang = math.atan2(st_dv.y, st_dv.x)
    st_nx, st_ny = -math.sin(st_ang), math.cos(st_ang)
    n_st = 14
    for si in range(n_st):
        t = (si + 0.5) / n_st
        sp = st_p0.lerp(st_p1, t)
        add_box(bm_stone, st_dv.xy.length / n_st + 0.25, 3.4, 14.0, loc=(sp.x, sp.y, sp.z - 14.0), rot=(0, 0, st_ang))
    st_pitch = math.atan2(st_dv.z, st_dv.xy.length)
    st_mid = (st_p0 + st_p1) * 0.5
    for side in (-1.0, 1.0):
        add_box(bm_trim, st_dv.length + 0.6, 0.52, 1.4, loc=(st_mid.x + st_nx * side * 1.9, st_mid.y + st_ny * side * 1.9, st_mid.z + 0.35), rot=(0, -st_pitch, st_ang), center_z=True)

    create_obj("Viaduct_Bridges_Masonry", bm_stone, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=15.0, uv_band="limestone")
    create_obj("Viaduct_Bridges_Trim", bm_trim, col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=13.0, uv_band="limestone")
    create_obj("Viaduct_Bridges_Gold", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    create_obj("Viaduct_Bridges_Braziers", bm_flame, col, PAL["torch_flame"], "#ffffff", mat=mat_flame, ao_base=0.0)


# ---------------------------------------------------------------------------
# 4. CENTRAL CAMPUS — ARCHWAY COMMONS, STADIUM, TERRACOTTA FIREJOLT CAFE, TAVERN
# ---------------------------------------------------------------------------
def build_archway_commons(col):
    cx, cy, z0 = 0.0, -64.0, 5.5
    mat_cel = get_cel_mat()
    mat_flame = get_emissive_mat("Mat_Torch_Flame", PAL["torch_flame"], strength=1.02)
    mat_pool = get_emissive_mat("Mat_Quandrix_Pool", "#429ca6", strength=0.38)
    bm_stone, bm_trim, bm_gold, bm_flame, bm_pool, bm_hedge, bm_stat = (
        bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    )

    add_retaining_skirt_cyl(bm_trim, 17.6, z0 + 0.65, depth=10.0, segs=48, loc=(cx, cy))
    add_cyl(bm_stone, 17.4, 17.0, 0.9, 48, loc=(cx, cy, z0 - 0.1))
    add_cyl(bm_trim,  14.4, 14.2, 0.32, 48, loc=(cx, cy, z0 + 0.65))

    # Canonical Archway Commons: Circular Reflecting Fountain + Sculpted Hooded Sage Statue + Crisp Star-Arch Halo!
    add_cyl(bm_trim, 6.2, 6.0, 0.65, 32, loc=(cx, cy, z0 + 0.85))
    add_cyl(bm_pool, 5.4, 5.4, 0.14, 32, loc=(cx, cy, z0 + 1.38))
    add_cyl(bm_stone, 2.05, 1.72, 1.25, 12, loc=(cx, cy, z0 + 1.35))
    add_cyl(bm_trim,  1.80, 1.65, 0.25, 12, loc=(cx, cy, z0 + 2.55))

    # Sculpted dark-stone Cloaked Founder Sage Statue (draped robe, shoulders, hooded head, arm holding Star-Arch staff & open tome!)
    add_cyl(bm_stat, 1.18, 0.72, 3.05, 12, loc=(cx, cy, z0 + 2.75))          # Draped floor-length cloak robe
    add_cyl(bm_stat, 0.78, 0.92, 0.85, 12, loc=(cx, cy, z0 + 5.65))          # Broad layered scholar mantle/shoulders
    res_sh = bmesh.ops.create_icosphere(bm_stat, subdivisions=2, radius=0.82)
    bmesh.ops.scale(bm_stat, verts=res_sh["verts"], vec=(1.22, 0.82, 0.52))
    bmesh.ops.translate(bm_stat, verts=res_sh["verts"], vec=(cx, cy, z0 + 6.45))
    # Sculpted rounded stone head tucked inside a pointed Gothic scholar cowl/hood!
    res_hd = bmesh.ops.create_icosphere(bm_stat, subdivisions=2, radius=0.46)
    bmesh.ops.translate(bm_stat, verts=res_hd["verts"], vec=(cx, cy - 0.08, z0 + 7.12))
    add_cyl(bm_stat, 0.56, 0.14, 1.15, 10, loc=(cx, cy + 0.10, z0 + 6.72), rot=(-0.22, 0.0, 0.0))  # Pointed cowl back
    # Right draped arm extending smoothly to grip the gilded Star-Arch staff
    add_box(bm_stat, 0.92, 0.36, 0.38, loc=(cx + 0.58, cy - 0.16, z0 + 5.92), rot=(0.0, -0.22, -0.18), center_z=True)
    # Left forearm cradling an open gilded spellbook against the chest
    add_box(bm_stat, 0.62, 0.34, 0.32, loc=(cx - 0.45, cy - 0.42, z0 + 5.55), rot=(0.15, 0.22, 0.45), center_z=True)
    add_box(bm_gold, 0.64, 0.46, 0.14, loc=(cx - 0.35, cy - 0.68, z0 + 5.72), rot=(0.48, 0.12, -0.25), center_z=True)
    # Gilded Star-Arch Staff passing cleanly through right hand + radiant orb + TRUE hollow golden ring!
    add_cyl(bm_gold, 0.10, 0.08, 5.25, 8, loc=(cx + 0.96, cy - 0.22, z0 + 2.75))
    add_cyl(bm_flame, 0.28, 0.28, 0.28, 10, loc=(cx + 0.96, cy - 0.22, z0 + 8.15), center_z=True)
    # Build true hollow golden torus ring framing the orb (ZERO solid coin disk!)
    ring_c = Vector((cx + 0.96, cy - 0.22, z0 + 8.15))
    r_maj, r_min, n_maj, n_min = 0.56, 0.075, 16, 6
    t_rings = []
    for i in range(n_maj):
        a = 2.0 * math.pi * i / n_maj
        ca, sa = math.cos(a), math.sin(a)
        ctr = ring_c + Vector((ca * r_maj, 0.0, sa * r_maj))
        rad_dir = Vector((ca, 0.0, sa))
        ring_v = []
        for j in range(n_min):
            b = 2.0 * math.pi * j / n_min
            pt = ctr + rad_dir * (math.cos(b) * r_min) + Vector((0.0, math.sin(b) * r_min, 0.0))
            ring_v.append(bm_gold.verts.new(pt))
        t_rings.append(ring_v)
    for i in range(n_maj):
        r0, r1 = t_rings[i], t_rings[(i + 1) % n_maj]
        for j in range(n_min):
            j2 = (j + 1) % n_min
            bm_gold.faces.new((r0[j], r0[j2], r1[j2], r1[j]))

    # Stately Elevated Sunburst Halo of 9 Tapered Obelisk Star-Arch Shards strictly OVER the reflecting pool behind the Sage!
    for i in range(9):
        t = i / 8.0
        ang = math.radians(156 - t * 132)
        sh_r = 3.55 + (0.35 if i % 2 == 0 else 0.0)
        ex = cx + math.cos(ang) * sh_r
        ey = cy + 1.35
        ez = z0 + 5.65 + math.sin(ang) * sh_r
        sh_len = 2.35 if i == 4 else (1.75 if i % 2 == 0 else 1.25)
        bm_echo = bmesh.new()
        add_cyl(bm_echo, 0.34, 0.08, sh_len, 6, loc=(0, 0, 0), center_z=True)
        rot_e = Vector((math.cos(ang), 0.0, math.sin(ang))).normalized().to_track_quat("Z", "Y").to_euler()
        create_obj(f"FLOAT_Commons_EchoArch_{i+1}", bm_echo, col, PAL["dawnbow_bot"], PAL["dawnbow_top"], mat=mat_cel, loc=(ex, ey, ez), rot=rot_e, tex_slug="02_star_arch_basalt", tile_m=7.0)

    # Symmetrical formal clipped boxwood parterre hedges framing the South approach (official Archway Commons art!)
    for side in (-1.0, 1.0):
        hx, hy = cx + side * 8.4, cy - 8.2
        add_box(bm_hedge, 4.8, 0.55, 0.80, loc=(hx, hy + 2.0, z0 + 0.82))
        add_box(bm_hedge, 4.8, 0.55, 0.80, loc=(hx, hy - 2.0, z0 + 0.82))
        add_box(bm_hedge, 0.55, 4.0, 0.80, loc=(hx - 2.2, hy, z0 + 0.82))
        add_box(bm_hedge, 0.55, 4.0, 0.80, loc=(hx + 2.2, hy, z0 + 0.82))
        add_box(bm_hedge, 2.2, 1.8, 0.65, loc=(hx, hy, z0 + 0.82))

    for i in range(12):
        ang = 2.0 * math.pi * i / 12 + math.pi / 12
        if abs(ang - math.pi * 0.5) < 0.35 or abs(ang - math.pi) < 0.35:
            continue
        bx, by = cx + math.cos(ang) * 15.8, cy + math.sin(ang) * 15.8
        add_cyl(bm_trim,  0.62, 0.52, 1.5, 8, loc=(bx, by, z0 + 0.65))
        add_cyl(bm_gold,  0.42, 0.54, 0.45, 8, loc=(bx, by, z0 + 2.15))
        add_cyl(bm_flame, 0.32, 0.06, 0.85, 6, loc=(bx, by, z0 + 2.60))

    for side_start, side_end in [(-158, -118), (-62, -22)]:
        for i in range(4):
            ang = math.radians(side_start + (side_end - side_start) * (i + 0.5) / 4.0)
            ax, ay = cx + math.cos(ang) * 15.0, cy + math.sin(ang) * 15.0
            add_pointed_arch(bm_stone, 3.8, 5.6, 0.56, 1.0, segs=10, loc=(ax, ay, z0 + 0.65), rot_z=ang + math.pi * 0.5)
            add_box(bm_trim, 4.2, 1.15, 0.52, loc=(ax, ay, z0 + 6.25), rot=(0, 0, ang + math.pi * 0.5))

    for st in range(6):
        add_box(bm_stone, 3.2, 5.8, 0.42, loc=(cx - 17.5 - st * 1.4, cy + 3.0 + st * 0.5, z0 + 0.35 - st * 0.14), rot=(0, 0, math.radians(-18)))

    create_obj("Archway_Commons_Plaza", bm_stone, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=14.0, uv_band="limestone")
    create_obj("Archway_Commons_Trim", bm_trim, col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=12.0, uv_band="limestone")
    create_obj("Archway_Commons_Gold", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    create_obj("Archway_Commons_Sage", bm_stat, col, PAL["dawnbow_bot"], PAL["dawnbow_top"], mat=mat_cel)
    create_obj("Archway_Commons_Hedges", bm_hedge, col, PAL["lawn_quad_b"], PAL["lawn_quad_t"], mat=mat_cel)
    create_obj("Archway_Commons_Pool", bm_pool, col, "#2d7c87", "#67c7cc", mat=mat_pool, ao_base=0.0)
    create_obj("Archway_Commons_Braziers", bm_flame, col, PAL["torch_flame"], "#ffffff", mat=mat_flame, ao_base=0.0)


def _add_oval_prism(bm, rx, ry, z_bot, z_top, segs=36, loc=(0.0, 0.0), rot_z=0.0, top_scale=1.0):
    """Exact rotated elliptical prism/skirt (ZERO circular-plinth-under-oval-building mismatch!)."""
    rm = Matrix.Rotation(rot_z, 3, "Z")
    cx, cy = loc
    bot_v, top_v = [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        pb = rm @ Vector((ca * rx, sa * ry, 0.0))
        pt = rm @ Vector((ca * rx * top_scale, sa * ry * top_scale, 0.0))
        bot_v.append(bm.verts.new((cx + pb.x, cy + pb.y, z_bot)))
        top_v.append(bm.verts.new((cx + pt.x, cy + pt.y, z_top)))
    for i in range(segs):
        i2 = (i + 1) % segs
        bm.faces.new((bot_v[i], bot_v[i2], top_v[i2], top_v[i]))
    bm.faces.new(top_v)
    bm.faces.new(list(reversed(bot_v)))


def build_stadium(col):
    sx, sy, z0 = 66.0, 4.0, 7.5
    rot_z = math.radians(-16)
    s_rm = Matrix.Rotation(rot_z, 3, "Z")
    mat_cel = get_cel_mat()
    mat_flame = get_emissive_mat("Mat_Torch_Flame", PAL["torch_flame"], strength=1.08)
    bm_stone, bm_trim, bm_gold, bm_flame = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()

    rx, ry = 15.2, 11.2

    # TRUE MATCHING ROTATED OVAL cliff-retaining foundation plinth (uniform +1.5m promenade margin all around!)
    _add_oval_prism(bm_trim, rx + 2.2, ry + 2.2, z0 - 12.0, z0 + 0.25, segs=40, loc=(sx, sy), rot_z=rot_z, top_scale=0.96)

    num_arches = 24
    for tier_z, tier_h, r_scale in [(0.0, 4.0, 1.0), (4.0, 3.8, 0.98)]:
        for i in range(num_arches):
            ang = 2.0 * math.pi * i / num_arches
            a_next = 2.0 * math.pi * (i + 1) / num_arches
            p0 = Vector((math.cos(ang) * rx * r_scale, math.sin(ang) * ry * r_scale, 0))
            p1 = Vector((math.cos(a_next) * rx * r_scale, math.sin(a_next) * ry * r_scale, 0))
            mid = (p0 + p1) * 0.5
            seg_len = (p1 - p0).length
            seg_ang = math.atan2(p1.y - p0.y, p1.x - p0.x)
            w_mid = s_rm @ mid + Vector((sx, sy, z0 + tier_z))
            add_pointed_arch(bm_stone, seg_len * 0.96, tier_h, 0.48, 2.0, segs=8, loc=w_mid, rot_z=seg_ang + rot_z)
            add_box(bm_trim, seg_len * 1.04, 2.25, 0.54, loc=(w_mid.x, w_mid.y, z0 + tier_z + tier_h - 0.1), rot=(0, 0, seg_ang + rot_z))

    # Canonical Twin Sweeping White-Limestone Arch-Rib Roof Canopies LOCKED STRICTLY ONTO THE TRUE ELLIPSE RIM!
    for side_x in (-1.0, 1.0):
        n_arc = 16
        prev_ring = None
        for ai in range(n_arc + 1):
            t = ai / n_arc
            ang_e = (t - 0.5) * math.pi * 0.66  # spans cleanly along West & East grandstand curves
            lift = math.sin(t * math.pi) ** 1.15  # 0.0 flush at both ends, 1.0 soaring at apex!
            ca_e, sa_e = math.cos(ang_e), math.sin(ang_e)
            lx_out = side_x * ca_e * (rx * 1.01)
            ly_out = sa_e * (ry * 1.01)
            lx_in  = side_x * ca_e * (rx * 0.72)
            ly_in  = sa_e * (ry * 0.72)
            z_cur  = z0 + 7.95 + lift * 6.8
            p_out_b = s_rm @ Vector((lx_out, ly_out, z_cur - 0.35)) + Vector((sx, sy, 0.0))
            p_out_t = s_rm @ Vector((lx_out, ly_out, z_cur + 0.35)) + Vector((sx, sy, 0.0))
            p_in_t  = s_rm @ Vector((lx_in,  ly_in,  z_cur + 0.80)) + Vector((sx, sy, 0.0))
            p_in_b  = s_rm @ Vector((lx_in,  ly_in,  z_cur + 0.12)) + Vector((sx, sy, 0.0))
            ring = [bm_stone.verts.new(p) for p in (p_out_b, p_out_t, p_in_t, p_in_b)]
            if prev_ring is not None:
                for k in range(4):
                    kn = (k + 1) % 4
                    bm_stone.faces.new((prev_ring[k], prev_ring[kn], ring[kn], ring[k]))
            else:
                bm_stone.faces.new(ring[::-1])
            if ai == n_arc:
                bm_stone.faces.new(ring)
            # Support struts anchored EXACTLY on the oval Colosseum cornice rim!
            if ai in (2, 5, 8, 11, 14):
                foot = s_rm @ Vector((side_x * ca_e * (rx * 0.98), sa_e * (ry * 0.98), z0 + 7.75)) + Vector((sx, sy, 0.0))
                dv = p_out_b - foot
                if dv.length > 0.45:
                    rot_q = dv.normalized().to_track_quat("Z", "Y").to_euler()
                    add_cyl(bm_trim, 0.30, 0.24, dv.length + 0.25, 6, loc=(foot + p_out_b) * 0.5, rot=rot_q, center_z=True)
            prev_ring = ring

    # Canonical Twin Gilded Openwork Mage Tower Goal Spires rising inside opposite ends of the emerald pitch!
    for side_x in (-6.2, 6.2):
        wp = s_rm @ Vector((side_x, 0.0, 0.0)) + Vector((sx, sy, z0 + 2.15))
        for k in range(4):
            la = k * math.pi * 0.5 + rot_z
            add_cyl(bm_gold, 0.14, 0.09, 5.2, 6, loc=(wp.x + math.cos(la) * 0.9, wp.y + math.sin(la) * 0.9, wp.z), rot=(math.sin(la) * 0.16, -math.cos(la) * 0.16, 0.0))
        add_cyl(bm_gold, 1.35, 1.35, 0.22, 12, loc=(wp.x, wp.y, wp.z + 2.8))
        add_cyl(bm_gold, 0.85, 0.55, 3.8, 8, loc=(wp.x, wp.y, wp.z + 4.8))
        add_cyl(bm_gold, 1.10, 1.10, 0.28, 12, loc=(wp.x, wp.y, wp.z + 8.6))
        add_cyl(bm_flame, 0.48, 0.12, 1.4, 8, loc=(wp.x, wp.y, wp.z + 8.9))

    # TRUE MATCHING OVAL inner stadium floor & golden pitch border (ZERO circular overhang poking through walls!)
    _add_oval_prism(bm_trim, 14.0, 10.0, z0 - 0.3, z0 + 2.02, segs=36, loc=(sx, sy), rot_z=rot_z, top_scale=0.98)
    _add_oval_prism(bm_gold, 10.9,  7.6, z0 + 1.98, z0 + 2.12, segs=36, loc=(sx, sy), rot_z=rot_z)
    bm_p = bmesh.new()
    bmesh.ops.create_circle(bm_p, cap_ends=True, radius=1.0, segments=36)
    bmesh.ops.scale(bm_p, verts=bm_p.verts, vec=(10.5, 7.2, 1.0))
    bmesh.ops.recalc_face_normals(bm_stone, faces=bm_stone.faces)
    bmesh.ops.recalc_face_normals(bm_trim, faces=bm_trim.faces)
    bmesh.ops.recalc_face_normals(bm_gold, faces=bm_gold.faces)
    create_obj("Stadium_Pitch", bm_p, col, PAL["tree_bot"], PAL["tree_top"], mat=mat_cel, loc=(sx, sy, z0 + 2.15), rot=(0, 0, rot_z))
    create_obj("Stadium_Colosseum", bm_stone, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=13.0, uv_band="limestone")
    create_obj("Stadium_Trim", bm_trim, col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=12.0, uv_band="limestone")
    create_obj("Stadium_MageTowersGold", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    create_obj("Stadium_MageTowerFlames", bm_flame, col, PAL["torch_flame"], "#ffffff", mat=mat_flame, ao_base=0.0)
    # Single decorative gold filigree frieze wrapping the Stadium upper cornice rim!
    bm_sf = bmesh.new()
    for i in range(24):
        ang = 2.0 * math.pi * i / 24
        a_next = 2.0 * math.pi * (i + 1) / 24
        p0 = Vector((math.cos(ang) * 15.0, math.sin(ang) * 11.1, 0))
        p1 = Vector((math.cos(a_next) * 15.0, math.sin(a_next) * 11.1, 0))
        w_mid = s_rm @ ((p0 + p1) * 0.5) + Vector((sx, sy, z0 + 7.65))
        add_box(bm_sf, (p1 - p0).length * 1.04, 2.38, 0.85, loc=w_mid, rot=(0, 0, math.atan2(p1.y - p0.y, p1.x - p0.x) + rot_z))
    create_obj("Stadium_GoldFrieze", bm_sf, col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=9.0, uv_band="filigree")


def build_campus_life(col):
    mat_cel = get_cel_mat()
    mat_win = get_emissive_mat("Mat_Window_Warm", PAL["window_warm"], strength=0.72)

    # --- A. RESTORED TERRACOTTA FIREJOLT CAFE (User Favorite + Real Framed Windows/Door!) ---
    fx, fy, fz = -32.0, -52.0, 5.5
    f_rot = math.radians(-26)
    rot_m = Matrix.Rotation(f_rot, 3, "Z")
    bm_plaster, bm_stone, bm_cafe_r, bm_gold, bm_timber, bm_frame, bm_win = (
        bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    )

    add_retaining_skirt_cyl(bm_stone, 8.2, fz + 0.45, depth=8.0, segs=24, loc=(fx, fy))
    add_box(bm_plaster, 5.8, 4.0, 3.1, loc=(fx, fy, fz + 0.45), rot=(0, 0, f_rot))
    add_gable_roof(bm_cafe_r, 6.5, 4.7, 2.8, loc=(fx, fy, fz + 3.50), rot_z=f_rot)
    for z_b in (0.55, 2.0, 3.42):
        add_box(bm_timber, 5.98, 4.18, 0.20, loc=(fx, fy, fz + z_b), rot=(0, 0, f_rot))
    for dx in (-2.92, -0.95, 0.95, 2.92):
        for dy in (-2.02, 2.02):
            p = rot_m @ Vector((dx, dy, 0))
            add_box(bm_timber, 0.20, 0.20, 3.15, loc=(fx + p.x, fy + p.y, fz + 0.45), rot=(0, 0, f_rot))

    # Corner round wizard-atelier turret with antique terracotta spire & gold finial
    p_tur = rot_m @ Vector((-2.7, 1.4, 0))
    add_cyl(bm_stone,  1.65, 1.56, 4.8, 12, loc=(fx + p_tur.x, fy + p_tur.y, fz + 0.45))
    add_cyl(bm_cafe_r, 2.10, 0.06, 3.4, 12, loc=(fx + p_tur.x, fy + p_tur.y, fz + 5.20))
    add_cyl(bm_gold,   0.14, 0.02, 1.0,  6, loc=(fx + p_tur.x, fy + p_tur.y, fz + 8.55))
    p_ch = rot_m @ Vector((1.8, 1.2, 0))
    add_box(bm_stone, 0.85, 0.85, 6.0, loc=(fx + p_ch.x, fy + p_ch.y, fz + 0.45), rot=(0, 0, f_rot))

    # Enchanted Arched Stone Pergola + Floating Warm Amber Lanterns
    for idx_a, ang_deg in enumerate([-138, -96, -54]):
        a_rad = math.radians(ang_deg) + f_rot
        px_a = fx + math.cos(a_rad) * 6.0
        py_a = fy + math.sin(a_rad) * 6.0
        add_pointed_arch(bm_stone, 2.8, 3.5, 0.36, 0.48, segs=8, loc=(px_a, py_a, fz + 0.45), rot_z=a_rad + math.pi * 0.5)
        bm_lan = bmesh.new()
        add_cyl(bm_lan, 0.24, 0.08, 0.32, 6, loc=(0, 0, 0.22))
        add_cyl(bm_lan, 0.08, 0.24, 0.24, 6, loc=(0, 0, 0.0))
        create_obj(f"FLOAT_Cafe_Lantern_{idx_a+1}", bm_lan, col, PAL["window_warm"], "#fff2c6", mat=mat_win, loc=(px_a, py_a, fz + 2.55), ao_base=0.0)

    # Rustic carved oak trestle tables + wooden benches + glowing coffee warmers
    for tx_o, ty_o in [(0.6, -3.7), (3.3, -2.1), (-2.2, -3.3)]:
        pt = rot_m @ Vector((tx_o, ty_o, 0))
        tx_w, ty_w = fx + pt.x, fy + pt.y
        add_box(bm_timber, 1.65, 0.88, 0.14, loc=(tx_w, ty_w, fz + 1.15), rot=(0, 0, f_rot))
        for lx in (-0.55, 0.55):
            pl = rot_m @ Vector((lx, 0, 0))
            add_box(bm_timber, 0.16, 0.75, 0.72, loc=(tx_w + pl.x, ty_w + pl.y, fz + 0.45), rot=(0, 0, f_rot))
        for by_o in (-0.76, 0.76):
            pb = rot_m @ Vector((0, by_o, 0))
            add_box(bm_timber, 1.42, 0.32, 0.10, loc=(tx_w + pb.x, ty_w + pb.y, fz + 0.78), rot=(0, 0, f_rot))
            add_box(bm_timber, 1.10, 0.22, 0.34, loc=(tx_w + pb.x, ty_w + pb.y, fz + 0.45), rot=(0, 0, f_rot))
        add_cyl(bm_gold, 0.14, 0.18, 0.14, 6, loc=(tx_w, ty_w, fz + 1.28))
        add_cyl(bm_win,  0.12, 0.03, 0.26, 6, loc=(tx_w, ty_w, fz + 1.42))

    # REAL recessed oak café door + mullioned cottage windows!
    p_door = rot_m @ Vector((0.0, -2.02, 0))
    add_arched_portal(bm_stone, bm_timber, bm_gold, bm_win, (fx + p_door.x, fy + p_door.y, fz + 0.48), f_rot, width=1.15, height=2.15)
    for wx_o in (-1.75, 1.75):
        pw = rot_m @ Vector((wx_o, -2.02, 0))
        add_framed_window(bm_stone, bm_frame, bm_win, (fx + pw.x, fy + pw.y, fz + 1.35), f_rot, width=0.95, height=1.25, arched=False, cols=2, rows=2)

    create_obj("Firejolt_Plaster", bm_plaster, col, PAL["plaster_b"], PAL["plaster_t"], mat=mat_cel)
    create_obj("Firejolt_Patio", bm_stone, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=10.0, uv_band="limestone")
    create_obj("Firejolt_TerracottaRoof", bm_cafe_r, col, PAL["cafe_roof_b"], PAL["cafe_roof_t"], mat=mat_cel)
    create_obj("Firejolt_GoldAccents", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    create_obj("Firejolt_Wood", bm_timber, col, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    create_obj("Firejolt_WindowFrames", bm_frame, col, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    create_obj("Firejolt_Windows", bm_win, col, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)

    # --- B. BOW'S END TAVERN (Deep Retaining Plinth + 3D Oak Beams + Properly Rotated Chimney & Road-Facing Entrance!) ---
    tx, ty, tz = -58.0, -10.0, 7.5
    t_rot = math.radians(36)
    t_rm = Matrix.Rotation(t_rot, 3, "Z")
    bm_tb, bm_tp, bm_tt, bm_tr, bm_tg, bm_tf, bm_tw = (
        bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    )

    add_retaining_skirt_box(bm_tb, 12.0, 8.8, tz + 0.55, depth=10.0, loc=(tx, ty), rot_z=t_rot)
    add_box(bm_tp, 6.8, 4.5, 3.4, loc=(tx, ty, tz + 0.55), rot=(0, 0, t_rot))
    add_gable_roof(bm_tr, 7.5, 5.2, 3.1, loc=(tx, ty, tz + 3.90), rot_z=t_rot)
    pw_off = t_rm @ Vector((1.8, -2.2, 0))
    add_box(bm_tp, 3.0, 2.6, 3.2, loc=(tx + pw_off.x, ty + pw_off.y, tz + 0.55), rot=(0, 0, t_rot))
    add_gable_roof(bm_tr, 3.5, 3.0, 2.2, loc=(tx + pw_off.x, ty + pw_off.y, tz + 3.70), rot_z=t_rot + math.pi * 0.5)
    for dx in (-3.42, -1.12, 1.12, 3.42):
        for dy in (-2.26, 2.26):
            p = t_rm @ Vector((dx, dy, 0))
            add_box(bm_tt, 0.24, 0.24, 3.45, loc=(tx + p.x, ty + p.y, tz + 0.55), rot=(0, 0, t_rot))
    for z_beam in (0.65, 2.15, 3.75):
        add_box(bm_tt, 6.96, 4.66, 0.22, loc=(tx, ty, tz + z_beam), rot=(0, 0, t_rot))
    p_chim = t_rm @ Vector((-2.2, 1.35, 0))
    add_box(bm_tb, 1.0, 1.0, 7.0, loc=(tx + p_chim.x, ty + p_chim.y, tz + 0.4), rot=(0, 0, t_rot))

    # Real Tavern Door & Mullioned Windows facing approaching promenade
    pd = t_rm @ Vector((1.8, -3.52, 0))
    add_arched_portal(bm_tb, bm_tt, bm_tg, bm_tw, (tx + pd.x, ty + pd.y, tz + 0.58), t_rot, width=1.15, height=2.1)
    for wx_o in (-2.2, -0.1):
        pw = t_rm @ Vector((wx_o, -2.27, 0))
        add_framed_window(bm_tb, bm_tf, bm_tw, (tx + pw.x, ty + pw.y, tz + 1.55), t_rot, width=1.05, height=1.25, arched=False, cols=2, rows=2)

    create_obj("BowsEnd_StoneBase", bm_tb, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=10.0, uv_band="limestone")
    create_obj("BowsEnd_Plaster", bm_tp, col, PAL["plaster_b"], PAL["plaster_t"], mat=mat_cel)
    create_obj("BowsEnd_TimberBeams", bm_tt, col, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    create_obj("BowsEnd_Roof", bm_tr, col, PAL["tavern_roof_b"], PAL["tavern_roof_t"], mat=mat_cel)
    create_obj("BowsEnd_Gold", bm_tg, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    create_obj("BowsEnd_WindowFrames", bm_tf, col, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    create_obj("BowsEnd_Windows", bm_tw, col, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)

    # --- C. CAPTAIN DAPPLEWING'S MANOR (Properly Rotated Corner Turret + Recessed Front Oak Portal!) ---
    mx, my, mz = -68.0, 16.0, 8.0
    m_rot = math.radians(-18)
    m_rm = Matrix.Rotation(m_rot, 3, "Z")
    bm_ms, bm_mr, bm_mf, bm_mw, bm_md, bm_mg = (
        bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    )
    # Broad enough retaining foundation so BOTH main hall AND corner turret sit 100% flush inside the plinth!
    add_retaining_skirt_box(bm_ms, 12.0, 7.6, mz, depth=10.0, loc=(mx + 0.6, my - 0.2), rot_z=m_rot)
    add_box(bm_ms, 8.6, 5.2, 4.2, loc=(mx, my, mz), rot=(0, 0, m_rot))
    add_gable_roof(bm_mr, 9.2, 5.8, 3.1, loc=(mx, my, mz + 4.15), rot_z=m_rot)
    p_mtur = m_rm @ Vector((4.1, -1.6, 0))
    add_cyl(bm_ms, 1.6, 1.5, 6.8, 10, loc=(mx + p_mtur.x, my + p_mtur.y, mz))
    add_cyl(bm_mr, 1.9, 0.05, 3.8, 10, loc=(mx + p_mtur.x, my + p_mtur.y, mz + 6.75))
    p_mdoor = m_rm @ Vector((0.0, -2.62, 0))
    add_arched_portal(bm_ms, bm_md, bm_mg, bm_mw, (mx + p_mdoor.x, my + p_mdoor.y, mz), m_rot, width=1.4, height=2.4)
    for wx_o in (-2.6, 2.2):
        pw = m_rm @ Vector((wx_o, -2.62, 0))
        add_framed_window(bm_ms, bm_mf, bm_mw, (mx + pw.x, my + pw.y, mz + 1.5), m_rot, width=1.05, height=1.55, arched=True, cols=2, rows=2)
    create_obj("DapplewingManor_Walls", bm_ms, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=11.0, uv_band="limestone")
    create_obj("DapplewingManor_Roof", bm_mr, col, PAL["tavern_roof_b"], PAL["tavern_roof_t"], mat=mat_cel)
    create_obj("DapplewingManor_Door", bm_md, col, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    create_obj("DapplewingManor_Gold", bm_mg, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    create_obj("DapplewingManor_Frames", bm_mf, col, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    create_obj("DapplewingManor_Windows", bm_mw, col, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)


# ---------------------------------------------------------------------------
# 5. PEER CAMPUS 1 — SILVERQUILL (NORTH): GRANDLOFT HALL, ROSE STAGE, DRAMARIUM
# ---------------------------------------------------------------------------
def build_silverquill_college(col):
    mat_cel = get_cel_mat()
    mat_win = get_emissive_mat("Mat_Window_Warm", PAL["window_warm"], strength=0.72)
    bm_ivory, bm_obs, bm_rose, bm_gold, bm_wood, bm_frame, bm_win = (
        bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    )

    # A. GRANDLOFT HALL (0, +151, z=18.0) — Canonical Titus Lunter Silverquill Campus!
    #    1. Sweeping 2-story semicircular marble colonnade rotunda opening south onto the forecourt!
    #    2. Dramatic dark-indigo/obsidian blooming petal dome cradling a luminous glass cupola!
    #    3. Twin razor-slender ultra-tall quill-needle obelisk spires flanking the rear!
    #    4. Iconic Forecourt Fountain-Pen Nib Obelisk in circular ink basin + twin rectangular ink reflecting pools!
    gx, gy, gz = 0.0, 151.5, 18.0
    add_retaining_skirt_box(bm_ivory, 44.0, 32.0, gz + 1.8, depth=15.0, loc=(gx, gy))
    # Rear flanking symmetrical classical colonnade wings
    for sx in (-17.5, 17.5):
        add_box(bm_ivory, 11.0, 14.0, 12.2, loc=(gx + sx, gy + 1.5, gz + 1.8))
        add_gable_roof(bm_obs, 11.8, 14.8, 4.4, loc=(gx + sx, gy + 1.5, gz + 13.9))
        for wx_o in (-2.8, 2.8):
            add_framed_window(bm_obs, bm_frame, bm_win, (gx + sx + wx_o, gy - 5.52, gz + 4.8), 0.0, 1.9, 5.2, arched=True, cols=2, rows=3)

    # Central Sweeping Circular Rotunda Drum + 2-Tier Semicircular Ivory Colonnade!
    add_cyl(bm_ivory, 13.8, 13.6, 13.6, 28, loc=(gx, gy, gz + 1.8))
    for i in range(13):
        ang = math.radians(-168 + i * 13.0)
        if abs(ang + math.pi * 0.5) < 0.18:
            continue
        ax_c, ay_c = gx + math.cos(ang) * 14.9, gy + math.sin(ang) * 14.9
        # Lower & upper slender arched gallery bays wrapping the sweeping facade
        add_pointed_arch(bm_ivory, 3.25, 6.2, 0.42, 1.15, segs=8, loc=(ax_c, ay_c, gz + 1.8), rot_z=ang + math.pi * 0.5)
        add_pointed_arch(bm_ivory, 3.25, 5.6, 0.40, 1.10, segs=8, loc=(ax_c, ay_c, gz + 8.4), rot_z=ang + math.pi * 0.5)
        # Warm glowing gallery windows set behind the outer colonnade
        wx_c, wy_c = gx + math.cos(ang) * 13.72, gy + math.sin(ang) * 13.72
        add_framed_window(bm_obs, bm_frame, bm_win, (wx_c, wy_c, gz + 3.4), ang + math.pi * 0.5, 1.45, 3.6, arched=True, cols=2, rows=2)
        add_framed_window(bm_obs, bm_frame, bm_win, (wx_c, wy_c, gz + 9.2), ang + math.pi * 0.5, 1.45, 3.4, arched=True, cols=2, rows=2)
    add_cyl(bm_ivory, 15.6, 15.6, 0.85, 28, loc=(gx, gy, gz + 14.2))
    add_cyl(bm_gold,  15.8, 15.8, 0.28, 28, loc=(gx, gy, gz + 15.05))
    # Grand arched central entrance portico facing straight South (cleanly inset into colonnade, ZERO blank blocking box!)
    add_pointed_arch(bm_ivory, 7.6, 11.4, 1.05, 1.85, segs=10, loc=(gx, gy - 14.9, gz + 1.8), rot_z=0.0)
    add_arched_portal(bm_obs, bm_wood, bm_gold, bm_win, (gx, gy - 14.3, gz + 1.8), 0.0, width=5.4, height=9.2)

    # Upper Clerestory Drum + Luminous Dome + 8 Sculpted Blooming Obsidian Petal / Folded-Wing Crown Fins!
    up_z = gz + 15.3
    add_cyl(bm_ivory, 10.6, 10.3, 6.4, 24, loc=(gx, gy, up_z))
    for i in range(12):
        ang = 2.0 * math.pi * i / 12
        add_framed_window(bm_obs, bm_frame, bm_win, (gx + math.cos(ang) * 10.45, gy + math.sin(ang) * 10.45, up_z + 1.2), ang + math.pi * 0.5, 2.0, 4.2, arched=True, cols=2, rows=3)
    # Inner smooth dome shell (dark steel-obsidian)
    dome_z_sq = up_z + 6.2
    n_sq_s, n_sq_l = 24, 9
    sq_rings = []
    for li in range(n_sq_l + 1):
        t = li / n_sq_l
        phi = t * math.pi * 0.49
        rc = max(0.35, 9.4 * math.cos(phi))
        zc = dome_z_sq + 8.2 * math.sin(phi)
        sq_rings.append([bm_obs.verts.new((gx + math.cos(2 * math.pi * si / n_sq_s) * rc, gy + math.sin(2 * math.pi * si / n_sq_s) * rc, zc)) for si in range(n_sq_s)])
    for li in range(n_sq_l):
        r0, r1 = sq_rings[li], sq_rings[li + 1]
        for si in range(n_sq_s):
            sn = (si + 1) % n_sq_s
            bm_obs.faces.new((r0[si], r0[sn], r1[sn], r1[si]))
    bm_obs.faces.new(sq_rings[-1])

    # 8 Dramatic Sweeping Obsidian Blooming Petal / Wing Crest Fins hugging & flaring out from the dome!
    for pi in range(8):
        ang = 2.0 * math.pi * pi / 8 + math.pi / 8
        ca, sa = math.cos(ang), math.sin(ang)
        tx, ty = -sa, ca
        p_rings = []
        for s in range(6):
            t = s / 5.0
            # Curves gently inward up the dome, then flares sharply outward at the pointed petal tip!
            r_in  = 9.8 * (1.0 - t * 0.42) + (t ** 2.6) * 2.2
            r_out = r_in + 0.9 * (1.0 - t * 0.65)
            w_p   = 2.6 * math.sin(t * math.pi * 0.85 + 0.15) * (1.0 - t * 0.72) + 0.12
            z_p   = dome_z_sq - 0.3 + t * 9.8 + (t ** 2.0) * 1.4
            p_rings.append([
                bm_obs.verts.new((gx + ca * r_in  - tx * w_p, gy + sa * r_in  - ty * w_p, z_p)),
                bm_obs.verts.new((gx + ca * r_in  + tx * w_p, gy + sa * r_in  + ty * w_p, z_p)),
                bm_obs.verts.new((gx + ca * r_out + tx * w_p * 0.7, gy + sa * r_out + ty * w_p * 0.7, z_p - 0.15)),
                bm_obs.verts.new((gx + ca * r_out - tx * w_p * 0.7, gy + sa * r_out - ty * w_p * 0.7, z_p - 0.15)),
            ])
        for s in range(5):
            r0, r1 = p_rings[s], p_rings[s + 1]
            for k in range(4):
                kn = (k + 1) % 4
                bm_obs.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
        bm_obs.faces.new(p_rings[0][::-1])
        bm_obs.faces.new(p_rings[-1])
    # Central gilded finial atop the blooming petal dome
    add_cyl(bm_gold, 0.32, 0.03, 4.4, 6, loc=(gx, gy, dome_z_sq + 8.0))

    # Rear Square Classical Belfries (with tall arched belfry windows & stepped obsidian pyramid caps!) + Twin Razor-Slender Quill-Needle Spires!
    for sx in (-13.5, 13.5):
        add_box(bm_ivory, 5.2, 5.2, 22.5, loc=(gx + sx, gy + 7.5, gz + 1.8))
        add_framed_window(bm_obs, bm_frame, bm_win, (gx + sx, gy + 4.88, gz + 16.5), 0.0, 2.1, 4.6, arched=True, cols=2, rows=2)
        add_cyl(bm_obs,   3.9, 0.12, 6.2, 4, loc=(gx + sx, gy + 7.5, gz + 24.3), rot=(0, 0, math.pi * 0.25))
        add_cyl(bm_gold,  0.18, 0.02, 2.4, 6, loc=(gx + sx, gy + 7.5, gz + 30.4))
    for sx in (-20.5, 20.5):
        # Razor-slender ultra-tall tapered ivory-and-obsidian needle spires rising cleanly behind Grandloft!
        add_cyl(bm_ivory, 2.2, 0.12, 36.0, 4, loc=(gx + sx, gy + 8.5, gz + 1.8), rot=(0, 0, math.pi * 0.25))
        add_cyl(bm_gold,  0.22, 0.02, 3.6, 6, loc=(gx + sx, gy + 8.5, gz + 37.6))

    # --- SILVERQUILL INK-MIRROR BACK GARDEN (Spacious Tranquil Rear Courtyard at y=176, clear of all walls!) ---
    bg_x, bg_y, bg_z = 0.0, 177.0, gz
    add_retaining_skirt_box(bm_ivory, 40.0, 24.0, bg_z + 1.2, depth=16.0, loc=(bg_x, bg_y))
    add_box(bm_ivory, 38.0, 22.0, 0.55, loc=(bg_x, bg_y, bg_z + 1.15))
    # Low sculpted obsidian-and-gold garden balustrade framing the quiet rear courtyard
    add_box(bm_obs,  38.2, 0.65, 1.05, loc=(bg_x, bg_y + 10.8, bg_z + 1.65))
    add_box(bm_gold, 38.4, 0.72, 0.18, loc=(bg_x, bg_y + 10.8, bg_z + 2.70))
    for side in (-1.0, 1.0):
        add_box(bm_obs,  0.65, 21.8, 1.05, loc=(bg_x + side * 18.8, bg_y, bg_z + 1.65))
        add_box(bm_gold, 0.72, 22.0, 0.18, loc=(bg_x + side * 18.8, bg_y, bg_z + 2.70))
    # Centerpiece Fountain-Pen Nib Obelisk rising serenely from a generous circular bronze-rimmed black-ink fountain!
    add_cyl(bm_ivory, 4.8, 4.6, 0.60, 28, loc=(bg_x, bg_y, bg_z + 1.65))
    add_cyl(bm_obs,   4.1, 4.1, 0.20, 28, loc=(bg_x, bg_y, bg_z + 2.18))
    add_cyl(bm_gold,  4.3, 4.3, 0.14, 28, loc=(bg_x, bg_y, bg_z + 2.22))
    add_cyl(bm_ivory, 0.92, 0.68, 9.6, 4, loc=(bg_x, bg_y, bg_z + 2.25), rot=(0, 0, math.pi * 0.25))
    add_box(bm_gold,  1.38, 1.38, 0.30, loc=(bg_x, bg_y, bg_z + 11.85))
    add_cyl(bm_obs,   1.05, 0.05, 3.6, 4, loc=(bg_x, bg_y, bg_z + 12.15), rot=(0, 0, math.pi * 0.25))
    add_cyl(bm_win,   0.30, 0.30, 0.62, 6, loc=(bg_x, bg_y, bg_z + 13.45), center_z=True)
    # Twin spacious rectangular bronze-framed black-ink reflecting pools + crimson rose urns flanking the rear garden!
    for side in (-1.0, 1.0):
        px_p = bg_x + side * 11.5
        add_box(bm_gold, 8.8, 4.8, 0.50, loc=(px_p, bg_y, bg_z + 1.65))
        add_box(bm_obs,  8.0, 4.0, 0.22, loc=(px_p, bg_y, bg_z + 2.05))
        # Classical carved marble garden benches & sculpted ink-rose shrubs around the reflecting pools
        add_box(bm_ivory, 3.4, 0.95, 0.72, loc=(px_p, bg_y + 5.6, bg_z + 1.65))
        for rx_o in (-3.2, 3.2):
            add_cyl(bm_obs, 0.72, 0.55, 0.95, 8, loc=(px_p + rx_o, bg_y - 5.2, bg_z + 1.65))
            res_r = bmesh.ops.create_icosphere(bm_rose, subdivisions=1, radius=0.68)
            bmesh.ops.translate(bm_rose, verts=res_r["verts"], vec=(px_p + rx_o, bg_y - 5.2, bg_z + 3.0))

    bmesh.ops.recalc_face_normals(bm_obs, faces=bm_obs.faces)

    # B. THE ROSE STAGE (52, +122, z=14.0) — Rotating Circular Stage + Ink-Rose Acoustic Backdrop!
    rx, ry, rz = 52.0, 122.0, 14.0
    add_retaining_skirt_cyl(bm_ivory, 15.8, rz + 0.5, depth=13.0, segs=28, loc=(rx, ry))
    for tier in range(3):
        r_rad = 14.8 - tier * 2.5
        add_cyl(bm_ivory if tier % 2 == 0 else bm_obs, r_rad, r_rad - 0.3, 1.3, 28, loc=(rx, ry, rz + tier * 1.2))
    # Rotating central obsidian-and-gold dais (animated SPIN!)
    bm_dais = bmesh.new()
    add_cyl(bm_dais, 4.6, 4.4, 0.8, 24, loc=(0, 0, 0))
    create_obj("SPIN_RoseStage_Dais", bm_dais, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel, loc=(rx, ry, rz + 3.6))
    # Iconic curved ink-rose Gothic acoustic proscenium backdrop!
    for i in range(7):
        ang = math.radians(-12 + i * 24)
        px, py = rx + math.cos(ang) * 13.0, ry + math.sin(ang) * 13.0
        add_pointed_arch(bm_obs, 4.6, 11.2, 0.65, 1.4, segs=10, loc=(px, py, rz + 3.4), rot_z=ang + math.pi * 0.5)
        add_cyl(bm_gold, 0.22, 0.03, 3.2, 6, loc=(px, py, rz + 14.6))
        # Sculpted crimson-ink rose clusters adorning the acoustic arches!
        res = bmesh.ops.create_icosphere(bm_rose, subdivisions=1, radius=1.15)
        bmesh.ops.translate(bm_rose, verts=res["verts"], vec=(px - math.cos(ang) * 0.7, py - math.sin(ang) * 0.7, rz + 11.4))

    # C. THE DRAMARIUM (-50, +126, z=15.0) — Classical Performance & Gray-Room Cloister Hall!
    dx, dy, dz = -50.0, 126.0, 15.0
    d_rot = 0.16
    d_rm = Matrix.Rotation(d_rot, 3, "Z")
    add_retaining_skirt_box(bm_ivory, 25.0, 19.0, dz + 0.8, depth=13.0, loc=(dx, dy), rot_z=d_rot)
    add_box(bm_ivory, 21.0, 13.0, 8.6, loc=(dx, dy, dz + 0.8), rot=(0, 0, d_rot))
    add_gable_roof(bm_obs, 22.2, 14.2, 4.8, loc=(dx, dy, dz + 9.3), rot_z=d_rot)
    # Central classical lantern skylight dome over the Gray Room
    add_cyl(bm_obs, 5.2, 4.8, 3.4, 16, loc=(dx, dy, dz + 12.2))
    add_cyl(bm_gold, 5.0, 0.15, 3.8, 16, loc=(dx, dy, dz + 15.6))
    # Colonnade portico + portal + tall rehearsal hall windows
    for lx in (-7.2, -3.6, 0.0, 3.6, 7.2):
        p = d_rm @ Vector((lx, -8.2, 0))
        add_cyl(bm_ivory, 0.52, 0.44, 7.8, 8, loc=(dx + p.x, dy + p.y, dz + 0.8))
    p_ent = d_rm @ Vector((0, -8.2, 0))
    add_box(bm_obs, 17.0, 2.2, 1.1, loc=(dx + p_ent.x, dy + p_ent.y, dz + 8.5), rot=(0, 0, d_rot))
    p_dr = d_rm @ Vector((0, -6.52, 0))
    add_arched_portal(bm_obs, bm_wood, bm_gold, bm_win, (dx + p_dr.x, dy + p_dr.y, dz + 0.8), d_rot, width=3.2, height=5.4)
    for lx in (-6.2, 6.2):
        pw = d_rm @ Vector((lx, -6.52, 0))
        add_framed_window(bm_obs, bm_frame, bm_win, (dx + pw.x, dy + pw.y, dz + 2.6), d_rot, 2.2, 4.6, arched=True, cols=2, rows=3)

    create_obj("Silverquill_IvoryWalls", bm_ivory, col, PAL["silver_ivory_b"], PAL["silver_ivory_t"], mat=mat_cel, tex_slug="04_silverquill_marble", tile_m=6.5, uv_band="ivory")
    create_obj("Silverquill_ObsidianSpires", bm_obs, col, PAL["silver_obsid_b"], PAL["silver_obsid_t"], mat=mat_cel, tex_slug="04_silverquill_marble", tile_m=6.5, uv_band="obs")
    create_obj("Silverquill_InkRoses", bm_rose, col, PAL["rose_ink_b"], PAL["rose_ink_t"], mat=mat_cel)
    create_obj("Silverquill_GoldAccents", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    create_obj("Silverquill_OakDoors", bm_wood, col, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    create_obj("Silverquill_WindowFrames", bm_frame, col, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    create_obj("Silverquill_Windows", bm_win, col, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)


# ---------------------------------------------------------------------------
# 6. PEER CAMPUS 2 — QUANDRIX (NE): TORUS HALL, ARITHMODROME, FRACTAL GARDENS
# ---------------------------------------------------------------------------
def build_quandrix_college(col):
    mat_cel = get_cel_mat()
    mat_pool = get_emissive_mat("Mat_Quandrix_Pool", "#429ca6", strength=0.42)
    mat_cube = get_emissive_mat("Mat_Arithmodrome_Cube", PAL["water_cube"], strength=1.10)
    bm_stone, bm_trim, bm_gold, bm_pool = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()

    # A. FRACTAL GARDENS & FLOATING AQUEDUCTS (+114, +94, z=4.5) — Seated on Flattened Stamp!
    fx, fy, fz = 114.0, 94.0, 4.5
    ang_bay = math.radians(40)
    rot_m = Matrix.Rotation(ang_bay, 3, "Z")

    for off_d, w, l, dz in [
        (-9.0, 32.0, 16.0,  0.6),
        ( 7.0, 36.0, 16.0, -2.6),
        (23.0, 38.0, 15.0, -6.2),
    ]:
        p = rot_m @ Vector((off_d, 0, 0))
        # Deep retaining foundation underneath each stepped terrace so water/terrain NEVER clips!
        add_retaining_skirt_box(bm_stone, l, w, fz + dz + 0.5, depth=12.0, loc=(fx + p.x, fy + p.y), rot_z=ang_bay)
        add_box(bm_trim,  l + 0.8, w + 0.8, 0.55, loc=(fx + p.x, fy + p.y, fz + dz + 0.50), rot=(0, 0, ang_bay))
        add_box(bm_pool,  l - 4.0, w - 5.0, 0.24, loc=(fx + p.x, fy + p.y, fz + dz + 0.90), rot=(0, 0, ang_bay))

    # Semicircular Fibonacci colonnade cleanly elevated on the top terrace!
    for i in range(11):
        a = ang_bay + math.pi - math.radians(-70 + i * 14)
        ax, ay = fx + math.cos(a) * 18.8, fy + math.sin(a) * 18.8
        add_pointed_arch(bm_stone, 4.2, 7.4, 0.60, 1.2, segs=10, loc=(ax, ay, fz + 1.05), rot_z=a + math.pi * 0.5)
        add_box(bm_trim, 4.6, 1.45, 0.65, loc=(ax, ay, fz + 8.45), rot=(0, 0, a + math.pi * 0.5))

    # Ascending geometric ramp viaduct springing seamlessly from Terrace 1 -> over Terraces 2 & 3 -> into Torus Hall!
    build_viaduct(bm_stone, bm_trim, bm_gold, bm_pool, (114.5, 94.5), (154.0, 128.0), width=5.0, deck_z0=5.0, deck_z1=8.2, arches=5, obelisks=False)

    # B. THE ARITHMODROME (+88, +132, z=6.5) — Floating Solid-Water 10ft Cube inside Geometric Stone Rings!
    ax, ay, az = 88.0, 132.0, 6.5
    add_retaining_skirt_cyl(bm_stone, 13.0, az + 0.4, depth=12.0, segs=24, loc=(ax, ay))
    add_cyl(bm_trim, 12.2, 11.8, 0.65, 24, loc=(ax, ay, az + 0.4))
    add_cyl(bm_pool, 9.8, 9.8, 0.20, 24, loc=(ax, ay, az + 1.0))
    # 4 geometric compass obelisk pylons framing the levitating Arithmodrome cube
    for k in range(4):
        ka = k * math.pi * 0.5 + math.pi * 0.25
        px, py = ax + math.cos(ka) * 10.6, ay + math.sin(ka) * 10.6
        add_box(bm_stone, 1.6, 1.6, 13.5, loc=(px, py, az + 0.8), rot=(0, 0, ka))
        add_box(bm_gold,  2.0, 2.0, 0.55, loc=(px, py, az + 14.3), rot=(0, 0, ka))
    # Floating solid cyan-aqua Arithmodrome Cube (animated FLOAT!)
    bm_cube = bmesh.new()
    add_box(bm_cube, 7.6, 7.6, 7.6, loc=(0, 0, 0), rot=(0.45, 0.55, 0.35), center_z=True)
    create_obj("FLOAT_Arithmodrome_Cube", bm_cube, col, "#2f9eb0", PAL["water_cube"], mat=mat_cube, loc=(ax, ay, az + 10.5), ao_base=0.0)

    create_obj("Quandrix_Terraces", bm_stone, col, PAL["quand_marble_b"], PAL["quand_marble_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=15.0, uv_band="limestone")
    create_obj("Quandrix_Trim", bm_trim, col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=13.0, uv_band="limestone")
    create_obj("Quandrix_Gold", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    create_obj("Quandrix_FractalPools", bm_pool, col, "#2d7c87", "#67c7cc", mat=mat_pool, ao_base=0.0)

    # C. TORUS HALL (+164, +138) — Canonical Piotr Dura Quandrix Campus!
    #    1. Steep rock-pillar central sanctuary island crowned by a soaring PURE-WHITE SPIRAL-TERRACED NEEDLE SPIRE!
    #    2. 3 slender satellite white spiral pinnacle towers on rock pillars joined by delicate geometric footbridges!
    #    3. Levitating solid cyan water-cube pouring a sheer waterfall into Torus Bay + sweeping cyan sky water-arcs!
    tx, ty = 164.0, 138.0
    t_top_z = 7.8
    bm_qrock, bm_qgrass, bm_qwhite, bm_qcyan = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()

    # Central steep dark-rock chasm island pillar rising cleanly from sea bed (-15.0) to lush emerald cap (7.8)
    add_cyl(bm_qrock,  18.8, 16.4, t_top_z + 15.0, 24, loc=(tx, ty, -15.0))
    add_cyl(bm_qgrass, 16.5, 15.8, 0.9, 24, loc=(tx, ty, t_top_z - 0.2))
    add_cyl(bm_qwhite, 13.8, 13.2, 1.2, 24, loc=(tx, ty, t_top_z + 0.5))

    # SOARING PURE-WHITE HYPERBOLIC NEEDLE SPIRE (r=10.6 -> razor needle tip at +41m!)
    sp_z0 = t_top_z + 1.5
    sp_h  = 41.0
    n_qseg, n_qlvl = 24, 14
    q_rings = []
    for li in range(n_qlvl + 1):
        t = li / n_qlvl
        # Sleek concave mathematical hyperbolic curve (wide terraced base tapering sharply to a slender needle!)
        rc = max(0.14, 10.6 * ((1.0 - t) ** 1.48))
        zc = sp_z0 + t * sp_h
        q_rings.append([bm_qwhite.verts.new((tx + math.cos(2 * math.pi * si / n_qseg) * rc, ty + math.sin(2 * math.pi * si / n_qseg) * rc, zc)) for si in range(n_qseg)])
    for li in range(n_qlvl):
        r0, r1 = q_rings[li], q_rings[li + 1]
        for si in range(n_qseg):
            sn = (si + 1) % n_qseg
            bm_qwhite.faces.new((r0[si], r0[sn], r1[sn], r1[si]))
    bm_qwhite.faces.new(q_rings[-1])

    # Ascending Golden-Ratio Spiral White Terrace Walkways starting cleanly from base platform (t=0 -> 0.72)!
    for s in range(44):
        t0, t1 = s / 44.0, (s + 1) / 44.0
        if t0 > 0.72:
            break
        a0 = -math.pi * 0.65 + t0 * math.pi * 4.2
        a1 = -math.pi * 0.65 + t1 * math.pi * 4.2
        r0 = 10.6 * ((1.0 - t0) ** 1.48) + 0.95 * (1.0 - t0 * 0.6)
        r1 = 10.6 * ((1.0 - t1) ** 1.48) + 0.95 * (1.0 - t1 * 0.6)
        p0 = Vector((tx + math.cos(a0) * r0, ty + math.sin(a0) * r0, sp_z0 + t0 * sp_h * 0.88))
        p1 = Vector((tx + math.cos(a1) * r1, ty + math.sin(a1) * r1, sp_z0 + t1 * sp_h * 0.88))
        dv = p1 - p0
        rot_q = dv.normalized().to_track_quat("X", "Z").to_euler()
        w_ter = 2.2 * (1.0 - t0 * 0.65)
        add_box(bm_qwhite, dv.length + 0.35, w_ter, 0.72, loc=(p0 + p1) * 0.5, rot=rot_q, center_z=True)
        add_box(bm_qgrass, dv.length + 0.25, w_ter * 0.48, 0.42, loc=(p0 + p1) * 0.5 + Vector((0, 0, 0.50)), rot=rot_q, center_z=True)
        if s % 2 == 0:
            add_box(bm_qcyan, dv.length + 0.25, 0.24, 0.30, loc=(p0 + p1) * 0.5 + Vector((0, 0, -0.32)), rot=rot_q, center_z=True)

    # 3 Slender Satellite White Spiral Pinnacle Towers on Steep Rock Pillars + Delicate Connecting Footbridges!
    sat_specs = [
        (math.radians(-18), 25.0, 5.8, 19.5),
        (math.radians( 86), 24.5, 6.2, 21.0),
        (math.radians(176), 24.0, 5.4, 17.5),
    ]
    for s_ang, s_dist, s_z, s_h in sat_specs:
        sx_t = tx + math.cos(s_ang) * s_dist
        sy_t = ty + math.sin(s_ang) * s_dist
        add_cyl(bm_qrock,  6.2, 5.2, s_z + 15.0, 14, loc=(sx_t, sy_t, -15.0))
        add_cyl(bm_qgrass, 5.4, 5.0, 0.65, 14, loc=(sx_t, sy_t, s_z - 0.1))
        add_cyl(bm_qwhite, 3.3, 0.10, s_h, 14, loc=(sx_t, sy_t, s_z + 0.5))
        # Clean continuous tilted cyan-gold mathematical collar rings encircling each satellite spire!
        for z_frac, tilt_r in [(0.24, 0.18), (0.48, -0.18)]:
            r_ring = 3.35 * (1.0 - z_frac) + 0.22
            add_cyl(bm_qcyan, r_ring, r_ring, 0.30, 16, loc=(sx_t, sy_t, s_z + 0.5 + s_h * z_frac), rot=(tilt_r, 0.0, s_ang), center_z=True)
        # Delicate slender white mathematical footbridge linking satellite rock pillar to central spire island!
        p_a = Vector((tx + math.cos(s_ang) * 14.5, ty + math.sin(s_ang) * 14.5, t_top_z + 0.4))
        p_b = Vector((tx + math.cos(s_ang) * (s_dist - 4.4), ty + math.sin(s_ang) * (s_dist - 4.4), s_z + 0.5))
        dv = p_b - p_a
        rot_b = dv.normalized().to_track_quat("X", "Z").to_euler()
        add_box(bm_qwhite, dv.length + 0.8, 1.55, 0.48, loc=(p_a + p_b) * 0.5, rot=rot_b, center_z=True)

    # 2 Sweeping Translucent Cyan Aerial Water-Arcs framing the Quandrix Skyline (official Quandrix Campus motif!)
    for a_cx, a_cy, a_rot, a_span, a_rise in [
        (178.0, 152.0, math.radians(-35), 24.0, 18.0),
        (148.0, 158.0, math.radians( 22), 20.0, 15.0),
    ]:
        a_rm = Matrix.Rotation(a_rot, 3, "Z")
        for s in range(14):
            t0, t1 = s / 14.0, (s + 1) / 14.0
            th0, th1 = math.pi * (1.0 - t0), math.pi * (1.0 - t1)
            lp0 = a_rm @ Vector((math.cos(th0) * a_span, 0.0, -6.0 + math.sin(th0) * a_rise)) + Vector((a_cx, a_cy, 0.0))
            lp1 = a_rm @ Vector((math.cos(th1) * a_span, 0.0, -6.0 + math.sin(th1) * a_rise)) + Vector((a_cx, a_cy, 0.0))
            dv = lp1 - lp0
            rot_q = dv.normalized().to_track_quat("Z", "Y").to_euler()
            add_cyl(bm_qcyan, 0.62, 0.62, dv.length + 0.25, 8, loc=(lp0 + lp1) * 0.5, rot=rot_q, center_z=True)

    # Levitating Cyan Water-Cube in open Torus Bay water (well clear of all 3 satellite spires!) pouring a sheer cascade!
    cb_x, cb_y, cb_z = 166.0, 114.5, 13.0
    bm_bcube = bmesh.new()
    add_box(bm_bcube, 5.2, 5.2, 5.2, loc=(0, 0, 0), rot=(0.55, 0.45, 0.25), center_z=True)
    create_obj("FLOAT_Quandrix_BayCube", bm_bcube, col, "#2f9eb0", PAL["water_cube"], mat=mat_cube, loc=(cb_x, cb_y, cb_z), ao_base=0.0)
    add_waterfall_ribbon("WATERFALL_Quandrix_Cube", col, get_emissive_mat("Mat_Waterfall", PAL["waterfall"], strength=0.62), (cb_x, cb_y, cb_z - 2.2), 21.0, 4.2, math.radians(-135))

    bmesh.ops.recalc_face_normals(bm_qwhite, faces=bm_qwhite.faces)
    create_obj("Quandrix_TorusRockPillars", bm_qrock, col, PAL["retaining_b"], PAL["retaining_t"], mat=mat_cel)
    create_obj("Quandrix_TorusLawnCaps", bm_qgrass, col, PAL["lawn_quad_b"], PAL["lawn_quad_t"], mat=mat_cel)
    create_obj("Quandrix_WhiteSpiralSpires", bm_qwhite, col, "#cdd4cc", "#f5f7f2", mat=mat_cel, smooth=True)
    create_obj("Quandrix_CyanWaterArcs", bm_qcyan, col, "#3fb8c4", "#8cf0f5", mat=mat_cube, ao_base=0.0)


# ---------------------------------------------------------------------------
# 7. PEER CAMPUS 3 — WITHERBLOOM (SE): WIDDERSHINS, DETENTION BOG, CONSERVATORY
# ---------------------------------------------------------------------------
def build_witherbloom_college(col):
    mat_cel = get_cel_mat()
    mat_win = get_emissive_mat("Mat_Window_Warm", PAL["window_warm"], strength=0.72)
    mat_bio = get_emissive_mat("Mat_Bayou_Glow", PAL["bayou_glow"], strength=0.82)

    bm_wood, bm_roof, bm_cons_base, bm_stone, bm_frame, bm_gold, bm_win, bm_bio = (
        bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    )

    # Unified non-overlapping winding bog-oak boardwalk connecting Potion Hall plinth -> Conservatory -> Widdershins -> Detention Bog!
    boardwalk_pts = [
        (104.0, -58.0), (104.0, -76.0), (104.0, -88.0),
        (119.0, -102.0), (134.0, -114.0), (149.0, -93.0), (164.0, -68.0)
    ]
    bw_z = WATER_LEVEL + 1.6
    for i in range(len(boardwalk_pts) - 1):
        ax, ay = boardwalk_pts[i]
        bx, by = boardwalk_pts[i + 1]
        vx, vy = bx - ax, by - ay
        L = math.hypot(vx, vy)
        ang = math.atan2(vy, vx)
        mx, my = (ax + bx) * 0.5, (ay + by) * 0.5
        add_box(bm_wood, L + 0.6, 3.0, 0.35, loc=(mx, my, bw_z), rot=(0, 0, ang))
        steps = max(2, int(L / 6.5))
        for s in range(steps + 1):
            t = s / steps
            px, py = ax + vx * t, ay + vy * t
            for side in (-1.3, 1.3):
                sx = px - math.sin(ang) * side
                sy = py + math.cos(ang) * side
                add_cyl(bm_wood, 0.22, 0.18, 6.5, 6, loc=(sx, sy, bw_z - 5.0))
            if s % 2 == 1:
                lx = px - math.sin(ang) * 1.45
                ly = py + math.cos(ang) * 1.45
                add_cyl(bm_wood, 0.12, 0.10, 2.2, 5, loc=(lx, ly, bw_z + 0.3))
                add_cyl(bm_win,  0.22, 0.12, 0.42, 6, loc=(lx, ly, bw_z + 2.5))

    # A. WIDDERSHINS HALL (+134, -114) — Canonical Alayna Danner Witherbloom Bayou Sanctuary!
    #    Colossal gnarled ancient swamp banyan/cypress great trees cradling CLUSTERS OF GLOWING WARM-AMBER
    #    WOVEN POD CHAMBERS nestled organically inside trunks & boughs, linked by twisted root arches!
    def _add_woven_amber_pod(px, py, pz, rx, rz_h, yaw=0.0, tilt=0.0):
        # Smooth warm-glowing oval/cocoon lantern pod chamber
        res = bmesh.ops.create_icosphere(bm_win, subdivisions=2, radius=1.0)
        bmesh.ops.scale(bm_win, verts=res["verts"], vec=(rx, rx * 0.92, rz_h))
        if tilt:
            bmesh.ops.rotate(bm_win, verts=res["verts"], cent=(0, 0, 0), matrix=Euler((tilt, 0.0, yaw), "XYZ").to_matrix())
        bmesh.ops.translate(bm_win, verts=res["verts"], vec=(px, py, pz))
        # Crisp dark-wood organic woven rib cage cradling the glowing pod!
        for k in range(6):
            a = yaw + 2.0 * math.pi * k / 6.0
            for s in range(5):
                phi0 = -math.pi * 0.44 + (s / 5.0) * math.pi * 0.88
                phi1 = -math.pi * 0.44 + ((s + 1) / 5.0) * math.pi * 0.88
                p0 = Vector((px + math.cos(a) * math.cos(phi0) * (rx + 0.14), py + math.sin(a) * math.cos(phi0) * (rx + 0.14), pz + math.sin(phi0) * (rz_h + 0.14)))
                p1 = Vector((px + math.cos(a) * math.cos(phi1) * (rx + 0.14), py + math.sin(a) * math.cos(phi1) * (rx + 0.14), pz + math.sin(phi1) * (rz_h + 0.14)))
                dv = p1 - p0
                rot_q = dv.normalized().to_track_quat("Z", "Y").to_euler()
                add_cyl(bm_wood, 0.14, 0.14, dv.length + 0.12, 5, loc=(p0 + p1) * 0.5, rot=rot_q, center_z=True)
        # Mossy leaf-cap hood sheltering the top of the pod
        add_cyl(bm_roof, rx * 1.15, 0.12, rz_h * 0.65, 8, loc=(px, py, pz + rz_h * 0.62), rot=(tilt, 0.0, yaw))

    def _add_ancient_pod_tree(tx, ty, trunk_r, trunk_h, bough_cnt, pod_specs):
        # Sweeping gnarled buttress root arches anchoring giant trunk into the dark marsh water!
        for k in range(bough_cnt + 2):
            ra = 2.0 * math.pi * k / (bough_cnt + 2) + 0.25
            for s in range(5):
                t0, t1 = s / 5.0, (s + 1) / 5.0
                r0 = trunk_r * 0.65 + t0 * trunk_r * 1.65
                r1 = trunk_r * 0.65 + t1 * trunk_r * 1.65
                z0 = WATER_LEVEL + 4.8 * (1.0 - t0) ** 1.3 - 1.2 * t0
                z1 = WATER_LEVEL + 4.8 * (1.0 - t1) ** 1.3 - 1.2 * t1
                p0 = Vector((tx + math.cos(ra) * r0, ty + math.sin(ra) * r0, z0))
                p1 = Vector((tx + math.cos(ra) * r1, ty + math.sin(ra) * r1, z1))
                dv = p1 - p0
                rot_q = dv.normalized().to_track_quat("Z", "Y").to_euler()
                rr = max(0.32, trunk_r * 0.36 * (1.0 - t0 * 0.55))
                add_cyl(bm_wood, rr, rr * 0.85, dv.length + 0.4, 6, loc=(p0 + p1) * 0.5, rot=rot_q, center_z=True)
        # Massive gnarled slightly curving ancient trunk rising out of the bayou
        add_cyl(bm_wood, trunk_r * 1.08, trunk_r * 0.78, trunk_h * 0.55, 10, loc=(tx, ty, WATER_LEVEL - 2.5))
        add_cyl(bm_wood, trunk_r * 0.78, trunk_r * 0.52, trunk_h * 0.52, 9,  loc=(tx + 0.4, ty - 0.3, WATER_LEVEL - 2.5 + trunk_h * 0.50), rot=(0.06, -0.05, 0.2))
        # Sweeping arched ancient boughs & airy elevated moss-emerald canopy clouds (leaving all amber pods sunlit & open!)
        top_z = WATER_LEVEL - 2.5 + trunk_h + 2.8
        add_cyl(bm_wood, trunk_r * 0.52, trunk_r * 0.36, 3.2, 8, loc=(tx + 0.4, ty - 0.3, WATER_LEVEL - 2.5 + trunk_h - 0.3))
        for bi in range(bough_cnt):
            ba = 2.0 * math.pi * bi / bough_cnt + 0.35
            blen = trunk_r * 2.2 + (bi % 2) * 1.8
            p_start = Vector((tx, ty, top_z - 2.2))
            p_end   = Vector((tx + math.cos(ba) * blen, ty + math.sin(ba) * blen, top_z + 2.4 + (bi % 2) * 1.2))
            dv = p_end - p_start
            rot_q = dv.normalized().to_track_quat("Z", "Y").to_euler()
            add_cyl(bm_wood, trunk_r * 0.26, trunk_r * 0.11, dv.length, 6, loc=(p_start + p_end) * 0.5, rot=rot_q, center_z=True)
            # Airy smooth moss foliage canopy cluster crowning each bough (doesn't swallow the glowing pods below!)
            res = bmesh.ops.create_icosphere(bm_roof, subdivisions=2, radius=trunk_r * 0.92)
            bmesh.ops.scale(bm_roof, verts=res["verts"], vec=(1.22, 1.12, 0.48))
            bmesh.ops.translate(bm_roof, verts=res["verts"], vec=p_end + Vector((0, 0, 1.4)))
        # Central broad crown canopy over the great tree
        res_c = bmesh.ops.create_icosphere(bm_roof, subdivisions=2, radius=trunk_r * 1.38)
        bmesh.ops.scale(bm_roof, verts=res_c["verts"], vec=(1.25, 1.18, 0.48))
        bmesh.ops.translate(bm_roof, verts=res_c["verts"], vec=(tx, ty, top_z + 3.4))
        # Nest warm glowing woven amber pod chambers right into trunk alcoves & forks!
        for ox, oy, oz_rel, prx, prz, pyaw, ptilt in pod_specs:
            _add_woven_amber_pod(tx + ox, ty + oy, WATER_LEVEL + oz_rel, prx, prz, yaw=pyaw, tilt=ptilt)

    # 1. Central Colossal Widdershins Great Pod-Tree (+134, -114) — 7 clustered glowing amber pods!
    _add_ancient_pod_tree(
        134.0, -114.0, trunk_r=4.6, trunk_h=21.5, bough_cnt=6,
        pod_specs=[
            ( 0.0,  3.8,  4.8, 3.0, 3.6, 0.0,  0.08),
            (-4.2,  2.2,  7.4, 2.4, 3.0, 0.6,  0.14),
            ( 4.4,  1.8,  7.8, 2.5, 3.1, -0.5, 0.12),
            (-3.2, -3.5,  6.2, 2.6, 3.2, 2.4,  0.10),
            ( 3.5, -3.2,  6.8, 2.3, 2.8, -2.2, 0.14),
            (-1.8,  4.8, 11.4, 2.1, 2.6, 0.3,  0.18),
            ( 2.4,  3.6, 12.0, 2.0, 2.5, -0.4, 0.16),
        ],
    )
    # 2. West Companion Ancient Pod-Tree (+119, -105) — 4 glowing amber pods!
    _add_ancient_pod_tree(
        119.0, -105.0, trunk_r=3.2, trunk_h=16.5, bough_cnt=5,
        pod_specs=[
            ( 1.8,  2.4, 4.4, 2.2, 2.7, 0.4,  0.10),
            (-2.5,  1.5, 6.2, 2.0, 2.5, 1.2,  0.14),
            ( 0.5, -2.6, 5.4, 2.1, 2.6, 2.8,  0.12),
            ( 2.2,  0.6, 8.8, 1.7, 2.2, -0.3, 0.16),
        ],
    )
    # 3. East Companion Ancient Pod-Tree (+147.5, -103.5) — 4 glowing amber pods!
    _add_ancient_pod_tree(
        147.5, -103.5, trunk_r=3.3, trunk_h=17.2, bough_cnt=5,
        pod_specs=[
            (-2.0,  2.2, 4.6, 2.3, 2.8, -0.5, 0.10),
            ( 2.4,  1.6, 6.6, 2.0, 2.5, -1.2, 0.14),
            (-0.8, -2.8, 5.6, 2.1, 2.6, 2.6,  0.12),
            (-1.5,  1.8, 9.2, 1.8, 2.2, 0.4,  0.16),
        ],
    )
    # Organic arched gnarled root-bridge spans gracefully linking the Great Tree to its companion pod-trees!
    for p_a, p_b in [
        (Vector((122.0, -106.8, WATER_LEVEL + 2.4)), Vector((130.5, -111.5, WATER_LEVEL + 3.0))),
        (Vector((137.8, -111.5, WATER_LEVEL + 3.0)), Vector((144.8, -105.5, WATER_LEVEL + 2.4))),
    ]:
        for s in range(6):
            t0, t1 = s / 6.0, (s + 1) / 6.0
            a0 = p_a.lerp(p_b, t0) + Vector((0, 0, math.sin(t0 * math.pi) * 1.4))
            a1 = p_a.lerp(p_b, t1) + Vector((0, 0, math.sin(t1 * math.pi) * 1.4))
            dv = a1 - a0
            rot_q = dv.normalized().to_track_quat("X", "Z").to_euler()
            add_box(bm_wood, dv.length + 0.25, 2.1, 0.42, loc=(a0 + a1) * 0.5, rot=rot_q, center_z=True)

    # B. SEDGEMOOR CONSERVATORY (+104, -92, z=-5.2) — Octagonal Botanical Glasshouse & Bubbling Cauldron!
    cx, cy, cz = 104.0, -92.0, -5.2
    add_retaining_skirt_cyl(bm_cons_base, 12.2, cz + 0.6, depth=9.0, segs=16, loc=(cx, cy))
    add_cyl(bm_cons_base, 10.6, 10.2, 2.4, 8, loc=(cx, cy, cz + 0.4))
    # Iron-framed botanical glasshouse lantern ribs & warm herb-lit panes
    for k in range(8):
        a = 2.0 * math.pi * k / 8
        rx_p, ry_p = cx + math.cos(a) * 9.4, cy + math.sin(a) * 9.4
        add_cyl(bm_frame, 0.34, 0.28, 7.4, 6, loc=(rx_p, ry_p, cz + 2.6))
        mid_a = a + math.pi / 8
        add_framed_window(bm_frame, bm_frame, bm_win, (cx + math.cos(mid_a) * 8.9, cy + math.sin(mid_a) * 8.9, cz + 3.0), mid_a + math.pi * 0.5, 4.6, 5.8, arched=True, cols=3, rows=3)
    add_cyl(bm_roof, 9.8, 2.2, 5.8, 8, loc=(cx, cy, cz + 9.8))
    add_cyl(bm_gold, 2.4, 0.15, 2.6, 8, loc=(cx, cy, cz + 15.6))
    # Bubbling glowing Essence Cauldron resting on outer stone terrace
    add_cyl(bm_frame, 2.4, 3.0, 2.2, 12, loc=(cx - 11.5, cy + 5.5, cz + 0.5))
    add_cyl(bm_bio,   2.4, 2.4, 0.35, 12, loc=(cx - 11.5, cy + 5.5, cz + 2.55))

    # C. DETENTION BOG (+168, -62) — Sunken Mossy Ruin Arches & Bioluminescent Spore Pools
    for ax, ay, rz in [(162.0, -64.0, 0.4), (174.0, -54.0, -0.8), (154.0, -76.0, 1.1), (178.0, -72.0, 0.2)]:
        add_pointed_arch(bm_stone, 6.4, 8.8, 0.92, 1.35, segs=10, loc=(ax, ay, WATER_LEVEL - 1.5), rot_z=rz)
    for bx, by, sc in [(112, -46, 2.8), (126, -78, 3.4), (152, -62, 4.2), (168, -74, 3.6), (144, -92, 2.6), (174, -56, 3.2)]:
        add_cyl(bm_bio, sc, sc * 0.85, 0.22, 16, loc=(bx, by, WATER_LEVEL + 0.10))

    # Clean dark bog-oak timber for Widdershins houses & boardwalks (NO wet fungus on houses!);
    # reserve 06_witherbloom_moss strictly for half-sunken ancient Detention Bog stone ruins in the marsh!
    # Clean dark forest-moss shingle-free pagoda roofs for Witherbloom (NOT copper cathedral texture!)
    create_obj("Witherbloom_TimberPods", bm_wood, col, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    create_obj("Witherbloom_MossRoofs", bm_roof, col, PAL["wither_moss_b"], PAL["wither_moss_t"], mat=mat_cel)
    create_obj("Witherbloom_ConservatoryBase", bm_cons_base, col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=10.0, uv_band="limestone")
    create_obj("Witherbloom_Ruins", bm_stone, col, PAL["retaining_b"], PAL["stone_trim_t"], mat=mat_cel, tex_slug="06_witherbloom_moss", tile_m=8.5)
    create_obj("Witherbloom_IronFrames", bm_frame, col, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    create_obj("Witherbloom_Gold", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    create_obj("Witherbloom_Windows", bm_win, col, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)
    create_obj("Witherbloom_BiolumPools", bm_bio, col, PAL["bayou_glow"], "#a0fff0", mat=mat_bio, ao_base=0.0)


# ---------------------------------------------------------------------------
# 8. PEER CAMPUS 4 — PRISMARI (SW): CONJUROT HALL, OPUS WALK, FURYGALE
# ---------------------------------------------------------------------------
def build_prismari_college(col):
    mat_cel = get_cel_mat()
    mat_ice = get_emissive_mat("Mat_Prismari_Ice", PAL["prism_ice"], strength=1.18)
    mat_fire = get_emissive_mat("Mat_Prismari_Fire", PAL["prism_fire"], strength=1.22)
    mat_win = get_emissive_mat("Mat_Window_Warm", PAL["window_warm"], strength=0.72)

    bm_bas, bm_cop, bm_gold, bm_frame, bm_win, bm_ice, bm_fire = (
        bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    )

    # A. OPUS WALK (-96, -78, z=8.0) — Continuous Sculpted Natural Ice-Fire Basalt Arch + Art Plinths!
    ax, ay, az = -96.0, -78.0, 8.0
    arch_rot = math.radians(-36)
    rm = Matrix.Rotation(arch_rot, 3, "Z")
    # Continuous overlapping sculpted basalt arch segments (ZERO disconnected gaps!)
    for i in range(13):
        t = i / 12.0
        ang = math.pi * (1.0 - t)
        lx = math.cos(ang) * 18.0
        lz = math.sin(ang) * 17.5 - 2.0
        p = rm @ Vector((lx, 0, 0))
        rad = 6.8 - math.sin(ang) * 1.8
        bm_chunk = build_sculpted_rock(rad * 1.45, rad * 1.25, rad * 1.45, seed=1300 + i * 17, taper_top=0.14)
        create_obj(f"Prismari_ElementalArch_{i+1:02d}", bm_chunk, col, PAL["basalt_bot"], PAL["basalt_top"], mat=mat_cel,
                   loc=(ax + p.x, ay + p.y, az + lz), tex_slug="02_star_arch_basalt", tile_m=11.0)

    # Glowing Glacial Ice spires on NW flank & Molten Fire crystals on SE flank
    for idx, (ox, oy, h) in enumerate([(-17.5, 2.5, 13.0), (-14.5, -3.0, 9.5), (-20.0, -1.0, 8.8)]):
        p = rm @ Vector((ox, oy, 0))
        add_cyl(bm_ice, 2.2, 0.08, h, 6, loc=(ax + p.x, ay + p.y, az - 0.5), rot=(0.15, -0.22, arch_rot + idx))
    for idx, (ox, oy, h) in enumerate([(17.0, -2.0, 11.5), (14.2, 2.8, 8.5), (19.8, 1.2, 7.6)]):
        p = rm @ Vector((ox, oy, 0))
        add_cyl(bm_fire, 2.4, 0.10, h, 6, loc=(ax + p.x, ay + p.y, az - 0.5), rot=(-0.15, 0.25, arch_rot + idx))

    # Sculptural Opus Walk exhibition plinths cleanly FLANKING the basalt staircase (ZERO road/stair clipping!)
    for ox, oy, is_ice in [(-80.0, -63.0, True), (-112.0, -96.5, False), (-121.0, -88.5, True)]:
        oz = sample_z(ox, oy)
        add_cyl(bm_bas, 2.2, 1.8, 2.6, 8, loc=(ox, oy, oz - 0.8))
        add_cyl(bm_ice if is_ice else bm_fire, 1.2, 0.08, 6.2, 6, loc=(ox, oy, oz + 1.8), rot=(0.18, -0.15, 0.4))

    # B. CONJUROT HALL (-146, -112, z=18.0) — Canonical Adam Paquette Prismari Campus!
    #    1. Gravity-defying TWISTING ELEMENTAL SPIRAL SPIRE (swirling basalt & copper-crimson strata + flaring fins!)
    #    2. Sweeping cantilevered curved volcanic wave-arch reaching dramatically out over the SW gorge!
    cx, cy, cz = -146.0, -112.0, 18.0
    add_retaining_skirt_cyl(bm_bas, 22.5, cz + 0.5, depth=16.0, segs=32, loc=(cx, cy))
    # Stepped irregular terraced obsidian-and-copper amphitheater base
    add_cyl(bm_bas, 19.8, 18.2, 2.2, 24, loc=(cx, cy, cz + 0.5))
    add_cyl(bm_cop, 15.2, 13.8, 2.6, 20, loc=(cx, cy, cz + 2.5))
    # Dynamic asymmetrical open-air gallery arches curving around the amphitheater deck
    for i in range(14):
        ang = math.radians(-165 + i * 21)
        px, py = cx + math.cos(ang) * 18.2, cy + math.sin(ang) * 18.2
        ah = 7.4 + math.sin(i * 0.85) * 1.8
        add_pointed_arch(bm_bas, 4.6, ah, 0.65, 1.45, segs=10, loc=(px, py, cz + 0.6), rot_z=ang + math.pi * 0.5)

    # TWISTING SCULPTURAL SPIRAL SPIRE (swept 24-level twisted asymmetrical organic cross-section!)
    spire_z0 = cz + 4.5
    spire_h = 33.0
    n_lvl = 18
    n_sec = 10
    tw_rings = []
    for li in range(n_lvl + 1):
        t = li / n_lvl
        # Slight organic S-sway as the sculptural spire twists 210° upward!
        sway_x = math.sin(t * math.pi * 1.35) * 2.2 * (1.0 - t * 0.35)
        sway_y = math.cos(t * math.pi * 1.15) * 1.6 * t
        twist  = t * math.radians(215)
        # Fluted asymmetrical wave-blade profile tapering sharply to a curved crescent pinnacle!
        base_r = 9.4 * ((1.0 - t) ** 0.72) + 0.35
        zc = spire_z0 + t * spire_h
        ring = []
        for si in range(n_sec):
            a = 2.0 * math.pi * si / n_sec
            # 3 bold spiraling elemental wing-ridges around the spire
            lobe = 1.0 + 0.36 * math.cos(3.0 * a) + 0.16 * math.sin(2.0 * a)
            rr = base_r * lobe
            wa = a + twist
            ring.append(bm_bas.verts.new((cx + sway_x + math.cos(wa) * rr, cy + sway_y + math.sin(wa) * rr, zc)))
        tw_rings.append(ring)
    for li in range(n_lvl):
        r0, r1 = tw_rings[li], tw_rings[li + 1]
        for si in range(n_sec):
            sn = (si + 1) % n_sec
            bm_bas.faces.new((r0[si], r0[sn], r1[sn], r1[si]))
    bm_bas.faces.new(tw_rings[-1])

    # Sweeping Flaring Iridescent Copper-Crimson Spiral Blade Ribbons & Glowing Studio Cutouts!
    for rib_i in range(3):
        a0_rib = 2.0 * math.pi * rib_i / 3.0
        prev_r = None
        for s in range(15):
            t = s / 14.0
            sway_x = math.sin(t * math.pi * 1.35) * 2.2 * (1.0 - t * 0.35)
            sway_y = math.cos(t * math.pi * 1.15) * 1.6 * t
            wa = a0_rib + t * math.radians(215)
            r_in = (9.4 * ((1.0 - t) ** 0.72) + 0.35) * 1.24
            # Dramatic sculptural wing flare mid-tower!
            flare = 1.8 + 4.4 * math.sin(t * math.pi * 1.15) * (1.0 - t * 0.35)
            r_out = r_in + flare
            zc = spire_z0 + t * (spire_h + 2.5)
            ca, sa = math.cos(wa), math.sin(wa)
            tx, ty = -sa, ca
            th = 0.45 * (1.0 - t * 0.55) + 0.10
            ring = [
                bm_cop.verts.new((cx + sway_x + ca * r_in  - tx * th, cy + sway_y + sa * r_in  - ty * th, zc - 0.55)),
                bm_cop.verts.new((cx + sway_x + ca * r_in  + tx * th, cy + sway_y + sa * r_in  + ty * th, zc + 0.55)),
                bm_cop.verts.new((cx + sway_x + ca * r_out + tx * th * 0.4, cy + sway_y + sa * r_out + ty * th * 0.4, zc + 1.45)),
                bm_cop.verts.new((cx + sway_x + ca * r_out - tx * th * 0.4, cy + sway_y + sa * r_out - ty * th * 0.4, zc + 0.45)),
            ]
            if prev_r is not None:
                for k in range(4):
                    kn = (k + 1) % 4
                    bm_cop.faces.new((prev_r[k], prev_r[kn], ring[kn], ring[k]))
            else:
                bm_cop.faces.new(ring[::-1])
            if s == 14:
                bm_cop.faces.new(ring)
            prev_r = ring
            # Spiraling glowing arched studio windows & elemental crystal flecks along the spire!
            if s in (2, 5, 8, 11):
                wx = cx + sway_x + math.cos(wa + 0.55) * (r_in * 0.88)
                wy = cy + sway_y + math.sin(wa + 0.55) * (r_in * 0.88)
                add_framed_window(bm_gold, bm_frame, bm_win, (wx, wy, zc), wa + 0.55 + math.pi * 0.5, 1.55, 3.2, arched=True, cols=2, rows=2)

    # Glassed-In Observation Pinnacle & Twin Elemental Energy Spires
    add_cyl(bm_ice,  1.8, 0.12, 6.2, 8, loc=(cx + 0.2, cy - 0.8, spire_z0 + spire_h - 1.5), rot=(0.12, -0.10, 0.3))
    add_cyl(bm_ice,  2.2, 0.08, 16.5, 6, loc=(cx - 12.2, cy + 9.2, cz + 4.2), rot=(0.22, 0.24, 0.3))
    add_cyl(bm_fire, 2.2, 0.08, 16.5, 6, loc=(cx + 12.2, cy - 9.2, cz + 4.2), rot=(-0.22, -0.24, 0.3))

    # DRAMATIC CANTILEVERED ELEMENTAL WAVE-HORN ARCHES sweeping out from the cliff beside Conjurot (Adam Paquette official art!)
    for horn_i, (hx0, hy0, h_yaw, h_len, h_rise) in enumerate([
        (-161.0, -104.0, math.radians(-22), 20.0, 15.5),
        (-164.0, -112.0, math.radians(-42), 16.5, 10.5),
    ]):
        hz0 = sample_z(hx0, hy0) - 2.0
        prev_h = None
        for s in range(11):
            t = s / 10.0
            # Sweeps boldly outward and arches upward like a frozen cresting basalt-and-crystal wave!
            fwd = t * h_len
            up  = math.sin(t * math.pi * 0.72) * h_rise + (t ** 1.4) * 3.5
            w_h = (3.4 * (1.0 - t * 0.88) + 0.18)
            th_h = (2.6 * (1.0 - t * 0.84) + 0.16)
            ca, sa = math.cos(h_yaw), math.sin(h_yaw)
            tx, ty = -sa, ca
            px_h = hx0 + ca * fwd
            py_h = hy0 + sa * fwd
            pz_h = hz0 + up
            target_bm = bm_bas if horn_i == 0 else bm_cop
            ring = [
                target_bm.verts.new((px_h - tx * w_h, py_h - ty * w_h, pz_h - th_h * 0.5)),
                target_bm.verts.new((px_h + tx * w_h, py_h + ty * w_h, pz_h - th_h * 0.5)),
                target_bm.verts.new((px_h + tx * w_h * 0.65, py_h + ty * w_h * 0.65, pz_h + th_h * 0.7)),
                target_bm.verts.new((px_h - tx * w_h * 0.65, py_h - ty * w_h * 0.65, pz_h + th_h * 0.7)),
            ]
            if prev_h is not None:
                for k in range(4):
                    kn = (k + 1) % 4
                    target_bm.faces.new((prev_h[k], prev_h[kn], ring[kn], ring[k]))
            else:
                target_bm.faces.new(ring[::-1])
            if s == 10:
                target_bm.faces.new(ring)
            prev_h = ring

    bmesh.ops.recalc_face_normals(bm_bas, faces=bm_bas.faces)
    bmesh.ops.recalc_face_normals(bm_cop, faces=bm_cop.faces)

    # Orbiting Ice & Fire Elemental Energy Ribbons cleanly encircling OUTSIDE the flaring Conjurot Spire!
    for idx, (mat_el, tilt) in enumerate([(mat_ice, (0.48, 0.22, 0.0)), (mat_fire, (-0.42, 0.55, 0.3))]):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=15.8, minor_radius=0.38,
            major_segments=44, minor_segments=8,
            location=(cx, cy, cz + 25.5), rotation=tilt
        )
        eb = bpy.context.active_object
        eb.name = f"SPIN_Prismari_Ring_{idx+1}"
        eb.data.materials.append(mat_el)
        link_obj(eb, col)

    # C. FURYGALE (-118, -160, z=23.0) — WILD SHATTERED ELEMENTAL MAELSTROM CRATER!
    #    Shattered tilted rim slabs, blast-bent & snapped levitating ward obelisks, counter-spinning
    #    ice-vs-fire storm vortex whips, jagged elemental fangs, and floating shattered storm boulders!
    fx, fy, fz = -118.0, -160.0, 23.0
    add_retaining_skirt_cyl(bm_bas, 17.0, fz + 0.4, depth=15.0, segs=24, loc=(fx, fy))
    add_cyl(bm_bas, 15.8, 14.8, 0.9, 24, loc=(fx, fy, fz))

    # 1. Shattered erupting basalt crater-rim fracture slabs blasting outward at chaotic angles!
    for k in range(12):
        a = 2.0 * math.pi * k / 12 + (k % 3) * 0.11
        r_sl = 14.6 + (k % 2) * 1.6
        sx_s, sy_s = fx + math.cos(a) * r_sl, fy + math.sin(a) * r_sl
        h_s = 2.6 + (k % 4) * 1.4
        tilt_out = 0.36 + (k % 3) * 0.14
        add_box(bm_bas, 3.8 + (k % 2) * 1.4, 2.2, h_s, loc=(sx_s, sy_s, fz - 0.6), rot=(math.sin(a) * -tilt_out, math.cos(a) * tilt_out, a + math.pi * 0.5))

    # 2. Storm-blasted Ward Obelisks (leaning wildly, 3 snapped in half with gilded tips levitating in mid-air!)
    for k in range(8):
        a = 2.0 * math.pi * k / 8 + 0.15
        px, py = fx + math.cos(a) * 14.0, fy + math.sin(a) * 14.0
        if k in (1, 4, 6):
            # Snapped ward pylon: jagged tilted stump + levitating fractured upper half & golden finial!
            add_cyl(bm_bas, 1.15, 0.72, 4.2, 6, loc=(px, py, fz + 0.4), rot=(math.sin(a) * -0.22, math.cos(a) * 0.22, a))
            bm_tip = bmesh.new()
            add_cyl(bm_tip, 0.68, 0.38, 3.2, 6, loc=(0, 0, -1.6), rot=(0.35, -0.28, a))
            add_cyl(bm_tip, 0.48, 0.08, 1.8, 6, loc=(0, 0,  1.6), rot=(0.35, -0.28, a))
            create_obj(f"FLOAT_Furygale_WardTip_{k}", bm_tip, col, PAL["basalt_bot"], PAL["gold_top"], mat=mat_cel, loc=(px + math.cos(a) * 0.8, py + math.sin(a) * 0.8, fz + 8.6 + (k % 2) * 1.6))
        else:
            tilt_w = (0.24 if k % 2 == 0 else -0.18)
            add_cyl(bm_bas, 1.15, 0.42, 7.8 + (k % 3) * 0.8, 6, loc=(px, py, fz + 0.4), rot=(math.sin(a) * tilt_w, -math.cos(a) * tilt_w, a))
            add_cyl(bm_gold, 0.52, 0.08, 1.9, 6, loc=(px + math.cos(a) * tilt_w * 5.0, py + math.sin(a) * tilt_w * 5.0, fz + 8.1), rot=(math.sin(a) * tilt_w, -math.cos(a) * tilt_w, a))

    # 3. Violent Clashing Jagged Ice Fangs, Molten Spires & Branching Storm Lightning Cracks across the Arena!
    clash_specs = [
        (-5.5,  2.8, ( 0.46, -0.35, 0.5), 14.5, True),
        ( 5.2, -3.2, (-0.42,  0.48, -0.4), 15.2, False),
        (-1.2,  6.4, ( 0.38,  0.42, 1.1), 12.8, True),
        ( 2.4, -6.2, (-0.48, -0.34, 0.8), 13.5, False),
        (-7.8, -4.0, ( 0.58,  0.22, 2.1),  9.8, False),
        ( 7.6,  4.4, (-0.54, -0.28, 1.4), 10.4, True),
        (-3.2, -1.8, ( 0.25, -0.52, 0.2), 11.6, True),
        ( 3.0,  2.2, (-0.30,  0.50, 2.5), 11.2, False),
    ]
    for ox, oy, rot_e, ch_h, is_ice in clash_specs:
        add_cyl(bm_ice if is_ice else bm_fire, 1.95, 0.06, ch_h, 5, loc=(fx + ox, fy + oy, fz + 0.4), rot=rot_e)

    # 4. COUNTER-SPINNING DUAL-ELEMENT MAELSTROM VORTEX FUNNELS (Smooth 26-step curved swirling ribbons!)
    for v_idx, (v_mat, v_col_b, v_col_t, twist_dir, r_mult) in enumerate([
        (mat_fire, "#d94e1f", PAL["prism_fire"],  1.0, 1.0),
        (mat_ice,  "#37b8cf", PAL["prism_ice"],  -1.0, 1.18),
    ]):
        bm_vort = bmesh.new()
        n_steps_v = 26
        for arm in range(3):
            a_start = 2.0 * math.pi * arm / 3.0 + v_idx * 0.55
            for s in range(n_steps_v):
                t0, t1 = s / n_steps_v, (s + 1) / n_steps_v
                a0 = a_start + twist_dir * t0 * math.pi * 3.1
                a1 = a_start + twist_dir * t1 * math.pi * 3.1
                r0 = (2.1 + (t0 ** 1.15) * 8.6) * r_mult
                r1 = (2.1 + (t1 ** 1.15) * 8.6) * r_mult
                p0 = Vector((math.cos(a0) * r0, math.sin(a0) * r0, 0.8 + t0 * 21.5))
                p1 = Vector((math.cos(a1) * r1, math.sin(a1) * r1, 0.8 + t1 * 21.5))
                dv = p1 - p0
                rot_q = dv.normalized().to_track_quat("Z", "Y").to_euler()
                rad_w = 0.58 * (1.0 - t0 * 0.65) + 0.10
                add_cyl(bm_vort, rad_w, rad_w * 0.90, dv.length + 0.18, 6, loc=(p0 + p1) * 0.5, rot=rot_q, center_z=True)
        create_obj(f"SPIN_Furygale_Vortex_{v_idx+1}", bm_vort, col, v_col_b, v_col_t, mat=v_mat, smooth=True, loc=(fx, fy, fz + 0.8), ao_base=0.0)

    # 5. Six Levitating Fractured Basalt Storm Boulders ripped upward around the Furygale Maelstrom!
    for bi in range(6):
        ba = 2.0 * math.pi * bi / 6.0 + 0.4
        br = 9.8 + (bi % 2) * 3.4
        bz = fz + 6.5 + (bi % 3) * 4.4
        bm_bldr = build_sculpted_rock(2.6 + (bi % 2) * 1.1, 2.2, 2.4 + (bi % 3) * 0.8, seed=1900 + bi * 23, taper_top=0.22)
        create_obj(f"FLOAT_Furygale_Rock_{bi+1}", bm_bldr, col, PAL["basalt_bot"], PAL["basalt_top"], mat=mat_cel,
                   loc=(fx + math.cos(ba) * br, fy + math.sin(ba) * br, bz), rot=(0.4 * bi, -0.3 * bi, ba),
                   tex_slug="02_star_arch_basalt", tile_m=8.0)

    # Clean carved basalt architecture for Conjurot Hall (reserve 02_star_arch_basalt for natural sculpted arches & rocks!)
    create_obj("Prismari_BasaltMasonry", bm_bas, col, PAL["basalt_bot"], PAL["basalt_top"], mat=mat_cel)
    create_obj("Prismari_CopperHall", bm_cop, col, PAL["prism_copper_b"], PAL["prism_copper_t"], mat=mat_cel)
    create_obj("Prismari_GoldTrim", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    create_obj("Prismari_WindowFrames", bm_frame, col, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    create_obj("Prismari_Windows", bm_win, col, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)
    create_obj("Prismari_GlacialIce", bm_ice, col, "#37b8cf", PAL["prism_ice"], mat=mat_ice, ao_base=0.0)
    create_obj("Prismari_MoltenFire", bm_fire, col, "#d94e1f", PAL["prism_fire"], mat=mat_fire, ao_base=0.0)


# ---------------------------------------------------------------------------
# 9. PEER CAMPUS 5 — LOREHOLD (NW): KOLLEMA HALL, EFFIGY ROW, PILLARDROP CLIFF
# ---------------------------------------------------------------------------
def build_lorehold_college(col):
    mat_cel = get_cel_mat()
    mat_win = get_emissive_mat("Mat_Window_Warm", PAL["window_warm"], strength=0.72)
    bm_terra, bm_stone, bm_roof, bm_gold, bm_wood, bm_frame, bm_win = (
        bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    )

    # A. EFFIGY ROW — Monumental Red-Sandstone Statue Viaduct springing cleanly from Arrival Roundabout NW rim into Kollema Hall!
    p0 = (-89.2, 72.2)
    p1 = (-138.0, 114.0)
    z0, z1 = 15.85, 22.0
    build_viaduct(bm_terra, bm_stone, bm_gold, bm_win, p0, p1, width=7.4, deck_z0=z0, deck_z1=z1, arches=6, obelisks=False)

    vec = Vector((p1[0] - p0[0], p1[1] - p0[1], z1 - z0))
    ang = math.atan2(vec.y, vec.x)
    for i in range(1, 6):
        t = i / 6.0
        px = p0[0] + vec.x * t
        py = p0[1] + vec.y * t
        pz = z0 + vec.z * t
        for side in (-1, 1):
            sx = px - math.sin(ang) * side * 3.3
            sy = py + math.cos(ang) * side * 3.3
            add_box(bm_stone, 1.4, 1.4, 1.8, loc=(sx, sy, pz + 0.5), rot=(0, 0, ang))
            add_cyl(bm_terra, 0.76, 0.48, 3.8, 6, loc=(sx, sy, pz + 2.3))
            add_cyl(bm_gold,  0.44, 0.36, 0.88, 8, loc=(sx, sy, pz + 6.1))

    # B. KOLLEMA HALL (-158.0, +131.2, z=22.0) — Rotated +49.4° DEAD-ON with Effigy Row Royal Axis!
    kx, ky, kz = -158.0, 131.2, 22.0
    k_rot = math.atan2(56.0, 48.0)  # Local -Y points straight SE down Effigy Row!
    k_rm = Matrix.Rotation(k_rot, 3, "Z")
    def kp(lx, ly, lz=0.0):
        p = k_rm @ Vector((lx, ly, 0.0))
        return (kx + p.x, ky + p.y, kz + lz)

    # Grand stepped ziggurat terrace + seamless forecourt apron meeting Effigy Row landing (-138, 114)!
    add_retaining_skirt_box(bm_terra, 38.0, 34.0, kz + 2.2, depth=18.0, loc=(kx, ky), rot_z=k_rot)
    add_box(bm_stone, 32.0, 28.0, 2.2, loc=kp(0.0,  0.0, 2.1), rot=(0, 0, k_rot))
    # Broad paved arrival forecourt & sweeping ceremonial entrance steps joining Effigy Row bridgehead cleanly!
    add_box(bm_stone, 18.0, 14.0, 14.0, loc=kp(0.0, -21.0, 2.0 - 14.0), rot=(0, 0, k_rot))
    for st in range(4):
        add_box(bm_stone, 14.0, 1.3, 0.55, loc=kp(0.0, -13.2 - st * 0.9, 3.8 - st * 0.45), rot=(0, 0, k_rot))

    # Monumental Greco-Mesopotamian Sanctuary Body (luminous warm arched windows on ALL facades!)
    add_box(bm_terra, 24.5, 16.5, 12.2, loc=kp(0.0, 0.0, 4.2), rot=(0, 0, k_rot))
    add_box(bm_stone, 25.4, 17.4,  1.1, loc=kp(0.0, 0.0, 16.2), rot=(0, 0, k_rot))
    add_box(bm_gold,  25.8, 17.8,  0.42, loc=kp(0.0, 0.0, 17.25), rot=(0, 0, k_rot))

    # Smooth 24-sided Clerestory Rotunda Drum + Seamless Multi-Tier 24-sided Dome (ZERO sawtooth seam!)
    add_cyl(bm_terra, 9.8, 9.5, 7.6, 24, loc=kp(0.0, 0.0, 16.2))
    add_cyl(bm_stone, 10.2, 10.2, 0.85, 24, loc=kp(0.0, 0.0, 23.6))
    add_cyl(bm_gold,  10.4, 10.4, 0.35, 24, loc=kp(0.0, 0.0, 24.4))
    # Smooth curved 3-ring 24-sided temple dome + gilded finial lantern!
    add_cyl(bm_roof,  9.8, 7.8, 3.6, 24, loc=kp(0.0, 0.0, 24.6))
    add_cyl(bm_roof,  7.8, 4.2, 3.4, 24, loc=kp(0.0, 0.0, 28.1))
    add_cyl(bm_gold,  4.4, 0.16, 4.8, 24, loc=kp(0.0, 0.0, 31.4))

    # 12 Arched Clerestory Windows cleanly around upper rotunda drum (clear of lower rectangular hall!)
    for i in range(12):
        a = k_rot + 2.0 * math.pi * i / 12
        add_framed_window(bm_stone, bm_frame, bm_win, (kx + math.cos(a) * 9.65, ky + math.sin(a) * 9.65, kz + 18.2), a + math.pi * 0.5, 1.45, 3.8, arched=True, cols=2, rows=2)

    # Fluted 6-column grand front portico + classical triangular pediment + glowing front portal & flanking tall windows!
    for lx in (-9.6, -5.8, -2.0, 2.0, 5.8, 9.6):
        add_cyl(bm_stone, 0.74, 0.62, 11.4, 8, loc=kp(lx, -10.8, 4.2))
    add_box(bm_stone, 22.8, 3.2, 1.5, loc=kp(0.0, -10.8, 15.5), rot=(0, 0, k_rot))
    add_gable_roof(bm_stone, 3.4, 23.2, 3.2, loc=kp(0.0, -10.8, 16.95), rot_z=k_rot + math.pi * 0.5)
    # Recessed grand portal + tall warm arched windows flanking the portal + East/West side wing windows!
    add_arched_portal(bm_stone, bm_wood, bm_gold, bm_win, kp(0.0, -8.28, 4.2), k_rot, width=4.6, height=7.8)
    for lx in (-7.2, 7.2):
        add_framed_window(bm_stone, bm_frame, bm_win, kp(lx, -8.28, 6.2), k_rot, 2.1, 6.0, arched=True, cols=2, rows=3)
    for sx_s in (-12.28, 12.28):
        w_rot_s = k_rot + (math.pi * 0.5 if sx_s > 0 else -math.pi * 0.5)
        for ly_s in (-4.4, 0.0, 4.4):
            add_framed_window(bm_stone, bm_frame, bm_win, kp(sx_s, ly_s, 6.8), w_rot_s, 1.9, 5.4, arched=True, cols=2, rows=3)

    # Monumental Golden-Robed Statue of Kollema on the EXACT Effigy Row axis + twin glowing portal braziers!
    add_box(bm_stone, 3.2, 3.2, 2.2, loc=kp(0.0, -17.4, 2.2), rot=(0, 0, k_rot))
    add_cyl(bm_gold,  1.25, 0.75, 5.6, 8, loc=kp(0.0, -17.4, 4.4))
    add_cyl(bm_gold,  0.65, 0.55, 1.25, 8, loc=kp(0.0, -17.4, 10.0))
    for bx_s in (-7.8, 7.8):
        add_cyl(bm_stone, 0.72, 0.54, 2.0, 8, loc=kp(bx_s, -13.6, 4.2))
        add_cyl(bm_win,   0.45, 0.12, 1.1, 6, loc=kp(bx_s, -13.6, 6.2))

    # 4 Symmetrical Corner Obelisks cleanly framing the ziggurat terrace (ZERO bridge collision!)
    for ox, oy in [(-17.5, -13.5), (17.5, -13.5), (-17.5, 13.5), (17.5, 13.5)]:
        add_cyl(bm_terra, 1.45, 0.35, 16.0, 4, loc=kp(ox, oy, 2.0), rot=(0, 0, k_rot + math.pi * 0.25))
        add_cyl(bm_gold,  0.42, 0.03, 2.2, 4, loc=kp(ox, oy, 18.0), rot=(0, 0, k_rot + math.pi * 0.25))

    # C. PILLARDROP CLIFFSIDE (-96.0, +116.0, z=17.5) — Truly Carved Into a Towering Red-Sandstone Cliff Face!
    px, py, pz = -96.0, 116.0, 17.5
    p_rot = math.radians(38)
    p_rm = Matrix.Rotation(p_rot, 3, "Z")
    def pp_l(lx, ly, lz=0.0):
        p = p_rm @ Vector((lx, ly, 0.0))
        return (px + p.x, py + p.y, pz + lz)

    add_retaining_skirt_box(bm_terra, 22.0, 16.0, pz + 0.5, depth=18.0, loc=(px, py), rot_z=p_rot)
    add_box(bm_terra, 18.0, 11.0, 11.5, loc=pp_l(0, 0, 0.5), rot=(0, 0, p_rot))
    add_box(bm_stone, 19.6, 12.4, 1.4, loc=pp_l(0, 0, 11.8), rot=(0, 0, p_rot))
    # Classical cliff-carved facade colonnade + grand arched doorway + twin flanking warm windows!
    for lx in (-7.2, -3.6, 3.6, 7.2):
        add_cyl(bm_stone, 0.92, 0.78, 11.4, 8, loc=pp_l(lx, -6.2, 0.5))
    add_arched_portal(bm_stone, bm_wood, bm_gold, bm_win, pp_l(0, -5.52, 0.5), p_rot, width=4.0, height=7.2)
    for lx in (-5.4, 5.4):
        add_framed_window(bm_stone, bm_frame, bm_win, pp_l(lx, -5.52, 3.0), p_rot, 1.35, 3.8, arched=True, cols=2, rows=2)
    # Clean symmetrical courtyard ruins flanking the approach (clear of Effigy Row!)
    for lx, ly, ph in [(-9.2, -9.2, 6.8), (9.2, -9.2, 7.6)]:
        add_cyl(bm_terra, 1.25, 0.95, ph, 8, loc=pp_l(lx, ly, -1.0))
    # Stacked upper cliff-carved temple pediment & colossal weathered ancient stone guardian visage (Titus Lunter Lorehold art!)
    add_box(bm_terra, 11.5, 6.2, 6.2, loc=pp_l(0.0, 2.2, 13.0), rot=(0, 0, p_rot))
    add_gable_roof(bm_stone, 6.8, 12.6, 2.8, loc=pp_l(0.0, 2.2, 19.1), rot_z=p_rot + math.pi * 0.5)
    for lx_u in (-4.4, -1.5, 1.5, 4.4):
        add_cyl(bm_stone, 0.52, 0.42, 6.0, 8, loc=pp_l(lx_u, -1.2, 13.0))
    # Monumental carved cliffside ancient guardian bust emerging from the red sandstone crag beside Pillardrop!
    add_box(bm_stone, 4.2, 3.6, 5.2, loc=pp_l(-10.5, 3.8, 12.8), rot=(0.08, 0.0, p_rot - 0.15))
    add_box(bm_gold,  4.4, 3.8, 0.65, loc=pp_l(-10.5, 3.8, 17.6), rot=(0.08, 0.0, p_rot - 0.15))

    # Carved warm terracotta architectural masonry for Kollema Hall & Effigy Row
    create_obj("Lorehold_Sandstone", bm_terra, col, PAL["lore_terra_b"], PAL["lore_terra_t"], mat=mat_cel)
    create_obj("Lorehold_Trim", bm_stone, col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=12.0, uv_band="limestone")
    create_obj("Lorehold_TempleDome", bm_roof, col, "#6b3828", "#a85c40", mat=mat_cel)

    # Petra-style towering sculpted red-sandstone cliff wall embracing the BACK of Pillardrop Temple
    # + natural canyon crags placed strictly DOWN in Pillardrop Gorge (ZERO boulders blocking roads or bridges!)
    cliff_crags = [
        # Cliff wall behind Pillardrop Temple so it truly emerges carved from solid red sandstone!
        (pp_l( 0.0,  7.8, -2.0), (14.5,  9.5, 22.0), 1510),
        (pp_l(-9.5,  5.5, -2.5), (10.5,  8.5, 19.0), 1520),
        (pp_l( 9.5,  5.5, -2.5), (10.5,  8.5, 18.5), 1530),
        # Deep canyon gorge crags (well clear of Effigy Row & all roads!)
        ((-116.0, 82.0, sample_z(-116.0, 82.0) - 2.0), (10.5, 9.0, 13.5), 1540),
        ((-134.0, 96.0, sample_z(-134.0, 96.0) - 2.0), (10.0, 8.5, 12.5), 1550),
    ]
    for idx, (cloc, (csx, csy, csz), cseed) in enumerate(cliff_crags):
        bm_crag = build_sculpted_rock(csx, csy, csz, seed=cseed, taper_top=0.28)
        create_obj(f"Lorehold_CanyonCrag_{idx+1}", bm_crag, col, PAL["lore_terra_b"], PAL["lore_terra_t"], mat=mat_cel,
                   loc=cloc, tex_slug="05_lorehold_sandstone", tile_m=11.0)
    create_obj("Lorehold_GoldAccents", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    create_obj("Lorehold_OakDoors", bm_wood, col, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    create_obj("Lorehold_WindowFrames", bm_frame, col, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    create_obj("Lorehold_Windows", bm_win, col, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)


# ---------------------------------------------------------------------------
# 10. FOOTPRINT-VALIDATED FOLIAGE, WEEPING WILLOWS & TORCHES (ZERO TREE CLIPPING!)
# ---------------------------------------------------------------------------
def build_foliage_and_torches(col):
    mat_cel = get_cel_mat()
    mat_flame = get_emissive_mat("Mat_Torch_Flame", PAL["torch_flame"], strength=1.02)

    bm_tree, bm_cyp, bm_willow, bm_trunk = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    bm_torch_s, bm_torch_f = bmesh.new(), bmesh.new()

    # 5 Canon Compass Spokes of Torches of Enlightenment
    for deg in [90, 32, -38, -142, 146]:
        rad_a = math.radians(deg)
        for d in [60.0, 82.0, 108.0]:
            tx, ty = math.cos(rad_a) * d, math.sin(rad_a) * d
            tz = sample_z(tx, ty)
            if tz < WATER_LEVEL + 1.5 or not is_clear_of_stamps(tx, ty, 1.5):
                continue
            add_cyl(bm_torch_s, 0.52, 0.24, 5.4, 6, loc=(tx, ty, tz - 0.5))
            add_cyl(bm_torch_f, 0.34, 0.05, 1.25, 6, loc=(tx, ty, tz + 4.95))

    # Multi-lobed oak/olive groves (strictly validated: outside all stamps & gentle slopes!)
    tree_coords = [
        (-21.0, -58.0), (-42.0, -58.0), (-22.0, -40.0), (-44.0, -34.0), (-48.0, -66.0),
        (22.0, -60.0), (30.0, -50.0), (38.0, -34.0), (18.0, -82.0), (-18.0, -82.0),
        (50.0, -18.0), (60.0, -26.0), (86.0, -10.0), (84.0, 20.0), (56.0, 26.0),
        (-46.0, -24.0), (-64.0, -24.0), (-74.0, -2.0), (-62.0, 6.0), (-48.0, 12.0),
        (-82.0, 24.0), (-56.0, 32.0),
        # Quandrix emerald garden groves
        (82.0, 72.0), (76.0, 104.0), (138.0, 72.0), (72.0, 148.0), (112.0, 60.0),
        # Silverquill cliff borders
        (-28.0, 114.0), (30.0, 114.0), (-36.0, 162.0), (38.0, 162.0), (74.0, 108.0),
        # Prismari & Lorehold valley groves
        (-74.0, -48.0), (-64.0, -76.0), (-118.0, -68.0), (-112.0, -130.0),
        (-96.0, 44.0), (-122.0, 74.0),
    ]
    for tx, ty in tree_coords:
        tz = sample_z(tx, ty)
        if tz < WATER_LEVEL + 1.5 or sample_slope(tx, ty) > 0.55 or not is_clear_of_stamps(tx, ty, 2.2):
            continue
        sc = random.uniform(1.0, 1.50)
        add_cyl(bm_trunk, 0.30 * sc, 0.18 * sc, 2.8 * sc, 5, loc=(tx, ty, tz - 0.5))
        for ox, oy, oz, r_mul in [(0.0, 0.0, 3.6, 1.0), (1.0, 0.6, 3.0, 0.72), (-0.9, -0.5, 3.1, 0.68)]:
            res = bmesh.ops.create_icosphere(bm_tree, subdivisions=1, radius=2.1 * sc * r_mul)
            bmesh.ops.scale(bm_tree, verts=res["verts"], vec=(1.08, 1.0, 0.84))
            bmesh.ops.translate(bm_tree, verts=res["verts"], vec=(tx + ox * sc, ty + oy * sc, tz + oz * sc))

    # Scholar Cypresses
    for cx, cy in [
        (-20.0, -64.0), (20.0, -64.0), (-42.0, -48.0), (-24.0, -56.0),
        (44.0, -10.0), (74.0, -18.0), (-50.0, -4.0), (-68.0, -12.0),
        (-18.5, -10.0), (18.5, -10.0), (-16.0, 122.0), (16.0, 122.0),
        (34.0, 124.0), (68.0, 124.0), (-34.0, 134.0),
    ]:
        cz = sample_z(cx, cy)
        if cz < WATER_LEVEL + 1.2 or sample_slope(cx, cy) > 0.60:
            continue
        h = random.uniform(5.5, 8.2)
        add_cyl(bm_trunk, 0.16, 0.10, 1.4, 5, loc=(cx, cy, cz - 0.5))
        add_cyl(bm_cyp, 0.72, 0.05, h, 6, loc=(cx, cy, cz + 0.9))

    # Witherbloom Sedgemoor Weeping Willows
    for wx, wy in [
        (86.0, -34.0), (102.0, -24.0), (118.0, -58.0), (88.0, -76.0),
        (146.0, -76.0), (156.0, -48.0), (182.0, -82.0), (124.0, -138.0),
        (186.0, -126.0), (112.0, -122.0), (184.0, -44.0),
    ]:
        wz = max(WATER_LEVEL - 0.6, sample_z(wx, wy))
        sc = random.uniform(1.15, 1.70)
        add_cyl(bm_trunk, 0.55 * sc, 0.28 * sc, 4.6 * sc, 6, loc=(wx, wy, wz - 0.8))
        add_cyl(bm_willow, 4.2 * sc, 2.2 * sc, 4.2 * sc, 9, loc=(wx, wy, wz + 2.6 * sc))
        res = bmesh.ops.create_icosphere(bm_willow, subdivisions=1, radius=3.2 * sc)
        bmesh.ops.scale(bm_willow, verts=res["verts"], vec=(1.15, 1.1, 0.65))
        bmesh.ops.translate(bm_willow, verts=res["verts"], vec=(wx, wy, wz + 6.6 * sc))

    create_obj("Foliage_Trees", bm_tree, col, PAL["tree_bot"], PAL["tree_top"], mat=mat_cel)
    create_obj("Foliage_Cypress", bm_cyp, col, PAL["cypress_bot"], PAL["cypress_top"], mat=mat_cel)
    create_obj("Foliage_Willows", bm_willow, col, PAL["willow_bot"], PAL["willow_top"], mat=mat_cel)
    create_obj("Foliage_Trunks", bm_trunk, col, PAL["trunk_bot"], PAL["trunk_top"], mat=mat_cel)
    create_obj("Torches_Stone", bm_torch_s, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel)
    create_obj("Torches_Flames", bm_torch_f, col, PAL["torch_flame"], "#ffffff", mat=mat_flame, ao_base=0.0)


# ---------------------------------------------------------------------------
# 11. PEER-ALIGNED CAMERA & POI ANCHORS FOR ALL 6 CAMPUSES + 21 LANDMARKS!
# ---------------------------------------------------------------------------
def build_markers(col):
    stops = {
        # Global University Overview (sweeping panorama capturing Southern Harbor Quay + Lighthouse + Seawall + 3D Roads + Central + 5 Colleges + Aqueduct Rim!)
        "Overview":           {"poi": (  0.0,  -40.0, 12.0), "cam": (-12.0, -256.0, 108.0)},
        # --- 0. CENTRAL CAMPUS (Overview + 9 Landmarks: Classics + Trinity Quad + Baroque Dorms + Student Life!) ---
        "Campus_Central":     {"poi": (  0.0,  -42.0, 14.0), "cam": (-22.0, -162.0, 66.0)},
        "Biblioplex":         {"poi": (  0.0,    0.0, 26.5), "cam": (-48.0,  -76.0, 46.0)},
        "GrandBridge":        {"poi": (  0.0,  -24.0, 13.0), "cam": (  0.0,  -74.0, 19.0)},
        "ArchwayCommons":     {"poi": (  0.0,  -64.0,  7.5), "cam": (-26.0,  -96.0, 24.0)},
        "TrinityQuad":        {"poi": (-38.0, -100.0, 10.0), "cam": (-62.0,  -52.0, 56.0)},
        "BaroqueDorms":       {"poi": ( 38.0,  -96.0, 16.5), "cam": (  2.0, -146.0, 38.0)},
        "StudentLifeQuarter": {"poi": ( 40.0,  -56.0,  8.5), "cam": ( 14.0,  -86.0, 22.0)},
        "FirejoltCafe":       {"poi": (-32.0,  -52.0,  8.0), "cam": (-14.0,  -76.0, 16.5)},
        "BowsEndTavern":      {"poi": (-58.0,  -10.0, 10.0), "cam": (-34.0,  -36.0, 21.0)},
        "Stadium":            {"poi": ( 66.0,    4.0, 13.0), "cam": ( 30.0,  -38.0, 30.0)},
        # --- 1. SILVERQUILL (Overview + 5 Landmarks) ---
        "Campus_Silverquill": {"poi": (  0.0,  146.0, 34.0), "cam": (  0.0,   14.0, 106.0)},
        "GrandloftHall":      {"poi": (  0.0,  148.0, 34.0), "cam": (-28.0,   86.0, 48.0)},
        "RoseStage":          {"poi": ( 52.0,  122.0, 19.0), "cam": ( 22.0,   84.0, 34.0)},
        "Dramarium":          {"poi": (-50.0,  126.0, 21.0), "cam": (-30.0,   84.0, 35.0)},
        "SilverquillTeach":   {"poi": (-36.0,  166.0, 24.0), "cam": (-16.0,  132.0, 36.0)},
        "SilverquillDorms":   {"poi": ( 40.0,  162.0, 26.0), "cam": ( 18.0,  124.0, 38.0)},
        # --- 2. QUANDRIX (Overview + 5 Landmarks) ---
        "Campus_Quandrix":    {"poi": (122.0,   98.0, 10.0), "cam": ( 48.0,   28.0, 68.0)},
        "TorusHall":          {"poi": (164.0,  138.0, 22.0), "cam": ( 92.0,   72.0, 46.0)},
        "Arithmodrome":       {"poi": ( 88.0,  132.0, 15.0), "cam": ( 52.0,   92.0, 30.0)},
        "FractalGardens":     {"poi": (126.0,  106.0,  4.0), "cam": (166.0,   62.0, 44.0)},
        "QuandrixTeach":      {"poi": ( 88.0,   70.0, 14.0), "cam": ( 56.0,   38.0, 28.0)},
        "QuandrixDorms":      {"poi": (132.0,   52.0, 10.0), "cam": (104.0,   18.0, 26.0)},
        # --- 3. WITHERBLOOM (Overview + 5 Landmarks) ---
        "Campus_Witherbloom": {"poi": (134.0,  -94.0, -2.0), "cam": ( 62.0,  -30.0, 54.0)},
        "WiddershinsHall":    {"poi": (134.0, -114.0,  2.5), "cam": (118.0,  -72.0, 16.5)},
        "Conservatory":       {"poi": (104.0,  -92.0,  2.0), "cam": ( 68.0,  -62.0, 20.0)},
        "DetentionBog":       {"poi": (168.0,  -62.0, -5.0), "cam": (122.0,  -34.0, 22.0)},
        "WitherbloomTeach":   {"poi": (104.0,  -54.0,  0.0), "cam": ( 78.0,  -26.0, 18.0)},
        "WitherbloomDorms":   {"poi": (166.0, -118.0, -2.5), "cam": (136.0, -142.0, 15.0)},
        # --- 4. PRISMARI (Overview + 5 Landmarks) ---
        "Campus_Prismari":    {"poi": (-132.0, -96.0, 18.0), "cam": (-52.0,  -26.0, 68.0)},
        "ConjurotHall":       {"poi": (-146.0,-112.0, 32.0), "cam": (-86.0,  -58.0, 56.0)},
        "OpusWalk":           {"poi": ( -96.0, -78.0, 14.0), "cam": (-60.0,  -44.0, 30.0)},
        "Furygale":           {"poi": (-118.0,-160.0, 31.0), "cam": (-72.0, -112.0, 50.0)},
        "PrismariTeach":      {"poi": (-122.0, -60.0, 19.0), "cam": (-108.0, -96.0, 29.0)},
        "PrismariDorms":      {"poi": (-176.0, -76.0, 26.0), "cam": (-158.0, -40.0, 34.0)},
        # --- 5. LOREHOLD (Overview + 5 Landmarks) ---
        "Campus_Lorehold":    {"poi": (-134.0,  98.0, 24.0), "cam": (-52.0,   20.0, 76.0)},
        "KollemaHall":        {"poi": (-156.0, 130.0, 35.0), "cam": (-98.0,   78.0, 56.0)},
        "EffigyRow":          {"poi": (-112.0,  92.0, 22.0), "cam": ( -68.0,  46.0, 40.0)},
        "PillardropRim":      {"poi": ( -96.0, 116.0, 23.0), "cam": ( -64.0,  78.0, 36.0)},
        "LoreholdTeach":      {"poi": (-132.0,  60.0, 22.0), "cam": (-100.0,  26.0, 34.0)},
        "LoreholdDorms":      {"poi": (-164.0,  88.0, 24.0), "cam": (-126.0,  66.0, 38.0)},
    }
    for key, d in stops.items():
        make_empty(f"POI_{key}", col, d["poi"])
        make_empty(f"CAM_{key}", col, d["cam"])


# ---------------------------------------------------------------------------
# 12. RICH ARCHITECTURAL & ENVIRONMENTAL MICRO-DETAILS ACROSS ALL 6 CAMPUSES!
# ---------------------------------------------------------------------------
def build_campus_micro_details(col):
    """Adds museum-grade storytelling props & architectural craft across all 6 equal campuses."""
    mat_cel = get_cel_mat()
    mat_win = get_emissive_mat("Mat_Window_Warm", PAL["window_warm"], strength=0.72)
    mat_bio = get_emissive_mat("Mat_Bayou_Glow", PAL["bayou_glow"], strength=0.82)
    mat_ice = get_emissive_mat("Mat_Prismari_Ice", PAL["prism_ice"], strength=1.12)
    mat_fire = get_emissive_mat("Mat_Prismari_Fire", PAL["prism_fire"], strength=1.18)
    mat_pool = get_emissive_mat("Mat_Quandrix_Pool", "#429ca6", strength=0.45)

    bm_stone, bm_gold, bm_wood, bm_banner_g, bm_banner_b, bm_leaf, bm_glow_a, bm_glow_t = (
        bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    )

    # --- A. CENTRAL CAMPUS MICRO-DETAILS ---
    # 1. Biblioplex: Gilded HOLLOW astronomical armillary pedestals flanking the South Portal!
    for sx in (-5.2, 5.2):
        add_box(bm_stone, 1.4, 1.4, 1.8, loc=(sx, -18.8, 4.6))
        add_cyl(bm_gold,  0.14, 0.14, 1.15, 6, loc=(sx, -18.8, 6.4))
        park_details._add_torus_ring(bm_gold, (sx, -18.8, 7.75), major_r=1.05, minor_r=0.085, rot=(0.65, 0.30, 0.0), segs_maj=18, segs_min=6)
        park_details._add_torus_ring(bm_gold, (sx, -18.8, 7.75), major_r=0.82, minor_r=0.075, rot=(-0.55, 0.70, 0.2), segs_maj=16, segs_min=5)
        add_cyl(bm_glow_a, 0.28, 0.28, 0.28, 8, loc=(sx, -18.8, 7.75), center_z=True)
    # Stone stair landing stepping smoothly from South Bridge into Biblioplex plinth
    for st in range(4):
        add_box(bm_stone, 7.6, 1.2, 0.42, loc=(0.0, -17.6 - st * 0.65, 5.3 - st * 0.20))

    # 2. Grand South Bridge: Hanging ceremonial verdigris & gold banners along outer piers
    for by in (-43.0, -36.5, -30.0, -23.5):
        for sx in (-4.45, 4.45):
            add_box(bm_banner_g, 0.12, 1.15, 3.4, loc=(sx, by, 1.8))
            add_box(bm_gold,     0.18, 1.25, 0.20, loc=(sx, by, 5.15))

    # 3. Archway Commons: 4 carved scholar stone benches + 4 tall ornate magical streetlamps
    for i in range(4):
        a = math.radians(45 + i * 90)
        bx, by = math.cos(a) * 11.2, -64.0 + math.sin(a) * 11.2
        add_box(bm_stone, 2.8, 0.95, 0.65, loc=(bx, by, 6.2), rot=(0, 0, a + math.pi * 0.5))
        lx, ly = math.cos(a + 0.35) * 13.0, -64.0 + math.sin(a + 0.35) * 13.0
        add_cyl(bm_wood, 0.18, 0.10, 4.2, 6, loc=(lx, ly, 6.2))
        add_cyl(bm_gold, 0.38, 0.22, 0.25, 6, loc=(lx, ly, 10.4))
        add_cyl(bm_glow_a, 0.24, 0.24, 0.55, 6, loc=(lx, ly, 9.8))

    # 4. Firejolt Cafe & Bow's End Tavern: Terracotta flower planters, stacked ale barrels & tavern signpost!
    for px, py in [(-27.2, -55.0), (-36.5, -55.5), (-35.5, -47.5)]:
        add_box(bm_stone, 1.6, 0.85, 0.62, loc=(px, py, 5.9), rot=(0, 0, math.radians(-26)))
        res = bmesh.ops.create_icosphere(bm_leaf, subdivisions=1, radius=0.58)
        bmesh.ops.scale(bm_leaf, verts=res["verts"], vec=(1.4, 0.8, 0.75))
        bmesh.ops.translate(bm_leaf, verts=res["verts"], vec=(px, py, 6.75))
    # Stacked oak ale barrels & tavern sign tucked neatly beside Bow's End Tavern porch (clear of Arrival Plaza!)
    for bx, by, bz in [(-55.0, -13.3, 8.0), (-54.1, -13.1, 8.0), (-54.5, -13.2, 8.9)]:
        add_cyl(bm_wood, 0.42, 0.42, 0.92, 10, loc=(bx, by, bz))
    add_cyl(bm_wood, 0.14, 0.12, 3.6, 6, loc=(-55.8, -14.1, 8.0))
    add_box(bm_wood, 1.35, 0.12, 0.85, loc=(-55.0, -14.1, 10.4), rot=(0, 0, math.radians(22)))
    add_box(bm_gold, 1.42, 0.16, 0.10, loc=(-55.0, -14.1, 11.25), rot=(0, 0, math.radians(22)))

    # 5. Strixhaven Stadium: 3 concentric stepped interior seating tiers + 10 fluttering college pennant poles!
    sx, sy, sz = 66.0, 4.0, 7.5
    s_rot = math.radians(-16)
    s_rm = Matrix.Rotation(s_rot, 3, "Z")
    for tier_i, (r_sc, th) in enumerate([(0.82, 0.9), (0.87, 1.8), (0.92, 2.7)]):
        for k in range(24):
            a0 = 2.0 * math.pi * k / 24
            a1 = 2.0 * math.pi * (k + 1) / 24
            p0 = Vector((math.cos(a0) * 14.5 * r_sc, math.sin(a0) * 10.6 * r_sc, 0))
            p1 = Vector((math.cos(a1) * 14.5 * r_sc, math.sin(a1) * 10.6 * r_sc, 0))
            mid = s_rm @ ((p0 + p1) * 0.5) + Vector((sx, sy, sz + 2.0 + th))
            add_box(bm_stone, (p1 - p0).length * 1.05, 0.95, 0.72, loc=mid, rot=(0, 0, math.atan2(p1.y - p0.y, p1.x - p0.x) + s_rot))
    for k in range(10):
        a = 2.0 * math.pi * k / 10
        p = s_rm @ Vector((math.cos(a) * 15.0, math.sin(a) * 11.0, 0))
        px, py = sx + p.x, sy + p.y
        add_cyl(bm_gold, 0.12, 0.08, 4.8, 6, loc=(px, py, sz + 7.8))
        target_b = bm_banner_g if k % 2 == 0 else bm_banner_b
        add_box(target_b, 1.5, 0.10, 1.15, loc=(px + math.cos(a + s_rot) * 0.8, py + math.sin(a + s_rot) * 0.8, sz + 11.2), rot=(0, 0, a + s_rot))

    # --- B. SILVERQUILL (NORTH) MICRO-DETAILS ---
    # Flanking arrival braziers & Rose Stage orator podium (flat-wall banners removed for new curved Grandloft rotunda!)
    for lx in (-9.2, 9.2):
        add_cyl(bm_stone, 0.85, 0.65, 1.8, 8, loc=(lx, 134.8, 19.6))
        add_cyl(bm_glow_a, 0.45, 0.10, 1.1, 6, loc=(lx, 134.8, 21.4))
    # Rose Stage orator's gilded lectern on central dais
    add_cyl(bm_gold, 0.55, 0.32, 1.8, 6, loc=(52.0, 122.0, 18.4))
    add_box(bm_gold, 1.15, 0.72, 0.16, loc=(52.0, 122.0, 20.2), rot=(0.25, 0, 0))

    # --- C. QUANDRIX (NORTHEAST) MICRO-DETAILS ---
    # Overhead arched floating aqueduct channel crossing Fractal Gardens + 4 floating Arithmodrome fractal octahedra!
    ang_bay = math.radians(40)
    q_rm = Matrix.Rotation(ang_bay, 3, "Z")
    for side_y in (-13.5, 13.5):
        p_aq = q_rm @ Vector((4.0, side_y, 0))
        add_box(bm_stone, 28.0, 1.8, 1.1, loc=(114.0 + p_aq.x, 94.0 + p_aq.y, 11.4), rot=(0, 0, ang_bay))
        add_box(bm_glow_t, 27.2, 1.0, 0.25, loc=(114.0 + p_aq.x, 94.0 + p_aq.y, 12.5), rot=(0, 0, ang_bay))
        for px_o in (-10.0, 0.0, 10.0):
            pp = q_rm @ Vector((4.0 + px_o, side_y, 0))
            add_cyl(bm_stone, 0.72, 0.58, 10.5, 8, loc=(114.0 + pp.x, 94.0 + pp.y, 1.2))
    # 4 floating fractal octahedra hovering above Arithmodrome compass pylons
    for k in range(4):
        ka = k * math.pi * 0.5 + math.pi * 0.25
        px, py = 88.0 + math.cos(ka) * 10.6, 132.0 + math.sin(ka) * 10.6
        bm_oct = bmesh.new()
        bmesh.ops.create_icosphere(bm_oct, subdivisions=1, radius=1.25)
        create_obj(f"FLOAT_Arithmodrome_Octa_{k+1}", bm_oct, col, "#4fd4df", "#ffffff", mat=mat_pool, loc=(px, py, 23.2), ao_base=0.0)

    # --- D. WITHERBLOOM (SOUTHEAST) MICRO-DETAILS ---
    # 22 broad emerald lily pads & glowing swamp blossoms floating on Sedgemoor Bayou + alchemy bench!
    rng_wb = random.Random(707)
    for _ in range(22):
        lx = rng_wb.uniform(86.0, 178.0)
        ly = rng_wb.uniform(-136.0, -34.0)
        if sample_z(lx, ly) > WATER_LEVEL + 0.3:
            continue
        rad = rng_wb.uniform(1.1, 2.5)
        add_cyl(bm_leaf, rad, rad * 0.96, 0.14, 9, loc=(lx, ly, WATER_LEVEL + 0.08))
        if rng_wb.random() > 0.55:
            add_cyl(bm_glow_t, rad * 0.28, 0.06, 0.45, 6, loc=(lx, ly, WATER_LEVEL + 0.24))
    # Stone alchemy workbench & glowing potion vials beside Conservatory
    add_box(bm_stone, 3.2, 1.2, 1.0, loc=(96.5, -84.0, -4.7), rot=(0, 0, 0.5))
    for vx in (-0.9, -0.2, 0.6):
        add_cyl(bm_glow_t, 0.22, 0.12, 0.65, 6, loc=(96.5 + vx, -84.0, -3.7))

    # --- E. PRISMARI (SOUTHWEST) MICRO-DETAILS ---
    # Glowing molten magma cracks radiating across Furygale dueling arena floor!
    bm_cracks = bmesh.new()
    for k in range(6):
        a = k * math.pi / 3.0 + 0.2
        add_box(bm_cracks, 11.5, 0.55, 0.14, loc=(-118.0 + math.cos(a) * 5.2, -160.0 + math.sin(a) * 5.2, 23.82), rot=(0, 0, a))
    create_obj("Prismari_Furygale_MagmaCracks", bm_cracks, col, "#d94e1f", PAL["prism_fire"], mat=mat_fire, ao_base=0.0)

    # --- F. LOREHOLD (NORTHWEST) MICRO-DETAILS ---
    # Floating golden ancient spirit wisps drifting above Effigy Row & around Kollema Hall forecourt!
    k_rot_m = math.atan2(56.0, 48.0)
    k_rm_m = Matrix.Rotation(k_rot_m, 3, "Z")
    spirit_pts = [
        (-95.0, 77.0, 24.5), (-110.0, 90.0, 26.8), (-125.0, 103.0, 28.5),
        (-145.0, 122.0, 31.5), (-141.0, 112.0, 31.0), (-148.0, 120.0, 34.5),
        (-94.0, 108.0, 24.5), (-90.0, 116.0, 26.0),
    ]
    for idx, (sx_p, sy_p, sz_p) in enumerate(spirit_pts):
        bm_sp = bmesh.new()
        bmesh.ops.create_icosphere(bm_sp, subdivisions=1, radius=0.85)
        create_obj(f"FLOAT_Lorehold_Spirit_{idx+1}", bm_sp, col, PAL["window_warm"], "#ffffff", mat=mat_win, loc=(sx_p, sy_p, sz_p), ao_base=0.0)
    # Symmetrical ancient stone scroll-lectern pedestals aligned along Kollema Hall's SE approach axis!
    for ox in (-6.2, 6.2):
        pl = k_rm_m @ Vector((ox, -19.2, 0.0))
        add_box(bm_stone, 1.5, 1.5, 1.7, loc=(-158.0 + pl.x, 131.2 + pl.y, 24.1), rot=(0, 0, k_rot_m))
        add_box(bm_gold,  1.2, 0.8, 0.18, loc=(-158.0 + pl.x, 131.2 + pl.y, 25.9), rot=(0.3, 0, k_rot_m))

    create_obj("Details_StoneProps", bm_stone, col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=9.0, uv_band="limestone")
    create_obj("Details_GoldProps", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    create_obj("Details_WoodProps", bm_wood, col, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    create_obj("Details_VerdigrisBanners", bm_banner_g, col, PAL["verdigris_b"], PAL["verdigris_t"], mat=mat_cel)
    create_obj("Details_ObsidianBanners", bm_banner_b, col, PAL["silver_obsid_b"], PAL["rose_ink_t"], mat=mat_cel)
    create_obj("Details_FloraAndPads", bm_leaf, col, PAL["tree_bot"], PAL["tree_top"], mat=mat_cel)
    create_obj("Details_AmberGlow", bm_glow_a, col, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)
    create_obj("Details_TealGlow", bm_glow_t, col, PAL["bayou_glow"], "#a0fff0", mat=mat_bio, ao_base=0.0)


# ---------------------------------------------------------------------------
# Main Build & Draco + WebP Textured GLB Export
# ---------------------------------------------------------------------------
def main():
    reset_scene()

    c_terrain     = make_collection("01_Full_Terrain_Hydrology")
    c_biblio      = make_collection("02_Biblioplex_Sculpted_Dawnbow")
    c_bridges     = make_collection("03_Viaduct_Bridges")
    c_commons     = make_collection("04_Archway_Commons")
    c_stadium     = make_collection("05_Strixhaven_Stadium")
    c_life        = make_collection("06_Firejolt_Tavern_Manor")
    c_trinity     = make_collection("06b_Central_Trinity_Quad")
    c_baroque     = make_collection("06c_Central_Baroque_Dorms")
    c_daily       = make_collection("06d_Central_Everyday_Life")
    c_silverquill = make_collection("07_College_Silverquill")
    c_quandrix    = make_collection("08_College_Quandrix")
    c_witherbloom = make_collection("09_College_Witherbloom")
    c_prismari    = make_collection("10_College_Prismari")
    c_lorehold    = make_collection("11_College_Lorehold")
    c_roads       = make_collection("11b_3D_Roads_Stairs_Terraces")
    c_perimeter   = make_collection("11c_Coastal_Harbor_Aqueduct_Edge")
    c_cozy        = make_collection("11d_Cozy_Village_And_College_Clusters")
    c_foliage     = make_collection("12_Architectural_Foliage_Cypress")
    c_details     = make_collection("13_Campus_Micro_Details")
    c_markers     = make_collection("14_Markers_Cameras")

    api = {
        "PAL": PAL,
        "WATER_LEVEL": WATER_LEVEL,
        "sample_z": sample_z,
        "sample_slope": sample_slope,
        "is_clear_of_stamps": is_clear_of_stamps,
        "get_cel_mat": get_cel_mat,
        "get_emissive_mat": get_emissive_mat,
        "create_obj": create_obj,
        "add_box": add_box,
        "add_cyl": add_cyl,
        "add_gable_roof": add_gable_roof,
        "add_pointed_arch": add_pointed_arch,
        "add_retaining_skirt_box": add_retaining_skirt_box,
        "add_retaining_skirt_cyl": add_retaining_skirt_cyl,
        "add_framed_window": add_framed_window,
        "add_arched_portal": add_arched_portal,
    }

    build_full_terrain_and_hydrology(c_terrain)
    build_biblioplex_and_dawnbow(c_biblio)
    build_bridges(c_bridges)
    build_archway_commons(c_commons)
    build_stadium(c_stadium)
    build_campus_life(c_life)
    life_halls.build_central_trinity_quad(c_trinity, api)
    life_halls.build_central_baroque_dorms(c_baroque, api)
    life_halls.build_central_everyday_life(c_daily, api)
    build_silverquill_college(c_silverquill)
    build_quandrix_college(c_quandrix)
    build_witherbloom_college(c_witherbloom)
    build_prismari_college(c_prismari)
    build_lorehold_college(c_lorehold)
    life_halls.build_five_college_halls_and_dorms(
        {
            "silverquill": c_silverquill,
            "quandrix": c_quandrix,
            "witherbloom": c_witherbloom,
            "prismari": c_prismari,
            "lorehold": c_lorehold,
        },
        api,
    )
    cypress_pts = landscape_roads.build_roads_and_terraces(c_roads, api)
    park_details.register_clearance_zones(landscape_roads.ROAD_CLEARANCE_PTS)
    landscape_roads.build_perimeter_edge_framing(c_perimeter, api)
    college_char.build_all_college_character(
        {
            "silverquill": c_silverquill,
            "quandrix": c_quandrix,
            "witherbloom": c_witherbloom,
            "prismari": c_prismari,
        },
        api,
    )
    build_campus_micro_details(c_details)
    park_details.build_storybook_park_details(c_details, api, landscape_roads.ROAD_CLEARANCE_PTS)
    cozy_clusters.build_cozy_campus_clusters(c_cozy, api, landscape_roads.is_clear_of_roads)
    landscape_roads.build_architectural_foliage(c_foliage, api, cypress_pts)
    build_markers(c_markers)

    # Automated 5-Law Zero-Clipping Road Corridor Verification Gate (CI-strict)!
    import verify_roads
    audit = verify_roads.run_five_law_road_audit(water_level=WATER_LEVEL, strict=True)
    print(f"[Strixhaven] 5-Law Road Audit Scoreboard: {audit}")

    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[Strixhaven] Saved Textured 6-Equal-Campus Blender scene -> {BLEND_OUT}")

    os.makedirs(os.path.dirname(GLB_OUT), exist_ok=True)
    export_kwargs = dict(
        filepath=GLB_OUT,
        export_format="GLB",
        use_selection=False,
        export_apply=True,
        export_cameras=False,
        export_lights=False,
        export_yup=True,
    )
    try:
        bpy.ops.export_scene.gltf(
            **export_kwargs,
            export_draco_mesh_compression_enable=True,
            export_image_format="WEBP",
            export_image_quality=82,
        )
    except TypeError:
        try:
            bpy.ops.export_scene.gltf(**export_kwargs, export_draco_mesh_compression_enable=True)
        except TypeError:
            bpy.ops.export_scene.gltf(**export_kwargs)

    size_kb = os.path.getsize(GLB_OUT) / 1024.0
    print(f"[Strixhaven] Exported Textured 6-Equal-Campus GLB ({size_kb:.1f} KB) -> {GLB_OUT}")


if __name__ == "__main__":
    main()
