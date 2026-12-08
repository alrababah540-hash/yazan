# Skill routing for Real Estate 3D Studio

Load a skill only when the task is at that stage. Skill descriptions are always visible to Claude; the full instructions load only when a skill is invoked. Invoking off-topic skills wastes context and can pull in conflicting conventions (game budgets, scroll-animation libraries).

| task / stage | use | note |
|---|---|---|
| Any Blender/bpy work | `blender-core` first | headless runner `.claude/skills/blender-core/scripts/run_in_blender.py`, used by the build stage |
| `build`: site + buildings | `blender-scene-setup`, `blender-hardsurface-modeling`; `reference-modeling` when matching a specific building from photos/elevations | the builder is `studio/blender/build_*.py`; extend it rather than modelling by hand, so provenance stays stamped |
| QA gate (always, before calling a model done) | `blender-asset-qa` | runs automatically in `build` (`--profile render`) |
| UVs / lightmaps | `blender-retopology-uv` | builder already writes UV0 (4 m tiling) + `UV_Lightmap` |
| Materials | `blender-pbr-materials`; `blender-texturing` for facade textures from photos | |
| Landscape scatter (trees, planting) | `blender-environment-kits`, `blender-geometry-nodes` | trees stay `symbolic` unless species/positions are in the sources |
| `export` / optimisation | `blender-export-pipelines`, `blender-game-optimization`, `threejs-assets` | compression is done with gltf-transform (wheel ignores Draco/meshopt/KTX2) |
| `frames` / camera tracking of model videos | `blender-video-editing` (motion tracking section) | SfM itself is pycolmap (`reconstruct` stage) |
| Viewer / walkthrough | `threejs-scene`, `threejs-interaction`, `threejs-lighting`, `threejs-performance`, `threejs-spatial-data` (large coordinates, measurements, clipping), `threejs-accessibility` | viewer is `studio/viewer/`; keep `window.__studio` hooks stable (preview/cinematic/tests use them) |
| Viewer testing | `threejs-testing`, `threejs-debugging` | headless: Playwright + SwiftShader args as in `studio/render/capture.cjs` |
| Lighting / time of day | `blender-lighting-lookdev`, `blender-time-of-day` | sun from `project.json.geo` once a true-north fact exists |
| Photoreal stills / cinematics in Blender | `blender-rendering`, `blender-cinematic-modeling` | CPU only here; plan for a GPU machine |
| Cutting cinematics together | `blender-video-editing` (VSE) or ffmpeg | |
| Unreal | `unreal-engine-skills-for-claude-code:unreal-mcp`, `:unreal-skill` | only on a machine with Unreal Engine; `unreal` stage reports availability |
| Web deployment of a viewer | `threejs-deployment`, `web3d-integration-patterns:web3d-integration-patterns` | |
| Dashboard UI work | `modern-web-design:modern-web-design` (optional) | dashboard is plain HTML/JS, no framework |

## Not relevant to this platform (leave unloaded)

These are installed because the user asked for every repository, and they stay installed, but they don't serve real-estate reconstruction:
- **Characters and game assets:** `blender-character-rigging`, `blender-clothing`, `blender-facial-shapekeys`, `blender-hair-grooming`, `blender-sculpting`, `blender-animation` (character/mocap), `blender-stylized-npr`, `blender-weather-fx` (unless a rain/night cinematic is requested), `game-animation`, `game-vfx`, `game-ui`, `game-asset-modeling` (game budgets/LOD/collision conventions).
- **Scroll and motion libraries:** `barba-js`, `locomotive-scroll`, `lottie-animations`, `animejs`, `motion-framer`, `react-spring-physics`, `rive-interactive`, `scroll-reveal-libraries`, `gsap-scrolltrigger`, `animated-component-libraries`.
- **Other engines:** `pixijs-2d`, `lightweight-3d-effects`, `babylonjs-engine`, `playcanvas-engine`, `aframe-webxr` (unless a VR walkthrough is requested; `threejs-xr` is the first choice for that), `spline-interactive`, `react-three-fiber` / `threejs-r3f` (the viewer is not React).

Known upstream bugs, found during installation: the react-three-fiber `component_generator` (SyntaxError), the playcanvas `component_builder` (TypeError) and the blender-web-pipeline `batch_export` (`argv` NameError). Don't rely on these helper scripts.

To hide a plugin from a session, run `claude plugin disable <name>@yazan-local --scope project`. This is reversible. It was **not** done automatically, because it would change the working configuration the user asked to preserve.
