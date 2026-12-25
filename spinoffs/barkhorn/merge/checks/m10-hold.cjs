// M10 F3c: the fade's hold on a chip arrival. Per frame after reveal: vt-wait on <html>, the new layer's animation time and
// play state, and the in-view pictures' state (complete / decoded size). WARM=1 visits the target first (cached pictures).
const { chromium } = require('playwright');
const [vp, from, to, frac] = process.argv.slice(2); const [w, h] = vp.split('x').map(Number);
(async () => { const b = await chromium.launch({ channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'] }); const c = await b.newContext({ viewport: { width: w, height: h } });
  await c.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} window.__f = [];
    addEventListener('pagereveal', e => { if (!e.viewTransition) return; const t0 = performance.now(); const tick = () => { const a = document.getAnimations().find(x => x.effect && x.effect.pseudoElement === '::view-transition-new(root)');
      const imgs = [...document.querySelectorAll('img[data-near]')].filter(i => { const r = i.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight; });
      window.__f.push([Math.round(performance.now() - t0), document.documentElement.classList.contains('vt-wait') ? 'WAIT' : '-', a ? Math.round(a.currentTime) + '/' + a.playState : 'noanim', imgs.map(i => (i.loading[0]) + (i.complete ? 'C' : 'c') + i.naturalWidth).join(' ')]);
      if (performance.now() - t0 < 600) requestAnimationFrame(tick); }; requestAnimationFrame(tick); }); });
  const p = await c.newPage();
  if (process.env.WARM) { await p.goto(`http://127.0.0.1:${process.env.PORT || 8821}/${to}`, { waitUntil: 'load' }); await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 300) { scrollTo(0, y); await new Promise(r => setTimeout(r, 40)); } }); await p.waitForTimeout(500); }
  await p.goto(`http://127.0.0.1:${process.env.PORT || 8821}/${from}`, { waitUntil: 'load' }); await p.waitForTimeout(300);
  await p.evaluate(fr => { const n = document.querySelector('nav.chips'); scrollTo({ top: Math.max(0, n.getBoundingClientRect().top + scrollY - fr * innerHeight), behavior: 'instant' }); }, +frac); await p.waitForTimeout(300);
  await p.click(`nav.chips a[href="/${to}"]`); await p.waitForURL('**/' + to); await p.waitForTimeout(900);
  console.log((await p.evaluate(() => window.__f)).map(r => r.join('  ')).join('\n')); console.log('html class/style at rest:', JSON.stringify(await p.evaluate(() => [document.documentElement.getAttribute('class'), document.documentElement.getAttribute('style')])));
  await b.close(); })();
