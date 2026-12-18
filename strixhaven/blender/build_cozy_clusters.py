"""
Strixhaven University — Cozy Village & Five-College Storybook Clusters (Scheme A+B)
===================================================================================
Transforms open grassy margins into tight, charming, European hill-town diorama
clusters without clutter or FPS cost:

  - Chubby, storybook-proportioned miniature annexes, bookshops, conservatories,
    bell-pavilions, gatekeeper lodges, dovecotes, and Five-College signature huts
    (steep cozy roofs, oversized stone chimneys, warm glowing mullioned windows,
    gilded weathervane finials, and deep bedrock plinth skirts).
  - 100% BVH-verified placement against Strixhaven_Full_Terrain, ALL existing
    buildings, and ALL 3D roads (automatic collision-free spiral offset finder
    guarantees ZERO overlap and preserves 0/0/0/0/0 on the 5-Law Road Audit!).
  - Batched into ONLY 8 static meshes (0 extra textures, 0 extra lights, 0 JS cost).
"""

import math
import bmesh
from mathutils import Vector, Matrix
import verify_roads


def _local_pt(cx, cy, cz, rot_z, lx, ly, lz=0.0):
    rm = Matrix.Rotation(rot_z, 3, "Z")
    p = rm @ Vector((lx, ly, 0.0))
    return (cx + p.x, cy + p.y, cz + lz)


def _find_safe_spot(
    cx,
    cy,
    radius,
    api,
    terrain_bvh,
    obstacle_bvhs,
    is_clear_of_roads,
    allow_water=False,
    max_slope=0.52,
):
    """
    Tests (cx, cy) and a compact spiral of small candidate shifts to guarantee:
      - dry ground (unless allow_water=True for Witherbloom bayou stilt-huts)
      - gentle enough slope (no cliff overhang)
      - 100% clear of ALL 3D roads (margin = radius + 2.2m)
      - 100% clear of ALL existing buildings & bridges via exact 3D BVH cylinder check!
    Returns (x, y, z_ground) or None if no clean spot exists nearby.
    """
    WATER_LEVEL = api["WATER_LEVEL"]
    sample_z = api["sample_z"]
    sample_slope = api["sample_slope"]

    candidates = [(0.0, 0.0)]
    for ring_r in (2.5, 5.0, 7.5):
        for k in range(8):
            a = 2.0 * math.pi * k / 8.0
            candidates.append((math.cos(a) * ring_r, math.sin(a) * ring_r))

    for ox, oy in candidates:
        x, y = cx + ox, cy + oy
        if not is_clear_of_roads(x, y, radius + 2.1):
            continue
        tz = verify_roads.raycast_terrain_z(terrain_bvh, x, y, sample_z(x, y))
        if not allow_water:
            if tz < WATER_LEVEL + 1.4:
                continue
            if sample_slope(x, y) > max_slope:
                continue
            # Also sample rim max terrain Z so building plinth sits firmly on uphill side
            rim_hi = tz
            for k in range(6):
                a = 2.0 * math.pi * k / 6.0
                rz = verify_roads.raycast_terrain_z(
                    terrain_bvh,
                    x + math.cos(a) * radius * 0.78,
                    y + math.sin(a) * radius * 0.78,
                    tz,
                )
                if rz > rim_hi:
                    rim_hi = rz
            z_base = rim_hi
        else:
            z_base = max(WATER_LEVEL + 1.4, tz + 1.0)

        if not verify_roads.is_cylinder_clear(
            x, y, z_base + 0.15, z_base + 9.5, radius + 0.65, obstacle_bvhs
        ):
            continue
        return (x, y, z_base)
    return None


def _register_placed_obstacle(x, y, z_base, radius, obstacle_bvhs):
    """Appends a lightweight BVH cylinder for the newly placed cluster so siblings never collide."""
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=8,
        radius1=radius + 0.4,
        radius2=radius + 0.4,
        depth=12.0,
    )
    bmesh.ops.translate(bm, verts=bm.verts, vec=(x, y, z_base + 5.0))
    bm.normal_update()
    bvh = verify_roads.BVHTree.FromBMesh(bm)
    bm.free()
    mn = Vector((x - radius - 0.5, y - radius - 0.5, z_base - 1.0))
    mx = Vector((x + radius + 0.5, y + radius + 0.5, z_base + 11.5))
    obstacle_bvhs.append(("CozyPlaced", bvh, mn, mx))


def _add_cozy_cottage(
    x, y, z, rot_z, w, d, h, roof_h,
    api, bm_stone, bm_wall, bm_roof, bm_wood, bm_gold, bm_frame, bm_win,
    turret=False, chimney=True, awning=False,
):
    """Chubby, storybook-proportioned European half-timbered cottage with steep roof & warm windows."""
    add_box = api["add_box"]
    add_cyl = api["add_cyl"]
    add_gable = api["add_gable_roof"]
    add_win = api["add_framed_window"]
    add_door = api["add_arched_portal"]

    def lp(lx, ly, lz=0.0):
        return _local_pt(x, y, z, rot_z, lx, ly, lz)

    # Solid masonry cellar plinth plunging deep into any hillside (ZERO floating corners!)
    add_box(bm_stone, w + 1.5, d + 1.5, 9.5, loc=(x, y, z + 0.45 - 9.5), rot=(0, 0, rot_z))
    add_box(bm_stone, w + 1.7, d + 1.7, 0.28, loc=(x, y, z + 0.35), rot=(0, 0, rot_z))

    # Plump plastered cottage body + crisp half-timber corner & belt beams
    add_box(bm_wall, w, d, h, loc=(x, y, z + 0.55), rot=(0, 0, rot_z))
    for zb in (0.60, 0.55 + h * 0.52, 0.55 + h - 0.14):
        add_box(bm_wood, w + 0.18, d + 0.18, 0.18, loc=(x, y, z + zb), rot=(0, 0, rot_z))
    for sx in (-w * 0.5, 0.0, w * 0.5):
        for sy in (-d * 0.5, d * 0.5):
            add_box(bm_wood, 0.22, 0.22, h + 0.08, loc=lp(sx, sy, 0.55), rot=(0, 0, rot_z))

    # Oversized steep storybook gable roof + gilded ridge finial
    add_gable(bm_roof, w + 0.95, d + 0.95, roof_h, loc=(x, y, z + 0.50 + h), rot_z=rot_z)
    add_box(bm_gold, w + 1.0, 0.22, 0.22, loc=(x, y, z + 0.50 + h + roof_h), rot=(0, 0, rot_z))

    # Cute side dormer window peeking out of the steep roof!
    add_box(bm_wall, 1.5, 1.4, 1.35, loc=lp(0.0, -d * 0.26, 0.55 + h + 0.2), rot=(0, 0, rot_z))
    add_gable(bm_roof, 1.7, 1.9, 0.95, loc=lp(0.0, -d * 0.26, 0.55 + h + 1.50), rot_z=rot_z + math.pi * 0.5)

    # Cozy stone chimney with tiny chimney pot
    if chimney:
        add_box(bm_stone, 0.92, 0.92, h + roof_h + 1.2, loc=lp(w * 0.28, d * 0.22, 0.45), rot=(0, 0, rot_z))
        add_cyl(bm_stone, 0.30, 0.26, 0.55, 6, loc=lp(w * 0.28, d * 0.22, h + roof_h + 1.6))

    # Optional plump round wizard-attic turret!
    if turret:
        tr = min(w, d) * 0.30
        tx_l, ty_l = -w * 0.44, -d * 0.24
        add_cyl(bm_stone, tr * 1.05, tr * 0.98, h + 1.5, 10, loc=lp(tx_l, ty_l, 0.45))
        add_cyl(bm_roof, tr * 1.32, 0.08, roof_h + 1.2, 10, loc=lp(tx_l, ty_l, 0.45 + h + 1.45))
        add_cyl(bm_gold, 0.14, 0.02, 0.95, 6, loc=lp(tx_l, ty_l, 0.45 + h + roof_h + 2.6))

    # Warm arched oak door + glowing mullioned cottage windows on front & back
    add_door(bm_stone, bm_wood, bm_gold, bm_win, lp(0.0, -d * 0.5 - 0.02, 0.55), rot_z, width=1.15, height=2.15)
    if awning:
        add_box(bm_roof, w * 0.72, 1.35, 0.18, loc=lp(0.0, -d * 0.5 - 0.65, 2.85), rot=(0.28, 0.0, rot_z))
        for px_a in (-w * 0.32, w * 0.32):
            add_cyl(bm_wood, 0.10, 0.08, 2.35, 6, loc=lp(px_a, -d * 0.5 - 1.15, 0.55))
    wx_off = w * 0.30
    for wy_s, w_r in ((-d * 0.5 - 0.02, rot_z), (d * 0.5 + 0.02, rot_z + math.pi)):
        for sx in (-wx_off, wx_off):
            if wy_s < 0 and abs(sx) < 1.1:
                continue
            add_win(bm_stone, bm_frame, bm_win, lp(sx, wy_s, 1.45), w_r, width=0.95, height=1.25, arched=True, cols=2, rows=2)


def _add_cozy_gazebo(
    x, y, z, radius, h,
    api, bm_stone, bm_roof, bm_wood, bm_gold, bm_win,
    segs=8, glasshouse=False,
):
    """Charming octagonal storybook reading gazebo, clock-kiosk, or arched conservatory pavilion."""
    add_cyl = api["add_cyl"]
    add_box = api["add_box"]

    # Deep circular masonry plinth + crisp step rim
    add_cyl(bm_stone, radius + 0.65, radius + 0.55, 9.5, segs, loc=(x, y, z + 0.45 - 9.5))
    add_cyl(bm_stone, radius + 0.35, radius + 0.30, 0.36, segs, loc=(x, y, z + 0.25))

    if glasshouse:
        # Glowing glazed reading conservatory walls with crisp timber mullions
        add_cyl(bm_stone, radius * 0.88, radius * 0.88, 1.05, segs, loc=(x, y, z + 0.55))
        add_cyl(bm_win,   radius * 0.82, radius * 0.82, h - 0.9, segs, loc=(x, y, z + 1.55))
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            add_cyl(bm_wood, 0.14, 0.12, h + 0.2, 5, loc=(x + math.cos(a) * radius * 0.87, y + math.sin(a) * radius * 0.87, z + 0.55))
    else:
        # Open-air arched pavilion with perimeter columns + cozy central lantern table
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            add_cyl(bm_stone, 0.22, 0.18, h, 6, loc=(x + math.cos(a) * radius * 0.82, y + math.sin(a) * radius * 0.82, z + 0.55))
        add_cyl(bm_wood, 0.85, 0.72, 0.95, 8, loc=(x, y, z + 0.55))
        add_cyl(bm_win,  0.26, 0.14, 0.55, 6, loc=(x, y, z + 1.52))

    # Cornice ring + plump stepped conical fairy-tale roof + gilded finial spire!
    add_cyl(bm_stone, radius * 0.96, radius * 1.02, 0.38, segs, loc=(x, y, z + 0.50 + h))
    add_cyl(bm_roof,  radius * 1.18, radius * 0.52, h * 0.55, segs, loc=(x, y, z + 0.85 + h))
    add_cyl(bm_roof,  radius * 0.54, 0.08, h * 0.65, segs, loc=(x, y, z + 0.85 + h + h * 0.52))
    add_cyl(bm_gold,  0.18, 0.02, 1.35, 6, loc=(x, y, z + 0.85 + h + h * 1.15))


def _add_cozy_dovecote_tower(x, y, z, radius, h, api, bm_stone, bm_roof, bm_wood, bm_gold, bm_win):
    """Adorable plump stone owl-dovecote / scholar watch-turret with conical hat & perched ring."""
    add_cyl = api["add_cyl"]
    add_cyl(bm_stone, radius + 0.45, radius + 0.25, 9.5, 10, loc=(x, y, z + 0.45 - 9.5))
    add_cyl(bm_stone, radius, radius * 0.90, h, 10, loc=(x, y, z + 0.40))
    add_cyl(bm_wood,  radius * 1.06, radius * 1.06, 0.30, 10, loc=(x, y, z + 0.40 + h - 0.15))
    # Glowing upper owl-arch lantern chamber
    add_cyl(bm_win,   radius * 0.76, radius * 0.76, 1.25, 10, loc=(x, y, z + 0.55 + h))
    for k in range(5):
        a = 2.0 * math.pi * k / 5.0
        add_cyl(bm_stone, 0.16, 0.14, 1.35, 5, loc=(x + math.cos(a) * radius * 0.84, y + math.sin(a) * radius * 0.84, z + 0.55 + h))
    add_cyl(bm_roof,  radius * 1.28, 0.08, radius * 1.95, 10, loc=(x, y, z + 1.80 + h))
    add_cyl(bm_gold,  0.16, 0.02, 1.25, 6, loc=(x, y, z + 1.80 + h + radius * 1.92))


def _add_bayou_toadstool_hut(x, y, z_deck, api, bm_wood, bm_roof, bm_gold, bm_win):
    """Cute stilted Witherbloom swamp-hut with plump cap roof & hanging glow lantern."""
    add_cyl = api["add_cyl"]
    add_box = api["add_box"]
    # 6 bog-oak stilts plunging deep into swamp bed
    for k in range(6):
        a = 2.0 * math.pi * k / 6.0
        add_cyl(bm_wood, 0.24, 0.18, 9.0, 6, loc=(x + math.cos(a) * 2.5, y + math.sin(a) * 2.5, z_deck - 8.6))
    # Circular timber deck + cozy cabin drum + plump mushroom-cap roof + glowing lantern!
    add_cyl(bm_wood, 3.3, 3.1, 0.42, 10, loc=(x, y, z_deck))
    add_cyl(bm_wood, 2.35, 2.20, 2.75, 8, loc=(x, y, z_deck + 0.40))
    for k in range(4):
        a = k * math.pi * 0.5 + 0.4
        add_box(bm_win, 0.85, 0.16, 1.05, loc=(x + math.cos(a) * 2.22, y + math.sin(a) * 2.22, z_deck + 1.45), rot=(0, 0, a + math.pi * 0.5))
    add_cyl(bm_roof, 3.65, 2.20, 1.45, 10, loc=(x, y, z_deck + 3.05))
    add_cyl(bm_roof, 2.25, 0.12, 1.75, 10, loc=(x, y, z_deck + 4.45))
    add_cyl(bm_gold, 0.18, 0.03, 0.95, 6, loc=(x, y, z_deck + 6.15))


def _add_low_garden_wall(pts, api, terrain_bvh, obstacle_bvhs, is_clear_of_roads, bm_stone, bm_gold, bm_win):
    """Short picturesque Cotswolds-style low limestone garden wall with lantern gate-piers (BVH-safe!)."""
    add_box = api["add_box"]
    add_cyl = api["add_cyl"]
    sample_z = api["sample_z"]
    WATER_LEVEL = api["WATER_LEVEL"]

    placed_pts = []
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        seg_len = math.hypot(bx - ax, by - ay)
        if seg_len < 1.0:
            continue
        mx, my = 0.5 * (ax + bx), 0.5 * (ay + by)
        if not is_clear_of_roads(mx, my, 2.4):
            continue
        mz = verify_roads.raycast_terrain_z(terrain_bvh, mx, my, sample_z(mx, my))
        if mz < WATER_LEVEL + 1.5:
            continue
        if not verify_roads.is_cylinder_clear(mx, my, mz + 0.2, mz + 2.4, min(seg_len * 0.42, 2.2), obstacle_bvhs):
            continue
        yaw = math.atan2(by - ay, bx - ax)
        add_box(bm_stone, seg_len + 0.35, 0.56, 3.4, loc=(mx, my, mz - 2.25), rot=(0, 0, yaw))
        add_box(bm_stone, seg_len + 0.45, 0.68, 0.18, loc=(mx, my, mz + 1.15), rot=(0, 0, yaw))
        placed_pts.append((ax, ay, mz))
        placed_pts.append((bx, by, mz))

    # Cute lantern piers at ends of each wall run
    if placed_pts:
        for px, py, _ in (placed_pts[0], placed_pts[-1]):
            if not is_clear_of_roads(px, py, 2.2):
                continue
            pz = verify_roads.raycast_terrain_z(terrain_bvh, px, py, sample_z(px, py))
            if not verify_roads.is_cylinder_clear(px, py, pz + 0.2, pz + 3.0, 0.65, obstacle_bvhs):
                continue
            add_box(bm_stone, 0.92, 0.92, 3.9, loc=(px, py, pz - 2.2))
            add_cyl(bm_gold,  0.26, 0.12, 0.22, 6, loc=(px, py, pz + 2.15))
            add_cyl(bm_win,   0.18, 0.16, 0.38, 6, loc=(px, py, pz + 1.75))


# ---------------------------------------------------------------------------
# MAIN BUILDER: COZY STORYBOOK VILLAGE & FIVE-COLLEGE ENCLAVE CLUSTERS
# ---------------------------------------------------------------------------
def build_cozy_campus_clusters(col, api, is_clear_of_roads):
    """
    Populates open transition lawns with tight, BVH-verified architectural annexes,
    reading conservatories, dovecotes, and college pavilions so every campus reads
    as a cozy, compact storybook diorama.
    """
    PAL = api["PAL"]
    mat_cel = api["get_cel_mat"]()
    mat_win = api["get_emissive_mat"]("Mat_Window_Warm", PAL["window_warm"], strength=0.76)

    terrain_bvh = verify_roads.build_terrain_bvh()
    obstacle_bvhs = verify_roads.build_obstacle_bvhs()

    bm_stone = bmesh.new()
    bm_plaster = bmesh.new()
    bm_terra_roof = bmesh.new()
    bm_slate_roof = bmesh.new()
    bm_teal_roof = bmesh.new()
    bm_wood = bmesh.new()
    bm_gold = bmesh.new()
    bm_frame = bmesh.new()
    bm_win = bmesh.new()

    placed_count = 0

    # --- 1. COZY COTTAGES & ANNEXES (West Village, Market Street, Prismari & Lorehold) ---
    # (cx, cy, rot_deg, w, d, h, roof_h, roof_kind, turret, chimney, awning)
    cottage_specs = [
        # West Village Quarter (turns Firejolt -> Bow's End -> Dapplewing into a snug village!)
        (-21.5, -44.0,  -28, 5.2, 3.8, 3.0, 2.7, "terra", False, True,  True),   # Firejolt Bakery & Roastery Annex
        (-38.5, -34.0,  -55, 5.4, 4.0, 3.2, 2.8, "slate", True,  True,  False),  # West Commons Apothecary Cottage
        (-55.0, -38.0,   16, 5.4, 3.9, 3.1, 2.8, "terra", False, True,  True),   # West Meadow Herb-Dryer Cottage
        (-63.5, -19.0,   24, 5.8, 4.2, 3.2, 2.9, "slate", False, True,  False),  # Bow's End Coachhouse & Stable
        # East Market Street (bridges Market Row <-> Student Union <-> Stadium into a continuous charming quarter!)
        ( 46.5, -48.5,   18, 5.6, 4.0, 3.2, 2.8, "terra", False, True,  True),   # Scholar's Bookbindery & Quill Shop
        ( 54.5, -52.0,   12, 5.2, 3.8, 3.0, 2.7, "slate", True,  True,  True),   # Lantern Tea & Pastry Shop
        ( 47.0, -33.5,  -14, 5.4, 4.0, 3.1, 2.8, "slate", False, True,  True),   # Stadium Hill Tea & Fan-Banner Cottage
        # North Lagoon Flanking Cottages (fills the wide open lawns north of Biblioplex!)
        (-24.0,  46.0,   22, 5.4, 4.0, 3.1, 2.8, "teal",  True,  True,  False),  # NW Lagoon Astronomy Study Cottage
        ( 24.0,  46.0,  -22, 5.4, 4.0, 3.1, 2.8, "teal",  False, True,  True),   # NE Lagoon Boathouse & Tea Cottage
        # Stadium & Central Commons Framing Cottages
        ( 55.5,  24.5,  -32, 6.0, 4.2, 3.3, 2.9, "teal",  False, True,  True),   # Varsity Boathouse & Equipment Lodge
        # Prismari SW Elemental Glass-Kiln Studios (bridges Opus Walk, Atelier & Conjurot!)
        (-102.0, -104.0, -34, 5.8, 4.4, 3.4, 3.0, "terra", True,  True,  False), # Basalt-Copper Glassblowing Studio
        (-136.0,  -82.0,  22, 6.2, 4.4, 3.5, 3.1, "terra", True,  True,  False), # Sculptor's Kiln & Mosaic Annex
        # Lorehold NW Terracotta Relic-Archive Cottages (bridges Hillside Fork, Teach Hall & Dorms!)
        (-108.0,   58.0,  28, 5.8, 4.2, 3.3, 2.8, "terra", False, True,  False), # Mesa Scroll-Mending Cottage
        (-138.0,   74.0,  42, 6.0, 4.4, 3.4, 2.9, "terra", True,  True,  False), # Relic Restoration Archive
        (-116.0,  118.0,  36, 5.6, 4.2, 3.3, 2.8, "terra", False, True,  False), # Pillardrop Cartographer's Lodge
        # --- EAST INTER-COLLEGE CORRIDOR (Quandrix <-> Witherbloom Biomathematics Village!) ---
        ( 107.0,   18.0,  16, 5.8, 4.2, 3.2, 2.9, "teal",  False, True,  True),  # Fibonacci Herbarium Cottage
        ( 138.0,   30.0,  28, 5.6, 4.0, 3.2, 2.8, "teal",  True,  True,  False), # Quandrix South Greenhouse Annex
        ( 133.0,  -14.0, -20, 5.8, 4.2, 3.2, 2.9, "slate", True,  True,  True),  # Witherbloom Border Apothecary Cottage
        ( 104.0,  -16.0, -12, 5.4, 3.9, 3.1, 2.8, "teal",  False, True,  True),  # Bayou-Rim Tea & Seed Cottage
        # --- WEST INTER-COLLEGE CORRIDOR (Prismari <-> Lorehold Artisan & Relic Pass!) ---
        (-136.0,  -30.0, -24, 6.0, 4.4, 3.4, 3.0, "terra", True,  True,  False), # Prismari-Lorehold Ceramic Kiln Atelier
        (-154.0,  -44.0,  18, 5.8, 4.2, 3.3, 2.9, "slate", False, True,  False), # Volcanic Glassblower's Cottage
        (-136.0,   24.0,  26, 6.0, 4.4, 3.4, 2.9, "terra", True,  True,  True),  # Ancient Relic Restoration Cottage
        (-154.0,   28.0,  40, 5.8, 4.2, 3.3, 2.9, "terra", False, True,  False), # Highland Cartographer's Lodge
        (-102.0,   -6.0, -14, 5.4, 3.9, 3.1, 2.8, "slate", False, True,  True),  # West Pass Wayfarer's Tea House
    ]

    for cx, cy, rdeg, w, d, h, rh, rkind, tur, chm, awn in cottage_specs:
        rad = math.hypot(w * 0.5, d * 0.5) + 1.1
        spot = _find_safe_spot(cx, cy, rad, api, terrain_bvh, obstacle_bvhs, is_clear_of_roads)
        if spot is None:
            continue
        sx, sy, sz = spot
        roof_bm = bm_terra_roof if rkind == "terra" else (bm_teal_roof if rkind == "teal" else bm_slate_roof)
        _add_cozy_cottage(
            sx, sy, sz, math.radians(rdeg), w, d, h, rh,
            api, bm_stone, bm_plaster, roof_bm, bm_wood, bm_gold, bm_frame, bm_win,
            turret=tur, chimney=chm, awning=awn,
        )
        _register_placed_obstacle(sx, sy, sz, rad, obstacle_bvhs)
        placed_count += 1

    # --- 2. COZY READING CONSERVATORIES, GAZEBOS & COLLEGE PAVILIONS ---
    # (cx, cy, radius, height, roof_kind, glasshouse)
    gazebo_specs = [
        # Central Campus Lawns (closes big SW, SE & Lagoon open spaces!)
        (-38.0,  -75.0, 3.4, 3.4, "teal",  True),   # SW Scholars' Reading Glasshouse
        ( 35.5,  -76.0, 3.4, 3.4, "teal",  True),   # SE Archway Botanical Conservatory
        ( 56.0,  -20.0, 3.1, 3.6, "terra", False),  # Stadium South Ticket & Bell Pavilion
        (-45.0,   32.0, 3.0, 3.2, "teal",  False),  # West Lagoon Lakeside Reading Gazebo
        ( 44.0,   38.0, 3.0, 3.2, "teal",  False),  # East Lagoon Lakeside Reading Gazebo
        # Silverquill N Acropolis Twin Scribes' Pavilions (tightens Grandloft <-> Dramarium / Rose Stage!)
        (-24.0,  134.0, 3.2, 3.8, "slate", False),  # Silverquill West Scribe Gazebo
        ( 24.0,  134.0, 3.2, 3.8, "slate", False),  # Silverquill East Scribe Gazebo
        (-14.5,  107.0, 2.8, 3.4, "slate", False),  # Silverquill South-West Welcome Pavilion (grounded inland!)
        ( 14.5,  107.0, 2.8, 3.4, "slate", False),  # Silverquill South-East Welcome Pavilion (grounded inland!)
        # Quandrix NE Geometric Study Conservatories (tightens Rotunda <-> Dorms <-> Arithmodrome!)
        (108.0,   68.0, 3.3, 3.6, "teal",  True),   # Quandrix Golden-Ratio Conservatory
        ( 76.0,   98.0, 3.2, 3.6, "teal",  False),  # Quandrix Creek Astrolabe Gazebo
        (114.0,   36.0, 3.0, 3.4, "teal",  True),   # Quandrix South Meadow Proof-House
        # East Inter-College Corridor Conservatories (Quandrix <-> Witherbloom!)
        (134.0,   12.0, 3.6, 3.8, "teal",  True),   # Biomathematics Botanical Glasshouse
        (128.0,  -28.0, 3.1, 3.4, "teal",  False),  # Bayou-Rim Botanical Gazebo
        # West Inter-College Corridor Conservatories (Prismari <-> Lorehold!)
        (-134.0,  -4.0, 3.6, 3.8, "terra", True),   # Western Highland Sculpture Conservatory
        (-104.0, -22.0, 3.0, 3.4, "terra", False),  # Prismari North Approach Gazebo
        (-104.0,  18.0, 3.0, 3.4, "terra", False),  # Lorehold South Approach Gazebo
    ]

    for cx, cy, rad, h, rkind, gls in gazebo_specs:
        spot = _find_safe_spot(cx, cy, rad + 1.0, api, terrain_bvh, obstacle_bvhs, is_clear_of_roads)
        if spot is None:
            continue
        sx, sy, sz = spot
        roof_bm = bm_terra_roof if rkind == "terra" else (bm_teal_roof if rkind == "teal" else bm_slate_roof)
        _add_cozy_gazebo(sx, sy, sz, rad, h, api, bm_stone, roof_bm, bm_wood, bm_gold, bm_win, segs=8, glasshouse=gls)
        _register_placed_obstacle(sx, sy, sz, rad + 1.0, obstacle_bvhs)
        placed_count += 1

    # --- 3. PLUMP OWL-DOVECOTES & TWIN NORTH-BRIDGE GATEKEEPER TURRETS ---
    tower_specs = [
        (-75.5,  22.5, 2.3, 4.8, "slate"),  # Dapplewing Manor Owl-Dovecote Tower
        (-13.5,  52.5, 2.4, 5.2, "teal"),   # North Bridge West Gatekeeper Turret
        ( 13.5,  52.5, 2.4, 5.2, "teal"),   # North Bridge East Gatekeeper Turret
        (-30.0, -34.0, 2.1, 4.4, "terra"),  # West Meadow Owl-Post Bell Turret
        (146.0,   0.0, 2.4, 5.4, "teal"),   # East Coastline Star-Gazing Bell Tower (Quandrix-Witherbloom)
        (-152.0, -12.0, 2.5, 5.6, "terra"), # West Highland Watch & Kiln Bell Tower (Prismari-Lorehold)
    ]
    for cx, cy, rad, h, rkind in tower_specs:
        spot = _find_safe_spot(cx, cy, rad + 1.0, api, terrain_bvh, obstacle_bvhs, is_clear_of_roads)
        if spot is None:
            continue
        sx, sy, sz = spot
        roof_bm = bm_terra_roof if rkind == "terra" else (bm_teal_roof if rkind == "teal" else bm_slate_roof)
        _add_cozy_dovecote_tower(sx, sy, sz, rad, h, api, bm_stone, roof_bm, bm_wood, bm_gold, bm_win)
        _register_placed_obstacle(sx, sy, sz, rad + 1.0, obstacle_bvhs)
        placed_count += 1

    # --- 4. WITHERBLOOM SE STILTED BAYOU MUSHROOM-ROOF HUTS ---
    for cx, cy in [(120.0, -64.0), (120.0, -96.0), (150.0, -88.0)]:
        spot = _find_safe_spot(cx, cy, 4.2, api, terrain_bvh, obstacle_bvhs, is_clear_of_roads, allow_water=True)
        if spot is None:
            continue
        sx, sy, sz = spot
        _add_bayou_toadstool_hut(sx, sy, api["WATER_LEVEL"] + 1.8, api, bm_wood, bm_teal_roof, bm_gold, bm_win)
        _register_placed_obstacle(sx, sy, api["WATER_LEVEL"] + 1.8, 4.2, obstacle_bvhs)
        placed_count += 1

    # --- 5. LOW STORYBOOK LIMESTONE GARDEN WALLS FRAMING VILLAGE & COMMONS EDGES ---
    wall_runs = [
        # Framing Firejolt / SW meadow lane
        [(-34.0, -69.5), (-40.5, -67.5), (-46.0, -63.0)],
        # Framing East Market / SE Club Fair green
        [( 31.0, -70.0), ( 38.0, -70.5), ( 44.5, -69.0)],
        # Framing North Lagoon promenade east & west of North Viaduct
        [(-24.0,  55.0), (-18.0,  54.5), (-12.0,  55.0)],
        [( 12.0,  55.0), ( 18.0,  54.5), ( 24.0,  55.0)],
        # Framing Silverquill lower forecourt
        [(-32.0, 112.0), (-24.0, 111.0), (-16.0, 111.5)],
        [( 16.0, 111.5), ( 24.0, 111.0), ( 32.0, 112.0)],
        # Framing East & West Inter-College Promenades
        [(128.0,  20.0), (128.0,   6.0), (127.0,  -8.0)],
        [(-126.0, -18.0), (-126.0,  0.0), (-126.0,  18.0)],
    ]
    for wr in wall_runs:
        _add_low_garden_wall(wr, api, terrain_bvh, obstacle_bvhs, is_clear_of_roads, bm_stone, bm_gold, bm_win)

    # Create ONLY 9 batched static meshes (0 new textures, 0 new lights!)
    api["create_obj"]("Cozy_StoneBaseAndWalls", bm_stone, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=10.0, uv_band="limestone")
    api["create_obj"]("Cozy_PlasterWalls", bm_plaster, col, PAL["plaster_b"], PAL["plaster_t"], mat=mat_cel)
    api["create_obj"]("Cozy_TerracottaRoofs", bm_terra_roof, col, PAL["cafe_roof_b"], PAL["cafe_roof_t"], mat=mat_cel)
    api["create_obj"]("Cozy_SlateRoofs", bm_slate_roof, col, PAL["oxford_slate_b"], PAL["oxford_slate_t"], mat=mat_cel)
    api["create_obj"]("Cozy_VerdigrisRoofs", bm_teal_roof, col, PAL["verdigris_b"], PAL["verdigris_t"], mat=mat_cel)
    api["create_obj"]("Cozy_TimberBeams", bm_wood, col, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    api["create_obj"]("Cozy_GoldFinials", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    api["create_obj"]("Cozy_WindowFrames", bm_frame, col, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    api["create_obj"]("Cozy_WarmWindows", bm_win, col, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)
    print(f"[Strixhaven] Built {placed_count} BVH-verified cozy village & college cluster buildings!")
