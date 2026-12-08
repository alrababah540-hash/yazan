"""PROTOTYPE: structure-from-motion of the physical scale model (pycolmap / COLMAP, CPU).

Inputs:  sources/model_photos/* images  +  work/frames/<video>/*.jpg (from the frames stage)
Outputs: work/sfm/sparse/0/ (COLMAP model: cameras, images, points3D)
         work/sfm/points.ply   sparse point cloud (for reference in Blender: File > Import > PLY)
         work/sfm/report.json  registered images, points, mean reprojection error, track length

What this gives you: camera poses + a sparse point cloud of the physical model, in an ARBITRARY
coordinate frame and scale. It does NOT produce building geometry and does not change site.json.
Turning it into facts needs (not implemented yet):
  1. scale: a known distance on the model (or a masterplan dimension) x project model_scale (e.g. 1:500)
  2. alignment: >= 3 control points matched to masterplan coordinates (similarity transform)
  3. measurement: read positions/heights off the aligned cloud -> facts with status "measured" + tolerance_m
"""
import json
import shutil

from ..core.sources import Sources

TITLE = "Reconstruct scale model (SfM, prototype)"
REQUIRES = []
MIN_IMAGES = 8
MAX_IMAGES = 400


def _pycolmap():
    try:
        import pycolmap
        return pycolmap
    except ImportError:
        return None


def _images(p):
    imgs = [p.path(f["path"]) for f in Sources(p).files("model_photos", kind="image")]
    fr = p.path("work", "frames")
    if fr.is_dir():
        imgs += sorted(fr.glob("*/*.jpg"))
    return imgs


def available(p):
    if _pycolmap() is None:
        return False, "pycolmap not installed (pip install pycolmap)"
    n = len(_images(p))
    if n < MIN_IMAGES:
        return False, f"needs >= {MIN_IMAGES} model photos or extracted video frames (have {n}; run frames first for videos)"
    return True, ""


def run(p, progress):
    pycolmap = _pycolmap()
    pycolmap.logging.minloglevel = 2              # COLMAP INFO logging is per-image and very verbose
    imgs = _images(p)
    if len(imgs) > MAX_IMAGES:                     # keep CPU matching tractable: even subsample
        step = len(imgs) / MAX_IMAGES
        imgs = [imgs[int(i * step)] for i in range(MAX_IMAGES)]
    work = p.path("work", "sfm")
    if work.exists():
        shutil.rmtree(work)
    imdir = work / "images"
    imdir.mkdir(parents=True)
    for i, src in enumerate(imgs):                 # links, not copies: originals stay untouched in sources/
        (imdir / f"{i:05d}_{src.parent.name}_{src.name}").symlink_to(src)
    db = work / "database.db"
    progress(0.05, f"features ({len(imgs)} images)")
    ext = pycolmap.FeatureExtractionOptions()
    ext.max_image_size = 1600
    pycolmap.extract_features(db, imdir, camera_mode=pycolmap.CameraMode.PER_FOLDER, extraction_options=ext, device=pycolmap.Device.cpu)
    progress(0.35, "matching")
    pycolmap.match_exhaustive(db, device=pycolmap.Device.cpu)
    progress(0.6, "incremental mapping")
    sparse = work / "sparse"
    sparse.mkdir()
    recs = pycolmap.incremental_mapping(db, imdir, sparse)
    if not recs:
        raise RuntimeError("SfM registered no model: too few overlapping, textured views (orbit the model with 60-80% overlap)")
    best_id, rec = max(recs.items(), key=lambda kv: kv[1].num_reg_images())
    rec.export_PLY(str(work / "points.ply"))
    report = {
        "status": "prototype: arbitrary frame and scale; not yet aligned to the masterplan",
        "images_input": len(imgs), "models": len(recs), "best_model": int(best_id),
        "registered_images": rec.num_reg_images(), "points3D": rec.num_points3D(),
        "mean_reprojection_error_px": round(rec.compute_mean_reprojection_error(), 3),
        "mean_track_length": round(rec.compute_mean_track_length(), 2),
        "cameras": rec.num_cameras(),
        "outputs": [f"work/sfm/sparse/{best_id}", "work/sfm/points.ply", "work/sfm/report.json"],
        "next_steps": ["scale from a known model dimension x model_scale", "align to masterplan control points",
                       "measure building positions/heights -> facts with status 'measured' and tolerance_m"],
    }
    (work / "report.json").write_text(json.dumps(report, indent=1))
    return report
