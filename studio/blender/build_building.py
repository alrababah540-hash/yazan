"""Building geometry from a buildings/<ID>.json spec (library; driven by build_site.py).

Rules (docs/studio/ARCHITECTURE.md):
  * Geometry comes only from spec values; nothing is invented. A section that is absent is not built.
  * If the facade rhythm is unknown (no `facade` section) the volume is emitted as a plain MASS,
    not as made-up windows. Height may be given as floors x floor_height, or as a single `height`.
  * Every generated object gets custom properties  provenance_status  (weakest status of the facts it
    used, placement facts included)  and  provenance_facts. They are exported as glTF node extras and
    arrive in three.js as object.userData.
  * Blender is Z-up metres; the glTF exporter converts to Y-up (three.js: +X east, +Y up, -Z north).
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

RANK = {"confirmed": 4, "measured": 3, "estimated": 2, "conceptual": 1, "placeholder": 0}   # keep in step with studio/core/facts.py


class Spec:
    """Reads facts from the spec and remembers which were used (for provenance stamping)."""

    def __init__(self, data):
        self.d = data
        self.used = []

    def get(self, path, default=None):
        node = self.d
        for k in path.split("."):
            if isinstance(node, list) and k.isdigit() and int(k) < len(node):   # masses.0.footprint
                node = node[int(k)]
                continue
            if not isinstance(node, dict) or k not in node:
                return default
            node = node[k]
        if not isinstance(node, dict) or "value" not in node:
            raise ValueError(f"{path} is not a Fact {{value,status,source}}")
        if node.get("status") not in RANK:
            raise ValueError(f"{path}: bad status {node.get('status')!r}")
        self.used.append((path, node["status"], node.get("source")))
        return node["value"]

    def has(self, path):
        node = self.d
        for k in path.split("."):
            if isinstance(node, list) and k.isdigit() and int(k) < len(node):
                node = node[int(k)]
                continue
            if not isinstance(node, dict) or k not in node:
                return False
            node = node[k]
        return True

    def take(self):
        u, self.used = self.used, []
        return u


# ---------------------------------------------------------------- geometry helpers
def offset_polygon(pts, d):
    """Miter offset of a CCW simple polygon by d metres (positive = outward)."""
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2 = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        e0, e1 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n0, n1 = Vector((e0.y, -e0.x)), Vector((e1.y, -e1.x))
        m = (n0 + n1)
        m = m.normalized() / max(0.2, m.normalized().dot(n1)) if m.length > 1e-6 else n1
        out.append(tuple(p1 + m * d))
    return out


def poly_area(pts):
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))


def add_prism(bm, pts, z0, z1, bottom=True, top_cap=True):
    """Closed (or capless) vertical prism; winding fixed to CCW so normals face outward."""
    if poly_area(pts) < 0:
        pts = list(reversed(pts))
    bot = [bm.verts.new((x, y, z0)) for x, y in pts]
    top = [bm.verts.new((x, y, z1)) for x, y in pts]
    if bottom:
        bm.faces.new(list(reversed(bot)))
    if top_cap:
        bm.faces.new(top)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))


def add_ring(bm, outer, inner, z0, z1):
    """Closed wall ring (parapet) between two CCW polygons with matching vertex counts."""
    n = len(outer)
    ob = [bm.verts.new((x, y, z0)) for x, y in outer]
    ot = [bm.verts.new((x, y, z1)) for x, y in outer]
    ib = [bm.verts.new((x, y, z0)) for x, y in inner]
    it = [bm.verts.new((x, y, z1)) for x, y in inner]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ob[i], ob[j], ot[j], ot[i]))      # outer face, outward
        bm.faces.new((ib[j], ib[i], it[i], it[j]))      # inner face, inward
        bm.faces.new((ot[i], ot[j], it[j], it[i]))      # top
        # no bottom face: it would sit back-to-back on the roof slab


def add_box(bm, origin, u, v, lu, lv, z0, z1, caps=True):
    """Oriented box: origin on ground plane, u = along-edge unit, v = outward unit, from z0 to z1."""
    o = Vector((origin[0], origin[1], 0))
    U, V = Vector((u.x, u.y, 0)) * lu, Vector((v.x, v.y, 0)) * lv
    base = [o, o + U, o + U + V, o + V]
    add_prism(bm, [(p.x, p.y) for p in base], z0, z1, bottom=caps, top_cap=caps)


def add_quad(bm, a, b, z0, z1):
    """Vertical single-sided quad from 2D point a to b (normal = outward for CCW edges)."""
    vs = [bm.verts.new((a[0], a[1], z0)), bm.verts.new((b[0], b[1], z0)), bm.verts.new((b[0], b[1], z1)), bm.verts.new((a[0], a[1], z1))]
    bm.faces.new(vs)


def edges(pts):
    for i in range(len(pts)):
        a, b = Vector(pts[i]), Vector(pts[(i + 1) % len(pts)])
        d = b - a
        yield i, a, b, d.length, d.normalized(), Vector((d.normalized().y, -d.normalized().x))


# ---------------------------------------------------------------- materials (neutral defaults, not claims about real finishes)
def material(name, color, metallic=0.0, roughness=0.6, alpha=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = roughness
    b.inputs["Alpha"].default_value = alpha
    if alpha < 1:
        m.surface_render_method = "BLENDED"
    m["finish_status"] = "placeholder"   # finishes are never taken from the spec yet
    return m


MATS = {}


def mats():
    if not MATS:
        MATS.update(
            structure=material("M_Structure", (0.78, 0.76, 0.72), roughness=0.75),
            glass=material("M_Glass", (0.10, 0.14, 0.18), metallic=0.85, roughness=0.06),
            spandrel=material("M_Spandrel", (0.22, 0.24, 0.26), metallic=0.3, roughness=0.4),
            mullion=material("M_Mullion", (0.55, 0.56, 0.58), metallic=0.9, roughness=0.35),
            balustrade=material("M_BalustradeGlass", (0.6, 0.72, 0.78), metallic=0.1, roughness=0.05, alpha=0.35),
            roof=material("M_Roof", (0.45, 0.45, 0.44), roughness=0.9),
            massing=material("M_Massing", (0.86, 0.85, 0.82), roughness=0.85),
        )
    return MATS


# ---------------------------------------------------------------- object assembly
class Builder:
    def __init__(self, spec, root, extra_used=()):
        self.s, self.root, self.objs, self.extra = spec, root, [], list(extra_used)

    def emit(self, name, bm, mat, used):
        # winding is constructed outward-facing; no recalc (it can flip single-sided glass quads)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        if not me.polygons:
            bpy.data.meshes.remove(me)
            return None
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = self.root
        used = list(used) + self.extra          # placement facts (position/rotation/ground level) count too
        worst = min((u[1] for u in used), key=RANK.get) if used else "placeholder"
        ob["provenance_status"] = worst
        ob["provenance_facts"] = ";".join(f"{p}={st}" + (f"@{src}" if src else "") for p, st, src in sorted(set(used)))
        ob["component"] = name.split("_")[-1]
        ob["building_id"] = self.s.d["id"]
        self.objs.append(ob)
        return ob

    def volume(self, prefix, base_z):
        """Podium or tower: slabs, curtain wall (glass, spandrel, mullions). Returns top z."""
        s = self.s
        fp = s.get(f"{prefix}.footprint")
        if poly_area(fp) < 0:
            fp = list(reversed(fp))
        P = prefix.upper()
        bid = s.d["id"]
        if s.has(f"{prefix}.floors") and s.has(f"{prefix}.floor_height"):
            n = int(s.get(f"{prefix}.floors"))
            fh = float(s.get(f"{prefix}.floor_height"))
        else:
            n, fh = 1, float(s.get(f"{prefix}.height"))
        geo_used = s.take()
        if not s.has(f"{prefix}.facade") or n == 1 and s.has(f"{prefix}.height"):
            bm = bmesh.new()                       # massing only: facade rhythm unknown -> no invented windows
            add_prism(bm, fp, base_z, base_z + n * fh, bottom=False)
            self.emit(f"SM_{bid}_{P}_Mass", bm, mats()["massing"], geo_used)
            return fp, base_z + n * fh, fh
        st = float(s.get("tower.slab_thickness")) if s.has("tower.slab_thickness") else 0.3
        proj = float(s.get("tower.slab_projection")) if s.has("tower.slab_projection") else 0.0
        slab_used = s.take()
        bay = float(s.get(f"{prefix}.facade.bay_width"))
        spand = float(s.get(f"{prefix}.facade.spandrel_height"))
        mw, md = s.get(f"{prefix}.facade.mullion")
        rec = float(s.get(f"{prefix}.facade.glass_recess"))
        fac_used = s.take()

        slab_fp = offset_polygon(fp, proj)
        glass_fp = offset_polygon(fp, -rec)
        bm_slab, bm_glass, bm_sp, bm_mul = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
        for f in range(1, n + 1):   # floor 0 stands on the site / on the podium roof slab: no slab of its own
            z = base_z + f * fh
            add_prism(bm_slab, slab_fp, z - st, z)
        # opaque core behind the glass (never see-through); capless: its ends are hidden by slabs
        add_prism(bm_slab, offset_polygon(fp, -rec - 0.05), base_z, base_z + n * fh - st, bottom=False, top_cap=False)
        for f in range(n):
            z0, z1 = base_z + f * fh, base_z + (f + 1) * fh - st
            for i, a, b, L, u, v in edges(glass_fp):
                if spand > 0:
                    add_quad(bm_sp, a, b, z0, min(z1, z0 + spand))
                add_quad(bm_glass, a, b, z0 + (spand if spand > 0 else 0), z1)
            for i, a, b, L, u, v in edges(fp):
                k = max(1, round(L / bay))
                for j in range(k):   # j == k is the next edge's j == 0: one mullion per corner
                    c = a + u * (L * j / k)
                    add_box(bm_mul, c - u * (mw / 2) - v * md, u, v, mw, md, z0, z1, caps=False)
        top = base_z + n * fh
        self.emit(f"SM_{bid}_{P}_Slabs", bm_slab, mats()["structure"], geo_used + slab_used)
        self.emit(f"SM_{bid}_{P}_Glazing", bm_glass, mats()["glass"], geo_used + fac_used)
        self.emit(f"SM_{bid}_{P}_Spandrels", bm_sp, mats()["spandrel"], geo_used + fac_used)
        self.emit(f"SM_{bid}_{P}_Mullions", bm_mul, mats()["mullion"], geo_used + fac_used)
        return fp, top, fh

    def balconies(self, fp, base_z, fh):
        s = self.s
        if not s.has("tower.balconies"):
            return
        idx = s.get("tower.balconies.edges")
        f0, f1 = s.get("tower.balconies.floors")
        depth = float(s.get("tower.balconies.depth"))
        wr = float(s.get("tower.balconies.width_ratio"))
        bh = float(s.get("tower.balconies.balustrade_height"))
        used = s.take()
        bid = s.d["id"]
        proj = float(s.get("tower.slab_projection")) if s.has("tower.slab_projection") else 0.0
        used += s.take()
        bm_s, bm_b = bmesh.new(), bmesh.new()
        es = list(edges(fp))
        for f in range(f0, f1 + 1):
            z = base_z + f * fh
            for i in idx:
                _, a, b, L, u, v = es[i]
                w = L * wr
                o = a + u * ((L - w) / 2) + v * proj      # starts where the floor slab edge ends: no overlap
                add_box(bm_s, o, u, v, w, depth - proj, z - 0.25, z)
                o = o - v * proj
                far = o + v * depth
                add_quad(bm_b, far, far + u * w, z, z + bh)
                add_quad(bm_b, o, o + v * depth, z, z + bh)
                add_quad(bm_b, o + u * w + v * depth, o + u * w, z, z + bh)
        self.emit(f"SM_{bid}_TOWER_BalconySlabs", bm_s, mats()["structure"], used)
        self.emit(f"SM_{bid}_TOWER_Balustrades", bm_b, mats()["balustrade"], used)

    def roof(self, fp, top_z):
        s = self.s
        if not s.has("tower.roof"):
            return
        ph = float(s.get("tower.roof.parapet_height"))
        used = s.take()
        bid = s.d["id"]
        bm = bmesh.new()
        add_ring(bm, fp, offset_polygon(fp, -0.3), top_z, top_z + ph)
        self.emit(f"SM_{bid}_TOWER_Parapet", bm, mats()["structure"], used)
        if s.has("tower.roof.plant_screen"):
            w, d, h = s.get("tower.roof.plant_screen")
            used = s.take()
            cx = sum(p[0] for p in fp) / len(fp)
            cy = sum(p[1] for p in fp) / len(fp)
            bm = bmesh.new()
            add_prism(bm, [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2), (cx + w / 2, cy + d / 2), (cx - w / 2, cy + d / 2)], top_z, top_z + h, bottom=False)
            self.emit(f"SM_{bid}_TOWER_PlantScreen", bm, mats()["roof"], used)


def uv_all(objs):
    for ob in objs:
        bpy.context.view_layer.objects.active = ob
        with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob], selected_editable_objects=[ob]):
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.uv.cube_project(cube_size=4.0)   # UV0: 4 m per UV unit, world-scale tiling facade textures (overlap is intended)
            ob.data.uv_layers.new(name="UV_Lightmap")
            ob.data.uv_layers.active_index = 1
            bpy.ops.uv.lightmap_pack(PREF_MARGIN_DIV=0.2)   # UV1: unique, non-overlapping -> three.js aoMap/lightMap bakes
            ob.data.uv_layers.active_index = 0
            bpy.ops.object.mode_set(mode="OBJECT")


def add_lofted(bm, fp, z0, h, twist_deg=0.0, top_scale=1.0, bottom=False):
    """Plain mass: footprint lofted from z0 to z0+h, rotated by twist_deg and scaled by top_scale about the
    footprint centroid (linearly with height; one ring per 2 degrees of twist, so twisted towers read smoothly). No bottom face."""
    if poly_area(fp) < 0:
        fp = list(reversed(fp))
    cx = sum(p[0] for p in fp) / len(fp)
    cy = sum(p[1] for p in fp) / len(fp)
    n = max(1, int(abs(twist_deg) / 2) + 1) if (twist_deg or top_scale != 1.0) else 1
    rings = []
    for i in range(n + 1):
        f = i / n
        a, sc = math.radians(twist_deg * f), 1 + (top_scale - 1) * f
        c, s_ = math.cos(a), math.sin(a)
        ring = []
        for x, y in fp:
            dx, dy = (x - cx) * sc, (y - cy) * sc
            ring.append(bm.verts.new((cx + dx * c - dy * s_, cy + dx * s_ + dy * c, z0 + h * f)))
        rings.append(ring)
    m = len(fp)
    for lo, hi in zip(rings, rings[1:]):
        for i in range(m):
            j = (i + 1) % m
            bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bm.faces.new(rings[-1])
    if bottom:                     # underside of a mass that does not stand on the ground (overhangs stay closed)
        bm.faces.new(list(reversed(rings[0])))


def build_masses(s, B):
    """`masses` spec: plain volumes only (no facade, windows or balconies are implied)."""
    bid = s.d["id"]
    top = 0.0
    for k, m in enumerate(s.d["masses"]):
        pre = f"masses.{k}"
        mid = m.get("id") or f"M{k + 1}"
        fp = s.get(f"{pre}.footprint")
        h = float(s.get(f"{pre}.height"))
        z0 = float(s.get(f"{pre}.base")) if s.has(f"{pre}.base") else 0.0
        tw = float(s.get(f"{pre}.twist_deg")) if s.has(f"{pre}.twist_deg") else 0.0
        ts = float(s.get(f"{pre}.top_scale")) if s.has(f"{pre}.top_scale") else 1.0
        bm = bmesh.new()
        add_lofted(bm, fp, z0, h, tw, ts, bottom=z0 > 0)
        ob = B.emit(f"SM_{bid}_{mid}_Mass", bm, mats()["massing"], s.take())
        if ob is not None:
            ob["mass_role"] = m.get("role", "")
            if tw:
                ob["twist_deg"] = tw
        top = max(top, z0 + h)
    return top


def build(data, parent, placement_used=()):
    """Build one building under `parent` (an Empty already placed on the site). Returns stats."""
    s = Spec(data)
    B = Builder(s, parent, placement_used)
    if "masses" in data:
        top = build_masses(s, B)
        uv_all(B.objs)
        for ob in B.objs:
            ob.data.shade_flat()
        tris = 0
        for ob in B.objs:
            ob.data.calc_loop_triangles()
            tris += len(ob.data.loop_triangles)
        return {"objects": [ob.name for ob in B.objs], "tris": tris, "top_m": round(top, 2),
                "status_by_object": {ob.name: ob["provenance_status"] for ob in B.objs}}
    z = 0.0
    if s.has("podium"):
        _, z, _ = B.volume("podium", 0.0)
    fp, top, fh = B.volume("tower", z)
    if s.has("tower.facade"):
        B.balconies(fp, z, fh)
    B.roof(fp, top)
    uv_all(B.objs)
    for ob in B.objs:   # flat shading is correct for architecture
        ob.data.shade_flat()
    tris = 0
    for ob in B.objs:
        ob.data.calc_loop_triangles()
        tris += len(ob.data.loop_triangles)
    return {"objects": [ob.name for ob in B.objs], "tris": tris, "top_m": round(top, 2),
            "status_by_object": {ob.name: ob["provenance_status"] for ob in B.objs}}
