(() => {
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = v => Math.max(0, Math.min(1, v));
const ICON = n => `<svg class="i" aria-hidden="true"><use href="#i-${n}"/></svg>`;

/* ---- hero signature writes itself (video -> canvas, black keyed out) ---- */
(() => {
  const v = $('#heroSig'); if (!v || RM) return;
  const h = v.closest('.sig'), c = document.createElement('canvas');
  c.width = 960; c.height = 400; c.setAttribute('aria-hidden', 'true'); h.prepend(c);
  const ctx = c.getContext('2d', {willReadFrequently: true});
  const draw = () => {
    ctx.drawImage(v, 0, 0, c.width, c.height);
    const img = ctx.getImageData(0, 0, c.width, c.height), d = img.data;
    for (let i = 0; i < d.length; i += 4) { const l = d[i + 1]; d[i] = d[i + 1] = d[i + 2] = 255; d[i + 3] = l < 24 ? 0 : l; }
    ctx.putImageData(img, 0, 0); h.classList.add('playing');
  };
  let started = false, fell = false;
  const loop = () => { if (fell) return; draw(); if (!v.paused && !v.ended) requestAnimationFrame(loop); };
  /* fallback when the phone blocks autoplay (iOS Low Power Mode, data saver): the static signature is revealed stroke-wise */
  const fallback = () => { if (started || fell) return; fell = true; v.pause(); h.classList.add('wipe'); };
  v.playbackRate = 1.6; v.addEventListener('ended', () => fell || draw());
  /* iOS only loads video data after play() is called, so call it now instead of waiting for loadeddata */
  v.addEventListener('playing', () => { if (fell) { v.pause(); return; } v.playbackRate = 1.6; if (!started) { started = true; loop(); } });
  const go = () => { if (fell) return; try { const p = v.play(); if (p) p.catch(() => document.hidden || fallback()); } catch (e) { fallback(); } };
  v.addEventListener('error', fallback);
  go();
  setTimeout(() => { if (!document.hidden) fallback(); }, 1800);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden || fell) return;
    if (!started) { go(); setTimeout(fallback, 1800); } else if (v.paused && !v.ended) { v.play().then(loop).catch(() => {}); } else draw();
  });
})();

/* ---- compact nav once the hero top leaves ---- */
new IntersectionObserver(([e]) => document.body.classList.toggle('is-scrolled', !e.isIntersecting)).observe($('[data-top]'));

/* ---- floating / bottom booking button appears once the hero button is out of view ---- */
const heroCta = $('#heroCta');
if (heroCta) new IntersectionObserver(([e]) => document.body.classList.toggle('show-cta', !e.isIntersecting && e.boundingClientRect.top < 0)).observe(heroCta);

/* ---- scroll-spy + results story ---- */
const navLinks = $$('[data-nav]');
const setSec = id => navLinks.forEach(a => a.getAttribute('href') === '#' + id ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
const slides = $$('.slide'), segs = $$('.segs i'), rsteps = $$('.rstep');
const setRes = n => {
  slides.forEach((s, i) => { s.classList.toggle('on', i === n); s.classList.toggle('before', i < n); s.setAttribute('aria-hidden', i === n ? 'false' : 'true'); });
  segs.forEach((g, i) => g.classList.toggle('on', i <= n));
  rsteps.forEach((r, i) => r.classList.toggle('on', i === n));
};
setRes(0);
let curRes = 0, curSec = '';
const secs = $$('[data-sec]');
const track = vh => {
  let sec = secs[0].dataset.sec;
  for (const s of secs) if (s.getBoundingClientRect().top <= vh * .45) sec = s.dataset.sec;
  if (sec !== curSec) { curSec = sec; setSec(sec); }
  if (rsteps.length) {
    /* phone: the sticky panel covers the top, so aim at the middle of the space under it */
    const sp = innerWidth > 860 ? null : $('.story-panel'), line = sp ? (sp.getBoundingClientRect().bottom + vh) / 2 : vh / 2;
    let best = 0, bd = Infinity;
    rsteps.forEach((r, i) => { const b = r.getBoundingClientRect(), d = Math.abs(b.top + b.height / 2 - line); if (d < bd) { bd = d; best = i; } });
    if (best !== curRes) { curRes = best; setRes(best); }
  }
};

/* ---- reveal on enter ---- */
const rv = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('is-in'); rv.unobserve(e.target); } }), {threshold: .12});
$$('.rv').forEach(n => RM ? n.classList.add('is-in') : rv.observe(n));

/* ---- scroll-driven: progress bar, timeline fill, process connector, hero exit ---- */
const prog = $('.prog'), tl = $('.tl'), fill = $('.tl-fill'), conn = $('.conn i'), steps = $('.steps'), hero = $('.hero'), heroIn = $('.hero-in');
let ticking = false;
const frame = () => {
  ticking = false;
  const vh = innerHeight, de = document.documentElement;
  track(vh);
  prog.style.setProperty('--p', clamp(scrollY / Math.max(1, de.scrollHeight - vh)).toFixed(4));
  if (fill) { const r = tl.getBoundingClientRect(); fill.style.setProperty('--p', clamp((vh * .7 - r.top) / r.height).toFixed(4)); }
  if (conn) { const r = steps.getBoundingClientRect(); conn.style.setProperty('--p', clamp((vh * .85 - r.top) / (vh * .45)).toFixed(4)); }
  if (!RM && heroIn && innerWidth > 860) {
    const r = hero.getBoundingClientRect(), p = clamp(-r.top / r.height);
    heroIn.style.opacity = (1 - .9 * p).toFixed(3);
    heroIn.style.transform = p ? `translateY(${(-60 * p).toFixed(1)}px) scale(${(1 - .06 * p).toFixed(4)})` : '';
  }
};
addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }, {passive: true});
addEventListener('resize', () => { if (innerWidth <= 860 && heroIn) { heroIn.style.opacity = ''; heroIn.style.transform = ''; } frame(); }); frame();

/* ---- mobile menu sheet ---- */
const sheet = $('#sheet'), burger = $('#burger');
const openSheet = o => { sheet.hidden = !o; burger.setAttribute('aria-expanded', o); document.body.style.overflow = o ? 'hidden' : ''; if (o) $('a', sheet).focus(); else burger.focus(); };
burger.addEventListener('click', () => openSheet(true));
$('#sheetClose').addEventListener('click', () => openSheet(false));
$$('a', sheet).forEach(a => a.addEventListener('click', () => openSheet(false)));
addEventListener('keydown', e => { if (e.key === 'Escape' && !sheet.hidden) openSheet(false); });

/* ---- back to top ---- */
$('#toTop').addEventListener('click', () => scrollTo({top: 0, behavior: RM ? 'auto' : 'smooth'}));

/* ---- insights: title cards + reader ---- */
const T = window.TXT;
POSTS.forEach((p, i) => p.url = 'https://www.linkedin.com/feed/update/urn:li:' + POST_URNS[i] + '/');
const TAG_ICON = {series: 'plane', franchise: 'layers', finance: 'bar-chart-3', growth: 'lightbulb', bestshield: 'award'};
const esc = s => s.replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const meta = (p, i) => {
  const lines = p.text.split('\n').map(s => s.trim()).filter(Boolean);
  let title = lines[0], num = String(i + 1).padStart(2, '0');
  if (/مطور أعمال في إجازة/.test(lines[0])) {
    const m = lines[0].match(/الحلقة\s*(\d+)/);
    num = m ? '0' + m[1] : '00';
    if (lines[1] && !lines[1].startsWith('#')) title = lines[1];
  }
  return {title: title.replace(/#[^\s#]+/g, '').trim(), num, tag: p.tags[0]};
};
const row = $('#row'), bar = $('#filters'), reader = $('#reader');
let current = 'all';
bar.innerHTML = T.filters.map(([k, l]) => `<button type="button" data-k="${k}" aria-pressed="${k === 'all'}">${l}</button>`).join('');
const render = () => {
  const list = POSTS.map((p, i) => ({p, i})).filter(({p}) => current === 'all' || p.tags.includes(current));
  row.innerHTML = list.map(({p, i}, n) => {
    const m = meta(p, i), lbl = (T.filters.find(f => f[0] === m.tag) || ['', ''])[1];
    return `<article class="icard v${n % 3}">
      <div class="icard-top"><span class="tile t46">${ICON(TAG_ICON[m.tag] || 'lightbulb')}</span><span class="ghost num">${m.num}</span></div>
      <p class="ttl" dir="rtl" lang="ar">${esc(m.title)}</p>
      <div class="icard-foot"><button type="button" class="open" data-i="${i}">${ICON('book-open')}${T.read}</button>
        <span class="tag">${lbl}</span>
        <a class="ext" href="${p.url}" target="_blank" rel="noopener" aria-label="${T.onLinkedIn}">${ICON('arrow-up-right').replace('class="i"', 'class="i flip"')}</a></div>
    </article>`;
  }).join('');
  row.scrollTo({left: 0});
};
bar.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  $$('button', bar).forEach(x => x.setAttribute('aria-pressed', x === b));
  current = b.dataset.k; render();
});
row.addEventListener('click', e => {
  const b = e.target.closest('.open'); if (!b) return;
  const p = POSTS[+b.dataset.i];
  $('#rdBody').innerHTML = esc(p.text).replace(/(^|\s)(#[^\s#]+)/g, '$1<span class="htag">$2</span>');
  $('#rdLink').href = p.url;
  const art = (window.ARTS || {})[+b.dataset.i], ra = $('#rdArt');
  if (ra) { ra.hidden = !art; if (art) ra.href = art; }
  reader.showModal(); $('#rdBody').scrollTop = 0;
});
$('#rdClose').addEventListener('click', () => reader.close());
reader.addEventListener('click', e => { if (e.target === reader) reader.close(); });
const step = () => (row.querySelector('.icard')?.offsetWidth || 360) + 16;
const dirSign = document.dir === 'rtl' ? -1 : 1;
$('#prev').addEventListener('click', () => row.scrollBy({left: -step() * dirSign, behavior: RM ? 'auto' : 'smooth'}));
$('#next').addEventListener('click', () => row.scrollBy({left: step() * dirSign, behavior: RM ? 'auto' : 'smooth'}));
render();

/* ---- quick-note form: topic picker -> WhatsApp ---- */
let topic = 0;
const topics = $$('.topic');
topics.forEach((t, i) => t.addEventListener('click', () => { topic = i; topics.forEach((x, j) => x.setAttribute('aria-pressed', j === i)); }));
$('#noteForm').addEventListener('submit', e => {
  e.preventDefault();
  const v = id => $('#' + id).value.trim();
  const lines = [T.waHi, `${T.waName}: ${v('nName')}`];
  if (v('nCompany')) lines.push(`${T.waCompany}: ${v('nCompany')}`);
  lines.push(`${T.waTopic}: ${topics[topic].dataset.topic}`);
  if (v('nMsg')) lines.push('', v('nMsg'));
  window.open('https://wa.me/966541741760?text=' + encodeURIComponent(lines.join('\n')), '_blank', 'noopener');
});
})();
