"""Unreal Engine scene (photoreal real-time, Lumen). Not runnable in this environment.

Needs a workstation with Unreal Engine 5.x (Windows, or Linux with a GPU) and, for agent control, the
Unreal MCP plugin (skill: unreal-engine-skills-for-claude-code:unreal-mcp). The hand-off is the same
models/site.raw.glb / export/site.glb used by the web viewer: import via Interchange (glTF), keep
1 unit = 1 cm (glTF metres are converted on import), and the provenance extras arrive as asset
user data. This stage only reports availability until such a machine is connected.
"""
import os
import shutil

TITLE = "Unreal Engine scene (needs an Unreal workstation)"
REQUIRES = ["export"]


def available(p):
    editor = os.environ.get("UNREAL_EDITOR_CMD") or shutil.which("UnrealEditor-Cmd") or shutil.which("UnrealEditor")
    if not editor:
        return False, "Unreal Engine not installed here; run on an Unreal workstation (set UNREAL_EDITOR_CMD)"
    return False, f"Unreal found at {editor}, but the import automation is not implemented yet"


def run(p, progress):
    raise NotImplementedError("Unreal stage is not implemented yet")
