"""Extract sharp key frames from physical-model videos (input for reconstruction / reference matching).

For each video in sources/model_videos: sample FPS frames per second (project.json "pipeline": {"frames_fps": N}
overrides the default: short or fast videos reconstruct better with more frames) with ffmpeg, score each frame's
sharpness (variance of the Laplacian), drop blurred frames (score < 35 % of the video's median), drop
near-duplicates of the previous kept frame (64-bit difference hash within DUP_BITS bits: the camera
did not move), and write work/frames/<video-stem>/f_00001.jpg + frames.json. The original is only read.
"""
import json
import shutil
import subprocess
from pathlib import Path

from ..core.sources import Sources

TITLE = "Extract key frames from model videos"
REQUIRES = []
FPS = 2
DUP_BITS = 4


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


def dhash(path):
    """64-bit difference hash: robust to small exposure changes, changes when the view moves."""
    import cv2
    g = cv2.resize(cv2.imread(str(path), cv2.IMREAD_GRAYSCALE), (9, 8), interpolation=cv2.INTER_AREA)
    bits = (g[:, 1:] > g[:, :-1]).flatten()
    return int("".join("1" if b else "0" for b in bits), 2)


def fps(p):
    v = (p.config.get("pipeline") or {}).get("frames_fps", FPS)
    if not 0.2 <= float(v) <= 15:
        raise ValueError("pipeline.frames_fps must be between 0.2 and 15")
    return float(v)


def run(p, progress):
    vids = Sources(p).files("model_videos")
    rate = fps(p)
    out = {}
    for k, v in enumerate(vids):
        src = p.path(v["path"])
        dst = p.path("work", "frames", Path(v["path"]).stem)
        if dst.exists():
            shutil.rmtree(dst)
        dst.mkdir(parents=True)
        progress(k / len(vids), f"extracting {src.name}")
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-vf", f"fps={rate:g}", "-q:v", "2", str(dst / "f_%05d.jpg")], check=True)
        frames = sorted(dst.glob("f_*.jpg"))
        scores = {f.name: _sharpness(f) for f in frames}
        med = sorted(scores.values())[len(scores) // 2] if scores else 0
        kept, dropped, dups, last = [], [], [], None
        for f in frames:
            if scores[f.name] < 0.35 * med:
                dropped.append(f.name)
                continue
            h = dhash(f)
            if last is not None and bin(h ^ last).count("1") <= DUP_BITS:
                dups.append(f.name)
                continue
            kept.append(f.name)
            last = h
        for name in dropped + dups:
            (dst / name).unlink()
        (dst / "frames.json").write_text(json.dumps({"video": v["path"], "sha256": v["sha256"], "fps": rate,
                                                     "kept": kept, "dropped_blurred": dropped, "dropped_duplicate": dups,
                                                     "time_s": {n: round((int(n[2:7]) - 0.5) / rate, 2) for n in kept},
                                                     "sharpness": {k2: round(s, 1) for k2, s in scores.items()}}, indent=1))
        out[v["path"]] = {"frames": len(kept), "dropped_blurred": len(dropped), "dropped_duplicate": len(dups), "dir": str(dst.relative_to(p.root))}
    return {"videos": out}
