// Geometry editor: select buildings, edit footprints / heights / position / rotation, check them against the
// footage (live reprojection onto the source frames), switch between the original reconstruction and the
// corrected geometry, save corrections (each save is logged server-side in docs/geometry_log.jsonl).
// Plain DOM + canvas; user text is set with textContent only.
const $ = (s) => document.querySelector(s);
const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); for (const k of kids) e.append(k); return e; };
const SLUG = new URLSearchParams(location.search).get('project');
const STATUSES = ['confirmed', 'measured', 'estimated', 'conceptual', 'placeholder'];
const RANK = { placeholder: 0, conceptual: 1, estimated: 2, measured: 3, confirmed: 4 };
const COL = { confirmed: '#2e9e5b', measured: '#2f6fd1', estimated: '#e3a21a', conceptual: '#8e5cc4', placeholder: '#c9473d' };
const clone = (o) => JSON.parse(JSON.stringify(o));

let D = null;                 // editor data from the API
let B = new Map();            // id -> {entry, spec} working copies (corrected layer)
let saved = new Map();        // id -> JSON string of last saved state (dirty check)
let recon = new Map();        // id -> world masses of the original reconstruction
let sel = null, selMass = 0;
let ortho = null;
const imgCache = new Map();
const view = { cx: 0, cy: 0, k: 1 };
const cv = $('#plan'), ctx = cv.getContext('2d');

async function api(path, opts = {}) {
  const r = await fetch('/api/projects/' + encodeURIComponent(SLUG) + path, { headers: { 'Content-Type': 'application/json' }, ...opts });
  const b = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(b.error || r.statusText);
  return b;
}

// ---------------------------------------------------------------- geometry (same rules as studio/core/reconstruction.py)
const fv = (f, d) => (f && typeof f === 'object' && 'value' in f) ? f.value : d;
const rot = (pts, deg) => { const a = deg * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); return pts.map(([x, y]) => [x * c - y * s, x * s + y * c]); };
function toMasses(spec) {                       // legacy podium/tower specs -> masses (keeps the facts)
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
function worldMasses(entry, spec) {
  const [x0, y0] = fv(entry.position, [0, 0]), r = fv(entry.rotation_deg, 0), gl = fv(entry.ground_level, 0);
  return (spec.masses || []).map((m) => ({
    fp: rot(fv(m.footprint, []), r).map(([x, y]) => [x + x0, y + y0]), base: fv(m.base, 0) + gl, height: fv(m.height, 0),
    twist: fv(m.twist_deg, 0) || 0, top: fv(m.top_scale, 1) || 1,
  }));
}
function rings(m, segs) {
  const n = segs || ((m.twist || m.top !== 1) ? Math.max(1, Math.floor(Math.abs(m.twist) / 6) + 1) : 1);
  const cx = m.fp.reduce((a, p) => a + p[0], 0) / m.fp.length, cy = m.fp.reduce((a, p) => a + p[1], 0) / m.fp.length;
  const out = [];
  for (let i = 0; i <= n; i++) {
    const f = i / n, sc = 1 + (m.top - 1) * f;
    out.push([m.base + m.height * f, rot(m.fp.map(([x, y]) => [(x - cx) * sc, (y - cy) * sc]), m.twist * f).map(([x, y]) => [x + cx, y + cy])]);
  }
  return out;
}
function faces(m) {
  const R = rings(m), n = m.fp.length, out = [];
  for (let k = 0; k < R.length - 1; k++) {
    const [z0, r0] = R[k], [z1, r1] = R[k + 1];
    for (let i = 0; i < n; i++) { const j = (i + 1) % n; out.push([[...r0[i], z0], [...r0[j], z0], [...r1[j], z1], [...r1[i], z1]]); }
  }
  const [zt, rt] = R[R.length - 1];
  out.push(rt.map((p) => [...p, zt]));
  return out;
}
function project(cam, X) {
  const R = cam.R, t = cam.t, K = cam.K;
  const xc = R[0][0] * X[0] + R[0][1] * X[1] + R[0][2] * X[2] + t[0];
  const yc = R[1][0] * X[0] + R[1][1] * X[1] + R[1][2] * X[2] + t[1];
  const zc = R[2][0] * X[0] + R[2][1] * X[1] + R[2][2] * X[2] + t[2];
  const x = xc / zc, y = yc / zc, r2 = x * x + y * y, d = 1 + K.k1 * r2 + (K.k2 || 0) * r2 * r2;
  return [K.fx * x * d + K.cx, K.fy * y * d + K.cy, zc];
}
function inPoly(p, poly) {
  let c = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if ((yi > p[1]) !== (yj > p[1]) && p[0] < (xj - xi) * (p[1] - yi) / (yj - yi) + xi) c = !c;
  }
  return c;
}
function weakest(entry, spec) {
  const sts = [];
  const walk = (n) => { if (n && typeof n === 'object') { if ('value' in n && 'status' in n) sts.push(n.status); else Object.values(n).forEach(walk); } };
  walk(spec); walk({ p: entry.position, r: entry.rotation_deg });
  return sts.reduce((a, s) => (RANK[s] < RANK[a] ? s : a), 'confirmed');
}

// ---------------------------------------------------------------- plan view
const S = (x, y) => [cv.width / 2 + (x - view.cx) * view.k, cv.height / 2 - (y - view.cy) * view.k];
const W = (sx, sy) => [view.cx + (sx - cv.width / 2) / view.k, view.cy - (sy - cv.height / 2) / view.k];
function fit() {
  const [ex, ey] = D.site_frame ? D.site_frame.extent_u : [1000, 600];
  view.cx = 0; view.cy = 0; view.k = Math.min(cv.width / (ex * 1.05), cv.height / (ey * 1.1));
  draw();
}
function resize() {
  const r = cv.getBoundingClientRect(), dpr = Math.min(devicePixelRatio || 1, 2);
  cv.width = r.width * dpr; cv.height = r.height * dpr;
}
function layer() { return document.querySelector('input[name=layer]:checked').value; }
function pathPoly(pts) { ctx.beginPath(); pts.forEach(([x, y], i) => { const [a, b] = S(x, y); i ? ctx.lineTo(a, b) : ctx.moveTo(a, b); }); ctx.closePath(); }
function draw() {
  if (!D) return;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = '#1a1c20'; ctx.fillRect(0, 0, cv.width, cv.height);
  if ($('#showOrtho').checked && ortho && D.ortho) {
    const [x0, y0, x1, y1] = D.ortho.bounds_u, [a, b] = S(x0, y1), [c, d] = S(x1, y0);
    ctx.globalAlpha = 0.9; ctx.drawImage(ortho, a, b, c - a, d - b); ctx.globalAlpha = 1;
  }
  if ($('#showPoints').checked) {
    const top = 250;
    for (const [x, y, z] of D.points) {
      const t = Math.max(0, Math.min(1, z / top)), [a, b] = S(x, y);
      ctx.fillStyle = `rgb(${40 + 215 * t},${90 + 120 * (1 - Math.abs(t - 0.5) * 2)},${255 * (1 - t)})`;
      ctx.fillRect(a - 1, b - 1, 2, 2);
    }
  }
  if ($('#showCand').checked) {
    ctx.setLineDash([4, 4]); ctx.strokeStyle = '#ff66cc'; ctx.lineWidth = 1;
    for (const c of D.candidates) { pathPoly(c.footprint_rect); ctx.stroke(); }
    ctx.setLineDash([]);
  }
  const L = layer();
  if (L !== 'corrected') {
    ctx.setLineDash([6, 4]); ctx.lineWidth = 1.5; ctx.strokeStyle = '#7fe3ff';
    for (const [id, ms] of recon) for (const m of ms) { pathPoly(m.fp); ctx.stroke(); }
    ctx.setLineDash([]);
  }
  if (L !== 'reconstruction') {
    const order = [...B.keys()].sort((a, b) => topOf(a) - topOf(b));
    for (const id of order) {
      const { entry, spec } = B.get(id), st = weakest(entry, spec), ms = worldMasses(entry, spec);
      ms.forEach((m, i) => {
        pathPoly(m.fp); ctx.fillStyle = COL[st] + '55'; ctx.fill();
        ctx.lineWidth = id === sel ? 2.5 : 1.2; ctx.strokeStyle = id === sel ? (i === selMass ? '#ffd400' : '#ffe98a') : '#ffffff'; ctx.stroke();
        if (m.twist || m.top !== 1) { const R = rings(m); ctx.setLineDash([3, 3]); pathPoly(R[R.length - 1][1]); ctx.stroke(); ctx.setLineDash([]); }
      });
    }
  }
  if ($('#showLabels').checked && L !== 'reconstruction') {
    ctx.font = `${Math.round(11 * Math.min(devicePixelRatio || 1, 2))}px system-ui`; ctx.textAlign = 'center';
    for (const [id, { entry, spec }] of B) {
      const ms = worldMasses(entry, spec); if (!ms.length) continue;
      const fp = ms[0].fp, cx = fp.reduce((a, p) => a + p[0], 0) / fp.length, cy = fp.reduce((a, p) => a + p[1], 0) / fp.length;
      const [a, b] = S(cx, cy);
      ctx.fillStyle = '#000a'; const t = id; const w = ctx.measureText(t).width + 6; ctx.fillRect(a - w / 2, b - 8, w, 15);
      ctx.fillStyle = '#fff'; ctx.fillText(t, a, b + 4);
    }
  }
  if (sel && L !== 'reconstruction' && B.has(sel)) drawHandles();
  if (mpts.length) {
    ctx.strokeStyle = '#00ff9c'; ctx.fillStyle = '#00ff9c'; ctx.lineWidth = 2; ctx.beginPath();
    mpts.forEach(([x, y], i) => { const [a, b] = S(x, y); i ? ctx.lineTo(a, b) : ctx.moveTo(a, b); ctx.fillRect(a - 3, b - 3, 6, 6); });
    ctx.stroke();
  }
}
function topOf(id) { const { entry, spec } = B.get(id); return Math.max(0, ...worldMasses(entry, spec).map((m) => m.base + m.height)); }
function handles() {
  const { entry, spec } = B.get(sel), m = worldMasses(entry, spec)[selMass];
  if (!m) return { verts: [], rotH: null };
  const [x0, y0] = fv(entry.position, [0, 0]);
  const ext = Math.max(...m.fp.map(([x, y]) => Math.hypot(x - x0, y - y0)));
  const a = fv(entry.rotation_deg, 0) * Math.PI / 180 + Math.PI / 2;
  return { verts: m.fp, rotH: [x0 + Math.cos(a) * (ext + 14 / view.k), y0 + Math.sin(a) * (ext + 14 / view.k)], centre: [x0, y0] };
}
function drawHandles() {
  const h = handles();
  ctx.fillStyle = '#fff'; ctx.strokeStyle = '#000';
  for (const [x, y] of h.verts) { const [a, b] = S(x, y); ctx.fillRect(a - 4, b - 4, 8, 8); ctx.strokeRect(a - 4, b - 4, 8, 8); }
  if (h.rotH) {
    const [a, b] = S(...h.rotH), [c, d] = S(...h.centre);
    ctx.strokeStyle = '#ffd400'; ctx.beginPath(); ctx.moveTo(c, d); ctx.lineTo(a, b); ctx.stroke();
    ctx.beginPath(); ctx.arc(a, b, 6, 0, Math.PI * 2); ctx.fillStyle = '#ffd400'; ctx.fill();
  }
}

// ---------------------------------------------------------------- interaction
let drag = null;
let measuring = false, mpts = [];
$('#measure').addEventListener('click', () => {
  measuring = !measuring; mpts = []; $('#measure').setAttribute('aria-pressed', measuring);
  $('#measure').textContent = measuring ? 'Measuring: click 2 points' : 'Measure'; draw();
});
function measureText() {
  if (mpts.length < 2) return '';
  const d = Math.hypot(mpts[1][0] - mpts[0][0], mpts[1][1] - mpts[0][1]);
  const m = D.calibration.status === 'calibrated' ? ` = ${(d * D.calibration.metres_per_unit).toFixed(1)} m` : ' (uncalibrated)';
  return `${d.toFixed(1)} u${m}  ·  from (${mpts[0].map(r1)}) to (${mpts[1].map(r1)})`;
}
const pointers = new Map();
cv.addEventListener('pointerdown', (e) => {
  cv.setPointerCapture(e.pointerId);
  const r = cv.getBoundingClientRect(), dpr = cv.width / r.width, sx = (e.clientX - r.left) * dpr, sy = (e.clientY - r.top) * dpr;
  pointers.set(e.pointerId, [sx, sy]);
  if (pointers.size === 2) { const [p, q] = [...pointers.values()]; drag = { mode: 'pinch', d0: Math.hypot(p[0] - q[0], p[1] - q[1]), k0: view.k }; return; }
  const w = W(sx, sy), tol = 8 / view.k;
  if (measuring) { mpts = mpts.length >= 2 ? [w] : [...mpts, w]; $('#mres').textContent = measureText(); draw(); return; }
  if (sel && B.has(sel) && layer() !== 'reconstruction') {
    const h = handles();
    if (h.rotH && Math.hypot(w[0] - h.rotH[0], w[1] - h.rotH[1]) < tol * 1.3) {
      drag = { mode: 'rotate', a0: Math.atan2(w[1] - h.centre[1], w[0] - h.centre[0]), r0: fv(B.get(sel).entry.rotation_deg, 0), c: h.centre }; return;
    }
    const vi = h.verts.findIndex(([x, y]) => Math.hypot(w[0] - x, w[1] - y) < tol);
    if (vi >= 0) {
      if (e.altKey) { removeVertex(vi); return; }
      drag = { mode: 'vertex', i: vi }; return;
    }
    if (e.shiftKey) { addVertex(w); return; }
  }
  const hit = pick(w);
  if (hit) {
    if (hit.id !== sel) select(hit.id, hit.mass);
    else if (hit.mass !== selMass) { selMass = hit.mass; renderProps(); }
    drag = { mode: 'move', w0: w, p0: [...fv(B.get(sel).entry.position)] };
  } else drag = { mode: 'pan', s0: [sx, sy], c0: [view.cx, view.cy] };
  draw();
});
cv.addEventListener('pointermove', (e) => {
  if (!drag) return;
  const r = cv.getBoundingClientRect(), dpr = cv.width / r.width, sx = (e.clientX - r.left) * dpr, sy = (e.clientY - r.top) * dpr;
  pointers.set(e.pointerId, [sx, sy]);
  const w = W(sx, sy);
  if (drag.mode === 'pinch' && pointers.size === 2) { const [p, q] = [...pointers.values()]; view.k = drag.k0 * Math.hypot(p[0] - q[0], p[1] - q[1]) / drag.d0; }
  else if (drag.mode === 'pan') { view.cx = drag.c0[0] - (sx - drag.s0[0]) / view.k; view.cy = drag.c0[1] + (sy - drag.s0[1]) / view.k; }
  else if (drag.mode === 'move') { setFact(B.get(sel).entry, 'position', [r1(drag.p0[0] + w[0] - drag.w0[0]), r1(drag.p0[1] + w[1] - drag.w0[1])]); changed(); }
  else if (drag.mode === 'rotate') {
    const a = Math.atan2(w[1] - drag.c[1], w[0] - drag.c[0]);
    setFact(B.get(sel).entry, 'rotation_deg', r1(drag.r0 + (a - drag.a0) * 180 / Math.PI)); changed();
  } else if (drag.mode === 'vertex') {
    const m = B.get(sel).spec.masses[selMass], fp = clone(fv(m.footprint));
    fp[drag.i] = toLocal(w).map(r1); setFact(m, 'footprint', fp); changed();
  }
  draw();
});
const endDrag = (e) => { pointers.delete(e.pointerId); if (pointers.size < 2 && drag?.mode === 'pinch') drag = null; else if (!pointers.size) drag = null; };
cv.addEventListener('pointerup', endDrag); cv.addEventListener('pointercancel', endDrag);
cv.addEventListener('wheel', (e) => {
  e.preventDefault();
  const r = cv.getBoundingClientRect(), dpr = cv.width / r.width, sx = (e.clientX - r.left) * dpr, sy = (e.clientY - r.top) * dpr;
  const w = W(sx, sy); view.k *= Math.exp(-e.deltaY * 0.0015);
  const w2 = W(sx, sy); view.cx += w[0] - w2[0]; view.cy += w[1] - w2[1]; draw();
}, { passive: false });
const r1 = (v) => Math.round(v * 10) / 10;
function toLocal([x, y]) { const { entry } = B.get(sel), [x0, y0] = fv(entry.position, [0, 0]); return rot([[x - x0, y - y0]], -fv(entry.rotation_deg, 0))[0]; }
function pick(w) {
  let best = null;
  if (layer() === 'reconstruction') return null;
  for (const [id, { entry, spec }] of B) {
    worldMasses(entry, spec).forEach((m, i) => {
      if (inPoly(w, m.fp) && (!best || m.base + m.height > best.top || (id === sel && best.id !== sel))) best = { id, mass: i, top: m.base + m.height };
    });
  }
  return best;
}
function addVertex(w) {
  const m = B.get(sel).spec.masses[selMass], fp = clone(fv(m.footprint)), lw = toLocal(w);
  let bi = 0, bd = Infinity;
  for (let i = 0; i < fp.length; i++) {
    const a = fp[i], b = fp[(i + 1) % fp.length], dx = b[0] - a[0], dy = b[1] - a[1];
    const t = Math.max(0, Math.min(1, ((lw[0] - a[0]) * dx + (lw[1] - a[1]) * dy) / (dx * dx + dy * dy || 1)));
    const d = Math.hypot(a[0] + t * dx - lw[0], a[1] + t * dy - lw[1]);
    if (d < bd) { bd = d; bi = i; }
  }
  fp.splice(bi + 1, 0, lw.map(r1)); setFact(m, 'footprint', fp); changed(); draw();
}
function removeVertex(i) {
  const m = B.get(sel).spec.masses[selMass], fp = clone(fv(m.footprint));
  if (fp.length <= 3) return;
  fp.splice(i, 1); setFact(m, 'footprint', fp); changed(); draw();
}
function setFact(obj, key, value) {
  const f = obj[key] && typeof obj[key] === 'object' ? obj[key] : { status: 'estimated' };
  obj[key] = { ...f, value, note: 'manually corrected in the editor' + (f.note && !/manually corrected/.test(f.note) ? '; was: ' + f.note : '') };
}

// ---------------------------------------------------------------- side panel
function renderList() {
  const ul = $('#blist'); ul.replaceChildren();
  const groups = {};
  for (const [id, { entry }] of B) (groups[entry.group || 'ungrouped'] ||= []).push(id);
  for (const g of Object.keys(groups).sort()) {
    ul.append(el('li', { className: 'g', textContent: g }));
    for (const id of groups[g].sort()) {
      const { entry, spec } = B.get(id), st = weakest(entry, spec);
      const dirty = JSON.stringify(B.get(id)) !== saved.get(id);
      const li = el('li', {}, el('span', {}, el('i', { className: 'dot', style: `background:${COL[st]}` }), `${id}${entry.name ? ' · ' + entry.name : ''}${dirty ? ' •' : ''}`),
        el('span', { className: 'muted', textContent: `${spec.completeness || ''}` }));
      if (id === sel) li.classList.add('on');
      li.addEventListener('click', () => { select(id, 0); centreOn(id); });
      ul.append(li);
    }
  }
  $('#nb').textContent = `(${B.size}; ${D.units === 'model_units' ? 'model units' : 'm'})`;
}
function centreOn(id) { const { entry } = B.get(id); [view.cx, view.cy] = fv(entry.position); draw(); }
function select(id, mass = 0) { sel = id; selMass = mass; renderProps(); renderList(); draw(); renderFrames(); }
function statusSelect(value, onchange) {
  const s = el('select'); for (const st of STATUSES) s.append(el('option', { value: st, textContent: st, selected: st === value }));
  s.addEventListener('change', () => onchange(s.value)); return s;
}
function numInput(value, onchange, step = 0.5) {
  const i = el('input', { type: 'number', step, value: value ?? '' });
  i.addEventListener('change', () => { if (i.value !== '') onchange(parseFloat(i.value)); }); return i;
}
function renderProps() {
  if (!sel || !B.has(sel)) { $('#propcard').hidden = true; $('#framecard').hidden = true; return; }
  const { entry, spec } = B.get(sel);
  $('#propcard').hidden = false; $('#framecard').hidden = false;
  $('#bid').textContent = sel;
  const st = weakest(entry, spec);
  $('#bstatus').textContent = st; $('#bstatus').style.background = COL[st] + '33';
  $('#bname').value = entry.name || ''; $('#bgroup').value = entry.group || '';
  $('#bnamest').replaceChildren(...['none', ...STATUSES].map((s) => el('option', { value: s, textContent: s, selected: (entry.name_status || 'none') === s })));
  $('#bcomp').value = spec.completeness || 'partial';
  const [x, y] = fv(entry.position, [0, 0]);
  $('#px').value = x; $('#py').value = y; $('#rot').value = fv(entry.rotation_deg, 0);
  $('#pst').replaceChildren(...STATUSES.map((s) => el('option', { value: s, textContent: s, selected: entry.position.status === s })));
  const box = $('#masses'); box.replaceChildren();
  spec.masses.forEach((m, i) => {
    const d = el('div', { className: 'mass' + (i === selMass ? ' on' : '') });
    const del = el('button', { className: 'ghost', textContent: 'remove' });
    del.addEventListener('click', (e) => { e.stopPropagation(); if (spec.masses.length > 1) { spec.masses.splice(i, 1); selMass = 0; changed(); renderProps(); draw(); } });
    d.append(el('div', { className: 'mh' }, el('b', { textContent: `${m.id || 'M' + (i + 1)}${m.role ? ' · ' + m.role : ''}` }),
      el('span', { className: 'muted', textContent: `${fv(m.footprint, []).length} corners` }), del));
    const row = el('div', { className: 'row' });
    const fld = (label, key, def, step) => row.append(el('label', {}, label, numInput(fv(m[key], def), (v) => { setFact(m, key, v); changed(); draw(); }, step)));
    fld('base', 'base', 0); fld('height', 'height', 0); fld('twist°', 'twist_deg', 0, 1); fld('top scale', 'top_scale', 1, 0.01);
    const row2 = el('div', { className: 'row' });
    for (const key of ['footprint', 'height', 'twist_deg']) {
      if (!m[key]) continue;
      row2.append(el('label', {}, key.replace('_deg', '') + ' status', statusSelect(m[key].status, (s) => { m[key].status = s; changed(); draw(); renderProps(); })));
    }
    d.append(row, row2);
    d.addEventListener('click', () => { if (selMass !== i) { selMass = i; renderProps(); draw(); } });
    box.append(d);
  });
  $('#evidence').textContent = JSON.stringify({ evidence: spec.evidence, notes: spec.notes, origin: entry.origin }, null, 1);
  const h = D.history.filter((r) => r.building === sel).slice(-8).reverse();
  $('#hist').replaceChildren(...h.map((r) => el('div', { textContent: `${r.t.slice(0, 16).replace('T', ' ')} · ${r.who} · ${r.action}: ${r.note || ''}` })));
  $('#saveMsg').textContent = JSON.stringify(B.get(sel)) !== saved.get(sel) ? 'Unsaved changes.' : '';
  $('#reset').disabled = !recon.has(sel);
}
$('#bname').addEventListener('change', (e) => { B.get(sel).entry.name = e.target.value; changed(); });
$('#bgroup').addEventListener('change', (e) => { B.get(sel).entry.group = e.target.value; changed(); });
$('#bnamest').addEventListener('change', (e) => { B.get(sel).entry.name_status = e.target.value; changed(); });
$('#bcomp').addEventListener('change', (e) => { B.get(sel).spec.completeness = e.target.value; changed(); });
for (const [id, key] of [['#px', 0], ['#py', 1]]) {
  $(id).addEventListener('change', (e) => { const p = [...fv(B.get(sel).entry.position)]; p[key] = parseFloat(e.target.value); setFact(B.get(sel).entry, 'position', p); changed(); draw(); });
}
$('#rot').addEventListener('change', (e) => { setFact(B.get(sel).entry, 'rotation_deg', parseFloat(e.target.value)); changed(); draw(); });
$('#pst').addEventListener('change', (e) => { const en = B.get(sel).entry; en.position.status = e.target.value; if (en.rotation_deg) en.rotation_deg.status = e.target.value; changed(); renderProps(); draw(); });
$('#addmass').addEventListener('click', () => {
  const { spec } = B.get(sel), last = spec.masses[spec.masses.length - 1];
  spec.masses.push({ id: 'M' + (spec.masses.length + 1), role: 'added', footprint: clone(last.footprint),
    base: { value: fv(last.base, 0) + fv(last.height, 0), status: 'estimated' }, height: { value: 20, status: 'placeholder', note: 'added in the editor' } });
  selMass = spec.masses.length - 1; changed(); renderProps(); draw();
});

let frameTimer = null;
function changed() {
  renderList();
  $('#saveMsg').textContent = 'Unsaved changes.';
  clearTimeout(frameTimer); frameTimer = setTimeout(renderFrames, 120);
}

$('#save').addEventListener('click', async () => {
  const { entry, spec } = B.get(sel);
  try {
    await api('/geometry/' + encodeURIComponent(sel), { method: 'PUT', body: JSON.stringify({ site_entry: entry, spec, note: $('#note').value }) });
    $('#note').value = '';
    await load(sel);
    $('#saveMsg').textContent = 'Saved (logged in docs/geometry_log.jsonl). Re-run build to update the 3D model.';
  } catch (e) { $('#saveMsg').textContent = 'Not saved: ' + e.message; }
});
$('#revert').addEventListener('click', () => { const s = saved.get(sel); if (s) { B.set(sel, JSON.parse(s)); renderProps(); renderList(); draw(); renderFrames(); } });
$('#reset').addEventListener('click', async () => {
  if (!confirm(`Reset ${sel} to the original reconstruction? The current version stays in the log.`)) return;
  try { await api(`/geometry/${encodeURIComponent(sel)}/reset`, { method: 'POST' }); await load(sel); } catch (e) { $('#saveMsg').textContent = e.message; }
});

$('#remove').addEventListener('click', async () => {
  const note = $('#note').value.trim();
  if (!note) { $('#saveMsg').textContent = 'Write a change note first (why is this not a building?).'; return; }
  if (!confirm(`Remove ${sel}? Its spec is kept in buildings/removed/ and the change is logged.`)) return;
  try { await api(`/geometry/${encodeURIComponent(sel)}?note=${encodeURIComponent(note)}`, { method: 'DELETE' }); $('#note').value = ''; sel = null; $('#propcard').hidden = true; $('#framecard').hidden = true; await load(null); } catch (e) { $('#saveMsg').textContent = e.message; }
});

// ---------------------------------------------------------------- source frames with live reprojection
function loadImg(src) {
  if (!imgCache.has(src)) imgCache.set(src, new Promise((res) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => res(null); i.src = src; }));
  return imgCache.get(src);
}
function visibility(cam, ms) {
  let ok = 0, n = 0;
  for (const m of ms) for (const [z, ring] of rings(m, 2)) for (const [x, y] of ring) {
    const [u, v, d] = project(cam, [x, y, z]); n++;
    if (d > 0 && u >= 0 && u < cam.width && v >= 0 && v < cam.height) ok++;
  }
  return n ? ok / n : 0;
}
function bestCams(id, count = 6) {
  const { entry, spec } = B.get(id), ms = worldMasses(entry, spec);
  const vis = D.cameras.map((c) => [visibility(c, ms), c]).filter(([f]) => f >= 0.6).sort((a, b) => b[0] - a[0] || a[1].name.localeCompare(b[1].name));
  const pick = [];
  for (const [, c] of vis) {
    if (pick.every((q) => Math.abs(((c.view_azimuth_deg - q.view_azimuth_deg + 540) % 360) - 180) > 18)) pick.push(c);
    if (pick.length === count) break;
  }
  return pick;
}
async function drawFrame(canvas, cam, hiId) {
  const img = await loadImg(`/projects/${SLUG}/${cam.image}`);
  if (!img) return;
  canvas.width = img.width; canvas.height = img.height;
  const g = canvas.getContext('2d'), s = cam.image_scale;
  g.drawImage(img, 0, 0);
  const polys = [];
  for (const [id, { entry, spec }] of B) {
    const st = weakest(entry, spec);
    for (const m of worldMasses(entry, spec)) for (const f of faces(m)) {
      const P = f.map((X) => project(cam, X));
      if (P.some((q) => q[2] <= 0)) continue;
      polys.push([P.reduce((a, q) => a + q[2], 0) / P.length, id, st, P]);
    }
  }
  polys.sort((a, b) => b[0] - a[0]);
  for (const [, id, st, P] of polys) {
    g.beginPath(); P.forEach(([u, v], i) => (i ? g.lineTo(u * s, v * s) : g.moveTo(u * s, v * s))); g.closePath();
    g.fillStyle = id === hiId ? 'rgba(255,212,0,0.33)' : COL[st] + '30'; g.fill();
    g.strokeStyle = id === hiId ? '#ffd400' : 'rgba(255,255,255,0.7)'; g.lineWidth = id === hiId ? 1.6 : 0.8; g.stroke();
  }
}
async function renderFrames() {
  if (!sel || !B.has(sel)) return;
  const box = $('#frames'); box.replaceChildren();
  const cams = bestCams(sel);
  if (!cams.length) box.append(el('p', { className: 'muted', textContent: 'No registered frame sees this building fully.' }));
  for (const c of cams) {
    const canvas = el('canvas');
    const fig = el('figure', {}, canvas, el('figcaption', { textContent: `${c.source} · ${c.view_group}` }));
    fig.addEventListener('click', async () => { await drawFrame($('#bigc'), c, sel); $('#bigcap').textContent = `${c.source} (${c.name})`; $('#big').showModal(); });
    box.append(fig);
    drawFrame(canvas, c, sel);
  }
}
$('#bigclose').addEventListener('click', () => $('#big').close());

// ---------------------------------------------------------------- load
async function load(keepSel) {
  D = await api('/geometry');
  B = new Map(); saved = new Map(); recon = new Map();
  for (const c of D.corrected) { const b = { entry: c.entry, spec: c.spec }; toMasses(b.spec); B.set(c.entry.id, b); saved.set(c.entry.id, JSON.stringify(b)); }
  for (const r of D.reconstruction) recon.set(r.id, r.masses.map((m) => ({ fp: m.footprint, base: m.base, height: m.height, twist: m.twist_deg || 0, top: m.top_scale || 1 })));
  const u = $('#units');
  u.textContent = D.describe; u.className = 'badge ' + (D.units === 'model_units' && D.calibration.status !== 'calibrated' ? 'warn' : 'ok');
  if (D.ortho && !ortho) { ortho = await loadImg(`/projects/${SLUG}/${D.ortho.image}?v=${Date.now()}`); }
  renderList();
  if (keepSel && B.has(keepSel)) select(keepSel, Math.min(selMass, B.get(keepSel).spec.masses.length - 1)); else draw();
}
document.querySelectorAll('.tools input').forEach((i) => i.addEventListener('change', draw));
$('#fit').addEventListener('click', fit);
addEventListener('resize', () => { resize(); draw(); });
addEventListener('beforeunload', (e) => { if ([...B.keys()].some((id) => JSON.stringify(B.get(id)) !== saved.get(id))) { e.preventDefault(); e.returnValue = ''; } });

(async () => {
  if (!SLUG) { $('#ptitle').textContent = 'no project (open from the dashboard)'; return; }
  resize();
  const p = await fetch('/api/projects/' + encodeURIComponent(SLUG)).then((r) => r.json());
  $('#ptitle').textContent = `${p.name}: geometry editor`;
  document.title = `${p.name} · geometry editor`;
  await load();
  fit();
  window.__editor = { ready: true, select, buildings: () => [...B.keys()], fit, draw };
})();
