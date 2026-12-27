// The logbook panel, the banners for finds and achievements, and the display during a timed ride.
import './logbook.css';
import { ACHIEVEMENTS, MEDALS, PAINTS, JACKETS } from './places.js';
import { clock, medal } from './goals.js';

const TABS = [['goals', 'Achievements'], ['places', 'Places'], ['rides', 'Rides'], ['bike', 'Bike']];
const MEDAL = { gold: 'Gold', silver: 'Silver', bronze: 'Bronze' };
function el(tag, cls, text) { const n = document.createElement(tag); if (cls) n.className = cls; if (text !== undefined) n.textContent = text; return n; }
function button(cls, text, fn) { const b = el('button', cls, text); b.type = 'button'; b.addEventListener('click', fn); return b; }
const limit = t => `${Math.floor(t / 60)}:${String(t % 60).padStart(2, '0')}`;
const disc = m => { const d = el('span', `hv-medal is-${m || 'none'}`); d.setAttribute('aria-hidden', 'true'); return d; };

export class Logbook {
  constructor(hud, goals, { audio, touch, rider, key, start }) {
    Object.assign(this, { hud, goals, audio, touch, rider, start }); this.open = false; this.tab = 'goals'; this.queue = []; const root = hud.el;
    // panel
    const o = this.el = el('section', 'hv-overlay hv-book'), card = el('div', 'hv-book-card'); o.setAttribute('role', 'dialog'); o.setAttribute('aria-modal', 'true'); o.setAttribute('aria-label', 'Logbook');
    const head = el('header', 'hv-book-head'), names = el('div'); this.rank = el('p', 'hv-book-rank'); names.append(el('h2', '', 'Logbook'), this.rank); this.closer = button('hv-btn', 'Close', () => this._leave()); head.append(names, this.closer);
    const tabs = el('div', 'hv-seg hv-book-tabs'); tabs.setAttribute('role', 'tablist'); this.tabs = TABS.map(([id, name]) => { const b = button('', name, () => { this.tab = id; this.render(); this.body.scrollTop = 0; }); b.setAttribute('role', 'tab'); tabs.append(b); return b; });
    this.body = el('div', 'hv-book-body'); this.body.setAttribute('role', 'tabpanel'); this.body.tabIndex = -1; card.append(head, tabs, this.body); o.append(card); hud._trapKeys(o);
    // banner, ride display and the button that opens the book
    this.banner = el('div', 'hv-banner'); this.banner.setAttribute('role', 'status'); this.sign = el('b', 'hv-node'); this.what = el('strong'); this.more = el('span'); const words = el('div'); words.append(this.what, this.more); this.banner.append(this.sign, words);
    this.race = el('div', 'hv-race'); this.arrow = el('i', 'hv-race-arrow'); this.time = el('span', 'hv-race-time'); this.gate = el('span', 'hv-race-gate'); const quit = button('hv-race-quit', 'Stop', () => { goals.stop(); hud.toast('Ride stopped'); quit.blur(); }); const col = el('div'); col.append(this.time, this.gate); this.race.append(this.arrow, col, quit); this.count = el('div', 'hv-count');
    root.querySelector('.hv-hud').append(this.race, this.count, this.banner); root.append(o);
    const pill = this.pill = button('hv-book-pill', '', () => { if (!touch.on) key('KeyJ'); }); pill.setAttribute('aria-label', 'Logbook'); pill.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4.5h10.5a3 3 0 0 1 3 3v12H8a3 3 0 0 1-3-3z"/><path d="M9 9h5.5M9 12.5h5.5"/></svg>'; this.score = el('span'); pill.append(this.score); root.querySelector('.hv-corner').append(pill); touch._tap(pill, 'KeyJ'); quit.addEventListener('pointerup', e => { if (touch.on && e.pointerType === 'touch') quit.click(); });
    this._score();
  }
  pins() { return this.goals.places.filter(p => p.kind !== 'secret' || p.found); }
  hello() {
    const s = this.goals.s, n = this.goals.totals; this.shown = 0; if (s.ach.length) this.hud.toast(`Welcome back: ${s.ach.length} of ${ACHIEVEMENTS.length} achievements`, 4500);
    else this.hud.toast(`${n.places} places, ${n.pigeons} lost pigeons and ${n.rides} timed rides are waiting. ${this.touch.on ? 'Tap the book' : 'Press J'} for your logbook.`, 8000);
  }
  toggle(on = !this.open) {
    if (on === this.open) return; if (on) { this.hud._setMap(false); this.hud._setPause(false); this.render(); }
    this.open = on; this.el.classList.toggle('is-open', on); this.hud.el.classList.toggle('is-reading', on); if (on) this.closer.focus({ preventScroll: true }); else this.hud._blur();
  }
  _leave() { this.toggle(false); this.hud.opts.onAction?.('resume'); }
  _score() { this.score.textContent = `${this.goals.s.ach.length}/${ACHIEVEMENTS.length}`; }

  // ------------------------------------------------------------ what happens while riding
  event(e, d) {
    const h = this.hud, a = this.audio;
    if (e === 'achievement') { this._say(d.a.id, d.a.title, d.gift ? `${d.a.text}. New ${d.gift[0]} colour: ${d.gift[1][1].toLowerCase()}` : d.a.text, 4); this._score(); }
    if (e === 'rank') this._say('★', d, 'Your new rank in the village', 4);
    if (e === 'place') { h.setPlaces(this.pins()); this._say('✓', d.name, d.text, 2); }
    if (e === 'street') h.toast(`${d.name}: street ${d.n} of ${d.of}${d.village ? ` in ${d.village}` : ''}`, 2200);
    if (e === 'whole') this._say('★', d.what, `${d.village} has nothing left of these to find`, 4);
    if (e === 'hint') h.toast(d, 3500);
    if (e === 'pigeon') { this._say(d.n, d.n === d.of ? 'The last pigeon flies home' : 'Off it goes', `${d.n} of ${d.of} lost pigeons${d.village ? ` in ${d.village}` : ''} on their way home`, 2); }
    if (e === 'pigeon-near' && d.first) h.toast(`A lost racing pigeon! ${this.touch.on ? 'Tap the bell' : 'Ring your bell (Space)'} to send it home.`, 5000);
    if (e === 'coo') { const r = this.rider, y = Math.atan2(r.p.x - d.x, r.p.z - d.z) - r.yaw; a.coo(1 - d.d / 110, -Math.sin(y) * .8); }
    if (e === 'ride') { this.race.classList.toggle('is-open', !!d); h.el.classList.toggle('is-racing', !!d); this.count.textContent = ''; h._dirty = true; }
    if (e === 'count') { this.count.textContent = d || 'Go!'; this.count.classList.remove('is-beat'); void this.count.offsetWidth; this.count.classList.add('is-beat'); a.chime(1, d ? 520 : 1040); if (!d) setTimeout(() => { this.count.textContent = ''; }, 950); }
    if (e === 'gate') a.chime(2, 780);
    if (e === 'finish') { const next = d.medal === 'gold' ? '' : ` ${d.medal === 'silver' ? 'Gold' : 'Silver'}: under ${limit(MEDALS[d.q.id][d.medal === 'silver' ? 1 : 0])}.`; this._say(disc(d.medal), `${d.q.name}: ${clock(d.time)}`, `${MEDAL[d.medal]} medal${d.better && d.old ? ', and your best time' : d.better ? '' : `. Your best is ${clock(d.old)}`}.${next}`, 4, 7000); }
    if (e === 'changed') { this._score(); h._dirty = true; if (this.open) this.render(); else if (!this.goals.books.some(b => b.s.found.length)) h.setPlaces(this.pins()); }
  }
  _say(sign, what, more, notes, ms = 5000) { this.queue.push({ sign, what, more, notes, ms }); if (!this.until) this._next(); }
  _next() {
    const q = this.queue.shift(); if (!q) { this.until = 0; this.banner.classList.remove('is-open'); this.hud.el.classList.remove('has-banner'); return; }
    this.sign.replaceChildren(q.sign); this.sign.classList.toggle('is-bare', q.sign instanceof Node); this.what.textContent = q.what; this.more.textContent = q.more; this.banner.classList.add('is-open'); this.hud.el.classList.add('has-banner'); this.until = performance.now() + (this.queue.length ? Math.min(q.ms, 3500) : q.ms); this.audio.chime(q.notes, q.notes > 2 ? 523 : 660);
  }
  update() {
    if (this.until && performance.now() > this.until && !this.hud.halted) this._next(); const r = this.goals.ride; if (!r) return;
    this.time.textContent = clock(r.time); const left = r.left ?? r.L.at(-1); this.gate.textContent = `Gate ${r.gate + 1} of ${r.n} · ${left < 1000 ? Math.round(left / 10) * 10 + ' m' : (left / 1000).toFixed(1) + ' km'} left`; this.arrow.style.transform = `rotate(${-(r.dir || 0)}rad)`;
  }

  // ------------------------------------------------------------ pages
  render() {
    const g = this.goals, r = g.rank(); this.rank.textContent = `${r.name} · ${r.n} of ${ACHIEVEMENTS.length} achievements${r.next ? ` · ${r.next[1]} at ${r.next[0]}` : ''}`;
    this.tabs.forEach((b, i) => { const on = TABS[i][0] === this.tab; b.setAttribute('aria-selected', String(on)); b.setAttribute('aria-pressed', String(on)); }); this.body.replaceChildren(...this[`_${this.tab}`]());
  }
  _bar(k) { const b = el('div', 'hv-meter'), f = el('i'); f.style.transform = `scaleX(${k})`; b.append(f); return b; }
  _goals() {
    const g = this.goals, list = el('ul', 'hv-goals'); for (const a of ACHIEVEMENTS) {
      const got = g.s.ach.includes(a.id), p = g.progress(a), hide = a.quiet && !got, li = el('li', got ? 'is-got' : ''), words = el('div'), gift = [...PAINTS.map(q => ['bike', q]), ...JACKETS.map(q => ['jacket', q])].find(([, q]) => q[3] === a.id);
      words.append(el('strong', '', hide ? 'A surprise' : a.title), el('span', '', hide ? 'You will know it when it happens' : a.text)); if (gift) words.append(el('em', '', `${got ? 'Unlocked' : 'Unlocks'}: ${gift[1][1].toLowerCase()} ${gift[0]}`)); if (!got && !hide && p.need > 1) { const row = el('div', 'hv-goal-progress'); row.append(this._bar(p.k), el('small', '', `${p.f(p.have)} / ${p.f(p.need)}`)); words.append(row); }
      li.append(el('b', 'hv-node', String(a.id).padStart(2, '0')), words); if (got) li.append(el('span', 'hv-sr', 'Unlocked')); list.append(li);
    } return [list];
  }
  /** the village whose page is open: the one the rider is in, until another is picked */
  _book() { const g = this.goals, p = this.rider.p; if (!this.open) this.pick = null; return g.books[this.pick ?? Math.max(0, g.books.findIndex(b => b.a.owns(p.x, p.z)))]; }
  _villages(b) { const row = el('div', 'hv-seg hv-villages'); if (this.goals.books.length < 2) return []; for (const q of this.goals.books) { const t = button('', q.a.name, () => { this.pick = q.k; this.render(); this.body.querySelectorAll('.hv-villages button')[q.k]?.focus({ preventScroll: true }); }); t.setAttribute('aria-pressed', String(q === b)); row.append(t); } return [row]; }
  _places() {
    const b = this._book(), g = { data: b.data, places: b.places, nearest: (...a) => this.goals.nearest(...a) }, p = this.rider.p, s = b.s, n = { pigeons: b.data.pigeons.length, streets: b.data.streets.length }, out = this._villages(b); const part = (title, have, of, hint) => { const h = el('div', 'hv-part'); h.append(el('h3', '', title), el('span', 'hv-part-n', `${have} of ${of}`), this._bar(have / of)); if (hint) h.append(el('p', '', hint)); out.push(h); };
    const birds = g.data.pigeons.filter((_, i) => !s.pigeons.includes(i)), open = g.places.filter(q => !q.found);
    part('Lost pigeons', s.pigeons.length, n.pigeons, birds.length ? `Racing pigeons that never made it back ${b.k ? 'to their loft' : 'to De Snelle Vlucht'}. Ride up to one and ring your bell. The nearest is ${g.nearest(p, birds)}.` : 'All home safe.');
    part('Streets', s.streets.length, n.streets, s.streets.length < n.streets ? 'Streets you have ridden turn amber on the map.' : 'You have ridden them all.');
    const pub = g.places.filter(q => !q.secret), sec = g.places.filter(q => q.secret), row = q => { const li = el('li', q.found ? 'is-got' : ''), w = el('div'); w.append(el('strong', '', q.found || !q.secret ? q.name : 'Hidden place'), el('span', '', q.found ? q.text : q.secret ? q.hint : `Not visited yet, ${g.nearest(p, [[q.x, q.z]])}`)); li.append(el('b', 'hv-node', q.found ? '✓' : q.secret ? '?' : ''), w); return li; }, list = L => { const u = el('ul', 'hv-goals'); u.append(...[...L].sort((a, b) => b.found - a.found).map(row)); out.push(u); };
    part('Hidden places', sec.filter(q => q.found).length, sec.length, open.some(q => q.secret) ? `Not on the map until you find them. The nearest is ${g.nearest(p, open.filter(q => q.secret).map(q => [q.x, q.z]))}.` : ''); list(sec); part('Places on the map', pub.filter(q => q.found).length, pub.length); list(pub); return out;
  }
  _rides() {
    const b = this._book(), list = el('ul', 'hv-goals hv-rides'); for (const q of b.data.rides) {
      const t = b.s.rides[q.id], [sv, gd] = MEDALS[q.id], li = el('li'), w = el('div'); w.append(el('strong', '', q.name), el('span', '', `${(q.length / 1000).toFixed(1)} km · gold under ${limit(gd)} · silver under ${limit(sv)} · bronze for finishing`), el('em', '', t ? `Your best: ${clock(t)}` : 'Not ridden yet')); li.append(disc(t && medal(q.id, t)), w, button('hv-btn hv-btn-primary', 'Start', () => { this.toggle(false); this.start(q.id); })); li.lastChild.setAttribute('aria-label', `Start ${q.name}`); list.append(li);
    } return [...this._villages(b), el('p', 'hv-book-note', 'You start at the beginning of the route. Follow the blue line on the minimap and ride through the amber gates in order.'), list];
  }
  _bike() {
    const g = this.goals, out = []; for (const [kind, title, L] of [['paint', 'Bike', PAINTS], ['jacket', 'Jacket', JACKETS]]) {
      out.push(el('h3', '', title)); const row = el('div', 'hv-swatches'); for (const q of L) { const ok = g.unlocked(q), b = button('hv-swatch', '', () => { g.wear(kind, q[0]); }), i = el('i'); i.style.background = `#${q[2].toString(16).padStart(6, '0')}`; b.disabled = !ok; b.setAttribute('aria-pressed', String(g.s[kind] === q[0])); b.append(i, el('span', '', q[1]), el('small', '', ok ? (g.s[kind] === q[0] ? 'In use' : 'Unlocked') : `Achievement ${String(q[3]).padStart(2, '0')}`)); row.append(b); } out.push(row);
    }
    const wipe = button('hv-btn', 'Erase all progress', () => { if (wipe.dataset.sure) { g.reset(); this.hud.setPlaces(this.pins()); this.hud.toast('Your logbook is empty again'); return; } wipe.dataset.sure = 1; wipe.textContent = 'Click again to erase everything'; }), foot = el('div', 'hv-book-foot'); foot.append(el('p', 'hv-book-note', 'Progress is kept in this browser, on this device only.'), wipe); out.push(foot); return out;
  }
}
