// Terrain, buildings, markings, water, poles
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { MEM, buf, json, bitmap, tex, arrayTex } from './data.js';

export const U = { uTime: { value: 0 }, uSun: { value: new THREE.Vector3(0, 1, 0) }, uSunCol: { value: new THREE.Color(1, 1, 1) }, uNight: { value: 0 }, uWind: { value: 1 }, uSkyH: { value: new THREE.Color() }, uSkyZ: { value: new THREE.Color() } };
const NOISE = /* glsl */`
float h21(vec2 p){p=fract(p*vec2(123.34,345.45));p+=dot(p,p+34.345);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}`;
/** chain a shader patch after CSM's own hook */
export function patch(mat, csm, key, fn) {
  csm.setupMaterial(mat); const prev = mat.onBeforeCompile;
  mat.onBeforeCompile = (s, r) => { prev.call(mat, s, r); Object.assign(s.uniforms, U); fn(s); }; mat.customProgramCacheKey = () => key; return mat;
}
export class World {
  constructor(scene, village, csm, q) { this.scene = scene; this.v = village; this.csm = csm; this.q = q; this.group = new THREE.Group(); scene.add(this.group); this.cells = []; this.parts = []; this.busy = 0; this.lampPos = []; }
  async load(progress, focus) {
    const L = this.q.lite, jobs = [['tex_bld_c.jpg', true], ['tex_bld_n.png', false], ['tex_gnd_c.jpg', true], ['tex_gnd_n.png', false]].map(([f, s]) => () => arrayTex(f, s, L ? 4 : 8, L));
    let R = []; if (L) for (const j of jobs) R.push(await j()); else R = await Promise.all(jobs.map(j => j())); const [bc, bn, gc, gn] = R; // phones decode one at a time to keep the memory peak low
    this.bc = bc; this.bn = bn; this.gc = gc; this.gn = gn; this.strides = [1, 2, 5, 10]; this.idx = this.strides.map(s => this._index(50 / s)); this._bmat(); this._wmat(); const home = this.v.home, d = await this.fetch(home); progress(.3, 'Materials');
    this.add(home, d); let done = 0; const near = this._by(focus.x, focus.z).slice(0, 70); await this._run(near, () => progress(.3 + .45 * ++done / near.length, 'Houses'));
    this.update(focus.x, focus.z, true); await Promise.all(this.parts.flatMap(p => [...p.tiles.values()].map(t => t.ready))); progress(.8, 'Streets');
  }
  /** what a village needs besides its heights; add() then shows it without waiting for anything */
  async fetch(a) {
    const L = this.q.lite, d = a.dir, [galb, cells, wv, wi] = await Promise.all([bitmap(d + 'galb.jpg').then(b => L ? createImageBitmap(b, { resizeWidth: b.width >> 1, resizeHeight: b.height >> 1, resizeQuality: 'high', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }).then(s => { b.close(); return s; }) : b), json(d + 'cells.json'), buf(d + 'water_v.bin'), buf(d + 'water_i.bin')]);
    return { galb: tex(galb, true, 8), cells, wv, wi };
  }
  add(a, d) {
    for (const q of this.parts) for (const m of q.chunks) { const u = m.userData, e = q.a; if ((u.cx < e.x0 + 100 || u.cx > e.x1 - 100 || u.cz < e.z0 + 100 || u.cz > e.z1 - 100) && a.dist(u.cx, u.cz) < 100) { for (const g of u.g) g?.dispose(); u.g = []; u.lod = -1; } } // their edge now has a neighbour
    const p = { a, galb: d.galb, tiles: new Map(), chunks: [] }; this.parts.push(p); this._terrain(p); this._water(d); this._poles(a.meta);
    for (const [type, L] of [['b', d.cells], ['p', a.meta.pcells]]) for (const [i, j, ox, oz] of L) this.cells.push({ file: `${a.dir}${type}_${i}_${j}.bin`, type, ox, oz, state: 0, base: null, det: null }); this.surroundings(); this.dirty = true;
  }
  // houses come and go with the distance to the rider
  _by(x, z) { const far = c => Math.hypot(c.ox - x, c.oz - z); return this.cells.filter(c => !c.state && far(c) < (c.type === 'p' ? Math.min(700, this.q.cell) : this.q.cell)).sort((a, b) => far(a) - far(b)); }
  async _run(L, cb) { const it = L[Symbol.iterator](); await Promise.all(Array.from({ length: 8 }, async () => { for (const c of { [Symbol.iterator]: () => it }) { await this._cell(c); cb && cb(); } })); }
  _stream(x, z) {
    for (const c of this.cells) if (c.state === 2 && Math.hypot(c.ox - x, c.oz - z) > this.q.cell + 400) this._drop(c);
    if (this.busy < 8) for (const c of this._by(x, z).slice(0, 8 - this.busy)) { this.busy++; this._cell(c).catch(() => { c.state = 0; }).finally(() => { this.busy--; this.dirty = true; }); }
  }
  _drop(c) { for (const m of [c.base, c.det]) if (m) { this.group.remove(m); m.geometry.dispose(); } c.base = c.det = null; c.state = 0; }
  /** the surroundings of a point, before somebody is put there */
  async surround(x, z) { await this._run(this._by(x, z).filter(c => Math.hypot(c.ox - x, c.oz - z) < 420)); for (let k = 0; k < 200 && this.cells.some(c => c.state === 1 && Math.hypot(c.ox - x, c.oz - z) < 420); k++) await new Promise(s => setTimeout(s, 50)); }
  // ---------------------------------------------------------------- terrain
  _terrain(p) {
    const v = p.a, nx = Math.ceil((v.x1 - v.x0) / 100), nz = Math.ceil((v.z1 - v.z0) / 100);
    p.far = patch(new THREE.MeshStandardMaterial({ roughness: 1 }), this.csm, 'terrain-far', s => { s.uniforms.uG = { value: p.galb }; s.uniforms.uB = { value: new THREE.Vector4(v.x0, v.z0, v.x1 - v.x0, v.z1 - v.z0) };
      s.vertexShader = 'varying vec3 vW;\n' + s.vertexShader.replace('#include <fog_vertex>', '#include <fog_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;');
      s.fragmentShader = 'varying vec3 vW;uniform sampler2D uG;uniform vec4 uB;\n' + s.fragmentShader.replace('#include <map_fragment>', 'diffuseColor.rgb=texture2D(uG,(vW.xz-uB.xy)/uB.zw).rgb;'); });
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const cx = v.x0 + i * 100 + 50, cz = v.z0 + j * 100 + 50; if (!v.owns(Math.min(cx, v.x1), Math.min(cz, v.z1))) continue; const m = new THREE.Mesh(new THREE.BufferGeometry(), p.far); m.receiveShadow = true; m.userData = { i, j, cx, cz, g: [], lod: -1 }; m.frustumCulled = true; this.group.add(m); p.chunks.push(m); }
  }
  /** countryside beyond the villages that are loaded; made again when one is added */
  surroundings() {
    const v = this.v, on = v.areas.filter(a => a.ready), OUT = [100, 250, 450, 700, 1000, 1400, 2000, 3000, 5000, 9000], ax = (p, q) => { const S = new Set(); for (const a of on) { const n = Math.round((a[q] - a[p]) / 50); for (let i = 0; i <= n; i++) S.add(a[p] + (a[q] - a[p]) * i / n); } const L = [...S].sort((a, b) => a - b); return [...OUT.map(d => L[0] - d).reverse(), ...L, ...OUT.map(d => L.at(-1) + d)]; }, xs = ax('x0', 'x1'), zs = ax('z0', 'z1'), P = [], I = [], w = xs.length;
    for (const z of zs) for (const x of xs) P.push(x, v.height(x, z) - .25, z); for (let j = 0; j + 1 < zs.length; j++) for (let i = 0; i + 1 < w; i++) { const cx = (xs[i] + xs[i + 1]) / 2, cz = (zs[j] + zs[j + 1]) / 2; if (on.some(a => cx > a.x0 && cx < a.x1 && cz > a.z0 && cz < a.z1)) continue; const k = j * w + i; I.push(k, k + w, k + 1, k + 1, k + w, k + w + 1); }
    // the countryside is coarse: a sloping strip along the edge of the villages closes the gap where it lies higher than their last metre
    const cut = (L, q) => { let i = 0; while (i + 2 < L.length && L[i + 1] < q) i++; return [i, (q - L[i]) / (L[i + 1] - L[i])]; }, landY = (x, z) => { const [i, a] = cut(xs, x), [j, b] = cut(zs, z), h = k => P[k * 3 + 1], k = j * w + i; return (h(k) * (1 - a) + h(k + 1) * a) * (1 - b) + (h(k + w) * (1 - a) + h(k + w + 1) * a) * b; }, STEP = 5, WIDE = 12;
    for (const a of on) for (const [ex, ez, dx, dz, nx, nz, len] of [[a.x0, a.z0, 1, 0, 0, -1, a.x1 - a.x0], [a.x1, a.z1, -1, 0, 0, 1, a.x1 - a.x0], [a.x0, a.z1, 0, -1, -1, 0, a.z1 - a.z0], [a.x1, a.z0, 0, 1, 1, 0, a.z1 - a.z0]]) { let prev = -1;
      for (let t = 0; t <= len; t += STEP) { const x = ex + dx * t, z = ez + dz * t, ox = x + nx * WIDE, oz = z + nz * WIDE; if (on.some(b => b !== a && ox >= b.x0 && ox <= b.x1 && oz >= b.z0 && oz <= b.z1)) { prev = -1; continue; } const k = P.length / 3; P.push(x - nx * .3, a.height(x, z) - .06, z - nz * .3, ox, landY(ox, oz) + .02, oz); if (prev >= 0) I.push(prev, k, prev + 1, prev + 1, k, k + 1); prev = k; } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals();
    this.outer ||= patch(new THREE.MeshStandardMaterial({ roughness: 1 }), this.csm, 'outer', s => { s.vertexShader = 'varying vec3 vW;\n' + s.vertexShader.replace('#include <fog_vertex>', '#include <fog_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;'); s.fragmentShader = 'varying vec3 vW;\n' + NOISE + '\n' + s.fragmentShader.replace('#include <map_fragment>', 'vec2 p=mat2(.83,.55,-.55,.83)*vW.xz;p+=vn(p*.004)*60.;vec2 c=floor(p/vec2(210.,140.));float h=h21(c+3.);vec3 f=h<.45?vec3(.115,.165,.052):h<.75?vec3(.145,.175,.06):h<.9?vec3(.20,.18,.085):vec3(.15,.115,.075);diffuseColor.rgb=f*(.75+.5*vn(p*.05))*(.85+.3*vn(p*.6));'); });
    if (this.land) { this.group.remove(this.land); this.land.geometry.dispose(); } const o = this.land = new THREE.Mesh(g, this.outer); o.receiveShadow = true; this.group.add(o);
  }
  _index(n) { const a = [], w = n + 1; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const k = j * w + i; a.push(k, k + w, k + 1, k + 1, k + w, k + w + 1); } let b = w * w; const side = (f) => { for (let i = 0; i < n; i++) { const p = f(i), q = f(i + 1), s = b + i, t = b + i + 1; a.push(p, q, s, q, t, s, p, s, q, q, s, t); } b += w; }; side(i => i); side(i => n * w + i); side(i => i * w); side(i => i * w + n); return new THREE.BufferAttribute(new Uint16Array(a), 1); }
  _geo(v, m, l) {
    const u = m.userData; if (u.g[l]) return u.g[l]; const st = this.strides[l], n = 50 / st, w = n + 1, N = w * w + 4 * w, P = new Float32Array(N * 3), Q = new Float32Array(N * 3), at = (a, b) => v.h[Math.min(v.gh - 1, Math.max(0, b)) * v.gw + Math.min(v.gw - 1, Math.max(0, a))], H = (a, b) => { if (a >= 0 && b >= 0 && a < v.gw && b < v.gh) return at(a, b); const x = v.x0 + a * 2, z = v.z0 + b * 2, o = this.v.areas.find(q => q !== v && q.ready && q.owns(x, z)); return o ? o.height(x, z) : at(a, b); }; let k = 0; // the slope at the edge runs on into the next village
    const put = (i, j, dy) => { const a = Math.min(v.gw - 1, u.i * 50 + i * st), b = Math.min(v.gh - 1, u.j * 50 + j * st), nx = H(a - 1, b) - H(a + 1, b), nz = H(a, b - 1) - H(a, b + 1), L = Math.hypot(nx, 4, nz); P[k] = v.x0 + a * 2; P[k + 1] = H(a, b) - dy; P[k + 2] = v.z0 + b * 2; Q[k] = nx / L; Q[k + 1] = 4 / L; Q[k + 2] = nz / L; k += 3; };
    for (let j = 0; j < w; j++) for (let i = 0; i < w; i++) put(i, j, 0); for (let i = 0; i < w; i++) put(i, 0, 1.2); for (let i = 0; i < w; i++) put(i, n, 1.2); for (let i = 0; i < w; i++) put(0, i, 1.2); for (let i = 0; i < w; i++) put(n, i, 1.2);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(Q, 3)); g.setIndex(this.idx[l]); g.computeBoundingSphere(); return u.g[l] = g;
  }
  _tile(p, i, j) {
    const k = i + '_' + j; let t = p.tiles.get(k); if (t) { t.used = performance.now(); return t; } const v = p.a, un = { uAlb: { value: null }, uMA: { value: null }, uMB: { value: null }, uT: { value: new THREE.Vector3(v.x0 + i * 500, v.z0 + j * 500, 500) }, uLim: { value: new THREE.Vector4(...v.lim) }, uGC: { value: this.gc }, uGN: { value: this.gn } };
    const mat = patch(new THREE.MeshStandardMaterial({ roughness: 1 }), this.csm, 'terrain-near', s => { Object.assign(s.uniforms, un); s.vertexShader = 'varying vec3 vW;\n' + s.vertexShader.replace('#include <fog_vertex>', '#include <fog_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;'); s.fragmentShader = TERRAIN_HEAD + s.fragmentShader.replace('#include <map_fragment>', TERRAIN_COL).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gRough;').replace('#include <normal_fragment_maps>', TERRAIN_NRM); });
    t = { mat, un, ok: false, used: performance.now() }; p.tiles.set(k, t);
    t.ready = Promise.all([bitmap(`${v.dir}alb_${k}.jpg`), bitmap(`${v.dir}ma_${k}.png`), bitmap(`${v.dir}mb_${k}.png`)]).then(([a, b, c]) => { un.uAlb.value = tex(a, true, 8); un.uMA.value = tex(b, false, 8); un.uMB.value = tex(c, false, 4); t.ok = true; this.dirty = true; }); return t;
  }
  // ---------------------------------------------------------------- buildings
  _bmat() {
    const mk = (key, off) => patch(new THREE.MeshStandardMaterial({ roughness: .9, polygonOffset: off, polygonOffsetFactor: off ? -3 : 0, polygonOffsetUnits: off ? -6 : 0 }), this.csm, key, s => { Object.assign(s.uniforms, { uC: { value: this.bc }, uN: { value: this.bn } });
      s.vertexShader = 'attribute vec4 aUv;attribute vec4 aCol;varying vec2 vB;varying vec3 vTint;flat varying int vL;varying float vG;varying vec3 vW;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvB=aUv.xy*.01;vG=aUv.z*.01;vTint=aCol.rgb;vL=int(aCol.a*255.+.5);').replace('#include <fog_vertex>', '#include <fog_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;');
      s.fragmentShader = BLD_HEAD + s.fragmentShader.replace('#include <map_fragment>', BLD_COL).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gRough;').replace('#include <normal_fragment_maps>', BLD_NRM).replace('#include <emissivemap_fragment>', GLASS); });
    this.bmat = mk('bld', false); this.bmat.shadowSide = THREE.DoubleSide; this.dmat = mk('bld-decal', true);
  }
  async _cell(c0) {
    if (c0.state) return; c0.state = 1; const { type, ox, oz } = c0, b = await buf(c0.file), h = new Uint32Array(b, 0, 4); let o = 16; const out = [];
    for (let k = 0; k < 2; k++) { const nv = h[k * 2], ni = h[k * 2 + 1]; if (!nv) { out.push(null); continue; }
      const s16 = new Int16Array(b, o, nv * 10), s8 = new Int8Array(b, o, nv * 20), u8 = new Uint8Array(b, o, nv * 20), P = new Int16Array(nv * 4), N = new Int8Array(nv * 4), T = new Int16Array(nv * 4), C = new Uint8Array(nv * 4);
      for (let v = 0, a = 0, c = 0, d = 0; v < nv; v++, a += 10, c += 20, d += 4) { P[d] = s16[a]; P[d + 1] = s16[a + 1]; P[d + 2] = s16[a + 2]; T[d + 2] = s16[a + 3]; N[d] = s8[c + 8]; N[d + 1] = s8[c + 9]; N[d + 2] = s8[c + 10]; T[d] = s16[a + 6]; T[d + 1] = s16[a + 7]; C[d] = u8[c + 16]; C[d + 1] = u8[c + 17]; C[d + 2] = u8[c + 18]; C[d + 3] = u8[c + 19]; } o += nv * 20;
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 4)); g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true)); g.setAttribute('aUv', new THREE.BufferAttribute(T, 4)); g.setAttribute('aCol', new THREE.BufferAttribute(C, 4, true)); g.setIndex(new THREE.BufferAttribute(new Uint32Array(b, o, ni).slice(), 1)); o += ni * 4; g.computeBoundingSphere(); const drop = function () { this.array = null; }; g.index.onUpload(drop); for (const a in g.attributes) g.attributes[a].onUpload(drop);
      const m = new THREE.Mesh(g, type === 'p' && k ? this.dmat : this.bmat); m.scale.setScalar(.005); m.position.set(ox, 0, oz); m.receiveShadow = true; m.castShadow = !(type === 'p' && k); if (type === 'b' && k) m.castShadow = false; m.updateMatrixWorld(); m.matrixAutoUpdate = false; this.group.add(m); out.push(m); }
    c0.base = out[0]; c0.det = out[1]; c0.state = 2; for (const m of out) if (m) m.visible = false; if (type === 'b' && out[0]) out[0].visible = true; this.dirty = true;
  }
  _water({ wv: v, wi: i }) {
    if (!i.byteLength) return; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(v), 3)); g.setIndex(new THREE.BufferAttribute(new Uint32Array(i), 1)); const n = new Float32Array(v.byteLength / 4); for (let k = 1; k < n.length; k += 3) n[k] = 1; g.setAttribute('normal', new THREE.BufferAttribute(n, 3));
    const w = new THREE.Mesh(g, this.waterMat); w.receiveShadow = true; this.group.add(w);
  }
  _wmat() {
    this.waterMat = patch(new THREE.MeshStandardMaterial({ color: 0x1b2413, roughness: .06, metalness: 0, side: THREE.DoubleSide }), this.csm, 'water', s => { s.vertexShader = 'varying vec3 vW;\n' + s.vertexShader.replace('#include <fog_vertex>', '#include <fog_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;');
      s.fragmentShader = 'varying vec3 vW;uniform float uTime;\n' + NOISE + '\n' + s.fragmentShader.replace('#include <normal_fragment_maps>', 'vec2 q=vW.xz*2.2;float e=.12,t=uTime*.5;float a=vn(q+t)+.5*vn(q*2.3-t),b=vn(q+vec2(e,0)+t)+.5*vn((q+vec2(e,0))*2.3-t),c=vn(q+vec2(0,e)+t)+.5*vn((q+vec2(0,e))*2.3-t);normal=normalize((viewMatrix*vec4(normalize(vec3((a-b)*.35,1.,(a-c)*.35)),0.)).xyz);'); });
  }
  // ---------------------------------------------------------------- poles + wires
  _poles({ poles, wires }) {
    const cyl = (r0, r1, h, y, n = 8) => { const g = new THREE.CylinderGeometry(r1, r0, h, n); g.translate(0, y + h / 2, 0); return g; }, arm = (len, y, r = .03, up = .15) => { const g = new THREE.CylinderGeometry(r, r, len, 6); g.rotateX(Math.PI / 2 - up); g.translate(0, y, len / 2); return g; };
    const col = (g, c) => { const n = g.attributes.position.count, a = new Float32Array(n * 3), k = new THREE.Color(c); for (let i = 0; i < n; i++) k.toArray(a, i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); g.deleteAttribute('uv'); return g.index ? g.toNonIndexed() : g; }; const box = (w, h, d, x, y, z) => { const g = new THREE.BoxGeometry(w, h, d); g.translate(x, y, z); return g; };
    const steel = mergeGeometries([col(cyl(.075, .045, 6.4, 0), 0x4a5054), col(arm(.7, 6.42, .035, .08), 0x4a5054), col(box(.26, .09, .55, 0, 6.47, .85), 0x33383b)]);
    const conc = mergeGeometries([col(cyl(.17, .10, 8.4, 0, 8), 0x8d8a82), col(box(.07, .07, 1.15, 0, 7.95, 0), 0x55534e), col(cyl(.025, .025, .14, 7.98).translate(0, 0, -.5), 0x3a2a20), col(cyl(.025, .025, .14, 7.98).translate(0, 0, .5), 0x3a2a20), col(cyl(.025, .025, .14, 7.98), 0x3a2a20), col(arm(1.5, 6.95, .025, .3), 0x5a5f62), col(box(.24, .1, .5, 0, 7.2, 1.55), 0x444a4d)]);
    const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .75, metalness: .1 }); this.csm.setupMaterial(mat);
    for (const [t, g] of [[0, steel], [1, conc]]) { const L = poles.filter(p => p[3] === t), m = new THREE.InstancedMesh(g, mat, L.length), M = new THREE.Matrix4(); L.forEach((p, i) => { M.makeRotationY(Math.atan2(Math.sin(p[4]), -Math.cos(p[4]))); M.setPosition(p[0], p[1] - .05, p[2]); m.setMatrixAt(i, M); const f = [Math.sin(p[4]), -Math.cos(p[4])], o = t ? 1.55 : .85; this.lampPos.push(new THREE.Vector3(p[0] + f[0] * o, p[1] + (t ? 7.1 : 6.4), p[2] + f[1] * o)); }); m.castShadow = m.receiveShadow = true; m.computeBoundingSphere(); this.group.add(m); }
    const P = []; for (const [a, b] of wires) { const A = poles[a], B = poles[b], dx = B[0] - A[0], dz = B[2] - A[2], L = Math.hypot(dx, dz), nx = -dz / L, nz = dx / L; for (const o of [-.5, 0, .5]) { let pr; for (let k = 0; k <= 10; k++) { const t = k / 10, p = [A[0] + dx * t + nx * o, A[1] + (B[1] - A[1]) * t + 8.1 - L * .022 * 4 * t * (1 - t), A[2] + dz * t + nz * o]; if (pr) P.push(...pr, ...p); pr = p; } } }
    const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); this.group.add(new THREE.LineSegments(lg, this._wireMat()));
  }
  _wireMat() { return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uNight: U.uNight }, vertexShader: 'varying float d;void main(){vec4 p=modelViewMatrix*vec4(position,1.);d=length(p.xyz);gl_Position=projectionMatrix*p;}', fragmentShader: 'varying float d;void main(){float a=.85*smoothstep(170.,25.,d);if(a<.02)discard;gl_FragColor=vec4(.035,.037,.04,a);}' }); }
  update(x, z, force) {
    if (!force && !this.dirty && Math.hypot(x - this.lx, z - this.lz) < 5) return; this.lx = x; this.lz = z; this.dirty = false; const R = this.q.tileDist; this._stream(x, z);
    for (const p of this.parts) { for (const m of p.chunks) { const u = m.userData, d = Math.max(0, Math.hypot(u.cx - x, u.cz - z) - 60), l = d < 160 ? 0 : d < 420 ? 1 : d < 1000 ? 2 : 3; if (l !== u.lod) { m.geometry = this._geo(p.a, m, l); u.lod = l; } let mat = p.far; if (d < R) { const t = this._tile(p, Math.floor(u.i / 5), Math.floor(u.j / 5)); if (t.ok) mat = t.mat; } m.material = mat; }
    for (const [k, t] of p.tiles) if (t.ok && performance.now() - t.used > (MEM.lite ? 6000 : 20000) && this.parts.reduce((n, q) => n + q.tiles.size, 0) > (MEM.lite ? 5 : 12)) { for (const q of ['uAlb', 'uMA', 'uMB']) { t.un[q].value.image.close?.(); t.un[q].value.dispose(); } t.mat.dispose(); p.tiles.delete(k); } }
    for (const c of this.cells) { const d = Math.hypot(Math.max(0, Math.abs(c.ox - x) - 125), Math.max(0, Math.abs(c.oz - z) - 125)); if (c.det) c.det.visible = d < (c.type === 'p' ? 260 : this.q.detailDist); if (c.type === 'p' && c.base) c.base.visible = d < 500; }
  }
}
const TERRAIN_HEAD = `varying vec3 vW;uniform sampler2D uAlb,uMA,uMB;uniform vec3 uT;uniform vec4 uLim;uniform mediump sampler2DArray uGC,uGN;uniform float uTime;
vec3 gN;float gRough;${NOISE}
vec3 det(float l,vec2 uv){return texture(uGC,vec3(uv,l)).rgb*2.;}
vec3 hp(float l,vec2 uv){return clamp(texture(uGC,vec3(uv,l)).rgb/max(textureLod(uGC,vec3(uv,l),4.5).rgb,.02),.5,1.6);}
vec4 nr(float l,vec2 uv){return texture(uGN,vec3(uv,l));}
`;
const TERRAIN_COL = `
vec2 wp=vW.xz,tu=(wp-uT.xy)/uT.z,g=vec2(wp.x,-wp.y);float cd=length(vViewPosition);
vec3 base=texture2D(uAlb,tu).rgb;vec2 q4=vec2(.45,0.)/(uT.z+2.),te=(clamp(wp,uLim.xy,uLim.zw)-uT.xy)/uT.z,tm=(te*uT.z+1.)/(uT.z+2.);vec3 a1=texture2D(uMA,tm+q4.xy).rgb,a2=texture2D(uMA,tm-q4.xy).rgb,a3=texture2D(uMA,tm+q4.yx).rgb,a4=texture2D(uMA,tm-q4.yx).rgb;vec3 A=((a1+a2+a3+a4)*.25*255.-128.)/42.;vec2 kg=vec2(a1.r-a2.r,a3.r-a4.r);kg/=max(length(kg),1e-4);vec3 B=texture2D(uMB,te).rgb;float trk=(B.r*255.-128.)/42.;
float n1=vn(wp*1.7),n2=vn(wp*7.),nb=vn(wp*.23);float ew=.03+cd*.0012;
float isPaved=smoothstep(-ew,ew,A.g+(n1*.7+n2*.3-.5)*.16);
float road=smoothstep(-ew,ew,A.r);float red=smoothstep(-ew,ew,A.b);float track=smoothstep(-.5,.45,trk+(n1-.5)*.7)*(1.-isPaved);
float lum=dot(base,vec3(.3,.6,.1));
float dens=B.g,wild=B.b;
float f1=smoothstep(130.,25.,cd);
vec2 ug=g/2.3,ug2=mat2(.8,.6,-.6,.8)*g/7.1;
// soil / grass / forest floor
vec3 dg=mix(vec3(1.),det(3.,ug),.85*f1)*mix(vec3(1.),det(3.,ug2),.45);base=mix(base,mix(base,vec3(lum)*vec3(.80,1.12,.36),.5),dens*.8);
vec3 dd=mix(vec3(1.),det(4.,g/2.1),.9*f1)*mix(vec3(1.),det(4.,ug2*.9),.5);
vec3 df=mix(vec3(1.),det(5.,g/1.6),.95*f1);
float forest=smoothstep(.72,.9,wild);
vec3 col=mix(base*dd,base*dg,dens);col=mix(col,mix(vec3(.105,.085,.05),base,.35)*df,forest*(1.-.25*dens));
vec4 N=mix(nr(4.,g/2.1),nr(3.,ug),dens);N=mix(N,nr(5.,g/1.6),forest);float ro=.97;
// tracks
vec3 tc=mix(base,vec3(.30,.25,.185),.55)*dd;float rut=smoothstep(.45,.1,abs(abs(trk-1.45)-.72));tc*=1.-.18*rut;tc=mix(tc,base*dg*.9,(1.-rut)*smoothstep(.45,.7,n1)*.7);
col=mix(col,tc,track);N=mix(N,nr(4.,g/2.1),track);
// paving, cycle path, carriageway
vec3 pv=mix(base,vec3(.30,.285,.265),.35);vec4 pn=nr(2.,g/1.6);vec3 pc=pv*mix(vec3(1.),det(2.,g/1.6),f1)*mix(vec3(1.),det(1.,ug2),.15);
float conc=smoothstep(.17,.27,lum);vec3 rb=mix(base,mix(vec3(.115,.115,.118),vec3(.285,.275,.25),conc),.62);vec3 rc=rb*mix(mix(vec3(1.),hp(0.,g/1.9),f1),mix(vec3(1.),hp(1.,g/2.6),f1),conc)*(.93+.14*nb)*mix(vec3(1.),det(1.,ug2*.7),.10);vec4 rn=mix(nr(0.,g/1.9),nr(1.,g/2.6),conc);
// block-paved streets (wild=1 on the carriageway)
float blk=smoothstep(.6,.9,wild)*road;rc=mix(rc,pc*.88,blk);rn=mix(rn,pn,blk);
vec3 rdc=vec3(.35,.185,.15)*mix(vec3(1.),hp(0.,g/1.9),f1)*(.90+.2*nb);
col=mix(col,pc,isPaved);N=mix(N,pn,isPaved);col=mix(col,rdc,red);N=mix(N,nr(0.,g/1.9),red);
float kerb=smoothstep(ew,0.,abs(A.r+.09)-.075)*step(.25,A.g);float kj=smoothstep(.985,.995,fract(dot(wp,vec2(-kg.y,kg.x))))*smoothstep(30.,8.,cd);float kf=smoothstep(.05,.0,abs(A.r+.018))*smoothstep(45.,10.,cd);col=mix(col,vec3(.40,.39,.365)*(.85+.3*n2)*(1.-.5*kj)*(1.-.45*kf),kerb*.9);
col=mix(col,rc,road);N=mix(N,rn,road);
float gut=smoothstep(.34,.05,A.r)*road;col*=1.-.30*gut*(.6+.6*n1);
// tyre-darkened lanes on the carriageway
{float w=smoothstep(.55,.0,abs(A.r-1.05))*.09;col*=1.-w*road;}
float pvd=max(isPaved,road);ro=mix(ro,.86,pvd);
// grass creeping over unkerbed edges
gRough=clamp(ro+(N.b-.9)*.6,.4,1.);
diffuseColor.rgb=col;gN=vec3(N.r*2.-1.,0.,-(N.g*2.-1.))*smoothstep(70.,8.,cd)+vec3(kg.x,0.,kg.y)*kf*step(.25,A.g)*.9;
`;
const TERRAIN_NRM = `normal=normalize((viewMatrix*vec4(normalize(inverseTransformDirection(normal,viewMatrix)+gN*vec3(.9,0.,.9)),0.)).xyz);`;
const BLD_HEAD = `varying vec2 vB;varying vec3 vTint;flat varying int vL;varying float vG;varying vec3 vW;uniform mediump sampler2DArray uC,uN;uniform float uNight,uTime;uniform vec3 uSkyH,uSkyZ;
const vec2 SC[18]=vec2[18](vec2(1.6,1.2),vec2(1.6,1.2),vec2(1.6,1.2),vec2(1.6,1.2),vec2(2.4),vec2(3.),vec2(1.12,1.12),vec2(1.0,1.36),vec2(2.,1.9),vec2(2.5),vec2(1.),vec2(1.),vec2(1.4),vec2(1.),vec2(1.),vec2(1.,1.65),vec2(.56),vec2(.9));
vec3 gNm;float gRough;vec3 gEm;${NOISE}
vec3 pert(vec3 N,vec3 V,vec2 uv,vec3 m){vec3 a=dFdx(-V),b=dFdy(-V);vec2 c=dFdx(uv),d=dFdy(uv);vec3 p=cross(b,N),q=cross(N,a);vec3 T=p*c.x+q*d.x,B=p*c.y+q*d.y;float k=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-12));return normalize(T*k*m.x+B*k*m.y+N*m.z);}
`;
const BLD_COL = `
vec2 uvb=vB/SC[vL];vec4 tc=texture(uC,vec3(uvb,float(vL)));vec4 tn=texture(uN,vec3(uvb,float(vL)));gRough=tn.b;gNm=vec3(tn.rg*2.-1.,0.);gNm.z=sqrt(max(.05,1.-dot(gNm.xy,gNm.xy)));gEm=vec3(0.);
if(vL==12||vL==17){vec3 inr=vec3(.012,.014,.016);float r=vTint.r;
 if(vL==12){float cu=0.;if(r>.62)cu=.75*(.8+.2*sin(vB.x*70.+sin(vB.x*17.)*2.));else if(r>.42)cu=step(vB.x,.35)*.8*(.7+.3*sin(vB.x*60.));else if(r>.3)cu=smoothstep(.0,.02,.45-vB.y)*.35;inr=mix(inr,vec3(.42,.41,.38)*(.6+.4*vTint.g),cu*.55);inr+=vec3(.02,.016,.012)*vn(vB*3.+vTint.gb*40.);}
 else inr=tc.rgb*.9;
 diffuseColor.rgb=inr;float lit=step(.52,vTint.b)*uNight;gEm=vec3(1.,.62,.28)*lit*(.35+.9*vTint.g)*(vL==17?.0:1.)*(r>.62?.55:1.)*(.6+.5*vn(vB*2.5+vTint.rg*30.));gRough=.05;}
else{if(vL==2&&vTint.r>.98)tc.rgb=mix(vec3(dot(tc.rgb,vec3(.34))),tc.rgb,.22)*1.75;diffuseColor.rgb=tc.rgb*vTint*2.;
 float big=vn(vW.xz*.7+vW.y*.45)*.6+vn(vec2(vW.x+vW.z,vW.y)*2.3)*.4;
 if(vL<7){diffuseColor.rgb*=.88+.24*big;float gr=smoothstep(.9,.0,vG+big*.4);diffuseColor.rgb*=1.-.32*gr;}
 else if(vL<10){diffuseColor.rgb*=.80+.42*big;float moss=smoothstep(.62,.85,vn(vW.xz*1.9))*.35;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.10,.115,.05),moss*.6);}}
`;
const BLD_NRM = `if(vL!=11)normal=pert(normal,vViewPosition,uvb*SC[vL],mix(vec3(0.,0.,1.),gNm,smoothstep(120.,20.,length(vViewPosition))));`;
// window panes mirror a simple sky / ground gradient, slightly warped per pane
const GLASS = `if(vL==12||vL==17){vec3 wn=inverseTransformDirection(normal,viewMatrix);wn=normalize(wn+(vec3(vn(vB*.9+vTint.gb*50.),vn(vB*1.1+vTint.rb*70.),.5)-.5)*.035);vec3 I=normalize(vW-cameraPosition),R=reflect(I,wn);float fr=.07+.93*pow(1.-max(dot(-I,wn),0.),5.);float skl=vn(vec2(atan(R.x,R.z)*9.,1.))*.16+.05;vec3 sk=mix(uSkyH,uSkyZ,smoothstep(.0,.75,R.y));sk*=.75+.5*vn(R.xz/(abs(R.y)+.25)*2.5);vec3 gd=uSkyH*vec3(.13,.15,.08);gEm+=mix(gd,sk,smoothstep(skl-.05,skl+.05,R.y))*fr*(vL==17?.5:1.15);}totalEmissiveRadiance+=gEm;`;
export { NOISE };
