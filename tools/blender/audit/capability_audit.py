"""Capability audit: which Blender operations actually work through the bpy wheel in this environment.

Run:  blender -b --factory-startup --python-exit-code 1 -P tools/blender/audit/capability_audit.py -- OUT_DIR
Writes OUT_DIR/capability_audit.json. Every entry is a real call with its result; nothing is assumed.
Focus: operations the real-estate reconstruction pipeline needs.
"""
import json
import os
import shutil
import subprocess
import sys
import time
import traceback

import bmesh
import bpy

OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "audit_out")
os.makedirs(OUT, exist_ok=True)
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
R = []


def check(area, name):
    def deco(fn):
        t0 = time.time()
        try:
            detail = fn()
            R.append({"area": area, "check": name, "ok": True, "seconds": round(time.time() - t0, 2), "detail": detail})
        except Exception as e:  # noqa: BLE001
            R.append({"area": area, "check": name, "ok": False, "seconds": round(time.time() - t0, 2),
                      "error": f"{type(e).__name__}: {e}".strip()[:400], "trace": traceback.format_exc().splitlines()[-3:]})
        return fn
    return deco


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def cube(name="Box", size=2.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=size)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def ctx(ob):
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    return bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob], selected_editable_objects=[ob])


def tris(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    e = ob.evaluated_get(dg)
    m = e.to_mesh()
    m.calc_loop_triangles()
    n = len(m.loop_triangles)
    e.to_mesh_clear()
    return n


def fsize(p):
    assert os.path.isfile(p), f"missing {p}"
    s = os.path.getsize(p)
    assert s > 0, f"empty {p}"
    return s


# ---------------------------------------------------------------- environment
@check("env", "version / engines / gpu backend")
def _():
    import gpu
    try:
        gpu.init()
    except Exception:
        pass
    return {"blender": bpy.app.version_string, "python": sys.version.split()[0], "binary_path": bpy.app.binary_path or "(none: bpy module)",
            "engines": [getattr(e, "bl_idname", e.__name__) for e in bpy.types.RenderEngine.__subclasses__()],
            "gpu_backend": gpu.platform.backend_type_get(), "gpu_renderer": gpu.platform.renderer_get(),
            "ffmpeg_in_bpy": bool(bpy.app.build_options.codec_ffmpeg)}


@check("env", "bundled add-ons importable (Rigify, FBX, glTF, SVG, node wrangler)")
def _():
    import addon_utils
    names = sorted(m.__name__ for m in addon_utils.modules())
    want = ["rigify", "io_scene_fbx", "io_scene_gltf2", "io_curve_svg", "node_wrangler", "io_import_dxf", "io_export_dxf",
            "io_import_images_as_planes", "add_curve_extra_objects", "add_mesh_extra_objects", "archimesh", "sun_position"]
    return {w: (w in names) for w in want} | {"total_addon_modules": len(names)}


# ---------------------------------------------------------------- modeling
@check("modeling", "bmesh: extruded footprint polygon (tower mass from masterplan outline)")
def _():
    reset()
    pts = [(0, 0), (26, 0), (26, 12), (18, 18), (0, 18)]
    me = bpy.data.meshes.new("Footprint")
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in pts]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)], vec=(0, 0, 100))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("Footprint", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    return {"dims_m": [round(d, 2) for d in ob.dimensions], "faces": len(me.polygons)}


@check("modeling", "modifiers: Array (floors) + Solidify + Bevel + Weighted Normal, applied")
def _():
    reset()
    ob = cube("Slab")
    ob.scale = (13, 9, 0.16)
    with ctx(ob):
        assert bpy.ops.object.transform_apply(scale=True) == {"FINISHED"}
    a = ob.modifiers.new("Floors", "ARRAY")
    a.use_relative_offset, a.use_constant_offset, a.constant_offset_displace, a.count = False, True, (0, 0, 3.4), 30
    ob.modifiers.new("Bevel", "BEVEL").width = 0.02
    ob.modifiers.new("WN", "WEIGHTED_NORMAL")
    before = tris(ob)
    with ctx(ob):
        for m in [m.name for m in ob.modifiers]:
            assert bpy.ops.object.modifier_apply(modifier=m) == {"FINISHED"}
    bpy.context.view_layer.update()
    return {"tris": before, "height_m": round(ob.dimensions.z, 2)}


@check("modeling", "boolean modifier EXACT and MANIFOLD (window/balcony cut-outs)")
def _():
    out = {}
    for solver in ("EXACT", "MANIFOLD"):
        reset()
        wall = cube("Wall")
        cutter = cube("Cut", 1.0)
        cutter.location = (0, -1, 0)
        cutter.hide_render = True
        b = wall.modifiers.new("B", "BOOLEAN")
        b.operation, b.object = "DIFFERENCE", cutter
        b.solver = solver
        out[solver] = tris(wall)
        assert out[solver] > 12, "boolean had no effect"
    return {"tris": out}


@check("modeling", "edit-mode operators via temp_override (inset + extrude faces)")
def _():
    reset()
    ob = cube()
    with ctx(ob):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        r1 = bpy.ops.mesh.inset(thickness=0.1)
        r2 = bpy.ops.mesh.extrude_region_shrink_fatten(TRANSFORM_OT_shrink_fatten={"value": -0.05})
        bpy.ops.object.mode_set(mode="OBJECT")
    assert r1 == {"FINISHED"} and r2 == {"FINISHED"}, (r1, r2)
    return {"faces": len(ob.data.polygons)}


@check("modeling", "geometry nodes: build tree in Python, instance windows on faces, realize + apply")
def _():
    reset()
    ob = cube("Facade")
    ng = bpy.data.node_groups.new("Windows", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = ng.nodes
    gi, go = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    sub = n.new("GeometryNodeSubdivideMesh")
    sub.inputs["Level"].default_value = 2
    pts = n.new("GeometryNodeMeshToPoints")
    pts.mode = "FACES"
    box = n.new("GeometryNodeMeshCube")
    box.inputs["Size"].default_value = (0.2, 0.2, 0.2)
    inst = n.new("GeometryNodeInstanceOnPoints")
    real = n.new("GeometryNodeRealizeInstances")
    join = n.new("GeometryNodeJoinGeometry")
    L = ng.links.new
    L(gi.outputs[0], sub.inputs["Mesh"])
    L(sub.outputs["Mesh"], pts.inputs["Mesh"])
    L(pts.outputs["Points"], inst.inputs["Points"])
    L(box.outputs["Mesh"], inst.inputs["Instance"])
    L(inst.outputs["Instances"], real.inputs["Geometry"])
    L(gi.outputs[0], join.inputs["Geometry"])
    L(real.outputs["Geometry"], join.inputs["Geometry"])
    L(join.outputs["Geometry"], go.inputs[0])
    m = ob.modifiers.new("GN", "NODES")
    m.node_group = ng
    t = tris(ob)
    with ctx(ob):
        assert bpy.ops.object.modifier_apply(modifier="GN") == {"FINISHED"}
    return {"tris_after_gn": t, "applied_faces": len(ob.data.polygons)}


@check("modeling", "curves: road centreline -> bevelled/extruded road mesh")
def _():
    reset()
    cu = bpy.data.curves.new("Road", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(2)
    for p, co in zip(sp.bezier_points, [(0, 0, 0), (40, 10, 0), (80, 0, 0)]):
        p.co = co
        p.handle_left_type = p.handle_right_type = "AUTO"
    cu.extrude = 4.0          # 8 m wide carriageway (extrude is half-width, curve is flat)
    cu.twist_mode = "Z_UP"
    ob = bpy.data.objects.new("Road", cu)
    bpy.context.scene.collection.objects.link(ob)
    with ctx(ob):
        assert bpy.ops.object.convert(target="MESH") == {"FINISHED"}
    ob = bpy.context.view_layer.objects.active
    bpy.context.view_layer.update()
    return {"type": ob.type, "dims_m": [round(d, 1) for d in ob.dimensions]}


@check("modeling", "voxel remesh + decimate (clean photogrammetry meshes)")
def _():
    reset()
    ob = cube()
    ob.modifiers.new("Sub", "SUBSURF").levels = 3
    with ctx(ob):
        bpy.ops.object.modifier_apply(modifier="Sub")
    ob.data.remesh_voxel_size = 0.1
    with ctx(ob):
        r = bpy.ops.object.voxel_remesh()
    n0 = len(ob.data.polygons)
    d = ob.modifiers.new("D", "DECIMATE")
    d.ratio = 0.1
    return {"voxel_remesh": list(r), "faces_after_remesh": n0, "tris_after_decimate": tris(ob)}


@check("modeling", "quadriflow remesh")
def _():
    reset()
    ob = cube()
    ob.modifiers.new("Sub", "SUBSURF").levels = 2
    with ctx(ob):
        bpy.ops.object.modifier_apply(modifier="Sub")
        r = bpy.ops.object.quadriflow_remesh(target_faces=200)
    return {"result": list(r), "faces": len(ob.data.polygons)}


# ---------------------------------------------------------------- UV / materials / baking
@check("uv", "smart UV project + lightmap pack (UV2) + pack islands")
def _():
    reset()
    ob = cube()
    with ctx(ob):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        r1 = bpy.ops.uv.smart_project(island_margin=0.02)
        ob.data.uv_layers.new(name="UVMap_Lightmap")
        ob.data.uv_layers.active_index = 1
        r2 = bpy.ops.uv.lightmap_pack()
        r3 = bpy.ops.uv.pack_islands(margin=0.01)
        bpy.ops.object.mode_set(mode="OBJECT")
    return {"smart_project": list(r1), "lightmap_pack": list(r2), "pack": list(r3), "uv_layers": [u.name for u in ob.data.uv_layers]}


@check("materials", "Principled BSDF materials: glass (transmission), metal, textured facade image")
def _():
    reset()
    img = bpy.data.images.new("Facade_BaseColor", 256, 256)
    img.generated_type = "UV_GRID"
    m = bpy.data.materials.new("M_Facade")
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    g = bpy.data.materials.new("M_Glass")
    gb = next(n for n in g.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    gb.inputs["Transmission Weight"].default_value = 1.0
    gb.inputs["Roughness"].default_value = 0.05
    return {"materials": [m.name, g.name]}


@check("baking", "Cycles CPU bake: AO + diffuse color to image (lightmap-style)")
def _():
    reset()
    ob = cube()
    with ctx(ob):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project()
        bpy.ops.object.mode_set(mode="OBJECT")
    m = bpy.data.materials.new("M")
    ob.data.materials.append(m)
    img = bpy.data.images.new("AO", 128, 128)
    tn = m.node_tree.nodes.new("ShaderNodeTexImage")
    tn.image = img
    m.node_tree.nodes.active = tn
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 8
    with ctx(ob):
        r = bpy.ops.object.bake(type="AO")
    p = os.path.join(OUT, "bake_ao.png")
    img.filepath_raw, img.file_format = p, "PNG"
    img.save()
    return {"result": list(r), "bytes": fsize(p)}


# ---------------------------------------------------------------- import (source material)
@check("import", "OBJ / PLY / STL / FBX / glTF round-trip import (photogrammetry & CAD meshes)")
def _():
    out = {}
    reset()
    ob = cube()
    with ctx(ob):
        for fmt, exp in (("obj", lambda p: bpy.ops.wm.obj_export(filepath=p)), ("ply", lambda p: bpy.ops.wm.ply_export(filepath=p)),
                         ("stl", lambda p: bpy.ops.wm.stl_export(filepath=p)), ("fbx", lambda p: bpy.ops.export_scene.fbx(filepath=p)),
                         ("glb", lambda p: bpy.ops.export_scene.gltf(filepath=p))):
            p = os.path.join(OUT, f"rt.{fmt}")
            exp(p)
            out[fmt] = {"export_bytes": fsize(p)}
    for fmt, imp in (("obj", bpy.ops.wm.obj_import), ("ply", bpy.ops.wm.ply_import), ("stl", bpy.ops.wm.stl_import),
                     ("fbx", bpy.ops.import_scene.fbx), ("glb", bpy.ops.import_scene.gltf)):
        reset()
        r = imp(filepath=os.path.join(OUT, f"rt.{fmt}"))
        out[fmt]["import"] = list(r)
        out[fmt]["meshes"] = len([o for o in bpy.data.objects if o.type == "MESH"])
    return out


@check("import", "SVG import (vectorised masterplan) -> curves")
def _():
    reset()
    p = os.path.join(OUT, "plan.svg")
    with open(p, "w") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" width="200mm" height="100mm" viewBox="0 0 200 100">'
                '<rect x="10" y="10" width="60" height="40"/><polygon points="100,10 180,10 180,80 120,80"/></svg>')
    r = bpy.ops.import_curve.svg(filepath=p)
    cs = [o for o in bpy.data.objects if o.type == "CURVE"]
    return {"result": list(r), "curves": len(cs)}


@check("import", "DXF import (CAD drawings)")
def _():
    reset()
    assert hasattr(bpy.ops, "import_scene") and "dxf" in dir(bpy.ops.import_scene), "no DXF importer operator in this build"
    return {}


@check("import", "reference image as plane (masterplan/photo underlay)")
def _():
    reset()
    src = os.path.join(OUT, "ref.png")
    im = bpy.data.images.new("ref", 64, 32)
    im.filepath_raw, im.file_format = src, "PNG"
    im.save()
    r = bpy.ops.image.import_as_mesh_planes(files=[{"name": "ref.png"}], directory=OUT)
    pl = [o for o in bpy.data.objects if o.type == "MESH"]
    return {"result": list(r), "planes": len(pl), "aspect": round(pl[0].dimensions.x / pl[0].dimensions.y, 2) if pl else None}


@check("import", "reference image as Empty (camera-matching underlay)")
def _():
    reset()
    im = bpy.data.images.load(os.path.join(OUT, "ref.png"))
    e = bpy.data.objects.new("RefEmpty", None)
    e.empty_display_type = "IMAGE"
    e.data = im
    bpy.context.scene.collection.objects.link(e)
    return {"empty_image": e.data.name}


# ---------------------------------------------------------------- video / tracking (scale-model footage)
def _test_video():
    p = os.path.join(OUT, "test_clip.mp4")
    if not os.path.isfile(p):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=24:duration=2",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", p], check=True)
    return p


@check("video", "load MP4 as MovieClip (bpy's own FFmpeg)")
def _():
    reset()
    clip = bpy.data.movieclips.load(_test_video())
    return {"frames": clip.frame_duration, "size": list(clip.size), "fps": clip.fps}


def _area(kind):
    win = bpy.context.window
    assert win is not None, "no window"
    a = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    a.type = kind
    return win, a


@check("video", "motion tracking in background: detect features + track forward + camera solve")
def _():
    reset()
    # synthetic clip with real parallax: Blender renders a dolly past a field of boxes
    sc = bpy.context.scene
    import random
    rnd = random.Random(3)
    for i in range(60):
        o = cube(f"b{i}", rnd.uniform(0.3, 1.2))
        o.location = (rnd.uniform(-8, 8), rnd.uniform(4, 20), rnd.uniform(-3, 3))
        mat = bpy.data.materials.new(f"m{i}")
        next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (rnd.random(), rnd.random(), rnd.random(), 1)
        o.data.materials.append(mat)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    sc.collection.objects.link(cam)
    cam.rotation_euler = (1.5708, 0, 0)
    for f, x in ((1, -2.0), (24, 2.0)):
        cam.location = (x, -6, 0)
        cam.keyframe_insert("location", frame=f)
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sc.collection.objects.link(sun)
    sc.camera, sc.render.engine = cam, "BLENDER_WORKBENCH"
    sc.display.shading.color_type = "MATERIAL"
    sc.render.resolution_x, sc.render.resolution_y = 640, 360
    sc.frame_start, sc.frame_end = 1, 24
    d = os.path.join(OUT, "track_frames")
    os.makedirs(d, exist_ok=True)
    sc.render.filepath = os.path.join(d, "f_####")
    bpy.ops.render.render(animation=True)
    reset()
    clip = bpy.data.movieclips.load(os.path.join(d, "f_0001.png"))
    sc = bpy.context.scene
    sc.active_clip = clip
    sc.frame_start, sc.frame_end = 1, 24
    win, area = _area("CLIP_EDITOR")
    sp = area.spaces.active
    sp.clip = clip
    region = next(r for r in area.regions if r.type == "WINDOW")
    out = {"clip_frames": clip.frame_duration}
    with bpy.context.temp_override(window=win, area=area, region=region, space_data=sp, edit_movieclip=clip):
        sc.frame_set(1)
        out["detect"] = list(bpy.ops.clip.detect_features(threshold=0.05, min_distance=40, margin=16))
        out["markers"] = len(clip.tracking.tracks)
        bpy.ops.clip.select_all(action="SELECT")
        out["track"] = list(bpy.ops.clip.track_markers(backwards=False, sequence=True))
        tracked = [t for t in clip.tracking.tracks if len([m for m in t.markers if not m.mute]) >= 20]
        out["tracks_20plus_frames"] = len(tracked)
        cam_set = clip.tracking.camera
        cam_set.sensor_width, cam_set.focal_length = 36, 50
        tob = clip.tracking.objects.active
        tob.keyframe_a, tob.keyframe_b = 1, 24
        out["solve"] = list(bpy.ops.clip.solve_camera())
    rec = clip.tracking.objects.active.reconstruction
    out["solved"], out["solve_error_px"] = rec.is_valid, round(rec.average_error, 3)
    assert out["tracks_20plus_frames"] >= 8 and rec.is_valid, out
    return out


@check("ui", "viewport (OpenGL) render of the 3D View in background")
def _():
    reset()
    bpy.ops.mesh.primitive_monkey_add()
    win, area = _area("VIEW_3D")
    region = next(r for r in area.regions if r.type == "WINDOW")
    p = os.path.join(OUT, "viewport.png")
    bpy.context.scene.render.filepath = p
    with bpy.context.temp_override(window=win, area=area, region=region):
        r = bpy.ops.render.opengl(write_still=True)
    return {"result": list(r), "bytes": fsize(p)}


@check("ui", "screen screenshot operator")
def _():
    win, area = _area("VIEW_3D")
    p = os.path.join(OUT, "screenshot.png")
    with bpy.context.temp_override(window=win, area=area):
        r = bpy.ops.screen.screenshot(filepath=p)
    return {"result": list(r), "bytes": fsize(p)}


@check("ui", "extension CLI (`blender --command extension validate/build`)")
def _():
    assert bpy.app.binary_path, "bpy module has no Blender binary: `--command extension` (add-on packaging) unavailable"
    return {}


@check("video", "VSE: image strips -> H.264 MP4 render")
def _():
    reset()
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 320, 180, 100
    sc.render.fps = 12
    se = sc.sequence_editor_create()
    se.strips.new_effect(name="Col", type="COLOR", channel=1, frame_start=1, length=12).color = (0.3, 0.5, 0.8)
    sc.frame_start, sc.frame_end = 1, 12
    sc.render.image_settings.media_type = "VIDEO"
    sc.render.image_settings.file_format = "FFMPEG"
    sc.render.ffmpeg.format, sc.render.ffmpeg.codec = "MPEG4", "H264"
    sc.render.filepath = os.path.join(OUT, "vse_")
    r = bpy.ops.render.render(animation=True)
    vids = [f for f in os.listdir(OUT) if f.startswith("vse_") and f.endswith(".mp4")]
    return {"result": list(r), "file": vids, "bytes": fsize(os.path.join(OUT, vids[0])) if vids else 0}


# ---------------------------------------------------------------- rendering
def _render(engine, name, **kw):
    reset()
    bpy.ops.mesh.primitive_monkey_add()
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.location, cam.rotation_euler = (0, -4, 0), (1.5708, 0, 0)
    bpy.context.scene.collection.objects.link(cam)
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    bpy.context.scene.collection.objects.link(sun)
    sc = bpy.context.scene
    sc.camera = cam
    sc.render.engine = engine
    sc.render.resolution_x, sc.render.resolution_y = 320, 240
    for k, v in kw.items():
        obj, attr = k.split("__")
        setattr(getattr(sc, obj), attr, v)
    p = os.path.join(OUT, f"render_{name}.png")
    sc.render.filepath = p
    r = bpy.ops.render.render(write_still=True)
    return {"result": list(r), "bytes": fsize(p)}


@check("render", "Cycles CPU still (320x240, 16 spp, OIDN denoise)")
def _():
    return _render("CYCLES", "cycles", cycles__samples=16, cycles__device="CPU", cycles__use_denoising=True)


@check("render", "EEVEE still (software GL)")
def _():
    return _render("BLENDER_EEVEE", "eevee", eevee__taa_render_samples=8)


@check("render", "Workbench still (software GL)")
def _():
    return _render("BLENDER_WORKBENCH", "workbench")


@check("render", "Cycles GPU device available")
def _():
    prefs = bpy.context.preferences.addons["cycles"].preferences
    found = {}
    for t in ("CUDA", "OPTIX", "HIP", "ONEAPI", "METAL"):
        try:
            prefs.compute_device_type = t
            prefs.get_devices()
            found[t] = [d.name for d in prefs.devices if d.type == t]
        except TypeError:
            found[t] = "n/a on this platform"
    assert any(isinstance(v, list) and v for v in found.values()), f"no GPU compute devices: {found}"
    return found


# ---------------------------------------------------------------- glTF export (Three.js target)
def _glb_info(p):
    raw = open(p, "rb").read()
    js = json.loads(raw[20:20 + int.from_bytes(raw[12:16], "little")])
    return {"extensionsUsed": js.get("extensionsUsed", []), "image_mime": [i.get("mimeType") for i in js.get("images", [])],
            "meshes": len(js.get("meshes", [])), "nodes": len(js.get("nodes", [])), "extras_on_nodes": sum("extras" in n for n in js.get("nodes", []))}


def _gltf_scene():
    reset()
    ob = cube("SM_Test")
    with ctx(ob):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project()
        bpy.ops.object.mode_set(mode="OBJECT")
    img = bpy.data.images.new("T_Test", 256, 256)
    img.generated_type = "COLOR_GRID"
    p = os.path.join(OUT, "T_Test.png")
    img.filepath_raw, img.file_format = p, "PNG"
    img.save()
    m = bpy.data.materials.new("M_Test")
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = img
    m.node_tree.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
    ob.data.materials.append(m)
    ob["provenance"] = "test"
    for i in range(3):  # linked duplicates -> GPU instancing candidate
        d = ob.copy()
        d.location.x = 3 * (i + 1)
        bpy.context.scene.collection.objects.link(d)
    return ob


@check("gltf", "exporter options present (Draco, image formats, extras, GPU instancing, lights)")
def _():
    props = bpy.ops.export_scene.gltf.get_rna_type().properties
    def enum(n):
        return [i.identifier for i in props[n].enum_items] if n in props else None
    keys = ["export_draco_mesh_compression_enable", "export_extras", "export_gpu_instances", "export_import_convert_lighting_mode",
            "export_yup", "export_apply", "export_texture_dir", "export_keep_originals", "export_attributes", "export_lights"]
    return {"present": {k: k in props for k in keys}, "export_image_format": enum("export_image_format"),
            "export_format": enum("export_format"), "image_compression_props": sorted(k for k in props.keys() if "compress" in k or "ktx" in k.lower() or "webp" in k.lower())}


GLB_VARIANTS = {
    "plain": dict(),
    "webp": dict(export_image_format="WEBP"),
}
for _name, _kw in GLB_VARIANTS.items():
    def _mk(name=_name, kw=_kw):
        @check("gltf", f"GLB export: {name}")
        def _():
            _gltf_scene()
            p = os.path.join(OUT, f"audit_{name}.glb")
            r = bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", export_extras=True, export_yup=True, **kw)
            return {"result": list(r), "bytes": fsize(p), **_glb_info(p)}
    _mk()


@check("gltf", "GLB export: Draco actually compresses (KHR_draco_mesh_compression present)")
def _():
    _gltf_scene()
    p = os.path.join(OUT, "audit_draco_check.glb")
    bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", export_draco_mesh_compression_enable=True)
    info = _glb_info(p)
    assert "KHR_draco_mesh_compression" in info["extensionsUsed"], "option accepted but ignored: bpy wheel lacks libbf_intern_draco_bridge.so"
    return info


@check("gltf", "GLB export: GPU instancing (linked duplicates under one Empty -> EXT_mesh_gpu_instancing)")
def _():
    reset()
    root = bpy.data.objects.new("Balconies", None)
    bpy.context.scene.collection.objects.link(root)
    src = cube("SM_Balcony", 1.0)
    for i in range(12):
        d = src.copy() if i else src
        if i:
            bpy.context.scene.collection.objects.link(d)
        d.location = (0, 0, 3.4 * i)
        d.parent = root
    p = os.path.join(OUT, "audit_gpu_instances.glb")
    r = bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", export_gpu_instances=True)
    info = _glb_info(p)
    assert "EXT_mesh_gpu_instancing" in info["extensionsUsed"], info
    return {"result": list(r), "bytes": fsize(p), **info}


@check("gltf", "exporter enums for compressed images (KTX2 / WebP fallback)")
def _():
    props = bpy.ops.export_scene.gltf.get_rna_type().properties
    return {k: ([i.identifier for i in props[k].enum_items] if props[k].type == "ENUM" else props[k].default)
            for k in ("export_compressed_images_type", "export_compressed_images_fallback", "export_use_ktx_compression",
                      "export_image_add_compressed_images", "export_ktx_zstd_level", "export_meshopt_compression_enable")}


for _name, _kw in {"ktx2": dict(export_use_ktx_compression=True),
                   "meshopt": dict(export_meshopt_compression_enable=True),
                   "draco+ktx2": dict(export_draco_mesh_compression_enable=True, export_use_ktx_compression=True)}.items():
    def _mk(name=_name, kw=_kw):
        @check("gltf", f"GLB export: {name}")
        def _():
            _gltf_scene()
            p = os.path.join(OUT, f"audit_{name}.glb")
            r = bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", export_extras=True, **kw)
            info = _glb_info(p)
            want = {"ktx2": "KHR_texture_basisu", "meshopt": "EXT_meshopt_compression", "draco+ktx2": "KHR_draco_mesh_compression"}[name]
            assert want in info["extensionsUsed"], f"option accepted but ignored: no {want} in output (bpy wheel lacks bf_intern_*_bridge library)"
            return {"result": list(r), "bytes": fsize(p), **info}
    _mk()


# ---------------------------------------------------------------- skills' own scripts
@check("skills", "blender-asset-qa qa_check.run() on a test mesh")
def _():
    reset()
    cube("SM_QA")
    sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "blender-asset-qa", "scripts"))
    import qa_check
    res = qa_check.run(objects=["SM_QA"])
    return {"ok": res.get("ok"), "keys": sorted(res)[:12]}


json.dump({"blender": bpy.app.version_string, "results": R}, open(os.path.join(OUT, "capability_audit.json"), "w"), indent=1)
ok = sum(r["ok"] for r in R)
print(f"@@JSON@@{json.dumps({'ok': ok, 'failed': len(R) - ok, 'out': OUT})}")
for r in R:
    print(("PASS " if r["ok"] else "FAIL ") + f"[{r['area']}] {r['check']} ({r['seconds']}s)" + ("" if r["ok"] else "  -> " + r["error"]))
