// Bicycle dynamics, input and cameras
import * as THREE from 'three';
const ROLL = { road: .0065, cycle: .0065, paving: .010, gravel: .018, grass: .050, ground: .035 }, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
export class Input {
  constructor(el, on) {
    this.k = new Set(); this.yaw = 0; this.pitch = 0; this.idle = 9; this.zoom = 1; this.on = on; this.enabled = false; this.sens = 1; this.inv = false; this.touch = null; const P = new Map(); let pinch = 0, tap = null;
    addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey) return; if (!this.enabled && e.code !== 'Escape' && e.code !== 'KeyM') return; if (!e.repeat) { this.k.add(e.code); on(e.code); } if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space'].includes(e.code)) e.preventDefault(); });
    addEventListener('keyup', e => this.k.delete(e.code)); addEventListener('blur', () => this.k.clear());
    // one pointer looks around, two pinch to zoom; positions are tracked here because movementX is unreliable for touch
    const span = () => { const [a, b] = [...P.values()]; return Math.hypot(a.x - b.x, a.y - b.y) || 1; };
    el.addEventListener('pointerdown', e => { if (P.size > 1) return; P.set(e.pointerId, { x: e.clientX, y: e.clientY }); el.setPointerCapture(e.pointerId); tap = P.size === 1 && e.pointerType !== 'mouse' ? { x: e.clientX, y: e.clientY, t: e.timeStamp } : null; if (P.size === 2) pinch = span(); });
    el.addEventListener('pointermove', e => { const p = P.get(e.pointerId); if (!p) return; const dx = e.clientX - p.x, dy = e.clientY - p.y, k = e.pointerType === 'touch' ? 1.4 : 1; p.x = e.clientX; p.y = e.clientY; if (tap && Math.hypot(p.x - tap.x, p.y - tap.y) > 9) tap = null; this.idle = 0;
      if (P.size === 2) { const s = span(); this.zoom = clamp(this.zoom * pinch / s, .45, 5); pinch = s; return; } this.yaw -= dx * .0042 * k * this.sens; this.pitch = clamp(this.pitch + dy * .0035 * k * this.sens * (this.inv ? -1 : 1), -1.1, 1.2); });
    const up = e => { if (!P.delete(e.pointerId)) return; if (tap && e.type === 'pointerup' && e.timeStamp - tap.t < 350) on('Tap'); tap = null; }; for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) el.addEventListener(t, up);
    el.addEventListener('wheel', e => { this.zoom = clamp(this.zoom * Math.exp(e.deltaY * .001), .45, 5); e.preventDefault(); }, { passive: false });
  }
  read(dt) {
    const k = this.k, d = (...c) => c.some(q => k.has(q)); let s = (d('KeyA', 'ArrowLeft') ? 1 : 0) - (d('KeyD', 'ArrowRight') ? 1 : 0), p = d('KeyW', 'ArrowUp') ? 1 : 0, b = d('KeyS', 'ArrowDown') ? 1 : 0, sp = d('ShiftLeft', 'ShiftRight'); const T = this.touch; if (T) { if (T.steer) s = T.steer; p = Math.max(p, T.pedal); b = Math.max(b, T.brake); sp ||= T.sprint; }
    const g = navigator.getGamepads?.()[0]; if (g?.connected) { const dz = v => Math.abs(v) < .14 ? 0 : v; if (dz(g.axes[0])) s = -g.axes[0]; p = Math.max(p, g.buttons[7]?.value || 0); b = Math.max(b, g.buttons[6]?.value || 0); sp ||= g.buttons[0]?.pressed; const rx = dz(g.axes[2] || 0), ry = dz(g.axes[3] || 0); if (rx || ry) { this.yaw -= rx * 2.4 * dt; this.pitch = clamp(this.pitch + ry * 1.6 * dt, -1.1, 1.2); this.idle = 0; } const now = g.buttons.map(q => q.pressed), was = this._gb || []; [[2, 'Space'], [3, 'KeyC'], [9, 'Escape'], [8, 'KeyM']].forEach(([i, c]) => { if (now[i] && !was[i]) this.on(c); }); this._gb = now; }
    this.idle += dt; return { steer: this.enabled ? s : 0, pedal: this.enabled ? p : 0, brake: this.enabled ? b : 0, sprint: sp };
  }
}
export class Rider {
  constructor(village, model) { this.v = village; this.m = model; this.p = new THREE.Vector3(); this.speed = 0; this.yaw = 0; this.steer = 0; this.lean = 0; this.pitch = 0; this.dist = 0; this.safe = null; this.surface = 'road'; this.pedaling = false; this.bump = 0; this.power = 0; }
  place(x, z, yaw) { this.p.set(x, this.v.height(x, z), z); this.speed = 0; if (yaw !== undefined) this.yaw = yaw; this.steer = this.lean = 0; this.safe = [x, z, this.yaw]; this.sync(0); }
  step(dt, i) {
    const v = this.v; let s = this.speed; this.surface = v.surface(this.p.x, this.p.z);
    const f = [-Math.sin(this.yaw), -Math.cos(this.yaw)], hf = v.height(this.p.x + f[0] * .55, this.p.z + f[1] * .55), hr = v.height(this.p.x - f[0] * .55, this.p.z - f[1] * .55), slope = (hf - hr) / 1.1, M = 94;
    this.power = damp(this.power, i.pedal * (i.sprint ? 720 : 250), 3, dt); let F = this.power > 5 ? Math.min(this.power / Math.max(s, 1.3), i.sprint ? 190 : 120) : 0; this.pedaling = i.pedal > .05 && s > -.2;
    F -= Math.sign(s) * (ROLL[this.surface] * M * 9.81 * Math.min(1, Math.abs(s) * 2)) + .5 * 1.2 * .5 * s * Math.abs(s) + M * 9.81 * slope * .7; this.braking = i.brake > .05 && s > .3;
    if (i.brake > .05) { if (s > .25) F -= i.brake * 430; else F = s > -1.3 ? -70 * i.brake : 0; } s += F / M * dt; if (i.brake > .05 && this.speed > .25 && s < 0) s = 0; if (!i.pedal && !(i.brake > .05) && Math.abs(s) < .12) s = 0;
    const as = Math.abs(s), mx = Math.min(.62, Math.atan(1.1 * 4.2 / Math.max(as * as, .1))); this.steer = damp(this.steer, i.steer * mx, i.steer ? 4.2 : 6.5, dt); const w = s * Math.tan(this.steer) / 1.1; this.yaw += w * dt; this.lean = damp(this.lean, clamp(Math.atan(s * w / 9.81), -.6, .6), 7, dt);
    this.p.x -= Math.sin(this.yaw) * s * dt; this.p.z -= Math.cos(this.yaw) * s * dt; this.hit = 0;
    for (const o of [.5, -.45]) { const q = { x: this.p.x - Math.sin(this.yaw) * o, z: this.p.z - Math.cos(this.yaw) * o }, a = q.x, b = q.z, h = v.collide(q, .36); if (h) { this.p.x += q.x - a; this.p.z += q.z - b; const d = (-Math.sin(this.yaw) * h.x - Math.cos(this.yaw) * h.z) * Math.sign(s || 1); if (d < 0) { this.hit = Math.max(this.hit, -d * as); s *= 1 - Math.min(1, -d * 1.15); const t = -Math.sin(this.yaw) * -h.z + -Math.cos(this.yaw) * h.x; this.yaw += Math.sign(t) * -d * Math.min(as, 3) * dt * 1.1 * o * 2; } } }
    const m = 30; const ox = this.p.x, oz = this.p.z; this.p.x = clamp(ox, v.x0 + m, v.x1 - m); this.p.z = clamp(oz, v.z0 + m, v.z1 - m); this.edge = ox !== this.p.x || oz !== this.p.z; if (this.edge) s *= .9;
    this.wet = v.water(this.p.x, this.p.z) && !['road', 'paving', 'gravel', 'cycle'].includes(this.surface); if (!this.wet) { this.st = (this.st || 0) + dt; if (this.st > 1.5) { this.st = 0; this.safe = [this.p.x, this.p.z, this.yaw]; } }
    this.speed = s; this.dist += Math.abs(s) * dt; const rough = { gravel: 1, ground: 1.2, grass: .9, paving: .45 }[this.surface] || .12; this.bump = damp(this.bump, rough * Math.min(1, as / 6) * (Math.random() - .5) * .022, 30, dt); this.sync(dt);
  }
  sync(dt, look) { const v = this.v, y = this.yaw, sx = Math.sin(y), cz = Math.cos(y), hf = v.height(this.p.x - sx * .55, this.p.z - cz * .55), hr = v.height(this.p.x + sx * .55, this.p.z + cz * .55), g = this.m.group; const ty = (hf + hr) / 2 + .012; this.p.y = dt ? damp(this.p.y, ty, 25, dt) : ty; this.pitch = dt ? damp(this.pitch, Math.atan((hf - hr) / 1.1), 14, dt) : 0; g.position.set(this.p.x, this.p.y + Math.abs(this.bump), this.p.z); g.rotation.order = 'YXZ'; g.rotation.set(this.pitch + this.bump * .5, y, 0); this.m.update(dt, { speed: this.speed, steer: this.steer, lean: this.lean, pedaling: this.pedaling, headYaw: this.hy || 0, headPitch: this.hp || 0 }); }
}
export const MODES = ['Chase', 'Close', 'Rider view', 'High'];
export class CameraRig {
  constructor(cam, village) { this.c = cam; this.v = village; this.mode = 0; this.yaw = 0; this.pos = new THREE.Vector3(); this.t = new THREE.Vector3(); this.k = 1; this.sway = 0; }
  snap(r) { this.yaw = r.yaw; this.first = true; }
  update(dt, r, inp) {
    const c = this.c; if (inp.idle > 1.6 && Math.abs(r.speed) > 1) { inp.yaw = damp(Math.atan2(Math.sin(inp.yaw), Math.cos(inp.yaw)), 0, 1.6, dt); inp.pitch = damp(inp.pitch, 0, 1.6, dt); }
    let dy = Math.atan2(Math.sin(r.yaw - this.yaw), Math.cos(r.yaw - this.yaw)); this.yaw += this.first ? dy : dy * (1 - Math.exp(-(this.mode === 2 ? 30 : 3.6) * dt));
    const fov = (this.mode === 2 ? 72 : 58) + clamp(r.speed, 0, 14) * .75 + (c.aspect < 1 ? 26 * Math.min(1, (1 - c.aspect) * 1.7) : 0); c.fov = this.first ? fov : damp(c.fov, fov, 3, dt);
    if (this.mode === 2) { r.m.group.updateMatrixWorld(true); r.m.eye.getWorldPosition(c.position); r.hy = clamp(inp.yaw, -1.2, 1.2); r.hp = 0; const y = this.yaw + inp.yaw, p = -.10 - inp.pitch + r.pitch * .6; c.rotation.order = 'YXZ'; c.rotation.set(p, y, r.lean * .45); c.near = .08; }
    else { r.hy = r.hp = 0; const [D, H, L] = [[4.1, 1.95, 1.25], [2.5, 1.5, 1.15], , [15, 9, .8]][this.mode], z = inp.zoom, y = this.yaw + inp.yaw, e = Math.atan2(H - L, D) + inp.pitch * .9, d = Math.hypot(D, H - L) * z; this.t.set(r.p.x, r.p.y + L, r.p.z); const dx = Math.sin(y) * Math.cos(e) * d, dz = Math.cos(y) * Math.cos(e) * d; const f = this.v.ray(this.t.x, this.t.z, this.t.x + dx * 1.1, this.t.z + dz * 1.1); this.k = this.first ? 1 : damp(this.k, H * z < 6 ? Math.min(1, Math.max(.18, f * 1.1 - .08)) : 1, f < this.k ? 14 : 2.5, dt); const k = this.k; c.position.set(this.t.x + dx * k, this.t.y + Math.sin(e) * d * k + (1 - k) * .5, this.t.z + dz * k); c.position.y = Math.max(c.position.y, this.v.height(c.position.x, c.position.z) + .35); c.near = .15; c.up.set(0, 1, 0); this.t.x -= Math.sin(this.yaw) * .9; this.t.z -= Math.cos(this.yaw) * .9; c.lookAt(this.t); c.rotateZ(r.lean * .10); }
    c.updateProjectionMatrix(); this.first = false;
  }
}
