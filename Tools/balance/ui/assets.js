'use strict';
// The page "Asset": everything drawn or recorded for one unit, by category, with a verdict and a note for each asset.
// Who is in the game comes from the server (Db.cs). Which effect belongs to which attack or skill is written in asset_fx.js.
const Assets = (() => {
  const CATS = [['concept', 'Concept'], ['sprite', 'Sprite & animation'], ['icon', 'Icon & chân dung'], ['fx', 'VFX & đạn'], ['summon', 'Lính triệu hồi'], ['cutin', 'Cut-in tiến hóa'], ['home', 'Màn Home'], ['sound', 'Âm thanh']];
  const BACKS = [['map', 'Map'], ['grass', 'Cỏ'], ['dark', 'Tối'], ['light', 'Sáng']], SPEEDS = [[1, '1×'], [0.5, '½'], [0.2, '⅕'], [0, 'Dừng']];
  /// Concept/ToonVector_v03/units has one picture per hero form and monster (python ArtSource/toon/showcase.py).
  const BOSSES = ['thorn_boar', 'mire_gnash', 'sand_tyrant', 'rock_cinderjaw', 'howl_moonfang', 'band_raven', 'fort_king'], BOSS_GIFS = ['1_Redthorn_Boar', '2_Gnash_the_Maw', '3_Sun_Tyrant', '4_Cinderjaw', '5_Moonfang', '6_Raven_Queen', '7_King_Gorrum'];

  let D, U = {}, OLD = {}, V = {}, FB = {}, files, list = [], byKey = {};
  let scope = 'H_KNIGHT', cat = '', back = 'map', speed = 1, shownAs = '', ver = Date.now();
  const root = () => document.querySelector('#assets'), html = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const url = f => '/' + encodeURI(f) + '?v=' + ver;

  // ---------------- animations: { src, frames, times, count, box } ----------------
  const cut = (r, i) => ({ x: r[i * 6], y: r[i * 6 + 1], w: r[i * 6 + 2], h: r[i * 6 + 3], ox: r[i * 6 + 4], oy: r[i * 6 + 5] });
  const frameOf = (m, i) => m.rects ? cut(m.rects, i) : { x: i % m.cols * m.fw, y: Math.floor(i / m.cols) * m.fh, w: m.fw, h: m.fh, ox: 0, oy: 0 };
  const span = (from, n, f) => Array.from({ length: n }, (_, i) => f(from + i));
  /// box: how far the drawing reaches around the feet, so that all forms of a hero stand on one line at one scale.
  const reach = ms => { const f = g => Math.max(...ms.map(g)); return { l: f(m => m.pivotX * m.fw), r: f(m => (1 - m.pivotX) * m.fw), t: f(m => (1 - m.pivotY) * m.fh), b: f(m => m.pivotY * m.fh) }; };
  function clip(id, a, times, box, rest) {
    const m = U[id], o = { src: `art/Units/${id}.png`, frames: span(a.start, a.count, i => frameOf(m, i)), times, count: a.count, box, px: m.pivotX * m.fw, py: (1 - m.pivotY) * m.fh };
    if (rest) { o.frames.push(frameOf(m, m.idle.start)); o.times = [...times, 600]; }      // back to standing before it starts again
    return o;
  }
  const whole = (src, m, frames, times) => ({ src, frames, times, count: frames.length, box: { l: 0, r: m.fw, t: 0, b: m.fh }, px: 0, py: 0 });
  function effect(key) {
    const m = V[key], o = whole(`art/Vfx/${m.file}.png`, m, span(0, m.frames, i => frameOf(m, i)), Array(m.frames).fill(1000 / m.fps));
    if (!m.loop) { o.frames.push(null); o.times.push(450); }
    return o;
  }
  const strip = (src, n, w, h, fps) => whole(src, { fw: w, fh: h }, span(0, n, i => ({ x: i * w, y: 0, w, h, ox: 0, oy: 0 })), Array(n).fill(1000 / fps));
  const even = (n, s) => Array(n).fill(s * 1000 / n);

  // ---------------- the list of assets ----------------
  /// key names the asset, not the unit: an effect two heroes share is one asset with one verdict.
  const item = (cat, sect, key, name, files, draw, more) => ({ cat, sect, key, name, files: [].concat(files), draw, ...more });
  const img = f => ({ type: 'img', src: f });
  const anim = (...a) => ({ type: 'anim', anims: a });

  /// The assets of one action, from a line of FX.
  function act(sect, line, foe) {
    const out = [];
    for (const t of line.split(' ').filter(Boolean)) {
      const kind = t[0]; let k = t.slice(2);
      if (k === '@hit') k = foe.hit; else if (k === '@self') k = foe.id; else if (k === '@proj') k = !foe.melee && files.has(`art/Props/${foe.id}.png`) ? foe.id : foe.proj;
      if (kind === 'v') out.push(fxItem(sect, k));
      else if (kind === 'p') out.push(item('fx', sect, 'prop/' + k, k, `art/Props/${k}.png`, img(`art/Props/${k}.png`), { tag: k.startsWith('telegraph') ? 'báo chiêu' : 'đạn' }));
      else if (kind === 'c') out.push(item('fx', sect, 'code/' + sect.id, k.replace(/_/g, ' '), [], { type: 'none', text: 'Vẽ bằng code, không có file' }));
      else if (kind === 's') out.push(item('sound', { id: 'sound', name: '' }, 'audio/' + k, k, `audio/${k}.wav`, { type: 'audio', src: `audio/${k}.wav` }, { use: sect.name }));
      else if (kind === 'u') { const s = D.summons.find(s => s.id === k); out.push(item('fx', sect, 'link/' + k, s.name, [], anim(idle(s.art)), { ref: true, to: k, tag: 'lính triệu hồi' })); }
    }
    if (!out.some(i => i.cat === 'fx')) out.push(item('fx', sect, 'nofx/' + sect.id, 'Chưa có hiệu ứng riêng', [], { type: 'none', text: 'Không có VFX' }));
    return out;
  }
  function fxItem(sect, k) {
    const turned = Object.keys(V).filter(x => x.replace(/_\d+$/, '') === k);      // drawn in seven directions
    const keys = V[k] ? (turned.length > 1 ? turned : [k]) : [];
    return item('fx', sect, 'vfx/' + k, k, keys.length ? keys.map(x => `art/Vfx/${V[x].file}.png`) : `art/Vfx/${k}.png`, keys.length ? anim(...keys.map(effect)) : { type: 'none', text: 'Thiếu file' }, { wide: keys.length > 1, tag: keys.length > 1 ? keys.length + ' hướng' : V[k] && V[k].loop ? 'lặp' : '' });
  }
  const idle = (id, box) => clip(id, U[id].idle, Array(U[id].idle.count).fill(1000 / U[id].idle.fps), box || reach([U[id]]));

  function sprites(forms) {      // forms: [[sheet, title]]
    const out = [], box = reach(forms.map(f => U[f[0]])), add = (clipId, title, desc, make) => { for (const [id, name] of forms) { const a = make(U[id], id); if (a) out.push(item('sprite', { id: clipId, name: title, desc, cols: forms.length }, `unit/${id}/${clipId}`, name || title, `art/Units/${id}.png`, anim(a))); } };
    add('idle', 'Đứng yên', '', (m, id) => idle(id, box));
    add('walk', 'Chạy', '', (m, id) => clip(id, m.walk, Array(m.walk.count).fill(1000 / m.walk.fps), box));
    add('attack', 'Đánh thường', 'Trúng đòn ở frame 3.', (m, id) => clip(id, m.attack, even(m.attack.count, m.front ? 0.48 : 0.3), box, true));
    add('shieldBash', 'Pose Shield Bash', '', (m, id) => m.shieldBash && clip(id, m.shieldBash, [90, 130, 100, 90, 100, 90], box, true));
    add('powerShot', 'Pose Power Shot', '', (m, id) => m.powerShot && clip(id, m.powerShot, [150, 350, 100], box, true));
    add('skill', 'Tung skill', '', (m, id) => m.skill && clip(id, m.skill, m.skill.ms, box, true));
    return out;
  }
  /// most: the side of the largest icon of the group, so that all of them show at one scale.
  function iconAnim(id, most) { const m = U[id], k = m.icon * m.iconK, s = most || k; return { ...strip(`art/Units/${id}_icon.png`, m.idle.count, k, k, m.idle.fps), box: { l: s / 2, r: s / 2, t: s, b: 0 }, px: k / 2, py: k }; }
  function pixels(forms) {      // the art before the toon style, to compare with
    const have = forms.filter(f => OLD[f[0]]); if (!have.length) return [];
    const box = reach(have.map(f => OLD[f[0]])), blocky = Math.max(1, Math.floor(160 / (box.t + box.b)));
    return have.map(([id, name]) => {
      const m = OLD[id], a = { src: `old/Units/${id}.png`, frames: span(m.idle.start, m.idle.count, i => frameOf(m, i)), times: Array(m.idle.count).fill(1000 / m.idle.fps), count: m.idle.count, box, px: m.pivotX * m.fw, py: (1 - m.pivotY) * m.fh, blocky };
      return item('concept', { id: 'pixel', name: 'Bản pixel cũ', desc: 'Để so sánh, không còn dùng trong game.', cols: forms.length }, 'pixel/' + id, name, a.src, anim(a), { ref: true });
    });
  }
  const TOON = { id: 'toon', name: 'Concept toon', desc: 'Bản đã chốt để vẽ asset hiện tại.' };

  function heroUnit(h, n) {
    const k = h.art.replace('hero_', ''), forms = h.forms.map((f, i) => [`${h.art}_f${i + 1}`, `Dạng ${i + 1}: ${f}`]), items = [], concept = id => `concept/ToonVector_v03/units/${id}.png`;
    forms.forEach(([id, name], i) => items.push(item('concept', { ...TOON, cols: 4 }, 'concept/' + id, name, concept(id), img(concept(id)))));
    const skillArt = { knight: ['Concept Shield Bash', 'ShieldBash_v01/01_shield_bash_3_frame.png', 'ShieldBash_v01/02_shield_bash.gif'], bow: ['Concept Power Shot', 'PowerShot_v01/01_power_shot.png', 'PowerShot_v01/02_power_shot.gif'] }[k];
    if (skillArt) skillArt.slice(1).forEach((f, i) => items.push(item('concept', { id: 'skill', name: skillArt[0], desc: 'Vẽ từ thời pixel, dùng để chốt pose.' }, 'concept/' + k + '_skill' + i, i ? 'Chuyển động' : 'Từng frame', 'concept/' + f, img('concept/' + f), { wide: true })));
    items.push(...pixels(forms), ...sprites(forms));
    forms.forEach(([id, name]) => items.push(item('icon', { id: 'full', name: 'Icon toàn thân', desc: 'Màn hero, team, popup.', cols: 4 }, 'icon/' + id, name, `art/Units/${id}_icon.png`, anim(iconAnim(id, Math.max(...forms.map(f => U[f[0]].icon * U[f[0]].iconK)))))));
    forms.forEach(([id, name]) => items.push(item('icon', { id: 'face', name: 'Mặt', desc: 'Chân dung nhỏ.', cols: 4 }, 'face/' + id, name, `art/Units/${id}_face.png`, img(`art/Units/${id}_face.png`))));
    const other = { id: 'other', name: 'Dùng chung 4 dạng', desc: '', cols: 4 }, pic = (key, name, f) => items.push(item('icon', other, key, name, f, img(f)));
    pic('portrait/' + h.art, 'Ảnh thẻ hero', `art/Portraits/${h.art}.png`); pic('slot/' + h.art, 'Biểu tượng slot', `art/Slot/${h.art}.png`); pic('shard/' + k, 'Shard', `art/Icons/shard_${k}.png`); pic('role/' + h.role, 'Vai trò: ' + h.role, `art/Icons/role_${h.role.toLowerCase()}.png`);
    h.skills.forEach((s, i) => items.push(item('icon', { id: 'skills', name: 'Icon skill', desc: 'Mỗi lần tiến hóa chọn 1 trong 2.' }, 'skill/' + s.id, s.name, [`art/Skills/${s.id}.png`, `art/Skills/Field/${s.id}.png`], img(`art/Skills/${s.id}.png`), { tag: 'dạng ' + (2 + (i >> 1)) })));
    const [atk, trait] = FX.hero[h.id];
    items.push(...act({ id: h.id + '_attack', name: 'Đánh thường' }, atk));
    items.push(...act({ id: h.id + '_trait', name: h.trait, tag: 'Nội tại', desc: h.traitDesc }, trait));
    for (const s of h.skills) items.push(...act({ id: s.id, name: s.name, tag: s.kind, desc: s.desc, icon: `art/Skills/${s.id}.png` }, FX.skill[s.id] || ''));
    const calls = [...new Set(items.filter(i => i.to).map(i => i.to))];
    for (const id of calls) { const s = D.summons.find(s => s.id === id); items.push(item('summon', { id: 'summon', name: '', desc: '' }, 'link/' + id, s.name, [], anim(idle(s.art)), { ref: true, to: id, tag: 'bấm để xem đủ' })); }
    for (let f = 2; f <= 4; f++) items.push(item('cutin', { id: 'cutin', name: '', hero: h.id }, `cutin/${k}_f${f}`, forms[f - 1][1], [f - 1, f].map(x => `art/Cutin/${k}_f${x}.png`).filter(p => files.has(p)), { type: 'cut', form: f }));
    forms.forEach(([id, name]) => items.push(item('home', { id: 'march', name: 'Đi trên màn Home', desc: 'Nhìn từ sau lưng.', cols: 4 }, 'home/' + id, name, `art/Home/Walk/${id}.png`, anim(strip(`art/Home/Walk/${id}.png`, 8, 432, 288, 9.44)))));
    return { id: h.id, name: h.name, sub: `${h.title} · ${h.role}`, face: `art/Units/${h.art}_f1_face.png`, group: 'hero', theme: 'bg_meadow', items };
  }
  function summonUnit(s) {
    const items = [...pixels([[s.art, s.name]]), ...sprites([[s.art, '']]), item('icon', { id: 'full', name: 'Icon toàn thân', desc: '' }, 'icon/' + s.art, s.name, `art/Units/${s.art}_icon.png`, anim(iconAnim(s.art))), ...act({ id: s.id + '_attack', name: 'Đánh thường' }, FX.summon[s.id])];
    const owner = list.find(u => u.items.some(i => i.to === s.id));
    return { id: s.id, name: s.name, sub: owner ? 'Lính của ' + owner.name : 'Lính triệu hồi', icon: s.art, group: 'sum', theme: 'bg_meadow', items };
  }
  function foeUnit(e) {
    const short = e.id.replace('mon_', ''), items = [], camp = D.camps.find(c => c.i === e.home), boss = BOSSES.indexOf(short), concept = `concept/ToonVector_v03/units/${e.id}.png`;
    items.push(item('concept', TOON, 'concept/' + e.id, e.name, concept, img(concept)));
    if (boss >= 0) { const f = `concept/Boss_v02/${short}.webp`; items.push(item('concept', { id: 'boss2', name: 'Concept boss mới', desc: 'Chuỗi đòn đánh dùng làm mẫu cho bản vẽ hiện tại (ArtSource/toon/bosses.py).' }, 'concept/' + e.id + '_v02', 'Đòn đánh', f, img(f), { wide: true })); }
    if (boss >= 0) { const f = `concept/BossFront_v02/anim/${BOSS_GIFS[boss]}.gif`; items.push(item('concept', { id: 'boss', name: 'Concept boss nhìn chính diện', desc: 'Vẽ từ thời pixel, dùng để chốt dáng và đòn đánh.' }, 'concept/' + e.id + '_front', 'Chuyển động', f, img(f), { wide: true })); }
    if (['thorn_boar', 'mire_gnash', 'howl_moonfang'].includes(short)) { const f = 'concept/BossAngles_v01/Boar-Gnash-Moonfang.png'; items.push(item('concept', { id: 'boss', name: 'Concept boss nhìn chính diện', desc: '' }, 'concept/boss_angles', 'Các góc nhìn', f, img(f))); }
    items.push(...pixels([[e.id, e.name]]), ...sprites([[e.id, '']]));
    items.push(item('icon', { id: 'full', name: 'Icon toàn thân', desc: 'Trang campaign, popup quái.' }, 'icon/' + e.id, e.name, `art/Units/${e.id}_icon.png`, anim(iconAnim(e.id))));
    for (const [ic, name, desc] of e.traits) items.push(item('icon', { id: 'traits', name: 'Icon đặc tính', desc: '' }, 'trait/' + ic, name, `art/Icons/${ic}.png`, img(`art/Icons/${ic}.png`), { tip: desc }));
    const runs = e.traits.some(t => t[0] === 'tr_run');
    const atk = runs ? 'v:explosion_small s:wall_hit' : e.bomber ? 'v:@self s:explosion' : FX.blow[e.id] || (e.melee ? 'v:@hit s:hit_melee' : e.splash ? 'p:@proj v:@self s:hit_heavy' : `p:@proj v:@hit s:${e.type === 'BOSS' ? 'hit_heavy' : 'hit_arrow'}`);
    items.push(...act({ id: e.id + '_attack', name: runs ? 'Chạm tường' : e.bomber ? 'Tự nổ' : 'Đánh thường' }, atk, e));
    if (e.skill && FX.foe[e.skill]) { const [name, line] = FX.foe[e.skill], t = e.traits.find(t => t[1] === 'Skill'); items.push(...act({ id: e.id + '_skill', name, tag: 'Skill', desc: t ? t[2] : '' }, line, e)); }
    if (boss >= 0 && camp) { const f = `art/Home/March/${camp.theme} 1.png`; items.push(item('home', { id: 'castle', name: 'Pháo đài của boss', desc: 'Nền xa của màn Home ở camp này.' }, 'castle/' + e.id, camp.name, f, img(f))); }
    return { id: e.id, name: e.name, sub: `${{ NORMAL: 'Quái thường', ELITE: 'Elite', BOSS: 'Boss', RAID_BOSS: 'Raid boss', OBJECT: 'Vật thể' }[e.type]}${camp ? ' · ' + camp.name : ''}`, icon: e.id, type: e.type, group: 'camp' + e.home, theme: camp ? camp.theme : 'bg_meadow', items };
  }
  function commonUnit() {
    const items = FX.common.flatMap(([name, desc, line], i) => act({ id: 'common' + i, name, desc }, line)), used = new Set([...list.flatMap(u => u.items), ...items].flatMap(i => i.files));
    const left = Object.keys(V).filter(k => !used.has(`art/Vfx/${V[k].file}.png`)), sect = { id: 'unused', name: 'Không unit nào dùng', desc: 'Có file nhưng code trận đấu không gọi tới.' };
    for (const k of new Set(left.map(k => k.replace(/_\d+$/, '')))) items.push(fxItem(sect, k));
    for (const f of files) { const m = /^art\/Props\/([a-z_]+)\.png$/.exec(f); if (m && !used.has(f) && !['shadow', 'white', 'training_dummy'].includes(m[1])) items.push(item('fx', sect, 'prop/' + m[1], m[1], f, img(f), { tag: 'đạn' })); }
    return { id: 'common', name: 'VFX dùng chung', sub: 'Không thuộc riêng unit nào', face: 'art/Icons/swords.png', group: 'common', theme: 'bg_meadow', items };
  }

  async function load() {
    const get = async u => { const r = await fetch(u); if (!r.ok) throw new Error(r.status === 404 && u === '/api/assets' ? 'old' : 'Không đọc được ' + u); return r.json(); };
    const [d, u, o, v] = await Promise.all([get('/api/assets'), get('/art/units.json?v=' + ver), get('/old/units.json').catch(() => ({ items: [] })), get('/art/vfx.json?v=' + ver)]);
    D = d; FB = d.feedback; files = new Set(d.files); U = {}; OLD = {}; V = {};
    for (const x of u.items) U[x.id] = x; for (const x of o.items) OLD[x.id] = x; for (const x of v.items) V[x.key] = x;
    list = []; D.heroes.forEach((h, i) => list.push(heroUnit(h, i))); D.summons.forEach(s => list.push(summonUnit(s)));
    const rank = { NORMAL: 0, OBJECT: 0, ELITE: 1 }; for (const e of [...D.enemies].sort((a, b) => a.home - b.home || (rank[a.type] ?? 2) - (rank[b.type] ?? 2))) list.push(foeUnit(e));
    list.push(commonUnit());
    byKey = {};
    for (const x of list) {
      const seen = {}, out = [];      // the same sound in several actions is shown once, with all of them
      for (const i of x.items) { if (i.cat === 'sound') { if (seen[i.key]) { if (!seen[i.key].use.includes(i.use)) seen[i.key].use += ', ' + i.use; continue; } seen[i.key] = i; } out.push(i); }
      x.items = out;
      for (const i of out) if (!i.ref) { const b = byKey[i.key] = byKey[i.key] || { item: i, units: [] }; if (!b.units.includes(x)) b.units.push(x); }
    }
  }

  // ---------------- verdicts ----------------
  /// A verdict on other files than the asset has today counts as changed too.
  const said = k => {
    const f = FB[k], b = box[k], r = !f ? { status: '', note: '' } : { ...f, changed: f.changed || !!byKey[k] && f.files !== byKey[k].item.files.join('|') };
    return b ? { ...r, status: b.status, note: b.note ?? r.note, changed: false } : r;
  };
  const isDone = k => { const f = said(k); return f.status && !f.changed; }, isOpen = k => { const f = said(k); return f.status === 'fix' || !f.status && f.note || f.status && f.changed; };
  const full = (i, by) => i.sect.name && i.sect.name !== i.name ? i.sect.name + by + i.name : i.name;
  const keysOf = items => [...new Set(items.filter(i => !i.ref).map(i => i.key))];
  /// What is not in the file yet: { asset: { status, note, name, files } }. It is in the browser's storage from the first letter on
  /// and leaves it only after the server has written the file, so a stopped tool, a locked file or a closed tab loses nothing.
  const BOX = 'asset-feedback-unsent';
  const stored = () => { try { return JSON.parse(localStorage.getItem(BOX)) || {}; } catch (e) { return box || {}; } };
  let box, timer = 0, sending = null, again = false, problem = '';
  box = stored();
  function edit(f) { box = stored(); f(box); try { if (Object.keys(box).length) localStorage.setItem(BOX, JSON.stringify(box)); else localStorage.removeItem(BOX); } catch (e) { /* no storage: kept in this tab */ } }
  function keep(items, status, note) {
    const who = us => us.length > 3 ? us.length + ' unit' : us.map(u => u.name).join(', ');
    edit(b => { for (const i of items) b[i.key] = { status, note: note ?? b[i.key]?.note, name: `${who(byKey[i.key].units)} - ${full(byKey[i.key].item, ' - ')}`.slice(0, 200), files: i.files.join('|') }; });
  }
  const later = ms => { clearTimeout(timer); timer = setTimeout(send, ms); };
  function save(items, status) { keep(items, status); marks(); return send(); }
  /// One at a time. What does not get through is tried again every 3 seconds.
  function send() {
    clearTimeout(timer); timer = 0; again = true;
    return sending = sending || (async () => { while (again) { again = false; await round(); } })().finally(() => { sending = null; });
  }
  async function round() {
    const groups = {}; let bad = '';
    for (const [k, b] of Object.entries(box)) (groups[JSON.stringify([b.status, b.note])] ||= []).push([k, b]);
    for (const g of Object.values(groups)) {
      const { status, note } = g[0][1], form = { status, items: g.map(([k, b]) => [k, b.name, b.files].join('\t')).join('\n') };
      if (note !== undefined) form.note = note;
      try {
        FB = await ask('/api/feedback', form, { keepalive: String(new URLSearchParams(form)).length < 60000 });      // goes on when the tab is closed
        edit(b => { for (const [k, was] of g) if (JSON.stringify(b[k]) === JSON.stringify(was)) delete b[k]; });      // not what was typed since
      } catch (e) { bad = e.message; if (!e.code) break; }
    }
    if (bad && !problem) toast('Chưa ghi được vào file: ' + bad + ' Góp ý được giữ lại và tự gửi lại.');
    problem = bad; if (Object.keys(box).length && !timer) later(bad ? 3000 : 400);
    marks();
  }
  /// The line under a note: is it in the file?
  function where(k) {
    const f = said(k); if (box[k]) return problem ? '<b>Chưa ghi được vào file. Đang giữ trên trình duyệt, tự gửi lại.</b>' : 'Đang lưu...';
    return f.at ? `✓ Đã lưu vào file lúc ${f.at.slice(11)} ngày ${f.at.slice(8, 10)}/${f.at.slice(5, 7)}` : '';
  }
  /// The buttons and notes of an asset, on its card and in the big view.
  function verdict(i) {
    if (i.ref) return '';
    const f = said(i.key), open = f.status === 'fix' || f.note, key = html(i.key);
    return `<div class="verdict ${f.status}${f.changed && f.status ? ' changed' : ''}" data-v="${key}">${f.changed && f.status ? `<p class="again">${f.status === 'fix' ? 'File đã đổi sau góp ý, xem lại' : 'File đã đổi từ lúc duyệt'}</p>` : ''}` +
      `<div><button data-a="ok" data-key="${key}" aria-pressed="${f.status === 'ok'}">✓ Đạt</button><button data-a="fix" data-key="${key}" aria-pressed="${f.status === 'fix'}">✎ Cần sửa</button></div>` +
      `<textarea data-note="${key}" rows="2" maxlength="4000" placeholder="Cần sửa gì?" aria-label="Góp ý cho ${html(i.name)}" ${open ? '' : 'hidden'}>${html(f.note)}</textarea><small class="where" aria-live="polite">${open || box[i.key] ? where(i.key) : ''}</small></div>`;
  }
  /// After a save: every place that shows a verdict or a count. What is being typed stays.
  function marks() {
    for (const el of document.querySelectorAll('.verdict')) {
      if (el.contains(document.activeElement) && document.activeElement.tagName === 'TEXTAREA') { const f = said(el.dataset.v); el.className = 'verdict ' + f.status; for (const b of el.querySelectorAll('button')) b.setAttribute('aria-pressed', b.dataset.a === f.status); if (!f.changed) el.querySelector('.again')?.remove(); el.querySelector('.where').innerHTML = where(el.dataset.v); continue; }
      const b = byKey[el.dataset.v], t = document.createElement('template'), had = el.contains(document.activeElement) && document.activeElement.dataset.a; if (!b) continue;
      t.innerHTML = verdict(b.item); const now = t.content.firstChild; el.replaceWith(now); if (had) now.querySelector(`[data-a=${had}]`).focus();
    }
    for (const el of root().querySelectorAll('[data-count]')) el.innerHTML = countOf(el.dataset.count);
    for (const el of root().querySelectorAll('[data-rest]')) { const s = sections[el.dataset.rest]; el.disabled = !el.undo && !s.some(i => !i.ref && !said(i.key).status); }
  }
  function countOf(id) {      // "unit", "unit/cat", "g:group", "fix"
    if (id === 'fix') return String(Object.keys(byKey).filter(isOpen).length);
    const [who, c] = id.split('/'), items = (who.startsWith('g:') ? list.filter(u => 'g:' + u.group === who) : list.filter(u => u.id === who)).flatMap(u => u.items).filter(i => !c || i.cat === c), keys = keysOf(items), n = keys.filter(isDone).length, bad = keys.filter(isOpen).length;
    return !keys.length ? '' : (bad ? `<b>${bad}</b>` : '') + (n === keys.length ? '<i>✓</i>' : `${n}/${keys.length}`);
  }

  // ---------------- drawing ----------------
  let sections = [];
  const GROUPS = () => [['hero', 'Hero'], ['sum', 'Lính triệu hồi'], ...D.camps.map(c => ['camp' + c.i, `${c.i}. ${c.name}`]), ['camp0', 'Quái khác'], ['common', 'Khác']].filter(g => list.some(u => u.group === g[0]));
  function face(u, size) {
    if (u.face) return `<img class="as-face" src="${url(u.face)}" width="${size}" height="${size}" alt="">`;
    const m = U[u.icon], [x0, y0, x1, y1] = m.iconBox, k = size / Math.max(x1 - x0, y1 - y0);
    return `<span class="as-face" style="width:${size}px;height:${size}px"><i style="width:${(x1 - x0) * k}px;height:${(y1 - y0) * k}px;background:url('${url(`art/Units/${u.icon}_icon.png`)}') ${-x0 * k}px ${-y0 * k}px / auto ${m.icon * k}px no-repeat"></i></span>`;
  }
  function stage(i, u, at) {
    const d = i.draw, bg = ` data-back="${i.cat === 'concept' && i.sect.id !== 'pixel' ? i.sect.id === 'toon' ? 'none' : 'dark' : back}"${i.cat === 'concept' && i.sect.id !== 'pixel' ? ' data-fixed' : ''} style="--map:url('${url(`art/Bg/Field/${u.theme}.png`)}')"`;
    if (d.type === 'audio') return '';
    if (d.type === 'cut') return `<button class="as-stage as-play" data-a="cut" data-form="${d.form}">▶ Phát dạng ${d.form}</button>`;
    const miss = i.files.filter(f => /^(art|old)\//.test(f) && !files.has(f));
    if (d.type === 'none' || miss.length) return `<div class="as-stage none">${miss.length ? '<b>Thiếu file</b><small>' + html(miss[0]) + '</small>' : d.text}</div>`;
    const inner = d.type === 'img' ? `<img src="${url(d.src)}" alt="" loading="lazy">` : d.anims.map((_, n) => `<canvas data-n="${n}"></canvas>`).join('');
    return `<button class="as-stage" data-a="${i.to ? 'go' : 'zoom'}" data-id="${i.to || ''}" data-at="${at}" title="${i.to ? 'Xem đủ asset của ' + html(i.name) : 'Phóng to, xem từng frame'}"${bg}>${inner}</button>`;
  }
  let cards = [];
  function card(i, u) {
    const at = cards.push([i, u]) - 1, others = i.ref ? [] : byKey[i.key].units.filter(x => x !== u);
    return `<article class="as-card${i.wide ? ' wide' : ''}${i.cat === 'sound' ? ' sound' : ''}">${stage(i, u, at)}<header>${i.draw.type === 'audio' ? `<button class="icon" data-a="play" data-src="${url(i.draw.src)}" aria-label="Nghe ${html(i.name)}">▶</button>` : ''}<h4 ${i.tip ? `title="${html(i.tip)}"` : ''}>${html(i.name)}</h4>${i.tag ? `<span class="as-tag">${html(i.tag)}</span>` : ''}` +
      (i.use ? `<small>${html(i.use)}</small>` : '') + (others.length ? `<small title="${html(others.map(x => x.name).join(', '))}">Dùng chung với ${others.length > 2 ? others.length + ' unit khác' : html(others.map(x => x.name).join(', '))}</small>` : '') + `</header>${verdict(i)}</article>`;
  }
  function block(u, c, items) {      // one category of one unit; without a unit every item brings its own (.of)
    const sects = []; for (const i of items) { let s = sects.find(s => s.id === i.sect.id); if (!s) sects.push(s = { ...i.sect, items: [] }); s.items.push(i); }
    return sects.map(s => {
      const grid = `<div class="as-grid${s.cols === 4 ? ' four' : ''}${c === 'sound' ? ' sounds' : ''}">${s.items.map(i => card(i, u || i.of)).join('')}</div>`;
      if (c === 'cutin') return `<div class="as-cut"><div class="as-player" data-hero="${s.hero}"></div>${grid}</div>`;
      if (!s.name) return grid;
      return `<div class="as-sect${c === 'fx' ? ' side' : ''}"><div class="as-head">${s.icon ? `<img src="${url(s.icon)}" width="44" height="44" alt="">` : ''}<h3>${html(s.name)}</h3>${s.tag ? `<span class="as-tag">${html(s.tag)}</span>` : ''}${s.desc ? `<p>${html(s.desc)}</p>` : ''}</div>${grid}</div>`;
    }).join('');
  }
  const REST = '✓ Đạt hết phần chưa xem';
  const restBtn = items => { const n = sections.push(items) - 1; return `<button data-a="rest" data-rest="${n}" ${items.some(i => !i.ref && !said(i.key).status) ? '' : 'disabled'}>${REST}</button>`; };

  function drawList() {
    root().querySelector('.as-list').innerHTML = `<button class="as-todo" data-a="go" data-id="fix" aria-current="${scope === 'fix'}">Cần sửa, cần xem lại<span data-count="fix">${countOf('fix')}</span></button>` + GROUPS().map(([g, name]) => {
      const us = list.filter(u => u.group === g), all = us.length > 1 ? `<button class="as-group" data-a="go" data-id="g:${g}" aria-current="${scope === 'g:' + g}" title="So sánh cả nhóm theo từng loại asset">${html(name)}<span data-count="g:${g}">${countOf('g:' + g)}</span></button>` : `<h3>${html(name)}</h3>`;
      return all + us.map(u => `<button class="as-unit ${u.type || ''}" data-a="go" data-id="${u.id}" aria-current="${scope === u.id}">${face(u, 30)}<em>${html(u.name)}</em><span data-count="${u.id}">${countOf(u.id)}</span></button>`).join('');
    }).join('');
  }
  function drawMain() {
    const group = scope.startsWith('g:'), us = group ? list.filter(u => 'g:' + u.group === scope) : scope === 'fix' ? list : list.filter(u => u.id === scope), have = CATS.filter(([c]) => us.some(u => u.items.some(i => i.cat === c)));
    if (scope === 'fix' || !have.some(c => c[0] === cat)) cat = group ? 'sprite' : '';
    cards = []; sections = []; let h = '';
    if (scope === 'fix') {
      const seen = new Set();
      for (const u of us) { const items = u.items.filter(i => !i.ref && isOpen(i.key) && !seen.has(i.key) && seen.add(i.key)); if (items.length) h += `<section><header class="as-cat">${face(u, 34)}<h2>${html(u.name)}</h2></header><div class="as-grid">${items.map(i => card({ ...i, name: full(i, ' · '), wide: false, draw: i.draw.type === 'cut' ? { type: 'none', text: 'Mở hero để phát cut-in' } : i.draw }, u)).join('')}</div></section>`; }
      if (!h) h = '<p class="as-empty">Chưa có asset nào cần sửa. Bấm “Cần sửa” ở một asset để ghi góp ý, nó sẽ hiện ở đây.</p>';
    } else if (group && us[0].group !== 'hero' && ['concept', 'sprite', 'icon', 'home'].includes(cat)) {
      // units with one form each: the same asset of all of them side by side
      const seen = new Set(), items = us.flatMap(u => u.items.filter(i => i.cat === cat && (i.ref || !seen.has(i.key) && seen.add(i.key))).map(i => ({ ...i, of: u, name: i.sect.id === 'traits' || i.key === 'concept/boss_angles' ? i.name : u.name })));
      h = `<section><header class="as-cat"><h2>${have.find(c => c[0] === cat)[1]}</h2>${restBtn(items)}</header>${block(null, cat, items)}</section>`;
    } else for (const u of us) for (const [c, name] of have) {
      const items = u.items.filter(i => i.cat === c); if (cat && c !== cat || !items.length) continue;
      h += `<section><header class="as-cat">${group ? face(u, 34) : ''}<h2>${group ? html(u.name) : name}</h2><span data-count="${u.id}/${c}">${countOf(u.id + '/' + c)}</span>${items.some(i => !i.ref) ? restBtn(items) : ''}</header>${block(u, c, items)}</section>`;
    }
    const u = us[0], title = scope === 'fix' ? ['Cần sửa, cần xem lại', 'Gom từ mọi unit. Asset có file vừa đổi cũng nằm ở đây.'] : group ? [GROUPS().find(g => 'g:' + g[0] === scope)[1], us.length + ' unit, xem cạnh nhau theo từng loại'] : [u.name, u.sub];
    const pick = (a, l, now) => l.map(([v, n]) => `<button data-a="${a}" data-id="${v}" aria-pressed="${String(v) === String(now)}">${n}</button>`).join('');
    const m = root().querySelector('.as-main');
    m.innerHTML = `<div class="as-top"><div class="as-who${scope === 'fix' || group ? ' many' : ''}">${scope === 'fix' || group ? '' : face(u, 52)}<div><h2>${html(title[0])}</h2><span class="dim">${html(title[1])}</span></div><div class="as-set"><span>Nền</span><div>${pick('back', BACKS, back)}</div></div><div class="as-set"><span>Tốc độ</span><div>${pick('speed', SPEEDS, speed)}</div></div></div>` +
      (scope === 'fix' ? '' : `<nav aria-label="Loại asset">${group ? '' : `<button data-a="cat" data-id="" aria-pressed="${!cat}">Tất cả</button>`}${have.map(([c, n]) => `<button data-a="cat" data-id="${c}" aria-pressed="${cat === c}">${n}${group ? '' : `<span data-count="${u.id}/${c}">${countOf(u.id + '/' + c)}</span>`}</button>`).join('')}</nav>`) + `</div><div class="as-body">${h}</div>`;
    m.scrollTop = 0; watch(m);
  }

  // ---------------- playing ----------------
  const pics = new Map(), live = new Map();      // src -> image; canvas -> { a, on, last }
  function picture(src) { let p = pics.get(src); if (!p) { p = new Image(); p.src = url(src); pics.set(src, p); } return p; }
  function paint(cv, a, n) {
    const p = picture(a.src), k = a.blocky || 1, w = Math.ceil(a.box.l + a.box.r) * k, h = Math.ceil(a.box.t + a.box.b) * k, f = a.frames[n];
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    const g = cv.getContext('2d'); g.clearRect(0, 0, w, h);
    if (!f) return true;
    if (!p.complete || !p.naturalWidth) return false;
    g.imageSmoothingEnabled = k === 1;
    g.drawImage(p, f.x, f.y, f.w, f.h, (a.box.l - a.px + f.ox) * k, (a.box.t - a.py + f.oy) * k, f.w * k, f.h * k);
    return true;
  }
  const frameAt = (a, t) => { let q = t % a.times.reduce((s, x) => s + x, 0), i = 0; while (i < a.times.length - 1 && q >= a.times[i]) q -= a.times[i++]; return i; };
  const seer = new IntersectionObserver(es => { for (const e of es) { const l = live.get(e.target); if (l) l.on = e.isIntersecting; else if (e.isIntersecting && e.target.dataset.hero && !e.target.firstChild) player(e.target); } }, { rootMargin: '200px' });
  function watch(el) {
    for (const cv of live.keys()) if (!cv.isConnected) { seer.unobserve(cv); live.delete(cv); }
    for (const cv of el.querySelectorAll('.as-stage canvas')) { const [i] = cards[cv.parentElement.dataset.at], a = i.draw.anims[cv.dataset.n]; live.set(cv, { a, on: false, last: -1 }); cv.width = Math.ceil(a.box.l + a.box.r) * (a.blocky || 1); cv.height = Math.ceil(a.box.t + a.box.b) * (a.blocky || 1); seer.observe(cv); }
    for (const p of el.querySelectorAll('.as-player')) seer.observe(p);
  }
  let clock = 0, then = 0;
  function tick(now) {
    requestAnimationFrame(tick); const dt = Math.min(100, now - then) * speed; then = now;
    if (root().hidden) return;
    clock += dt;
    for (const [cv, l] of live) if (l.on) { const n = frameAt(l.a, clock); if (n !== l.last && paint(cv, l.a, n)) l.last = n; }
    if (big && big.anim) { if (big.run) { big.t += dt; big.n = frameAt(big.anim, big.t); } if (big.n !== big.last && paint(big.cv, big.anim, big.n)) { big.last = big.n; bigFrame(); } }
  }

  /// The cut-ins run in the player of ArtSource/toon, fed with one hero. It only knows ids that start with "knight", so they are renamed.
  let cutPage;
  async function player(box) {
    box.textContent = 'Đang tải cut-in...';
    try {
      const [page, C] = await (cutPage = cutPage || Promise.all([fetch('/toon/cutin_view.html').then(r => r.text()), fetch(url('art/cutins.json')).then(r => r.json())]));
      const h = D.heroes.find(h => h.id === box.dataset.hero), k = h.art.replace('hero_', '') + '_', data = { cuts: C.cuts.filter(c => c.id.startsWith(k)).map(c => ({ ...c, id: 'knight_' + c.id.slice(k.length) })), sheets: C.sheets.filter(s => s.id.startsWith(k) || s.id === 'fx'), tex: {}, names: {}, field: '' };
      for (const s of data.sheets) data.tex[s.id] = url(`art/Cutin/${s.id}.png`);
      h.forms.forEach((f, i) => data.names[`knight_f${i + 1}`] = [h.name, f]);
      const f = document.createElement('iframe'); f.title = 'Cut-in của ' + h.name;
      f.srcdoc = page.replace('data:font/ttf;base64,/*FONT*/', '/toon/font/ToonFont-Black.ttf').replace('</style>', '#heroes,#all{display:none!important}body{background:#141728}</style>').replace('/*DATA*/null', () => JSON.stringify(data));
      box.replaceChildren(f);
    } catch (e) { cutPage = null; box.textContent = 'Không tải được cut-in: ' + e.message; }
  }

  // ---------------- the big view ----------------
  let big = null;
  function zoom(at, n = 0) {
    const [i, u] = cards[at], a = i.draw.anims && i.draw.anims[n], dlg = root().querySelector('dialog'), all = cards.map((c, k) => k).filter(k => ['anim', 'img'].includes(cards[k][0].draw.type) && !cards[k][0].to), pos = all.indexOf(at);
    big = { at, all, pos, anim: a, n: 0, t: 0, run: true, last: -1 };
    const src = a ? a.src : i.draw.src, m = a && a.count > 1;
    dlg.innerHTML = `<header><div><h2>${html(i.name)}</h2><span class="dim">${html(u.name)}${i.sect.name && i.sect.name !== i.name ? ' · ' + html(i.sect.name) : ''}</span></div><button data-a="near" data-id="-1" ${pos > 0 ? '' : 'disabled'}>← Asset trước</button><button data-a="near" data-id="1" ${pos < all.length - 1 ? '' : 'disabled'}>Asset sau →</button><button class="icon" data-a="shut" aria-label="Đóng">✕</button></header>` +
      `<div class="as-big" data-back="${back}" style="--map:url('${url(`art/Bg/Field/${u.theme}.png`)}')">${a ? '<canvas></canvas>' : `<img src="${url(src)}" alt="">`}</div>` +
      (i.draw.anims && i.draw.anims.length > 1 ? `<div class="as-dirs">${i.draw.anims.map((x, k) => `<button data-a="dir" data-id="${k}" aria-pressed="${k === n}">${(/_(\d+)\.png/.exec(x.src) || [0, 0])[1]}°</button>`).join('')}</div>` : '') +
      (m ? `<div class="as-bar"><button data-a="run">Dừng</button><button class="icon" data-a="step" data-id="-1" aria-label="Frame trước">‹</button><button class="icon" data-a="step" data-id="1" aria-label="Frame sau">›</button><output></output></div><div class="as-strip">${a.frames.slice(0, a.count).map((_, k) => `<button data-a="frame" data-id="${k}" data-back="${back}" aria-label="Frame ${k + 1}"><canvas></canvas><span>${k + 1}</span></button>`).join('')}</div>` : '') +
      `<footer>${verdict(i)}<p class="dim">${i.files.map(html).join('<br>')}</p></footer>`;
    if (!dlg.open) dlg.showModal();
    big.cv = dlg.querySelector('.as-big canvas');
    if (m) { const p = picture(a.src), go = () => dlg.querySelectorAll('.as-strip canvas').forEach((c, k) => paint(c, a, k)); p.complete && p.naturalWidth ? go() : p.addEventListener('load', go); }
  }
  function bigFrame() {
    const dlg = root().querySelector('dialog'), o = dlg.querySelector('output'), a = big.anim; if (!o) return;
    o.textContent = big.n < a.count ? `Frame ${big.n + 1}/${a.count} · ${Math.round(a.times[big.n])} ms` : 'Nghỉ trước khi lặp';
    dlg.querySelector('[data-a=run]').textContent = big.run ? 'Dừng' : 'Phát';
    dlg.querySelectorAll('.as-strip button').forEach((b, k) => b.setAttribute('aria-current', k === big.n));
  }
  const hold = n => { big.run = false; big.n = (n + big.anim.count) % big.anim.count; big.last = -1; };

  // ---------------- input ----------------
  let sound;
  const set = () => { history.replaceState(null, '', location.hash.split('/').slice(0, 4).join('/') + path()); drawMain(); for (const b of root().querySelectorAll('.as-list [data-id]')) b.setAttribute('aria-current', b.dataset.id === scope); };
  const go = id => { flush(); if (id.startsWith('g:') !== scope.startsWith('g:')) cat = ''; scope = id; set(); root().querySelector('.as-list [aria-current=true]')?.scrollIntoView({ block: 'nearest' }); };
  /// Sends what is still being typed.
  function flush() { if (timer) send(); }
  const on = {
    go: d => { const dlg = root().querySelector('dialog'); if (dlg.open) dlg.close(); go(d.id); }, cat: d => { flush(); cat = d.id; set(); },
    back: d => { back = d.id; for (const e of root().querySelectorAll('.as-stage[data-back], .as-big, .as-strip [data-back]')) if (!e.closest('[data-fixed]')) e.dataset.back = back; press('back', back); }, speed: d => { speed = +d.id; press('speed', d.id); },
    ok: d => judge(d.key, 'ok'), fix: d => judge(d.key, 'fix'), rest: (d, b) => {      // the second click takes back what the first one approved
      const undo = b.undo, items = undo || sections[d.rest].filter((i, n, all) => !i.ref && !said(i.key).status && all.findIndex(x => x.key === i.key) === n);
      b.undo = undo ? null : items; b.textContent = undo ? REST : `↶ Bỏ duyệt ${items.length} asset vừa rồi`; save(items, undo ? '' : 'ok');
    },
    zoom: d => zoom(+d.at), shut: () => root().querySelector('dialog').close(), near: d => zoom(big.all[big.pos + +d.id]), dir: d => zoom(big.at, +d.id),
    run: () => { big.run = !big.run; if (big.run) big.t = big.anim.times.slice(0, big.n).reduce((s, x) => s + x, 0); big.last = -1; }, step: d => hold(big.n + +d.id), frame: d => hold(+d.id),
    play: d => { if (sound) sound.pause(); sound = new Audio(d.src); sound.play().catch(e => toast('Không phát được: ' + e.message)); },
    cut: (d, b) => { const f = b.closest('.as-cut').querySelector('iframe'), x = f && f.contentDocument.querySelector(`[data-n="${d.form}"]`); if (x) x.click(); },
  };
  const press = (a, v) => { for (const b of root().querySelectorAll(`[data-a=${a}]`)) b.setAttribute('aria-pressed', b.dataset.id === v); };
  /// The same button again takes the verdict back.
  function judge(key, status) {
    const f = said(key), now = f.status === status && !f.changed ? '' : status, box = document.activeElement.closest('.verdict');
    save([byKey[key].item], now).then(() => { if (now === 'fix' && box) { const t = [...document.querySelectorAll('textarea[data-note]')].filter(t => t.dataset.note === key).pop(); if (t && !t.hidden && document.activeElement.dataset.key === key) t.focus(); } });
  }
  function note(t) {
    const k = t.dataset.note; keep([byKey[k].item], said(k).status || 'fix', t.value);
    t.closest('.verdict').querySelector('.where').innerHTML = where(k); later(400);
  }
  function build() {
    const r = root(); r.innerHTML = '<nav class="as-list" aria-label="Danh sách unit"></nav><div class="as-main"></div><dialog aria-label="Xem lớn"></dialog>';
    r.addEventListener('click', e => { const b = e.target.closest('[data-a]'); if (b && !b.disabled) on[b.dataset.a](b.dataset, b); else if (e.target.tagName === 'DIALOG') e.target.close(); });
    r.addEventListener('input', e => { if (e.target.dataset.note) note(e.target); });
    r.addEventListener('focusout', e => { const k = e.target.dataset.note; if (k) flush(); });
    r.querySelector('dialog').addEventListener('close', () => { flush(); big = null; });
    document.addEventListener('keydown', e => {
      if (r.hidden || e.ctrlKey || e.altKey || e.metaKey || /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName)) return;
      const way = { ArrowLeft: -1, ArrowRight: 1 }[e.key], up = { ArrowUp: -1, ArrowDown: 1 }[e.key];
      if (big) { if (way && big.anim && big.anim.count > 1) { e.preventDefault(); hold(big.n + way); } }
      else if (way && list.length) { const n = list.findIndex(u => u.id === scope) + way; if (list[n]) { e.preventDefault(); go(list[n].id); } }
    });
    window.addEventListener('pagehide', flush); document.addEventListener('visibilitychange', () => { if (document.hidden) flush(); });
    window.addEventListener('storage', e => { if (e.key === BOX) { box = stored(); marks(); } });      // another tab of this page
    // art that was drawn again while this page was in the background
    window.addEventListener('focus', async () => {
      if (r.hidden || !list.length) return;
      try { const f = await ask('/api/feedback'); if (JSON.stringify(f) === JSON.stringify(FB)) return; const redrawn = Object.keys(f).some(k => f[k].changed && !(FB[k] && FB[k].changed)); FB = f; if (redrawn && !big && document.activeElement.tagName !== 'TEXTAREA') { ver = Date.now(); pics.clear(); await load(); drawList(); drawMain(); } else marks(); } catch (e) { /* the header shows a lost connection */ }
    });
    requestAnimationFrame(tick);
  }

  /// Called by app.js each time the page is drawn. The page itself is only built once.
  async function show() {
    if (shownAs === 'ready' || shownAs === 'loading') return;
    shownAs = 'loading'; root().innerHTML = '<p class="as-empty">Đang tải asset...</p>';
    try { await load(); build(); if (scope !== 'fix' && !list.some(u => u.id === scope || 'g:' + u.group === scope)) scope = list[0].id; drawList(); drawMain(); shownAs = 'ready'; if (Object.keys(box).length) send(); root().querySelector('.as-list [aria-current=true]')?.scrollIntoView({ block: 'nearest' }); }
    catch (e) { shownAs = ''; root().innerHTML = e.message === 'old' ? '<p class="as-empty">Dashboard đang chạy bản cũ, chưa có trang này. <button data-act="restart">Nạp lại code</button></p>' : `<p class="as-empty">Không tải được asset: ${html(e.message)}</p>`; if (e.message !== 'old') console.error(e); }
  }
  const path = () => `/${scope}${cat ? '/' + cat : ''}`;
  const open = ([s, c]) => { if (s) scope = s; if (CATS.some(x => x[0] === c)) cat = c; };
  return { show, path, open };
})();
