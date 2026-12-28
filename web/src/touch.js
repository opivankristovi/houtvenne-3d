// On-screen controls for phones and tablets: a steering pad for the left thumb, pedals for the right, and a row of small buttons.
export const COARSE = matchMedia('(pointer: coarse)').matches;
const REACH = 58; // px of thumb travel for full steering
const ICON = {
  bell: '<path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20.5a2.2 2.2 0 0 0 4 0"/>',
  camera: '<path d="M4 8h3.5L9 5.5h6L16.5 8H20v11H4z"/><circle cx="12" cy="13" r="3.2"/>',
  light: '<path d="M10 6.5h2a5.5 5.5 0 0 1 0 11h-2z"/><path d="M6.5 8 3 7M6 12H2.5M6.5 16 3 17"/>',
  pause: '<path d="M8.5 5.5v13M15.5 5.5v13"/>',
};
const node = (tag, cls, parent) => { const n = document.createElement(tag); n.className = cls; parent?.append(n); return n; };

export class TouchControls {
  /** hud: the Hud instance; key(code): same handler as the keyboard */
  constructor(hud, key) {
    this.hud = hud; this.key = key; this.on = false; this.state = { steer: 0, pedal: 0, brake: 0, sprint: false };
    const root = this.el = node('div', 'hv-touch', hud.el.querySelector('.hv-hud'));
    this._steering(root); this._pedals(root); this._tools(root);
    this._tap(hud.el.querySelector('.hv-mini'), 'KeyM');
    // follow whatever the person actually uses, so a laptop with a touch screen gets the right controls too
    addEventListener('pointerdown', e => { if (e.pointerType === 'touch') this.show(true); }, true);
    addEventListener('keydown', e => { if (!COARSE && /^(Key[WASD]|Arrow)/.test(e.code)) this.show(false); }, true);
    addEventListener('blur', () => this.release()); document.addEventListener('visibilitychange', () => { if (document.hidden) this.release(); });
    // Safari ignores user-scalable=no; long presses must not open a menu over the controls
    for (const t of ['gesturestart', 'contextmenu']) document.addEventListener(t, e => { if (this.on || t === 'gesturestart') e.preventDefault(); });
    this.show(COARSE);
  }
  show(on) { if (on === this.on) return; this.on = on; this.hud.el.classList.toggle('is-touch', on); if (!on) this.release(); }
  release() { this._endSteer(); this.held.clear(); this._sync(); }

  _steering(root) {
    const zone = this.zone = node('div', 'hv-steer', root), base = this.base = node('div', 'hv-steer-base', zone), knob = this.knob = node('div', 'hv-steer-knob', base);
    zone.setAttribute('role', 'img'); zone.setAttribute('aria-label', 'Steering pad: slide left or right'); this.sid = null;
    zone.addEventListener('pointerdown', e => {
      if (this.sid !== null) return; e.preventDefault(); this.sid = e.pointerId; zone.setPointerCapture(e.pointerId); base.classList.add('is-held');
      // the pad moves under the thumb, but stays far enough from the edge for a full turn
      const r = zone.getBoundingClientRect(), b = base.offsetWidth / 2, h = base.offsetHeight / 2; this.ox = Math.max(e.clientX, r.left + REACH + 8); const oy = Math.min(Math.max(e.clientY, r.top + h), r.bottom - h);
      base.style.left = this.ox - r.left - b + 'px'; base.style.top = oy - r.top - h + 'px'; base.style.bottom = 'auto'; this._steer(e.clientX);
    });
    zone.addEventListener('pointermove', e => { if (e.pointerId === this.sid) this._steer(e.clientX); });
    for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) zone.addEventListener(t, e => { if (e.pointerId === this.sid) this._endSteer(); });
  }
  _steer(x) {
    const v = Math.min(1, Math.max(-1, (x - this.ox) / REACH)), a = Math.abs(v); this.knob.style.transform = `translateX(${v * REACH}px)`;
    this.state.steer = a < .05 ? 0 : -Math.sign(v) * Math.pow((a - .05) / .95, 1.4);
  }
  _endSteer() { this.sid = null; this.state.steer = 0; this.knob.style.transform = ''; this.base.style.left = this.base.style.top = this.base.style.bottom = ''; this.base.classList.remove('is-held'); }

  _pedals(root) {
    const box = this.box = node('div', 'hv-pedals', root); this.held = new Map(); this.btn = {};
    for (const [id, label] of [['sprint', 'Sprint'], ['brake', 'Brake'], ['pedal', 'Pedal']]) { const b = node('div', 'hv-pedal hv-pedal-' + id, box); b.textContent = label; b.setAttribute('role', 'button'); b.setAttribute('aria-label', label); this.btn[id] = b; }
    const bell = node('button', 'hv-pedal hv-pedal-bell', box); bell.type = 'button'; bell.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true">${ICON.bell}</svg>Bell`; this._tap(bell, 'Space'); // within reach of the thumb: pigeons are caught while riding
    // a thumb can slide from one pedal to the next without lifting
    const hit = e => { let best = null, d = 1.3; for (const id in this.btn) { const r = this.btn[id].getBoundingClientRect(), k = Math.hypot(e.clientX - r.left - r.width / 2, e.clientY - r.top - r.height / 2) / (r.width / 2); if (k < d) { d = k; best = id; } } return best; };
    box.addEventListener('pointerdown', e => { e.preventDefault(); box.setPointerCapture(e.pointerId); this.held.set(e.pointerId, hit(e)); this._sync(); });
    box.addEventListener('pointermove', e => { if (this.held.has(e.pointerId)) { this.held.set(e.pointerId, hit(e) || this.held.get(e.pointerId)); this._sync(); } });
    for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) box.addEventListener(t, e => { this.held.delete(e.pointerId); this._sync(); });
  }
  _sync() {
    const h = new Set(this.held.values()), s = this.state; s.sprint = h.has('sprint'); s.pedal = s.sprint || h.has('pedal') ? 1 : 0; s.brake = h.has('brake') ? 1 : 0;
    for (const id in this.btn) this.btn[id].classList.toggle('is-held', h.has(id));
  }

  _tools(root) {
    const row = node('div', 'hv-tools', root);
    for (const [icon, label, code] of [['camera', 'Change camera', 'KeyC'], ['light', 'Lights', 'KeyL'], ['pause', 'Pause and settings', 'Escape']]) {
      const b = node('button', 'hv-tool', row); b.type = 'button'; b.setAttribute('aria-label', label); b.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true">${ICON[icon]}</svg>`; this._tap(b, code);
    }
  }
  // Browsers send no click for a second finger while the first one is still on a pedal, so taps are read from the pointer itself.
  _tap(b, code) {
    let id = null;
    b.addEventListener('pointerdown', e => { if (!this.on) return; e.preventDefault(); e.stopPropagation(); id = e.pointerId; b.setPointerCapture(id); b.classList.add('is-held'); this.show(true); });
    b.addEventListener('pointerup', e => { if (e.pointerId !== id) return; id = null; b.classList.remove('is-held'); const r = b.getBoundingClientRect(); if (e.clientX > r.left - 12 && e.clientX < r.right + 12 && e.clientY > r.top - 12 && e.clientY < r.bottom + 12) this._go(code); });
    b.addEventListener('pointercancel', () => { id = null; b.classList.remove('is-held'); });
    b.addEventListener('touchend', e => { if (this.on && e.cancelable) e.preventDefault(); }, { passive: false }); // or the click that follows would land on the map that has just opened
    b.addEventListener('click', e => { if (this.on && e.detail === 0) this._go(code); }); // keyboard and screen readers
  }
  _go(code) { if (code === 'KeyM' || code === 'KeyJ' || code === 'Escape') this.release(); this.key(code); }
}
