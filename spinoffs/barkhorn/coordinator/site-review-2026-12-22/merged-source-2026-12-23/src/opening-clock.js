(function (w, d) {   // the globe's one clock (live's): it starts as the first frames are drawn and holds while a due frame is missing
  const L = 4000, G = w.__globe = { f: 0, t: null, have: () => false,
    start(now) { if (G.t === null) { G.t = now; G.f = 0; } },
    at(now) { if (G.t === null) return 0;
      if (now > G.t) { let nx = G.f + (now - G.t) * 120 / L;
        for (let j = Math.floor(G.f) + 1; j <= Math.floor(nx); j++) if (!G.have(j % 120)) { nx = j - 1e-6; break; }
        G.f = nx; G.t = now; }
      return Math.floor(G.f) % 120; } };
  const fl = d.querySelector('.flyer');
  if (!d.documentElement.classList.contains('intro') || !fl || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const t = fl.querySelector('.turn'), N = 4, C = 6, R = 5, PER = C * R, got = [], lay = [];
  const urls = [...Array(N).keys()].map(i => `{{I}}globe-frames-${i}.webp`);
  const tile = k => `${(k % PER % C) * 100 / (C - 1)}% ${Math.floor(k % PER / C) * 100 / (R - 1)}%`;
  // a frame is there once its sheet is; after the landing the header draws the one-colour spin, whose 40 poses are all there
  G.v = 0; G.have = k => !!got[Math.floor(k / PER)] || (!!G.mono && !fl.isConnected);
  G.pos = k => lay.map(i => i === Math.floor(k / PER) ? tile(k) : '-9999px -9999px').join(', ');
  const relayer = () => { G.layers = lay.map(i => `url(${urls[i]})`).join(', '); G.size = lay.map(() => `${C * 100}% ${R * 100}%`).join(', '); G.v++;
    if (fl.isConnected) { t.style.backgroundImage = G.layers; t.style.backgroundSize = G.size; t.style.backgroundPosition = G.pos(G.at(performance.now())); } };
  let k0 = -1, v0 = 0;
  const draw = now => { if (!fl.isConnected) return; const k = G.at(now);
    if (k !== k0 || G.v !== v0) { k0 = k; v0 = G.v; t._k = k; t.style.backgroundPosition = G.pos(k); } requestAnimationFrame(draw); };
  // the header's frames for after the landing: the brand's one-colour spin in the header's ink, the same pose as frame
  // k of the colour turn at its frame k mod 40 (1.5 degrees a frame in both); asked for right after the first colour
  // sheet, so it is in before the landing even on a slow line, and holds back neither the first picture nor the first frames
  const mono = next => { const im = new Image(); im.src = '{{MONO}}';
    (im.decode ? im.decode() : new Promise((r, j) => { im.onload = r; im.onerror = j; })).then(() => {
      G.mono = im.src; (G.monoWait || []).splice(0).forEach(f => f()); next(); }, next); };
  let drawn; G.first = new Promise(r => { drawn = r; });    // the first frame on screen (the flight waits for it, within its 4.5 s)
  const load = i => { if (i >= N) return; const im = new Image(); im.src = urls[i];       // in order, each after the last
    const then = () => i === 0 ? mono(() => load(i + 1)) : load(i + 1);
    (im.decode ? im.decode() : new Promise((r, j) => { im.onload = r; im.onerror = j; })).then(() => {
      got[i] = true; lay.push(i); relayer();
      if (i === 0) requestAnimationFrame(now => { G.start(now); draw(now); drawn(); });
      then(); }, () => { if (i === 0) drawn(); then(); }); };
  load(0);
})(window, document)