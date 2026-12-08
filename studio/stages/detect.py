"""Site frame, orthophoto and building candidates from the SfM reconstruction (model units, uncalibrated).

Inputs:  work/sfm/sparse/<best> (reconstruct stage), extracted frames, model photos
Outputs (tracked, small):  models/reconstruction/site_frame.json, cameras.json, points.json, detected.json
Outputs (regenerated):     renders/ortho.jpg (+ models/reconstruction/ortho.json: its extent),
                           renders/views/<camera>.jpg (frames/photos for the editor and comparisons),
                           renders/detected_plan.png

* The site frame is computed once. If one exists from a DIFFERENT reconstruction and geometry has been
  traced in it, the stage stops instead of moving everything: re-register first (docs/studio/ROADMAP.md).
* detected.json is the "original reconstruction" layer. It is machine output and is never edited by hand;
  corrections go to site.json + buildings/*.json (see studio/core/geometry.py), with a log.
* Candidates come from clusters of points standing above the base plane. Glass/acrylic towers give few
  points, so the detector misses some buildings and under-reads heights: every candidate is `estimated`
  until it is checked against frames.
"""
import json
import shutil

from ..core import reconstruction as R
from ..core.calibration import SITE_FRAME_LONG_SIDE

TITLE = "Site frame, orthophoto and building candidates (model units)"
REQUIRES = ["reconstruct"]
ORTHO_PPU = 2.0          # orthophoto pixels per model unit (1000 u table -> 2000 px)
VIEW_PX = 960            # long edge of the per-camera images in renders/views
GRID = 3.0               # u, detection grid
MIN_HEIGHT = 20.0        # u above the base plane to count as "building" (trees and low podiums stay below)
MIN_CELL_POINTS = 2      # a grid cell is occupied with at least this many high points (isolated noise is ignored)
MIN_POINTS = 25


def _model(p):
    sp = p.path("work", "sfm", "sparse")
    if not sp.is_dir():
        return None
    rep = p.path("work", "sfm", "report.json")
    best = json.loads(rep.read_text()).get("best_model", 0) if rep.is_file() else 0
    d = sp / str(best)
    return d if (d / "images.bin").is_file() or (d / "images.txt").is_file() else None


def available(p):
    try:
        import pycolmap  # noqa: F401
        import cv2  # noqa: F401
    except ImportError:
        return False, "pycolmap and opencv are needed"
    if _model(p) is None:
        return False, "no SfM model yet (run reconstruct)"
    return True, ""


def _image_path(p, name):
    """SfM image name (subfolder/00012_f_00001.jpg) -> (path on disk, source id)."""
    sub, fn = name.split("/", 1)
    orig = fn.split("_", 1)[1]
    fj = p.path("work", "frames", sub, "frames.json")
    if fj.is_file():
        meta = json.loads(fj.read_text())
        t = meta.get("time_s", {}).get(orig)
        vid = meta["video"][len("sources/"):]
        return p.path("work", "frames", sub, orig), f"{vid}#t={t}" if t is not None else vid
    from ..core.sources import Sources
    for f in Sources(p).files("model_photos"):
        if f["path"].endswith("/" + orig):
            return p.path(f["path"]), f["path"][len("sources/"):]
    raise FileNotFoundError(name)


def run(p, progress):
    import cv2
    import numpy as np
    import pycolmap
    rec = pycolmap.Reconstruction(str(_model(p)))
    fp = R.fingerprint(rec)
    P = np.array([q.xyz for q in rec.points3D.values()])
    C = np.array([q.color for q in rec.points3D.values()])
    imgs = [img for img in rec.images.values() if img.has_pose]
    cams_sfm = np.array([img.projection_center() for img in imgs])

    progress(0.05, "site frame")
    old = R.load(p, "site_frame.json")
    if old and old.get("fingerprint") != fp:
        from ..core.geometry import traced_ids
        if traced_ids(p):
            raise RuntimeError("the reconstruction changed since geometry was traced in the old site frame "
                               f"({old.get('fingerprint')} -> {fp}); restore the old work/sfm or re-register the traced geometry first")
    if old and old.get("fingerprint") == fp:
        frame = old
    else:
        frame = {**R.site_frame(P, cams_sfm), "fingerprint": fp, "sfm_model": str(_model(p).relative_to(p.root))}
        R.save(p, "site_frame.json", frame)

    progress(0.15, "cameras")
    views = p.path("renders", "views")
    if views.exists():
        shutil.rmtree(views)
    views.mkdir(parents=True)
    cams = []
    for img in sorted(imgs, key=lambda i: i.name):
        e = R.camera_entry(frame, img, rec.cameras[img.camera_id])
        path, sid = _image_path(p, img.name)
        e["source"] = sid
        e["kind"] = "video_frame" if "#t=" in sid else "photo"
        e["view_group"] = R.view_group(e["view_azimuth_deg"])
        key = img.name.replace("/", "__")
        im = cv2.imread(str(path))
        sc = VIEW_PX / max(im.shape[:2])
        cv2.imwrite(str(views / key), cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 85])
        e["image"] = f"renders/views/{key}"
        e["image_scale"] = round(sc, 6)
        e["_path"] = str(path)
        cams.append(e)

    X = R.to_site(frame, P)
    keep = X[:, 2] > -2 * frame["base_tol_u"]
    pts = np.hstack([np.round(X[keep], 1), C[keep]]).tolist()
    R.save(p, "points.json", {"units": "u", "count": len(pts), "columns": ["x", "y", "z", "r", "g", "b"], "points": pts})

    progress(0.3, "orthophoto")
    ortho = _ortho(p, cams, frame)
    R.save(p, "cameras.json", {"units": "u", "fingerprint": fp, "cameras": [{k: v for k, v in c.items() if k != "_path"} for c in cams]})

    progress(0.7, "land and water")
    land = _landcover(p, ortho, frame)

    progress(0.75, "building candidates")
    det = _detect(X[keep], frame)
    R.save(p, "detected.json", {"units": "u", "fingerprint": fp, "method": "clusters of SfM points above the base plane",
                                "params": {"grid_u": GRID, "min_height_u": MIN_HEIGHT, "min_cell_points": MIN_CELL_POINTS, "min_points": MIN_POINTS},
                                "status_note": "estimated: sparse points under-represent glass towers; check against frames",
                                "buildings": det})
    _plan_png(p, X[keep], C[keep], det, frame)
    groups = {}
    for c in cams:
        groups[c["view_group"]] = groups.get(c["view_group"], 0) + 1
    return {"site_frame": {"extent_u": frame["extent_u"], "fingerprint": fp}, "cameras": len(cams), "view_groups": groups,
            "points": len(pts), "candidates": len(det), "ortho": ortho, "land_parts": len(land["land"]), "water_bodies": len(land["pools"]),
            "outputs": ["models/reconstruction/site_frame.json", "models/reconstruction/cameras.json", "models/reconstruction/points.json",
                        "models/reconstruction/detected.json", "models/reconstruction/landcover.json", "renders/ortho.jpg",
                        "renders/detected_plan.png"]}


def _ortho(p, cams, frame):
    """Top-down image of the model table: every frame mapped onto the base plane (z = 0) by its homography;
    each plan pixel takes the most vertical view. Buildings lean (they are not on the plane): use it for the
    ground (roads, water, beach), not for building outlines."""
    import cv2
    import numpy as np
    ex, ey = frame["extent_u"]
    x0, y1 = -ex / 2 - 20, ey / 2 + 20
    W, H = int((ex + 40) * ORTHO_PPU), int((ey + 40) * ORTHO_PPU)
    A = np.array([[1 / ORTHO_PPU, 0, x0 + 0.5 / ORTHO_PPU], [0, -1 / ORTHO_PPU, y1 - 0.5 / ORTHO_PPU], [0, 0, 1]])
    jj, ii = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    gx, gy = x0 + (jj + 0.5) / ORTHO_PPU, y1 - (ii + 0.5) / ORTHO_PPU
    best_w = np.zeros((H, W), np.float32)
    out = np.zeros((H, W, 3), np.uint8)
    for c in cams:
        im = cv2.imread(c["_path"])
        K = c["K"]
        Km = np.array([[K["fx"], 0, K["cx"]], [0, K["fy"], K["cy"]], [0, 0, 1]])
        im = cv2.undistort(im, Km, np.array([K["k1"], K.get("k2", 0.0), 0, 0]))
        Rc, t = np.array(c["R"]), np.array(c["t"])
        Hm = Km @ np.column_stack([Rc[:, 0], Rc[:, 1], t]) @ A
        warped = cv2.warpPerspective(im, Hm, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderValue=(0, 0, 0))
        valid = cv2.warpPerspective(np.full(im.shape[:2], 255, np.uint8), Hm, (W, H), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP) > 0
        cx, cy, cz = c["centre"]
        d = np.sqrt((cx - gx) ** 2 + (cy - gy) ** 2 + cz ** 2)
        w = (cz / d) ** 4 * (1.0 if c["kind"] == "video_frame" else 0.6)      # photos: strong depth-of-field blur
        w = np.where(valid & (cz > 0), w, 0).astype(np.float32)
        m = w > best_w
        best_w[m] = w[m]
        out[m] = warped[m]
    dst = p.path("renders", "ortho.jpg")
    cv2.imwrite(str(dst), out, [cv2.IMWRITE_JPEG_QUALITY, 88])
    info = {"image": "renders/ortho.jpg", "bounds_u": [x0, y1 - H / ORTHO_PPU, x0 + W / ORTHO_PPU, y1], "px_per_u": ORTHO_PPU,
            "coverage": round(float((best_w > 0).mean()), 3),
            "note": "base-plane orthophoto; buildings lean away from the views and are not true footprints"}
    R.save(p, "ortho.json", info)
    return info


def _landcover(p, info, frame):
    """Land / water outlines from the orthophoto: the model's water is a saturated blue/cyan, and both lie on the
    base plane, so the orthophoto is metrically right there (unlike for buildings). Polygons in site units."""
    import cv2
    import numpy as np
    im = cv2.imread(str(p.path(info["image"])))
    k = info["px_per_u"]
    bx0, by0, bx1, by1 = info["bounds_u"]
    ex, ey = frame["extent_u"]
    tx = lambda c: [[round(bx0 + (x + 0.5) / k, 1), round(by1 - (y + 0.5) / k, 1)] for x, y in c.reshape(-1, 2)]  # noqa: E731
    table = np.zeros(im.shape[:2], np.uint8)
    cv2.rectangle(table, (int((-ex / 2 - bx0) * k), int((by1 - ey / 2) * k)), (int((ex / 2 - bx0) * k), int((by1 + ey / 2) * k)), 255, -1)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    h, sat, v = cv2.split(hsv)
    water = (((h > 80) & (h < 112) & (sat > 60) & (v > 60)).astype(np.uint8) * 255) & table
    water = cv2.morphologyEx(water, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    water = cv2.morphologyEx(water, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(water)
    total = float(table.sum() / 255)
    sea = np.zeros_like(water)
    pools = []
    for i in range(1, n):
        a = stats[i, cv2.CC_STAT_AREA] / total
        comp = (lab == i).astype(np.uint8) * 255
        if a > 0.01:
            sea |= comp
        elif a > 0.0004:
            cs, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            c = cv2.approxPolyDP(max(cs, key=cv2.contourArea), 1.0 * k, True)
            if len(c) >= 3:
                pools.append({"outline": tx(c), "area_u2": round(float(stats[i, cv2.CC_STAT_AREA] / k / k), 1)})
    land = cv2.morphologyEx(table & ~sea, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    cs, _ = cv2.findContours(land, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    parts = []
    for c in sorted(cs, key=cv2.contourArea, reverse=True):
        if cv2.contourArea(c) / total < 0.002:
            continue
        a = cv2.approxPolyDP(c, 1.5 * k, True)
        parts.append({"outline": tx(a), "area_u2": round(float(cv2.contourArea(c) / k / k), 1)})
    out = {"units": "u", "method": "orthophoto colour segmentation (water = saturated blue/cyan) within the base-plane extent",
           "tolerance_u": round(2.0, 1), "table_rect": [[-ex / 2, -ey / 2], [ex / 2, -ey / 2], [ex / 2, ey / 2], [-ex / 2, ey / 2]],
           "land": parts, "pools": sorted(pools, key=lambda q: -q["area_u2"]),
           "note": "outlines follow the model's painted water; light, shallow-water paint near beaches can read as land"}
    R.save(p, "landcover.json", out)
    return out


def _detect(X, frame):
    import cv2
    import numpy as np
    from scipy import ndimage
    ex, ey = frame["extent_u"]
    x0, y0 = -ex / 2 - 20, -ey / 2 - 20
    nx, ny = int((ex + 40) / GRID) + 1, int((ey + 40) / GRID) + 1
    hi = X[:, 2] > MIN_HEIGHT
    Xh = X[hi]
    gi = np.clip(((Xh[:, 0] - x0) / GRID).astype(int), 0, nx - 1)
    gj = np.clip(((Xh[:, 1] - y0) / GRID).astype(int), 0, ny - 1)
    occ = np.zeros((ny, nx), np.int32)
    np.add.at(occ, (gj, gi), 1)
    lab, n = ndimage.label(occ >= MIN_CELL_POINTS, structure=np.ones((3, 3)))   # 8-connected, no closing: keeps neighbours apart
    out = []
    for k in range(1, n + 1):
        sel = lab[gj, gi] == k
        if sel.sum() < MIN_POINTS:
            continue
        Q = Xh[sel]
        rect = cv2.minAreaRect(Q[:, :2].astype(np.float32))
        box = cv2.boxPoints(rect).tolist()
        hull = cv2.convexHull(Q[:, :2].astype(np.float32)).reshape(-1, 2).tolist()
        h = float(np.percentile(Q[:, 2], 97))
        out.append({"footprint_rect": [[round(a, 1), round(b, 1)] for a, b in box],
                    "footprint_hull": [[round(a, 1), round(b, 1)] for a, b in hull],
                    "centre": [round(float(rect[0][0]), 1), round(float(rect[0][1]), 1)],
                    "size": [round(float(rect[1][0]), 1), round(float(rect[1][1]), 1)], "angle_deg": round(float(rect[2]), 1),
                    "height": round(h, 1), "points": int(sel.sum()),
                    "height_points": int((Q[:, 2] > 0.8 * h).sum())})
    out.sort(key=lambda d: (d["centre"][0], d["centre"][1]))
    for i, d in enumerate(out):
        d["id"] = f"D{i + 1:02d}"
    return out


def _plan_png(p, X, C, det, frame):
    from PIL import Image, ImageDraw
    import numpy as np
    ex, ey = frame["extent_u"]
    s = 1.6
    W, H = int((ex + 40) * s), int((ey + 40) * s)
    tx = lambda x, y: ((x + ex / 2 + 20) * s, (ey / 2 + 20 - y) * s)   # noqa: E731
    im = Image.new("RGB", (W, H), (18, 18, 22))
    d = ImageDraw.Draw(im)
    top = max(1.0, float(np.percentile(X[:, 2], 99.5)))
    for i in np.argsort(X[:, 2]):
        x, y = tx(X[i, 0], X[i, 1])
        t = min(max(X[i, 2] / top, 0), 1)
        d.rectangle([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill=(int(40 + 215 * t), int(90 + 120 * (1 - abs(t - .5) * 2)), int(255 * (1 - t))))
    for b in det:
        d.polygon([tx(*q) for q in b["footprint_rect"]], outline=(255, 255, 255))
        x, y = tx(*b["centre"])
        d.text((x + 3, y + 3), f"{b['id']} h{b['height']:.0f}", fill=(255, 255, 0))
    d.text((8, 8), "detected candidates (model units, uncalibrated; +X = table long axis)", fill=(220, 220, 220))
    im.save(p.path("renders", "detected_plan.png"))
