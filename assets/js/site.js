(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const load = k => { try { return JSON.parse(localStorage.getItem(k)) || {}; } catch { return {}; } };
  const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* 私密瀏覽 */ } };

  const en = document.documentElement.lang === 'en', LAST = en ? 'cz-last-en' : 'cz-last';

  // 首頁：背景影片、路線圖說明、繼續閱讀
  const hero = $('.hero video');
  if (hero && matchMedia('(prefers-reduced-motion: reduce)').matches) { hero.removeAttribute('autoplay'); hero.pause(); }
  const chart = $('.chart');
  if (chart) atlas();
  function atlas() {
    const svg = $('svg', chart), pins = $$('.pin', svg), rows = $$('.part details'), parts = $$('.part'), tabs = $$('.parts a'), world = $('.world', chart);
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches, small = matchMedia('(max-width:860px)');
    const at = Object.fromEntries(pins.map(p => [p.dataset.spot, { p, x: +p.dataset.x, y: +p.dataset.y }]));
    // 標籤放在點的哪一邊，擠在一起的地方才讀得清楚
    const side = { osaka: 'l', honnoji: 'b', hiei: 't', taipei: 'l', dadaocheng: 'l', yehliu: 'l', pingxi: 'l', paris: 'l', dresden: 'b', berlin: 't' };
    let box = [380, 62, 540, 380], main = [], other = [], raf = 0;
    const ratio = () => svg.clientHeight / svg.clientWidth || .7;
    const draw = () => {
      const [x, y, w, h] = box, k = w / svg.clientWidth;
      svg.setAttribute('viewBox', box.map(v => +v.toFixed(4)).join(' '));
      $('.border', svg).style.opacity = Math.min(.7, w / 90);
      const shown = [];
      const order = [...main, ...other.filter(s => !main.includes(s)), 'kyoto', 'taipei', 'berlin', 'tokyo', 'paris', ...Object.keys(at)];
      new Set(order.filter(s => at[s])).forEach(s => {
        const o = at[s], on = main.includes(s) || other.includes(s), g = 46 * k;
        // 沒被選到的點，太靠近其他點就先不畫
        const near = shown.some(q => Math.abs(q.x - o.x) < g * 1.9 && Math.abs(q.y - o.y) < g * .8);
        o.p.classList.toggle('off', !on && near);
        if (on || !near) shown.push(o);
        o.p.setAttribute('transform', `translate(${o.x} ${o.y}) scale(${k})`);
      });
    };
    const fly = to => {
      const r = ratio(), h = Math.max(to[3], to[2] * r), w = h / r;
      to = [to[0] + (to[2] - w) / 2, to[1] + (to[3] - h) / 2, w, h];
      cancelAnimationFrame(raf);
      if (still) { box = to; return draw(); }
      const from = [...box], c = b => [b[0] + b[2] / 2, b[1] + b[3] / 2], a = c(from), z = c(to), t0 = performance.now();
      // 移動距離遠的時候先拉遠再靠近
      const far = Math.hypot(a[0] - z[0], a[1] - z[1]), top = Math.max(from[2], to[2], far * 1.3), ms = 700 + Math.min(900, 130 * Math.log2(1 + top / Math.min(from[2], to[2])));
      const step = now => {
        const t = Math.min(1, (now - t0) / ms), q = t < .5 ? 2 * t * t : 1 - (2 - 2 * t) ** 2 / 2;
        const lw = Math.log(from[2]) * (1 - q) + Math.log(to[2]) * q, up = Math.max(0, Math.log(top) - Math.max(Math.log(from[2]), Math.log(to[2])));
        const w = t === 1 ? to[2] : Math.exp(lw + up * Math.sin(Math.PI * q));
        // 位置跟著目前的寬度走，靠近時才不會甩過頭
        const m = Math.abs(from[2] - to[2]) < 1e-6 || up > 0 ? q : (from[2] - w) / (from[2] - to[2]);
        const x = a[0] + (z[0] - a[0]) * m, y = a[1] + (z[1] - a[1]) * m, h = w * r;
        box = t === 1 ? to : [x - w / 2, y - h / 2, w, h];
        draw();
        if (t < 1) raf = requestAnimationFrame(step);
      };
      raf = requestAnimationFrame(step);
    };
    const line = (list, cls) => list.slice(1).map((s, i) => {
      const a = at[list[i]], b = at[s], dx = b.x - a.x, dy = b.y - a.y;
      return `<path class="${cls}" d="M${a.x} ${a.y}Q${(a.x + b.x) / 2 + dy * .12} ${(a.y + b.y) / 2 - Math.abs(dx) * .18} ${b.x} ${b.y}"/>`;
    }).join('');
    const pick = row => {
      main = row.dataset.main.split(' '); other = row.dataset.side ? row.dataset.side.split(' ') : [];
      pins.forEach(p => { const s = p.dataset.spot; p.classList.toggle('main', main.includes(s)); p.classList.toggle('side', !main.includes(s) && other.includes(s)); });
      $('.ways', svg).innerHTML = line(main, 'main') + line(other, 'side');
      const q = [...main, ...other].map(s => at[s]), xs = q.map(o => o.x), ys = q.map(o => o.y);
      const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
      // 只有一個地方時，也留下看得出是哪一國的範圍
      const least = main.includes('honnoji') ? 9 : x1 - x0 < .01 ? 34 : x1 - x0 < 3 ? (x0 < 820 ? 2.8 : 5) : 24;
      const w = Math.max(least, (x1 - x0) * 1.5), h = Math.max(least * .5, (y1 - y0) * 1.9);
      fly([(x0 + x1 - w) / 2, (y0 + y1 - h) / 2, w, h]);
      world.hidden = false;
    };
    const showPart = n => {
      parts.forEach((p, i) => { p.hidden = i + 1 !== n; });
      tabs.forEach((a, i) => { a.classList.toggle('on', i + 1 === n); a.setAttribute('aria-current', i + 1 === n); });
    };
    const open = row => {
      showPart(parts.indexOf(row.closest('.part')) + 1);
      row.open = true;
    };
    rows.forEach(row => row.addEventListener('toggle', () => {
      if (!row.open) return;
      const y = $('summary', row).getBoundingClientRect().top;
      rows.forEach(r => { if (r !== row) r.open = false; });
      // 上面的章節收起來時，讓點的那一章留在原來的位置
      if (ready) scrollBy({ top: $('summary', row).getBoundingClientRect().top - y, behavior: 'instant' });
      pick(row);
    }));
    tabs.forEach((a, i) => a.addEventListener('click', ev => {
      ev.preventDefault();
      showPart(i + 1);
      const first = $('details', parts[i]);
      if (!$('details[open]', parts[i])) first.open = true;
      if (small.matches) chart.scrollIntoView({ block: 'nearest' });
    }));
    // 點地圖上的地點：打開下一個去過那裡的章節
    pins.forEach(p => {
      const s = p.dataset.spot, t = $('text', p), d = side[s] || 'r';
      t.setAttribute('text-anchor', { l: 'end', r: 'start' }[d] || 'middle');
      t.setAttribute('x', { l: -13, r: 13 }[d] || 0); t.setAttribute('y', { t: -14, b: 26 }[d] || 5);
      p.addEventListener('click', () => {
        const hit = rows.filter(r => `${r.dataset.main} ${r.dataset.side}`.split(' ').includes(s)), now = hit.findIndex(r => r.open);
        open(hit[(now + 1) % hit.length]);
      });
    });
    world.addEventListener('click', () => { fly([0, 40, 1000, 390]); world.hidden = true; });
    addEventListener('resize', () => { box[3] = box[2] * ratio(); draw(); });
    let ready = false;
    draw();
    const seen = load(LAST).ch;
    open(rows[Number.isInteger(seen) && rows[seen - 1] ? seen - 1 : 0]);
    setTimeout(() => { ready = true; }, 300);
  }
  const start = $('#start'), last = load(LAST);
  if (start && Number.isInteger(last.ch) && last.ch >= 1 && last.ch <= $$('.part details').length) {
    start.href = `read/ch${String(last.ch).padStart(2, '0')}.html#resume`;
    start.textContent = en ? `Continue ${last.no || ''}` : `繼續讀${last.no || ''}`;
  }

  // 插圖與角色頁：一次只顯示一個分類，網址指到裡面的人物或章節時會打開那一類
  const tabBar = $('#tabs');
  if (tabBar) {
    const links = $$('a', tabBar), panels = $$('.panel');
    const show = jump => {
      const hit = location.hash.length > 1 && document.getElementById(decodeURIComponent(location.hash.slice(1)));
      const at = Math.max(0, panels.findIndex(p => hit && p.contains(hit)));
      panels.forEach((p, i) => { p.hidden = i !== at; });
      links.forEach((a, i) => i === at ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
      if (jump && hit) (panels.includes(hit) ? tabBar : hit).scrollIntoView({ behavior: 'instant' });
    };
    [...links, ...$$('.next-tab a')].forEach(a => a.addEventListener('click', ev => {
      if (ev.metaKey || ev.ctrlKey || ev.shiftKey) return;
      ev.preventDefault();
      history.pushState(null, '', a.hash);
      show(!links.includes(a));
    }));
    addEventListener('hashchange', () => show(true));
    addEventListener('popstate', () => show(false));
    show(true);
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
