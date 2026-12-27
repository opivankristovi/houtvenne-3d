// Parked cars, street-name plates, lamp glow and birds
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { json } from './data.js';
import { U, patch } from './world.js';
import { carModels } from './cars.js';

const PAINT = [0x8d9194, 0x1a1c1f, 0x4a4e53, 0xb9b9b4, 0x1f2f4d, 0x6d1414, 0x7d7460, 0x24402f, 0x3f6f96];
export class Life {
  constructor(scene, village, csm, q) { Object.assign(this, { scene, v: village, csm, q }); this.g = new THREE.Group(); scene.add(this.g); }
  async load(world) {
    this.cars = []; this.M = []; this.models = carModels(); this.col = PAINT.map(p => new THREE.Color(p)); this.glow = new THREE.MeshBasicMaterial({ color: 0 });
    this.mat = patch(new THREE.MeshStandardMaterial({ roughness: .3, metalness: 0, envMapIntensity: .22 }), this.csm, 'car', s => {
      s.vertexShader = 'attribute float aPart;varying float vP;varying vec3 vO;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvP=aPart;vO=position;');
      s.fragmentShader = 'varying float vP;varying vec3 vO;\n' + s.fragmentShader.replace('#include <map_fragment>', `int pt=int(vP+.5);float cr=.24,cm=.0;vec3 pc=diffuseColor.rgb;if(pt==0){pc*=1.-.35*smoothstep(.55,.15,vO.y);cm=.25;}else if(pt==1){pc=vec3(.012,.016,.018);cr=.05;}else if(pt==2){pc=vec3(.016);cr=.85;}else if(pt==3){pc=vec3(.42);cr=.35;cm=.8;}else if(pt==4){pc=vec3(.72,.74,.76);cr=.12;}else if(pt==5){pc=vec3(.36,.012,.012);cr=.18;}else{pc=vec3(.78,.77,.72);cr=.5;}diffuseColor.rgb=pc;`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=cr;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=cm;'); });
    this._birds(); this.lampPos = world.lampPos; this.add(this.v.home, await this.fetch(this.v.home));
  }
  fetch(a) { return json(a.dir + 'life.json'); }
  /** the parked cars, street names and lamps of a village */
  add(a, { cars, signs }) {
    const n = cars.length, c = new THREE.Color(), up = new THREE.Vector3(), X = new THREE.Vector3(), Z = new THREE.Vector3();
    this.M.push(...cars.map(([x, z, yaw, m, k]) => { const md = this.models[m], hl = md.length * .3, hw = md.width * .4, fx = -Math.sin(yaw), fz = -Math.cos(yaw), H = (p, q) => a.height(x + p, z + q), f = H(fx * hl, fz * hl), b = H(-fx * hl, -fz * hl), rx = -fz, rz = fx, rr = H(rx * hw, rz * hw), ll = H(-rx * hw, -rz * hw); Z.set(-fx * 2 * hl, b - f, -fz * 2 * hl).normalize(); X.set(rx * 2 * hw, rr - ll, rz * 2 * hw).normalize(); up.crossVectors(Z, X).normalize(); X.crossVectors(up, Z); return new THREE.Matrix4().makeBasis(X, up, Z).setPosition(x, (f + b) / 2, z); })); this.cars.push(...cars);
    const cnt = [0, 0, 0, 0]; this.cars.forEach(q => cnt[q[3]]++); for (const o of (this.im || []).flat()) { this.g.remove(o); o.dispose(); } this.lx = undefined; this.im = this.models.map((m, i) => [m.high, m.low].map((g, l) => { const o = new THREE.InstancedMesh(g, this.mat, Math.max(1, l ? cnt[i] : Math.min(cnt[i], 60))); o.setColorAt(0, c); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; o.count = 0; this.g.add(o); return o; }));
    // collision outlines
    const nc = new Float32Array(n * 16); let o = 0; cars.forEach(([x, z, yaw, m]) => { const { length: L, width: W } = this.models[m], fx = -Math.sin(yaw) * L / 2, fz = -Math.cos(yaw) * L / 2, rx = Math.cos(yaw) * W / 2, rz = -Math.sin(yaw) * W / 2, P = [[fx + rx, fz + rz], [fx - rx, fz - rz], [-fx - rx, -fz - rz], [-fx + rx, -fz + rz]]; for (let i = 0; i < 4; i++) { const a = P[i], b = P[(i + 1) % 4]; nc.set([x + a[0], z + a[1], x + b[0], z + b[1]], o); o += 4; } }); this.v.addWalls(nc);
    this._signs(a, signs); this._lamps(a.meta.poles.length);
  }
  _signs(A, S) {
    const names = [...new Set(S.map(s => s[3]))], R = Math.ceil(names.length / 2), cv = document.createElement('canvas'); cv.width = 1024; cv.height = R * 128; const g = cv.getContext('2d');
    names.forEach((n, i) => { const x = (i % 2) * 512, y = (i >> 1) * 128; g.fillStyle = '#17407e'; g.fillRect(x, y, 512, 128); g.strokeStyle = '#f2f2ee'; g.lineWidth = 5; g.strokeRect(x + 9, y + 9, 494, 110); g.fillStyle = '#f5f5f1'; g.textAlign = 'center'; g.textBaseline = 'middle'; let f = 62; do g.font = `600 ${f--}px "Arial Narrow",Arial,sans-serif`; while (g.measureText(n).width > 462); g.fillText(n, x + 256, y + 68); });
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const P = [], Q = [];
    for (const [x, z, yaw, n] of S) { const y = A.height(x, z), i = names.indexOf(n), post = new THREE.CylinderGeometry(.032, .032, 2.75, 8).translate(0, 1.375, 0); post.translate(x, y, z); P.push(post.toNonIndexed()); for (const f of [0, 1]) { const p = new THREE.PlaneGeometry(.88, .22), u = p.attributes.uv; for (let k = 0; k < 4; k++) u.setXY(k, ((i % 2) + u.getX(k)) / 2, 1 - ((i >> 1) + 1 - u.getY(k)) / R); p.translate(0, 0, .042).rotateY(yaw + Math.PI / 2 + f * Math.PI).translate(x, y + 2.52, z); Q.push(p.toNonIndexed()); } }
    if (!P.length) return; const a = new THREE.MeshStandardMaterial({ color: 0x8b9094, roughness: .5, metalness: .3 }), b = new THREE.MeshStandardMaterial({ map: t, roughness: .4 }); this.csm.setupMaterial(a); this.csm.setupMaterial(b);
    for (const [L, m] of [[P, a], [Q, b]]) { const o = new THREE.Mesh(mergeGeometries(L), m); o.castShadow = o.receiveShadow = true; this.g.add(o); }
  }
  /** the lamps added last */
  _lamps(n) { const L = this.lampPos.slice(-n); if (!n) return; const g = new THREE.BoxGeometry(.17, .03, .36); const m = new THREE.InstancedMesh(g, this.glow, L.length), M = new THREE.Matrix4(); L.forEach((p, i) => m.setMatrixAt(i, M.makeTranslation(p.x, p.y + .015, p.z))); m.computeBoundingSphere(); this.g.add(m); }
  _birds() {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, -.22, 0, 0, .2, .5, 0, .02, 0, 0, -.22, -.5, 0, .02, 0, 0, .2, 0, .03, -.3, .05, 0, .28, -.05, 0, .28], 3)); g.computeVertexNormals(); const n = 26, ph = new Float32Array(n * 4); for (let i = 0; i < n; i++) ph.set([Math.random() * 6.28, 25 + Math.random() * 60, 16 + Math.random() * 22, .5 + Math.random()], i * 4); g.setAttribute('aB', new THREE.InstancedBufferAttribute(ph, 4)); g.instanceCount = n;
    const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { uTime: U.uTime, uC: { value: new THREE.Vector3() }, uNight: U.uNight }, vertexShader: 'attribute vec4 aB;uniform float uTime;uniform vec3 uC;void main(){float t=uTime*.16*aB.w+aB.x,fl=sin(uTime*9.*aB.w+aB.x*5.)*smoothstep(-.3,.5,sin(uTime*.5+aB.x*3.));vec3 p=position;p.y+=abs(p.x)*fl*.8;float a=-t;mat2 r=mat2(cos(a),-sin(a),sin(a),cos(a));p.xz=r*p.xz;vec3 c=uC+vec3(cos(t)*aB.y,aB.z+sin(t*2.3)*3.,sin(t)*aB.y);gl_Position=projectionMatrix*viewMatrix*vec4(c+p,1.);}', fragmentShader: 'uniform float uNight;void main(){if(uNight>.6)discard;gl_FragColor=vec4(.03,.03,.034,1.);}' });
    const ig = new THREE.InstancedBufferGeometry().copy(g); ig.instanceCount = n; this.birds = new THREE.Mesh(ig, m); this.birds.frustumCulled = false; this.g.add(this.birds);
  }
  setEnv(t) { this.mat.envMap = t; this.glow.color.setRGB(9, 5.4, 2.4).multiplyScalar(U.uNight.value); if (U.uNight.value < .05) this.glow.color.setRGB(.5, .5, .48); }
  update(p, force) {
    const b = this.birds.material.uniforms.uC.value; if (b.distanceTo(p) > 220) b.set(p.x + 30, p.y, p.z + 20); if (!force && this.lx !== undefined && Math.hypot(p.x - this.lx, p.z - this.lz) < 6) return; this.lx = p.x; this.lz = p.z; const k = this.models.map(() => [0, 0]);
    this.cars.forEach((c, i) => { const d = Math.hypot(c[0] - p.x, c[1] - p.z); if (d > 520) return; const m = c[3], near = d < this.q.car && k[m][0] < this.im[m][0].instanceMatrix.count, o = this.im[m][near ? 0 : 1], j = k[m][near ? 0 : 1]++; o.setMatrixAt(j, this.M[i]); o.setColorAt(j, this.col[c[4]]); });
    this.im.forEach((a, m) => a.forEach((o, l) => { o.count = k[m][l]; o.instanceMatrix.needsUpdate = true; o.instanceColor.needsUpdate = true; }));
  }
}
