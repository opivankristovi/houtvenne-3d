// Procedural Dutch-style touring bicycle with rider.
// Metres, y up, forward = -Z, origin on the ground midway between the wheels.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const clamp = THREE.MathUtils.clamp;
const PI = Math.PI;

// ---- layout ----------------------------------------------------------------
const WHEEL_R = 0.35;
const REAR_AXLE = V(0, WHEEL_R, 0.55);
const FRONT_AXLE = V(0, WHEEL_R, -0.55);
const BB = V(0, 0.28, 0.10);
const CRANK = 0.17;
const PEDAL_X = 0.14;
const HEAD_ANGLE = 69 * PI / 180;
const STEER_AXIS = V(0, Math.sin(HEAD_ANGLE), Math.cos(HEAD_ANGLE));
// a point of the steering axis (the fork has 5 cm rake)
const STEER_ORIGIN = FRONT_AXLE.clone().addScaledVector(V(0, Math.cos(HEAD_ANGLE), -Math.sin(HEAD_ANGLE)), -0.05);
const onAxis = (y) => STEER_ORIGIN.clone().addScaledVector(STEER_AXIS, (y - STEER_ORIGIN.y) / STEER_AXIS.y);

const HIP = V(0, 1.03, 0.30);
const SPINE = V(0, 0.921, -0.39).normalize();
const BACK = V(0, 0.39, 0.921).normalize();
const HIP_X = 0.095;
const THIGH = 0.44, SHIN = 0.43, UPPER_ARM = 0.31, FOREARM = 0.27;
const SHOULDER_X = 0.172, SHOULDER_S = 0.418;
const NECK = V(0, 1.50, 0.095);
const EYE = V(0, 1.665, -0.045);
const GRIP = V(0.283, 1.065, -0.288);            // right grip centre
const GRIP_AXIS = V(0.92, 0, 0.40).normalize();  // right grip, pointing outwards
const WRIST = V(0.265, 1.098, -0.222);           // right wrist
const ANKLE = V(0, 0.098, 0.105);                // relative to pedal spindle

// ---- colours ----------------------------------------------------------------
const C = {
  chrome: 0xc9cdd1, alu: 0xaeb3b8, steel: 0x6d7278, chain: 0x3d3f42,
  rubber: 0x17171a, tread: 0x202023, wall: 0xb9b7a8, black: 0x1b1c1f, leather: 0x6b3f22,
  amber: 0xe8861a, red: 0xb3140f, bottle: 0xd9dde0, cap: 0x2a5d9c,
  jacket: 0x2a5f9e, jacketDark: 0x1c3f6b, trousers: 0x2b2f3a, pack: 0x9c6a24, packDark: 0x5f4119,
  glove: 0x2b241f, shoe: 0x4a2f1f, sole: 0xc9bfa8,
  skin: 0xc98e6c, lip: 0xa0605a, hair: 0x4a3120, helmet: 0xd8d9d6, helmetDark: 0x26282c, eye: 0x1d1a18,
};

// ---- geometry helpers --------------------------------------------------------
function tint(geo, hex) {
  const n = geo.attributes.position.count;
  const c = new THREE.Color(hex);
  const a = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) a.set([c.r, c.g, c.b], i * 3);
  geo.setAttribute('color', new THREE.BufferAttribute(a, 3));
  if (!geo.index) geo.setIndex([...Array(n).keys()]);
  return geo;
}

const Y = V(0, 1, 0);
function orient(geo, center, dir) {
  geo.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(Y, dir.clone().normalize()));
  return geo.translate(center.x, center.y, center.z);
}
// cylinder / cone from a to b
function rod(a, b, r1, hex, radial = 8, r2 = r1, open = false) {
  const d = b.clone().sub(a);
  const g = new THREE.CylinderGeometry(r2, r1, d.length(), radial, 1, open);
  return tint(orient(g, a.clone().add(b).multiplyScalar(0.5), d), hex);
}
function ball(p, r, hex, sx = 1, sy = 1, sz = 1, w = 10, h = 7) {
  return tint(new THREE.SphereGeometry(r, w, h).scale(sx, sy, sz).translate(p.x, p.y, p.z), hex);
}
function box(p, sx, sy, sz, hex, rx = 0) {
  return tint(new THREE.BoxGeometry(sx, sy, sz).rotateX(rx).translate(p.x, p.y, p.z), hex);
}
function tube(points, r, hex, seg = 16, radial = 7) {
  const curve = new THREE.CatmullRomCurve3(points, false, 'centripetal');
  return tint(new THREE.TubeGeometry(curve, seg, r, radial), hex);
}
// torus whose axis is X (wheel plane), centred on p
function hoop(p, R, r, hex, radial = 6, seg = 48, arc = PI * 2) {
  return tint(new THREE.TorusGeometry(R, r, radial, seg, arc).rotateY(PI / 2).translate(p.x, p.y, p.z), hex);
}

/**
 * Lofted elliptical tube. rings: [{p, rx, rz, color, t?: tangent, w?: [boneA, weightA, boneB, weightB]}]
 * Rounded caps are added at both ends.
 */
function loft(rings, radial = 16, { skin = false, power = 1, capStart = 1, capEnd = 1 } = {}) {
  const n = rings.length;
  rings.forEach((r, i) => {
    if (!r.t) r.t = rings[Math.min(i + 1, n - 1)].p.clone().sub(rings[Math.max(i - 1, 0)].p).normalize();
  });
  const cap = (r, sign, amount) => [0.45, 0.82, 1].map((k) => {
    const a = k * PI / 2, f = Math.max(Math.cos(a), 0.02);
    return { ...r, p: r.p.clone().addScaledVector(r.t, sign * Math.sin(a) * Math.min(r.rx, r.rz) * amount), rx: r.rx * f, rz: r.rz * f };
  });
  const all = [...cap(rings[0], -1, capStart).reverse(), ...rings, ...cap(rings[n - 1], 1, capEnd)];
  const pos = [], uv = [], col = [], si = [], sw = [], idx = [];
  const side = V(), other = V(), v = V(), c = new THREE.Color();
  let len = 0;
  const shape = (x) => Math.sign(x) * Math.pow(Math.abs(x), power);
  all.forEach((r, i) => {
    side.set(1, 0, 0).addScaledVector(r.t, -r.t.x).normalize();
    other.crossVectors(r.t, side);
    if (i) len += r.p.distanceTo(all[i - 1].p);
    c.set(r.color);
    const circ = PI * (r.rx + r.rz);
    for (let j = 0; j <= radial; j++) {
      const a = (j / radial) * PI * 2 + PI / 2;
      v.copy(r.p).addScaledVector(side, shape(Math.cos(a)) * r.rx).addScaledVector(other, shape(Math.sin(a)) * r.rz);
      pos.push(v.x, v.y, v.z);
      uv.push((j / radial) * Math.max(circ, 0.2), len);
      col.push(c.r, c.g, c.b);
      if (skin) { const w = r.w; si.push(w[0], w[2], 0, 0); sw.push(w[1], w[3], 0, 0); }
    }
  });
  const row = radial + 1;
  for (let i = 0; i < all.length - 1; i++) {
    for (let j = 0; j < radial; j++) {
      const a = i * row + j, b = a + 1, d = a + row, e = d + 1;
      idx.push(a, b, d, b, e, d);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  if (skin) {
    g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(si, 4));
    g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sw, 4));
  }
  g.setIndex(idx);
  g.computeVertexNormals();
  // weld normals across the uv seam
  const nor = g.attributes.normal;
  for (let i = 0; i < all.length; i++) {
    const a = i * row, b = a + radial;
    v.set(nor.getX(a) + nor.getX(b), nor.getY(a) + nor.getY(b), nor.getZ(a) + nor.getZ(b)).normalize();
    nor.setXYZ(a, v.x, v.y, v.z); nor.setXYZ(b, v.x, v.y, v.z);
  }
  return g;
}
const ring = (x, y, z, rx, rz, color) => ({ p: V(x, y, z), rx, rz, color });

// mudguard: curved strip concentric with the wheel; angles from +Z (rear) towards +Y
function mudguard(axle, a0, a1, hex) {
  const R = WHEEL_R + 0.022;
  const prof = [[-0.034, -0.016], [-0.027, -0.004], [-0.015, 0.004], [0, 0.007], [0.015, 0.004], [0.027, -0.004], [0.034, -0.016]];
  const thick = 0.003;
  const loop = [...prof.map(([x, r]) => [x, r + thick]), ...prof.slice().reverse().map(([x, r]) => [x, r])];
  const seg = 34, m = loop.length, pos = [], uv = [], idx = [];
  for (let i = 0; i <= seg; i++) {
    const a = a0 + (a1 - a0) * i / seg;
    for (const [x, dr] of loop) {
      pos.push(x, axle.y + (R + dr) * Math.sin(a), axle.z + (R + dr) * Math.cos(a));
      uv.push(x, i / seg);
    }
  }
  for (let i = 0; i < seg; i++) {
    for (let j = 0; j < m; j++) {
      const a = i * m + j, b = i * m + (j + 1) % m, c = a + m, d = b + m;
      idx.push(a, c, b, b, c, d);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  const flat = g.toNonIndexed();
  flat.computeVertexNormals();
  return tint(flat, hex);
}

// woven fabric normal map, generated without a canvas
function weaveTexture() {
  const S = 64, data = new Uint8Array(S * S * 4);
  const height = (x, y) => {
    const cx = Math.floor(x / 8), cy = Math.floor(y / 8);
    const warp = (cx + cy) & 1;
    return Math.sin(((warp ? x : y) % 8 + 0.5) / 8 * PI) + 0.15 * Math.sin(x * 1.7 + y * 2.3);
  };
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      const nx = (height((x + S - 1) % S, y) - height((x + 1) % S, y)) * 0.8;
      const ny = (height(x, (y + S - 1) % S) - height(x, (y + 1) % S)) * 0.8;
      const l = Math.hypot(nx, ny, 1);
      data.set([(nx / l * 0.5 + 0.5) * 255, (ny / l * 0.5 + 0.5) * 255, (1 / l * 0.5 + 0.5) * 255, 255], (y * S + x) * 4);
    }
  }
  const t = new THREE.DataTexture(data, S, S);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(18, 18);
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  t.anisotropy = 4;
  t.needsUpdate = true;
  return t;
}

// two-bone IK: writes the middle joint into `joint` and the reachable end into `end`
const _dir = V(), _side = V();
function solveIK(root, target, a, b, pole, joint, end) {
  _dir.copy(target).sub(root);
  let d = _dir.length();
  _dir.divideScalar(d);
  d = clamp(d, Math.abs(a - b) + 0.01, a + b - 0.001);
  _side.copy(pole).addScaledVector(_dir, -pole.dot(_dir)).normalize();
  const cos = clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1);
  joint.copy(root).addScaledVector(_dir, a * cos).addScaledVector(_side, a * Math.sqrt(1 - cos * cos));
  end.copy(root).addScaledVector(_dir, d);
}

export class BikeModel {
  constructor() {
    this.group = new THREE.Group();
    this.group.name = 'bike';
    this.body = new THREE.Group();   // everything that leans
    this.group.add(this.body);

    this._makeMaterials();
    this._buildFrame();
    this._buildSteering();
    this._buildWheels();
    this._buildDrivetrain();
    this._buildRider();

    this.eye = new THREE.Object3D();
    this.eye.position.copy(EYE);
    this.body.add(this.eye);

    this._crankAngle = PI / 2;
    this._crankRate = 0;
    this._wheelAngle = 0;
    this._bobAmount = 0;
    this.update(0, { speed: 0, steer: 0, lean: 0, pedaling: false, headYaw: 0, headPitch: 0 });
  }

  _makeMaterials() {
    const std = (o) => new THREE.MeshStandardMaterial(o);
    const weave = weaveTexture();
    this.mat = {
      paint: new THREE.MeshPhysicalMaterial({ color: 0x0d4a32, metalness: 0.35, roughness: 0.34, clearcoat: 1, clearcoatRoughness: 0.08 }),
      metal: std({ vertexColors: true, metalness: 0.7, roughness: 0.32 }),
      matte: std({ vertexColors: true, metalness: 0.02, roughness: 0.72 }),
      fabric: std({ vertexColors: true, roughness: 0.88, normalMap: weave, normalScale: new THREE.Vector2(0.5, 0.5) }),
      smooth: std({ vertexColors: true, roughness: 0.62 }),
      head: std({ vertexColors: true, roughness: 0.55 }),
      frontLamp: std({ color: 0xdfe6ea, roughness: 0.15, metalness: 0.2, emissive: 0xfff1cc, emissiveIntensity: 0 }),
      rearLamp: std({ color: 0x7a0c08, roughness: 0.25, emissive: 0xff1608, emissiveIntensity: 0 }),
    };
  }

  _mesh(parent, parts, material) {
    const clean = parts.map((g) => {
      if (material === this.mat.paint) g.deleteAttribute('color');
      return g;
    });
    const geo = mergeGeometries(clean, false);
    parts.forEach((g) => g.dispose());
    const m = new THREE.Mesh(geo, material);
    m.castShadow = m.receiveShadow = true;
    parent.add(m);
    return m;
  }

  // ---- static frame ----------------------------------------------------------
  _buildFrame() {
    const paint = [], metal = [], matte = [], lamp = [];
    const seatDir = V(0, 0.951, 0.309);
    const seatTop = BB.clone().addScaledVector(seatDir, 0.585);
    const headTop = onAxis(0.94), headBot = onAxis(0.765);
    const topFront = onAxis(0.915), downFront = onAxis(0.79);

    paint.push(rod(headBot, headTop, 0.025, 0, 14));
    paint.push(rod(seatTop, topFront, 0.0158, 0, 12));
    paint.push(rod(BB, downFront, 0.0178, 0, 12));
    paint.push(rod(BB, seatTop, 0.017, 0, 12));
    paint.push(rod(V(-0.04, BB.y, BB.z), V(0.04, BB.y, BB.z), 0.027, 0, 14));
    for (const p of [seatTop, topFront, downFront]) paint.push(ball(p, 0.021, 0));
    for (const s of [-1, 1]) {
      const axle = V(s * 0.062, REAR_AXLE.y, REAR_AXLE.z);
      paint.push(tube([V(s * 0.03, BB.y, BB.z + 0.01), V(s * 0.05, 0.29, 0.22), axle], 0.0105, 0, 12, 8));
      paint.push(tube([V(s * 0.016, seatTop.y - 0.02, seatTop.z), V(s * 0.047, 0.71, 0.36), axle], 0.009, 0, 14, 8));
      metal.push(box(V(s * 0.064, 0.35, 0.55), 0.007, 0.038, 0.048, C.steel));
    }
    // chrome lug bands on the head tube
    for (const p of [headTop, headBot]) metal.push(rod(p.clone().addScaledVector(STEER_AXIS, -0.007), p.clone().addScaledVector(STEER_AXIS, 0.007), 0.028, C.chrome, 16));

    // seat post, clamp, saddle with rails and springs
    const postTop = BB.clone().addScaledVector(seatDir, 0.685);
    metal.push(rod(seatTop.clone().addScaledVector(seatDir, -0.02), postTop, 0.0128, C.chrome, 10));
    metal.push(rod(seatTop.clone().addScaledVector(seatDir, -0.012), seatTop.clone().addScaledVector(seatDir, 0.012), 0.021, C.steel, 12));
    for (const s of [-1, 1]) {
      metal.push(tube([V(s * 0.012, 0.952, 0.21), V(s * 0.028, 0.93, 0.28), V(s * 0.038, 0.93, 0.38), V(s * 0.06, 0.95, 0.425)], 0.004, C.steel, 10, 5));
      metal.push(rod(V(s * 0.05, 0.93, 0.405), V(s * 0.05, 0.955, 0.41), 0.012, C.steel, 8));
    }
    matte.push(tint(loft([
      ring(0, 0.966, 0.175, 0.018, 0.012, 0), ring(0, 0.962, 0.23, 0.026, 0.017, 0),
      ring(0, 0.956, 0.29, 0.042, 0.019, 0), ring(0, 0.958, 0.35, 0.082, 0.02, 0),
      ring(0, 0.966, 0.40, 0.092, 0.022, 0), ring(0, 0.968, 0.43, 0.07, 0.018, 0),
    ], 18, { capStart: 0.8, capEnd: 0.5 }), C.leather));

    // rear mudguard and stays
    matte.push(mudguard(REAR_AXLE, -0.12, 2.62, C.black));
    paint.push(mudguard(REAR_AXLE, 0.25, 2.55, 0).scale(0.55, 1, 1).translate(0, 0.0028, 0));
    for (const s of [-1, 1]) {
      metal.push(rod(V(s * 0.068, 0.35, 0.55), V(s * 0.03, 0.43, 0.91), 0.0035, C.steel, 5));
    }

    // rear carrier
    const deck = 0.765;
    for (const s of [-1, 1]) {
      metal.push(tube([V(s * 0.02, 0.775, 0.32), V(s * 0.072, deck, 0.45), V(s * 0.075, deck, 0.78), V(s * 0.04, deck, 0.83), V(0, deck, 0.835)], 0.0062, C.steel, 22, 6));
      metal.push(rod(V(s * 0.072, deck, 0.74), V(s * 0.078, 0.36, 0.555), 0.0055, C.steel, 6));
      metal.push(rod(V(s * 0.072, deck, 0.52), V(s * 0.078, 0.36, 0.545), 0.0055, C.steel, 6));
      metal.push(rod(V(s * 0.026, deck, 0.50), V(s * 0.026, deck, 0.83), 0.0045, C.steel, 6));
    }
    for (const z of [0.50, 0.62, 0.74]) metal.push(rod(V(-0.074, deck, z), V(0.074, deck, z), 0.005, C.steel, 6));
    matte.push(box(V(0, deck + 0.009, 0.63), 0.02, 0.006, 0.26, C.black)); // snelbinder strap

    // rear lamp + reflector
    matte.push(box(V(0, 0.727, 0.838), 0.068, 0.052, 0.03, C.black));
    lamp.push(box(V(0, 0.732, 0.856), 0.054, 0.03, 0.012, C.red));
    matte.push(box(V(0, 0.534, 0.886), 0.038, 0.034, 0.01, C.red, -0.5));

    // chain stay kickstand
    metal.push(rod(V(-0.055, 0.29, 0.21), V(-0.085, 0.25, 0.52), 0.008, C.steel, 7));
    matte.push(ball(V(-0.085, 0.25, 0.52), 0.012, C.black));

    // chain: two runs, sprocket, chain guard
    const cx = 0.052;
    for (const [a, b] of [[V(cx, BB.y + 0.092, BB.z), V(cx, REAR_AXLE.y + 0.04, REAR_AXLE.z)], [V(cx, BB.y - 0.092, BB.z), V(cx, REAR_AXLE.y - 0.04, REAR_AXLE.z)]]) {
      const n = 26, ang = Math.atan2(b.y - a.y, b.z - a.z);
      for (let i = 0; i < n; i++) metal.push(box(a.clone().lerp(b, (i + 0.5) / n), i % 2 ? 0.007 : 0.01, 0.0085, a.distanceTo(b) / n * 0.86, C.chain, -ang));
    }
    metal.push(hoop(V(0, 0, 0), 0.04, 0.0048, C.chain, 5, 14, PI).rotateX(PI / 2).translate(cx, REAR_AXLE.y, REAR_AXLE.z));
    metal.push(hoop(V(0, 0, 0), 0.092, 0.0046, C.chain, 5, 24, PI).rotateX(-PI / 2).translate(cx, BB.y, BB.z));
    metal.push(rod(V(0.046, 0.35, 0.55), V(0.056, 0.35, 0.55), 0.037, C.steel, 18));
    // painted guard over the upper run
    paint.push(tube([V(0.062, 0.355, 0.06), V(0.062, 0.386, 0.10), V(0.062, 0.405, 0.16), V(0.062, 0.412, 0.34), V(0.062, 0.41, 0.50)], 0.011, 0, 20, 8).scale(0.6, 1, 1).translate(0.062 * 0.4, 0, 0));

    // bottle in a cage on the down tube
    const down = downFront.clone().sub(BB).normalize();
    const up = V(0, -down.z, down.y); // perpendicular, towards the rider
    if (up.y < 0) up.negate();
    const b0 = BB.clone().addScaledVector(down, 0.17).addScaledVector(up, 0.055);
    const at = (s) => b0.clone().addScaledVector(down, s);
    matte.push(rod(at(0), at(0.17), 0.034, C.bottle, 14));
    matte.push(rod(at(0.06), at(0.11), 0.0348, C.cap, 14, 0.0348, true));
    matte.push(rod(at(0.17), at(0.195), 0.034, C.bottle, 14, 0.016));
    matte.push(rod(at(0.195), at(0.222), 0.015, C.cap, 10));
    for (const s of [0.015, 0.13]) {
      const t = new THREE.TorusGeometry(0.037, 0.0035, 5, 16);
      t.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0, 0, 1), down));
      const p = at(s);
      metal.push(tint(t.translate(p.x, p.y, p.z), C.chrome));
    }

    this._mesh(this.body, paint, this.mat.paint);
    this._mesh(this.body, metal, this.mat.metal);
    this._mesh(this.body, matte, this.mat.matte);
    this._mesh(this.body, lamp, this.mat.rearLamp);
  }

  // ---- steering assembly (geometry expressed in body space, pivot = STEER_ORIGIN) ----
  _buildSteering() {
    this.steer = new THREE.Group();
    this.steer.position.copy(STEER_ORIGIN);
    this.body.add(this.steer);
    const paint = [], metal = [], matte = [], lamp = [];

    const crown = onAxis(0.744);
    paint.push(rod(crown.clone().addScaledVector(STEER_AXIS, -0.012), onAxis(0.766), 0.024, 0, 12));
    paint.push(box(crown.clone().addScaledVector(STEER_AXIS, -0.006), 0.11, 0.026, 0.04, 0, 0.36));
    for (const s of [-1, 1]) {
      const top = crown.clone().add(V(s * 0.048, -0.01, 0));
      const mid = onAxis(0.55).add(V(s * 0.052, 0, -0.004));
      const low = onAxis(0.42).add(V(s * 0.056, 0, -0.028));
      paint.push(tube([top, mid, low, V(s * 0.058, FRONT_AXLE.y, FRONT_AXLE.z)], 0.0115, 0, 18, 9));
      metal.push(ball(V(s * 0.064, FRONT_AXLE.y, FRONT_AXLE.z), 0.011, C.chrome));
      metal.push(rod(V(s * 0.062, 0.35, -0.55), V(s * 0.028, 0.47, -0.905), 0.0035, C.steel, 5)); // mudguard stay
    }
    matte.push(mudguard(FRONT_AXLE, 0.28, 2.62, C.black));
    paint.push(mudguard(FRONT_AXLE, 0.36, 2.5, 0).scale(0.55, 1, 1).translate(0, 0.0028, 0));

    // headset, steerer, stem
    metal.push(rod(onAxis(0.945), onAxis(0.962), 0.023, C.chrome, 14));
    metal.push(rod(onAxis(0.955), onAxis(1.015), 0.0135, C.chrome, 10));
    const clampP = V(0, 1.062, -0.366);
    metal.push(tube([onAxis(0.99), onAxis(1.03), onAxis(1.03).lerp(clampP, 0.5).add(V(0, 0.012, 0)), clampP], 0.0135, C.chrome, 12, 8));
    metal.push(ball(onAxis(1.018), 0.017, C.chrome));
    metal.push(rod(V(-0.028, clampP.y, clampP.z), V(0.028, clampP.y, clampP.z), 0.019, C.chrome, 12));

    // swept handlebar
    const barPts = [];
    for (const s of [-1, 1]) {
      const pts = [V(s * 0.30, 1.065, -0.281), V(s * 0.225, 1.066, -0.314), V(s * 0.13, 1.068, -0.358), clampP];
      barPts.push(...(s < 0 ? pts : pts.slice(0, 3).reverse()));
    }
    metal.push(tube(barPts, 0.0112, C.chrome, 48, 8));

    for (const s of [-1, 1]) {
      const axis = V(s * GRIP_AXIS.x, 0, GRIP_AXIS.z);
      const g = V(s * GRIP.x, GRIP.y, GRIP.z);
      const at = (d) => g.clone().addScaledVector(axis, d);
      matte.push(rod(at(-0.052), at(0.056), 0.0165, C.leather, 12));
      matte.push(rod(at(-0.06), at(-0.05), 0.019, C.black, 12));
      matte.push(ball(at(0.057), 0.0175, C.black, 1, 1, 1));
      // brake lever, clamp and cable
      metal.push(rod(at(-0.082), at(-0.063), 0.0155, C.black, 10));
      metal.push(tube([at(-0.072), at(-0.062).add(V(0, -0.008, -0.04)), at(-0.02).add(V(0, -0.016, -0.056)), at(0.042).add(V(0, -0.018, -0.047))], 0.0052, C.alu, 14, 6));
      matte.push(tube([at(-0.074), at(-0.085).add(V(-s * 0.02, 0.01, -0.07)), V(s * 0.05, 0.96, -0.39), V(s * 0.028, 0.86, -0.33)], 0.0028, C.black, 20, 4));
      this._buildHand(matte, s, at, axis);
    }
    // bell (left)
    const bell = V(-0.165, 1.082, -0.345);
    metal.push(tint(new THREE.SphereGeometry(0.029, 16, 6, 0, PI * 2, 0, PI / 2).translate(bell.x, bell.y, bell.z), C.chrome));
    metal.push(rod(bell.clone().add(V(0, -0.016, 0)), bell, 0.008, C.steel, 8));
    metal.push(rod(bell.clone().add(V(0, -0.001, 0)), bell.clone().add(V(0, 0.003, 0)), 0.029, C.alu, 16));

    // headlamp on the fork crown
    const lp = V(0, 0.788, -0.43);
    metal.push(tube([crown.clone(), V(0, 0.76, -0.385), lp], 0.006, C.steel, 8, 6));
    metal.push(rod(lp.clone().add(V(0, 0, 0.012)), lp.clone().add(V(0, 0, -0.048)), 0.017, C.chrome, 16, 0.038));
    metal.push(hoop(V(0, 0, 0), 0.037, 0.0045, C.chrome, 6, 24).rotateY(PI / 2).translate(lp.x, lp.y, lp.z - 0.049));
    lamp.push(ball(lp.clone().add(V(0, 0, -0.049)), 0.034, 0xffffff, 1, 1, 0.3, 14, 8));
    matte.push(box(V(0, 0.534, -0.886), 0.03, 0.028, 0.008, C.bottle, 0.5)); // white reflector

    const shift = (g) => g.translate(-STEER_ORIGIN.x, -STEER_ORIGIN.y, -STEER_ORIGIN.z);
    this._mesh(this.steer, paint.map(shift), this.mat.paint);
    this._mesh(this.steer, metal.map(shift), this.mat.metal);
    this._mesh(this.steer, matte.map(shift), this.mat.matte);
    this._mesh(this.steer, lamp.map(shift), this.mat.frontLamp);
  }

  // gloved hand wrapped round a grip; s = -1 left, +1 right
  _buildHand(out, s, at, axis) {
    // frame across the grip: e1 = up, e2 = towards the front
    const e1 = V(0, 1, 0);
    const e2 = V(0, 0, -1).addScaledVector(axis, axis.z).normalize();
    // angle 0 = top, +90 deg = front
    const around = (d, ang, r) => at(d).addScaledVector(e1, Math.cos(ang) * r).addScaledVector(e2, Math.sin(ang) * r);
    const finger = (d, a0, a1, r, th) => {
      const pts = [];
      for (let i = 0; i <= 5; i++) pts.push(around(d, a0 + (a1 - a0) * i / 5, r));
      out.push(tube(pts, th, C.glove, 12, 7));
      out.push(ball(pts[5], th, C.glove, 1, 1, 1, 7, 5));
      out.push(ball(pts[0], th, C.glove, 1, 1, 1, 7, 5));
    };
    [-0.029, -0.01, 0.009, 0.027].forEach((d, i) => finger(d, -0.35, i === 3 ? 3.0 : 3.35, 0.0252, i === 3 ? 0.0082 : 0.0093));
    finger(-0.038, -0.9, -3.25, 0.027, 0.0108); // thumb
    const wrist = V(s * WRIST.x, WRIST.y, WRIST.z);
    const palm = around(0.0, -0.55, 0.031);
    const mid = palm.clone().lerp(wrist, 0.5).add(V(0, 0.004, 0));
    out.push(tint(loft([
      { p: palm, rx: 0.038, rz: 0.015, color: C.glove },
      { p: mid, rx: 0.034, rz: 0.02, color: C.glove },
      { p: wrist, rx: 0.029, rz: 0.026, color: C.glove },
    ], 12), C.glove));
  }

  // ---- wheels ------------------------------------------------------------------
  _buildWheels() {
    const make = (parent, pos) => {
      const spin = new THREE.Group();
      spin.position.copy(pos);
      parent.add(spin);
      const rubber = [], metal = [];
      // tyre: lathe of the cross-section, axis turned to X
      const profile = [];
      const rc = 0.3245, rt = 0.025;
      const shape = [
        [-150, 0.8], [-120, 1], [-90, 1.02], [-62, 1.0], [-42, 1.0], [-34, 0.9], [-26, 1.02], [-9, 1.02],
        [-4, 0.92], [4, 0.92], [9, 1.02], [26, 1.02], [34, 0.9], [42, 1.0], [62, 1.0], [90, 1.02], [120, 1], [150, 0.8],
      ];
      for (const [deg, k] of shape) {
        const a = deg * PI / 180;
        profile.push(new THREE.Vector2(rc + rt * k * Math.cos(a), rt * k * Math.sin(a)));
      }
      rubber.push(tint(new THREE.LatheGeometry(profile, 56).rotateZ(PI / 2), C.rubber));
      for (const s of [-1, 1]) {
        rubber.push(hoop(V(s * 0.0232, 0, 0), 0.3235, 0.0032, C.wall, 4, 56)); // reflective sidewall stripe
        metal.push(hoop(V(s * 0.015, 0, 0), 0.3, 0.0045, C.chrome, 5, 56));
      }
      const rim = [[0.306, -0.016], [0.29, -0.015], [0.283, -0.008], [0.282, 0], [0.283, 0.008], [0.29, 0.015], [0.306, 0.016]]
        .map(([r, y]) => new THREE.Vector2(r, y));
      metal.push(tint(new THREE.LatheGeometry(rim, 56).rotateZ(PI / 2), C.alu));
      // 32 laced spokes
      for (let i = 0; i < 32; i++) {
        const s = i % 2 ? 1 : -1;
        const a = i / 32 * PI * 2;
        const lead = (i % 4 < 2 ? 1 : -1) * 0.85;
        const hub = V(s * 0.033, Math.cos(a + lead) * 0.028, Math.sin(a + lead) * 0.028);
        const rimP = V(s * 0.004, Math.cos(a) * 0.286, Math.sin(a) * 0.286);
        metal.push(rod(hub, rimP, 0.00155, C.chrome, 3, 0.00155, true));
      }
      metal.push(rod(V(-0.045, 0, 0), V(0.045, 0, 0), 0.017, C.alu, 12));
      for (const s of [-1, 1]) metal.push(rod(V(s * 0.03, 0, 0), V(s * 0.037, 0, 0), 0.033, C.alu, 16));
      metal.push(rod(V(-0.064, 0, 0), V(0.064, 0, 0), 0.0065, C.steel, 8));
      // amber spoke reflectors + valve
      for (const s of [-1, 1]) rubber.push(box(V(0, s * 0.19, 0), 0.012, 0.025, 0.075, C.amber));
      metal.push(rod(V(0, 0, 0.285), V(0, 0, 0.25), 0.0035, C.steel, 6));
      this._mesh(spin, metal, this.mat.metal);
      this._mesh(spin, rubber, this.mat.matte);
      return spin;
    };
    this.rearWheel = make(this.body, REAR_AXLE);
    this.frontWheel = make(this.steer, FRONT_AXLE.clone().sub(STEER_ORIGIN));
  }

  // ---- crankset, pedals, shoes ---------------------------------------------------
  _buildDrivetrain() {
    this.crank = new THREE.Group();
    this.crank.position.copy(BB);
    this.body.add(this.crank);
    const metal = [];
    const X = 0.052;
    // toothed chainring
    const teeth = 40, shape = new THREE.Shape();
    for (let i = 0; i <= teeth * 4; i++) {
      const a = i / (teeth * 4) * PI * 2;
      const r = (i % 4 === 1 || i % 4 === 2) ? 0.097 : 0.09;
      shape[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r);
    }
    shape.holes.push(new THREE.Path().absarc(0, 0, 0.074, 0, PI * 2, true));
    metal.push(tint(new THREE.ExtrudeGeometry(shape, { depth: 0.004, bevelEnabled: false, curveSegments: 20 })
      .rotateY(PI / 2).translate(X - 0.002, 0, 0), C.alu));
    for (let i = 0; i < 5; i++) {
      const a = i / 5 * PI * 2 + 0.3;
      metal.push(rod(V(X, 0, 0), V(X, Math.cos(a) * 0.078, Math.sin(a) * 0.078), 0.008, C.alu, 6, 0.005));
    }
    metal.push(rod(V(-0.068, 0, 0), V(0.072, 0, 0), 0.015, C.chrome, 12));
    for (const s of [-1, 1]) {
      // right crank points up at angle 0
      const a = V(s * 0.068, 0, 0), b = V(s * 0.078, s * CRANK, 0);
      metal.push(rod(a, b, 0.0145, C.chrome, 8, 0.01));
      metal.push(ball(a, 0.021, C.chrome), ball(b, 0.012, C.chrome));
    }
    this._mesh(this.crank, metal, this.mat.metal);

    this.pedals = [-1, 1].map((s) => {
      const g = new THREE.Group();
      this.body.add(g);
      const parts = [];
      parts.push(rod(V(-s * 0.062, 0, 0), V(s * 0.035, 0, 0), 0.006, C.steel, 6));
      parts.push(box(V(0, 0, 0), 0.092, 0.022, 0.07, C.black));
      for (const z of [-0.036, 0.036]) parts.push(box(V(0, 0, z), 0.06, 0.012, 0.004, C.amber));
      // shoe: sole + upper, toe towards -Z
      const x = s * 0.004;
      parts.push(tint(loft([
        ring(x, 0.022, 0.155, 0.036, 0.011, 0), ring(x, 0.022, 0.09, 0.043, 0.011, 0),
        ring(x, 0.022, 0.0, 0.049, 0.011, 0), ring(x + s * 0.004, 0.025, -0.075, 0.038, 0.01, 0),
      ], 14, { power: 0.8 }), C.sole));
      parts.push(tint(loft([
        ring(x, 0.056, 0.148, 0.033, 0.032, 0), ring(x, 0.062, 0.105, 0.043, 0.04, 0),
        ring(x, 0.055, 0.05, 0.047, 0.033, 0), ring(x, 0.046, -0.01, 0.047, 0.024, 0),
        ring(x + s * 0.004, 0.04, -0.07, 0.036, 0.019, 0),
      ], 16, { power: 0.85 }), C.shoe));
      parts.push(rod(V(0, 0.07, ANKLE.z), V(0, ANKLE.y + 0.012, ANKLE.z), 0.042, C.shoe, 14, 0.045));
      for (let i = 0; i < 3; i++) parts.push(rod(V(x - 0.022, 0.086 - i * 0.011, 0.05 - i * 0.028), V(x + 0.022, 0.086 - i * 0.011, 0.05 - i * 0.028), 0.0035, C.sole, 5));
      this._mesh(g, parts, this.mat.matte);
      return g;
    });
  }

  // ---- rider -----------------------------------------------------------------------
  _buildRider() {
    // limbs: 0 = left, 1 = right
    this.limbs = [-1, 1].map((s) => ({
      s,
      hip: V(s * HIP_X, HIP.y, HIP.z), knee: V(), ankle: V(), footTarget: V(),
      shoulder: V(), shoulderBind: V(s * SHOULDER_X, 0, 0).add(HIP).addScaledVector(SPINE, SHOULDER_S),
      elbow: V(), wrist: V(), handTarget: V(),
      kneePole: V(s * 0.07, 0, -1).normalize(), elbowPole: V(s * 0.75, -0.55, 0.3).normalize(),
    }));

    // bind pose: cranks level, handlebar straight
    this.limbs.forEach((l) => {
      const pedal = V(l.s * PEDAL_X, BB.y, BB.z - l.s * CRANK);
      l.footTarget.copy(pedal).add(ANKLE);
      solveIK(l.hip, l.footTarget, THIGH, SHIN, l.kneePole, l.knee, l.ankle);
      l.shoulder.copy(l.shoulderBind);
      l.handTarget.set(l.s * WRIST.x, WRIST.y, WRIST.z);
      solveIK(l.shoulder, l.handTarget, UPPER_ARM, FOREARM, l.elbowPole, l.elbow, l.wrist);
    });

    const fabric = [], skinParts = [];
    const bones = [];
    const addBone = (p) => { const b = new THREE.Bone(); b.position.copy(p); this.body.add(b); bones.push(b); return b; };
    this.torsoBone = addBone(HIP);

    // limbs as continuous skinned lofts
    const limb = (root, joint, end, keys, ia, ib) => {
      const d1 = joint.clone().sub(root).normalize(), d2 = end.clone().sub(joint).normalize();
      const BL = 0.22;
      return loft(keys.map(([t, r, color]) => {
        const p = t <= 1 ? root.clone().lerp(joint, t) : joint.clone().lerp(end, t - 1);
        const k = THREE.MathUtils.smoothstep(t, 1 - BL, 1 + BL);
        return { p, rx: r, rz: r * 1.04, color, t: d1.clone().lerp(d2, k).normalize(), w: [ia, 1 - k, ib, k] };
      }), 16, { skin: true, capStart: 0.7 });
    };
    this.limbs.forEach((l) => {
      l.thigh = bones.length; addBone(l.hip);
      addBone(l.knee);
      l.upper = bones.length; addBone(l.shoulder);
      addBone(l.elbow);
      l.thighDir = l.knee.clone().sub(l.hip).normalize();
      l.shinDir = l.ankle.clone().sub(l.knee).normalize();
      l.upperDir = l.elbow.clone().sub(l.shoulder).normalize();
      l.foreDir = l.wrist.clone().sub(l.elbow).normalize();
      const T = C.trousers, J = C.jacket, D = C.jacketDark;
      fabric.push(limb(l.hip, l.knee, l.ankle, [
        [0, 0.066, T], [0.15, 0.076, T], [0.35, 0.074, T], [0.55, 0.067, T], [0.72, 0.058, T], [0.85, 0.054, T], [0.93, 0.054, T],
        [1, 0.055, T], [1.07, 0.054, T], [1.15, 0.053, T], [1.3, 0.058, T], [1.45, 0.055, T], [1.65, 0.046, T], [1.82, 0.042, T],
        [1.93, 0.044, T], [1.95, 0.047, T], [1.99, 0.046, T],
      ], l.thigh, l.thigh + 1));
      fabric.push(limb(l.shoulder, l.elbow, l.wrist, [
        [0, 0.056, J], [0.15, 0.056, J], [0.35, 0.049, J], [0.6, 0.044, J], [0.82, 0.04, J], [0.92, 0.041, J], [1, 0.042, J],
        [1.08, 0.041, J], [1.18, 0.04, J], [1.4, 0.039, J], [1.65, 0.035, J], [1.83, 0.033, J], [1.85, 0.035, D], [1.96, 0.033, D],
      ], l.upper, l.upper + 1));
    });

    // torso
    const spineRing = (s, rx, rz, color, back = 0) => ({
      p: HIP.clone().addScaledVector(SPINE, s).addScaledVector(BACK, back), rx, rz, color, w: [0, 1, 0, 0], t: SPINE,
    });
    fabric.push(loft([
      spineRing(-0.035, 0.115, 0.08, C.trousers, 0.005), spineRing(0.01, 0.16, 0.11, C.trousers, 0.008),
      spineRing(0.07, 0.158, 0.11, C.trousers, 0.006), spineRing(0.095, 0.148, 0.103, C.trousers),
      spineRing(0.097, 0.16, 0.113, C.jacketDark), spineRing(0.13, 0.155, 0.108, C.jacketDark),
      spineRing(0.132, 0.149, 0.102, C.jacket), spineRing(0.21, 0.148, 0.104, C.jacket, 0.008),
      spineRing(0.30, 0.171, 0.118, C.jacket, 0.012), spineRing(0.38, 0.193, 0.118, C.jacket, 0.008),
      spineRing(0.44, 0.196, 0.102, C.jacket), spineRing(0.48, 0.166, 0.089, C.jacket),
      spineRing(0.51, 0.11, 0.077, C.jacket), spineRing(0.53, 0.07, 0.067, C.jacket),
      spineRing(0.555, 0.062, 0.062, C.jacketDark), spineRing(0.575, 0.056, 0.056, C.jacketDark),
    ], 24, { skin: true, capStart: 0.7, capEnd: 0.25 }));
    // backpack
    const pack = (s, rx, rz, color, depth) => spineRing(s, rx, rz, color, depth);
    fabric.push(loft([
      pack(0.155, 0.096, 0.042, C.packDark, 0.128), pack(0.19, 0.112, 0.062, C.packDark, 0.14),
      pack(0.215, 0.114, 0.066, C.pack, 0.143), pack(0.30, 0.115, 0.068, C.pack, 0.15),
      pack(0.39, 0.108, 0.058, C.pack, 0.138), pack(0.44, 0.085, 0.038, C.pack, 0.11),
    ], 20, { skin: true, power: 0.7, capStart: 0.6, capEnd: 0.6 }));
    fabric.push(loft([
      pack(0.19, 0.075, 0.02, C.packDark, 0.198), pack(0.21, 0.082, 0.024, C.packDark, 0.205),
      pack(0.30, 0.08, 0.024, C.packDark, 0.21),
    ], 16, { skin: true, power: 0.65 }));
    for (const s of [-1, 1]) { // shoulder straps
      const P = (x, sp, back) => V(s * x, 0, 0).add(HIP).addScaledVector(SPINE, sp).addScaledVector(BACK, back);
      const curve = new THREE.CatmullRomCurve3([P(0.08, 0.40, 0.14), P(0.09, 0.49, 0.078), P(0.098, 0.508, 0.0), P(0.096, 0.465, -0.088), P(0.1, 0.37, -0.122), P(0.122, 0.28, -0.108), P(0.156, 0.235, -0.035), P(0.142, 0.19, 0.06), P(0.09, 0.18, 0.12)]);
      fabric.push(loft(curve.getSpacedPoints(30).map((p) => ({ p, rx: 0.021, rz: 0.008, color: C.packDark, w: [0, 1, 0, 0] })), 8, { skin: true }));
    }
    // front zip
    const zip = [];
    for (let i = 0; i <= 10; i++) {
      const s = 0.14 + i * 0.039;
      const front = [0.103, 0.104, 0.097, 0.098, 0.103, 0.107, 0.11, 0.11, 0.103, 0.087, 0.068][i];
      zip.push({ p: HIP.clone().addScaledVector(SPINE, s).addScaledVector(BACK, -front), rx: 0.006, rz: 0.004, color: C.jacketDark, w: [0, 1, 0, 0] });
    }
    fabric.push(loft(zip, 6, { skin: true }));

    this.body.updateMatrixWorld(true);
    const skeleton = new THREE.Skeleton(bones);
    const skinned = (parts, material) => {
      const geo = mergeGeometries(parts, false);
      parts.forEach((g) => g.dispose());
      const m = new THREE.SkinnedMesh(geo, material);
      m.castShadow = m.receiveShadow = true;
      m.frustumCulled = false;
      this.body.add(m);
      m.updateMatrixWorld(true);
      m.bind(skeleton, m.matrixWorld);
    };
    skinned(fabric, this.mat.fabric);
    this.bones = bones;

    this._buildHead(skinParts);
  }

  _buildHead(parts) {
    this.head = new THREE.Group();
    this.head.position.copy(NECK);
    this.head.rotation.order = 'YXZ';
    this.body.add(this.head);
    // coordinates relative to the neck pivot; eyes at (0, 0.165, -0.14 + ...)
    const S = C.skin;
    parts.push(tint(loft([ring(0, -0.01, 0.004, 0.052, 0.052, 0), ring(0, 0.05, -0.018, 0.047, 0.049, 0), ring(0, 0.11, -0.04, 0.047, 0.05, 0)], 14), S));
    // skull + face, lofted chin to crown
    parts.push(tint(loft([
      ring(0, 0.077, -0.076, 0.033, 0.042, 0), ring(0, 0.096, -0.063, 0.055, 0.069, 0), ring(0, 0.122, -0.052, 0.067, 0.086, 0),
      ring(0, 0.155, -0.046, 0.075, 0.095, 0), ring(0, 0.19, -0.043, 0.078, 0.097, 0), ring(0, 0.225, -0.04, 0.072, 0.09, 0),
    ], 20, { capStart: 0.3, capEnd: 0.7 }), S));
    parts.push(rod(V(0, 0.172, -0.138), V(0, 0.134, -0.153), 0.008, S, 8, 0.013), ball(V(0, 0.135, -0.146), 0.014, S, 1.2, 0.85, 1));
    for (const s of [-1, 1]) {
      parts.push(ball(V(s * 0.077, 0.152, -0.035), 0.025, S, 0.35, 1.1, 0.75));          // ear
      parts.push(ball(V(s * 0.028, 0.164, -0.128), 0.0085, C.eye, 1.3, 0.8, 0.8, 8, 6)); // eye
      parts.push(box(V(s * 0.029, 0.181, -0.133), 0.033, 0.006, 0.009, C.hair));          // brow
      // chin strap
      parts.push(tube([V(s * 0.084, 0.19, -0.065), V(s * 0.074, 0.13, -0.055), V(s * 0.048, 0.09, -0.085), V(0, 0.07, -0.103)], 0.004, C.helmetDark, 14, 5));
      parts.push(tube([V(s * 0.084, 0.19, 0.012), V(s * 0.077, 0.13, -0.053)], 0.004, C.helmetDark, 4, 5));
    }
    parts.push(ball(V(0, 0.11, -0.1305), 0.006, C.lip, 2.4, 0.6, 0.8, 8, 6));
    // hair: a shell over the back half of the skull, up into the helmet
    const hair = [[0.118, -0.052, 0.062, 0.082], [0.14, -0.048, 0.072, 0.092], [0.155, -0.046, 0.076, 0.096],
      [0.19, -0.043, 0.0795, 0.099], [0.225, -0.04, 0.0735, 0.092], [0.25, -0.04, 0.045, 0.058]]
      .map(([y, z, rx, rz]) => ring(0, y, z, rx * 1.035, rz * 1.04, C.hair));
    const shell = loft(hair, 24, { capStart: 0, capEnd: 0.4 });
    // keep only triangles behind the face (the nape reaches further back than the temples)
    const sp = shell.attributes.position, si = shell.index.array, keep = [];
    for (let i = 0; i < si.length; i += 3) {
      let y = 0, z = 0;
      for (let k = 0; k < 3; k++) { y += sp.getY(si[i + k]) / 3; z += sp.getZ(si[i + k]) / 3; }
      if (z > (y > 0.17 ? -0.055 : -0.012)) keep.push(si[i], si[i + 1], si[i + 2]);
    }
    shell.setIndex(keep);
    parts.push(shell);
    // helmet
    const dome = new THREE.SphereGeometry(0.108, 28, 12, 0, PI * 2, 0, PI * 0.5).scale(0.98, 0.88, 1.22);
    tint(dome, C.helmet);
    // vents: dark strips lying on the shell
    for (const [x, z0, z1] of [[0, -0.085, 0.06], [-0.037, -0.095, -0.012], [-0.037, 0.012, 0.09], [0.037, -0.095, -0.012], [0.037, 0.012, 0.09]]) {
      const pts = [];
      for (let i = 0; i <= 6; i++) {
        const z = z0 + (z1 - z0) * i / 6;
        pts.push(V(x, 0.095 * Math.sqrt(1 - (x / 0.106) ** 2 - (z / 0.132) ** 2) - 0.0035, z));
      }
      parts.push(tube(pts, 0.0065, C.helmetDark, 12, 6).rotateX(0.1).translate(0, 0.199, -0.033));
    }
    parts.push(dome.rotateX(0.1).translate(0, 0.199, -0.033));
    const rim = new THREE.TorusGeometry(0.106, 0.009, 6, 36).rotateX(PI / 2).scale(0.98, 1, 1.22);
    parts.push(tint(rim.rotateX(0.1).translate(0, 0.199, -0.033), C.helmetDark));
    this._mesh(this.head, parts, this.mat.head);
  }

  setFirstPerson(on) {
    this.mat.head.colorWrite = !on;
    this.mat.head.depthWrite = !on;
  }

  /** frame paint and jacket; the jacket colour sits in the vertices, so those are looked up once */
  setColours(paint, jacket) {
    this.mat.paint.color.set(paint);
    if (!this._cloth) {
      const from = [C.jacket, C.jacketDark].map((c) => new THREE.Color(c).toArray());
      this._cloth = [];
      this.group.traverse((o) => {
        const a = o.geometry?.attributes.color;
        if (!a) return;
        const hits = from.map(() => []);
        for (let i = 0; i < a.count; i++) from.forEach((f, k) => { if (Math.abs(a.getX(i) - f[0]) + Math.abs(a.getY(i) - f[1]) + Math.abs(a.getZ(i) - f[2]) < 0.004) hits[k].push(i); });
        if (hits[0].length || hits[1].length) this._cloth.push({ a, hits });
      });
    }
    const main = new THREE.Color(jacket);
    const tones = [main, main.clone().multiplyScalar(0.42)];
    for (const { a, hits } of this._cloth) {
      hits.forEach((list, k) => { for (const i of list) a.setXYZ(i, tones[k].r, tones[k].g, tones[k].b); });
      a.needsUpdate = true;
    }
  }

  setLights(on) {
    this.mat.frontLamp.emissiveIntensity = on ? 2.5 : 0;
    this.mat.rearLamp.emissiveIntensity = on ? 2.2 : 0;
  }

  update(dt, { speed = 0, steer = 0, lean = 0, pedaling = false, headYaw = 0, headPitch = 0 } = {}) {
    dt = Math.min(Math.max(dt, 0), 0.1);

    this._wheelAngle = (this._wheelAngle - speed / WHEEL_R * dt) % (PI * 2);
    this.rearWheel.rotation.x = this.frontWheel.rotation.x = this._wheelAngle;

    // cranks
    const driving = pedaling && speed > 0.05;
    if (driving) {
      const rpm = clamp(36 + 7.6 * speed, 0, 96) * Math.min(1, speed / 1.2 + 0.25);
      const target = rpm * PI / 30;
      this._crankRate += (target - this._crankRate) * (1 - Math.exp(-6 * dt));
      this._crankAngle += this._crankRate * dt;
    } else if (dt > 0) {
      // roll forward to the next position with level pedals
      let rest = (PI / 2 - this._crankAngle) % PI;
      if (rest < 0) rest += PI;
      if (rest > PI - 0.06) rest = 0;
      const step = Math.min(rest * (1 - Math.exp(-5 * dt)), Math.max(this._crankRate, 2.5) * dt);
      this._crankAngle += step;
      this._crankRate = step / dt;
    }
    this._crankAngle %= PI * 2;
    const phi = this._crankAngle;
    this.crank.rotation.x = -phi;

    // body bob
    this._bobAmount += ((driving ? 1 : 0) - this._bobAmount) * (1 - Math.exp(-4 * dt));
    const bob = Math.cos(phi * 2) * 0.006 * this._bobAmount;
    const sway = Math.sin(phi) * 0.012 * this._bobAmount;

    this.body.rotation.z = lean;
    this.steer.quaternion.setFromAxisAngle(STEER_AXIS, steer);

    const torso = this.torsoBone;
    torso.position.set(HIP.x + sway * 0.4, HIP.y + bob, HIP.z);
    torso.quaternion.setFromAxisAngle(SPINE, clamp(steer, -0.8, 0.8) * 0.28 + sway);

    for (let i = 0; i < 2; i++) {
      const l = this.limbs[i], s = l.s;
      // pedal and foot
      const a = s > 0 ? phi : phi + PI;
      const pedal = this.pedals[i].position;
      pedal.set(s * PEDAL_X, BB.y + Math.cos(a) * CRANK, BB.z - Math.sin(a) * CRANK);
      l.footTarget.copy(pedal).add(ANKLE);
      l.hip.set(s * HIP_X + sway * 0.4, HIP.y + bob, HIP.z);
      solveIK(l.hip, l.footTarget, THIGH, SHIN, l.kneePole, l.knee, l.ankle);
      this._aim(l.thigh, l.hip, l.knee, l.thighDir);
      this._aim(l.thigh + 1, l.knee, l.ankle, l.shinDir);

      // arm: wrist follows the steering assembly
      l.handTarget.set(s * WRIST.x, WRIST.y, WRIST.z).sub(STEER_ORIGIN)
        .applyQuaternion(this.steer.quaternion).add(STEER_ORIGIN);
      l.shoulder.copy(l.shoulderBind).sub(HIP).applyQuaternion(torso.quaternion).add(torso.position);
      // shoulder protracts when the grip is out of reach
      const excess = l.shoulder.distanceTo(l.handTarget) - (UPPER_ARM + FOREARM - 0.008);
      if (excess > 0) l.shoulder.addScaledVector(this._tmp.copy(l.handTarget).sub(l.shoulder).normalize(), excess);
      solveIK(l.shoulder, l.handTarget, UPPER_ARM, FOREARM, l.elbowPole, l.elbow, l.wrist);
      this._aim(l.upper, l.shoulder, l.elbow, l.upperDir);
      this._aim(l.upper + 1, l.elbow, l.wrist, l.foreDir);
    }

    this.head.position.set(NECK.x + sway * 0.5, NECK.y + bob, NECK.z);
    this.head.rotation.set(clamp(headPitch * 0.5, -0.45, 0.45), clamp(headYaw * 0.6, -1.0, 1.0), 0);
    this.eye.position.set(EYE.x, EYE.y + bob * 0.6, EYE.z);
  }

  _aim(index, from, to, bindDir) {
    const bone = this.bones[index];
    bone.position.copy(from);
    bone.quaternion.setFromUnitVectors(bindDir, this._tmp.copy(to).sub(from).normalize());
  }
}
BikeModel.prototype._tmp = V();
