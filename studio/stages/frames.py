"""Extract sharp key frames from physical-model videos (input for reconstruction / reference matching).

For each video in sources/model_videos: sample `fps` frames per second with ffmpeg, score each frame's
sharpness (variance of the Laplacian), drop blurred frames (score < 35 % of the video's median), and
write work/frames/<video-stem>/f_00001.jpg + frames.json. The original video is only read.
"""
import json
import shutil
import subprocess
from pathlib import Path

from ..core.sources import Sources

TITLE = "Extract key frames from model videos"
REQUIRES = []
FPS = 2


def available(p):
    if not shutil.which("ffmpeg"):
        return False, "ffmpeg not installed"
    if not Sources(p).files("model_videos"):
        return False, "no videos in sources/model_videos"
    return True, ""


def _sharpness(path):
    import cv2
    g = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    return float(cv2.Laplacian(g, cv2.CV_64F).var())


def run(p, progress):
    vids = Sources(p).files("model_videos")
    out = {}
    for k, v in enumerate(vids):
        src = p.path(v["path"])
        dst = p.path("work", "frames", Path(v["path"]).stem)
        if dst.exists():
            shutil.rmtree(dst)
        dst.mkdir(parents=True)
        progress(k / len(vids), f"extracting {src.name}")
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-vf", f"fps={FPS}", "-q:v", "2", str(dst / "f_%05d.jpg")], check=True)
        frames = sorted(dst.glob("f_*.jpg"))
        scores = {f.name: _sharpness(f) for f in frames}
        med = sorted(scores.values())[len(scores) // 2] if scores else 0
        kept, dropped = [], []
        for f in frames:
            (kept if scores[f.name] >= 0.35 * med else dropped).append(f.name)
        for name in dropped:
            (dst / name).unlink()
        (dst / "frames.json").write_text(json.dumps({"video": v["path"], "sha256": v["sha256"], "fps": FPS,
                                                     "kept": kept, "dropped_blurred": dropped,
                                                     "sharpness": {k2: round(s, 1) for k2, s in scores.items()}}, indent=1))
        out[v["path"]] = {"frames": len(kept), "dropped_blurred": len(dropped), "dir": str(dst.relative_to(p.root))}
    return {"videos": out}
