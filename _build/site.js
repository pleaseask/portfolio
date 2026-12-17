(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const views = $$('.view'), side = $('.side'), toggle = $('.nav-toggle');
  const pane = $('#pane'), shade = $('#shade'), body = $('#pane-body'), title = $('#pane-t'),
        num = $('#pane-n'), prev = $('#pane-prev'), next = $('#pane-next');
  let list = [], at = 0, opener = null;

  // 右側蓋板：圖片放大（同一頁的圖可以左右切換）、名詞說明
  const openPane = (wide, from) => {
    opener = from; pane.classList.toggle('wide', wide);
    prev.hidden = next.hidden = num.hidden = !wide;
    pane.hidden = shade.hidden = false; $('.pane-x').focus();
  };
  const closePane = () => {
    if (pane.hidden) return;
    pane.hidden = shade.hidden = true; body.textContent = '';
    if (opener && opener.isConnected) opener.focus();
  };
  const showShot = i => {
    at = (i + list.length) % list.length;
    const b = list[at], fig = document.createElement('figure'), im = new Image(), cap = document.createElement('p');
    fig.className = 'pane-stage' + (b.classList.contains('lite') ? ' lite' : '');
    im.src = b.dataset.src; im.alt = b.dataset.cap; fig.append(im);
    cap.className = 'pane-cap'; cap.textContent = b.dataset.cap;
    body.replaceChildren(fig, cap); body.scrollTop = 0;
    num.textContent = (at + 1) + ' / ' + list.length;
    prev.hidden = next.hidden = list.length < 2;
  };
  const showTerm = b => {
    const g = $('#gloss [data-term="' + b.dataset.term + '"]');
    if (!g) return;
    title.textContent = g.dataset.title; body.innerHTML = g.innerHTML; openPane(false, b);
  };
  document.addEventListener('click', e => {
    const z = e.target.closest('.zoom'), t = e.target.closest('.term');
    if (z) {
      const v = z.closest('.view');
      list = $$('.zoom', v); title.textContent = v.dataset.title;
      openPane(true, z); showShot(list.indexOf(z));
    } else if (t) showTerm(t);
    else if (e.target.closest('#pane-prev')) showShot(at - 1);
    else if (e.target.closest('#pane-next')) showShot(at + 1);
    else if (e.target.closest('.pane-x') || e.target === shade) closePane();
  });
  document.addEventListener('keydown', e => {
    if (pane.hidden) return;
    if (e.key === 'Escape') closePane();
    else if (pane.classList.contains('wide') && e.key === 'ArrowLeft') showShot(at - 1);
    else if (pane.classList.contains('wide') && e.key === 'ArrowRight') showShot(at + 1);
  });

  // 側欄的作品清單：讀者用 > 鈕自己開關。自己開的不會被收起來；
  // 沒動過的那一組，只在讀者正看那家公司或它的作品時展開。
  const grps = $$('.n-grp[data-id]'); let cur = '';
  const paint = () => grps.forEach(g => {
    const here = g.dataset.id === cur;
    if (!here && g.dataset.state === 'closed') g.dataset.state = '';
    const open = g.dataset.state === 'open' || (here && g.dataset.state !== 'closed');
    g.classList.toggle('is-open', open); $('.n-tog', g).setAttribute('aria-expanded', String(open));
  });
  side.addEventListener('click', e => {
    const b = e.target.closest('.n-tog'); if (!b) return;
    const g = b.closest('.n-grp'); g.dataset.state = g.classList.contains('is-open') ? 'closed' : 'open'; paint();
  });

  // 中間一次只顯示一頁；側欄標出現在在哪
  const go = () => {
    const el = document.getElementById(decodeURIComponent(location.hash.slice(1))) || views[0];
    const v = el.closest('.view') || views[0];
    views.forEach(x => x.classList.toggle('on', x === v));
    $$('.side nav a').forEach(a => {
      const id = a.getAttribute('href').slice(1);
      a.classList.toggle('here', id === v.id);
      a.classList.toggle('open', id === v.dataset.co);
      if (id === v.id) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    });
    cur = v.dataset.co || v.id; paint();
    document.title = (v.id === 'home' ? '' : v.dataset.title + '｜') + '林煌耆｜遊戲企劃作品與經歷';
    closePane(); side.classList.remove('nav-open'); toggle.setAttribute('aria-expanded', 'false');
    if (el === v) scrollTo(0, 0); else el.scrollIntoView();
  };
  addEventListener('hashchange', go); go();

  toggle.addEventListener('click', () => {
    toggle.setAttribute('aria-expanded', String(side.classList.toggle('nav-open')));
  });

  // 轉 PDF 或列印：圖片全部載入（每一頁由列印樣式全部展開）
  const loadAll = () => $$('img[loading]').forEach(i => i.removeAttribute('loading'));
  addEventListener('beforeprint', loadAll);
  if (new URLSearchParams(location.search).has('print')) { document.documentElement.classList.remove('js'); loadAll(); }
})();
