// M9 item 1, the other ways in: back/forward, reload, a chip on a page restored from the cache, a switch stopped after
// pageswap then a plain link to the same colour, and Enter. Cache on. Logs scroll and chips' top at each step, and errors.
const { chromium } = require('playwright'); const inject = require('./d-inject.cjs');
const port = process.env.PORT || 8821, PH = !!process.env.PHONE, U = `http://127.0.0.1:${port}`;
(async () => {
  const b = await chromium.launch({ channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'], args: PH ? ['--force-device-scale-factor=2'] : [] });
  const ctx = await b.newContext({ viewport: PH ? { width: 390, height: 664 } : { width: 1280, height: 720 }, hasTouch: PH });
  await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} addEventListener('pageshow', e => { window.__ps = e.persisted; }); });
  await inject(ctx); const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  const st = async () => p.evaluate(() => ({ path: location.pathname, sy: scrollY, top: +document.querySelector('nav.chips').getBoundingClientRect().top.toFixed(2), persisted: !!window.__ps, rec: sessionStorage.getItem('earf-keep'), oa: document.documentElement.style.overflowAnchor || '-' }));
  const put = async fr => { await p.evaluate(fr => { const n = document.querySelector('nav.chips'); scrollTo({ top: Math.max(0, n.getBoundingClientRect().top + scrollY - fr * innerHeight), behavior: 'instant' }); }, fr); await p.waitForTimeout(200); };
  const press = async (to, how) => { if (how === 'enter') { await p.focus(`nav.chips a[href="${to}"]`); await p.keyboard.press('Enter'); return; }
    const r = await p.evaluate(to => { const a = document.querySelector(`nav.chips a[href="${to}"]`).getBoundingClientRect(); return { x: a.left + a.width / 2, y: a.top + a.height / 2 }; }, to);
    if (PH) await p.touchscreen.tap(r.x, r.y); else await p.mouse.click(r.x, r.y); };
  const log = []; const L = async (what, chk) => { const s = await st(); log.push([what, JSON.stringify(s), chk ? (chk(s) ? 'ok' : 'FAIL') : ''].join('  ')); return s; };
  await p.goto(U + '/hemisphere/ember', { waitUntil: 'load' }); await p.waitForTimeout(300); await put(0.3);
  const a0 = await L('ember, chips at 0.3');
  await press('/hemisphere/dust'); await p.waitForURL('**/hemisphere/dust'); await p.waitForTimeout(700);
  const b0 = await L('chip > dust', s => Math.abs(s.top - a0.top) < 0.01 && !s.rec);
  await p.evaluate(() => scrollBy({ top: 200, behavior: 'instant' })); await p.waitForTimeout(200); const b1 = await L('dust scrolled +200');
  await p.goBack({ waitUntil: 'commit' }); await p.waitForTimeout(800);
  await L('back > ember', s => s.path === '/hemisphere/ember' && s.sy === a0.sy && s.persisted);
  await p.goForward({ waitUntil: 'commit' }); await p.waitForTimeout(800);
  await L('forward > dust', s => s.path === '/hemisphere/dust' && s.sy === b1.sy);
  await p.reload({ waitUntil: 'load' }); await p.waitForTimeout(800);
  await L('reload dust (browser keeps its scroll; no keep)', s => s.path === '/hemisphere/dust' && s.sy === b1.sy && !s.rec);
  await p.goBack({ waitUntil: 'commit' }); await p.waitForLoadState('load', { timeout: 4000 }).catch(() => {}); await p.waitForTimeout(800);
  const a2 = await L('back > ember');
  await put(0.6); const a3 = await L('ember (restored), chips at 0.6');
  await press('/hemisphere/acid'); await p.waitForURL('**/hemisphere/acid'); await p.waitForTimeout(700);
  await L('chip on the restored page > acid', s => Math.abs(s.top - a3.top) < 0.01);
  await put(0.15); const c0 = await L('acid, chips at 0.15');
  await press('/hemisphere/smoke', 'enter'); await p.waitForURL('**/hemisphere/smoke'); await p.waitForTimeout(700);
  await L('Enter on a chip > smoke', s => Math.abs(s.top - c0.top) < 0.01);
  for (const mode of ['sync', 't0', 't8']) {
    await put(0.4); const d0 = await L('smoke, chips at 0.4, stop at pageswap (' + mode + ')');
    await p.evaluate(mode => { const f = () => { removeEventListener('pageswap', f); if (mode === 'sync') window.stop(); else setTimeout(() => window.stop(), +mode.slice(1)); }; addEventListener('pageswap', f); }, mode);
    await press('/hemisphere/fog'); await p.waitForTimeout(900);
    const d1 = await L('after stop', s => s.path === '/hemisphere/smoke' || s.path === '/hemisphere/fog');
    if (d1.path === '/hemisphere/smoke') {
      await p.evaluate(() => { const a = [...document.querySelectorAll('a[href="/hemisphere/fog"]')].find(a => !a.closest('nav.chips')); a.click(); });
      await p.waitForURL('**/hemisphere/fog'); await p.waitForTimeout(700);
      await L('then a plain link to fog: opens at the top', s => s.sy === 0 && !s.rec);
    } else log.push('  (the stop came too late: fog opened)');
    await p.goto(U + '/hemisphere/smoke', { waitUntil: 'load' }); await p.waitForTimeout(300);
  }
  console.log(log.join('\n')); console.log('errors', errs.length, errs.slice(0, 3).join(' | ')); console.log('FAIL', log.filter(l => l.endsWith('FAIL')).length);
  await b.close();
})();
