// Footage comparison: puts the 3D camera exactly where a registered source frame was taken (pose and focal
// length from the reconstruction's cameras.json) and draws the model over the original image.
// Controls: model opacity, swipe divider, outline-only, ground on/off, previous/next frame.
// Lens distortion (k1, about 1-2 px at the image edge here) is not applied to the 3D render.
import * as THREE from 'three';
import { project } from '../web/massing.js';

// site frame (x east-ish, y, z up) -> three.js (x, y up, -z), times the units scale
export const siteToThree = (x, y, z, sc = 1) => new THREE.Vector3(x * sc, z * sc, -y * sc);

export function poseCamera(camera, cam, sc = 1) {
  const R = cam.R, t = cam.t, K = cam.K, W = cam.width, H = cam.height;
  // camera centre C = -R^T t; camera axes in the site frame are the rows of R (OpenCV: x right, y down, z forward)
  const C = [0, 1, 2].map((i) => -(R[0][i] * t[0] + R[1][i] * t[1] + R[2][i] * t[2]));
  const ax = (r, s = 1) => siteToThree(R[r][0] * s, R[r][1] * s, R[r][2] * s, 1).normalize();
  const right = ax(0), up = ax(1, -1), back = ax(2, -1);
  camera.position.copy(siteToThree(C[0], C[1], C[2], sc));
  camera.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(right, up, back));
  camera.up.set(0, 1, 0);
  camera.fov = THREE.MathUtils.radToDeg(2 * Math.atan(H / 2 / K.fy));
  camera.aspect = W / H;
  camera.updateProjectionMatrix();
  const P = camera.projectionMatrix.elements;                 // principal point offset (cx, cy)
  P[8] = 1 - (2 * K.cx) / W; P[9] = (2 * K.cy) / H - 1;
  camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
}

// fraction of a building's mass corners that a source camera sees (in front, inside the image)
export function visibility(cam, masses) {
  let n = 0, ok = 0;
  for (const m of masses) for (const z of [m.base, m.base + m.height]) for (const [x, y] of m.fp) {
    const [u, v, d] = project(cam, [x, y, z]); n++;
    if (d > 0 && u >= 0 && v >= 0 && u < cam.width && v < cam.height) ok++;
  }
  return n ? ok / n : 0;
}

// cameras ordered for a building: best-visible first, spread over azimuth; or all cameras in capture order
export function rankCameras(cams, masses) {
  if (!masses) return cams.slice();
  const vis = cams.map((c) => [visibility(c, masses), c]).filter(([v]) => v >= 0.6).sort((a, b) => b[0] - a[0]);
  const out = [], rest = [];
  for (const [, c] of vis) {
    if (out.every((q) => Math.abs(((c.view_azimuth_deg - q.view_azimuth_deg + 540) % 360) - 180) > 25)) out.push(c); else rest.push(c);
  }
  return out.concat(rest);
}
