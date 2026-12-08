// First-person navigation for the studio viewer: walk (ground-following, collision) and free-fly.
// Look: drag with mouse or one finger. Move: WASD/arrows, or the on-screen joystick on touch devices.
// Fly up/down: E/Space and Q/C, or the ▲/▼ buttons. Shift = faster. Wheel (fly) = speed.
import * as THREE from 'three';

export class FirstPerson {
  constructor(camera, dom, opts) {
    this.camera = camera; this.dom = dom; this.o = opts;       // opts: groundAt(x,z,fromY), blocked(pos,dir,dist,feetY), onTap(clientX, clientY)
    this.mode = null;                                          // 'walk' | 'fly' | null (inactive)
    this.yaw = 0; this.pitch = 0; this.feetY = 0;
    this.keys = new Set(); this.joy = { x: 0, y: 0 }; this.vert = 0; this.speedMul = 1;
    this.eye = 1.6; this.walkSpeed = 1.4; this.flySpeed = 10; this.run = 3;
    this._drag = null;
    addEventListener('keydown', (e) => { if (this.mode && !e.target.closest('input,select,textarea')) { this.keys.add(e.code); if (e.code.startsWith('Arrow') || e.code === 'Space') e.preventDefault(); } });
    addEventListener('keyup', (e) => this.keys.delete(e.code));
    addEventListener('blur', () => this.keys.clear());
    dom.addEventListener('pointerdown', (e) => {
      if (!this.mode) return;
      this._drag = { id: e.pointerId, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: performance.now() };
      try { dom.setPointerCapture(e.pointerId); } catch { /* synthetic or ended pointer */ }
    });
    dom.addEventListener('pointermove', (e) => {
      const d = this._drag; if (!this.mode || !d || d.id !== e.pointerId) return;
      const k = (e.pointerType === 'touch' ? 0.006 : 0.004);
      this.yaw -= (e.clientX - d.x) * k; this.pitch -= (e.clientY - d.y) * k;
      this.pitch = THREE.MathUtils.clamp(this.pitch, -1.45, 1.45);
      d.x = e.clientX; d.y = e.clientY; this.apply();
    });
    const end = (e) => {
      const d = this._drag; if (!d || d.id !== e.pointerId) return;
      this._drag = null;
      if (Math.hypot(e.clientX - d.x0, e.clientY - d.y0) < 6 && performance.now() - d.t < 400) this.o.onTap?.(e.clientX, e.clientY);
    };
    dom.addEventListener('pointerup', end); dom.addEventListener('pointercancel', end);
    dom.addEventListener('wheel', (e) => {
      if (this.mode !== 'fly') return;
      e.preventDefault();
      this.speedMul = THREE.MathUtils.clamp(this.speedMul * (e.deltaY > 0 ? 0.85 : 1.18), 0.1, 20);
      this.o.onSpeed?.(this.speedMul);
    }, { passive: false });
  }

  bindTouch(joyEl, knobEl, upEl, downEl) {
    let id = null, cx = 0, cy = 0, R = 1;
    const set = (x, y) => {
      const dx = x - cx, dy = y - cy, l = Math.hypot(dx, dy), s = l > R ? R / l : 1;
      this.joy.x = (dx * s) / R; this.joy.y = (dy * s) / R;
      knobEl.style.transform = `translate(${dx * s}px, ${dy * s}px)`;
    };
    joyEl.addEventListener('pointerdown', (e) => {
      e.stopPropagation(); id = e.pointerId; try { joyEl.setPointerCapture(e.pointerId); } catch { /* ended pointer */ }
      const r = joyEl.getBoundingClientRect(); cx = r.left + r.width / 2; cy = r.top + r.height / 2; R = r.width / 2 - 10; set(e.clientX, e.clientY);
    });
    joyEl.addEventListener('pointermove', (e) => { if (e.pointerId === id) set(e.clientX, e.clientY); });
    const up = (e) => { if (e.pointerId !== id) return; id = null; this.joy.x = this.joy.y = 0; knobEl.style.transform = ''; };
    joyEl.addEventListener('pointerup', up); joyEl.addEventListener('pointercancel', up);
    for (const [el, v] of [[upEl, 1], [downEl, -1]]) {
      el.addEventListener('pointerdown', (e) => { e.stopPropagation(); this.vert = v; });
      for (const ev of ['pointerup', 'pointerleave', 'pointercancel']) el.addEventListener(ev, () => { if (this.vert === v) this.vert = 0; });
    }
  }

  // take over the camera from its current pose
  start(mode, { feetY = null } = {}) {
    this.mode = mode;
    const e = new THREE.Euler().setFromQuaternion(this.camera.quaternion, 'YXZ');
    this.yaw = e.y; this.pitch = mode === 'walk' ? THREE.MathUtils.clamp(e.x, -0.5, 0.5) : e.x;
    if (feetY !== null) this.feetY = feetY;
    this.camera.up.set(0, 1, 0);
    this.apply();
  }
  stop() { this.mode = null; this.keys.clear(); this.joy.x = this.joy.y = 0; this.vert = 0; }
  apply() { this.camera.quaternion.setFromEuler(new THREE.Euler(this.pitch, this.yaw, 0, 'YXZ')); }

  input() {
    const k = this.keys;
    let f = (k.has('KeyW') || k.has('ArrowUp') ? 1 : 0) - (k.has('KeyS') || k.has('ArrowDown') ? 1 : 0) - this.joy.y;
    let r = (k.has('KeyD') || k.has('ArrowRight') ? 1 : 0) - (k.has('KeyA') || k.has('ArrowLeft') ? 1 : 0) + this.joy.x;
    const u = (k.has('KeyE') || k.has('Space') ? 1 : 0) - (k.has('KeyQ') || k.has('KeyC') ? 1 : 0) + this.vert;
    const fast = k.has('ShiftLeft') || k.has('ShiftRight');
    f = THREE.MathUtils.clamp(f, -1, 1); r = THREE.MathUtils.clamp(r, -1, 1);
    return { f, r, u: THREE.MathUtils.clamp(u, -1, 1), fast };
  }

  update(dt) {
    if (!this.mode) return;
    const { f, r, u, fast } = this.input();
    if (!f && !r && !u) return;
    const fwd = new THREE.Vector3(); this.camera.getWorldDirection(fwd);
    if (this.mode === 'walk') {
      fwd.y = 0; fwd.normalize();
      const right = new THREE.Vector3().crossVectors(fwd, new THREE.Vector3(0, 1, 0)).normalize();
      const move = fwd.multiplyScalar(f).add(right.multiplyScalar(r));
      if (move.lengthSq() < 1e-9) return;
      move.normalize().multiplyScalar(this.walkSpeed * (fast ? this.run : 1) * dt);
      this.walkMove(move);
    } else {
      const right = new THREE.Vector3().crossVectors(fwd, new THREE.Vector3(0, 1, 0)).normalize();
      const move = fwd.multiplyScalar(f).add(right.multiplyScalar(r)).add(new THREE.Vector3(0, u, 0));
      if (move.lengthSq() < 1e-9) return;
      move.normalize().multiplyScalar(this.flySpeed * this.speedMul * (fast ? this.run : 1) * dt);
      this.camera.position.add(move);
      const g = this.o.groundAt(this.camera.position.x, this.camera.position.z, this.camera.position.y + 1e4);
      if (g !== null && this.camera.position.y < g + this.eye * 0.5) this.camera.position.y = g + this.eye * 0.5;   // never under the ground
    }
  }

  walkMove(move) {
    const dist = move.length(), dir = move.clone().normalize(), p = this.camera.position;
    if (this.o.blocked(p, dir, dist, this.feetY)) {                       // slide along the wall: try each axis
      for (const ax of [new THREE.Vector3(Math.sign(move.x), 0, 0), new THREE.Vector3(0, 0, Math.sign(move.z))]) {
        const d = Math.abs(ax.x ? move.x : move.z);
        if (d > 1e-6 && !this.o.blocked(p, ax, d, this.feetY)) return this.walkMove(ax.multiplyScalar(d));
      }
      return;
    }
    const nx = p.x + move.x, nz = p.z + move.z;
    const g = this.o.groundAt(nx, nz, this.feetY + this.eye * 0.3);
    if (g === null || g < this.feetY - this.eye * 2) return;            // no ground / sheer drop: stay
    this.feetY = g;
    p.set(nx, g + this.eye, nz);
  }
}
