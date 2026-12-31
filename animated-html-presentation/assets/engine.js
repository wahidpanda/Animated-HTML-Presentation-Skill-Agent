(() => {
'use strict';
const PRISTINE = '<!doctype html>\n' + document.documentElement.outerHTML;
const $ = (s, r = document) => r.querySelector(s);
// All text goes through textContent / createTextNode: deck content is never parsed as HTML.
function el(tag, attrs, ...kids) {
  const svg = /^(svg|rect|line|polyline|circle|text|path)$/.test(tag);
  const n = svg ? document.createElementNS('http://www.w3.org/2000/svg', tag) : document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) if (v !== undefined && v !== null && v !== false) n.setAttribute(k, v);
  for (const c of kids.flat()) if (c !== undefined && c !== null && c !== false) n.append(c);
  return n;
}
const safeUrl = (u, img) => typeof u === 'string' && (img ? /^(https:|data:image\/|(?![a-z]+:|\/\/))/i : /^https?:\/\//i).test(u) ? u : null;

function chart(s, fmt) {
  const W = 1000, H = 360, v = (s.values || []).map(Number), L = s.labels || [], u = s.unit || '';
  const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, 'aria-hidden': 'true' });
  if (s.kind === 'donut') {
    const total = v.reduce((a, b) => a + b, 0) || 1; let off = 0;
    v.forEach((x, i) => {
      const p = x / total * 100, op = 1 - i * (0.7 / Math.max(v.length - 1, 1));
      svg.append(el('circle', { cx: 260, cy: 180, r: 130, fill: 'none', style: 'stroke:var(--accent)', 'stroke-width': 64, 'stroke-opacity': op, pathLength: 100, 'stroke-dasharray': `${Math.max(p - .6, 0)} ${100 - Math.max(p - .6, 0)}`, 'stroke-dashoffset': -off, transform: 'rotate(-90 260 180)' }));
      svg.append(el('rect', { x: 500, y: 60 + i * 46, width: 22, height: 22, class: 'dot', 'fill-opacity': op }));
      svg.append(el('text', { x: 536, y: 78 + i * 46 }, `${L[i]}: ${fmt(x)}${u}`));
      off += p;
    });
  } else {
    const max = Math.max(0, ...v), min = Math.min(0, ...v), span = max - min || 1;
    const y = x => 35 + (max - x) / span * 270, step = W / Math.max(v.length, 1);
    svg.append(el('line', { x1: 0, x2: W, y1: y(0), y2: y(0), class: 'axis' }));
    if (s.kind === 'line') svg.append(el('polyline', { class: 'line', pathLength: 1, points: v.map((x, i) => `${step * (i + .5)},${y(x)}`).join(' ') }));
    v.forEach((x, i) => {
      const cx = step * (i + .5), w = Math.min(step * .6, 120);
      svg.append(s.kind === 'line' ? el('circle', { class: 'dot', cx, cy: y(x), r: 8 })
        : el('rect', { class: 'bar', x: cx - w / 2, y: Math.min(y(x), y(0)), width: w, height: Math.abs(y(x) - y(0)), rx: 4 }));
      svg.append(el('text', { x: cx, y: y(Math.max(x, 0)) - 14, 'text-anchor': 'middle' }, fmt(x) + u));
      svg.append(el('text', { x: cx, y: 345, 'text-anchor': 'middle' }, String(L[i] ?? '')));
    });
  }
  const table = el('table', { class: 'sr' }, el('caption', null, s.title || 'Chart data'), v.map((x, i) => el('tr', null, el('th', null, String(L[i])), el('td', null, fmt(x) + u))));
  return el('div', { class: 'chart' }, svg, table, s.summary && el('p', { class: 'summary' }, s.summary));
}

const R = {
  title: s => [s.subtitle && el('p', { class: 'sub' }, s.subtitle)],
  section: s => R.title(s), closing: s => R.title(s),
  bullets: s => [el('ul', { class: 'big' }, (s.items || []).map(t => el('li', { class: s.build && 'frag' }, t)))],
  cards: s => [el('div', { class: 'grid', style: `--n:${Math.min((s.items || []).length, (s.items || []).length === 4 ? 2 : 3)}` }, (s.items || []).map(c => el('div', { class: 'card' + (s.build ? ' frag' : '') }, el('h3', null, c.title), el('p', null, c.text))))],
  compare: s => [el('div', { class: 'grid', style: `--n:${(s.columns || []).length}` }, (s.columns || []).map(c => el('div', { class: 'card' }, el('h3', null, c.title), el('ul', null, (c.items || []).map(t => el('li', null, t))))))],
  stats: (s, fmt) => [el('div', { class: 'grid', style: `--n:${Math.min((s.items || []).length, 4)}` }, (s.items || []).map(t => el('div', { class: 'card stat' }, el('b', { 'data-to': t.value, 'data-pre': t.prefix || '', 'data-suf': t.suffix || '', 'data-dec': t.decimals || 0 }, (t.prefix || '') + fmt(t.value, t.decimals) + (t.suffix || '')), el('span', null, t.label))))],
  chart: (s, fmt) => [chart(s, fmt)],
  flow: s => {
    const out = el('p', { class: 'explain', 'aria-live': 'polite' });
    const btns = (s.steps || []).map(st => el('button', { type: 'button', 'aria-pressed': 'false' }, st.title));
    const pick = i => { btns.forEach((b, j) => b.setAttribute('aria-pressed', i === j)); out.textContent = s.steps[i].text || ''; };
    btns.forEach((b, i) => b.onclick = () => pick(i));
    if (btns.length) pick(0);
    return [el('div', { class: 'flow' }, btns), out];
  },
  timeline: s => [el('div', { class: 'timeline' }, (s.events || []).map(e => el('div', { class: s.build && 'frag' }, el('b', null, e.when), el('h3', null, e.title), el('p', null, e.text))))],
  quote: s => [el('blockquote', null, s.quote), s.by && el('p', { class: 'sub' }, '— ' + s.by)],
  code: s => [el('pre', { tabindex: 0 }, el('code', null, s.code))],
  table: s => [el('table', null, el('thead', null, el('tr', null, (s.headers || []).map(h => el('th', { scope: 'col' }, h)))), el('tbody', null, (s.rows || []).map(r => el('tr', null, r.map(c => el('td', null, String(c)))))))],
  poll: s => {
    const votes = (s.options || []).map(() => 0);
    const rows = (s.options || []).map((o, i) => {
      const n = el('span', { class: 'votes' }, '0'), b = el('button', { type: 'button' }, el('i'), el('span', null, o), n);
      b.onclick = () => { votes[i]++; const max = Math.max(...votes); rows.forEach((r, k) => { r.lastChild.textContent = votes[k]; r.firstChild.style.width = votes[k] / max * 100 + '%'; }); };
      return b;
    });
    return [el('div', { class: 'poll' }, rows), el('p', { class: 'summary' }, s.explain || 'Count hands, then tap once per vote.')];
  },
  flip: s => [el('div', { class: 'grid', style: `--n:${Math.min((s.cards || []).length, 3)}` }, (s.cards || []).map(c => {
    const b = el('button', { type: 'button', class: 'flip', 'aria-pressed': 'false', 'aria-live': 'polite' }, c.front);
    b.onclick = () => { const on = b.getAttribute('aria-pressed') !== 'true'; b.setAttribute('aria-pressed', on); b.textContent = on ? c.back : c.front; };
    return b;
  }))],
  statement: s => [s.subtitle && el('p', { class: 'sub' }, s.subtitle)],
  bento: s => [el('div', { class: 'bento' }, (s.items || []).map((c, i) => el('div', { class: 'card' + (s.build && i ? ' frag' : ''), style: `--i:${i}` }, el('h3', null, c.title), el('p', null, c.text))))],
  quiz: s => {
    const out = el('p', { class: 'explain', 'aria-live': 'polite' });
    const btns = (s.options || []).map(o => el('button', { type: 'button' }, o));
    btns.forEach((b, i) => b.onclick = () => {
      btns.forEach((x, j) => x.className = j === s.answer ? 'right' : j === i ? 'wrong' : '');
      out.textContent = (i === s.answer ? '✓ ' : '✗ ') + (s.explain || '');
    });
    return [el('div', { class: 'opts' }, btns), out];
  },
  tokens: s => {
    const box = el('textarea', { rows: 2, 'aria-label': s.title }), chips = el('div', { class: 'chips', 'aria-live': 'polite' });
    box.value = s.text || '';
    const draw = () => chips.replaceChildren(...(box.value.match(/[\p{L}\p{M}\p{N}]+|[^\s\p{L}\p{M}\p{N}]/gu) || []).slice(0, 40).map((t, i) => el('span', { class: 'chip', style: `--i:${i}` }, t)));
    box.oninput = draw; draw();
    return [box, chips, s.explain && el('p', { class: 'summary' }, s.explain)];
  },
  image: s => [el('figure', null, el('img', { src: safeUrl(s.src, true), alt: s.alt || '' }), el('figcaption', null, [s.caption, s.credit].filter(Boolean).join(' · ')))],
  references: (s, fmt, deck) => [el('ol', { class: 'refs' }, (deck.sources || []).map(r => el('li', null, [r.publisher, r.year && `(${r.year})`, r.title, r.type && `[${r.type}]`].filter(Boolean).join(' '), ' ', safeUrl(r.url) && el('a', { href: r.url, target: '_blank', rel: 'noopener noreferrer' }, r.url), r.accessed && ` — accessed ${r.accessed}`)))]
};

function download(deck) {
  const json = JSON.stringify(deck).replace(/</g, '\\u003c');
  const html = PRISTINE.replace(/(<script type="application\/json" id="deck-data">)[\s\S]*?(<\/script>)/, (_, x, y) => x + json + y);
  const a = el('a', { href: URL.createObjectURL(new Blob([html], { type: 'text/html' })), download: 'presentation.html' });
  a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

function present(deck) {
  const m = deck.meta || {}, lang = m.lang || 'en', bn = lang.startsWith('bn');
  const loc = bn ? 'bn-BD' : lang;
  const fmt = (n, d) => { try { return Number(n).toLocaleString(loc, { minimumFractionDigits: d || 0, maximumFractionDigits: d ?? 2 }); } catch { return String(n); } };
  const root = document.documentElement;
  root.lang = lang; root.dir = m.dir || (/^(ar|he|fa|ur)\b/.test(lang) ? 'rtl' : 'ltr');
  document.title = m.title || 'Presentation';
  document.body.className = `theme-${m.theme || 'light-pro'} t-${m.transition || 'fade'} ${m.motion === 'none' ? 'still' : 'anim'}`;
  const num = Object.fromEntries((deck.sources || []).map((s, i) => [s.id, i + 1]));
  const slides = deck.slides.map((s, i) => {
    const big = /^(title|section|closing|statement)$/.test(s.type);
    const inner = el('div', { class: 'inner' }, s.kicker && el('p', { class: 'kicker' }, s.kicker), s.title && el(big ? 'h1' : 'h2', null, s.title), (R[s.type] || R.bullets)(s, fmt, deck));
    inner.querySelectorAll('.grid>*, .bento>*, .big>li, .flow>*, .timeline>*, .opts>*, .poll>*').forEach(n => n.style.setProperty('--i', [...n.parentNode.children].indexOf(n)));
    // Word-by-word reveal for hero headlines only; textContent stays identical.
    const h1 = inner.querySelector('h1');
    if (h1) h1.replaceChildren(...h1.textContent.split(/(\s+)/).map((w, k) => /\S/.test(w) ? el('span', { class: 'w', style: `--i:${k / 2}` }, w) : w));
    const cites = (s.cite || []).map(id => { const r = (deck.sources || [])[num[id] - 1]; return r && `[${fmt(num[id])}] ${r.publisher || r.title}${r.year ? ', ' + r.year : ''}`; }).filter(Boolean).join('; ');
    const flag = s.illustrative ? 'Illustrative data, not real' : '';
    return el('section', { class: `slide type-${s.type}`, 'aria-roledescription': 'slide', 'aria-label': `${i + 1} / ${deck.slides.length}` }, inner,
      el('div', { class: 'foot' }, el('span', null, [flag, cites].filter(Boolean).join(' · ')), el('span', null, fmt(i + 1))));
  });
  const stage = el('main', { class: 'stage' }, slides);
  const bar = el('div', { class: 'bar-top' }), live = el('p', { class: 'sr', 'aria-live': 'polite' }), count = el('span');
  const notes = el('aside', { class: 'panel notes', hidden: '' }), over = el('div', { class: 'panel overview', hidden: '' }), blank = el('div', { class: 'blank', hidden: '' });
  const proof = el('aside', { class: 'panel proof', hidden: '' }), saveBtn = el('button', { type: 'button', class: 'save', hidden: '' }, '⬇ Save edited HTML');
  saveBtn.onclick = () => download(deck);
  let cur = 0, win = null, start = Date.now(), touch = null, editing = false;
  const frags = () => [...slides[cur].querySelectorAll('.frag')];
  const noteText = () => deck.slides[cur].notes || 'No notes for this slide.';

  function sync() {
    if (!win || win.closed) return;
    const t = Math.floor((Date.now() - start) / 1000), d = win.document;
    d.getElementById('n').textContent = noteText();
    d.getElementById('h').textContent = `${cur + 1}/${slides.length}  ${deck.slides[cur].title || ''}`;
    d.getElementById('x').textContent = 'Next: ' + (deck.slides[cur + 1]?.title || '—');
    d.getElementById('t').textContent = `${Math.floor(t / 60)}:${String(t % 60).padStart(2, '0')}`;
  }
  function count_up(node) {
    if (m.motion === 'none' || document.body.classList.contains('still') || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    node.querySelectorAll('[data-to]').forEach(b => {
      const to = +b.dataset.to, t0 = performance.now(), final = b.textContent;
      const tick = t => { const p = Math.min((t - t0) / 1100, 1); b.textContent = p < 1 ? b.dataset.pre + fmt(to * (1 - (1 - p) ** 3), +b.dataset.dec) + b.dataset.suf : final; if (p < 1) requestAnimationFrame(tick); };
      b.dataset.final ? 0 : (b.dataset.final = 1, requestAnimationFrame(tick), setTimeout(() => delete b.dataset.final, 1200));
    });
  }
  function fit() {
    const reflow = innerWidth < 700 && innerHeight > innerWidth;
    document.body.classList.toggle('reflow', reflow);
    stage.style.setProperty('--s', Math.min(innerWidth / 1280, innerHeight / 720));
    const inner = slides[cur].firstElementChild;
    inner.style.transform = '';
    if (!reflow && inner.offsetHeight > 572) inner.style.transform = `scale(${572 / inner.offsetHeight})`;
  }
  function evidence() {
    const s = deck.slides[cur], src = Object.fromEntries((deck.sources || []).map(x => [x.id, x]));
    const how = { page: 'Checked on the source page', excerpt: 'Seen in a search excerpt only', user: 'Supplied by the presenter' };
    const rows = (s.evidence || []).map(e => { const r = src[e.source] || {};
      return el('li', null, el('strong', null, e.claim), el('br'), [r.publisher, r.title, e.locator].filter(Boolean).join(' · '),
        e.quote && el('q', null, e.quote), el('em', null, how[e.checked] || 'Not marked as checked'),
        safeUrl(r.url) && el('a', { href: r.url, target: '_blank', rel: 'noopener noreferrer' }, r.url)); });
    proof.replaceChildren(el('h3', null, 'Where this comes from'), rows.length ? el('ul', null, rows)
      : el('p', null, s.illustrative ? 'Illustrative data, not real.' : 'No evidence recorded for this slide.'));
  }
  // Click-to-edit: match each text element back to the string in the deck that produced it.
  function edit() {
    editing = !editing;
    document.body.classList.toggle('editing', editing);
    saveBtn.hidden = !editing;
    const spots = [];
    const walk = o => Object.entries(o).forEach(([k, v]) => { if (typeof v === 'string' && !/^(type|notes|kind|src|checked|source)$/.test(k)) spots.push({ o, k, v }); else if (v && typeof v === 'object' && k !== 'evidence') walk(v); });
    walk(deck.slides[cur]);
    slides[cur].querySelectorAll('.inner :is(h1,h2,h3,p,li,blockquote,td,th,figcaption)').forEach(n => {
      const at = spots.findIndex(x => x.v === n.textContent);
      if (at < 0 || [...n.children].some(x => x.className !== 'w')) return;
      n.textContent = n.textContent;
      const spot = spots.splice(at, 1)[0];
      n.contentEditable = editing ? 'plaintext-only' : 'inherit';
      n.oninput = () => { spot.o[spot.k] = n.textContent; };
    });
  }
  const themes = [...new Set([...[...document.querySelectorAll('style')].map(n => n.textContent).join('').matchAll(/\.theme-([\w-]+)\{/g)].map(x => x[1]))];
  function retheme() {
    deck.meta = deck.meta || {};
    const nextName = themes[(themes.indexOf(deck.meta.theme || 'light-pro') + 1) % themes.length];
    document.body.classList.remove(`theme-${deck.meta.theme || 'light-pro'}`);
    document.body.classList.add(`theme-${nextName}`);
    deck.meta.theme = nextName; live.textContent = nextName;
  }
  function go(i, back) {
    if (editing) edit();
    cur = Math.max(0, Math.min(slides.length - 1, i));
    slides.forEach((s, j) => { s.classList.toggle('on', j === cur); s.classList.toggle('past', j < cur); s.inert = j !== cur; });
    if (back) frags().forEach(f => f.classList.add('shown'));
    bar.style.width = (cur + 1) / slides.length * 100 + '%';
    count.textContent = `${fmt(cur + 1)} / ${fmt(slides.length)}`;
    live.textContent = `${count.textContent}: ${deck.slides[cur].title || ''}`;
    notes.textContent = noteText(); evidence();
    try { history.replaceState(null, '', '#' + (cur + 1)); } catch { /* embedded previews (about:srcdoc) forbid URL changes */ }
    fit(); count_up(slides[cur]); sync();
  }
  const next = () => { const f = frags().find(x => !x.classList.contains('shown')); f ? f.classList.add('shown') : cur < slides.length - 1 && go(cur + 1); };
  const prev = () => { const f = frags().filter(x => x.classList.contains('shown')).pop(); f ? f.classList.remove('shown') : cur > 0 && go(cur - 1, true); };
  const full = () => { const p = document.fullscreenElement ? document.exitFullscreen() : root.requestFullscreen?.(); p?.catch(() => { live.textContent = 'Full screen is blocked here. Open the file in your browser.'; }); };
  function overview() {
    over.hidden = !over.hidden;
    if (over.hidden) return;
    over.replaceChildren(...deck.slides.map((s, i) => { const b = el('button', { type: 'button' }, `${fmt(i + 1)}. ${s.title || s.type}`); b.onclick = () => { over.hidden = true; go(i); }; return b; }));
    over.children[cur].focus();
  }
  function speaker() {
    win = window.open('', 'speaker', 'width=640,height=520');
    if (!win) { notes.hidden = false; return; }
    const d = win.document;
    d.title = 'Speaker view';
    d.body.replaceChildren(...[['t', 'h1'], ['h', 'h2'], ['n', 'p'], ['x', 'p']].map(([id, tag]) => { const n = d.createElement(tag); n.id = id; return n; }));
    d.body.style.cssText = 'font:20px/1.6 system-ui,sans-serif;padding:24px;white-space:pre-wrap';
    d.onkeydown = key; sync();
  }
  function key(e) {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const t = e.target;
    if (t.closest?.('textarea,input,[contenteditable=plaintext-only]')) { if (e.key === 'Escape') t.blur(); return; }
    if ((e.key === ' ' || e.key === 'Enter') && t.closest?.('button,a')) return;
    const rtl = root.dir === 'rtl';
    const map = { ArrowRight: rtl ? prev : next, ArrowLeft: rtl ? next : prev, ArrowDown: next, ArrowUp: prev, PageDown: next, PageUp: prev, ' ': e.shiftKey ? prev : next, Enter: next,
      Home: () => go(0), End: () => go(slides.length - 1), f: full, o: overview, s: speaker, b: () => blank.hidden = !blank.hidden,
      n: () => notes.hidden = !notes.hidden, v: () => proof.hidden = !proof.hidden, e: edit, t: retheme, m: () => document.body.classList.toggle('still'),
      Escape: () => { over.hidden = notes.hidden = blank.hidden = proof.hidden = true; } };
    const f = map[e.key.length === 1 ? e.key.toLowerCase() : e.key];
    if (f) { e.preventDefault(); f(); }
  }
  const icon = d => el('svg', { viewBox: '0 0 24 24', 'aria-hidden': 'true' }, el('path', { d }));
  const btn = (label, d, fn) => { const b = el('button', { type: 'button', 'aria-label': label, title: label }, icon(d)); b.onclick = fn; return b; };
  const nav = el('nav', { 'aria-label': 'Slide controls' }, btn('Previous (←)', 'M15 5l-7 7 7 7', prev), count, btn('Next (→)', 'M9 5l7 7-7 7', next),
    btn('Overview (O)', 'M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z', overview), btn('Notes (N)', 'M5 4h14v16H5zM8 9h8M8 13h8M8 17h5', () => notes.hidden = !notes.hidden),
    btn('Speaker view (S)', 'M3 5h18v11H3zM9 20h6M12 16v4', speaker), btn('Evidence for this slide (V)', 'M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM16 16l5 5M8 11l2 2 4-4', () => proof.hidden = !proof.hidden),
    btn('Edit text (E)', 'M4 20l4-1L19 8l-3-3L5 16zM14 7l3 3', edit), btn('Change theme (T)', 'M12 3a9 9 0 1 0 0 18c2 0 1-3 3-3h3c2 0 3-1 3-3 0-7-4-12-9-12zM7 11h.01M10 7h.01M15 7h.01', retheme),
    btn('Motion on/off (M)', 'M8 5v14M16 5v14', () => document.body.classList.toggle('still')), btn('Full screen (F)', 'M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5', full));
  let idle;
  const wake = () => { nav.classList.remove('idle'); clearTimeout(idle); idle = setTimeout(() => nav.classList.add('idle'), 2500); };
  ['mousemove', 'touchstart'].forEach(ev => addEventListener(ev, wake, { passive: true }));
  wake();
  document.body.replaceChildren(bar, stage, nav, notes, proof, saveBtn, over, blank, live);
  document.addEventListener('keydown', key);
  addEventListener('resize', fit);
  addEventListener('hashchange', () => { const n = parseInt(location.hash.slice(1), 10) - 1; if (n >= 0 && n !== cur) go(n); });
  stage.addEventListener('touchstart', e => touch = [e.touches[0].clientX, e.touches[0].clientY], { passive: true });
  stage.addEventListener('touchend', e => { if (!touch) return; const dx = e.changedTouches[0].clientX - touch[0], dy = e.changedTouches[0].clientY - touch[1]; if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy)) (dx < 0) === (root.dir !== 'rtl') ? next() : prev(); });
  blank.onclick = () => blank.hidden = true;
  setInterval(sync, 1000);
  addEventListener('beforeprint', () => slides.forEach(s => { s.inert = false; s.firstElementChild.style.transform = ''; }));
  addEventListener('afterprint', () => go(cur));
  go((parseInt(location.hash.slice(1), 10) || 1) - 1);
}

function parse(text) {
  const a = text.indexOf('{'), b = text.lastIndexOf('}');
  if (a < 0 || b < a) throw new Error('No JSON found. Paste the whole answer from your AI.');
  const d = JSON.parse(text.slice(a, b + 1));
  if (!Array.isArray(d.slides) || !d.slides.length) throw new Error('"slides" list is missing or empty.');
  d.slides.forEach((s, i) => { if (!R[s.type]) throw new Error(`Slide ${i + 1}: unknown type "${s.type}"`); });
  return d;
}
function studio(kit) {
  document.body.className = 'theme-studio is-studio';
  const list = kit.templates || [];
  let picked = list[0] || {};
  const tiles = list.map(t => {
    const b = el('button', { type: 'button', class: `tile theme-${t.theme}`, 'data-id': t.id, 'aria-pressed': String(t === picked) },
      el('span', { class: 'mini slide type-title' }, el('b', null, t.name), el('i'), el('i')), el('small', null, t.use || ''));
    b.onclick = () => { picked = t; tiles.forEach(x => x.setAttribute('aria-pressed', String(x === b))); };
    return b;
  });
  const field = (label, node) => el('label', null, label, node);
  const topic = el('input', { placeholder: 'How vaccines train the immune system' }), audience = el('input', { placeholder: 'First-year students' });
  const language = el('input', { value: 'English' }), count = el('input', { type: 'number', min: 1, max: 30, value: 8 });
  const area = el('textarea', { 'aria-label': 'Deck JSON', placeholder: 'Paste the whole answer here' });
  const msg = el('p', { role: 'status', class: 'msg' }), promptBox = el('textarea', { 'aria-label': 'Prompt for your AI', class: 'prompt', readonly: '', hidden: '' });
  const file = el('input', { type: 'file', accept: '.json,.txt', 'aria-label': 'Open a JSON file' });
  file.onchange = async () => area.value = await file.files[0].text();
  const run = fn => () => { try { msg.textContent = ''; fn(parse(area.value)); } catch (e) { msg.textContent = e.message; msg.scrollIntoView({ block: 'nearest' }); } };
  const button = (text, fn, cls) => { const b = el('button', { type: 'button', class: cls }, text); b.onclick = fn; return b; };
  const copy = button('Copy prompt', async () => {
    promptBox.value = `${kit.base_prompt || ''}\n\nDECK KIND: ${picked.name}. ${picked.brief}\nTheme: ${picked.theme}\nSuggested slide order: ${(picked.deck?.slides || []).map(s => s.type).join(', ')}\n\nTOPIC: ${topic.value || '(ask me)'}\nAUDIENCE: ${audience.value || 'general'}\nLANGUAGE: ${language.value || 'English'}\nSLIDES: ${count.value}`;
    promptBox.hidden = false; promptBox.select();
    try { await navigator.clipboard.writeText(promptBox.value); msg.textContent = 'Prompt copied. Paste it into your AI chat.'; } catch { msg.textContent = 'Select the prompt below and copy it (Ctrl+C or Cmd+C).'; }
  }, 'primary');
  const preview = button('Preview template', () => picked.deck && present(structuredClone(picked.deck)));
  const step = (n, title, ...body) => el('section', { class: 'step' }, el('h2', null, el('span', null, String(n)), title), ...body);
  document.body.replaceChildren(el('main', { class: 'studio' },
    el('header', null, el('h1', null, 'Presentation Studio'), el('p', null, 'Turn any AI chat into an animated, interactive slide deck. No install, no code.')),
    step(1, 'Pick a starting point', el('div', { class: 'gallery' }, tiles)),
    step(2, 'Describe your talk', el('div', { class: 'form' }, field('Topic', topic), field('Audience', audience), field('Language', language), field('Number of slides', count)), el('div', { class: 'row' }, copy, preview), promptBox),
    step(3, 'Paste the AI answer', area, file, el('div', { class: 'row' }, button('Show presentation', run(present), 'primary'), button('Download HTML', run(d => { download(d); msg.textContent = 'Download started. If nothing arrives, you are in a preview window: open this file in your browser.'; }))), msg)));
}
let data = null;
try { data = JSON.parse($('#deck-data').textContent); } catch { /* handled below */ }
data?.slides?.length ? present(data) : studio(data || {});
})();
