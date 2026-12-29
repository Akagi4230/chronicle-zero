(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const load = k => { try { return JSON.parse(localStorage.getItem(k)) || {}; } catch { return {}; } };
  const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* 私密瀏覽 */ } };

  const en = document.documentElement.lang === 'en', LAST = en ? 'cz-last-en' : 'cz-last';

  // 首頁：背景影片、路線圖說明、繼續閱讀
  const hero = $('.hero video');
  if (hero && matchMedia('(prefers-reduced-motion: reduce)').matches) { hero.removeAttribute('autoplay'); hero.pause(); }
  const cap = $('#caption');
  if (cap) {
    const [m, b] = $$('p', cap), stops = $$('.stops a');
    const show = a => {
      stops.forEach(s => s.classList.toggle('on', s === a));
      m.textContent = `${a.dataset.when}　${a.dataset.where}`;
      b.textContent = a.dataset.blurb;
    };
    stops.forEach(a => { a.addEventListener('mouseenter', () => show(a)); a.addEventListener('focus', () => show(a)); });
    show(stops[0]);
  }
  const start = $('#start'), last = load(LAST);
  if (start && Number.isInteger(last.ch) && last.ch >= 1 && last.ch <= $$('.stops a').length) {
    start.href = `read/ch${String(last.ch).padStart(2, '0')}.html#resume`;
    start.textContent = en ? `Continue ${last.no || ''}` : `繼續讀${last.no || ''}`;
  }

  // 影片與歌曲：一次只播一個
  document.addEventListener('play', ev => {
    if (ev.target.muted) return;
    $$('video,audio').forEach(x => { if (x !== ev.target && !x.muted) x.pause(); });
  }, true);

  // 設定圖放大
  const dlg = $('#sheet');
  if (dlg) {
    $$('[data-sheet]').forEach(a => a.addEventListener('click', ev => {
      if (ev.metaKey || ev.ctrlKey) return;
      ev.preventDefault();
      const i = $('img', dlg);
      i.src = a.href; i.alt = $('img', a).alt;
      dlg.showModal();
    }));
    dlg.addEventListener('click', () => dlg.close());
    dlg.addEventListener('close', () => $('img', dlg).removeAttribute('src'));
  }

  // 閱讀頁
  const text = $('.text');
  if (!text) return;
  const root = document.documentElement, pref = load('cz-read');
  const night = $('#theme'), isNight = () => root.dataset.theme ? root.dataset.theme === 'night' : document.body.classList.contains('night-paper');
  const label = () => { night.textContent = isNight() ? (en ? 'Day' : '日間') : (en ? 'Night' : '夜間'); night.setAttribute('aria-pressed', isNight()); };
  night.addEventListener('click', () => { pref.theme = root.dataset.theme = isNight() ? 'day' : 'night'; save('cz-read', pref); label(); });
  label();

  const secs = $$('section', text), here = $('#here'), prog = $('#prog'), ch = +text.dataset.ch;
  const paras = $$('p', text);
  // 目前畫面最上方的段落：二分搜尋，長章節也不卡
  const topPara = () => {
    let lo = 0, hi = paras.length - 1;
    while (lo < hi) { const mid = (lo + hi) >> 1; paras[mid].getBoundingClientRect().bottom > 60 ? hi = mid : lo = mid + 1; }
    return lo;
  };
  const go = n => { const p = paras[n]; if (p) scrollTo({ top: p.getBoundingClientRect().top + scrollY - 70, behavior: 'instant' }); };
  $$('[data-size]', $('.tools')).forEach(b => b.addEventListener('click', () => {
    const keep = topPara(), inText = text.getBoundingClientRect().top < 0;
    pref.size = root.dataset.size = Math.min(4, Math.max(1, (+root.dataset.size || 2) + +b.dataset.size));
    save('cz-read', pref);
    if (inText) go(keep);
  }));

  let tick = false;
  const update = () => {
    tick = false;
    const r = text.getBoundingClientRect();
    prog.style.transform = `scaleX(${Math.min(1, Math.max(0, -r.top / (r.height - innerHeight)))})`;
    if (r.top > 0) return;
    const s = secs.filter(x => x.getBoundingClientRect().top < 120).pop();
    if (s) here.textContent = $('h2', s).lastChild.textContent;
    save(LAST, { ch, no: text.dataset.no || text.dataset.title.split(' ')[0], p: topPara() });
  };
  addEventListener('scroll', () => { if (!tick) { tick = true; requestAnimationFrame(update); } }, { passive: true });
  if (location.hash === '#resume') {
    history.replaceState(null, '', location.pathname);
    if (last.ch === ch) (document.fonts?.ready || Promise.resolve()).then(() => go(last.p));
  }
  const toc = $('.toc'), bar = $('#bar');
  toc.addEventListener('toggle', () => {
    const y = bar.getBoundingClientRect().top;
    if (toc.open && y > innerHeight * .3) scrollBy({ top: y });
  });
  $$('a', toc).forEach(a => a.addEventListener('click', () => toc.open = false));
  document.addEventListener('click', ev => { if (!toc.contains(ev.target)) toc.open = false; });
  document.addEventListener('keydown', ev => { if (ev.key === 'Escape') toc.open = false; });
})();
