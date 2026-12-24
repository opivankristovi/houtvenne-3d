// Procedural geometry for generic parked European cars.
// Metres, y up, front = -Z, origin on the ground at the centre.
// One geometry per car and LOD with position, normal and aPart:
// 0 paint, 1 glass, 2 black trim/tyres/underbody, 3 rim/metal, 4 headlight, 5 tail light, 6 plate.
import * as THREE from 'three';

const PAINT = 0, GLASS = 1, BLACK = 2, METAL = 3, HEAD = 4, TAIL = 5, PLATE = 6;
const PI = Math.PI;
const clamp = THREE.MathUtils.clamp;

/** piecewise linear keyframes [[z, v], ...] */
function key(k, z) {
  if (z <= k[0][0]) return k[0][1];
  for (let i = 1; i < k.length; i++) if (z <= k[i][0]) {
    const [a, va] = k[i - 1], [b, vb] = k[i];
    return va + (vb - va) * (z - a) / (b - a);
  }
  return k[k.length - 1][1];
}

// ---- triangle soup -----------------------------------------------------------
class Soup {
  constructor() { this.P = []; this.K = []; }
  tri(a, b, c, part) {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
    if (Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx) < 2e-7) return;
    this.P.push(a, b, c); this.K.push(part);
  }
  quad(a, b, c, d, part) { this.tri(a, b, c, part); this.tri(a, c, d, part); }
  /** triangle wound so that its normal agrees with n */
  face(a, b, c, n, part) {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
    const d = (uy * vz - uz * vy) * n[0] + (uz * vx - ux * vz) * n[1] + (ux * vy - uy * vx) * n[2];
    if (d < 0) this.tri(a, c, b, part); else this.tri(a, b, c, part);
  }
  /** nearest hit of an axis-parallel ray coming from +dir side; axis 0 = x, 2 = z */
  hit(axis, dir, u, y) {
    const o = axis === 0 ? 2 : 0;
    let best = null;
    for (let i = 0; i < this.P.length; i += 3) {
      const a = this.P[i], b = this.P[i + 1], c = this.P[i + 2];
      const d = (b[o] - a[o]) * (c[1] - a[1]) - (c[o] - a[o]) * (b[1] - a[1]);
      if (Math.abs(d) < 1e-9) continue;
      const s = ((u - a[o]) * (c[1] - a[1]) - (c[o] - a[o]) * (y - a[1])) / d;
      const t = ((b[o] - a[o]) * (y - a[1]) - (u - a[o]) * (b[1] - a[1])) / d;
      if (s < -1e-6 || t < -1e-6 || s + t > 1 + 1e-6) continue;
      const v = a[axis] + s * (b[axis] - a[axis]) + t * (c[axis] - a[axis]);
      if (best === null || v * dir > best * dir) best = v;
    }
    return best;
  }
  /** append any three.js geometry as one part */
  add(geo, part) {
    const g = geo.index ? geo.toNonIndexed() : geo, p = g.attributes.position;
    for (let i = 0; i < p.count; i += 3) this.tri(...[0, 1, 2].map(j => [p.getX(i + j), p.getY(i + j), p.getZ(i + j)]), part);
  }
  /** geometry with smooth normals across edges flatter than the crease angle */
  build(crease = 38) {
    const cos = Math.cos(crease * PI / 180), n = this.P.length;
    const faces = [], map = new Map(), ids = new Array(n);
    for (let i = 0; i < n; i += 3) {
      const v = [0, 1, 2].map(j => new THREE.Vector3(...this.P[i + j]));
      const f = v[1].clone().sub(v[0]).cross(v[2].clone().sub(v[0])).normalize();
      faces.push(f);
      for (let j = 0; j < 3; j++) {
        const p = this.P[i + j], k = `${Math.round(p[0] * 2000)},${Math.round(p[1] * 2000)},${Math.round(p[2] * 2000)}`;
        const angle = v[(j + 1) % 3].clone().sub(v[j]).angleTo(v[(j + 2) % 3].clone().sub(v[j]));
        if (!map.has(k)) map.set(k, []);
        map.get(k).push([f, angle]);
        ids[i + j] = k;
      }
    }
    const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), part = new Float32Array(n), s = new THREE.Vector3();
    for (let i = 0; i < n; i++) {
      const f = faces[i / 3 | 0];
      s.set(0, 0, 0);
      for (const [g, w] of map.get(ids[i])) if (g.dot(f) > cos) s.addScaledVector(g, w);
      s.normalize();
      pos.set(this.P[i], i * 3); nor.set([s.x, s.y, s.z], i * 3); part[i] = this.K[i / 3 | 0];
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geo.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
    geo.setAttribute('aPart', new THREE.BufferAttribute(part, 1));
    geo.computeBoundingBox(); geo.computeBoundingSphere();
    return geo;
  }
}

/** loft half cross-sections (bottom -> top, x >= 0) along z, mirrored to both sides */
function loft(soup, zs, section, partOf) {
  const secs = zs.map(section);
  for (let i = 0; i + 1 < zs.length; i++) {
    const a = secs[i], b = secs[i + 1], z0 = zs[i], z1 = zs[i + 1], zm = (z0 + z1) / 2;
    for (let j = 0; j + 1 < a.length; j++) {
      const part = partOf(j, zm);
      for (const s of [1, -1]) {
        const A = [s * a[j][0], a[j][1], z0], B = [s * a[j + 1][0], a[j + 1][1], z0];
        const C = [s * b[j + 1][0], b[j + 1][1], z1], D = [s * b[j][0], b[j][1], z1];
        if (s > 0) soup.quad(A, B, C, D, part); else soup.quad(A, D, C, B, part);
      }
    }
  }
}

/** close the end of a loft; dir = -1 front, 1 rear */
function cap(soup, pts, z, dir, part) {
  const loop = [...pts, ...pts.slice().reverse().map(([x, y]) => [-x, y])];
  const out = loop.filter((p, i) => { const q = loop[(i + 1) % loop.length]; return Math.hypot(p[0] - q[0], p[1] - q[1]) > 1e-4; });
  for (const t of THREE.ShapeUtils.triangulateShape(out.map(p => new THREE.Vector2(p[0], p[1])), []))
    soup.face(...t.map(i => [out[i][0], out[i][1], z]), [0, 0, dir], part);
}

// ---- body --------------------------------------------------------------------
function shape(m) {
  const L = m.length, zf = -L / 2, zr = L / 2;
  const halfW = (z) => {
    const front = z < 0, R = front ? m.cornerF : m.cornerR, d = Math.min(z - zf, zr - z);
    const t = clamp(1 - d / R, 0, 1);
    const inset = front ? m.insetF : m.insetR;
    return m.width / 2 * (1 - inset * (1 - Math.sqrt(1 - t * t)) - 0.02 * (z / zr) ** 4);
  };
  const floor = (z) => key(m.floor, z);
  const shoulder = (z) => key(m.shoulder, z);
  const arch = (z) => {
    for (const za of m.axles) {
      const d = z - za;
      if (Math.abs(d) <= m.archR + 1e-6) return m.wheelR + Math.sqrt(Math.max(0, m.archR ** 2 - d * d));
    }
    return floor(z);
  };
  return { L, zf, zr, halfW, floor, shoulder, arch };
}

function bodySection(m, S, low) {
  return (z) => {
    const w = S.halfW(z), f = S.floor(z), yS = S.shoulder(z), ya = low ? lowArch(m, S, z) : S.arch(z);
    const xin = Math.min(m.width / 2 - 0.37, w - 0.08);
    const sill = Math.max(f + m.clad, ya + 0.012), mid = Math.max(m.mid, ya + 0.04);
    const sh = Math.max(yS - 0.085, mid + 0.02);
    const top = [w - 0.11, yS + 0.008], crown = m.crown * Math.min(1, w / (m.width / 2));
    if (low) return [[0, f], [w * 0.96, ya], [w, mid], [w - 0.004, sh], top, [0, yS + crown]];
    return [
      [0, f], [xin, f], [xin, ya], [w - 0.035, ya], [w - 0.008, sill], [w, mid], [w - 0.004, sh],
      [w - 0.042, yS - 0.018], top, [w * 0.52, yS + crown * 0.78], [0, yS + crown],
    ];
  };
}

function lowArch(m, S, z) {
  for (const za of m.axles) {
    const d = Math.abs(z - za);
    if (d < m.archR * 0.75) return m.wheelR + m.archR * 0.93;
  }
  return S.floor(z);
}

function bodyStations(m, S, low) {
  const { zf, zr } = S, R = m.archR, zs = [];
  if (low) {
    zs.push(zf, zf + m.cornerF * 0.3, zr - m.cornerR * 0.3, zr);
    for (const za of m.axles) zs.push(za - R, za - R * 0.72, za + R * 0.72, za + R);
  } else {
    for (const t of [0, 0.04, 0.14, 0.34, 0.62, 1]) zs.push(zf + t * m.cornerF, zr - t * m.cornerR);
    for (const za of m.axles) {
      for (let i = 0; i <= 8; i++) zs.push(za - R * Math.cos(i / 8 * PI));
      zs.push(za - R - 0.001, za + R + 0.001);
    }
    for (const z of m.lines) zs.push(z - 0.006, z + 0.006);
    for (const k of m.shoulder) zs.push(k[0]);
  }
  zs.sort((a, b) => a - b);
  const out = zs.filter((z, i) => i === 0 || z - zs[i - 1] > 5e-4);
  if (low) return out;
  const filled = [out[0]];
  for (let i = 1; i < out.length; i++) {
    const n = Math.ceil((out[i] - out[i - 1]) / 0.3);
    for (let k = 1; k <= n; k++) filled.push(out[i - 1] + (out[i] - out[i - 1]) * k / n);
  }
  return filled;
}

function addBody(soup, m, S, low) {
  const zs = bodyStations(m, S, low), sec = bodySection(m, S, low);
  const line = (z) => !low && m.lines.some(l => Math.abs(z - l) < 0.0055);
  loft(soup, zs, sec, (j, z) => {
    if (low) return j === 0 ? BLACK : PAINT;
    if (j <= 3) return BLACK;                       // underside, wheel wells, sill cladding
    if (line(z) && j <= 7) return BLACK;            // door shut-lines
    return PAINT;
  });
  for (const [z, dir] of [[zs[0], -1], [zs[zs.length - 1], 1]]) cap(soup, sec(z), z, dir, PAINT);
}

// ---- greenhouse ---------------------------------------------------------------
function addGlasshouse(soup, m, S, low) {
  const g = m.house, z0 = g.roof[0][0], z1 = g.roof[g.roof.length - 1][0];
  const inGlass = (z) => g.side.some(([a, b]) => z > a && z < b);
  const section = ([z, inset]) => {
    const w = S.halfW(z) - g.inset, yb = S.shoulder(z) - 0.02;
    const h = Math.max(0, key(g.roof, z) - yb);
    const x = (y) => w - Math.max(0, y - yb - 0.03) * g.tumble;
    const yc = yb + Math.max(Math.min(h, 0.03), h - g.header), yd = yb + h - Math.min(0.03, h * 0.2);
    const crown = g.crown * Math.min(1, h / 0.25);
    const xd = x(yd) - g.round;
    const a = [w, yb], c = [x(yc) - inset, yc], d = [xd, yd + crown * 0.15];
    if (low) return [a, c, d, [0, yb + h + crown]];
    const yB = yb + Math.min(0.045, h * 0.3);
    return [a, [x(yB) - inset, yB], c, d, [xd * 0.55, yb + h + crown * 0.75], [0, yb + h + crown]];
  };
  // stations carry the side-window inset so that pillars stand slightly proud
  const keys = g.roof.map(k => k[0]);
  let zs = low
    ? [z0, g.screen[1], keys[keys.length >> 1], g.side[g.side.length - 1][1], keys[keys.length - 2], z1]
    : [...keys, ...g.side.flat(), ...g.screen, ...(g.rear || [])];
  zs.sort((a, b) => a - b);
  zs = zs.filter((z, i) => i === 0 || z - zs[i - 1] > 1e-3);
  if (!low) {
    const filled = [zs[0]];
    for (let i = 1; i < zs.length; i++) {
      const n = Math.ceil((zs[i] - zs[i - 1]) / 0.17);
      for (let k = 1; k <= n; k++) filled.push(zs[i - 1] + (zs[i] - zs[i - 1]) * k / n);
    }
    zs = filled;
  }
  const st = [];
  for (let i = 0; i < zs.length; i++) {
    const before = i > 0 && inGlass((zs[i - 1] + zs[i]) / 2), after = i + 1 < zs.length && inGlass((zs[i] + zs[i + 1]) / 2);
    if (!low && i > 0 && i + 1 < zs.length && before !== after) st.push([zs[i], before ? 0.014 : 0], [zs[i], after ? 0.014 : 0]);
    else st.push([zs[i], !low && (before || after) && g.side.length ? 0.014 : 0]);
  }
  const within = (r, z) => r && z > r[0] && z < r[1];
  loft(soup, st.map(s => s[0]), (_, i) => section(st[i]), (j, z) => {
    const top = within(g.screen, z) || within(g.rear, z);
    if (low) return j === 0 ? (inGlass(z) ? GLASS : PAINT) : j === 2 && top ? GLASS : PAINT;
    if (j === 0) return inGlass(z) ? BLACK : PAINT;
    if (j === 1) return inGlass(z) ? (g.bPillar.some(b => Math.abs(z - b) < 0.05) ? BLACK : GLASS) : PAINT;
    if (j >= 3 && top) return GLASS;
    return PAINT;
  });
  if (key(g.roof, z1) - S.shoulder(z1) > 0.1) cap(soup, section([z1, 0]), z1, 1, PAINT);
}

// ---- wheels -------------------------------------------------------------------
/** revolve [offset along +x (outwards), radius, part of the segment that follows] */
function revolve(soup, profile, n, cx, cy, cz, side) {
  const p = (i, [u, r]) => { const t = i / n * 2 * PI - PI / 2; return [cx + side * u, cy + Math.sin(t) * r, cz + Math.cos(t) * r]; };
  for (let k = 0; k + 1 < profile.length; k++) {
    const a = profile[k], b = profile[k + 1];
    for (let i = 0; i < n; i++) {
      const A = p(i, a), B = p(i + 1, a), C = p(i + 1, b), D = p(i, b);
      if (side > 0) soup.quad(A, D, C, B, a[2]); else soup.quad(A, B, C, D, a[2]);
    }
  }
}

function addWheel(soup, m, side, za, low) {
  const r = m.wheelR, cx = side * (m.width / 2 - 0.125), rim = r * 0.71;
  if (low) {
    revolve(soup, [[-0.09, r, BLACK], [0.1, r, BLACK], [0.1, rim, METAL], [0.101, 0.001, METAL]], 8, cx, r, za, side);
    return;
  }
  revolve(soup, [
    [-0.085, 0.001, BLACK], [-0.09, rim, BLACK], [-0.098, r - 0.04, BLACK],
    [-0.062, r, BLACK], [0.062, r, BLACK], [0.088, r - 0.012, BLACK], [0.103, r - 0.055, BLACK],
    [0.092, rim + 0.004, METAL], [0.102, rim - 0.006, METAL], [0.05, rim - 0.026, BLACK],
    [0.03, 0.001, BLACK],
  ], 20, cx, r, za, side);
  // hub
  revolve(soup, [[0.03, 0.068, METAL], [0.093, 0.062, METAL], [0.102, 0.034, BLACK], [0.104, 0.001, BLACK]], 10, cx, r, za, side);
  // twin spokes
  const n = m.spokes;
  for (let i = 0; i < n; i++) {
    const t = i / n * 2 * PI + 0.3;
    for (const s of [-1, 1]) {
      const pt = (rad, a, u) => [cx + side * u, r + Math.sin(t + a) * rad, za + Math.cos(t + a) * rad];
      const front = [pt(0.05, s * 0.34 - 0.2, 0.092), pt(0.05, s * 0.34 + 0.2, 0.092), pt(rim - 0.014, s * 0.19 + 0.055, 0.09), pt(rim - 0.014, s * 0.19 - 0.055, 0.09)];
      const back = front.map(p => [p[0] - side * 0.035, p[1], p[2]]);
      const n0 = [side, 0, 0];
      soup.face(front[0], front[1], front[2], n0, METAL); soup.face(front[0], front[2], front[3], n0, METAL);
      for (const [a, b] of [[1, 2], [3, 0]]) {
        const mx = (front[a][1] + front[b][1]) / 2, mz = (front[a][2] + front[b][2]) / 2;
        const cy = front.reduce((v, p) => v + p[1], 0) / 4, czz = front.reduce((v, p) => v + p[2], 0) / 4;
        const out = [0, mx - cy, mz - czz];
        soup.face(front[a], front[b], back[b], out, METAL); soup.face(front[a], back[b], back[a], out, METAL);
      }
    }
  }
}

// ---- details -----------------------------------------------------------------
/** patch on the front (dir -1) or rear (dir 1); corners [bl, br, tr, tl] in x,y */
function decal(soup, body, dir, c, part, lift = 0.01, nu = 6, nv = 3) {
  const P = [];
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
    const u = i / nu, v = j / nv;
    const x = (c[0][0] * (1 - u) + c[1][0] * u) * (1 - v) + (c[3][0] * (1 - u) + c[2][0] * u) * v;
    const y = (c[0][1] * (1 - u) + c[1][1] * u) * (1 - v) + (c[3][1] * (1 - u) + c[2][1] * u) * v;
    const z = body.hit(2, dir, x, y);
    P.push(z === null ? null : [x, y, z + dir * lift]);
  }
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
    const a = j * (nu + 1) + i, q = [P[a], P[a + 1], P[a + nu + 2], P[a + nu + 1]];
    if (q.some(p => !p)) continue;
    soup.face(q[0], q[1], q[2], [0, 0, dir], part); soup.face(q[0], q[2], q[3], [0, 0, dir], part);
  }
}
const mirrorX = (c) => [[-c[1][0], c[1][1]], [-c[0][0], c[0][1]], [-c[3][0], c[3][1]], [-c[2][0], c[2][1]]];
const rect = (x0, x1, y0, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];

function addArchTrim(soup, m, S, body) {
  for (const za of m.axles) for (const side of [-1, 1]) {
    const rows = [];
    for (let i = 0; i <= 12; i++) {
      // from below the hub line on one side over the top to the other
      const t = -0.12 + i / 12 * (PI + 0.24);
      const at = (r) => [za + Math.cos(t) * r, Math.max(S.floor(za), m.wheelR + Math.sin(t) * r)];
      const xAt = ([z, y], lift) => {
        const hz = za + (z - za) * 1.012, hy = Math.max(y, S.arch(z)) + 0.008;
        const x = body.hit(0, side, hz, hy) ?? side * (S.halfW(z) - 0.02);
        return [x + side * lift, y, z];
      };
      const a = at(m.archR - 0.012), b = at(m.archR + m.flare);
      const outer = xAt(b, 0.014);
      rows.push([xAt(a, -0.04), xAt(a, 0.016), outer, [outer[0] - side * 0.03, outer[1], outer[2]]]);
    }
    for (let i = 0; i < 12; i++) {
      const p = rows[i], q = rows[i + 1], t = -0.12 + (i + 0.5) / 12 * (PI + 0.24);
      const radial = [0, Math.sin(t), Math.cos(t)];
      for (const [k, n] of [[0, [0, -radial[1], -radial[2]]], [1, [side, 0, 0]], [2, radial]]) {
        soup.face(p[k], p[k + 1], q[k + 1], n, BLACK); soup.face(p[k], q[k + 1], q[k], n, BLACK);
      }
    }
  }
}

function addDetails(soup, m, S, body) {
  const { zf, zr, halfW, shoulder } = S, d = m.details, hw = m.width / 2;
  // nose
  const wf = halfW(zf + 0.05);
  const head = [[wf * 0.5, d.headY], [wf * 0.95, d.headY + 0.015], [wf * 0.97, d.headY + d.headH], [wf * 0.5, d.headY + d.headH - 0.02]];
  for (const c of [head, mirrorX(head)]) {
    decal(soup, body, -1, c, HEAD, 0.017, 5, 3);
  }
  // dark housings around the headlamps
  for (const c of [head, mirrorX(head)]) {
    const mx = (c[0][0] + c[1][0] + c[2][0] + c[3][0]) / 4, my = (c[0][1] + c[1][1] + c[2][1] + c[3][1]) / 4;
    decal(soup, body, -1, c.map(([x, y]) => [x + Math.sign(x - mx) * 0.014, y + Math.sign(y - my) * 0.014]), BLACK, 0.009, 5, 3);
  }
  const gy = d.grilleY;
  decal(soup, body, -1, [[-wf * 0.34, gy], [wf * 0.34, gy], [wf * 0.45, gy + d.grilleH], [-wf * 0.45, gy + d.grilleH]], BLACK, 0.012, 6, 3);
  for (const k of [0.34, 0.66]) decal(soup, body, -1, rect(-wf * 0.34, wf * 0.34, gy + d.grilleH * k - 0.006, gy + d.grilleH * k + 0.006), METAL, 0.019, 6, 1);
  const iy = S.floor(zf) + 0.035;
  decal(soup, body, -1, [[-wf * 0.62, iy], [wf * 0.62, iy], [wf * 0.52, iy + 0.12], [-wf * 0.52, iy + 0.12]], BLACK, 0.011, 8, 2);
  decal(soup, body, -1, rect(-0.26, 0.26, d.plateF - 0.056, d.plateF + 0.056), PLATE, 0.024, 4, 1);
  // tail
  const wr = halfW(zr - 0.05);
  const tail = rect(wr * 0.66, wr * 0.95, d.tailY, d.tailY + d.tailH);
  for (const c of [tail, mirrorX(tail)]) decal(soup, body, 1, c, TAIL, 0.014, 3, 3);
  decal(soup, body, 1, rect(-0.26, 0.26, d.plateR - 0.056, d.plateR + 0.056), PLATE, 0.018, 4, 1);
  decal(soup, body, 1, rect(-0.31, 0.31, d.plateR - 0.085, d.plateR + 0.085), BLACK, 0.008, 4, 1);
  const ry = S.floor(zr) + 0.015;
  decal(soup, body, 1, rect(-wr * 0.86, wr * 0.86, ry, ry + 0.14), BLACK, 0.012, 8, 2);
  for (const [a, b] of d.rearLines) decal(soup, body, 1, rect(a[0], b[0], a[1], b[1]), BLACK, 0.007, b[0] - a[0] > 0.1 ? 8 : 1, b[1] - a[1] > 0.1 ? 6 : 1);

  for (const side of [-1, 1]) {
    // handles
    for (const z of d.handles) {
      const y = shoulder(z) - 0.15, x = body.hit(0, side, z, y) ?? side * halfW(z);
      soup.add(new THREE.BoxGeometry(0.03, 0.03, 0.15).translate(x + side * 0.006, y, z), d.handlePart);
      soup.add(new THREE.BoxGeometry(0.008, 0.055, 0.19).translate(x + side * 0.001, y - 0.004, z), BLACK);
    }
    // mirrors
    const mz = d.mirrorZ, my = shoulder(mz) + 0.09;
    soup.add(new THREE.BoxGeometry(0.16, 0.035, 0.07).translate(side * (hw - 0.04), my - 0.065, mz), BLACK);
    const shell = new THREE.SphereGeometry(1, 10, 6).toNonIndexed(), p = shell.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const sq = (v) => Math.sign(v) * Math.abs(v) ** 0.7;
      p.setXYZ(i, sq(p.getX(i)) * 0.11, sq(p.getY(i)) * d.mirrorH, Math.min(sq(p.getZ(i)) * 0.075, 0.035));
    }
    soup.add(shell.translate(side * (hw + 0.09), my, mz), PAINT);
    soup.add(new THREE.BoxGeometry(0.17, d.mirrorH * 1.5, 0.006).translate(side * (hw + 0.09), my, mz + 0.037), GLASS);
    // roof rails
    if (m.rails) {
      const [a, b] = m.rails, x = side * (halfW((a + b) / 2) - 0.28);
      const top = (z) => key(m.house.roof, z) + m.house.crown * 0.55;
      const pts = [];
      for (let i = 0; i <= 10; i++) {
        const z = a + (b - a) * i / 10;
        pts.push(new THREE.Vector3(x, top(z) + (i === 0 || i === 10 ? -0.01 : 0.045), z));
      }
      soup.add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 10, 0.017, 5), METAL);
      for (const z of [a + 0.03, (a + b) / 2, b - 0.03]) soup.add(new THREE.BoxGeometry(0.03, 0.06, 0.08).translate(x, top(z) + 0.02, z), BLACK);
    }
    // wipers
    const za = m.house.screen[0] + 0.1;
    const y = (z) => key(m.house.roof, z) + m.house.crown * 0.6 + 0.012;
    const wip = new THREE.TubeGeometry(new THREE.LineCurve3(
      new THREE.Vector3(side < 0 ? -0.55 : 0.05, y(za), za), new THREE.Vector3(side < 0 ? -0.08 : 0.5, y(za + 0.07) + 0.004, za + 0.07)), 1, 0.009, 4);
    soup.add(wip, BLACK);
  }
  // antenna
  const az = m.antenna, ay = key(m.house.roof, az) + m.house.crown;
  soup.add(new THREE.ConeGeometry(0.035, 0.09, 6).scale(0.7, 1, 2).translate(0, ay + 0.02, az), BLACK);
}

function addLowDetails(soup, m, S, body) {
  const { zf, zr, halfW } = S, d = m.details;
  const wf = halfW(zf + 0.05), wr = halfW(zr - 0.05);
  const head = rect(wf * 0.5, wf * 0.95, d.headY, d.headY + d.headH);
  const tail = rect(wr * 0.66, wr * 0.95, d.tailY, d.tailY + d.tailH);
  for (const c of [head, mirrorX(head)]) decal(soup, body, -1, c, HEAD, 0.045, 1, 1);
  for (const c of [tail, mirrorX(tail)]) decal(soup, body, 1, c, TAIL, 0.045, 1, 1);
  decal(soup, body, -1, rect(-0.26, 0.26, d.plateF - 0.056, d.plateF + 0.056), PLATE, 0.025, 1, 1);
  decal(soup, body, 1, rect(-0.26, 0.26, d.plateR - 0.056, d.plateR + 0.056), PLATE, 0.025, 1, 1);
}

function car(m, low) {
  const S = shape(m), soup = new Soup();
  addBody(soup, m, S, low);
  addGlasshouse(soup, m, S, low);
  // snapshot of the shell, so later details are projected on it and not on each other
  const body = new Soup(); body.P = soup.P.slice();
  for (const za of m.axles) for (const side of [-1, 1]) addWheel(soup, m, side, za, low);
  if (low) addLowDetails(soup, m, S, body);
  else { addArchTrim(soup, m, S, body); addDetails(soup, m, S, body); }
  return soup.build();
}

// ---- models ------------------------------------------------------------------
const MODELS = [
  {
    name: 'hatchback', length: 4.0, width: 1.75, height: 1.46,
    wheelR: 0.32, archR: 0.375, flare: 0.04, spokes: 5, axles: [-1.25, 1.28],
    cornerF: 0.55, cornerR: 0.4, insetF: 0.22, insetR: 0.14, crown: 0.045, mid: 0.56, clad: 0.09,
    floor: [[-2, 0.25], [-1.75, 0.18], [1.7, 0.2], [2, 0.32]],
    shoulder: [[-2, 0.66], [-1.93, 0.74], [-1.6, 0.81], [-0.95, 0.91], [-0.5, 0.93], [0.6, 0.97], [1.5, 1.02], [1.92, 1.02], [2, 0.93]],
    lines: [-0.86, 0.14, 0.93],
    house: {
      roof: [[-1.03, 0.9], [-0.55, 1.19], [-0.2, 1.355], [0.15, 1.42], [0.6, 1.43], [1.05, 1.405], [1.42, 1.355], [1.6, 1.29], [1.93, 1.0]],
      inset: 0.075, tumble: 0.34, crown: 0.035, header: 0.085, round: 0.045,
      side: [[-0.82, 1.3]], bPillar: [0.14], screen: [-0.98, -0.2], rear: [1.55, 1.88],
    },
    antenna: 1.3,
    details: {
      headY: 0.6, headH: 0.11, grilleY: 0.52, grilleH: 0.13, plateF: 0.43, plateR: 0.66,
      tailY: 0.8, tailH: 0.17, handles: [-0.03, 0.78], handlePart: PAINT, mirrorZ: -0.74, mirrorH: 0.07,
      rearLines: [[[-0.6, 0.53], [0.6, 0.539]]],
    },
  },
  {
    name: 'estate', length: 4.6, width: 1.82, height: 1.48,
    wheelR: 0.325, archR: 0.385, flare: 0.038, spokes: 7, axles: [-1.45, 1.36],
    cornerF: 0.6, cornerR: 0.4, insetF: 0.22, insetR: 0.13, crown: 0.045, mid: 0.55, clad: 0.085,
    floor: [[-2.3, 0.25], [-2.0, 0.18], [2.0, 0.21], [2.3, 0.33]],
    shoulder: [[-2.3, 0.64], [-2.22, 0.72], [-1.85, 0.8], [-1.1, 0.9], [-0.6, 0.93], [0.7, 0.97], [1.9, 1.01], [2.23, 1.01], [2.3, 0.93]],
    lines: [-1.02, 0.03, 0.96],
    house: {
      roof: [[-1.2, 0.89], [-0.7, 1.19], [-0.33, 1.37], [0.05, 1.44], [0.6, 1.45], [1.3, 1.43], [1.88, 1.385], [2.05, 1.32], [2.25, 0.99]],
      inset: 0.08, tumble: 0.33, crown: 0.033, header: 0.085, round: 0.045,
      side: [[-0.98, 1.0], [1.09, 1.82]], bPillar: [0.04], screen: [-1.15, -0.34], rear: [2.01, 2.21],
    },
    rails: [-0.15, 1.75], antenna: 1.8,
    details: {
      headY: 0.59, headH: 0.1, grilleY: 0.49, grilleH: 0.14, plateF: 0.41, plateR: 0.68,
      tailY: 0.79, tailH: 0.16, handles: [-0.15, 0.82], handlePart: PAINT, mirrorZ: -0.9, mirrorH: 0.07,
      rearLines: [[[-0.66, 0.55], [0.66, 0.559]]],
    },
  },
  {
    name: 'suv', length: 4.4, width: 1.84, height: 1.64,
    wheelR: 0.345, archR: 0.41, flare: 0.075, spokes: 5, axles: [-1.36, 1.34],
    cornerF: 0.55, cornerR: 0.42, insetF: 0.2, insetR: 0.14, crown: 0.05, mid: 0.66, clad: 0.17,
    floor: [[-2.2, 0.33], [-1.95, 0.24], [1.9, 0.26], [2.2, 0.4]],
    shoulder: [[-2.2, 0.78], [-2.12, 0.88], [-1.75, 0.97], [-0.95, 1.07], [-0.5, 1.09], [0.8, 1.13], [1.8, 1.18], [2.12, 1.17], [2.2, 1.06]],
    lines: [-0.92, 0.1, 0.92],
    house: {
      roof: [[-1.06, 1.06], [-0.6, 1.37], [-0.28, 1.53], [0.1, 1.595], [0.6, 1.605], [1.2, 1.585], [1.72, 1.53], [1.9, 1.46], [2.14, 1.14]],
      inset: 0.08, tumble: 0.3, crown: 0.035, header: 0.09, round: 0.05,
      side: [[-0.86, 1.0], [1.09, 1.55]], bPillar: [0.11], screen: [-1.01, -0.28], rear: [1.85, 2.09],
    },
    rails: [-0.1, 1.55], antenna: 1.65,
    details: {
      headY: 0.75, headH: 0.1, grilleY: 0.63, grilleH: 0.18, plateF: 0.53, plateR: 0.8,
      tailY: 0.95, tailH: 0.17, handles: [-0.07, 0.76], handlePart: PAINT, mirrorZ: -0.78, mirrorH: 0.08,
      rearLines: [[[-0.66, 0.66], [0.66, 0.669]]],
    },
  },
  {
    name: 'van', length: 5.0, width: 1.95, height: 1.98,
    wheelR: 0.335, archR: 0.405, flare: 0.055, spokes: 6, axles: [-1.66, 1.55],
    cornerF: 0.55, cornerR: 0.16, insetF: 0.18, insetR: 0.06, crown: 0.03, mid: 0.64, clad: 0.17,
    floor: [[-2.5, 0.3], [-2.3, 0.23], [2.35, 0.27], [2.5, 0.34]],
    shoulder: [[-2.5, 0.82], [-2.4, 0.95], [-2.05, 1.07], [-1.7, 1.13], [-1.2, 1.16], [2.5, 1.16]],
    lines: [-1.2, -0.28, 1.04],
    house: {
      roof: [[-1.82, 1.11], [-1.45, 1.5], [-1.08, 1.82], [-0.82, 1.915], [-0.4, 1.95], [2.3, 1.95], [2.43, 1.93], [2.47, 1.86]],
      inset: 0.04, tumble: 0.11, crown: 0.03, header: 0.14, round: 0.07,
      side: [[-1.55, -0.4]], bPillar: [], screen: [-1.76, -1.06],
    },
    antenna: -0.7,
    details: {
      headY: 0.76, headH: 0.13, grilleY: 0.62, grilleH: 0.18, plateF: 0.5, plateR: 0.72,
      tailY: 0.82, tailH: 0.34, handles: [-0.45, -0.1], handlePart: BLACK, mirrorZ: -1.45, mirrorH: 0.14,
      // rear doors
      rearLines: [[[-0.005, 0.5], [0.005, 1.82]], [[-0.82, 0.5], [-0.81, 1.82]], [[0.81, 0.5], [0.82, 1.82]], [[-0.82, 1.82], [0.82, 1.83]]],
    },
  },
];

/** { name, length, width, height, high, low } per model; width excludes the mirrors */
export function carModels() {
  return MODELS.map(m => ({ name: m.name, length: m.length, width: m.width, height: m.height, high: car(m, false), low: car(m, true) }));
}
