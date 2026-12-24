// All ride sounds are synthesised with WebAudio; no samples are loaded.

// Tyre roll per surface: filter centre, Q, level, loose-grain crackle, joint clatter.
const SURFACES = {
  asphalt: { freq: 620, q: 0.6, gain: 0.16, grain: 0.0, clack: 0.0 },
  concrete: { freq: 850, q: 0.7, gain: 0.18, grain: 0.0, clack: 0.08 },
  paving: { freq: 480, q: 0.9, gain: 0.2, grain: 0.02, clack: 0.34 },
  gravel: { freq: 1900, q: 0.5, gain: 0.17, grain: 0.42, clack: 0.0 },
  grass: { freq: 330, q: 0.4, gain: 0.17, grain: 0.04, clack: 0.0 },
  dirt: { freq: 520, q: 0.6, gain: 0.19, grain: 0.1, clack: 0.0 },
};
const PARAM_INTERVAL = 0.05;
const BELL_PARTIALS = [[1, 1], [2.32, 0.45], [3.86, 0.2]];
// ratio to the strike note, level, decay seconds
const CHURCH_PARTIALS = [[0.5, 0.5, 5.5], [1, 0.8, 3.8], [1.19, 0.55, 3], [1.5, 0.25, 2.2], [2, 0.6, 2], [2.74, 0.2, 1.1], [4.07, 0.12, 0.6]];

const clamp01 = (v) => (v > 1 ? 1 : v > 0 ? v : 0);
const rand = (a, b) => a + Math.random() * (b - a);

export class RideAudio {
  constructor() {
    this.ctx = null;
    this._volume = 0.7;
    this._muted = false;
    this._acc = 0;
    this._speed = 0;
    this._coasting = false;
    this._nextTick = 0;
    this._birdIn = 2;
    this._owlIn = 8;
    this._gust = 0.5;
    this._gustIn = 0;
    this._churchDist = 300;
    this._churchPan = 0;
    this._bellAt = 0;
    this._lastUpdate = 0;
    this._idle = false;
  }

  async start() {
    if (!this.ctx) {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return;
      this.ctx = new Ctx({ latencyHint: 'interactive' });
      this._build();
    }
    if (this.ctx.state !== 'running') await this.ctx.resume();
  }

  setVolume(v) {
    this._volume = clamp01(v);
    this._applyVolume();
  }

  setMuted(muted) {
    this._muted = !!muted;
    this._applyVolume();
  }

  _applyVolume() {
    if (!this.ctx) return;
    this._to(this.master.gain, this._muted ? 0 : Math.pow(this._volume, 1.5), 0.05);
  }

  _to(param, value, tau = 0.09) {
    param.setTargetAtTime(value, this.ctx.currentTime, tau);
  }

  _gain(value, dest) {
    const g = this.ctx.createGain();
    g.gain.value = value;
    if (dest) g.connect(dest);
    return g;
  }

  _filter(type, freq, q, dest) {
    const f = this.ctx.createBiquadFilter();
    f.type = type;
    f.frequency.value = freq;
    f.Q.value = q;
    if (dest) f.connect(dest);
    return f;
  }

  _loop(buffer, dest, offset = 0) {
    const s = this.ctx.createBufferSource();
    s.buffer = buffer;
    s.loop = true;
    s.connect(dest);
    s.start(0, offset);
    return s;
  }

  _buffer(seconds, fill, channels = 1) {
    const sr = this.ctx.sampleRate;
    const buf = this.ctx.createBuffer(channels, Math.floor(sr * seconds), sr);
    for (let c = 0; c < channels; c++) fill(buf.getChannelData(c), sr, c);
    return buf;
  }

  // ---------------------------------------------------------------- graph

  _build() {
    const ctx = this.ctx;
    const comp = ctx.createDynamicsCompressor();
    comp.threshold.value = -16;
    comp.ratio.value = 4;
    comp.attack.value = 0.008;
    comp.release.value = 0.25;
    comp.connect(ctx.destination);
    this.master = this._gain(0, comp);
    this.ride = this._gain(1, this.master); // everything that stops when the bike does
    this.world = this._gain(1, this.master);
    this._applyVolume();

    const white = this._buffer(2.5, (d) => {
      for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    });
    this._white = white;

    // tyre roll
    this.tyreGain = this._gain(0, this.ride);
    this.tyreFilter = this._filter('bandpass', 620, 0.6, this.tyreGain);
    this._loop(white, this.tyreFilter);

    // loose stones: sparse random ticks, played faster at speed
    const grain = this._buffer(2, (d, sr) => {
      for (let n = 0; n < 260; n++) {
        const at = Math.floor(Math.random() * (d.length - 200));
        const amp = Math.pow(Math.random(), 3);
        for (let i = 0; i < 160; i++) d[at + i] += (Math.random() * 2 - 1) * amp * Math.exp(-i / (sr * 0.0006));
      }
    });
    this.grainGain = this._gain(0, this.ride);
    this.grainSrc = this._loop(grain, this._filter('highpass', 900, 0.5, this.grainGain));

    // paving joints: front and rear wheel thumps, 8 pairs per second at rate 1
    const clack = this._buffer(1, (d, sr) => {
      for (let n = 0; n < 8; n++) {
        for (const [off, level] of [[0, 1], [0.045, 0.7]]) {
          const at = Math.floor((n / 8 + off + Math.random() * 0.006) * sr);
          const amp = level * rand(0.55, 1);
          for (let i = 0; i < sr * 0.03 && at + i < d.length; i++) {
            d[at + i] += (Math.sin((i / sr) * 2 * Math.PI * 170) * 0.8 + (Math.random() - 0.5) * 0.5) * amp * Math.exp(-i / (sr * 0.006));
          }
        }
      }
    });
    this.clackGain = this._gain(0, this.ride);
    this.clackSrc = this._loop(clack, this._filter('lowpass', 1400, 0.7, this.clackGain));

    // wind
    this.windGain = this._gain(0, this.ride);
    this.windFilter = this._filter('lowpass', 300, 0.3, this.windGain);
    this._loop(white, this.windFilter, 0.9);

    // chain: band-passed noise pulsing with the cadence
    this.chainGain = this._gain(0, this.ride);
    this._loop(white, this._filter('bandpass', 3100, 2.2, this.chainGain), 1.7);
    this.chainLfo = ctx.createOscillator();
    this.chainLfo.frequency.value = 2;
    this.chainDepth = this._gain(0);
    this.chainDepth.connect(this.chainGain.gain);
    this.chainLfo.connect(this.chainDepth);
    this.chainLfo.start();

    // brake: a little rubbing noise and a thin squeak
    this.rubGain = this._gain(0, this.ride);
    this._loop(white, this._filter('bandpass', 1700, 1.4, this.rubGain), 0.4);
    this.squeakGain = this._gain(0, this.ride);
    for (const f of [2280, 2317]) {
      const o = ctx.createOscillator();
      o.frequency.value = f;
      o.connect(this.squeakGain);
      o.start();
    }

    this.tickBuffer = this._buffer(0.012, (d, sr) => {
      for (let i = 0; i < d.length; i++) {
        d[i] = (Math.sin((i / sr) * 2 * Math.PI * 3400) * 0.6 + (Math.random() - 0.5) * 0.8) * Math.exp(-i / (sr * 0.0012));
      }
    });
    this.tickGain = this._gain(0.07, this.ride);

    // leaves
    this.leafGain = this._gain(0, this.world);
    this._loop(white, this._filter('highpass', 2600, 0.4, this._filter('lowpass', 7000, 0.4, this.leafGain)), 1.2);

    // water: a bed of small bubbles
    const water = this._buffer(4, (d, sr) => {
      for (let n = 0; n < 520; n++) {
        const at = Math.floor(Math.random() * d.length);
        const len = Math.floor(sr * rand(0.008, 0.03));
        const f = rand(450, 1900);
        const amp = rand(0.04, 0.16);
        let phase = 0;
        for (let i = 0; i < len; i++) {
          phase += (2 * Math.PI * f * (1 + (0.6 * i) / len)) / sr; // rising pitch
          d[(at + i) % d.length] += Math.sin(phase) * amp * Math.sin((Math.PI * i) / len);
        }
      }
    }, 2);
    this.waterGain = this._gain(0, this.world);
    this._loop(water, this.waterGain);

    // crickets: three insects with their own pitch and rhythm
    const crickets = this._buffer(4, (d, sr, channel) => {
      for (const [f, period, level] of [[4200, 0.5, 0.5], [4650, 0.8, 0.3], [3900, 1, 0.22]]) {
        const amp = level * (channel === (f > 4300 ? 1 : 0) ? 1 : 0.55);
        for (let t = period * 0.3; t < 3.9; t += period) {
          for (let p = 0; p < 4; p++) {
            const at = Math.floor((t + p * 0.028) * sr);
            const len = Math.floor(sr * 0.018);
            for (let i = 0; i < len; i++) d[at + i] += Math.sin((2 * Math.PI * f * i) / sr) * amp * Math.sin((Math.PI * i) / len);
          }
        }
      }
    }, 2);
    this.cricketGain = this._gain(0, this.world);
    this._loop(crickets, this.cricketGain);

    // if the app stops calling update() (pause, hidden tab) the bike falls silent
    this._watch = setInterval(() => {
      if (!this._idle && performance.now() - this._lastUpdate > 400) {
        this._idle = true;
        this._coasting = false;
        this._to(this.ride.gain, 0, 0.12);
      }
    }, 200);
  }

  // ---------------------------------------------------------------- per frame

  update(dt, s) {
    const ctx = this.ctx;
    if (!ctx || ctx.state !== 'running') return;
    this._lastUpdate = performance.now();
    if (this._idle) {
      this._idle = false;
      this._to(this.ride.gain, 1, 0.08);
    }

    const speed = Math.abs(s.speed || 0);
    const forest = clamp01(s.forest);
    const night = clamp01(s.night);
    this._speed = speed;
    this._coasting = !s.pedaling && speed > 0.8;
    if (s.churchDist !== undefined) this._churchDist = s.churchDist;
    if (s.churchPan !== undefined) this._churchPan = s.churchPan;

    this._tick(speed);
    this._wildlife(dt, forest, night);

    this._gustIn -= dt;
    if (this._gustIn <= 0) {
      this._gustIn = rand(0.6, 2.4);
      this._gust = rand(0.25, 1);
    }

    this._acc += dt;
    if (this._acc < PARAM_INTERVAL) return;
    this._acc = 0;

    const surface = SURFACES[s.surface] || SURFACES.asphalt;
    const roll = clamp01(speed / 7);
    const fast = clamp01(speed / 12);
    this._to(this.tyreGain.gain, surface.gain * roll);
    this._to(this.tyreFilter.frequency, surface.freq * (0.7 + 0.5 * fast));
    this._to(this.tyreFilter.Q, surface.q);
    this._to(this.grainGain.gain, surface.grain * roll);
    this._to(this.grainSrc.playbackRate, 0.35 + speed * 0.13);
    this._to(this.clackGain.gain, surface.clack * roll);
    // 8 thumps per second at rate 1, one joint every 0.6 m
    this._to(this.clackSrc.playbackRate, Math.max(0.1, speed / 4.8));

    this._to(this.windGain.gain, 0.3 * fast * fast, 0.2);
    this._to(this.windFilter.frequency, 220 + speed * 75, 0.2);

    const chain = s.pedaling ? 0.012 + 0.008 * fast : 0;
    this._to(this.chainGain.gain, chain);
    this._to(this.chainDepth.gain, chain * 0.7);
    this._to(this.chainLfo.frequency, 1.6 + Math.min(speed, 9) * 0.22);

    const braking = s.braking && speed > 0.4;
    this._to(this.rubGain.gain, braking ? 0.05 * roll : 0, 0.05);
    // squeaks mostly in the last few metres before stopping
    this._to(this.squeakGain.gain, braking && speed < 4 ? 0.006 * clamp01(speed / 1.5) : 0, 0.06);

    this._to(this.leafGain.gain, forest * this._gust * 0.05, 0.6);
    const water = clamp01(s.water);
    this._to(this.waterGain.gain, water * water * 0.3, 0.3);
    this._to(this.cricketGain.gain, night * (0.04 + 0.03 * forest), 0.8);
  }

  // Freewheel pawl: one-shot clicks scheduled slightly ahead.
  _tick(speed) {
    const ctx = this.ctx;
    const now = ctx.currentTime;
    if (!this._coasting) {
      this._nextTick = now;
      return;
    }
    const period = 1 / Math.min(34, speed * 5.5);
    if (this._nextTick < now) this._nextTick = now;
    while (this._nextTick < now + 0.06) {
      const src = ctx.createBufferSource();
      src.buffer = this.tickBuffer;
      src.playbackRate.value = rand(0.96, 1.04);
      src.connect(this.tickGain);
      src.start(this._nextTick);
      this._nextTick += period;
    }
  }

  // ---------------------------------------------------------------- one-shots

  // Panned output for a group of notes; disconnected once the last one has ended.
  _voice(pan, dest = this.world) {
    if (!this.ctx.createStereoPanner) return this._gain(1, dest);
    const p = this.ctx.createStereoPanner();
    p.pan.value = Math.max(-1, Math.min(1, pan));
    p.connect(dest);
    return p;
  }

  // One enveloped sine note with an optional glide; returns its oscillator.
  _note(out, t, dur, f0, f1, level, attack = 0.012) {
    const o = this.ctx.createOscillator();
    const g = this._gain(0, out);
    o.frequency.setValueAtTime(f0, t);
    o.frequency.exponentialRampToValueAtTime(f1, t + dur);
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(level, t + Math.min(attack, dur * 0.4));
    g.gain.setTargetAtTime(0, t + dur * 0.6, dur * 0.12);
    o.connect(g);
    o.start(t);
    o.stop(t + dur * 1.4);
    o.onended = () => g.disconnect();
    return o;
  }

  _release(out, last) {
    last.addEventListener('ended', () => setTimeout(() => out.disconnect(), 100));
  }

  _wildlife(dt, forest, night) {
    if (night < 0.6) {
      this._birdIn -= dt;
      if (this._birdIn <= 0) {
        this._birdIn = rand(1.2, 5) * (1.7 - forest) * (1 + night * 3);
        this._bird(Math.floor(Math.random() * 6), 0.028 * (0.6 + forest * 0.6) * rand(0.45, 1) * (1 - night));
      }
    } else {
      this._owlIn -= dt;
      if (this._owlIn <= 0) {
        this._owlIn = rand(14, 34) * (1.6 - forest);
        this._owl(0.05 * (0.5 + forest * 0.5));
      }
    }
  }

  _bird(species, level) {
    const out = this._voice(rand(-0.9, 0.9));
    const v = rand(0.94, 1.07); // individual pitch
    let t = this.ctx.currentTime + 0.05;
    let last;
    let end = 0;
    const note = (at, dur, f0, f1, amp = 1) => {
      const o = this._note(out, at, dur, f0 * v, f1 * v, level * amp);
      if (at + dur * 1.4 > end) {
        end = at + dur * 1.4;
        last = o;
      }
    };
    if (species === 0) { // great tit: teacher-teacher
      for (let i = 0, n = 3 + Math.floor(rand(0, 3)); i < n; i++, t += 0.34) {
        note(t, 0.1, 5200, 4900);
        note(t + 0.15, 0.13, 3900, 3750);
      }
    } else if (species === 1) { // chiffchaff: irregular two-pitch ticking
      for (let i = 0, n = 6 + Math.floor(rand(0, 5)); i < n; i++, t += rand(0.26, 0.32)) {
        const f = Math.random() < 0.5 ? 4600 : 3900;
        note(t, 0.09, f * 1.15, f * 0.85);
      }
    } else if (species === 2) { // blackbird: slow fluty phrase
      for (let i = 0, n = 4 + Math.floor(rand(0, 4)); i < n; i++) {
        const dur = rand(0.09, 0.3);
        note(t, dur, rand(1500, 2900), rand(1500, 2900), 1.1);
        t += dur + rand(0.04, 0.12);
      }
    } else if (species === 3) { // wren: fast trill
      for (let i = 0; i < 18; i++, t += 0.062) note(t, 0.04, 6200 - i * 40, 4600 - i * 30, 0.7);
    } else if (species === 4) { // wood pigeon: coo COO coo, coo-coo
      for (const [at, dur, amp] of [[0, 0.28, 0.9], [0.4, 0.55, 1.3], [1.08, 0.3, 0.9], [1.6, 0.25, 0.8], [1.95, 0.35, 0.8]]) {
        note(t + at, dur, 470, 430, amp * 1.4);
      }
    } else { // chaffinch: accelerating descent with a flourish
      for (let i = 0; i < 9; i++) {
        t += 0.14 - i * 0.008;
        note(t, 0.07, 5400 - i * 260, 4300 - i * 240);
      }
      note(t + 0.12, 0.18, 2600, 4200);
    }
    this._release(out, last);
  }

  _owl(level) {
    const out = this._voice(rand(-0.8, 0.8));
    const t = this.ctx.currentTime + 0.05;
    const f = rand(360, 420);
    this._note(out, t, 0.6, f, f * 0.94, level, 0.12);
    this._note(out, t + 1.5, 0.18, f * 0.97, f * 0.95, level * 0.5, 0.05);
    const last = this._note(out, t + 1.85, 0.9, f, f * 0.9, level, 0.1);
    this._release(out, last);
  }

  bell() {
    const ctx = this.ctx;
    if (!ctx || ctx.state !== 'running') return;
    const now = ctx.currentTime;
    if (now < this._bellAt) return;
    this._bellAt = now + 0.45;
    const out = this._gain(0.13, this.master);
    let last;
    let lastStop = 0;
    for (const [start, base] of [[0, 2150], [0.24, 2190]]) {
      for (const [ratio, amp] of BELL_PARTIALS) {
        const o = ctx.createOscillator();
        const g = this._gain(0, out);
        o.frequency.value = base * ratio;
        const t = now + 0.01 + start;
        g.gain.setValueAtTime(0, t);
        // the striker rattles the dome: five quick hits, then it rings out
        for (let hit = 0; hit < 5; hit++) {
          const at = t + hit * 0.032;
          g.gain.linearRampToValueAtTime(amp, at + 0.003);
          g.gain.exponentialRampToValueAtTime(amp * 0.3, at + 0.031);
        }
        const stop = t + (start ? 1.3 : 0.5) / Math.sqrt(ratio);
        g.gain.exponentialRampToValueAtTime(0.0001, stop);
        o.connect(g);
        o.start(t);
        o.stop(stop);
        if (stop > lastStop) {
          lastStop = stop;
          last = o;
        }
      }
    }
    this._release(out, last);
  }

  /** short rising notes for a find (2), an achievement (4) or a countdown tick (1) */
  chime(notes = 2, base = 660) {
    if (!this.ctx || this.ctx.state !== 'running') return;
    const out = this._gain(0.16, this.master);
    const t = this.ctx.currentTime + 0.02;
    let last;
    for (let i = 0; i < notes; i++) {
      const f = base * [1, 1.5, 2, 2.5][i];
      last = this._note(out, t + i * 0.11, i === notes - 1 ? 0.7 : 0.22, f, f, 0.5, 0.008);
      this._note(out, t + i * 0.11, 0.18, f * 2.01, f * 2.01, 0.16, 0.004);
    }
    this._release(out, last);
  }

  /** a pigeon somewhere near; level 0..1 */
  coo(level, pan) {
    if (!this.ctx || this.ctx.state !== 'running') return;
    const out = this._voice(pan);
    const t = this.ctx.currentTime + 0.02;
    let last;
    for (const [at, dur, f] of [[0, 0.24, 330], [0.34, 0.5, 390], [0.95, 0.42, 340]]) last = this._note(out, t + at, dur, f, f * 0.9, 0.16 * level, 0.05);
    this._release(out, last);
  }

  churchBell(n = 1) {
    const ctx = this.ctx;
    if (!ctx || ctx.state !== 'running') return;
    const dist = Math.max(0, this._churchDist);
    const level = 0.22 / (1 + Math.pow(dist / 220, 1.4));
    // air takes the highs off distant strikes
    const air = this._filter('lowpass', Math.max(600, 6000 - dist * 6), 0.3);
    const out = this._gain(level, this._voice(this._churchPan * 0.8));
    air.connect(out);
    const t0 = ctx.currentTime + 0.05;
    const strikes = Math.max(0, Math.min(24, Math.floor(n)));
    let last;
    for (let i = 0; i < strikes; i++) {
      const t = t0 + i * 2.2;
      for (const [ratio, amp, decay] of CHURCH_PARTIALS) {
        const o = ctx.createOscillator();
        const g = this._gain(0, air);
        o.frequency.value = 392 * ratio * rand(0.999, 1.001);
        g.gain.setValueAtTime(0, t);
        g.gain.linearRampToValueAtTime(amp * 0.4, t + 0.008);
        g.gain.exponentialRampToValueAtTime(0.0001, t + decay);
        o.connect(g);
        o.start(t);
        o.stop(t + decay);
        o.onended = () => g.disconnect();
        if (i === strikes - 1 && ratio === 0.5) last = o; // the hum rings longest
      }
    }
    if (last) this._release(out, last);
  }
}
