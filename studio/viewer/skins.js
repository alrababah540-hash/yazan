// Architecture layer (reference detail) for the viewer: builds facade "skins" from projects/<slug>/architecture/*.json
// on top of the verified massing. Skins follow the masses exactly (same world masses and twist/taper as the massing
// code) and are separate objects named ARCH_<building>_<skin>; they are never pickable and never part of site.glb.
// Elements: grid (window grid texture), tiles (coloured tile screens), bands (floor slabs + glazing shell).
import * as THREE from 'three';
import { fv, toMasses, worldMasses } from '../web/massing.js';
import { siteToThree } from './footage.js';

const OFFSET = 0.06;          // skin shells sit this far (units) outside the mass faces, so they never z-fight

const rotPt = ([x, y], deg) => { const a = deg * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); return [x * c - y * s, x * s + y * c]; };
function centroid(fp) { return [fp.reduce((a, p) => a + p[0], 0) / fp.length, fp.reduce((a, p) => a + p[1], 0) / fp.length]; }
export function sectionAt(m, z) {                         // mass cross-section at height z (twist + taper as in rings())
  const f = Math.min(1, Math.max(0, (z - m.base) / (m.height || 1))), sc = 1 + (m.top - 1) * f, [cx, cy] = centroid(m.fp);
  return m.fp.map(([x, y]) => { const [u, v] = rotPt([(x - cx) * sc, (y - cy) * sc], m.twist * f); return [u + cx, v + cy]; });
}
function ccw(ring) { const a = ring.reduce((s, p, i) => { const q = ring[(i + 1) % ring.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0); return a >= 0 ? ring : [...ring].reverse(); }
function offsetRing(ring, d) {                            // outward offset of a CCW polygon (mitre, clamped)
  const n = ring.length, out = [];
  for (let i = 0; i < n; i++) {
    const p = ring[i], a = ring[(i + n - 1) % n], b = ring[(i + 1) % n];
    const e1 = [p[0] - a[0], p[1] - a[1]], e2 = [b[0] - p[0], b[1] - p[1]];
    const l1 = Math.hypot(...e1) || 1, l2 = Math.hypot(...e2) || 1;
    const n1 = [e1[1] / l1, -e1[0] / l1], n2 = [e2[1] / l2, -e2[0] / l2];
    let mx = n1[0] + n2[0], my = n1[1] + n2[1]; const ml = Math.hypot(mx, my) || 1; mx /= ml; my /= ml;
    const k = Math.min(3, 1 / Math.max(0.33, mx * n1[0] + my * n1[1]));
    out.push([p[0] + mx * d * k, p[1] + my * d * k]);
  }
  return out;
}
const color = (c, d = '#cccccc') => new THREE.Color(fv(c, d));

function faceOk(faces, cx, cy, nx, ny) {
  if (!faces) return true;
  if (faces.toward) return (faces.toward[0] - cx) * nx + (faces.toward[1] - cy) * ny > 0;
  if (faces.away) return (faces.away[0] - cx) * nx + (faces.away[1] - cy) * ny < 0;
  return true;
}

// side shell with world-unit UVs (u along the perimeter, v up), split into horizontal slices so twist/taper are followed
function shellGeometry(m, SC, faces, slices, off = OFFSET) {
  const pos = [], uv = [], z0 = Math.max(m.base, faces?.z_from ?? -Infinity), z1 = Math.min(m.base + m.height, faces?.z_to ?? Infinity);
  if (!(z1 > z0)) return null;
  // twisted/tapered masses are lofted from non-planar quads (rings() in massing.js) that bow out by up to ~1 % of an
  // edge length; the shell is sliced 4x finer and pushed out past that bow so the massing never shows through
  const warped = !!(m.twist || m.top !== 1);
  const n = Math.max(1, slices || (warped ? (Math.floor(Math.abs(m.twist) / 2) + 1) * 4 : 1));
  if (warped) off = Math.max(off, 0.5);
  for (let k = 0; k < n; k++) {
    const za = z0 + (z1 - z0) * k / n, zb = z0 + (z1 - z0) * (k + 1) / n;
    const ra = offsetRing(ccw(sectionAt(m, za)), off), rb = offsetRing(ccw(sectionAt(m, zb)), off);
    let u = 0;
    for (let i = 0; i < ra.length; i++) {
      const j = (i + 1) % ra.length, len = Math.hypot(ra[j][0] - ra[i][0], ra[j][1] - ra[i][1]);
      const ex = (ra[j][0] - ra[i][0]) / (len || 1), ey = (ra[j][1] - ra[i][1]) / (len || 1);
      const mx = (ra[i][0] + ra[j][0]) / 2, my = (ra[i][1] + ra[j][1]) / 2;
      if (len > 1e-6 && faceOk(faces, mx, my, ey, -ex)) {
        const A = siteToThree(...ra[i], za, SC), B = siteToThree(...ra[j], za, SC), C = siteToThree(...rb[j], zb, SC), D = siteToThree(...rb[i], zb, SC);
        for (const [P, s, t] of [[A, u, za], [B, u + len, za], [C, u + len, zb], [A, u, za], [C, u + len, zb], [D, u, zb]]) { pos.push(P.x, P.y, P.z); uv.push(s, t); }
      }
      u += len;
    }
  }
  if (!pos.length) return null;
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals();
  return g;
}

function cellTexture(draw, w, h, rows, cols) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  t.userData = { rows, cols };
  return t;
}
function gridMaterial(p) {
  const fr = '#' + color(p.frame_color).getHexString(), wi = '#' + color(p.window_color, '#222222').getHexString(), r = Math.min(0.9, Math.max(0.1, fv(p.window_ratio, 0.55)));
  const tex = cellTexture((g, w, h) => { g.fillStyle = fr; g.fillRect(0, 0, w, h); g.fillStyle = wi; const mw = w * (1 - r) / 2, mh = h * (1 - r) / 2; g.fillRect(mw, mh, w - 2 * mw, h - 2 * mh); }, 64, 64);
  tex.repeat.set(1 / fv(p.col_pitch, 4), 1 / fv(p.row_pitch, 4));
  return new THREE.MeshLambertMaterial({ map: tex });
}
function tilesMaterial(p) {
  const pal = fv(p.palette, ['#dddddd']), N = 8; let s = (p.seed ?? 7) >>> 0;
  const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const tex = cellTexture((g, w, h) => {
    const cw = w / N, ch = h / N;
    for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
      g.fillStyle = (i + j) % 2 ? '#1d2023' : pal[Math.floor(rnd() * pal.length)];   // chequer of tiles and glazing
      g.fillRect(i * cw, j * ch, cw, ch);
    }
  }, 256, 256);
  tex.repeat.set(1 / (fv(p.col_pitch, 2) * N), 1 / (fv(p.row_pitch, 2) * N));
  return new THREE.MeshLambertMaterial({ map: tex });
}
function bandsGeometry(m, p, SC, faces) {
  const pitch = Math.max(0.5, fv(p.pitch, 4)), depth = fv(p.depth, 1), th = Math.max(0.05, fv(p.thickness, 0.6));
  const z0 = Math.max(m.base + fv(p.start, pitch), faces?.z_from ?? -Infinity), z1 = Math.min(m.base + m.height, faces?.z_to ?? Infinity);
  const pos = [];
  const quad = (a, b, c, d) => { for (const P of [a, b, c, a, c, d]) pos.push(P.x, P.y, P.z); };
  for (let z = z0; z <= z1 + 1e-6; z += pitch) {
    const zt = Math.min(z, m.base + m.height), zb = zt - th;
    const inner = ccw(sectionAt(m, zt)), outer = offsetRing(inner, depth), n = inner.length;
    const T = (r, i, zz) => siteToThree(...r[i], zz, SC);
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n;
      quad(T(inner, i, zt), T(inner, j, zt), T(outer, j, zt), T(outer, i, zt));      // top
      quad(T(outer, i, zb), T(outer, j, zb), T(inner, j, zb), T(inner, i, zb));      // underside
      quad(T(outer, i, zb), T(outer, j, zb), T(outer, j, zt), T(outer, i, zt));      // edge
    }
  }
  if (!pos.length) return null;
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals();
  return g;
}

// one Group per building: ARCH_<id> containing ARCH_<id>_<skin>[_<mass>] meshes; userData keeps class/status/sources
export function buildSkins(arch, entry, spec, SC) {
  const sp = JSON.parse(JSON.stringify(spec)); toMasses(sp);
  const W = worldMasses(entry, sp), ids = (sp.masses || []).map((m, k) => m.id || 'M' + (k + 1));
  const root = new THREE.Group(); root.name = 'ARCH_' + arch.building;
  root.userData = { architecture_layer: true, building_id: arch.building };
  for (const s of arch.skins || []) {
    const sel = s.masses.includes('*') ? W.map((_, k) => k) : s.masses.map((id) => ids.indexOf(id)).filter((k) => k >= 0);
    const statuses = []; (function walk(o) { if (o && typeof o === 'object') { if ('value' in o && o.status) statuses.push(o.status); else Object.values(o).forEach(walk); } })(s);
    const status = statuses.includes('conceptual') ? 'conceptual' : 'estimated';
    for (const k of sel) {
      const m = W[k], meshes = [];
      if (s.element === 'grid' || s.element === 'tiles') {
        const g = shellGeometry(m, SC, s.faces, 0, s.element === 'tiles' ? OFFSET * 3 : OFFSET);   // tiles sit in front of a grid
        if (g) meshes.push(new THREE.Mesh(g, s.element === 'grid' ? gridMaterial(s.params) : tilesMaterial(s.params)));
      } else if (s.element === 'bands') {
        const sh = shellGeometry(m, SC, s.faces);
        if (sh && s.params.glazing_color) meshes.push(new THREE.Mesh(sh, new THREE.MeshStandardMaterial({ color: color(s.params.glazing_color), roughness: 0.25, metalness: 0.3 })));
        const g = bandsGeometry(m, s.params, SC, s.faces);
        if (g) meshes.push(new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: color(s.params.color, '#f2f2f2') })));
      }
      meshes.forEach((mesh, i) => {
        mesh.name = `ARCH_${arch.building}_${s.id}_${ids[k]}${i ? '_' + i : ''}`;
        mesh.castShadow = mesh.receiveShadow = true;
        mesh.raycast = () => {};
        mesh.userData = { architecture_layer: true, skin: s.id, element: s.element, class: s.class, status, sources: s.sources };
        root.add(mesh);
      });
    }
  }
  return root;
}
