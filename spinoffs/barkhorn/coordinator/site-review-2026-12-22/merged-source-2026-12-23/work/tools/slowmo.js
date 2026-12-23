// Injected before the sampler: runs the page's time slower by window.__SLOW, all of it together: performance.now,
// requestAnimationFrame timestamps, setTimeout delays, and every Web Animation and CSS transition (playbackRate 1/K,
// set as each is created). A screencast then catches every drawn frame. Only for close looks; never shipped.
(() => {
  if (window.top !== window) return;
  const K = window.__SLOW || 1; if (K === 1) return;
  const realNow = performance.now.bind(performance), t0 = realNow();
  const scaled = t => t0 + (t - t0) / K;
  window.__slowInfo = { t0, k: K };
  performance.now = () => scaled(realNow());
  const raf = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = cb => raf(ts => cb(scaled(ts)));
  const st = window.setTimeout.bind(window);
  window.setTimeout = (fn, d, ...a) => st(fn, (d || 0) * K, ...a);
  const animate = Element.prototype.animate;
  Element.prototype.animate = function (...a) { const an = animate.apply(this, a); an.playbackRate = 1 / K; return an; };
  const slowAll = e => { const el = e.target; if (el && el.getAnimations) el.getAnimations().forEach(an => { if (an.playbackRate === 1) an.playbackRate = 1 / K; }); };
  document.addEventListener('transitionrun', slowAll, true);
  document.addEventListener('animationstart', slowAll, true);
})();
