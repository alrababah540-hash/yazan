"""Reconstruction geometry shared by the detect / compare stages and the editor API.

The SITE FRAME turns a structure-from-motion reconstruction (arbitrary position, rotation, scale)
into site-local model units:
    origin  = centre of the model's base plane (the table), z = 0 on that plane, +Z up
    +X      = the table's long axis (principal axis of the base-plane points), +Y = across, right-handed
    scale   = the base plane's long side is calibration.SITE_FRAME_LONG_SIDE (1000) units long
    x_site  = scale * R @ (X_sfm - origin)
+X/+Y are NOT compass directions until an orientation is set (project.json geo.true_north_deg).

Files (tracked, small) in models/reconstruction/:
    site_frame.json   the transform above + fingerprint of the SfM model it belongs to
    cameras.json      registered images: intrinsics, pose in the site frame, view direction group
    points.json       sparse points in the site frame [x, y, z, r, g, b] (rounded)
    detected.json     buildings found automatically = "original reconstruction" (never edited)
"""
import hashlib
import json
import math

import numpy as np

from .calibration import SITE_FRAME_LONG_SIDE

DIR = ("models", "reconstruction")


def rdir(p):
    d = p.path(*DIR)
    d.mkdir(parents=True, exist_ok=True)
    return d


def load(p, name):
    f = p.path(*DIR, name)
    return json.loads(f.read_text()) if f.is_file() else None


def save(p, name, obj):
    (rdir(p) / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False))


# ---------------------------------------------------------------- site frame from an SfM model
def fit_plane(P, cams, tol_frac=0.004, iters=3000, seed=0):
    """RANSAC base plane; normal oriented towards the cameras. Returns (point, normal, inlier mask, tol)."""
    span = np.linalg.norm(np.percentile(P, 90, axis=0) - np.percentile(P, 10, axis=0))
    tol = tol_frac * span
    rng = np.random.default_rng(seed)
    best = (0, None, None)
    for _ in range(iters):
        a, b, c = P[rng.choice(len(P), 3, replace=False)]
        n = np.cross(b - a, c - a)
        ln = np.linalg.norm(n)
        if ln < 1e-12:
            continue
        n /= ln
        k = int((np.abs((P - a) @ n) < tol).sum())
        if k > best[0]:
            best = (k, n, a)
    _, n, a = best
    inl = np.abs((P - a) @ n) < tol
    # least-squares refit on the inliers
    Q = P[inl]
    c = Q.mean(axis=0)
    n2 = np.linalg.svd(Q - c)[2][2]
    if n2 @ n < 0:
        n2 = -n2
    if ((cams - c) @ n2).mean() < 0:
        n2 = -n2
    inl = np.abs((P - c) @ n2) < tol
    return c, n2, inl, tol


def site_frame(P, cams):
    c, n, inl, tol = fit_plane(P, cams)
    Q = P[inl] - c
    Q2 = Q - np.outer(Q @ n, n)                      # projected onto the plane
    ev = np.linalg.svd(Q2 - Q2.mean(axis=0), full_matrices=False)[2]
    x = ev[0] - (ev[0] @ n) * n
    x /= np.linalg.norm(x)
    y = np.cross(n, x)
    R = np.stack([x, y, n])                          # rows: site axes in SfM coordinates
    u, v = Q @ x, Q @ y
    lu, hu = np.percentile(u, [1, 99])
    lv, hv = np.percentile(v, [1, 99])
    origin = c + x * (lu + hu) / 2 + y * (lv + hv) / 2
    s = SITE_FRAME_LONG_SIDE / (hu - lu)
    return {"origin": origin.tolist(), "R": R.tolist(), "scale": float(s), "base_tol_u": float(tol * s),
            "extent_u": [SITE_FRAME_LONG_SIDE, float((hv - lv) * s)], "base_inliers": int(inl.sum()),
            "note": "x_site = scale * R @ (X_sfm - origin); +X = table long axis, +Z up; +X/+Y are not compass directions"}


def to_site(frame, X):
    R, o, s = np.array(frame["R"]), np.array(frame["origin"]), frame["scale"]
    return s * (np.asarray(X) - o) @ R.T


def fingerprint(rec):
    names = sorted(img.name for img in rec.images.values() if img.has_pose)
    return hashlib.sha256(("|".join(names) + f"|{rec.num_points3D()}").encode()).hexdigest()[:16]


def camera_entry(frame, img, cam):
    """Pose in the site frame: x_cam = Rc @ x_site + tc;  pixel = K * distort(x_cam / z)."""
    T = img.cam_from_world()
    Rw, tw = np.array(T.rotation.matrix()), np.array(T.translation)
    R, o, s = np.array(frame["R"]), np.array(frame["origin"]), frame["scale"]
    # X_sfm = R.T @ x_site / s + o   ->   x_cam = Rw @ X_sfm + tw
    Rc = Rw @ R.T / s
    tc = Rw @ o + tw
    # rescale so Rc is a rotation (camera coords then in site units): multiply both by s
    Rc, tc = Rc * s, tc * s
    model = cam.model.name
    pr = list(cam.params)
    if model == "SIMPLE_RADIAL":
        f, cx, cy, k1 = pr
        K = {"fx": f, "fy": f, "cx": cx, "cy": cy, "k1": k1, "k2": 0.0}
    elif model == "RADIAL":
        f, cx, cy, k1, k2 = pr
        K = {"fx": f, "fy": f, "cx": cx, "cy": cy, "k1": k1, "k2": k2}
    elif model == "SIMPLE_PINHOLE":
        f, cx, cy = pr
        K = {"fx": f, "fy": f, "cx": cx, "cy": cy, "k1": 0.0, "k2": 0.0}
    elif model in ("PINHOLE", "OPENCV"):
        K = {"fx": pr[0], "fy": pr[1], "cx": pr[2], "cy": pr[3], "k1": pr[4] if len(pr) > 4 else 0.0, "k2": pr[5] if len(pr) > 5 else 0.0}
    else:
        raise ValueError(f"unsupported camera model {model}")
    centre = -Rc.T @ tc
    look = Rc[2]                                       # optical axis in site coords
    az = math.degrees(math.atan2(-centre[1], -centre[0]))   # direction the camera looks from, towards the origin
    el = math.degrees(math.asin(max(-1.0, min(1.0, -look[2]))))
    return {"name": img.name, "width": cam.width, "height": cam.height, "K": K,
            "R": np.round(Rc, 9).tolist(), "t": np.round(tc, 6).tolist(), "centre": np.round(centre, 3).tolist(),
            "view_azimuth_deg": round(az, 1), "view_elevation_deg": round(el, 1)}


def view_group(az):
    """8 sectors by where the camera stands, in the site frame (+X = table long axis)."""
    names = ["+X end", "+X+Y corner", "+Y side", "-X+Y corner", "-X end", "-X-Y corner", "-Y side", "+X-Y corner"]
    a = (az + 180.0) % 360.0          # az = direction looked along; camera stands opposite
    return names[int(((a + 22.5) % 360) // 45)]


# ---------------------------------------------------------------- projection
def project(cam, X):
    """Site points (N,3) -> pixels (N,2) and depth (N,). Uses the radial distortion of the camera."""
    X = np.asarray(X, dtype=float).reshape(-1, 3)
    R, t, K = np.array(cam["R"]), np.array(cam["t"]), cam["K"]
    Xc = X @ R.T + t
    z = Xc[:, 2]
    with np.errstate(divide="ignore", invalid="ignore"):
        x, y = Xc[:, 0] / z, Xc[:, 1] / z
    r2 = x * x + y * y
    d = 1 + K["k1"] * r2 + K.get("k2", 0.0) * r2 * r2
    return np.stack([K["fx"] * x * d + K["cx"], K["fy"] * y * d + K["cy"]], axis=1), z


# ---------------------------------------------------------------- building geometry in the site frame
def _rot(pts, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(x * c - y * s, x * s + y * c) for x, y in pts]


def fval(f, default=None):
    return f["value"] if isinstance(f, dict) and "value" in f else default


def masses_of(spec):
    """Normalise a building spec to a list of masses: {footprint, base, height, twist_deg, top_scale} (local coords)."""
    out = []
    if spec.get("masses"):
        for m in spec["masses"]:
            out.append({"id": m.get("id", ""), "footprint": fval(m["footprint"]), "base": fval(m.get("base"), 0.0),
                        "height": fval(m["height"]), "twist_deg": fval(m.get("twist_deg"), 0.0), "top_scale": fval(m.get("top_scale"), 1.0)})
        return out
    z = 0.0
    for key in ("podium", "tower"):
        sec = spec.get(key)
        if not sec:
            continue
        h = fval(sec.get("height"))
        if h is None:
            h = fval(sec.get("floors"), 1) * fval(sec.get("floor_height"), 3.0)
        out.append({"id": key, "footprint": fval(sec["footprint"]), "base": z, "height": h, "twist_deg": 0.0, "top_scale": 1.0})
        z += h
    return out


def world_masses(entry, spec):
    """Masses of one building placed on the site (footprints in site coordinates)."""
    x0, y0 = fval(entry["position"])
    rot = fval(entry.get("rotation_deg"), 0.0)
    gl = fval(entry.get("ground_level"), 0.0)
    out = []
    for m in masses_of(spec):
        fp = [(x + x0, y + y0) for x, y in _rot(m["footprint"], rot)]
        out.append({**m, "footprint": fp, "base": m["base"] + gl})
    return out


def mass_rings(m, segments=None):
    """Horizontal rings (list of (z, [(x,y),...])) of a mass, applying twist and taper about its centroid."""
    fp = m["footprint"]
    cx = sum(p[0] for p in fp) / len(fp)
    cy = sum(p[1] for p in fp) / len(fp)
    tw, ts = m.get("twist_deg", 0.0) or 0.0, m.get("top_scale", 1.0) or 1.0
    n = segments or (max(1, int(abs(tw) / 2) + 1) if (tw or ts != 1.0) else 1)
    rings = []
    for i in range(n + 1):
        f = i / n
        sc = 1 + (ts - 1) * f
        loc = _rot([((x - cx) * sc, (y - cy) * sc) for x, y in fp], tw * f)
        rings.append((m["base"] + m["height"] * f, [(x + cx, y + cy) for x, y in loc]))
    return rings
