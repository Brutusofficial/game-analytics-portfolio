(() => {
const NS = 'http://www.w3.org/2000/svg';
const lang = document.documentElement.lang === 'tr' ? 'tr' : 'en';
const nf = (v, d = 0) => v.toLocaleString(lang === 'tr' ? 'tr-TR' : 'en-US', {minimumFractionDigits: d, maximumFractionDigits: d});
const pct = (v, d = 0) => lang === 'tr' ? '%' + nf(v, d) : nf(v, d) + '%';
const get = el => typeof el === 'string' ? document.querySelector(el) : el;

// Segmented control. The dark layer is a copy of the labels, revealed with clip-path.
function seg(el, onChange) {
  el = get(el);
  const btns = [...el.querySelectorAll('button')];
  const over = document.createElement('div');
  over.className = 'over'; over.setAttribute('aria-hidden', 'true');
  over.innerHTML = btns.map(b => `<span>${b.innerHTML}</span>`).join('');
  el.append(over);
  let cur = Math.max(0, btns.findIndex(b => b.getAttribute('aria-pressed') === 'true'));
  const place = () => {
    const b = btns[cur], w = over.offsetWidth; if (!b) { over.style.clipPath = 'inset(0 0 100% 0 round 10px)'; return; } if (!w) return;
    const l = b.offsetLeft - over.offsetLeft;
    over.style.clipPath = `inset(0 ${Math.max(0, w - l - b.offsetWidth)}px 0 ${Math.max(0, l)}px round 10px)`;
  };
  const set = (i, silent) => {
    cur = i; btns.forEach((b, j) => b.setAttribute('aria-pressed', String(j === i)));
    place(); btns[i].scrollIntoView && el.scrollWidth > el.clientWidth && el.scrollTo({left: btns[i].offsetLeft - 40, behavior: 'smooth'});
    if (!silent) onChange && onChange(btns[i].dataset.v, i);
  };
  btns.forEach((b, i) => b.addEventListener('click', () => { if (i !== cur) set(i); }));
  place(); requestAnimationFrame(() => requestAnimationFrame(() => el.classList.add('on')));
  new ResizeObserver(place).observe(el);
  document.fonts && document.fonts.ready.then(place);
  return {set, clear() { cur = -1; btns.forEach(b => b.setAttribute('aria-pressed', 'false')); place(); }};
}

// Range input with a filled track
function range(el) {
  el = get(el);
  const f = () => el.style.setProperty('--p', (el.value - el.min) / (el.max - el.min) * 100 + '%');
  el.addEventListener('input', f); f(); return f;
}

// Line and stacked-column chart. Moving across it rewrites the headline above.
function plot(el, o) {
  el = get(el);
  el.classList.add('plot');
  el.innerHTML = `<div class="read" aria-live="off"></div><div class="area" tabindex="0" role="img" aria-label="${o.alt || ''}"></div>` +
    (o.key ? `<div class="key">${o.series.map(s => `<span><i class="${s.col ? 'bar' : ''}" style="background:${s.color}"></i>${s.name}</span>`).join('')}</div>` : '');
  const read = el.firstElementChild, area = read.nextElementSibling;
  if (!o.rest) read.remove();
  const H = o.height || 240, n = o.n, pad = {l: 2, r: o.right ?? 34, t: 16, b: 28};
  let W = 0, on = null, linked = [];
  const cols = o.series.some(s => s.col);
  const sx = i => cols ? pad.l + (W - pad.l - pad.r) * (i + .5) / n : pad.l + (W - pad.l - pad.r) * i / (n - 1);
  const sy = v => pad.t + (H - pad.t - pad.b) * (1 - (v - o.min) / (o.max - o.min));
  const say = i => { if (o.rest) read.innerHTML = i == null ? o.rest : o.read(i); };
  function draw() {
    W = area.clientWidth; if (!W) return;
    let g = '';
    for (const t of o.ticks) g += `<line x1="0" x2="${W - pad.r + 6}" y1="${sy(t)}" y2="${sy(t)}" stroke="rgba(0,0,0,.08)"/><text x="${W}" y="${sy(t) + 4}" text-anchor="end">${o.fmt ? o.fmt(t) : t}</text>`;
    const every = Math.max(1, Math.ceil(n * (o.labelW || 62) / (W - pad.r)));
    for (let i = 0; i < n; i += every) g += `<text x="${sx(i)}" y="${H - 6}" text-anchor="${i === 0 && !cols ? 'start' : 'middle'}">${o.label(i)}</text>`;
    for (const m of o.marks || []) {
      const x = sx(m.i), end = m.side === 'left';
      g += `<line x1="${x}" x2="${x}" y1="${pad.t - 10}" y2="${H - pad.b}" stroke="var(--bad)" stroke-dasharray="2 4" stroke-linecap="round"/><text x="${x + (end ? -7 : 7)}" y="${pad.t}" text-anchor="${end ? 'end' : 'start'}" style="fill:var(--bad)">${m.text}</text>`;
    }
    const base = Array(n).fill(o.min), bw = Math.min(30, (W - pad.r) / n * .62);
    for (const s of o.series) {
      if (s.col) s.values.forEach((v, i) => {
        if (!v) return; const y0 = sy(base[i]), y1 = sy(base[i] + v); base[i] += v;
        g += `<rect class="c" data-i="${i}" x="${sx(i) - bw / 2}" y="${y1}" width="${bw}" height="${Math.max(1, y0 - y1 - 1)}" rx="${Math.min(4, bw / 4)}" fill="${s.color}"/>`;
      });
      else g += `<path d="${s.values.map((v, i) => (i ? 'L' : 'M') + sx(i).toFixed(1) + ' ' + sy(v).toFixed(1)).join('')}" fill="none" stroke="${s.color}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>`;
    }
    g += `<g class="cur" style="display:none"><line y1="${pad.t - 6}" y2="${H - pad.b}" stroke="var(--ink)" stroke-opacity=".25"/>${o.series.filter(s => !s.col).map(s => `<circle r="6" fill="${s.color}" stroke="#fff" stroke-width="2.5"/>`).join('')}</g>`;
    area.innerHTML = `<svg height="${H}" viewBox="0 0 ${W} ${H}" aria-hidden="true">${g}</svg>`;
    paint();
  }
  function paint() {
    const c = area.querySelector('.cur'); if (!c) return;
    c.style.display = on == null ? 'none' : '';
    area.querySelectorAll('rect.c').forEach(r => r.style.opacity = on == null || +r.dataset.i === on ? 1 : .32);
    if (on == null) return;
    const x = sx(on), ln = c.querySelector('line'); ln.setAttribute('x1', x); ln.setAttribute('x2', x); ln.style.display = cols ? 'none' : '';
    [...c.querySelectorAll('circle')].forEach((d, k) => { d.setAttribute('cx', x); d.setAttribute('cy', sy(o.series.filter(s => !s.col)[k].values[on])); });
  }
  function focus(i, from) { if (i === on) return; on = i; say(i); paint(); if (!from) linked.forEach(l => l.focus(i, true)); }
  const at = e => { const r = area.getBoundingClientRect(), x = e.clientX - r.left - pad.l, w = W - pad.l - pad.r;
    return Math.max(0, Math.min(n - 1, cols ? Math.floor(x / w * n) : Math.round(x / w * (n - 1)))); };
  area.addEventListener('pointermove', e => focus(at(e)));
  area.addEventListener('pointerdown', e => focus(at(e)));
  area.addEventListener('pointerleave', () => focus(null));
  area.addEventListener('blur', () => focus(null));
  area.addEventListener('keydown', e => {
    const d = {ArrowRight: 1, ArrowLeft: -1}[e.key]; if (!d) return;
    e.preventDefault(); focus(Math.max(0, Math.min(n - 1, (on ?? (d > 0 ? -1 : n)) + d)));
  });
  say(null); draw(); new ResizeObserver(draw).observe(area);
  const api = {focus, link(b) { linked.push(b); b._l(api); }, _l(b) { linked.push(b); }};
  return api;
}

// Horizontal bars; extra series appear as dots on the same track
function bars(el, rows, o = {}) {
  el = get(el); el.classList.add('bars');
  const max = o.max || Math.max(...rows.flatMap(r => [r.v, ...(r.dots || []).map(d => d.v), r.v2 || 0]));
  if (rows.some(r => r.v2 != null)) el.classList.add('two');
  const f = o.fmt || (v => pct(v));
  el.innerHTML = rows.map(r => `<div class="r"><span>${r.name}</span><span class="t"><i style="width:${Math.max(.6, r.v / max * 100)}%${r.color ? `;--c:${r.color}` : ''}"></i>` +
    (r.v2 != null ? `<i style="width:${Math.max(.6, r.v2 / max * 100)}%;--c:${o.color2}"></i>` : '') +
    (r.dots || []).map(d => `<u title="${d.name}: ${f(d.v)}" style="left:${d.v / max * 100}%;--c:${d.color}"></u>`).join('') +
    `</span><span class="v">${f(r.v)}${r.v2 != null ? `<small>${f(r.v2)}</small>` : ''}</span></div>`).join('');
}

// Section navigator
function island() {
  const secs = [...document.querySelectorAll('section[id][data-nav]')]; if (secs.length < 3) return;
  const el = document.createElement('div'); el.className = 'isl';
  el.innerHTML = `<nav aria-label="${lang === 'tr' ? 'Bölümler' : 'Sections'}">${secs.map(s => `<a href="#${s.id}">${s.dataset.nav}</a>`).join('')}</nav>` +
    `<button class="bar" aria-expanded="false"><svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="8"/><circle cx="10" cy="10" r="8" pathLength="100" stroke-dasharray="0 100"/></svg><span class="t"></span></button>`;
  document.body.append(el);
  const nav = el.firstElementChild, bar = nav.nextElementSibling, t = bar.querySelector('.t'), ring = bar.querySelectorAll('circle')[1], links = [...nav.children];
  let cur = -1, open = false; nav.inert = true;
  const size = () => {
    const w = open ? nav.offsetWidth : t.offsetWidth + 61;
    el.style.width = w + 'px'; el.style.height = (open ? nav.offsetHeight + 46 : 46) + 'px';
  };
  const toggle = v => { open = v; el.classList.toggle('open', v); nav.inert = !v; bar.setAttribute('aria-expanded', v); size(); };
  bar.addEventListener('click', () => toggle(!open));
  nav.addEventListener('click', e => { if (e.target.closest('a')) toggle(false); });
  addEventListener('keydown', e => { if (e.key === 'Escape' && open) { toggle(false); bar.focus(); } });
  document.addEventListener('pointerdown', e => { if (open && !el.contains(e.target)) toggle(false); });
  const onScroll = () => {
    const max = document.documentElement.scrollHeight - innerHeight, y = scrollY;
    ring.setAttribute('stroke-dasharray', `${Math.min(100, y / max * 100).toFixed(1)} 100`);
    el.classList.toggle('show', secs[0].getBoundingClientRect().top < innerHeight * .75);
    let i = 0; secs.forEach((s, k) => { if (s.getBoundingClientRect().top < innerHeight * .45) i = k; });
    if (i !== cur) { cur = i; t.textContent = secs[i].dataset.nav; links.forEach((a, k) => k === i ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')); size(); }
  };
  addEventListener('scroll', onScroll, {passive: true}); addEventListener('resize', () => { onScroll(); size(); });
  onScroll(); document.fonts && document.fonts.ready.then(size);
}

window.UI = {seg, range, plot, bars, nf, pct, lang};
document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', island) : island();
})();
