// Real Estate 3D Studio viewer: orbit, first-person walk, deterministic fly-through, provenance shading.
// URL: /viewer/?project=<slug>[&glb=<url>][&mode=orbit|walk|cine][&shade=provenance][&capture=1]
// Test/capture hooks: window.__studio = { ready, renderAt(t), duration, setMode, setShade, stats() }
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { PointerLockControls } from 'three/addons/controls/PointerLockControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const Q = new URLSearchParams(location.search);
const SLUG = Q.get('project');
const CAPTURE = Q.get('capture') === '1';
const GLB = Q.get('glb') || (SLUG ? `/projects/${SLUG}/export/site.glb` : null);
const STATUS_COLORS = { confirmed: 0x2e9e5b, measured: 0x2f6fd1, estimated: 0xe3a21a, conceptual: 0x8e5cc4, placeholder: 0xc9473d, symbolic: 0x8a8f98, none: 0xffffff };
const $ = (id) => document.getElementById(id);
if (CAPTURE) document.body.classList.add('capture');

const msg = (t) => { const m = $('msg'); m.hidden = !t; m.textContent = t || ''; };

// ---------- renderer / scene
const canvas = $('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: CAPTURE, logarithmicDepthBuffer: true })   // site layers are mm apart; walk view needs near 5 cm;
renderer.setPixelRatio(CAPTURE ? 1 : Math.min(devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
scene.background = new THREE.Color(0xdfe7ef);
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

// ---------- state
let site = null, bounds = null, size = 100, center = new THREE.Vector3();
let mode = 'orbit', shade = 'material';
let cfg = { eye_height_m: 1.6, walk_speed_mps: 1.4, run_multiplier: 3, start: null,
            cinematic: { seconds: 8, fps: 30, width: 1280, height: 720, orbit_turns: 0.35 } };
const meshes = [];                     // pickable / collidable meshes
const origMat = new Map();
const provMats = {};
for (const [k, c] of Object.entries(STATUS_COLORS)) provMats[k] = new THREE.MeshLambertMaterial({ color: c });

function statusOf(o) {
  for (let n = o; n; n = n.parent) {
    if (n.userData && n.userData.provenance_status) return { node: n, status: n.userData.symbolic ? 'symbolic' : n.userData.provenance_status };
  }
  return { node: o, status: 'none' };
}

// ---------- controls
const orbit = new OrbitControls(camera, canvas);
orbit.enableDamping = !CAPTURE;
orbit.maxPolarAngle = Math.PI * 0.495;           // stay above ground
const walk = new PointerLockControls(camera, document.body);
const keys = new Set();
addEventListener('keydown', (e) => { keys.add(e.code); });
addEventListener('keyup', (e) => keys.delete(e.code));

function resize() {
  const w = CAPTURE ? cfg.cinematic.width : innerWidth, h = CAPTURE ? cfg.cinematic.height : innerHeight;
  renderer.setSize(w, h, !CAPTURE);
  if (CAPTURE) { canvas.style.width = w + 'px'; canvas.style.height = h + 'px'; }
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
addEventListener('resize', resize);

// ---------- ground + collision (walk mode)
const down = new THREE.Raycaster(), across = new THREE.Raycaster();
const DOWN = new THREE.Vector3(0, -1, 0);
const STEP = 0.45, RADIUS = 0.35;
let feetY = 0;
function groundAt(x, z, fromY) {
  down.set(new THREE.Vector3(x, fromY, z), DOWN);
  down.far = 1000;
  const h = down.intersectObjects(meshes, false).find((i) => statusOf(i.object).status !== 'symbolic');
  return h ? h.point.y : null;
}
function blocked(pos, dir, dist) {
  for (const hgt of [0.5, 1.3]) {
    across.set(new THREE.Vector3(pos.x, feetY + hgt, pos.z), dir);
    across.far = dist + RADIUS;
    if (across.intersectObjects(meshes, false).length) return true;
  }
  return false;
}
function walkStep(dt) {
  const speed = cfg.walk_speed_mps * ((keys.has('ShiftLeft') || keys.has('ShiftRight')) ? cfg.run_multiplier : 1);
  const f = (keys.has('KeyW') || keys.has('ArrowUp') ? 1 : 0) - (keys.has('KeyS') || keys.has('ArrowDown') ? 1 : 0);
  const r = (keys.has('KeyD') || keys.has('ArrowRight') ? 1 : 0) - (keys.has('KeyA') || keys.has('ArrowLeft') ? 1 : 0);
  if (!f && !r) return;
  const fwd = new THREE.Vector3(); camera.getWorldDirection(fwd); fwd.y = 0; fwd.normalize();
  const right = new THREE.Vector3().crossVectors(fwd, camera.up).normalize();
  const move = fwd.multiplyScalar(f).add(right.multiplyScalar(r)).normalize().multiplyScalar(speed * dt);
  const dist = move.length(), dir = move.clone().normalize();
  if (blocked(camera.position, dir, dist)) return;
  const nx = camera.position.x + move.x, nz = camera.position.z + move.z;
  const g = groundAt(nx, nz, feetY + STEP);
  if (g === null || g < feetY - 3) return;      // no ground / sheer drop: stay
  feetY = g;
  camera.position.set(nx, feetY + cfg.eye_height_m, nz);
}

function startWalk() {
  let x, z;
  if (cfg.start && Array.isArray(cfg.start.position)) {
    [x, z] = [cfg.start.position[0], -cfg.start.position[1]];         // site metres (E, N) -> three (x, -z)
  } else {
    x = center.x; z = bounds.max.z - 2;                                // south edge of the site, facing north
  }
  const g = groundAt(x, z, bounds.max.y + 10);
  feetY = g ?? 0;
  camera.position.set(x, feetY + cfg.eye_height_m, z);
  camera.rotation.set(0, cfg.start?.heading_deg ? -THREE.MathUtils.degToRad(cfg.start.heading_deg) : 0, 0, 'YXZ');
}

// ---------- fly-through (deterministic: same t -> same frame)
function cineCamera(t) {
  const c = cfg.cinematic, u = THREE.MathUtils.clamp(t / c.seconds, 0, 1);
  const e = u * u * (3 - 2 * u);                                       // smoothstep
  const a = -Math.PI / 2 - 0.6 + e * c.orbit_turns * Math.PI * 2;
  const r = size * (1.05 - 0.25 * e), h = size * (0.55 - 0.25 * e);
  camera.position.set(center.x + Math.cos(a) * r, center.y + h, center.z - Math.sin(a) * r);
  camera.lookAt(center.x, center.y + size * 0.04, center.z);
}

// ---------- modes / shading
function setMode(m) {
  if (m === mode) return;
  if (mode === 'walk') walk.unlock();
  mode = m;
  orbit.enabled = m === 'orbit';
  document.querySelectorAll('[data-mode]').forEach((b) => b.classList.toggle('on', b.dataset.mode === m));
  $('help').textContent = {
    orbit: 'Drag to orbit · scroll to zoom · click an element for its sources',
    walk: 'Click to look around · WASD/arrows to walk · Shift to run · Esc to release · click (while looking) inspects the centre',
    cine: 'Fly-through preview (same path as the rendered video)',
  }[m];
  if (m === 'walk') startWalk();
  if (m === 'orbit') frameAll();
  cineT0 = performance.now();
}
function setShade(s) {
  shade = s;
  for (const m of meshes) m.material = s === 'provenance' ? provMats[statusOf(m).status] : origMat.get(m);
  $('legend').hidden = s !== 'provenance';
  document.querySelectorAll('[data-shade]').forEach((b) => b.classList.toggle('on', b.dataset.shade === s));
}
document.querySelectorAll('[data-mode]').forEach((b) => b.addEventListener('click', () => setMode(b.dataset.mode)));
document.querySelectorAll('[data-shade]').forEach((b) => b.addEventListener('click', () => setShade(b.dataset.shade)));

function frameAll() {
  camera.position.set(center.x + size * 0.6, center.y + size * 0.55, center.z + size * 0.75);
  orbit.target.copy(center);
  orbit.update();
}

// ---------- picking / info panel
const picker = new THREE.Raycaster();
let downAt = null;
canvas.addEventListener('pointerdown', (e) => { downAt = [e.clientX, e.clientY]; });
canvas.addEventListener('pointerup', (e) => {
  if (mode === 'walk') {
    if (!walk.isLocked) { walk.lock(); return; }
    pick(new THREE.Vector2(0, 0));
    return;
  }
  if (!downAt || Math.hypot(e.clientX - downAt[0], e.clientY - downAt[1]) > 4) return;
  const rect = canvas.getBoundingClientRect();
  pick(new THREE.Vector2(((e.clientX - rect.left) / rect.width) * 2 - 1, -((e.clientY - rect.top) / rect.height) * 2 + 1));
});
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
function pick(ndc) {
  picker.setFromCamera(ndc, camera);
  const hit = picker.intersectObjects(meshes, false)[0];
  const box = $('info');
  if (!hit) { box.hidden = true; return; }
  const { node, status } = statusOf(hit.object);
  const d = node.userData || {};
  const facts = String(d.provenance_facts || '').split(';').filter(Boolean).map((f) => {
    const [path, rest] = f.split('='); const [st, src] = (rest || '').split('@');
    return `<tr><td><code>${esc(path)}</code></td><td class="nw">${esc(st)}</td><td>${esc(src || '—')}</td></tr>`;
  }).join('');
  const color = '#' + STATUS_COLORS[status].toString(16).padStart(6, '0');
  box.innerHTML = `<h3>${esc(node.name)}</h3>
    <span class="st" style="background:${color}">${esc(status)}</span>
    ${d.component ? ` · ${esc(d.component)}` : ''}${d.building_id ? ` · building ${esc(d.building_id)}` : ''}
    ${d.symbolic ? '<p>Symbolic element: position/height from the site data, shape is generic.</p>' : ''}
    <p>Status is the weakest of the facts this element was built from.</p>
    <table><tr><td><b>fact</b></td><td><b>status</b></td><td><b>source</b></td></tr>${facts}</table>`;
  box.hidden = false;
}

// ---------- main loop
const clock = new THREE.Clock();
let cineT0 = performance.now();
function frame() {
  const dt = Math.min(clock.getDelta(), 0.1);
  if (mode === 'walk' && walk.isLocked) walkStep(dt);
  else if (mode === 'cine') cineCamera(((performance.now() - cineT0) / 1000) % (cfg.cinematic.seconds + 1));
  else if (mode === 'orbit') orbit.update();
  renderer.render(scene, camera);
}

// ---------- load
async function getJSON(url) { try { const r = await fetch(url); return r.ok ? r.json() : null; } catch { return null; } }
async function main() {
  if (!GLB) { msg('No project given: open /viewer/?project=<slug>'); $('ptitle').textContent = 'No project'; return; }
  const [proj, scn] = await Promise.all([SLUG ? getJSON(`/api/projects/${SLUG}`) : null, SLUG ? getJSON(`/projects/${SLUG}/scenes/walkthrough.json`) : null]);
  if (scn) cfg = { ...cfg, ...scn, cinematic: { ...cfg.cinematic, ...(scn.cinematic || {}) } };
  $('ptitle').textContent = proj ? `${proj.name}${proj.status === 'sample_fixture' ? ' (synthetic sample)' : ''}` : (SLUG || GLB);
  document.title = `${$('ptitle').textContent} · Real Estate 3D Studio`;
  resize();
  msg('Loading model…');
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  let gltf;
  try { gltf = await loader.loadAsync(GLB); } catch (e) {
    msg(`No model yet (${GLB}). Run the build and export stages first.`); window.__studio = { ready: false, error: String(e) }; return;
  }
  site = gltf.scene;
  scene.add(site);
  site.traverse((o) => {
    if (!o.isMesh) return;
    meshes.push(o);
    origMat.set(o, o.material);
    const st = statusOf(o).status;
    o.castShadow = st !== 'none' && !/water|ground|lawn|hardscape|planting|road/i.test(o.name);
    o.receiveShadow = true;
  });
  bounds = new THREE.Box3().setFromObject(site);
  bounds.getCenter(center);
  center.y = 0;
  size = Math.max(bounds.max.x - bounds.min.x, bounds.max.z - bounds.min.z, 10);
  camera.near = Math.max(0.05, size / 5000); camera.far = size * 20; camera.updateProjectionMatrix();
  scene.fog = new THREE.Fog(scene.background, size * 3, size * 12);
  sun.position.set(center.x - size * 0.5, size * 0.9, center.z + size * 0.35);
  sun.target.position.copy(center);
  const sc = sun.shadow.camera, half = size * 0.75;
  Object.assign(sc, { left: -half, right: half, top: half, bottom: -half, near: 1, far: size * 3 });
  sc.updateProjectionMatrix();
  frameAll();
  msg('');
  const want = Q.get('mode');
  if (want && want !== 'orbit') setMode(want);
  if (Q.get('shade') === 'provenance') setShade('provenance');
  const counts = {};
  for (const m of meshes) { const s = statusOf(m).status; counts[s] = (counts[s] || 0) + 1; }
  window.__studio = {
    ready: true,
    duration: cfg.cinematic.seconds,
    fps: cfg.cinematic.fps,
    renderAt(t) { cineCamera(t); renderer.render(scene, camera); },
    renderStill() { frameAll(); renderer.render(scene, camera); },
    setMode, setShade,
    stats: () => ({ meshes: meshes.length, by_status: counts, calls: renderer.info.render.calls, triangles: renderer.info.render.triangles,
                    bounds: { min: bounds.min.toArray(), max: bounds.max.toArray() } }),
    teleport(east, north, headingDeg = 0) {                  // site metres; heading 0 = facing north
      if (mode !== 'walk') setMode('walk');
      feetY = groundAt(east, -north, bounds.max.y + 10) ?? 0;
      camera.position.set(east, feetY + cfg.eye_height_m, -north);
      camera.rotation.set(0, -THREE.MathUtils.degToRad(headingDeg), 0, 'YXZ');
      return { feetY };
    },
    walkTest(seconds = 2, keysDown = ['KeyW']) {             // headless walk check: returns feet height and distance moved
      setMode('walk'); const p0 = camera.position.clone(); keysDown.forEach((k) => keys.add(k));
      for (let i = 0; i < seconds * 30; i++) walkStep(1 / 30);
      keysDown.forEach((k) => keys.delete(k)); renderer.render(scene, camera);
      return { feetY, eye: camera.position.y - feetY, moved: camera.position.distanceTo(p0) };
    },
  };
  if (!CAPTURE) renderer.setAnimationLoop(frame);
  else renderer.render(scene, camera);
}
main();
