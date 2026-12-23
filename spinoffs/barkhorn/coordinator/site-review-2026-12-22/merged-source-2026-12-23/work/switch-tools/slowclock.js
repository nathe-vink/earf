// Injected before the page's own scripts, for a recording only (never shipped): the page's time runs window.__SLOW
// times slower, all of it together: performance.now, requestAnimationFrame timestamps, setTimeout delays, and every Web
// Animation and CSS transition, those on pseudo-elements included (the switch's knob is a ::after). A transition is
// slowed the moment its cause appears (an attribute or class change), before a frame of it is drawn. A screencast
// then catches every drawn frame; frame times are mapped back to the page's clock.
(() => {
  if (window.top !== window) return;
  const K = window.__SLOW || 1; if (K === 1) return;
  const realNow = performance.now.bind(performance), t0 = realNow();
  window.__slowInfo = { t0, k: K, origin: performance.timeOrigin };
  const scaled = t => t0 + (t - t0) / K;
  performance.now = () => scaled(realNow());
  const raf = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = cb => raf(ts => cb(scaled(ts)));
  const st = window.setTimeout.bind(window);
  window.setTimeout = (fn, d, ...a) => st(fn, (d || 0) * K, ...a);
  const animate = Element.prototype.animate;
  Element.prototype.animate = function (...a) { const an = animate.apply(this, a); an.playbackRate = 1 / K; return an; };
  const slowAll = () => document.getAnimations().forEach(an => { if (an.playbackRate === 1) an.playbackRate = 1 / K; });
  document.addEventListener('transitionrun', slowAll, true);
  document.addEventListener('animationstart', slowAll, true);
  new MutationObserver(() => {
    void document.documentElement.offsetHeight;     // style and layout brought up to date: the new transitions exist now
    slowAll();
  }).observe(document, { attributes: true, subtree: true });
  window.__presses = [];
  for (const k of ['pointerdown', 'pointerup'])
    addEventListener(k, e => window.__presses.push({ type: k, page: performance.now(), x: e.clientX, y: e.clientY }), true);
})();
