// Injected before any page script (addInitScript). Records, once per drawn frame and after every requestAnimationFrame
// callback of that frame has run (so it sees exactly what that frame paints), the opening's state: the flyer's tile,
// box and opacity, the splash's circle, the header globe's tile and visibility, the clock, the classes on <html>.
(() => {
  if (window.top !== window) return;
  const rec = window.__rec = { s: [], err: [], origin: performance.timeOrigin };
  addEventListener('error', e => rec.err.push(String(e.message)));
  const raf = window.requestAnimationFrame.bind(window), caf = window.cancelAnimationFrame.bind(window);
  let pending = new Map(), frame = null, frameT = -1, nextId = 1;
  const box = el => { if (!el || !el.isConnected) return null; const b = el.getBoundingClientRect(); return [b.left, b.top, b.width, b.height]; };
  const sample = ts => {
    const d = document, de = d.documentElement; if (!de) return;
    const fl = d.querySelector('.flyer'), turn = fl && fl.querySelector('.turn'), sp = d.querySelector('.splash');
    const tgt = d.querySelector('header.top .brand .globe') || d.querySelector('header.top .brand .mark');
    const spin = d.querySelector('header.top .brand .spin'), brand = d.querySelector('header.top .brand');
    const pic = d.querySelector('header.top .brand .mark picture');
    const G = window.__globe;
    const cs = el => el && el.isConnected ? getComputedStyle(el) : null;
    const fcs = cs(fl), tcs = cs(tgt), scs = cs(spin), pcs = cs(pic), spcs = cs(sp);
    rec.s.push({
      ts, now: performance.now(), cls: de.className,
      fl: fl && fl.isConnected && fcs.display !== 'none' ? { bp: turn.style.backgroundPosition, nl: (turn.style.backgroundImage.match(/url\(/g) || []).length,
        k: turn._k, box: box(fl), op: fcs.opacity } : null,
      sp: sp && sp.isConnected && spcs.display !== 'none' ? { clip: spcs.clipPath, bg: spcs.backgroundColor } : null,
      tg: tgt ? { bp: tgt.style.backgroundPosition, nl: (tgt.style.backgroundImage.match(/url\(/g) || []).length, vis: tcs.visibility, box: box(tgt) } : null,
      spin: spin ? { bp: spin.style.backgroundPosition, vis: scs.visibility, bi: scs.backgroundImage.slice(0, 120) } : null,
      pic: pic ? { vis: pcs.visibility } : null,
      brand: brand ? brand.className : null,
      G: G ? { f: G.f, t: G.t, v: G.v } : null,
      sy: scrollY,
    });
  };
  const run = (id, cb) => ts => {
    if (ts !== frameT) { frameT = ts; frame = new Set(pending.keys()); }
    pending.delete(id);
    try { cb(ts); } finally {
      frame.delete(id);
      if (frame.size === 0) { try { sample(ts); } catch (e) { rec.err.push('sampler: ' + e.message); } }
    }
  };
  window.requestAnimationFrame = cb => { const id = nextId++; const real = raf(run(id, cb)); pending.set(id, real); return id; };
  window.cancelAnimationFrame = id => { const real = pending.get(id); if (real !== undefined) { caf(real); pending.delete(id); if (frame) { frame.delete(id); } } };
  const tick = () => { if (rec.s.length < 40000) window.requestAnimationFrame(tick); };
  window.requestAnimationFrame(tick);
})();
