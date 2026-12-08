// Shared massing geometry for the editor and the viewer (same rules as studio/core/reconstruction.py):
// facts -> masses -> world footprints -> rings (twist/taper) -> faces; and the source-camera projection.
// Coordinates are the site frame (x, y horizontal, z up), in the project's units.
export const fv = (f, d) => (f && typeof f === 'object' && 'value' in f) ? f.value : d;
export const rot = (pts, deg) => { const a = deg * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); return pts.map(([x, y]) => [x * c - y * s, x * s + y * c]); };
export function toMasses(spec) {                       // legacy podium/tower specs -> masses (keeps the facts)
  if (spec.masses) return;
  const ms = []; let z = 0;
  for (const key of ['podium', 'tower']) {
    const sec = spec[key]; if (!sec) continue;
    const h = sec.height ? sec.height : { value: fv(sec.floors, 1) * fv(sec.floor_height, 3), status: 'estimated', note: 'floors x floor height' };
    ms.push({ id: key, role: key, footprint: sec.footprint, base: { value: z, status: h.status, source: h.source }, height: h });
    z += fv(h, 0);
    delete spec[key];
  }
  spec.masses = ms;
}
export function worldMasses(entry, spec) {
  const [x0, y0] = fv(entry.position, [0, 0]), r = fv(entry.rotation_deg, 0), gl = fv(entry.ground_level, 0);
  return (spec.masses || []).map((m) => ({
    fp: rot(fv(m.footprint, []), r).map(([x, y]) => [x + x0, y + y0]), base: fv(m.base, 0) + gl, height: fv(m.height, 0),
    twist: fv(m.twist_deg, 0) || 0, top: fv(m.top_scale, 1) || 1,
  }));
}
export function rings(m, segs) {
  const n = segs || ((m.twist || m.top !== 1) ? Math.max(1, Math.floor(Math.abs(m.twist) / 2) + 1) : 1);
  const cx = m.fp.reduce((a, p) => a + p[0], 0) / m.fp.length, cy = m.fp.reduce((a, p) => a + p[1], 0) / m.fp.length;
  const out = [];
  for (let i = 0; i <= n; i++) {
    const f = i / n, sc = 1 + (m.top - 1) * f;
    out.push([m.base + m.height * f, rot(m.fp.map(([x, y]) => [(x - cx) * sc, (y - cy) * sc]), m.twist * f).map(([x, y]) => [x + cx, y + cy])]);
  }
  return out;
}
export function faces(m) {
  const R = rings(m), n = m.fp.length, out = [];
  for (let k = 0; k < R.length - 1; k++) {
    const [z0, r0] = R[k], [z1, r1] = R[k + 1];
    for (let i = 0; i < n; i++) { const j = (i + 1) % n; out.push([[...r0[i], z0], [...r0[j], z0], [...r1[j], z1], [...r1[i], z1]]); }
  }
  const [zt, rt] = R[R.length - 1];
  out.push(rt.map((p) => [...p, zt]));
  return out;
}
export function project(cam, X) {
  const R = cam.R, t = cam.t, K = cam.K;
  const xc = R[0][0] * X[0] + R[0][1] * X[1] + R[0][2] * X[2] + t[0];
  const yc = R[1][0] * X[0] + R[1][1] * X[1] + R[1][2] * X[2] + t[1];
  const zc = R[2][0] * X[0] + R[2][1] * X[1] + R[2][2] * X[2] + t[2];
  const x = xc / zc, y = yc / zc, r2 = x * x + y * y, d = 1 + K.k1 * r2 + (K.k2 || 0) * r2 * r2;
  return [K.fx * x * d + K.cx, K.fy * y * d + K.cy, zc];
}
