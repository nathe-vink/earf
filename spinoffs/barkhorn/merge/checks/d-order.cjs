// settle order on the old page for a chip switch, with the back/forward cache on
const { chromium } = require(process.env.PW || 'playwright');
const port = process.env.PORT || 8821;
(async () => { const b = await chromium.launch({ ignoreDefaultArgs: ['--disable-back-forward-cache'], channel: process.env.CH || undefined });
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {}
    const T = () => (performance.timeOrigin + performance.now()).toFixed(1), L = (m) => console.log('EV ' + T() + ' ' + location.pathname + ' ' + m);
    addEventListener('pageswap', e => { const t = e.viewTransition; L('pageswap vt=' + !!t + ' bodyT=' + (document.body && document.body.style.transform));
      if (t) { t.ready.then(() => L('ready ok'), x => L('ready rej ' + x.name)); t.finished.then(() => L('finished ok bodyT=' + document.body.style.transform), x => L('finished rej')); t.updateCallbackDone.then(() => L('ucd ok'), x => L('ucd rej ' + x.name));
        requestAnimationFrame(() => { L('raf1'); requestAnimationFrame(() => L('raf2')); }); setTimeout(() => L('timeout0'), 0); }
    });
    addEventListener('pagehide', e => L('pagehide persisted=' + e.persisted + ' bodyT=' + document.body.style.transform));
    addEventListener('pageshow', e => L('pageshow persisted=' + e.persisted + ' bodyT=' + document.body.style.transform));
    document.addEventListener('freeze', () => L('freeze')); document.addEventListener('resume', () => L('resume'));
    document.addEventListener('visibilitychange', () => L('vis ' + document.visibilityState));
    addEventListener('pagereveal', e => { L('pagereveal vt=' + !!e.viewTransition); });
    addEventListener('unhandledrejection', e => L('UNHANDLED ' + (e.reason && e.reason.name) + ' ' + (e.reason && e.reason.message)));
  });
  const p = await ctx.newPage(); p.on('console', m => { const t = m.text(); if (t.startsWith('EV ') || m.type() === 'error') console.log(m.type() === 'error' ? 'CONSOLE-ERR ' + t : t); });
  p.on('pageerror', e => console.log('PAGEERR ' + e.message));
  await p.goto(`http://127.0.0.1:${port}/tropos/ember`, { waitUntil: 'load' }); await p.waitForTimeout(300);
  await p.evaluate(() => scrollTo(0, 600)); await p.waitForTimeout(300);
  console.log('--- chip click');
  await p.evaluate(() => { const a = [...document.querySelectorAll('nav.chips a[href]')].find(a => a.pathname === '/tropos/dust'); a.click(); });
  await p.waitForTimeout(1200);
  console.log('--- back'); await p.goBack(); await p.waitForTimeout(1000);
  console.log('scroll after back', await p.evaluate(() => scrollY));
  console.log('--- forward'); await p.goForward(); await p.waitForTimeout(1000);
  await b.close(); })();
