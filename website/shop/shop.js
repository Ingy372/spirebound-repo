/* The Spire Shop page. Everything it shows comes from the shop's own list (the JSON in the page); nothing is sent
   anywhere. The wish list lives in this browser only. */
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const D = JSON.parse($('#shop-data').textContent), ITEMS = D.items, BY = Object.fromEntries(ITEMS.map(i => [i.id, i]));
  const root = document.documentElement, num = n => n.toLocaleString('en-US'), usd = c => '$' + (c / D.rate).toFixed(c % D.rate ? 2 : 0);
  const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; };
  const keep = { get(k, d) { try { return JSON.parse(localStorage.getItem('spire-shop-' + k)) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem('spire-shop-' + k, JSON.stringify(v)); } catch { /* private window: the list lasts until the page closes */ } } };
  const coins = n => { const s = el('span', 'coins'); s.append(el('i', 'coin'), num(n)); return s; };
  root.classList.add('js');

  /* ---------- motion: one clock for every drawing; what is off screen rests ---------- */
  const mq = matchMedia('(prefers-reduced-motion: reduce)');
  let calm = mq.matches || keep.get('calm', false);
  const live = new Map(); let ring = [], at = 0;
  const seen = new IntersectionObserver(es => { for (const e of es) { const L = live.get(e.target); if (L) L.on = e.isIntersecting; } }, { rootMargin: '80px' });
  function animate(node, paint, fps = 10, phase = 0) { live.set(node, { node, paint, gap: 1000 / fps, last: -1e9, on: false, fresh: true, phase }); ring = [...live.values()]; seen.observe(node); }
  function rest(node) { seen.unobserve(node); live.delete(node); ring = [...live.values()]; }
  const redraw = node => { const L = live.get(node); if (L) L.fresh = true; };
  function tick(now) {
    const end = performance.now() + 7;
    for (let n = ring.length; n-- && performance.now() < end;) {
      at = (at + 1) % ring.length; const L = ring[at];
      if (!L.on || (!L.fresh && (calm || now - L.last < L.gap))) continue;
      L.last = now; L.fresh = false; L.paint(calm ? 1.15 : now / 1000 + L.phase);
    }
    requestAnimationFrame(tick);
  }
  function setCalm(v) { calm = v; root.classList.toggle('calm', v); const b = $('#motion'); b.setAttribute('aria-pressed', v); b.lastChild.textContent = v ? 'Motion off' : 'Motion on'; for (const L of ring) L.fresh = true; }
  mq.addEventListener('change', () => setCalm(mq.matches));
  $('#motion').onclick = () => { setCalm(!calm); keep.set('calm', calm); };

  /* a picture of an item: the real one when it exists, a drawing until then */
  let phase = 0;
  function picture(i, fps = 10, opts) {
    if (i.pic) { const p = el('picture'), m = el('img', 'art'); if (i.still) { const s = el('source'); s.media = '(prefers-reduced-motion: reduce)'; s.srcset = i.still; p.append(s); } m.src = i.pic; m.alt = ''; p.append(m); return p; }
    const c = el('canvas', 'art'); c.setAttribute('aria-hidden', 'true'); bring(c, i, fps, opts); return c;
  }
  function bring(c, i, fps, opts) {
    const [w, h] = Art.size(i.id), b = new Art.Buf(w, h), x = c.getContext('2d'); c.width = w; c.height = h;
    animate(c, t => { Art.item(b, i.id, t, { grade: i.grade, ...(opts && opts()) }); x.putImageData(b.img, 0, 0); }, fps, (phase += 1.7));
  }

  const say = $('#say'); let sayT;
  function tell(text) { ($('dialog[open]') || document.body).append(say); say.textContent = text; say.classList.add('on'); clearTimeout(sayT); sayT = setTimeout(() => say.classList.remove('on'), 4200); }

  /* ---------- the wish list ---------- */
  let wish = keep.get('wish', []).filter(id => BY[id] && BY[id].price);
  const has = id => wish.includes(id);
  function toggleWish(id, on = !has(id), quiet) {
    if (!BY[id] || !BY[id].price || on === has(id)) return;
    wish = on ? [...wish, id] : wish.filter(x => x !== id); keep.set('wish', wish); showWish();
    if (!quiet) tell(on ? `${BY[id].name} is on your wish list.` : `${BY[id].name} is off your wish list.`);
    if (state.wish) apply();
  }
  const heart = id => { const b = el('button', 'heart'); b.type = 'button'; b.dataset.wish = id; return b; };
  // the least money whose packs hold enough coins
  function packsFor(need) {
    const P = [...D.packs].reverse(), best = [{ coins: 0, use: [] }];
    for (let d = 1; d <= 4000; d++) { let b = best[d - 1]; for (const p of P) if (d >= p.dollars) { const q = best[d - p.dollars]; if (q.coins + p.coins > b.coins) b = { coins: q.coins + p.coins, use: [...q.use, p.name] }; } best[d] = b; if (b.coins >= need) return { dollars: b.use.reduce((s, n) => s + P.find(p => p.name === n).dollars, 0), ...b }; }
  }
  function showWish() {
    for (const n of $$('[data-wish]')) { const on = has(n.dataset.wish), i = BY[n.dataset.wish]; n.setAttribute('aria-pressed', on); if (n.classList.contains('heart')) n.setAttribute('aria-label', `${on ? 'Take' : 'Put'} ${i.name} ${on ? 'off' : 'on'} your wish list`); else n.textContent = on ? 'On your wish list' : 'Add to wish list'; }
    $('#wish-n').textContent = wish.length; $('#wish-open').classList.toggle('full', !!wish.length);
    const list = $('#wish-list'); for (const c of $$('canvas', list)) rest(c); list.textContent = '';
    for (const id of wish) { const i = BY[id], li = el('li'), b = el('button', 'wish-item'), x = el('button', 'x', '×'); b.type = x.type = 'button'; const w = el('span', 'wish-words'); w.append(el('b', '', i.name), coins(i.price)); b.append(picture(i, 5), w); b.onclick = () => { $('#wish').close(); look(id); }; x.setAttribute('aria-label', `Take ${i.name} off your wish list`); x.onclick = () => { toggleWish(id, false); $('#wish-close').focus(); }; li.append(b, x); list.append(li); }
    const total = wish.reduce((s, id) => s + BY[id].price, 0), foot = $('#wish-sum'); foot.textContent = '';
    $('#wish-empty').hidden = !!wish.length; $('#wish-foot').hidden = !wish.length;
    if (total) {
      const t = el('p', 'sum'); t.append('Together ', coins(total)); foot.append(t); const p = packsFor(total);
      if (p) { const n = {}; p.use.forEach(u => n[u] = (n[u] || 0) + 1); const words = D.packs.filter(q => n[q.name]).reverse().map(q => (n[q.name] > 1 ? n[q.name] + ' × ' : '') + q.name).join(' and '); foot.append(el('p', 'mute', `Cheapest way to cover it: ${words}, $${p.dollars}. That leaves you ${num(p.coins - total)} coins.`)); }
      if (['trail_', 'fa_streamer'].reduce((s, k) => s + wish.filter(w => w.startsWith(k)).length, 0) > 1) foot.append(el('p', 'rule', 'You can own several trails and footprints, but wear only one at a time.'));
      const bundle = D.bundle; if (bundle && !has(bundle.id)) { const g = bundle.of.filter(has), sum = g.reduce((s, id) => s + BY[id].price, 0); if (sum > bundle.price) { const b = el('button', 'btn ghost', `Swap for the whole First Ascent set and save ${num(sum - bundle.price)} coins`); b.type = 'button'; b.onclick = () => { wish = wish.filter(x => !g.includes(x)); toggleWish(bundle.id, true); }; foot.append(b); } }
    }
  }
  $('#wish-open').onclick = () => $('#wish').showModal();
  $('#wish-copy').onclick = async () => { const s = 'My Spire Shop wish list:\n' + wish.map(id => `${BY[id].name}: ${num(BY[id].price)} coins`).join('\n'); try { await navigator.clipboard.writeText(s); tell('Copied. Paste it to a friend: most looks can be given as a gift.'); } catch { tell('Your browser did not allow copying.'); } };
  $('#wish-clear').onclick = () => { wish = []; keep.set('wish', wish); showWish(); if (state.wish) apply(); $('#wish-close').focus(); };

  /* ---------- the shelves ---------- */
  const grid = $('#grid'), cards = $$('.ware', grid), heads = $$('.shelf-head', grid), state = { g: 'all', q: '', cap: 0, sort: 'shelf', gift: false, wish: false, open: new Set() };
  for (const c of cards) {
    const i = BY[c.id], a = $('.alcove', c), cv = $('canvas', a); c.item = i; if (cv) bring(cv, i, 10);
    if (i.price) a.append(heart(i.id));
    if (i.slot) { const b = el('button', 'try', 'Try it on'); b.type = 'button'; b.dataset.try = i.id; b.setAttribute('aria-label', 'Try on ' + i.name); a.append(b); }
  }
  const FIRST = 8;
  function apply(jump) {
    const words = state.q.toLowerCase().split(/\s+/).filter(Boolean), plain = state.g === 'all' && !words.length && !state.cap && !state.gift && !state.wish, shelf = state.sort === 'shelf';
    const old = calm ? null : new Map(cards.filter(c => !c.hidden).map(c => [c, c.getBoundingClientRect()]).filter(([, r]) => r.bottom > -200 && r.top < innerHeight + 200));
    let n = 0; const per = {};
    for (const c of cards) {
      const i = c.item, ok = (state.g === 'all' || i.g === state.g) && (!state.cap || (i.price && i.price <= state.cap)) && (!state.gift || i.gift) && (!state.wish || has(i.id)) && words.every(w => i.find.includes(w));
      per[i.g] = (per[i.g] || 0) + (ok ? 1 : 0); if (ok) n++;
      c.hidden = !ok || (plain && shelf && per[i.g] > FIRST && !state.open.has(i.g));
    }
    const order = shelf ? null : [...cards].sort({ low: (a, b) => (a.item.price || 1e9) - (b.item.price || 1e9), high: (a, b) => (b.item.price || 0) - (a.item.price || 0), name: (a, b) => a.item.name.localeCompare(b.item.name) }[state.sort]);
    if (order) grid.append(...order); else for (const h of heads) { grid.append(h, ...cards.filter(c => c.item.g === h.dataset.g)); }
    for (const h of heads) { h.hidden = !shelf || !per[h.dataset.g]; const m = $('.more', h), many = plain && per[h.dataset.g] > FIRST; m.hidden = !many; m.textContent = state.open.has(h.dataset.g) ? 'Show fewer' : `See all ${per[h.dataset.g]}`; }
    $('#count').textContent = n === 1 ? '1 thing' : `${n} things`; $('#none').hidden = n > 0;
    $('#none-why').textContent = state.wish && !wish.length ? 'Your wish list is empty. Tap the heart on anything you like.' : 'Nothing on the shelves matches all of that.';
    for (const b of $$('#rail button')) b.setAttribute('aria-pressed', b.dataset.g === state.g);
    for (const b of $$('#caps button')) b.setAttribute('aria-pressed', +b.dataset.cap === state.cap);
    $('#cap-own').hidden = true; if (state.cap && !$(`#caps [data-cap="${state.cap}"]:not(#cap-own)`)) { $('#cap-own').hidden = false; $('#cap-own').textContent = `Up to ${num(state.cap)}`; $('#cap-own').dataset.cap = state.cap; $('#cap-own').setAttribute('aria-pressed', 'true'); }
    $('#gift').setAttribute('aria-pressed', state.gift); $('#mine').setAttribute('aria-pressed', state.wish);
    const any = state.g !== 'all' || words.length || state.cap || state.gift || state.wish; $('#reset').hidden = !any;
    if (jump) $('.shop').scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'start' });
    if (old && !jump) { let k = 0; for (const c of cards) { if (c.hidden) continue; const r = c.getBoundingClientRect(); if (r.top > innerHeight + 100 || r.bottom < -100) continue; const o = old.get(c), ease = 'cubic-bezier(.2,.8,.2,1)'; if (o) { const x = o.left - r.left, y = o.top - r.top; if (x || y) c.animate([{ transform: `translate(${x}px,${y}px)` }, { transform: 'none' }], { duration: 420, easing: ease }); } else c.animate([{ opacity: 0, transform: 'translateY(18px) scale(.96)' }, { opacity: 1, transform: 'none' }], { duration: 360, delay: Math.min(k++, 12) * 22, easing: ease, fill: 'backwards' }); } }
  }
  const reset = () => { Object.assign(state, { g: 'all', q: '', cap: 0, gift: false, wish: false }); $('#q').value = ''; };
  $('#rail').onclick = e => { const b = e.target.closest('button'); if (b) { state.g = b.dataset.g; apply(true); b.scrollIntoView({ block: 'nearest', inline: 'center' }); } };
  $('#q').oninput = e => { state.q = e.target.value; apply(); };
  $('#sort').onchange = e => { state.sort = e.target.value; apply(); };
  $('#caps').onclick = e => { const b = e.target.closest('button'); if (b) { state.cap = state.cap === +b.dataset.cap ? 0 : +b.dataset.cap; apply(); } };
  $('#gift').onclick = () => { state.gift = !state.gift; apply(); };
  $('#mine').onclick = () => { state.wish = !state.wish; apply(); };
  $('#reset').onclick = $('#none-reset').onclick = () => { reset(); apply(); $('#q').focus({ preventScroll: true }); };
  for (const b of $$('[data-afford]')) b.onclick = () => { reset(); state.cap = +b.dataset.afford; state.sort = $('#sort').value = 'high'; apply(true); };
  for (const b of $$('[data-shelf]')) b.onclick = () => { reset(); state.g = b.dataset.shelf; apply(true); };

  /* light follows the hand over a card, and the card leans towards it */
  if (matchMedia('(hover: hover) and (pointer: fine)').matches) {
    let lit = null, ask = 0;
    document.addEventListener('pointermove', e => {
      const c = e.target.closest && e.target.closest('.lean'); if (lit && lit !== c) lit.style.cssText = ''; lit = c; if (!c || calm || ask) return;
      ask = requestAnimationFrame(() => { ask = 0; if (lit !== c) return; const r = c.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height; c.style.setProperty('--lx', x * r.width + 'px'); c.style.setProperty('--ly', y * r.height + 'px'); c.style.setProperty('--rx', (.5 - y) * 7 + 'deg'); c.style.setProperty('--ry', (x - .5) * 9 + 'deg'); });
    }, { passive: true });
  }

  /* ---------- the quick look ---------- */
  const Q = $('#look'), layers = { a1: true, a2: true }; let now = null;
  const row = (dl, k, v) => { dl.append(el('dt', '', k)); const d = el('dd'); d.append(v); dl.append(d); };
  function look(id) {
    const i = BY[id]; if (!i) return; now = id; layers.a1 = layers.a2 = true;
    const pic = $('#look-pic'); for (const c of $$('canvas', pic)) rest(c); pic.textContent = ''; pic.className = 'look-pic g-' + i.g + (i.sealed ? ' sealed' : '');
    pic.append(picture(i, 20, () => ({ a1: layers.a1 ? 1 : 0, a2: layers.a2 ? 1 : 0 })));
    if (!i.pic) pic.append(el('span', 'sketch', 'Stand-in drawing'));
    $('#look-group').textContent = D.groups[i.g]; $('#look-name').textContent = i.name;
    const pr = $('#look-price'); pr.textContent = ''; if (i.price) pr.append(coins(i.price), el('small', '', `${usd(i.price)} at ${D.rate} coins to the dollar`)); else pr.append(el('span', 'coins', `Given when your account has bought ${num(i.at)} coins`));
    $('#look-line').textContent = i.line; const dl = $('#look-facts'); dl.textContent = '';
    if (i.look) row(dl, 'The look', i.look);
    if (i.a1) for (const k of ['a1', 'a2']) { const b = el('button', 'chip', i[k]); b.type = 'button'; b.setAttribute('aria-pressed', 'true'); if (i.pic) b.disabled = true; b.onclick = () => { layers[k] = !layers[k]; b.setAttribute('aria-pressed', layers[k]); redraw($('canvas', pic)); }; row(dl, k === 'a1' ? 'First addon' : 'Second addon', b); }
    if (i.tier === 'radiant') row(dl, 'Radiant', 'Part of this look glows or moves');
    if (i.pieces) { const u = el('ul', 'pieces'); for (const p of i.pieces) { const li = el('li'), s = el('span', '', (p.count > 1 ? p.count + ' × ' : '') + p.name); li.append(s, coins(p.count * p.price)); u.append(li); } row(dl, 'Inside', u); }
    if (i.full) { const s = el('p', 'saving'); s.append('Bought one by one: ', el('s', '', num(i.full)), '. ', el('b', '', `Together you save ${num(i.full - i.price)} coins (${Math.round((1 - i.price / i.full) * 100)}%).`)); row(dl, 'The saving', s); }
    if (i.limit) row(dl, 'Limit', `Up to ${i.limit} extra on one account`);
    if (i.gift) row(dl, 'As a gift', 'Can be bought for another account, with a short note');
    if (i.back) row(dl, 'Changed your mind', `Unopened, it goes back for its coins within ${D.back} hours`);
    const way = $('#look-way'); way.hidden = !i.way; if (i.way) { way.className = 'way ' + i.way; $('#look-way-b').textContent = i.way === 'air' ? 'A trail: it falls through the air behind you.' : 'Footprints: they lie on the ground where you stepped.'; }
    const buy = $('#look-buy'); buy.hidden = !i.price; buy.textContent = D.enabled ? 'Buy it in the game' : 'Buying is not open yet';
    const w = $('#look-wish'); w.hidden = !i.price; if (i.price) w.dataset.wish = id; const tr = $('#look-try'); tr.hidden = !i.slot; tr.dataset.try = id;
    const same = ITEMS.filter(o => o.id !== id && (i.set && (o.set === i.set || o.set === undefined && o.id === 'set_' + i.set) || o.g === i.g)).sort((a, b) => (a.id === 'set_' + i.set ? -1 : 0) - (b.id === 'set_' + i.set ? -1 : 0) || (b.set === i.set && i.set ? 1 : 0) - (a.set === i.set && i.set ? 1 : 0)).slice(0, 4), more = $('#look-more'); for (const c of $$('canvas', more)) rest(c); more.textContent = '';
    for (const o of same) { const b = el('button', 'mini'); b.type = 'button'; b.append(picture(o, 6), el('span', '', o.name)); b.onclick = () => look(o.id); more.append(b); }
    showWish(); if (!Q.open) Q.showModal(); $('.look-in', Q).scrollTop = 0; Q.scrollTop = 0;
    history.replaceState(null, '', '#' + id);
  }
  function step(d) { const L = $$('.ware:not([hidden])', grid).map(c => c.id), k = L.indexOf(now); if (L.length) look(L[(k < 0 ? 0 : k + d + L.length) % L.length]); }
  $('#look-prev').onclick = () => step(-1); $('#look-next').onclick = () => step(1);
  Q.addEventListener('keydown', e => { if (e.key === 'ArrowLeft') step(-1); if (e.key === 'ArrowRight') step(1); });
  Q.addEventListener('close', () => { history.replaceState(null, '', location.pathname + location.search); for (const c of $$('canvas', Q)) rest(c); $('#look-pic').textContent = $('#look-more').textContent = ''; const c = document.getElementById(now); if (c && !c.hidden) $('.open', c).focus({ preventScroll: true }); });
  for (const d of $$('dialog')) d.addEventListener('click', e => { if (e.target === d || e.target.closest('[data-close]')) d.close(); });

  /* ---------- the fitting room ---------- */
  const SLOTS = [['outfit', 'Outfit'], ['wings', 'Wings'], ['aura', 'Aura'], ['trail', 'Trail or footprints'], ['mount', 'Mount'], ['level', 'Level-up']];
  const worn = { outfit: null, wings: null, aura: null, trail: null, mount: null, level: null, a1: true, a2: true, f: false }; let tab = 'outfit';
  const cv = $('#stage'), sx = cv.getContext('2d'); let sb, back, place = '';
  function stand(id) { // where the climber stands: a real place of the map behind a clear canvas, or the drawn tower room
    place = id; cv.parentNode.style.backgroundImage = id ? `url(img/world_${id}.webp)` : 'none'; $$('#places button').forEach(b => b.setAttribute('aria-pressed', b.dataset.place === id)); redraw(cv);
  }
  $$('#places button').forEach(b => b.onclick = () => stand(b.dataset.place));
  function backdrop(w, h, gy) { // a stone room, one arched window on the night
    const b = new Art.Buf(w, h), T = Art.tone, r = Art.rnd, mid = Math.round(w * .5);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const wall = y < gy - 12, d = Math.hypot((x - mid) / (w * .55), (y - gy + 20) / (h * .8)), k = Math.round((1.1 - Math.min(1.5, d * 1.35)) * 6) / 6; if (wall) { const j = y / 9 | 0, i = (x + (j & 1) * 9) / 18 | 0, e = y % 9 === 0 || (x + (j & 1) * 9) % 18 === 0; b.px(x, y, T('#4a4058', k * 1.7 - .5 + (e ? -.8 : (r(i * 7 + j * 31) - .5) * .5))); } else { const v = (y - gy + 12) / (h - gy + 12), p = Math.floor((x - mid) / (10 + v * 16) + 50); b.px(x, y, T('#7a5236', k * 1.6 - .7 + (p & 1 ? .25 : -.1) + (Math.abs((x - mid) / (10 + v * 16) + 50 - p) < .08 ? -1 : 0))); } }
    const ww = Math.min(50, w * .46), wx = mid - ww / 2, top = Math.max(4, gy - 72);
    for (let y = top; y < gy - 20; y++) for (let x = 0; x < ww; x++) { const ar = top + ww / 2 - Math.sqrt(Math.max(0, (ww / 2) ** 2 - (x - ww / 2) ** 2)); if (y < ar - 3) continue; const edge = y < ar || x < 3 || x > ww - 4; b.px(wx + x, y, edge ? T('#8d8a96', x < ww / 2 ? .6 : -.6) : Art.mix('#141036', '#6a3a5e', Math.round((y - top) / 46 * 6) / 6)); }
    for (let i = 0; i < 14; i++) b.px(wx + 5 + r(i) * (ww - 10), top + 9 + r(i + 9) * 20, '#ffffff', .8);
    b.rect(wx - 3, gy - 21, ww + 6, 3, T('#8d8a96', .8));
    for (const x of [Math.round(mid - ww / 2 - 13), Math.round(mid + ww / 2 + 12)]) { b.box(x - 1, gy - 48, 3, 9, '#5a4020'); b.box(x - 3, gy - 51, 7, 3, '#c79238'); }
    b.ell(mid, gy + 2, Math.min(44, w * .42), 9, '#7a2430', 1); b.ell(mid, gy + 2, Math.min(41, w * .39), 7.6, '#d8a850', 1); b.ell(mid, gy + 2, Math.min(39, w * .37), 6.8, '#8c2c38', 1);
    return { img: b.img, lamps: [Math.round(mid - ww / 2 - 13), Math.round(mid + ww / 2 + 12)] };
  }
  function fit() { const r = cv.parentNode.getBoundingClientRect(), s = r.width > 480 ? 6 : 4, w = Math.max(80, Math.ceil(r.width / s)), h = Math.max(84, Math.ceil(r.height / s)); if (sb && sb.w === w && sb.h === h) return; cv.width = w; cv.height = h; sb = new Art.Buf(w, h); back = backdrop(w, h, h - 13); redraw(cv); }
  animate(cv, t => {
    const g = sb, gy = g.h - 13, cx = Math.round(g.w / 2) + (worn.mount ? -Math.min(24, g.w * .17) : worn.trail ? 10 : 0); g.ox = g.oy = 0; if (place) g.d.fill(0); else g.d.set(back.img.data);
    if (!place) for (const x of back.lamps) Art.flame(g, x, gy - 52, t + x, 1.1);
    if (worn.mount) Art.mount(g, Math.round(g.w / 2) + Math.min(24, g.w * .2), gy - 5, worn.mount, t, 0);
    Art.look(g, cx, gy + 2, worn, t, worn.trail && !calm ? 1 : 0, 1); sx.putImageData(g.img, 0, 0);
  }, 20);
  new ResizeObserver(fit).observe(cv.parentNode); fit(); if ($('#places button')) stand($('#places button').dataset.place);
  function drawTabs() { const T = $('#slots'); T.textContent = ''; for (const [k, n] of SLOTS) { const b = el('button', '', n); b.type = 'button'; b.setAttribute('role', 'tab'); b.id = 'tab-' + k; b.setAttribute('aria-controls', 'racks'); b.setAttribute('aria-selected', tab === k); b.tabIndex = tab === k ? 0 : -1; if (worn[k]) b.classList.add('worn'); b.onclick = () => { tab = k; dress(); $('#tab-' + k).focus({ preventScroll: true }); }; T.append(b); } }
  $('#slots').addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (!d) return; const k = SLOTS.findIndex(s => s[0] === tab); tab = SLOTS[(k + d + SLOTS.length) % SLOTS.length][0]; dress(); $('#tab-' + tab).focus(); });
  function rack(title, list, note) { const R = $('#racks'); if (title) { const h = el('div', 'rack-h'); h.append(el('b', '', title), el('span', '', note)); R.append(h); } const u = el('div', 'rack'); for (const i of list) { const b = el('button', 'peg'); b.type = 'button'; b.dataset.peg = i.id; b.setAttribute('aria-pressed', worn[tab] === i.id); b.append(picture(i, 6), el('span', '', i.name.replace(/ (outfit|mount|wings)$/, '').replace(/^(Aura|Trail) of (a )?/, '').replace(/^Level-up: (a )?/, '').replace(/^./, c => c.toUpperCase())), coins(i.price)); u.append(b); } R.append(u); }
  let drawn = '';
  function dress() {
    drawTabs(); const R = $('#racks'); R.setAttribute('aria-labelledby', 'tab-' + tab);
    if (drawn !== tab) { drawn = tab; for (const c of $$('canvas', R)) rest(c); R.textContent = ''; const L = ITEMS.filter(i => i.slot === tab);
      if (tab === 'trail') { R.append(el('p', 'rule', 'Only one of these can be worn at a time: a trail or footprints, never both. Picking one takes the other off.')); rack('Trails', L.filter(i => i.way === 'air'), 'fall through the air behind you'); rack('Footprints', L.filter(i => i.way === 'ground'), 'lie on the ground where you stepped'); } else rack('', L);
      if (tab === 'mount') R.append(el('p', 'mute', 'Shown beside you here. Every mount has the same speed.')); }
    for (const b of $$('[data-peg]', R)) b.setAttribute('aria-pressed', worn[tab] === b.dataset.peg);
    const on = SLOTS.map(s => worn[s[0]]).filter(Boolean), total = on.reduce((s, id) => s + BY[id].price, 0), W = $('#wearing'); W.textContent = '';
    for (const id of on) { const li = el('li'), n = el('button', 'name', BY[id].name), x = el('button', 'x', '×'); n.type = x.type = 'button'; n.onclick = () => look(id); x.setAttribute('aria-label', 'Take off ' + BY[id].name); x.onclick = () => { worn[BY[id].slot] = null; dress(); $('#keep-look').focus({ preventScroll: true }); }; li.append(n, coins(BY[id].price), x); W.append(li); }
    if (!on.length) W.append(el('li', 'mute', 'Plain travelling clothes. Pick something from the rack.'));
    $('#total').textContent = ''; $('#total').append(coins(total), el('small', '', total ? usd(total) : '')); $('#keep-look').disabled = $('#strip').disabled = !on.length;
    const o = worn.outfit && BY[worn.outfit].a1; $('#addons').hidden = !o; for (const k of ['a1', 'a2']) $('#' + k).setAttribute('aria-pressed', worn[k]); $('#build').setAttribute('aria-pressed', worn.f); redraw(cv);
  }
  function wear(id, scroll) {
    const i = BY[id], s = i && i.slot; if (!s) return; const was = worn[s]; worn[s] = id; tab = s; dress();
    if (s === 'trail' && was && was !== id) tell(`${BY[was].name} came off. Only one trail or set of footprints can be worn at a time.`); else if (scroll) tell(`Now wearing: ${i.name}.`);
    if (scroll) $('#fitting').scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'start' });
  }
  $('#racks').onclick = e => { const b = e.target.closest('[data-peg]'); if (!b) return; if (worn[tab] === b.dataset.peg) { worn[tab] = null; dress(); } else wear(b.dataset.peg); };
  for (const k of ['a1', 'a2']) $('#' + k).onclick = () => { worn[k] = !worn[k]; dress(); };
  $('#build').onclick = () => { worn.f = !worn.f; dress(); };
  $('#strip').onclick = () => { for (const [k] of SLOTS) worn[k] = null; dress(); $('#surprise').focus({ preventScroll: true }); };
  $('#surprise').onclick = () => { const any = k => { const L = ITEMS.filter(i => i.slot === k); return L.length ? L[Math.random() * L.length | 0].id : null; }; worn.outfit = any('outfit'); worn.wings = Math.random() < .7 ? any('wings') : null; worn.aura = Math.random() < .55 ? any('aura') : null; worn.trail = Math.random() < .5 ? any('trail') : null; worn.mount = Math.random() < .3 ? any('mount') : null; worn.level = null; worn.a1 = worn.a2 = true; dress(); };
  $('#keep-look').onclick = () => { const on = SLOTS.map(s => worn[s[0]]).filter(Boolean); on.forEach(id => toggleWish(id, true, true)); tell(on.length === 1 ? 'It is on your wish list.' : `All ${on.length} pieces are on your wish list.`); };

  /* ---------- the night scene ---------- */
  const LOOKS = [['outfit_ashen_knight', 'wings_ember'], ['outfit_starweaver', 'wings_glass', 'aura_snow'], ['outfit_spire_regent', 'aura_gold_motes'], ['outfit_frostpelt_hunter', 'wings_raven', 'aura_rune_ring'], ['outfit_gilded_duelist', 'wings_autumn_leaf', 'trail_petals']].map(l => l.filter(id => BY[id])).filter(l => l.length > 1);
  const hc = $('#scene'), hx = hc.getContext('2d'), hero = { k: 0, since: -9, held: false, mx: 0, my: 0, x: 0, y: 0 }; let L = null;
  const sheet = (w, h, fn) => { const b = new Art.Buf(w, h); fn(b); const c = el('canvas'); c.width = w; c.height = h; c.getContext('2d').putImageData(b.img, 0, 0); return c; };
  function build() {
    const r = hc.parentNode.getBoundingClientRect(), s = r.width > 700 ? 4 : 3, W = Math.ceil(r.width / s), H = Math.ceil(r.height / s); if (L && L.W === W && L.H === H) return;
    hc.width = W; hc.height = H; const wide = r.width > 900, T = Art.tone, R = Art.rnd, mix = Art.mix, gy = H - (r.width > 760 ? 36 : 46), tx = Math.round(W * (wide ? .86 : .8)), fxp = Math.round(W * (wide ? .64 : .46)), P = 12;
    const sky = sheet(W, H, b => { const S = ['#0b0822', '#140e34', '#241648', '#40205a', '#6c2f5c', '#a34a4c', '#d9763e']; for (let y = 0; y < H; y++) { const v = Math.min(5.99, Math.max(0, y / (H * .86)) ** 1.35 * 6), i = v | 0; for (let x = 0; x < W; x++) { const q = v - i, d = ((x & 1) * 2 + (y & 1) * 3 + ((x ^ y) & 1)) / 6; b.px(x, y, q > .35 + d * .5 ? S[i + 1] : S[i]); } } if (W < 220) return; b.glow(tx - 34, H * .2, 34, '#cfd4ff', .35); b.ell(tx - 34, H * .2, 10, 10, '#f2ecff', 1); b.ell(tx - 31, H * .2 - 2, 3, 2, '#d4cbea', 1); b.ell(tx - 38, H * .2 + 3, 2, 2, '#d4cbea', 1); });
    const hills = sheet(W + P * 2, H, b => { for (let x = 0; x < b.w; x++) { const a = H * .64 - Math.abs(((x * .9 + 20) % 74) - 37) * .7 - Math.sin(x * .11) * 3, c = H * .76 - Math.abs(((x + 60) % 52) - 26) * .55 - Math.sin(x * .2) * 2; for (let y = Math.round(a); y < H; y++) b.px(x, y, y < a + 3 ? '#5e3a6c' : '#4a2c60'); for (let y = Math.round(c); y < H; y++) b.px(x, y, y < c + 2 ? '#5a2e52' : '#341e48'); } });
    const wins = [], tower = sheet(W + P * 2, H, b => { // ten floors, each a little narrower than the one below
      const X = tx + P, foot = gy + 2, fh = (foot - H * .13) / 10; b.glow(X, H * .1, 30, '#63d8ef', .55);
      for (let f = 0; f < 10; f++) { const w = 31 - f * 2.1, y1 = foot - f * fh, y0 = y1 - fh; b.poly([X - w + 1.5, y0, X + w - 1.5, y0, X + w, y1, X - w, y1], '#5b4d74'); for (let j = 0; j < 4; j++) for (let i = 0; i < 7; i++) if (R(f * 40 + j * 7 + i) > .55) b.rect(X - w + 3 + i * w / 3.6, y0 + 3 + j * fh / 4, 4, 1, T('#5b4d74', i < 3 ? .6 : -1.4)); b.rect(X - w - 2, y0, w * 2 + 4, 2, '#a08a68'); b.rect(X - w - 2, y0 + 2, w * 2 + 4, 1, '#2a1e38'); const n = f < 3 ? 4 : f < 7 ? 3 : 2; for (let i = 0; i < n; i++) wins.push([f, Math.round(X - P - w * .68 + i * w * 1.36 / (n - 1)) - 1, Math.round(y0 + fh * .42), Math.max(3, Math.round(fh * .4))]); }
      const t = foot - fh * 10; b.poly([X - 11, t, X, t - 16, X + 11, t], '#3e3354'); b.poly([X - 3, t - 14, X, t - 24, X + 3, t - 14, X, t - 9], '#9ff0ff'); });
    const town = sheet(W + P * 4, H, b => { for (let i = 0, x = -6; x < b.w; i++) { const w = 16 + R(i) * 14, h = 9 + R(i + 40) * 13, y = gy + 1 - h, c = ['#4a2f4c', '#3c2a50', '#56344a'][i % 3]; b.rect(x, y, w, h + 14, T(c, -.7)); b.poly([x - 3, y, x + w / 2, y - 8 - R(i + 7) * 5, x + w + 3, y], T(['#6a2f3e', '#3a3a66', '#5c3a34'][i % 3], -.2)); if (i % 2) b.box(x + w - 6, y - 10, 3, 8, '#4a3a50'); for (let j = 0; j < 2 + (w > 22); j++) if (R(i * 5 + j) > .25) { b.glow(x + 5 + j * 7, y + 6, 6, '#ffa63c', .3); b.rect(x + 4 + j * 7, y + 4, 3, 4, '#ffd27a'); } x += w + 1; } });
    const ledge = sheet(W, H, b => { for (let y = gy - 3; y < H; y++) for (let x = 0; x < W; x++) { const j = (y - gy + 3) / 6 | 0, e = (y - gy + 3) % 6 === 0 || (x + j * 9) % 22 === 0, k = 1.2 - Math.abs(x - fxp) / (W * .3); b.px(x, y, T('#5a4a5e', Math.round((k + (y < gy ? .7 : 0) - (e ? 1.1 : 0)) * 3) / 3)); } });
    const cloud = sheet(90, 14, b => { for (let i = 0; i < 16; i++) b.ell(10 + R(i) * 68, 9 - R(i + 5) * 3, 7 + R(i + 9) * 8, 2 + R(i + 3) * 2, '#8a5a86', 1, .32); });
    L = { W, H, gy, tx, fxp, P, sky, hills, tower, town, ledge, cloud, wins, fig: new Art.Buf(124, 92) }; L.fc = el('canvas'); L.fc.width = 124; L.fc.height = 92; L.fx = L.fc.getContext('2d'); redraw(hc);
  }
  let born = 0;
  function scene(t) {
    const { W, H, gy, tx, fxp, P, wins } = L, R = Art.rnd; if (!born) born = t; const age = calm ? 99 : t - born;
    hero.x += (hero.mx - hero.x) * .08; hero.y += (hero.my - hero.y) * .08; const o = k => Math.round(hero.x * k), v = k => Math.round(hero.y * k);
    if (!calm && !hero.held && t - hero.since > 6.5 && hero.since > 0) pick(hero.k + 1, t); if (hero.since < 0) hero.since = t;
    hx.drawImage(L.sky, 0, 0);
    for (let i = 0; i < 70; i++) { hx.globalAlpha = .25 + .75 * Math.abs(Math.sin(t * (.4 + R(i)) + i)); hx.fillStyle = i % 5 ? '#cfd0ff' : '#fff2d0'; hx.fillRect(R(i) * W | 0, R(i + 90) * H * .55 | 0, 1, 1); } hx.globalAlpha = 1;
    const st = (t % 11) / .9; if (!calm && st < 1) for (let i = 0; i < 12; i++) { hx.globalAlpha = (1 - i / 12) * Math.sin(st * Math.PI); hx.fillStyle = '#fff'; hx.fillRect(W * .2 + st * 70 - i * 2 | 0, 8 + st * 26 - i * .8 | 0, 2, 1); } hx.globalAlpha = 1;
    for (let i = 0; i < 4; i++) hx.drawImage(L.cloud, ((t * (1.2 + i * .5) + i * 137) % (W + 120)) - 100 | 0, H * (.14 + i * .11) | 0);
    hx.drawImage(L.hills, -P + o(3), v(1)); hx.drawImage(L.tower, -P + o(5), v(2));
    for (const [f, x, y, h] of wins) { const on = age * 5 - f; if (on < 0) continue; const fl = R(x * 3 + y + (t * 1.5 | 0)) > .06 ? 1 : .55; hx.globalAlpha = Math.min(1, on) * fl; hx.fillStyle = '#ff9a3c'; hx.fillRect(x + o(5) - 1, y + v(2), 5, h); hx.fillStyle = f > 7 ? '#bff6ff' : '#ffe09a'; hx.fillRect(x + o(5), y + v(2), 3, h); } hx.globalAlpha = 1;
    hx.drawImage(L.town, -P * 2 + o(9), v(3) + 3); hx.drawImage(L.ledge, 0, 0);
    const b = L.fig.clear(), lk = LOOKS[hero.k], who = {}; lk.forEach(id => who[BY[id].slot] = id); const g0 = 86; b.ox = b.oy = 0;
    for (const x of [18, 106]) { b.layer(q => { q.box(x - 1, g0 - 12, 3, 12, '#4a3a44'); q.poly([x - 7, g0 - 17, x + 8, g0 - 17, x + 4, g0 - 11, x - 4, g0 - 11], '#8a6238'); q.box(x - 4, g0 - 1, 9, 2, '#4a3a44'); }); Art.flame(b, x, g0 - 18, t + x, 2); } Art.look(b, 62, g0, who, t, who.trail && !calm ? 1 : 0, .6);
    const f = t - hero.since; if (!calm && f < .5) { b.glow(62, g0 - 24, 40, '#fff0c0', 1 - f * 2); for (let i = 0; i < 26; i++) b.px(62 + Math.cos(i * 2.4) * f * 70 * R(i), g0 - 24 + Math.sin(i * 2.4) * f * 60 * R(i), '#ffe08a', 1 - f * 2); }
    L.fx.putImageData(b.img, 0, 0); hx.imageSmoothingEnabled = false; hx.drawImage(L.fc, fxp - 124, gy - g0 * 2 + 7, 248, 184);
    for (let i = 0; i < 34; i++) { const p = Art.fr(t * (.05 + R(i) * .07) + R(i + 30)), x = ((W > 220 ? .4 + R(i + 60) * .6 : R(i + 60)) * W + Math.sin(t * .8 + i) * 6 + o(14) * R(i)) | 0; hx.globalAlpha = Math.sin(p * Math.PI) * .9; hx.fillStyle = i % 3 ? '#ff9a3c' : '#ffe09a'; hx.fillRect(x, H - p * H * .8 | 0, i % 6 ? 1 : 2, i % 6 ? 1 : 2); } hx.globalAlpha = 1;
  }
  function pick(k, t = performance.now() / 1000) {
    hero.k = (k + LOOKS.length) % LOOKS.length; hero.since = live.get(hc) ? t : -9; const l = LOOKS[hero.k], cost = l.reduce((s, id) => s + BY[id].price, 0);
    $('#worn-by').textContent = l.map(id => BY[id].name).join(', '); $('#worn-cost').textContent = ''; $('#worn-cost').append(coins(cost)); $$('#dots button').forEach((b, i) => b.setAttribute('aria-pressed', i === hero.k)); redraw(hc);
  }
  LOOKS.forEach((l, i) => { const b = el('button'); b.type = 'button'; b.setAttribute('aria-label', 'Show ' + l.map(id => BY[id].name).join(', ')); b.onclick = () => { hero.held = true; pick(i, performance.now() / 1000 + (live.get(hc).phase || 0)); }; $('#dots').append(b); });
  $('#take-look').onclick = () => { for (const [k] of SLOTS) worn[k] = null; LOOKS[hero.k].forEach(id => worn[BY[id].slot] = id); worn.a1 = worn.a2 = true; tab = 'outfit'; dress(); $('#fitting').scrollIntoView({ behavior: calm ? 'auto' : 'smooth' }); };
  $('.hero').addEventListener('pointermove', e => { const r = hc.getBoundingClientRect(); hero.mx = .5 - (e.clientX - r.left) / r.width; hero.my = .5 - (e.clientY - r.top) / r.height; hero.mx *= 2; hero.my *= 2; }, { passive: true });
  new ResizeObserver(build).observe(hc.parentNode); build(); pick(0); hero.since = -9; animate(hc, scene, 30);

  /* ---------- everything else that is pressed ---------- */
  for (const c of $$('canvas[data-art]')) if (!live.has(c) && BY[c.dataset.art]) bring(c, BY[c.dataset.art], 12);
  document.addEventListener('click', e => {
    const w = e.target.closest('[data-wish]'); if (w) { toggleWish(w.dataset.wish); return; }
    const t = e.target.closest('[data-try]'); if (t) { if (Q.open) Q.close(); wear(t.dataset.try, true); return; }
    const m = e.target.closest('.more'); if (m) { const g = m.closest('.shelf-head').dataset.g; state.open.has(g) ? state.open.delete(g) : state.open.add(g); apply(); return; }
    if (e.target.closest('[data-buy]')) { tell(D.enabled ? 'Open the Spire Shop in the game to buy this.' : 'Buying opens at the public launch. Until then your wish list keeps it for you, in this browser.'); return; }
    const o = e.target.closest('[data-look]') || e.target.closest('.ware'); if (o && !e.target.closest('dialog')) { e.preventDefault(); look(o.dataset.look || o.id); }
  });
  const hash = () => { const id = decodeURIComponent(location.hash.slice(1)); if (BY[id]) look(id); };
  addEventListener('hashchange', hash);
  setCalm(calm); dress(); worn.outfit = BY.outfit_starweaver ? 'outfit_starweaver' : null; worn.wings = BY.wings_glass ? 'wings_glass' : null; dress(); showWish(); apply(); hash(); requestAnimationFrame(tick);
})();
