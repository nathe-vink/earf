// earf.world (C7): the phone menu, the gallery's count, the ask bar, the hero's alt per crop, the old hash addresses
(function () {
  'use strict';
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const phone = matchMedia('(max-width: 760px)');

  // the old single-page addresses go to the real pages, on load or on a hash change: every form live's route() answered
  // (product-color, its old product words, the color keys, a view after a slash, the bare words of the old sections)
  const PROD = { speaker: 'tropos', color: 'tropos', colour: 'tropos', tropos: 'tropos', hemisphere: 'hemisphere', dome: 'hemisphere',
    core: 'core', orb: 'core', mantle: 'mantle', turntable: 'mantle' };
  const NAMES = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'];
  const KEY = { red: 'ember', orange: 'dust', amber: 'acid', green: 'poison', blue: 'ice', violet: 'haze', black: 'smoke' };   // ('ice' is both Fog's key and Ice's name: the name wins, as on live)
  const BARE = { tropos: '/tropos/ember', speaker: '/tropos/ember', atmosphere: '/tropos/ember', turn: '/tropos/ember', spec: '/tropos/ember',
    closer: '/tropos/ember', hemisphere: '/hemisphere/ember', dome: '/hemisphere/ember', core: '/core/ember', orb: '/core/ember',
    mantle: '/mantle/ember', turntable: '/mantle/ember', record: '/mantle/ember', speakers: '/#family', lighting: '/#family', lamps: '/#family',
    colours: '/#colors', contact: '/contact', top: '/' };
  const legacy = () => {
    const h = location.hash.slice(1).toLowerCase().split('/')[0];
    if (location.pathname !== '/' || !h || h === 'colors' || h === 'family') return;
    const m = /^([a-z]+)-([a-z]+)$/.exec(h);
    if (m && PROD[m[1]]) { const c = NAMES.includes(m[2]) ? m[2] : KEY[m[2]];
      location.replace(c ? `/${PROD[m[1]]}/${c}` : `/${PROD[m[1]]}/ember`); return; }
    const to = BARE[h];
    if (to === '/') history.replaceState(null, '', '/');
    else if (to) location.replace(to);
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

    // the header's globe: live's still; the 120-frame sheet only when motion is allowed and data isn't saved, after the
    // page has loaded, the frame written only when it changes
    const globes = [...document.querySelectorAll('.brand .globe')];
    const save = navigator.connection && navigator.connection.saveData;
    if (globes.length && !reduce && !save) {
      const start = () => { const im = new Image(); im.onload = () => {
          globes.forEach(g => { g.style.backgroundImage = `url(${im.src})`; g.style.backgroundSize = '1000% 1200%'; });
          const t0 = performance.now(); let last = -1;
          const tick = now => { const k = Math.floor((now - t0) * 120 / 4000) % 120;
            if (k !== last) { last = k; const pos = `${(k % 10) * 100 / 9}% ${Math.floor(k / 10) * 100 / 11}%`; globes.forEach(g => { g.style.backgroundPosition = pos; }); }
            requestAnimationFrame(tick); };
          requestAnimationFrame(tick); };
        im.src = '/img/globe-spin-light.webp'; };
      if (document.readyState === 'complete') start(); else addEventListener('load', start, { once: true });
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
        bar.querySelector('a').tabIndex = on ? 0 : -1; };
      const q = () => { if (!queued) { queued = true; requestAnimationFrame(show); } };
      addEventListener('scroll', q, { passive: true }); addEventListener('resize', q);
      phone.addEventListener && phone.addEventListener('change', q);
      show();
    }
  });
})();
