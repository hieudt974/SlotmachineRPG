'use strict';
// The page "Thẻ": every roguelike card with its rule, how many heroes it adds, what it did before the last rework, a verdict and a note.
// The content is in cards_data.js. Verdicts go to ArtSource/review/asset_feedback.tsv like those of the page "Asset", under "card/<id>".
const Cards = (() => {
  const TAGS = { many: 'Ra nhiều lính', tap: 'Phải bấm tay', free: 'Quay hoặc Nudge miễn phí', gold: 'Economy', hero: 'Chọn hero', xp: 'XP' };
  const all = [...CARDS.rules.map(c => ({ ...c, kind: 'rule' })), ...CARDS.cards.map(c => ({ ...c, kind: c.fresh ? 'new' : c.was ? 'change' : 'keep' }))];
  const byId = Object.fromEntries(all.map(c => [c.id, c])), RANK = Object.keys(CARDS.price);
  const GROUPS = [['rule', 'Luật khung'], ['change', 'Thẻ đã đổi'], ['keep', 'Thẻ giữ nguyên'], ['new', 'Thẻ mới']];
  const SHOW = [['', 'Tất cả'], ...GROUPS, ['todo', 'Chưa xem'], ['fix', 'Cần sửa']];
  let show = '', sort = 'rarity', FB = null, built = false;
  const root = () => document.querySelector('#cards'), html = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  // ---------------- verdicts ----------------
  /// What is not in the file yet, kept in the browser's storage until the server has written it.
  const BOX = 'card-feedback-unsent', stored = () => { try { return JSON.parse(localStorage.getItem(BOX)) || {}; } catch (e) { return box || {}; } };
  let box, timer = 0, sending = null, again = false, problem = '';
  box = stored();
  function edit(f) { box = stored(); f(box); try { if (Object.keys(box).length) localStorage.setItem(BOX, JSON.stringify(box)); else localStorage.removeItem(BOX); } catch (e) { /* no storage: kept in this tab */ } }
  const said = id => ({ status: '', note: '', at: '', ...(FB && FB['card/' + id]), ...box[id] });
  const keep = (id, status, note) => edit(b => { b[id] = { status, note }; });
  const later = ms => { clearTimeout(timer); timer = setTimeout(send, ms); };
  function send() {
    clearTimeout(timer); timer = 0; again = true;
    return sending = sending || (async () => { while (again) { again = false; await round(); } })().finally(() => { sending = null; });
  }
  async function round() {
    let bad = '';
    for (const [id, b] of Object.entries(box)) {
      const c = byId[id]; if (!c) { edit(x => { delete x[id]; }); continue; }
      const name = `Thẻ - ${c.name} - ${c.now}`.replace(/\s+/g, ' ').slice(0, 200);
      try {
        FB = await ask('/api/feedback', { status: b.status, note: b.note, items: `card/${id}\t${name}\t` }, { keepalive: true });
        edit(x => { if (JSON.stringify(x[id]) === JSON.stringify(b)) delete x[id]; });      // not what was typed since
      } catch (e) { bad = e.message; if (!e.code) break; }
    }
    if (bad && !problem) toast('Chưa ghi được vào file: ' + bad + ' Góp ý được giữ lại và tự gửi lại.');
    problem = bad; if (Object.keys(box).length && !timer) later(bad ? 3000 : 400);
    marks();
  }
  function where(id) {
    const f = said(id); if (box[id]) return problem ? '<b>Chưa ghi được vào file. Đang giữ trên trình duyệt, tự gửi lại.</b>' : 'Đang lưu...';
    return f.at ? `✓ Đã lưu lúc ${f.at.slice(11)} ngày ${f.at.slice(8, 10)}/${f.at.slice(5, 7)}` : '';
  }
  function marks() {
    for (const el of root().querySelectorAll('[data-card]')) {
      const f = said(el.dataset.card); el.dataset.status = f.status;
      for (const b of el.querySelectorAll('[data-a=judge]')) b.setAttribute('aria-pressed', b.dataset.v === f.status);
      const t = el.querySelector('textarea'); if (t !== document.activeElement && t.value !== f.note) t.value = f.note;
      el.querySelector('.where').innerHTML = where(el.dataset.card);
    }
    for (const el of root().querySelectorAll('[data-n]')) el.textContent = pick(el.dataset.n).length;
  }

  // ---------------- drawing ----------------
  const pick = k => all.filter(c => !k || (k === 'todo' ? !said(c.id).status : k === 'fix' ? said(c.id).status === 'fix' : c.kind === k));
  const bar = (label, v) => `<div class="cd-bar"><span>${label}</span><i><b style="width:${v / 62 * 100}%"></b></i><em>${v ? '+' + v + '%' : '0'}</em></div>`;
  function card(c) {
    const tags = (c.tags || []).map(t => `<span class="as-tag ${t}">${TAGS[t]}</span>`).join('');
    return `<article class="cd-card" data-card="${c.id}"><div class="cd-head">${c.kind === 'rule' ? '' : `<img src="/art/Cards/${c.id}.png" width="60" height="60" alt="">`}<div><h4>${html(c.name)}</h4>` +
      (c.rarity ? `<span class="cd-rank ${c.rarity}">${c.rarity} · ${CARDS.price[c.rarity]} Essence</span>` : '') + `<div class="cd-tags">${tags}</div></div></div>` +
      (c.now ? `<p><small>Hiện tại</small>${html(c.now)}</p>` : '') + (c.en ? `<p class="cd-en" title="Chữ trên thẻ trong game">${html(c.en)}</p>` : '') +
      (c.more ? `<div class="cd-more"><small>Lính thêm khi chỉ có thẻ này</small>${bar('Chơi kỹ', c.more[0])}${bar('Trung bình', c.more[1])}</div>` : '') + (c.note ? `<p class="dim">${html(c.note)}</p>` : '') +
      (c.was ? `<p class="dim">${html(c.was)}</p>` : '') +
      `<div class="verdict"><div><button data-a="judge" data-v="ok">✓ Đạt</button><button data-a="judge" data-v="fix">✎ Cần sửa</button></div>` +
      `<textarea rows="2" maxlength="4000" placeholder="Góp ý" aria-label="Góp ý cho ${html(c.name)}"></textarea><small class="where" aria-live="polite"></small></div></article>`;
  }
  const order = (a, b) => !a.more || !b.more ? 0 : sort === 'more' ? b.more[0] - a.more[0] : RANK.indexOf(a.rarity) - RANK.indexOf(b.rarity);
  function draw() {
    const on = (a, l, now) => l.map(([v, n]) => `<button data-a="${a}" data-v="${v}" aria-pressed="${v === now}">${n}${a === 'show' ? ` <span data-n="${v}"></span>` : ''}</button>`).join('');
    const items = pick(show), groups = GROUPS.map(([k, n]) => [k, n, items.filter(c => c.kind === k).sort(order)]).filter(g => g[2].length);
    root().innerHTML = `<div class="as-top"><div class="as-who many"><div><h2>Thẻ roguelike</h2><span class="dim">Số đo ${CARDS.measured}. Đúng với luật đang có trong game.</span></div><div class="as-set"><span>Xếp theo</span><div>${on('sort', [['rarity', 'Độ hiếm'], ['more', 'Lính thêm']], sort)}</div></div></div>` +
      `<nav aria-label="Nhóm thẻ">${on('show', SHOW, show)}</nav></div><div class="as-body">` +
      (groups.map(([k, n, l]) => `<section><header class="as-cat"><h2>${n}</h2></header>${k === 'rule' ? `<table class="cd-result"><thead><tr><th>Chơi kỹ, dồn XP, camp 3</th><th>Trước khi sửa</th><th>Bây giờ</th></tr></thead><tbody>${CARDS.result.map(r => `<tr>${r.map(x => `<td>${x}</td>`).join('')}</tr>`).join('')}</tbody></table>` : ''}<div class="cd-grid">${l.map(card).join('')}</div></section>`).join('') || `<p class="as-empty">${show === 'todo' ? 'Đã xem hết.' : 'Chưa có thẻ nào cần sửa.'}</p>`) + '</div>';
    marks();
  }

  // ---------------- input ----------------
  function build() {
    const r = root(); built = true;
    r.addEventListener('click', e => {
      const b = e.target.closest('[data-a]'); if (!b) return; const v = b.dataset.v;
      if (b.dataset.a === 'judge') {      // the same button again takes the verdict back
        const el = b.closest('[data-card]'), id = el.dataset.card, now = said(id).status === v ? '' : v;
        keep(id, now, el.querySelector('textarea').value); marks(); send(); if (now === 'fix') el.querySelector('textarea').focus();
      } else { if (timer) send(); if (b.dataset.a === 'show') show = v; else sort = v; draw(); if (b.dataset.a === 'show') { r.scrollTop = 0; history.replaceState(null, '', location.hash.split('/').slice(0, 4).join('/') + path()); } }
    });
    r.addEventListener('input', e => { const id = e.target.closest('[data-card]')?.dataset.card; if (!id) return; keep(id, said(id).status || 'fix', e.target.value); marks(); later(400); });
    r.addEventListener('focusout', () => { if (timer) send(); });
    window.addEventListener('pagehide', () => { if (timer) send(); });
    window.addEventListener('storage', e => { if (e.key === BOX) { box = stored(); marks(); } });      // another tab of this page
  }
  /// Called by app.js each time the page is drawn.
  async function open_() {
    if (built) return;
    try { FB = await ask('/api/feedback'); build(); draw(); if (Object.keys(box).length) send(); }
    catch (e) { built = false; root().innerHTML = `<p class="as-empty">Không tải được góp ý: ${html(e.message)}</p>`; }
  }
  const path = () => show ? '/' + show : '';
  return { show: open_, path, open: ([s]) => { if (SHOW.some(x => x[0] === s)) show = s; } };
})();
