// Goals: places to discover, lost pigeons, streets, timed rides and achievements. Progress stays in this browser.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { U } from './world.js';
import { PLACES, ACHIEVEMENTS, MEDALS, PAINTS, JACKETS, RANKS } from './places.js';

const KEY = 'houtvenne.progress', OWN = ['found', 'pigeons', 'streets'], NEARBY = 90, BELL = 14, GATE = 10, ARM = 120; // metres: pigeon on the minimap, reach of the bell, gate radius, ride after a jump before finds count again
const NUM = ['dist', 'paving', 'green', 'night', 'back', 'top', 'clean', 'cleanBest'], LIST = ['found', 'pigeons', 'streets', 'ach', 'photos'];
const PADDED = { sun: [5, 8], supper: [17, 21] };
function load() {
  let q = {}; try { q = JSON.parse(localStorage.getItem(KEY)) || {}; } catch { /* storage unavailable or damaged */ }
  const s = { v: 1, rides: {}, flags: {}, paint: 'green', jacket: 'blue' }; for (const k of NUM) s[k] = Number.isFinite(q[k]) && q[k] >= 0 ? q[k] : 0; for (const k of LIST) s[k] = Array.isArray(q[k]) ? [...new Set(q[k])] : [];
  for (const k in q.rides || {}) if (Number.isFinite(q.rides[k]) && q.rides[k] > 0) s.rides[k] = q.rides[k]; for (const k of ['early', 'chips', 'midnight', 'goal', 'splash', 'edge']) if (q.flags?.[k]) s.flags[k] = 1;
  if (typeof q.paint === 'string') s.paint = q.paint; if (typeof q.jacket === 'string') s.jacket = q.jacket; return s;
}
/** the other villages keep their finds apart, so that Houtvenne's logbook stays as it was */
function loadOther(id) { let q = {}; try { q = JSON.parse(localStorage.getItem(`${KEY}.${id}`)) || {}; } catch { /* storage unavailable or damaged */ } const s = { rides: {} }; for (const k of OWN) s[k] = Array.isArray(q[k]) ? [...new Set(q[k])] : []; for (const k in q.rides || {}) if (Number.isFinite(q.rides[k]) && q.rides[k] > 0) s.rides[k] = q.rides[k]; return s; }
export const clock = t => `${Math.floor(t / 60)}:${(Math.floor(t * 10) % 600 / 10).toFixed(1).padStart(4, '0')}`;
export const medal = (id, t) => (t <= MEDALS[id][1] ? 'gold' : t <= MEDALS[id][0] ? 'silver' : 'bronze');

export class Goals {
  /** on(event, data) tells the interface what happened */
  constructor(scene, village, csm, bike, on) {
    Object.assign(this, { scene, v: village, csm, bike, on }); this.s = load(); this.ride = null; this.jump = ARM; this.t = 0; this.saveIn = 5; this.partial = {}; this.last = null; this.near = [];
    /** one entry per village: a: the village, data: its goals.json, s: what has been found there. The first one is Houtvenne, with the achievements */
    this.books = village.areas.map((a, k) => {
      const data = a.goals, s = k ? loadOther(a.id) : this.s; for (const r of data.rides) if (r.gold) MEDALS[r.id] = [r.silver, r.gold];
      // drop anything a newer map no longer has
      const ids = new Set(data.places.map(p => p.id)), names = new Set(data.streets), rides = new Set(data.rides.map(r => r.id)); s.found = s.found.filter(i => ids.has(i)); if (!k) s.photos = s.photos.filter(i => ids.has(i)); s.streets = s.streets.filter(n => names.has(n)); s.pigeons = s.pigeons.filter(i => Number.isInteger(i) && data.pigeons[i]); for (const id in s.rides) if (!rides.has(id)) delete s.rides[id];
      const places = data.places.map(p => { const w = k ? [p.text, p.name, p.hint] : PLACES[p.id] || []; return { ...p, book: k, text: w[0] || '', name: w[1] || p.id, hint: w[2] || '', kind: p.secret ? 'secret' : p.kind || a.meta.places.find(q => q.name === p.id)?.kind || 'place', found: s.found.includes(p.id) }; });
      const lengths = {}; for (const q of a.meta.streets) if (q.n) for (let i = 0; i + 3 < q.p.length; i += 2) lengths[q.n] = (lengths[q.n] || 0) + Math.hypot(q.p[i + 2] - q.p[i], q.p[i + 3] - q.p[i + 1]);
      return { a, k, data, s, places, lengths, partial: {} };
    });
    const { data, places } = this.home = this.books[0]; this.s.ach = this.s.ach.filter(i => ACHIEVEMENTS.some(a => a.id === i)); this.data = data;
    this.totals = { places: places.length, secret: places.filter(p => p.secret).length, pigeons: data.pigeons.length, streets: data.streets.length, rides: data.rides.length, hidden: s => places.filter(p => p.secret && s.found.includes(p.id)).length, gold: s => Object.entries(s.rides).filter(([i, t]) => medal(i, t) === 'gold').length };
    this.mouths = village.meta.pitches.filter(p => p[0] === 'soccer').slice(0, 2).flatMap(([, q], k) => { const P = [0, 2, 4, 6].map(i => [q[i], q[i + 1]]), m = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], A = m(P[0], P[1]), B = m(P[2], P[3]), L = Math.hypot(A[0] - B[0], A[1] - B[1]), u = [(A[0] - B[0]) / L, (A[1] - B[1]) / L], inset = k ? 3 : 1.6; return [[A[0] - u[0] * inset, A[1] - u[1] * inset, u[0], u[1]], [B[0] + u[0] * inset, B[1] + u[1] * inset, -u[0], -u[1]]]; });
    this._birds(); this._gates(); this._paths(); this._colours(); this.check(true);
  }
  // ------------------------------------------------------------ progress
  get places() { return this.books.flatMap(b => b.places); }
  save() { this.saveIn = 5; this.dirty = false; try { localStorage.setItem(KEY, JSON.stringify(this.s)); for (const b of this.books) if (b.k && (b.kept || OWN.some(k => b.s[k].length) || Object.keys(b.s.rides).length)) { b.kept = 1; localStorage.setItem(`${KEY}.${b.a.id}`, JSON.stringify(b.s)); } } catch { /* storage unavailable */ } }
  reset() { try { for (const b of this.books) localStorage.removeItem(b.k ? `${KEY}.${b.a.id}` : KEY); } catch { /* storage unavailable */ } this.stop(); this.s = load(); for (const b of this.books) { b.s = b.k ? loadOther(b.a.id) : this.s; b.partial = {}; for (const p of b.places) p.found = false; } this.birds.forEach(b => { b.fly = 0; }); this._paths(); this._colours(); this.on('changed'); }
  rank() { const n = this.s.ach.length; let r = 0; while (r + 1 < RANKS.length && n >= RANKS[r + 1][0]) r++; return { name: RANKS[r][1], next: RANKS[r + 1], n }; }
  progress(a) { const [have, need, f] = a.progress(this.s, this.totals); return { have: Math.min(have, need), need, f: f || (v => String(v)), k: Math.min(1, have / need) }; }
  unlocked(item) { return !item[3] || this.s.ach.includes(item[3]); }
  check(quiet) {
    const was = this.rank().name; for (const a of ACHIEVEMENTS) if (!this.s.ach.includes(a.id) && this.progress(a).k >= 1) { this.s.ach.push(a.id); this.dirty = true; if (!quiet) this.on('achievement', { a, gift: [...PAINTS.map(p => ['bike', p]), ...JACKETS.map(p => ['jacket', p])].find(([, p]) => p[3] === a.id) }); }
    const r = this.rank().name; if (!quiet && r !== was) this.on('rank', r); if (this.dirty) { this.save(); if (!quiet) this.on('changed'); }
  }
  _flag(k) { if (this.s.flags[k]) return; this.s.flags[k] = 1; this.check(); }
  wear(kind, id) { const item = (kind === 'paint' ? PAINTS : JACKETS).find(p => p[0] === id); if (!item || !this.unlocked(item)) return; this.s[kind] = id; this._colours(); this.save(); this.on('changed'); }
  _colours() { const pick = (L, id) => { const p = L.find(q => q[0] === id); return (p && this.unlocked(p) ? p : L[0])[2]; }; this.bike.setColours(pick(PAINTS, this.s.paint), pick(JACKETS, this.s.jacket)); }

  // ------------------------------------------------------------ every simulation step while riding
  /** r: rider, hours: time of day, street: name or null */
  update(dt, r, hours, street) {
    const s = this.s, p = r.p, L = this.last; this.t += dt; let d = 0;
    if (L) { const m = Math.hypot(p.x - L.x, p.z - L.z); d = m < 3 ? m : 0; } this.last = { x: p.x, z: p.z };
    if (r.speed > 0) { s.dist += d; this.jump += d; if (r.surface === 'paving') s.paving += d; if (r.surface === 'grass' || r.surface === 'ground') s.green += d; if (U.uNight.value > .5) s.night += d; } else if (r.speed < -.3) s.back += d;
    if (r.speed * 3.6 > s.top) s.top = Math.min(r.speed * 3.6, 99); if (r.hit > .4) s.clean = 0; else s.clean += d; s.cleanBest = Math.max(s.cleanBest, s.clean); if (r.edge === 1) this._flag('edge'); const bk = this.books.find(b => b.a.owns(p.x, p.z));
    if (d && street && bk?.data.streets.includes(street) && !bk.s.streets.includes(street)) { const q = bk.partial[street] = (bk.partial[street] || 0) + d; if (q > Math.min(50, bk.lengths[street] * .5)) { bk.s.streets.push(street); this._paths(); this.dirty = true; this.on('street', { name: street, n: bk.s.streets.length, of: bk.data.streets.length, village: bk.k && bk.a.name }); this._whole(bk, 'streets', 'Every street ridden'); } }
    if (r.speed > 1.5) for (const [x, z, ux, uz] of this.mouths) { const a = (p.x - x) * ux + (p.z - z) * uz, b = (p.x - x) * -uz + (p.z - z) * ux; if (a > 0 && a < 1.5 && Math.abs(b) < 3.4) this._flag('goal'); }
    if ((this.tick = (this.tick || 0) - dt) < 0) { this.tick = .25; this._look(p, hours); this.check(); if ((this.saveIn -= .25) < 0) this.save(); }
    if (this.ride) this._race(dt, r);
  }
  /** a village other than Houtvenne has nothing left of one kind */
  _whole(b, kind, what) { if (b.k && b.s[kind].length === (kind === 'found' ? b.places : b.data[kind]).length) this.on('whole', { village: b.a.name, what }); }
  _look(p, h) {
    for (const b of this.books) if (b.a.dist(p.x, p.z) < 100) for (const q of b.places) {
      const d = Math.hypot(p.x - q.x, p.z - q.z); if (d > q.r) continue;
      if (this.jump < ARM) { if (!q.found && !q.told) { q.told = 1; this.on('hint', 'Finds count once you have ridden a little way'); } continue; }
      if (!q.found) { q.found = true; b.s.found.push(q.id); this.dirty = true; this.on('place', q); this._whole(b, 'found', 'Every place found'); }
      if (q.kind === 'shop' && /akker/.test(q.id) && h >= PADDED.sun[0] && h < PADDED.sun[1]) this._flag('early'); if (q.id === 'De Fritschuur' && h >= PADDED.supper[0] && h < PADDED.supper[1]) this._flag('chips');
    }
    this.near = []; this.birds.forEach(({ x, z, b, n: k }, i) => { if (b.s.pigeons.includes(k)) return; const d = Math.hypot(p.x - x, p.z - z); if (d < NEARBY) this.near.push([i, d, x, z]); }); this.near.sort((a, b) => a[1] - b[1]);
    const n = this.near[0]; if (n && !this.ride) { if (n[1] < BELL * 1.6 && this.toldBird !== n[0]) { this.toldBird = n[0]; this.on('pigeon-near', { first: !this.books.some(b => b.s.pigeons.length) }); } if (this.t > (this.cooAt || 0)) { this.cooAt = this.t + 7; this.on('coo', { x: n[2], z: n[3], d: n[1] }); } }
  }
  /** the bell was rung */
  bell(p, hours) {
    if (Math.hypot(p.x - 14.5, p.z - 1.5) < 55 && (hours >= 23.5 || hours < .5)) this._flag('midnight');
    const got = this.birds.filter(b => !b.b.s.pigeons.includes(b.n) && Math.hypot(p.x - b.x, p.z - b.z) < BELL); for (const q of got) { const b = q.b; b.s.pigeons.push(q.n); q.fly = 1e-4; this.dirty = true; this.on('pigeon', { n: b.s.pigeons.length, of: b.data.pigeons.length, village: b.k && b.a.name }); } if (got.length) this.check();
  }
  photo(p) { const q = this.home.places.find(a => a.found && !this.s.photos.includes(a.id) && Math.hypot(p.x - a.x, p.z - a.z) < a.r + 15); if (q) { this.s.photos.push(q.id); this.dirty = true; this.check(); } }
  splash() { this._flag('splash'); }
  jumped() { this.jump = 0; this.last = null; this.stop(); }
  moved() { this.last = null; }
  /** direction and rough distance to something not found yet */
  nearest(p, L) { let b = null, m = 1e9; for (const [x, z] of L) { const d = Math.hypot(p.x - x, p.z - z); if (d < m) { m = d; b = [x, z]; } } if (!b) return ''; const w = ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west'][Math.round((Math.atan2(b[0] - p.x, p.z - b[1]) / Math.PI * 4 + 8)) % 8]; return m < 50 ? 'very close by' : `about ${m < 1000 ? Math.round(m / 50) * 50 + ' m' : (m / 1000).toFixed(1) + ' km'} to the ${w}`; }

  // ------------------------------------------------------------ timed rides
  route(id) { return this.books.flatMap(b => b.data.rides).find(r => r.id === id); }
  start(id, rider) {
    const bk = this.books.find(b => b.data.rides.some(r => r.id === id)), q = this.route(id), l = q.line; this.stop(); let L = [0]; for (let i = 2; i < l.length; i += 2) L.push(L.at(-1) + Math.hypot(l[i] - l[i - 2], l[i + 1] - l[i - 1]));
    rider.place(l[0], l[1], Math.atan2(l[0] - l[4], l[1] - l[5])); this.last = null; this.jump = ARM; this.ride = { id, q, L, s: bk.s, wait: 3, time: 0, gate: 0, at: 0, n: q.gates.length / 2, best: bk.s.rides[id] || 0 }; this.path = new Path2D(); for (let i = 0; i < l.length; i += 2) this.path.lineTo(l[i], l[i + 1]); this._setGates(); this.on('ride', this.ride);
  }
  stop() { if (!this.ride) return; this.ride = null; this.path = null; this._setGates(); this.on('ride', null); }
  get holding() { return !!this.ride && this.ride.wait > 0; }
  /** countdown runs while the bike stands still */
  hold(dt) { const r = this.ride, a = Math.ceil(r.wait); r.wait -= dt; const b = Math.ceil(r.wait); if (b !== a || !r.said) { r.said = 1; this.on('count', Math.max(0, b)); } }
  _race(dt, rd) {
    const r = this.ride, g = r.q.gates, l = r.q.line, p = rd.p; r.time += dt;
    let b = 1e9, k = r.at; for (let i = Math.max(0, r.at - 4); i < Math.min(l.length / 2, r.at + 14); i++) { const d = Math.hypot(l[i * 2] - p.x, l[i * 2 + 1] - p.z); if (d < b) { b = d; k = i; } } if (b < 30) r.at = k; const t = Math.min(l.length / 2 - 1, r.at + 4); r.dir = Math.atan2(p.x - l[t * 2], p.z - l[t * 2 + 1]) - rd.yaw; r.left = r.L.at(-1) - r.L[r.at];
    if (Math.hypot(g[r.gate * 2] - p.x, g[r.gate * 2 + 1] - p.z) < GATE) {
      r.gate++; if (r.gate < r.n) { this._setGates(); this.on('gate', r); return; }
      const old = r.s.rides[r.id], T = Math.round(r.time * 10) / 10, better = !old || T < old; if (better) { r.s.rides[r.id] = T; this.dirty = true; } this.stop(); this.jump = ARM; this.on('finish', { q: r.q, time: T, old, better, medal: medal(r.id, T) }); this.check();
    }
  }

  // ------------------------------------------------------------ things in the world
  _birds() {
    const tint = (g, c) => { g = g.index ? g.toNonIndexed() : g; g.deleteAttribute('uv'); const q = new THREE.Color(c), n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) q.toArray(a, i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; }, ball = (r, x, y, z, sx, sy, sz, c) => tint(new THREE.SphereGeometry(r, 14, 10).scale(sx, sy, sz).translate(x, y, z), c);
    const body = mergeGeometries([ball(.085, 0, .165, 0, .92, .95, 1.55, 0x8d97a3), ball(.055, 0, .235, -.105, .9, 1.25, .95, 0x3f6b5c), ball(.042, 0, .305, -.125, .92, .95, 1.1, 0x66727f), tint(new THREE.ConeGeometry(.011, .035, 6).rotateX(-Math.PI / 2).translate(0, .3, -.182), 0x3a3330), tint(new THREE.BoxGeometry(.075, .014, .13).rotateX(-.12).translate(0, .16, .17), 0x4c535c), ball(.008, .034, .312, -.143, 1, 1, 1, 0xd2601a), ball(.008, -.034, .312, -.143, 1, 1, 1, 0xd2601a), ...[-.03, .03].map(x => tint(new THREE.CylinderGeometry(.007, .007, .09, 5).translate(x, .045, 0), 0xb5463a))]);
    const wing = (() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, -.09, 0, 0, .09, .2, .005, -.1, .2, .005, -.1, 0, 0, .09, .2, 0, .08, .2, .005, -.1, .2, 0, .08, .4, 0, .06], 3)); g.computeVertexNormals(); g.setAttribute('uv', new THREE.Float32BufferAttribute(18, 2)); return tint(g, 0x9aa4af); })();
    const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .75, side: THREE.DoubleSide }); this.csm.setupMaterial(mat); this.ringMat = new THREE.MeshBasicMaterial({ color: 0xf2b544, transparent: true, opacity: .5, depthWrite: false }); const ring = new THREE.RingGeometry(.42, .5, 40).rotateX(-Math.PI / 2);
    this.birds = this.books.flatMap(b => b.data.pigeons.map(([x, z], n) => ({ x, z, n, b }))).map(({ x, z, n: k, b: bk }, i) => { const g = new THREE.Group(), b = new THREE.Mesh(body, mat), w = [1, -1].map(k => { const m = new THREE.Mesh(wing, mat); m.scale.x = k; m.position.set(k * .05, .2, 0); m.visible = false; return m; }), o = new THREE.Mesh(ring, this.ringMat); b.castShadow = true; g.add(b, ...w); g.scale.setScalar(1.35); o.position.set(x, 0, z); g.visible = o.visible = false; this.scene.add(g, o); return { b: bk, n: k, g, w, o, x, z, y: null, fly: 0, a: i * 2.4 }; });
  }
  _gates() {
    const post = x => new THREE.CylinderGeometry(.07, .07, 3.4, 10).translate(x, 1.6, 0), g = mergeGeometries([post(-3.6), post(3.6), new THREE.BoxGeometry(7.4, .62, .05).translate(0, 3.05, 0)].map(q => q.toNonIndexed())), c = document.createElement('canvas'); c.width = 512; c.height = 44; const x = c.getContext('2d'); x.fillStyle = '#f3efe4'; x.fillRect(0, 0, 512, 44); x.fillStyle = '#17211b'; for (let i = 0; i < 24; i++) for (let j = 0; j < 2; j++) if ((i + j) % 2) x.fillRect(i * 512 / 24, j * 22, 512 / 24, 22);
    this.flag = new THREE.CanvasTexture(c); this.flag.colorSpace = THREE.SRGBColorSpace; this.gates = [0, 1].map(k => { const m = new THREE.MeshStandardMaterial({ color: k ? 0xe9e4d4 : 0xf2b544, emissive: k ? 0x2a2820 : 0x6b4508, roughness: .6, transparent: !!k, opacity: k ? .55 : 1 }), F = new THREE.MeshStandardMaterial({ map: this.flag, emissive: 0x333333, roughness: .6 }); this.csm.setupMaterial(m); this.csm.setupMaterial(F); const o = new THREE.Group(), a = new THREE.Mesh(g, m), f = new THREE.Mesh(new THREE.PlaneGeometry(7.4, .62).translate(0, 3.05, .04), F); a.castShadow = !k; o.add(a, f); o.visible = false; this.scene.add(o); return { o, f }; });
  }
  _setGates() {
    const r = this.ride; this.gates.forEach(({ o, f }, k) => { const i = r ? r.gate + k : -1; o.visible = !!r && i < r.n; if (!o.visible) return; const g = r.q.gates, x = g[i * 2], z = g[i * 2 + 1], l = r.q.line; let b = 1e9, n = 1, along = r.L.at(-1) * (i + 1) / r.n; for (let j = 1; j < l.length / 2; j++) { const d = Math.abs(r.L[j] - along); if (d < b) { b = d; n = j; } } o.position.set(x, this.v.height(x, z), z); o.rotation.y = Math.atan2(l[n * 2 - 2] - l[n * 2], l[n * 2 - 1] - l[n * 2 + 1]); f.visible = i === r.n - 1; });
  }
  /** animation, also while paused in photo mode; c: camera position */
  draw(dt, c) {
    const T = U.uTime.value; this.ringMat.opacity = .28 + .22 * Math.sin(T * 3);
    this.birds.forEach((b, i) => {
      const gone = b.b.s.pigeons.includes(b.n), near = b.b.a.ready && Math.hypot(b.x - c.x, b.z - c.z) < 150; if (near && b.y === null) { b.y = b.b.a.height(b.x, b.z) + .01; b.o.position.y = b.y + .05; } b.o.visible = !gone && near; if (gone && !b.fly || !near && !b.fly) { b.g.visible = false; return; } b.g.visible = true; const [L, R] = b.w; L.visible = R.visible = b.fly > 0;
      if (!b.fly) { const k = Math.sin(T * .6 + b.a), n = Math.max(0, Math.sin(T * 1.7 + b.a * 3)); b.g.position.set(b.x, b.y, b.z); b.g.rotation.set(n > .93 ? -.35 : 0, b.a + Math.round(k * 2) * .6, 0); return; }
      b.fly += dt; const t = b.fly, h = Math.atan2(b.x + 229, b.z + 1762), s = t * t * 1.1 + t * 2; b.g.rotation.set(.25, h, 0); b.g.position.set(b.x - Math.sin(h) * s, b.y + t * 2.6 + Math.min(t, 2) * .8, b.z - Math.cos(h) * s); const f = Math.sin(T * 42) * .95 + .1; L.rotation.z = f; R.rotation.z = -f; if (t > 9) b.fly = 0;
    });
  }
  /** ridden streets, for the maps */
  _paths() { this.ridden = new Path2D(); for (const b of this.books) { const S = new Set(b.s.streets); for (const q of b.a.meta.streets) if (S.has(q.n)) { let on = false; for (let i = 2; i < q.p.length; i += 2) { if (!b.a.owns((q.p[i] + q.p[i - 2]) / 2, (q.p[i + 1] + q.p[i - 1]) / 2)) { on = false; continue; } if (!on) this.ridden.moveTo(q.p[i - 2], q.p[i - 1]); on = true; this.ridden.lineTo(q.p[i], q.p[i + 1]); } } } }
  /** draws in world metres; s = pixels per metre */
  overlay(g, s) {
    g.lineJoin = g.lineCap = 'round'; g.strokeStyle = 'rgba(242,181,68,.62)'; g.lineWidth = Math.max(2.6 / s, 3); g.stroke(this.ridden);
    if (this.ride) { g.strokeStyle = '#0d1a14'; g.lineWidth = 7 / s; g.stroke(this.path); g.strokeStyle = '#7fd0ff'; g.lineWidth = 4 / s; g.stroke(this.path); const q = this.ride.q.gates, i = this.ride.gate * 2; g.beginPath(); g.arc(q[i], q[i + 1], 7 / s, 0, 7); g.fillStyle = '#f2b544'; g.fill(); g.strokeStyle = '#0d1a14'; g.lineWidth = 2 / s; g.stroke(); }
    for (const [, , x, z] of this.near) { g.beginPath(); g.arc(x, z, 4.5 / s, 0, 7); g.fillStyle = '#fff'; g.fill(); g.strokeStyle = '#3f86b8'; g.lineWidth = 2.5 / s; g.stroke(); }
  }
}
