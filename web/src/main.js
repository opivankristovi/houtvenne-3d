import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { CSM } from 'three/addons/csm/CSM.js';
import { Village, BASE, MEM } from './data.js';
import { World, U } from './world.js';
import { Vegetation } from './veg.js';
import { BikeModel } from './bike.js';
import { Input, Rider, CameraRig, MODES } from './ride.js';
import { Hud } from './hud.js';
import { RideAudio } from './audio.js';
import { Post } from './post.js';
import { Life } from './life.js';
import { TouchControls, COARSE } from './touch.js';
import { Goals } from './goals.js';
import { Logbook } from './logbook.js';

const Q = {
  low: { cell: 1000, px: .8, cas: 2, sm: 1024, far: 110, grass: 12000, grassR: 16, tree0: 28, tree1: 90, shrub: 90, detailDist: 90, tileDist: 260, env: .12, msaa: 0, ao: 0, car: 18 },
  medium: { cell: 1500, px: 1, cas: 3, sm: 1536, far: 170, grass: 34000, grassR: 20, tree0: 40, tree1: 130, shrub: 140, detailDist: 140, tileDist: 380, env: .12, msaa: 2, ao: 8, car: 30 },
  high: { cell: 2000, px: 1.2, cas: 3, sm: 2048, far: 230, grass: 58000, grassR: 22, tree0: 52, tree1: 170, shrub: 190, detailDist: 190, tileDist: 520, env: .12, msaa: 4, ao: 12, car: 45 },
  ultra: { cell: 2600, px: 1.7, cas: 4, sm: 2048, far: 320, grass: 110000, grassR: 30, tree0: 70, tree1: 230, shrub: 240, detailDist: 250, tileDist: 600, env: .12, msaa: 4, ao: 20, car: 70 },
};
const canvas = document.getElementById('gl'); let bike, rider, rig, world, veg, input, started = false, time = 16.5;
const audio = new RideAudio();
const hud = new Hud(document.getElementById('hud'), { onStart() { started = true; input.enabled = true; audio.start().then(() => audio.setVolume(hud.settings.volume)); rig.mode = 0; rig.snap(rider); canvas.focus(); book.hello(); }, onAction: action });
const params = new URLSearchParams(location.search), quality = params.get('q') || hud.settings.quality || 'high', q = Q[quality] || Q.high; q.lite = COARSE && quality !== 'ultra' && quality !== 'high' || quality === 'low'; MEM.lite = q.lite; if (COARSE) q.grass *= .6; time = +(params.get('t') || hud.settings.time || 16.5);
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' }); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.info.autoReset = false;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(60, 1, .15, 12000); const post = new Post(renderer, q); let life;
const csm = new CSM({ camera, parent: scene, cascades: q.cas, maxFar: q.far, mode: 'custom', customSplitsCallback: (n, near, far, out) => { for (let i = 1; i < n; i++) out.push(Math.pow(i / n, 2.1) * .92 + .03 * i / n); out.push(1); }, shadowMapSize: q.sm, lightDirection: new THREE.Vector3(-1, -1, -1).normalize(), lightNear: 1, lightFar: 900, lightMargin: 160, shadowBias: -.00012 }); csm.fade = true;
csm.lights.forEach(l => { l.shadow.normalBias = .035; });
const hemi = new THREE.HemisphereLight(0xbcd4ee, 0x5a5a3c, .5); scene.add(hemi);
const sky = new Sky(); sky.scale.setScalar(9000); scene.add(sky); const pm = new THREE.PMREMGenerator(renderer), envScene = new THREE.Scene(), envSky = new Sky(); envSky.scale.setScalar(9000); envScene.add(envSky); let envRT, envT = -99, clouds = .4;
function sunDir(h) { const d = .39, L = 51.04 * Math.PI / 180, H = (h - 13.7) * Math.PI / 12, el = Math.asin(Math.sin(L) * Math.sin(d) + Math.cos(L) * Math.cos(d) * Math.cos(H)), az = Math.atan2(-Math.sin(H) * Math.cos(d), Math.cos(L) * Math.sin(d) - Math.sin(L) * Math.cos(d) * Math.cos(H)); return [new THREE.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)), el]; }
function lighting(force) {
  if (!force && Math.abs(time - envT) < .04) return; envT = time; const [dir, el] = sunDir(time), day = THREE.MathUtils.smoothstep(el, -.10, .12), warm = THREE.MathUtils.smoothstep(el, 0, .45), night = 1 - THREE.MathUtils.smoothstep(el, -.12, .04);
  U.uSun.value.copy(dir); U.uNight.value = night; const c = U.uSunCol.value.setRGB(1, .52 + .42 * warm, .26 + .60 * warm).multiplyScalar((.15 + 3.6 * THREE.MathUtils.smoothstep(el, -.02, .25)) * day * (1 - clouds * .35)); const moon = night > .8;
  const ld = moon ? new THREE.Vector3(.4, .75, .3).normalize() : dir.clone().setY(Math.max(dir.y, .035)).normalize(); csm.lightDirection.copy(ld).negate(); for (const l of csm.lights) { if (moon) { l.color.setRGB(.45, .6, 1); l.intensity = .42; } else { l.color.copy(c); l.intensity = 1; } }
  for (const s of [sky, envSky]) { const u = s.material.uniforms; u.mieCoefficient.value = .004; u.mieDirectionalG.value = .78; u.rayleigh.value = 1.1 + 1.4 * (1 - warm); u.sunPosition.value.copy(dir); u.cloudCoverage.value = clouds; u.cloudDensity.value = .55; u.cloudScale.value = .00022; }
  envSky.material.uniforms.showSunDisc.value = 0; envRT?.dispose(); envRT = pm.fromScene(envScene, .02, 1, 20000); scene.environment = envRT.texture; scene.environmentIntensity = q.env * day * (1 + 2.6 * (1 - warm)) + .02; hemi.intensity = .22 * day * (1 + 1.5 * (1 - warm)) + .10 + .20 * night; hemi.color.setRGB(.55 + .2 * warm, .68, .95);
  const F = post.fog, k = day * .9 + .012; F.uFogCol.value.setRGB(.66, .77, .90).lerp(new THREE.Color(.72, .56, .50), (1 - warm) * .6).multiplyScalar(k); F.uFogSun.value.copy(c).multiplyScalar(.22); U.uSkyH.value.setRGB(.66, .76, .86).lerp(new THREE.Color(1, .62, .38), (1 - warm) * .6).multiplyScalar(k); U.uSkyZ.value.setRGB(.16, .32, .62).multiplyScalar(k); life?.setEnv(envRT.texture); renderer.toneMappingExposure = .70 + .5 * night; bike?.setLights(night > .3);
}
let scale = 1, slow = 0; // render resolution drops automatically when the frame rate stays low
function adapt(raw) { if (document.hidden || manual || raw > .4) { slow = 0; return; } slow = raw > (COARSE ? 1 / 27 : 1 / 40) ? slow + raw : Math.max(0, slow - raw * 2); if (slow > 2.5 && scale > .62) { scale *= .87; slow = -2; resize(); } }
function resize() { const w = innerWidth, h = innerHeight; renderer.setPixelRatio((COARSE ? Math.min(devicePixelRatio, 1.1 + q.px * .5) : q.px > 1 ? Math.min(Math.max(devicePixelRatio, 1), q.px) : q.px) * scale); renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); csm.updateFrustums(); post.setSize(canvas.width, canvas.height); }
addEventListener('resize', resize);
// ---- villages arrive while riding: everything is fetched first, then it joins the world in a few steps with
// some frames in between (all at once made the picture stand still for a second), one village after the other
const breathe = () => new Promise(s => setTimeout(s, 250)); let joining = Promise.resolve();
async function joinArea(a, w, g, l) { for (const t of [w.galb, g]) { renderer.initTexture(t); await breathe(); } village.join(a); if (a.heightTex) renderer.initTexture(a.heightTex); await breathe(); world.add(a, w); const part = world.parts.at(-1); await breathe(); veg.add(part, g); await breathe(); life.add(a, l); life.setEnv(envRT.texture); await breathe(); }
let going = 0;
function fetchArea(a) { return a.task ||= a.ready ? null : Promise.all([a.load(), world.fetch(a), veg.fetch(a), life.fetch(a)]).then(([, w, g, l]) => { const t = joining.then(() => joinArea(a, w, g, l)); joining = t.catch(() => {}); return t; }).catch(e => { console.warn(a.name, e); a.late = performance.now() + 5000; a.task = null; }); }
function approach() { for (const a of village.areas) if (!a.ready && !a.task && !(a.late > performance.now()) && a.dist(rider.p.x, rider.p.z) < (q.lite ? 450 : 650)) fetchArea(a); }
/** put the rider somewhere once the houses around that place are there; go(): the actual move */
async function travel(x, z, go) {
  const n = ++going, a = village.at(x, z), t = setTimeout(() => hud.toast(a?.ready === false ? `Loading ${a.name}` : 'On the way', 4000), 200); if (a) for (let k = 0; k < 3 && !a.ready; k++) await fetchArea(a);
  if (a && !a.ready) { clearTimeout(t); hud.toast(`${a.name} could not be loaded. Check the connection and try again.`, 5000); return; } await Promise.race([world.surround(x, z), new Promise(s => setTimeout(s, 8000))]); clearTimeout(t); if (n === going) go();
}
function toRoad() { goals?.moved(); const r = village.nearestRoad(rider.p.x, rider.p.z); rider.place(r.x, r.z, r.yaw); rig.snap(rider); }
function action(n, v) {
  if (n === 'setting') { if (v.key === 'time') { time = +v.value; lighting(true); } if (v.key === 'clouds') { clouds = +v.value; lighting(true); } if (v.key === 'volume') audio.setVolume(+v.value); if (v.key === 'sensitivity') input.sens = +v.value; if (v.key === 'invertY') input.inv = v.value; if (v.key === 'quality') { hud.toast('Reloading at ' + v.value + ' quality'); setTimeout(() => { const u = new URL(location); u.searchParams.delete('q'); location.href = u; }, 700); } }
  if (n === 'teleport') { const r = village.nearestRoad(v.x, v.z); travel(r.x, r.z, () => { rider.place(r.x, r.z, Math.atan2(-(v.x - r.x), -(v.z - r.z)) + 1.2); rig.snap(rider); goals.jumped(); hud.toast(v.name || 'Here we are'); }); }
  if (n === 'reset') toRoad(); if (n === 'logbook') book.toggle(true); if (n === 'photo') { photo = true; goals.photo(rider.p); hud.photoMode(true); if (touch.on) hud.toast('Drag to look, pinch to zoom, tap to go back', 3000); } if (n === 'resume') canvas.focus();
}
let photo = false, lights = false, goals, book; const touch = new TouchControls(hud, c => { if (input?.enabled) key(c); });
canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); hud.toast('The graphics were interrupted. Reload the page if the game does not come back.', 60000); }); canvas.addEventListener('webglcontextrestored', () => location.reload()); // uploaded data is no longer in main memory
// phones suspend sound after a call or a locked screen; the next touch brings it back
addEventListener('pointerup', () => { if (started && audio.ctx && audio.ctx.state !== 'running') audio.ctx.resume().catch(() => {}); }, true);
function key(c) {
  if (c === 'Tap') { if (photo) { photo = false; hud.photoMode(false); } return; }
  if (c === 'Escape') { if (photo) { photo = false; hud.photoMode(false); } else if (book?.open) { book.toggle(false); canvas.focus(); } else hud.mapOpen ? hud.toggleMap() : hud.togglePause(); } if (c === 'KeyM' && !photo) hud.toggleMap(); if (c === 'KeyJ' && started && !photo) book.toggle(); if (hud.halted) { input.k.clear(); return; }
  if (c === 'KeyC') { rig.mode = (rig.mode + 1) % 4; bike.setFirstPerson(rig.mode === 2); input.yaw = input.pitch = 0; rig.snap(rider); hud.toast(MODES[rig.mode], 1200); } if (c === 'Space') { audio.bell(); goals.bell(rider.p, time); } if (c === 'KeyT') { time = (time + 1) % 24; lighting(true); } if (c === 'KeyH') { photo = !photo; if (photo) goals.photo(rider.p); hud.photoMode(photo); } if (c === 'KeyR') toRoad(); if (c === 'KeyL') { lights = !lights; bike.setLights(lights); }
}
const village = new Village(); let last = 0, acc = 0, fps = 60, street = null, sT = 0, manual = false;
async function boot() {
  resize(); hud.setProgress(.02, 'Village data'); await village.load((f, l) => hud.setProgress(f, l)); const [sx, sz] = village.meta.spawn, rd = village.nearestRoad(sx, sz);
  world = new World(scene, village, csm, q); await world.load((f, l) => hud.setProgress(f, l), rd); hud.setProgress(.84, 'Trees and hedges'); veg = new Vegetation(scene, village, csm, renderer, q); await veg.load(world); life = new Life(scene, village, csm, q); await life.load(world);
  bike = new BikeModel(); bike.group.traverse(o => { if (o.material) for (const m of [].concat(o.material)) if (!m.userData.csm && (m.isMeshStandardMaterial)) { m.userData.csm = 1; csm.setupMaterial(m); } }); scene.add(bike.group); rider = new Rider(village, bike); let yaw = rd.yaw; if (Math.hypot(rd.x - Math.sin(yaw) * 20 - 5, rd.z - Math.cos(yaw) * 20) > Math.hypot(rd.x + Math.sin(yaw) * 20 - 5, rd.z + Math.cos(yaw) * 20)) yaw += Math.PI; rider.place(rd.x, rd.z, yaw);
  input = new Input(canvas, key); input.touch = touch.state; input.sens = hud.settings.sensitivity || 1; input.inv = !!hud.settings.invertY; goals = new Goals(scene, village, csm, bike, (e, d) => book.event(e, d)); book = hud.book = new Logbook(hud, goals, { audio, touch, rider, key: c => key(c), start(id) { const [x, z] = goals.route(id).line; canvas.focus(); travel(x, z, () => { goals.start(id, rider); rig.mode === 2 || (input.yaw = input.pitch = 0); rig.snap(rider); }); } }); clouds = hud.settings.clouds ?? .4; rig = new CameraRig(camera, village); rig.snap(rider);
  hud.setWorld({ bounds: village.all, maps: village.areas.map(a => ({ url: `${BASE}${a.dir}minimap.webp`, bounds: a.bounds })), places: book.pins() }); hud.overlay = (g, s) => goals.overlay(g, s); lighting(true); rig.update(.016, rider, input); world.update(rider.p.x, rider.p.z, true); veg.update(camera, rider.p, true); hud.setProgress(.94, 'Preparing shaders'); life.update(rider.p, true); renderer.setRenderTarget(post.scene); await renderer.compileAsync(scene, camera); renderer.setRenderTarget(null); hud.setProgress(1, 'Ready'); hud.ready(); last = performance.now(); renderer.setAnimationLoop(frame);
}
function sim(dt) {
  const i = input.read(dt), halt = hud.halted; if (!halt && goals.holding) goals.hold(dt); else if (!halt) { acc = Math.min(acc + dt, .1); while (acc >= 1 / 120) { rider.step(1 / 120, i); acc -= 1 / 120; } if (started) goals.update(dt, rider, time, street); if (rider.wet) { goals.splash(); goals.moved(); hud.toast('Splash! Back on dry land'); const s = rider.safe; rider.place(s[0], s[1], s[2] + Math.PI); rig.snap(rider); } if (rider.edge && !sim.e) { hud.toast(rider.edge === 2 ? 'The next village is still loading' : 'End of the mapped area'); sim.e = 1; } else if (!rider.edge) sim.e = 0; }
  U.uTime.value += dt; if (!manual) rig.update(dt, rider, input); if (!started && !manual) input.yaw += dt * .05;
}
function draw(now, dt) {
  world.update(camera.position.x, camera.position.z); veg.update(camera, rider.p); sky.position.copy(camera.position); sky.material.uniforms.time.value = U.uTime.value; csm.update(); life.update(camera.position); if (U.uNight.value > .02) { post.setLamps(life.lampPos, camera.position); const y = rider.yaw, on = lights || U.uNight.value > .3; post.head.value.set(rider.p.x - Math.sin(y) * .7, rider.p.y + .95, rider.p.z - Math.cos(y) * .7, on ? 34 : 0); post.headDir.value.set(-Math.sin(y), -.13, -Math.cos(y)).normalize(); } renderer.info.reset(); post.render(scene, camera);
  if ((sT -= dt) < 0) { sT = .3; const s = village.street(rider.p.x, rider.p.z); street = s?.s.n || null; approach(); }
  goals.draw(dt, camera.position); book.update();
  hud.update(dt, { x: rider.p.x, z: rider.p.z, yaw: rider.yaw, speedKmh: Math.abs(rider.speed) * 3.6, distanceM: rider.dist, altitudeM: rider.p.y, street, surface: rider.surface, timeOfDay: time, fps, quality });
  if (started) { const [dx, dz] = village.areas.map(a => [a.church[0] - rider.p.x, a.church[1] - rider.p.z]).sort((a, b) => Math.hypot(...a) - Math.hypot(...b))[0], d = Math.hypot(dx, dz), a = Math.atan2(-dx, -dz) - rider.yaw; audio.update(dt, { speed: Math.abs(rider.speed), pedaling: rider.pedaling, surface: { road: 'asphalt', cycle: 'asphalt', paving: 'paving', gravel: 'gravel', grass: 'grass', ground: 'dirt' }[rider.surface], forest: village.forest(rider.p.x, rider.p.z), water: 0, night: U.uNight.value, churchDist: d, churchPan: -Math.sin(a), braking: rider.braking }); }
}
function frame(now) { const raw = (now - last) / 1000; last = now; const dt = Math.min(raw, .1); if (raw > 0) fps += (1 / raw - fps) * .05; if (frozen) return; if (started) adapt(raw); sim(dt); draw(now, dt); }
let frozen = false;
// developer hooks used for automated checks and screenshots
window.__H = { THREE, renderer, scene, camera, village, U, csm, get rider() { return rider; }, get rig() { return rig; }, get world() { return world; }, get veg() { return veg; }, get life() { return life; }, post, get input() { return input; }, get goals() { return goals; }, get book() { return book; }, fetchArea, travel, hud, touch, key,
  view(x, y, z, tx, ty, tz, fov = 60) { manual = true; camera.position.set(x, y, z); camera.up.set(0, 1, 0); camera.fov = fov; camera.near = .15; camera.lookAt(tx, ty, tz); camera.updateProjectionMatrix(); world.update(x, z, true); veg.update(camera, rider.p, true); life.update(camera.position, true); }, free() { manual = false; }, time(t) { time = t; lighting(true); }, clouds(c) { clouds = c; lighting(true); },
  freeze(b) { frozen = b; }, advance(sec, keys = [], each) { input.enabled = true; for (const k of keys) input.k.add(k); for (let t = 0; t < sec; t += 1 / 60) { each?.(); sim(1 / 60); } for (const k of keys) input.k.delete(k); draw(0, 1 / 60); return { x: rider.p.x, z: rider.p.z, yaw: rider.yaw, kmh: rider.speed * 3.6, surf: rider.surface }; }, stats() { return { ...renderer.info.render, geo: renderer.info.memory.geometries, tex: renderer.info.memory.textures, scale, w: canvas.width, fps: Math.round(fps) }; } };
boot().catch(e => { console.error(e); hud.setProgress(0, 'Could not load: ' + e.message); });
