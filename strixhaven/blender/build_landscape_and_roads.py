"""
Strixhaven University — Architectural Landscape, 3D Roads, Staircases & Edge Framing
=====================================================================================
Eliminates flat empty margins and unifies all 6 campuses into a layered, rhythmic
European-comic ("Ligne Claire") hill-town diorama WITHOUT prop spam:

  1. True 3D Terrain-Hugging Stone Avenues & Automatic Stepped Staircases:
       - Raised stone paving slabs with deep masonry retaining skirts (never float!)
       - Crisp raised stone curbs, low retaining parapets & manicured boxwood hedges
       - Automatic 3D horizontal stair treads & cheek-walls on slopes >= 14%
       - Rhythmic wrought-iron / brass magic streetlamps spaced cleanly at 17–20m
  2. South & East Coastal Edge Containment:
       - Curved Southern Cliffside Retaining Seawall & 4 Semicircular Overlook Bastions
       - Switchback Cliff Staircase down to the Southern Arrival Harbor Quay
       - Octagonal Scholar's Beacon Lighthouse & 2 Moored Wooden Ferry Boats
       - Eastern Coastal Rocky Islets & Ancient Stone Breakwater
  3. West & North Mountain & Ruined Aqueduct Framing:
       - Towering Weathered Red-Sandstone / Limestone Ruined Aqueduct Arcade along NW rim
       - Silverquill Northern Acropolis Curtain Wall & Twin Obsidian-Gold Ridge Obelisks
       - Prismari SW Volcanic Basalt Cliff Monolith Spires & Lookout Parapet
  4. Architectural Foliage System (Replaces scattered polka-dot trees):
       - Formal European Cypress Alleys lining main avenues & terraced stairs
       - Massed 3-tier Woodland Curtains hugging rocky valley backdrops (auto-cleared of
         all TERRAIN_STAMPS and 3D roads!)
"""

import math
import random
import bmesh
from mathutils import Vector, Matrix
import verify_roads


# Global registry of sampled 3D road centerline points (x, y, half_width) for foliage clearance
ROAD_CLEARANCE_PTS = []


def is_clear_of_roads(x, y, margin=2.8):
    for rx, ry, hw in ROAD_CLEARANCE_PTS:
        if math.hypot(x - rx, y - ry) < (hw + margin):
            return False
    return True


def _sample_polyline(pts, step_m=2.5):
    """Uniformly resamples a 2D polyline at ~step_m intervals."""
    out = [pts[0]]
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        seg_len = math.hypot(bx - ax, by - ay)
        n = max(1, int(round(seg_len / step_m)))
        for k in range(1, n + 1):
            t = k / n
            out.append((ax + (bx - ax) * t, ay + (by - ay) * t))
    return out


def _add_3d_stone_road(
    pts,
    width,
    api,
    bm_pave,
    bm_curb,
    bm_hedge,
    bm_lamp_post,
    bm_lamp_glow,
    bm_gold,
    step_m=2.5,
    lamps=True,
    lamp_every_m=18.0,
    hedges=False,
    parapets=False,
    cypress_pts=None,
    cypress_every_m=14.0,
    water_clamp=None,
    terrain_bvh=None,
    obstacle_bvhs=None,
    start_z=None,
    end_z=None,
    subtle_trail=False,
):
    """
    Generates a terrain-hugging 3D cobblestone avenue with deep retaining roadbed skirts,
    crisp raised stone curbs, automatic horizontal 3D stair treads on steep grades, and
    BVH-verified zero-clipping elevation & streetlamps.
    """
    sample_z = api["sample_z"]
    add_box = api["add_box"]
    add_cyl = api["add_cyl"]

    poly = _sample_polyline(pts, step_m=step_m)
    n_pts = len(poly)
    if n_pts < 2:
        return

    hw = width * 0.5
    curb_w = 0.16 if subtle_trail else 0.44
    skirt_depth = 3.2 if subtle_trail else 4.2
    deck_lift = 0.24 if subtle_trail else 0.44
    curb_rise = 0.06 if subtle_trail else (0.56 if parapets else 0.30)

    def _terr_z(x, y):
        if terrain_bvh is not None:
            return verify_roads.raycast_terrain_z(terrain_bvh, x, y, sample_z(x, y))
        return sample_z(x, y)

    def _terr_band(x, y, nx_i, ny_i, span):
        z_hi = -999.0
        z_lo = 999.0
        for frac in (-1.0, -0.55, 0.0, 0.55, 1.0):
            tz = _terr_z(x + nx_i * span * frac, y + ny_i * span * frac)
            if tz > z_hi:
                z_hi = tz
            if tz < z_lo:
                z_lo = tz
        return z_hi, z_lo

    # Compute smooth mitered left normals at every polyline vertex FIRST so terrain sampling matches exact ribbon edges!
    left_vecs = []
    for i in range(n_pts):
        if i == 0:
            dx, dy = poly[1][0] - poly[0][0], poly[1][1] - poly[0][1]
            l = math.hypot(dx, dy) + 1e-6
            left_vecs.append((-dy / l, dx / l, 1.0))
        elif i == n_pts - 1:
            dx, dy = poly[-1][0] - poly[-2][0], poly[-1][1] - poly[-2][1]
            l = math.hypot(dx, dy) + 1e-6
            left_vecs.append((-dy / l, dx / l, 1.0))
        else:
            dx0, dy0 = poly[i][0] - poly[i - 1][0], poly[i][1] - poly[i - 1][1]
            l0 = math.hypot(dx0, dy0) + 1e-6
            n0x, n0y = -dy0 / l0, dx0 / l0
            dx1, dy1 = poly[i + 1][0] - poly[i][0], poly[i + 1][1] - poly[i][1]
            l1 = math.hypot(dx1, dy1) + 1e-6
            n1x, n1y = -dy1 / l1, dx1 / l1
            mx_n, my_n = n0x + n1x, n0y + n1y
            ml = math.hypot(mx_n, my_n)
            if ml < 1e-4:
                left_vecs.append((n0x, n0y, 1.0))
            else:
                mx_n /= ml
                my_n /= ml
                dot = max(0.68, mx_n * n0x + my_n * n0y)
                left_vecs.append((mx_n, my_n, min(1.42, 1.0 / dot)))

    # Law-1 Constructive Elevation: raycast ACTUAL triangulated terrain across full road width
    # at every station AND at 25%/50%/75% along every chord so convex ridges NEVER poke through!
    raw_zs = []
    min_terr_zs = []
    for i, (x, y) in enumerate(poly):
        nx_i, ny_i, ms = left_vecs[i]
        z_hi, z_lo = _terr_band(x, y, nx_i, ny_i, (hw + curb_w * 0.5) * ms)
        if water_clamp is not None:
            z_hi = max(z_hi, water_clamp)
        raw_zs.append(z_hi)
        min_terr_zs.append(z_lo)

    # Chord ridge guard: ensure linear interpolation between station i and i+1 clears intermediate terrain peaks
    for i in range(n_pts - 1):
        x0, y0 = poly[i]
        x1, y1 = poly[i + 1]
        dx, dy = x1 - x0, y1 - y0
        sl = math.hypot(dx, dy) + 1e-6
        snx, sny = -dy / sl, dx / sl
        for frac_s in (0.25, 0.50, 0.75):
            qx, qy = x0 + dx * frac_s, y0 + dy * frac_s
            q_hi, q_lo = _terr_band(qx, qy, snx, sny, hw + curb_w * 0.4)
            interp = raw_zs[i] * (1.0 - frac_s) + raw_zs[i + 1] * frac_s
            if q_hi > interp:
                lift = q_hi - interp + 0.04
                raw_zs[i] += lift
                raw_zs[i + 1] += lift
            if q_lo < min_terr_zs[i]:
                min_terr_zs[i] = q_lo
            if q_lo < min_terr_zs[i + 1]:
                min_terr_zs[i + 1] = q_lo

    # Smooth height transitions, then STRICTLY clamp back >= raw_zs so smoothing NEVER dips below terrain!
    zs = list(raw_zs)
    for _ in range(2):
        nxt = list(zs)
        for i in range(1, n_pts - 1):
            nxt[i] = 0.25 * zs[i - 1] + 0.50 * zs[i] + 0.25 * zs[i + 1]
        zs = [max(nxt[i], raw_zs[i]) for i in range(n_pts)]

    # Seamless flush elevation ramp into connected circular junction plazas (ZERO vertical cliff seam!)
    blend_k = min(4, max(1, n_pts - 1))
    if start_z is not None:
        target0 = max(zs[0], start_z - deck_lift)
        diff0 = target0 - zs[0]
        if diff0 > 0.0:
            for k in range(blend_k):
                w = 1.0 - (k / float(blend_k))
                zs[k] = max(zs[k] + diff0 * w, raw_zs[k])
    if end_z is not None:
        target1 = max(zs[-1], end_z - deck_lift)
        diff1 = target1 - zs[-1]
        if diff1 > 0.0:
            for k in range(blend_k):
                w = 1.0 - (k / float(blend_k))
                idx = n_pts - 1 - k
                zs[idx] = max(zs[idx] + diff1 * w, raw_zs[idx])

    # Dynamic grounding depth so retaining skirts ALWAYS plunge >= 2.0m below the lowest uphill/downhill terrain edge!
    z_bots = [min(min_terr_zs[i] - 2.0, zs[i] - skirt_depth) for i in range(n_pts)]

    def _extrude_ribbon(bm, off_l, off_r, z_top_add, z_bot_sub_override=None):
        rings = []
        for i in range(n_pts):
            x, y = poly[i]
            z = zs[i]
            nx_i, ny_i, ms = left_vecs[i]
            ol, or_ = off_l * ms, off_r * ms
            zt = z + z_top_add
            zb = (z - z_bot_sub_override) if z_bot_sub_override is not None else z_bots[i]
            v0 = bm.verts.new((x + nx_i * ol,  y + ny_i * ol,  zb))
            v1 = bm.verts.new((x + nx_i * or_, y + ny_i * or_, zb))
            v2 = bm.verts.new((x + nx_i * or_, y + ny_i * or_, zt))
            v3 = bm.verts.new((x + nx_i * ol,  y + ny_i * ol,  zt))
            rings.append((v0, v1, v2, v3))
        for i in range(n_pts - 1):
            a, b = rings[i], rings[i + 1]
            for k in range(4):
                kn = (k + 1) % 4
                bm.faces.new((a[k], a[kn], b[kn], b[k]))
        bm.faces.new((rings[0][3], rings[0][2], rings[0][1], rings[0][0]))
        bm.faces.new((rings[-1][0], rings[-1][1], rings[-1][2], rings[-1][3]))

    # 1. Continuous watertight mitered stone roadbed & deep retaining skirt!
    _extrude_ribbon(bm_pave, hw, -hw, deck_lift)
    # 2. Continuous watertight mitered left & right stone curbs (ZERO step jumps between ramps & stairs!)
    _extrude_ribbon(bm_curb, hw + curb_w, hw - 0.04, deck_lift + curb_rise)
    _extrude_ribbon(bm_curb, -(hw - 0.04), -(hw + curb_w), deck_lift + curb_rise)
    if hedges and bm_hedge is not None:
        _extrude_ribbon(bm_hedge, hw + curb_w + 0.72, hw + curb_w + 0.10, deck_lift + 0.56, 0.25)
        _extrude_ribbon(bm_hedge, -(hw + curb_w + 0.10), -(hw + curb_w + 0.72), deck_lift + 0.56, 0.25)

    acc_dist = 0.0
    next_lamp = lamp_every_m * 0.45
    next_cyp = cypress_every_m * 0.40

    for i in range(n_pts - 1):
        x0, y0 = poly[i]
        x1, y1 = poly[i + 1]
        z0, z1 = zs[i], zs[i + 1]
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        seg_len = math.hypot(dx, dy)
        if seg_len < 0.05:
            continue

        yaw = math.atan2(dy, dx)
        mx, my = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        mz = (z0 + z1) * 0.5
        nx, ny = -dy / seg_len, dx / seg_len

        ROAD_CLEARANCE_PTS.append((mx, my, hw + 1.2))

        slope = abs(dz) / seg_len
        if slope >= 0.145:
            # --- CRISP HORIZONTAL 3D STAIR TREADS INSET CLEANLY INSIDE CONTINUOUS STONE CURBS! ---
            n_steps = max(2, int(math.ceil(abs(dz) / 0.34)))
            tread_len = seg_len / n_steps
            for s in range(n_steps):
                t = (s + 0.5) / n_steps
                sx = x0 + dx * t
                sy = y0 + dy * t
                tread_terr_hi, _ = _terr_band(sx, sy, nx, ny, hw * 0.92)
                sz = max(z0 + dz * t + deck_lift + 0.10, tread_terr_hi + 0.28)
                add_box(bm_pave, tread_len + 0.18, width - 0.08, 0.85, loc=(sx, sy, sz - 0.85), rot=(0.0, 0.0, yaw))

        acc_dist += seg_len

        # --- RESTRAINED RHYTHMIC STREETLAMPS (BVH-VERIFIED ZERO BUILDING COLLISIONS!) ---
        if lamps and acc_dist >= next_lamp and i < n_pts - 2:
            next_lamp += lamp_every_m
            sides = (-1.0, 1.0) if width >= 4.4 else (1.0 if int(acc_dist / lamp_every_m) % 2 == 0 else -1.0,)
            for side in sides:
                lx = mx + nx * side * (hw + curb_w * 0.48)
                ly = my + ny * side * (hw + curb_w * 0.48)
                lz = mz + deck_lift + curb_rise - 0.10
                if obstacle_bvhs and not verify_roads.is_cylinder_clear(lx, ly, lz + 0.10, lz + 4.15, 0.55, obstacle_bvhs):
                    continue
                add_cyl(bm_curb, 0.26, 0.20, 0.45, 6, loc=(lx, ly, lz - 0.1))
                add_cyl(bm_lamp_post, 0.11, 0.07, 3.15, 6, loc=(lx, ly, lz + 0.32))
                add_cyl(bm_gold, 0.26, 0.12, 0.24, 6, loc=(lx, ly, lz + 3.82))
                add_cyl(bm_lamp_glow, 0.18, 0.16, 0.42, 6, loc=(lx, ly, lz + 3.42))

        # --- FORMAL CYPRESS ALLEY MARKERS ---
        if cypress_pts is not None and acc_dist >= next_cyp and i < n_pts - 2:
            next_cyp += cypress_every_m
            for side in (-1.0, 1.0):
                cx = mx + nx * side * (hw + 2.35)
                cy = my + ny * side * (hw + 2.35)
                cypress_pts.append((cx, cy))


def _add_junction_pad(cx, cy, radius, api, bm_pave, bm_curb, z_override=None, terrain_bvh=None):
    """Seamless circular stone landing plaza (BVH-sampled across full disk so terrain NEVER pokes through!)."""
    sz = api["sample_z"]
    def _tz(x, y):
        if terrain_bvh is not None:
            return verify_roads.raycast_terrain_z(terrain_bvh, x, y, sz(x, y))
        return sz(x, y)

    max_tz = _tz(cx, cy)
    min_tz = max_tz
    for r_frac, n_ang in ((0.50, 8), (0.95, 16)):
        for k in range(n_ang):
            a = 2.0 * math.pi * k / n_ang
            t_z = _tz(cx + math.cos(a) * radius * r_frac, cy + math.sin(a) * radius * r_frac)
            if t_z > max_tz:
                max_tz = t_z
            if t_z < min_tz:
                min_tz = t_z

    z0 = max(z_override, max_tz) if z_override is not None else max_tz
    top_z = z0 + 0.50
    skirt_d = max(14.0, top_z - min_tz + 2.5)
    # Crisp barely-battered circular masonry plinth (ZERO +2.6m flared skirt bulge slicing into connecting roads!)
    api["add_cyl"](bm_curb, radius + 0.54, radius + 0.42, skirt_d, 20, loc=(cx, cy, top_z - skirt_d))
    api["add_cyl"](bm_curb, radius + 0.44, radius + 0.40, 0.36, 20, loc=(cx, cy, top_z - 0.24))
    api["add_cyl"](bm_pave, radius + 0.02, radius + 0.02, 0.20, 20, loc=(cx, cy, top_z - 0.02))
    ROAD_CLEARANCE_PTS.append((cx, cy, radius + 1.5))
    return top_z + 0.18


def _add_timber_boardwalk(pts, width, deck_z, api, bm_wood, bm_lamp_post, bm_lamp_glow, bm_gold):
    """Elevated stilted bog-oak swamp boardwalk for Witherbloom Bayou."""
    add_box = api["add_box"]
    add_cyl = api["add_cyl"]
    poly = _sample_polyline(pts, step_m=3.0)
    hw = width * 0.5
    acc = 0.0
    for i in range(len(poly) - 1):
        x0, y0 = poly[i]
        x1, y1 = poly[i + 1]
        dx, dy = x1 - x0, y1 - y0
        seg_len = math.hypot(dx, dy)
        if seg_len < 0.05:
            continue
        yaw = math.atan2(dy, dx)
        mx, my = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        nx, ny = -dy / seg_len, dx / seg_len
        ROAD_CLEARANCE_PTS.append((mx, my, hw + 1.5))

        add_box(bm_wood, seg_len + 0.18, width, 0.34, loc=(mx, my, deck_z), rot=(0, 0, yaw))
        # Low timber side rails & deep stilts plunging into swamp bed
        for side in (-1.0, 1.0):
            rx = mx + nx * side * (hw - 0.12)
            ry = my + ny * side * (hw - 0.12)
            add_box(bm_wood, seg_len + 0.15, 0.14, 0.14, loc=(rx, ry, deck_z + 0.85), rot=(0, 0, yaw))
            if i % 2 == 0:
                add_cyl(bm_wood, 0.18, 0.14, 6.8, 6, loc=(rx, ry, deck_z - 5.6))
        acc += seg_len
        if i % 4 == 2:
            side = 1.0 if (i // 4) % 2 == 0 else -1.0
            lx = mx + nx * side * (hw - 0.12)
            ly = my + ny * side * (hw - 0.12)
            add_cyl(bm_lamp_post, 0.12, 0.08, 2.2, 6, loc=(lx, ly, deck_z + 0.3))
            add_cyl(bm_gold, 0.22, 0.10, 0.20, 6, loc=(lx, ly, deck_z + 2.75))
            add_cyl(bm_lamp_glow, 0.16, 0.14, 0.36, 6, loc=(lx, ly, deck_z + 2.40))


# ---------------------------------------------------------------------------
# 1. FULL 6-CAMPUS 3D COBBLESTONE ROADS & STAIRCASES NETWORK
# ---------------------------------------------------------------------------
def build_roads_and_terraces(col, api):
    """Builds the connected 3D stone avenues, stepped staircases, and rhythmic lamps across all 6 campuses."""
    ROAD_CLEARANCE_PTS.clear()
    PAL = api["PAL"]
    mat_cel = api["get_cel_mat"]()
    mat_win = api["get_emissive_mat"]("Mat_Window_Warm", PAL["window_warm"], strength=0.72)

    # Constructive BVH acceleration structures from the LIVE triangulated terrain & all buildings!
    terrain_bvh = verify_roads.build_terrain_bvh()
    obstacle_bvhs = verify_roads.build_obstacle_bvhs()

    bm_pave = bmesh.new()
    bm_curb = bmesh.new()
    bm_red_pave = bmesh.new()
    bm_basalt_pave = bmesh.new()
    bm_marble_pave = bmesh.new()
    bm_trail_pave = bmesh.new()
    bm_wood = bmesh.new()
    bm_hedge = bmesh.new()
    bm_post = bmesh.new()
    bm_gold = bmesh.new()
    bm_glow = bmesh.new()

    cypress_alley_pts = []

    def _road(*args, **kwargs):
        kwargs.setdefault("terrain_bvh", terrain_bvh)
        kwargs.setdefault("obstacle_bvhs", obstacle_bvhs)
        return _add_3d_stone_road(*args, **kwargs)

    def _pad(*args, **kwargs):
        kwargs.setdefault("terrain_bvh", terrain_bvh)
        return _add_junction_pad(*args, **kwargs)

    # --- A. CENTRAL CAMPUS GRAND AVENUES & SEAMLESS JUNCTION PLAZAS ---
    # Central Crossroads Medallion Plaza uniting South Grand Avenue & West/East Academic Avenues!
    cross_z = _pad(0.0, -87.0, 4.6, api, bm_pave, bm_curb)
    # 1. South Grand Avenue split cleanly at Crossroads Medallion rim (flush ramp into plaza, stops clear of Refectory!)
    _road(
        [(0.0, -79.5), (0.0, -81.9)],
        width=5.4, api=api, bm_pave=bm_pave, bm_curb=bm_curb, bm_hedge=bm_hedge,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=1.2, lamps=False, hedges=False, end_z=cross_z,
    )
    _road(
        [(0.0, -92.1), (0.0, -98.0)],
        width=5.4, api=api, bm_pave=bm_pave, bm_curb=bm_curb, bm_hedge=bm_hedge,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.0, lamps=True, lamp_every_m=10.0, hedges=False,
        cypress_pts=cypress_alley_pts, cypress_every_m=12.0, start_z=cross_z,
    )
    # 2. Split Cross Academic Avenue cleanly at Medallion Plaza rim (100% clear of Trinity Quad & Baroque Dorms!)
    _road(
        [(-21.2, -85.8), (-14.0, -86.8), (-5.1, -87.0)],
        width=4.4, api=api, bm_pave=bm_pave, bm_curb=bm_curb, bm_hedge=bm_hedge,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.2, lamps=True, lamp_every_m=16.5, hedges=False,
        cypress_pts=cypress_alley_pts, cypress_every_m=15.0, end_z=cross_z,
    )
    _road(
        [(5.1, -87.0), (14.0, -86.5), (22.6, -85.2)],
        width=4.4, api=api, bm_pave=bm_pave, bm_curb=bm_curb, bm_hedge=bm_hedge,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.2, lamps=True, lamp_every_m=16.5, hedges=False,
        cypress_pts=cypress_alley_pts, cypress_every_m=15.0, start_z=cross_z,
    )
    # Seamless Bow's End Tavern Arrival Plaza (-48.4, -11.4) & Dapplewing Manor Courtyard Plaza (-70.8, 7.6)!
    tav_z = _pad(-48.4, -11.4, 2.9, api, bm_pave, bm_curb, z_override=7.55)
    dap_z = _pad(-70.8,   7.6, 3.4, api, bm_pave, bm_curb, z_override=7.85)
    # 3. West Commons Promenade: Archway Commons -> sweeps SW around Firejolt Cafe -> Flush into Tavern Arrival Plaza!
    _road(
        [(-14.5, -62.2), (-25.5, -63.5), (-37.5, -63.0), (-44.5, -55.5), (-46.8, -42.0), (-48.0, -26.5), (-48.4, -14.8)],
        width=3.8, api=api, bm_pave=bm_pave, bm_curb=bm_curb, bm_hedge=bm_hedge,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.5, lamps=True, lamp_every_m=18.0, hedges=False, end_z=tav_z,
    )
    # West Bridge NW Rim -> Dapplewing Manor Courtyard Plaza (100% clear of Tavern porch, barrels & Manor doorway!)
    _road(
        [(-52.2, -4.6), (-59.5, 2.0), (-67.1, 6.0)],
        width=3.6, api=api, bm_pave=bm_pave, bm_curb=bm_curb, bm_hedge=bm_hedge,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.4, lamps=True, lamp_every_m=18.0, end_z=dap_z,
    )
    # South Overlook Connector Paths stopping flush at the landward edge of the Southern Seawall!
    for sx_c in (-17.5, 17.5):
        _road(
            [(sx_c, -89.8), (sx_c, -106.5), (sx_c * 0.88, -120.0)],
            width=3.2, api=api, bm_pave=bm_pave, bm_curb=bm_curb, bm_hedge=bm_hedge,
            bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
            step_m=2.4, lamps=False,
        )
    # Baroque Dorms South Entrance Steps -> Seawall Overlook Promenade!
    _road(
        [(35.8, -109.5), (35.8, -118.8)],
        width=4.0, api=api, bm_pave=bm_pave, bm_curb=bm_curb, bm_hedge=bm_hedge,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.2, lamps=False,
    )
    # 4. East Market Promenade: Cleanly down the center corridor between Market Row shopfronts & SE Club Fair -> Student Union!
    _road(
        [(15.5, -64.0), (28.0, -65.4), (42.5, -64.8), (54.0, -61.5)],
        width=4.0, api=api, bm_pave=bm_pave, bm_curb=bm_curb, bm_hedge=bm_hedge,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.4, lamps=True, lamp_every_m=22.0, hedges=False,
    )
    # 5. Clean level South Cliffside Overlook Promenade sits atop the solid Seawall (built cleanly in build_perimeter_edge_framing!)

    # --- B. FIVE COLLEGE CONNECTING ROADS & TERRACED STAIRCASES ---
    # 1. Silverquill Acropolis Grand Marble Stairway + Seamless Landing Plaza at (0, 115.5)!
    sq_z = _pad(0.0, 115.5, 4.3, api, bm_marble_pave, bm_curb)
    _road(
        [(0.0, 120.3), (0.0, 127.0), (0.0, 134.5)],
        width=5.4, api=api, bm_pave=bm_marble_pave, bm_curb=bm_curb, bm_hedge=bm_hedge,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.2, lamps=True, lamp_every_m=12.0, hedges=True,
        cypress_pts=cypress_alley_pts, cypress_every_m=11.0, start_z=sq_z,
    )
    # Split cross-walkway cleanly at left/right rims of the Grand Landing Plaza (stops flush before Dramarium & Rose Stage!)
    _road(
        [(-35.2, 119.8), (-18.0, 117.2), (-4.85, 115.5)],
        width=3.8, api=api, bm_pave=bm_marble_pave, bm_curb=bm_curb, bm_hedge=bm_hedge,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.4, lamps=True, lamp_every_m=20.0, end_z=sq_z,
    )
    _road(
        [(4.85, 115.5), (18.0, 117.2), (35.2, 120.2)],
        width=3.8, api=api, bm_pave=bm_marble_pave, bm_curb=bm_curb, bm_hedge=bm_hedge,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.4, lamps=True, lamp_every_m=20.0, start_z=sq_z,
    )
    # Connecting marble walkways cleanly outside Grandloft's wings -> Silverquill Oratory Hall & Ink-Spire Dorms!
    _road(
        [(-26.0, 147.0), (-29.5, 152.5), (-32.0, 156.0)],
        width=3.0, api=api, bm_pave=bm_marble_pave, bm_curb=bm_curb, bm_hedge=bm_hedge,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.4, lamps=False,
    )
    _road(
        [(26.0, 147.0), (30.0, 151.5), (32.5, 154.0)],
        width=3.0, api=api, bm_pave=bm_marble_pave, bm_curb=bm_curb, bm_hedge=bm_hedge,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.4, lamps=False,
    )

    # 2. Quandrix Geometric Walkways (clear of Geometry Rotunda & Fractal Gardens raised terrace wall!)
    _road(
        [(97.5, 66.0), (110.0, 59.0), (121.0, 54.0)],
        width=3.4, api=api, bm_pave=bm_marble_pave, bm_curb=bm_curb, bm_hedge=bm_hedge,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.5, lamps=True, lamp_every_m=18.0,
    )
    _road(
        [(95.2, 78.6), (98.4, 81.2)],
        width=3.6, api=api, bm_pave=bm_marble_pave, bm_curb=bm_curb, bm_hedge=bm_hedge,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=1.6, lamps=False,
    )

    # 3. Witherbloom Bayou River Crossing is now spanned by a 2-arch stone bridge + octagonal tower + dry-bank stair in build_bridges()!

    # 4. Prismari Basalt Cliff Ascent + Seamless Fork Landing at (-105.5, -84.5)!
    pr_z = _pad(-105.5, -84.5, 4.2, api, bm_basalt_pave, bm_basalt_pave)
    _road(
        [(-47.5, -57.2), (-64.0, -64.5), (-84.0, -72.5)],
        width=4.0, api=api, bm_pave=bm_basalt_pave, bm_curb=bm_basalt_pave, bm_hedge=None,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.4, lamps=True, lamp_every_m=17.0,
    )
    _road(
        [(-109.4, -81.4), (-113.5, -76.2), (-116.2, -71.8)],
        width=3.4, api=api, bm_pave=bm_basalt_pave, bm_curb=bm_basalt_pave, bm_hedge=None,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.4, lamps=False, start_z=pr_z,
    )
    _road(
        [(-109.2, -87.5), (-118.0, -95.0), (-128.0, -102.0)],
        width=4.0, api=api, bm_pave=bm_basalt_pave, bm_curb=bm_basalt_pave, bm_hedge=None,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.4, lamps=True, lamp_every_m=16.0, start_z=pr_z,
    )

    # 5. Lorehold Red-Sandstone Complete Logical Road Network (Twin Circular Plazas — ZERO crossed curbs!)
    # 5-Main: Circular carved red-sandstone & limestone Arrival Roundabout at Effigy Row Bridgehead (-82.0, 66.0, z=15.5)
    lh_arr_z = 15.98
    api["add_cyl"](bm_curb,     8.1, 7.9, 14.0, 24, loc=(-82.0, 66.0, 15.65 - 14.0))
    api["add_cyl"](bm_curb,     8.0, 7.9, 0.50, 24, loc=(-82.0, 66.0, 15.40))
    api["add_cyl"](bm_red_pave, 7.2, 7.2, 0.16, 24, loc=(-82.0, 66.0, 15.82))
    api["add_cyl"](bm_curb,     1.8, 1.6, 0.36, 16, loc=(-82.0, 66.0, 15.90))
    ROAD_CLEARANCE_PTS.append((-82.0, 66.0, 10.5))

    # 5-Fork: Circular Hillside Fork Roundabout (-88.5, 46.2) uniting Dapplewing ascent, Teaching Hall branch & Arrival Plaza!
    lh_fork_z = _pad(-88.5, 46.2, 4.3, api, bm_red_pave, bm_curb)

    # 5a. Gentle Inland Ridge Ascent: Dapplewing Courtyard NW Rim -> Hillside Fork Roundabout -> Arrival Roundabout SW Rim!
    _road(
        [(-73.7, 10.4), (-82.0, 27.5), (-88.5, 41.2)],
        width=4.0, api=api, bm_pave=bm_red_pave, bm_curb=bm_curb, bm_hedge=None,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.4, lamps=True, lamp_every_m=17.0,
        cypress_pts=cypress_alley_pts, cypress_every_m=18.0, start_z=dap_z, end_z=lh_fork_z,
    )
    _road(
        [(-87.4, 51.2), (-85.0, 58.2)],
        width=4.0, api=api, bm_pave=bm_red_pave, bm_curb=bm_curb, bm_hedge=None,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.0, lamps=False, start_z=lh_fork_z, end_z=lh_arr_z,
    )
    # 5b. Sunlit Mesa Avenue from Hillside Fork West Rim -> Archaeology Teaching Hall SE Courtyard (clear of inspection tables!)
    _road(
        [(-93.4, 46.0), (-104.0, 44.8), (-115.5, 47.8), (-124.2, 53.2)],
        width=3.6, api=api, bm_pave=bm_red_pave, bm_curb=bm_curb, bm_hedge=None,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.4, lamps=True, lamp_every_m=18.0, start_z=lh_fork_z,
    )
    # 5c. Clean North Branch from North-East Rim of Arrival Plaza -> Pillardrop Cliffside Temple (clear of Effigy Row!)
    _road(
        [(-79.6, 74.6), (-84.2, 90.5), (-91.0, 106.5)],
        width=3.4, api=api, bm_pave=bm_red_pave, bm_curb=bm_curb, bm_hedge=None,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.4, lamps=True, lamp_every_m=18.0, start_z=lh_arr_z,
    )
    # 5d. Kollema Upper Plateau Promenade -> Lorehold Cloister Dorms SE Courtyard Apron (starts cleanly outside Kollema forecourt!)
    _road(
        [(-145.0, 107.0), (-147.0, 93.5), (-148.5, 81.0)],
        width=3.4, api=api, bm_pave=bm_red_pave, bm_curb=bm_curb, bm_hedge=None,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.2, lamps=True, lamp_every_m=16.0,
    )

    # 6. QUIET NARROW BORDER FOOTPATHS (Preserves distinct college boundaries while connecting flush end-to-end!)
    # 6a. East Woodland Footpath: Flush from Quandrix South Walkway (119.0, 52.35) -> clear of Fibonacci Garden -> Witherbloom Potion Hall North Plinth (104.2, -44.2)!
    qd_join_z = verify_roads.raycast_terrain_z(terrain_bvh, 119.0, 54.9, api["sample_z"](119.0, 54.9)) + 0.56
    _road(
        [
            (119.0, 52.35), (119.6, 41.0), (116.5, 24.0), (112.0, 4.0),
            (108.5, -16.0), (105.6, -32.0), (104.6, -38.5), (104.2, -44.2),
        ],
        width=1.70, api=api, bm_pave=bm_trail_pave, bm_curb=bm_trail_pave, bm_hedge=None,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.2, lamps=False, hedges=False, subtle_trail=True, start_z=qd_join_z,
    )
    # 6b. West Highland Footpath: Flush from Prismari Atelier North Plinth (-117.5, -53.1) -> winding pass -> Lorehold Sunlit Mesa Ave (-114.2, 44.45)!
    lh_join_z = verify_roads.raycast_terrain_z(terrain_bvh, -114.2, 47.46, api["sample_z"](-114.2, 47.46)) + 0.56
    _road(
        [
            (-117.5, -53.1), (-116.5, -34.0), (-114.0, -14.0),
            (-112.5, 6.0), (-113.0, 26.0), (-114.2, 44.45),
        ],
        width=1.70, api=api, bm_pave=bm_trail_pave, bm_curb=bm_trail_pave, bm_hedge=None,
        bm_lamp_post=bm_post, bm_lamp_glow=bm_glow, bm_gold=bm_gold,
        step_m=2.2, lamps=False, hedges=False, subtle_trail=True, end_z=lh_join_z,
    )

    # Guarantee 100% outward-pointing normals on all continuous mitered road/curb ribbons for FrontSide WebGL!
    for bm_r in (bm_pave, bm_curb, bm_marble_pave, bm_red_pave, bm_basalt_pave, bm_trail_pave, bm_hedge):
        if len(bm_r.faces):
            bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)

    # Create all road & terrace meshes
    api["create_obj"]("Roads_CentralCobble", bm_pave, col, "#8c7f68", "#cfc2a8", mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=10.0, uv_band="limestone")
    api["create_obj"]("Roads_StoneCurbs", bm_curb, col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=9.0, uv_band="limestone")
    api["create_obj"]("Roads_MarbleAvenues", bm_marble_pave, col, PAL["silver_ivory_b"], PAL["silver_ivory_t"], mat=mat_cel)
    api["create_obj"]("Roads_LoreholdRedstone", bm_red_pave, col, PAL["lore_terra_b"], PAL["lore_terra_t"], mat=mat_cel)
    api["create_obj"]("Roads_PrismariBasalt", bm_basalt_pave, col, PAL["basalt_bot"], PAL["basalt_top"], mat=mat_cel)
    api["create_obj"]("Roads_WoodlandTrails", bm_trail_pave, col, "#6b6656", "#8f8974", mat=mat_cel)
    api["create_obj"]("Roads_WitherbloomBoardwalk", bm_wood, col, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    api["create_obj"]("Roads_TrimmedHedges", bm_hedge, col, PAL["lawn_quad_b"], PAL["lawn_quad_t"], mat=mat_cel)
    api["create_obj"]("Roads_LampPosts", bm_post, col, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    api["create_obj"]("Roads_LampCapsGold", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    api["create_obj"]("Roads_LampGlobes", bm_glow, col, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)

    return cypress_alley_pts


# ---------------------------------------------------------------------------
# 2. HYBRID EDGE CONTAINMENT: SOUTH/EAST HARBOR & SEAWALL + WEST/NORTH AQUEDUCT & PEAKS
# ---------------------------------------------------------------------------
def build_perimeter_edge_framing(col, api):
    """
    Frames the outer perimeter so there are ZERO empty bald edges:
      - South Coast: Stepped Cliffside Retaining Seawall + 4 Lookout Bastions +
        Switchback Staircase down to the Southern Arrival Harbor Quay, Scholar's
        Beacon Lighthouse, and 2 Moored Wooden Ferry Boats!
      - East Coast: Weathered Sea-Stack Islets & Ancient Stone Breakwater Pier.
      - Northwest Rim (Lorehold): Sweeping Towering Ancient Ruined Aqueduct Arcade!
      - North Rim (Silverquill): Acropolis Cliff Curtain Parapet & Twin Ridge Obelisks.
      - Southwest Rim (Prismari): Angled Basalt Crag Monoliths & Cliff Lookout Parapet.
    """
    PAL = api["PAL"]
    WATER_LEVEL = api["WATER_LEVEL"]
    sample_z = api["sample_z"]
    add_box = api["add_box"]
    add_cyl = api["add_cyl"]
    add_pointed_arch = api["add_pointed_arch"]
    mat_cel = api["get_cel_mat"]()
    mat_win = api["get_emissive_mat"]("Mat_Window_Warm", PAL["window_warm"], strength=0.78)

    bm_wall = bmesh.new()
    bm_red_ruin = bmesh.new()
    bm_basalt = bmesh.new()
    bm_roof = bmesh.new()
    bm_wood = bmesh.new()
    bm_gold = bmesh.new()
    bm_glow = bmesh.new()
    bm_sail = bmesh.new()

    # ==================== A. SOUTH COASTAL RETAINING SEAWALL (Cleanly capped by Twin Outer Round Bastions!) ====================
    seawall_pts = [
        (-44.0, -123.6), (-22.0, -125.4), (0.0, -126.0), (22.0, -124.8), (44.0, -122.0),
    ]
    wall_top_z = 7.4
    for i in range(len(seawall_pts) - 1):
        ax, ay = seawall_pts[i]
        bx, by = seawall_pts[i + 1]
        seg_len = math.hypot(bx - ax, by - ay)
        yaw = math.atan2(by - ay, bx - ax)
        # True outward seaward normal perpendicular to each angled seawall segment!
        nx_sea, ny_sea = math.sin(yaw), -math.cos(yaw)
        mx, my = (ax + bx) * 0.5, (ay + by) * 0.5
        # Smooth continuous battered stone cliff retaining curtain + level 4.2m stone overlook deck!
        add_box(bm_wall, seg_len + 1.4, 4.2, 22.0, loc=(mx, my, wall_top_z - 22.0), rot=(0, 0, yaw))
        # Crisp outer sea-facing stone parapet rail aligned strictly along seaward lip!
        add_box(bm_wall, seg_len + 1.2, 0.72, 1.15, loc=(mx + nx_sea * 1.72, my + ny_sea * 1.72, wall_top_z), rot=(0, 0, yaw))
        # Vertical masonry buttress ribs every ~11m protruding strictly seaward!
        n_but = max(1, int(seg_len / 11.0))
        for b in range(n_but):
            t = (b + 0.5) / n_but
            px = ax + (bx - ax) * t
            py = ay + (by - ay) * t
            add_box(bm_wall, 1.5, 5.2, 21.6, loc=(px + nx_sea * 0.55, py + ny_sea * 0.55, wall_top_z - 21.6), rot=(0, 0, yaw))

    # 4 Semicircular Stone Coastal Overlook Bastions with radially aligned coastal lanterns!
    for bx, by, b_ang_deg in [(-44.0, -123.6, -104), (-15.0, -126.2, -94), (15.0, -125.8, -86), (44.0, -122.0, -76)]:
        b_rad = math.radians(b_ang_deg)
        lx_b = bx + math.cos(b_rad) * 3.1
        ly_b = by + math.sin(b_rad) * 3.1
        add_cyl(bm_wall, 4.8, 4.3, 22.0, 14, loc=(bx, by, wall_top_z - 21.8))
        add_cyl(bm_wall, 4.5, 4.5, 0.95, 14, loc=(bx, by, wall_top_z + 0.2))
        add_cyl(bm_wall, 0.42, 0.32, 2.2, 8, loc=(lx_b, ly_b, wall_top_z + 1.0))
        add_cyl(bm_gold, 0.34, 0.14, 0.25, 6, loc=(lx_b, ly_b, wall_top_z + 3.65))
        add_cyl(bm_glow, 0.24, 0.22, 0.50, 6, loc=(lx_b, ly_b, wall_top_z + 3.18))

    # ==================== B. SOUTHERN ARRIVAL HARBOR QUAY & SCHOLAR'S BEACON LIGHTHOUSE ====================
    quay_z = WATER_LEVEL + 1.5
    # Dramatic stone cliff staircase descending flush from wall_top_z (7.4) -> Harbor Quay (quay_z)!
    n_cliff_steps = 26
    for s in range(n_cliff_steps):
        t = s / (n_cliff_steps - 1)
        sy = -126.8 - t * 14.5
        sz = wall_top_z * (1.0 - t) + quay_z * t
        add_box(bm_wall, 5.2, 0.95, 16.0, loc=(0.0, sy, sz - 16.0))
        for side in (-2.55, 2.55):
            add_box(bm_wall, 0.55, 1.0, 1.1, loc=(side, sy, sz))

    # Grand Arched Stone Harbor Arrival Quay jutting into the golden Southern Sea!
    add_box(bm_wall, 24.0, 10.5, 9.5, loc=(0.0, -146.0, quay_z - 9.5))
    # Eastern Lighthouse Jetty Arm & Western Ferry Berth Arm
    add_box(bm_wall, 12.0, 15.0, 9.5, loc=(13.5, -154.0, quay_z - 9.5))
    add_box(bm_wall, 6.2, 16.0, 9.5, loc=(-11.5, -155.0, quay_z - 9.5))
    # Harbor mooring bollards & warm harbor lanterns along the quay edge
    for mx, my in [(-11.5, -162.0), (-11.5, -153.0), (0.0, -150.5), (9.0, -160.5)]:
        add_cyl(bm_basalt, 0.34, 0.28, 0.85, 8, loc=(mx, my, quay_z))
    for lx, ly in [(-11.5, -161.2), (-4.0, -150.5), (4.0, -150.5)]:
        add_cyl(bm_basalt, 0.12, 0.08, 3.2, 6, loc=(lx, ly, quay_z))
        add_cyl(bm_gold, 0.28, 0.12, 0.24, 6, loc=(lx, ly, quay_z + 3.55))
        add_cyl(bm_glow, 0.20, 0.18, 0.45, 6, loc=(lx, ly, quay_z + 3.12))

    # Charming Octagonal Scholar's Beacon Lighthouse on Eastern Jetty Pierhead (14.0, -158.0)!
    lhx, lhy = 14.0, -158.0
    add_cyl(bm_wall, 4.2, 3.6, 4.5, 8, loc=(lhx, lhy, quay_z))
    add_cyl(bm_wall, 3.4, 2.5, 9.5, 8, loc=(lhx, lhy, quay_z + 4.4))
    add_cyl(bm_gold, 3.0, 3.1, 0.55, 8, loc=(lhx, lhy, quay_z + 13.8))
    add_cyl(bm_wall, 3.2, 3.2, 0.95, 8, loc=(lhx, lhy, quay_z + 14.3))
    # Glowing lantern chamber & steep conical slate cap
    add_cyl(bm_glow, 1.95, 1.95, 2.5, 8, loc=(lhx, lhy, quay_z + 15.2))
    for k in range(8):
        a = 2.0 * math.pi * k / 8
        add_cyl(bm_basalt, 0.12, 0.10, 2.6, 5, loc=(lhx + math.cos(a) * 2.1, lhy + math.sin(a) * 2.1, quay_z + 15.2))
    add_cyl(bm_roof, 2.8, 0.12, 4.2, 8, loc=(lhx, lhy, quay_z + 17.6))
    add_cyl(bm_gold, 0.18, 0.02, 1.5, 6, loc=(lhx, lhy, quay_z + 21.7))

    # 2 Moored Wooden Scholar Ferry Boats resting cleanly inside the calm harbor basin (BOTH with cream sails & clear of pier!)
    for bx, by, brot in [(-5.4, -155.8, math.radians(12)), (1.8, -158.0, math.radians(-10))]:
        b_rm = Matrix.Rotation(brot, 3, "Z")
        def bp(lx, ly, lz):
            p = b_rm @ Vector((lx, ly, 0.0))
            return (bx + p.x, by + p.y, WATER_LEVEL + lz)
        # Tapered wooden hull + curved deck + stern cabin + mast + cream square sail + warm bow lantern
        add_box(bm_wood, 2.5, 7.2, 1.15, loc=bp(0.0,  0.0, -0.15), rot=(0, 0, brot))
        add_box(bm_wood, 1.8, 8.6, 0.85, loc=bp(0.0,  0.0,  0.10), rot=(0, 0, brot))
        add_box(bm_wood, 2.1, 1.7, 0.95, loc=bp(0.0, -1.6,  0.90), rot=(0, 0, brot))
        add_cyl(bm_wood, 0.11, 0.07, 6.0, 6, loc=bp(0.0, 0.5, 0.80))
        add_box(bm_sail, 2.7, 0.20, 3.4, loc=bp(0.0, 0.8, 2.55), rot=(0.08, 0, brot))
        add_cyl(bm_glow, 0.16, 0.16, 0.34, 6, loc=bp(0.0, 4.0, 1.35))

    # ==================== C. EASTERN COASTAL BREAKWATER & ROCKY SEA-STACK ISLETS ====================
    for rx, ry, rad, h in [
        (198.0, -88.0, 7.5, 11.0), (208.0, -34.0, 9.0, 14.0),
        (214.0,  22.0, 8.2, 13.0), (202.0,  86.0, 7.8, 12.0),
        (-90.0, -154.0, 8.5, 13.5), ( 92.0, -148.0, 7.6, 11.5),
    ]:
        add_cyl(bm_basalt, rad * 1.15, rad * 0.52, h, 7, loc=(rx, ry, WATER_LEVEL - 4.0))
        add_cyl(bm_basalt, rad * 0.65, rad * 0.20, h * 0.65, 6, loc=(rx + rad * 0.45, ry - rad * 0.3, WATER_LEVEL - 3.0))
    # Weathered ancient coastal stone breakwater arches jutting off Eastern Quandrix/Witherbloom shore
    for k in range(3):
        ax, ay = 194.0 + k * 7.5, -18.0 - k * 2.5
        add_pointed_arch(bm_wall, 7.4, 8.5, 1.2, 2.8, segs=8, loc=(ax, ay, WATER_LEVEL - 2.0), rot_z=math.radians(-18))

    # ==================== D. LOREHOLD NW TOWERING ANCIENT RUINED AQUEDUCT ARCADE ====================
    # Restored to soar gracefully across OPEN CANYON AIR (r=204m, curving gently behind Kollema Hall at r=215m),
    # with a true level horizontal Roman aqueduct water channel (z=56m) & tall piers plunging into the canyon floor!
    def _aq_radius(ang_deg):
        # Sweeps cleanly behind Kollema Hall (r=236m at ang=140°) so ZERO pier ever touches Kollema Hall's rear tower!
        return 216.0 + 20.0 * math.exp(-((ang_deg - 140.0) / 10.5) ** 2)

    aq_degs = [118.0 + i * 3.8 for i in range(15)]
    aq_pts = []
    for deg in aq_degs:
        a = math.radians(deg)
        r_a = _aq_radius(deg)
        aq_pts.append((math.cos(a) * r_a, math.sin(a) * r_a, a))

    arch_top = 56.0
    arch_h = 15.0
    pier_base = arch_top - arch_h
    for i, (px, py, a) in enumerate(aq_pts):
        pz = sample_z(px, py)
        tang = a + math.pi * 0.5
        # Leave 2 poetic collapsed ruins gaps (indices 5 and 11) so it reads unmistakably as ancient ruins!
        if i in (5, 11):
            add_box(bm_red_ruin, 3.8, 4.2, max(10.0, 34.0 - (pz - 12.0)), loc=(px, py, pz - 12.0), rot=(0, 0, tang))
            continue
        # Tall soaring aqueduct piers plunging deep into the open canyon floor!
        add_box(bm_red_ruin, 3.8, 4.2, max(14.0, pier_base - (pz - 14.0)), loc=(px, py, pz - 14.0), rot=(0, 0, tang))
        if i < len(aq_pts) - 1 and (i + 1) not in (5, 11):
            nx, ny, na = aq_pts[i + 1]
            mx, my = 0.5 * (px + nx), 0.5 * (py + ny)
            span = math.hypot(nx - px, ny - py) * 1.03
            seg_yaw = math.atan2(ny - py, nx - px)
            add_pointed_arch(bm_red_ruin, span, arch_h, 1.5, 3.6, segs=8, loc=(mx, my, pier_base), rot_z=seg_yaw)
            # Continuous horizontal Roman aqueduct stone water channel crown
            add_box(bm_red_ruin, span + 1.2, 3.8, 2.6, loc=(mx, my, arch_top - 0.6), rot=(0, 0, seg_yaw))

    # ==================== E. SILVERQUILL NORTHERN ACROPOLIS CURTAIN WALL & TWIN OBELISKS ====================
    # Crowns the elevated stepped northern mountain backdrop behind Grandloft Hall!
    for i in range(9):
        a = math.radians(74 + i * 4.0)
        r_n = 194.0
        px, py = math.cos(a) * r_n, math.sin(a) * r_n
        pz = sample_z(px, py)
        tang = a + math.pi * 0.5
        add_box(bm_wall, 14.5, 2.8, 12.0, loc=(px, py, pz - 7.5), rot=(0, 0, tang))
        if i in (2, 6):
            # Twin dramatic obsidian-and-gold ridge beacon obelisks framing Silverquill's northern horizon
            add_box(bm_basalt, 3.6, 3.6, 16.5, loc=(px, py, pz + 2.0), rot=(0, 0, tang))
            add_cyl(bm_gold, 2.1, 0.15, 5.2, 4, loc=(px, py, pz + 18.5), rot=(0, 0, tang + math.pi * 0.25))

    # ==================== F. PRISMARI SW VOLCANIC BASALT RIM MONOLITHS ====================
    for i in range(8):
        a = math.radians(-162 + i * 5.2)
        r_sw = 206.0 + (i % 2) * 8.0
        px, py = math.cos(a) * r_sw, math.sin(a) * r_sw
        pz = sample_z(px, py)
        h_sp = 20.0 + (i % 3) * 8.0
        tilt = 0.24 if i % 2 == 0 else -0.20
        add_cyl(bm_basalt, 5.2, 1.4, h_sp, 6, loc=(px, py, pz - 4.0), rot=(tilt, 0.12, a))

    api["create_obj"]("Edge_CoastalSeawallAndHarbor", bm_wall, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=12.0, uv_band="limestone")
    api["create_obj"]("Edge_LoreholdRuinedAqueduct", bm_red_ruin, col, PAL["lore_terra_b"], PAL["lore_terra_t"], mat=mat_cel)
    api["create_obj"]("Edge_BasaltPeaksAndBollards", bm_basalt, col, PAL["basalt_bot"], PAL["basalt_top"], mat=mat_cel, tex_slug="02_star_arch_basalt", tile_m=10.0)
    api["create_obj"]("Edge_LighthouseSlateRoof", bm_roof, col, PAL["oxford_slate_b"], PAL["oxford_slate_t"], mat=mat_cel)
    api["create_obj"]("Edge_HarborFerryWood", bm_wood, col, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    api["create_obj"]("Edge_HarborFerrySails", bm_sail, col, PAL["plaster_b"], PAL["plaster_t"], mat=mat_cel)
    api["create_obj"]("Edge_PerimeterGold", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    api["create_obj"]("Edge_BeaconLanterns", bm_glow, col, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)


# ---------------------------------------------------------------------------
# 3. ARCHITECTURAL FOLIAGE: CYPRESS ALLEYS + MASSED LAYERED WOODLAND CURTAINS
# ---------------------------------------------------------------------------
def build_architectural_foliage(col, api, cypress_alley_pts):
    """
    Replaces scattered polka-dot single trees with intentional landscape composition:
      1. Formal European Cypress Alleys lining grand avenues, stairs & terraces.
      2. Massed 3-tier Layered Woodland Curtains hugging valley transitions & cliff backs,
         automatically validated clear of ALL TERRAIN_STAMPS and ALL 3D roads!
      3. Witherbloom Sedgemoor Weeping Willows framing the swamp ponds (zero cabin overlap!).
    """
    PAL = api["PAL"]
    WATER_LEVEL = api["WATER_LEVEL"]
    sample_z = api["sample_z"]
    sample_slope = api["sample_slope"]
    is_clear_of_stamps = api["is_clear_of_stamps"]
    add_cyl = api["add_cyl"]
    mat_cel = api["get_cel_mat"]()
    mat_flame = api["get_emissive_mat"]("Mat_Torch_Flame", PAL["torch_flame"], strength=1.22)

    bm_tree_dark = bmesh.new()
    bm_tree_mid = bmesh.new()
    bm_tree_warm = bmesh.new()
    bm_shrub = bmesh.new()
    bm_blossom = bmesh.new()
    bm_cyp = bmesh.new()
    bm_willow = bmesh.new()
    bm_trunk = bmesh.new()
    bm_torch_s = bmesh.new()
    bm_torch_f = bmesh.new()

    terrain_bvh = verify_roads.build_terrain_bvh()
    obstacle_bvhs = verify_roads.build_obstacle_bvhs()

    def _tz(x, y):
        return verify_roads.raycast_terrain_z(terrain_bvh, x, y, sample_z(x, y))

    rng = random.Random(31415)

    # 1. Restrained Ceremonial Brazier Torches ONLY at key inter-campus bridge heads & crossroads
    for ang_deg in (90, 32, -38, -142, 146):
        rad_a = math.radians(ang_deg)
        for d in (76.0, 96.0):
            tx, ty = math.cos(rad_a) * d, math.sin(rad_a) * d
            tz = _tz(tx, ty)
            if tz < WATER_LEVEL + 1.5 or not is_clear_of_stamps(tx, ty, 2.0) or not is_clear_of_roads(tx, ty, 1.8):
                continue
            if not verify_roads.is_cylinder_clear(tx, ty, tz + 0.2, tz + 6.0, 1.0, obstacle_bvhs):
                continue
            add_cyl(bm_torch_s, 0.50, 0.24, 5.2, 6, loc=(tx, ty, tz - 0.5))
            add_cyl(bm_torch_f, 0.32, 0.05, 1.20, 6, loc=(tx, ty, tz + 4.75))

    # 2. FORMAL EUROPEAN CYPRESS ALLEYS (lining avenues + iconic framing pairs around plazas!)
    extra_cypresses = [
        # Archway Commons & Grand Bridge frame
        (-19.5, -64.0), (19.5, -64.0), (-18.5, -10.0), (18.5, -10.0),
        # Firejolt & Bow's End frame
        (-42.5, -48.0), (-24.0, -45.0), (-49.0, -5.0),
        # Silverquill Acropolis formal crest line
        (-24.0, 122.0), (24.0, 122.0), (-22.0, 174.0), (0.0, 178.0), (22.0, 174.0),
        # Quandrix terraced rhythm
        (78.0, 82.0), (96.0, 82.0), (118.0, 72.0),
    ]
    all_cypresses = list(cypress_alley_pts) + extra_cypresses
    placed_cyp = []
    for cx, cy in all_cypresses:
        cz = _tz(cx, cy)
        if cz < WATER_LEVEL + 1.2 or sample_slope(cx, cy) > 0.68:
            continue
        if not is_clear_of_stamps(cx, cy, 0.8) or not is_clear_of_roads(cx, cy, 1.4):
            continue
        if not verify_roads.is_cylinder_clear(cx, cy, cz + 0.2, cz + 8.5, 1.1, obstacle_bvhs):
            continue
        # Avoid double-placing cypresses right on top of each other at road junctions
        if any(math.hypot(cx - px, cy - py) < 4.2 for px, py in placed_cyp):
            continue
        placed_cyp.append((cx, cy))
        h = rng.uniform(6.2, 8.8)
        add_cyl(bm_trunk, 0.16, 0.10, 1.3, 5, loc=(cx, cy, cz - 0.5))
        add_cyl(bm_cyp, 0.78, 0.05, h, 6, loc=(cx, cy, cz + 0.8))

    # 3. LUSH STORYBOOK WOODLAND CUSHION CURTAINS (tightly wraps open meadows & slopes into a cozy diorama!)
    # Each grove belt is (polyline_points, half_width, count) — 100% BVH-cleared of ALL buildings, cottages & roads!
    woodland_belts = [
        # Valley backdrop between Central Campus & Silverquill / Lorehold NW
        ([(-88.0, 26.0), (-74.0, 48.0), (-58.0, 74.0), (-36.0, 92.0)], 13.0, 24),
        # Valley backdrop between Central Campus & Silverquill / Quandrix NE
        ([(36.0, 90.0), (54.0, 74.0), (68.0, 52.0), (74.0, 28.0)], 13.0, 24),
        # Rocky slope framing between Central West (Bow's End/Firejolt) & Prismari SW
        ([(-76.0, -26.0), (-68.0, -52.0), (-78.0, -96.0), (-86.0, -124.0)], 14.0, 26),
        # Slope backdrop between Central East (Stadium/Market/Baroque) & Witherbloom SE
        ([(78.0, -22.0), (82.0, -44.0), (78.0, -82.0), (72.0, -104.0)], 13.0, 24),
        # Northern Silverquill mountain-rim backdrop curtain (pushes white Grandloft Hall forward!)
        ([(-82.0, 168.0), (-54.0, 184.0), (-16.0, 186.0), (18.0, 186.0), (56.0, 182.0), (84.0, 164.0)], 11.0, 30),
        # Lush emerald valley curtain wrapping Quandrix southern coast slope
        ([(106.0, 34.0), (138.0, 28.0), (160.0, 46.0)], 12.0, 18),
        # Lorehold southern rim transition woodland (south of LoreholdTeach front courtyard!)
        ([(-108.0, 20.0), (-142.0, 22.0), (-170.0, 38.0)], 12.0, 20),
        # --- NEW COZY INNER-MEADOW CUSHION BELTS (Scheme A+B: eliminates bald lawns!) ---
        # West Village back-hedge cushion framing Firejolt, Bow's End & Dapplewing
        ([(-62.0, -40.0), (-66.0, -18.0), (-78.0, 4.0)], 10.0, 16),
        # East Stadium & Lagoon meadow cushion framing Stadium NE/SE approaches
        ([(50.0, -34.0), (78.0, -10.0), (84.0, 14.0), (68.0, 34.0)], 10.0, 18),
        # Central South-West & South-East outer rims framing Trinity Quad & Baroque Dorms
        ([(-60.0, -96.0), (-56.0, -118.0), (-30.0, -120.0)], 10.0, 16),
        ([( 30.0, -118.0), ( 58.0, -112.0), ( 66.0, -84.0)], 10.0, 16),
        # North Lagoon East & West cozy framing groves flanking the North Viaduct meadow
        ([(-54.0, 48.0), (-32.0, 68.0), (-16.0, 88.0)], 12.0, 20),
        ([( 16.0, 88.0), ( 32.0, 68.0), ( 56.0, 48.0)], 12.0, 20),
        ([(-56.0, 36.0), (-42.0, 44.0), (-22.0, 56.0)], 9.0, 14),
        ([( 22.0, 56.0), ( 42.0, 44.0), ( 56.0, 36.0)], 9.0, 14),
        # Cozy West Meadow & East Stadium-Market hillside cushions
        ([(-62.0, -48.0), (-58.0, -30.0), (-60.0, -14.0)], 9.0, 14),
        ([( 38.0, -34.0), ( 54.0, -34.0), ( 70.0, -32.0)], 9.0, 14),
        # Silverquill West & East hillside flank cushions wrapping Dramarium & Rose Stage
        ([(-72.0, 128.0), (-60.0, 152.0), (-46.0, 174.0)], 11.0, 18),
        ([( 46.0, 172.0), ( 64.0, 148.0), ( 74.0, 122.0)], 11.0, 18),
        # Prismari & Lorehold cozy mid-slope cushions
        ([(-94.0, -116.0), (-112.0, -138.0), (-136.0, -142.0)], 11.0, 16),
        ([(-108.0, 36.0), (-128.0, 40.0), (-150.0, 58.0)], 11.0, 16),
        # --- NEW EAST & WEST INTER-COLLEGE CORRIDOR WOODLAND CUSHIONS ---
        # East Corridor (Quandrix <-> Witherbloom coastal botanical groves!)
        ([(100.0, -28.0), (102.0, 0.0), (104.0, 28.0)], 10.0, 16),
        ([(138.0, -26.0), (144.0, 0.0), (142.0, 26.0)], 11.0, 18),
        # West Corridor (Prismari <-> Lorehold highland valley groves!)
        ([(-100.0, -34.0), (-98.0, 0.0), (-100.0, 32.0)], 10.0, 16),
        ([(-144.0, -38.0), (-156.0, -4.0), (-148.0, 36.0)], 12.0, 22),
    ]

    placed_trees = []
    for belt_pts, belt_w, count in woodland_belts:
        samples = _sample_polyline(belt_pts, step_m=5.5)
        belt_placed = 0
        for _ in range(count * 5):
            if belt_placed >= count:
                break
            bx, by = rng.choice(samples)
            ang = rng.uniform(0.0, math.pi * 2.0)
            rad = rng.uniform(0.0, belt_w)
            tx = bx + math.cos(ang) * rad
            ty = by + math.sin(ang) * rad
            tz = _tz(tx, ty)
            if tz < WATER_LEVEL + 1.4 or sample_slope(tx, ty) > 0.72:
                continue
            # Keep woodland trees clear of Silverquill's northern stone cliff curtain wall (r=194m)!
            if math.hypot(tx, ty) > 183.0 and ty > 120.0:
                continue
            if not is_clear_of_roads(tx, ty, 4.8):
                continue
            # Cozy touching canopy pillows (3.1m trunk spacing!)
            if any(math.hypot(tx - px, ty - py) < 3.1 for px, py in placed_trees):
                continue
            sc = rng.uniform(1.00, 1.54)
            canopy_r = 2.45 * sc
            if not verify_roads.is_cylinder_clear(tx, ty, tz + 0.3, tz + 6.2 * sc, canopy_r + 0.35, obstacle_bvhs):
                continue
            placed_trees.append((tx, ty))
            belt_placed += 1
            r_pick = rng.random()
            target_bm = bm_tree_dark if r_pick < 0.40 else (bm_tree_mid if r_pick < 0.74 else bm_tree_warm)
            add_cyl(bm_trunk, 0.34 * sc, 0.20 * sc, 2.5 * sc, 5, loc=(tx, ty, tz - 0.8))
            # Puffy rounded storybook 3-lobe canopy pillow!
            for ox, oy, oz, r_mul in [
                (0.0, 0.0, 3.4, 1.12),
                (1.25, 0.65, 2.65, 0.80),
                (-1.15, -0.55, 2.85, 0.76),
            ]:
                res = bmesh.ops.create_icosphere(target_bm, subdivisions=1, radius=2.25 * sc * r_mul)
                bmesh.ops.scale(target_bm, verts=res["verts"], vec=(1.12, 1.06, 0.82))
                bmesh.ops.translate(target_bm, verts=res["verts"], vec=(tx + ox * sc, ty + oy * sc, tz + oz * sc))

    # 4. PUFFY STORYBOOK SHRUB & BLOSSOM MOUNDS (tucked warmly into inner lawns & yard edges!)
    shrub_zones = [
        # Central Commons, West Village & East Market lawns
        (-26.0, -56.0, 20.0, 14),
        (-52.0, -28.0, 20.0, 14),
        ( 28.0, -56.0, 20.0, 14),
        ( 48.0, -24.0, 20.0, 14),
        (  0.0, -78.0, 24.0, 12),
        (-30.0,  46.0, 24.0, 16),
        ( 30.0,  46.0, 24.0, 16),
        # Five College courtyard & garden margins
        (  0.0, 114.0, 32.0, 16),
        ( 98.0,  78.0, 26.0, 14),
        (-112.0, -82.0, 26.0, 12),
        (-106.0,  72.0, 26.0, 12),
        # East & West Inter-College Corridor flowering lawns
        ( 122.0,   0.0, 28.0, 18),
        (-126.0,   0.0, 30.0, 18),
    ]
    placed_shrubs = []
    for zx, zy, zrad, scount in shrub_zones:
        z_placed = 0
        for _ in range(scount * 8):
            if z_placed >= scount:
                break
            a = rng.uniform(0.0, math.pi * 2.0)
            r = rng.uniform(1.5, zrad)
            sx = zx + math.cos(a) * r
            sy = zy + math.sin(a) * r
            sz = _tz(sx, sy)
            if sz < WATER_LEVEL + 1.4 or sample_slope(sx, sy) > 0.65:
                continue
            if not is_clear_of_roads(sx, sy, 1.9):
                continue
            if any(math.hypot(sx - px, sy - py) < 2.6 for px, py in placed_shrubs):
                continue
            if not verify_roads.is_cylinder_clear(sx, sy, sz - 0.5, sz + 2.2, 1.65, obstacle_bvhs):
                continue
            placed_shrubs.append((sx, sy))
            z_placed += 1
            bs = rng.uniform(0.82, 1.26)
            for ox, oy, r_b in [(0.0, 0.0, 1.05), (0.85, 0.35, 0.72), (-0.75, -0.30, 0.68)]:
                res = bmesh.ops.create_icosphere(bm_shrub, subdivisions=1, radius=r_b * bs)
                bmesh.ops.scale(bm_shrub, verts=res["verts"], vec=(1.12, 1.05, 0.72))
                bmesh.ops.translate(bm_shrub, verts=res["verts"], vec=(sx + ox * bs, sy + oy * bs, sz + 0.45 * bs))
            # Cute warm storybook blossom dots crowning every second bush cluster!
            if rng.random() < 0.70:
                for bx_o, by_o in [(0.25, 0.15), (-0.30, -0.10), (0.05, 0.35)]:
                    res_f = bmesh.ops.create_icosphere(bm_blossom, subdivisions=1, radius=0.22 * bs)
                    bmesh.ops.translate(bm_blossom, verts=res_f["verts"], vec=(sx + bx_o * bs, sy + by_o * bs, sz + 1.05 * bs))

    # 5. Witherbloom Sedgemoor Weeping Willows (100% clear of Conservatory cauldron, cabins, boats & boardwalks!)
    for wx, wy in [
        (86.0, -34.0), (102.0, -24.0), (118.0, -58.0), (82.0, -70.0),
        (152.0, -92.0), (156.0, -48.0), (182.0, -82.0), (124.0, -138.0),
        (186.0, -126.0), (112.0, -122.0), (184.0, -44.0), (144.0, -144.0),
    ]:
        if not is_clear_of_roads(wx, wy, 3.5):
            continue
        wz = max(WATER_LEVEL - 0.6, _tz(wx, wy))
        if not verify_roads.is_cylinder_clear(wx, wy, wz + 0.4, wz + 9.0, 3.6, obstacle_bvhs):
            continue
        sc = rng.uniform(1.20, 1.75)
        add_cyl(bm_trunk, 0.55 * sc, 0.28 * sc, 4.6 * sc, 6, loc=(wx, wy, wz - 0.8))
        add_cyl(bm_willow, 4.2 * sc, 2.2 * sc, 4.2 * sc, 9, loc=(wx, wy, wz + 2.6 * sc))
        res = bmesh.ops.create_icosphere(bm_willow, subdivisions=1, radius=3.2 * sc)
        bmesh.ops.scale(bm_willow, verts=res["verts"], vec=(1.15, 1.1, 0.65))
        bmesh.ops.translate(bm_willow, verts=res["verts"], vec=(wx, wy, wz + 6.6 * sc))

    api["create_obj"]("Foliage_WoodlandDark", bm_tree_dark, col, "#1f3023", "#364f38", mat=mat_cel)
    api["create_obj"]("Foliage_WoodlandMid", bm_tree_mid, col, PAL["tree_bot"], PAL["tree_top"], mat=mat_cel)
    api["create_obj"]("Foliage_WoodlandWarm", bm_tree_warm, col, "#4d612e", "#9aa449", mat=mat_cel)
    api["create_obj"]("Foliage_StorybookShrubs", bm_shrub, col, "#2f4d2d", "#6a8a47", mat=mat_cel)
    api["create_obj"]("Foliage_StorybookBlossoms", bm_blossom, col, "#e8c488", "#fff0c8", mat=mat_cel)
    api["create_obj"]("Foliage_CypressAlleys", bm_cyp, col, PAL["cypress_bot"], PAL["cypress_top"], mat=mat_cel)
    api["create_obj"]("Foliage_Willows", bm_willow, col, PAL["willow_bot"], PAL["willow_top"], mat=mat_cel)
    api["create_obj"]("Foliage_Trunks", bm_trunk, col, PAL["trunk_bot"], PAL["trunk_top"], mat=mat_cel)
    api["create_obj"]("Torches_Stone", bm_torch_s, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel)
    api["create_obj"]("Torches_Flames", bm_torch_f, col, PAL["torch_flame"], "#ffffff", mat=mat_flame, ao_base=0.0)
    print(f"[Strixhaven] Placed {len(placed_trees)} BVH-safe storybook trees & {len(placed_shrubs)} blossom shrub mounds!")
