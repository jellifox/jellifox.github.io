"""
Strixhaven University — Four-College Campus Character & Scholarly Life Details
===============================================================================
Believable, lived-in university campus storytelling (NO theme-park gimmicks!):

  1. PRISMARI (SW) — Unruly, Bohemian, Mad-Elemental-Artist Cliffside Campus:
       - Crooked/asymmetrical student graduation art installations (tilted gilded
         spiral sculpture half-frozen in glacial shards, molten-lava & ice collision
         rock sculpture, staggered experimental obsidian plinths)
       - Irregular cantilevered wooden sketching decks, crooked easel frames with
         color-splashed canvases, messy paint barrels & glowing pigment jars
       - Asymmetrical angled sun-sail studio canopies (indigo / burnt-orange / copper)
       - Rotating tilted brass kinetic wind-mobile sculptures & floating unfinished
         stone/crystal draft pieces slowly turning near the ateliers!
       - Wild slanted basalt seating rocks & angled stage fire-braziers around
         Conjurot Hall & Furygale open-air experimental theater!

  2. SILVERQUILL (N) — Sharp, Aristocratic Gothic Debate & Rhetoric Campus:
       - Semicircular dark-stone debate amphitheater benches & orator lecterns
       - Carved obsidian-framed campus parchment noticeboard monoliths
       - Slender silver-gold heraldic pennant flagpoles lining the marble forecourt
       - Obsidian-curbed trimmed white-and-crimson rose garden parterres

  3. QUANDRIX (NE) — Serene, Precision Mathematical & Astronomical Campus:
       - Clipped geometric Fibonacci parterre boxwood hedge beds
       - Inlaid brass-and-limestone astronomical sundial plaza beside Geometry Hall
       - Brass tripod refractor telescopes & miniature gilded armillary plinths on
         terraces & Fibonacci Dorm rooftops

  4. WITHERBLOOM (SE) — Living Gothic Botanical & Herbal-Alchemy Bayou Campus:
       - Raised timber-framed medicinal herb planter beds & hanging herb-drying racks
       - Copper alembic distillation stills & glowing potion-vial benches beside
         the Alchemy Conservatory & Potioncraft Workshop
       - Two moored lantern-prowed wooden specimen-collecting rowboats at the boardwalk
       - Subtle, half-submerged, weathered moss-tinted ancient dragon-bone spine &
         rib ruins emerging quietly out of the Detention Bog swamp water!
"""

import math
import bmesh
from mathutils import Vector, Matrix
import build_park_details as park_details


def _local_pt(cx, cy, z0, rot_z, lx, ly, lz=0.0):
    p = Matrix.Rotation(rot_z, 3, "Z") @ Vector((lx, ly, 0.0))
    return (cx + p.x, cy + p.y, z0 + lz)


# ---------------------------------------------------------------------------
# 1. PRISMARI — WILD BOHEMIAN ELEMENTAL MAD-ARTIST CAMPUS TOUCHES
# ---------------------------------------------------------------------------
def build_prismari_character(col, api):
    PAL = api["PAL"]
    sample_z = api["sample_z"]
    add_box = api["add_box"]
    add_cyl = api["add_cyl"]
    mat_cel = api["get_cel_mat"]()
    mat_ice = api["get_emissive_mat"]("Mat_Prismari_Ice", PAL["prism_ice"], strength=1.12)
    mat_fire = api["get_emissive_mat"]("Mat_Prismari_Fire", PAL["prism_fire"], strength=1.18)
    mat_win = api["get_emissive_mat"]("Mat_Window_Warm", PAL["window_warm"], strength=0.72)

    bm_bas = bmesh.new()
    bm_wood = bmesh.new()
    bm_gold = bmesh.new()
    bm_indigo = bmesh.new()
    bm_orange = bmesh.new()
    bm_canvas = bmesh.new()
    bm_ice = bmesh.new()
    bm_fire = bmesh.new()
    bm_glow = bmesh.new()

    # --- A. ELEMENTAL ATELIER TEACHING HALL (-122, -60, z=14.0, rot=-22°) — Messy Outdoor Art Yard! ---
    # Existing front ice crystal is at pp(-5.2, -7.0), fire crystal at pp(+5.2, -7.0), hall walls x in [-7.3, +7.3], y in [-4.8, +4.8].
    px, py, pz, p_rot = -122.0, -60.0, 14.0, math.radians(-22)
    def pp(lx, ly, lz=0.0):
        return _local_pt(px, py, pz, p_rot, lx, ly, lz)

    # 1a. Center-front asymmetrical Indigo Sun-Sail Canopy cleanly BETWEEN the ice & fire crystals (x in [-2.6, +2.6], y in [-9.9, -6.7])!
    for pole_x, pole_y, ph, tilt_x in [(-2.6, -6.8, 4.9, 0.12), (2.5, -6.9, 4.3, -0.10), (-1.9, -9.8, 3.8, -0.14)]:
        add_cyl(bm_wood, 0.15, 0.10, ph, 6, loc=pp(pole_x, pole_y, 0.5), rot=(tilt_x, 0.08, p_rot))
    add_box(bm_indigo, 4.9, 3.1, 0.12, loc=pp(0.0, -8.3, 4.35), rot=(0.22, -0.16, p_rot + 0.14))

    # 1b. East-gable cantilevered Burnt-Orange Studio Lean-To Canopy along the blank East basalt gable (x in [7.7, 11.4], y in [-2.6, +2.4])!
    for pole_x, pole_y, ph in [(10.7, -2.0, 4.2), (10.5, 2.1, 3.7)]:
        add_cyl(bm_wood, 0.14, 0.10, ph, 6, loc=pp(pole_x, pole_y, 0.5), rot=(-0.08, -0.14, p_rot))
    add_box(bm_orange, 3.8, 4.6, 0.11, loc=pp(9.3, 0.0, 4.15), rot=(-0.12, 0.24, p_rot - 0.12))

    # 2. Crooked wooden artist easels with warm painted canvases + messy pigment barrels & glowing elemental jars (all clear of crystals!)
    for ex, ey, erot, is_orange in [(-1.3, -8.1, 0.35, True), (1.3, -8.3, -0.42, False), (9.1, -0.8, -1.25, False)]:
        er = p_rot + erot
        # A-frame wooden easel legs
        add_box(bm_wood, 0.12, 0.12, 2.2, loc=pp(ex - 0.35, ey, 0.6), rot=(0.18, 0.12, er))
        add_box(bm_wood, 0.12, 0.12, 2.2, loc=pp(ex + 0.35, ey, 0.6), rot=(0.18, -0.12, er))
        add_box(bm_wood, 0.12, 0.12, 2.0, loc=pp(ex, ey + 0.45, 0.6), rot=(-0.32, 0.0, er))
        # Tilted stretched canvas with bold elemental splash accent!
        add_box(bm_canvas, 1.35, 0.10, 1.55, loc=pp(ex, ey - 0.08, 1.25), rot=(0.18, 0.0, er))
        add_box(bm_orange if is_orange else bm_indigo, 0.92, 0.14, 0.72, loc=pp(ex, ey - 0.10, 1.65), rot=(0.18, 0.08, er))
    # Stacked messy pigment barrels & glowing frost/ember glaze pots
    for bx, by, bh, is_ice_jar in [(-2.4, -8.9, 0.85, True), (2.3, -8.8, 0.72, False), (8.8, 1.4, 0.84, False), (9.6, 1.9, 0.64, True)]:
        add_cyl(bm_wood, 0.34, 0.30, bh, 8, loc=pp(bx, by, 0.6))
        add_cyl(bm_ice if is_ice_jar else bm_fire, 0.24, 0.14, 0.36, 7, loc=pp(bx, by, 0.6 + bh))

    # 3. Twisting Brass Kinetic Wind-Mobile crowning the Atelier gable roof (animated SPIN!)
    bm_mob1 = bmesh.new()
    add_cyl(bm_mob1, 0.10, 0.08, 3.6, 6, loc=(0, 0, 0))
    add_box(bm_mob1, 4.2, 0.14, 0.14, loc=(0, 0, 2.4), rot=(0.18, 0.26, 0.0))
    add_box(bm_mob1, 3.0, 0.12, 0.12, loc=(0, 0, 3.2), rot=(-0.22, -0.18, 1.1))
    add_cyl(bm_mob1, 0.45, 0.04, 1.1, 5, loc=( 2.0, 0.0, 1.9), rot=(0.0, 0.3, 0.0))
    add_cyl(bm_mob1, 0.45, 0.04, 1.1, 5, loc=(-2.0, 0.0, 2.5), rot=(0.0, -0.3, 0.0))
    api["create_obj"]("SPIN_Prismari_WindMobile_1", bm_mob1, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel, loc=pp(0.0, 0.0, 12.1))

    # --- B. PRISMARI CLIFFSIDE ATELIER DORMS (-176, -76, z=20.0, rot=24°) — Cantilevered Sketching Deck & Kinetic Art! ---
    dx, dy, dz, d_rot = -176.0, -76.0, 20.0, math.radians(24)
    def dp(lx, ly, lz=0.0):
        return _local_pt(dx, dy, dz, d_rot, lx, ly, lz)

    # Irregular cantilevered timber sketching balcony jutting out on the NE side with tilted bright sun-sail & easel!
    add_box(bm_wood, 7.6, 4.2, 0.32, loc=dp(3.4, 6.4, 0.65), rot=(0, 0, d_rot - 0.10))
    for sx_p in (0.4, 6.4):
        add_cyl(bm_wood, 0.18, 0.14, 5.2, 6, loc=dp(sx_p, 8.0, -4.4))
    add_box(bm_orange, 5.2, 3.2, 0.12, loc=dp(3.2, 6.8, 4.4), rot=(0.20, -0.15, d_rot + 0.18))
    add_cyl(bm_wood, 0.13, 0.09, 4.1, 6, loc=dp(0.8, 7.8, 0.8), rot=(0.12, 0.10, d_rot))
    add_cyl(bm_wood, 0.13, 0.09, 3.7, 6, loc=dp(5.8, 7.8, 0.8), rot=(-0.10, -0.12, d_rot))
    # Crooked easel & glowing experiment crystal on the dorm terrace
    add_box(bm_canvas, 1.3, 0.10, 1.5, loc=dp(2.6, 6.2, 1.35), rot=(0.22, 0.0, d_rot - 0.5))
    add_cyl(bm_ice, 0.42, 0.04, 1.8, 5, loc=dp(5.0, 6.4, 0.95), rot=(0.25, -0.18, d_rot))

    # --- C. OPUS WALK & CONJUROT APPROACH — Unruly Mad-Artist Graduation Sculpture Yard! ---
    # 1. Half-frozen tilting gilded spiral sculpture framed RIGHT THROUGH Opus Walk Basalt Arch (-96, -78) at (-95.5, -83.5)!
    sx1, sy1 = -95.5, -83.5
    sz1 = sample_z(sx1, sy1)
    add_cyl(bm_bas, 2.5, 2.2, 1.6, 7, loc=(sx1, sy1, sz1 - 0.6))
    for k in range(6):
        a = k * 0.65
        add_box(bm_gold, 2.0 - k * 0.16, 0.38, 1.6, loc=(sx1 + math.cos(a) * 0.8, sy1 + math.sin(a) * 0.8, sz1 + 1.0 + k * 1.15), rot=(0.28, -0.22, a))
    # Jagged glacial ice spear & molten ember shard clashing right through the tilted brass spiral!
    add_cyl(bm_ice, 0.88, 0.05, 6.4, 5, loc=(sx1 + 0.45, sy1 - 0.35, sz1 + 0.9), rot=(0.36, 0.44, 0.6))
    add_cyl(bm_fire, 0.72, 0.05, 4.8, 5, loc=(sx1 - 0.55, sy1 + 0.45, sz1 + 0.9), rot=(-0.38, -0.30, 1.2))

    # 2. Delicate floating unfinished elemental crystal/shard draft sketches hovering gently at courtyard height!
    for idx, (fx, fy, fz_off, is_ice_f) in enumerate([
        (-102.0, -86.0, 2.6, True),
        (-114.0, -88.0, 2.8, False),
        (-136.0, -96.0, 3.0, False),
        (-156.0, -92.0, 2.7, True),
    ]):
        fz_w = sample_z(fx, fy) + fz_off
        bm_draft = bmesh.new()
        add_cyl(bm_draft, 0.42, 0.05, 1.45, 5, loc=(0, 0, 0), rot=(0.45, 0.55, idx * 0.8), center_z=True)
        api["create_obj"](f"FLOAT_Prismari_Draft_{idx+1}", bm_draft, col, "#37b8cf" if is_ice_f else "#d94e1f", PAL["prism_ice"] if is_ice_f else PAL["prism_fire"], mat=mat_ice if is_ice_f else mat_fire, loc=(fx, fy, fz_w), ao_base=0.0)

    # 3. Conjurot Hall (-146, -112, z=18.0) — Wild Slanted Experimental Amphitheater Rocks & Asymmetric Pennant Sail Poles!
    cx, cy, cz = -146.0, -112.0, 18.0
    for k, ang_deg in enumerate([-20, 10, 42, 74, 108]):
        a = math.radians(ang_deg)
        rx, ry = cx + math.cos(a) * 24.5, cy + math.sin(a) * 24.5
        rz = sample_z(rx, ry)
        if rz < 8.0:
            continue
        # Slanted irregular basalt amphitheater seating boulders + tilted copper stage brazier
        add_box(bm_bas, 3.2, 1.6, 1.15, loc=(rx, ry, rz - 0.25), rot=(0.12 * (1 if k % 2 == 0 else -1), 0.08, a + math.pi * 0.5))
        if k in (0, 2, 4):
            # Angled bohemian pennant poles with contrasting indigo/burnt-orange diagonal sails!
            px_p, py_p = cx + math.cos(a) * 22.0, cy + math.sin(a) * 22.0
            add_cyl(bm_gold, 0.14, 0.08, 7.2, 6, loc=(px_p, py_p, cz + 0.5), rot=(0.20, -0.14, a))
            target_sail = bm_orange if k % 4 == 0 else bm_indigo
            add_box(target_sail, 2.6, 0.10, 3.4, loc=(px_p + math.cos(a) * 0.9, py_p + math.sin(a) * 0.9, cz + 4.8), rot=(0.16, 0.22, a + 0.4))

    api["create_obj"]("Char_Prismari_Basalt", bm_bas, col, PAL["basalt_bot"], PAL["basalt_top"], mat=mat_cel)
    api["create_obj"]("Char_Prismari_Wood", bm_wood, col, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    api["create_obj"]("Char_Prismari_Gold", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    api["create_obj"]("Char_Prismari_IndigoSails", bm_indigo, col, "#1e3a5f", "#3b6fa0", mat=mat_cel)
    api["create_obj"]("Char_Prismari_OrangeSails", bm_orange, col, "#a83e1f", "#e87038", mat=mat_cel)
    api["create_obj"]("Char_Prismari_Canvases", bm_canvas, col, "#c7bba6", "#f2ebd9", mat=mat_cel)
    api["create_obj"]("Char_Prismari_IceArt", bm_ice, col, "#37b8cf", PAL["prism_ice"], mat=mat_ice, ao_base=0.0)
    api["create_obj"]("Char_Prismari_FireArt", bm_fire, col, "#d94e1f", PAL["prism_fire"], mat=mat_fire, ao_base=0.0)
    api["create_obj"]("Char_Prismari_WarmGlow", bm_glow, col, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)


# ---------------------------------------------------------------------------
# 2. SILVERQUILL — CAMBRIDGE LAW / CLASSICAL DEBATE SOCIETY CAMPUS TOUCHES
# ---------------------------------------------------------------------------
def build_silverquill_character(col, api):
    PAL = api["PAL"]
    sample_z = api["sample_z"]
    add_box = api["add_box"]
    add_cyl = api["add_cyl"]
    mat_cel = api["get_cel_mat"]()

    bm_iv = bmesh.new()
    bm_obs = bmesh.new()
    bm_gold = bmesh.new()
    bm_rose = bmesh.new()
    bm_hedge = bmesh.new()
    bm_parch = bmesh.new()

    # 1. Clean, Uncluttered Silverquill Forecourt: 2 Symmetrical Rose Parterre Beds + 2 Noticeboards (Obelisk & Ink Pools moved to Rear Garden!)
    for side in (-1.0, 1.0):
        # Formal obsidian-framed white & ink-crimson rose garden bed set cleanly back from the stairs
        bx, by = side * 14.2, 129.0
        bz = sample_z(bx, by)
        add_box(bm_obs,   6.8, 3.2, 0.55, loc=(bx, by, bz - 0.1))
        add_box(bm_hedge, 6.0, 2.4, 0.65, loc=(bx, by, bz + 0.35))
        for rx_o in (-2.0, 0.0, 2.0):
            res = bmesh.ops.create_icosphere(bm_rose, subdivisions=1, radius=0.45)
            bmesh.ops.translate(bm_rose, verts=res["verts"], vec=(bx + rx_o, by, bz + 1.15))

        # Single pair of slender silver-gold heraldic pennant flagpoles framing the stairway entrance (no clutter!)
        fx, fy = side * 7.6, 122.0
        fz = sample_z(fx, fy)
        add_cyl(bm_obs,  0.34, 0.24, 0.85, 8, loc=(fx, fy, fz - 0.1))
        add_cyl(bm_gold, 0.08, 0.05, 6.2,  6, loc=(fx, fy, fz + 0.7))
        add_box(bm_obs,  0.10, 1.05, 3.2,  loc=(fx + side * 0.55, fy, fz + 3.6))
        add_box(bm_gold, 0.14, 1.15, 0.22, loc=(fx + side * 0.55, fy, fz + 6.75))

        # Carved Obsidian-Framed Campus Debate Noticeboard Monoliths flanking the outer marble apron
        nx, ny = side * 20.5, 134.5
        nz = sample_z(nx, ny)
        add_box(bm_obs,   2.6, 0.45, 3.2, loc=(nx, ny, nz - 0.1), rot=(0, 0, side * -0.25))
        add_box(bm_gold,  2.8, 0.55, 0.25, loc=(nx, ny, nz + 3.1), rot=(0, 0, side * -0.25))
        add_box(bm_parch, 2.0, 0.52, 1.9, loc=(nx, ny, nz + 0.9), rot=(0, 0, side * -0.25))

    # 2. Semicircular Stone Debate Benches facing the outdoor podium in front of Silverquill Oratory Hall (-36, 166)!
    ox, oy, oz = -36.0, 155.5, 18.0
    for k in range(5):
        a = math.radians(-145 + k * 27.5)
        px = ox + math.cos(a) * 6.4
        py = oy + math.sin(a) * 6.4
        pz = sample_z(px, py)
        add_box(bm_iv, 2.6, 0.85, 0.65, loc=(px, py, pz - 0.1), rot=(0, 0, a + math.pi * 0.5))

    api["create_obj"]("Char_Silverquill_Ivory", bm_iv, col, PAL["silver_ivory_b"], PAL["silver_ivory_t"], mat=mat_cel)
    api["create_obj"]("Char_Silverquill_Obsidian", bm_obs, col, PAL["silver_obsid_b"], PAL["silver_obsid_t"], mat=mat_cel)
    api["create_obj"]("Char_Silverquill_Gold", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    api["create_obj"]("Char_Silverquill_Roses", bm_rose, col, PAL["rose_ink_b"], PAL["rose_ink_t"], mat=mat_cel)
    api["create_obj"]("Char_Silverquill_Hedges", bm_hedge, col, PAL["lawn_quad_b"], PAL["lawn_quad_t"], mat=mat_cel)
    api["create_obj"]("Char_Silverquill_Parchment", bm_parch, col, "#c7bba6", "#f2ebd9", mat=mat_cel)


# ---------------------------------------------------------------------------
# 3. QUANDRIX — GREENWICH ASTRONOMICAL GARDEN & CAMBRIDGE MATH QUAD TOUCHES
# ---------------------------------------------------------------------------
def build_quandrix_character(col, api):
    PAL = api["PAL"]
    sample_z = api["sample_z"]
    add_box = api["add_box"]
    add_cyl = api["add_cyl"]
    mat_cel = api["get_cel_mat"]()

    bm_stone = bmesh.new()
    bm_gold = bmesh.new()
    bm_hedge = bmesh.new()
    bm_dark = bmesh.new()

    # 1. Inlaid Brass Astronomical Sundial Lawn Plaza beside Geometry Rotunda (72.0, 84.0)!
    sx, sy = 72.0, 84.0
    sz = sample_z(sx, sy)
    add_cyl(bm_stone, 6.2, 6.0, 0.85, 24, loc=(sx, sy, sz - 0.45))
    add_cyl(bm_gold,  5.4, 5.4, 0.10, 24, loc=(sx, sy, sz + 0.42))
    # Radial brass compass lines & angled gnomon fin
    for k in range(4):
        add_box(bm_gold, 10.4, 0.14, 0.14, loc=(sx, sy, sz + 0.44), rot=(0, 0, k * math.pi * 0.25))
    add_box(bm_gold, 0.18, 2.8, 3.2, loc=(sx, sy, sz + 0.45), rot=(0.45, 0.0, 0.35))

    # 2. Clipped Geometric Parterre Boxwood Hedge Mazes cleanly clear of road curbs & stairs!
    for hx, hy, hrot in [(106.5, 76.0, 0.42), (74.0, 61.0, 0.22)]:
        hz = sample_z(hx, hy)
        h_rm = Matrix.Rotation(hrot, 3, "Z")
        def hp(lx, ly, lz=0.0):
            p = h_rm @ Vector((lx, ly, 0.0))
            return (hx + p.x, hy + p.y, hz + lz)
        # Nested square geometric boxwood frames (Fibonacci parterre!)
        for w_s in (6.8, 3.4):
            add_box(bm_hedge, w_s, 0.55, 0.85, loc=hp(0,  w_s * 0.5, -0.1), rot=(0, 0, hrot))
            add_box(bm_hedge, w_s, 0.55, 0.85, loc=hp(0, -w_s * 0.5, -0.1), rot=(0, 0, hrot))
            add_box(bm_hedge, 0.55, w_s, 0.85, loc=hp( w_s * 0.5, 0, -0.1), rot=(0, 0, hrot))
            add_box(bm_hedge, 0.55, w_s, 0.85, loc=hp(-w_s * 0.5, 0, -0.1), rot=(0, 0, hrot))
        add_cyl(bm_stone, 0.85, 0.72, 1.35, 8, loc=hp(0, 0, -0.1))
        park_details._add_torus_ring(bm_gold, hp(0, 0, 1.92), major_r=0.68, minor_r=0.075, rot=(0.55, 0.25, hrot), segs_maj=16, segs_min=5)
        park_details._add_torus_ring(bm_gold, hp(0, 0, 1.92), major_r=0.48, minor_r=0.06,  rot=(-0.48, 0.72, hrot), segs_maj=14, segs_min=5)

    # 3. Brass Tripod Astronomical Refracting Telescopes on Observation Terraces (Fibonacci Dorms & Geometry Hall)!
    telescope_spots = [
        (78.5, 76.5, sample_z(78.5, 76.5), 0.7),
        (132.0 + math.cos(math.radians(28)) * 5.0, 52.0 + math.sin(math.radians(28)) * 5.0, 9.2, 0.5),
        (98.0, 124.0, sample_z(98.0, 124.0), 1.1),
    ]
    for tx, ty, tz, tang in telescope_spots:
        # Three slender dark tripod legs + angled gilded brass telescope tube
        for k in range(3):
            la = tang + 2.0 * math.pi * k / 3.0
            add_cyl(bm_dark, 0.07, 0.05, 1.9, 5, loc=(tx + math.cos(la) * 0.35, ty + math.sin(la) * 0.35, tz - 0.1), rot=(math.sin(la) * 0.28, -math.cos(la) * 0.28, 0.0))
        add_cyl(bm_gold, 0.22, 0.15, 2.8, 10, loc=(tx, ty, tz + 1.85), rot=(0.0, -0.68, tang), center_z=True)

    api["create_obj"]("Char_Quandrix_Stone", bm_stone, col, PAL["quand_marble_b"], PAL["quand_marble_t"], mat=mat_cel)
    api["create_obj"]("Char_Quandrix_Gold", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    api["create_obj"]("Char_Quandrix_ParterreHedges", bm_hedge, col, PAL["lawn_quad_b"], PAL["lawn_quad_t"], mat=mat_cel)
    api["create_obj"]("Char_Quandrix_Tripods", bm_dark, col, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)


# ---------------------------------------------------------------------------
# 4. WITHERBLOOM — OXFORD BOTANICAL HERB GARDEN + SUBTLE HALF-SUBMERGED DRAGON BONES!
# ---------------------------------------------------------------------------
def build_witherbloom_character(col, api):
    PAL = api["PAL"]
    WATER_LEVEL = api["WATER_LEVEL"]
    sample_z = api["sample_z"]
    add_box = api["add_box"]
    add_cyl = api["add_cyl"]
    mat_cel = api["get_cel_mat"]()
    mat_bio = api["get_emissive_mat"]("Mat_Bayou_Glow", PAL["bayou_glow"], strength=0.78)
    mat_win = api["get_emissive_mat"]("Mat_Window_Warm", PAL["window_warm"], strength=0.72)

    bm_wood = bmesh.new()
    bm_herb = bmesh.new()
    bm_copper = bmesh.new()
    bm_bone = bmesh.new()
    bm_bio = bmesh.new()
    bm_glow = bmesh.new()

    # 1. Raised Timber-Framed Medicinal Herb Planter Beds & Drying Racks beside Potioncraft Workshop & Conservatory!
    herb_beds = [
        (95.5, -48.5, -0.35), (99.0, -46.0, -0.35),
        (93.0, -88.5,  0.20), (96.0, -96.5,  0.45),
    ]
    for hx, hy, hrot in herb_beds:
        hz = max(WATER_LEVEL + 0.4, sample_z(hx, hy))
        h_rm = Matrix.Rotation(hrot, 3, "Z")
        add_box(bm_wood, 3.2, 1.5, 0.72, loc=(hx, hy, hz - 0.15), rot=(0, 0, hrot))
        add_box(bm_herb, 2.8, 1.15, 0.44, loc=(hx, hy, hz + 0.45), rot=(0, 0, hrot))
        # Lush clustered botanical herb tufts + tiny bioluminescent medicinal buds!
        for ox, oy, rad_h in [(-0.9, 0.15, 0.44), (0.0, -0.15, 0.50), (0.85, 0.10, 0.42)]:
            hp = h_rm @ Vector((ox, oy, 0.0))
            res = bmesh.ops.create_icosphere(bm_herb, subdivisions=1, radius=rad_h)
            bmesh.ops.scale(bm_herb, verts=res["verts"], vec=(1.0, 1.0, 0.65))
            bmesh.ops.translate(bm_herb, verts=res["verts"], vec=(hx + hp.x, hy + hp.y, hz + 0.96))
        for ox, oy in [(-0.55, -0.15), (0.60, 0.12)]:
            hp = h_rm @ Vector((ox, oy, 0.0))
            add_cyl(bm_bio, 0.15, 0.04, 0.34, 6, loc=(hx + hp.x, hy + hp.y, hz + 1.08))

    # Timber herb-drying rack + gleaming copper alembic distillation still cleanly visible beside Potioncraft Workshop!
    dx, dy = 110.5, -52.5
    dz = max(WATER_LEVEL + 0.5, sample_z(dx, dy))
    add_cyl(bm_wood, 0.10, 0.08, 2.4, 5, loc=(dx - 1.3, dy, dz - 0.1))
    add_cyl(bm_wood, 0.10, 0.08, 2.4, 5, loc=(dx + 1.3, dy, dz - 0.1))
    add_box(bm_wood, 3.0, 0.14, 0.14, loc=(dx, dy, dz + 2.2))
    for ox in (-0.8, 0.0, 0.8):
        add_cyl(bm_herb, 0.10, 0.26, 0.85, 6, loc=(dx + ox, dy, dz + 1.3))
    # Gleaming copper alembic distillation cauldron & swan-neck condenser on the sunlit front-south courtyard of Potion Hall!
    ax, ay = 99.0, -61.8
    az = max(WATER_LEVEL + 0.6, sample_z(ax, ay))
    add_cyl(bm_copper, 1.15, 0.88, 1.55, 12, loc=(ax, ay, az - 0.1))
    add_cyl(bm_copper, 0.88, 0.32, 1.05, 12, loc=(ax, ay, az + 1.45))
    add_cyl(bm_copper, 0.14, 0.11, 1.75, 6,  loc=(ax + 0.78, ay, az + 2.15), rot=(0.0, 0.78, 0.0))
    add_cyl(bm_bio,    0.42, 0.30, 0.85, 8,  loc=(ax + 1.52, ay, az + 0.0))

    # 2. Two Moored Pointed-Bow Specimen-Collecting Rowboats ACTUALLY floating in open bayou water right beside the boardwalk!
    def _add_specimen_rowboat(bx, by, brot):
        b_rm = Matrix.Rotation(brot, 3, "Z")
        def bp(lx, ly, lz):
            p = b_rm @ Vector((lx, ly, 0.0))
            return (bx + p.x, by + p.y, WATER_LEVEL + lz)
        # Tapered pointed wooden skiff hull floating clearly above WATER_LEVEL (-0.20..+0.78)!
        stations = [
            (-2.75, 0.06, 0.18, 0.92),
            (-1.90, 0.62, 0.10, 0.80),
            (-0.70, 0.92, 0.02, 0.74),
            ( 0.70, 0.92, 0.02, 0.74),
            ( 1.90, 0.62, 0.10, 0.82),
            ( 2.85, 0.06, 0.22, 0.98),
        ]
        rings = []
        for ly_s, hw, z_bot, z_top in stations:
            prof = [
                (-hw * 0.58, ly_s, z_bot),
                ( hw * 0.58, ly_s, z_bot),
                ( hw,        ly_s, z_top),
                ( hw * 0.82, ly_s, z_top),
                ( hw * 0.45, ly_s, z_bot + 0.24),
                (-hw * 0.45, ly_s, z_bot + 0.24),
                (-hw * 0.82, ly_s, z_top),
                (-hw,        ly_s, z_top),
            ]
            rings.append([bm_wood.verts.new(Vector(bp(*pt))) for pt in prof])
        for i in range(len(rings) - 1):
            r0, r1 = rings[i], rings[i + 1]
            n = len(r0)
            for k in range(n):
                kn = (k + 1) % n
                bm_wood.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
        bm_wood.faces.new(rings[0][::-1])
        bm_wood.faces.new(rings[-1])
        # Two wooden bench thwarts + wooden mooring post beside the boat + warm hanging bow lantern!
        add_box(bm_wood, 1.55, 0.34, 0.12, loc=bp(0.0, -0.65, 0.52), rot=(0, 0, brot))
        add_box(bm_wood, 1.55, 0.34, 0.12, loc=bp(0.0,  0.75, 0.52), rot=(0, 0, brot))
        # Rested wooden oar blade inside skiff
        add_box(bm_wood, 0.10, 3.1, 0.08, loc=bp(0.42, 0.1, 0.66), rot=(0.04, 0.0, brot + 0.12))
        # Tall mooring bollard post rising cleanly out of the marsh water beside bow
        add_cyl(bm_wood, 0.18, 0.15, 2.8, 6, loc=bp(1.35, 2.0, -1.2))
        # Bow lantern crook & glowing amber glass lantern
        add_cyl(bm_wood, 0.07, 0.05, 1.15, 5, loc=bp(0.0, 2.45, 0.72))
        add_cyl(bm_glow, 0.18, 0.14, 0.36, 6, loc=bp(0.0, 2.45, 1.85))

    # Place both skiffs strictly in verified open water (sample_z < WATER_LEVEL - 0.3) visible beside the boardwalk!
    for bx_s, by_s, brot_s in [(139.0, -80.5, 0.55), (146.5, -74.5, -0.45)]:
        if sample_z(bx_s, by_s) < WATER_LEVEL - 0.2:
            _add_specimen_rowboat(bx_s, by_s, brot_s)

    # 3. SUBTLE HALF-SUBMERGED WEATHERED ANCIENT DRAGON-BONE RUINS (TRUE gracefully curved fossilized ribs!)
    # Swept curved rib arches emerging quietly out of open Detention Bog water (12m+ clear of ALL 4 root arches!).
    def _add_curved_dragon_rib(base_xy, out_ang, height, span_out, r_base, r_tip, broken=False):
        segs = 5 if broken else 8
        bx0, by0 = base_xy
        # Quadratic Bezier curve in vertical plane along out_ang: starts underwater, curves outward then arcs gracefully inward!
        p0 = Vector((0.0, 0.0, WATER_LEVEL - 1.8))
        p1 = Vector((math.cos(out_ang) * span_out * 1.15, math.sin(out_ang) * span_out * 1.15, WATER_LEVEL + height * 0.52))
        p2 = Vector((math.cos(out_ang) * span_out * 0.25, math.sin(out_ang) * span_out * 0.25, WATER_LEVEL + height))
        side_vec = Vector((-math.sin(out_ang), math.cos(out_ang), 0.0))
        rings = []
        n_prof = 6
        for i in range(segs + 1):
            t = (i / 8.0)
            mt = 1.0 - t
            pt = Vector((bx0, by0, 0.0)) + (mt * mt) * p0 + (2.0 * mt * t) * p1 + (t * t) * p2
            tan = (2.0 * mt * (p1 - p0) + 2.0 * t * (p2 - p1)).normalized()
            in_n = side_vec.cross(tan).normalized()
            rad = r_base * (1.0 - t) + r_tip * t
            ring = []
            for k in range(n_prof):
                a = 2.0 * math.pi * k / n_prof
                # Elliptical flattened rib cross-section (thicker front-to-back, thinner side-to-side like real bone!)
                off = side_vec * (math.cos(a) * rad * 0.68) + in_n * (math.sin(a) * rad * 1.18)
                ring.append(bm_bone.verts.new(pt + off))
            rings.append(ring)
        for i in range(len(rings) - 1):
            r0, r1 = rings[i], rings[i + 1]
            for k in range(n_prof):
                kn = (k + 1) % n_prof
                bm_bone.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
        bm_bone.faces.new(rings[0][::-1])
        bm_bone.faces.new(rings[-1])

    spine_pts = [
        (134.0, -64.5, 0.65, 3.1, 3.4),
        (140.5, -59.5, 0.58, 4.4, 4.2),
        (147.2, -55.2, 0.42, 4.9, 4.6),
        (154.0, -52.2, 0.22, 4.1, 4.0),
        (160.5, -51.0, 0.08, 2.9, 3.1),
    ]
    for i, (rx, ry, yaw_r, rib_h, rib_span) in enumerate(spine_pts):
        # Tapered weathered dorsal vertebra fin crest barely emerging above the dark marsh water (NO blocky cubes!)
        add_cyl(bm_bone, 0.72, 0.14, 1.85, 6, loc=(rx, ry, WATER_LEVEL - 0.75), rot=(0.12, 0.26, yaw_r))
        # Paired gracefully curving ancient ribs arcing smoothly up out of the bog water!
        for side in (-1.0, 1.0):
            if i == 0 and side > 0:
                continue
            r_ang = yaw_r + side * math.pi * 0.5
            broken_tip = (i == 3 and side < 0) or (i == 1 and side > 0)
            _add_curved_dragon_rib(
                (rx + math.cos(r_ang) * 0.9, ry + math.sin(r_ang) * 0.9),
                r_ang,
                height=rib_h * (0.88 if side < 0 else 1.0),
                span_out=rib_span,
                r_base=0.44,
                r_tip=0.10,
                broken=broken_tip,
            )

    bmesh.ops.recalc_face_normals(bm_wood, faces=bm_wood.faces)
    bmesh.ops.recalc_face_normals(bm_bone, faces=bm_bone.faces)
    api["create_obj"]("Char_Witherbloom_Timber", bm_wood, col, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    api["create_obj"]("Char_Witherbloom_Herbs", bm_herb, col, PAL["lawn_quad_b"], PAL["lawn_quad_t"], mat=mat_cel)
    api["create_obj"]("Char_Witherbloom_Copper", bm_copper, col, "#6b4230", "#c48458", mat=mat_cel)
    # Pale moss-weathered chalky ivory fossil bone (unmistakable ancient dragon bone, grounded & mossy at waterline!)
    api["create_obj"]("Char_Witherbloom_DragonBones", bm_bone, col, "#7b8071", "#dad4c5", mat=mat_cel)
    api["create_obj"]("Char_Witherbloom_BioGlow", bm_bio, col, PAL["bayou_glow"], "#a0fff0", mat=mat_bio, ao_base=0.0)
    api["create_obj"]("Char_Witherbloom_Lanterns", bm_glow, col, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)


def build_all_college_character(cols, api):
    build_prismari_character(cols["prismari"], api)
    build_silverquill_character(cols["silverquill"], api)
    build_quandrix_character(cols["quandrix"], api)
    build_witherbloom_character(cols["witherbloom"], api)
