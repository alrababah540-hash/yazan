"""Cinematic fly-through video: the viewer's deterministic renderAt(t) path, frame by frame, into H.264.

Length, fps, size and orbit come from scenes/walkthrough.json ("cinematic"). Rendered with SwiftShader
(CPU) so it works without a GPU; this is a preview-grade real-time render, not a path-traced one.
Photoreal renders are a separate (future) Blender Cycles / Unreal stage.
"""
import shutil
import subprocess

from ..core.capture import capture, tools_missing

TITLE = "Cinematic fly-through video (real-time render)"
REQUIRES = ["export"]


def available(p):
    why = tools_missing()
    if why:
        return False, why
    if not shutil.which("ffmpeg"):
        return False, "ffmpeg not found"
    if not p.path("export", "site.glb").is_file():
        return False, "no export/site.glb yet (run export)"
    return True, ""


def run(p, progress):
    out = p.path("videos", "flythrough.mp4")
    out.parent.mkdir(exist_ok=True)
    res = capture(p, "video", out, progress=progress)
    if res["console_errors"]:
        raise RuntimeError(f"viewer console errors: {res['console_errors'][:3]}")
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                            "stream=width,height,nb_read_frames,codec_name", "-of", "json", str(out)], capture_output=True, text=True)
    import json
    st = json.loads(probe.stdout)["streams"][0]
    return {"outputs": ["videos/flythrough.mp4"], "frames": int(st["nb_read_frames"]), "size": f"{st['width']}x{st['height']}",
            "codec": st["codec_name"], "fps": res["fps"], "render_s": round(res["render_s"], 1), "bytes": out.stat().st_size}
