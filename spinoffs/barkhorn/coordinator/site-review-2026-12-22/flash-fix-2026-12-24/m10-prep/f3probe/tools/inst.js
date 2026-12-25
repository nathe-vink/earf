// f3probe: init script for every context. Keeps the home intro off; logs into sessionStorage '__f3' (survives the
// same-tab navigation): pageswap, pagereveal (+ readyState), the first rAF after reveal (scroll, chips top, every picture
// in view with its loading/decoding/complete state), image load events, html class changes (vt-wait on/off), the view
// transition's ready (new-root animation playState/currentTime) / finished, rAF samples of the new layer's opacity until
// 300 ms after finished, pointer/click events at window capture, errors and rejections.
// Timing mode (sessionStorage '__f3dec' = '1'): at the first rAF after reveal, decode() every picture in view and log
// when each and all resolved (this calls decode() itself, so it is only used in separate timing runs).
module.exports = function init() {
  try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {}
  const now = () => Math.round((performance.timeOrigin + performance.now()) * 10) / 10;
  const L = o => { try { const a = JSON.parse(sessionStorage.getItem('__f3') || '[]'); a.push(Object.assign({ p: location.pathname, t: now() }, o)); sessionStorage.setItem('__f3', JSON.stringify(a)); } catch (x) {} };
  window.__f3L = L;
  const ct = () => { const q = document.querySelector('nav.chips'); return q ? Math.round(q.getBoundingClientRect().top * 100) / 100 : null; };
  const seen = () => [...document.images].map((i, k) => ({ i, k, b: i.getBoundingClientRect() })).filter(o => o.b.width > 0 && o.b.height > 0 && o.b.bottom > 0 && o.b.top < innerHeight && o.b.right > 0 && o.b.left < innerWidth);
  const desc = o => ({ k: o.k, src: (o.i.currentSrc || o.i.src || '').split('/').pop(), lz: o.i.getAttribute('loading'), dec: o.i.getAttribute('decoding'), c: o.i.complete, nw: o.i.naturalWidth, r: [Math.round(o.b.left), Math.round(o.b.top), Math.round(o.b.right), Math.round(o.b.bottom)] });
  const isNew = a => a.effect && a.effect.pseudoElement === '::view-transition-new(root)';
  addEventListener('pageswap', e => L({ ev: 'pageswap', vt: !!e.viewTransition, sy: scrollY, ct: ct() }), true);
  addEventListener('pagereveal', e => {
    const t = e.viewTransition; const t0 = now();
    L({ ev: 'pagereveal', vt: !!t, sy0: scrollY, rs: document.readyState, nimg: document.images.length });
    let dec = false; try { dec = sessionStorage.getItem('__f3dec') === '1'; } catch (x) {}
    requestAnimationFrame(() => {
      const S = seen();
      L({ ev: 'raf1', sy: scrollY, ct: ct(), rs: document.readyState, imgs: S.map(desc), cls: document.documentElement.className });
      if (dec) {
        const td = now(); const per = [];
        Promise.all(S.map(o => o.i.decode().then(() => per.push([o.k, Math.round((now() - t0) * 10) / 10, 'ok']), err => per.push([o.k, Math.round((now() - t0) * 10) / 10, 'err:' + (err && err.name)]))))
          .then(() => L({ ev: 'decAll', fromReveal: Math.round((now() - t0) * 10) / 10, called: Math.round((td - t0) * 10) / 10, per, imgs: S.map(desc) }));
      }
    });
    const smp = []; let done = 0;
    const tick = ts => {
      let op = null, ps = null, cur = null;
      if (t) { try { op = +getComputedStyle(document.documentElement, '::view-transition-new(root)').opacity; } catch (x) {}
        const a = document.getAnimations().find(isNew); if (a) { ps = a.playState; cur = a.currentTime == null ? null : Math.round(a.currentTime * 10) / 10; } }
      const S = seen();
      smp.push([Math.round((performance.timeOrigin + ts) * 10) / 10, op, ps, cur, document.documentElement.classList.contains('vt-wait') ? 1 : 0, Math.round(scrollY * 100) / 100, ct(), S.filter(o => o.i.complete && o.i.naturalWidth > 0).length + '/' + S.length]);
      if ((done && now() > done + 300) || now() - t0 > 3000 || smp.length > 300) { L({ ev: 'samples', S: smp }); return; }
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
    if (!t) { setTimeout(() => { done = now(); }, 500); return; }
    t.ready.then(() => { const a = document.getAnimations().find(isNew);
      L({ ev: 'ready', anim: a ? { ps: a.playState, cur: a.currentTime, n: a.animationName } : null, cls: document.documentElement.className }); }, err => L({ ev: 'readyRej', n: err && err.name }));
    t.finished.then(() => { done = now(); L({ ev: 'finished', sy: scrollY, ct: ct() }); }, err => { done = now(); L({ ev: 'finishedRej', n: err && err.name }); });
  }, true);
  try { const sk = ViewTransition.prototype.skipTransition; ViewTransition.prototype.skipTransition = function () { L({ ev: 'SKIP' }); return sk.apply(this, arguments); }; } catch (e) {}
  try { new MutationObserver(m => { for (const r of m) { if (r.target !== document.documentElement) continue; const on = document.documentElement.classList.contains('vt-wait'); const was = /(^|\s)vt-wait(\s|$)/.test(r.oldValue || ''); if (on !== was) L({ ev: on ? 'holdOn' : 'holdOff' }); } })
    .observe(document, { attributes: true, attributeFilter: ['class'], attributeOldValue: true, subtree: true }); } catch (e) {}
  document.addEventListener('load', e => { const i = e.target; if (i && i.tagName === 'IMG') L({ ev: 'imgload', src: (i.currentSrc || i.src || '').split('/').pop(), lz: i.getAttribute('loading'), dec: i.getAttribute('decoding') }); }, true);
  for (const ty of ['pointerdown', 'click', 'pointerup', 'pointercancel', 'mousedown', 'mouseup']) addEventListener(ty, e => L({ ev: ty, tg: e.target && e.target.tagName, trusted: e.isTrusted, dp: e.defaultPrevented, hold: document.documentElement.classList.contains('vt-wait') ? 1 : 0, avt: document.documentElement.matches(':active-view-transition') ? 1 : 0 }), true);
  addEventListener('unhandledrejection', e => setTimeout(() => L({ ev: 'rej', r: String(e.reason && (e.reason.name + ': ' + e.reason.message)).slice(0, 140), prevented: e.defaultPrevented }), 0));
  addEventListener('error', e => L({ ev: 'error', m: String(e.message).slice(0, 140) }));
};
