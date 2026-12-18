"""
Strixhaven University — Canonical Six-Campus Storytelling Open-Space Details
============================================================================
Theme-park density ("Imagineering plussing") built 100% in Strixhaven's own
canonical Dark-Academia & Five-College identity (ZERO generic carnival tropes!):

  - CENTRAL CAMPUS (University Heart & Five-College Harmony):
      1. SW Lawn (-24.5, -73.5) : Strixhaven Owl-Post & Star-Arch Reading Pavilion
      2. SE Lawn ( 22.5, -71.5) : Inter-College Club Fair (Used Grimoires, Firejolt
                                  Espresso Cart, Mage Tower Fan Stall & Notice Kiosk)
      3. Crossroads (0, -88)    : Gothic Iron Five-College Banner Portal Arches &
                                  6 Star-Arch Campus Wayfinding Milestones
      4. West Lawn (-52, -40)   : Scholar's Ivy Cloister Pergola & Arcane Scrying Pool
      5. East Lawn ( 52, -32)   : Mage Tower Varsity Command Pavilions, 3-Ring Practice
                                  Goal Frame & Glowing Tactical Pitch Table
      6. NW Lagoon (-36,  56)   : Biblioplex Star-Arch Astrolabe Belvedere
      7. NE Lagoon ( 38,  56)   : Five-Founders Star-Shard Fountain & Laurel Court
      8. South Quay (0, -145)   : Freshman Check-In Pavilion, Steamer Trunks & Owl Cages

  - FIVE OUTER COLLEGES (Unmistakable Signature Land Vignettes):
      9. SILVERQUILL (-24, 108) & (24, 108) : Crossed Calligraphy Quill Ink-Mirror
                                              Monument & Open-Air Rhetoric Soapbox
     10. QUANDRIX    (106,  44) : Fibonacci Golden-Spiral Topiary & Floating Tesseract
                                  Brass Proof Sculpture over Cyan Mirror Basin
     11. WITHERBLOOM (128, -76) : Bubbling Cast-Iron Essence Cauldron Tripod, Herb
                                  Drying Racks & Bioluminescent Swamp Toadstool Ring
     12. PRISMARI   (-112,-124) : Sweeping Copper Wave-Flame Art Arches, Clashing
                                  Ice/Fire Sculpture Stage & Critique Easels
     13. LOREHOLD   (-108,  78) : Archaeological Field Camp & Excavation Pit with
                                  Half-Unearthed Spirit-Bound Relic & Rune Steles

PERFORMANCE ARCHITECTURE (ZERO FPS IMPACT):
  - Merged into ONLY 12 batched static meshes across the entire 440m campus
    (<= 12 draw calls, 0 new textures, 0 new lights, 0 JS per-frame cost).
"""

import math
import random
import bmesh
from mathutils import Vector, Matrix, Euler


PARK_VIGNETTE_CLEARANCE = [
    (-24.5, -73.5, 8.5),   # Central SW Owl-Post & Star-Arch Reading Pavilion
    ( 22.5, -73.2, 8.2),   # Central SE Inter-College Club Fair Plaza
    (-68.0, -26.0, 8.5),   # Central W Cloister Study Pergola & Scrying Basin (flat dry!)
    ( 90.0,  26.0, 10.5),  # Central E Mage Tower Varsity Tailgate & Practice Pitch (flat dry meadow!)
    (-36.0,  56.0, 9.0),   # Central NW Star-Arch Astrolabe Belvedere
    ( 38.0,  56.0, 10.5),  # Central NE Five-Founders Fountain & Laurel Court
    (-24.0, 108.0, 7.5),   # Silverquill West Crossed-Quill Ink-Mirror Salon
    ( 24.0, 108.0, 7.5),   # Silverquill East Open-Air Rhetoric Soapbox
    (106.0,  44.0, 10.5),  # Quandrix Fibonacci Spiral & Tesseract Proof Garden
    (128.0, -76.0, 9.0),   # Witherbloom Bayou Stilt-Deck Cauldron & Toadstool Glade
    (-152.0,-61.0, 9.0),   # Prismari Elemental Wave-Flame Rehearsal Stage (flat plateau!)
    (-116.0,144.0, 10.0),  # Lorehold High-Mesa Relic Excavation Camp (flat sunlit mesa!)
]


def register_clearance_zones(clearance_list):
    """Call BEFORE build_architectural_foliage so zero trees spawn inside vignettes."""
    for item in PARK_VIGNETTE_CLEARANCE:
        clearance_list.append(item)


_box = None
_cyl = None


def _add_ico(bm, radius, loc, scale=(1.0, 1.0, 1.0), rot=(0.0, 0.0, 0.0)):
    res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=radius)
    verts = res["verts"]
    bmesh.ops.scale(bm, verts=verts, vec=scale)
    if rot != (0.0, 0.0, 0.0):
        bmesh.ops.rotate(bm, verts=verts, matrix=Euler(rot, "XYZ").to_matrix())
    bmesh.ops.translate(bm, verts=verts, vec=loc)
    return verts


def _add_beam_between(bm, p0, p1, w=0.14, h=0.14):
    """Exact point-to-point 3D rectangular beam using quaternion tracking (ZERO Euler angle bugs!)."""
    v0, v1 = Vector(p0), Vector(p1)
    diff = v1 - v0
    length = diff.length
    if length < 1e-4:
        return
    mid = (v0 + v1) * 0.5
    q = diff.normalized().to_track_quat("X", "Z")
    res = bmesh.ops.create_cube(bm, size=1.0)
    verts = res["verts"]
    bmesh.ops.scale(bm, verts=verts, vec=(length, w, h))
    bmesh.ops.rotate(bm, verts=verts, matrix=q.to_matrix())
    bmesh.ops.translate(bm, verts=verts, vec=mid)


def _add_swept_arch_tube(bm, pts, rw=0.34, rh=0.22, segs=6):
    """Watertight continuous 3D swept sculptural arch ribbon along a polyline (ZERO disconnected floating blocks!)."""
    vecs = [Vector(p) for p in pts]
    rings = []
    n = len(vecs)
    for i, p in enumerate(vecs):
        if i == 0:
            tang = (vecs[1] - vecs[0]).normalized()
        elif i == n - 1:
            tang = (vecs[-1] - vecs[-2]).normalized()
        else:
            tang = (vecs[i + 1] - vecs[i - 1]).normalized()
        up_ref = Vector((0.0, 0.0, 1.0))
        if abs(tang.dot(up_ref)) > 0.94:
            up_ref = Vector((1.0, 0.0, 0.0))
        side = tang.cross(up_ref).normalized()
        normal = side.cross(tang).normalized()
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            offset = side * (math.cos(a) * rw) + normal * (math.sin(a) * rh)
            ring.append(bm.verts.new(p + offset))
        rings.append(ring)
    for i in range(n - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segs):
            s2 = (s + 1) % segs
            bm.faces.new((r0[s], r0[s2], r1[s2], r1[s]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def _add_torus_ring(bm, center, major_r, minor_r=0.09, rot=(0.0, 0.0, 0.0), segs_maj=16, segs_min=6):
    """True HOLLOW 3D torus ring (never a solid filled coin disk!) for hoops, astrolabes & scrying rims."""
    rm = Euler(rot, "XYZ").to_matrix()
    ctr = Vector(center)
    rings = []
    for i in range(segs_maj):
        a = 2.0 * math.pi * i / segs_maj
        ca, sa = math.cos(a), math.sin(a)
        p_maj = Vector((ca * major_r, sa * major_r, 0.0))
        rad_dir = Vector((ca, sa, 0.0))
        ring = []
        for j in range(segs_min):
            b = 2.0 * math.pi * j / segs_min
            local_pt = p_maj + rad_dir * (math.cos(b) * minor_r) + Vector((0.0, 0.0, math.sin(b) * minor_r))
            ring.append(bm.verts.new(ctr + rm @ local_pt))
        rings.append(ring)
    for i in range(segs_maj):
        r0, r1 = rings[i], rings[(i + 1) % segs_maj]
        for j in range(segs_min):
            j2 = (j + 1) % segs_min
            bm.faces.new((r0[j], r0[j2], r1[j2], r1[j]))


def _add_scholar_bench(bm_stone, bm_wood, cx, cy, cz, yaw, with_books=False, bm_book=None):
    """Carved stone-and-oak university reading bench (optionally with stacked spellbooks)."""
    rm = Matrix.Rotation(yaw, 3, "Z")
    def p(lx, ly, lz):
        v = rm @ Vector((lx, ly, 0.0))
        return (cx + v.x, cy + v.y, cz + lz)

    for sx in (-0.88, 0.88):
        _box(bm_stone, 0.26, 0.66, 0.45, p(sx, 0.0, 0.0), (0, 0, yaw))
    _box(bm_wood, 2.20, 0.56, 0.12, p(0.0, 0.02, 0.45), (0, 0, yaw))
    _box(bm_wood, 2.20, 0.10, 0.46, p(0.0, -0.24, 0.55), (-0.15, 0, yaw))
    if with_books and bm_book is not None:
        _box(bm_book, 0.38, 0.28, 0.10, p(0.62, 0.04, 0.57), (0, 0, yaw + 0.18))
        _box(bm_book, 0.34, 0.25, 0.09, p(0.60, 0.04, 0.67), (0, 0, yaw - 0.12))


def _add_star_arch_halo(bm_gold, cx, cy, cz, radius=1.15, yaw=0.0, shards=7):
    """Miniature Strixhaven iconic radial Star-Arch shard crown."""
    rm = Matrix.Rotation(yaw, 3, "Z")
    for k in range(shards):
        a = math.radians(-78 + k * (156.0 / max(1, shards - 1)))
        v = rm @ Vector((math.sin(a) * radius, 0.0, math.cos(a) * radius))
        _box(bm_gold, 0.14, 0.10, 0.42 if k % 2 == 0 else 0.30, (cx + v.x, cy + v.y, cz + v.z), (0.0, a, yaw), center_z=True)


def _add_flower_cluster(bm_leaf, bm_flower, cx, cy, cz, radius=0.82, seed_angle=0.0):
    """Lush cel-shaded botanical shrub + blossom cluster."""
    _add_ico(bm_leaf, radius, (cx, cy, cz + radius * 0.42), scale=(1.15, 1.0, 0.65), rot=(0, 0, seed_angle))
    for k in range(3):
        a = seed_angle + k * 2.1
        fx = cx + math.cos(a) * radius * 0.46
        fy = cy + math.sin(a) * radius * 0.46
        _add_ico(bm_flower, radius * 0.32, (fx, fy, cz + radius * 0.72), scale=(1.0, 1.0, 0.8))


def _add_star_milestone(bm_stone, bm_iron, bm_wood, bm_gold, bm_glow, cx, cy, cz, base_yaw=0.0):
    """Strixhaven carved stone & brass campus wayfinding milestone crowned by a miniature Star-Arch."""
    _cyl(bm_stone, 0.46, 0.34, 0.95, 8, (cx, cy, cz - 0.3))
    _cyl(bm_iron,  0.11, 0.08, 2.75, 6, (cx, cy, cz + 0.65))
    _cyl(bm_glow,  0.15, 0.15, 0.24, 6, (cx, cy, cz + 3.45))
    _add_star_arch_halo(bm_gold, cx, cy, cz + 3.55, radius=0.45, yaw=base_yaw, shards=5)
    for ang_off, zh, side in [(0.0, 2.65, 1), (1.42, 2.25, -1), (2.68, 1.85, 1)]:
        yaw = base_yaw + ang_off
        dx, dy = math.cos(yaw) * 0.54 * side, math.sin(yaw) * 0.54 * side
        _box(bm_wood, 1.18, 0.09, 0.25, (cx + dx, cy + dy, cz + zh), (0, 0, yaw))
        _box(bm_gold, 1.22, 0.11, 0.05, (cx + dx, cy + dy, cz + zh + 0.24), (0, 0, yaw))


def _add_club_stall(bm_wood, bm_iron, bm_cream, bm_banner, bm_gold, bm_glow, cx, cy, cz, yaw, kind="books", bm_extra=None):
    """Dark-Academia Strixhaven campus club & vendor kiosk (books / coffee-alembic / mage-tower)."""
    rm = Matrix.Rotation(yaw, 3, "Z")
    def p(lx, ly, lz):
        v = rm @ Vector((lx, ly, 0.0))
        return (cx + v.x, cy + v.y, cz + lz)

    # Dark carved oak stall counter + brass trim
    _box(bm_wood, 2.55, 1.32, 0.98, p(0, 0, 0.0), (0, 0, yaw))
    _box(bm_gold, 2.64, 1.40, 0.08, p(0, 0, 0.98), (0, 0, yaw))
    # 4 corner timber posts + dark-academia pitched copper/cloth awning with college trim valance
    for sx in (-1.18, 1.18):
        for sy in (-0.58, 0.58):
            _cyl(bm_wood, 0.08, 0.07, 1.65, 5, p(sx, sy, 1.02))
    _box(bm_banner, 2.75, 1.04, 0.11, p(0,  0.42, 2.78), (-0.28, 0, yaw))
    _box(bm_banner, 2.75, 1.04, 0.11, p(0, -0.42, 2.78), ( 0.28, 0, yaw))
    _box(bm_gold,   2.82, 0.12, 0.14, p(0,  0.00, 2.94), (0, 0, yaw))
    # Front heraldic pennant apron hanging under counter
    _box(bm_banner, 0.95, 0.08, 0.62, p(0, 0.68, 0.24), (0, 0, yaw))
    _box(bm_gold,   1.02, 0.10, 0.07, p(0, 0.68, 0.86), (0, 0, yaw))
    # Hanging brass scholar lantern
    _cyl(bm_gold, 0.15, 0.08, 0.15, 6, p(0.92, 0.42, 2.48))
    _cyl(bm_glow, 0.13, 0.12, 0.26, 6, p(0.92, 0.42, 2.20))

    if kind == "books":
        # Stacked antique spellbooks & grimoires on counter!
        for bx, bh, b_bm in [(-0.75, 0.42, bm_banner), (-0.32, 0.56, bm_cream), (0.14, 0.36, bm_gold), (0.52, 0.48, bm_extra or bm_banner)]:
            _box(b_bm, 0.34, 0.42, bh, p(bx, -0.05, 1.06), (0, 0, yaw + bx * 0.4))
    elif kind == "alembic":
        # Firejolt copper boiler urn + glowing potion/espresso flasks
        _cyl(bm_gold, 0.34, 0.26, 0.72, 8, p(-0.62, -0.08, 1.06))
        _cyl(bm_iron, 0.09, 0.07, 0.42, 6, p(-0.62, -0.08, 1.78))
        for fx, f_bm in [(0.05, bm_glow), (0.42, bm_extra or bm_glow), (0.72, bm_glow)]:
            _cyl(f_bm, 0.14, 0.07, 0.36, 6, p(fx, 0.06, 1.06))
    else:
        # Mage Tower varsity fan stand: mini golden goal hoop + rolled pennants
        _cyl(bm_gold, 0.06, 0.05, 0.95, 5, p(-0.55, -0.10, 1.06))
        _cyl(bm_gold, 0.32, 0.32, 0.07, 10, p(-0.55, -0.10, 2.08), rot=(math.pi * 0.5, 0, yaw), center_z=True)
        _cyl(bm_cream, 0.12, 0.12, 0.65, 6, p(0.25, 0.0, 1.06), rot=(0.2, 0.15, yaw))
        _cyl(bm_extra or bm_glow, 0.22, 0.22, 0.22, 8, p(0.65, 0.05, 1.24), center_z=True)


def _add_five_college_portal_arch(bm_iron, bm_gold, bm_glow, bms_five, p0, p1, z_base, height=6.2):
    """Wrought-iron Gothic university ceremonial archway displaying all 5 college vertical banners!"""
    ax, ay = p0
    bx, by = p1
    span = math.hypot(bx - ax, by - ay)
    yaw = math.atan2(by - ay, bx - ax)
    mx, my = 0.5 * (ax + bx), 0.5 * (ay + by)

    # Twin ornate dark-iron & gold pillars outside curbs
    for px, py in (p0, p1):
        _cyl(bm_iron, 0.18, 0.13, height + 0.5, 6, (px, py, z_base - 0.5))
        _cyl(bm_gold, 0.24, 0.16, 0.35, 6, (px, py, z_base + height))
        _cyl(bm_glow, 0.18, 0.16, 0.38, 6, (px, py, z_base + height + 0.34))
        _cyl(bm_gold, 0.24, 0.05, 0.34, 6, (px, py, z_base + height + 0.72))

    # Sweeping CONTINUOUS forged-iron & gilded arch crossbeam + central Strixhaven Star-Arch crest!
    iron_pts = []
    gold_pts = []
    for i in range(15):
        tm = i / 14.0
        rise = 4.0 * tm * (1.0 - tm) * 1.35
        sx = ax + (bx - ax) * tm
        sy = ay + (by - ay) * tm
        sz = z_base + height + rise
        iron_pts.append((sx, sy, sz))
        gold_pts.append((sx, sy, sz + 0.18))
    _add_swept_arch_tube(bm_iron, iron_pts, rw=0.11, rh=0.11, segs=6)
    _add_swept_arch_tube(bm_gold, gold_pts, rw=0.07, rh=0.06, segs=5)
    _add_star_arch_halo(bm_gold, mx, my, z_base + height + 1.52, radius=0.82, yaw=yaw, shards=7)

    # 5 vertical college-color heraldic banners suspended cleanly beneath the smooth arch!
    for idx, b_bm in enumerate(bms_five):
        t = 0.16 + idx * 0.17
        rise = 4.0 * t * (1.0 - t) * 1.35
        bx_i = ax + (bx - ax) * t
        by_i = ay + (by - ay) * t
        bz_i = z_base + height + rise
        _box(bm_gold, 0.66, 0.12, 0.08, (bx_i, by_i, bz_i - 0.14), (0, 0, yaw))
        _box(b_bm,    0.56, 0.08, 1.32, (bx_i, by_i, bz_i - 1.46), (0, 0, yaw))
        _cyl(bm_gold, 0.02, 0.28, 0.26, 3, (bx_i, by_i, bz_i - 1.72), rot=(0, 0, yaw))


def _add_varsity_pavilion(bm_wood, bm_vellum, bm_slate, bm_accent, bm_gold, cx, cy, cz, rad=3.1, wall_h=2.7, roof_h=3.4):
    """Dark-Academia Strixhaven Mage Tower varsity command tent (clean flush ribs via exact apex->eave beams!)."""
    for k in range(8):
        a = k * math.pi * 0.25
        _cyl(bm_wood, 0.10, 0.08, wall_h, 5, (cx + math.cos(a) * rad * 0.92, cy + math.sin(a) * rad * 0.92, cz))
    # Rear cream-parchment drapery + gilded cornice band
    for k in range(4):
        a = math.radians(150 + k * 45)
        _box(bm_vellum, rad * 0.72, 0.12, wall_h * 0.90, (cx + math.cos(a) * rad * 0.92, cy + math.sin(a) * rad * 0.92, cz), (0, 0, a + math.pi * 0.5))
    _cyl(bm_gold,   rad * 1.03, rad * 1.03, 0.22, 8, (cx, cy, cz + wall_h - 0.08))
    # Two-tier stately conical pavilion roof (deep slate main canopy + gilded accent ribs hugging slope flush!)
    _cyl(bm_slate,  rad * 1.06, 0.14, roof_h, 8, (cx, cy, cz + wall_h + 0.08))
    apex = Vector((cx, cy, cz + wall_h + roof_h + 0.05))
    for k in range(8):
        a = k * math.pi * 0.25
        eave = Vector((cx + math.cos(a) * rad * 1.07, cy + math.sin(a) * rad * 1.07, cz + wall_h + 0.12))
        _add_beam_between(bm_accent if k % 2 == 0 else bm_gold, apex, eave, w=0.22, h=0.14)
    # Tall brass finial spire + fluttering college pennant
    _cyl(bm_gold,   0.09, 0.05, 2.2, 6, (cx, cy, cz + wall_h + roof_h - 0.05))
    _box(bm_accent, 1.55, 0.08, 0.62, (cx + 0.78, cy, cz + wall_h + roof_h + 1.35))


def _add_lorehold_tent(bm_wood, bm_cream, bm_crimson, bm_gold, cx, cy, cz, yaw, length=4.2, width=3.0, h=2.55):
    """Lorehold weathered ochre-canvas archaeological field tent with crimson-gold expedition stripe."""
    rm = Matrix.Rotation(yaw, 3, "Z")
    def p(lx, ly, lz):
        v = rm @ Vector((lx, ly, 0.0))
        return (cx + v.x, cy + v.y, cz + lz)

    for sx in (-length * 0.48, length * 0.48):
        _cyl(bm_wood, 0.09, 0.07, h + 0.35, 5, p(sx, 0, 0))
        _cyl(bm_gold, 0.14, 0.04, 0.25, 5, p(sx, 0, h + 0.35))
    slope = math.atan2(h, width * 0.5)
    flap_w = math.hypot(width * 0.55, h)
    _box(bm_cream,   length, flap_w, 0.12, p(0,  width * 0.27, h * 0.50), (-slope, 0, yaw), center_z=True)
    _box(bm_cream,   length, flap_w, 0.12, p(0, -width * 0.27, h * 0.50), ( slope, 0, yaw), center_z=True)
    _box(bm_crimson, length * 1.02, 0.36, 0.15, p(0, 0, h - 0.02), (0, 0, yaw))


def build_storybook_park_details(col, api, road_clearance_pts):
    """
    Populates open lawns & transitions with richly Strixhaven-canonical college-themed
    vignettes — merged into ONLY 12 zero-overhead static meshes!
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

    # 12 strictly batched static bmeshes (ZERO extra textures, ZERO extra lights!)
    bm_stone    = bmesh.new()   # Carved limestone plinths, benches, steles, fountain basins
    bm_wood     = bmesh.new()   # Aged oak stalls, bookshelves, pergolas, trunks, signboards
    bm_obsidian = bmesh.new()   # Silverquill obsidian, wrought iron, cauldrons, slate pavilions
    bm_gold     = bmesh.new()   # Star-Arch crowns, astrolabes, quills, tesseract, brass trims
    bm_vellum   = bmesh.new()   # Parchment scrolls, Lorehold canvas tents, Silverquill white marble
    bm_crimson  = bmesh.new()   # Prismari / Lorehold crimson banners, grimoires, flame-lilies
    bm_teal     = bmesh.new()   # Quandrix / Biblioplex verdigris copper roofs & cyan mirror pools
    bm_indigo   = bmesh.new()   # Prismari / Scholarly indigo bindings, cloths, alpine delphiniums
    bm_topiary  = bmesh.new()   # Clipped Fibonacci spirals, laurel topiaries, ivy, swamp moss
    bm_amber    = bmesh.new()   # University golden marigolds, amber banners, Lorehold relic trim
    bm_glow     = bmesh.new()   # Warm brass lanterns, scrying pool, Lorehold spirit core
    bm_bio      = bmesh.new()   # Quandrix fractal core, Witherbloom cauldron fire & glowing gills

    # =========================================================================
    # 1. CENTRAL SW LAWN (-24.5, -73.5) — STRIXHAVEN OWLERY & STAR-ARCH READING PAVILION
    # =========================================================================
    gx, gy = -24.5, -73.5
    gz = sample_z(gx, gy) + 0.35
    add_skirt_cyl(bm_stone, 5.4, gz + 0.1, depth=4.5, segs=12, loc=(gx, gy))
    _cyl(bm_stone, 5.3, 5.1, 0.38, 12, (gx, gy, gz - 0.1))
    _cyl(bm_stone, 3.6, 3.5, 0.34, 8,  (gx, gy, gz + 0.25))
    # 8 fluted vellum-stone columns + gilded cornice + verdigris Biblioplex-style copper dome
    for k in range(8):
        a = k * math.pi * 0.25 + math.pi * 0.125
        _cyl(bm_vellum, 0.16, 0.13, 3.85, 6, (gx + math.cos(a) * 3.1, gy + math.sin(a) * 3.1, gz + 0.55))
    _cyl(bm_gold, 3.38, 3.38, 0.24, 8, (gx, gy, gz + 4.35))
    _cyl(bm_teal, 3.95, 1.55, 2.25, 8, (gx, gy, gz + 4.55))
    _cyl(bm_teal, 1.60, 0.16, 1.35, 8, (gx, gy, gz + 6.75))
    # Canonical Strixhaven golden Star-Arch halo & lantern crowning the pavilion!
    _cyl(bm_gold, 0.14, 0.08, 1.15, 6, (gx, gy, gz + 7.95))
    _add_star_arch_halo(bm_gold, gx, gy, gz + 8.95, radius=0.95, yaw=0.35, shards=7)
    # Center circular tome-lectern + owl-post wooden perch bar + glowing reading globe
    _cyl(bm_stone, 0.72, 0.56, 1.18, 8, (gx, gy, gz + 0.55))
    _box(bm_crimson, 0.75, 0.52, 0.14, (gx, gy, gz + 1.76), (0.25, 0, 0.35))
    _box(bm_vellum,  0.66, 0.46, 0.06, (gx, gy, gz + 1.88), (0.25, 0, 0.35))
    _cyl(bm_glow,    0.22, 0.22, 0.38, 6, (gx, gy, gz + 2.35))
    for p_side in (-1.65, 1.65):
        _cyl(bm_wood, 0.07, 0.06, 1.85, 5, (gx + p_side, gy + 1.2, gz + 0.55))
        _box(bm_wood, 0.85, 0.10, 0.10, (gx + p_side, gy + 1.2, gz + 2.40))
    for b_deg in (15, 135, 255):
        ba = math.radians(b_deg)
        bx, by = gx + math.cos(ba) * 5.25, gy + math.sin(ba) * 5.25
        _add_scholar_bench(bm_stone, bm_wood, bx, by, gz + 0.25, ba + math.pi * 0.5, with_books=True, bm_book=bm_crimson if b_deg == 15 else bm_indigo)
    for k in range(6):
        fa = math.radians(k * 60 + 45)
        fx, fy = gx + math.cos(fa) * 5.55, gy + math.sin(fa) * 5.55
        _add_flower_cluster(bm_topiary, bm_amber if k % 2 == 0 else bm_vellum, fx, fy, sample_z(fx, fy), 0.72, fa)

    # =========================================================================
    # 2. CENTRAL SE LAWN (22.5, -73.2) — FIVE-COLLEGE CLUB FAIR & GRIMOIRE BAZAAR
    # =========================================================================
    mx, my = 22.5, -73.2
    mz = sample_z(mx, my) + 0.35
    add_skirt_cyl(bm_stone, 5.4, mz + 0.1, depth=4.5, segs=12, loc=(mx, my))
    _cyl(bm_stone, 5.3, 5.1, 0.36, 12, (mx, my, mz - 0.1))
    # 3 distinct Strixhaven campus club stalls (Secondhand Grimoires / Firejolt Espresso / Mage Tower Fan Club)
    _add_club_stall(bm_wood, bm_obsidian, bm_vellum, bm_indigo,  bm_gold, bm_glow, mx - 3.1, my + 1.9, mz + 0.25, math.radians(-35),  kind="books",   bm_extra=bm_amber)
    _add_club_stall(bm_wood, bm_obsidian, bm_vellum, bm_teal,    bm_gold, bm_glow, mx + 3.1, my + 1.7, mz + 0.25, math.radians(-145), kind="alembic", bm_extra=bm_bio)
    _add_club_stall(bm_wood, bm_obsidian, bm_vellum, bm_crimson, bm_gold, bm_glow, mx + 0.2, my - 3.3, mz + 0.25, math.radians(90),   kind="varsity", bm_extra=bm_bio)
    # Center 4-Sided Strixhaven Campus Bulletin & Parchment Notice Kiosk!
    _box(bm_stone,  1.25, 1.25, 0.65, (mx, my + 0.1, mz + 0.25))
    _box(bm_wood,   1.02, 1.02, 2.05, (mx, my + 0.1, mz + 0.90))
    for idx_n, (nx, ny) in enumerate([(0.54, 0), (-0.54, 0), (0, 0.54), (0, -0.54)]):
        _box(bm_vellum, 0.08 if nx else 0.74, 0.74 if nx else 0.08, 1.42, (mx + nx, my + 0.1 + ny, mz + 1.20))
        # Colorful pinned club flyers on each bulletin face!
        fly_a = bm_crimson if idx_n % 2 == 0 else bm_indigo
        fly_b = bm_amber if idx_n % 2 == 0 else bm_teal
        if nx:
            s = 1.0 if nx > 0 else -1.0
            _box(fly_a, 0.05, 0.24, 0.34, (mx + nx + s * 0.04, my - 0.08, mz + 1.98))
            _box(fly_b, 0.05, 0.26, 0.30, (mx + nx + s * 0.04, my + 0.24, mz + 1.56))
        else:
            s = 1.0 if ny > 0 else -1.0
            _box(fly_a, 0.24, 0.05, 0.34, (mx - 0.16, my + 0.1 + ny + s * 0.04, mz + 1.98))
            _box(fly_b, 0.26, 0.05, 0.30, (mx + 0.18, my + 0.1 + ny + s * 0.04, mz + 1.56))
    _cyl(bm_teal,   1.22, 0.16, 0.95, 4, (mx, my + 0.1, mz + 2.95), rot=(0, 0, math.pi * 0.25))
    _cyl(bm_glow,   0.18, 0.16, 0.34, 6, (mx, my + 0.1, mz + 3.92))
    for k in range(5):
        fa = math.radians(k * 72 + 18)
        if math.sin(fa) > 0.75:
            continue  # Keep north opening wide clear of East Market Promenade!
        fx, fy = mx + math.cos(fa) * 5.85, my + math.sin(fa) * 5.85
        _add_flower_cluster(bm_topiary, bm_amber if k % 2 == 0 else bm_crimson, fx, fy, sample_z(fx, fy), 0.72, fa)

    # =========================================================================
    # 3. CENTRAL CROSSROADS (0, -87) — FIVE-COLLEGE PORTAL ARCHES & STAR MILESTONES
    # =========================================================================
    for sx in (-5.6, 5.6):
        for sy in (-82.2, -91.8):
            pz = sample_z(sx, sy)
            _box(bm_stone, 1.9, 1.9, 0.58, (sx, sy, pz - 0.05))
            _add_flower_cluster(bm_topiary, bm_amber if sx < 0 else bm_vellum, sx, sy, pz + 0.44, 0.76, sx + sy)
    five_banners = [bm_vellum, bm_teal, bm_topiary, bm_crimson, bm_amber]
    _add_five_college_portal_arch(bm_obsidian, bm_gold, bm_glow, five_banners, (-3.9, -81.4), (3.9, -81.4), sample_z(0.0, -81.4), height=6.5)
    _add_five_college_portal_arch(bm_obsidian, bm_gold, bm_glow, list(reversed(five_banners)), (-3.9, -92.6), (3.9, -92.6), sample_z(0.0, -92.6), height=6.5)
    for wx, wy, wyaw in [
        (-5.6, -82.2, 0.35),   # Central Crossroads
        (-4.4,  54.5, 0.80),   # North Viaduct Entry
        (-49.5, -2.5, 1.40),   # West Bridge Tavern Landing (clear of Dapplewing road!)
        ( 48.0, -67.2, -0.40), # East Market / Student Union Junction (clear of road!)
        (-74.5,  64.5, 2.20),  # Lorehold Arrival Roundabout
        (-86.5, -75.5, -1.10), # Prismari Opus Walk Gateway
    ]:
        wz = sample_z(wx, wy)
        if wz > WATER_LEVEL + 1.2:
            _add_star_milestone(bm_stone, bm_obsidian, bm_wood, bm_gold, bm_glow, wx, wy, wz, wyaw)

    # =========================================================================
    # 4. CENTRAL WEST LAWN (-68, -26) — SCHOLAR CLOISTER PERGOLA & SCRYING BASIN
    # =========================================================================
    wx, wy = -68.0, -26.0
    wz = sample_z(wx, wy) + 0.30
    add_skirt_cyl(bm_stone, 5.4, wz + 0.1, depth=4.5, segs=12, loc=(wx, wy))
    _cyl(bm_stone, 5.3, 5.1, 0.36, 12, (wx, wy, wz - 0.1))
    # Octagonal Arcane Scrying Basin with TRUE hollow gold rim & luminous golden rune-water shining cleanly on top!
    _cyl(bm_stone, 1.78, 1.64, 0.85, 8, (wx, wy, wz + 0.25))
    _cyl(bm_glow,  1.42, 1.42, 0.14, 8, (wx, wy, wz + 1.06))
    _add_torus_ring(bm_gold, (wx, wy, wz + 1.14), major_r=1.56, minor_r=0.11, segs_maj=8, segs_min=5)
    _add_star_arch_halo(bm_gold, wx, wy, wz + 1.90, radius=0.76, yaw=0.6, shards=5)
    # Continuous Curved Timber Scholar's Cloister Pergola (twin curved top-rails + 7 trellis rafters + climbing blossoms!)
    inner_arc, outer_arc = [], []
    for k in range(13):
        a = math.radians(100 + k * 9.5)
        inner_arc.append((wx + math.cos(a) * 3.45, wy + math.sin(a) * 3.45, wz + 3.38))
        outer_arc.append((wx + math.cos(a) * 4.85, wy + math.sin(a) * 4.85, wz + 3.38))
    _add_swept_arch_tube(bm_wood, inner_arc, rw=0.14, rh=0.16, segs=5)
    _add_swept_arch_tube(bm_wood, outer_arc, rw=0.14, rh=0.16, segs=5)
    for k in range(4):
        a = math.radians(102 + k * 36.5)
        _cyl(bm_wood, 0.14, 0.12, 3.15, 6, (wx + math.cos(a) * 3.45, wy + math.sin(a) * 3.45, wz + 0.25))
        _cyl(bm_wood, 0.14, 0.12, 3.15, 6, (wx + math.cos(a) * 4.85, wy + math.sin(a) * 4.85, wz + 0.25))
    for k in range(7):
        a = math.radians(102 + k * 18.2)
        p_in  = (wx + math.cos(a) * 3.20, wy + math.sin(a) * 3.20, wz + 3.52)
        p_out = (wx + math.cos(a) * 5.10, wy + math.sin(a) * 5.10, wz + 3.52)
        _add_beam_between(bm_wood, p_in, p_out, w=0.15, h=0.12)
        if k % 2 == 0:
            _add_flower_cluster(bm_topiary, bm_amber if k % 4 == 0 else bm_vellum, wx + math.cos(a) * 4.15, wy + math.sin(a) * 4.15, wz + 3.50, 0.68, a)
    _add_scholar_bench(bm_stone, bm_wood, wx + 2.8, wy - 2.3, wz + 0.25, math.radians(140), with_books=True, bm_book=bm_indigo)

    # =========================================================================
    # 5. CENTRAL EAST MEADOW (90, 26) — MAGE TOWER VARSITY TAILGATE & PRACTICE PITCH
    # =========================================================================
    fx, fy = 90.0, 26.0
    fz = sample_z(fx, fy) + 0.35
    add_skirt_cyl(bm_stone, 8.2, fz + 0.1, depth=5.0, segs=14, loc=(fx, fy))
    _cyl(bm_stone, 8.1, 7.9, 0.34, 14, (fx, fy, fz - 0.1))
    # Twin dignified Dark-Academia Mage Tower varsity command pavilions (flush apex->eave ribs!)
    _add_varsity_pavilion(bm_wood, bm_vellum, bm_obsidian, bm_crimson, bm_gold, fx - 3.6, fy + 2.4, fz + 0.24, rad=3.0, wall_h=2.7, roof_h=3.4)
    _add_varsity_pavilion(bm_wood, bm_vellum, bm_obsidian, bm_teal,    bm_gold, fx + 3.8, fy - 1.8, fz + 0.24, rad=2.9, wall_h=2.5, roof_h=3.2)
    # Iconic 3-Ring Mage Tower Practice Goal Frame (TRUE HOLLOW golden torus hoops — zero solid yellow disks!)
    for ox, oy, gh, hr in [(-2.6, -4.4, 5.4, 1.02), (-4.2, -3.6, 4.0, 0.76), (-1.0, -5.2, 4.0, 0.76)]:
        _cyl(bm_gold, 0.10, 0.07, gh, 6, (fx + ox, fy + oy, fz + 0.24))
        _add_torus_ring(bm_gold, (fx + ox, fy + oy, fz + 0.24 + gh + hr), major_r=hr, minor_r=0.10, rot=(math.pi * 0.5, 0.0, 0.48), segs_maj=18, segs_min=6)
    # Glowing arcane tactical pitch-table for pre-match strategy!
    _box(bm_stone, 2.5, 1.35, 0.85, (fx + 0.5, fy + 3.4, fz + 0.24), (0, 0, -0.35))
    _box(bm_bio,   2.1, 1.02, 0.12, (fx + 0.5, fy + 3.4, fz + 1.08), (0, 0, -0.35))
    _add_scholar_bench(bm_stone, bm_wood, fx + 1.5, fy + 5.1, fz + 0.24, -0.35)

    # =========================================================================
    # 6. CENTRAL NW LAGOON OVERLOOK (-36, 56) — BIBLIOPLEX STAR-ARCH ASTROLABE BELVEDERE
    # =========================================================================
    bx, by = -36.0, 56.0
    bz = sample_z(bx, by)
    if bz > WATER_LEVEL + 1.5:
        bz += 0.35
        add_skirt_cyl(bm_stone, 5.2, bz + 0.1, depth=5.5, segs=12, loc=(bx, by))
        _cyl(bm_stone, 5.1, 4.9, 0.38, 12, (bx, by, bz - 0.1))
        rail_pts = []
        for k in range(7):
            a = math.radians(-125 + k * 24)
            px, py = bx + math.cos(a) * 4.5, by + math.sin(a) * 4.5
            _cyl(bm_stone, 0.26, 0.22, 1.15, 6, (px, py, bz + 0.25))
            rail_pts.append((px, py, bz + 1.38))
            if k in (0, 3, 6):
                _cyl(bm_glow, 0.18, 0.16, 0.34, 6, (px, py, bz + 1.56))
        _add_swept_arch_tube(bm_stone, rail_pts, rw=0.22, rh=0.14, segs=5)
        # Monumental Gilded HOLLOW Intersecting Brass Astrolabe + Star-Arch Halo facing the Biblioplex Snarl!
        _cyl(bm_stone, 1.20, 0.95, 1.40, 8, (bx, by, bz + 0.25))
        _cyl(bm_gold,  0.14, 0.10, 1.15, 6, (bx, by, bz + 1.62))
        _add_torus_ring(bm_gold, (bx, by, bz + 3.25), major_r=1.35, minor_r=0.10, rot=(0.68, 0.28, 0.0), segs_maj=20, segs_min=6)
        _add_torus_ring(bm_gold, (bx, by, bz + 3.25), major_r=1.05, minor_r=0.09, rot=(-0.55, 0.82, 0.4), segs_maj=18, segs_min=6)
        _add_torus_ring(bm_gold, (bx, by, bz + 3.25), major_r=0.72, minor_r=0.07, rot=(1.15, -0.45, 0.9), segs_maj=16, segs_min=5)
        _add_ico(bm_glow, 0.32, (bx, by, bz + 3.25))
        _add_star_arch_halo(bm_gold, bx, by, bz + 3.45, radius=2.05, yaw=math.radians(-35), shards=7)
        _add_scholar_bench(bm_stone, bm_wood, bx - 2.6, by + 2.6, bz + 0.25, math.radians(-45), with_books=True, bm_book=bm_amber)
        _add_scholar_bench(bm_stone, bm_wood, bx + 2.6, by + 2.6, bz + 0.25, math.radians(45))

    # =========================================================================
    # 7. CENTRAL NE LAGOON MEADOW (38, 56) — FIVE-FOUNDERS STAR-SHARD FOUNTAIN COURT
    # =========================================================================
    tx, ty = 38.0, 56.0
    tz = sample_z(tx, ty)
    if tz > WATER_LEVEL + 1.5:
        tz += 0.35
        add_skirt_cyl(bm_stone, 6.8, tz + 0.1, depth=5.5, segs=15, loc=(tx, ty))
        _cyl(bm_stone, 6.7, 6.5, 0.36, 15, (tx, ty, tz - 0.1))
        # Pentagonal Five-Founders Fountain with 5 angled gilded dragon-wing shards + luminous water spire!
        _cyl(bm_stone, 3.15, 3.00, 0.72, 5, (tx, ty, tz + 0.25))
        _cyl(bm_teal,  2.75, 2.75, 0.14, 5, (tx, ty, tz + 0.84))
        _cyl(bm_stone, 0.65, 0.46, 1.35, 5, (tx, ty, tz + 0.84))
        _cyl(bm_bio,   0.38, 0.08, 2.25, 6, (tx, ty, tz + 2.10))
        for k in range(5):
            a = k * (2.0 * math.pi / 5.0)
            _box(bm_gold, 0.32, 0.20, 2.45, (tx + math.cos(a) * 1.45, ty + math.sin(a) * 1.45, tz + 1.95), (0.0, 0.38, a), center_z=True)
            # 5 classical university laurel topiaries in carved stone urns
            ux, uy = tx + math.cos(a + 0.62) * 5.2, ty + math.sin(a + 0.62) * 5.2
            _cyl(bm_stone,   0.68, 0.54, 0.78, 8, (ux, uy, tz + 0.25))
            _add_ico(bm_topiary, 0.75, (ux, uy, tz + 1.52), scale=(1.0, 1.0, 1.08))
            _add_ico(bm_topiary, 0.48, (ux, uy, tz + 2.48), scale=(1.0, 1.0, 1.15))
        _add_scholar_bench(bm_stone, bm_wood, tx, ty + 5.3, tz + 0.25, 0.0, with_books=True, bm_book=bm_teal)
        _add_scholar_bench(bm_stone, bm_wood, tx, ty - 5.3, tz + 0.25, math.pi)

    # =========================================================================
    # 8. SILVERQUILL CLIFFSIDE (-24, 108) & (24, 108) — QUILL MONUMENT & RHETORIC SOAPBOX
    # =========================================================================
    # West (-24, 108): Silverquill Crossed Calligraphy Quill Ink-Mirror Monument & Poetry Salon!
    sqx, sqy = -24.0, 108.0
    sqz = sample_z(sqx, sqy) + 0.30
    add_skirt_cyl(bm_obsidian, 5.0, sqz + 0.1, depth=5.0, segs=8, loc=(sqx, sqy))
    _cyl(bm_vellum,   4.9, 4.7, 0.36, 8, (sqx, sqy, sqz - 0.1))
    _cyl(bm_obsidian, 2.25, 2.12, 0.55, 8, (sqx, sqy, sqz + 0.25))  # Black-ink mirror dish
    _add_torus_ring(bm_gold, (sqx, sqy, sqz + 0.82), major_r=2.14, minor_r=0.10, segs_maj=8, segs_min=5)
    # Twin soaring crossed Silverquill calligraphy pen-nib spires!
    _cyl(bm_vellum, 0.38, 0.04, 5.2, 4, (sqx - 0.45, sqy, sqz + 0.75), rot=(0.0,  0.22, 0.2))
    _cyl(bm_gold,   0.34, 0.04, 4.9, 4, (sqx + 0.45, sqy, sqz + 0.75), rot=(0.0, -0.22, -0.2))
    for k in range(2):
        ba = math.radians(155 + k * 55)
        _add_scholar_bench(bm_obsidian, bm_vellum, sqx + math.cos(ba) * 3.6, sqy + math.sin(ba) * 3.6, sqz + 0.25, ba + math.pi * 0.5)
    for ox, oy in [(-3.4, -2.2), (3.4, -2.2)]:
        _add_flower_cluster(bm_topiary, bm_vellum, sqx + ox, sqy + oy, sqz + 0.25, 0.72, ox)

    # East (+24, 108): Silverquill Open-Air Rhetoric Duel Soapbox & Ink-Flame Braziers!
    rx, ry = 24.0, 108.0
    rz = sample_z(rx, ry) + 0.30
    add_skirt_cyl(bm_obsidian, 5.0, rz + 0.1, depth=5.0, segs=8, loc=(rx, ry))
    _cyl(bm_vellum,   4.9, 4.7, 0.36, 8, (rx, ry, rz - 0.1))
    # Stepped circular orator's dais + sharp gilded calligraphy lectern
    _cyl(bm_obsidian, 1.85, 1.70, 0.58, 8, (rx, ry + 1.2, rz + 0.25))
    _cyl(bm_gold,     0.32, 0.18, 1.35, 6, (rx, ry + 1.2, rz + 0.82))
    _box(bm_obsidian, 0.92, 0.62, 0.12, (rx, ry + 1.2, rz + 2.18), (0.28, 0, 0))
    _box(bm_vellum,   0.76, 0.48, 0.06, (rx, ry + 1.2, rz + 2.28), (0.28, 0, 0))
    # Semicircular obsidian critique benches + 4 tall ink-nib braziers
    for ba_deg in (-135, -90, -45):
        ba = math.radians(ba_deg)
        _add_scholar_bench(bm_obsidian, bm_vellum, rx + math.cos(ba) * 3.5, ry + math.sin(ba) * 3.5, rz + 0.25, ba + math.pi * 0.5)
    for k in range(4):
        ka = k * math.pi * 0.5 + math.pi * 0.25
        _cyl(bm_obsidian, 0.14, 0.08, 3.0, 4, (rx + math.cos(ka) * 4.2, ry + math.sin(ka) * 4.2, rz + 0.25))
        _cyl(bm_glow,     0.18, 0.06, 0.52, 4, (rx + math.cos(ka) * 4.2, ry + math.sin(ka) * 4.2, rz + 3.25))

    # =========================================================================
    # 9. QUANDRIX MEADOW (106, 44) — FIBONACCI SPIRAL & FLOATING TESSERACT GARDEN
    # =========================================================================
    qx, qy = 106.0, 44.0
    qz = sample_z(qx, qy)
    if qz > WATER_LEVEL + 1.2:
        qz += 0.35
        add_skirt_cyl(bm_vellum, 7.8, qz + 0.1, depth=5.0, segs=16, loc=(qx, qy))
        _cyl(bm_vellum, 7.7, 7.5, 0.36, 16, (qx, qy, qz - 0.1))
        # True Fibonacci expanding spiral of precision-clipped emerald boxwood segments!
        for k in range(22):
            t = k / 21.0
            a = t * 3.4 * math.pi
            r_sp = 2.6 + t * 4.5
            seg_len = 1.05 + t * 0.55
            _box(bm_topiary, seg_len, 0.62, 0.95 + t * 0.35, (qx + math.cos(a) * r_sp, qy + math.sin(a) * r_sp, qz + 0.24), (0, 0, a + math.pi * 0.5))
        # Center square turquoise mirror pool + tilted nested Brass Tesseract & glowing cyan fractal core!
        _box(bm_vellum, 3.6, 3.6, 0.55, (qx, qy, qz + 0.24))
        _box(bm_teal,   3.1, 3.1, 0.14, (qx, qy, qz + 0.72))
        _cyl(bm_gold,   0.18, 0.12, 1.75, 4, (qx, qy, qz + 0.78))
        # Outer tilted brass cube wireframe (12 edges connected flush vertex-to-vertex!)
        rot_t = Euler((0.62, 0.48, 0.35), "XYZ").to_matrix()
        tc = Vector((qx, qy, qz + 3.35))
        hs = 1.12
        corners = [tc + rot_t @ Vector((sx, sy, sz)) for sx in (-hs, hs) for sy in (-hs, hs) for sz in (-hs, hs)]
        for i in range(8):
            for j in range(i + 1, 8):
                if bin(i ^ j).count("1") == 1:
                    _add_beam_between(bm_gold, corners[i], corners[j], w=0.11, h=0.11)
        _add_ico(bm_bio, 0.58, (tc.x, tc.y, tc.z))
        # 4 hexagonal slate geometry-proof chalk monoliths around the outer rim!
        for k in range(4):
            a = k * math.pi * 0.5 + math.pi * 0.25
            _box(bm_obsidian, 1.55, 0.26, 2.05, (qx + math.cos(a) * 6.8, qy + math.sin(a) * 6.8, qz + 0.24), (0, 0, a + math.pi * 0.5))
            _box(bm_teal,     1.25, 0.30, 1.45, (qx + math.cos(a) * 6.8, qy + math.sin(a) * 6.8, qz + 0.58), (0, 0, a + math.pi * 0.5))

    # =========================================================================
    # 10. WITHERBLOOM GLADE (128, -76) — BUBBLING ESSENCE CAULDRON & TOADSTOOL RING
    # =========================================================================
    wbx, wby = 128.0, -76.0
    wbz = max(sample_z(wbx, wby), WATER_LEVEL + 0.9)
    # Gnarled weathered timber marsh deck on submerged pilings + timber boardwalk footbridge onto dry west shore!
    _cyl(bm_wood, 5.2, 5.2, 0.34, 10, (wbx, wby, wbz))
    for k in range(6):
        a = k * math.pi / 3.0
        _cyl(bm_wood, 0.22, 0.26, 5.2, 6, (wbx + math.cos(a) * 4.5, wby + math.sin(a) * 4.5, wbz - 5.0))
    # Connecting plank boardwalk bridge (123.5, -74.0) -> dry west bank (111.5, -69.5) with marsh lantern post!
    bw_p0, bw_p1 = (123.5, -74.0), (111.5, -69.5)
    bw_yaw = math.atan2(bw_p1[1] - bw_p0[1], bw_p1[0] - bw_p0[0])
    bw_len = math.hypot(bw_p1[0] - bw_p0[0], bw_p1[1] - bw_p0[1])
    for s in range(9):
        t = (s + 0.5) / 9.0
        px = bw_p0[0] + (bw_p1[0] - bw_p0[0]) * t
        py = bw_p0[1] + (bw_p1[1] - bw_p0[1]) * t
        pz = wbz * (1.0 - t) + max(sample_z(bw_p1[0], bw_p1[1]) + 0.15, wbz) * t
        _box(bm_wood, bw_len / 9.0 * 0.92, 2.1, 0.24, (px, py, pz), (0, 0, bw_yaw))
        if s in (2, 6):
            for side in (-0.95, 0.95):
                nx, ny = -math.sin(bw_yaw) * side, math.cos(bw_yaw) * side
                _cyl(bm_wood, 0.14, 0.16, 4.6, 5, (px + nx, py + ny, pz - 4.4))
    _cyl(bm_wood, 0.11, 0.08, 2.7, 5, (bw_p0[0] + 0.4, bw_p0[1] + 1.2, wbz + 0.2))
    _cyl(bm_glow, 0.20, 0.18, 0.36, 6, (bw_p0[0] + 0.4, bw_p0[1] + 1.2, wbz + 2.95))
    # Centerpiece: Giant Cast-Iron Essence Cauldron slung under a heavy timber tripod over emerald bog-fire!
    _cyl(bm_bio,      1.15, 0.85, 0.35, 8, (wbx, wby, wbz + 0.32))
    _add_ico(bm_obsidian, 1.25, (wbx, wby, wbz + 1.55), scale=(1.05, 1.05, 0.82))
    _cyl(bm_obsidian, 1.18, 1.24, 0.24, 10, (wbx, wby, wbz + 2.28))
    _cyl(bm_bio,      0.98, 0.98, 0.16, 10, (wbx, wby, wbz + 2.44))  # Glowing bubbling green brew!
    tripod_apex = (wbx, wby, wbz + 4.35)
    for k in range(3):
        a = k * (2.0 * math.pi / 3.0) + 0.3
        base_pt = (wbx + math.cos(a) * 2.1, wby + math.sin(a) * 2.1, wbz + 0.25)
        _add_beam_between(bm_wood, base_pt, tripod_apex, w=0.18, h=0.18)
    # Hanging dried-herb wooden drying rack + glowing potion-vial shelf
    _cyl(bm_wood, 0.10, 0.08, 2.6, 5, (wbx - 3.0, wby + 1.2, wbz + 0.30))
    _cyl(bm_wood, 0.10, 0.08, 2.6, 5, (wbx - 1.6, wby + 2.8, wbz + 0.30))
    _box(bm_wood, 2.35, 0.14, 0.14, (wbx - 2.3, wby + 2.0, wbz + 2.75), (0, 0, math.radians(48)))
    for h_i in (-0.7, 0.0, 0.7):
        _cyl(bm_topiary, 0.22, 0.08, 0.78, 5, (wbx - 2.3 + h_i * 0.65, wby + 2.0 + h_i * 0.72, wbz + 1.92))
    # Ring of 7 Witherbloom bioluminescent dark-moss & glowing-teal swamp toadstools (NO circus red!)
    for ox, oy, mh, mr, is_amber_cap in [
        ( 2.8,  0.9, 2.3, 1.32, False),
        ( 3.5, -0.7, 1.6, 0.92, True),
        ( 1.9, -2.5, 1.9, 1.08, False),
        (-2.9, -2.1, 1.7, 0.96, True),
        (-3.6, -0.6, 1.2, 0.68, False),
        ( 0.2, -3.4, 1.4, 0.80, False),
        ( 2.4,  2.4, 1.3, 0.72, True),
    ]:
        _cyl(bm_vellum, mr * 0.23, mr * 0.15, mh, 6, (wbx + ox, wby + oy, wbz + 0.30), rot=(0.08, -0.06, ox))
        _cyl(bm_bio,    mr * 0.88, mr * 0.62, 0.20, 9, (wbx + ox, wby + oy, wbz + 0.30 + mh - 0.12))
        _add_ico(bm_amber if is_amber_cap else bm_topiary, mr, (wbx + ox, wby + oy, wbz + 0.30 + mh + 0.16), scale=(1.0, 1.0, 0.50))

    # =========================================================================
    # 11. PRISMARI PLATEAU (-152, -61) — ELEMENTAL WAVE-FLAME REHEARSAL STAGE
    # =========================================================================
    prx, pry = -152.0, -61.0
    prz = sample_z(prx, pry) + 0.35
    add_skirt_cyl(bm_obsidian, 6.2, prz + 0.1, depth=5.5, segs=12, loc=(prx, pry))
    _cyl(bm_obsidian, 6.1, 5.9, 0.38, 12, (prx, pry, prz - 0.1))
    _cyl(bm_stone,    4.8, 4.6, 0.28, 12, (prx, pry, prz + 0.22))
    # Dual CONTINUOUS SWEPT sculptural Prismari wave-flame arches solidly anchored into the stage rim!
    for arch_yaw, rib_bm in [(0.45, bm_crimson), (1.95, bm_teal)]:
        rm_a = Matrix.Rotation(arch_yaw, 3, "Z")
        arch_pts = []
        gold_pts = []
        for k in range(17):
            t = k / 16.0
            ang = t * math.pi
            lx = math.cos(ang) * 5.2
            lz = math.sin(ang) * 5.4 + 0.18
            ly = math.sin(ang * 2.0) * 0.85
            vp = rm_a @ Vector((lx, ly, 0.0))
            arch_pts.append((prx + vp.x, pry + vp.y, prz + lz))
            gold_pts.append((prx + vp.x, pry + vp.y, prz + lz + 0.24))
        _add_swept_arch_tube(rib_bm,  arch_pts, rw=0.30, rh=0.20, segs=6)
        _add_swept_arch_tube(bm_gold, gold_pts, rw=0.12, rh=0.10, segs=5)
    # Centerpiece: Dynamic clashing Ice-Crystal & Molten-Flame Twist Sculpture on carved basalt plinth!
    _cyl(bm_obsidian, 1.65, 1.38, 1.10, 7, (prx, pry, prz + 0.45))
    _cyl(bm_bio,  0.60, 0.05, 3.55, 5, (prx - 0.42, pry + 0.14, prz + 1.35), rot=(0.28, -0.32, 0.5))
    _cyl(bm_glow, 0.58, 0.05, 3.35, 5, (prx + 0.42, pry - 0.14, prz + 1.35), rot=(-0.26, 0.34, 1.3))
    # Slanted basalt critique seats + 2 full A-frame wooden artist easels with elemental canvases!
    for k in range(4):
        a = math.radians(k * 90 + 25)
        _cyl(bm_obsidian, 0.68, 0.56, 0.62, 6, (prx + math.cos(a) * 4.0, pry + math.sin(a) * 4.0, prz + 0.45))
    for ex, ey, er in [(-3.45, 2.15, -0.6), (3.35, -2.05, 2.4)]:
        rm_e = Matrix.Rotation(er, 3, "Z")
        def ep(lx, ly, lz):
            v = rm_e @ Vector((lx, ly, 0.0))
            return (prx + ex + v.x, pry + ey + v.y, prz + 0.48 + lz)
        _add_beam_between(bm_wood, ep(-0.45, 0.0, 0.0), ep(0.0, 0.15, 2.15), 0.10, 0.10)
        _add_beam_between(bm_wood, ep( 0.45, 0.0, 0.0), ep(0.0, 0.15, 2.15), 0.10, 0.10)
        _add_beam_between(bm_wood, ep( 0.0, 0.72, 0.0), ep(0.0, 0.15, 2.05), 0.10, 0.10)
        _box(bm_vellum, 1.18, 0.10, 1.35, ep(0.0, -0.04, 0.68), (0.14, 0, er))
        _box(bm_crimson if ex < 0 else bm_indigo, 0.78, 0.14, 0.62, ep(0.0, -0.06, 1.05), (0.14, 0.08, er))

    # =========================================================================
    # 12. LOREHOLD HIGH MESA (-116, 144) — RELIC EXCAVATION CAMP & SPIRIT-BOUND RUINS
    # =========================================================================
    lhx, lhy = -116.0, 144.0
    lhz = sample_z(lhx, lhy) + 0.35
    add_skirt_cyl(bm_stone, 7.6, lhz + 0.1, depth=5.5, segs=12, loc=(lhx, lhy))
    _cyl(bm_stone, 7.4, 7.2, 0.34, 12, (lhx, lhy, lhz - 0.1))
    # 2 Lorehold weathered canvas archaeological field tents
    _add_lorehold_tent(bm_wood, bm_vellum, bm_crimson, bm_gold, lhx - 3.6, lhy + 2.4, lhz + 0.24, math.radians(-28), length=4.2, width=3.0, h=2.55)
    _add_lorehold_tent(bm_wood, bm_vellum, bm_crimson, bm_gold, lhx + 3.4, lhy + 2.2, lhz + 0.24, math.radians(-148), length=3.8, width=2.8, h=2.40)
    # Archaeological Excavation Pit revealing a half-unearthed Lorehold Spirit-Bound Ancient Colossus Relic!
    _box(bm_stone,  4.8, 3.1, 0.45, (lhx, lhy - 2.6, lhz + 0.22), (0, 0, 0.16))
    _box(bm_stone,  1.65, 1.35, 2.25, (lhx, lhy - 2.6, lhz + 0.40), (0.28, -0.18, 0.22))  # Tilted unearthed stone bust
    _cyl(bm_gold,   0.95, 0.72, 0.55, 6, (lhx, lhy - 2.6, lhz + 2.55), rot=(0.28, -0.18, 0.22))  # Ancient crown
    _add_ico(bm_glow, 0.48, (lhx + 0.22, lhy - 3.32, lhz + 1.55))  # Glowing Lorehold spirit-core shining from chest!
    # Flanking carved sandstone rune-steles, scroll crates & ancient amphora jars!
    for sx_s, sy_s, sr in [(-2.6, -2.4, 0.35), (2.7, -2.3, -0.40)]:
        _box(bm_stone, 1.15, 0.36, 2.55, (lhx + sx_s, lhy + sy_s, lhz + 0.24), (0.06, -0.08, sr))
        _box(bm_amber, 0.72, 0.40, 1.45, (lhx + sx_s, lhy + sy_s, lhz + 0.85), (0.06, -0.08, sr))
    for cx_o, cy_o, cz_o, cs in [(-1.4, 0.2, 0.24, 0.90), (-0.4, 0.4, 0.24, 0.76), (-0.9, 0.3, 1.04, 0.68)]:
        _box(bm_wood, cs, cs, cs, (lhx + cx_o, lhy + cy_o, lhz + cz_o), (0, 0, cx_o))
    for ax_o, ay_o in [(1.5, -0.3), (2.1, -0.7), (1.8, 0.2)]:
        _cyl(bm_crimson, 0.26, 0.14, 0.82, 7, (lhx + ax_o, lhy + ay_o, lhz + 0.24))

    # =========================================================================
    # 13. SOUTHERN HARBOR QUAY (0, -145) — FRESHMAN CHECK-IN KIOSK & STEAMER TRUNKS
    # =========================================================================
    quay_z = WATER_LEVEL + 1.5
    _add_club_stall(bm_wood, bm_obsidian, bm_vellum, bm_teal, bm_gold, bm_glow, 7.6, -146.5, quay_z, math.radians(180), kind="books", bm_extra=bm_amber)
    for tx_o, ty_o, tz_o, tw, td, th, tbm in [
        (-8.6, -146.2, 0.0,  1.45, 0.85, 0.68, bm_crimson),
        (-8.4, -145.1, 0.0,  1.30, 0.78, 0.62, bm_indigo),
        (-8.5, -145.7, 0.68, 1.15, 0.72, 0.56, bm_wood),
    ]:
        _box(tbm,     tw, td, th, (tx_o, ty_o, quay_z + tz_o), (0, 0, 0.25))
        _box(bm_gold, tw + 0.04, td + 0.04, 0.08, (tx_o, ty_o, quay_z + tz_o + th - 0.06), (0, 0, 0.25))
    _cyl(bm_gold, 0.34, 0.28, 0.64, 6, (-8.5, -145.7, quay_z + 1.24))

    # =========================================================================
    # 14. COLLEGE-BIOME-MATCHED BOTANICAL ACCENTS (Auto-Filtered Clear!)
    # =========================================================================
    rng = random.Random(2026)
    biome_candidates = [
        # Central: Strixhaven university golden marigolds & parchment laurels
        (-14, -46, "central"), (14, -46, "central"), (-26, -64, "central"), (26, -64, "central"),
        (-14, -96, "central"), (14, -96, "central"), (-46, -24, "central"), (-44, -64, "central"),
        ( 44, -44, "central"), (54, -46, "central"), ( 48, -14, "central"), ( 28, -22, "central"),
        (-28,  42, "central"), (-16, 48, "central"), ( 18,  48, "central"), ( 30,  44, "central"),
        (-48,  22, "central"), (-54,  4, "central"), (-16,-118, "central"), ( 16,-118, "central"),
        # Silverquill: crisp white roses in obsidian curbs
        (-36, 114, "silver"), (36, 114, "silver"), (-16, 112, "silver"), (16, 112, "silver"),
        (-32, 146, "silver"), (32, 146, "silver"),
        # Quandrix: clipped geometric pyramid boxwoods & cyan-indigo blooms
        (76, 54, "quand"), (92, 50, "quand"), (118, 66, "quand"), (78, 96, "quand"), (124, 38, "quand"),
        # Prismari: fiery crimson & electric-indigo alpine flame-lilies
        (-74, -70, "prism"), (-106, -64, "prism"), (-124, -84, "prism"), (-154, -82, "prism"), (-98, -104, "prism"),
        # Lorehold: desert sandstone cairns & warm ochre-crimson blooms
        (-74, 42, "lore"), (-96, 56, "lore"), (-118, 70, "lore"), (-142, 74, "lore"), (-132, 102, "lore"),
    ]
    for idx, (fx, fy, biome) in enumerate(biome_candidates):
        fz = sample_z(fx, fy)
        if fz < WATER_LEVEL + 1.5 or sample_slope(fx, fy) > 0.62:
            continue
        if not is_clear_of_stamps(fx, fy, 1.2):
            continue
        if any(math.hypot(fx - rx, fy - ry) < rr + 0.8 for rx, ry, rr in road_clearance_pts):
            continue
        rad = rng.uniform(0.68, 1.02)
        if biome == "silver":
            _cyl(bm_obsidian, rad * 1.05, rad * 0.95, 0.36, 6, (fx, fy, fz - 0.08))
            _add_flower_cluster(bm_topiary, bm_vellum, fx, fy, fz + 0.20, rad * 0.85, rng.uniform(0, 6.28))
        elif biome == "quand":
            # Geometric clipped pyramid boxwood topiary + indigo bloom!
            _cyl(bm_vellum,  rad * 0.92, rad * 0.85, 0.35, 4, (fx, fy, fz - 0.08), rot=(0, 0, 0.78))
            _cyl(bm_topiary, rad * 0.82, 0.06, rad * 2.1, 4, (fx, fy, fz + 0.24), rot=(0, 0, 0.78))
        elif biome == "lore":
            # Stacked desert sandstone cairn stones + warm amber/crimson tuft
            _cyl(bm_stone, rad * 0.72, rad * 0.55, 0.55, 6, (fx, fy, fz - 0.08))
            _cyl(bm_stone, rad * 0.45, rad * 0.32, 0.42, 6, (fx, fy, fz + 0.46))
            _add_flower_cluster(bm_topiary, bm_amber if idx % 2 == 0 else bm_crimson, fx + 0.7, fy + 0.4, fz - 0.08, rad * 0.65, idx)
        elif biome == "prism":
            _add_flower_cluster(bm_topiary, bm_crimson if idx % 2 == 0 else bm_indigo, fx, fy, fz - 0.08, rad, rng.uniform(0, 6.28))
        else:
            _add_flower_cluster(bm_topiary, bm_amber if idx % 2 == 0 else bm_vellum, fx, fy, fz - 0.08, rad, rng.uniform(0, 6.28))

    # =========================================================================
    # MERGE INTO ONLY 12 ZERO-OVERHEAD BATCHED MESHES (0 EXTRA TEXTURES/LIGHTS!)
    # =========================================================================
    create_obj = api["create_obj"]
    create_obj("Park_StonePlazas",      bm_stone,    col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel)
    create_obj("Park_WoodCraft",        bm_wood,     col, PAL["timber_b"],     PAL["timber_t"],     mat=mat_cel)
    create_obj("Park_ObsidianIron",     bm_obsidian, col, PAL["iron_frame_b"], PAL["iron_frame_t"], mat=mat_cel)
    create_obj("Park_GoldTrim",         bm_gold,     col, PAL["gold_bot"],     PAL["gold_top"],     mat=mat_cel)
    create_obj("Park_VellumMarble",     bm_vellum,   col, "#d9ccb4",           "#faf2e2",           mat=mat_cel)
    create_obj("Park_CrimsonAccents",   bm_crimson,  col, "#8c2d2b",           "#d9554c",           mat=mat_cel)
    create_obj("Park_TealAccents",      bm_teal,     col, "#256660",           "#4fa89e",           mat=mat_cel)
    create_obj("Park_IndigoAccents",    bm_indigo,   col, "#2e3d6b",           "#6379b8",           mat=mat_cel)
    create_obj("Park_TopiaryGreenery",  bm_topiary,  col, "#2f5734",           "#649658",           mat=mat_cel)
    create_obj("Park_AmberAccents",     bm_amber,    col, "#cf8f2b",           "#ffe074",           mat=mat_cel)
    create_obj("Park_WarmLanterns",     bm_glow,     col, PAL["window_warm"],  "#fff4cc",           mat=mat_win, ao_base=0.0)
    create_obj("Park_ArcaneGlow",       bm_bio,      col, PAL["bayou_glow"],   "#b8fff2",           mat=mat_bio, ao_base=0.0)
