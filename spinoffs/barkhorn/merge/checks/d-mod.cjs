// item 2b: a modified or middle chip click must not leave a chip record (a following address-bar visit to that colour stays plain)
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch({ channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'] });
  for (const port of [8823, 8821]) for (const how of ['ctrl', 'shift', 'middle', 'plain-ref']) {
    const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} window.__vt = 'none'; addEventListener('pagereveal', e => { if (e.viewTransition) e.viewTransition.ready.then(() => window.__vt = 'ran', () => window.__vt = 'skipped'); }); });
    const p = await ctx.newPage(); await p.goto(`http://127.0.0.1:${port}/tropos/ember`, { waitUntil: 'load' }); await p.waitForTimeout(300);
    const sel = 'nav.chips a[href="/tropos/dust"]';
    if (how === 'ctrl') await p.click(sel, { modifiers: ['Control'] }); else if (how === 'shift') await p.click(sel, { modifiers: ['Shift'] }); else if (how === 'middle') await p.click(sel, { button: 'middle' });
    await p.waitForTimeout(300); await p.evaluate(() => location.assign('/tropos/dust')); // a scripted visit to that colour, no click
    await p.waitForTimeout(900); console.log(port === 8823 ? 'M8c' : 'M8d', how.padEnd(10), new URL(p.url()).pathname, 'transition:', await p.evaluate(() => window.__vt)); await ctx.close(); }
  await b.close(); })();
