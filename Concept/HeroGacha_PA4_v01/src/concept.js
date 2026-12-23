/* Slot Battler: hero management + gacha concept (PA4 art). Draws on a 360 x 640 pixel grid.
   HeroConcept.mount(canvas, {atlas, data, screen, tier, freeze}) */
(function () {
const W = 360, H = 640, TAU = Math.PI * 2;
const P = { ink: '#141728', navy: '#1d223c', slate: '#3d4870', steel: '#5b6687', grey: '#8b96b8', light: '#c3cde4', cream: '#f4e5c0', gold: '#f2b23a', yel: '#ffd76e', org: '#ee7a35', red: '#e2504f', grn: '#6fc457', dgrn: '#2f7a4a', blue: '#3f74cf', cyan: '#6fd0f5', pur: '#a56be0', vio: '#5a3d8c', brown: '#6b4238', pink: '#ff8f9c', white: '#ffffff' };
const TIER = {
  blue: { souls: 1, form: 1, label: '1 SOUL', c: ['#0b1a3c', '#143672', '#2360b8', '#3f8ce8', '#6fd0f5', '#b8ecff'], card: 'ui/card_rare' },
  purple: { souls: 2, form: 3, label: '2 SOULS', c: ['#1c0f38', '#3c1c74', '#6a35b4', '#a056ea', '#c98aff', '#ecccff'], card: 'ui/card_epic' },
  gold: { souls: 4, form: 4, label: 'JACKPOT!', c: ['#3a1c08', '#7a4210', '#c47a1c', '#f2b23a', '#ffd76e', '#fff1b8'], card: 'ui/card_legendary' }
};
const TINT = { knight: '#3f74cf', bow: '#4c9a4a', mage: '#3f74cf', heal: '#e0a83a', tink: '#c46a35', axe: '#b8483f', blade: '#7f55bd', hook: '#2f8f95', necro: '#3f9a6a', luck: '#a0479a' };
const FRAME = { Tanker: 'ui/card_rare', Attacker: 'ui/card_legendary', Support: 'ui/card_epic' };
const ROLE = { Tanker: 'role_tanker', Attacker: 'role_attacker', Support: 'role_support' };
const CAP = [40, 50, 50, 50, 50, 50, 60, 60, 70, 70, 70, 80, 80, 90, 90, 90, 100];
const SOUL = [0, 1, 0, 1, 0, 2, 3, 0, 4, 0, 5, 5, 6, 7, 8, 9, 10], MEDAL = [0, 0, 10, 0, 15, 0, 0, 30, 0, 60, 0, 90, 120, 150, 180, 200, 250];
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, seg = (t, a, b) => clamp((t - a) / (b - a)), R = Math.round, F = Math.floor;
const outCubic = x => 1 - (1 - x) ** 3, inCubic = x => x ** 3, outBack = (x, s = 1.9) => 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2;
const rnd = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - F(x); };
const lm = l => 1 + .32 * (l - 1), sm = s => 1 + .2 * s, power = h => R(120 * lm(h.rank) * sm(h.star));
const num = n => n >= 10000 ? (n / 1000).toFixed(n % 1000 ? 1 : 0) + 'K' : String(n);
const hexRgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));

// polar tables for the ray layer
let POL; const polar = () => { if (POL) return POL; const n = 720 * 1280, a = new Float32Array(n), r = new Float32Array(n); for (let y = 0, k = 0; y < 1280; y++) for (let x = 0; x < 720; x++, k++) { a[k] = Math.atan2(y - 640, x - 360) / TAU; r[k] = Math.hypot(x - 360, y - 640); } return POL = { a, r }; };
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map(v => (v + .5) / 16);

class Stage {
  constructor(cv, img, data, o) {
    this.cv = cv; this.c = cv.getContext('2d'); this.img = img; this.d = data; this.o = o; this.S = cv.width / W; this.cache = new Map(); this.hits = [];
    this.low = document.createElement('canvas'); this.low.width = W; this.low.height = H; this.lc = this.low.getContext('2d'); this.ld = this.lc.createImageData(W, H); this.l32 = new Uint32Array(this.ld.data.buffer);
    this.rm = matchMedia('(prefers-reduced-motion: reduce)'); this.t = 0; this.reset();
  }
  reset() {
    const save = { knight: [14, 3, 1], axe: [13, 2, 0], blade: [14, 4, 2], bow: [12, 2, 0], mage: [13, 3, 1], hook: [15, 3, 1], necro: [9, 0, 1], tink: [8, 0, 0], heal: [10, 1, 2], luck: null };
    this.heroes = this.d.heroes.map(h => ({ ...h, own: !!save[h.id], rank: (save[h.id] || [1])[0], star: (save[h.id] || [0, 0])[1], souls: (save[h.id] || [0, 0, 0])[2] }));
    this.team = ['knight', 'axe', 'blade', 'bow', 'mage']; this.gold = 48200; this.book = 86; this.dia = 3270; this.key = 12; this.pity = 7;
    this.med = { Tanker: 12, Attacker: 34, Support: 22 }; this.filter = 'All'; this.sel = 'blade'; this.form = 1; this.skill = 0; this.inId = 'hook'; this.outSlot = 4; this.ev = {}; this.go(this.o.screen || 'roster');
  }
  h(id) { return this.heroes.find(h => h.id === id); }
  go(s) { this.screen = s; this.t0 = this.t; this.ev = {}; this.toastT = -9; if (s === 'pull') this.startPull(this.o.tier || 'gold'); if (s === 'multi') this.startMulti(); }
  toast(m) { this.toastM = m; this.toastT = this.t; }

  // ---------- primitives (all in pixel units) ----------
  rect(x, y, w, h, c, a = 1) { const g = this.c; g.globalAlpha = a; g.fillStyle = c; g.fillRect(R(x), R(y), R(w), R(h)); g.globalAlpha = 1; }
  spr(n, x, y, o = {}) {
    const f = this.d.f[n]; if (!f) return; const g = this.c, k = o.k || 1, src = o.tint ? this.tinted(n, o.tint) : this.img; const sx = o.tint ? 0 : f[0], sy = o.tint ? 0 : f[1];
    g.globalAlpha = o.a ?? 1; if (o.add) g.globalCompositeOperation = 'lighter';
    const kx = o.kx ?? k, ky = o.ky ?? k; g.drawImage(src, sx, sy, f[2], f[3], R(x + f[4] * kx), R(y + f[5] * ky), R(f[2] * kx), R(f[3] * ky)); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  }
  tinted(n, col) {
    const key = n + col; let c = this.cache.get(key); if (c) return c; const f = this.d.f[n]; c = document.createElement('canvas'); c.width = f[2]; c.height = f[3];
    const g = c.getContext('2d'); g.drawImage(this.img, f[0], f[1], f[2], f[3], 0, 0, f[2], f[3]); g.globalCompositeOperation = 'source-in'; g.fillStyle = col; g.fillRect(0, 0, f[2], f[3]); this.cache.set(key, c); return c;
  }
  mid(n, x, y, o = {}) { const f = this.d.f[n], k = o.k || 1; this.spr(n, x - f[6] * (o.kx ?? k) / 2, y - f[7] * (o.ky ?? k) / 2, o); }
  nine(n, x, y, w, h, b = 9, a = 1) {
    const f = this.d.f[n], g = this.c; x = R(x); y = R(y); w = R(w); h = R(h); g.globalAlpha = a;
    const X = [0, b, f[2] - b], Y = [0, b, f[3] - b], wS = [b, f[2] - 2 * b, b], hS = [b, f[3] - 2 * b, b], DX = [x, x + b, x + w - b], DY = [y, y + b, y + h - b], wD = [b, w - 2 * b, b], hD = [b, h - 2 * b, b];
    for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) g.drawImage(this.img, f[0] + X[i], f[1] + Y[j], wS[i], hS[j], DX[i], DY[j], wD[i], hD[j]); g.globalAlpha = 1;
  }
  ell(cx, cy, rx, ry, c, a = 1) { const g = this.c; g.globalAlpha = a; g.fillStyle = c; for (let y = -ry; y < ry; y++) { const w = R(rx * Math.sqrt(1 - ((y + .5) / ry) ** 2)); g.fillRect(R(cx - w), R(cy + y), w * 2, 1); } g.globalAlpha = 1; }
  text(s, x, y, z, col = P.cream, o = {}) {
    s = String(s); const S = this.S, px = R(z * S), key = s + '|' + px + col + (o.out ? o.outc || 1 : 0) + (o.b ? 1 : 0); let c = this.cache.get(key);
    if (!c) {
      const pad = R(2 * S), g0 = this.c; g0.save(); g0.setTransform(1, 0, 0, 1, 0, 0); g0.font = px + 'px Pixelta, serif'; const w = Math.ceil(g0.measureText(s).width); g0.restore();
      c = document.createElement('canvas'); c.width = w + pad * 2; c.height = R(px * 1.3) + pad * 2; const g = c.getContext('2d'); g.font = px + 'px Pixelta, serif'; g.textBaseline = 'alphabetic'; const by = pad + px, u = Math.max(1, R(S * (z > 15 ? 1 : .67)));
      if (o.out) { g.fillStyle = o.outc || P.ink; for (let i = -1; i <= 1; i++) for (let j = -1; j <= 2; j++) g.fillText(s, pad + i * u, by + j * u); }
      g.fillStyle = col; g.fillText(s, pad, by); if (o.b) g.fillText(s, pad + 1, by); c.tw = w / S; c.pad = pad / S; c.by = by / S; if (this.cache.size > 1600) this.cache.clear(); this.cache.set(key, c);
    }
    const g = this.c, k = o.k || 1, al = o.al || 'l', tx = al === 'c' ? x - c.tw * k / 2 : al === 'r' ? x - c.tw * k : x; g.globalAlpha = o.a ?? 1;
    g.imageSmoothingEnabled = k !== 1; g.drawImage(c, R((tx - c.pad * k) * S) / S, R((y - c.by * k) * S) / S, c.width / S * k, c.height / S * k); g.imageSmoothingEnabled = false; g.globalAlpha = 1; return c.tw * k;
  }
  wrap(s, x, y, w, z, col, lh, max = 9) { const g = this.c; g.save(); g.font = z + 'px Pixelta, serif'; const L = []; let l = ''; for (const k of s.split(' ')) { const n = l ? l + ' ' + k : k; if (g.measureText(n).width > w && l) { L.push(l); l = k; } else l = n; } L.push(l); g.restore(); L.slice(0, max).forEach((q, i) => this.text(q, x, y + i * lh, z, col)); return L.length; }
  hit(x, y, w, h, fn) { this.hits.push([x, y, w, h, fn]); }
  btn(sprite, x, y, w, h, fn) { const d = this.down && this.inside(this.down, x, y, w, h) ? 1 : 0; this.nine(sprite, x, y + d, w, h, 8); if (fn) this.hit(x, y, w, h, fn); return d; }
  inside(p, x, y, w, h) { return p.x >= x && p.y >= y && p.x < x + w && p.y < y + h; }
  fx(k, x, y, t, o = {}) { const m = this.d.fx[k]; let i = F(t * m.fps * (o.sp || 1)); if (t < 0) return; if (m.loop || o.loop) i %= m.n; else if (i >= m.n) return; const s = o.k || 1; this.spr(`fx/${k}/${i}`, x - m.px * s, y - m.py * s, o); }
  /** rotating rays, drawn on the low-res layer with hard ramp steps and a dithered rim */
  rays(cx, cy, cols, n, rot, rad, o = {}) {
    const { a, r } = polar(), px = this.l32, pal = cols.map(h => { const [q, w, e] = hexRgb(h); return (255 << 24 | e << 16 | w << 8 | q) >>> 0; }), dx = 360 - R(cx), dy = 640 - R(cy), y1 = o.y1 || H, inn = o.inner || 0;
    for (let y = o.y0 || 0; y < y1; y++) { let k = (y + dy) * 720 + dx, m = y * W; for (let x = 0; x < W; x++, k++, m++) { const d = r[k] / rad + (BAYER[(y & 3) * 4 + (x & 3)] - .5) * .22; let v = ((a[k] + rot) * n) % 1; if (v < 0) v += 1; const on = v < .5; let i = d < .3 ? 3 : d < .58 ? 2 : d < .95 ? 1 : 0; if (on) i++; px[m] = r[k] < inn ? 0 : pal[Math.min(i, pal.length - 1)]; } }
    this.lc.putImageData(this.ld, 0, 0); this.c.globalAlpha = o.a ?? 1; this.c.drawImage(this.low, 0, o.y0 || 0, W, y1 - (o.y0 || 0), 0, o.y0 || 0, W, y1 - (o.y0 || 0)); this.c.globalAlpha = 1;
  }
  hero(id, f, x, y, o = {}) { // idle sprite, feet at (x, y)
    const key = id + '_f' + f, s = this.d.icon[key], k = o.k || 1, fr = F(this.t * 7 + (o.ph || 0)) % 6; this.ell(x, y - 1, 15 * k, 4 * k, '#0c1022', .38); this.spr(`u/${key}/${fr}`, x - s * k / 2, y - s * k + (o.dy || 0), o);
  }
  big(id, f, x, y, o = {}) { // 88 px showcase cut, breathing: the upper body dips a pixel
    const n = `hi/${id}_${f}`, q = this.d.f[n], k = 2, g = this.c, br = o.still ? 0 : [0, 0, 1, 1, 1, 0][F(this.t * 5) % 6], src = o.tint ? this.tinted(n, o.tint) : this.img, ox = o.tint ? 0 : q[0], oy = o.tint ? 0 : q[1], cut = F(q[3] * .72); const X = R(x - q[2] * k / 2), Y = R(y - q[3] * k + (o.dy || 0));
    g.globalAlpha = o.a ?? 1; g.drawImage(src, ox, oy + cut, q[2], q[3] - cut, X, Y + cut * k, q[2] * k, (q[3] - cut) * k); g.drawImage(src, ox, oy, q[2], cut, X, Y + br * k, q[2] * k, cut * k); g.globalAlpha = 1;
  }
  stars(x, y, n, o = {}) { const tier = n <= 0 ? 0 : Math.min(2, F((n - 1) / 5)), fill = n <= 0 ? 0 : n - tier * 5, ic = ['s/star_silver', 's/star_gold', 's/star_plat'][tier], st = o.st || 11; for (let i = 0; i < 5; i++) { if (i < fill) this.mid(ic, x + i * st, y); else this.mid('s/star_silver', x + i * st, y, { tint: '#39436a' }); } }
  bar(x, y, w, h, v, c, hi) { this.rect(x, y, w, h, P.ink); this.rect(x + 1, y + 1, w - 2, h - 2, '#262e52'); const k = R((w - 2) * clamp(v)); if (k > 0) { this.rect(x + 1, y + 1, k, h - 2, c); this.rect(x + 1, y + 1, k, 1, hi || P.white, .55); } }
  chip(ic, s, x, y, z = 11, col = P.white) { this.mid('s/' + ic, x + 8, y); this.text(s, x + 18, y + z * .36, z, col, { out: 1 }); }

  // ---------- chrome ----------
  top(kind) {
    this.nine('ui/panel_dark', 0, 0, W, 44, 10); const L = kind === 'up' ? [['gold', num(this.gold)], ['token_upgrade', this.book], ['medal_' + this.h(this.sel).role.toLowerCase(), this.med[this.h(this.sel).role]]] : kind === 'sm' ? [['key_summon', this.key], ['diamond', num(this.dia)], ['soul', '']].slice(0, 2) : [['energy', '25/30'], ['gold', num(this.gold)], ['diamond', num(this.dia)]];
    const n = L.length, w = F(300 / n); L.forEach(([ic, v], i) => { this.nine('ui/panel_inset', 8 + i * w, 8, w - 4, 28, 8); this.chip(ic, v, 14 + i * w, 22, 13); }); this.btn('ui/btn_grey', 312, 8, 40, 28, () => this.toast('Settings')); this.mid('s/gear', 332, 21);
  }
  nav(on) {
    const T = [['bag', 'Summon', 'summon'], ['helmet', 'Heroes', 'roster'], ['swords', 'Campaign', ''], ['scroll', 'Quests', '']]; this.rect(0, 576, W, 64, P.ink);
    T.forEach(([ic, s, go], i) => { const a = i === on; this.nine(a ? 'ui/tab_on' : 'ui/tab_off', i * 90, a ? 576 : 580, 90, 64, 8); this.mid('i/' + ic, i * 90 + 45, a ? 598 : 602); this.text(s, i * 90 + 45, 632, 12, a ? P.yel : P.cream, { al: 'c', out: 1 }); this.hit(i * 90, 578, 90, 62, () => go ? this.go(go) : this.toast('Not part of this concept')); });
  }
  camp(dim) {
    const t = this.t; this.spr('bg_home', 0, -284); const fl = .10 + .05 * Math.sin(t * 9) + .03 * Math.sin(t * 23); for (const [r, a] of [[120, .5], [84, .8], [52, 1]]) this.ell(180, 258, r, R(r * .45), '#ffb44a', fl * a);
    for (let i = 0; i < 12; i++) { const p = (t * .35 + rnd(i)) % 1; this.rect(180 + (rnd(i + 20) - .5) * 26 + Math.sin(t * 2 + i) * 5 * p, 250 - p * 90, p < .4 ? 2 : 1, p < .4 ? 2 : 1, p < .3 ? '#fff1b8' : p < .65 ? P.gold : P.org, 1 - p); } if (dim) this.rect(0, 44, W, 534, P.ink, dim);
  }

  // ---------- 1. roster ----------
  roster() {
    if (this.o.top !== '') return this.rosterNew();
    const t = this.t - this.t0; this.camp(); this.top();
    const slots = [[180, 196], [112, 216], [248, 216], [54, 256], [306, 256]];
    [0, 1, 2, 3, 4].forEach(i => { const id = this.team[i], h = this.h(id), [x, y] = slots[i], fall = 1 - outCubic(seg(t, i * .07, .3 + i * .07)); this.hero(id, 1, x, y, { ph: i * 2, dy: -R(fall * 60), a: clamp(1.6 - fall * 1.6) }); this.nine('ui/tooltip', x - 21, y + 3, 42, 16, 6); this.mid('s/' + ROLE[h.role], x - 13, y + 11); this.text(h.rank, x + 7, y + 15, 11, P.yel, { al: 'c', out: 1 }); this.hit(x - 26, y - 52, 52, 70, () => this.open(id)); });
    this.nine('ui/panel_wood', 6, 49, 116, 28, 10); this.text('YOUR TEAM', 64, 68, 14, P.yel, { al: 'c', out: 1 });
    this.nine('ui/panel_dark', 238, 49, 116, 28, 10); this.mid('s/swords', 254, 63); this.text('Power ' + R(this.team.reduce((s, i) => s + power(this.h(i)), 0) / 5), 266, 67, 12, P.cream, { out: 1 });
    this.grid(284, 'roster'); this.nav(1);
  }
  grid(y, mode) {
    this.rect(0, y, W, 578 - y, P.ink); this.nine('ui/panel_dark', 2, y, 356, 578 - y, 10); const tabs = [['All', null], ['Tanker', 'role_tanker'], ['Attacker', 'role_attacker'], ['Support', 'role_support']]; let x = 10;
    for (const [k, ic] of tabs) { const w = ic ? 34 : 44; this.btn(this.filter === k ? 'ui/btn_yellow' : 'ui/btn_grey', x, y + 7, w, 26, () => { this.filter = k; }); if (ic) this.mid('s/' + ic, x + w / 2, y + 19); else this.text('All', x + w / 2, y + 24, 13, P.white, { al: 'c', out: 1 }); x += w + 4; }
    if (mode === 'roster') { this.btn('ui/btn_blue', 254, y + 7, 96, 26, () => { this.inId = this.heroes.find(h => h.own && !this.team.includes(h.id)).id; this.go('team'); }); this.text('CHANGE TEAM', 302, y + 24, 12, P.white, { al: 'c', out: 1 }); } else this.text('Pick who comes in', 350, y + 24, 12, P.cream, { al: 'r', out: 1 });
    const list = this.heroes.filter(h => this.filter === 'All' || h.role === this.filter).sort((a, b) => (b.own - a.own) || (this.team.includes(b.id) - this.team.includes(a.id)));
    const cw = 68, ch = F((578 - y - 40 - 8) / 2) - 1; list.forEach((h, i) => this.card(h, 9 + (i % 5) * 69, y + 38 + F(i / 5) * (ch + 1), cw - 2, ch - 1, mode));
  }
  card(h, x, y, w, ch, mode) {
    const inT = this.team.indexOf(h.id), pick = mode === 'team' && this.inId === h.id; if (pick) this.rect(x - 1, y - 1, w + 2, ch + 2, P.white, .6 + .4 * Math.sin(this.t * 6)); this.nine(h.own ? FRAME[h.role] : 'ui/panel_dark', x, y, w, ch, 10);
    const cx = x + w / 2; if (!h.own) { this.spr(`face/${h.id}_f1`, cx - 24, y + 7, { tint: '#10142a' }); this.mid('i/lock', cx, y + 34); this.text(h.name, cx, y + 68, 12, P.grey, { al: 'c', out: 1 }); this.text('Clear', cx, y + 86, 11, P.yel, { al: 'c', out: 1 }); this.text('Camp ' + h.unlock, cx, y + 99, 11, P.yel, { al: 'c', out: 1 }); this.hit(x, y, w, ch, () => this.toast(`${h.name} joins after Camp ${h.unlock}`)); return; }
    this.rect(x + 7, y + 7, w - 14, 48, TINT[h.id], .38); this.rect(x + 7, y + 38, w - 14, 17, TINT[h.id], .3); this.spr(`face/${h.id}_f1`, cx - 24, y + 7); this.rect(x + 7, y + 55, w - 14, 1, P.ink);
    this.text(h.name, cx, y + 68, 12.5, P.white, { al: 'c', out: 1 }); this.text('Rank ' + h.rank, cx, y + 81, 11, P.yel, { al: 'c', out: 1 }); this.stars(cx - 20, y + 91, h.star, { st: 10 });
    const need = SOUL[h.star + 1] || 0, md = MEDAL[h.star + 1], pv = need ? h.souls / need : this.med[h.role] / md; if (ch > 112) { this.bar(x + 17, y + 102, w - 26, 8, pv, pv >= 1 ? P.grn : need ? P.cyan : P.gold); this.mid(need ? 's/soul' : 's/medal_' + h.role.toLowerCase(), x + 13, y + 105); }
    this.nine('ui/tooltip', x + 3, y + 3, 18, 18, 6); this.mid('s/' + ROLE[h.role], x + 12, y + 12, {}); if (inT >= 0) { this.nine('ui/btn_green', x + w - 19, y + 3, 17, 17, 6); this.text(inT + 1, x + w - 10.5, y + 15, 11, P.white, { al: 'c', out: 1 }); }
    if (mode === 'roster' && this.canStar(h)) this.mid('s/arrow_up', x + w - 11, y + (inT >= 0 ? 32 : 12) + R(Math.sin(this.t * 5 + x)));
    if (mode === 'team' && inT >= 0) this.rect(x + 2, y + 2, w - 4, ch - 4, P.ink, .5);
    this.hit(x, y, w, ch, () => { if (mode === 'roster') this.open(h.id); else if (inT >= 0) { this.outSlot = inT; } else { this.inId = h.id; this.ev.pick = this.t; } });
  }
  canStar(h) { return h.souls >= SOUL[h.star + 1] && this.med[h.role] >= MEDAL[h.star + 1]; }
  open(id) { this.sel = id; this.form = 1; this.skill = 0; this.go('detail'); }

  // ---------- 1b. roster options: any top scene goes with any hero list ----------
  /** top: poster | panels | march, list: square | wide | tiles */
  rosterNew() {
    const top = this.o.top || 'panels', list = this.o.list || 'square', yb = { square: 272, wide: 254, tiles: 296 }[list]; this.sq = this.sq || this.team[0];
    this.c.save(); this.c.beginPath(); this.c.rect(0, 44, W, yb - 44); this.c.clip(); this[top](yb); this.c.restore(); this.top();
    this.rect(0, yb, W, 578 - yb, P.ink); this.nine('ui/panel_dark', 2, yb, 356, 578 - yb, 10); this.tabs(yb);
    const L = this.heroes.filter(h => this.filter === 'All' || h.role === this.filter).sort((a, b) => (b.own - a.own) || (this.team.includes(b.id) - this.team.includes(a.id))), y = yb + 37;
    if (list === 'square') this.squares(y); else if (list === 'wide') L.forEach((h, i) => this.cardWide(h, 7 + i % 2 * 174, y + F(i / 2) * 56, 172, 55)); else { L.forEach((h, i) => this.tile(h, 7 + i % 5 * 69.4, y + F(i / 5) * 69, 68, 68)); this.info(this.h(this.sq), y + 139); }
    this.nav(1);
  }
  tabs(y, mode) {
    let x = 9; for (const [k, ic] of [['All', null], ['Tanker', 'role_tanker'], ['Attacker', 'role_attacker'], ['Support', 'role_support']]) { const w = ic ? 36 : 46, d = this.btn(this.filter === k ? 'ui/btn_yellow' : 'ui/btn_grey', x, y + 7, w, 27, () => { this.filter = k; }); if (ic) this.mid('s/' + ic, x + w / 2, y + 19 + d); else this.text('All', x + w / 2, y + 25 + d, 15, P.white, { al: 'c', out: 1 }); x += w + 4; }
    if (mode === 'team') return this.text('Pick who comes in', 350, y + 25, 14, P.cream, { al: 'r', out: 1 });
    const d = this.btn('ui/btn_blue', 236, y + 7, 115, 27, () => { this.inId = this.heroes.find(h => h.own && !this.team.includes(h.id)).id; this.go('team'); }); this.text('CHANGE TEAM', 293.5, y + 25 + d, 14, P.white, { al: 'c', out: 1 });
  }
  teamPower() { return R(this.team.reduce((s, i) => s + power(this.h(i)), 0) / 5); }
  sign() { this.nine('ui/panel_wood', 6, 48, 112, 27, 10); this.text('YOUR TEAM', 62, 66.5, 14.5, P.yel, { al: 'c', out: 1 }); this.nine('ui/panel_dark', 242, 48, 112, 27, 10); this.mid('s/swords', 257, 61); this.text('Power', 268, 66, 13, P.cream, { out: 1 }); this.text(this.teamPower(), 346, 66.5, 15, P.yel, { al: 'r', out: 1 }); }
  /** posed sprite, feet at (x, y). kind: act128 | act92 | run */
  pose(kind, id, fr, x, y, o = {}) {
    const m = this.d.pose[`${kind}_${id}`], n = `${kind}_${id}/${fr}`, f = this.d.f[n], g = this.c, lx = o.flip ? -(f[4] + f[2] - m.px) : f[4] - m.px; x = R(x); y = R(y); g.save(); g.translate(x + (o.flip ? R(m.px * 0) : 0), y - m.py + f[5]); g.globalAlpha = o.a ?? 1; if (o.flip) g.scale(-1, 1);
    const at = o.flip ? f[4] - m.px : lx, dr = (src, sx, sy, a, b) => g.drawImage(src, sx, sy, f[2], f[3], at + a, b, f[2], f[3]);
    if (o.rim) { const s = this.tinted(n, o.rim); for (const [a, b] of [[-2, 0], [2, 0], [0, -2], [0, 2], [-1, -1], [1, -1], [-1, 1], [1, 1]]) dr(s, 0, 0, a, b); }
    if (o.tint) dr(this.tinted(n, o.tint), 0, 0, 0, 0); else dr(this.img, f[0], f[1], 0, 0); g.restore();
  }
  breath(i) { return [0, 0, 1, 2, 2, 1][F(this.t * 5 + i * 1.7) % 6]; }
  /** a glint on the weapon tip, each hero in turn */
  glint(kind, id, x, y, flip, i, n = 5) {
    const c = this.t % (n * .8) - i * .8; if (c < 0 || c > .5) return; const m = this.d.pose[`${kind}_${id}`], p = m.tip[0], X = R(x + (p[0] - m.px) * (flip ? -1 : 1)), Y = R(y - m.py + p[1]), r = R(Math.sin(c / .5 * Math.PI) * 9);
    this.rect(X - r, Y, r * 2 + 1, 1, P.white); this.rect(X, Y - r, 1, r * 2 + 1, P.white); const q = F(r / 3); this.rect(X - q, Y - q, q * 2 + 1, q * 2 + 1, '#fff1b8');
  }
  // --- top A: key art, the five in fighting poses round the leader
  poster(yb) {
    const t = this.t - this.t0, L = this.team; this.rays(180, yb - 84, ['#2b1b4d', '#4a2768', '#86386f', '#cf5a4a', '#f59a3c', '#ffd76e'], 13, this.t * .012, 250, { y0: 44, y1: yb });
    for (let i = 0; i < 26; i++) { const p = (this.t * (.12 + rnd(i) * .16) + rnd(i + 40)) % 1, s = rnd(i + 7) > .7 ? 2 : 1; this.rect(rnd(i + 80) * W + Math.sin(this.t * 1.4 + i) * 7, yb - 26 - p * 190, s, s, p < .5 ? '#fff1b8' : '#ffb45a', 1 - p); }
    for (let x = 0; x < W; x += 3) { const d = (x - 180) / 112, h = 34 + R(23 * Math.exp(-d * d)) + R(rnd(F(x / 9)) * 5 + rnd(x) * 2); this.rect(x, yb - h, 3, h, '#1a1230'); this.rect(x, yb - h, 3, 2, '#a8485a'); this.rect(x, yb - h + 2, 3, 2, '#4d2750'); }
    const S = [[1, 108, 52, 1, .05], [2, 250, 50, 0, .05], [3, 53, 28, 1, .15], [4, 314, 28, 0, .15]];
    for (const [i, x, up, fl, d] of S) { const id = L[i], e = 1 - outCubic(seg(t, d, d + .35)), X = x + (fl ? -1 : 1) * e * 190; this.pose('act92', id, this.breath(i), X, yb - up, { flip: fl, rim: '#2a1436' }); this.glint('act92', id, X, yb - up, fl, i); this.hit(x - 34, yb - up - 92, 68, 92, () => this.open(id)); }
    const e = outBack(seg(t, .3, .62)), ly = yb - 46 + (1 - e) * 170; this.ell(180, yb - 45, 46, 7, '#120b24', .6); this.pose('act128', L[0], this.breath(0), 176, ly, { rim: '#ffe9a8' }); this.glint('act128', L[0], 176, ly, 0, 0); this.hit(134, yb - 176, 90, 130, () => this.open(L[0]));
    if (t > .5 && t < .72) this.rect(0, 44, W, yb - 44, '#fff1b8', .5 - (t - .5) * 2.3);
    [3, 1, 0, 2, 4].forEach((i, k) => { const h = this.h(L[i]), x = k * 71 + 3; this.nine(i ? 'ui/tooltip' : 'ui/btn_yellow', x, yb - 25, 70, 22, 7); this.mid('s/' + ROLE[h.role], x + 11, yb - 14); this.text(h.name, x + 20, yb - 9.5, 13, P.white, { out: 1 }); this.text(h.rank, x + 66, yb - 9.5, 13, i ? P.yel : P.white, { al: 'r', out: 1 }); }); this.sign();
  }
  // --- top B: five slanted panels, the active one opens up
  panels(yb) {
    const t = this.t - this.t0, L = this.team, y0 = 74, y1 = yb - 2, H0 = y1 - y0, sl = 20, g = this.c; if (this.pt0 === undefined || this.t < this.pt0) { this.pt0 = this.t; this.pa = 2; this.pw = [0, 0, 1, 0, 0]; } if (this.t - this.pt0 > 2.6) { this.pt0 = this.t; this.pa = (this.pa + 1) % 5; } const dt = clamp(this.t - (this.ptl ?? this.t), 0, .1); this.ptl = this.t; this.pw = this.pw.map((v, i) => v + ((i === this.pa ? 1 : 0) - v) * Math.min(1, dt * 9));
    this.rect(0, 44, W, yb - 44, P.ink); const sum = this.pw.reduce((a, b) => a + b, 0), base = (W - sum * 46) / 5; let x = 0, late; const E = [];
    [3, 1, 0, 2, 4].forEach((i, k) => { const w = base + this.pw[k] * 46, id = L[i], h = this.h(id), v = this.pw[k], c = TINT[id], drop = (1 - outCubic(seg(t, k * .06, .32 + k * .06))) * (k % 2 ? -1 : 1) * 230, xa = x, xb = x + w;
      const pk = this.o.act ? 'act128' : 'idle128', fr = this.o.act ? this.breath(i) : F(this.t * 7 + i * 2) % 6, row = y => R(sl * (.5 - (y - y0) / H0)), ea = y => k ? R(xa) + row(y) + 2 : 0, eb = y => k < 4 ? R(xb) + row(y) - 2 : W; const clip = () => { const p = new Path2D(); for (let y = y0; y < y1; y += 2) p.rect(ea(y), y, eb(y) - ea(y), 2); return p; }; g.save(); g.translate(0, R(drop)); g.save(); g.clip(clip());
      this.rect(0, y0, W, H0, this.shade(c, -.45 + v * .3)); for (let q = -4; q < 16; q++) { const u = ((q * 26 + this.t * (14 + v * 50)) % 416) - 40; for (let y = y0; y < y1; y += 4) this.rect(xa + u - 40 + (y1 - y) * .5, y, 9, 4, this.shade(c, -.25 + v * .3)); }
      const cx = (xa + xb) / 2 + (k ? 0 : -3), fy = y1 - 27; this.pose(pk, id, fr, cx - v * 6, fy, { rim: v > .5 ? this.shade(c, .75) : undefined }); if (v < .9) this.rect(0, y0, W, H0, P.ink, .22 * (1 - v)); for (let y = 0; y < 44; y += 4) this.rect(0, y1 - 44 + y, W, 4, P.ink, .1 + y / 44 * .75); g.restore();
      if (v > .5) { g.save(); g.beginPath(); g.rect(0, y0 - 26, W, H0 + 26 - 40); g.clip(); this.glint(pk, id, cx - v * 6, fy, 0, 0, 3.25); g.restore(); }
      for (let y = y0; y < y1; y += 2) { this.rect(ea(y), y, 2, 2, v > .5 ? P.yel : this.shade(c, .35)); this.rect(eb(y) - 2, y, 2, 2, v > .5 ? P.gold : this.shade(c, .1)); } this.rect(ea(y0), y0, eb(y0) - ea(y0), 2, v > .5 ? P.yel : this.shade(c, .35)); this.rect(ea(y1 - 1), y1 - 2, eb(y1 - 1) - ea(y1 - 1), 2, v > .5 ? P.gold : this.shade(c, .1));
      const lab = () => { const tx = (ea(y1 - 12) + eb(y1 - 12)) / 2; this.text(h.name, tx, y1 - 19, 14 + v * 5, P.white, { al: 'c', out: 1 }); this.text('Rank ' + h.rank, tx, y1 - 5, 13, P.yel, { al: 'c', out: 1 }); this.nine('ui/tooltip', ea(y0) + 4, y0 + 4, 19, 19, 6); this.mid('s/' + ROLE[h.role], ea(y0) + 13, y0 + 13); }; if (v > .5 && !drop) { const m = R((v - .5) * 80); late = () => { g.save(); g.beginPath(); g.rect(ea(y0) - m, y0 - 26, eb(y0) - ea(y0) + m * 2, y1 - y0 - 18); g.clip(); this.pose(pk, id, fr, cx - v * 6, fy, { rim: this.shade(c, .75) }); g.restore(); lab(); }; } else lab(); g.restore(); E.push([xa, w, k, id]); x += w; });
    if (late) late(); E.forEach(([X, w, k, id]) => this.hit(X, y0, w, H0, () => { if (this.pa === k) this.open(id); else { this.pa = k; this.pt0 = this.t; } })); this.nine('ui/panel_wood', 2, 45, 356, 28, 10); this.text('YOUR TEAM', 16, 64, 15, P.yel, { out: 1 }); this.mid('s/swords', 262, 59); this.text('Power', 273, 64, 13.5, P.cream, { out: 1 }); this.text(this.teamPower(), 345, 64.5, 16, P.yel, { al: 'r', out: 1 });
  }
  // --- top C: the team runs down the road
  march(yb) {
    const T = this.t, t = T - this.t0, L = this.team, v = 74, hz = yb - 124, r2 = hz + 46; ['#4b4a7c', '#6d5590', '#a8648c', '#e08a72', '#f8bd74', '#ffe09a'].forEach((c, i) => this.rect(0, 44 + i * (hz - 44) / 6, W, (hz - 44) / 6 + 1, c));
    this.ell(262, hz - 26, 30, 30, '#ffe9a8', .5); this.ell(262, hz - 26, 23, 23, '#fff6d8'); for (let i = 0; i < 4; i++) { const x = ((i * 130 - T * (5 + i % 2 * 3)) % 520 + 520) % 520 - 90, y = 80 + i % 3 * 17; this.rect(x, y, 58, 5, '#f8d9b0', .75); this.rect(x + 12, y - 4, 30, 4, '#ffeccb', .75); this.rect(x - 9, y + 5, 40, 3, '#e8a98c', .6); }
    for (let x = 0; x < W; x += 3) { const u = x + T * 7, h = 30 + 15 * Math.sin(u * .021) + 9 * Math.sin(u * .047 + 2) + 4 * Math.sin(u * .13); this.rect(x, hz - h, 3, h + 6, '#8a5b8e'); this.rect(x, hz - h, 3, 2, '#c58a98'); const q = x + T * 14, k = 15 + 8 * Math.sin(q * .03 + 1) + 4 * Math.sin(q * .08); this.rect(x, hz - k, 3, k + 6, '#4f7a6a'); this.rect(x, hz - k, 3, 2, '#7fae7a'); }
    this.rect(0, hz + 8, W, yb - hz, '#6b9556'); const f = this.d.f.hedge, hw = f[2] - 4, off = (T * 34) % (hw * 2); for (let i = -1; i < 5; i++) { const x = R(i * hw - off + (off > hw * 2 ? hw * 2 : 0)); this.spr('hedge', x + (off > 0 ? hw : 0), hz - 20); }
    this.rect(0, r2, W, 58, '#c9ac77'); this.rect(0, r2, W, 2, '#8a6a48'); this.rect(0, r2 + 2, W, 3, '#b99a68'); this.rect(0, r2 + 54, W, 2, '#dcc18c'); this.rect(0, r2 + 56, W, 2, '#8a6a48');
    const sc = (i, n, sp) => { const w = W + 60; return ((rnd(i + n) * w - T * sp) % w + w) % w - 30; }; for (let i = 0; i < 22; i++) { const y = hz + 22 + rnd(i) * 20, x = sc(i, 5, v * .82); this.rect(x, y, 1, 4, '#4f7a42'); this.rect(x + 2, y - 2, 1, 6, '#86b266'); this.rect(x + 4, y + 1, 1, 3, '#4f7a42'); } for (let i = 0; i < 20; i++) { const y = r2 + 8 + rnd(i + 30) * 44, x = sc(i, 60, v), w = 3 + F(rnd(i + 90) * 6); this.rect(x, y, w, 2, '#a98a5c'); this.rect(x, y - 1, w - 1, 1, '#e3cb98'); }
    const S = [[3, 48, r2 + 14], [1, 138, r2 + 8], [2, 224, r2 + 12], [4, 94, r2 + 48], [0, 292, r2 + 40]]; const sel = L.indexOf(this.sq);
    for (const [i, x0, y] of S) { const id = L[i], h = this.h(id), x = x0 - (1 - outCubic(seg(t, .05 + (4 - i) * .04, .7))) * 380, on = i === sel, hp = on && this.ev.hop !== undefined ? seg(T - this.ev.hop, 0, .45) : 1, jy = hp < 1 ? Math.sin(hp * Math.PI) * 26 : 0, fr = F(T * 11 + i * 1.7) % 6; for (let k = 0; k < 4; k++) { const p = (T * 2.1 + k / 4 + i * .3) % 1; this.ell(x - 14 - p * 30, y - 2 - p * 9, 2 + p * 5, 2 + p * 3, '#efdcb0', .6 * (1 - p)); } this.ell(x + 2, y, 25, 6, '#2a1c2c', .35);
      this.pose('run', id, hp < 1 ? 1 : fr, x, y - jy, { rim: on ? '#ffe27a' : undefined }); this.hit(x - 36, y - 94, 72, 96, () => { if (this.sq === id) this.open(id); else { this.sq = id; this.ev.hop = this.t; } }); }
    for (const [i, x, y] of S) if (i === sel) { const h = this.h(L[i]), b = y - 116 + R(Math.sin(T * 5) * 1.5); if (t > .7) { this.nine('ui/tooltip', x - 34, b - 8, 72, 20, 7); this.text(h.name, x + 2, b + 6.5, 14, P.yel, { al: 'c', out: 1 }); this.rect(x - 1, b + 12, 6, 2, P.yel); this.rect(x + 1, b + 14, 2, 2, P.yel); } }
    for (let i = 0; i < 9; i++) { const p = ((T * .3 + rnd(i + 3)) % 1), x = W + 20 - p * 420, y = 90 + rnd(i) * (yb - 120) + Math.sin(T * 3 + i) * 8; this.rect(x, y, 3, 2, i % 2 ? '#e2744a' : '#f2b23a'); } for (let x = 0; x < W + 20; x += 7) { const X = x - T * v * 1.3 % 7, h = 5 + rnd(F((x + T * v * 1.3) / 7)) * 8; this.rect(X, yb - h, 4, h, '#3f6a44'); } this.sign();
  }
  // --- lists
  bust(h, x, y, w, ht, ox = 0, oy = 0) { const g = this.c, c = TINT[h.id]; this.rect(x, y, w, ht, this.shade(c, -.35)); this.rect(x, y + ht * .55, w, ht * .45, this.shade(c, -.52)); g.save(); g.beginPath(); g.rect(R(x), R(y), R(w), R(ht)); g.clip(); this.spr('bust/' + h.id, x + (w - 84) / 2 + ox, y + ht - 64 + oy, h.own ? {} : { tint: '#10142a' }); g.restore(); }
  badge(h, x, y) { const i = this.team.indexOf(h.id); if (i < 0) return; this.nine('ui/btn_green', x, y, 19, 19, 6); this.text(i + 1, x + 9.5, y + 14, 13.5, P.white, { al: 'c', out: 1 }); }
  prog(h) { const need = SOUL[h.star + 1] || 0, md = MEDAL[h.star + 1]; return need ? { ic: 's/soul', a: h.souls, b: need, c: P.cyan } : { ic: 's/medal_' + h.role.toLowerCase(), a: this.med[h.role], b: md, c: P.gold }; }
  squares(y, mode) { const slot = h => { const k = this.team.indexOf(h.id); return k < 0 ? 9 : k; }; const L = this.heroes.filter(h => this.filter === 'All' || h.role === this.filter).sort((a, b) => (b.own - a.own) || slot(a) - slot(b)); L.forEach((h, i) => this.cardSquare(h, 7 + i % 4 * 87, y + F(i / 4) * 87, 85, 86, mode)); }
  cardSquare(h, x, y, w, ch, mode) {
    const cx = x + w / 2, inT = this.team.indexOf(h.id), pick = mode === 'team' && this.inId === h.id; this.nine(h.own ? FRAME[h.role] : 'ui/panel_dark', x, y, w, ch, 10); this.bust(h, x + 6, y + 6, w - 12, 43, 0, 8); this.rect(x + 6, y + 49, w - 12, 1, P.ink);
    if (!h.own) { this.mid('i/lock', cx, y + 28); this.text(h.name, cx, y + 64, 15, P.grey, { al: 'c', out: 1 }); this.text('Clear Camp ' + h.unlock, cx, y + 78, 12.5, P.yel, { al: 'c', out: 1 }); return this.hit(x, y, w, ch, () => this.toast(`${h.name} joins after Camp ${h.unlock}`)); }
    this.nine('ui/tooltip', x + 3, y + 3, 19, 19, 6); this.mid('s/' + ROLE[h.role], x + 12, y + 12); this.badge(h, x + w - 21, y + 3); if (mode !== 'team' && this.canStar(h)) this.mid('s/arrow_up', x + w - 12, y + 38 + R(Math.sin(this.t * 5 + x)));
    this.text(h.name, cx, y + 64, 16, P.white, { al: 'c', out: 1 }); this.text('Rank ' + h.rank, x + 9, y + 79, 14, P.yel, { out: 1 }); const tr = h.star > 0 ? Math.min(2, F((h.star - 1) / 5)) : 0; this.mid('s/' + ['star_silver', 'star_gold', 'star_plat'][tr], x + w - 23, y + 74, h.star ? {} : { tint: '#59648f' }); this.text(h.star - tr * 5, x + w - 9, y + 79, 14, h.star ? P.white : P.grey, { al: 'r', out: 1 });
    const edge = c => { for (const [a, b, m, n] of [[0, 0, w, 3], [0, ch - 3, w, 3], [0, 0, 3, ch], [w - 3, 0, 3, ch]]) this.rect(x + a, y + b, m, n, c); }; if (pick) edge(F(this.t * 3) % 4 ? P.white : '#fff1b8');
    if (mode === 'team' && inT >= 0) { this.rect(x + 2, y + 2, w - 4, ch - 4, P.ink, .5); if (inT === this.outSlot) edge(P.pink); this.badge(h, x + w - 21, y + 3); }
    this.hit(x, y, w, ch, () => { if (mode !== 'team') this.open(h.id); else if (inT >= 0) this.outSlot = inT; else { this.inId = h.id; this.ev.pick = this.t; } });
  }
  cardWide(h, x, y, w, ch) {
    this.nine(h.own ? FRAME[h.role] : 'ui/panel_dark', x, y, w, ch, 10); this.bust(h, x + 6, y + 6, 58, ch - 12, -3, 11); this.rect(x + 64, y + 6, 1, ch - 12, P.ink); const X = x + 71;
    if (!h.own) { this.mid('i/lock', x + 35, y + 27); this.text(h.name, X, y + 24, 18, P.grey, { out: 1 }); this.text('Clear Camp ' + h.unlock, X, y + 41, 14, P.yel, { out: 1 }); return this.hit(x, y, w, ch, () => this.toast(`${h.name} joins after Camp ${h.unlock}`)); }
    this.nine('ui/tooltip', x + 3, y + 3, 19, 19, 6); this.mid('s/' + ROLE[h.role], x + 12, y + 12); this.badge(h, x + 46, y + ch - 23); this.text(h.name, X, y + 21, 17, P.white, { out: 1 }); { const q = this.text(h.rank, x + w - 9, y + 22, 18, P.yel, { al: 'r', out: 1 }); this.text('Rank', x + w - 12 - q, y + 21, 12, P.yel, { al: 'r', out: 1 }); }
    this.stars(X + 5, y + 30, h.star, { st: 13 }); const p = this.prog(h), can = this.canStar(h); this.bar(X + 8, y + 38, w - 87, 11, p.a / p.b, can ? P.grn : p.c); this.mid(p.ic, X + 5, y + 43); this.text(p.a + '/' + p.b, X + 8 + (w - 87) / 2 + 3, y + 48, 12, P.white, { al: 'c', out: 1 }); if (can) this.mid('s/arrow_up', x + w - 16, y + 31 + R(Math.sin(this.t * 5 + y))); this.hit(x, y, w, ch, () => this.open(h.id));
  }
  tile(h, x, y, w, ch) {
    x = R(x); const on = this.sq === h.id; this.nine(h.own ? FRAME[h.role] : 'ui/panel_dark', x, y, w, ch, 10); this.bust(h, x + 6, y + 6, w - 12, ch - 12, -3, 0); if (on) { for (const [a, b, c, d] of [[-1, -1, w + 2, 3], [-1, ch - 2, w + 2, 3], [-1, -1, 3, ch + 2], [w - 2, -1, 3, ch + 2]]) this.rect(x + a, y + b, c, d, P.white); }
    if (!h.own) { this.mid('i/lock', x + w / 2, y + 28); this.text('Camp ' + h.unlock, x + w / 2, y + 58, 13, P.yel, { al: 'c', out: 1 }); return this.hit(x, y, w, ch, () => this.toast(`${h.name} joins after Camp ${h.unlock}`)); }
    this.nine('ui/tooltip', x + 3, y + 3, 19, 19, 6); this.mid('s/' + ROLE[h.role], x + 12, y + 12); this.badge(h, x + w - 21, y + 3); if (this.canStar(h)) this.mid('s/arrow_up', x + 12, y + ch - 15 + R(Math.sin(this.t * 5 + x))); this.text(h.rank, x + w - 7, y + ch - 8, 19, P.yel, { al: 'r', out: 1 }); this.hit(x, y, w, ch, () => { if (on) return this.open(h.id); this.sq = h.id; this.ev.hop = this.t; });
  }
  infoHero(h, x, y, w, ht) { const g = this.c, c = TINT[h.id]; g.save(); g.beginPath(); g.rect(x, y, w, ht); g.clip(); this.rect(x, y, w, ht, this.shade(c, -.3)); for (let q = -2; q < 7; q++) for (let k = 0; k < ht; k += 4) this.rect(x + q * 22 + (ht - k) * .5 + (this.t * 10) % 22 - 22, y + k, 8, 4, this.shade(c, -.12)); this.pose('act128', h.id, this.breath(0), x + 34 + ({ blade: -12, hook: -5 }[h.id] || 0), y + ht - 12 + ({ knight: 54, bow: 54, mage: 52, heal: 58, tink: 54, axe: 48, blade: 54, hook: 64, necro: 58, luck: 54 })[h.id]); g.restore(); }
  info(h, y) {
    const ht = 576 - y; this.nine('ui/panel_wood', 5, y, 350, ht, 10); this.nine(FRAME[h.role], 10, y + 6, 88, ht - 12, 10); this.infoHero(h, 16, y + 12, 76, ht - 24); this.mid('i/' + ROLE[h.role], 114, y + 19); this.text(h.name, 130, y + 26, 21, P.yel, { out: 1 }); this.stars(284, y + 20, h.star, { st: 14 });
    const q = this.text('Rank ' + h.rank, 106, y + 47, 17, P.white, { out: 1 }); this.text('/' + CAP[h.star], 109 + q, y + 47, 13, P.cream, { out: 1 }); this.mid('s/swords', 262, y + 41); this.text('Power', 273, y + 46, 13.5, P.cream, { out: 1 }); this.text(power(h), 346, y + 47, 17, P.yel, { al: 'r', out: 1 });
    const inT = this.team.includes(h.id), by = y + ht - 40, a = this.btn('ui/btn_yellow', 104, by, 122, 34, () => this.open(h.id)); this.text('UPGRADE', 165, by + 23 + a, 18, P.white, { al: 'c', out: 1 }); if (this.canStar(h)) this.mid('s/arrow_up', 216, by + 9 + R(Math.sin(this.t * 5))); const b = this.btn(inT ? 'ui/btn_grey' : 'ui/btn_blue', 230, by, 120, 34, () => { if (inT) return this.toast('Already on the reels'); this.inId = h.id; this.go('team'); }); this.text(inT ? 'IN TEAM' : '+ TEAM', 290, by + 23 + b, 17, P.white, { al: 'c', out: 1 });
  }

  // ---------- 2. hero detail ----------
  pedestal(x, y, c, w = 78) { this.ell(x, y + 12, w + 4, 20, P.ink); this.ell(x, y + 11, w + 2, 18, '#3d4870'); this.ell(x, y + 5, w + 4, 20, P.ink); this.ell(x, y + 4, w + 2, 18, '#5b6687'); this.ell(x, y + 3, w, 16, '#8b96b8'); this.ell(x, y + 4, w - 7, 13, '#5b6687'); this.ell(x, y + 4, w - 9, 12, c); this.ell(x, y + 5, w - 16, 9, '#1d223c', .55); }
  shade(c, k) { const [r, g, b] = hexRgb(c), m = k < 0 ? [14, 16, 32] : [255, 241, 200], a = Math.abs(k); return '#' + [r, g, b].map((v, i) => R(v + (m[i] - v) * a).toString(16).padStart(2, '0')).join(''); }
  detail() {
    const t = this.t, h = this.h(this.sel), c = TINT[h.id], up = this.ev.up === undefined ? 99 : t - this.ev.up, su = this.ev.su === undefined ? 99 : t - this.ev.su, X = 206, Y = 252, heat = Math.max(1 - up / .8, 1 - su / 1.6, 0);
    this.rays(X, 170, [-.86, -.74, -.6, -.46, -.3].map(k => this.shade(c, k + heat * .35)), 14, t * .02, 250, { y0: 40, y1: 300 });
    for (let i = 0; i < 16; i++) { const p = (t * (.10 + rnd(i) * .1) + rnd(i + 9)) % 1; this.rect(66 + rnd(i + 3) * 284, 290 - p * 240, 1 + (i % 3 ? 0 : 1), 1 + (i % 3 ? 0 : 1), this.shade(c, .5), Math.sin(p * Math.PI) * .8); }
    this.pedestal(X, Y + 4, c); this.top('up');
    // evolution ladder
    for (let f = 1; f <= 4; f++) { const y = 49 + (f - 1) * 59, on = f === this.form; if (f < 4) { this.rect(30, y + 54, 4, 7, P.ink); this.rect(31, y + 54, 2, 7, P.yel); } this.nine(on ? 'ui/card_legendary' : 'ui/panel_inset', 4, y, 56, 55, 9); this.rect(10, y + 6, 44, 43, c, on ? .5 : .22); this.c.save(); this.c.beginPath(); this.c.rect(10, y + 6, 44, 43); this.c.clip(); this.spr(`face/${h.id}_f${f}`, 8, y + 5); this.c.restore(); this.text(f === 1 ? 'Lv 1' : 'Lv ' + (f - 1) * 5, 32, y + 51, 11, on ? P.yel : P.cream, { al: 'c', out: 1 }); this.hit(4, y, 56, 58, () => { this.form = f; this.ev.ff = t; }); }
    // the hero
    if (up < 2) this.fx('level_up', X, Y + 6, up, { k: 3 });
    if (su < 4) this.fx('summon_circle_gold', X, Y + 4, su * 1.6);
    const ff = this.ev.ff === undefined ? 9 : t - this.ev.ff, pop = ff < .25 ? -R(Math.sin(ff / .25 * Math.PI) * 8) : 0; this.big(h.id, this.form, X, Y + 6, { dy: pop });
    if (ff < .12) this.big(h.id, this.form, X, Y + 6, { tint: '#ffffff', dy: pop }); if (up < .16 || (su > .9 && su < 1.1)) this.big(h.id, this.form, X, Y + 6, { tint: '#ffffff' });
    if (ff < .8) this.fx('smoke_poof', X, Y - 10, ff, { k: 2, a: .8 }); if (up < 2) { this.fx('buff_up', X - 46, Y - 20, up * 1.1, { k: 2 }); this.fx('buff_up', X + 46, Y - 34, up * 1.1 - .15, { k: 2 }); this.text('RANK UP!', X, 104 - outCubic(seg(up, 0, .5)) * 16, 26, P.yel, { al: 'c', out: 1, k: outBack(seg(up, 0, .28)), a: 1 - seg(up, 1.2, 1.6) }); }
    if (su > 1 && su < 3) { this.fx('merge_burst', X, Y - 90, su - 1, { k: 2 }); this.text('STAR UP!', X, 96, 28, P.yel, { al: 'c', out: 1, k: outBack(seg(su, 1, 1.3)), a: 1 - seg(su, 2.3, 2.8) }); }
    const own = this.heroes.filter(q => q.own), ix = own.indexOf(h), sw = d => () => this.open(own[(ix + d + own.length) % own.length].id); this.btn('ui/btn_grey', 66, 150, 22, 30, sw(-1)); this.text('<', 77, 170, 15, P.white, { al: 'c', out: 1 }); this.btn('ui/btn_grey', 334, 150, 22, 30, sw(1)); this.text('>', 345, 170, 15, P.white, { al: 'c', out: 1 });
    this.btn('ui/btn_red', 326, 49, 28, 26, () => this.go('roster')); this.mid('s/close', 340, 61); const inT = this.team.includes(h.id); this.btn(inT ? 'ui/btn_green' : 'ui/btn_blue', 252, 49, 70, 26, () => { if (inT) { this.toast('Already on the reels'); return; } this.inId = h.id; this.go('team'); }); this.text(inT ? 'IN TEAM' : '+ TEAM', 287, 66, 12, P.white, { al: 'c', out: 1 });
    // name plate
    this.nine('ui/panel_wood', 2, 286, 356, 34, 10); this.mid('i/' + ROLE[h.role], 24, 302); const w = this.text(h.name, 44, 309, 19, P.yel, { out: 1 }); this.text(h.forms[this.form - 1], 52 + w, 308, 13, P.cream, { out: 1 }); this.stars(286, 302, h.star, { st: 14 });
    if (su > .4 && su < 1) { const p = inCubic(seg(su, .4, 1)), tr = h.star <= 5 ? h.star : (h.star - 1) % 5 + 1; const ex = 286 + (tr - 1) * 14; this.mid('i/star_gold', X + (ex - X) * p, 180 + (302 - 180) * p - Math.sin(p * Math.PI) * 60, { k: su < .7 ? 2 : 1 }); } if (su > 1) this.fx('hit_spark', 286 + ((h.star - 1) % 5) * 14, 302, su - 1);
    // body
    this.nine('ui/panel_dark', 2, 319, 356, 261, 10); const cap = CAP[h.star]; this.text('Rank ' + h.rank, 14, 340, 15, P.white, { out: 1 }); this.text('/' + cap, 76, 340, 12, P.grey, { out: 1 }); this.bar(100, 330, 130, 10, h.rank / cap, P.gold); this.chip('swords', 'Power ' + power(h), 244, 335, 12, P.cream);
    [['ATK', h.atk], ['HP', h.hp], ['ARMOR', h.amr]].forEach(([n, b], i) => { const x = 10 + i * 114, v = R(b * lm(h.rank) * sm(h.star)), g = R(b * lm(h.rank + 1) * sm(h.star)) - v, pr = R(b * lm(Math.max(1, h.rank - 1)) * sm(h.star)), sh = up < .5 ? R(pr + (v - pr) * outCubic(up / .5)) : v; this.nine('ui/panel_inset', x, 346, 112, 26, 8); this.text(n, x + 8, 363, 10.5, P.light); const q = this.text(sh, x + 44, 364, 14, up < .5 ? P.grn : P.white, { out: 1 }); this.text('+' + g, x + 48 + q, 363, 11.5, P.grn, { out: 1 }); });
    this.nine('ui/panel_inset', 10, 374, 340, 40, 8); this.text(h.trait, 20, 390, 13, P.cyan, { out: 1 }); this.wrap(h.tdesc, 20, 405, 326, 10.5, P.cream, 11, 1);
    for (let s = 0; s < 3; s++) { const x = 10 + s * 114; this.nine('ui/panel_inset', x, 416, 112, 58, 8); this.text('Lv ' + (s + 1) * 5, x + 12, 438, 11.5, P.yel, { out: 1 }); this.text('pick', x + 8, 453, 10, P.light); this.text('one', x + 8, 464, 10, P.light); for (let k = 0; k < 2; k++) { const id = s * 2 + k, sx = x + 32 + k * 39; if (id === this.skill) this.rect(sx - 2, 424, 41, 42, P.yel); this.spr('sk/' + h.sk[id].id, sx - 1, 425, { a: id === this.skill ? 1 : .82 }); this.hit(sx - 2, 420, 40, 50, () => { this.skill = id; }); } }
    const sk = h.sk[this.skill]; this.nine('ui/panel_inset', 10, 476, 340, 48, 8); const q = this.text(sk.name, 20, 491, 13, P.yel, { out: 1 }); this.text(sk.kind === 'Act' ? 'Active' : sk.kind === 'Pas' ? 'Passive' : 'Attack', 28 + q, 491, 11, sk.kind === 'Act' ? P.cyan : P.grn, { out: 1 }); this.wrap(sk.desc, 20, 504, 324, 10.5, P.cream, 11.5, 2);
    const g = Math.max(200, 1000 * (h.rank - 10)), b = Math.max(1, R(h.rank * h.rank / 28)), ok = this.gold >= g && this.book >= b && h.rank < cap, d1 = this.btn(ok ? 'ui/btn_green' : 'ui/btn_grey', 8, 526, 170, 48, () => { if (!ok) return this.toast('Not enough Gold or Books'); this.gold -= g; this.book -= b; h.rank++; this.ev.up = t; delete this.ev.su; }); this.text('RANK UP', 93, 546 + d1, 17, P.white, { al: 'c', out: 1 }); this.chip('gold', num(g), 36, 560 + d1, 12, this.gold >= g ? P.white : P.pink); this.chip('token_upgrade', b, 100, 560 + d1, 12, this.book >= b ? P.white : P.pink);
    const ns = SOUL[h.star + 1], nm = MEDAL[h.star + 1], can = this.canStar(h), d2 = this.btn(can ? 'ui/btn_yellow' : 'ui/btn_grey', 182, 526, 170, 48, () => { if (!can) return this.toast(h.souls < ns ? `Summon for ${ns - h.souls} more Souls` : 'Not enough Medals'); h.souls -= ns; this.med[h.role] -= nm; h.star++; this.ev.su = t; delete this.ev.up; }); this.text('STAR UP', 267, 546 + d2, 17, P.white, { al: 'c', out: 1 }); if (ns && nm) { this.chip('soul', h.souls + '/' + ns, 204, 560 + d2, 12); this.chip('medal_' + h.role.toLowerCase(), nm, 278, 560 + d2, 12); } else if (ns) this.chip('soul', h.souls + '/' + ns, 240, 560 + d2, 12, h.souls >= ns ? P.white : P.pink); else this.chip('medal_' + h.role.toLowerCase(), this.med[h.role] + '/' + nm, 232, 560 + d2, 12);
    this.nav(1); if (su > .95 && su < 1.12) this.rect(0, 0, W, H, '#fff1b8', .55);
  }

  // ---------- 3. team on the reels ----------
  teamEdit() {
    const t = this.t, sw = this.ev.sw === undefined ? 99 : t - this.ev.sw, a = this.h(this.inId), b = this.h(this.ev.old && sw < 1.1 ? this.ev.old : this.team[this.outSlot]); this.camp(.62); this.top();
    this.nine('ui/panel_wood', 2, 47, 356, 92, 10); this.text('ON THE REELS', 16, 65, 14, P.yel, { out: 1 }); this.text('Heroes are the slot symbols', 344, 65, 13, P.cream, { al: 'r', out: 1 });
    for (let i = 0; i < 5; i++) { const x = 14 + i * 67, on = i === this.outSlot, id = this.team[i]; this.rect(x - 2, 72, 66, 60, P.ink); this.rect(x - 1, 73, 64, 58, on ? P.yel : '#b8742a'); this.rect(x + 1, 75, 60, 54, '#efe0bb'); this.rect(x + 1, 75, 60, 4, '#b59c74'); this.rect(x + 1, 125, 60, 4, '#c9b288'); const g = this.c; g.save(); g.beginPath(); g.rect(x + 1, 75, 60, 54); g.clip();
      if (on && sw < .9) { const p = outCubic(sw / .9), off = (1 - p) * 560; for (let k = 0; k < 10; k++) { const y = 78 + k * -56 + off; if (y > 10 && y < 140) { const who = k === 0 ? this.team[i] : this.heroes[(k * 3 + i) % 9].id; this.spr(`face/${who}_f1`, x + 7, y); if (sw < .5) this.spr(`face/${who}_f1`, x + 7, y - 12, { a: .4 }); } } } else this.spr(`face/${id}_f1`, x + 7, 78); g.restore();
      if (on && sw > .85 && sw < 1.6) { this.rect(x + 1, 75, 60, 54, '#ffffff', 1 - seg(sw, .85, 1.1)); this.fx('merge_burst', x + 31, 102, sw - .85); } this.mid('s/' + ROLE[this.h(id).role], x + 8, 82); this.text(this.h(id).rank, x + 56, 128, 12, P.yel, { al: 'r', out: 1 }); if (on) this.mid('ui/slot_arrow', x + 31, 138 + R(Math.sin(t * 6) * 1.5)); this.hit(x, 72, 62, 62, () => { this.outSlot = i; delete this.ev.sw; }); }
    // the trade
    this.nine('ui/panel_dark', 2, 141, 356, 131, 10); for (const [h, x, lab, c, dir] of [[a, 62, 'COMES IN', P.grn, 1], [b, 298, 'RESTS', P.pink, -1]]) { const go = sw < .9 ? 0 : 0; this.nine(FRAME[h.role], x - 52, 147, 104, 100, 10); this.rect(x - 44, 155, 88, 84, TINT[h.id], .32); this.ell(x, 232, 32, 6, TINT[h.id], .7); this.hero(h.id, 1, x, 232, { dy: go }); this.text(lab, x, 168, 13, c, { al: 'c', out: 1 }); this.text(h.name, x, 263, 16, P.white, { al: 'c', out: 1 }); }
    const rows = [['Power', power(a), power(b)], ['ATK', R(a.atk * lm(a.rank) * sm(a.star)), R(b.atk * lm(b.rank) * sm(b.star))], ['HP', R(a.hp * lm(a.rank) * sm(a.star)), R(b.hp * lm(b.rank) * sm(b.star))], ['ARMOR', R(a.amr * lm(a.rank) * sm(a.star)), R(b.amr * lm(b.rank) * sm(b.star))]];
    rows.forEach(([n, u, v], i) => { const y = 161 + i * 18; this.rect(120, y - 10, 120, 17, '#262e52', i % 2 ? .4 : .9); this.text(n, 180, y + 3, 12, P.light, { al: 'c', out: 1 }); this.text(u, 123, y + 3.5, 14, u >= v ? P.grn : P.pink, { out: 1 }); this.text(v, 237, y + 3.5, 14, P.cream, { al: 'r', out: 1 }); });
    const inT = this.team.includes(this.inId), d = this.btn(inT ? 'ui/btn_grey' : 'ui/btn_green', 122, 231, 116, 34, () => { if (inT || (sw < 1.1)) return; this.ev.old = this.team[this.outSlot]; const o = this.ev.old; this.team[this.outSlot] = this.inId; this.ev.sw = t; this.ev.after = o; }); this.text(inT ? 'ON THE TEAM' : 'SWAP', 180, 254 + d, inT ? 14 : 19, P.white, { al: 'c', out: 1 });
    if (sw > 1.6 && this.ev.after) { this.inId = this.ev.after; delete this.ev.after; delete this.ev.sw; }
    this.rect(0, 272, W, 306, P.ink); this.nine('ui/panel_dark', 2, 272, 356, 306, 10); this.tabs(272, 'team'); this.squares(309, 'team'); this.btn('ui/btn_red', 328, 143, 26, 24, () => this.go('roster')); this.mid('s/close', 341, 154); this.nav(1);
  }

  // ---------- 4. the machine ----------
  tent(o = {}) {
    const t = this.t, dy = o.dy || 0, g = this.c; for (let x = 0; x < W; x += 30) { const k = (x / 30) % 2, c = k ? ['#51264f', '#63305a', '#3f1d42'] : ['#2c2350', '#362c60', '#221a40']; this.rect(x, 40, 30, 392 + dy, c[0]); this.rect(x, 40, 5, 392 + dy, c[2]); this.rect(x + 15, 40, 8, 392 + dy, c[1]); }
    g.save(); g.translate(0, dy); this.rect(0, 420, W, 240, P.ink); for (let i = 0; i < 12; i++) { this.rect(0, 422 + i * 18, W, 17, i % 2 ? '#5e3a35' : '#6b4238'); this.rect(0, 422 + i * 18, W, 2, '#8a5a45'); for (let j = 0; j < 4; j++) this.rect((j * 97 + i * 53) % W, 424 + i * 18, 1, 15, '#3f2629'); } this.rect(0, 418, W, 4, P.ink); for (let y = 0; y < 220; y++) { const w = 88 + y * .42; this.rect(168 - w, 424 + y, w * 2, 1, '#7a2738'); this.rect(168 - w, 424 + y, 5, 1, P.gold); this.rect(168 + w - 5, 424 + y, 5, 1, P.gold); this.rect(168 - w + 8, 424 + y, w * 2 - 16, 1, y % 28 < 3 ? '#8c2f3d' : '#a93a42'); }
    this.ell(168, 424, 170, 24, '#ffb44a', .10); this.ell(168, 420, 134, 12, '#0c1022', .5); g.restore();
    for (let i = 0; i < 7; i++) { const x = i * 60 - 30; this.c.fillStyle = P.ink; const c = i % 2 ? P.gold : '#b93f45', y = 40; this.rect(x, y, 60, 14, P.ink); this.ell(x + 30, y + 14, 30, 13, P.ink); this.rect(x + 1, y, 58, 13, c); this.ell(x + 30, y + 13, 29, 12, c); this.rect(x + 1, y, 58, 3, i % 2 ? '#b8742a' : '#7a2738'); }
    for (let i = 0; i < 13; i++) { const x = 6 + i * 29, y = 72 + R(Math.sin(i / 12 * Math.PI * 3) ** 2 * 7), on = (F(t * 3) + i) % 3 !== 0; this.rect(x - 1, y - 4, 3, 3, P.ink); if (on) this.ell(x + .5, y + 1, 8, 8, '#ffd76e', .13); this.ell(x + .5, y + 1, 3, 3, on ? '#fff1b8' : '#b8742a'); }
  }
  /** T: seconds since the lever was pulled, or -1 when idle */
  machine(X, Y, T, tier, hero, o = {}) {
    const t = this.t, tm = this.times(tier), spin = T >= .55 && T < tm.s3, win = T >= tm.s3, sh = win && T < tm.s3 + .35 ? R(Math.sin(T * 90) * 3 * (1 - (T - tm.s3) / .35)) : T > .35 && T < .5 ? 1 : 0; X += sh;
    const lv = T >= .38 && T < 1.15; this.spr(lv ? 'ui/slot_lever_down' : 'ui/slot_lever_up', X + 226, Y + 112); this.spr('machine', X, Y);
    const tc = TIER[tier].c, chase = T >= 0 ? F(t * 16) : F(t * 4); // lamps along the arch
    for (let i = 0; i < 15; i++) { const a = Math.PI + (i + .5) / 15 * Math.PI, lx = X + 118 + Math.cos(a) * 92, ly = Y + 100 + Math.sin(a) * 55; if (ly > Y + 84) continue; const on = win ? F(t * 10) % 2 : (i + chase) % 3 === 0; if (on) this.ell(lx, ly, 6, 6, win ? tc[4] : P.yel, .3); this.ell(lx, ly, 3, 3, P.ink); this.ell(lx, ly, 2, 2, on ? (win ? tc[5] : '#fff1b8') : '#7a4a1c'); }
    const big = win ? (tier === 'gold' ? 'JACKPOT' : TIER[tier].label) : 'JACKPOT'; this.text(big, X + 118, Y + 79, 20, win ? tc[5] : F(t * 2) % 2 && T < 0 ? '#fff1b8' : P.yel, { al: 'c', out: 1 });
    // reels
    const n = TIER[tier].souls === 4 ? 3 : TIER[tier].souls, strip = ['axe', 'mage', 'knight', 'bow', 'blade', 'hook', 'necro', 'tink', 'heal'], g = this.c;
    for (let r = 0; r < 3; r++) {
      const x = X + 38 + r * 54, y = Y + 111, stop = [tm.s1, tm.s2, tm.s3][r]; g.save(); g.beginPath(); g.rect(x, y, 52, 74); g.clip(); let off = 0, v = 0;
      if (T >= .5) { const q = Math.max(0, stop - T), slow = r === 2 && tier === 'gold'; off = slow ? 135 * q ** 1.75 : 640 * q ** 1.35; v = q > 0 ? (slow ? q * 120 : 700) : 0; if (T < .75) off *= 1; if (!q) off = -Math.sin(Math.min(1, (T - stop) / .22) * Math.PI) * 7; } else if (T < 0) off = 0;
      const hot = win && r < n; if (hot) this.rect(x, y, 52, 74, F(t * 8) % 2 ? tc[5] : tc[4]); else if (r === 2 && tier === 'gold' && T > tm.s2 && !win) this.rect(x, y, 52, 74, ['#efe0bb', '#ffd76e'][F(t * 6) % 2]);
      const i0 = F(off / 64); for (let k = i0 - 1; k <= i0 + 2; k++) { const yy = y + 13 - k * 64 + off; let id; if (k === 0 && T >= 0) id = r < n ? hero : strip[(r * 4 + 2 + strip.indexOf(hero)) % 9]; else id = T < 0 ? [['knight', 'blade', 'hook'], ['mage', 'blade', 'axe'], ['bow', 'blade', 'heal']][r][((k % 3) + 4) % 3] : strip[((k * 5 + r * 2) % 9 + 9) % 9]; const nm = `face/${id}_f1`; if (v > 260) { this.spr(nm, x + 2, yy - 14, { a: .3 }); this.spr(nm, x + 2, yy + 12, { a: .3 }); this.spr(nm, x + 2, yy, { a: .65 }); } else this.spr(nm, x + 2, yy); }
      if (win && r >= n) this.rect(x, y, 52, 74, P.ink, .5); this.rect(x, y, 52, 5, P.ink, .28); this.rect(x, y + 69, 52, 5, P.ink, .22); g.restore();
      if (T > stop && T < stop + .4) this.fx('hit_spark', x + 26, y + 40, T - stop);
    }
    // pity lamps
    for (let k = 0; k < 10; k++) { const lx = X + 46 + k * 16, ly = Y + 206, on = k < this.pity || (win && tier === 'gold'); if (on) { this.ell(lx + .5, ly + .5, 7, 7, P.yel, .22); this.ell(lx + .5, ly + .5, 4, 4, '#f2b23a'); this.rect(lx - 2, ly - 2, 2, 2, '#fff1b8'); } else if (k === 9) this.mid('s/star_gold', lx + .5, ly, { a: .75 }); }
    // mouth: idle glow, then the soul builds up
    const mx = X + 118, my = Y + 256, ch = T < 0 ? .25 + .1 * Math.sin(t * 2) : spin ? .4 + .4 * seg(T, .5, tm.s3) : win ? 1 : .3, mc = T > tm.s2 && !win && tier === 'gold' ? TIER[['blue', 'purple', 'gold'][Math.min(2, F((T - tm.s2) / .55))]].c : T < 0 ? TIER.purple.c : T < tm.s2 ? TIER.blue.c : tc; for (const [r, a] of [[32, .35], [23, .5], [13, .8]]) this.ell(mx, my + 8, r, R(r * .55), mc[3], a * ch); this.mid('i/soul', mx, my + R(Math.sin(t * 4)), { a: clamp(ch + .25), tint: win || T > tm.s2 ? mc[4] : undefined });
    // key goes in
    if (T >= 0 && T < .4) { const p = outCubic(seg(T, 0, .26)); this.mid('i/key_summon', X + 55, Y + 330 - p * 82, { a: 1 - seg(T, .3, .4) }); if (T > .24) this.fx('hit_spark', X + 55, Y + 248, T - .24); }
  }
  times(tier) { return tier === 'gold' ? { s1: 1.35, s2: 1.75, s3: 3.75 } : tier === 'purple' ? { s1: 1.35, s2: 1.75, s3: 2.35 } : { s1: 1.3, s2: 1.6, s3: 1.95 }; }
  summon() {
    this.tent(); this.top('sm'); this.machine(34, 82, -1, 'blue', 'blade'); this.pay(418); this.nav(0);
    this.btn('ui/btn_blue', 6, 508, 172, 66, () => this.startPull('blue', true)); this.text('SUMMON x1', 92, 535, 18, P.white, { al: 'c', out: 1 }); this.price(1, 92, 555); this.btn('ui/btn_yellow', 182, 508, 172, 66, () => { if (this.payFor(10)) { this.ev = {}; this.startMulti(true); } }); this.text('SUMMON x10', 268, 535, 18, P.white, { al: 'c', out: 1 }); this.price(10, 268, 555); this.nine('ui/btn_red', 296, 499, 58, 18, 7); this.text('JACKPOT', 325, 512, 10.5, P.yel, { al: 'c', out: 1 });
  }
  pay(y) {
    this.nine('ui/panel_dark', 2, y, 356, 88, 10); this.text(`Jackpot in ${10 - this.pity} summons`, 14, y + 18, 13, P.yel, { out: 1 }); this.text('Souls raise the stars of your heroes', 346, y + 18, 10.5, P.cream, { al: 'r', out: 1 });
    [['blue', 1, '1 Soul', '85%'], ['purple', 2, '2 Souls', '15%'], ['gold', 3, '4 Souls', 'every 10th']].forEach(([k, n, s, r], i) => { const x = 10 + i * 114; this.nine(TIER[k].card, x, y + 25, 112, 56, 10); for (let j = 0; j < 3; j++) { this.rect(x + 10 + j * 15, y + 34, 13, 15, P.ink); this.rect(x + 11 + j * 15, y + 35, 11, 13, j < n ? TIER[k].c[4] : '#3d4870'); if (j < n) this.mid('s/helmet', x + 16.5 + j * 15, y + 41, { tint: TIER[k].c[0], k: .7 }); } this.text(s, x + 60, y + 46, 12, P.white, { out: 1 }); this.text(r, x + 56, y + 68, 12, TIER[k].c[4], { al: 'c', out: 1 }); });
  }

  /** keys first, then 300 Diamonds for each missing key, as Meta.Summon does */
  cost(n) { const k = Math.min(n, this.key); return [k, 300 * (n - k)]; }
  payFor(n) { const [k, d] = this.cost(n); if (this.dia < d) { this.toast('Not enough Summon Keys or Diamonds'); return false; } this.key -= k; this.dia -= d; return true; }
  price(n, x, y) { const [k, d] = this.cost(n), bad = this.dia < d ? P.pink : P.white; if (k && d) { this.chip('key_summon', 'x' + k, x - 50, y, 14); this.chip('diamond', d, x + 2, y, 14, bad); } else if (k) this.chip('key_summon', 'x' + k, x - 20, y, 14); else this.chip('diamond', d, x - 26, y, 14, bad); }

  // ---------- 5. one pull ----------
  startPull(tier, real) {
    if (real) { if (!this.payFor(1)) return; this.pity++; tier = this.pity >= 10 ? 'gold' : Math.random() < .15 ? 'purple' : 'blue'; if (tier === 'gold') this.pity = 0; }
    const own = this.heroes.filter(h => h.own); this.pt = tier; this.ph = this.o.hero && !real ? this.o.hero : tier === 'gold' && !real ? 'blade' : own[F(Math.random() * own.length)].id; this.real = real; this.h(this.ph).souls += real ? TIER[tier].souls : 0; this.screen = 'pull'; this.t0 = this.t;
  }
  pull() {
    const T = this.o.freeze ?? this.t - this.t0, tier = this.pt, tm = this.times(tier), c = TIER[tier].c, R0 = tm.s3 + 1.15, g = this.c, reach = tier === 'gold' ? seg(T, tm.s2 + .15, tm.s2 + .5) * (1 - seg(T, tm.s3, tm.s3 + .2)) : 0;
    if (T < R0 + .1) {
      const z = 1 + .55 * outCubic(reach) + (reach ? .02 * Math.sin(T * 14) : 0); g.save(); g.translate(172, 282); g.scale(z, z); g.translate(-172 - 46 * outCubic(reach), -282); const dy = R(50 * outCubic(seg(T, 0, .35))); this.tent({ dy }); g.translate(0, dy); this.machine(34, 82, T, tier, this.ph);
      if (reach > 0) { const x = 34 + 38 + 108, y = 193, a = .72 * reach; this.rect(-60, -99, x + 60, H + 99, P.ink, a); this.rect(x + 52, -99, 260, H + 99, P.ink, a); this.rect(x, -99, 52, y + 99, P.ink, a); this.rect(x, y + 74, 52, H, P.ink, a); const k = TIER[['blue', 'purple', 'gold'][Math.min(2, F((T - tm.s2) / .62))]].c; for (let i = 0; i < 26; i++) { const p = (T * 1.6 + rnd(i)) % 1, s = i % 4, q = rnd(i + 40), d = p * 16; this.rect(s === 0 ? x - 3 - d : s === 1 ? x + 53 + d : x + q * 52, s === 2 ? y - 3 - d : s === 3 ? y + 76 + d : y + q * 74, 2, 2, k[p < .4 ? 5 : 3], 1 - p); } for (const w of [0, 1]) { this.rect(x - 3 + w, y - 3 + w, 58 - 2 * w, 1, k[4]); this.rect(x - 3 + w, y + 76 - w, 58 - 2 * w, 1, k[4]); this.rect(x - 3 + w, y - 3 + w, 1, 80 - 2 * w, k[4]); this.rect(x + 54 - w, y - 3 + w, 1, 80 - 2 * w, k[4]); } }
      g.restore(); g.save(); g.translate(0, 50); const u = T - tm.s3; if (u >= 0) {
        if (u < .1) this.rect(0, -50, W, H, c[5], .6); this.fx('merge_burst', 152, 232, u, { k: 3 }); if (tier === 'gold') { this.fx('coin_burst', 90, 330, u - .05, { k: 2 }); this.fx('coin_burst', 214, 330, u - .18, { k: 2 }); this.fx('confetti', 172, 250, u - .1, { k: 2 }); } else if (tier === 'purple') this.fx('star_fall', 160, 330, u, { k: 1 });
        // the soul leaps out of the mouth and swallows the screen
        const p = seg(u, .35, 1); if (p > 0) { const y = 338 - outCubic(p) * 110 + inCubic(p) * 60, rr = 12 + inCubic(p) * 420; this.ell(152 + 28 * p, y, R(rr * 1.25), R(rr * 1.25), c[3], .45); this.ell(152 + 28 * p, y, R(rr * 1.08), R(rr * 1.08), c[4], .8); this.ell(152 + 28 * p, y, R(rr), R(rr), c[5]); this.ell(152 + 28 * p, y, R(rr * .7), R(rr * .7), '#ffffff', 1 - seg(p, .6, 1)); for (let i = 0; i < 18; i++) { const a = rnd(i) * TAU, d = (1 - p) * (30 + rnd(i + 5) * 90); this.rect(152 + Math.cos(a) * d, y + Math.sin(a) * d, 2, 2, c[5]); } }
      } g.restore(); this.top('sm');
    }
    if (T >= R0) this.reveal(T - R0, tier, this.ph);
    if (T < R0 && T > .2) { this.btn('ui/btn_grey', 296, 604, 58, 28, () => { this.t0 = this.t - R0 - 1.9; }); this.text('SKIP', 325, 622, 13, P.white, { al: 'c', out: 1 }); }
    if (this.o.loop && !this.rm.matches && T > R0 + 5.2) { const s = ['blue', 'purple', 'gold']; if (this.o.cycle) this.o.tier = s[(s.indexOf(tier) + 1) % 3]; this.startPull(this.o.tier || tier); }
  }
  /** r: seconds since the whiteout. Circle 0 - 0.9, beam 1.0, hero 1.45, name 1.8, souls 2.1 */
  reveal(r, tier, id, done) {
    const c = TIER[tier].c, h = this.h(id), X = 180, Y = 384, f = TIER[tier].form, B = 1.0, L = 1.45, on = seg(r, L, L + .25), gold = tier === 'gold';
    const sh = r > L && r < L + .4 ? (1 - (r - L) / .4) * (gold ? 5 : 3) : 0, g = this.c; g.save(); g.translate(R(Math.sin(r * 95) * sh), R(Math.cos(r * 80) * sh)); const pre = gold ? TIER.purple.c : c; this.rect(-9, -9, W + 18, H + 18, on ? c[0] : pre[0]);
    this.rays(X, 270, on ? [c[0], c[1], c[1], c[2], gold ? c[3] : c[2]] : [P.ink, pre[0], pre[0], pre[0], pre[1]], gold ? 18 : 12, r * (gold ? .035 : .02), on ? 200 + on * 260 : 260);
    for (let i = 0; i < 34; i++) { const p = (r * (.25 + rnd(i) * .35) + rnd(i + 60)) % 1, z = i % 5 === 0 ? 3 : i % 2 + 1; this.rect(rnd(i + 11) * W, 620 - p * 600, z, z, c[3 + i % 3], Math.sin(p * Math.PI) * (on ? .9 : .4)); }
    if (gold && r > L) { this.fx('jackpot_pillar', X, Y + 6, (r - L) * .9 + .55, { k: 2, a: .55 }); }
    this.pedestal(X, Y, c[3], 96); this.fx('summon_circle_' + tier, X, Y + 2, r < 2.3 ? r * 1.57 : -1, { k: 1 }); if (r < B + .1) for (let i = 0; i < 24; i++) { const p = ((r * 1.3 + rnd(i)) % 1), a = rnd(i + 7) * TAU, d = (1 - p) * 170; this.rect(X + Math.cos(a) * d, Y - 90 + Math.sin(a) * d, 2, 2, c[4], p); }
    if (r >= B) { const w = r < L ? outCubic(seg(r, B, B + .16)) * 74 : 74 * (1 - outCubic(seg(r, L, L + .3))); if (w > 1) { this.rect(X - w - 8, 0, w * 2 + 16, Y + 2, c[3], .4); this.rect(X - w, 0, w * 2, Y + 4, c[4], .75); this.rect(X - w * .72, 0, w * 1.44, Y + 6, c[5]); this.ell(X, Y + 5, R(w * .9), R(w * .18) + 1, '#ffffff'); }
      const drop = (1 - outCubic(seg(r, B + .05, L))) * 90; if (r < L) this.big(id, f, X, Y + 6, { tint: pre[1], dy: -R(drop), still: 1 }); else { this.big(id, f, X, Y + 6, { dy: 0 }); const w2 = 1 - seg(r, L + .06, L + .3); if (w2 > 0) this.big(id, f, X, Y + 6, { tint: '#ffffff', a: w2 }); } }
    if (r > L) { const u = r - L; this.fx('merge_burst', X, Y - 80, u, { k: 3 }); const q = outCubic(seg(u, 0, .5)); if (q < 1) for (let k = 0; k < 2; k++) { const rr = 40 + q * 220 - k * 14; for (let i = 0; i < 90; i++) { const a = i / 90 * TAU; this.rect(X + Math.cos(a) * rr, Y + Math.sin(a) * rr * .26, 3 - k, 2, c[5], 1 - q); } }
      if (gold) { this.fx('jackpot_firework', 84, 150, u - .35, { k: 1 }); this.fx('jackpot_firework', 280, 120, u - .85, { k: 1 }); this.fx('jackpot_firework', 180, 96, u - 1.5, { k: 1 }); for (let i = 0; i < 30; i++) { const tt = u - .2 - rnd(i) * 2.6; if (tt < 0) continue; const p = tt * (190 + rnd(i + 3) * 120); if (p > 680) continue; const fr = F(tt * 12 + i) % 4; this.mid('s/gold', rnd(i + 30) * W, p - 20, { kx: [1, .7, .25, .7][fr], ky: 1 }); } } else if (tier === 'purple') this.fx('star_fall', X, Y, u - .1, { k: 2 }); }
    if (r > L + .02 && r < L + .1) this.rect(-9, -9, W + 18, H + 18, c[5], .7);
    // name plate slams in
    const n = r - 1.8; if (n > 0) { const k = 1 + (1 - outCubic(seg(n, 0, .2))) * 1.4, a = seg(n, 0, .1), bw = outCubic(seg(n, 0, .25)) * 180; this.rect(X - bw, 424, bw * 2, 62, P.ink, .82); this.rect(X - bw, 424, bw * 2, 2, c[4]); this.rect(X - bw, 484, bw * 2, 2, c[4]); this.text(h.name, X, 458, 36, gold ? '#fff1b8' : P.white, { al: 'c', out: 1, k, a }); this.text(h.forms[f - 1], X, 477, 15, c[4], { al: 'c', out: 1, a: seg(n, .15, .3) }); if (gold) { const j = outBack(seg(n, .1, .35)); this.text('JACKPOT!', X, 136, 44, P.yel, { al: 'c', out: 1, k: Math.max(.01, j) }); } }
    const s = r - 2.15; if (s > 0) { const N = TIER[tier].souls; this.nine(TIER[tier].card, X - 92, 494, 184, 50, 10, seg(s, 0, .1)); for (let i = 0; i < N; i++) { const p = seg(s, i * .12, i * .12 + .22), x = X - 74 + i * 20; if (p > 0) { this.mid('i/soul', x + 6, 519, { k: p < 1 ? 2 - p : 1 }); if (p === 1) this.fx('hit_spark', x + 6, 519, s - i * .12 - .22); } } this.text(`+${N} Soul${N > 1 ? 's' : ''}`, X + 82, 525, 19, c[4], { al: 'r', out: 1, a: seg(s, N * .12, N * .12 + .1) }); }
    g.restore(); if (r > 2.7) { if (done) { this.btn('ui/btn_green', 110, 566, 140, 46, done); this.text('CONTINUE', 180, 594, 17, P.white, { al: 'c', out: 1 }); } else { this.btn('ui/btn_blue', 14, 566, 162, 46, () => this.real ? this.startPull('', true) : this.go(this.o.screen === 'pull' ? 'pull' : 'summon')); this.text(this.real || this.o.screen !== 'pull' ? 'AGAIN' : 'REPLAY', 95, 594, 17, P.white, { al: 'c', out: 1 }); this.btn('ui/btn_green', 184, 566, 162, 46, () => { this.o.screen === 'pull' && !this.real ? this.go('summon') : this.canStar(h) ? this.open(id) : this.go('summon'); }); this.text(this.canStar(h) && this.real ? 'STAR UP' : 'OK', 265, 594, 17, P.white, { al: 'c', out: 1 }); } }
  }

  // ---------- 6. ten pulls ----------
  startMulti(paid) { const own = ['mage', 'knight', 'hook', 'axe', 'bow', 'necro', 'heal', 'tink', 'knight', 'blade'], T = ['blue', 'blue', 'purple', 'blue', 'blue', 'blue', 'purple', 'blue', 'blue', 'gold']; this.cards = own.map((id, i) => ({ id, tier: T[i] })); if (paid || this.payFor(10)) { this.cards.forEach(k => { this.h(k.id).souls += TIER[k.tier].souls; }); } this.screen = 'multi'; this.t0 = this.t; }
  multi() {
    if (!this.cards) this.startMulti(); const T = this.o.freeze ?? this.t - this.t0, g = this.c, D = 1.75, flip = i => D + .95 + (i < 9 ? i * .24 + (i > 2 ? .2 : 0) + (i > 6 ? .2 : 0) : 3.05), GOLD = flip(9) + .45, REV = 4.6, done = this.ev.skip || T > GOLD + REV;
    if (T > GOLD && !done) { this.reveal(T - GOLD, 'gold', this.cards[9].id, () => { this.ev.skip = 1; }); return; }
    this.tent({ dy: 50 }); g.save(); g.translate(0, 50); this.machine(34, 82, T < D + .2 ? Math.min(T, 1.2) : -1, 'purple', 'blade'); g.restore(); const dk = seg(T, D - .2, D + .3); this.rect(0, 40, W, 600, P.ink, .78 * dk); this.top('sm');
    if (dk > 0) { this.text(done ? 'YOU GOT' : 'x10 SUMMON', 180, 78, 26, P.yel, { al: 'c', out: 1, a: dk }); const cw = 66, ch = 118; this.cards.forEach((k, i) => { const t0 = D + i * .06, p = outCubic(seg(T, t0, t0 + .34)); if (p <= 0) return; const ex = 11 + (i % 5) * 68 + cw / 2, ey = 100 + F(i / 5) * 126 + ch / 2, x = 152 + (ex - 152) * p, y = 340 + (ey - 340) * p - Math.sin(p * Math.PI) * 50, c = TIER[k.tier].c, fl = flip(i), q = done ? 1 : seg(T, fl, fl + .26), kx = Math.abs(Math.cos(q * Math.PI)), hint = !done && p === 1 && q === 0, w = Math.max(2, R(cw * kx)); let sx = 0; if (k.tier === 'gold' && hint) sx = R(Math.sin(T * 60) * 2 * seg(T, fl - .9, fl));
        if (hint || q === 1) { const gl = hint ? .25 + .2 * Math.sin(T * 7 + i) : .35; if (k.tier !== 'blue') for (const e of [6, 4, 2]) this.rect(x - cw / 2 - e + sx, y - ch / 2 - e, cw + e * 2, ch + e * 2, c[3], gl * .6); }
        if (q < .5) { this.nine(TIER[k.tier].card, x - w / 2 + sx, y - ch / 2, w, ch, Math.min(9, F(w / 2) - 1)); if (w > 40) { this.rect(x - w / 2 + 8 + sx, y - ch / 2 + 8, w - 16, ch - 16, c[1]); for (let a = 0; a < 5; a++) for (let b = 0; b < 3; b++) if ((a + b) % 2) this.rect(x - 24 + b * 17 + sx, y - 50 + a * 21, 15, 19, c[2], .6); this.mid('ui/slot_joker', x + sx, y, { kx }); } }
        else { this.nine(TIER[k.tier].card, x - w / 2, y - ch / 2, w, ch, Math.min(9, F(w / 2) - 1)); if (w > 30) { this.rect(x - w / 2 + 7, y - ch / 2 + 7, w - 14, 54, c[2], .7); this.mid(`face/${k.id}_f${TIER[k.tier].form}`, x, y - 26, { kx }); } if (q === 1) { this.text(this.h(k.id).name, x, y + 16, 12.5, P.white, { al: 'c', out: 1 }); this.mid('i/soul', x - 12, y + 36); this.text('x' + TIER[k.tier].souls, x + 3, y + 41, 14, c[4], { out: 1 }); } }
        if (!done && T > fl + .13) this.fx(k.tier === 'blue' ? 'hit_spark' : 'merge_burst', x, y - 10, T - fl - .13, { k: k.tier === 'blue' ? 1 : 2 }); }); }
    if (done) { this.nine('ui/panel_dark', 8, 364, 344, 186, 10); this.text('STAR UP READY', 180, 385, 15, P.yel, { al: 'c', out: 1 }); const rd = this.heroes.filter(h => h.own && this.canStar(h)).slice(0, 4); rd.forEach((h, i) => { const y = 394 + i * 37; this.nine('ui/panel_inset', 16, y, 328, 35, 8); this.c.save(); this.c.beginPath(); this.c.rect(22, y + 2, 40, 31); this.c.clip(); this.spr(`face/${h.id}_f1`, 18, y - 6); this.c.restore(); this.text(h.name, 68, y + 22, 14, P.white, { out: 1 }); this.stars(128, y + 17, h.star, { st: 12 }); if (SOUL[h.star + 1]) this.chip('soul', h.souls + '/' + SOUL[h.star + 1], 200, y + 17, 12); else this.chip('medal_' + h.role.toLowerCase(), this.med[h.role] + '/' + MEDAL[h.star + 1], 200, y + 17, 12); this.btn('ui/btn_yellow', 272, y + 4, 68, 27, () => this.open(h.id)); this.text('GO', 306, y + 22, 13, P.white, { al: 'c', out: 1 }); });
      this.btn('ui/btn_green', 100, 562, 160, 48, () => this.go('summon')); this.text('OK', 180, 592, 20, P.white, { al: 'c', out: 1 }); }
    else if (dk > 0) { this.btn('ui/btn_grey', 296, 604, 58, 28, () => { this.t0 = this.t - GOLD; }); this.text('SKIP', 325, 622, 13, P.white, { al: 'c', out: 1 }); }
  }

  // ---------- loop ----------
  draw(t) {
    if (t !== undefined) this.t = t; const g = this.c; g.setTransform(this.S, 0, 0, this.S, 0, 0); g.imageSmoothingEnabled = false; g.globalAlpha = 1; this.hits = []; this.rect(0, 0, W, H, P.ink);
    ({ roster: this.roster, detail: this.detail, team: this.teamEdit, summon: this.summon, pull: this.pull, multi: this.multi })[this.screen].call(this);
    const a = this.t - this.toastT; if (a >= 0 && a < 1.8) { this.nine('ui/tooltip', 40, 300 - outCubic(seg(a, 0, .2)) * 10, 280, 34, 8, 1 - seg(a, 1.5, 1.8)); this.text(this.toastM, 180, 321 - outCubic(seg(a, 0, .2)) * 10, 13, P.cream, { al: 'c', out: 1, a: 1 - seg(a, 1.5, 1.8) }); }
    if (this.o.demo) this.demo(); if (this.onscreen && this.last !== this.screen) { this.last = this.screen; this.onscreen(this.screen); }
  }
  demo() { const t = this.t - (this.dm || 0), h = this.h(this.sel); if (this.o.demo === 'up' && this.screen === 'detail') { const k = F(t / 6); if (this.dk !== k) { this.dk = k; if (h.star > 9) this.reset(); } const u = t % 6; if (u > 1 && this.du !== k) { this.du = k; h.rank = Math.min(h.rank + 1, CAP[h.star]); this.ev.up = this.t; delete this.ev.su; } if (u > 3 && this.ds !== k) { this.ds = k; h.star++; this.ev.su = this.t; delete this.ev.up; } } }
  point(e) { const b = this.cv.getBoundingClientRect(); return { x: (e.clientX - b.left) / b.width * W, y: (e.clientY - b.top) / b.height * H }; }
  tap(p) { this.o.demo = 0; for (let i = this.hits.length - 1; i >= 0; i--) { const [x, y, w, h, fn] = this.hits[i]; if (this.inside(p, x, y, w, h)) { fn(); return true; } } }
  run() {
    const cv = this.cv; cv.addEventListener('pointerdown', e => { this.down = this.point(e); }); addEventListener('pointerup', () => { this.down = null; }); cv.addEventListener('click', e => { this.tap(this.point(e)); this.play(); });
    let vis = true, last = 0, base = null; new IntersectionObserver(s => { vis = s[s.length - 1].isIntersecting; }).observe(cv); let act = -1e9; cv.addEventListener('pointermove', () => { act = performance.now(); }); cv.addEventListener('pointerdown', () => { act = performance.now(); });
    const still = () => { this.settle(); }; const loop = ms => { if (!cv.isConnected && base !== null) return; requestAnimationFrame(loop); const fps = this.screen === 'pull' || this.screen === 'multi' || ms - act < 6000 || this.o.demo ? 30 : this.o.idle || 30; if (!vis || ms - last < 1000 / fps - 3) return; if (this.rm.matches && this.t >= (this.until || 0)) { if (!this.wasStill) { this.wasStill = 1; still(); } return; } this.wasStill = 0; const dt = base === null ? 0 : Math.min(.15, (ms - last) / 1000); base = 1; last = ms; this.draw(this.t + dt); }; requestAnimationFrame(loop);
  }
  /** Reduced motion stops what moves by itself. What the player starts with a tap still plays, once. */
  play() { this.wasStill = 0; this.until = this.t + (this.screen === 'pull' ? this.times(this.pt).s3 + 6.2 : this.screen === 'multi' ? 15.5 : 3.5); }
  settle() { const d = this.o.demo; this.o.demo = 0; if (this.screen === 'pull') this.t = this.t0 + this.times(this.pt).s3 + 5; else if (this.screen === 'multi') { this.ev.skip = 1; this.t = this.t0 + 30; } else this.t += 5; this.draw(); this.o.demo = d; }
}
async function mount(cv, o) {
  const load = u => new Promise((r, j) => { const i = new Image(); i.onload = () => r(i); i.onerror = j; i.src = u; }); const [img, data] = await Promise.all([o.img || load(o.atlas), typeof o.data === 'string' ? fetch(o.data).then(r => r.json()) : o.data, document.fonts.load('20px Pixelta')]);
  const s = new Stage(cv, img, data, o); s.draw(0); if (!o.manual) s.run(); return s;
}
window.HeroConcept = { mount };
})();
