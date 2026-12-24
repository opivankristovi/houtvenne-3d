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
const SURF = ['ground', 'grass', 'gravel', 'paving', 'cycle', 'road', 'road'];
export class Village {
  async load(progress) {
    this.meta = await json('meta.json'); const { bounds, gw, gh } = this.meta; Object.assign(this, bounds); this.gw = gw; this.gh = gh;
    const u = new Uint16Array(await buf('height.bin')); this.h = new Float32Array(u.length); for (let i = 0; i < u.length; i++) this.h[i] = u[i] / 1000;
    this.heightTex = new THREE.DataTexture(this.h, gw, gh, THREE.RedFormat, THREE.FloatType); this.heightTex.needsUpdate = true;
    progress(.08, 'Terrain');
    const sb = await bitmap('surf.png'); this.sw = sb.width; this.sh = sb.height; this.surf = pixels(sb); sb.close();
    const c = new Float32Array(await buf('colliders.bin')); this.col = c; this.grid = new Map();
    for (let i = 0; i < c.length; i += 4) this._ins(c[i], c[i + 1], c[i + 2], c[i + 3], i);
    this.trees = new Float32Array(await buf('trees.bin')); this.shrubs = new Float32Array(await buf('shrubs.bin'));
    this.tgrid = new Map(); const T = this.trees; for (let i = 0; i < T.length; i += 6) if (T[i + 3] > 4) this._pt(T[i], T[i + 2], .12 + T[i + 3] * .012);
    for (const p of this.meta.poles) this._pt(p[0], p[2], .14);
    for (const s of this.meta.streets) { let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9; for (let i = 0; i < s.p.length; i += 2) { x0 = Math.min(x0, s.p[i]); x1 = Math.max(x1, s.p[i]); z0 = Math.min(z0, s.p[i + 1]); z1 = Math.max(z1, s.p[i + 1]); } s.b = [x0 - 14, z0 - 14, x1 + 14, z1 + 14]; }
  }
  _key(x, z) { return (Math.floor(x / 10) + 2048) * 8192 + Math.floor(z / 10) + 4096; }
  _ins(x0, z0, x1, z1, i) {
    const L = Math.hypot(x1 - x0, z1 - z0), n = Math.ceil(L / 4) + 1; let last = -1;
    for (let k = 0; k <= n; k++) { const q = this._key(x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n); if (q !== last) { if (!this.grid.has(q)) this.grid.set(q, []); const g = this.grid.get(q); if (!g.includes(i)) g.push(i); last = q; } }
  }
  _pt(x, z, r) { const q = this._key(x, z); if (!this.tgrid.has(q)) this.tgrid.set(q, []); this.tgrid.get(q).push(x, z, r); }
  height(x, z) {  // identical to the rendered triangulation
    const fx = Math.min(Math.max((x - this.x0) / 2, 0), this.gw - 1.001), fz = Math.min(Math.max((z - this.z0) / 2, 0), this.gh - 1.001), i = fx | 0, j = fz | 0, a = fx - i, b = fz - j, h = this.h, k = j * this.gw + i;
    return a + b <= 1 ? h[k] + (h[k + 1] - h[k]) * a + (h[k + this.gw] - h[k]) * b : h[k + this.gw + 1] + (h[k + this.gw] - h[k + this.gw + 1]) * (1 - a) + (h[k + 1] - h[k + this.gw + 1]) * (1 - b);
  }
  _s(x, z, c) { const i = Math.min(this.sw - 1, Math.max(0, Math.floor(x - this.x0))), j = Math.min(this.sh - 1, Math.max(0, Math.floor(z - this.z0))); return this.surf[(j * this.sw + i) * 4 + c]; }
  surface(x, z) { return SURF[Math.round(this._s(x, z, 0) / 40)]; }
  forest(x, z) { let s = 0; for (const [a, b] of [[0, 0], [15, 0], [-15, 0], [0, 15], [0, -15]]) s += this._s(x + a, z + b, 1); return s / 1275; }
  water(x, z) { return this._s(x, z, 2) > 128; }
  street(x, z) {
    let best = 14, r = null;
    for (const s of this.meta.streets) { if (x < s.b[0] || x > s.b[2] || z < s.b[1] || z > s.b[3]) continue;
      for (let i = 0; i + 3 < s.p.length; i += 2) { const ax = s.p[i], az = s.p[i + 1], dx = s.p[i + 2] - ax, dz = s.p[i + 3] - az, t = Math.min(1, Math.max(0, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1))), d = Math.hypot(ax + dx * t - x, az + dz * t - z) + (s.h ? 0 : 1.5); if (d < best) { best = d; r = { s, d, x: ax + dx * t, z: az + dz * t, dx, dz }; } } }
    return r;
  }
  nearestRoad(x, z) { let b = 1e9, r = null; for (const s of this.meta.streets) if (s.h) for (let i = 0; i + 3 < s.p.length; i += 2) { const ax = s.p[i], az = s.p[i + 1], dx = s.p[i + 2] - ax, dz = s.p[i + 3] - az, t = Math.min(1, Math.max(0, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1))), px = ax + dx * t, pz = az + dz * t, d = Math.hypot(px - x, pz - z); if (d < b) { b = d; r = { x: px, z: pz, yaw: Math.atan2(-dx, -dz) }; } } return r; }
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
