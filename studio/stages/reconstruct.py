"""PROTOTYPE: structure-from-motion of the physical scale model (pycolmap / COLMAP, CPU).

Inputs:  sources/model_photos/* images  +  work/frames/<video>/*.jpg (from the frames stage)
Outputs: work/sfm/sparse/0/ (COLMAP model: cameras, images, points3D)
         work/sfm/points.ply   sparse point cloud (for reference in Blender: File > Import > PLY)
         work/sfm/report.json  registered images, points, mean reprojection error, track length
         work/sfm/table_frame.json  the model's base plane (RANSAC) and in-plane axes
         renders/sfm_plan_height.png, sfm_plan_color.png  top-down plan of the cloud on that plane
             (coloured by height above the base / by point colour): the basis for tracing footprints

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
    # links, not copies: originals stay untouched in sources/. One subfolder per camera: all frames of a video
    # share intrinsics (CameraMode.PER_FOLDER); each still photo gets its own folder, since photos can differ
    # in zoom/size (a single shared camera for mixed sizes breaks the solve).
    for i, src in enumerate(imgs):
        sub = src.parent.name if src.parent.parent.name == "frames" else f"photo_{src.stem}"
        (imdir / sub).mkdir(exist_ok=True)
        (imdir / sub / f"{i:05d}_{src.name}").symlink_to(src)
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
    progress(0.9, "base plane + plan views")
    plan = plan_views(p, rec, work)
    report = {
        "status": "prototype: arbitrary frame and scale; not yet aligned to the masterplan",
        "plan": plan,
        "registered": sorted(img.name for img in rec.images.values() if img.has_pose),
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


def plan_views(p, rec, work):
    """Find the model's base plane (largest plane, RANSAC) and render top-down plan images of the cloud.

    Units are SfM model units (arbitrary scale). Points below the base (reflections in glossy water/glass)
    and the outer 1 % in each direction are dropped from the images.
    """
    import numpy as np
    from PIL import Image, ImageDraw
    P = np.array([q.xyz for q in rec.points3D.values()])
    C = np.array([q.color for q in rec.points3D.values()])
    cams = np.array([img.projection_center() for img in rec.images.values() if img.has_pose])
    span = np.linalg.norm(np.percentile(P, 90, axis=0) - np.percentile(P, 10, axis=0))
    tol = 0.004 * span
    rng = np.random.default_rng(0)
    best = (0, None, None)
    for _ in range(3000):
        a, b, c = P[rng.choice(len(P), 3, replace=False)]
        nrm = np.cross(b - a, c - a)
        ln = np.linalg.norm(nrm)
        if ln < 1e-12:
            continue
        nrm = nrm / ln
        k = int((np.abs((P - a) @ nrm) < tol).sum())
        if k > best[0]:
            best = (k, nrm, a)
    k, nrm, a = best
    if ((cams - a) @ nrm).mean() < 0:            # normal points to the side the cameras are on (up)
        nrm = -nrm
    u = np.cross(nrm, [1.0, 0, 0]) if abs(nrm[0]) < 0.9 else np.cross(nrm, [0, 1.0, 0])
    u /= np.linalg.norm(u)
    v = np.cross(nrm, u)
    h, X, Y = (P - a) @ nrm, (P - a) @ u, (P - a) @ v
    m = h > -tol
    lx, hx = np.percentile(X[m], [1, 99])
    ly, hy = np.percentile(Y[m], [1, 99])
    m &= (X > lx) & (X < hx) & (Y > ly) & (Y < hy)
    X, Y, H, Cc = X[m], Y[m], h[m], C[m]
    top = float(np.percentile(H, 99.5)) or 1.0
    W = 1600
    sc = (W - 40) / (hx - lx)
    Hpx = int((hy - ly) * sc) + 40
    order = np.argsort(H)
    out = {}
    for mode in ("height", "color"):
        im = Image.new("RGB", (W, Hpx), (18, 18, 22))
        d = ImageDraw.Draw(im)
        for i in order:
            x, y = 20 + (X[i] - lx) * sc, 20 + (hy - Y[i]) * sc
            if mode == "height":
                t = min(max(H[i] / top, 0), 1)
                col = (int(40 + 215 * t), int(90 + 120 * (1 - abs(t - .5) * 2)), int(255 * (1 - t)))
            else:
                col = tuple(int(c) for c in Cc[i])
            d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=col)
        dst = p.path("renders", f"sfm_plan_{mode}.png")
        dst.parent.mkdir(exist_ok=True)
        im.save(dst)
        out[mode] = f"renders/sfm_plan_{mode}.png"
    frame = {"origin": a.tolist(), "normal": nrm.tolist(), "u": u.tolist(), "v": v.tolist(), "inlier_tol": tol,
             "base_inliers": k, "points_total": len(P), "extent_u": float(hx - lx), "extent_v": float(hy - ly),
             "height_p99_5": top, "units": "SfM model units (arbitrary scale)"}
    (work / "table_frame.json").write_text(json.dumps(frame, indent=1))
    return {"images": out, "base_inliers": k, "extent_model_units": [round(float(hx - lx), 3), round(float(hy - ly), 3)],
            "aspect_ratio": round(float((hx - lx) / (hy - ly)), 3)}
