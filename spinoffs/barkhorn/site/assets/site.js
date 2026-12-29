// The header's globe, as live does it. With the opening (the home page, first visit of a session, its inline scripts):
// the colour globe turns large on its ground, flies and shrinks onto the header's globe while the ground closes in
// behind it, and the header's globe takes over at the same pose on the same clock (one clock, 30 frames a second from
// the first drawn frame), turning on without a break. On a colour wash the header's globe is the brand's one-colour
// spin in the header's ink: frame k of the colour turn and frame k mod 40 of the one-colour spin are the same pose.
// Live is one page: after its opening the header turned on through the whole visit, and only the visit's first page
// could open. Here every link loads a page, so (ONE_VISIT) the pages after the opening turn on the same clock, and only
// the visit's first page can open. Without the opening (phones, reduced motion, a visit that started elsewhere, after a
// reload): the still small cut, as live shows its still globe. Nothing turns on hover or on load, and nothing under
// reduced motion.
(() => {
  const S = {"frames": 40, "cols": 10, "rows": 4, "cell": 96, "degrees": 60, "step": 1.5}, L = 4000;                    // the colour turn: 120 frames in 4 s (30 a second), 1.5 degrees each
  const ONE_VISIT = true;                          // false: every page but the home after its opening shows the still cut
  const KEY = 'earf-turn';                         // the clock's zero, in ms since 1970, for the pages after the opening
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const root = document.documentElement, G = window.__globe;
  const target = document.querySelector('body > header.top .brand .mark');
  const spin = target && target.querySelector('.spin'), brand = target && target.closest('.brand');
  const ink = brand && brand.classList.contains('ink-white') ? 'white' : 'black';
  const sheet = k => `/brand/spin/earf-globe-${k}-spin.webp`;
  const origin = performance.timeOrigin || (Date.now() - performance.now());
  const pos = j => `${(j % S.cols) * 100 / (S.cols - 1)}% ${Math.floor(j / S.cols) * 100 / (S.rows - 1)}%`;
  const opened = root.classList.contains('intro');
  const store = (k, v) => { try { if (v === null) sessionStorage.removeItem(k); else if (v !== undefined) sessionStorage.setItem(k, v); return sessionStorage.getItem(k); } catch (e) { return null; } };
  if (ONE_VISIT) store('earf-opened', '1');      // only the visit's first page can open (on live, links never reload it)
  // where the opening's clock stands, as the clock's zero in ms since 1970 (it holds while a frame is missing, so it is
  // read again as the page is left)
  const keep = () => { if (ONE_VISIT && G && G.t !== null && opened) { G.at(performance.now()); store(KEY, String(origin + G.t - G.f * L / 120)); } };

  // the header on the opening's clock, from its own frames once they are in; on and on, as live's header turns. They
  // show from the landing on (the spin is its own layer: hidden under the flight's ground it was still there)
  let handed = false, show = () => {};
  if (!reduce && G && spin && opened) {
    let on = false, hj = -1;
    show = () => { if (on || !G.mono) return; on = true; hj = G.at(performance.now()) % S.frames;
      spin.style.backgroundPosition = pos(hj); spin.style.backgroundImage = `url("${G.mono}")`; brand.classList.add('spinning'); };
    (function globeTurn(now) {
      if (G.mono) {
        const j = G.at(now) % S.frames;
        if (j !== hj) { hj = j; spin.style.backgroundPosition = pos(j); }
        if (handed) show();
      }
      requestAnimationFrame(globeTurn);
    })(performance.now());
    addEventListener('pagehide', keep);
  } else if (ONE_VISIT && spin) {
    // a later page of a visit that had the opening: the same clock from its zero, in this header's ink, from the moment
    // the frames are in (until then the still cut). A reload ends it, as a reload of live's page shows the still globe
    const nav = performance.getEntriesByType ? performance.getEntriesByType('navigation')[0] : null;
    if (nav && nav.type === 'reload') store(KEY, null);
    const zero = +store(KEY) || 0;
    if (zero && !reduce) {
      const im = new Image(); im.fetchPriority = 'low'; im.src = sheet(ink);
      (im.decode ? im.decode() : new Promise((r, j) => { im.onload = r; im.onerror = j; })).then(() => {
        let on = false, hj = -1;
        (function globeTurn(now) {
          const j = ((Math.floor((origin + now - zero) * 120 / L) % S.frames) + S.frames) % S.frames;
          if (j !== hj) { hj = j; spin.style.backgroundPosition = pos(j); }
          if (!on) { on = true; spin.style.backgroundImage = `url("${im.src}")`; brand.classList.add('spinning'); }
          requestAnimationFrame(globeTurn);
        })(performance.now());
      }, () => {});
    }
  }

  // the opening (live's): the globe turns large in the middle of its ground until the first picture is decoded (at least
  // 0.9 s, so it is seen, and never more than 4.5 s), then flies and shrinks onto the header's globe while the ground, a
  // circle centred on it, closes in behind it; the picture fades up beneath as it goes, and the header's globe takes over
  // at the flyer's pose, the flyer fading off it. The page is held at the top while it plays: the header it lands on
  // scrolls with the page.
  (function opening() {
    const splash = document.querySelector('.splash'), flyer = document.querySelector('.flyer');
    const hero = document.querySelector('.cover-fig > img'), night = root.classList.contains('night');
    // live fades the flyer off the header's globe in 120 ms by day (the same render beneath: unseen) and in 300 ms when
    // one render gives way to another (its night globe to its day globe). Here the colour globe always gives way to the
    // one-colour globe, so it takes live's 300 ms; swapped in one frame (or nearly, in 120 ms) the white globe flashes in
    const FADE = 300;
    // live's ground closes into a header of its own colour, so its last part is never seen (by day it is gone into the
    // header before the landing). On a coloured header the same circle would close round the landed globe as a ring of
    // the ground's colour, so here the ground fades out while the circle is still well clear of the globe (0.3 s to
    // 0.15 s before the landing, when 93% to 99% of its closing is done), and the circle, its path and its pace are live's
    const GONE = [0.7, 0.85];
    let finished = false, landed = false;
    const KEYS = ['ArrowUp', 'ArrowDown', 'PageUp', 'PageDown', 'Home', 'End', ' '];
    // (F1) keys typed into a field are the visitor's: the opening never swallows them (but PageUp and PageDown, which scroll)
    const typing = t => !!(t && t.closest && (t.closest('input, textarea, select') || t.isContentEditable));
    const hold = e => { if (e.type === 'keydown' && typing(e.target) && e.key !== 'PageUp' && e.key !== 'PageDown') return; if (e.type !== 'keydown' || KEYS.includes(e.key)) e.preventDefault(); };
    const done = () => { if (finished) return; finished = true;
      if (splash) splash.remove(); if (flyer) flyer.remove();
      if (night) { const tc = document.querySelector('meta[name="theme-color"][data-intro]'); if (tc) tc.remove(); }
      root.classList.remove('intro', 'night'); if (target) target.style.visibility = '';
      ['wheel', 'touchmove', 'keydown'].forEach(e => removeEventListener(e, hold));
      requestAnimationFrame(() => root.classList.remove('opening'));
      handed = true; show(); keep();
      // the other ink's frames, for the next pages' headers (the home's are already in)
      if (ONE_VISIT && opened && !reduce) { const im = new Image(); im.fetchPriority = 'low'; im.src = sheet(ink === 'white' ? 'black' : 'white'); } };
    const land = () => { if (finished || landed) return; landed = true;   // the ground is behind the globe now, all of it
      handed = true; show(); target.style.visibility = 'visible'; splash.remove();
      const off = () => { show(); flyer.animate([{ opacity: 1 }, { opacity: 0 }], { duration: FADE, easing: 'ease-out', fill: 'forwards' }).finished.then(done, done); };
      if (!G || G.mono) off(); else (G.monoWait = G.monoWait || []).push(off); };   // (on a slow line, the colour globe waits on the header for its frames)
    if (!opened || !splash || !flyer || !target || !hero || reduce) { done(); return; }
    ['wheel', 'touchmove', 'keydown'].forEach(e => addEventListener(e, hold, { passive: false }));
    const wait = ms => new Promise(r => setTimeout(r, ms));
    const ready = (hero.decode ? hero.decode() : Promise.resolve()).catch(() => {});
    // (and once the globe is turning: on a slow line this lighter page has its picture before the first frames, and the
    // globe would fly still; live's heavier page never got there first. Within the same 4.5 s)
    const turning = (G && G.first) || Promise.resolve();
    Promise.race([Promise.all([ready, wait(900), turning]), wait(4500)]).then(() => {
      if (finished) return;
      if (scrollY) scrollTo(0, 0);
      const a = flyer.getBoundingClientRect(), b = target.getBoundingClientRect();
      const ax = a.left + a.width / 2, ay = a.top + a.height / 2, bx = b.left + b.width / 2, by = b.top + b.height / 2;
      const R = Math.hypot(Math.max(ax, innerWidth - ax), Math.max(ay, innerHeight - ay)) + 2, T = 1000;
      const easing = 'cubic-bezier(.7, 0, .2, 1)';
      root.classList.remove('opening');                                 // the picture fades up as the ground goes
      if (!flyer.animate || !b.width) { done(); return; }
      flyer.animate([{ transform: 'none' }, { transform: `translate(${bx - ax}px, ${by - ay}px) scale(${b.width / a.width})` }],
        { duration: T, easing, fill: 'forwards' });
      // the circle ends a hair inside the globe (live: on its edge), so not even a 1 px outline is left at the landing
      splash.animate([{ clipPath: `circle(${R}px at ${ax}px ${ay}px)` }, { clipPath: `circle(${b.width * 0.46}px at ${bx}px ${by}px)` }],
        { duration: T, easing, fill: 'forwards' }).finished.then(land, done);
      splash.animate([{ opacity: 1 }, { opacity: 1, offset: GONE[0] }, { opacity: 0, offset: GONE[1] }, { opacity: 0 }],
        { duration: T, fill: 'forwards' });
      setTimeout(done, T + 800);                                        // in case an animation never reports
    });
    setTimeout(done, 7000);                                             // never longer than this
  })();
})();

// The light switch on a lamp picture: two renders of the same lamp from one camera, lit and unlit. The figure names
// its twin render (data-twin); its file is fetched after the page has loaded, or at the first press if that comes
// sooner, and laid over the first picture once it has decoded (invisible until pressed; a 300 ms fade, by the
// stylesheet). Only the picture on show is read out; the button carries the state (aria-pressed: the light is on).
(() => {
  // when the browser is next idle, or after 1.5 s at the latest (an idle callback alone may never come)
  const idle = f => (window.requestIdleCallback ? requestIdleCallback(f, { timeout: 1500 }) : setTimeout(f, 800));
  document.querySelectorAll('.fig.sw[data-twin]').forEach(fig => {
    const btn = fig.querySelector('.light');
    const first = fig.querySelector('img');
    if (!btn || !first) return;
    let ready = null, twin = null;
    const fetchTwin = () => ready || (ready = new Promise(ok => {
      const im = new Image();
      im.className = 'sw-alt'; im.alt = fig.dataset.twinAlt || ''; im.decoding = 'async';
      ['width', 'height'].forEach(k => { if (first.hasAttribute(k)) im.setAttribute(k, first.getAttribute(k)); });
      im.setAttribute('aria-hidden', 'true');
      im.dataset.light = first.dataset.light === 'on' ? 'off' : 'on';
      im.onload = () => (im.decode ? im.decode().catch(() => {}) : Promise.resolve()).then(() => { first.after(im); twin = im; ok(true); });
      im.onerror = () => ok(false);
      im.src = fig.dataset.twin;
    }));
    btn.hidden = false;
    btn.addEventListener('click', () => {
      const on = btn.getAttribute('aria-pressed') !== 'true';
      btn.setAttribute('aria-pressed', String(on));
      fetchTwin().then(good => {
        if (btn.getAttribute('aria-pressed') !== String(on)) return;      // pressed again while the file came
        if (!good) { btn.setAttribute('aria-pressed', String(!on)); btn.hidden = true; return; }
        // one frame with the twin in place before the class flips, so the fade runs even on the first press
        requestAnimationFrame(() => requestAnimationFrame(() => {
          if (btn.getAttribute('aria-pressed') !== String(on)) return;
          const showTwin = twin.dataset.light === (on ? 'on' : 'off');
          fig.classList.toggle('alt', showTwin);
          twin.setAttribute('aria-hidden', String(!showTwin));
          first.setAttribute('aria-hidden', String(showTwin));
        }));
      });
    });
    if (document.readyState === 'complete') idle(fetchTwin);
    else addEventListener('load', () => idle(fetchTwin), { once: true });
  });
})();

// (batch M2) The phone menu closes when a link in it is chosen, and on Escape, as live's does.
(() => {
  document.querySelectorAll('details.menu').forEach(d => d.addEventListener('click', e => { if (e.target.closest('a')) d.open = false; }));
  addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    document.querySelectorAll('details.menu[open]').forEach(d => { d.open = false; d.querySelector('summary').focus(); });
  });
})();

// (F1) the contact form: sent with fetch, so the visitor stays on the page. Without this script the form posts to
// Web3Forms and comes back to /sent. Success only when the answer is ok and says success: anything else (a 429, a
// network error, a timeout, success: false) keeps what was typed and says so. The provider's own text is never shown.
(() => {
  const SAY = { busy: 'Sending\u2026', sent: 'Sent. Thank you. We\u2019ll write back by email.',
    fail: 'That didn\u2019t go through. Your message is still here; please try again later.' };
  document.querySelectorAll('form[data-form]').forEach(f => {
    const st = f.querySelector('.f-status'), btn = f.querySelector('button[type="submit"]');
    let busy = false, edited = false;
    // someone still typing while it sends keeps their focus: the status line announces the result without taking it
    f.addEventListener('input', () => { if (busy) edited = true; });
    const say = (t, k) => { st.textContent = t; st.dataset.k = k; };
    // a field the browser refused is marked invalid until it is fixed (the browser itself says why)
    f.addEventListener('invalid', e => { const t = e.target; t.setAttribute('aria-invalid', 'true'); }, true);
    f.addEventListener('input', e => { const t = e.target; if (t.getAttribute('aria-invalid') && t.checkValidity()) {
      (t.type === 'radio' ? f.querySelectorAll(`input[name="${t.name}"]`) : [t]).forEach(x => x.removeAttribute('aria-invalid')); } });
    f.addEventListener('submit', async e => {
      e.preventDefault();
      if (busy) return;
      busy = true; edited = false; btn.setAttribute('aria-disabled', 'true'); say(SAY.busy, 'busy');
      const data = Object.fromEntries(new FormData(f));
      delete data.redirect;
      // what was sent, field by field: on success only a field that still holds it is cleared (typing during "Sending" stays)
      const typed = [...f.querySelectorAll('input[type="text"], input[type="email"], textarea')].map(x => [x, x.value]);
      const picked = [...f.querySelectorAll('input[type="radio"]')].map(x => [x, x.checked]);
      let ok = false, timer = 0;
      try {
        const opt = { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(data) };
        if (window.AbortSignal && AbortSignal.timeout) opt.signal = AbortSignal.timeout(15000);
        else if (window.AbortController) { const ac = new AbortController(); opt.signal = ac.signal; timer = setTimeout(() => ac.abort(), 15000); }   // iOS 15
        const r = await fetch(f.action, opt);
        const j = await r.json().catch(() => null);
        ok = r.ok && !!j && j.success === true;
      } catch (x) { ok = false; }
      clearTimeout(timer);
      busy = false; btn.removeAttribute('aria-disabled');
      if (ok) {
        typed.forEach(([x, v]) => { if (x.value === v) x.value = ''; });
        if (picked.every(([x, c]) => x.checked === c)) picked.forEach(([x]) => { x.checked = false; });
      }
      say(ok ? SAY.sent : SAY.fail, ok ? 'sent' : 'fail');
      if (!edited) st.focus();
    });
  });
})();
