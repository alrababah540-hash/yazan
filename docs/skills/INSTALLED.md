# Installed Claude Code skills and plugins

Verified on 2026-12-08 (Claude Code 2.1.339, Blender 5.3.0 via the `bpy` wheel, Linux cloud container, no GPU).
Machine-readable list with exact commits: `tools/skills/vendor.json`.
Restore on a new machine: `bash tools/setup_all.sh`. The skills and plugins are in git. The script rebuilds what is machine-local (about 16 s).

## 1. What is installed (83 skills, 22 agents, 45 commands, 1 hook)

| # | Repository (commit) | Installed as | Where | Count |
|---|---|---|---|---|
| 1 | EL4CTEO/blender-skills (`6a3a46f`, v1.4.3) | project skills | `.claude/skills/blender-*` | 28 skills |
| 2 | Evan1108-Coder/blender-cinematic-modeling-skill (`526d4a9`) | project skill | `.claude/skills/blender-cinematic-modeling` | 1 skill |
| 3 | EpicGames/unreal-engine-skills-for-claude-code-plugin (`0e27bde`, v3.1.2) | plugin | `.claude/plugins/unreal-engine-skills-for-claude-code` | 3 skills, 1 SessionStart hook |
| 4 | cesartevisual/threejs-skills (`84f9bcb`) | project skills | `.claude/skills/threejs-*` | 24 skills |
| 5 | colinurbs/claude-modeling-skills (`cbdac4f`) | project skills | `.claude/skills/{reference-modeling,game-*}` | 5 skills |
| 6 | zurelc/claudeskills, "Claude Design Skillstack" (`1da73fe`) | 22 plugins | `.claude/plugins/<name>` | 22 skills, 22 agents, 45 commands |

All are MIT licensed. The zurelc `plugin.json` files say Apache-2.0, but the repo's LICENSE file is MIT.

Why there are two install styles: repos that only contain skills go in `.claude/skills/`. Their names stay short (for example `blender-core`), and they need no extra steps. Repos that ship plugin parts (hooks, agents, commands) are copied into `.claude/plugins/`. A project-local marketplace (`yazan-local`) installs them from there, so no network is needed. Plugin skills are namespaced `plugin:skill`.

**Project skills (58):**
- **Blender:** blender-addon-development, blender-animation, blender-asset-qa, blender-character-rigging, blender-clothing, blender-core, blender-environment-kits, blender-export-pipelines, blender-facial-shapekeys, blender-game-optimization, blender-geometry-nodes, blender-hair-grooming, blender-hardsurface-modeling, blender-lighting-lookdev, blender-pbr-materials, blender-pipeline-automation, blender-rendering, blender-retopology-uv, blender-scene-setup, blender-sculpting, blender-simulation, blender-stylized-npr, blender-texture-baking, blender-texturing, blender-time-of-day, blender-video-editing, blender-weather-fx, blender-workflow-recipes, blender-cinematic-modeling.
- **Three.js:** threejs-accessibility, -animation, -assets, -audio, -debugging, -deployment, -geometry, -html, -interaction, -lighting, -materials, -particles, -performance, -physics, -postprocessing, -product-viewer, -r3f, -scene, -shaders, -spatial-data, -testing, -web, -webgpu, -xr.
- **Modeling:** reference-modeling, game-asset-modeling, game-animation, game-vfx, game-ui.

**Plugin skills (25):**
- unreal-engine-skills-for-claude-code: create-toolset, unreal-mcp, unreal-skill.
- One skill each, the same name as its plugin: aframe-webxr, animated-component-libraries, animejs, babylonjs-engine, barba-js, blender-web-pipeline, gsap-scrolltrigger, lightweight-3d-effects, locomotive-scroll, lottie-animations, modern-web-design, motion-framer, pixijs-2d, playcanvas-engine, react-spring-physics, react-three-fiber, rive-interactive, scroll-reveal-libraries, spline-interactive, substance-3d-texturing, threejs-webgl, web3d-integration-patterns.

## 2. Deliberately not installed (duplicates)

- **zurelc bundle plugins** (`core-3d-animation`, `authoring-motion`, `animation-components`, `extended-3d-scroll`, `meta-skills`) contain exactly the same skills and agents as the 22 individual plugins. Installing both would register every skill twice.
- **zurelc `skill-creator`** duplicates the built-in `anthropic-skills:skill-creator`.
- **zurelc `.claude/skills/*.zip`** archives are the same skills zipped.
- **The Rwijngaarden/blender_skills fork** installed earlier in this session was replaced by upstream EL4CTEO v1.4.3. The old copy differed in 10+ files.

There are no skill-name collisions across the six repos. The 90 `SKILL.md` files in zurelc are 23 unique skills, and all copies of each are byte-identical.

## 3. How it was verified

1. **A fresh headless session sees everything.** `claude -p` from the project listed all 58 project skills, all 25 plugin skills and all 22 plugin agents.
2. **Commands work when typed.** `claude -p "/threejs-webgl:setup_scene"` executed, and a made-up command was rejected as "not installed". Plugin commands have no `description` frontmatter upstream, so they are not advertised to the model, but a person can type them.
3. **Persistence was simulated.** I deleted the plugin cache and registrations (as in a new container). Project settings alone did **not** restore the plugins in a headless session. `tools/skills/setup.sh` restored all 23, and `.claude/settings.json` stayed byte-identical.
4. **Installed files match upstream exactly** (`diff -r` against the cloned repos, for all six).
5. **Validators:** each repo's own validator passed. Blender `validate_skills.py`: OK. Cinematic `validate-skill.mjs`: OK. Three.js `validate.py`: 24 skills OK. `claude plugin validate` on the marketplace: passed, with 1 upstream warning (an unquoted `${CLAUDE_PLUGIN_ROOT}` in Epic's hook; harmless here because the path has no spaces).

## 4. What actually executes here (tested)

| Component | Status | Evidence |
|---|---|---|
| Blender skills (28) | **works** (86/88 upstream tests pass) | 2 failures need the full Blender program: `--command extension` add-on packaging, and their camera-track test that launches a windowed Blender. Camera tracking and solving themselves **do** work headless (solve error 1.17 px in the audit). |
| blender-cinematic-modeling | **works for modeling and rendering** | Instructions only, plus a package validator. Its WASD exploration and FPS measurement need the Blender interface on a real machine. |
| reference-modeling: Blender gates | **works headless** | `mesh_report`, `extent_profile`, `silhouette_metrics`, `dim_gate`, `add_reference`, `silhouette_iou`, `set_ortho_view` all ran in `bpy`. The upstream docs assume BlenderMCP, but it is not required. |
| reference-modeling offline tools | **works** | `trace_profile.py`, `sdf_mesher.py` (system Python plus numpy/scipy/opencv/scikit-image) |
| game-asset-modeling / game-animation / game-vfx / game-ui CLIs | **runs** (`--help` OK) | Not exercised end to end. `validate_glb.py` needs a game-asset brief. |
| colinurbs Khronos validator | **works** | `TEST-B01.raw.glb`: 0 errors, 0 warnings |
| colinurbs Babylon review harness | **works** | 7 views rendered in Chromium (SwiftShader), 0 errors. The views are framed for props; a 72 m building overflows several of them. |
| zurelc scripts | **36/43 work** (`--help`) | See failures below |
| zurelc blender-web-pipeline: `generate_lods`, `optimize_model` | **runs** in Blender 5.3 | Blanket Decimate: unsuitable for crisp architectural facades |
| Unreal plugin hook | **works** | Injects context only inside a `.uproject` tree; silent in this repo |
| Unreal MCP skills | **not executable here** | Needs Unreal Editor with its MCP server running |

### Failures (upstream bugs or missing external software)

| Item | Cause |
|---|---|
| `react-three-fiber/scripts/component_generator.py` | Upstream `SyntaxError` (f-string, line 149). The `/react-three-fiber:component_generator` command fails; the skill text is fine. |
| `playcanvas-engine/scripts/component_builder.py` | Upstream `TypeError: unhashable type: 'dict'` |
| `blender-web-pipeline/scripts/batch_export.py` | Upstream `NameError: argv` (line 13). Its Draco option would also be ignored here, see below. |
| `substance-3d-texturing/scripts/batch_export.py` | Must run inside Adobe Substance 3D Painter (commercial, not installed) |
| `blender-addon-development` packaging (`--command extension`) | Needs the full Blender program |
| Blender glTF Draco / meshopt / KTX2 export | The `bpy` wheel lacks the `bf_intern_*_bridge` libraries, so the exporter **silently ignores** these options. Compression has to happen after export (`gltf-transform` in `tools/gltf`). |

The vendored files are left byte-identical to upstream. I did not patch the bugs above, so updating stays a clean copy. Fixes belong upstream, or in a wrapper if we need them.

## 5. Compatibility: overlaps and which skill to use

There are no name clashes, but several skills cover the same ground. Their descriptions compete when Claude picks one.

| Task | Use | Overlapping (avoid unless specifically needed) | Why |
|---|---|---|---|
| Any Blender work | `blender-core`, which routes to the specialist `blender-*` skills | `blender-web-pipeline:*` | EL4CTEO is written for Blender 5.3 and tested here (86 tests). blender-web-pipeline's scripts are untested upstream (two bugs above) and use naive decimation. |
| Building from references (photos, drawings) | `reference-modeling` gates + `blender-workflow-recipes` | `blender-cinematic-modeling` (instructions only) | reference-modeling has measurable gates (dimensions ±5 %, silhouette IoU ≥ 0.90), which fits the "do not invent" rule |
| Cinematic stills / lookdev | `blender-lighting-lookdev`, `blender-rendering`, `blender-time-of-day`, `blender-cinematic-modeling` | n/a | They complement each other |
| GLB export + optimisation | `blender-export-pipelines` + `threejs-assets` + `tools/gltf` (gltf-transform) | `game-asset-modeling` (game-specific budgets and a brief schema built for another project) | |
| Three.js scene work | the `threejs-*` set (start at `threejs-web`) | `threejs-webgl:threejs-webgl` (pins three 0.160; the project uses 0.170) | cesartevisual's set is version-agnostic and has focused skills (assets, performance, interaction, testing) |
| React Three Fiber | `threejs-r3f` | `react-three-fiber:react-three-fiber` | The project is plain three.js, so neither is needed right now |
| First-person walkthrough | `threejs-interaction` + `threejs-physics` (collision) + `threejs-xr` (VR) | `aframe-webxr`, `babylonjs-engine`, `playcanvas-engine` | Different engines; only use them if we deliberately leave three.js |
| Unreal | `unreal-engine-skills-for-claude-code:unreal-mcp` | n/a | Needs a machine with Unreal Editor |

Other notes:
- **Context cost:** 83 skill descriptions plus 22 agents load into every session (the plugins alone add about 6k tokens). Most zurelc plugins (scroll and animation UI libraries: barba, locomotive, lottie, anime, motion, spring, rive, scroll-reveal, pixi, animated components) are off-topic for 3D architecture. Disable any with `claude plugin disable <name>@yazan-local --scope project` to cut noise.
- **Version targets:** the colinurbs skills mention Blender 4.1–5.1. Their one deprecated call (`m.use_nodes = True`) only runs when a material has no node tree, which never happens in 5.x.
- **Paths:** colinurbs hard-codes `~/.claude/skills/<skill>/...`. `tools/skills/setup.sh` links those helper folders there without a `SKILL.md`, so the paths resolve and nothing is registered twice.

## 6. Dependencies installed

| Dependency | For | How |
|---|---|---|
| `bpy==5.3.0` (Blender as a Python module) in `.venv-blender/` + `blender` command shim | all Blender skills | `tools/blender/setup.sh` |
| Mesa `libegl1 libgl1 libegl-mesa0` (apt) | EEVEE / Workbench / GPU module on CPU | `tools/blender/setup.sh` |
| numpy, scipy, pillow, opencv-python-headless, scikit-image, fonttools (system python3) | colinurbs CLIs and offline helpers | `tools/skills/setup.sh` |
| babylonjs 9.28, babylonjs-loaders, gltf-validator, playwright 1.63 | game-asset-modeling review/validation | `npm ci` in its `tools/`; uses the pre-installed Chromium (no browser download) |
| @gltf-transform/cli 4.5.1, gltf-validator | GLB compression and validation | `tools/gltf` (`npm ci`) |
| three 0.170, fonts | the existing film (unchanged) | root `npm ci` |

## 7. Still needs manual installation (not possible in this container)

| Component | Needed for | Where |
|---|---|---|
| **Unreal Engine 5 Editor** with the Model Context Protocol plugin, run `ModelContextProtocol.StartServer`, then `GenerateClientConfig ClaudeCode` to create `.mcp.json` | all 3 Unreal skills | A Windows/macOS/Linux workstation with a GPU. Then attach that machine to a session, or run Claude Code there. |
| **Full Blender 5.3 application** | add-on packaging; interactive viewport (cinematic skill's WASD exploration, FPS measurement); BlenderMCP live sessions | The user's machine (blender.org; its download host is blocked on this environment's network) |
| **BlenderMCP** (ahujasid/blender-mcp) | live-session workflows in reference-modeling / blender-core (optional: headless works) | The user's machine, next to Blender |
| **Adobe Substance 3D Painter** | `substance-3d-texturing` scripts | Commercial; the user's machine |
| **KTX-Software `toktx`** | KTX2 texture compression via gltf-transform | Not in apt here; download from github.com/KhronosGroup/KTX-Software releases |
| **GPU** | Cycles GPU, real-time viewport, faster renders | Not available in cloud containers; everything here runs on CPU |
| **Photogrammetry (COLMAP)** | dense reconstruction from photos/videos | `pycolmap` 4.2.1 (PyPI) and `colmap` 3.9.1 (apt) are installable here but **not yet installed or tested**. Dense MVS in COLMAP needs CUDA. |
