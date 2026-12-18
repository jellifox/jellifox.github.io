"""
Strixhaven University — Student Life Quarter, Characteristic Dormitories & Teaching Halls
=========================================================================================
Companion modular builder imported by build_full_campus.py:
  0. CENTRAL CAMPUS:
     - Central Trinity-Style Quadrangle Teaching Hall (Oxford Trinity College "回" Quad!)
     - Central Square Baroque Dormitory Palace (Symmetrical French-Baroque Mansard & Cupola!)
     - Everyday Student Life Quarter: Great Refectory Dining Hall, Campus Market & Bookshop Row,
       and Student Union + Infirmary Healing Garden
  1–5. ALL FIVE EQUAL COLLEGES (Compact Teaching Hall + Characteristic Student Dormitory each):
     - Silverquill : Oratory Teaching Hall & Ink-Spire Townhouse Dorms
     - Quandrix    : Octagonal Geometry Lecture Rotunda & Fibonacci Stepped Dorms
     - Witherbloom : Stilted Potioncraft Workshop Hall & Bayou Stilt-Root Treehouse Dorms
     - Prismari    : Elemental Atelier Studio Hall & Cliffside Terraced Atelier Dorms
     - Lorehold    : Scroll & Excavation Teaching Hall & Red-Sandstone Cloister Dorms

Strict Material & Anti-Clipping Standards:
  - Every building rests on a pre-registered flat TERRAIN_STAMP + 10m–15m deep retaining skirt.
  - Every window & door uses recessed architectural frames, mullions, and arched oak portals.
  - Clean restrained materials: 03_verdigris_bronze stays exclusive to Biblioplex; 01_biblioplex_trim
    uses clean `limestone` for walls and `filigree` ONCE per hero cornice frieze; ZERO cliff-strata
    or wet swamp-fungus textures pasted onto carved building walls!
"""

import math
import bmesh
from mathutils import Vector, Matrix


def _local_to_world(cx, cy, z0, rot_z, lx, ly, lz=0.0):
    rm = Matrix.Rotation(rot_z, 3, "Z")
    p = rm @ Vector((lx, ly, 0.0))
    return (cx + p.x, cy + p.y, z0 + lz)


# ---------------------------------------------------------------------------
# 1. CENTRAL CAMPUS — OXFORD TRINITY-STYLE "回" QUADRANGLE TEACHING HALL!
# ---------------------------------------------------------------------------
def build_central_trinity_quad(col, api):
    """
    Classic Oxford Trinity College closed 4-wing quadrangle ("回"字形教学楼):
      - 34m x 30m enclosed 2-story collegiate limestone quadrangle
      - Continuous inner ground-floor Gothic cloister arcade around 4-quadrant manicured lawn
      - Iconic North Gatehouse Bell Tower with carriageway portal, clock face & single gold frieze
      - Steep Oxford blue-slate pitched roofs, rhythmic gabled roof dormers & Tudor chimney stacks
    """
    cx, cy, z0 = -38.0, -100.0, 7.6
    rot = math.radians(10)
    PAL = api["PAL"]
    mat_cel = api["get_cel_mat"]()
    mat_win = api["get_emissive_mat"]("Mat_Window_Warm", PAL["window_warm"], strength=0.72)

    bm_stone, bm_trim, bm_frieze, bm_roof, bm_gold, bm_wood, bm_frame, bm_win, bm_lawn, bm_cyp = (
        bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(),
        bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    )

    def wp(lx, ly, lz=0.0):
        return _local_to_world(cx, cy, z0, rot, lx, ly, lz)

    # Deep bedrock retaining plinth skirt (ZERO floating cliff corners!)
    api["add_retaining_skirt_box"](bm_trim, 37.5, 33.5, z0 + 0.5, depth=14.0, loc=(cx, cy), rot_z=rot)
    api["add_box"](bm_trim, 36.6, 32.6, 0.6, loc=(cx, cy, z0 - 0.05), rot=(0, 0, rot))

    # --- FOUR CLOSED WINGS FORMING THE "回" QUADRANGLE ---
    wing_h = 8.4
    wing_d = 6.8
    # North & South wings (34m long x 6.8m deep), centered at ly = +11.6 and -11.6
    for sy in (11.6, -11.6):
        api["add_box"](bm_stone, 34.0, wing_d, wing_h, loc=wp(0, sy, 0.5), rot=(0, 0, rot))
        api["add_gable_roof"](bm_roof, 34.8, wing_d + 0.9, 4.2, loc=wp(0, sy, 0.5 + wing_h - 0.1), rot_z=rot)
        # Paired Tudor stone chimneys & rhythmic roof dormers
        for lx in (-12.5, -6.2, 6.2, 12.5):
            api["add_box"](bm_trim, 1.1, 1.1, 4.2, loc=wp(lx, sy, 0.5 + wing_h + 1.8), rot=(0, 0, rot))
            # Outer & inner dormer gables popping cleanly from the slate roof
            for side_d in (-1, 1):
                api["add_box"](bm_stone, 2.0, 2.0, 2.0, loc=wp(lx, sy + side_d * 2.1, 0.5 + wing_h + 0.3), rot=(0, 0, rot))
                api["add_gable_roof"](bm_roof, 2.4, 2.2, 1.35, loc=wp(lx, sy + side_d * 2.1, 0.5 + wing_h + 2.25), rot_z=rot + math.pi * 0.5)
        # Exterior framed collegiate mullioned windows (2 stories!)
        out_y = sy + (wing_d * 0.5 + 0.02 if sy > 0 else -(wing_d * 0.5 + 0.02))
        w_rot = rot + (math.pi if sy > 0 else 0.0)
        for lx in (-13.0, -9.2, -5.4, 5.4, 9.2, 13.0):
            api["add_framed_window"](bm_trim, bm_frame, bm_win, wp(lx, out_y, 1.8), w_rot, 1.55, 2.4, arched=True, cols=2, rows=2)
            api["add_framed_window"](bm_trim, bm_frame, bm_win, wp(lx, out_y, 5.3), w_rot, 1.50, 2.3, arched=True, cols=2, rows=2)
        # Inner courtyard cloister arcade (ground floor) + upper lecture hall windows!
        in_y = sy - (wing_d * 0.5 + 0.35 if sy > 0 else -(wing_d * 0.5 + 0.35))
        in_rot = rot + (0.0 if sy > 0 else math.pi)
        for lx in (-8.4, -4.2, 0.0, 4.2, 8.4):
            api["add_pointed_arch"](bm_trim, 4.0, 4.2, 0.52, 0.9, segs=8, loc=wp(lx, in_y, 0.5), rot_z=in_rot)
            api["add_framed_window"](bm_trim, bm_frame, bm_win, wp(lx, sy - (wing_d * 0.5 if sy > 0 else -wing_d * 0.5), 5.3), in_rot, 1.5, 2.3, arched=True, cols=2, rows=2)

    # East & West connecting wings (16.4m inner span x 6.8m wide), centered at lx = ±13.6
    for sx in (-13.6, 13.6):
        api["add_box"](bm_stone, wing_d, 16.8, wing_h, loc=wp(sx, 0, 0.5), rot=(0, 0, rot))
        api["add_gable_roof"](bm_roof, 17.6, wing_d + 0.9, 4.2, loc=wp(sx, 0, 0.5 + wing_h - 0.1), rot_z=rot + math.pi * 0.5)
        out_x = sx + (wing_d * 0.5 + 0.02 if sx > 0 else -(wing_d * 0.5 + 0.02))
        w_rot = rot + (math.pi * 0.5 if sx > 0 else -math.pi * 0.5)
        for ly in (-5.6, -1.8, 1.8, 5.6):
            api["add_framed_window"](bm_trim, bm_frame, bm_win, wp(out_x, ly, 1.8), w_rot, 1.55, 2.4, arched=True, cols=2, rows=2)
            api["add_framed_window"](bm_trim, bm_frame, bm_win, wp(out_x, ly, 5.3), w_rot, 1.50, 2.3, arched=True, cols=2, rows=2)
        in_x = sx - (wing_d * 0.5 + 0.35 if sx > 0 else -(wing_d * 0.5 + 0.35))
        in_rot = rot + (-math.pi * 0.5 if sx > 0 else math.pi * 0.5)
        for ly in (-5.4, -1.8, 1.8, 5.4):
            api["add_pointed_arch"](bm_trim, 3.5, 4.2, 0.48, 0.9, segs=8, loc=wp(in_x, ly, 0.5), rot_z=in_rot)

    # --- ICONIC OXFORD TRINITY GATEHOUSE BELL TOWER (Center of North Wing facing Archway Commons!) ---
    tx, ty = 0.0, 12.2
    tw_h = 16.5
    api["add_box"](bm_stone, 9.2, 8.6, tw_h, loc=wp(tx, ty, 0.5), rot=(0, 0, rot))
    # ONE single embossed gold filigree cornice frieze crowning the Gatehouse Tower!
    api["add_box"](bm_frieze, 9.6, 9.0, 1.15, loc=wp(tx, ty, 0.5 + tw_h - 1.5), rot=(0, 0, rot))
    api["add_box"](bm_trim,   9.8, 9.2, 0.75, loc=wp(tx, ty, 0.5 + tw_h - 0.1), rot=(0, 0, rot))
    # 4 octagonal corner stair turrets with gilded pinnacles
    for ox in (-4.4, 4.4):
        for oy in (-4.1, 4.1):
            api["add_cyl"](bm_trim, 1.05, 0.95, tw_h + 2.4, 8, loc=wp(tx + ox, ty + oy, 0.5))
            api["add_cyl"](bm_roof, 1.15, 0.08, 2.8, 8, loc=wp(tx + ox, ty + oy, 0.5 + tw_h + 2.4))
            api["add_cyl"](bm_gold, 0.14, 0.02, 1.1, 6, loc=wp(tx + ox, ty + oy, 0.5 + tw_h + 5.2))
    # Central bell cupola lantern atop the Gatehouse
    api["add_cyl"](bm_trim, 2.5, 2.4, 2.4, 8, loc=wp(tx, ty, 0.5 + tw_h + 0.6))
    api["add_cyl"](bm_roof, 2.8, 0.12, 4.2, 8, loc=wp(tx, ty, 0.5 + tw_h + 3.0))
    api["add_cyl"](bm_gold, 0.18, 0.02, 1.8, 6, loc=wp(tx, ty, 0.5 + tw_h + 7.1))
    # Grand arched oak collegiate gatehouse portal + gilded clock medallion + upper belfry window!
    api["add_arched_portal"](bm_trim, bm_wood, bm_gold, bm_win, wp(tx, ty + 4.32, 0.5), rot + math.pi, width=4.0, height=5.8)
    api["add_framed_window"](bm_trim, bm_frame, bm_win, wp(tx, ty + 4.32, 7.6), rot + math.pi, width=2.8, height=4.0, arched=True, cols=3, rows=3)
    api["add_cyl"](bm_gold, 1.25, 1.25, 0.25, 20, loc=wp(tx, ty + 4.42, 13.5), rot=(math.pi * 0.5, 0.0, rot), center_z=True)

    # --- MANICURED INNER QUAD LAWN, CROSS WALKWAYS & CENTRAL SUNDIAL FOUNTAIN ---
    for qx in (-4.4, 4.4):
        for qy in (-3.6, 3.6):
            api["add_box"](bm_lawn, 6.8, 5.2, 0.28, loc=wp(qx, qy, 0.55), rot=(0, 0, rot))
            # Clipped dark scholar cypresses accenting the 4 lawn corners
            cx_p = wp(qx * 0.58, qy * 0.58, 0.8)
            api["add_cyl"](bm_cyp, 0.58, 0.06, 4.2, 6, loc=cx_p)
    # Central classical carved sundial/fountain pedestal in the heart of the quad
    api["add_cyl"](bm_trim, 2.1, 1.8, 0.65, 16, loc=wp(0, 0, 0.55))
    api["add_cyl"](bm_trim, 0.55, 0.42, 2.0, 10, loc=wp(0, 0, 1.2))
    api["add_cyl"](bm_gold, 0.72, 0.72, 0.16, 12, loc=wp(0, 0, 3.2))

    api["create_obj"]("TrinityQuad_Masonry", bm_stone, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=13.0, uv_band="limestone")
    api["create_obj"]("TrinityQuad_Trim", bm_trim, col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=11.0, uv_band="limestone")
    api["create_obj"]("TrinityQuad_GoldFrieze", bm_frieze, col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=9.0, uv_band="filigree")
    api["create_obj"]("TrinityQuad_SlateRoofs", bm_roof, col, PAL["oxford_slate_b"], PAL["oxford_slate_t"], mat=mat_cel)
    api["create_obj"]("TrinityQuad_Gold", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    api["create_obj"]("TrinityQuad_OakDoors", bm_wood, col, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    api["create_obj"]("TrinityQuad_WindowFrames", bm_frame, col, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    api["create_obj"]("TrinityQuad_Windows", bm_win, col, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)
    api["create_obj"]("TrinityQuad_CourtyardLawn", bm_lawn, col, PAL["lawn_quad_b"], PAL["lawn_quad_t"], mat=mat_cel)
    api["create_obj"]("TrinityQuad_Cypresses", bm_cyp, col, PAL["cypress_bot"], PAL["cypress_top"], mat=mat_cel)


# ---------------------------------------------------------------------------
# 2. CENTRAL CAMPUS — SQUARE SYMMETRICAL BAROQUE FIRST-YEAR DORMITORY PALACE!
# ---------------------------------------------------------------------------
def build_central_baroque_dorms(col, api):
    """
    Regal square symmetrical Baroque palace dormitory (方正巴洛克宿舍):
      - 28m x 23m symmetrical palace block with projecting corner pavilions & central pediment risalit
      - Rusticated ground floor, paired pilasters, 2-tier tall mullioned Baroque windows
      - ONE single embossed gold filigree cornice frieze wrapping the roofline
      - Steep French-Baroque Mansard slate roof, dormer windows, gilded ridge cresting & central cupola!
      - Formal stone balustrade terrace steps & clipped parterre garden beds
    """
    cx, cy, z0 = 38.0, -96.0, 9.0
    rot = math.radians(-12)
    PAL = api["PAL"]
    mat_cel = api["get_cel_mat"]()
    mat_win = api["get_emissive_mat"]("Mat_Window_Warm", PAL["window_warm"], strength=0.72)

    bm_stone, bm_trim, bm_frieze, bm_roof, bm_gold, bm_wood, bm_frame, bm_win, bm_hedge = (
        bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(),
        bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    )

    def wp(lx, ly, lz=0.0):
        return _local_to_world(cx, cy, z0, rot, lx, ly, lz)

    # Deep bedrock retaining skirt + formal Baroque arrival terrace
    api["add_retaining_skirt_box"](bm_trim, 33.5, 29.0, z0 + 0.6, depth=14.0, loc=(cx, cy), rot_z=rot)
    api["add_box"](bm_trim, 32.8, 28.2, 0.7, loc=(cx, cy, z0 - 0.05), rot=(0, 0, rot))

    # Main 3-story square Baroque palace body (27m x 21m x 11.4m)
    body_h = 11.4
    api["add_box"](bm_stone, 27.0, 21.0, body_h, loc=wp(0, 0, 0.6), rot=(0, 0, rot))
    # Rusticated ground-floor plinth belt course
    api["add_box"](bm_trim,  27.8, 21.8, 3.4, loc=wp(0, 0, 0.6), rot=(0, 0, rot))
    api["add_box"](bm_trim,  28.2, 22.2, 0.45, loc=wp(0, 0, 4.0), rot=(0, 0, rot))

    # 4 Projecting Corner Baroque Pavilions (Avant-Corps!)
    for ox in (-11.8, 11.8):
        for oy in (-9.0, 9.0):
            api["add_box"](bm_stone, 5.2, 4.6, body_h + 0.4, loc=wp(ox, oy, 0.6), rot=(0, 0, rot))
            # Corner pavilion Mansard cap
            api["add_cyl"](bm_roof, 3.6, 1.8, 4.0, 4, loc=wp(ox, oy, 0.6 + body_h + 0.4), rot=(0, 0, rot + math.pi * 0.25))
            api["add_cyl"](bm_gold, 1.9, 1.9, 0.25, 4, loc=wp(ox, oy, 0.6 + body_h + 4.4), rot=(0, 0, rot + math.pi * 0.25))

    # Central Projecting Pedimented Entrance Pavilion (Risalit) projecting proudly clear of Mansard slope!
    for sy in (11.2, -11.2):
        s_rot = rot + (math.pi if sy > 0 else 0.0)
        api["add_box"](bm_stone, 9.6, 3.2, body_h + 0.6, loc=wp(0, sy, 0.6), rot=(0, 0, rot))
        # Paired classical pilasters framing the entrance pavilion
        for px in (-4.3, -2.8, 2.8, 4.3):
            api["add_box"](bm_trim, 0.68, 0.62, 7.8, loc=wp(px, sy + (1.62 if sy > 0 else -1.62), 4.1), rot=(0, 0, rot))
        # Proud triangular Baroque Stone Pediment sitting cleanly in front of the Mansard roof!
        api["add_gable_roof"](bm_trim, 3.6, 10.6, 3.2, loc=wp(0, sy, 0.6 + body_h + 0.5), rot_z=rot + math.pi * 0.5)
        api["add_cyl"](bm_gold, 1.05, 1.05, 0.35, 16, loc=wp(0, sy + (1.82 if sy > 0 else -1.82), 0.6 + body_h + 1.65), rot=(math.pi * 0.5, 0.0, rot), center_z=True)
        # Grand Baroque arched oak portal + upper noble window
        api["add_arched_portal"](bm_trim, bm_wood, bm_gold, bm_win, wp(0, sy + (1.62 if sy > 0 else -1.62), 0.6), s_rot, width=3.4, height=4.8)
        api["add_framed_window"](bm_trim, bm_frame, bm_win, wp(0, sy + (1.62 if sy > 0 else -1.62), 6.4), s_rot, width=2.4, height=3.6, arched=True, cols=2, rows=3)

    # ONE single embossed gold filigree cornice frieze wrapping the entire Baroque roofline!
    api["add_box"](bm_frieze, 28.0, 22.0, 1.10, loc=wp(0, 0, 0.6 + body_h - 1.3), rot=(0, 0, rot))
    api["add_box"](bm_trim,   28.6, 22.6, 0.65, loc=wp(0, 0, 0.6 + body_h - 0.1), rot=(0, 0, rot))

    # Rhythmic Baroque windows & pilasters along North/South & East/West wings
    for sy in (10.52, -10.52):
        w_rot = rot + (math.pi if sy > 0 else 0.0)
        for lx in (-11.8, -7.2, 7.2, 11.8):
            api["add_framed_window"](bm_trim, bm_frame, bm_win, wp(lx, sy, 4.8), w_rot, 1.55, 2.6, arched=False, cols=2, rows=2)
            api["add_framed_window"](bm_trim, bm_frame, bm_win, wp(lx, sy, 8.2), w_rot, 1.55, 2.4, arched=True,  cols=2, rows=2)
    for sx in (-13.52, 13.52):
        w_rot = rot + (math.pi * 0.5 if sx > 0 else -math.pi * 0.5)
        for ly in (-5.6, 0.0, 5.6):
            api["add_framed_window"](bm_trim, bm_frame, bm_win, wp(sx, ly, 4.8), w_rot, 1.55, 2.6, arched=False, cols=2, rows=2)
            api["add_framed_window"](bm_trim, bm_frame, bm_win, wp(sx, ly, 8.2), w_rot, 1.55, 2.4, arched=True,  cols=2, rows=2)

    # Steep French-Baroque Mansard Hip Roof + Gilded Ridge Crest + Central Baroque Cupola Dome!
    api["add_cyl"](bm_roof, 18.8, 12.6, 4.6, 4, loc=wp(0, 0, 0.6 + body_h + 0.4), rot=(0, 0, rot + math.pi * 0.25))
    api["add_box"](bm_gold, 17.5, 11.5, 0.35, loc=wp(0, 0, 0.6 + body_h + 5.15), rot=(0, 0, rot))
    # Baroque Dormer Windows popping cleanly along front & rear Mansard slopes
    for sy_d in (8.6, -8.6):
        for lx in (-7.2, 7.2):
            api["add_box"](bm_stone, 2.0, 2.0, 2.4, loc=wp(lx, sy_d, 0.6 + body_h + 0.8), rot=(0, 0, rot))
            api["add_gable_roof"](bm_roof, 2.4, 2.2, 1.3, loc=wp(lx, sy_d, 0.6 + body_h + 3.15), rot_z=rot + math.pi * 0.5)
    # Ornate Central Octagonal Baroque Cupola Lantern Dome!
    cup_z = 0.6 + body_h + 5.2
    api["add_cyl"](bm_stone, 4.4, 4.2, 3.2, 8, loc=wp(0, 0, cup_z))
    api["add_cyl"](bm_roof,  4.5, 2.4, 3.6, 8, loc=wp(0, 0, cup_z + 3.1))
    api["add_cyl"](bm_gold,  2.5, 0.14, 3.8, 8, loc=wp(0, 0, cup_z + 6.6))
    for k in range(8):
        a = rot + 2.0 * math.pi * k / 8
        api["add_framed_window"](bm_trim, bm_frame, bm_win, wp(math.cos(a) * 4.2, math.sin(a) * 4.2, cup_z + 0.5), a + math.pi * 0.5, 1.15, 2.0, arched=True, cols=1, rows=2)

    # Formal Baroque Parterre Hedges & Sweeping Balustrade Steps on BOTH North (Avenue) & South (Harbor Overlook) facades!
    for sy_g in (1.0, -1.0):
        for lx in (-9.5, 9.5):
            api["add_box"](bm_hedge, 6.4, 2.6, 0.85, loc=wp(lx, sy_g * 12.6, 0.65), rot=(0, 0, rot))
        for st in range(3):
            api["add_box"](bm_trim, 8.4, 1.1, 0.35, loc=wp(0, sy_g * (12.5 + st * 0.7), 0.45 - st * 0.14), rot=(0, 0, rot))
        for sx_u in (-4.6, 4.6):
            api["add_cyl"](bm_trim, 0.45, 0.36, 1.6, 8, loc=wp(sx_u, sy_g * 13.6, 0.55))
            api["add_cyl"](bm_gold, 0.32, 0.42, 0.65, 8, loc=wp(sx_u, sy_g * 13.6, 2.15))

    api["create_obj"]("BaroqueDorms_Masonry", bm_stone, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=13.0, uv_band="limestone")
    api["create_obj"]("BaroqueDorms_Trim", bm_trim, col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=11.0, uv_band="limestone")
    api["create_obj"]("BaroqueDorms_GoldFrieze", bm_frieze, col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=9.0, uv_band="filigree")
    api["create_obj"]("BaroqueDorms_MansardRoof", bm_roof, col, PAL["baroque_roof_b"], PAL["baroque_roof_t"], mat=mat_cel)
    api["create_obj"]("BaroqueDorms_Gold", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    api["create_obj"]("BaroqueDorms_OakDoors", bm_wood, col, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    api["create_obj"]("BaroqueDorms_WindowFrames", bm_frame, col, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    api["create_obj"]("BaroqueDorms_Windows", bm_win, col, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)
    api["create_obj"]("BaroqueDorms_Hedges", bm_hedge, col, PAL["lawn_quad_b"], PAL["lawn_quad_t"], mat=mat_cel)


# ---------------------------------------------------------------------------
# 3. CENTRAL CAMPUS — EVERYDAY STUDENT LIFE QUARTER (Refectory, Market Row, Union)
# ---------------------------------------------------------------------------
def build_central_everyday_life(col, api):
    """Great Refectory Dining Hall, Campus Market & Bookshop Row, Student Union & Infirmary Garden."""
    PAL = api["PAL"]
    mat_cel = api["get_cel_mat"]()
    mat_win = api["get_emissive_mat"]("Mat_Window_Warm", PAL["window_warm"], strength=0.72)
    mat_bio = api["get_emissive_mat"]("Mat_Bayou_Glow", PAL["bayou_glow"], strength=0.82)

    bm_stone, bm_plaster, bm_wood, bm_roof_s, bm_roof_b, bm_gold, bm_frame, bm_win, bm_leaf, bm_bio = (
        bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(),
        bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    )

    # --- A. GREAT REFECTORY & DINING HALL (0.0, -108.0, z=10.8 — commanding elevated south terrace!) ---
    rx, ry, rz = 0.0, -108.0, 10.8
    api["add_retaining_skirt_box"](bm_stone, 27.0, 18.0, rz + 0.5, depth=16.0, loc=(rx, ry))
    api["add_box"](bm_stone, 21.0, 11.4, 7.4, loc=(rx, ry, rz + 0.5))
    api["add_gable_roof"](bm_roof_s, 22.0, 12.6, 5.2, loc=(rx, ry, rz + 7.8))
    # Central gothic dining-hall louvred smoke-lantern turret
    api["add_cyl"](bm_wood, 1.5, 1.4, 2.8, 8, loc=(rx, ry, rz + 12.6))
    api["add_cyl"](bm_gold, 1.7, 0.08, 3.2, 8, loc=(rx, ry, rz + 15.4))
    # Buttresses + tall glowing refectory dining lancet windows + twin stone kitchen chimneys
    for lx in (-8.0, -4.0, 0.0, 4.0, 8.0):
        api["add_box"](bm_stone, 0.72, 1.0, 7.4, loc=(rx + lx, ry + 5.85, rz + 0.5))
        api["add_box"](bm_stone, 0.72, 1.0, 7.4, loc=(rx + lx, ry - 5.85, rz + 0.5))
    for lx in (-6.0, -2.0, 2.0, 6.0):
        api["add_framed_window"](bm_stone, bm_frame, bm_win, (rx + lx, ry + 5.72, rz + 2.0), math.pi, 1.65, 4.2, arched=True, cols=2, rows=3)
        api["add_framed_window"](bm_stone, bm_frame, bm_win, (rx + lx, ry - 5.72, rz + 2.0), 0.0,     1.65, 4.2, arched=True, cols=2, rows=3)
    api["add_box"](bm_stone, 1.5, 1.5, 13.5, loc=(rx - 9.8, ry - 4.4, rz + 0.5))
    api["add_box"](bm_stone, 1.5, 1.5, 13.5, loc=(rx + 9.8, ry - 4.4, rz + 0.5))
    # Entrance gabled porch facing Archway Commons (North) + outdoor communal banquet tables
    api["add_box"](bm_stone, 5.0, 2.8, 4.8, loc=(rx, ry + 6.8, rz + 0.5))
    api["add_gable_roof"](bm_roof_s, 3.4, 5.6, 2.2, loc=(rx, ry + 6.8, rz + 5.25), rot_z=math.pi * 0.5)
    api["add_arched_portal"](bm_stone, bm_wood, bm_gold, bm_win, (rx, ry + 8.22, rz + 0.5), math.pi, width=2.8, height=4.2)
    for tx_o in (-7.2, 7.2):
        api["add_box"](bm_wood, 3.2, 1.2, 0.16, loc=(rx + tx_o, ry + 8.4, rz + 1.35))
        api["add_box"](bm_wood, 2.6, 0.9, 0.85, loc=(rx + tx_o, ry + 8.4, rz + 0.5))
        api["add_cyl"](bm_win,  0.18, 0.06, 0.35, 6, loc=(rx + tx_o, ry + 8.4, rz + 1.52))

    # --- B. CAMPUS MARKET ROW & BOOKSHOP (35.0, -54.0, z=6.6, rot=22°) ---
    mx, my, mz = 35.0, -54.0, 6.6
    m_rot = math.radians(22)
    def mp(lx, ly, lz=0.0):
        return _local_to_world(mx, my, mz, m_rot, lx, ly, lz)

    api["add_retaining_skirt_box"](bm_stone, 24.5, 13.5, mz + 0.45, depth=10.0, loc=(mx, my), rot_z=m_rot)
    # 3 distinct medieval half-timbered student shops (Bookshop, Stationer, Apothecary)
    shops = [
        (-7.4, 6.4, 5.6, 4.2, 2.8, bm_roof_b),  # Scroll & Tome Bookshop (burgundy roof)
        ( 0.0, 6.8, 6.0, 5.2, 3.4, bm_roof_s),  # Quill & Parchment Stationer (taller slate gable)
        ( 7.4, 6.4, 5.6, 4.4, 2.8, bm_roof_b),  # Arcane Apothecary (burgundy roof)
    ]
    for sx_o, sw, sd, sh, srh, r_bm in shops:
        api["add_box"](bm_stone,   sw, sd, 1.8, loc=mp(sx_o, 0.8, 0.45), rot=(0, 0, m_rot))
        api["add_box"](bm_plaster, sw + 0.3, sd + 0.3, sh - 1.6, loc=mp(sx_o, 0.8, 2.2), rot=(0, 0, m_rot))
        api["add_gable_roof"](r_bm, sw + 0.9, sd + 1.0, srh, loc=mp(sx_o, 0.8, 0.6 + sh), rot_z=m_rot)
        # 3D half-timber corner posts & shop awning beam
        for bx in (-sw * 0.5, 0.0, sw * 0.5):
            api["add_box"](bm_wood, 0.22, 0.22, sh - 1.5, loc=mp(sx_o + bx, 0.8 - sd * 0.52, 2.2), rot=(0, 0, m_rot))
        api["add_box"](bm_wood, sw + 0.4, 1.5, 0.24, loc=mp(sx_o, 0.8 - sd * 0.55 - 0.5, 2.95), rot=(0.24, 0, m_rot))
        # Shop door + mullioned shop display window + upper attic window (front & rear for 360 views!)
        api["add_arched_portal"](bm_stone, bm_wood, bm_gold, bm_win, mp(sx_o - 1.3, 0.8 - sd * 0.52, 0.45), m_rot, width=1.15, height=2.1)
        api["add_framed_window"](bm_stone, bm_frame, bm_win, mp(sx_o + 1.3, 0.8 - sd * 0.52, 1.1), m_rot, width=1.7, height=1.35, arched=False, cols=3, rows=2)
        api["add_framed_window"](bm_stone, bm_frame, bm_win, mp(sx_o, 0.8 - sd * 0.54, 3.4), m_rot, width=1.4, height=1.35, arched=True, cols=2, rows=2)
        api["add_framed_window"](bm_stone, bm_frame, bm_win, mp(sx_o - 1.4, 0.8 + sd * 0.54, 2.8), m_rot + math.pi, width=1.25, height=1.35, arched=False, cols=2, rows=2)
        api["add_framed_window"](bm_stone, bm_frame, bm_win, mp(sx_o + 1.4, 0.8 + sd * 0.54, 2.8), m_rot + math.pi, width=1.25, height=1.35, arched=False, cols=2, rows=2)
    # Market streetlamps, supply barrels & apothecary glowing flask display
    for lx in (-10.8, 0.0, 10.8):
        api["add_cyl"](bm_wood, 0.16, 0.10, 3.8, 6, loc=mp(lx, -4.4, 0.45))
        api["add_cyl"](bm_win,  0.22, 0.22, 0.50, 6, loc=mp(lx, -4.4, 4.25))
    api["add_cyl"](bm_bio, 0.35, 0.25, 0.65, 8, loc=mp(9.2, -2.4, 0.45))
    api["add_cyl"](bm_wood, 0.45, 0.45, 0.92, 10, loc=mp(-9.4, -2.5, 0.45))

    # --- C. STUDENT UNION CLUBHOUSE & INFIRMARY HEALING GARDEN (64.0, -60.0, z=7.6) ---
    ux, uy, uz = 64.0, -60.0, 7.6
    api["add_retaining_skirt_cyl"](bm_stone, 11.2, uz + 0.45, depth=10.0, segs=24, loc=(ux, uy))
    # Two-story Student Clubhouse & Infirmary manor on west half of terrace
    api["add_box"](bm_stone,   8.8, 6.2, 4.6, loc=(ux - 2.6, uy + 1.4, uz + 0.45), rot=(0, 0, math.radians(-18)))
    api["add_gable_roof"](bm_roof_s, 9.6, 7.0, 3.2, loc=(ux - 2.6, uy + 1.4, uz + 5.0), rot_z=math.radians(-18))
    api["add_arched_portal"](bm_stone, bm_wood, bm_gold, bm_win, _local_to_world(ux - 2.6, uy + 1.4, uz + 0.45, math.radians(-18), 0.0, -3.12), math.radians(-18), width=1.6, height=2.6)
    for wx_o in (-2.5, 2.5):
        api["add_framed_window"](bm_stone, bm_frame, bm_win, _local_to_world(ux - 2.6, uy + 1.4, uz + 1.8, math.radians(-18), wx_o, -3.12), math.radians(-18), 1.25, 1.8, arched=True, cols=2, rows=2)
    # Serene Circular Medicinal Healing Garden Rotunda Pavilion on east half of terrace!
    gx, gy = ux + 4.8, uy - 2.2
    api["add_cyl"](bm_stone, 3.6, 3.5, 0.45, 12, loc=(gx, gy, uz + 0.45))
    for k in range(6):
        a = 2.0 * math.pi * k / 6
        api["add_cyl"](bm_stone, 0.24, 0.20, 3.4, 8, loc=(gx + math.cos(a) * 3.0, gy + math.sin(a) * 3.0, uz + 0.9))
    api["add_cyl"](bm_roof_b, 3.9, 0.12, 2.6, 12, loc=(gx, gy, uz + 4.3))
    api["add_cyl"](bm_gold,   0.18, 0.02, 1.1, 6, loc=(gx, gy, uz + 6.9))
    api["add_cyl"](bm_bio,    0.75, 0.65, 0.55, 10, loc=(gx, gy, uz + 0.95))
    # Surrounding raised herb beds
    for a_deg in (40, 120, 220, 300):
        a = math.radians(a_deg)
        api["add_cyl"](bm_leaf, 1.25, 1.15, 0.48, 8, loc=(gx + math.cos(a) * 4.8, gy + math.sin(a) * 4.8, uz + 0.55))

    api["create_obj"]("StudentLife_Stone", bm_stone, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=12.0, uv_band="limestone")
    api["create_obj"]("StudentLife_Plaster", bm_plaster, col, PAL["plaster_b"], PAL["plaster_t"], mat=mat_cel)
    api["create_obj"]("StudentLife_Timber", bm_wood, col, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    api["create_obj"]("StudentLife_SlateRoofs", bm_roof_s, col, PAL["oxford_slate_b"], PAL["oxford_slate_t"], mat=mat_cel)
    api["create_obj"]("StudentLife_BurgundyRoofs", bm_roof_b, col, PAL["market_burg_b"], PAL["market_burg_t"], mat=mat_cel)
    api["create_obj"]("StudentLife_Gold", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    api["create_obj"]("StudentLife_WindowFrames", bm_frame, col, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    api["create_obj"]("StudentLife_Windows", bm_win, col, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)
    api["create_obj"]("StudentLife_HerbBeds", bm_leaf, col, PAL["lawn_quad_b"], PAL["lawn_quad_t"], mat=mat_cel)
    api["create_obj"]("StudentLife_HealingGlow", bm_bio, col, PAL["bayou_glow"], "#a0fff0", mat=mat_bio, ao_base=0.0)


# ---------------------------------------------------------------------------
# 4. ALL FIVE COLLEGES — COMPACT TEACHING HALLS & CHARACTERISTIC DORMITORIES!
# ---------------------------------------------------------------------------
def build_five_college_halls_and_dorms(cols, api):
    PAL = api["PAL"]
    mat_cel = api["get_cel_mat"]()
    mat_win = api["get_emissive_mat"]("Mat_Window_Warm", PAL["window_warm"], strength=0.72)
    mat_pool = api["get_emissive_mat"]("Mat_Quandrix_Pool", "#429ca6", strength=0.45)
    mat_ice = api["get_emissive_mat"]("Mat_Prismari_Ice", PAL["prism_ice"], strength=1.12)
    mat_fire = api["get_emissive_mat"]("Mat_Prismari_Fire", PAL["prism_fire"], strength=1.18)

    # ==================== 1. SILVERQUILL TEACHING & INK-SPIRE DORMS ====================
    c_sq = cols["silverquill"]
    bm_iv, bm_ob, bm_gd, bm_wd, bm_fr, bm_wn = (bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new())

    # A. Silverquill Oratory Teaching Hall (-36.0, 166.0, z=18.0) — Compact sleek B&W lecture hall!
    sx, sy, sz, s_rot = -36.0, 166.0, 18.0, math.radians(-14)
    def sp(lx, ly, lz=0.0):
        return _local_to_world(sx, sy, sz, s_rot, lx, ly, lz)
    api["add_retaining_skirt_box"](bm_iv, 19.0, 14.5, sz + 0.6, depth=13.0, loc=(sx, sy), rot_z=s_rot)
    api["add_box"](bm_iv, 14.8, 9.6, 7.6, loc=sp(0, 0, 0.6), rot=(0, 0, s_rot))
    api["add_gable_roof"](bm_ob, 15.8, 10.6, 4.2, loc=sp(0, 0, 8.1), rot_z=s_rot)
    api["add_cyl"](bm_ob, 2.2, 0.08, 7.2, 4, loc=sp(0, 0, 12.1), rot=(0, 0, s_rot + math.pi * 0.25))
    api["add_cyl"](bm_gd, 0.14, 0.02, 1.8, 6, loc=sp(0, 0, 19.2))
    api["add_arched_portal"](bm_ob, bm_wd, bm_gd, bm_wn, sp(0, -4.82, 0.6), s_rot, width=2.6, height=4.4)
    for lx in (-4.4, 4.4):
        api["add_framed_window"](bm_ob, bm_fr, bm_wn, sp(lx, -4.82, 2.0), s_rot, 1.6, 4.2, arched=True, cols=2, rows=3)
    # Outdoor semicircular debate podium in front of Teaching Hall
    api["add_cyl"](bm_ob, 3.2, 3.0, 0.75, 16, loc=sp(0, -6.6, 0.6))
    api["add_cyl"](bm_gd, 0.45, 0.28, 1.4, 6, loc=sp(0, -6.6, 1.35))

    # B. Silverquill Ink-Spire Townhouse Dorms (40.0, 162.0, z=17.5) — 3 Tall Slender B&W Spire Towers!
    dx, dy, dz, d_rot = 40.0, 162.0, 17.5, math.radians(16)
    def dp(lx, ly, lz=0.0):
        return _local_to_world(dx, dy, dz, d_rot, lx, ly, lz)
    api["add_retaining_skirt_box"](bm_iv, 21.5, 14.5, dz + 0.6, depth=13.0, loc=(dx, dy), rot_z=d_rot)
    for ox, tw, td, th, sh in [(-6.2, 5.4, 7.2, 10.2, 7.6), (0.0, 6.2, 8.2, 13.0, 9.8), (6.2, 5.4, 7.2, 10.6, 7.8)]:
        api["add_box"](bm_iv, tw, td, th, loc=dp(ox, 0, 0.6), rot=(0, 0, d_rot))
        api["add_cyl"](bm_ob, tw * 0.68, 0.08, sh, 4, loc=dp(ox, 0, 0.6 + th), rot=(0, 0, d_rot + math.pi * 0.25))
        api["add_cyl"](bm_gd, 0.14, 0.02, 2.0, 6, loc=dp(ox, 0, 0.6 + th + sh))
        # Wrought-iron Juliet balcony + arched dorm windows
        api["add_box"](bm_fr, tw * 0.55, 0.9, 0.75, loc=dp(ox, -td * 0.5 - 0.35, 5.4), rot=(0, 0, d_rot))
        api["add_framed_window"](bm_ob, bm_fr, bm_wn, dp(ox, -td * 0.52, 5.6), d_rot, 1.45, 2.8, arched=True, cols=2, rows=2)
        api["add_framed_window"](bm_ob, bm_fr, bm_wn, dp(ox, -td * 0.52, 2.0), d_rot, 1.35, 2.4, arched=True, cols=2, rows=2)
    api["add_arched_portal"](bm_ob, bm_wd, bm_gd, bm_wn, dp(0, -4.12, 0.6), d_rot, width=2.2, height=3.6)

    api["create_obj"]("Silverquill_HallsDorms_Ivory", bm_iv, c_sq, PAL["silver_ivory_b"], PAL["silver_ivory_t"], mat=mat_cel, tex_slug="04_silverquill_marble", tile_m=14.0, uv_band="ivory")
    api["create_obj"]("Silverquill_HallsDorms_Obsidian", bm_ob, c_sq, PAL["silver_obsid_b"], PAL["silver_obsid_t"], mat=mat_cel)
    api["create_obj"]("Silverquill_HallsDorms_Gold", bm_gd, c_sq, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    api["create_obj"]("Silverquill_HallsDorms_Wood", bm_wd, c_sq, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    api["create_obj"]("Silverquill_HallsDorms_Frames", bm_fr, c_sq, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    api["create_obj"]("Silverquill_HallsDorms_Windows", bm_wn, c_sq, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)

    # ==================== 2. QUANDRIX TEACHING ROTUNDA & FIBONACCI DORMS ====================
    c_qd = cols["quandrix"]
    bm_qs, bm_qt, bm_qg, bm_qf, bm_qw, bm_qp, bm_ql = (
        bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    )

    # A. Quandrix Octagonal Geometry Lecture Rotunda (88.0, 70.0, z=6.5)
    qx, qy, qz = 88.0, 70.0, 6.5
    api["add_retaining_skirt_cyl"](bm_qt, 10.6, qz + 0.5, depth=11.0, segs=16, loc=(qx, qy))
    api["add_cyl"](bm_qs, 8.2, 8.0, 7.6, 8, loc=(qx, qy, qz + 0.5))
    api["add_cyl"](bm_qt, 8.8, 8.6, 0.75, 8, loc=(qx, qy, qz + 8.0))
    api["add_cyl"](bm_qs, 7.8, 3.8, 3.4, 8, loc=(qx, qy, qz + 8.7))
    for k in range(8):
        a = 2.0 * math.pi * k / 8 + math.pi / 8
        api["add_framed_window"](bm_qt, bm_qf, bm_qw, (qx + math.cos(a) * 7.55, qy + math.sin(a) * 7.55, qz + 2.4), a + math.pi * 0.5, 1.8, 4.0, arched=True, cols=2, rows=3)
    # Spinning gilded bronze armillary astrolabe crowning the Geometry Rotunda!
    bm_ast = bmesh.new()
    api["add_cyl"](bm_ast, 3.2, 3.2, 0.22, 24, loc=(0, 0, 0), rot=(0.6, 0.2, 0.0), center_z=True)
    api["add_cyl"](bm_ast, 2.4, 2.4, 0.18, 20, loc=(0, 0, 0), rot=(-0.5, 0.8, 0.3), center_z=True)
    api["create_obj"]("SPIN_Quandrix_Astrolabe", bm_ast, c_qd, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel, loc=(qx, qy, qz + 14.5))

    # B. Quandrix Fibonacci Stepped Cantilever Dorms (132.0, 52.0, z=5.0, rot=28°)
    fx, fy, fz, f_rot = 132.0, 52.0, 5.0, math.radians(28)
    def qp(lx, ly, lz=0.0):
        return _local_to_world(fx, fy, fz, f_rot, lx, ly, lz)
    api["add_retaining_skirt_box"](bm_qt, 21.5, 15.5, fz + 0.5, depth=12.0, loc=(fx, fy), rot_z=f_rot)
    # 3 golden-ratio stepping terraced stories with rooftop emerald gardens & shallow reflecting pools!
    for tier_z, w, d, h in [(0.5, 18.0, 12.0, 3.6), (4.1, 13.0, 9.2, 3.4), (7.5, 8.4, 6.4, 3.2)]:
        api["add_box"](bm_qs, w, d, h, loc=qp(0, 0, tier_z), rot=(0, 0, f_rot))
        api["add_box"](bm_qt, w + 0.6, d + 0.6, 0.38, loc=qp(0, 0, tier_z + h - 0.1), rot=(0, 0, f_rot))
        if tier_z < 7.0:
            api["add_box"](bm_qp, w - 1.4, 1.4, 0.18, loc=qp(0, -d * 0.5 + 1.0, tier_z + h + 0.22), rot=(0, 0, f_rot))
            api["add_box"](bm_ql, w - 1.4, 1.2, 0.24, loc=qp(0,  d * 0.5 - 0.9, tier_z + h + 0.22), rot=(0, 0, f_rot))
        for wx_o in (-w * 0.30, 0.0, w * 0.30):
            api["add_framed_window"](bm_qt, bm_qf, bm_qw, qp(wx_o, -d * 0.51, tier_z + 0.8), f_rot, 1.5, 1.9, arched=False, cols=2, rows=2)
    api["add_cyl"](bm_qg, 1.8, 0.12, 3.0, 4, loc=qp(0, 0, 11.0), rot=(0, 0, f_rot + math.pi * 0.25))

    api["create_obj"]("Quandrix_HallsDorms_Stone", bm_qs, c_qd, PAL["quand_marble_b"], PAL["quand_marble_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=13.0, uv_band="limestone")
    api["create_obj"]("Quandrix_HallsDorms_Trim", bm_qt, c_qd, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=11.0, uv_band="limestone")
    api["create_obj"]("Quandrix_HallsDorms_Gold", bm_qg, c_qd, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    api["create_obj"]("Quandrix_HallsDorms_Frames", bm_qf, c_qd, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    api["create_obj"]("Quandrix_HallsDorms_Windows", bm_qw, c_qd, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)
    api["create_obj"]("Quandrix_HallsDorms_Pools", bm_qp, c_qd, "#2d7c87", "#67c7cc", mat=mat_pool, ao_base=0.0)
    api["create_obj"]("Quandrix_HallsDorms_Gardens", bm_ql, c_qd, PAL["lawn_quad_b"], PAL["lawn_quad_t"], mat=mat_cel)

    # ==================== 3. WITHERBLOOM POTION HALL & STILT-ROOT TREEHOUSE DORMS ====================
    c_wb = cols["witherbloom"]
    bm_ww, bm_wr, bm_ws, bm_wf, bm_wg, bm_wn = (bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new())

    # A. Witherbloom Potioncraft & Herbology Workshop Hall (104.0, -54.0, z=-5.5) — Dual-Faced Entrance & Windows!
    wx, wy, wz = 104.0, -54.0, -5.5
    w_rot = math.radians(-26)
    api["add_retaining_skirt_cyl"](bm_ws, 9.6, wz + 0.5, depth=8.0, segs=16, loc=(wx, wy))
    api["add_box"](bm_ww, 11.6, 7.6, 4.4, loc=(wx, wy, wz + 0.5), rot=(0, 0, w_rot))
    api["add_gable_roof"](bm_wr, 12.6, 8.8, 3.6, loc=(wx, wy, wz + 4.85), rot_z=w_rot)
    # Twin tall stone alchemy furnace chimneys placed symmetrically on gable ends (clear of front & rear facades!)
    api["add_box"](bm_ws, 1.3, 1.3, 10.0, loc=_local_to_world(wx, wy, wz + 0.5, w_rot, -5.3, 0.0), rot=(0, 0, w_rot))
    api["add_box"](bm_ws, 1.3, 1.3,  9.2, loc=_local_to_world(wx, wy, wz + 0.5, w_rot,  5.3, 0.0), rot=(0, 0, w_rot))
    # Arched entrances & mullioned workshop windows on BOTH NW (road & camera facing!) and SE (bayou facing!) sides!
    api["add_arched_portal"](bm_ws, bm_ww, bm_wg, bm_wn, _local_to_world(wx, wy, wz + 0.5, w_rot, 0.0, -3.82), w_rot,           width=2.0, height=3.1)
    api["add_arched_portal"](bm_ws, bm_ww, bm_wg, bm_wn, _local_to_world(wx, wy, wz + 0.5, w_rot, 0.0,  3.82), w_rot + math.pi, width=2.0, height=3.1)
    for lx in (-3.2, 3.2):
        api["add_framed_window"](bm_ww, bm_wf, bm_wn, _local_to_world(wx, wy, wz + 1.6, w_rot, lx, -3.82), w_rot,           1.4, 2.0, arched=True, cols=2, rows=2)
        api["add_framed_window"](bm_ww, bm_wf, bm_wn, _local_to_world(wx, wy, wz + 1.6, w_rot, lx,  3.82), w_rot + math.pi, 1.4, 2.0, arched=True, cols=2, rows=2)

    # B. Witherbloom Bayou Stilt-Root Treehouse Dorms (168.0, -118.0) — 3 Stilted Bog-Oak Cabins + Boardwalk!
    bw_z = -7.4
    # Connecting boardwalk bridge from Widdershins Hall (144, -114) to Stilt-Root Dorms (168, -118)
    api["add_box"](bm_ww, 26.0, 2.8, 0.35, loc=(156.0, -116.0, bw_z), rot=(0, 0, math.radians(-9)))
    for s in range(5):
        px_b = 146.0 + s * 5.0
        py_b = -114.5 - s * 0.8
        api["add_cyl"](bm_ww, 0.22, 0.18, 6.2, 6, loc=(px_b, py_b - 1.2, bw_z - 4.8))
        api["add_cyl"](bm_ww, 0.22, 0.18, 6.2, 6, loc=(px_b, py_b + 1.2, bw_z - 4.8))
    for px_d, py_d, rad, h in [(168.0, -118.0, 5.2, 4.8), (158.0, -126.0, 4.4, 4.2), (176.0, -108.0, 4.6, 4.4)]:
        pz_d = -6.6
        for k in range(6):
            a = 2.0 * math.pi * k / 6
            api["add_cyl"](bm_ww, 0.38, 0.30, 8.2, 6, loc=(px_d + math.cos(a) * (rad * 0.85), py_d + math.sin(a) * (rad * 0.85), pz_d - 6.8))
        api["add_cyl"](bm_ww, rad + 0.9, rad + 0.8, 0.6, 10, loc=(px_d, py_d, pz_d))
        api["add_cyl"](bm_ww, rad * 0.86, rad * 0.80, h, 8, loc=(px_d, py_d, pz_d + 0.55))
        api["add_cyl"](bm_wr, rad * 1.18, 0.10, h * 1.05, 8, loc=(px_d, py_d, pz_d + h + 0.4))
        for k in range(4):
            a = 2.0 * math.pi * k / 4 + 0.4
            api["add_framed_window"](bm_ww, bm_wf, bm_wn, (px_d + math.cos(a) * (rad * 0.82), py_d + math.sin(a) * (rad * 0.82), pz_d + 1.6), a + math.pi * 0.5, 1.25, 1.8, arched=True, cols=2, rows=2)

    api["create_obj"]("Witherbloom_HallsDorms_Timber", bm_ww, c_wb, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    api["create_obj"]("Witherbloom_HallsDorms_MossRoof", bm_wr, c_wb, PAL["wither_moss_b"], PAL["wither_moss_t"], mat=mat_cel)
    api["create_obj"]("Witherbloom_HallsDorms_Stone", bm_ws, c_wb, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=10.0, uv_band="limestone")
    api["create_obj"]("Witherbloom_HallsDorms_Frames", bm_wf, c_wb, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    api["create_obj"]("Witherbloom_HallsDorms_Gold", bm_wg, c_wb, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    api["create_obj"]("Witherbloom_HallsDorms_Windows", bm_wn, c_wb, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)

    # ==================== 4. PRISMARI ATELIER TEACHING HALL & CLIFFSIDE DORMS ====================
    c_pr = cols["prismari"]
    bm_pb, bm_pc, bm_pg, bm_pf, bm_pw, bm_pi, bm_pfr = (
        bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    )

    # A. Prismari Elemental Atelier Studio Teaching Hall (-122.0, -60.0, z=14.0, rot=-22°)
    px, py, pz, p_rot = -122.0, -60.0, 14.0, math.radians(-22)
    def pp(lx, ly, lz=0.0):
        return _local_to_world(px, py, pz, p_rot, lx, ly, lz)
    api["add_retaining_skirt_box"](bm_pb, 20.0, 15.0, pz + 0.6, depth=14.0, loc=(px, py), rot_z=p_rot)
    api["add_box"](bm_pb, 14.6, 9.6, 6.8, loc=pp(0, 0, 0.6), rot=(0, 0, p_rot))
    api["add_gable_roof"](bm_pc, 15.6, 10.6, 4.4, loc=pp(0, 0, 7.3), rot_z=p_rot)
    api["add_box"](bm_pg, 15.8, 0.45, 0.55, loc=pp(0, 0, 11.7), rot=(0, 0, p_rot))
    # Arched studio windows on BOTH South & North walls so Prismari Teaching Hall shines from all 360 angles!
    for lx in (-4.4, 0.0, 4.4):
        api["add_framed_window"](bm_pg, bm_pf, bm_pw, pp(lx, -4.82, 1.8), p_rot,           2.2, 4.0, arched=True, cols=3, rows=3)
        api["add_framed_window"](bm_pg, bm_pf, bm_pw, pp(lx,  4.82, 1.8), p_rot + math.pi, 2.2, 4.0, arched=True, cols=3, rows=3)
    # Outdoor elemental practice sculpture terrace (mini ice & fire crystals!)
    api["add_cyl"](bm_pb, 1.5, 1.3, 1.4, 8, loc=pp(-5.2, -7.0, 0.6))
    api["add_cyl"](bm_pi, 0.9, 0.06, 4.2, 6, loc=pp(-5.2, -7.0, 2.0))
    api["add_cyl"](bm_pb, 1.5, 1.3, 1.4, 8, loc=pp( 5.2, -7.0, 0.6))
    api["add_cyl"](bm_pfr, 0.9, 0.06, 4.2, 6, loc=pp( 5.2, -7.0, 2.0))

    # B. Prismari Cliffside Stepped Atelier Dorms (-176.0, -76.0, z=20.0, rot=24°) — Correct Roof Span & Dual-Faced Studio Windows!
    dx, dy, dz, d_rot = -176.0, -76.0, 20.0, math.radians(24)
    def pdp(lx, ly, lz=0.0):
        return _local_to_world(dx, dy, dz, d_rot, lx, ly, lz)
    api["add_retaining_skirt_box"](bm_pb, 22.0, 15.5, dz + 0.6, depth=16.0, loc=(dx, dy), rot_z=d_rot)
    for ox, oz, h in [(-6.2, 0.6, 5.8), (0.0, 2.4, 7.2), (6.2, 4.2, 6.4)]:
        # Ground every stepped tower solidly onto the z=0.6 basalt plinth (ZERO floating tower corners!)
        total_h = (oz - 0.6) + h
        api["add_box"](bm_pb, 5.8, 8.6, total_h, loc=pdp(ox, 0, 0.6), rot=(0, 0, d_rot))
        # Ridge runs along tower depth (8.6 -> 9.4) and eaves span tower width (5.8 -> 6.4) when rotated +pi/2!
        api["add_gable_roof"](bm_pc, 9.4, 6.4, 3.0, loc=pdp(ox, 0, oz + h - 0.1), rot_z=d_rot + math.pi * 0.5)
        # Studio windows & golden balconies on BOTH SW sea-facing (-Y) AND NE campus/camera-facing (+Y) facades!
        api["add_framed_window"](bm_pg, bm_pf, bm_pw, pdp(ox, -4.32, oz + 1.8), d_rot,           2.4, 3.2, arched=True, cols=3, rows=2)
        api["add_box"](bm_pg, 3.4, 1.4, 0.35, loc=pdp(ox, -4.9, oz + 1.4), rot=(0, 0, d_rot))
        api["add_framed_window"](bm_pg, bm_pf, bm_pw, pdp(ox,  4.32, oz + 1.8), d_rot + math.pi, 2.4, 3.2, arched=True, cols=3, rows=2)
        api["add_box"](bm_pg, 3.4, 1.4, 0.35, loc=pdp(ox,  4.9, oz + 1.4), rot=(0, 0, d_rot))
    # Arched end-wall studio window on the exposed tall easternmost tower (zero blank end-wall!)
    api["add_framed_window"](bm_pg, bm_pf, bm_pw, pdp(9.12, 0.0, 6.0), d_rot + math.pi * 0.5, 2.2, 3.2, arched=True, cols=2, rows=2)

    api["create_obj"]("Prismari_HallsDorms_Basalt", bm_pb, c_pr, PAL["basalt_bot"], PAL["basalt_top"], mat=mat_cel)
    api["create_obj"]("Prismari_HallsDorms_Copper", bm_pc, c_pr, PAL["prism_copper_b"], PAL["prism_copper_t"], mat=mat_cel)
    api["create_obj"]("Prismari_HallsDorms_Gold", bm_pg, c_pr, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    api["create_obj"]("Prismari_HallsDorms_Frames", bm_pf, c_pr, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    api["create_obj"]("Prismari_HallsDorms_Windows", bm_pw, c_pr, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)
    api["create_obj"]("Prismari_HallsDorms_Ice", bm_pi, c_pr, "#37b8cf", PAL["prism_ice"], mat=mat_ice, ao_base=0.0)
    api["create_obj"]("Prismari_HallsDorms_Fire", bm_pfr, c_pr, "#d94e1f", PAL["prism_fire"], mat=mat_fire, ao_base=0.0)

    # ==================== 5. LOREHOLD TEACHING HALL & RED-SANDSTONE CLOISTER DORMS ====================
    c_lh = cols["lorehold"]
    bm_lt, bm_ls, bm_lr, bm_lg, bm_lw, bm_lf, bm_lwn = (
        bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    )

    # A. Lorehold Scroll & Excavation Teaching Hall (-132.0, 60.0, z=17.5, rot=28° — faces SE arriving high-road!)
    lx, ly, lz, l_rot = -132.0, 60.0, 17.5, math.radians(28)
    def lp(ox, oy, oz=0.0):
        return _local_to_world(lx, ly, lz, l_rot, ox, oy, oz)
    api["add_retaining_skirt_box"](bm_lt, 19.5, 14.5, lz + 0.6, depth=14.0, loc=(lx, ly), rot_z=l_rot)
    api["add_box"](bm_lt, 14.8, 9.4, 6.8, loc=lp(0, 0, 0.6), rot=(0, 0, l_rot))
    api["add_gable_roof"](bm_lr, 15.6, 10.4, 3.6, loc=lp(0, 0, 7.3), rot_z=l_rot)
    # Domed archaeological reading turret + arched entrance portico
    api["add_cyl"](bm_lt, 3.2, 3.0, 8.8, 12, loc=lp(6.2, 1.8, 0.6))
    api["add_cyl"](bm_lr, 3.4, 0.4, 3.2, 12, loc=lp(6.2, 1.8, 9.3))
    api["add_cyl"](bm_lg, 0.45, 0.04, 1.6, 8, loc=lp(6.2, 1.8, 12.4))
    api["add_arched_portal"](bm_ls, bm_lw, bm_lg, bm_lwn, lp(-1.2, -4.72, 0.6), l_rot, width=2.8, height=4.4)
    for wx_o in (-5.0, 2.8):
        api["add_framed_window"](bm_ls, bm_lf, bm_lwn, lp(wx_o, -4.72, 2.0), l_rot, 1.6, 3.4, arched=True, cols=2, rows=2)
    # Courtyard stone artifact inspection tables
    for ax_o in (-4.4, 2.2):
        api["add_box"](bm_ls, 2.6, 1.2, 1.1, loc=lp(ax_o, -6.8, 0.6), rot=(0, 0, l_rot))

    # B. Lorehold Red-Sandstone Cloister Dormitory (-164.0, 88.0, z=19.5, rot=+52° — U-courtyard opens SE toward campus & clear of aqueduct!)
    dx, dy, dz, d_rot = -164.0, 88.0, 19.5, math.radians(52)
    def ldp(ox, oy, oz=0.0):
        return _local_to_world(dx, dy, dz, d_rot, ox, oy, oz)
    api["add_retaining_skirt_box"](bm_lt, 24.5, 21.0, dz + 0.6, depth=15.0, loc=(dx, dy), rot_z=d_rot)
    # U-shaped warm terracotta monastic cloister wings around a spacious sunlit ancient courtyard well!
    api["add_box"](bm_lt, 20.0, 5.4, 6.2, loc=ldp(0, 6.2, 0.6), rot=(0, 0, d_rot))
    api["add_gable_roof"](bm_lr, 20.8, 6.2, 2.8, loc=ldp(0, 6.2, 6.7), rot_z=d_rot)
    for sx_w in (-7.4, 7.4):
        api["add_box"](bm_lt, 5.2, 12.6, 6.2, loc=ldp(sx_w, -1.6, 0.6), rot=(0, 0, d_rot))
        api["add_gable_roof"](bm_lr, 13.4, 6.0, 2.8, loc=ldp(sx_w, -1.6, 6.7), rot_z=d_rot + math.pi * 0.5)
        for ly_w in (-5.2, -1.6, 2.0):
            api["add_framed_window"](bm_ls, bm_lf, bm_lwn, ldp(sx_w + (2.62 if sx_w > 0 else -2.62), ly_w, 2.2), d_rot + (math.pi * 0.5 if sx_w > 0 else -math.pi * 0.5), 1.35, 2.4, arched=True, cols=2, rows=2)
    # Inner courtyard cloister arches & carved ancient well centered with generous clearance!
    for lx_a in (-3.6, 0.0, 3.6):
        api["add_pointed_arch"](bm_ls, 3.4, 3.8, 0.45, 0.85, segs=8, loc=ldp(lx_a, 3.2, 0.6), rot_z=d_rot)
        api["add_framed_window"](bm_ls, bm_lf, bm_lwn, ldp(lx_a, 3.48, 4.0), d_rot, 1.3, 1.9, arched=True, cols=2, rows=2)
    api["add_cyl"](bm_ls, 1.5, 1.4, 1.1, 12, loc=ldp(0, -3.4, 0.6))
    api["add_cyl"](bm_lw, 0.14, 0.12, 2.2, 6, loc=ldp(-1.1, -3.4, 1.6))
    api["add_cyl"](bm_lw, 0.14, 0.12, 2.2, 6, loc=ldp( 1.1, -3.4, 1.6))
    api["add_gable_roof"](bm_lr, 2.6, 2.2, 1.1, loc=ldp(0, -3.4, 3.75), rot_z=d_rot)

    api["create_obj"]("Lorehold_HallsDorms_Terracotta", bm_lt, c_lh, PAL["lore_terra_b"], PAL["lore_terra_t"], mat=mat_cel)
    api["create_obj"]("Lorehold_HallsDorms_Trim", bm_ls, c_lh, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel, tex_slug="01_biblioplex_trim", tile_m=11.0, uv_band="limestone")
    api["create_obj"]("Lorehold_HallsDorms_ClayRoofs", bm_lr, c_lh, "#6b3828", "#a85c40", mat=mat_cel)
    api["create_obj"]("Lorehold_HallsDorms_Gold", bm_lg, c_lh, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    api["create_obj"]("Lorehold_HallsDorms_Wood", bm_lw, c_lh, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    api["create_obj"]("Lorehold_HallsDorms_Frames", bm_lf, c_lh, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    api["create_obj"]("Lorehold_HallsDorms_Windows", bm_lwn, c_lh, PAL["window_warm"], "#fff2c6", mat=mat_win, ao_base=0.0)
