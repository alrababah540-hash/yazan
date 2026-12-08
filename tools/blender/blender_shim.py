"""`blender` command-line shim over the official `bpy` wheel (Blender as a Python module).

The bpy wheel has no `blender` executable. The Blender skills (.claude/skills/blender-*)
start Blender as `blender -b [file.blend] --factory-startup --python-exit-code 1
(-P script.py | --python-expr CODE) -- args`, so this shim implements exactly that
subset plus simple CLI rendering. Unsupported flags (e.g. `--command extension ...`)
fail loudly with exit code 3 instead of being silently ignored.

Supported:  -b/--background (implicit; always background)   FILE.blend
            --factory-startup (implicit; the wheel never loads user prefs)
            --python-exit-code N   -P/--python FILE   --python-expr CODE
            -o/--render-output PATH   -F/--render-format FMT   -E/--engine ENGINE
            -s/--frame-start N   -e/--frame-end N   -f/--render-frame N   -a/--render-anim
            -v/--version   -- (args after this are left in sys.argv for the script)
"""
import runpy
import sys
import traceback

argv = sys.argv[1:]
if "--" in argv:
    k = argv.index("--")
    pre = argv[:k]
else:
    pre = argv

IGNORED = {"-b", "--background", "--factory-startup", "--disable-autoexec", "-noaudio", "--noaudio", "-y", "--enable-autoexec"}
WITH_VALUE = {"-P", "--python", "--python-expr", "--python-exit-code", "-o", "--render-output", "-F", "--render-format",
              "-E", "--engine", "-s", "--frame-start", "-e", "--frame-end", "-f", "--render-frame", "-t", "--threads"}
blend = None
actions = []          # ordered like real Blender: scripts and renders run in argument order
exit_code = 0
i = 0
if any(a in ("-v", "--version") for a in pre):
    import bpy
    print(f"Blender {bpy.app.version_string} (bpy module via tools/blender/blender_shim.py)")
    sys.exit(0)
while i < len(pre):
    a = pre[i]
    if a in IGNORED:
        i += 1
        continue
    if a in WITH_VALUE:
        if i + 1 >= len(pre):
            print(f"blender-shim: {a} needs a value", file=sys.stderr)
            sys.exit(3)
        v = pre[i + 1]
        if a in ("-P", "--python"):
            actions.append(("script", v))
        elif a == "--python-expr":
            actions.append(("expr", v))
        elif a == "--python-exit-code":
            exit_code = int(v)
        elif a in ("-f", "--render-frame"):
            actions.append(("frame", v))
        else:
            actions.append(("opt", a, v))
        i += 2
        continue
    if a in ("-a", "--render-anim"):
        actions.append(("anim",))
        i += 1
        continue
    if a.endswith(".blend") and blend is None and not actions:
        blend = a
        i += 1
        continue
    print(f"blender-shim: unsupported argument {a!r}. This needs the full Blender application "
          f"(see docs/blender/capability_audit.md).", file=sys.stderr)
    sys.exit(3)

import bpy  # noqa: E402  (import only after argument validation: it takes ~1 s)

if blend:
    bpy.ops.wm.open_mainfile(filepath=blend)
sys.argv = [sys.argv[0]] + argv   # scripts read their own args after "--"


def _apply(flag, v):
    sc = bpy.context.scene
    if flag in ("-s", "--frame-start"):
        sc.frame_start = int(v)
    elif flag in ("-e", "--frame-end"):
        sc.frame_end = int(v)
    elif flag in ("-o", "--render-output"):
        sc.render.filepath = v
    elif flag in ("-F", "--render-format"):
        sc.render.image_settings.file_format = v
    elif flag in ("-E", "--engine"):
        sc.render.engine = v
    elif flag in ("-t", "--threads"):
        sc.render.threads_mode = "FIXED" if int(v) else "AUTO"
        if int(v):
            sc.render.threads = int(v)


try:
    for act in actions:
        if act[0] == "script":
            runpy.run_path(act[1], run_name="__main__")
        elif act[0] == "expr":
            exec(compile(act[1], "<python-expr>", "exec"), {"__name__": "__main__"})
        elif act[0] == "opt":
            _apply(act[1], act[2])
        elif act[0] == "frame":
            sc = bpy.context.scene
            sc.frame_set(int(act[1]))
            base = sc.render.filepath
            sc.render.filepath = sc.render.frame_path(frame=int(act[1]))
            bpy.ops.render.render(write_still=True)
            sc.render.filepath = base
        elif act[0] == "anim":
            bpy.ops.render.render(animation=True)
except SystemExit as e:
    sys.exit(e.code)
except Exception:
    traceback.print_exc()
    sys.exit(exit_code)
