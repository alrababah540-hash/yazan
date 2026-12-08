"""Build a project's site (ground, roads, pools, water, landscape, trees) and all its buildings.

    blender -b --factory-startup --python-exit-code 1 -P studio/blender/build_site.py -- <project_dir>

Reads  site.json + buildings/<ID>.json        Writes  models/site.blend, models/site.raw.glb, models/build_stats.json
Every element carries provenance_status/provenance_facts (glTF extras -> three.js userData).
Layer heights (m) keep coplanar surfaces apart:  water -0.60 | pool water -0.15 | ground 0 | hardscape 0.015 |
lawn 0.02 | planting 0.03 | roads 0.05 (+0.003 per road) | pool coping 0..0.15. Landscape and roads are thin
slabs standing on the ground (closed sides), so QA sees them attached, not floating.  Placement of buildings comes ONLY from site.json.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_building as BB  # noqa: E402

LAYER_Z = {"water": -0.60, "pool_water": -0.15, "hardscape": 0.015, "lawn": 0.02, "planting": 0.03, "road": 0.05}


class Facts:
    """Collect (path, status, source) for every fact read, like build_building.Spec but for list items."""

    def __init__(self):
        self.used = []

    def v(self, fact, path):
        if not (isinstance(fact, dict) and "value" in fact and fact.get("status") in BB.RANK):
            raise ValueError(f"{path} must be a fact {{value, status, source}} with a valid status")
        self.used.append((path, fact["status"], fact.get("source")))
        return fact["value"]

    def take(self):
        u, self.used = self.used, []
        return u


def stamp(ob, used, kind):
    worst = min((u[1] for u in used), key=BB.RANK.get) if used else "placeholder"
    ob["provenance_status"] = worst
    ob["provenance_facts"] = ";".join(f"{p}={st}" + (f"@{src}" if src else "") for p, st, src in sorted(set(used)))
    ob["component"] = kind
    return ob


def mesh_obj(name, bm, mat, parent):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    return ob


def flat_poly(bm, pts, z):
    if BB.poly_area(pts) < 0:
        pts = list(reversed(pts))
    bm.faces.new([bm.verts.new((x, y, z)) for x, y in pts])


def ribbon(bm, line, width, z, base=0.0):
    """Road along a polyline (mitered joins) as a thin slab from `base` to z: touches the ground, no floating sheet."""
    pts = [Vector(p) for p in line]
    left, right = [], []
    for i, p in enumerate(pts):
        d0 = (p - pts[i - 1]).normalized() if i > 0 else (pts[1] - p).normalized()
        d1 = (pts[i + 1] - p).normalized() if i < len(pts) - 1 else d0
        t = (d0 + d1).normalized() if (d0 + d1).length > 1e-6 else d0
        n = Vector((-t.y, t.x))
        miter = (width / 2) / max(0.25, n.dot(Vector((-d0.y, d0.x))))
        left.append(p + n * miter)
        right.append(p - n * miter)
    outline = [(v.x, v.y) for v in right] + [(v.x, v.y) for v in reversed(left)]
    BB.add_prism(bm, outline, base, z, bottom=False)


def site_materials():
    m = BB.material
    return {
        "ground": m("M_Ground", (0.62, 0.58, 0.50), roughness=0.95),
        "road": m("M_Road", (0.16, 0.16, 0.17), roughness=0.9),
        "lawn": m("M_Lawn", (0.30, 0.45, 0.20), roughness=0.95),
        "planting": m("M_Planting", (0.20, 0.34, 0.16), roughness=0.95),
        "hardscape": m("M_Hardscape", (0.74, 0.70, 0.62), roughness=0.8),
        "water": m("M_Water", (0.05, 0.22, 0.30), metallic=0.0, roughness=0.05),
        "pool_water": m("M_PoolWater", (0.10, 0.55, 0.65), roughness=0.05),
        "pool_tile": m("M_PoolTile", (0.75, 0.86, 0.88), roughness=0.4),
        "trunk": m("M_TreeTrunk", (0.30, 0.22, 0.15), roughness=0.9),
        "crown": m("M_TreeCrown", (0.22, 0.38, 0.18), roughness=0.9),
    }


def run(project_dir, input_dir=None):
    """input_dir: where site.json + buildings/ are read from (default project_dir; the build stage passes a
    metre-scaled copy for calibrated model-unit projects). Outputs always go to project_dir/models."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    input_dir = input_dir or project_dir
    site = json.load(open(os.path.join(input_dir, "site.json")))
    cfg = json.load(open(os.path.join(project_dir, "project.json")))
    BB.MATS.clear()
    M = site_materials()
    F = Facts()
    stats = {"elements": {}, "buildings": {}}
    root = bpy.data.objects.new(f"SITE_{cfg['slug']}", None)
    bpy.context.scene.collection.objects.link(root)
    root["project"] = cfg["slug"]
    root["generator"] = "Real Estate 3D Studio build_site.py"
    root["units"] = site.get("units", "m")          # "model_units" = uncalibrated relative units (u), not metres
    root["units_note"] = site.get("units_note", "")

    def group(name):
        g = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(g)
        g.parent = root
        return g

    # ---- ground (with pools cut in)
    if site.get("boundary"):
        g = group("Ground")
        bnd = F.v(site["boundary"], "boundary")
        bm = bmesh.new()
        BB.add_prism(bm, bnd, -0.3, 0.0, bottom=False)
        ground = stamp(mesh_obj("SM_Ground", bm, M["ground"], g), F.take(), "Ground")
        cutters = []
        for i, pool in enumerate(site.get("pools", [])):
            pid = pool.get("id", f"P{i + 1}")
            outline = F.v(pool["outline"], f"pools[{pid}].outline")
            depth = float(F.v(pool["depth"], f"pools[{pid}].depth")) if "depth" in pool else 1.4
            used = F.take()
            bm = bmesh.new()
            BB.add_prism(bm, outline, -depth, 0.5)
            c = mesh_obj(f"CUT_{pid}", bm, M["pool_tile"], g)
            c.hide_render = c.hide_viewport = True
            cutters.append(c)
            pg = group(f"Pool_{pid}")
            bm = bmesh.new()
            flat_poly(bm, outline, LAYER_Z["pool_water"])
            stamp(mesh_obj(f"SM_{pid}_Water", bm, M["pool_water"], pg), used, "PoolWater")
            bm = bmesh.new()
            ring_in = outline if BB.poly_area(outline) > 0 else list(reversed(outline))
            BB.add_ring(bm, BB.offset_polygon(ring_in, 0.4), ring_in, 0.0, 0.15)
            stamp(mesh_obj(f"SM_{pid}_Coping", bm, M["hardscape"], pg), used, "PoolCoping")
            stats["elements"][f"pool {pid}"] = used[0][1]
        for c in cutters:
            b = ground.modifiers.new(f"B_{c.name}", "BOOLEAN")
            b.operation, b.object, b.solver = "DIFFERENCE", c, "EXACT"
            b.material_mode = "TRANSFER"
        if cutters:
            with bpy.context.temp_override(object=ground, active_object=ground, selected_objects=[ground], selected_editable_objects=[ground]):
                for m in [m.name for m in ground.modifiers]:
                    bpy.ops.object.modifier_apply(modifier=m)
            for c in cutters:
                bpy.data.objects.remove(c)
        stats["elements"]["ground"] = ground["provenance_status"]

    # ---- flat layers
    for key, kind_default in (("water", "water"), ("landscape", None)):
        if not site.get(key):
            continue
        g = group(key.capitalize())
        for i, el in enumerate(site[key]):
            eid = el.get("id", f"{key[0].upper()}{i + 1}")
            kind = el.get("kind", kind_default)
            if kind not in LAYER_Z:
                raise ValueError(f"{key}[{eid}].kind must be one of lawn|planting|hardscape")
            outline = F.v(el["outline"], f"{key}[{eid}].outline")
            bm = bmesh.new()
            if kind == "water":
                flat_poly(bm, outline, LAYER_Z[kind])        # open water surface beyond the site edge
            else:
                BB.add_prism(bm, outline, 0.0, LAYER_Z[kind], bottom=False)   # thin slab standing on the ground
            stamp(mesh_obj(f"SM_{eid}_{kind}", bm, M[kind], g), F.take(), kind.capitalize())
    if site.get("roads"):
        g = group("Roads")
        for i, r in enumerate(site["roads"]):
            rid = r.get("id", f"R{i + 1}")
            line = F.v(r["centerline"], f"roads[{rid}].centerline")
            w = float(F.v(r["width"], f"roads[{rid}].width"))
            bm = bmesh.new()
            ribbon(bm, line, w, LAYER_Z["road"] + 0.003 * i)      # distinct tops: junctions never z-fight
            stamp(mesh_obj(f"SM_{rid}_Road", bm, M["road"], g), F.take(), "Road")

    # ---- trees: one symbolic mesh, linked duplicates under one Empty -> EXT_mesh_gpu_instancing in glTF
    if site.get("trees"):
        g = group("Trees")
        bm = bmesh.new()
        from mathutils import Matrix
        # unit tree, 1.0 tall: trunk 0..0.6, crown sphere centred at 0.68 radius 0.32 (top = 1.0)
        bmesh.ops.create_cone(bm, cap_ends=False, segments=6, radius1=0.05, radius2=0.04, depth=0.6, matrix=Matrix.Translation((0, 0, 0.3)))
        crown = bmesh.new()
        bmesh.ops.create_icosphere(crown, subdivisions=1, radius=0.32, matrix=Matrix.Translation((0, 0, 0.68)))
        me = bpy.data.meshes.new("SM_Tree")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(M["trunk"])
        me.materials.append(M["crown"])
        tmp = bpy.data.meshes.new("tmp")
        crown.to_mesh(tmp)
        crown.free()
        bm = bmesh.new()
        bm.from_mesh(me)
        nfaces = len(bm.faces)
        bm.from_mesh(tmp)
        for f in list(bm.faces)[nfaces:]:
            f.material_index = 1
        bm.to_mesh(me)
        bm.free()
        bpy.data.meshes.remove(tmp)
        n = 0
        all_used = []
        for i, grp in enumerate(site["trees"]):
            tid = grp.get("id", f"T{i + 1}")
            pts = F.v(grp["points"], f"trees[{tid}].points")
            h = float(F.v(grp["height"], f"trees[{tid}].height"))
            used = F.take()
            all_used += used
            for x, y in pts:
                t = bpy.data.objects.new(f"TREE_{tid}_{n:04d}", me)
                bpy.context.scene.collection.objects.link(t)
                t.parent = g
                t.location = (x, y, 0.0)
                t.scale = (h, h, h)          # symbolic tree of the given height, not a species model
                stamp(t, used, "Tree")
                t["symbolic"] = True
                n += 1
        # instanced export folds the per-tree objects into the Empty's node: stamp the Empty so the glTF keeps provenance
        stamp(g, all_used, "Tree")
        g["symbolic"] = True
        stats["elements"]["trees"] = n

    # ---- buildings
    for i, b in enumerate(site.get("buildings", [])):
        bid = b["id"]
        spec = json.load(open(os.path.join(input_dir, b["spec"])))
        if spec.get("id") != bid:
            raise ValueError(f"site.json building {bid} points to spec with id {spec.get('id')}")
        x, y = F.v(b["position"], f"buildings[{bid}].position")
        rot = F.v(b["rotation_deg"], f"buildings[{bid}].rotation_deg") if "rotation_deg" in b else 0
        gl = F.v(b["ground_level"], f"buildings[{bid}].ground_level") if "ground_level" in b else 0
        placement = F.take()
        broot = bpy.data.objects.new(f"B_{bid}", None)
        bpy.context.scene.collection.objects.link(broot)
        broot.parent = root
        broot.location = (x, y, gl)
        broot.rotation_euler.z = math.radians(rot)
        broot["building_id"] = bid
        broot["name"] = spec.get("name", bid)
        broot["spec_file"] = b["spec"]
        broot["placement_status"] = min((u[1] for u in placement), key=BB.RANK.get)
        for k in ("group", "name_status"):                       # building-level info for the viewer's info panel
            if b.get(k):
                broot[k] = b[k]
        if b.get("name"):
            broot["name"] = b["name"]
        if spec.get("completeness"):
            broot["completeness"] = spec["completeness"]
        broot["revision"] = int(b.get("revision", 0))            # lets the viewer tell when the GLB is older than site.json
        stats["buildings"][bid] = BB.build(spec, broot, placement)

    BB.uv_all([o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("SM_") and not o.data.uv_layers])
    bpy.context.view_layer.update()
    tris = 0
    for ob in bpy.data.objects:
        if ob.type == "MESH" and not ob.name.startswith("TREE_"):
            ob.data.calc_loop_triangles()
            tris += len(ob.data.loop_triangles)
    models = os.path.join(project_dir, "models")
    os.makedirs(models, exist_ok=True)
    blend = os.path.join(models, "site.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    glb = os.path.join(models, "site.raw.glb")
    r = bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", export_yup=True, export_extras=True, export_apply=True,
                                  export_gpu_instances=True, export_cameras=False, export_lights=False, export_texcoords=True,
                                  export_normals=True, export_materials="EXPORT")
    stats.update({"ok": list(r) == ["FINISHED"], "tris_excl_trees": tris, "objects": len([o for o in bpy.data.objects if o.type == "MESH"]),
                  "blend": "models/site.blend", "glb": "models/site.raw.glb", "glb_bytes": os.path.getsize(glb)})
    json.dump(stats, open(os.path.join(models, "build_stats.json"), "w"), indent=1)
    return stats


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    print("@@JSON@@" + json.dumps(run(os.path.abspath(a[0]), os.path.abspath(a[1]) if len(a) > 1 else None)))
