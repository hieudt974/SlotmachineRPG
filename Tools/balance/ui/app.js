'use strict';
// Every number shown here comes from the server, which runs the game's own battle code. This file only lays things out and sends edits.
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
/// Monster types as in enemies.csv, and the kinds of waves.
const TYPE = { NORMAL: 'Thường', ELITE: 'Elite', BOSS: 'Boss', RAID_BOSS: 'Raid Boss', OBJECT: 'Vật thể' }, WAVE = { Normal: 'Thường', Elite: 'Elite', Boss: 'Boss' };
const FIELD_W = 13.5, BG_PPU = 80 / 3;
const STATS = [['hp', 'HP'], ['atk', 'ATK'], ['armor', 'Giáp'], ['atk_speed', 'Tốc đánh', 'Số đòn trong 100 giây'], ['range', 'Tầm đánh', 'Ô'], ['move_speed', 'Tốc chạy', 'Ô mỗi giây'],
  ['skill_cd', 'Hồi chiêu', 'Giây'], ['start_shield', 'Khiên đầu trận', '1 = 50% HP tối đa'], ['knockback', 'Tỉ lệ đẩy lùi', '0 đến 1'], ['thorns', 'Phản đòn', 'Phần sát thương cận chiến phản lại'], ['dodge', 'Tỉ lệ né', '0 đến 1'],
  ['cc_taken', 'Chịu khống chế', '1 = choáng, chậm, đẩy lùi đủ tác dụng. 0.66 = bớt 34%'], ['splash', 'Bán kính nổ', 'Ô. 0 = đạn chỉ trúng 1 mục tiêu']];
const MULTS = [['enemy_hp', 'HP quái'], ['enemy_atk', 'ATK quái'], ['enemy_armor', 'Giáp quái'], ['hero_hp', 'HP hero'], ['hero_atk', 'ATK hero'], ['hero_armor', 'Giáp hero']];
const SCALES = ['HP quái', 'ATK quái', 'HP elite, boss', 'ATK elite, boss'];      // the four numbers of a wave, in the order of wave_scale.csv
const PAGES = [['wave', 'Wave'], ['mon', 'Quái'], ['rule', 'Luật trận'], ['level', 'Level hero'], ['asset', 'Asset'], ['card', 'Thẻ']];

let S, art = {}, foe = {};                       // server state, sprite sheets, enemies by id
let wave = 1, view = 0, turn = 1, sel = null;    // view: 0 = the whole wave, n = turn n; turn: where new monsters go; sel: monster id
let tab = 'team', draft = false, more = false;   // draft: an empty turn that is not in the file yet
let page = 'wave', scale = 0.8;                  // page: one of PAGES; scale: what the whole XP table is multiplied with
let ramp = ['', '', '', ''];                     // growth per wave in %, to fill the columns of the wave scales with
const past = [], future = [];

const cur = () => S.camp.waves[wave - 1];
const real = id => S.camp.real[id];
const sum = (a, f) => a.reduce((s, x) => s + f(x), 0);
const count = t => sum(t, u => u[1]);
const num = (v, d = 0) => v >= 10000 ? (v / 1000).toFixed(1) + 'k' : String(+v.toFixed(d));
const hpOf = (id, w = wave) => real(id).hp[w - 1] + real(id).shield[w - 1];
const atkText = v => num(v, v < 100 ? 1 : 0);
const isBig = id => ['ELITE', 'BOSS', 'RAID_BOSS'].includes(foe[id].type);
/// [HP, ATK] scale of a monster in this wave.
const scaleOf = id => cur().scale.slice(isBig(id) ? 2 : 0, isBig(id) ? 4 : 2);
const waveHp = w => sum(S.camp.waves[w - 1].turns, t => sum(t, ([id, n]) => n * hpOf(id, w)));
const turnsShown = () => draft ? [...cur().turns, []] : cur().turns;

// ---------------- server ----------------
async function ask(url, form, more) {
  let r;
  try { r = await fetch(url, form && { method: 'POST', headers: { 'X-Balance': '1', 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams(form), ...more }); }
  catch (e) { offline(true); throw new Error('Mất kết nối với tool.'); }
  offline(false);
  if (!r.ok) { const e = new Error(await r.text()); e.code = r.status; throw e; }
  return r.json();
}
let queue = Promise.resolve();
/// One edit after the other: each one starts from what the last one left behind.
const enqueue = f => queue = queue.then(f).catch(e => { toast(e.message); if (e.code === 409) { past.length = future.length = 0; } if (e.code) return load(); });

function take(s) {
  S = s; foe = {}; for (const e of S.enemies) foe[e.id] = e;
  wave = Math.min(Math.max(1, wave), S.camp.waves.length);
  const n = turnsShown().length;
  if (view > n) view = 0;
  turn = Math.min(Math.max(1, turn), n);
  if (!sel || !foe[sel]) sel = cur().turns[0][0][0];
  render();
}
const load = async (camp = S.camp.i) => take(await ask('/api/state?camp=' + camp));

const planText = waves => waves.map(w => w.map(t => t.map(u => u.join('*')).join(',')).join('|')).join('\n');
const scaleText = waves => waves.map(w => w.scale.join()).join('\n');
/// A wave while it is edited: its list of turns, which carries its four scales along when the wave moves.
const withScale = (turns, scale) => Object.assign(turns, { scale: [...scale] });
/// Sends only what changed, so a file that is open elsewhere blocks only its own edits.
const sendPlan = (camp, to, from) => ask('/api/waves', { view: S.camp.i, camp, base: S.waves, baseScales: S.scales, ...(to.plan !== from.plan && { plan: to.plan }), ...(to.scales !== from.scales && { scales: to.scales }) });
const sendLevels = xp => ask('/api/levels', { view: S.camp.i, base: S.levels.stamp, xp });
const sendCell = c => ask('/api/cell', { view: S.camp.i, ...c });

/// change(waves) edits a copy of the camp's waves ([id, count] lists, .scale = the four scales); empty turns disappear.
function edit(change) {
  enqueue(async () => {
    const camp = S.camp.i, before = { plan: planText(S.camp.waves.map(w => w.turns)), scales: scaleText(S.camp.waves) };
    const waves = S.camp.waves.map(w => withScale(w.turns.map(t => t.map(u => [...u])), w.scale));
    if (change(waves) === false) return;
    for (let i = 0; i < waves.length; i++) {
      waves[i] = withScale(waves[i].map(t => t.filter(u => u[1] > 0)).filter(t => t.length), waves[i].scale);
      if (!waves[i].length) { toast('Mỗi wave phải còn ít nhất 1 con quái.'); return; }
    }
    const after = { plan: planText(waves), scales: scaleText(waves) };
    if (after.plan === before.plan && after.scales === before.scales) { render(); return; }
    const s = await sendPlan(camp, after, before);
    past.push({ camp, wave, page, before, after }); future.length = 0;
    take(s);
  });
}
function setCell(file, id, col, value, before) {
  if (typeof value === 'number' && !isFinite(value) || value === before) { render(); return; }
  enqueue(async () => {
    const s = await sendCell({ file, id, col, value });
    past.push({ cell: { file, id, col }, camp: S.camp.i, wave, page, before, after: value }); future.length = 0;
    take(s);
  });
}
/// change(xp) edits a copy of the total XP per level.
function editLevels(change) {
  enqueue(async () => {
    const xp = [...S.levels.xp], before = xp.join(); change(xp);
    const after = xp.join(); if (after === before) { render(); return; }
    const s = await sendLevels(after);
    past.push({ levels: true, camp: S.camp.i, wave, page, before, after }); future.length = 0;
    take(s);
  });
}
function step(from, to, side) {
  enqueue(async () => {
    const e = from.pop(); if (!e) return;
    try {
      const s = e.cell ? await sendCell({ ...e.cell, value: e[side] }) : e.levels ? await sendLevels(e[side]) : await sendPlan(e.camp, e[side], e[side === 'before' ? 'after' : 'before']);
      to.push(e); draft = false; wave = e.wave; page = e.page;
      if (s.camp.i !== e.camp) await load(e.camp); else take(s);
    } catch (x) { from.push(e); throw x; }
  });
}
const undo = () => step(past, future, 'before'), redo = () => step(future, past, 'after');

// ---------------- edits ----------------
const addTo = (t, id, n = 1) => { const u = t.find(u => u[0] === id); if (u) u[1] = Math.min(50, u[1] + n); else t.push([id, n]); };
function add(id, t = turn, n = 1) {
  edit(ws => { const w = ws[wave - 1]; if (t > w.length) { w.push([]); draft = false; } const g = w[t - 1]; if (n < 0 && !g.some(u => u[0] === id)) return false; addTo(g, id, n); });
}
function moveUnit(id, from, to, n = 1) {
  if (from === to) return;
  edit(ws => { const w = ws[wave - 1]; if (to > w.length) { w.push([]); draft = false; } addTo(w[from - 1], id, -n); addTo(w[to - 1], id, n); });
}
const swap = (a, i, j) => { [a[i], a[j]] = [a[j], a[i]]; };
const acts = {
  camp: d => { draft = false; view = 0; turn = 1; wave = 1; sel = null; enqueue(() => load(+d.n)); },
  wave: d => { wave = +d.n; draft = false; view = 0; turn = 1; render(); },
  waveUp: () => edit(ws => { swap(ws, wave - 1, wave - 2); wave--; }),
  waveDown: () => edit(ws => { swap(ws, wave - 1, wave); wave++; }),
  waveCopy: () => edit(ws => { ws.splice(wave, 0, withScale(ws[wave - 1].map(t => t.map(u => [...u])), ws[wave - 1].scale)); wave++; }),
  waveDel: () => edit(ws => { ws.splice(wave - 1, 1); }),
  view: d => { view = +d.n; if (view) turn = view; render(); },
  turn: d => { turn = +d.n; if (view) view = turn; render(); },
  turnNew: () => { draft = true; turn = cur().turns.length + 1; if (view) view = turn; tab = 'team'; render(); },
  turnUp: d => edit(ws => { swap(ws[wave - 1], d.n - 1, d.n - 2); turn = d.n - 1; }),
  turnDown: d => edit(ws => { swap(ws[wave - 1], d.n - 1, +d.n); turn = +d.n + 1; }),
  turnCopy: d => edit(ws => { const w = ws[wave - 1]; w.splice(d.n, 0, w[d.n - 1].map(u => [...u])); turn = +d.n + 1; }),
  turnDel: d => { if (+d.n > cur().turns.length) { draft = false; view = 0; turn = 1; render(); } else edit(ws => { ws[wave - 1].splice(d.n - 1, 1); }); },
  add: d => { sel = d.id; add(d.id, +(d.turn || turn)); },
  sub: d => add(d.id, +(d.turn || turn), -1),
  pick: d => { sel = d.id; if (d.turn) turn = +d.turn; if (d.open) tab = 'unit'; render(); },
  tab: d => { tab = d.n; render(); },
  page: d => { page = d.n; render(); },
  /// Every wave = wave 1 grown by so many % per wave. Columns without a number stay.
  ramp: () => { if (ramp.every(p => p === '')) toast('Nhập % vào ít nhất một cột.'); else edit(ws => ws.forEach((w, i) => ramp.forEach((p, j) => { if (p !== '') w.scale[j] = +(ws[0].scale[j] * (1 + p / 100) ** i).toFixed(3); }))); },
  undo: () => undo(), redo: () => redo(),
  levelNew: () => editLevels(xp => { const n = xp.length; xp.push(2 * xp[n - 1] - xp[n - 2]); }),
  levelDel: () => editLevels(xp => { xp.pop(); }),
  /// Level 1 stays, every later level keeps at least 1 XP more than the one before.
  scale: () => { if (scale > 0) editLevels(xp => { const old = [...xp]; for (let i = 1; i < xp.length; i++) xp[i] = Math.max(xp[i - 1] + 1, old[0] + Math.round((old[i] - old[0]) * scale)); }); else toast('Hệ số phải lớn hơn 0.'); },
  restart: async () => { try { await ask('/api/restart', { x: 1 }); } catch (e) { /* it goes away while it compiles */ } },
};

// ---------------- drawing ----------------
const icon = (n, alt = '') => `<img class="px" src="/art/Icons/${n}.png" alt="${alt}">`;
/// Portrait: the drawn part of the first icon frame.
function face(id, size) {
  const a = art[id]; if (!a) return '';
  const [x0, y0, x1, y1] = a.iconBox || [0, 0, a.icon, a.icon], k = size / Math.max(x1 - x0, y1 - y0);
  return `<span class="face" style="width:${size}px;height:${size}px"><i class="px" style="width:${(x1 - x0) * k}px;height:${(y1 - y0) * k}px;margin:${(size - (y1 - y0) * k) / 2}px auto 0;` +
    `background:url(/art/Units/${id}_icon.png) ${-x0 * k}px ${-y0 * k}px / auto ${a.icon * k}px no-repeat"></i></span>`;
}
const headOf = id => art[id] ? art[id].topPx / art[id].ppu : 1.5;
const wideOf = id => art[id] ? 2 * art[id].halfWidthPx / art[id].ppu : 1.5;

/// The idle loop as CSS, in sheet pixels around the feet. The sheets are packed: every frame has its own box (rects: x, y, w, h in the sheet, then its place in the fw x fh cell).
function idleCss(a) {
  const n = a.idle.count, step = i => {
    const [x, y, w, h, ox, oy] = a.rects.slice((a.idle.start + i % n) * 6);
    return `${+(i / n * 100).toFixed(3)}%{left:${ox - a.pivotX * a.fw}px;top:${oy - (1 - a.pivotY) * a.fh}px;width:${w}px;height:${h}px;background-position:${-x}px ${-y}px}`;
  };
  return `@keyframes idle-${a.id}{${Array.from({ length: n + 1 }, (_, i) => step(i)).join('')}}`;
}
/// A monster standing at map position (x, y) in tiles, T = pixels per tile, k = extra scale.
function unit(id, x, y, T, k, t) {
  const a = art[id]; if (!a) return '';
  const s = T / a.ppu * k * (a.scale || 1), rw = (a.skill ? 2.75 : a.big ? 1.9 : 1.25) * T * k;
  return `<div class="unit${id === sel && t === turn ? ' sel' : ''}" data-act="pick" data-open="1" data-id="${id}" data-turn="${t}" data-tip="${id}" draggable="true" style="left:${px(x, T)}px;top:${py(y, T)}px;z-index:${Math.round(2000 - y * 40)}">` +
    `<div class="ring" style="width:${rw}px;height:${rw * 0.42}px"></div>` +
    `<div class="body" style="transform:scale(${a.front ? s : -s},${s})"><i style="background-image:url(/art/Units/${id}.png);animation:idle-${id} ${a.idle.count / a.idle.fps}s step-end infinite"></i></div></div>`;
}
/// Width of a plate of the whole-wave view in pixels, so that neighbours never cover each other.
const pen = document.createElement('canvas').getContext('2d'); pen.font = '11px "Segoe UI", system-ui, sans-serif';
const textW = s => pen.measureText(s).width;
const plateW = (id, n) => 50 + textW('×' + n + num(hpOf(id)) + atkText(real(id).atk[wave - 1]));
const slimW = id => 28 + Math.max(textW(num(hpOf(id))), textW(atkText(real(id).atk[wave - 1])));
const px = (x, T) => (x + FIELD_W / 2) * T, py = (y, T) => (S.field.top - y) * T;
function plate(id, x, y, T, t, n, slim) {
  const hp = `<span>${icon('heart', 'HP')}${num(hpOf(id))}</span>`, atk = `<span>${icon('swords', 'ATK')}${atkText(real(id).atk[wave - 1])}</span>`;
  return `<div class="plate${n && !slim ? '' : ' col'}${id === sel && t === turn ? ' sel' : ''}" data-act="pick" data-open="1" data-id="${id}" data-turn="${t}" data-tip="${id}" style="left:${px(x, T)}px;top:${py(y, T) + 5}px;z-index:4000">` +
    (n ? `<span><b>×${n}</b></span>` : '') + hp + atk + '</div>';
}

function renderMap() {
  const box = $('#mapbox'), f = S.field, tall = f.top - f.bottom, T = Math.min(box.clientHeight / tall, box.clientWidth / FIELD_W, 46);
  const W = FIELD_W * T, turns = turnsShown(), hudTop = -6.75, m = $('#map');
  m.style.width = W + 'px'; m.style.height = tall * T + 'px';
  let h = `<div class="bg px" style="height:${800 / BG_PPU * T}px;top:${py(-10 + 800 / BG_PPU, T)}px;background-image:url(/art/Bg/Field/${S.camp.theme}.png)"></div>` +
    `<div class="wall px" style="height:${72 / BG_PPU * T}px;top:${py(hudTop + 72 / BG_PPU, T)}px;background-image:url(/art/Bg/Field/wall_${S.camp.theme}.png)"></div>`;
  h += view ? oneTurn(view, T) : wholeWave(turns, T);

  const t = turns[turn - 1], c = cur(), n = t.find(u => u[0] === sel);
  const prev = turn > 1 ? count(turns[turn - 2]) : 0, left = Math.floor(prev * c.nextAt);
  const when = turn === 1 ? 'Vào ngay khi bắt đầu trận' : `Vào khi trên sân còn ${left > 0 ? '≤ ' + left : 0} con, chậm nhất ${+c.gap.toFixed(2)}s sau lượt ${turn - 1}`;
  h += `<div id="hud" style="height:${(hudTop - f.bottom) * T}px"><div class="grow"><b>Lượt ${turn}/${turns.length}</b> · ${count(t)} con<br><span class="dim">${when}</span></div>` +
    (n ? `${face(sel, 30)}${stepper(sel, turn, n[1])}` : '') + '</div>';
  m.innerHTML = h;
}
const stepper = (id, t, n) => `<span class="step"><button class="icon" data-act="sub" data-id="${id}" data-turn="${t}" aria-label="Bớt 1 ${esc(foe[id].name)}">−</button><b>${n}</b>` +
  `<button class="icon" data-act="add" data-id="${id}" data-turn="${t}" aria-label="Thêm 1 ${esc(foe[id].name)}">+</button></span>`;

/// One turn in the rows it walks in: the front row is the lowest. x is the game's own (spread a little where the numbers would touch).
function oneTurn(t, T) {
  const g = cur().spawns[t - 1];
  if (!g) return '<div class="empty">Lượt mới còn trống.<br>Bấm vào quái ở khung bên phải hoặc kéo thả vào đây.</div>';
  const rows = [], amb = g.filter(u => u.ambush);
  for (const u of g) if (!u.ambush) (rows[u.row] = rows[u.row] || []).push(u);
  const sides = [-1, 1].map(s => amb.filter(u => Math.sign(u.x) === s).map(u => ({ ...u, x: s * 4.4 })));
  for (let i = 0; i < Math.max(sides[0].length, sides[1].length); i++) rows.unshift(sides.map(s => s[i]).filter(Boolean));
  const list = rows.filter(Boolean).reverse(), pl = 40 / T, need = sum(list, r => Math.max(...r.map(u => headOf(u.id))) + pl + 0.5), k = Math.min(1, 18.4 / need);
  let y = S.field.top - 0.3, h = '';
  for (const r of list) {
    y -= Math.max(...r.map(u => headOf(u.id))) * k;
    const xs = r.map(u => u.x).sort((a, b) => a - b), near = Math.min(...xs.slice(1).map((x, i) => x - xs[i])), spread = Math.max(1, (Math.max(...r.map(u => slimW(u.id))) + 2) / T / near);
    for (const u of r) h += unit(u.id, u.x * spread, y, T, k, t) + plate(u.id, u.x * spread, y, T, t);
    if (r[0].ambush) h += `<div class="plate" style="left:${px(0, T)}px;top:${py(y, T)}px">Phục kích giữa sân</div>`;
    y -= (pl + 0.5) * k;
  }
  return h;
}
/// All turns as one marching column: turn 1 is closest to the wall.
function wholeWave(turns, T) {
  const top = S.field.top, floor = -4.2, room = FIELD_W - 0.4;
  const bands = turns.map(t => {
    const slim = sum(t, ([id, n]) => plateW(id, n)) + 4 * (t.length - 1) > room * T;      // many kinds in one turn: narrow plates with a line per number
    return { t, slim, head: t.length ? Math.max(...t.map(u => headOf(u[0]))) : 1, pl: (slim ? 57 : 27) / T };
  });
  const need = sum(bands, b => b.head + b.pl + 0.35), k = Math.min(1, (top - floor) / need), air = Math.min(1.1, Math.max(0, top - floor - need) / turns.length);
  let y = top, h = '';
  for (let i = turns.length - 1; i >= 0; i--) {
    const { t, slim, head, pl } = bands[i], high = (head + pl + 0.35) * k + air, feet = y - high + pl * Math.max(k, 0.9) + 0.12;
    h += `<div class="band${i + 1 === turn ? ' on' : ''}" data-act="turn" data-n="${i + 1}" data-drop="${i + 1}" style="top:${py(y, T)}px;height:${high * T}px"></div><em class="${i + 1 === turn ? 'on' : ''}" style="top:${py(y, T) + 4}px">Lượt ${i + 1}</em>`;
    // same monsters stand together, with one plate for all of them; a full row moves them closer to each other
    const body = u => wideOf(u[0]) * k, wide = s => t.map(u => Math.max((slim ? slimW(u[0]) : plateW(...u)) / T, ((u[1] - 1) * s + 1) * body(u)));
    let s = 0.85; while (s > 0.12 && sum(wide(s), w => w) + 0.3 * (t.length - 1) > room) s -= 0.04;
    const ws = wide(s), gap = Math.max(0, Math.min(0.3, (room - sum(ws, w => w)) / Math.max(1, t.length - 1)));
    let x = -(sum(ws, w => w) + gap * (t.length - 1)) / 2;
    t.forEach((u, j) => {
      const [id, n] = u, mid = x + ws[j] / 2, d = n > 1 ? Math.min(0.85 * body(u), Math.max(0.25, (ws[j] - body(u)) / (n - 1))) : 0;
      for (let q = 0; q < n; q++) h += unit(id, mid + (q - (n - 1) / 2) * d, feet, T, k, i + 1);
      h += plate(id, mid, feet, T, i + 1, n, slim);
      x += ws[j] + gap;
    });
    y -= high;
  }
  return h;
}

function renderWaves() {
  const n = S.camp.waves.length, max = Math.max(...S.camp.waves.map((_, i) => waveHp(i + 1)));
  let h = '';
  S.camp.waves.forEach((w, i) => {
    const hp = waveHp(i + 1), on = i + 1 === wave, noBoss = i === n - 1 && w.type !== 'Boss', early = i < n - 1 && w.type === 'Boss';
    h += `<button class="wave ${w.type}" data-act="wave" data-n="${i + 1}" aria-current="${on}"><span class="n">${i + 1}</span>` +
      `<span class="what">${w.type === 'Normal' ? '' : icon(w.type === 'Boss' ? 'skull_boss' : 'skull_elite', WAVE[w.type])}${w.turns.length} lượt · ${sum(w.turns, count)} quái` +
      `${noBoss ? '<br><span class="warn">Wave cuối chưa có boss</span>' : early ? '<br><span class="warn">Boss trước wave cuối</span>' : ''}</span>` +
      `<span class="hp" title="Tổng HP lúc ra sân">${num(hp)} HP</span><span class="bar"><i style="width:${100 * hp / max}%"></i></span></button>`;
    if (on) h += `<div class="waveacts"><button class="icon" data-act="waveUp" title="Đưa wave lên trước" ${i ? '' : 'disabled'}>↑</button><button class="icon" data-act="waveDown" title="Đưa wave ra sau" ${i < n - 1 ? '' : 'disabled'}>↓</button>` +
      `<button data-act="waveCopy">Nhân đôi</button><button data-act="waveDel" ${n > 1 ? '' : 'disabled'}>Xóa</button></div>`;
  });
  const c = S.camp, w = cur(), [hm, am, hb, ab] = w.scale;
  h += `<div class="campinfo"><b>Scale wave ${wave}</b><br>Quái: HP ×${hm}, ATK ×${am}<br>Elite, boss: HP ×${hb}, ATK ×${ab}</div><div class="campinfo"><b>${esc(c.rule || 'Không có luật riêng')}</b>${c.ruleDesc ? '<br>' + esc(c.ruleDesc) : ''}<br>Rank khuyến nghị: ${c.rank}<br>Thưởng wave ${wave}: ${w.gold} gold, ${w.essence} essence</div>`;
  $('#waves').innerHTML = h;
}
function renderTurns() {
  let h = `<button role="tab" data-act="view" data-n="0" aria-selected="${!view}">Cả wave</button>`;
  turnsShown().forEach((t, i) => h += `<button role="tab" data-act="view" data-n="${i + 1}" data-drop="${i + 1}" aria-selected="${view === i + 1}">Lượt ${i + 1}<i>${count(t)}</i></button>`);
  $('#turns').innerHTML = h + `<button data-act="turnNew" ${draft ? 'disabled' : ''}>+ Lượt</button>`;
}

const palette = list => '<div class="pal">' + list.map(e => `<button class="${e.type}" data-act="add" data-id="${e.id}" data-tip="${e.id}" draggable="true" aria-label="Thêm ${esc(e.name)}">${face(e.id, 32)}</button>`).join('') + '</div>';
function teamPanel() {
  const order = Object.keys(TYPE), of = i => S.enemies.filter(e => e.home === i).sort((a, b) => order.indexOf(a.type) - order.indexOf(b.type));
  let h = `<h2>Thêm vào lượt ${turn}</h2>` + palette(of(S.camp.i)) + `<details ${more ? 'open' : ''}><summary>Quái của camp khác</summary>` +
    S.camps.filter(c => c.i !== S.camp.i).map(c => `<h3>${esc(c.name)}</h3>` + palette(of(c.i))).join('') + '</details>';
  const turns = turnsShown(), saved = cur().turns.length;
  turns.forEach((t, i) => {
    const n = i + 1, real = n <= saved;
    h += `<div class="card${n === turn ? ' on' : ''}" data-drop="${n}"><header data-act="turn" data-n="${n}"><h3>Lượt ${n}<span>${count(t)} con · ${num(sum(t, ([id, c]) => c * hpOf(id)))} HP</span></h3>` +
      `<button class="icon" data-act="turnUp" data-n="${n}" title="Cho vào sớm hơn" ${real && i ? '' : 'disabled'}>↑</button><button class="icon" data-act="turnDown" data-n="${n}" title="Cho vào muộn hơn" ${n < saved ? '' : 'disabled'}>↓</button>` +
      `<button class="icon" data-act="turnCopy" data-n="${n}" title="Nhân đôi lượt" ${real ? '' : 'disabled'}>⧉</button><button class="icon" data-act="turnDel" data-n="${n}" title="Xóa lượt" ${turns.length > 1 ? '' : 'disabled'}>✕</button></header>` +
      (t.length ? '' : '<div class="row dim">Còn trống, chọn quái ở trên.</div>') +
      t.map(([id, c]) => `<div class="row${id === sel && n === turn ? ' sel' : ''}" data-act="pick" data-id="${id}" data-turn="${n}" data-tip="${id}">${face(id, 32)}<span class="name">${esc(foe[id].name)}<span class="nums">${numBox(id, n, 'hp')}${numBox(id, n, 'atk')}</span></span>${stepper(id, n, c)}</div>`).join('') + '</div>';
  });
  return h;
}
/// HP or ATK in battle, to type over.
function numBox(id, t, k) {
  const name = k === 'hp' ? 'HP' : 'ATK', v = real(id)[k][wave - 1], off = S.locks.enemies || !(v > 0);
  return `<label title="${name} trong trận${off ? '' : ', sửa ở đây là sửa chỉ số gốc'}">${icon(k === 'hp' ? 'heart' : 'swords', name)}<input inputmode="decimal" aria-label="${name} của ${esc(foe[id].name)}" data-real="${k}" data-id="${id}" data-turn="${t}" value="${k === 'hp' ? Math.round(v) : +v.toFixed(1)}" ${off ? 'disabled' : ''}></label>`;
}
function unitPanel() {
  const e = foe[sel], r = real(sel), off = S.locks.enemies ? 'disabled' : '', w = wave - 1;
  const shown = { armor: num(r.armor) + ` (−${+(r.cut * 100).toFixed(1)}%)`, atk_speed: '1 đòn / ' + r.interval.toFixed(2) + 's', range: num(r.range, 2), move_speed: num(r.move, 2), skill_cd: r.cd ? num(r.cd, 1) + 's' : '', start_shield: r.shield[w] ? num(r.shield[w]) + ' HP' : '' };
  let h = `<div class="who">${face(sel, 60)}<div><h2>${esc(e.name)}</h2><span class="${e.type}-t">${TYPE[e.type]}</span> · ${e.melee ? 'cận chiến' : 'đánh xa'}<br><span class="dim">${e.home ? esc(S.camps[e.home - 1].name) : ''}</span></div></div>`;
  h += `<table class="who2"><tbody><tr><th>Loại</th><td>${typeBox(e, off)}</td></tr><tr><th>Phe</th><td>${groupBox(e, off)}</td></tr></tbody></table>`;
  h += `<table><thead><tr><th></th><th style="text-align:right">Gốc</th><th style="text-align:right">Wave ${wave}</th></tr></thead><tbody>`;
  for (const [k, name, hint] of STATS) {
    if (k === 'skill_cd' && !e.skill) continue;
    const b = e.base[k];
    h += `<tr><th title="${hint || ''}">${name}</th><td><input inputmode="decimal" aria-label="${name} gốc" data-cell="${k}" value="${b}" ${off}></td>` +
      (k === 'hp' || k === 'atk' ? `<td><input inputmode="decimal" aria-label="${name} trong trận" data-real="${k}" value="${k === 'hp' ? Math.round(r.hp[w]) : +r.atk[w].toFixed(1)}" ${off || (r[k][w] > 0 ? '' : 'disabled')}></td>` : `<td class="val">${shown[k] || ''}</td>`) + '</tr>';
  }
  h += `</tbody></table><p class="note">HP ở wave ${wave} = gốc × ${S.camp.mult.enemy_hp} (camp) × ${scaleOf(sel)[0]} (wave). ATK = gốc × ${S.camp.mult.enemy_atk} × ${scaleOf(sel)[1]}. Sửa cột nào cũng là sửa chỉ số gốc, nên đổi ở mọi wave. Muốn đổi riêng wave này thì sửa ở tab Hệ số.</p>`;
  return h;
}
const typeBox = (e, off) => `<select title="Vật thể: đứng yên giữa sân, không đánh, không cần phá để thắng" aria-label="Loại của ${esc(e.name)}" data-word="type" data-id="${e.id}" ${off}>${Object.keys(TYPE).map(t => `<option value="${t}" ${t === e.type ? 'selected' : ''}>${TYPE[t]}</option>`).join('')}</select>`;
const groupBox = (e, off) => `<input aria-label="Phe của ${esc(e.name)}" data-word="group" data-id="${e.id}" value="${esc(e.group)}" ${off}>`;
/// What the scales of every wave are multiplied with against wave 1, in the order of SCALES. The camp's multipliers cancel out.
const growth = () => S.camp.waves.map(w => w.scale.map((v, j) => v / S.camp.waves[0].scale[j]));
const growText = v => isFinite(v) ? '×' + +v.toFixed(v < 10 ? 2 : 1) : '–';
const hasBig = w => w.turns.some(t => t.some(([id]) => isBig(id)));
/// HP and ATK from wave 1 to the last one, on the same axis so that the two can be compared.
function growSection() {
  const G = growth(), n = G.length, W = 344, H = 158, L = 30, R = 44, T = 10, B = 20, most = Math.max(1, ...G.flat().filter(isFinite));
  const gap = [0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500].find(s => most / s <= 5) || most / 4, top = Math.ceil(most / gap - 1e-6) * gap;
  const step = (W - L - R) / Math.max(1, n - 1), X = i => +(L + i * step).toFixed(1), Y = v => +(H - B - v / top * (H - B - T)).toFixed(1);
  const chart = (name, k) => {
    const lines = [[k, 'g-mon'], [k + 2, 'g-big']].map(([j, cls]) => ({ cls, v: G.map(g => isFinite(g[j]) ? g[j] : 0), end: G[n - 1][j] }));
    let h = `<h3>${name}</h3><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${name} so với wave 1. Wave ${n}: quái thường ${growText(lines[0].end)}, elite và boss ${growText(lines[1].end)}">`;
    for (let t = 0; t <= top + 1e-6; t += gap) h += `<line class="grid" x1="${L}" x2="${W - R}" y1="${Y(t)}" y2="${Y(t)}"/><text x="${L - 7}" y="${Y(t) + 4}" text-anchor="end">×${+t.toFixed(1)}</text>`;
    h += `<line class="one" x1="${L}" x2="${W - R}" y1="${Y(1)}" y2="${Y(1)}"/>`;
    S.camp.waves.forEach((w, i) => h += `<text class="${w.type}${i + 1 === wave ? ' on' : ''}" x="${X(i)}" y="${H - 5}" text-anchor="middle">${i + 1}</text>`);
    for (const l of lines) h += `<polyline class="${l.cls}" points="${l.v.map((v, i) => X(i) + ',' + Y(v)).join(' ')}"/>`;
    S.camp.waves.forEach((w, i) => { if (hasBig(w)) h += `<circle class="g-big" cx="${X(i)}" cy="${Y(lines[1].v[i])}" r="4"/>`; });
    // the two numbers at the end keep a line of text between them
    const [a, b] = lines.map(l => Y(l.v[n - 1])), mid = Math.min(H - B - 7, Math.max(T + 5, (a + b) / 2)), near = Math.abs(a - b) < 14, up = a <= b ? -7 : 7;
    lines.forEach((l, i) => h += `<text class="end" x="${X(n - 1) + 9}" y="${(near ? mid + (i ? -up : up) : [a, b][i]) + 4}">${growText(l.end)}</text>`);
    S.camp.waves.forEach((_, i) => h += `<rect data-act="wave" data-n="${i + 1}" data-tip="grow:${i}" x="${X(i) - step / 2}" y="0" width="${step}" height="${H}"/>`);
    return h + '</svg>';
  };
  return `<section class="grow"><h2>Mức tăng so với wave 1</h2><div class="key"><span class="g-mon"><i></i>Quái thường</span><span class="g-big"><i></i>Elite, boss</span></div>${chart('HP', 0)}${chart('ATK', 1)}` +
    '<p class="note">Wave 1 = ×1. Chấm tròn: wave có elite hoặc boss ra sân. Bấm vào một wave để mở wave đó.</p></section>';
}
function growTip(i) {
  const w = S.camp.waves[i], g = growth()[i], line = (name, j) => `<dt>${name}</dt><dd>${growText(g[j])}<span>scale ${w.scale[j]}</span></dd>`;
  return `<h2>Wave ${i + 1}</h2><span class="${w.type.toUpperCase()}-t">${WAVE[w.type]}</span> · so với wave 1<dl>${SCALES.map(line).join('')}</dl>${hasBig(w) ? '' : '<div class="dim">Wave này không có elite hay boss.</div>'}`;
}
function campPanel() {
  const off = S.locks.campaigns ? 'disabled' : '', offS = S.locks.wave_scale ? 'disabled' : '';
  const box = (attr, name, v) => `<td><input inputmode="decimal" ${attr} aria-label="${name}" value="${v}" ${offS}></td>`;
  return growSection() + `<h2>Scale theo wave</h2><p class="note" style="margin:4px 0 10px">Nhân với chỉ số gốc của quái. 1 = giữ nguyên, 1.2 = +20%.</p>` +
    `<table class="ws"><thead><tr><th></th><th colspan="2">Quái thường</th><th colspan="2">Elite, boss</th></tr><tr><th>Wave</th><th>HP</th><th>ATK</th><th>HP</th><th>ATK</th></tr></thead><tbody>` +
    S.camp.waves.map((w, i) => `<tr class="${w.type}${i + 1 === wave ? ' on' : ''}"><th><button data-act="wave" data-n="${i + 1}" aria-label="Mở wave ${i + 1}">${i + 1}</button></th>${w.scale.map((v, j) => box(`data-ws="${i}" data-k="${j}"`, `Scale ${SCALES[j]} wave ${i + 1}`, v)).join('')}</tr>`).join('') +
    `</tbody><tfoot><tr><th title="Mỗi wave hơn wave trước bao nhiêu %">+% / wave</th>${ramp.map((v, j) => box(`data-ramp="${j}"`, `Phần trăm tăng mỗi wave của ${SCALES[j]}`, v)).join('')}</tr></tfoot></table>` +
    `<div class="acts"><button data-act="ramp" ${offS}>Điền tăng dần từ wave 1</button></div><p class="note">Cột để trống % thì giữ nguyên. Raid boss dùng cột Elite, boss. Vật thể dùng cột Quái thường.</p>` +
    `<h2 style="margin-top:24px">Hệ số cả camp</h2><p class="note" style="margin:4px 0 10px">Nhân thêm vào mọi wave của ${esc(S.camp.name)}.</p><table><tbody>` +
    MULTS.map(([k, name]) => `<tr><th>${name}</th><td><input inputmode="decimal" aria-label="${name}" data-mult="${k}" value="${S.camp.mult[k]}" ${off}></td></tr>`).join('') +
    '</tbody></table><p class="note">Muốn camp khó hơn thì tăng HP và ATK quái. Giáp nên để 1 cho cả hai phe, tăng cao thì hai bên đánh mãi không chết.</p>';
}
function renderPanel() {
  $('#tabs').innerHTML = [['team', 'Đội hình'], ['unit', 'Chỉ số quái'], ['camp', 'Hệ số']].map(([k, n]) => `<button role="tab" data-act="tab" data-n="${k}" aria-selected="${tab === k}">${n}</button>`).join('');
  const p = $('#panel'), y = p.dataset.tab === tab ? p.scrollTop : 0;
  redraw(p, tab === 'team' ? teamPanel() : tab === 'unit' ? unitPanel() : campPanel());
  p.dataset.tab = tab; p.scrollTop = y;
}
/// New content, with the cursor back in the box it was in.
function redraw(p, html) {
  const a = document.activeElement, key = i => /^(INPUT|SELECT)$/.test(i.tagName) && JSON.stringify(i.dataset), had = p.contains(a) && key(a);
  p.innerHTML = html;
  const box = had && [...p.querySelectorAll('input, select')].find(i => key(i) === had); if (box) { box.focus({ preventScroll: true }); if (box.select) box.select(); }
}

// ---------------- monsters: the base stats ----------------
function renderMonsters() {
  const off = S.locks.enemies ? 'disabled' : '', groups = [...new Set(S.enemies.map(e => e.group))], order = Object.keys(TYPE), p = $('#monsters'), y = p.scrollTop, x = p.scrollLeft;
  let h = `<div class="intro"><h2>Chỉ số gốc của quái</h2><p class="note">Quái không có level. HP và ATK trong trận = số ở đây × hệ số camp × scale của wave.</p></div><table class="mon"><thead><tr><th>Quái</th><th>Loại</th><th>Phe</th>` +
    STATS.map(([, name, hint]) => `<th ${hint ? `title="${hint}"` : ''}>${name}</th>`).join('') + '</tr></thead>';
  for (const g of groups) {
    const list = S.enemies.filter(e => e.group === g).sort((a, b) => order.indexOf(a.type) - order.indexOf(b.type));
    h += `<tbody><tr class="group"><th colspan="${STATS.length + 3}"><div>${esc(g || 'Chưa có phe')}<span>${list.length} quái</span></div></th></tr>` + list.map(e => `<tr class="${e.type}"><th>${face(e.id, 28)}<span>${esc(e.name)}<small>${e.id}</small></span></th><td>${typeBox(e, off)}</td><td>${groupBox(e, off)}</td>` +
      STATS.map(([k, name]) => `<td>${k === 'skill_cd' && !e.skill ? '' : `<input inputmode="decimal" aria-label="${name} của ${esc(e.name)}" data-cell="${k}" data-id="${e.id}" value="${e.base[k]}" ${off}>`}</td>`).join('') + '</tr>').join('') + '</tbody>';
  }
  redraw(p, h + '</table>'); p.scrollTop = y; p.scrollLeft = x;
}

// ---------------- hearts and Sudden Death ----------------
function renderRules() {
  const R = S.rules, off = S.locks.battle_rules ? 'disabled' : '', pct = v => +(v * 100).toFixed(1) + '%';
  const row = (k, name, unit) => `<tr><th>${name}</th><td><input inputmode="decimal" data-battle="${k}" aria-label="${name}" value="${R[k]}" ${off}></td><td class="unit">${unit}</td></tr>`;
  redraw($('#rules'), `<section><h2>Heart</h2><p class="note">Thua một wave, quái lao vào tường thì mất 1 heart, bao nhiêu con cũng vậy. Hết heart là thua trận. Thua wave cuối cũng là thua trận, dù còn heart.</p><table><tbody>` + row('hearts', 'Số heart mỗi trận', 'heart') + `</tbody></table></section>` +
    `<section><h2>Sudden Death</h2><p class="note">Chống câu giờ. Khi trận kéo quá lâu, luật này áp dụng cho cả hai phe, ở mọi camp và mọi wave.</p><table><tbody>` +
    row('suddenDeathTime', 'Bắt đầu sau', 'giây') + row('suddenDeathDmgMult', 'Nhân sát thương', 'lần') + row('suddenDeathShieldCut', 'Giảm hiệu quả khiên', '−' + pct(R.suddenDeathShieldCut)) + row('suddenDeathHealCut', 'Giảm hiệu quả hồi máu', '−' + pct(R.suddenDeathHealCut)) +
    `<tr><th><label for="ignorecc">Bỏ qua khống chế</label></th><td><input type="checkbox" id="ignorecc" data-battle="suddenDeathIgnoreCC" ${R.suddenDeathIgnoreCC ? 'checked' : ''} ${off}></td><td class="unit">${R.suddenDeathIgnoreCC ? 'bật' : 'tắt'}</td></tr>` +
    row('suddenDeathRushAfter', 'Quái tràn xuống tường sau thêm', 'giây') + `</tbody></table><p class="note">Giây ${R.suddenDeathTime}: sát thương ×${R.suddenDeathDmgMult}. Khiên đang có và khiên mới còn ${pct(1 - R.suddenDeathShieldCut)}, hồi máu còn ${pct(1 - R.suddenDeathHealCut)}. ` +
    `${R.suddenDeathIgnoreCC ? 'Choáng, đóng băng và làm chậm đang có bị gỡ. Choáng, đóng băng, làm chậm, đẩy lùi và kéo mới không còn tác dụng.' : 'Khống chế vẫn có tác dụng.'}<br>Giây ${+(R.suddenDeathTime + R.suddenDeathRushAfter).toFixed(2)}: quái còn sống bỏ qua hero và lao xuống tường, để trận luôn kết thúc.</p></section>`);
}

// ---------------- hero levels ----------------
/// The average team at the start of every battle, counted in heroes of level 1: a hero is worth what its HP and ATK are multiplied with.
/// The counts come from the server; the worth is multiplied here, so it follows the growth and evolution numbers at once.
function teamWaves() {
  const L = S.levels;
  return L.team.map((n, w) => {
    const forms = [0, 0, 0, 0], heads = [0, 0, 0, 0];
    n.forEach((k, i) => { forms[L.forms[i] - 1] += k * L.stats[i]; heads[L.forms[i] - 1] += k; });
    return { n, forms, heads, type: S.camp.waves[w].type, count: sum(n, k => k), power: sum(forms, v => v) };
  });
}
const worth = v => v < 100 ? v.toFixed(1) : String(Math.round(v)), times = v => '×' + (v < 10 ? v.toFixed(1) : Math.round(v));
function teamSection() {
  const L = S.levels, head = `<section class="team"><header><h2>Đội hình trung bình theo wave</h2><select data-camp="1" aria-label="Camp">${S.camps.map(c => `<option value="${c.i}" ${c.i === S.camp.i ? 'selected' : ''}>Camp ${c.i}: ${esc(c.name)}</option>`).join('')}</select></header>`;
  if (!L.team) return head + '<p class="note">Dashboard đang chạy bản cũ, chưa có phần này. <button data-act="restart">Nạp lại code</button></p></section>';
  const W = teamWaves(), a = W[0], z = W[W.length - 1], top = Math.max(...W.map(w => w.power)), n = W.length;
  const row = (name, f, cls = '') => `<tr class="${cls}"><th>${name}</th>${W.map((w, i) => `<td data-tip="team:${i}">${f(w)}</td>`).join('')}</tr>`;
  let h = head + `<div class="ends"><div>Wave 1<b>${worth(a.power)}</b>${worth(a.count)} hero trên sân</div><div>Wave ${n}<b>${worth(z.power)}</b>${worth(z.count)} hero trên sân</div><div class="ratio">Cuối mạnh gấp<b>${times(z.power / a.power)}</b>so với đầu camp</div></div>` +
    `<div class="key"><span>Sức mạnh, tính bằng số hero cấp 1:</span>${[1, 2, 3, 4].map(f => `<span class="f${f}"><i></i>Dạng ${f}</span>`).join('')}</div><table><thead>` +
    row('', w => `<div class="col">${w.forms.map((v, f) => v > 0 ? `<i class="f${f + 1}" style="height:${100 * v / top}%"></i>` : '').join('')}</div>`, 'bars') +
    `<tr class="wn"><th>Wave</th>${W.map((w, i) => `<th scope="col" class="${w.type}" title="Wave ${WAVE[w.type]}">${i + 1}</th>`).join('')}</tr></thead><tbody>` +
    row('Quy ra cấp 1', w => worth(w.power), 'sum') + row('So với wave 1', w => times(w.power / a.power)) + row('Số hero', w => worth(w.count), 'gap');
  for (let i = L.xp.length - 1; i >= 0; i--)
    if (W.some(w => w.n[i] >= 0.05)) h += row(`<b>Cấp ${i + 1}</b> = ${+L.stats[i].toFixed(1)}`, w => w.n[i] >= 0.05 ? `<span style="--a:${Math.round(12 + 50 * Math.min(1, w.n[i] / 2))}%">${w.n[i].toFixed(1)}</span>` : '', 'f' + L.forms[i]);
  return h + `</tbody></table><p class="note">Các dòng cấp: số hero trung bình ở cấp đó lúc vào trận. "Cấp 10 = 3.1" nghĩa là 1 con cấp 10 có HP và ATK bằng 3.1 con cấp 1.<br>` +
    `Ước lượng từ 300 lượt chơi thử của người chơi trung bình: quay slot, absorb, mua thẻ theo luật thật, coi như wave nào cũng thắng. Chưa tính sức mạnh từ skill, thẻ và rank hero.</p></section>`;
}
function teamTip(i) {
  const w = teamWaves()[i];
  return `<h2>Wave ${i + 1}</h2><span class="${w.type}-t">${WAVE[w.type]}</span><dl>` + w.forms.map((v, f) => v > 0 ? `<dt>Dạng ${f + 1}</dt><dd>${worth(v)}<span>${w.heads[f].toFixed(1)} hero, ${Math.round(100 * v / w.power)}%</span></dd>` : '').reverse().join('') +
    `<dt>Quy ra cấp 1</dt><dd>${worth(w.power)}<span>${worth(w.count)} hero</span></dd></dl>`;
}
function renderLevels() {
  const L = S.levels, p = $('#levels');
  if (!L) { p.innerHTML = '<p>Dashboard đang chạy bản cũ, chưa có trang này. <button data-act="restart">Nạp lại code</button></p>'; return; }
  const n = L.xp.length, R = L.rules, step = L.xp.map((x, i) => i ? x - L.xp[i - 1] : 0), max = Math.max(...step), off = S.locks.levels ? 'disabled' : '', offR = S.locks.level_rules ? 'disabled' : '';
  const box = (attr, name, v, o) => `<input inputmode="decimal" ${attr} aria-label="${name}" value="${v}" ${o}>`;
  const rule = (k, name) => box(`data-rule="${k}"`, name, R[k], offR);
  let h = '<div class="left">' + teamSection() + `<section><h2>XP từng level</h2><table class="lv"><thead><tr><th>Level</th><th title="XP cần thêm so với level trước. Sửa ở đây thì các level sau dời theo.">XP thêm</th><th></th><th title="Tổng XP để đạt level này. Sửa ở đây thì các level khác giữ nguyên.">Tổng XP</th>` +
    `<th title="Số hero mới cùng loại phải absorb để lên từ level 1">Hero trùng</th><th title="Số hero mới khác loại phải absorb để lên từ level 1">Hero khác</th><th title="So với level 1">HP, ATK</th></tr></thead><tbody>`;
  L.xp.forEach((x, i) => {
    const l = i + 1, f = L.forms[i], evolves = i && f > L.forms[i - 1];
    h += `<tr class="f${f}${evolves ? ' evolves' : ''}"><th><b>${l}</b>${evolves ? `<em>Dạng ${f}</em>` : i ? '' : '<em>Hero mới</em>'}</th><td>${i ? box(`data-step="${i}"`, 'XP thêm để lên level ' + l, step[i], off) : ''}</td>` +
      `<td class="bar"><i style="width:${100 * step[i] / max}%"></i></td><td>${box(`data-xp="${i}"`, 'Tổng XP của level ' + l, x, off)}</td><td class="val">${i ? L.same[i] : ''}</td><td class="val">${i ? L.other[i] : ''}</td><td class="val">×${+L.stats[i].toFixed(2)}</td></tr>`;
  });
  h += `</tbody></table><div class="acts"><button data-act="levelNew" ${off || (n < L.most ? '' : 'disabled')}>+ Level</button><button data-act="levelDel" ${off || (n > R.evolve_level_4 ? '' : 'disabled')} title="Không bớt được qua level tiến hóa cuối">Bỏ level ${n}</button></div></section></div><section class="tune">`;
  h += `<h2>Tiến hóa</h2><table><thead><tr><th></th><th>Từ level</th><th>Nhân HP, ATK</th></tr></thead><tbody>` +
    [2, 3, 4].map(f => `<tr class="f${f}"><th><i></i>Dạng ${f}</th><td>${rule('evolve_level_' + f, `Level lên dạng ${f}`)}</td><td>${rule('evolve_stat_' + f, `Hệ số HP và ATK của dạng ${f}`)}</td></tr>`).join('') +
    '</tbody></table><p class="note">Mỗi lần tiến hóa hero được chọn 1 trong 2 skill.</p>';
  h += `<h2>HP và ATK</h2><table><tbody><tr><th title="0.1 = +10% so với level trước">Tăng mỗi level</th><td>${rule('stat_per_level', 'HP và ATK tăng mỗi level')}</td></tr></tbody></table><p class="note">0.1 = +10% so với level trước, cộng dồn: level thấp tăng ít, level cao tăng nhiều.</p>`;
  h += `<h2>Tốc độ chung</h2><div class="scale"><label>Nhân XP cần với ${box('data-scale="1"', 'Hệ số nhân XP cần', scale, off)}</label><button data-act="scale" ${off}>Áp dụng</button></div>` +
    `<p class="note">Dưới 1 thì lên level nhanh hơn, trên 1 thì chậm hơn. XP làm tròn, mỗi level cách nhau ít nhất 1 XP.</p>`;
  h += `<h2>Absorb</h2><table><tbody><tr><th>XP thưởng khi trùng loại</th><td>${rule('same_hero_bonus', 'XP thưởng khi absorb hero trùng loại')}</td></tr></tbody></table>` +
    `<p class="note">Hero giữ lại nhận hết XP của hero bị absorb. Nếu trùng loại thì được cộng thêm XP thưởng ở trên.</p><table class="gain"><thead><tr><th>Absorb 1 con</th><th>Khác loại</th><th>Trùng loại</th></tr></thead><tbody>` +
    [1, R.evolve_level_2].map(l => [l, L.xp[l - 1]]).map(([l, x]) => `<tr><th>${l === 1 ? 'Hero mới' : 'Hero level ' + l}</th><td class="val">${x} XP</td><td class="val">${x} + <b>${R.same_hero_bonus}</b> = ${x + R.same_hero_bonus} XP</td></tr>`).join('') + '</tbody></table>';
  h += '</section>';
  redraw(p, h);
}
function renderStatus() {
  const [c, text] = { ok: ['--green', 'Unity đã nạp'], play: ['--green', page === 'level' ? 'Unity đang Play: đã áp dụng' : 'Unity đang Play: áp dụng từ wave sau'], wait: ['--yellow', 'Đã lưu, chờ Unity nạp'], old: ['--orange', 'Đã lưu. Bấm vào cửa sổ Unity để bật tự nạp'], off: ['--steel', 'Đã lưu. Unity chưa mở'] }[S.unity];
  const y = $('#sync'); y.style.setProperty('--c', `var(${c})`); y.textContent = text;
  $('#undo').disabled = !past.length; $('#redo').disabled = !future.length;
  const LOCKED = { enemies: 'sửa chỉ số quái', waves: 'xếp wave', campaigns: 'sửa hệ số camp', wave_scale: 'sửa scale theo wave', battle_rules: 'sửa luật trận', levels: 'sửa XP từng level', level_rules: 'sửa luật absorb, chỉ số và tiến hóa' };
  $('#notes').innerHTML = Object.keys(LOCKED).filter(f => S.locks[f]).map(f => `<div><span><b>${f}.csv</b> đang mở trong ${esc(S.locks[f])}. Đóng file đó thì mới ${LOCKED[f]} ở đây được.</span></div>`).join('') + (!S.rules ? '<div>Dashboard đang chạy bản cũ. <button data-act="restart">Nạp lại code</button></div>' : S.stale ? '<div>Code game vừa đổi, số ở đây đang tính theo code cũ. <button data-act="restart">Nạp lại code</button></div>' : '') + S.problems.map(p => `<div class="bad">${esc(p)}</div>`).join('');
}
function render() {
  $('#camps').innerHTML = S.camps.map(c => `<button data-act="camp" data-n="${c.i}" aria-current="${c.i === S.camp.i}"><b>${c.i}</b>${esc(c.name)}</button>`).join('');
  $('#pages').innerHTML = PAGES.map(([k, n]) => `<button data-act="page" data-n="${k}" aria-current="${page === k}">${n}</button>`).join('');
  const show = S.rules ? page : '';      // an old server has nothing for these pages: only the button to load the new code
  $('#camps').hidden = $('main').hidden = show !== 'wave'; $('#monsters').hidden = show !== 'mon'; $('#rules').hidden = show !== 'rule'; $('#levels').hidden = show !== 'level'; $('#assets').hidden = show !== 'asset'; $('#cards').hidden = show !== 'card';
  tip(null); renderStatus();
  if (!show) return;
  if (page === 'wave') { renderWaves(); renderTurns(); renderPanel(); renderMap(); } else renderPage();
  history.replaceState(null, '', `#${S.camp.i}/${wave}/${view}${page === 'wave' ? '' : '/' + page}${page === 'asset' ? Assets.path() : page === 'card' ? Cards.path() : ''}`);
}
/// The part of the page with the inputs.
const renderPage = () => ({ wave: renderPanel, mon: renderMonsters, rule: renderRules, level: renderLevels, asset: Assets.show, card: Cards.show })[page]();

// ---------------- hover card ----------------
function tip(id, x, y) {
  const t = $('#tip');
  if (!id || !S) { t.hidden = true; t.dataset.id = ''; return; }
  if (t.dataset.id !== id && id.startsWith('team:')) { t.innerHTML = teamTip(+id.slice(5)); t.dataset.id = id; }
  else if (t.dataset.id !== id && id.startsWith('grow:')) { t.innerHTML = growTip(+id.slice(5)); t.dataset.id = id; }
  else if (t.dataset.id !== id) {
    const e = foe[id], r = real(id), w = wave - 1, b = e.base, [sh, sa] = scaleOf(id), by = s => s === 1 ? '' : ', wave ×' + s;
    const line = (k, v, s) => `<dt>${k}</dt><dd>${v}${s ? `<span>${s}</span>` : ''}</dd>`;
    t.innerHTML = `<h2>${esc(e.name)}</h2><span class="${e.type}-t">${TYPE[e.type]}</span> · ${e.melee ? 'cận chiến' : 'đánh xa'} · wave ${wave}<dl>` +
      line('HP', Math.round(r.hp[w]), 'gốc ' + b.hp + by(sh)) + (r.shield[w] ? line('Khiên', Math.round(r.shield[w])) : '') + line('ATK', atkText(r.atk[w]), 'gốc ' + b.atk + by(sa)) + line('DPS', num(r.atk[w] / r.interval, 1), '1 đòn / ' + r.interval.toFixed(2) + 's') +
      line('Giáp', num(r.armor), '−' + +(r.cut * 100).toFixed(1) + '% sát thương') + line('Tầm đánh', num(r.range, 2) + ' ô') + line('Tốc chạy', num(r.move, 2) + ' ô/s') +
      (r.cd ? line('Hồi chiêu', num(r.cd, 1) + 's') : '') + (b.knockback ? line('Đẩy lùi', Math.round(b.knockback * 100) + '%') : '') + '</dl>' +
      (e.traits.length ? '<ul>' + e.traits.map(([, n, d]) => `<li><b>${esc(n)}</b> ${esc(d)}</li>`).join('') + '</ul>' : '');
    t.dataset.id = id;
  }
  t.hidden = false;
  const W = t.offsetWidth, H = t.offsetHeight;
  t.style.left = (x + 18 + W > innerWidth ? x - W - 14 : x + 18) + 'px';
  t.style.top = Math.max(8, Math.min(innerHeight - H - 8, y - 24)) + 'px';
}
let toastT; function toast(s) { const t = $('#toast'); t.textContent = s; t.hidden = false; clearTimeout(toastT); toastT = setTimeout(() => t.hidden = true, 5000); }
function offline(on) { if (on) { const y = $('#sync'); y.style.setProperty('--c', 'var(--red)'); y.textContent = 'Mất kết nối. Mở lại Tools/balance/start.cmd'; } }

// ---------------- input ----------------
document.addEventListener('click', e => { const b = !e.target.closest('label, input, select') && e.target.closest('[data-act]'); if (b && !b.disabled) acts[b.dataset.act](b.dataset); });
document.addEventListener('pointermove', e => { const u = e.target.closest && !e.buttons && e.target.closest('[data-tip]'); tip(u ? u.dataset.tip : null, e.clientX, e.clientY); });
document.addEventListener('toggle', e => { if (e.target.tagName === 'DETAILS') more = e.target.open; }, true);
document.addEventListener('change', e => {
  if (e.target.closest('#assets, #cards')) return;      // these pages save their own notes
  const i = e.target, d = i.dataset, id = d.id || sel, v = i.type === 'checkbox' ? +i.checked : parseFloat(i.value.replace(',', '.'));
  if (d.word) { setCell('enemies', id, d.word, i.value.trim(), foe[id][d.word]); return; }
  if (d.ramp && i.value.trim() === '') { ramp[d.ramp] = ''; return; }
  if (!isFinite(v)) { toast('Cần nhập một con số.'); render(); return; }
  if (d.camp) acts.camp({ n: v });
  else if (d.scale) scale = v;
  else if (d.ramp) ramp[d.ramp] = v;
  else if (d.ws) edit(ws => { ws[d.ws].scale[d.k] = v; });
  else if (d.battle) setCell('battle_rules', d.battle, 'value', v, S.rules[d.battle]);
  else if (d.rule) setCell('level_rules', d.rule, 'value', v, S.levels.rules[d.rule]);
  else if (d.xp) editLevels(xp => { xp[d.xp] = v; });
  else if (d.step) editLevels(xp => { const by = v - (xp[d.step] - xp[d.step - 1]); for (let j = +d.step; j < xp.length; j++) xp[j] += by; });
  else if (d.cell) setCell('enemies', id, d.cell, v, foe[id].base[d.cell]);
  else if (d.mult) setCell('campaigns', S.camp.i, d.mult, v, S.camp.mult[d.mult]);
  else if (d.real) { const b = foe[id].base[d.real]; setCell('enemies', id, d.real, +(b * v / real(id)[d.real][wave - 1]).toFixed(d.real === 'hp' ? 1 : 2), b); }
});
document.addEventListener('keydown', e => {
  const typing = /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName) && e.target.type !== 'checkbox';
  if (typing) { if (e.key === 'Enter' && e.target.tagName === 'INPUT') e.target.blur(); return; }
  const k = e.key.toLowerCase();
  if (e.ctrlKey && (k === 'z' || k === 'y')) { e.preventDefault(); k === 'y' || e.shiftKey ? redo() : undo(); }
  else if (page !== 'wave') return;
  else if (S && !e.ctrlKey && !e.altKey && (k === 'arrowup' || k === 'arrowdown')) { const n = wave + (k === 'arrowup' ? -1 : 1); if (n >= 1 && n <= S.camp.waves.length) { e.preventDefault(); acts.wave({ n }); } }
  else if (S && !e.ctrlKey && !e.altKey && (k === 'arrowleft' || k === 'arrowright')) { const n = view + (k === 'arrowleft' ? -1 : 1); if (n >= 0 && n <= turnsShown().length) { e.preventDefault(); acts.view({ n }); } }
});
// drag a monster from the list, or one already on the map to another turn (Shift = all of its kind)
let drag = null, over = null;
const dropAt = e => e.target.closest && (e.target.closest('[data-drop]') || e.target.closest('#map'));
const mark = el => { if (over !== el) { over && over.classList.remove('over'); over = el; el && el.classList.add('over'); } };
/// In the whole-wave view the monsters lie above the bands: find the band by height.
function dropTurn(el, e) {
  if (el.dataset.drop) return [el, +el.dataset.drop];
  if (view) return [el, view];
  const b = [...document.querySelectorAll('.band')].find(b => { const r = b.getBoundingClientRect(); return e.clientY >= r.top && e.clientY < r.bottom; });
  return b ? [b, +b.dataset.drop] : [null, 0];
}
document.addEventListener('dragstart', e => { const u = e.target.closest('[data-id]'); if (!u) return; drag = { id: u.dataset.id, from: +(u.dataset.turn || 0) }; e.dataTransfer.setData('text/plain', drag.id); tip(null); });
document.addEventListener('dragover', e => { const el = drag && dropAt(e); if (!el) { mark(null); return; } const [b] = dropTurn(el, e); mark(b); if (b) e.preventDefault(); });
document.addEventListener('drop', e => {
  const el = drag && dropAt(e); if (!el) return; e.preventDefault();
  const [, t] = dropTurn(el, e), { id, from } = drag; mark(null); drag = null; if (!t) return;
  if (!from) { turn = t; sel = id; add(id, t); }
  else { const u = cur().turns[from - 1].find(u => u[0] === id); if (u) { turn = t; sel = id; moveUnit(id, from, t, e.shiftKey ? u[1] : 1); } }
});
document.addEventListener('dragend', () => { drag = null; mark(null); });
new ResizeObserver(() => S && S.rules && page === 'wave' && renderMap()).observe($('#mapbox'));

/// Picks up what other programs change: the files, locks, Unity taking the change, new game code.
async function poll() {
  try {
    const s = await ask('/api/status'), i = document.activeElement, typing = i && i.tagName === 'INPUT' && i.value !== i.defaultValue;
    if (!S) await start();
    else if (s.v !== S.v && !typing) enqueue(() => load());
    else {
      const locks = JSON.stringify(s.locks) !== JSON.stringify(S.locks);
      Object.assign(S, { locks: s.locks, unity: s.unity, stale: s.stale, problems: s.problems });
      renderStatus(); if (locks && !typing && S.rules) renderPage();
    }
  } catch (e) { /* shown by offline() */ }
  setTimeout(poll, 1200);
}
async function start() {
  for (const a of (await (await fetch('/art/units.json')).json()).items) art[a.id] = a;
  document.head.append(Object.assign(document.createElement('style'), { textContent: Object.values(art).map(idleCss).join('\n') }));
  const [c, w, v, p, ...rest] = location.hash.slice(1).split('/');
  wave = +w || 1; view = +v || 0; if (view) turn = view; page = PAGES.some(x => x[0] === p) ? p : 'wave'; (page === 'card' ? Cards : Assets).open(rest);
  await load(+c || 1);
}
poll();
