// back/forward after a chip switch: every reveal logged (had a transition? did it run, or was it skipped?)
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch({ channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'] }); const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
  await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} addEventListener('pagereveal', e => { const t = e.viewTransition, k = Date.now() % 100000 + ' ' + location.pathname + (t ? ' vt' : ' -'); const W = x => { const a = JSON.parse(sessionStorage.getItem('__rv') || '[]'); a.push(x); sessionStorage.setItem('__rv', JSON.stringify(a)); };
    if (!t) return W(k); t.ready.then(() => W(k + ' ran'), () => W(k + ' skipped')); }); });
  const p = await ctx.newPage(); const L = []; p.on('console', m => { if (m.text().startsWith('REV')) L.push(m.text().slice(4)); });
  const U = 'http://127.0.0.1:8821'; await p.goto(U + '/tropos/ember', { waitUntil: 'load' }); await p.evaluate(() => scrollTo(0, 300)); await p.waitForTimeout(200);
  await p.click('nav.chips a[href="/tropos/dust"]'); await p.waitForTimeout(800); L.push('-- back');
  await p.goBack({ waitUntil: 'commit' }); await p.waitForTimeout(800); L.push('-- forward'); await p.goForward({ waitUntil: 'commit' }); await p.waitForTimeout(800);
  L.push('-- history.go(-1) after a reload'); await p.reload(); await p.waitForTimeout(600); await p.goBack({ waitUntil: 'commit' }); await p.waitForTimeout(800);
  console.log(L.join('\n')); console.log((await p.evaluate(() => sessionStorage.getItem('__rv'))).split('","').join('\n')); await b.close(); })();
