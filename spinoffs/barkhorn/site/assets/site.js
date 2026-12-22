// earf.world (C7): the phone menu, the gallery's count, the ask bar, the hero's alt per crop, the old hash addresses
(function () {
  'use strict';
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const phone = matchMedia('(max-width: 760px)');

  // the old single-page addresses (/#speaker-ember, /#lighting, ...) go to the real pages, on load or on a hash change
  const legacy = () => {
    const h = location.hash.slice(1);
    if (location.pathname !== '/' || !h) return;
    const m = /^(speaker|color|colour|hemisphere|core|mantle)-([a-z]+)/.exec(h);
    const route = m && { speaker: 'tropos', color: 'tropos', colour: 'tropos', hemisphere: 'hemisphere', core: 'core', mantle: 'mantle' }[m[1]];
    if (route) location.replace(`/${route}/${m[2]}`);
    else if (h === 'lighting' || h === 'speakers') location.replace('/#family');
    else if (h === 'turntable') location.replace('/mantle/ember');
    else if (h === 'contact') location.replace('/contact');
    else if (h === 'top') history.replaceState(null, '', '/');
  };
  legacy(); addEventListener('hashchange', legacy);

  const ready = fn => document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', fn) : fn();
  ready(() => {
    // the header: a line under it once the page moves
    const head = document.querySelector('.site-head');
    const onScroll = () => head && head.classList.toggle('scrolled', scrollY > 4);
    addEventListener('scroll', onScroll, { passive: true }); onScroll();

    // the phone menu
    const nav = document.querySelector('.nav'), menu = nav && nav.querySelector('.menu');
    if (menu) {
      const set = open => { nav.classList.toggle('open', open); menu.setAttribute('aria-expanded', String(open)); menu.textContent = open ? 'Close' : 'Menu'; };
      menu.addEventListener('click', () => set(!nav.classList.contains('open')));
      document.addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('open')) { set(false); menu.focus(); } });
      phone.addEventListener && phone.addEventListener('change', () => set(false));
    }

    // the hero's picture: its alt names what each crop shows
    const hero = document.querySelector('.hero-pic img');
    if (hero && hero.dataset.altTall) {
      const wide = hero.alt, f = () => { hero.alt = phone.matches ? hero.dataset.altTall : wide; };
      f(); phone.addEventListener && phone.addEventListener('change', f);
    }

    // the header's globe turns: 120 frames on a 10 x 12 sheet, a turn every 4 s; still under reduced motion
    const globes = [...document.querySelectorAll('.brand .globe')];
    if (globes.length && !reduce) {
      const t0 = performance.now();
      const tick = now => { const k = Math.floor((now - t0) * 120 / 4000) % 120;
        const pos = `${(k % 10) * 100 / 9}% ${Math.floor(k / 10) * 100 / 11}%`;
        globes.forEach(g => { g.style.backgroundPosition = pos; }); requestAnimationFrame(tick); };
      const im = new Image(); im.onload = () => requestAnimationFrame(tick); im.src = '/img/globe-spin-light.webp';
    }

    // the gallery on a phone: a swipe, with its count
    const gal = document.querySelector('.gallery');
    if (gal) {
      const figs = [...gal.querySelectorAll('figure')];
      if (figs.length > 1) {
        const c = document.createElement('p'); c.className = 'g-count'; c.setAttribute('aria-live', 'polite');
        gal.after(c);      // in .gallery-wrap: the picture's corner on a phone
        const upd = () => { if (!phone.matches) { c.hidden = true; return; } c.hidden = false;
          const step = Math.max(1, figs[1].offsetLeft - figs[0].offsetLeft);      // one slide and its gap
          const i = Math.round(gal.scrollLeft / step); c.textContent = `${Math.min(i + 1, figs.length)} / ${figs.length}`; };
        gal.addEventListener('scroll', upd, { passive: true }); addEventListener('resize', upd); upd();
      }
    }

    // specifications: the first group open on a wide screen, all closed on a phone
    if (phone.matches) document.querySelectorAll('.specs details[open]').forEach(d => d.removeAttribute('open'));

    // the ask bar, on a phone only: shown once the in-page button has scrolled away above, and not over the enquiry block.
    // Read from the positions on every scroll (an observer misses a jump from far below straight back to the top)
    const bar = document.querySelector('.ask-bar'), ask = document.getElementById('ask'), write = document.getElementById('write');
    if (bar && ask) {
      let queued = false;
      const show = () => { queued = false;
        const a = ask.getBoundingClientRect(), w = write ? write.getBoundingClientRect() : null;
        const on = phone.matches && a.bottom < 0 && !(w && w.top < innerHeight && w.bottom > 0);
        bar.classList.toggle('on', on); bar.hidden = false; bar.setAttribute('aria-hidden', String(!on));
        bar.querySelector('a').tabIndex = on ? 0 : -1; document.body.classList.toggle('has-bar', phone.matches); };
      const q = () => { if (!queued) { queued = true; requestAnimationFrame(show); } };
      addEventListener('scroll', q, { passive: true }); addEventListener('resize', q);
      phone.addEventListener && phone.addEventListener('change', q);
      show();
    }
  });
})();
