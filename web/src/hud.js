import './hud.css';
import { COARSE } from './touch.js';

const STORE_KEY = 'houtvenne.settings';
const DEFAULTS = { quality: COARSE ? 'low' : 'high', time: 14, clouds: 0.35, volume: 0.7, invertY: false, sensitivity: 1, showFps: false };
const QUALITIES = ['low', 'medium', 'high', 'ultra'];
const RANGES = { time: [0, 24], clouds: [0, 1], volume: [0, 1], sensitivity: [0.2, 3] };
const ATTRIBUTION = 'Data: © OpenStreetMap contributors (ODbL) · Digitaal Vlaanderen — GRB, DHMV II, orthophotos (Modellicentie Gratis Hergebruik)';
const CONTROLS = [
  [['W', '↑'], 'Pedal'],
  [['S', '↓'], 'Brake (reverse when stopped)'],
  [['A', 'D', '←', '→'], 'Steer'],
  [['Shift'], 'Sprint'],
  [['Space'], 'Bell'],
  [['C'], 'Camera'],
  [['Mouse drag'], 'Look around'],
  [['M'], 'Map'],
  [['J'], 'Logbook: goals and rides'],
  [['T'], 'Time of day +1 h'],
  [['L'], 'Lights'],
  [['H'], 'Hide HUD'],
  [['R'], 'Reset to road'],
  [['Esc'], 'Pause and settings'],
];
const TOUCH_CONTROLS = [
  ['Left thumb', 'Slide left or right to steer'],
  ['Pedal', 'Hold to ride'],
  ['Sprint', 'Slide up from Pedal'],
  ['Bell', 'Tap to ring; calls lost pigeons'],
  ['Brake', 'Hold; reverses when stopped'],
  ['Drag the view', 'Look around'],
  ['Pinch', 'Zoom'],
  ['Tap the minimap', 'Open the map'],
  ['Tap the book', 'Goals and timed rides'],
];
const MINI_SIZE = 190;
const MINI_RANGE = 140; // metres from centre to rim
const DRAW_INTERVAL = 1 / 30;
const SPEED_MAX = 45; // km/h at a full arc
const AMBER = '#f2b544';
const INK = '#f3efe4';
const DEEP = '#0d1a14';

function loadSettings() {
  const s = { ...DEFAULTS };
  try {
    const saved = JSON.parse(localStorage.getItem(STORE_KEY)) || {};
    if (QUALITIES.includes(saved.quality)) s.quality = saved.quality;
    for (const key in RANGES) {
      const v = saved[key];
      if (Number.isFinite(v)) s[key] = Math.min(RANGES[key][1], Math.max(RANGES[key][0], v));
    }
    for (const key of ['invertY', 'showFps']) if (typeof saved[key] === 'boolean') s[key] = saved[key];
  } catch { /* storage unavailable */ }
  return s;
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function button(className, text, onClick) {
  const b = el('button', className, text);
  b.type = 'button';
  b.addEventListener('click', onClick);
  return b;
}

function clockText(minutes) {
  const m = ((minutes % 1440) + 1440) % 1440;
  return `${String(Math.floor(m / 60)).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`;
}

// Bike marker pointing up, centred on the origin.
function drawArrow(ctx, size) {
  ctx.beginPath();
  ctx.moveTo(0, -size);
  ctx.lineTo(size * 0.72, size * 0.78);
  ctx.lineTo(0, size * 0.38);
  ctx.lineTo(-size * 0.72, size * 0.78);
  ctx.closePath();
  ctx.fillStyle = AMBER;
  ctx.strokeStyle = DEEP;
  ctx.lineWidth = 2;
  ctx.lineJoin = 'round';
  ctx.fill();
  ctx.stroke();
}

export class Hud {
  constructor(root, opts = {}) {
    this.root = root;
    this.opts = opts;
    this.settings = loadSettings();

    this._started = false;
    this._ready = false;
    this._paused = false;
    this._mapOpen = false;
    this._photo = false;

    this._bounds = null;
    this._places = [];
    this._maps = [];

    this._pose = { x: 0, z: 0, yaw: 0, time: this.settings.time };
    this._shown = { speed: -1, dist: -1, alt: null, minute: -1, fps: -1, quality: '', surface: '' };
    this._drawn = { x: NaN, z: NaN, yaw: NaN };
    this._drawClock = 0;
    this._dirty = true;
    this._street = null;
    this._streetAge = 0;
    this._streetGone = 0;
    this._toastLeft = 0;
    this._view = { cx: 0, cz: 0, s: 1, min: 0.1, max: 8 };

    this.el = el('div', 'hv');
    this._buildHud();
    this._buildMap();
    this._buildPause();
    this._buildStart();
    this._toast = el('div', 'hv-toast');
    this._toast.setAttribute('role', 'status');
    this.el.append(this._toast);
    root.append(this.el);

    this._onResize = () => { if (this._mapOpen) this._layoutMap(); this._sizeMini(); };
    window.addEventListener('resize', this._onResize);
  }

  get paused() { return this._paused; }
  get mapOpen() { return this._mapOpen; }
  /** nothing moves while a full screen panel is open; `book` is the logbook, once loaded */
  get halted() { return this._paused || this._mapOpen || !!this.book?.open; }

  // ---------------------------------------------------------------- start screen

  _buildStart() {
    const screen = el('section', 'hv-overlay hv-start is-open');
    const card = el('div', 'hv-start-card');
    card.append(el('h1', 'hv-title', 'Houtvenne'));
    card.append(el('p', 'hv-subtitle', 'Fiets door het dorp — a 1:1 ride through the real village'));

    const load = el('div', 'hv-load');
    const bar = el('div', 'hv-bar');
    bar.setAttribute('role', 'progressbar');
    bar.setAttribute('aria-valuemin', '0');
    bar.setAttribute('aria-valuemax', '100');
    const fill = el('div', 'hv-bar-fill');
    bar.append(fill);
    const label = el('div', 'hv-load-label', 'Loading…');
    load.append(bar, label);

    const go = button('hv-btn hv-btn-primary hv-go', 'Start riding', () => {
      this.opts.onStart?.();
      this.start();
    });
    go.disabled = true;

    const table = el('ul', 'hv-controls');
    for (const [keys, what] of CONTROLS) {
      const li = el('li');
      const k = el('span', 'hv-keys');
      for (const key of keys) k.append(el('kbd', '', key));
      li.append(k, el('span', '', what));
      table.append(li);
    }

    const touchTable = el('ul', 'hv-controls hv-controls-touch hv-if-touch');
    for (const [how, what] of TOUCH_CONTROLS) {
      const li = el('li');
      li.append(el('strong', '', how), el('span', '', what));
      touchTable.append(li);
    }
    table.classList.add('hv-if-keys');

    card.append(load, go, table, touchTable, el('p', 'hv-note', 'Gamepad supported'), el('p', 'hv-attrib', ATTRIBUTION));
    screen.append(card);
    this.el.append(screen);
    Object.assign(this, { _start: screen, _bar: bar, _barFill: fill, _loadLabel: label, _go: go });
  }

  setProgress(fraction, label) {
    const f = Math.min(1, Math.max(0, fraction || 0));
    this._barFill.style.transform = `scaleX(${f})`;
    this._bar.setAttribute('aria-valuenow', String(Math.round(f * 100)));
    if (label !== undefined) this._loadLabel.textContent = label;
  }

  ready() {
    this._ready = true;
    this.setProgress(1, 'Ready');
    this._start.classList.add('is-ready');
    this._go.disabled = false;
    this._go.focus({ preventScroll: true });
  }

  start() {
    if (this._started) return;
    this._started = true;
    this._blur();
    this._start.classList.remove('is-open');
    this.el.classList.add('is-riding');
    this._sizeMini();
    this._dirty = true;
  }

  // ---------------------------------------------------------------- in-ride HUD

  _buildHud() {
    const hud = el('div', 'hv-hud');

    const speedo = el('div', 'hv-panel hv-speedo');
    speedo.innerHTML = `
      <div class="hv-dial">
        <svg viewBox="0 0 120 120" aria-hidden="true">
          <path class="hv-arc-bg" d="M 24.6 95.4 A 50 50 0 1 1 95.4 95.4" pathLength="100"/>
          <path class="hv-arc" d="M 24.6 95.4 A 50 50 0 1 1 95.4 95.4" pathLength="100"/>
        </svg>
        <div class="hv-speed">0</div>
        <div class="hv-unit">km/h</div>
      </div>
      <dl class="hv-stats">
        <div><dt>Distance</dt><dd class="hv-dist">0 m</dd></div>
        <div><dt>Altitude</dt><dd class="hv-alt">0 m</dd></div>
        <div><dt>Surface</dt><dd class="hv-surface">—</dd></div>
      </dl>`;
    this._arc = speedo.querySelector('.hv-arc');
    this._speedEl = speedo.querySelector('.hv-speed');
    this._distEl = speedo.querySelector('.hv-dist');
    this._altEl = speedo.querySelector('.hv-alt');
    this._surfaceEl = speedo.querySelector('.hv-surface');

    const mini = el('div', 'hv-mini');
    const canvas = el('canvas');
    canvas.setAttribute('aria-label', 'Minimap');
    canvas.setAttribute('role', 'img');
    mini.append(canvas);
    this._mini = canvas;
    this._miniCtx = canvas.getContext('2d');

    const plate = el('div', 'hv-street');
    plate.setAttribute('aria-live', 'polite');
    this._plate = plate;
    this._plateName = el('span');
    plate.append(this._plateName);

    const corner = el('div', 'hv-corner');
    this._clockEl = el('div', 'hv-clock', clockText(Math.floor(this.settings.time * 60)));
    this._fpsEl = el('div', 'hv-fps');
    this._fpsEl.hidden = !this.settings.showFps;
    corner.append(this._clockEl, this._fpsEl);

    hud.append(speedo, mini, plate, corner);
    this.el.append(hud);
  }

  _sizeMini() {
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    const px = Math.round(MINI_SIZE * dpr);
    if (this._mini.width !== px) {
      this._mini.width = this._mini.height = px;
      this._dirty = true;
    }
    this._dpr = dpr;
  }

  /** maps: one {url, bounds} per village, the older ones drawn on top */
  setWorld({ bounds, maps = [], places = [] } = {}) {
    this._bounds = bounds || null;
    this._places = places;
    this._maps = [];
    this._dirty = true;
    for (const [k, m] of maps.entries()) {
      const img = new Image();
      img.onload = () => {
        this._maps[maps.length - 1 - k] = { img, b: m.bounds };
        this._dirty = true;
        if (this._mapOpen) this._drawMap();
      };
      img.src = m.url;
    }
    this.setPlaces(places);
    if (this._mapOpen) this._fitMap();
  }

  /** places with `found: false` get an open marker */
  setPlaces(places) {
    this._places = places;
    this._dirty = true;
    this._pins.textContent = '';
    this._pinList = places.map((p) => {
      const pin = button(`hv-pin hv-pin-${String(p.kind || 'place').replace(/[^a-z0-9_-]/gi, '')}${p.found === false ? ' is-open-goal' : ''}`, '', () => {
        this._closeMapFromUi();
        this.opts.onAction?.('teleport', { x: p.x, z: p.z, name: p.name });
      });
      pin.setAttribute('aria-label', `Ride from ${p.name}`);
      const label = el('span', 'hv-pin-label', p.name);
      pin.append(el('i'), label);
      this._pins.append(pin);
      return { place: p, pin, label, width: 0 };
    });
    if (this._mapOpen) this._placePins();
  }

  update(dt, s) {
    const shown = this._shown;
    const pose = this._pose;
    pose.x = s.x;
    pose.z = s.z;
    pose.yaw = s.yaw;
    pose.time = s.timeOfDay;

    if (this._toastLeft > 0) {
      this._toastLeft -= dt * 1000;
      if (this._toastLeft <= 0) this._toast.classList.remove('is-open');
    }

    const speed = Math.round(Math.abs(s.speedKmh || 0));
    if (speed !== shown.speed) {
      shown.speed = speed;
      this._speedEl.textContent = speed;
      this._arc.style.strokeDashoffset = 100 - Math.min(1, speed / SPEED_MAX) * 100;
    }

    const metres = s.distanceM || 0;
    // metres below 1 km, then hundredths of a km
    const dist = metres < 1000 ? Math.floor(metres) : Math.floor(metres / 10) * 10;
    if (dist !== shown.dist) {
      shown.dist = dist;
      this._distEl.textContent = dist < 1000 ? `${dist} m` : `${(dist / 1000).toFixed(2)} km`;
    }

    const alt = Math.round(s.altitudeM || 0);
    if (alt !== shown.alt) {
      shown.alt = alt;
      this._altEl.textContent = `${alt} m`;
    }

    if (s.surface !== shown.surface) {
      shown.surface = s.surface;
      this._surfaceEl.textContent = s.surface || '—';
    }

    const minute = Math.floor((s.timeOfDay || 0) * 60);
    if (minute !== shown.minute) {
      shown.minute = minute;
      this._clockEl.textContent = clockText(minute);
    }

    if (this.settings.showFps) {
      const fps = Math.round(s.fps || 0);
      if (fps !== shown.fps || s.quality !== shown.quality) {
        shown.fps = fps;
        shown.quality = s.quality;
        this._fpsEl.textContent = s.quality ? `${fps} fps · ${s.quality}` : `${fps} fps`;
      }
    }

    this._updateStreet(dt, s.street);

    this._drawClock += dt;
    if (this._drawClock >= DRAW_INTERVAL && this._started && !this._photo) {
      this._drawClock %= DRAW_INTERVAL;
      const d = this._drawn;
      if (this._dirty || Math.abs(d.x - s.x) > 0.2 || Math.abs(d.z - s.z) > 0.2 || Math.abs(d.yaw - s.yaw) > 0.004) {
        this._dirty = false;
        d.x = s.x;
        d.z = s.z;
        d.yaw = s.yaw;
        if (this._mapOpen) this._drawMap();
        else this._drawMini();
      }
    }
  }

  // A new name gets the large plate, which then settles into a small label. Short gaps
  // (junctions, verges) do not re-announce the same street.
  _updateStreet(dt, street) {
    const plate = this._plate;
    if (street) {
      if (street !== this._street) {
        this._street = street;
        this._streetAge = 0;
        this._plateName.textContent = street;
        plate.classList.remove('is-settled');
      }
      if (this._streetGone > 0 || !plate.classList.contains('is-open')) plate.classList.add('is-open');
      this._streetGone = 0;
      if (this._streetAge < 3) {
        this._streetAge += dt;
        if (this._streetAge >= 3) plate.classList.add('is-settled');
      }
    } else if (this._street) {
      this._streetGone += dt;
      if (this._streetGone > 1) plate.classList.remove('is-open');
      if (this._streetGone > 8) {
        this._street = null;
        this._streetGone = 0;
      }
    }
  }

  _drawMini() {
    const ctx = this._miniCtx;
    const { x, z, yaw } = this._pose;
    const dpr = this._dpr || 1;
    const c = MINI_SIZE / 2;
    const scale = c / MINI_RANGE;

    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = '#1b2b22';
    ctx.fillRect(0, 0, MINI_SIZE, MINI_SIZE);

    const cos = Math.cos(yaw);
    const sin = Math.sin(yaw);
    if (this._maps.length) {
      ctx.translate(c, c);
      ctx.rotate(yaw);
      ctx.scale(scale, scale);
      ctx.translate(-x, -z);
      for (const m of this._maps) if (m) ctx.drawImage(m.img, m.b.x0, m.b.z0, m.b.x1 - m.b.x0, m.b.z1 - m.b.z0);
      this.overlay?.(ctx, scale);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.lineCap = 'butt';
    }

    ctx.fillStyle = INK;
    ctx.strokeStyle = DEEP;
    ctx.lineWidth = 1.5;
    const places = this._places;
    for (let i = 0; i < places.length; i++) {
      const dx = (places[i].x - x) * scale;
      const dz = (places[i].z - z) * scale;
      const px = dx * cos - dz * sin;
      const py = dx * sin + dz * cos;
      if (px * px + py * py > (c - 10) * (c - 10)) continue;
      ctx.beginPath();
      ctx.arc(c + px, c + py, 3.5, 0, Math.PI * 2);
      ctx.fillStyle = places[i].found === false ? DEEP : INK;
      ctx.strokeStyle = places[i].found === false ? INK : DEEP;
      ctx.fill();
      ctx.stroke();
    }

    ctx.translate(c, c);
    drawArrow(ctx, 9);

    // north marker on the rim
    const nx = sin * (c - 13);
    const ny = -cos * (c - 13);
    ctx.beginPath();
    ctx.arc(nx, ny, 9, 0, Math.PI * 2);
    ctx.fillStyle = DEEP;
    ctx.fill();
    ctx.fillStyle = AMBER;
    ctx.font = '700 11px system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('N', nx, ny + 0.5);
  }

  // ---------------------------------------------------------------- full map

  _buildMap() {
    const overlay = el('section', 'hv-overlay hv-map');
    overlay.setAttribute('role', 'dialog');
    overlay.setAttribute('aria-label', 'Map');
    const stage = el('div', 'hv-map-stage');
    const canvas = el('canvas');
    const pins = el('div', 'hv-pins');
    stage.append(canvas, pins);

    const head = el('header', 'hv-map-head');
    const title = el('div');
    title.append(el('h2', '', 'Map'), el('p', 'hv-if-keys', 'Drag to pan, scroll to zoom, pick a place to ride from there'), el('p', 'hv-if-touch', 'Drag to pan, pinch to zoom, tap a place to ride from there'));
    const tools = el('div', 'hv-map-tools');
    const zoomIn = button('hv-btn hv-btn-square', '+', () => this._zoomMap(1.4));
    zoomIn.setAttribute('aria-label', 'Zoom in');
    const zoomOut = button('hv-btn hv-btn-square', '−', () => this._zoomMap(1 / 1.4));
    zoomOut.setAttribute('aria-label', 'Zoom out');
    const close = button('hv-btn', 'Close', () => this._closeMapFromUi());
    tools.append(zoomIn, zoomOut, close);
    head.append(title, tools);
    overlay.append(stage, head, el('div', 'hv-map-north', 'N ↑'));
    this.el.append(overlay);

    let drag = null;
    let dragged = false;
    const fingers = new Map();
    const pinch = () => {
      const [a, b] = [...fingers.values()];
      const r = stage.getBoundingClientRect();
      return { d: Math.hypot(a.x - b.x, a.y - b.y) || 1, x: (a.x + b.x) / 2 - r.left, y: (a.y + b.y) / 2 - r.top };
    };
    let grip = null;
    stage.addEventListener('pointerdown', (e) => {
      if (e.button !== 0) return;
      if (e.pointerType === 'touch' && fingers.size < 2) {
        fingers.set(e.pointerId, { x: e.clientX, y: e.clientY });
        if (fingers.size === 2) {
          for (const id of fingers.keys()) stage.setPointerCapture(id);
          grip = pinch();
          drag = null;
          return;
        }
      }
      if (fingers.size > 1) return;
      drag = { id: e.pointerId, x: e.clientX, y: e.clientY };
      dragged = false;
    });
    stage.addEventListener('pointermove', (e) => {
      if (fingers.has(e.pointerId)) fingers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (grip && fingers.size === 2) {
        const g = pinch();
        this._view.cx -= (g.x - grip.x) / this._view.s;
        this._view.cz -= (g.y - grip.y) / this._view.s;
        this._zoomMap(g.d / grip.d, g.x, g.y);
        grip = g;
        return;
      }
      if (!drag || e.pointerId !== drag.id) return;
      const dx = e.clientX - drag.x;
      const dy = e.clientY - drag.y;
      if (!dragged) {
        if (Math.hypot(dx, dy) < 5) return;
        dragged = true;
        stage.setPointerCapture(e.pointerId);
        stage.classList.add('is-dragging');
      }
      this._view.cx -= dx / this._view.s;
      this._view.cz -= dy / this._view.s;
      drag.x = e.clientX;
      drag.y = e.clientY;
      this._moveMap();
    });
    const end = (e) => {
      const tracked = fingers.delete(e.pointerId);
      if (e.pointerType === 'touch' && !tracked) return;
      grip = null;
      // after a pinch the finger that stays down goes on panning
      const rest = [...fingers][0];
      drag = rest ? { id: rest[0], x: rest[1].x, y: rest[1].y } : null; stage.classList.remove('is-dragging');
    };
    stage.addEventListener('pointerup', end);
    stage.addEventListener('pointercancel', end);
    stage.addEventListener('wheel', (e) => {
      e.preventDefault();
      const r = stage.getBoundingClientRect();
      const delta = e.deltaMode === 1 ? e.deltaY * 32 : e.deltaY;
      this._zoomMap(Math.exp(-delta * 0.0015), e.clientX - r.left, e.clientY - r.top);
    }, { passive: false });
    this._trapKeys(overlay);

    Object.assign(this, { _map: overlay, _stage: stage, _mapCanvas: canvas, _mapCtx: canvas.getContext('2d'), _pins: pins, _mapClose: close, _pinList: [] });
  }

  _layoutMap() {
    const w = this._stage.clientWidth;
    const h = this._stage.clientHeight;
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    this._mapW = w;
    this._mapH = h;
    this._mapDpr = dpr;
    this._mapCanvas.width = Math.round(w * dpr);
    this._mapCanvas.height = Math.round(h * dpr);
    this._moveMap();
  }

  _fitMap() {
    const b = this._bounds;
    const v = this._view;
    const w = this._stage.clientWidth || window.innerWidth;
    const h = this._stage.clientHeight || window.innerHeight;
    if (b) {
      const fit = Math.min(w / (b.x1 - b.x0), h / (b.z1 - b.z0));
      v.min = fit * 0.8;
      v.max = Math.max(fit * 12, 4);
      v.s = fit;
      v.cx = (b.x0 + b.x1) / 2;
      v.cz = (b.z0 + b.z1) / 2;
    }
    this._layoutMap();
  }

  _zoomMap(factor, px = this._mapW / 2, py = this._mapH / 2) {
    const v = this._view;
    const s = Math.min(v.max, Math.max(v.min, v.s * factor));
    // keep the world point under (px, py) fixed
    const k = 1 / v.s - 1 / s;
    v.cx += (px - this._mapW / 2) * k;
    v.cz += (py - this._mapH / 2) * k;
    v.s = s;
    this._moveMap();
  }

  _moveMap() {
    const v = this._view;
    const b = this._bounds;
    if (b) {
      v.cx = Math.min(b.x1, Math.max(b.x0, v.cx));
      v.cz = Math.min(b.z1, Math.max(b.z0, v.cz));
    }
    this._drawMap();
    this._placePins();
  }

  _placePins() {
    const v = this._view;
    const taken = [];
    for (const item of this._pinList) {
      const px = this._mapW / 2 + (item.place.x - v.cx) * v.s;
      const py = this._mapH / 2 + (item.place.z - v.cz) * v.s;
      item.pin.style.transform = `translate(${px.toFixed(1)}px, ${py.toFixed(1)}px)`;
      // Labels that would collide with an earlier one stay hidden until hover or focus.
      item.width ||= item.label.offsetWidth;
      const box = [px - 8, py - 11, px + 14 + item.width, py + 11];
      const clash = taken.some((t) => box[0] < t[2] && box[2] > t[0] && box[1] < t[3] && box[3] > t[1]);
      item.pin.classList.toggle('is-crowded', clash);
      if (!clash) taken.push(box);
    }
  }

  _drawMap() {
    const ctx = this._mapCtx;
    const v = this._view;
    const b = this._bounds;
    const dpr = this._mapDpr || 1;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, this._mapW, this._mapH);
    ctx.translate(this._mapW / 2, this._mapH / 2);
    if (this._maps.length && b) {
      for (const m of this._maps) if (m) ctx.drawImage(m.img, (m.b.x0 - v.cx) * v.s, (m.b.z0 - v.cz) * v.s, (m.b.x1 - m.b.x0) * v.s, (m.b.z1 - m.b.z0) * v.s);
      ctx.save();
      ctx.scale(v.s, v.s);
      ctx.translate(-v.cx, -v.cz);
      this.overlay?.(ctx, v.s);
      ctx.restore();
    }
    ctx.translate((this._pose.x - v.cx) * v.s, (this._pose.z - v.cz) * v.s);
    ctx.rotate(-this._pose.yaw);
    drawArrow(ctx, 12);
  }

  toggleMap() {
    if (!this._started) return;
    this._setMap(!this._mapOpen);
  }

  _setMap(open) {
    if (open === this._mapOpen) return;
    if (open) {
      this._setPause(false);
      this.book?.toggle(false);
    }
    this._mapOpen = open;
    this._map.classList.toggle('is-open', open);
    this.el.classList.toggle('is-mapping', open);
    if (open) {
      this._fitMap();
      this._mapClose.focus({ preventScroll: true });
    } else {
      this._blur();
      this._dirty = true;
    }
  }

  _closeMapFromUi() {
    this._setMap(false);
    this.opts.onAction?.('resume');
  }

  // ---------------------------------------------------------------- pause and settings

  _buildPause() {
    const overlay = el('section', 'hv-overlay hv-pause');
    const card = el('div', 'hv-pause-card');
    card.setAttribute('role', 'dialog');
    card.setAttribute('aria-modal', 'true');
    card.setAttribute('aria-label', 'Paused, settings');
    card.append(el('h2', '', 'Paused'));

    const grid = el('div', 'hv-settings');
    this._syncers = [];

    const quality = el('div', 'hv-row hv-row-wide');
    const seg = el('div', 'hv-seg');
    seg.setAttribute('role', 'group');
    seg.setAttribute('aria-label', 'Graphics quality');
    const segButtons = QUALITIES.map((q) => {
      const b = button('', q[0].toUpperCase() + q.slice(1), () => {
        this._set('quality', q);
        sync();
      });
      seg.append(b);
      return b;
    });
    const sync = () => segButtons.forEach((b, i) => b.setAttribute('aria-pressed', String(QUALITIES[i] === this.settings.quality)));
    this._syncers.push(sync);
    quality.append(el('span', 'hv-row-name', 'Graphics quality'), seg);
    grid.append(quality);

    const percent = (v) => `${Math.round(v * 100)} %`;
    this._slider(grid, 'time', 'Time of day', 0.25, (v) => clockText(Math.round(v * 60)));
    this._slider(grid, 'clouds', 'Clouds', 0.05, percent);
    this._slider(grid, 'volume', 'Volume', 0.05, percent);
    this._slider(grid, 'sensitivity', 'Look sensitivity', 0.1, (v) => `${v.toFixed(1)} ×`);
    this._check(grid, 'invertY', 'Invert vertical look');
    this._check(grid, 'showFps', 'Show frame rate');

    const leave = (action) => {
      this._setPause(false);
      this.opts.onAction?.('resume');
      if (action) this.opts.onAction?.(action);
    };
    const actions = el('div', 'hv-actions');
    const resume = button('hv-btn hv-btn-primary', 'Resume', () => leave());
    actions.append(resume, button('hv-btn', 'Logbook', () => leave('logbook')), button('hv-btn', 'Photo mode', () => leave('photo')), button('hv-btn', 'Reset to road', () => leave('reset')));
    if (document.fullscreenEnabled) {
      actions.append(button('hv-btn hv-if-touch', 'Full screen', () => {
        const full = document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen({ navigationUI: 'hide' });
        full?.catch(() => {});
        leave();
      }));
    }

    card.append(grid, actions, el('p', 'hv-attrib', ATTRIBUTION));
    overlay.append(card);
    this.el.append(overlay);
    this._trapKeys(overlay);
    this._pause = overlay;
    this._resume = resume;
  }

  _slider(grid, key, name, step, format) {
    const row = el('label', 'hv-row');
    const input = el('input');
    input.type = 'range';
    [input.min, input.max] = RANGES[key];
    input.step = step;
    const out = el('output');
    const sync = () => {
      input.value = this.settings[key];
      out.textContent = format(this.settings[key]);
      const [min, max] = RANGES[key];
      input.style.setProperty('--fill', `${((this.settings[key] - min) / (max - min)) * 100}%`);
    };
    input.addEventListener('input', () => {
      this._set(key, Number(input.value));
      sync();
    });
    this._syncers.push(sync);
    row.append(el('span', 'hv-row-name', name), out, input);
    grid.append(row);
  }

  _check(grid, key, name) {
    const row = el('label', 'hv-row hv-row-check');
    const input = el('input');
    input.type = 'checkbox';
    input.addEventListener('change', () => this._set(key, input.checked));
    this._syncers.push(() => { input.checked = this.settings[key]; });
    row.append(el('span', 'hv-row-name', name), input);
    grid.append(row);
  }

  _set(key, value) {
    this.settings[key] = value;
    if (key === 'showFps') {
      this._fpsEl.hidden = !value;
      this._shown.fps = -1;
    }
    this._save();
    this.opts.onAction?.('setting', { key, value });
  }

  _save() {
    try {
      localStorage.setItem(STORE_KEY, JSON.stringify(this.settings));
    } catch { /* storage unavailable */ }
  }

  togglePause(force) {
    if (!this._started) return;
    this._setPause(force === undefined ? !this._paused : !!force);
  }

  _setPause(open) {
    if (open === this._paused) return;
    if (open) {
      this._setMap(false);
      this.book?.toggle(false);
      // the app may have moved the clock (T key) since the slider was last used
      if (Number.isFinite(this._pose.time)) this.settings.time = this._pose.time;
      for (const sync of this._syncers) sync();
    }
    this._paused = open;
    this._pause.classList.toggle('is-open', open);
    this.el.classList.toggle('is-paused', open);
    if (open) this._resume.focus({ preventScroll: true });
    else this._blur();
  }

  // ---------------------------------------------------------------- misc

  // Keys that operate a focused control must not also ride the bike; the rest (Esc, M, H) pass through.
  _trapKeys(overlay) {
    overlay.addEventListener('keydown', (e) => {
      if (/^(Arrow|Home|End|Page)/.test(e.key) || e.key === ' ' || e.key === 'Enter') e.stopPropagation();
    });
  }

  // Leave no hidden control focused, or Space (bell) would click it.
  _blur() {
    if (this.el.contains(document.activeElement)) document.activeElement.blur();
  }

  toast(text, ms = 2500) {
    this._toast.textContent = text;
    this._toast.classList.add('is-open');
    this._toastLeft = ms;
    clearTimeout(this._toastTimer);
    // also expires when update() is not running
    this._toastTimer = setTimeout(() => this._toast.classList.remove('is-open'), ms);
  }

  photoMode(on) {
    this._photo = !!on;
    if (this._photo) {
      this._setPause(false);
      this._setMap(false);
      this.book?.toggle(false);
      this._blur();
    }
    this.el.classList.toggle('is-photo', this._photo);
    this._dirty = true;
  }
}
