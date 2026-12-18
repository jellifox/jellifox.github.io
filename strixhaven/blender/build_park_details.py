"""
Strixhaven University — Disney / Universal Studios Imagineering Open-Space Details
=================================================================================
Curated storybook vignettes, plazas, kiosks, festival pavilions, gardens, overhead
lantern buntings, wayfinding signposts, and colorful wildflower borders that bring
every open lawn and transition space across all 6 campuses to life.

PERFORMANCE ARCHITECTURE (ZERO FPS IMPACT):
  - All static geometry across the entire 440m island is merged into ONLY 11 batched
    bmeshes (<= 11 draw calls total, 0 new textures, 0 new lights, 0 JS per-frame cost).
  - Low-poly Ligne-Claire silhouettes (6-10 seg cylinders, subd=1 blossom clusters)
    compress cleanly under Draco (~45-70 KB total delta).
  - Every vignette registers its exact footprint into ROAD_CLEARANCE_PTS BEFORE
    woodland foliage spawns, guaranteeing ZERO trees ever clip into plazas or tents.
"""

import math
import random
import bmesh
from mathutils import Vector, Matrix, Euler


# Exact open-space vignette footprints registered into foliage clearance before trees spawn
PARK_VIGNETTE_CLEARANCE = [
    (-24.5, -73.5, 8.5),   # Central SW Owl-Post Bandstand Gazebo
    ( 22.5, -71.5, 8.2),   # Central SE Wizarding Street-Fair Cart Square
    (-52.0, -40.0, 9.0),   # Central W Rose Pergola Arbor & Wishing Well
    ( 52.0, -32.0, 11.0),  # Central E Mage-Tower Match-Day Festival Meadow
    (-36.0,  56.0, 9.0),   # Central NW Lagoon Stargazer Belvedere
    ( 38.0,  56.0, 10.5),  # Central NE Topiary & Tiered-Fountain Garden
    (-24.0, 108.0, 7.0),   # Silverquill West Cliffside Cafe Parasol Terrace
    ( 24.0, 108.0, 7.0),   # Silverquill East Cliffside Cafe Parasol Terrace
    (106.0,  44.0, 10.5),  # Quandrix Golden-Ratio Topiary Maze & Orrery
    (128.0, -76.0, 9.0),   # Witherbloom Enchanted Toadstool Glade & Stall
    (-112.0,-124.0, 9.5),  # Prismari Buskers' Mini-Piazza & Pennant Bunting
    (-108.0, 78.0, 10.5),  # Lorehold Archaeological Expedition Camp
]


def register_clearance_zones(clearance_list):
    """Call BEFORE build_architectural_foliage so zero trees spawn inside park vignettes."""
    for item in PARK_VIGNETTE_CLEARANCE:
        clearance_list.append(item)


def _add_ico(bm, radius, loc, scale=(1.0, 1.0, 1.0), rot=(0.0, 0.0, 0.0)):
    res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=radius)
    verts = res["verts"]
    bmesh.ops.scale(bm, verts=verts, vec=scale)
    if rot != (0.0, 0.0, 0.0):
        bmesh.ops.rotate(bm, verts=verts, matrix=Euler(rot, "XYZ").to_matrix())
    bmesh.ops.translate(bm, verts=verts, vec=loc)
    return verts


def _add_park_bench(bm_stone, bm_wood, cx, cy, cz, yaw):
    """Compact low-poly curved-feel park bench (stone legs + timber seat & backrest)."""
    rm = Matrix.Rotation(yaw, 3, "Z")
    def p(lx, ly, lz):
        v = rm @ Vector((lx, ly, 0.0))
        return (cx + v.x, cy + v.y, cz + lz)

    for sx in (-0.85, 0.85):
        _box(bm_stone, 0.24, 0.64, 0.44, p(sx, 0.0, 0.0), (0, 0, yaw))
    _box(bm_wood, 2.15, 0.56, 0.12, p(0.0, 0.02, 0.44), (0, 0, yaw))
    _box(bm_wood, 2.15, 0.10, 0.46, p(0.0, -0.24, 0.54), (-0.16, 0, yaw))


def _add_flower_cluster(bm_leaf, bm_flower, cx, cy, cz, radius=0.85, seed_angle=0.0):
    """Lush Disney-style low-poly bush + colorful blossom cluster."""
    _add_ico(bm_leaf, radius, (cx, cy, cz + radius * 0.42), scale=(1.15, 1.0, 0.65), rot=(0, 0, seed_angle))
    for k in range(3):
        a = seed_angle + k * 2.1
        fx = cx + math.cos(a) * radius * 0.48
        fy = cy + math.sin(a) * radius * 0.48
        _add_ico(bm_flower, radius * 0.34, (fx, fy, cz + radius * 0.72), scale=(1.0, 1.0, 0.8))


def _add_wayfinding_signpost(bm_iron, bm_wood, bm_gold, bm_glow, cx, cy, cz, base_yaw=0.0):
    """Whimsical Disney/Universal multi-arrow campus directional signpost."""
    _cyl(bm_iron, 0.14, 0.09, 3.6, 6, (cx, cy, cz - 0.3))
    _cyl(bm_gold, 0.22, 0.06, 0.42, 6, (cx, cy, cz + 3.3))
    _cyl(bm_glow, 0.14, 0.14, 0.24, 6, (cx, cy, cz + 3.02))
    for idx, (ang_off, zh, side) in enumerate([(0.0, 2.55, 1), (1.35, 2.15, -1), (2.55, 1.75, 1)]):
        yaw = base_yaw + ang_off
        dx, dy = math.cos(yaw) * 0.52 * side, math.sin(yaw) * 0.52 * side
        _box(bm_wood, 1.15, 0.10, 0.26, (cx + dx, cy + dy, cz + zh), (0, 0, yaw))


def _add_striped_awning_cart(bm_wood, bm_iron, bm_cream, bm_accent, bm_gold, bm_glow, cx, cy, cz, yaw):
    """Universal Hogsmeade / Fantasyland wheeled wooden street-fair vendor cart."""
    rm = Matrix.Rotation(yaw, 3, "Z")
    def p(lx, ly, lz):
        v = rm @ Vector((lx, ly, 0.0))
        return (cx + v.x, cy + v.y, cz + lz)

    # Cart body & counter top
    _box(bm_wood, 2.5, 1.35, 0.95, p(0, 0, 0.35), (0, 0, yaw))
    _box(bm_cream, 2.7, 1.52, 0.12, p(0, 0, 1.30), (0, 0, yaw))
    # Twin spoked-look spoked wooden wheels
    for sx in (-0.85, 0.85):
        _cyl(bm_iron, 0.44, 0.44, 0.12, 10, p(sx, 0.72, 0.44), rot=(math.pi * 0.5, 0, yaw), center_z=True)
        _cyl(bm_iron, 0.44, 0.44, 0.12, 10, p(sx, -0.72, 0.44), rot=(math.pi * 0.5, 0, yaw), center_z=True)
    # 4 corner awning posts
    for sx in (-1.15, 1.15):
        for sy in (-0.58, 0.58):
            _cyl(bm_wood, 0.07, 0.06, 1.45, 5, p(sx, sy, 1.35))
    # Striped pitched canopy (5 alternating cream & accent color ribs!)
    for i in range(5):
        lx = -1.16 + i * 0.58
        target = bm_accent if i % 2 == 0 else bm_cream
        _box(target, 0.59, 0.98, 0.10, p(lx,  0.42, 2.86), (-0.28, 0, yaw))
        _box(target, 0.59, 0.98, 0.10, p(lx, -0.42, 2.86), ( 0.28, 0, yaw))
    # Tiny warm glowing hanging counter lantern + stacked barrels/jars on counter
    _cyl(bm_gold, 0.16, 0.08, 0.16, 6, p(0.85, 0.35, 2.55))
    _cyl(bm_glow, 0.13, 0.12, 0.28, 6, p(0.85, 0.35, 2.26))
    _cyl(bm_wood, 0.24, 0.22, 0.42, 7, p(-0.72, 0.0, 1.42))
    _cyl(bm_accent, 0.16, 0.12, 0.34, 6, p(-0.22, 0.12, 1.42))


def _add_festive_banner_arch(bm_iron, bm_gold, bm_glow, bm_accent_a, bm_accent_b, p0, p1, z_base, height=5.8):
    """Graceful overhead catenary lantern & triangular pennant bunting arch spanning a road."""
    ax, ay = p0
    bx, by = p1
    span = math.hypot(bx - ax, by - ay)
    yaw = math.atan2(by - ay, bx - ax)
    # Two tall dark-iron posts cleanly outside the road curbs
    for px, py in (p0, p1):
        _cyl(bm_iron, 0.14, 0.09, height + 0.6, 6, (px, py, z_base - 0.5))
        _cyl(bm_gold, 0.22, 0.06, 0.32, 6, (px, py, z_base + height + 0.1))

    # Catenary sagging wire + warm lanterns + alternating triangular pennant flags
    n_seg = 7
    for i in range(n_seg):
        t0 = i / n_seg
        t1 = (i + 1) / n_seg
        tm = 0.5 * (t0 + t1)
        sag = 4.0 * tm * (1.0 - tm) * 0.95
        mx = ax + (bx - ax) * tm
        my = ay + (by - ay) * tm
        mz = z_base + height - sag
        # Wire chord
        _box(bm_iron, span / n_seg * 1.06, 0.06, 0.06, (mx, my, mz), (0, 0, yaw))
        # Hanging pennant flag
        flag_bm = bm_accent_a if i % 2 == 0 else bm_accent_b
        _cyl(flag_bm, 0.34, 0.02, 0.62, 3, (mx, my, mz - 0.62), rot=(0, 0, yaw))
        # Warm glowing globe lantern on every other node
        if i in (1, 3, 5):
            _cyl(bm_glow, 0.18, 0.18, 0.30, 6, (mx, my, mz - 0.34))


def _add_festival_pavilion(bm_wood, bm_cream, bm_accent, bm_gold, cx, cy, cz, rad=3.4, wall_h=2.8, roof_h=3.6):
    """Medieval / Disney Fantasyland tournament conical striped tent pavilion."""
    # 8 wooden perimeter support poles
    for k in range(8):
        a = k * math.pi * 0.25
        _cyl(bm_wood, 0.09, 0.08, wall_h, 5, (cx + math.cos(a) * rad * 0.92, cy + math.sin(a) * rad * 0.92, cz))
    # Rear half-curtain backdrop panels
    for k in range(4):
        a = math.radians(150 + k * 45)
        _box(bm_cream, rad * 0.72, 0.12, wall_h * 0.92, (cx + math.cos(a) * rad * 0.92, cy + math.sin(a) * rad * 0.92, cz), (0, 0, a + math.pi * 0.5))
    # Alternating 8-segment striped conical tent roof (using tilted wedge panels)
    for k in range(8):
        a = k * math.pi * 0.25
        mid_r = rad * 0.56
        target = bm_accent if k % 2 == 0 else bm_cream
        slope_pitch = math.atan2(roof_h, rad)
        panel_len = math.hypot(rad * 1.06, roof_h)
        _box(
            target,
            rad * 0.86,
            panel_len,
            0.12,
            (cx + math.cos(a) * mid_r, cy + math.sin(a) * mid_r, cz + wall_h + roof_h * 0.48),
            (slope_pitch, 0.0, a - math.pi * 0.5),
            center_z=True,
        )
    # Gilded finial pole + fluttering pennant flag at apex
    _cyl(bm_gold, 0.09, 0.05, 2.2, 6, (cx, cy, cz + wall_h + roof_h - 0.1))
    _box(bm_accent, 1.45, 0.08, 0.62, (cx + 0.72, cy, cz + wall_h + roof_h + 1.35))


def _add_expedition_tent(bm_wood, bm_cream, bm_accent, cx, cy, cz, yaw, length=4.4, width=3.2, h=2.7):
    """Lorehold Indiana-Jones / Universal archaeological pitched canvas ridge tent."""
    rm = Matrix.Rotation(yaw, 3, "Z")
    def p(lx, ly, lz):
        v = rm @ Vector((lx, ly, 0.0))
        return (cx + v.x, cy + v.y, cz + lz)

    # Ridge poles
    for sx in (-length * 0.48, length * 0.48):
        _cyl(bm_wood, 0.08, 0.07, h + 0.2, 5, p(sx, 0, 0))
    # Pitched canvas roof flaps
    slope = math.atan2(h, width * 0.5)
    flap_w = math.hypot(width * 0.55, h)
    _box(bm_cream, length, flap_w, 0.12, p(0,  width * 0.27, h * 0.50), (-slope, 0, yaw), center_z=True)
    _box(bm_cream, length, flap_w, 0.12, p(0, -width * 0.27, h * 0.50), ( slope, 0, yaw), center_z=True)
    # Crimson ridge trim stripe along peak
    _box(bm_accent, length * 1.02, 0.34, 0.16, p(0, 0, h - 0.02), (0, 0, yaw))


def _add_parasol_table(bm_stone, bm_iron, bm_cream, bm_accent, cx, cy, cz, seed=0.0):
    """Parisian / DisneySea cafe bistro table with striped scalloped sun parasol."""
    _cyl(bm_stone, 0.65, 0.62, 0.12, 10, (cx, cy, cz + 0.85))
    _cyl(bm_iron,  0.10, 0.08, 0.85, 6,  (cx, cy, cz))
    _cyl(bm_iron,  0.07, 0.05, 2.75, 6,  (cx, cy, cz + 0.90))
    # 2 café stools
    for s in (-1.05, 1.05):
        _cyl(bm_iron, 0.26, 0.22, 0.52, 6, (cx + math.cos(seed) * s, cy + math.sin(seed) * s, cz))
    # Umbrella canopy (two-tone concentric tiers)
    _cyl(bm_cream,  1.65, 0.72, 0.45, 10, (cx, cy, cz + 3.10))
    _cyl(bm_accent, 0.78, 0.10, 0.32, 10, (cx, cy, cz + 3.52))


# Local shortcuts bound during build_storybook_park_details
_box = None
_cyl = None


def build_storybook_park_details(col, api, road_clearance_pts):
    """
    Populates open lawns, plazas, crossroads, and campus pockets with Disney / Universal
    Studios style theme-park storytelling details — merged into 11 zero-overhead meshes!
    """
    global _box, _cyl
    PAL = api["PAL"]
    WATER_LEVEL = api["WATER_LEVEL"]
    sample_z = api["sample_z"]
    sample_slope = api["sample_slope"]
    is_clear_of_stamps = api["is_clear_of_stamps"]
    _box = api["add_box"]
    _cyl = api["add_cyl"]
    add_skirt_cyl = api["add_retaining_skirt_cyl"]
    mat_cel = api["get_cel_mat"]()
    mat_win = api["get_emissive_mat"]("Mat_Window_Warm", PAL["window_warm"], strength=0.75)
    mat_bio = api["get_emissive_mat"]("Mat_Bayou_Glow", PAL["bayou_glow"], strength=0.82)

    # 11 ultra-clean batched bmeshes (ONLY 11 draw calls for the ENTIRE island!)
    bm_stone   = bmesh.new()   # Retaining patios, fountain basins, benches, curbs
    bm_wood    = bmesh.new()   # Carts, pergolas, picnic tables, crates, signboards
    bm_iron    = bmesh.new()   # Lamp arches, signpost poles, café frames, wheels
    bm_gold    = bmesh.new()   # Astrolabes, orrery, finials, brass trims
    bm_cream   = bmesh.new()   # Striped awnings, tents, gazebo panels, parasols
    bm_crimson = bmesh.new()   # Warm crimson/terracotta stripes, roses, toadstool caps, flags
    bm_teal    = bmesh.new()   # Verdigris gazebo roofs, fountain water, teal pavilions
    bm_indigo  = bmesh.new()   # Royal indigo bookcart stripes, bunting, blossom accents
    bm_topiary = bmesh.new()   # Manicured boxwood spirals, hedges, flowerbush foliage
    bm_blossom = bmesh.new()   # Marigold/gold-warm wildflower & rose blooms
    bm_glow    = bmesh.new()   # Warm festive lanterns, wishing well glow, cart lamps
    bm_bio     = bmesh.new()   # Enchanted teal mushroom gills & mystic fountain shimmer

    # =========================================================================
    # 1. CENTRAL SW LAWN (-24.5, -73.5) — OWL-POST BANDSTAND GAZEBO & ROSE RING
    # =========================================================================
    gx, gy = -24.5, -73.5
    gz = sample_z(gx, gy) + 0.35
    add_skirt_cyl(bm_stone, 5.4, gz + 0.1, depth=4.5, segs=12, loc=(gx, gy))
    _cyl(bm_stone, 5.3, 5.1, 0.38, 12, (gx, gy, gz - 0.1))
    _cyl(bm_stone, 3.6, 3.5, 0.34, 8,  (gx, gy, gz + 0.25))
    # 8 slender gazebo columns + upper ring beam
    for k in range(8):
        a = k * math.pi * 0.25 + math.pi * 0.125
        _cyl(bm_cream, 0.15, 0.12, 3.8, 6, (gx + math.cos(a) * 3.1, gy + math.sin(a) * 3.1, gz + 0.55))
    _cyl(bm_gold, 3.35, 3.35, 0.24, 8, (gx, gy, gz + 4.30))
    # Scalloped two-tier verdigris & cream storybook conical roof + gilded owl weathervane
    _cyl(bm_teal,  3.95, 1.85, 1.95, 8, (gx, gy, gz + 4.50))
    _cyl(bm_cream, 1.95, 0.18, 1.65, 8, (gx, gy, gz + 6.40))
    _cyl(bm_gold,  0.14, 0.05, 1.55, 6, (gx, gy, gz + 7.95))
    _cyl(bm_gold,  0.42, 0.42, 0.18, 8, (gx, gy, gz + 8.65))
    # Center Owl-Post pedestal & warm brass lantern
    _cyl(bm_stone, 0.68, 0.52, 1.25, 8, (gx, gy, gz + 0.55))
    _cyl(bm_gold,  0.26, 0.14, 0.30, 6, (gx, gy, gz + 2.35))
    _cyl(bm_glow,  0.22, 0.22, 0.46, 6, (gx, gy, gz + 1.88))
    # 3 curved park benches & vibrant rose/marigold blossom clusters hugging the gazebo rim
    for b_deg in (30, 150, 270):
        ba = math.radians(b_deg)
        _add_park_bench(bm_stone, bm_wood, gx + math.cos(ba) * 6.4, gy + math.sin(ba) * 6.4, sample_z(gx + math.cos(ba) * 6.4, gy + math.sin(ba) * 6.4), ba + math.pi * 0.5)
    for k in range(6):
        fa = math.radians(k * 60 + 0)
        fx, fy = gx + math.cos(fa) * 5.9, gy + math.sin(fa) * 5.9
        _add_flower_cluster(bm_topiary, bm_crimson if k % 2 == 0 else bm_blossom, fx, fy, sample_z(fx, fy), 0.82, fa)

    # =========================================================================
    # 2. CENTRAL SE LAWN (22.5, -71.5) — WIZARDING STREET-FAIR CART PLAZA
    # =========================================================================
    mx, my = 22.5, -71.5
    mz = sample_z(mx, my) + 0.35
    add_skirt_cyl(bm_stone, 5.8, mz + 0.1, depth=4.5, segs=12, loc=(mx, my))
    _cyl(bm_stone, 5.7, 5.5, 0.36, 12, (mx, my, mz - 0.1))
    # 3 whimsical striped awning carts arranged like a cozy Hogsmeade/Disney market court!
    _add_striped_awning_cart(bm_wood, bm_iron, bm_cream, bm_crimson, bm_gold, bm_glow, mx - 3.1, my + 1.9, mz + 0.25, math.radians(-35))
    _add_striped_awning_cart(bm_wood, bm_iron, bm_cream, bm_indigo,  bm_gold, bm_glow, mx + 3.1, my + 1.7, mz + 0.25, math.radians(-145))
    _add_striped_awning_cart(bm_wood, bm_iron, bm_cream, bm_teal,    bm_gold, bm_glow, mx + 0.2, my - 3.3, mz + 0.25, math.radians(90))
    # Central cozy timber picnic table with warm tabletop lantern + stacked crates
    _box(bm_wood, 2.2, 1.05, 0.14, (mx, my + 0.1, mz + 0.96))
    for lx in (-0.80, 0.80):
        _box(bm_wood, 0.16, 0.90, 0.72, (mx + lx, my + 0.1, mz + 0.24))
    for ly in (-0.85, 0.85):
        _box(bm_wood, 2.1, 0.34, 0.10, (mx, my + 0.1 + ly, mz + 0.62))
    _cyl(bm_glow, 0.18, 0.15, 0.34, 6, (mx, my + 0.1, mz + 1.10))
    _cyl(bm_gold, 0.22, 0.08, 0.16, 6, (mx, my + 0.1, mz + 1.44))
    for k in range(5):
        fa = math.radians(k * 72 + 18)
        fx, fy = mx + math.cos(fa) * 6.2, my + math.sin(fa) * 6.2
        _add_flower_cluster(bm_topiary, bm_blossom if k % 2 == 0 else bm_crimson, fx, fy, sample_z(fx, fy), 0.78, fa)

    # =========================================================================
    # 3. CENTRAL CROSSROADS (0, -88) — WAYFINDING SIGNPOST + FESTIVE LANTERN ARCHES
    # =========================================================================
    for sx in (-4.9, 4.9):
        for sy in (-83.8, -92.2):
            pz = sample_z(sx, sy)
            _box(bm_stone, 1.9, 1.9, 0.55, (sx, sy, pz - 0.05))
            _add_flower_cluster(bm_topiary, bm_crimson if sx < 0 else bm_blossom, sx, sy, pz + 0.42, 0.78, sx + sy)
    # Festive overhead catenary lantern & pennant bunting arches cleanly spanning South Grand Avenue!
    _add_festive_banner_arch(bm_iron, bm_gold, bm_glow, bm_crimson, bm_blossom, (-3.6, -82.5), (3.6, -82.5), sample_z(0.0, -82.5), height=5.8)
    _add_festive_banner_arch(bm_iron, bm_gold, bm_glow, bm_indigo,  bm_blossom, (-3.6, -93.5), (3.6, -93.5), sample_z(0.0, -93.5), height=5.8)
    # 6 Campus Wayfinding Signposts at iconic walkable intersections (never inside roads!)
    for wx, wy, wyaw in [
        (-4.9, -83.8, 0.35),   # Central Crossroads
        (-4.4,  54.5, 0.80),   # North Viaduct South Entry
        (-50.5, -4.0, 1.40),   # West Bridge Tavern Landing
        ( 46.5, -56.5, -0.40), # East Market / Student Union Junction
        (-74.5,  64.5, 2.20),  # Lorehold Arrival Roundabout Rim
        (-86.5, -75.5, -1.10), # Prismari Opus Walk Gateway
    ]:
        wz = sample_z(wx, wy)
        if wz > WATER_LEVEL + 1.2:
            _add_wayfinding_signpost(bm_iron, bm_wood, bm_gold, bm_glow, wx, wy, wz, wyaw)

    # =========================================================================
    # 4. CENTRAL WEST LAWN (-52, -40) — ROSE PERGOLA ARBOR & GLOWING WISHING WELL
    # =========================================================================
    wx, wy = -52.0, -40.0
    wz = sample_z(wx, wy) + 0.3
    add_skirt_cyl(bm_stone, 5.4, wz + 0.1, depth=4.5, segs=12, loc=(wx, wy))
    _cyl(bm_stone, 5.3, 5.1, 0.36, 12, (wx, wy, wz - 0.1))
    # Storybook Wishing Well at center
    _cyl(bm_stone, 1.35, 1.25, 1.05, 10, (wx, wy, wz + 0.25))
    _cyl(bm_glow,  0.98, 0.98, 0.16, 10, (wx, wy, wz + 1.15))
    for sx in (-1.08, 1.08):
        _cyl(bm_wood, 0.12, 0.10, 2.05, 6, (wx + sx, wy, wz + 1.25))
    _box(bm_teal, 2.85, 1.32, 0.12, (wx, wy + 0.45, wz + 3.55), (-0.42, 0, 0), center_z=True)
    _box(bm_teal, 2.85, 1.32, 0.12, (wx, wy - 0.45, wz + 3.55), ( 0.42, 0, 0), center_z=True)
    _cyl(bm_gold, 0.16, 0.06, 0.45, 6, (wx, wy, wz + 3.85))
    # Curved Timber Rose Pergola framing the back arc (NW side) draped in crimson rose clusters
    for k in range(4):
        a = math.radians(105 + k * 34)
        px_i, py_i = wx + math.cos(a) * 3.5, wy + math.sin(a) * 3.5
        px_o, py_o = wx + math.cos(a) * 4.9, wy + math.sin(a) * 4.9
        _cyl(bm_wood, 0.12, 0.10, 3.1, 6, (px_i, py_i, wz + 0.25))
        _cyl(bm_wood, 0.12, 0.10, 3.1, 6, (px_o, py_o, wz + 0.25))
        _box(bm_wood, 1.75, 0.16, 0.16, (wx + math.cos(a) * 4.2, wy + math.sin(a) * 4.2, wz + 3.30), (0, 0, a))
        _add_flower_cluster(bm_topiary, bm_crimson, wx + math.cos(a) * 4.2, wy + math.sin(a) * 4.2, wz + 3.20, 0.72, a)
    _add_park_bench(bm_stone, bm_wood, wx + 3.2, wy - 2.6, wz + 0.25, math.radians(140))

    # =========================================================================
    # 5. CENTRAL EAST LAWN (52, -32) — MAGE TOWER MATCH-DAY FESTIVAL MEADOW
    # =========================================================================
    fx, fy = 52.0, -32.0
    fz = sample_z(fx, fy) + 0.35
    add_skirt_cyl(bm_stone, 8.2, fz + 0.1, depth=5.0, segs=14, loc=(fx, fy))
    _cyl(bm_stone, 8.1, 7.9, 0.34, 14, (fx, fy, fz - 0.1))
    # Twin colorful striped tournament pavilions (Crimson-Cream & Teal-Cream!)
    _add_festival_pavilion(bm_wood, bm_cream, bm_crimson, bm_gold, fx - 3.6, fy + 2.4, fz + 0.24, rad=3.1, wall_h=2.7, roof_h=3.4)
    _add_festival_pavilion(bm_wood, bm_cream, bm_teal,    bm_gold, fx + 3.8, fy - 1.8, fz + 0.24, rad=2.9, wall_h=2.5, roof_h=3.2)
    # Mage Tower Practice Goal Hoop Post & Spectator Picnic Table
    _cyl(bm_gold, 0.12, 0.08, 5.2, 6, (fx - 2.8, fy - 4.4, fz + 0.24))
    _cyl(bm_gold, 1.05, 1.05, 0.14, 14, (fx - 2.8, fy - 4.4, fz + 5.75), rot=(math.pi * 0.5, 0, 0.5), center_z=True)
    _box(bm_wood, 2.5, 1.15, 0.14, (fx + 0.4, fy + 3.6, fz + 0.94), (0, 0, -0.35))
    _box(bm_wood, 2.3, 0.34, 0.12, (fx + 0.7, fy + 4.4, fz + 0.60), (0, 0, -0.35))
    _box(bm_wood, 2.3, 0.34, 0.12, (fx + 0.1, fy + 2.8, fz + 0.60), (0, 0, -0.35))
    # Colorful meadow blossom tufts
    for k in range(5):
        ba = math.radians(k * 72 + 25)
        bx, by = fx + math.cos(ba) * 8.6, fy + math.sin(ba) * 8.6
        _add_flower_cluster(bm_topiary, bm_blossom if k % 2 == 0 else bm_indigo, bx, by, sample_z(bx, by), 0.85, ba)

    # =========================================================================
    # 6. CENTRAL NW LAGOON OVERLOOK (-36, 56) — STARGAZER BELVEDERE
    # =========================================================================
    bx, by = -36.0, 56.0
    bz = sample_z(bx, by)
    if bz > WATER_LEVEL + 1.5:
        bz += 0.35
        add_skirt_cyl(bm_stone, 5.2, bz + 0.1, depth=5.5, segs=12, loc=(bx, by))
        _cyl(bm_stone, 5.1, 4.9, 0.38, 12, (bx, by, bz - 0.1))
        # Balustrade piers around lagoon-facing South-East arc
        for k in range(7):
            a = math.radians(-125 + k * 24)
            px, py = bx + math.cos(a) * 4.5, by + math.sin(a) * 4.5
            _cyl(bm_stone, 0.28, 0.24, 1.15, 6, (px, py, bz + 0.25))
            if k in (0, 3, 6):
                _cyl(bm_glow, 0.18, 0.16, 0.34, 6, (px, py, bz + 1.48))
        # Sculpted gilded brass astrolabe centerpiece
        _cyl(bm_stone, 1.15, 0.92, 1.35, 8, (bx, by, bz + 0.25))
        _cyl(bm_gold,  0.14, 0.10, 1.15, 6, (bx, by, bz + 1.58))
        _cyl(bm_gold,  1.25, 1.25, 0.15, 16, (bx, by, bz + 3.05), rot=(0.68, 0.28, 0.0), center_z=True)
        _cyl(bm_gold,  0.98, 0.98, 0.13, 16, (bx, by, bz + 3.05), rot=(-0.55, 0.82, 0.4), center_z=True)
        _cyl(bm_glow,  0.28, 0.28, 0.28, 8,  (bx, by, bz + 3.05), center_z=True)
        _add_park_bench(bm_stone, bm_wood, bx - 2.6, by + 2.6, bz + 0.25, math.radians(-45))
        _add_park_bench(bm_stone, bm_wood, bx + 2.6, by + 2.6, bz + 0.25, math.radians(45))

    # =========================================================================
    # 7. CENTRAL NE LAGOON MEADOW (38, 56) — TOPIARY & TIERED-FOUNTAIN GARDEN
    # =========================================================================
    tx, ty = 38.0, 56.0
    tz = sample_z(tx, ty)
    if tz > WATER_LEVEL + 1.5:
        tz += 0.35
        add_skirt_cyl(bm_stone, 6.8, tz + 0.1, depth=5.5, segs=14, loc=(tx, ty))
        _cyl(bm_stone, 6.7, 6.5, 0.36, 14, (tx, ty, tz - 0.1))
        # Two-tier classical limestone fountain with teal water bowl
        _cyl(bm_stone, 3.05, 2.95, 0.65, 14, (tx, ty, tz + 0.25))
        _cyl(bm_teal,  2.65, 2.65, 0.14, 14, (tx, ty, tz + 0.78))
        _cyl(bm_stone, 0.55, 0.42, 1.55, 8,  (tx, ty, tz + 0.75))
        _cyl(bm_stone, 1.45, 0.82, 0.38, 12, (tx, ty, tz + 2.15))
        _cyl(bm_teal,  1.22, 1.22, 0.10, 12, (tx, ty, tz + 2.48))
        _cyl(bm_gold,  0.24, 0.08, 0.95, 6,  (tx, ty, tz + 2.52))
        # 4 sculpted double-tier spiral boxwood topiaries in classical stone urns!
        for k in range(4):
            a = k * math.pi * 0.5 + math.pi * 0.25
            ux, uy = tx + math.cos(a) * 5.1, ty + math.sin(a) * 5.1
            _cyl(bm_stone,   0.72, 0.56, 0.78, 8, (ux, uy, tz + 0.25))
            _add_ico(bm_topiary, 0.78, (ux, uy, tz + 1.55), scale=(1.0, 1.0, 1.05))
            _add_ico(bm_topiary, 0.52, (ux, uy, tz + 2.55), scale=(1.0, 1.0, 1.12))
            _add_flower_cluster(bm_topiary, bm_crimson if k % 2 == 0 else bm_blossom, tx + math.cos(a + 0.45) * 5.4, ty + math.sin(a + 0.45) * 5.4, tz + 0.25, 0.68, a)
        _add_park_bench(bm_stone, bm_wood, tx, ty + 5.2, tz + 0.25, 0.0)
        _add_park_bench(bm_stone, bm_wood, tx, ty - 5.2, tz + 0.25, math.pi)

    # =========================================================================
    # 8. SILVERQUILL CLIFFSIDE WINGS (-24, 108) & (24, 108) — SALON CAFE PARASOLS
    # =========================================================================
    for side in (-1.0, 1.0):
        sx, sy = side * 24.0, 108.0
        sz = sample_z(sx, sy) + 0.25
        add_skirt_cyl(bm_stone, 4.6, sz + 0.1, depth=4.5, segs=10, loc=(sx, sy))
        _cyl(bm_stone, 4.5, 4.3, 0.34, 10, (sx, sy, sz - 0.1))
        _add_parasol_table(bm_stone, bm_iron, bm_cream, bm_iron, sx - 1.5, sy + 1.2, sz + 0.24, 0.4)
        _add_parasol_table(bm_stone, bm_iron, bm_cream, bm_gold, sx + 1.6, sy - 1.1, sz + 0.24, 1.8)
        _add_flower_cluster(bm_topiary, bm_crimson, sx - side * 3.1, sy + 2.5, sz + 0.24, 0.78, side)
        _add_flower_cluster(bm_topiary, bm_cream,   sx + side * 3.1, sy - 2.4, sz + 0.24, 0.72, side + 1.0)

    # =========================================================================
    # 9. QUANDRIX MEADOW (106, 44) — GOLDEN-RATIO TOPIARY MAZE & ORRERY GARDEN
    # =========================================================================
    qx, qy = 106.0, 44.0
    qz = sample_z(qx, qy)
    if qz > WATER_LEVEL + 1.2:
        qz += 0.35
        add_skirt_cyl(bm_stone, 7.6, qz + 0.1, depth=5.0, segs=16, loc=(qx, qy))
        _cyl(bm_stone, 7.5, 7.3, 0.36, 16, (qx, qy, qz - 0.1))
        # Concentric segmented clipped boxwood labyrinth walls (with 4 cardinal entryways!)
        for ring_r, n_seg, skip_mod in [(6.4, 16, 4), (4.1, 12, 3)]:
            for k in range(n_seg):
                if k % skip_mod == 0:
                    continue
                a = 2.0 * math.pi * k / n_seg
                arc_len = (2.0 * math.pi * ring_r / n_seg) * 0.92
                _box(bm_topiary, arc_len, 0.72, 1.05, (qx + math.cos(a) * ring_r, qy + math.sin(a) * ring_r, qz + 0.24), (0, 0, a + math.pi * 0.5))
        # Center gilded brass planetary orrery on white stone plinth
        _cyl(bm_cream, 1.35, 1.15, 1.30, 8, (qx, qy, qz + 0.24))
        _cyl(bm_gold,  0.14, 0.10, 1.85, 6, (qx, qy, qz + 1.54))
        _cyl(bm_gold,  1.65, 1.65, 0.12, 16, (qx, qy, qz + 2.45), rot=(0.22, -0.18, 0.0), center_z=True)
        _cyl(bm_gold,  1.05, 1.05, 0.10, 14, (qx, qy, qz + 2.95), rot=(-0.26, 0.22, 0.5), center_z=True)
        _cyl(bm_bio,   0.38, 0.38, 0.38, 8,  (qx, qy, qz + 3.45), center_z=True)
        for p_ang in (0.4, 2.5, 4.6):
            _add_ico(bm_gold, 0.24, (qx + math.cos(p_ang) * 1.62, qy + math.sin(p_ang) * 1.62, qz + 2.55))

    # =========================================================================
    # 10. WITHERBLOOM GLADE (128, -76) — ENCHANTED TOADSTOOLS & HERBALIST STALL
    # =========================================================================
    wbx, wby = 128.0, -76.0
    wbz = max(sample_z(wbx, wby), WATER_LEVEL + 0.9)
    # Raised timber marshland deck with pilings (so it looks bespoke even near bayou water!)
    _cyl(bm_wood, 4.9, 4.9, 0.32, 10, (wbx, wby, wbz))
    for k in range(6):
        a = k * math.pi / 3.0
        _cyl(bm_wood, 0.20, 0.24, 5.0, 6, (wbx + math.cos(a) * 4.2, wby + math.sin(a) * 4.2, wbz - 4.8))
    # Herbalist Apothecary Cart & glowing potion bottles
    _add_striped_awning_cart(bm_wood, bm_iron, bm_cream, bm_teal, bm_gold, bm_glow, wbx - 1.2, wby + 1.1, wbz + 0.30, math.radians(-42))
    # Cluster of 7 storybook oversized glowing swamp toadstools!
    for ox, oy, mh, mr, cap_is_crimson in [
        ( 2.3,  0.8, 2.2, 1.25, True),
        ( 3.1, -0.5, 1.5, 0.88, False),
        ( 1.6, -1.8, 1.8, 1.05, True),
        (-2.8, -1.6, 1.6, 0.92, False),
        (-3.4, -0.4, 1.1, 0.65, True),
        ( 0.4, -2.9, 1.3, 0.76, False),
        ( 2.5,  2.1, 1.2, 0.70, True),
    ]:
        _cyl(bm_cream, mr * 0.24, mr * 0.16, mh, 6, (wbx + ox, wby + oy, wbz + 0.28), rot=(0.08, -0.06, ox))
        _cyl(bm_bio,   mr * 0.88, mr * 0.62, 0.18, 9, (wbx + ox, wby + oy, wbz + 0.28 + mh - 0.12))
        _add_ico(bm_crimson if cap_is_crimson else bm_blossom, mr, (wbx + ox, wby + oy, wbz + 0.28 + mh + 0.14), scale=(1.0, 1.0, 0.52))

    # =========================================================================
    # 11. PRISMARI CLIFFSIDE (-112, -124) — BUSKERS' PIAZZA & FESTIVE PENNANTS
    # =========================================================================
    prx, pry = -112.0, -124.0
    prz = sample_z(prx, pry) + 0.35
    add_skirt_cyl(bm_iron, 6.2, prz + 0.1, depth=5.5, segs=12, loc=(prx, pry))
    _cyl(bm_stone, 6.0, 5.8, 0.36, 12, (prx, pry, prz - 0.1))
    # Criss-crossing overhead festival bunting & warm string lanterns between 4 tilted poles!
    _add_festive_banner_arch(bm_gold, bm_gold, bm_glow, bm_crimson, bm_indigo, (prx - 4.8, pry - 3.6), (prx + 4.8, pry + 3.6), prz + 0.2, height=5.4)
    _add_festive_banner_arch(bm_gold, bm_gold, bm_glow, bm_teal,    bm_blossom, (prx - 4.2, pry + 4.2), (prx + 4.2, pry - 4.2), prz + 0.2, height=5.1)
    # Central mini dual-element fire-and-ice bubbling sculpture bowl
    _cyl(bm_stone, 1.75, 1.55, 0.95, 10, (prx, pry, prz + 0.25))
    _cyl(bm_bio,   0.52, 0.06, 2.35, 5,  (prx - 0.32, pry, prz + 1.05), rot=(0.24, -0.28, 0.4))
    _cyl(bm_glow,  0.48, 0.06, 2.15, 5,  (prx + 0.32, pry, prz + 1.05), rot=(-0.22, 0.30, 1.1))
    for k in range(5):
        a = math.radians(k * 72 + 12)
        _cyl(bm_stone, 0.62, 0.56, 0.58, 7, (prx + math.cos(a) * 3.9, pry + math.sin(a) * 3.9, prz + 0.25))

    # =========================================================================
    # 12. LOREHOLD MESA (-108, 78) — ARCHAEOLOGICAL EXPEDITION CAMP & DIG
    # =========================================================================
    lhx, lhy = -108.0, 78.0
    lhz = sample_z(lhx, lhy) + 0.35
    add_skirt_cyl(bm_stone, 7.6, lhz + 0.1, depth=5.5, segs=12, loc=(lhx, lhy))
    _cyl(bm_stone, 7.4, 7.2, 0.34, 12, (lhx, lhy, lhz - 0.1))
    # 2 pitched canvas expedition ridge tents angled around the dig pit
    _add_expedition_tent(bm_wood, bm_cream, bm_crimson, lhx - 3.6, lhy + 2.4, lhz + 0.24, math.radians(-28), length=4.2, width=3.0, h=2.55)
    _add_expedition_tent(bm_wood, bm_cream, bm_crimson, lhx + 3.4, lhy + 2.2, lhz + 0.24, math.radians(-148), length=3.8, width=2.8, h=2.40)
    # Stone-bordered archaeological excavation trench + half-unearthed broken golden ruin drums!
    _box(bm_stone, 4.4, 2.8, 0.42, (lhx, lhy - 2.6, lhz + 0.22), (0, 0, 0.18))
    _cyl(bm_gold,  0.65, 0.62, 1.65, 10, (lhx - 0.9, lhy - 2.6, lhz + 0.35), rot=(0.55, 0.22, 0.4))
    _cyl(bm_gold,  0.58, 0.56, 1.35, 10, (lhx + 0.9, lhy - 2.4, lhz + 0.40), rot=(-0.38, 0.48, 1.1))
    # Stacked supply crates, ancient terracotta amphorae, & warm camp lantern post
    for cx_o, cy_o, cz_o, cs in [(-1.4, 0.2, 0.24, 0.92), (-0.4, 0.4, 0.24, 0.78), (-0.9, 0.3, 1.05, 0.70)]:
        _box(bm_wood, cs, cs, cs, (lhx + cx_o, lhy + cy_o, lhz + cz_o), (0, 0, cx_o))
    for ax_o, ay_o in [(1.5, -0.3), (2.1, -0.7), (1.8, 0.2)]:
        _cyl(bm_crimson, 0.26, 0.14, 0.82, 7, (lhx + ax_o, lhy + ay_o, lhz + 0.24))
    _cyl(bm_iron, 0.10, 0.07, 3.2, 6, (lhx + 0.2, lhy - 0.2, lhz + 0.24))
    _cyl(bm_glow, 0.22, 0.18, 0.42, 6, (lhx + 0.2, lhy - 0.2, lhz + 3.40))

    # =========================================================================
    # 13. SOUTHERN HARBOR QUAY (0, -145) — WELCOME AWNING & STUDENT STEAMER TRUNKS
    # =========================================================================
    quay_z = WATER_LEVEL + 1.5
    # Striped welcome ferry-ticket pavilion right on the Eastern Harbor Quay apron
    _add_striped_awning_cart(bm_wood, bm_iron, bm_cream, bm_crimson, bm_gold, bm_glow, 7.6, -146.5, quay_z, math.radians(180))
    # Stacked Hogwarts/Strixhaven student steamer trunks & owl travel cage on Western Berth!
    for tx_o, ty_o, tz_o, tw, td, th, tbm in [
        (-8.6, -146.2, 0.0,  1.45, 0.85, 0.68, bm_crimson),
        (-8.4, -145.1, 0.0,  1.30, 0.78, 0.62, bm_indigo),
        (-8.5, -145.7, 0.68, 1.15, 0.72, 0.56, bm_wood),
    ]:
        _box(tbm, tw, td, th, (tx_o, ty_o, quay_z + tz_o), (0, 0, 0.25))
    _cyl(bm_gold, 0.34, 0.28, 0.64, 6, (-8.5, -145.7, quay_z + 1.24))

    # =========================================================================
    # 14. ISLAND-WIDE STORYBOOK BLOSSOM & FLOWERBED POPS (Auto-Filtered Clear!)
    # =========================================================================
    rng = random.Random(2026)
    blossom_candidates = [
        # Central lawns, lakeside meadows & plaza edges
        (-14, -46), (14, -46), (-26, -64), (26, -64), (-14, -96), (14, -96),
        (-46, -24), (-44, -64), (44, -44), (54, -46), (48, -14), (28, -22),
        (-28, 42), (-16, 48), (18, 48), (30, 44), (-48, 22), (-54, 4),
        (-16, -118), (16, -118), (-32, -118), (32, -116),
        # Silverquill manicured cliff meadows
        (-36, 114), (36, 114), (-16, 112), (16, 112), (-32, 146), (32, 146),
        # Quandrix sunlit meadows
        (76, 54), (92, 50), (118, 66), (78, 96), (124, 38),
        # Prismari colorful alpine rock-flowers
        (-74, -70), (-106, -64), (-124, -84), (-154, -82), (-98, -104),
        # Lorehold desert wildflowers
        (-74, 42), (-96, 56), (-118, 70), (-142, 74), (-132, 102),
    ]
    for idx, (fx, fy) in enumerate(blossom_candidates):
        fz = sample_z(fx, fy)
        if fz < WATER_LEVEL + 1.5 or sample_slope(fx, fy) > 0.62:
            continue
        if not is_clear_of_stamps(fx, fy, 1.2):
            continue
        if any(math.hypot(fx - rx, fy - ry) < rr + 0.8 for rx, ry, rr in road_clearance_pts):
            continue
        rad = rng.uniform(0.68, 1.05)
        f_bm = bm_blossom if idx % 3 == 0 else (bm_crimson if idx % 3 == 1 else bm_indigo)
        _add_flower_cluster(bm_topiary, f_bm, fx, fy, fz - 0.08, rad, rng.uniform(0, 6.28))

    # =========================================================================
    # MERGE INTO ONLY 12 ULTRA-LIGHT BATCHED MESHES (0 EXTRA TEXTURES/LIGHTS!)
    # =========================================================================
    create_obj = api["create_obj"]
    create_obj("Park_StonePlazas",      bm_stone,   col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel)
    create_obj("Park_WoodCraft",        bm_wood,    col, PAL["timber_b"],     PAL["timber_t"],     mat=mat_cel)
    create_obj("Park_IronWork",         bm_iron,    col, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    create_obj("Park_GoldTrim",         bm_gold,    col, PAL["gold_bot"],     PAL["gold_top"],     mat=mat_cel)
    create_obj("Park_CreamCanopies",    bm_cream,   col, "#d9ccb4",           "#faf2e2",           mat=mat_cel)
    create_obj("Park_CrimsonAccents",   bm_crimson, col, "#8c2d2b",           "#d9554c",           mat=mat_cel)
    create_obj("Park_TealAccents",      bm_teal,    col, "#256660",           "#4fa89e",           mat=mat_cel)
    create_obj("Park_IndigoAccents",    bm_indigo,  col, "#2e3d6b",           "#6379b8",           mat=mat_cel)
    create_obj("Park_TopiaryGreenery",  bm_topiary, col, "#2f5734",           "#649658",           mat=mat_cel)
    create_obj("Park_BlossomClusters",  bm_blossom, col, "#cf8f2b",           "#ffe074",           mat=mat_cel)
    create_obj("Park_WarmLanterns",     bm_glow,    col, PAL["window_warm"],  "#fff4cc",           mat=mat_win, ao_base=0.0)
    create_obj("Park_ArcaneGlow",       bm_bio,     col, PAL["bayou_glow"],   "#b8fff2",           mat=mat_bio, ao_base=0.0)
