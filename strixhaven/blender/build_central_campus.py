"""
Strixhaven Central Campus — Direction A: Pseudo-2D Ligne Claire (Chants of Sennaar / Moebius)
=============================================================================================
Faithfully built after the approved Direction A look-dev render (style_a_ligne_claire):
- ZERO literal tiled brick/shingle textures — 100% pure sculptural geometry + curated flat/gradient
  color blocking designed specifically for Three.js 3-tone Cel Shading + Depth/Normal Ink Outlines!
- CLIFF-ERUPTING CARVED STONE DAWNBOW: Two colossal angled granite monolith piers surging directly
  out of the West and East canyon cliffs and fracturing upward into chiseled faceted boulders inlaid
  with delicate golden rune lines.
- TRUE MONUMENTAL SCALE: Soaring ~52m collegiate-gothic Biblioplex with open gilded filigree dome
  & radiant Snarl dominating the central canyon island, vs cozy human-scale Bow's End Tavern (real
  3D oak timber beams) and Firejolt Cafe (terracotta roof + garden patio) along the southwest cliffs.
- WIDE, LONG CEREMONIAL BRIDGE from sunlit Archway Commons straight to the Biblioplex portal,
  plus East/West chasm viaducts, cel-foam turquoise lagoon, cascading waterfalls, and faceted trees.
"""

import math
import os
import random
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
BLEND_OUT = os.path.join(SCRIPT_DIR, "strixhaven_central.blend")
GLB_OUT = os.path.join(PROJECT_DIR, "assets", "central_campus.glb")

random.seed(108)

# ---------------------------------------------------------------------------
# Curated Direction A Ligne Claire Palette (Moebius / Chants of Sennaar)
# ---------------------------------------------------------------------------
def hex_to_linear(hex_str, alpha=1.0):
    hex_str = hex_str.lstrip("#")
    r = int(hex_str[0:2], 16) / 255.0
    g = int(hex_str[2:4], 16) / 255.0
    b = int(hex_str[4:6], 16) / 255.0
    def s2l(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (s2l(r), s2l(g), s2l(b), alpha)


PAL = {
    # Warm sunlit alabaster stone (clean flat-to-subtle gradient, zero noise!)
    "stone_top":      "#f4ecd8",
    "stone_bot":      "#dfd4bd",
    "stone_trim_t":   "#ebe1ca",
    "stone_trim_b":   "#cfc3ab",
    # Direction A refined muted sage-slate roofs & spire caps
    "roof_sage_t":    "#6d8b8c",
    "roof_sage_b":    "#4d686b",
    # Satin brushed gold for the iconic open lattice dome & finials
    "gold_top":       "#f5d678",
    "gold_bot":       "#cfa042",
    # Chiseled cool-warm ancient granite stone for cliff-erupting Dawnbow
    "granite_top":    "#b8bfc4",
    "granite_bot":    "#8b949c",
    # Warm canyon sandstone cliffs & lush sunlit cel meadow
    "cliff_top":      "#ccb596",
    "cliff_bot":      "#9c8770",
    "meadow_top":     "#a6cb7e",
    "meadow_bot":     "#7ea862",
    "path_cream":     "#efe2c4",
    # Cozy human-scale Tavern & Cafe accents
    "plaster_t":      "#f4ead5",
    "plaster_b":      "#e3d4b8",
    "timber_t":       "#6b523e",
    "timber_b":       "#4f3b2c",
    "tavern_roof_t":  "#8c755e",
    "tavern_roof_b":  "#6b5846",
    "cafe_roof_t":    "#e0865d",
    "cafe_roof_b":    "#bf6542",
    "awning_cream":   "#f8f0dc",
    # Faceted stylized Ligne Claire foliage (like Direction A!)
    "tree_top":       "#9cc975",
    "tree_bot":       "#639455",
    "cypress_top":    "#598761",
    "cypress_bot":    "#375e46",
    "trunk_top":      "#826952",
    "trunk_bot":      "#5e4a39",
    # Clean magical accents (no neon blowout!)
    "snarl_core":     "#fff3c4",
    "window_warm":    "#ffd782",
    "rune_gold":      "#f2cd66",
    "crystal_top":    "#7cecf7",
    "crystal_bot":    "#35b6cc",
    "torch_flame":    "#ffd673",
    "water_lagoon":   "#4bbcd0",
    "waterfall":      "#daf8fc",
}


# ---------------------------------------------------------------------------
# Scene & Materials (Pure Vertex-Color Driven for Clean Toon Shader Conversion)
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


def get_cel_mat(name="Mat_LigneClaire_VC", roughness=0.92):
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
        bsdf.inputs["Specular IOR Level"].default_value = 0.08
    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    MATERIALS[name] = mat
    return mat


def get_emissive_mat(name, hex_col, strength=1.8):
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
    bsdf.inputs["Roughness"].default_value = 0.2
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = col
    elif "Emission" in bsdf.inputs:
        bsdf.inputs["Emission"].default_value = col
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    MATERIALS[name] = mat
    return mat


def apply_vc_gradient(mesh, bot_hex, top_hex, sky_lift=0.04):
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
        for li in poly.loop_indices:
            v = verts[mesh.loops[li].vertex_index]
            t = max(0.0, min(1.0, (v.co.z - zmin) / span + lift))
            attr.data[li].color = (
                bot[0] + (top[0] - bot[0]) * t,
                bot[1] + (top[1] - bot[1]) * t,
                bot[2] + (top[2] - bot[2]) * t,
                1.0,
            )


def apply_terrain_vc(mesh):
    """Crisp Direction-A color blocking: warm sandstone cliffs vs sunlit cel-green plateaus + sandy roads."""
    c_cliff_b = hex_to_linear(PAL["cliff_bot"])
    c_cliff_t = hex_to_linear(PAL["cliff_top"])
    c_mead_b  = hex_to_linear(PAL["meadow_bot"])
    c_mead_t  = hex_to_linear(PAL["meadow_top"])
    c_path    = hex_to_linear(PAL["path_cream"])

    verts = mesh.vertices
    attr = mesh.color_attributes.get("Col") or mesh.color_attributes.new(name="Col", type="BYTE_COLOR", domain="CORNER")
    mesh.color_attributes.active_color = attr

    for poly in mesh.polygons:
        up = max(0.0, poly.normal.z)
        # Clean smooth cliff-to-meadow transition along concentric polar rings (zero sawtooth!)
        is_grass = max(0.0, min(1.0, (up - 0.64) / 0.18))
        for li in poly.loop_indices:
            v = verts[mesh.loops[li].vertex_index]
            ht = max(0.0, min(1.0, (v.co.z + 11.0) / 18.0))
            cliff_c = [c_cliff_b[k] + (c_cliff_t[k] - c_cliff_b[k]) * ht for k in range(3)]
            mt = max(0.0, min(1.0, (v.co.z - 1.0) / 6.0))
            mead_c = [c_mead_b[k] + (c_mead_t[k] - c_mead_b[k]) * mt for k in range(3)]
            gw = is_grass if v.co.z > -0.5 else 0.0
            col = [cliff_c[k] * (1.0 - gw) + mead_c[k] * gw for k in range(3)]

            # Clean sandy footpath connecting Archway Commons -> Firejolt Cafe -> Bow's End Tavern
            if gw > 0.5 and v.co.x < -8.0 and v.co.y < -10.0:
                d_path = abs((v.co.x + 28.0) * 0.65 - (v.co.y + 42.0) * 0.45)
                if d_path < 2.6 and -62.0 < v.co.y < -12.0:
                    col = [c_path[k] for k in range(3)]
            attr.data[li].color = (col[0], col[1], col[2], 1.0)


def create_obj(name, bm, col, bot_hex, top_hex, mat=None, smooth=False, loc=(0, 0, 0), rot=(0, 0, 0), is_terrain=False):
    bm.normal_update()
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    if is_terrain:
        # Smooth all terrain normals so curved canyon rims & hills have ZERO jagged facet-grid lines!
        for p in mesh.polygons:
            p.use_smooth = True
        apply_terrain_vc(mesh)
    else:
        for p in mesh.polygons:
            p.use_smooth = smooth
        if bot_hex and top_hex:
            apply_vc_gradient(mesh, bot_hex, top_hex)

    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat if mat else get_cel_mat())
    link_obj(obj, col)
    return obj


# ---------------------------------------------------------------------------
# Geometry Primitives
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
    inner_r = max(0.15, outer_r - thickness)
    pillar_h = max(0.4, height - outer_r * 1.18)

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
            bm.verts.new(mat_r @ Vector((po[0],  hd, pi[1])) + off),
        ])

    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(4):
            kn = (k + 1) % 4
            bm.faces.new((a[k], a[kn], b[kn], b[k]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])


def make_empty(name, col, loc):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "PLAIN_AXES"
    e.empty_display_size = 2.0
    e.location = loc
    link_obj(e, col)
    return e


# ---------------------------------------------------------------------------
# 1. Crisp Chiseled Canyon Chasm, Turquoise Lagoon & Cel Waterfalls (Direction A)
# ---------------------------------------------------------------------------
def terrain_height(x, y):
    r = math.hypot(x, y)
    ang = math.atan2(y, x)
    # Crisp angular canyon faceting
    crag = (
        math.sin(x * 0.13 + y * 0.09) * 1.1
        + math.cos(x * 0.22 - y * 0.18) * 0.65
        + math.sin(r * 0.15 + ang * 4.0) * 0.5
    )

    island_r = 21.0 + math.cos(ang * 4.0) * 1.5 + crag * 0.6
    rim_r = 45.0 + math.sin(ang * 3.0 + 0.4) * 2.2 + crag * 0.8

    # Open radiant sea/lagoon horizon to the North (just like Direction A's open turquoise water horizon!)
    north_open = math.exp(-((ang - math.pi * 0.5) ** 2) / 0.55)

    if r < island_r - 2.0:
        return 2.0 + max(0.0, (1.0 - r / island_r)) * 0.35
    elif r < island_r + 3.6:
        t = (r - (island_r - 2.0)) / 5.6
        t = t * t * (3.0 - 2.0 * t)
        return 2.0 * (1.0 - t) + (-11.5 + crag * 0.35) * t
    elif r < rim_r - 3.0:
        return -11.8 + crag * 0.4
    elif r < rim_r + 4.4:
        t = (r - (rim_r - 3.0)) / 7.4
        t = t * t * (3.0 - 2.0 * t)
        plateau_h = (3.4 if x > 22 else 2.6) * (1.0 - 1.35 * north_open)
        return (-11.8 + crag * 0.4) * (1.0 - t) + plateau_h * t
    else:
        plateau_h = (3.4 if x > 22 else 2.6) * (1.0 - 1.45 * north_open)
        # Keep West cliff slightly tiered (higher back terrace for Bow's End Tavern, lower foreground for Firejolt Cafe!)
        if x < -34 and y > -24 and y < 18:
            plateau_h += 2.2
        d_south = math.hypot(x, y + 60.0)
        d_cafe  = math.hypot(x + 28.0, y + 48.0)
        d_east  = math.hypot(x - 62.0, y - 4.0)
        d_west  = math.hypot(x + 54.0, y + 6.0)
        flat_mask = max(
            math.exp(-(d_south ** 2) / 360.0),
            math.exp(-(d_cafe ** 2) / 220.0),
            math.exp(-(d_east ** 2) / 360.0),
            math.exp(-(d_west ** 2) / 320.0),
        )
        # Gentle distant grassy capes at the far edges (leaving clean open sky & sea behind the Biblioplex!)
        outer = 0.0
        if r > 88.0:
            mt = min(1.0, (r - 88.0) / 34.0)
            outer = (math.sin(ang * 4.0 + 0.5) * 0.4 + 0.35) * (mt ** 1.3) * 7.0 * (1.0 - north_open)
        return plateau_h + (crag * 0.7) * (1.0 - flat_mask) + outer


def build_chasm_and_water(col):
    # Polar radial ring mesh aligned concentrically with the circular island & chasm rim!
    # Eliminates 100% of diagonal Cartesian-grid sawtooth / zigzag cliff edges!
    bm = bmesh.new()
    segs = 128
    # Dense rings concentrated around the island cliff (17..25) and outer chasm rim (40..51)
    radii = (
        [2.0, 6.0, 10.0, 14.0, 17.0, 19.0, 20.2, 21.4, 22.8, 24.4, 26.5]
        + [30.0, 34.0, 38.0, 41.0, 43.0, 44.6, 46.2, 48.0, 50.5, 54.0]
        + [60.0, 68.0, 78.0, 90.0, 104.0, 120.0, 138.0]
    )
    center_v = bm.verts.new((0.0, 0.0, terrain_height(0.0, 0.0)))
    rings = []
    for rad in radii:
        ring = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            x = math.cos(ang) * rad
            y = math.sin(ang) * rad
            ring.append(bm.verts.new((x, y, terrain_height(x, y))))
        rings.append(ring)

    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((center_v, rings[0][s], rings[0][sn]))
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
    create_obj("Chasm_Terrain", bm, col, None, None, smooth=True, is_terrain=True)

    # Expansive turquoise lagoon stretching out to the open North horizon (just like Direction A!)
    bm_w = bmesh.new()
    bmesh.ops.create_circle(bm_w, cap_ends=True, radius=320.0, segments=64)
    create_obj("Chasm_Lagoon_Water", bm_w, col, PAL["water_lagoon"], PAL["water_lagoon"], smooth=True, loc=(0, 0, -8.5))

    # Scenic sea rock stacks jutting cleanly from the foreground lagoon (Direction A detail!)
    for idx, (rx, ry, sc) in enumerate([(22.0, -34.0, 2.2), (-20.0, -28.0, 1.8), (28.0, -18.0, 1.5)]):
        bm_sr = build_sculpted_rock(sc * 1.4, sc * 1.1, sc * 2.8, seed=900 + idx * 17)
        create_obj(f"Lagoon_SeaRock_{idx+1}", bm_sr, col, PAL["cliff_bot"], PAL["cliff_top"], loc=(rx, ry, -8.2))

    # Cascading Cel-Styled Waterfalls (matching Direction A's twin dramatic white-cyan falls flanking the island!)
    wf_mat = get_emissive_mat("Mat_Waterfall_Flow", PAL["waterfall"], strength=0.55)
    for name, loc, w, h, rz in [
        ("WATERFALL_West_Main",  (-38.0,  6.5, -2.5), 9.0, 12.6, math.radians(15)),
        ("WATERFALL_East_Main",  ( 38.5,  6.0, -2.2), 9.0, 13.2, math.radians(-15)),
        ("WATERFALL_Island_SW",  (-16.5, -13.0, -3.4), 4.6, 10.6, math.radians(-52)),
        ("WATERFALL_Island_SE",  ( 16.5, -12.5, -3.4), 4.6, 10.6, math.radians(52)),
    ]:
        bm_wf = bmesh.new()
        uv_layer = bm_wf.loops.layers.uv.new("UVMap")
        rows = []
        for iv in range(9):
            tv = iv / 8.0
            out_y = math.sin(tv * math.pi * 0.5) * 1.4
            z = (0.5 - tv) * h
            rows.append((bm_wf.verts.new((-w * 0.5, out_y, z)), bm_wf.verts.new((w * 0.5, out_y, z)), tv))
        for iv in range(8):
            a0, a1, tv0 = rows[iv]
            b0, b1, tv1 = rows[iv + 1]
            f = bm_wf.faces.new((a0, a1, b1, b0))
            for loop, uv in zip(f.loops, [(0, tv0), (1, tv0), (1, tv1), (0, tv1)]):
                loop[uv_layer].uv = uv
        bmesh.ops.recalc_face_normals(bm_wf, faces=bm_wf.faces[:])
        create_obj(name, bm_wf, col, PAL["waterfall"], "#ffffff", mat=wf_mat, smooth=True, loc=loc, rot=(0, 0, rz))


# ---------------------------------------------------------------------------
# 2. Chiseled Faceted Rock Builder (for Cliff-Erupting Stone Dawnbow!)
# ---------------------------------------------------------------------------
def build_sculpted_rock(sx, sy, sz, seed, taper_top=0.32, sharp=True):
    """Creates crisp, bold, chiseled Moebius/Ligne-Claire faceted granite boulders."""
    rng = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    bmesh.ops.scale(bm, verts=bm.verts, vec=(sx * 0.52, sy * 0.52, sz * 0.52))

    for v in bm.verts:
        nz = v.co.z / max(sz * 0.5, 0.1)
        taper = 1.0 - taper_top * max(0.0, nz) - 0.18 * (nz * nz)
        v.co.x *= taper
        v.co.y *= taper

    # Bold planar rock cleavage facets (gives crisp comic-ink rock edges!)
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


# ---------------------------------------------------------------------------
# 3. COLOSSAL BIBLIOPLEX + CLIFF-ERUPTING CARVED STONE DAWNBOW (Direction A!)
# ---------------------------------------------------------------------------
def build_biblioplex_and_dawnbow(col):
    z0 = 2.0
    mat_cel   = get_cel_mat("Mat_LigneClaire_VC")
    mat_win   = get_emissive_mat("Mat_Window_Warm", PAL["window_warm"], strength=1.45)

    bm_stone = bmesh.new()
    bm_trim  = bmesh.new()
    bm_roof  = bmesh.new()
    bm_gold  = bmesh.new()
    bm_win   = bmesh.new()

    # --- Monumental Stepped Island Foundation ---
    add_cyl(bm_trim,  19.0, 18.2, 2.8, 32, loc=(0, 0, z0 - 1.6))
    add_cyl(bm_stone, 16.8, 16.4, 1.8, 32, loc=(0, 0, z0 + 1.1))

    # --- Grand Gothic Arched Circular Nave ---
    drum_z = z0 + 2.8
    add_cyl(bm_stone, 14.2, 14.0, 8.8, 32, loc=(0, 0, drum_z))
    num_bays = 24
    for i in range(num_bays):
        ang = 2.0 * math.pi * i / num_bays
        if abs(((ang + math.pi * 0.5 + math.pi) % (2 * math.pi)) - math.pi) < 0.24:
            continue
        bx, by = math.cos(ang) * 14.55, math.sin(ang) * 14.55
        add_box(bm_trim, 0.72, 1.25, 9.2, loc=(bx, by, drum_z), rot=(0, 0, ang))
        # Subtle pointed gothic arcade header + slender glowing lancet window
        w_ang = ang + math.pi / num_bays
        wx, wy = math.cos(w_ang) * 14.18, math.sin(w_ang) * 14.18
        add_box(bm_win, 0.24, 0.85, 3.0, loc=(wx, wy, drum_z + 1.4), rot=(0, 0, w_ang))
        add_box(bm_win, 0.24, 0.75, 2.4, loc=(wx, wy, drum_z + 5.2), rot=(0, 0, w_ang))

    add_cyl(bm_trim, 15.2, 15.2, 0.85, 32, loc=(0, 0, drum_z + 8.6))
    add_cyl(bm_roof, 14.9, 13.2, 2.2, 32, loc=(0, 0, drum_z + 9.4))

    # --- Soaring Cruciform Gothic Cathedral Wings ---
    for wx, wy, rz, is_main in [
        (0.0, -11.8, 0.0, True),
        (0.0,  11.8, math.pi, False),
        (11.8,  0.0, math.pi * 0.5, False),
        (-11.8, 0.0, -math.pi * 0.5, False),
    ]:
        w_len = 11.4 if is_main else 9.6
        w_wid = 9.8 if is_main else 8.4
        w_h   = 14.0 if is_main else 12.2
        add_box(bm_stone, w_wid, w_len, w_h, loc=(wx, wy, drum_z), rot=(0, 0, rz))
        add_gable_roof(bm_roof, w_len + 1.0, w_wid + 1.1, 6.0 if is_main else 5.2,
                       loc=(wx, wy, drum_z + w_h - 0.1), rot_z=rz + math.pi * 0.5)
        add_box(bm_gold, 0.28, w_len + 0.6, 0.45, loc=(wx, wy, drum_z + w_h + (5.9 if is_main else 5.1)), rot=(0, 0, rz))

        fwd = Vector((math.sin(rz), -math.cos(rz), 0.0))
        front_p = Vector((wx, wy, drum_z)) + fwd * (w_len * 0.5 + 0.35)
        add_pointed_arch(bm_trim, w_wid * 0.78, w_h * 0.78, 1.05, 1.5, segs=12, loc=front_p, rot_z=rz)
        if is_main:
            # Grand recessed gothic doorway + tall rose-lancet tracery above
            add_box(bm_win, 3.6, 0.45, 7.2, loc=front_p + Vector((0, 0.55, 0.1)), rot=(0, 0, rz))
            add_box(bm_win, 2.2, 0.4, 4.2, loc=front_p + Vector((0, 0.15, w_h * 0.80)), rot=(0, 0, rz))
        else:
            add_box(bm_win, 2.2, 0.4, 4.8, loc=front_p + Vector((0, 0.35, 2.4)), rot=(0, 0, rz))

    # --- Sweeping Double-Tier Flying Buttresses & Outer Needle Turrets ---
    for i in range(8):
        ang = math.radians(i * 45 + 22.5)
        p_out = Vector((math.cos(ang) * 14.8, math.sin(ang) * 14.8, drum_z + 9.2))
        p_in  = Vector((math.cos(ang) * 8.2,  math.sin(ang) * 8.2,  drum_z + 18.2))
        dv = p_in - p_out
        pitch = math.atan2(dv.z, math.hypot(dv.x, dv.y))
        add_box(bm_trim, dv.length, 0.72, 1.25, loc=(p_out + p_in) * 0.5, rot=(0, -pitch, ang), center_z=True)
        add_box(bm_stone, 1.9, 1.9, 5.4, loc=(p_out.x, p_out.y, drum_z + 8.8), rot=(0, 0, ang))
        add_cyl(bm_roof, 1.4, 0.05, 6.6, 4, loc=(p_out.x, p_out.y, drum_z + 14.1), rot=(0, 0, ang + math.pi * 0.25))
        add_cyl(bm_gold, 0.14, 0.02, 1.4, 6, loc=(p_out.x, p_out.y, drum_z + 20.6))

    # --- FOUR COLOSSAL NEEDLE-SLENDER CORNER SPIRES (Reaching Z = 41m!) ---
    for sx, sy in [(-9.8, -9.8), (9.8, -9.8), (-9.8, 9.8), (9.8, 9.8)]:
        add_box(bm_stone, 4.2, 4.2, 20.8, loc=(sx, sy, drum_z))
        add_box(bm_trim,  4.8, 4.8, 0.85, loc=(sx, sy, drum_z + 20.6))
        for side_ang in [0, math.pi * 0.5, math.pi, -math.pi * 0.5]:
            wx, wy = sx + math.cos(side_ang) * 2.14, sy + math.sin(side_ang) * 2.14
            add_box(bm_win, 0.16, 0.78, 4.4, loc=(wx, wy, drum_z + 14.6), rot=(0, 0, side_ang))
            add_box(bm_win, 0.16, 0.72, 3.2, loc=(wx, wy, drum_z + 9.2), rot=(0, 0, side_ang))
        add_cyl(bm_roof, 3.15, 0.06, 14.2, 4, loc=(sx, sy, drum_z + 21.4), rot=(0, 0, math.pi * 0.25))
        add_cyl(bm_gold, 0.18, 0.02, 2.8, 6, loc=(sx, sy, drum_z + 35.4))

    # --- Central Crossing Drum & Grand Open Gilded Filigree Dome (Reaching Z = 51m!) ---
    cross_z = drum_z + 10.8
    add_cyl(bm_stone, 8.6, 8.3, 10.6, 24, loc=(0, 0, cross_z))
    for i in range(16):
        ang = 2.0 * math.pi * i / 16
        add_box(bm_win, 0.22, 1.0, 4.6, loc=(math.cos(ang) * 8.4, math.sin(ang) * 8.4, cross_z + 3.4), rot=(0, 0, ang))
    add_cyl(bm_gold, 9.0, 9.0, 0.75, 24, loc=(0, 0, cross_z + 10.5))

    dome_z = cross_z + 11.1
    for i in range(10):
        ang = 2.0 * math.pi * i / 10
        add_cyl(bm_gold, 0.34, 0.28, 6.0, 8, loc=(math.cos(ang) * 7.0, math.sin(ang) * 7.0, dome_z))
        for s in range(10):
            a0, a1 = (s / 10.0) * math.pi * 0.5, ((s + 1) / 10.0) * math.pi * 0.5
            p0 = Vector((math.cos(ang) * math.cos(a0) * 7.0, math.sin(ang) * math.cos(a0) * 7.0, dome_z + 5.9 + math.sin(a0) * 8.2))
            p1 = Vector((math.cos(ang) * math.cos(a1) * 7.0, math.sin(ang) * math.cos(a1) * 7.0, dome_z + 5.9 + math.sin(a1) * 8.2))
            dv = p1 - p0
            pitch = math.atan2(dv.z, math.hypot(dv.x, dv.y))
            add_box(bm_gold, dv.length + 0.18, 0.32, 0.32, loc=(p0 + p1) * 0.5, rot=(0, -pitch, ang), center_z=True)

    for r_lat, z_lat in [(7.05, dome_z + 5.95), (6.0, dome_z + 9.9), (3.5, dome_z + 12.8)]:
        for i in range(24):
            a0, a1 = 2.0 * math.pi * i / 24, 2.0 * math.pi * (i + 1) / 24
            p0 = Vector((math.cos(a0) * r_lat, math.sin(a0) * r_lat, z_lat))
            p1 = Vector((math.cos(a1) * r_lat, math.sin(a1) * r_lat, z_lat))
            dv = p1 - p0
            add_box(bm_gold, dv.length + 0.1, 0.24, 0.24, loc=(p0 + p1) * 0.5, rot=(0, 0, math.atan2(dv.y, dv.x)), center_z=True)
    add_cyl(bm_gold, 0.42, 0.03, 5.0, 8, loc=(0, 0, dome_z + 14.0))

    create_obj("Biblioplex_Masonry", bm_stone, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel)
    create_obj("Biblioplex_Trim", bm_trim, col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel)
    create_obj("Biblioplex_Roofs", bm_roof, col, PAL["roof_sage_b"], PAL["roof_sage_t"], mat=mat_cel)
    create_obj("Biblioplex_GildedCrown", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    create_obj("Biblioplex_GlowingWindows", bm_win, col, PAL["window_warm"], "#fff7d9", mat=mat_win)

    # --- THE SNARL (Warm golden radiant core + spinning gilded celestial rings) ---
    snarl_z = dome_z + 6.2
    bm_snarl = bmesh.new()
    bmesh.ops.create_icosphere(bm_snarl, subdivisions=2, radius=2.7)
    create_obj("SPIN_Snarl_Core", bm_snarl, col, PAL["snarl_core"], "#ffffff",
               mat=get_emissive_mat("Mat_Snarl_Core", PAL["snarl_core"], strength=2.6),
               smooth=True, loc=(0, 0, snarl_z))

    ring_mat = get_emissive_mat("Mat_Snarl_Ring", PAL["rune_gold"], strength=1.55)
    for idx, (rmaj, rmin, tilt) in enumerate([
        (4.2, 0.13, (0.55, 0.25, 0.0)),
        (5.1, 0.09, (-0.48, 0.72, 0.35)),
        (5.8, 0.07, (0.85, -0.45, 0.2)),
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

    def create_surface_runes(rock_obj, name, col, mat, span_x, span_z):
        """Ray-projects delicate golden glyph lines flush onto the sculpted rock face so they NEVER poke into air."""
        bpy.context.view_layer.update()
        bm = bmesh.new()
        strokes = [
            [(0.0, -span_z * 0.28), (0.0, span_z * 0.28)],
            [(-span_x * 0.16, span_z * 0.04), (0.0, span_z * 0.16), (span_x * 0.16, span_z * 0.04)],
            [(-span_x * 0.13, -span_z * 0.14), (0.0, -span_z * 0.04), (span_x * 0.13, -span_z * 0.14)],
        ]
        ribbon_w = max(0.10, span_x * 0.028)
        for pts in strokes:
            for seg_i in range(len(pts) - 1):
                p0, p1 = pts[seg_i], pts[seg_i + 1]
                samples = []
                steps = 8
                for s in range(steps + 1):
                    t = s / steps
                    lx = p0[0] + (p1[0] - p0[0]) * t
                    lz = p0[1] + (p1[1] - p0[1]) * t
                    hit, loc, norm, _ = rock_obj.ray_cast(Vector((lx, -span_x * 2.5, lz)), Vector((0, 1, 0)))
                    if hit:
                        samples.append((loc + norm * 0.07, norm))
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
            loc=rock_obj.location, rot=rock_obj.rotation_euler
        )


    # --- CLIFF-ERUPTING CARVED STONE DAWNBOW (Directly inspired by Direction A!) ---
    # 1. Two COLOSSAL tilted granite stone piers bursting out of the NW & NE cliffs (well clear of Stadium!)
    rune_mat = get_emissive_mat("Mat_Dawnbow_Runes", PAL["rune_gold"], strength=1.15)
    for side_idx, (side_sign, px, py, tilt_y) in enumerate([
        (-1, -58.0, 22.0,  0.54),
        ( 1,  62.0, 24.0, -0.54),
    ]):
        bm_pier = build_sculpted_rock(13.5, 11.5, 36.0, seed=101 + side_idx * 41, taper_top=0.38)
        pier_obj = create_obj(
            f"Dawnbow_CliffPier_{side_idx+1}", bm_pier, col,
            PAL["granite_bot"], PAL["granite_top"], mat=mat_cel,
            loc=(px, py, 14.5), rot=(0.10, tilt_y, side_sign * 0.16)
        )
        create_surface_runes(pier_obj, f"Dawnbow_PierRune_{side_idx+1}", col, rune_mat, 13.5, 34.0)

    # 2. Nine bold fractured grey-stone megaliths arcing cleanly from West pier -> Crown -> East pier!
    num_stones = 9
    for i in range(num_stones):
        t = (i + 0.5) / num_stones
        ang = math.pi * (0.82 - t * 0.64)
        rx = 52.0
        ax = math.cos(ang) * rx + 2.0
        ay = 22.0 - math.sin(ang) * 7.0
        az = 18.0 + math.sin(ang) * 38.5

        dx, dy, dz = math.sin(ang) * rx, 0.0, math.cos(ang) * 38.5
        rot_e = Vector((dx, dy, dz)).normalized().to_track_quat("Z", "Y").to_euler()

        crown_w = math.sin(t * math.pi)
        sx = random.uniform(5.2, 6.8) * (1.0 - 0.24 * crown_w)
        sy = random.uniform(3.6, 4.8) * (1.0 - 0.22 * crown_w)
        sz = random.uniform(11.0, 15.2) * (1.0 - 0.30 * crown_w)

        bm_rock = build_sculpted_rock(sx, sy, sz, seed=400 + i * 23, taper_top=0.22)
        rock_obj = create_obj(
            f"FLOAT_Dawnbow_Rock_{i+1:02d}", bm_rock, col,
            PAL["granite_bot"], PAL["granite_top"], mat=mat_cel,
            loc=(ax, ay, az), rot=rot_e
        )
        create_surface_runes(rock_obj, f"FLOAT_Dawnbow_Rune_{i+1:02d}", col, rune_mat, sx, sz)

        bm_sh = build_sculpted_rock(sx * 0.34, sy * 0.34, sz * 0.28, seed=800 + i * 19)
        create_obj(
            f"FLOAT_Dawnbow_Shard_{i+1:02d}", bm_sh, col,
            PAL["granite_bot"], PAL["granite_top"], mat=mat_cel,
            loc=(ax + random.uniform(-4.5, 4.5), ay + random.uniform(-2.5, 2.5), az + random.uniform(-4.0, 4.0)),
            rot=(random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3))
        )


# ---------------------------------------------------------------------------
# 4. THREE GRAND MULTI-ARCH STONE VIADUCT BRIDGES (Hero Wide South + East + West)
# ---------------------------------------------------------------------------
def build_viaduct(bm_stone, bm_trim, bm_gold, bm_flame, p_start, p_end, width, deck_z, arches=5, obelisks=True):
    vec = Vector(p_end) - Vector(p_start)
    length = vec.length
    ang = math.atan2(vec.y, vec.x)
    mid = (Vector(p_start) + Vector(p_end)) * 0.5
    deck_thick = 1.45

    add_box(bm_stone, length, width, deck_thick, loc=(mid.x, mid.y, deck_z - deck_thick), rot=(0, 0, ang))
    for side in (-1, 1):
        off = Vector((-math.sin(ang) * side * (width * 0.5 - 0.42), math.cos(ang) * side * (width * 0.5 - 0.42), 0))
        add_box(bm_trim, length, 0.68, 1.15, loc=(mid.x + off.x, mid.y + off.y, deck_z), rot=(0, 0, ang))

    span_len = length / arches
    pier_bot_z = -12.5
    pier_h = (deck_z - deck_thick) - pier_bot_z
    for i in range(arches + 1):
        t = i / arches
        px, py = p_start[0] + vec.x * t, p_start[1] + vec.y * t
        add_box(bm_trim, 2.1, width * 0.96, pier_h, loc=(px, py, pier_bot_z), rot=(0, 0, ang))
        if obelisks and 0 < i < arches:
            for side in (-1, 1):
                ox = px - math.sin(ang) * side * (width * 0.5 - 0.42)
                oy = py + math.cos(ang) * side * (width * 0.5 - 0.42)
                add_cyl(bm_stone, 0.44, 0.14, 4.2, 4, loc=(ox, oy, deck_z + 0.95), rot=(0, 0, ang + math.pi * 0.25))
                add_cyl(bm_gold,  0.18, 0.02, 0.85, 4, loc=(ox, oy, deck_z + 5.10), rot=(0, 0, ang + math.pi * 0.25))
                bx, by = ox + math.cos(ang) * (span_len * 0.5), oy + math.sin(ang) * (span_len * 0.5)
                add_cyl(bm_gold,  0.32, 0.42, 0.55, 8, loc=(bx, by, deck_z + 1.0))
                add_cyl(bm_flame, 0.26, 0.04, 0.75, 6, loc=(bx, by, deck_z + 1.55))

    for i in range(arches):
        t = (i + 0.5) / arches
        ax, ay = p_start[0] + vec.x * t, p_start[1] + vec.y * t
        add_pointed_arch(bm_stone, span_len * 0.92, 7.2, 1.15, width * 0.9, segs=10,
                         loc=(ax, ay, deck_z - deck_thick - 6.8), rot_z=ang)


def build_bridges(col):
    mat_cel = get_cel_mat("Mat_LigneClaire_VC")
    mat_flame = get_emissive_mat("Mat_Torch_Flame", PAL["torch_flame"], strength=1.9)
    bm_stone, bm_trim, bm_gold, bm_flame = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()

    # 1. WIDE, LONG HERO SOUTH CEREMONIAL BRIDGE
    build_viaduct(bm_stone, bm_trim, bm_gold, bm_flame, (0.0, -52.5, 0.0), (0.0, -17.0, 0.0), width=7.8, deck_z=4.2, arches=5, obelisks=True)
    # 2. EAST CHASM VIADUCT -> Stadium
    build_viaduct(bm_stone, bm_trim, bm_gold, bm_flame, (16.5, 0.0, 0.0), (47.5, 1.5, 0.0), width=4.6, deck_z=4.1, arches=4, obelisks=False)
    # 3. WEST CHASM VIADUCT -> West Cliff
    build_viaduct(bm_stone, bm_trim, bm_gold, bm_flame, (-16.5, 0.0, 0.0), (-47.5, -1.5, 0.0), width=4.6, deck_z=4.1, arches=4, obelisks=False)

    create_obj("Viaduct_Bridges_Masonry", bm_stone, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel)
    create_obj("Viaduct_Bridges_Trim", bm_trim, col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel)
    create_obj("Viaduct_Bridges_Gold", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    create_obj("Viaduct_Bridges_Braziers", bm_flame, col, PAL["torch_flame"], "#ffffff", mat=mat_flame)


# ---------------------------------------------------------------------------
# 5. Archway Commons (Sunlit Foreground Plaza, Curved Colonnade, Steps & Fountain)
# ---------------------------------------------------------------------------
def build_archway_commons(col):
    cx, cy, z0 = 0.0, -63.0, 2.6
    mat_cel = get_cel_mat("Mat_LigneClaire_VC")
    bm_stone, bm_trim, bm_water = bmesh.new(), bmesh.new(), bmesh.new()

    add_cyl(bm_stone, 16.5, 16.2, 1.4, 40, loc=(cx, cy, z0 - 0.7))
    add_cyl(bm_trim,  13.4, 13.2, 0.45, 40, loc=(cx, cy, z0 + 0.65))

    # Sweeping classical arches framing the courtyard
    for side_start, side_end in [(-158, -110), (-70, -22), (24, 68), (112, 156)]:
        for i in range(4):
            ang = math.radians(side_start + (side_end - side_start) * (i + 0.5) / 4.0)
            ax, ay = cx + math.cos(ang) * 14.2, cy + math.sin(ang) * 14.2
            add_pointed_arch(bm_stone, 3.9, 5.8, 0.58, 1.0, segs=10, loc=(ax, ay, z0 + 0.7), rot_z=ang + math.pi * 0.5)
            add_box(bm_trim, 4.3, 1.2, 0.55, loc=(ax, ay, z0 + 6.5), rot=(0, 0, ang + math.pi * 0.5))

    # Symmetrical turquoise reflecting pools + central sunlit fountain + Canon Echo Star Arch!
    for sx in (-6.0, 6.0):
        add_box(bm_trim, 6.8, 5.4, 0.5, loc=(cx + sx, cy - 1.5, z0 + 0.85))
        add_box(bm_water, 6.0, 4.6, 0.14, loc=(cx + sx, cy - 1.5, z0 + 1.28))
    add_cyl(bm_trim,  3.4, 3.2, 0.65, 24, loc=(cx, cy - 1.5, z0 + 0.85))
    add_cyl(bm_water, 2.9, 2.9, 0.15, 24, loc=(cx, cy - 1.5, z0 + 1.42))
    add_cyl(bm_stone, 0.55, 0.35, 2.2, 12, loc=(cx, cy - 1.5, z0 + 1.4))

    # Official Lore: Archway Commons features a smaller floating Star Arch echoing the Dawnbow!
    for i in range(5):
        t = (i + 0.5) / 5.0
        ang = math.pi * (0.82 - t * 0.64)
        ex = cx + math.cos(ang) * 9.2
        ey = cy + 3.2
        ez = z0 + 3.2 + math.sin(ang) * 8.2
        bm_echo = build_sculpted_rock(1.6, 1.2, 2.8, seed=610 + i * 11, taper_top=0.2)
        rot_e = Vector((math.sin(ang) * 9.2, 0.0, math.cos(ang) * 8.2)).normalized().to_track_quat("Z", "Y").to_euler()
        create_obj(
            f"FLOAT_Commons_EchoArch_{i+1}", bm_echo, col,
            PAL["granite_bot"], PAL["granite_top"], mat=mat_cel,
            loc=(ex, ey, ez), rot=rot_e
        )

    create_obj("Archway_Commons_Plaza", bm_stone, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel)
    create_obj("Archway_Commons_Trim", bm_trim, col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel)
    create_obj("Archway_Commons_Pools", bm_water, col, PAL["water_lagoon"], PAL["water_lagoon"], smooth=True)


# ---------------------------------------------------------------------------
# 6. Strixhaven Stadium (Two-Tier Arched Colosseum + 4 Faceted Cyan Crystal Towers)
# ---------------------------------------------------------------------------
def build_stadium(col):
    sx, sy, z0 = 63.0, 4.0, 3.4
    rot_z = math.radians(-16)
    mat_cel = get_cel_mat("Mat_LigneClaire_VC")
    bm_stone, bm_trim = bmesh.new(), bmesh.new()

    rx, ry = 14.5, 10.6
    num_arches = 24
    for tier_z, tier_h, r_scale in [(0.0, 3.8, 1.0), (3.8, 3.6, 0.98)]:
        for i in range(num_arches):
            ang = 2.0 * math.pi * i / num_arches
            a_next = 2.0 * math.pi * (i + 1) / num_arches
            p0 = Vector((math.cos(ang) * rx * r_scale, math.sin(ang) * ry * r_scale, 0))
            p1 = Vector((math.cos(a_next) * rx * r_scale, math.sin(a_next) * ry * r_scale, 0))
            mid = (p0 + p1) * 0.5
            seg_len = (p1 - p0).length
            seg_ang = math.atan2(p1.y - p0.y, p1.x - p0.x)
            w_mid = Matrix.Rotation(rot_z, 3, "Z") @ mid + Vector((sx, sy, z0 + tier_z))
            add_pointed_arch(bm_stone, seg_len * 0.96, tier_h, 0.46, 1.9, segs=8, loc=w_mid, rot_z=seg_ang + rot_z)
            add_box(bm_trim, seg_len * 1.04, 2.15, 0.52, loc=(w_mid.x, w_mid.y, z0 + tier_z + tier_h - 0.1), rot=(0, 0, seg_ang + rot_z))

    add_cyl(bm_trim, 12.2, 13.0, 2.2, 32, loc=(sx, sy, z0 - 0.2))
    bm_p = bmesh.new()
    bmesh.ops.create_circle(bm_p, cap_ends=True, radius=1.0, segments=32)
    bmesh.ops.scale(bm_p, verts=bm_p.verts, vec=(10.0, 6.8, 1.0))
    create_obj("Stadium_Pitch", bm_p, col, PAL["meadow_bot"], PAL["meadow_top"], mat=mat_cel, loc=(sx, sy, z0 + 2.05), rot=(0, 0, rot_z))
    create_obj("Stadium_Colosseum", bm_stone, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel)
    create_obj("Stadium_Trim", bm_trim, col, PAL["stone_trim_b"], PAL["stone_trim_t"], mat=mat_cel)

    # Four bold, sculpted faceted cyan crystal towers (Direction A: cel-shaded cyan crystals with ink outlines!)
    for idx, (lx, ly) in enumerate([(-6.5, 2.7), (-6.5, -2.7), (6.5, 2.7), (6.5, -2.7)]):
        wx = sx + lx * math.cos(rot_z) - ly * math.sin(rot_z)
        wy = sy + lx * math.sin(rot_z) + ly * math.cos(rot_z)
        bm_c = bmesh.new()
        add_cyl(bm_c, 1.35, 0.06, 8.8, 6, loc=(0, 0, 2.4))
        add_cyl(bm_c, 0.06, 1.35, 2.4, 6, loc=(0, 0, 0.0))
        create_obj(f"FLOAT_Stadium_Crystal_{idx+1}", bm_c, col, PAL["crystal_bot"], PAL["crystal_top"], mat=mat_cel, loc=(wx, wy, z0 + 5.8))


# ---------------------------------------------------------------------------
# 7. COZY HUMAN-SCALE BOW'S END TAVERN (REAL 3D TIMBER BEAMS!) & FIREJOLT CAFE
# ---------------------------------------------------------------------------
def build_campus_life(col):
    mat_cel = get_cel_mat("Mat_LigneClaire_VC")
    mat_win = get_emissive_mat("Mat_Window_Warm", PAL["window_warm"], strength=1.45)

    # --- A. FIREJOLT CAFE (Enchanted wizarding café with arched stone pergola & floating lanterns!) ---
    fx, fy = -28.0, -47.5
    fz = max(2.6, terrain_height(fx, fy) - 0.1)
    f_rot = math.radians(-26)
    rot_m = Matrix.Rotation(f_rot, 3, "Z")
    bm_plaster, bm_stone, bm_cafe_r, bm_gold, bm_timber, bm_win = (
        bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    )

    # Raised cobblestone courtyard terrace with low carved stone parapet posts
    add_cyl(bm_stone, 6.8, 6.6, 0.50, 24, loc=(fx, fy, fz - 0.12))
    # Main cozy fantasy café cottage (5.4m x 3.8m x 2.9m) + whimsical crooked turret & arched porch
    add_box(bm_plaster, 5.4, 3.8, 2.9, loc=(fx, fy, fz + 0.35), rot=(0, 0, f_rot))
    add_gable_roof(bm_cafe_r, 6.1, 4.5, 2.5, loc=(fx, fy, fz + 3.20), rot_z=f_rot)
    # Fantasy timber roof rafters & eaves framing
    for z_b in (0.45, 3.15):
        add_box(bm_timber, 5.56, 3.96, 0.18, loc=(fx, fy, fz + z_b), rot=(0, 0, f_rot))
    # Corner wizard-atelier round turret with tall conical terracotta spire & golden flame finial
    p_tur = rot_m @ Vector((-2.5, 1.3, 0))
    add_cyl(bm_stone, 1.55, 1.48, 4.4, 12, loc=(fx + p_tur.x, fy + p_tur.y, fz + 0.35))
    add_cyl(bm_cafe_r, 1.95, 0.06, 3.1, 12, loc=(fx + p_tur.x, fy + p_tur.y, fz + 4.70))
    add_cyl(bm_gold, 0.14, 0.02, 1.0, 6, loc=(fx + p_tur.x, fy + p_tur.y, fz + 7.75))
    # Stone hearth chimney
    p_ch = rot_m @ Vector((1.7, 1.1, 0))
    add_box(bm_stone, 0.78, 0.78, 5.6, loc=(fx + p_ch.x, fy + p_ch.y, fz + 0.35), rot=(0, 0, f_rot))

    # Magical Arched Stone Pergola framing the outdoor terrace (replaces modern umbrellas!)
    for idx_a, ang_deg in enumerate([-135, -95, -55]):
        a_rad = math.radians(ang_deg) + f_rot
        px_a = fx + math.cos(a_rad) * 5.6
        py_a = fy + math.sin(a_rad) * 5.6
        add_pointed_arch(bm_stone, 2.6, 3.3, 0.34, 0.45, segs=8, loc=(px_a, py_a, fz + 0.38), rot_z=a_rad + math.pi * 0.5)
        # Floating enchanted warm amber glass lantern hovering gently inside each pergola arch!
        bm_lan = bmesh.new()
        add_cyl(bm_lan, 0.24, 0.08, 0.32, 6, loc=(0, 0, 0.22))
        add_cyl(bm_lan, 0.08, 0.24, 0.24, 6, loc=(0, 0, 0.0))
        create_obj(
            f"FLOAT_Cafe_Lantern_{idx_a+1}", bm_lan, col,
            PAL["window_warm"], "#fff7d9", mat=mat_win,
            loc=(px_a, py_a, fz + 2.35)
        )

    # Heavy fantasy carved wooden trestle tables + wooden benches + tiny glowing arcane coffee braziers!
    for idx_t, (tx_o, ty_o) in enumerate([(0.6, -3.5), (3.1, -2.0), (-2.1, -3.1)]):
        pt = rot_m @ Vector((tx_o, ty_o, 0))
        tx_w, ty_w = fx + pt.x, fy + pt.y
        # Thick rustic oak tabletop & two carved trestle legs
        add_box(bm_timber, 1.55, 0.85, 0.12, loc=(tx_w, ty_w, fz + 1.02), rot=(0, 0, f_rot))
        for lx in (-0.52, 0.52):
            pl = rot_m @ Vector((lx, 0, 0))
            add_box(bm_timber, 0.16, 0.72, 0.68, loc=(tx_w + pl.x, ty_w + pl.y, fz + 0.35), rot=(0, 0, f_rot))
        # Rustic wooden benches flanking each table
        for by_o in (-0.72, 0.72):
            pb = rot_m @ Vector((0, by_o, 0))
            add_box(bm_timber, 1.35, 0.32, 0.10, loc=(tx_w + pb.x, ty_w + pb.y, fz + 0.68), rot=(0, 0, f_rot))
            add_box(bm_timber, 1.05, 0.22, 0.34, loc=(tx_w + pb.x, ty_w + pb.y, fz + 0.35), rot=(0, 0, f_rot))
        # Glowing magical Firejolt amber coffee-orb / flame warmer resting at center of table
        add_cyl(bm_gold, 0.14, 0.18, 0.14, 6, loc=(tx_w, ty_w, fz + 1.14))
        add_cyl(bm_win,  0.12, 0.03, 0.26, 6, loc=(tx_w, ty_w, fz + 1.28))

    # Glowing arched doorway & warm cottage windows
    for wx_o, ww, wh in [(-1.4, 0.72, 1.15), (0.0, 0.95, 1.75), (1.4, 0.72, 1.15)]:
        pw = rot_m @ Vector((wx_o, -1.94, 0))
        add_box(bm_win, ww, 0.14, wh, loc=(fx + pw.x, fy + pw.y, fz + (0.42 if wx_o == 0.0 else 1.15)), rot=(0, 0, f_rot))

    create_obj("Firejolt_Plaster", bm_plaster, col, PAL["plaster_b"], PAL["plaster_t"], mat=mat_cel)
    create_obj("Firejolt_Patio", bm_stone, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel)
    create_obj("Firejolt_TerracottaRoof", bm_cafe_r, col, PAL["cafe_roof_b"], PAL["cafe_roof_t"], mat=mat_cel)
    create_obj("Firejolt_GoldAccents", bm_gold, col, PAL["gold_bot"], PAL["gold_top"], mat=mat_cel)
    create_obj("Firejolt_Wood", bm_timber, col, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    create_obj("Firejolt_Windows", bm_win, col, PAL["window_warm"], "#fff7d9", mat=mat_win)

    # --- B. BOW'S END TAVERN (Human-scale cliffside tavern with REAL 3D extruded oak beams!) ---
    tx, ty = -54.0, -10.5
    tz = max(3.6, terrain_height(tx, ty) - 0.1)
    t_rot = math.radians(20)
    bm_tb, bm_tp, bm_tt, bm_tr, bm_tw = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()

    # Courtyard terrace & main tavern hall (6.4m x 4.2m x 3.2m)
    add_box(bm_tb, 10.5, 7.6, 0.8, loc=(tx, ty, tz - 0.25), rot=(0, 0, t_rot))
    add_box(bm_tp, 6.4, 4.2, 3.1, loc=(tx, ty, tz + 0.55), rot=(0, 0, t_rot))
    add_gable_roof(bm_tr, 7.0, 4.8, 2.8, loc=(tx, ty, tz + 3.60), rot_z=t_rot)
    # Cross-gable entrance wing
    pw_off = Matrix.Rotation(t_rot, 3, "Z") @ Vector((1.7, -2.0, 0))
    add_box(bm_tp, 2.8, 2.4, 2.9, loc=(tx + pw_off.x, ty + pw_off.y, tz + 0.55), rot=(0, 0, t_rot))
    add_gable_roof(bm_tr, 3.2, 2.8, 2.0, loc=(tx + pw_off.x, ty + pw_off.y, tz + 3.40), rot_z=t_rot + math.pi * 0.5)
    # REAL 3D extruded dark-oak vertical posts & horizontal timber belt courses (zero wallpaper!)
    for dx in (-3.22, -1.05, 1.05, 3.22):
        for dy in (-2.12, 2.12):
            p = Matrix.Rotation(t_rot, 3, "Z") @ Vector((dx, dy, 0))
            add_box(bm_tt, 0.22, 0.22, 3.15, loc=(tx + p.x, ty + p.y, tz + 0.55), rot=(0, 0, t_rot))
    for z_beam in (0.65, 2.05, 3.45):
        add_box(bm_tt, 6.56, 4.36, 0.20, loc=(tx, ty, tz + z_beam), rot=(0, 0, t_rot))
    # Stone chimney & warm glowing windows
    add_box(bm_tb, 0.9, 0.9, 6.4, loc=(tx - 2.1, ty + 1.3, tz + 0.4), rot=(0, 0, t_rot))
    for wx_o in (-2.1, 0.0, 2.1):
        pw = Matrix.Rotation(t_rot, 3, "Z") @ Vector((wx_o, -2.14, 0))
        add_box(bm_tw, 0.72, 0.14, 1.05, loc=(tx + pw.x, ty + pw.y, tz + 1.35), rot=(0, 0, t_rot))

    create_obj("BowsEnd_StoneBase", bm_tb, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel)
    create_obj("BowsEnd_Plaster", bm_tp, col, PAL["plaster_b"], PAL["plaster_t"], mat=mat_cel)
    create_obj("BowsEnd_TimberBeams", bm_tt, col, PAL["timber_b"], PAL["timber_t"], mat=mat_cel)
    create_obj("BowsEnd_Roof", bm_tr, col, PAL["tavern_roof_b"], PAL["tavern_roof_t"], mat=mat_cel)
    create_obj("BowsEnd_Windows", bm_tw, col, PAL["window_warm"], "#fff7d9", mat=mat_win)

    # --- C. CAPTAIN DAPPLEWING'S MANOR (Canon NW leafy secluded manor of Central Campus!) ---
    mx, my = -64.0, 12.0
    mz = max(2.8, terrain_height(mx, my) - 0.1)
    m_rot = math.radians(-18)
    bm_ms, bm_mr, bm_mw = bmesh.new(), bmesh.new(), bmesh.new()
    add_box(bm_ms, 8.0, 4.8, 3.8, loc=(mx, my, mz), rot=(0, 0, m_rot))
    add_gable_roof(bm_mr, 8.6, 5.4, 2.8, loc=(mx, my, mz + 3.75), rot_z=m_rot)
    add_cyl(bm_ms, 1.45, 1.38, 6.2, 10, loc=(mx + 3.8, my - 1.4, mz))
    add_cyl(bm_mr, 1.75, 0.05, 3.4, 10, loc=(mx + 3.8, my - 1.4, mz + 6.15))
    for wx_o in (-2.2, 0.0, 2.2):
        pw = Matrix.Rotation(m_rot, 3, "Z") @ Vector((wx_o, -2.44, 0))
        add_box(bm_mw, 0.72, 0.14, 1.25, loc=(mx + pw.x, my + pw.y, mz + 1.6), rot=(0, 0, m_rot))
    create_obj("DapplewingManor_Walls", bm_ms, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel)
    create_obj("DapplewingManor_Roof", bm_mr, col, PAL["roof_sage_b"], PAL["roof_sage_t"], mat=mat_cel)
    create_obj("DapplewingManor_Windows", bm_mw, col, PAL["window_warm"], "#fff7d9", mat=mat_win)


# ---------------------------------------------------------------------------
# 8. Faceted Ligne Claire Foliage, Torches & Stylized Horizon Clouds
# ---------------------------------------------------------------------------
def build_foliage_and_atmosphere(col):
    mat_cel = get_cel_mat("Mat_LigneClaire_VC")
    mat_flame = get_emissive_mat("Mat_Torch_Flame", PAL["torch_flame"], strength=1.9)

    bm_tree, bm_cyp, bm_trunk = bmesh.new(), bmesh.new(), bmesh.new()
    bm_torch_s, bm_torch_f = bmesh.new(), bmesh.new()

    # 5 Canon Compass Spokes of Torches of Enlightenment pointing toward the 5 Colleges!
    # N: Silverquill (90°), NW: Lorehold (145°), NE: Quandrix (35°), SE: Witherbloom (-40°), SW: Prismari (-140°)
    for ray_ang in [math.radians(90), math.radians(145), math.radians(35), math.radians(-40), math.radians(-140)]:
        for d in [58.0, 74.0, 92.0]:
            tx, ty = math.cos(ray_ang) * d, math.sin(ray_ang) * d
            tz = terrain_height(tx, ty)
            if tz < 0.0:
                continue
            add_cyl(bm_torch_s, 0.48, 0.22, 5.0, 6, loc=(tx, ty, tz - 0.2))
            add_cyl(bm_torch_f, 0.34, 0.04, 1.2, 6, loc=(tx, ty, tz + 4.85))

    # Crisp faceted Direction-A Ligne Claire foliage trees (clean geometric polyhedra with sharp ink edges!)
    for tx, ty in [
        (-19.5, -55.0), (-36.5, -54.0), (-21.0, -41.0), (-39.0, -37.0),
        (19.0, -56.0), (27.0, -48.0), (32.0, -34.0), (14.0, -72.0), (-14.0, -72.0),
        (46.0, -14.0), (54.0, -22.0), (74.0, -12.0), (76.0, 14.0), (50.0, 18.0),
        (-46.0, -19.0), (-58.0, -20.0), (-64.0, -3.0), (-56.0, 6.0), (-44.0, 10.0),
    ]:
        tz = terrain_height(tx, ty)
        if tz < 0.2:
            continue
        sc = random.uniform(0.95, 1.38)
        add_cyl(bm_trunk, 0.26 * sc, 0.16 * sc, 2.4 * sc, 5, loc=(tx, ty, tz - 0.2))
        # Iconic Direction A crisp faceted low-poly tree canopy (icosphere subdiv=1!)
        res = bmesh.ops.create_icosphere(bm_tree, subdivisions=1, radius=2.15 * sc)
        bmesh.ops.scale(bm_tree, verts=res["verts"], vec=(1.05, 1.0, 0.92))
        bmesh.ops.translate(bm_tree, verts=res["verts"], vec=(tx, ty, tz + 3.4 * sc))

    # Slender Mediterranean cypresses
    for cx, cy in [
        (-16.0, -64.0), (16.5, -64.0), (-34.5, -49.0), (-23.0, -51.0),
        (42.0, -8.0), (68.0, -16.0), (-49.0, -6.0), (-61.0, -12.0),
        (-17.5, -9.0), (17.5, -9.0),
    ]:
        cz = terrain_height(cx, cy)
        if cz < 0.2:
            continue
        h = random.uniform(4.8, 7.2)
        add_cyl(bm_trunk, 0.14, 0.10, 1.0, 5, loc=(cx, cy, cz - 0.2))
        add_cyl(bm_cyp, 0.62, 0.05, h, 6, loc=(cx, cy, cz + 0.8))

    create_obj("Foliage_Trees", bm_tree, col, PAL["tree_bot"], PAL["tree_top"], mat=mat_cel)
    create_obj("Foliage_Cypress", bm_cyp, col, PAL["cypress_bot"], PAL["cypress_top"], mat=mat_cel)
    create_obj("Foliage_Trunks", bm_trunk, col, PAL["trunk_bot"], PAL["trunk_top"], mat=mat_cel)
    create_obj("Torches_Stone", bm_torch_s, col, PAL["stone_bot"], PAL["stone_top"], mat=mat_cel)
    create_obj("Torches_Flames", bm_torch_f, col, PAL["torch_flame"], "#ffffff", mat=mat_flame)


# ---------------------------------------------------------------------------
# 9. Named POI & Camera Anchors (Matches Direction A framing!)
# ---------------------------------------------------------------------------
def build_markers(col):
    stops = {
        "Overview":       {"poi": (0.0, -6.0, 18.0),    "cam": (-36.0, -126.0, 56.0)},
        "GrandBridge":    {"poi": (0.0, -24.0, 12.0),   "cam": (0.0, -70.0, 17.5)},
        "Biblioplex":     {"poi": (0.0, 0.0, 25.0),     "cam": (-44.0, -64.0, 40.0)},
        "ArchwayCommons": {"poi": (0.0, -63.0, 5.5),    "cam": (-22.0, -88.0, 20.0)},
        "FirejoltCafe":   {"poi": (-28.0, -47.5, 5.0),  "cam": (-14.0, -67.0, 13.5)},
        "BowsEndTavern":  {"poi": (-54.0, -10.5, 6.5),  "cam": (-32.0, -32.0, 17.5)},
        "Stadium":        {"poi": (63.0, 4.0, 10.0),    "cam": (30.0, -32.0, 26.0)},
    }
    for key, d in stops.items():
        make_empty(f"POI_{key}", col, d["poi"])
        make_empty(f"CAM_{key}", col, d["cam"])


# ---------------------------------------------------------------------------
# Main Build & Draco GLB Export
# ---------------------------------------------------------------------------
def main():
    reset_scene()

    c_terrain = make_collection("01_Chasm_Lagoon_Waterfalls")
    c_biblio  = make_collection("02_Biblioplex_Dawnbow")
    c_bridges = make_collection("03_Viaduct_Bridges")
    c_commons = make_collection("04_Archway_Commons")
    c_stadium = make_collection("05_Strixhaven_Stadium")
    c_life    = make_collection("06_Firejolt_And_Tavern")
    c_foliage = make_collection("07_Foliage_And_Torches")
    c_markers = make_collection("08_Markers_Cameras")

    build_chasm_and_water(c_terrain)
    build_biblioplex_and_dawnbow(c_biblio)
    build_bridges(c_bridges)
    build_archway_commons(c_commons)
    build_stadium(c_stadium)
    build_campus_life(c_life)
    build_foliage_and_atmosphere(c_foliage)
    build_markers(c_markers)

    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[Strixhaven] Saved Direction A Ligne Claire Blender scene -> {BLEND_OUT}")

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
        bpy.ops.export_scene.gltf(**export_kwargs, export_draco_mesh_compression_enable=True)
    except TypeError:
        bpy.ops.export_scene.gltf(**export_kwargs)

    print(f"[Strixhaven] Exported Direction A Ligne Claire GLB -> {GLB_OUT}")


if __name__ == "__main__":
    main()
