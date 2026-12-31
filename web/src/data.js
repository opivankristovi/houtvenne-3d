// Loading helpers + queries on the baked village data (heights, surfaces, colliders)
import * as THREE from 'three';
export const BASE = import.meta.env.BASE_URL + 'data/';
export const MEM = { lite: false }; // set on phones: drop main-memory copies once the graphics chip has the data
/** a dropped mobile connection must not leave holes in the village, so every download is retried */
async function get(f, as, n = 6) { try { const r = await fetch(BASE + f); if (!r.ok) throw new Error(f + ' ' + r.status); return await r[as](); } catch (e) { if (!n) throw e; await new Promise(s => setTimeout(s, 700 * (7 - n))); return get(f, as, n - 1); } }
export const buf = f => get(f, 'arrayBuffer'), json = f => get(f, 'json');
export async function bitmap(f, flip = false) {
  return createImageBitmap(await get(f, 'blob'), { imageOrientation: flip ? 'flipY' : 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
}
export function pixels(bm, x = 0, y = 0, w = bm.width, h = bm.height) {
  const c = new OffscreenCanvas(w, h), g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(bm, -x, -y); return g.getImageData(0, 0, w, h).data;
}
export function tex(bm, srgb, aniso = 8, mip = true) {
  const t = new THREE.Texture(bm); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.generateMipmaps = mip;
  t.minFilter = mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.anisotropy = aniso; t.needsUpdate = true; if (MEM.lite) t.onUpdate = () => { bm.close(); t.onUpdate = null; }; return t;
}
/** lite: half resolution and no copy kept in main memory, for phones */
export async function arrayTex(file, srgb, aniso = 8, lite = false) {
  const bm = await bitmap(file), W = bm.width, S = lite ? W / 2 : W, n = bm.height / W, d = new Uint8Array(S * S * 4 * n);
  if (lite) { const c = new OffscreenCanvas(S, S), g = c.getContext('2d', { willReadFrequently: true }); g.imageSmoothingQuality = 'high'; for (let i = 0; i < n; i++) { g.clearRect(0, 0, S, S); g.drawImage(bm, 0, i * W, W, W, 0, 0, S, S); d.set(g.getImageData(0, 0, S, S).data, i * S * S * 4); } }
  else for (let i = 0; i < n; i++) d.set(pixels(bm, 0, i * S, S, S), i * S * S * 4);
  bm.close();
  const t = new THREE.DataArrayTexture(d, S, S, n); t.format = THREE.RGBAFormat; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.needsUpdate = true; if (lite) t.onUpdate = () => { t.image.data = null; t.onUpdate = null; };
  return t;
}
const SURF = ['ground', 'grass', 'gravel', 'paving', 'cycle', 'road', 'road'], RIM = 30, // RIM: metres one cannot ride along the outer edge
  NARROW = [[225, 1580, 325, 1640, 8]], // x0, z0, x1, z1, metres: less where a street between two villages runs close to it (Hoekheide, on the way from Begijnendijk to Ramsel)
  around = (x, z) => { const m = NARROW.find(n => x > n[0] && x < n[2] && z > n[1] && z < n[3])?.[4] ?? RIM; return [[m, 0], [-m, 0], [0, m], [0, -m]]; };
const inBox = (b, x, z, m = 0) => x >= b.x0 - m && x <= b.x1 + m && z >= b.z0 - m && z <= b.z1 + m;
/** one village: a rectangle of baked data. `data` tells the heights, trees and walls have arrived; streets and places are known from the start */
class Area {
  constructor(a, older) { Object.assign(this, a, a.bounds); this.older = older.filter(b => b.bounds.x0 < this.x1 && b.bounds.x1 > this.x0 && b.bounds.z0 < this.z1 && b.bounds.z1 > this.z0).map(b => b.bounds); this.ready = false; }
  async open() {
    [this.meta, this.goals] = await Promise.all([json(this.dir + 'meta.json'), json(this.dir + 'goals.json')]); this.gw = this.meta.gw; this.gh = this.meta.gh; for (const s of this.meta.streets) { let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9; for (let i = 0; i < s.p.length; i += 2) { x0 = Math.min(x0, s.p[i]); x1 = Math.max(x1, s.p[i]); z0 = Math.min(z0, s.p[i + 1]); z1 = Math.max(z1, s.p[i + 1]); } s.b = [x0 - 14, z0 - 14, x1 + 14, z1 + 14]; }
  }
  /** does this point belong to this village (and not to an older one it overlaps)? */
  owns(x, z) { return inBox(this, x, z) && !this.older.some(b => x > b.x0 && x < b.x1 && z > b.z0 && z < b.z1); }
  /** the limits within which the street masks are used: 1.8 m inside the map, but right up to a side where a younger village takes over (pipeline/join.py) */
  sides(all) { const L = all.slice(all.indexOf(this) + 1).filter(b => b.x0 < this.x1 && b.x1 > this.x0 && b.z0 < this.z1 && b.z1 > this.z0), m = f => L.some(f) ? 0 : 1.8; this.lim = [this.x0 + m(b => b.x0 < this.x0), this.z0 + m(b => b.z0 < this.z0), this.x1 - m(b => b.x1 > this.x1), this.z1 - m(b => b.z1 > this.z1)]; }
  dist(x, z) { return Math.hypot(Math.max(this.x0 - x, 0, x - this.x1), Math.max(this.z0 - z, 0, z - this.z1)); }
  async load() {
    const d = this.dir, { gw, gh } = this, [hb, sb, cb, tb, rb] = await Promise.all([buf(d + 'height.bin'), bitmap(d + 'surf.png'), buf(d + 'colliders.bin'), buf(d + 'trees.bin'), buf(d + 'shrubs.bin')]);
    const u = new Uint16Array(hb); this.h = new Float32Array(u.length); for (let i = 0; i < u.length; i++) this.h[i] = u[i] / 1000;
    this.heightTex = new THREE.DataTexture(this.h, gw, gh, THREE.RedFormat, THREE.FloatType); this.heightTex.needsUpdate = true;
    this.sw = sb.width; this.sh = sb.height; this.surf = pixels(sb); sb.close(); this.col = new Float32Array(cb); this.trees = new Float32Array(tb); this.shrubs = new Float32Array(rb);
  }
  height(x, z) {  // identical to the rendered triangulation
    const fx = Math.min(Math.max((x - this.x0) / 2, 0), this.gw - 1.001), fz = Math.min(Math.max((z - this.z0) / 2, 0), this.gh - 1.001), i = fx | 0, j = fz | 0, a = fx - i, b = fz - j, h = this.h, k = j * this.gw + i;
    return a + b <= 1 ? h[k] + (h[k + 1] - h[k]) * a + (h[k + this.gw] - h[k]) * b : h[k + this.gw + 1] + (h[k + this.gw] - h[k + this.gw + 1]) * (1 - a) + (h[k + 1] - h[k + this.gw + 1]) * (1 - b);
  }
  _s(x, z, c) { const i = Math.min(this.sw - 3, Math.max(2, Math.floor(x - this.x0))), j = Math.min(this.sh - 3, Math.max(2, Math.floor(z - this.z0))); return this.surf[(j * this.sw + i) * 4 + c]; } // the outermost metres of the data are blank
}
export class Village {
  async load(progress) {
    this.areas = []; for (const a of await json('areas.json')) this.areas.push(new Area(a, this.areas)); for (const a of this.areas) a.sides(this.areas); await Promise.all(this.areas.map(a => a.open())); this.home = this.areas[0]; this.meta = this.home.meta; progress(.05, 'Terrain');
    this.grid = new Map(); this.tgrid = new Map(); this.col = new Float32Array(0); this.all = this.areas.reduce((b, a) => ({ x0: Math.min(b.x0, a.x0), z0: Math.min(b.z0, a.z0), x1: Math.max(b.x1, a.x1), z1: Math.max(b.z1, a.z1) }), { x0: 1e9, z0: 1e9, x1: -1e9, z1: -1e9 });
    await this.open(this.home); progress(.12, 'Terrain');
  }
  async open(a) { await a.load(); this.join(a); }
  /** make a loaded village part of the world one can ride on */
  join(a) {
    this.addWalls(a.col); const T = a.trees; a.col = null; for (let i = 0; i < T.length; i += 6) if (T[i + 3] > 4 && a.owns(T[i], T[i + 2])) this._pt(T[i], T[i + 2], .12 + T[i + 3] * .012);
    for (const p of a.meta.poles) this._pt(p[0], p[2], .14); a.ready = true;
  }
  addWalls(c) { const o = this.col.length, n = new Float32Array(o + c.length); n.set(this.col); n.set(c, o); this.col = n; for (let i = 0; i < c.length; i += 4) this._ins(c[i], c[i + 1], c[i + 2], c[i + 3], o + i); }
  /** the village a point belongs to, or null in the open country */
  at(x, z) { return this.areas.find(a => a.owns(x, z)) || null; }
  /** the loaded village at a point, else the nearest loaded one */
  near(x, z) { let r = this.home, m = 1e9; for (const a of this.areas) { if (!a.ready) continue; if (a.owns(x, z)) return a; const d = a.dist(x, z); if (d < m) { m = d; r = a; } } return r; }
  _key(x, z) { return (Math.floor(x / 10) + 2048) * 8192 + Math.floor(z / 10) + 4096; }
  _ins(x0, z0, x1, z1, i) {
    const L = Math.hypot(x1 - x0, z1 - z0), n = Math.ceil(L / 4) + 1; let last = -1;
    for (let k = 0; k <= n; k++) { const q = this._key(x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n); if (q !== last) { if (!this.grid.has(q)) this.grid.set(q, []); const g = this.grid.get(q); if (!g.includes(i)) g.push(i); last = q; } }
  }
  _pt(x, z, r) { const q = this._key(x, z); if (!this.tgrid.has(q)) this.tgrid.set(q, []); this.tgrid.get(q).push(x, z, r); }
  height(x, z) { return this.near(x, z).height(x, z); }
  surface(x, z) { return SURF[Math.round(this.near(x, z)._s(x, z, 0) / 40)]; }
  forest(x, z) { let s = 0; for (const [a, b] of [[0, 0], [15, 0], [-15, 0], [0, 15], [0, -15]]) s += this.near(x + a, z + b)._s(x + a, z + b, 1); return s / 1275; }
  water(x, z) { return this.near(x, z)._s(x, z, 2) > 128; }
  _open(x, z) { return around(x, z).every(([a, b]) => this.areas.some(q => q.ready && inBox(q, x + a, z + b))); }
  /** keep p on loaded ground, coming from (ox, oz). Returns 0: free, 1: end of the map, 2: the next village is still on its way */
  hold(p, ox, oz) {
    if (this._open(p.x, p.z)) return 0; const { x, z } = p;
    if (this._open(ox, z)) p.x = ox; else if (this._open(x, oz)) p.z = oz; else if (this._open(ox, oz)) { p.x = ox; p.z = oz; }
    else { const a = this.near(x, z); p.x = Math.min(a.x1 - RIM, Math.max(a.x0 + RIM, x)); p.z = Math.min(a.z1 - RIM, Math.max(a.z0 + RIM, z)); }
    return around(x, z).every(([a, b]) => this.areas.some(q => inBox(q, x + a, z + b))) ? 2 : 1;
  }
  street(x, z) {
    let best = 14, r = null;
    for (const a of this.areas) if (a.dist(x, z) < 30) for (const s of a.meta.streets) { if (x < s.b[0] || x > s.b[2] || z < s.b[1] || z > s.b[3]) continue;
      for (let i = 0; i + 3 < s.p.length; i += 2) { const ax = s.p[i], az = s.p[i + 1], dx = s.p[i + 2] - ax, dz = s.p[i + 3] - az, t = Math.min(1, Math.max(0, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1))), d = Math.hypot(ax + dx * t - x, az + dz * t - z) + (s.h ? 0 : 1.5); if (d < best) { best = d; r = { s, d, x: ax + dx * t, z: az + dz * t, dx, dz }; } } }
    return r;
  }
  /** a point one can stand on: streets run on past the edge of the map */
  nearestRoad(x, z) { let b = 1e9, r = null; for (const a of this.areas) if (a.dist(x, z) < b) for (const s of a.meta.streets) if (s.h && x > s.b[0] - b && x < s.b[2] + b && z > s.b[1] - b && z < s.b[3] + b) for (let i = 0; i + 3 < s.p.length; i += 2) { const ax = s.p[i], az = s.p[i + 1], dx = s.p[i + 2] - ax, dz = s.p[i + 3] - az, t = Math.min(1, Math.max(0, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1))), px = ax + dx * t, pz = az + dz * t, d = Math.hypot(px - x, pz - z); if (d < b && this.at(px, pz)) { b = d; r = { x: px, z: pz, yaw: Math.atan2(-dx, -dz) }; } } return r; }
  /** push a circle out of walls, trunks and poles; returns hit normal*depth or null */
  collide(p, rad) {
    let hit = null; const X = Math.floor(p.x / 10), Z = Math.floor(p.z / 10);
    for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const q = (X + a + 2048) * 8192 + Z + b + 4096, g = this.grid.get(q), t = this.tgrid.get(q);
      if (g) for (const i of g) { const c = this.col, ax = c[i], az = c[i + 1], dx = c[i + 2] - ax, dz = c[i + 3] - az, k = Math.min(1, Math.max(0, ((p.x - ax) * dx + (p.z - az) * dz) / (dx * dx + dz * dz || 1))), nx = p.x - ax - dx * k, nz = p.z - az - dz * k, d = Math.hypot(nx, nz); if (d < rad && d > 1e-5) { p.x += nx / d * (rad - d); p.z += nz / d * (rad - d); hit = { x: nx / d, z: nz / d }; } }
      if (t) for (let i = 0; i < t.length; i += 3) { const nx = p.x - t[i], nz = p.z - t[i + 1], d = Math.hypot(nx, nz), r = rad * .7 + t[i + 2]; if (d < r && d > 1e-5) { p.x += nx / d * (r - d); p.z += nz / d * (r - d); hit = { x: nx / d, z: nz / d }; } } }
    return hit;
  }
  /** 2D ray against walls: fraction 0..1 */
  ray(x0, z0, x1, z1) { let best = 1; const rx = x1 - x0, rz = z1 - z0, seen = new Set(), n = Math.ceil(Math.hypot(rx, rz) / 4); for (let s = 0; s <= n; s++) { const g = this.grid.get(this._key(x0 + rx * s / n, z0 + rz * s / n)); if (g) for (const i of g) { if (seen.has(i)) continue; seen.add(i); const c = this.col, sx = c[i + 2] - c[i], sz = c[i + 3] - c[i + 1], d = rx * sz - rz * sx; if (Math.abs(d) < 1e-9) continue; const qx = c[i] - x0, qz = c[i + 1] - z0, t = (qx * sz - qz * sx) / d, u = (qx * rz - qz * rx) / d; if (t > 0 && t < best && u >= 0 && u <= 1) best = t; } } return best; }
}
