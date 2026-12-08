# Blender capability audit (bpy wheel, this environment)

Blender 5.3.0 as the `bpy` PyPI wheel (`.venv-blender`), Linux container, no GPU. Generated 2026-12-08 by running:

```
blender -b --factory-startup --python-exit-code 1 -P tools/blender/audit/capability_audit.py -- OUT_DIR
```

Every row is a real call and its result; nothing is assumed. **29 of 38 checks pass.**

## Consequences for the studio pipeline

- **Compression is done outside Blender.** Draco, meshopt and KTX2 options are accepted but silently ignored, because the wheel lacks the `bf_intern_*_bridge` libraries. The `export` stage therefore uses gltf-transform (`tools/gltf`), and its output is checked for `EXT_meshopt_compression`.
- **Previews come from the web viewer.** Viewport/OpenGL renders and screenshots need a UI context, which this headless setup doesn't have. The `preview` and `cinematic` stages render through the three.js viewer in headless Chromium instead; EEVEE, Workbench and Cycles stills also work in Blender.
- **Cycles runs on CPU only.** There are no GPU compute devices, so photoreal stills are slow here.
- **DXF import is missing.** Supply masterplans as PDF/PNG/SVG; SVG import to curves works.
- **No add-on packaging.** There is no Blender binary, so `--command extension` is unavailable.
- **What does work:** camera tracking/solve, GPU instancing export, WebP textures, PLY/OBJ/FBX/glTF import, reference-image underlays, voxel remesh/decimate/quadriflow, geometry nodes and EXACT/MANIFOLD booleans.

| | area | check | result |
|---|---|---|---|
| PASS | env | version / engines / gpu backend | `{"blender": "5.3.0", "python": "3.13.18", "binary_path": "(none: bpy module)", "engines": ["HydraRenderEngine", "CYCLES"], "gpu_backend": "OPENGL", "gpu_rend...` |
| PASS | env | bundled add-ons importable (Rigify, FBX, glTF, SVG, node wrangler) | `{"rigify": true, "io_scene_fbx": true, "io_scene_gltf2": true, "io_curve_svg": true, "node_wrangler": true, "io_import_dxf": false, "io_export_dxf": false, "...` |
| PASS | modeling | bmesh: extruded footprint polygon (tower mass from masterplan outline) | `{"dims_m": [26.0, 18.0, 100.0], "faces": 7}` |
| PASS | modeling | modifiers: Array (floors) + Solidify + Bevel + Weighted Normal, applied | `{"tris": 1320, "height_m": 98.92}` |
| PASS | modeling | boolean modifier EXACT and MANIFOLD (window/balcony cut-outs) | `{"tris": {"EXACT": 28, "MANIFOLD": 28}}` |
| PASS | modeling | edit-mode operators via temp_override (inset + extrude faces) | `{"faces": 12}` |
| PASS | modeling | geometry nodes: build tree in Python, instance windows on faces, realize + apply | `{"tris_after_gn": 1164, "applied_faces": 582}` |
| PASS | modeling | curves: road centreline -> bevelled/extruded road mesh | `{"type": "MESH", "dims_m": [80.0, 10.0, 8.0]}` |
| PASS | modeling | voxel remesh + decimate (clean photogrammetry meshes) | `{"voxel_remesh": ["FINISHED"], "faces_after_remesh": 1446, "tris_after_decimate": 288}` |
| PASS | modeling | quadriflow remesh | `{"result": ["FINISHED"], "faces": 212}` |
| PASS | uv | smart UV project + lightmap pack (UV2) + pack islands | `{"smart_project": ["FINISHED"], "lightmap_pack": ["FINISHED"], "pack": ["FINISHED"], "uv_layers": ["UVMap", "UVMap_Lightmap"]}` |
| PASS | materials | Principled BSDF materials: glass (transmission), metal, textured facade image | `{"materials": ["M_Facade", "M_Glass"]}` |
| PASS | baking | Cycles CPU bake: AO + diffuse color to image (lightmap-style) | `{"result": ["FINISHED"], "bytes": 1218}` |
| PASS | import | OBJ / PLY / STL / FBX / glTF round-trip import (photogrammetry & CAD meshes) | `{"obj": {"export_bytes": 593, "import": ["FINISHED"], "meshes": 1}, "ply": {"export_bytes": 409, "import": ["FINISHED"], "meshes": 1}, "stl": {"export_bytes"...` |
| PASS | import | SVG import (vectorised masterplan) -> curves | `{"result": ["FINISHED"], "curves": 2}` |
| FAIL | import | DXF import (CAD drawings) | AssertionError: no DXF importer operator in this build |
| PASS | import | reference image as plane (masterplan/photo underlay) | `{"result": ["FINISHED"], "planes": 1, "aspect": 2.0}` |
| PASS | import | reference image as Empty (camera-matching underlay) | `{"empty_image": "ref.png"}` |
| PASS | video | load MP4 as MovieClip (bpy's own FFmpeg) | `{"frames": 48, "size": [640, 360], "fps": 24.0}` |
| PASS | video | motion tracking in background: detect features + track forward + camera solve | `{"clip_frames": 24, "detect": ["FINISHED"], "markers": 48, "track": ["FINISHED"], "tracks_20plus_frames": 21, "solve": ["FINISHED"], "solved": true, "solve_e...` |
| FAIL | ui | viewport (OpenGL) render of the 3D View in background | RuntimeError: Error: Cannot use OpenGL render in background mode (no opengl context) |
| FAIL | ui | screen screenshot operator | RuntimeError: Operator bpy.ops.screen.screenshot.poll() failed, context is incorrect |
| FAIL | ui | extension CLI (`blender --command extension validate/build`) | AssertionError: bpy module has no Blender binary: `--command extension` (add-on packaging) unavailable |
| PASS | video | VSE: image strips -> H.264 MP4 render | `{"result": ["FINISHED"], "file": ["vse_0001-0012.mp4"], "bytes": 1999}` |
| PASS | render | Cycles CPU still (320x240, 16 spp, OIDN denoise) | `{"result": ["FINISHED"], "bytes": 41896}` |
| PASS | render | EEVEE still (software GL) | `{"result": ["FINISHED"], "bytes": 31031}` |
| PASS | render | Workbench still (software GL) | `{"result": ["FINISHED"], "bytes": 69016}` |
| FAIL | render | Cycles GPU device available | AssertionError: no GPU compute devices: {'CUDA': [], 'OPTIX': [], 'HIP': [], 'ONEAPI': [], 'METAL': 'n/a on this platform'} |
| PASS | gltf | exporter options present (Draco, image formats, extras, GPU instancing, lights) | `{"present": {"export_draco_mesh_compression_enable": true, "export_extras": true, "export_gpu_instances": true, "export_import_convert_lighting_mode": true, ...` |
| PASS | gltf | GLB export: plain | `{"result": ["FINISHED"], "bytes": 20628, "extensionsUsed": [], "image_mime": ["image/png"], "meshes": 1, "nodes": 4, "extras_on_nodes": 4}` |
| PASS | gltf | GLB export: webp | `{"result": ["FINISHED"], "bytes": 8960, "extensionsUsed": ["EXT_texture_webp"], "image_mime": ["image/webp"], "meshes": 1, "nodes": 4, "extras_on_nodes": 4}` |
| FAIL | gltf | GLB export: Draco actually compresses (KHR_draco_mesh_compression present) | AssertionError: option accepted but ignored: bpy wheel lacks libbf_intern_draco_bridge.so |
| PASS | gltf | GLB export: GPU instancing (linked duplicates under one Empty -> EXT_mesh_gpu_instancing) | `{"result": ["FINISHED"], "bytes": 2372, "extensionsUsed": ["EXT_mesh_gpu_instancing"], "image_mime": [], "meshes": 1, "nodes": 1, "extras_on_nodes": 0}` |
| PASS | gltf | exporter enums for compressed images (KTX2 / WebP fallback) | `{"export_compressed_images_type": ["WEBP", "KTX2"], "export_compressed_images_fallback": false, "export_use_ktx_compression": false, "export_image_add_compre...` |
| FAIL | gltf | GLB export: ktx2 | AssertionError: option accepted but ignored: no KHR_texture_basisu in output (bpy wheel lacks bf_intern_*_bridge library) |
| FAIL | gltf | GLB export: meshopt | AssertionError: option accepted but ignored: no EXT_meshopt_compression in output (bpy wheel lacks bf_intern_*_bridge library) |
| FAIL | gltf | GLB export: draco+ktx2 | AssertionError: option accepted but ignored: no KHR_draco_mesh_compression in output (bpy wheel lacks bf_intern_*_bridge library) |
| PASS | skills | blender-asset-qa qa_check.run() on a test mesh | `{"ok": true, "keys": ["back_to_back", "enclosed", "errors", "floating", "ground_z", "objects", "ok", "pass", "warnings", "zfighting"]}` |
