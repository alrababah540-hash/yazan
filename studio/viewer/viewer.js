// Real Estate 3D Studio: interactive viewer.
// Navigation: orbit (mouse/touch), walk (eye level, ground-following, collision), free fly, automatic tour.
// Display: massing, masterplan (plan, groups, outlines, footage orthophoto), provenance (weakest status per element).
// Buildings: list, labels, selection, details from the project's facts (status, completeness, sources, notes).
// Live link to the geometry editor: saved edits (version polling) and unsaved drafts (BroadcastChannel) show
// immediately, built from the same facts with the shared massing code; the GLB is used where it is current.
// Footage comparison: the model drawn from the exact reconstructed camera of any registered source frame.
//
// URL: /viewer/?project=<slug>[&glb=<url>][&mode=orbit|walk|fly|cine][&shade=provenance][&display=masterplan]
//      [&select=<id>][&labels=0|1][&follow=1][&capture=1]
// Static bundle: window.STUDIO_STATIC = { glb, data, base } (set by the bundle's index.html).
// Test/capture hooks: window.__studio (see the end of main()).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { CSS2DRenderer, CSS2DObject } from 'three/addons/renderers/CSS2DRenderer.js';
import { fv, toMasses, worldMasses, rings } from '../web/massing.js';
import { FirstPerson } from './nav.js';
import { poseCamera, rankCameras, siteToThree } from './footage.js';
import { buildSkins } from './skins.js';

const Q = new URLSearchParams(location.search);
const ST = window.STUDIO_STATIC || null;
const SLUG = Q.get('project') || ST?.slug || null;
const CAPTURE = Q.get('capture') === '1';
const GLB = Q.get('glb') || ST?.glb || (SLUG ? `/projects/${SLUG}/export/site.glb` : null);
const DATA_URL = ST?.data || (SLUG ? `/api/projects/${encodeURIComponent(SLUG)}/viewer-data` : null);
const asset = (p) => (ST ? ST.base : `/projects/${SLUG}/`) + p;
const STATUS_COLORS = { confirmed: 0x2e9e5b, measured: 0x2f6fd1, estimated: 0xe3a21a, conceptual: 0x8e5cc4, placeholder: 0xc9473d, symbolic: 0x8a8f98, none: 0xffffff };
const STATUS_ORDER = ['confirmed', 'measured', 'estimated', 'conceptual', 'placeholder'];
const RANKS = { placeholder: 0, conceptual: 1, estimated: 2, measured: 3, confirmed: 4, symbolic: 5, none: 6 };
const GROUP_COLORS = [0x4e79a7, 0xf28e2b, 0x59a14f, 0xb07aa1, 0x76b7b2, 0xedc948, 0xff9da7, 0x9c755f];
const hex = (c) => '#' + c.toString(16).padStart(6, '0');
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const isTouch = matchMedia('(pointer: coarse)').matches;
if (CAPTURE) document.body.classList.add('capture');
const msg = (t) => { const m = $('msg'); m.hidden = !t; m.textContent = t || ''; };

// ---------------------------------------------------------------- renderer / scene
const stage = $('stage'), canvas = $('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: CAPTURE, logarithmicDepthBuffer: true });
renderer.setPixelRatio(CAPTURE ? 1 : Math.min(devicePixelRatio, isTouch ? 1.75 : 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
const BG = new THREE.Color(0xdfe7ef);
scene.background = BG;
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.55;
scene.add(new THREE.HemisphereLight(0xf2f6ff, 0x8a8170, 0.6));
const sun = new THREE.DirectionalLight(0xfff4e0, 2.2);   // fixed illustrative sun; not a solar study
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.03;
scene.add(sun, sun.target);
const camera = new THREE.PerspectiveCamera(45, 1, 0.1, 5000);
const labelRenderer = new CSS2DRenderer();
labelRenderer.domElement.className = 'labels';
stage.appendChild(labelRenderer.domElement);

// ---------------------------------------------------------------- state
let DATA = null;                       // viewer-data (facts, masses, cameras, ortho); null for a bare GLB
const BY = new Map();                  // id -> DATA building
let site = null, bounds = null, size = 100, center = new THREE.Vector3();
let mode = 'orbit', display = 'massing', labelsOn = true, selected = null, savedFog = null;
let detailOn = false;                     // architecture layer (reference detail): separate ARCH_* objects, never pickable
const archB = new Map();
let UNITS = 'm', UNCAL = false, SC = 1;     // SC: data units -> GLB units (metres per u once a model-unit project is calibrated)
let cfg = { eye_height_m: 1.6, walk_speed_mps: 1.4, run_multiplier: 3, start: null,
            cinematic: { seconds: 8, fps: 30, width: 1280, height: 720, orbit_turns: 0.35 } };
const glbB = new Map();                // id -> building root from the GLB
const liveB = new Map();               // id -> building root built here from the facts (edited since the build, or draft)
const buildings = new Map();           // id -> the root currently shown
const drafts = new Map();              // id -> {entry, spec} unsaved draft from the editor
const labels = new Map();              // id -> CSS2DObject
const origMat = new Map();
let pickables = [];
const provMats = {}; for (const [k, c] of Object.entries(STATUS_COLORS)) provMats[k] = new THREE.MeshLambertMaterial({ color: c });
const hiMat = new THREE.MeshLambertMaterial({ color: 0xffd400, emissive: 0x4a3a00 });
const liveMat = new THREE.MeshStandardMaterial({ color: 0xf1eee8, roughness: 0.85 });
const draftMat = new THREE.MeshStandardMaterial({ color: 0xbcd8ff, roughness: 0.7, emissive: 0x0b2350, emissiveIntensity: 0.25 });
const hiddenMat = new THREE.MeshBasicMaterial({ colorWrite: false });     // outline-only: hides faces but still occludes
const edgeMat = new THREE.LineBasicMaterial({ color: 0x1d232b, transparent: true, opacity: 0.55 });
const edgeHiMat = new THREE.LineBasicMaterial({ color: 0xffd400 });
const groupMats = new Map();
let orthoMesh = null;

function statusOf(o) {
  for (let n = o; n; n = n.parent) {
    if (n.userData && n.userData.provenance_status) return { node: n, status: n.userData.symbolic ? 'symbolic' : n.userData.provenance_status };
  }
  return { node: o, status: 'none' };
}
function buildingOf(o) { for (let n = o; n; n = n.parent) if (n.userData && n.userData.building_id && n.name && n.name.startsWith('B_')) return n; return null; }
const visibleDeep = (o) => { for (let n = o; n; n = n.parent) if (!n.visible) return false; return true; };

// ---------------------------------------------------------------- controls
const orbit = new OrbitControls(camera, canvas);
orbit.enableDamping = !CAPTURE;
orbit.dampingFactor = 0.08;
orbit.maxPolarAngle = Math.PI * 0.495;           // stay above ground
orbit.zoomToCursor = true;
const down = new THREE.Raycaster(), across = new THREE.Raycaster();
function groundAt(x, z, fromY) {
  down.set(new THREE.Vector3(x, fromY, z), new THREE.Vector3(0, -1, 0)); down.far = 1e6;
  const h = down.intersectObjects(pickables, false).find((i) => statusOf(i.object).status !== 'symbolic');
  return h ? h.point.y : null;
}
function blocked(pos, dir, dist, feetY) {
  for (const k of [0.3, 0.8]) {
    across.set(new THREE.Vector3(pos.x, feetY + fp.eye * k, pos.z), dir); across.far = dist + fp.eye * 0.22;
    if (across.intersectObjects(pickables, false).length) return true;
  }
  return false;
}
const fp = new FirstPerson(camera, canvas, { groundAt, blocked, onTap: (x, y) => pickAt(x, y), onSpeed: (m) => { $('speed').value = Math.log2(m).toFixed(1); } });
fp.bindTouch($('joy'), $('knob'), $('flyUp'), $('flyDn'));

// ---------------------------------------------------------------- layout
function stageBox() {
  if (CAPTURE) return { x: 0, y: 0, w: cfg.cinematic.width, h: cfg.cinematic.height };
  if (!CMP.on) return { x: 0, y: 0, w: innerWidth, h: innerHeight };
  const cam = CMP.list[CMP.i], bar = $('cmpbar').offsetHeight || 0, top = innerWidth <= 760 ? 50 : 56;
  const aw = innerWidth - 16, ah = innerHeight - top - bar - 20, r = cam.width / cam.height;
  const w = Math.min(aw, ah * r), h = w / r;
  return { x: (innerWidth - w) / 2, y: top + (ah - h) / 2 + 4, w, h };
}
function resize() {
  const b = stageBox();
  Object.assign(stage.style, { left: b.x + 'px', top: b.y + 'px', width: b.w + 'px', height: b.h + 'px', right: 'auto', bottom: 'auto' });
  renderer.setSize(b.w, b.h, false);
  if (CMP.on) { camera.clearViewOffset(); poseCamera(camera, CMP.list[CMP.i], SC); }
  else {
    camera.aspect = b.w / b.h;
    // desktop: centre the picture in the free space between the tool and building panels
    const L = $('tools'), R = $('side'), wide = !CAPTURE && innerWidth > 760;
    const shift = wide ? ((R.offsetWidth ? R.offsetWidth + 12 : 0) - (L.offsetWidth ? L.offsetWidth + 12 : 0)) / 2 : 0;
    if (shift) camera.setViewOffset(b.w, b.h, shift, 0, b.w, b.h); else camera.clearViewOffset();
    camera.updateProjectionMatrix();
  }
  labelRenderer.setSize(b.w, b.h);
}
addEventListener('resize', () => { resize(); if (CMP.on) placeSwipe(); });

// ---------------------------------------------------------------- modes
const HELP = {
  orbit: isTouch ? 'One finger: rotate · two fingers: zoom and pan · tap: select · double-tap ground: walk there'
                 : 'Drag: rotate · right-drag or Shift-drag: pan · wheel: zoom · click: select · double-click ground: walk there',
  walk: isTouch ? 'Left stick: walk · drag: look around · tap: select' : 'WASD / arrows: walk · drag: look · Shift: run · click: select',
  fly: isTouch ? 'Left stick: move · ▲▼: up/down · drag: look' : 'WASD: move · E/Space up · Q/C down · drag: look · wheel: speed · Shift: fast',
  cine: 'Automatic tour (the same path as the rendered video). Pick another mode to take control.',
};
function setMode(m, opts = {}) {
  if (m === mode && !opts.force) return;
  const prev = mode;
  mode = m;
  if (prev === 'top-plan') restorePlan();
  orbit.enabled = m === 'orbit';
  if (m === 'walk' || m === 'fly') {
    restorePlan();
    if (m === 'walk') startWalk(opts.at);
    else { if (prev === 'walk') camera.position.y += fp.eye * 4; fp.start('fly'); }
  } else fp.stop();
  if (m === 'orbit' && (prev === 'walk' || prev === 'fly')) {
    const d = new THREE.Vector3(); camera.getWorldDirection(d);
    const t = camera.position.clone().addScaledVector(d, size * 0.15); t.y = Math.max(0, Math.min(t.y, size * 0.05));
    orbit.target.copy(t); orbit.update();
  }
  if (m === 'cine') cineT0 = performance.now();
  document.querySelectorAll('[data-mode]').forEach((b) => b.classList.toggle('on', b.dataset.mode === m));
  document.body.classList.toggle('fp', m === 'walk' || m === 'fly');
  document.body.classList.toggle('walking', m === 'walk');
  $('touch').hidden = !(isTouch && (m === 'walk' || m === 'fly')) || CAPTURE;
  $('speedRow').hidden = !(m === 'walk' || m === 'fly');
  $('help').textContent = HELP[m] || '';
  if (m === 'orbit' && opts.frame) frameAll(true);
}
function startWalk(at) {
  let x, z;
  if (at) { x = at.x; z = at.z; }
  else if (cfg.start && Array.isArray(cfg.start.position)) { [x, z] = [cfg.start.position[0] * SC, -cfg.start.position[1] * SC]; }
  else { x = center.x; z = bounds.max.z - fp.eye * 2; }
  let g = groundAt(x, z, bounds.max.y + 10);
  if (g === null && !at) {                 // default start off the land (e.g. piers past the site edge): step inwards to ground
    for (let i = 1; i <= 40 && g === null; i++) { z += (center.z - z) / (41 - i); g = groundAt(x, z, bounds.max.y + 10); }
  }
  fp.feetY = g ?? 0;
  camera.position.set(x, fp.feetY + fp.eye, z);
  if (at && at.lookFrom) camera.lookAt(new THREE.Vector3(at.x * 2 - at.lookFrom.x, fp.feetY + fp.eye, at.z * 2 - at.lookFrom.z));
  else camera.rotation.set(0, cfg.start?.heading_deg ? -THREE.MathUtils.degToRad(cfg.start.heading_deg) : 0, 0, 'YXZ');
  fp.start('walk', { feetY: fp.feetY });
}
let cineT0 = performance.now();
function cineCamera(t) {
  const c = cfg.cinematic, u = THREE.MathUtils.clamp(t / c.seconds, 0, 1);
  const e = u * u * (3 - 2 * u);
  const a = -Math.PI / 2 - 0.6 + e * c.orbit_turns * Math.PI * 2;
  const r = size * (1.05 - 0.25 * e), h = size * (0.55 - 0.25 * e);
  camera.position.set(center.x + Math.cos(a) * r, center.y + h, center.z - Math.sin(a) * r);
  camera.lookAt(center.x, center.y + size * 0.04, center.z);
}

// ---------------------------------------------------------------- camera moves (smooth, except in capture)
let tween = null;
function flyTo(pos, target, ms = 700) {
  if (mode !== 'orbit') setMode('orbit');
  if (CAPTURE || ms === 0) { camera.position.copy(pos); orbit.target.copy(target); camera.lookAt(target); orbit.update(); return; }
  tween = { p0: camera.position.clone(), t0: orbit.target.clone(), p1: pos.clone(), t1: target.clone(), s: performance.now(), ms };
}
function stepTween() {
  if (!tween) return;
  const k = Math.min(1, (performance.now() - tween.s) / tween.ms), e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
  camera.position.lerpVectors(tween.p0, tween.p1, e); orbit.target.lerpVectors(tween.t0, tween.t1, e);
  if (k >= 1) tween = null;
}
function frameAll(smooth = false) {
  restorePlan();
  const sph = bounds.getBoundingSphere(new THREE.Sphere()), b = stageBox();
  const vf = THREE.MathUtils.degToRad(45) / 2, hf = Math.atan(Math.tan(vf) * b.w / b.h);
  const free = !CAPTURE && innerWidth > 760 ? Math.max(0.45, 1 - ($('tools').offsetWidth + $('side').offsetWidth + 48) / innerWidth) : 1;
  const d = sph.radius * 1.02 / Math.sin(Math.min(vf, Math.atan(Math.tan(hf) * free)));
  const dir = new THREE.Vector3(0.6, 0.55, 0.75).normalize();
  const tgt = new THREE.Vector3(center.x, Math.min(sph.center.y, size * 0.03), center.z);
  flyTo(tgt.clone().addScaledVector(dir, d), tgt, smooth ? 700 : 0);
}
function restorePlan() {
  if (camera.fov !== 45 && !CMP.on) { camera.fov = 45; camera.updateProjectionMatrix(); }
  if (savedFog) { scene.fog = savedFog; savedFog = null; }
  if (size) orbit.maxDistance = size * 4;
}
function setView(name, smooth = !CAPTURE) {
  if (name === '__keep') return;
  if (name === 'fit') return frameAll(smooth);
  if (mode !== 'orbit') setMode('orbit');
  tween = null;
  const r = size;
  if (name === 'top') {                       // near-orthographic plan: 5° lens from far away (towers lean ≤2.5°)
    const d = r * 0.36 / Math.tan(THREE.MathUtils.degToRad(2.5));
    camera.fov = 5; camera.far = Math.max(camera.far, d * 2); camera.updateProjectionMatrix();
    orbit.maxDistance = d * 1.5;                // or OrbitControls clamps the far plan camera back in
    if (scene.fog) { savedFog = scene.fog; scene.fog = null; }
    camera.up.set(0, 0, -1);
    camera.position.set(center.x, center.y + d, center.z + 0.001);
    orbit.target.copy(center); camera.lookAt(center); orbit.update();
    camera.up.set(0, 1, 0);
    return;
  }
  restorePlan();
  const az = { persp_a: -35, persp_b: 55, persp_c: 145, persp_d: 235, low_a: 20 }[name] ?? -35;
  const el = name === 'low_a' ? 14 : 32, a = THREE.MathUtils.degToRad(az), e = THREE.MathUtils.degToRad(el), d = r * (name === 'low_a' ? 0.75 : 0.95);
  flyTo(new THREE.Vector3(center.x + Math.cos(a) * Math.cos(e) * d, center.y + Math.sin(e) * d, center.z + Math.sin(a) * Math.cos(e) * d), center, smooth ? 800 : 0);
}

// ---------------------------------------------------------------- buildings built from the facts (live edits, drafts)
function massGeometry(m) {
  const R = rings(m), n = m.fp.length, pos = [];
  const area = m.fp.reduce((a, p, i) => { const q = m.fp[(i + 1) % n]; return a + p[0] * q[1] - q[0] * p[1]; }, 0);
  const ord = area < 0 ? [...Array(n).keys()].reverse() : [...Array(n).keys()];
  const P = (x, y, z) => siteToThree(x, y, z, SC);
  const tri = (a, b, c, wantUp) => {
    const ab = b.clone().sub(a), ac = c.clone().sub(a), nrm = ab.cross(ac);
    if (wantUp !== undefined && (nrm.y > 0) !== wantUp) [b, c] = [c, b];
    pos.push(a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z);
  };
  for (let k = 0; k < R.length - 1; k++) {
    const [z0, r0] = R[k], [z1, r1] = R[k + 1];
    for (let ii = 0; ii < n; ii++) {
      const i = ord[ii], j = ord[(ii + 1) % n];
      const a = P(...r0[i], z0), b = P(...r0[j], z0), c = P(...r1[j], z1), d = P(...r1[i], z1);
      tri(a, b, c); tri(a, c, d);
    }
  }
  const cap = (z, ring, up) => {
    const tris = THREE.ShapeUtils.triangulateShape(ring.map(([x, y]) => new THREE.Vector2(x, y)), []);
    for (const [a, b, c] of tris) tri(P(...ring[a], z), P(...ring[b], z), P(...ring[c], z), up);
  };
  cap(R[R.length - 1][0], R[R.length - 1][1], true);
  if (m.base > 0) cap(R[0][0], R[0][1], false);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals();
  return g;
}
const weakestOf = (...facts) => facts.filter((f) => f && f.status).map((f) => f.status).reduce((a, s) => (RANKS[s] < RANKS[a] ? s : a), 'confirmed');
function buildFromFacts(b, draft) {
  const entry = draft ? draft.entry : b.entry, spec = JSON.parse(JSON.stringify(draft ? draft.spec : b.spec));
  toMasses(spec);
  const root = new THREE.Group();
  root.name = 'B_' + b.id;
  root.userData = { building_id: b.id, name: entry.name || spec.name || b.id, group: entry.group || '', completeness: spec.completeness,
                    live: draft ? 'draft' : 'data', revision: b.revision };
  const place = [entry.position, entry.rotation_deg].filter(Boolean);
  worldMasses(entry, spec).forEach((m, k) => {
    const sm = spec.masses[k];
    const mesh = new THREE.Mesh(massGeometry(m), draft ? draftMat : liveMat);
    mesh.name = `SM_${b.id}_${sm.id || 'M' + (k + 1)}_Mass`;
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.userData = { provenance_status: weakestOf(sm.footprint, sm.height, sm.base, sm.twist_deg, sm.top_scale, ...place), component: 'Mass' };
    origMat.set(mesh, mesh.material);
    root.add(mesh);
  });
  return root;
}
function syncBuildings() {
  const ids = new Set([...BY.keys(), ...glbB.keys()]);
  for (const id of ids) {
    const b = BY.get(id), g = glbB.get(id), d = drafts.get(id);
    const useGlb = g && b && !d && (g.userData.revision === undefined || g.userData.revision === b.revision);
    const old = liveB.get(id);
    if (old && (useGlb || !b || d || old.userData.revision !== b.revision || old.userData.live === 'draft')) {
      scene.remove(old); old.traverse((o) => { if (o.isMesh) o.geometry.dispose(); }); liveB.delete(id);
    }
    if (g) g.visible = !!(useGlb || (!DATA && g));
    if (!b) { if (g && DATA) { buildings.delete(id); } else if (g) buildings.set(id, g); continue; }
    if (useGlb) { buildings.set(id, g); continue; }
    let root = liveB.get(id);
    if (!root) { root = buildFromFacts(b, d); scene.add(root); liveB.set(id, root); }
    buildings.set(id, root);
  }
  for (const id of [...buildings.keys()]) if (!ids.has(id)) buildings.delete(id);
  syncDetail();
  refreshPickables(); applyMaterials(); placeLabels(); renderList(); updateLiveBadge();
  if (selected && buildings.has(selected)) showInfo(selected); else if (selected) selectBuilding(null);
}
// ---------------------------------------------------------------- architecture layer (reference detail)
function syncDetail() {
  for (const r of archB.values()) { scene.remove(r); r.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); o.material.map?.dispose(); o.material.dispose(); } }); }
  archB.clear();
  const A = DATA?.architecture || {};
  if (!detailOn) return;
  for (const [id, arch] of Object.entries(A)) {
    const b = BY.get(id); if (!b) continue;
    const d = drafts.get(id), root = buildSkins(arch, d ? d.entry : b.entry, d ? d.spec : b.spec, SC);
    scene.add(root); archB.set(id, root);
  }
  showDetailVisibility();
}
function showDetailVisibility() {
  for (const [id, r] of archB) r.visible = detailOn && display === 'massing' && (buildings.get(id)?.visible ?? true);
}
function setDetail(on) {
  detailOn = !!on; const c = $('optDetail'); if (c) c.checked = detailOn;
  const n = $('detailNote'); if (n) n.hidden = !detailOn;
  syncDetail();
}
function refreshPickables() {
  pickables = [];
  scene.traverse((o) => { if (o.isMesh && o !== orthoMesh && !o.userData.architecture_layer && visibleDeep(o)) pickables.push(o); });
}
function updateLiveBadge() {
  const el = $('live');
  if (!DATA || CAPTURE) { el.hidden = true; return; }
  const stale = [...buildings.entries()].filter(([, r]) => r.userData.live === 'data').map(([id]) => id);
  const dr = [...drafts.keys()];
  el.hidden = false;
  if (dr.length) { el.className = 'badge draft'; el.textContent = `Unsaved draft from the editor: ${dr.join(', ')}`; }
  else if (stale.length) { el.className = 'badge stale'; el.textContent = `${stale.length} edited since the last build (shown from the data)`; el.title = 'Re-run build + export to update the GLB: ' + stale.join(', '); }
  else { el.className = 'badge live'; el.textContent = ST ? 'Snapshot' : (editorSeen ? 'Live · editor connected' : 'Live'); }
}

// ---------------------------------------------------------------- materials / display modes
function groupColor(g) {
  const groups = (DATA?.groups || []).map((x) => x.id);
  let i = groups.indexOf(g); if (i < 0) i = groups.length + [...(g || '')].reduce((a, c) => a + c.charCodeAt(0), 0);
  if (!groupMats.has(g)) groupMats.set(g, new THREE.MeshLambertMaterial({ color: g ? GROUP_COLORS[i % GROUP_COLORS.length] : 0xd8d8d8 }));
  return groupMats.get(g);
}
function applyMaterials() {
  const outline = CMP.on && $('cmpOutline').checked;
  for (const m of pickables.concat(hiddenMeshes())) {
    const b = buildingOf(m), isSel = selected && b && b.userData.building_id === selected;
    if (b && outline) m.material = hiddenMat;
    else if (isSel) m.material = hiMat;
    else if (display === 'provenance') m.material = provMats[statusOf(m).status];
    else if (display === 'masterplan' && b) m.material = groupColor(b.userData.group || BY.get(b.userData.building_id)?.group);
    else m.material = origMat.get(m) || m.material;
    const wantEdges = b && (display === 'masterplan' || outline || isSel);
    if (wantEdges && !m.userData.edges) {
      const e = new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry, 25), edgeMat); e.raycast = () => {}; m.add(e); m.userData.edges = e;
    }
    if (m.userData.edges) { m.userData.edges.visible = !!wantEdges; m.userData.edges.material = (isSel || outline) ? edgeHiMat : edgeMat; }
  }
}
function hiddenMeshes() { const out = []; site?.traverse((o) => { if (o.isMesh && !visibleDeep(o)) out.push(o); }); return out; }
function setDisplay(d, { moveCamera = true } = {}) {
  display = d;
  document.querySelectorAll('[data-display]').forEach((b) => b.classList.toggle('on', b.dataset.display === d));
  if (d === 'masterplan') { setOrtho(true); setLabels(true); if (moveCamera && !CMP.on) setView('top'); }
  applyMaterials(); renderLegend(); showDetailVisibility();
}
function renderLegend() {
  const L = $('legend');
  if (display === 'provenance') {
    L.innerHTML = STATUS_ORDER.map((s) => `<div><i style="background:${hex(STATUS_COLORS[s])}"></i>${s}</div>`).join('') +
      `<div class="muted small">Each element shows the weakest status of the facts it is made from.</div>`;
  } else if (display === 'masterplan') {
    const gs = [...new Set([...buildings.keys()].map((id) => BY.get(id)?.group || buildings.get(id).userData.group || ''))];
    L.innerHTML = gs.map((g) => `<div><i style="background:${hex(groupColor(g).color.getHex())}"></i>${esc(g || 'no group')}</div>`).join('') +
      (orthoMesh ? `<div class="muted small">Ground: orthophoto of the footage (tall buildings lean in it).</div>` : '');
  } else { L.innerHTML = ''; }
  L.hidden = !L.innerHTML;
}
function setLabels(on) { labelsOn = on; $('optLabels').checked = on; labelRenderer.domElement.hidden = !on; }
async function setOrtho(on) {
  $('optOrtho').checked = on;
  if (on && !orthoMesh && DATA?.ortho) {
    const o = DATA.ortho, [x0, y0, x1, y1] = o.bounds_u;
    const tex = await new THREE.TextureLoader().loadAsync(asset(o.image)).catch(() => null);
    if (!tex) { $('optOrtho').checked = false; return; }
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    orthoMesh = new THREE.Mesh(new THREE.PlaneGeometry((x1 - x0) * SC, (y1 - y0) * SC),
      new THREE.MeshBasicMaterial({ map: tex, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
    orthoMesh.rotation.x = -Math.PI / 2;
    const c = siteToThree((x0 + x1) / 2, (y0 + y1) / 2, 0.3, SC);
    orthoMesh.position.copy(c);
    orthoMesh.receiveShadow = false; orthoMesh.raycast = () => {};
    scene.add(orthoMesh); renderLegend();
  }
  if (orthoMesh) orthoMesh.visible = on;
  if (on && !DATA?.ortho) $('optOrtho').checked = false;
}

// ---------------------------------------------------------------- labels, list, selection, details
function placeLabels() {
  for (const [id, obj] of labels) if (!buildings.has(id)) { obj.removeFromParent(); obj.element.remove(); labels.delete(id); }
  for (const [id, root] of buildings) {
    let obj = labels.get(id);
    if (!obj) {
      const el = document.createElement('div'); el.className = 'blabel';
      el.addEventListener('pointerdown', (e) => { e.stopPropagation(); selectBuilding(id, true); });
      obj = new CSS2DObject(el); labels.set(id, obj); scene.add(obj);
    }
    const b = BY.get(id), st = b?.status || statusOf(root.children.find((c) => c.isMesh) || root).status;
    obj.element.innerHTML = `<i style="background:${hex(STATUS_COLORS[st] ?? 0xffffff)}"></i>${esc(b?.name || root.userData.name || id)}`;
    obj.element.classList.toggle('sel', id === selected);
    obj.element.classList.toggle('draft', root.userData.live === 'draft');
    const box = new THREE.Box3().setFromObject(root);
    if (!box.isEmpty()) obj.position.set((box.min.x + box.max.x) / 2, box.max.y, (box.min.z + box.max.z) / 2);
  }
}
function renderList() {
  const ul = $('blist'), f = $('bfilter').value.trim().toLowerCase();
  ul.innerHTML = '';
  const ids = [...buildings.keys()].sort();
  const groups = new Map();
  for (const id of ids) {
    const b = BY.get(id), r = buildings.get(id);
    const hay = [id, b?.name, b?.group, b?.status, b?.completeness, b?.description].join(' ').toLowerCase();
    if (f && !hay.includes(f)) continue;
    const g = b?.group || r.userData.group || '';
    if (!groups.has(g)) groups.set(g, []);
    groups.get(g).push(id);
  }
  const order = (DATA?.groups || []).map((g) => g.id);
  const gk = [...groups.keys()].sort((a, b) => (order.indexOf(a) + 1 || 99) - (order.indexOf(b) + 1 || 99) || a.localeCompare(b));
  for (const g of gk) {
    if (gk.length > 1 || g) ul.append(Object.assign(document.createElement('li'), { className: 'grp', textContent: g || 'No group' }));
    for (const id of groups.get(g)) {
      const b = BY.get(id), r = buildings.get(id), st = b?.status || 'none';
      const li = document.createElement('li'); li.className = 'b' + (id === selected ? ' sel' : ''); li.tabIndex = 0;
      li.innerHTML = `<span class="dot" style="background:${hex(STATUS_COLORS[st] ?? 0xffffff)}" title="${esc(st)}"></span>
        <span class="nm"><b>${esc(id)}</b>${b?.name ? ' · ' + esc(b.name) + (b.name_status && b.name_status !== 'confirmed' ? ` <span class="muted">(${esc(b.name_status)})</span>` : '') : ''}</span>
        ${r.userData.live === 'draft' ? '<span class="flag draft">draft</span>' : r.userData.live === 'data' ? '<span class="flag stale">edited</span>' : ''}
        <span class="tag">${esc(st)}${b?.completeness ? ' · ' + esc(b.completeness) : ''}</span>`;
      li.addEventListener('click', () => selectBuilding(id, true));
      li.addEventListener('keydown', (e) => { if (e.key === 'Enter') selectBuilding(id, true); });
      ul.append(li);
    }
  }
  $('nb').textContent = `(${buildings.size})`;
  const counts = {}; for (const id of buildings.keys()) { const s = BY.get(id)?.status || '—'; counts[s] = (counts[s] || 0) + 1; }
  $('statusSummary').textContent = Object.entries(counts).map(([s, n]) => `${n} ${s}`).join(' · ') + (UNCAL ? ' · sizes in uncalibrated model units' : '');
}
function selectBuilding(id, frame = false) {
  selected = id && buildings.has(id) ? id : null;
  applyMaterials();
  for (const [lid, obj] of labels) obj.element.classList.toggle('sel', lid === selected);
  document.querySelectorAll('#blist li.b').forEach((li) => li.classList.toggle('sel', li.querySelector('b')?.textContent === selected));
  $('infoTab').disabled = !selected;
  if (selected) { showInfo(selected); showTab('info'); $('side').classList.remove('collapsed'); } else { showTab('list'); }
  if (selected && frame && !CMP.on) frameBuilding(selected);
  if (!fromChannel) chan?.postMessage({ type: 'select', id: selected });
  if (CMP.on && selected) { CMP.list = rankCameras(DATA.cameras, worldMassesOf(selected)); CMP.i = 0; showFrame(); }
}
let fromChannel = false;
function frameBuilding(id) {
  const box = new THREE.Box3().setFromObject(buildings.get(id)), c = box.getCenter(new THREE.Vector3()), sz = box.getSize(new THREE.Vector3());
  const r = (Math.max(sz.x, sz.y, sz.z) * 1.5 + size * 0.06) * Math.max(1, 1.1 / camera.aspect);   // portrait screens: step back
  const dir = camera.position.clone().sub(orbit.target); dir.y = 0;
  if (dir.lengthSq() < 1e-6 || camera.fov !== 45) dir.set(1, 0, 1);
  dir.normalize();
  restorePlan();
  flyTo(c.clone().add(dir.multiplyScalar(r * 0.85)).add(new THREE.Vector3(0, r * 0.55, 0)), c, CAPTURE ? 0 : 750);
}
const fmtLen = (v) => {
  if (v === undefined || v === null || isNaN(v)) return '—';
  if (UNITS === 'u') return DATA?.metres_per_unit ? `${(+v).toFixed(0)} u (${(v * DATA.metres_per_unit).toFixed(1)} m)` : `${(+v).toFixed(0)} u`;
  return `${(+v).toFixed(1)} m`;
};
const stBadge = (s) => `<span class="st" style="background:${hex(STATUS_COLORS[s] ?? 0x8a8f98)}">${esc(s || '—')}</span>`;
const stDot = (f) => f && f.status ? `<span class="st-dot" title="${esc(f.status)}${f.source ? ' · ' + esc(f.source) : ''}" style="background:${hex(STATUS_COLORS[f.status] ?? 0x8a8f98)}"></span>` : '';
function walkFacts(o, path, out) {
  if (o && typeof o === 'object' && 'value' in o && 'status' in o) { out.push([path, o]); return out; }
  if (Array.isArray(o)) o.forEach((v, i) => walkFacts(v, `${path}.${i}`, out));
  else if (o && typeof o === 'object') for (const [k, v] of Object.entries(o)) if (!['edited', 'origin', 'evidence'].includes(k)) walkFacts(v, path ? `${path}.${k}` : k, out);
  return out;
}
function showInfo(id) {
  const b = BY.get(id), root = buildings.get(id), d = root.userData, P = $('pane-info');
  const draft = drafts.get(id), entry = draft?.entry || b?.entry, spec = draft?.spec || b?.spec;
  if (!b) {                                 // bare GLB: facts from the node extras only
    const box = new THREE.Box3().setFromObject(root), sz = box.getSize(new THREE.Vector3());
    P.innerHTML = `<h3>${esc(d.name || id)}</h3><p>${fmtLen(sz.y)} high · plan ${fmtLen(sz.x)} × ${fmtLen(sz.z)} (bounding box)</p>`;
    return;
  }
  const sp = JSON.parse(JSON.stringify(spec)); toMasses(sp);
  const rows = sp.masses.map((m) => `<tr><td>${esc(m.id || '')}<div class="muted">${esc(m.role || '')}</div></td>
      <td>${fmtLen(fv(m.base, 0))}</td><td>${stDot(m.height)} ${fmtLen(fv(m.height))}</td><td>${fmtLen(fv(m.base, 0) + fv(m.height, 0))}</td>
      <td>${m.twist_deg ? stDot(m.twist_deg) + ' ' + fv(m.twist_deg, 0) + '°' : '—'}${m.top_scale && fv(m.top_scale, 1) !== 1 ? '<br>taper ' + fv(m.top_scale) : ''}</td>
      <td>${stDot(m.footprint)} ${fv(m.footprint, []).length}</td></tr>`).join('');
  const top = Math.max(...sp.masses.map((m) => fv(m.base, 0) + fv(m.height, 0)));
  const notes = [...new Set(walkFacts(sp, '', []).flatMap(([, f]) => String(f.note || '').split(';')).map((s) => s.trim())
    .filter((s) => /not modelled|drawn as|visual estimate|not verified|cannot be placed/i.test(s)))];
  const all = walkFacts({ entry, spec: sp }, '', []).map(([p, f]) => `<tr><td><code>${esc(p.replace(/^entry\.|^spec\./, ''))}</code></td>
      <td class="nw">${esc(f.status)}</td><td>${esc(f.source || '—')}${f.tolerance ? ` ± ${esc(f.tolerance)}` : ''}<div class="muted">${esc(f.note || '')}</div></td></tr>`).join('');
  const nameLine = b.name ? `Name <b>${esc(b.name)}</b> (${esc(b.name_status || 'estimated')}${entry.name_source ? ': ' + esc(entry.name_source) : ''})` : 'No source names this building.';
  const live = draft ? '<div class="warnbox">Unsaved draft from the geometry editor. It is not part of the project until saved.</div>'
    : root.userData.live === 'data' ? '<div class="warnbox">Edited after the last 3D build: drawn here from the saved facts. Re-run build + export to update the GLB.</div>' : '';
  P.innerHTML = `<h3>${esc(b.name || id)}${b.name && b.name !== id ? ` <span class="muted">${esc(id)}</span>` : ''}</h3>
    ${stBadge(b.status)} <span class="badge">${esc(b.completeness || 'partial')}</span> ${b.group ? `<span class="badge">${esc(b.group)}</span>` : ''}
    <p>${esc(b.description || '')}</p>${live}
    <p class="small">${nameLine}<br>Top ${fmtLen(top)} · placement ${stDot(entry.position)} ${esc(entry.position?.status || '—')}
      ${UNCAL ? '<br><b>Uncalibrated model units</b>: relative sizes only, not metres.' : ''}</p>
    <div class="acts"><button id="actFrame">Frame</button>${DATA?.cameras?.length ? '<button id="actCmp">Compare with footage</button>' : ''}
      <button id="actWalk">Walk nearby</button>${!ST && SLUG ? `<a href="/web/editor.html?project=${encodeURIComponent(SLUG)}&b=${encodeURIComponent(id)}" target="studio-editor">Edit geometry</a>` : ''}</div>
    <table><tr><th>mass</th><th>base</th><th>height</th><th>top</th><th>twist</th><th>corners</th></tr>${rows}</table>
    ${notes.length ? `<div class="note"><b>Simplified / not modelled</b><ul>${notes.map((n) => `<li>${esc(n)}</li>`).join('')}</ul></div>` : ''}
    <details><summary>All facts and sources (${walkFacts({ entry, spec: sp }, '', []).length})</summary><table><tr><th>fact</th><th>status</th><th>source · note</th></tr>${all}</table></details>
    ${b.edited ? `<p class="muted small">Revision ${esc(b.revision)} · ${esc(b.edited.who)} · ${esc(b.edited.t)}<br>${esc(b.edited.note || '')}</p>` : ''}`;
  $('actFrame').onclick = () => frameBuilding(id);
  $('actCmp') && ($('actCmp').onclick = () => openCompare());
  $('actWalk').onclick = () => {
    const box = new THREE.Box3().setFromObject(root), c = box.getCenter(new THREE.Vector3()), sz = box.getSize(new THREE.Vector3());
    const dir = camera.position.clone().sub(c); dir.y = 0; dir.normalize();
    const at = c.clone().add(dir.multiplyScalar(Math.max(sz.x, sz.z) * 0.5 + fp.eye * 15));
    setMode('walk', { at: { x: at.x, z: at.z, lookFrom: { x: at.x * 2 - c.x, z: at.z * 2 - c.z } } });
  };
}
function showTab(t) {
  document.querySelectorAll('[data-tab]').forEach((b) => b.classList.toggle('on', b.dataset.tab === t));
  $('pane-list').hidden = t !== 'list'; $('pane-info').hidden = t !== 'info';
}

// ---------------------------------------------------------------- picking
const picker = new THREE.Raycaster();
function ndcAt(cx, cy) { const r = canvas.getBoundingClientRect(); return new THREE.Vector2(((cx - r.left) / r.width) * 2 - 1, -((cy - r.top) / r.height) * 2 + 1); }
function hitAt(cx, cy) { picker.setFromCamera(ndcAt(cx, cy), camera); return picker.intersectObjects(pickables, false)[0] || null; }
function pickAt(cx, cy) {
  const hit = hitAt(cx, cy);
  const broot = hit && buildingOf(hit.object);
  selectBuilding(broot ? broot.userData.building_id : null);
}
let downAt = null;
canvas.addEventListener('pointerdown', (e) => { downAt = [e.clientX, e.clientY, performance.now()]; tween = null; });
canvas.addEventListener('pointerup', (e) => {
  if (mode !== 'orbit' || CMP.on || !downAt) return;
  if (Math.hypot(e.clientX - downAt[0], e.clientY - downAt[1]) > 5) return;
  pickAt(e.clientX, e.clientY);
});
canvas.addEventListener('dblclick', (e) => {               // double-click / double-tap the ground: walk from there
  if (mode !== 'orbit' || CMP.on) return;
  const hit = hitAt(e.clientX, e.clientY);
  if (!hit) return;
  if (buildingOf(hit.object)) { frameBuilding(buildingOf(hit.object).userData.building_id); return; }
  setMode('walk', { at: { x: hit.point.x, z: hit.point.z, lookFrom: { x: camera.position.x, z: camera.position.z } } });
});

// ---------------------------------------------------------------- footage comparison
const CMP = { on: false, list: [], i: 0, saved: null, swipe: 0.5 };
function worldMassesOf(id) {
  const b = BY.get(id); if (!b) return null;
  const d = drafts.get(id), sp = JSON.parse(JSON.stringify(d ? d.spec : b.spec)); toMasses(sp);
  return worldMasses(d ? d.entry : b.entry, sp).map((m) => ({ ...m, fp: m.fp }));
}
function openCompare(camName) {
  if (!DATA?.cameras?.length) { msg('This project has no registered source frames to compare with.'); setTimeout(() => msg(''), 2500); return; }
  if (!CMP.on) {
    CMP.saved = { pos: camera.position.clone(), q: camera.quaternion.clone(), target: orbit.target.clone(), mode, fov: camera.fov };
    if (mode !== 'orbit') setMode('orbit');
    orbit.enabled = false; tween = null;
    CMP.on = true;
    document.body.classList.add('comparing');
    $('cmpbar').hidden = false; $('footimg').hidden = false;
    scene.background = null; if (scene.fog) { savedFog = savedFog || scene.fog; scene.fog = null; }
    $('optOrtho').disabled = true; if (orthoMesh) orthoMesh.visible = false;
  }
  CMP.list = rankCameras(DATA.cameras, selected ? worldMassesOf(selected) : null);
  CMP.i = Math.max(0, camName ? CMP.list.findIndex((c) => c.name === camName) : 0);
  renderStrip(); setGround(); showFrame();
}
function showFrame() {
  const cam = CMP.list[CMP.i]; if (!cam) return;
  $('footimg').src = asset(cam.image);
  resize(); placeSwipe(); applyMaterials();
  const v = $('cmpOpacity').value;
  canvas.style.opacity = $('cmpSwipe').checked ? 1 : v;
  $('cmpCap').innerHTML = `<b>${esc(cam.source)}</b> · ${esc(cam.view_group || cam.kind)} · ${CMP.i + 1}/${CMP.list.length}` +
    `<span class="muted"> · model drawn from this frame's reconstructed camera${selected ? ', frames ordered by how well they see ' + esc(selected) : ''}</span>`;
  document.querySelectorAll('#cmpStrip button').forEach((b, k) => { b.classList.toggle('on', k === CMP.i); if (k === CMP.i) b.scrollIntoView({ block: 'nearest', inline: 'center' }); });
}
function renderStrip() {
  const s = $('cmpStrip'); s.innerHTML = '';
  CMP.list.slice(0, 40).forEach((c, k) => {
    const b = document.createElement('button'); b.title = c.source;
    b.innerHTML = `<img loading="lazy" src="${esc(asset(c.image))}" alt="">`;
    b.onclick = () => { CMP.i = k; showFrame(); };
    s.append(b);
  });
}
function setGround() {
  const on = $('cmpGround').checked || !CMP.on;
  site?.traverse((o) => { if (o.isMesh && !buildingOf(o)) o.visible = on; });
  refreshPickables();
}
function placeSwipe() {
  const sw = $('swipe'), on = CMP.on && $('cmpSwipe').checked;
  sw.hidden = !on;
  canvas.style.clipPath = on ? `inset(0 0 0 ${CMP.swipe * 100}%)` : '';
  if (on) sw.style.left = (CMP.swipe * stage.clientWidth) + 'px';
}
function closeCompare() {
  if (!CMP.on) return;
  CMP.on = false;
  document.body.classList.remove('comparing');
  $('cmpbar').hidden = true; $('footimg').hidden = true; $('swipe').hidden = true;
  canvas.style.opacity = 1; canvas.style.clipPath = '';
  scene.background = BG; $('optOrtho').disabled = false;
  if (savedFog) { scene.fog = savedFog; savedFog = null; }
  setGround(); setOrtho($('optOrtho').checked);
  camera.fov = 45; camera.up.set(0, 1, 0);
  resize();
  const s = CMP.saved; camera.position.copy(s.pos); camera.quaternion.copy(s.q); orbit.target.copy(s.target);
  orbit.enabled = true; orbit.update(); applyMaterials();
  if (s.mode !== 'orbit') setMode(s.mode, { force: true });
}
{
  const sw = $('swipe'); let drag = false;
  sw.addEventListener('pointerdown', (e) => { drag = true; sw.setPointerCapture(e.pointerId); });
  sw.addEventListener('pointermove', (e) => { if (!drag) return; const r = stage.getBoundingClientRect(); CMP.swipe = THREE.MathUtils.clamp((e.clientX - r.left) / r.width, 0, 1); placeSwipe(); });
  sw.addEventListener('pointerup', () => { drag = false; });
}
$('cmpBtn').onclick = () => openCompare();
$('cmpClose').onclick = closeCompare;
$('cmpPrev').onclick = () => { CMP.i = (CMP.i - 1 + CMP.list.length) % CMP.list.length; showFrame(); };
$('cmpNext').onclick = () => { CMP.i = (CMP.i + 1) % CMP.list.length; showFrame(); };
$('cmpOpacity').oninput = () => { if (!$('cmpSwipe').checked) canvas.style.opacity = $('cmpOpacity').value; };
$('cmpSwipe').onchange = () => { canvas.style.opacity = $('cmpSwipe').checked ? 1 : $('cmpOpacity').value; placeSwipe(); };
$('cmpOutline').onchange = applyMaterials;
$('cmpGround').onchange = setGround;
addEventListener('keydown', (e) => {
  if (e.target.closest('select,textarea') || (e.target.matches('input') && !/^(checkbox|radio|button)$/.test(e.target.type))) return;
  if (CMP.on && e.key === 'ArrowRight') $('cmpNext').click();
  else if (CMP.on && e.key === 'ArrowLeft') $('cmpPrev').click();
  else if (e.key === 'Escape') { if (CMP.on) closeCompare(); else if (mode !== 'orbit') setMode('orbit'); else selectBuilding(null); }
});

// ---------------------------------------------------------------- live link: version polling + editor channel
const chan = (!ST && SLUG && 'BroadcastChannel' in window && !CAPTURE) ? new BroadcastChannel('studio-geometry:' + SLUG) : null;
let editorSeen = false;
const FOLLOW = Q.get('follow') !== '0';
chan?.addEventListener('message', (e) => {
  const m = e.data || {};
  if (m.type === 'editor-here') { editorSeen = true; updateLiveBadge(); }
  if (m.type === 'draft' && BY.has(m.id)) { editorSeen = true; drafts.set(m.id, { entry: m.entry, spec: m.spec }); syncBuildings(); }
  if (m.type === 'discard') { drafts.delete(m.id); syncBuildings(); }
  if (m.type === 'saved') { drafts.delete(m.id); reloadData(); }
  if (m.type === 'select' && FOLLOW && m.id !== selected) { fromChannel = true; try { selectBuilding(m.id, true); } finally { fromChannel = false; } }
});
async function reloadData() {
  const d = await getJSON(DATA_URL + (DATA_URL.includes('?') ? '&' : '?') + 't=' + Date.now());
  if (!d) return;
  setData(d); syncBuildings();
}
function setData(d) { DATA = d; BY.clear(); for (const b of d.buildings || []) BY.set(b.id, b); }
async function poll() {
  if (document.hidden || !DATA || ST) return;
  const v = await getJSON(`/api/projects/${encodeURIComponent(SLUG)}/geometry/version`);
  if (v && v.version !== DATA.version) reloadData();
}

// ---------------------------------------------------------------- UI wiring
document.querySelectorAll('[data-mode]').forEach((b) => b.addEventListener('click', () => { if (CMP.on) closeCompare(); setMode(b.dataset.mode); }));
document.querySelectorAll('[data-view]').forEach((b) => b.addEventListener('click', () => { if (CMP.on) closeCompare(); setView(b.dataset.view); }));
document.querySelectorAll('[data-display]').forEach((b) => b.addEventListener('click', () => setDisplay(b.dataset.display)));
document.querySelectorAll('[data-tab]').forEach((b) => b.addEventListener('click', () => { if (!b.disabled) showTab(b.dataset.tab); $('side').classList.remove('collapsed'); }));
$('optLabels').onchange = (e) => setLabels(e.target.checked);
if ($('optDetail')) $('optDetail').onchange = (e) => setDetail(e.target.checked);
$('optOrtho').onchange = (e) => { setOrtho(e.target.checked); };
$('optShadows').onchange = (e) => { renderer.shadowMap.enabled = e.target.checked; scene.traverse((o) => { if (o.material) o.material.needsUpdate = true; }); };
$('bfilter').oninput = renderList;
$('speed').oninput = (e) => { fp.speedMul = Math.pow(2, +e.target.value); };
$('menuBtn').onclick = () => { const on = document.body.classList.toggle('tools-open'); $('menuBtn').setAttribute('aria-expanded', on); };
canvas.addEventListener('pointerdown', () => document.body.classList.remove('tools-open'));
// narrow screens: picking a mode, view, display or compare closes the drawer so the model is visible
$('tools').addEventListener('click', (e) => { if (e.target.closest('button') && innerWidth <= 760) document.body.classList.remove('tools-open'); });
const toggleSheet = () => $('side').classList.toggle('collapsed');
$('sheetHandle').onclick = toggleSheet;
$('sheetHandle').onkeydown = (e) => { if (e.key === 'Enter' || e.key === ' ') toggleSheet(); };
if (innerWidth <= 760) $('side').classList.add('collapsed');

// ---------------------------------------------------------------- main loop
const clock = new THREE.Clock();
function frame() {
  const dt = Math.min(clock.getDelta(), 0.1);
  if (CMP.on) { /* camera fixed to the source frame */ }
  else if (mode === 'walk' || mode === 'fly') fp.update(dt);
  else if (mode === 'cine') cineCamera(((performance.now() - cineT0) / 1000) % (cfg.cinematic.seconds + 1));
  else { stepTween(); orbit.update(); }
  renderer.render(scene, camera);
  if (labelsOn) labelRenderer.render(scene, camera);
}

// ---------------------------------------------------------------- load
async function getJSON(url) { try { const r = await fetch(url, { cache: 'no-store' }); return r.ok ? r.json() : null; } catch { return null; } }
async function main() {
  if (!GLB) { msg('No project given: open /viewer/?project=<slug>'); $('ptitle').textContent = 'No project'; return; }
  resize();
  msg('Loading model…');
  const [data, scn, proj] = await Promise.all([
    DATA_URL ? getJSON(DATA_URL) : null,
    getJSON(ST ? ST.base + 'scenes/walkthrough.json' : `/projects/${SLUG}/scenes/walkthrough.json`),
    (!ST && SLUG) ? getJSON(`/api/projects/${encodeURIComponent(SLUG)}`) : null]);
  if (data) setData(data);
  if (scn) cfg = { ...cfg, ...scn, cinematic: { ...cfg.cinematic, ...(scn.cinematic || {}) } };
  const name = data?.project?.name || proj?.name || SLUG || GLB;
  $('ptitle').textContent = name + ((data?.project?.status || proj?.status) === 'sample_fixture' ? ' (synthetic sample)' : '');
  document.title = `${name} · 3D viewer`;
  const links = [];
  if (!ST && SLUG) links.push(`<a href="/web/editor.html?project=${encodeURIComponent(SLUG)}" target="studio-editor">Geometry editor</a>`,
    `<a href="/projects/${encodeURIComponent(SLUG)}/docs/buildings_report.md" target="_blank">Report</a>`, '<a href="/">Dashboard</a>');
  if (ST?.links) for (const [t, u] of ST.links) links.push(`<a href="${esc(u)}" target="_blank">${esc(t)}</a>`);
  $('links').innerHTML = links.join('');
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  let gltf;
  try { gltf = await loader.loadAsync(GLB); } catch (e) {
    msg(`No model yet (${GLB}). Run the build and export stages first.`); window.__studio = { ready: false, error: String(e) }; return;
  }
  site = gltf.scene;
  scene.add(site);
  site.traverse((o) => {
    if (o.userData && o.userData.units) { UNITS = o.userData.units === 'model_units' ? 'u' : 'm'; }
    if (o.name && o.name.startsWith('B_') && o.userData.building_id) glbB.set(o.userData.building_id, o);
    if (o.isMesh) {
      origMat.set(o, o.material);
      const st = statusOf(o).status;
      o.castShadow = st !== 'none' && !/water|ground|lawn|hardscape|planting|road/i.test(o.name);
      o.receiveShadow = true;
    }
  });
  if (data?.units === 'model_units') { UNITS = 'u'; SC = data.metres_per_unit || 1; if (data.metres_per_unit) UNITS = 'u'; }
  UNCAL = data ? (data.units === 'model_units' && !data.metres_per_unit) : UNITS === 'u';
  if (UNCAL) { $('units').hidden = false; $('units').textContent = innerWidth <= 760 ? 'Uncalibrated units' : 'Uncalibrated model units: relative sizes, not metres'; $('units').title = 'Uncalibrated model units: relative sizes, not metres'; }
  bounds = new THREE.Box3().setFromObject(site);
  bounds.getCenter(center); center.y = 0;
  size = Math.max(bounds.max.x - bounds.min.x, bounds.max.z - bounds.min.z, 10);
  if (UNITS === 'u' && !data?.metres_per_unit) {          // model units: eye height and speeds relative to the model
    fp.eye = cfg.eye_height_u ?? size * 0.0016; fp.walkSpeed = cfg.walk_speed_u ?? size * 0.0025; fp.flySpeed = size * 0.06;
  } else { fp.eye = cfg.eye_height_m; fp.walkSpeed = cfg.walk_speed_mps; fp.flySpeed = Math.max(8, size * 0.05); }
  fp.run = cfg.run_multiplier;
  camera.near = Math.max(0.02, size / 20000); camera.far = size * 20; camera.updateProjectionMatrix();
  orbit.minDistance = size * 0.01; orbit.maxDistance = size * 4;
  scene.fog = new THREE.Fog(BG, size * 3, size * 12);
  sun.position.set(center.x - size * 0.5, size * 0.9, center.z + size * 0.35);
  sun.target.position.copy(center);
  const sc = sun.shadow.camera, half = size * 0.75;
  Object.assign(sc, { left: -half, right: half, top: half, bottom: -half, near: 1, far: size * 3 });
  sc.updateProjectionMatrix();
  syncBuildings();
  frameAll();
  msg('');
  setLabels(Q.get('labels') ? Q.get('labels') === '1' : !CAPTURE);
  setMode(Q.get('mode') || 'orbit', { force: true });
  if (Q.get('shade') === 'provenance') setDisplay('provenance');
  if (Q.get('display')) setDisplay(Q.get('display'));
  if (Q.get('select')) selectBuilding(Q.get('select'), true);
  if (Q.get('detail') === '1') setDetail(true);
  if ($('optDetail')) $('optDetail').closest('label').hidden = !Object.keys(DATA?.architecture || {}).length;
  if (!ST && SLUG && !CAPTURE) setInterval(poll, 2500);
  chan?.postMessage({ type: 'hello' });
  const counts = {};
  for (const m of pickables) { const s = statusOf(m).status; counts[s] = (counts[s] || 0) + 1; }
  window.__studio = {
    ready: true,
    duration: cfg.cinematic.seconds,
    fps: cfg.cinematic.fps,
    renderAt(t) { cineCamera(t); renderer.render(scene, camera); },
    renderStill() { frameAll(); renderer.render(scene, camera); },
    renderView(name, opts = {}) {
      setView(name, false); if ('labels' in opts) setLabels(opts.labels);
      if (opts.select !== undefined) selectBuilding(opts.select, !!opts.frame);
      tween = null; renderer.render(scene, camera); if (labelsOn) labelRenderer.render(scene, camera);
    },
    // review stills: frame a set of buildings and/or a site box [x0,y0,x1,y1] (site units), from above (top) or at az/el
    async renderShot(o = {}) {
      if (mode !== 'orbit') setMode('orbit');
      tween = null; restorePlan(); selected = null;
      if (DATA?.ortho && !orthoMesh) { await setOrtho(true); }      // load once, so setDisplay's own call cannot race a second load
      setDisplay(o.display || 'massing', { moveCamera: false });
      await setOrtho(!!o.ortho || o.display === 'masterplan');
      for (const [id, r] of buildings) r.visible = !o.isolate || (o.ids || []).includes(id);   // isolate: only the framed buildings
      if (!!o.detail !== detailOn) setDetail(!!o.detail); else showDetailVisibility();
      setLabels(!!o.labels);
      const box = new THREE.Box3();
      for (const id of o.ids || []) if (buildings.has(id)) box.expandByObject(buildings.get(id));
      if (o.box) { const [x0, y0, x1, y1] = o.box; box.expandByPoint(siteToThree(x0, y0, 0, SC)); box.expandByPoint(siteToThree(x1, y1, 0, SC)); }
      if (box.isEmpty()) box.copy(bounds);
      const c = box.getCenter(new THREE.Vector3()), sz = box.getSize(new THREE.Vector3()), pad = o.pad || 1.15;
      if (o.top) {                                     // near-orthographic plan of the box (narrow lens from far away)
        c.y = 0; const fov = 8, half = THREE.MathUtils.degToRad(fov / 2);
        const need = Math.max(sz.z / 2, sz.x / 2 / camera.aspect) * pad, d = need / Math.tan(half);
        camera.fov = fov; camera.far = Math.max(camera.far, d * 3); camera.updateProjectionMatrix(); orbit.maxDistance = d * 2;
        if (scene.fog) { savedFog = scene.fog; scene.fog = null; }
        camera.up.set(0, 0, -1); camera.position.set(c.x, d, c.z + 0.001); orbit.target.copy(c); camera.lookAt(c); orbit.update(); camera.up.set(0, 1, 0);
      } else {
        const r = Math.max(box.getBoundingSphere(new THREE.Sphere()).radius, size * 0.01) * pad;
        const vf = THREE.MathUtils.degToRad(camera.fov / 2), hf = Math.atan(Math.tan(vf) * camera.aspect);
        const d = r / Math.sin(Math.min(vf, hf)), a = THREE.MathUtils.degToRad(o.az ?? -35), e = THREE.MathUtils.degToRad(o.el ?? 32);
        camera.far = Math.max(camera.far, d * 4); camera.updateProjectionMatrix(); orbit.maxDistance = Math.max(orbit.maxDistance, d * 2);
        camera.position.set(c.x + Math.cos(a) * Math.cos(e) * d, c.y + Math.sin(e) * d, c.z + Math.sin(a) * Math.cos(e) * d);
        orbit.target.copy(c); camera.lookAt(c); orbit.update();
      }
      if (o.select) { selected = buildings.has(o.select) ? o.select : null; applyMaterials(); }
      renderer.render(scene, camera); if (labelsOn) labelRenderer.render(scene, camera);
      return { camera: camera.position.toArray(), target: c.toArray() };
    },
    render() { renderer.render(scene, camera); if (labelsOn) labelRenderer.render(scene, camera); },
    setDetail, detail: () => ({ on: detailOn, buildings: [...archB.keys()], meshes: [...archB.values()].reduce((a, r) => a + r.children.length, 0) }),
    // separate export of the architecture layer (never merged into site.glb): binary glTF as base64
    async exportDetail() {
      const was = detailOn; if (!was) setDetail(true);
      const { GLTFExporter } = await import('three/addons/exporters/GLTFExporter.js');
      const grp = new THREE.Group(); grp.name = 'ARCHITECTURE_LAYER';
      grp.userData = { note: 'Reference detail (estimated/conceptual skins). Not verified geometry; see architecture/*.json', units: DATA?.units };
      for (const r of archB.values()) grp.add(r.clone());
      const ids = [...archB.keys()];
      const buf = await new GLTFExporter().parseAsync(grp, { binary: true, onlyVisible: false });
      if (!was) setDetail(false);
      let bin = ''; const u8 = new Uint8Array(buf); for (let i = 0; i < u8.length; i += 0x8000) bin += String.fromCharCode(...u8.subarray(i, i + 0x8000));
      return { bytes: u8.length, base64: btoa(bin), buildings: ids };
    },
    buildings: () => [...buildings.keys()], selectBuilding, setLabels, units: () => UNITS, setMode, setView, setDisplay,
    setShade: (s) => setDisplay(s === 'provenance' ? 'provenance' : 'massing', { moveCamera: false }),
    state: () => ({ mode, display, selected, labels: labelsOn, comparing: CMP.on, frame: CMP.on ? CMP.list[CMP.i]?.name : null,
                    camera: camera.position.toArray().map((v) => +v.toFixed(3)), target: orbit.target.toArray().map((v) => +v.toFixed(3)),
                    fov: camera.fov, live: Object.fromEntries([...buildings].map(([id, r]) => [id, r.userData.live || 'glb'])),
                    drafts: [...drafts.keys()], version: DATA?.version, eye: fp.eye, feetY: fp.feetY }),
    stats: () => ({ meshes: pickables.length, by_status: counts, calls: renderer.info.render.calls, triangles: renderer.info.render.triangles,
                    bounds: { min: bounds.min.toArray(), max: bounds.max.toArray() } }),
    openCompare, closeCompare, compareNext: () => $('cmpNext').click(), cameras: () => (DATA?.cameras || []).length,
    reloadData, data: () => DATA, applyDraft(id, entry, spec) { drafts.set(id, { entry, spec }); syncBuildings(); },
    fpStep(seconds, codes = [], dt = 1 / 30) {                  // headless navigation check: hold keys for a while
      codes.forEach((k) => fp.keys.add(k));
      for (let i = 0; i < seconds / dt; i++) fp.update(dt);
      codes.forEach((k) => fp.keys.delete(k)); renderer.render(scene, camera);
      return { pos: camera.position.toArray(), feetY: fp.feetY };
    },
    teleport(east, north, headingDeg = 0) {
      if (mode !== 'walk') setMode('walk');
      fp.feetY = groundAt(east * SC, -north * SC, bounds.max.y + 10) ?? 0;
      camera.position.set(east * SC, fp.feetY + fp.eye, -north * SC);
      camera.rotation.set(0, -THREE.MathUtils.degToRad(headingDeg), 0, 'YXZ'); fp.start('walk', { feetY: fp.feetY });
      return { feetY: fp.feetY };
    },
    walkTest(seconds = 2, keysDown = ['KeyW']) {             // headless walk check: feet height and distance moved
      setMode('walk', { force: true }); const p0 = camera.position.clone();
      keysDown.forEach((k) => fp.keys.add(k));
      for (let i = 0; i < seconds * 30; i++) fp.update(1 / 30);
      keysDown.forEach((k) => fp.keys.delete(k)); renderer.render(scene, camera);
      return { feetY: fp.feetY, eye: camera.position.y - fp.feetY, moved: camera.position.distanceTo(p0) };
    },
  };
  if (!CAPTURE) renderer.setAnimationLoop(frame);
  else renderer.render(scene, camera);
}
main();
