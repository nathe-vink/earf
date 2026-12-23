// Full-page screenshots at rest, for a pixel compare (pixdiff2.py). The merge stage's work/tools/pixshot.js, plus the
// light switch's button box (.fig.sw .light, where there is one), recorded to be masked as the header globe is.
// node pixshot2.js <jobs.json> <outdir> [concurrency]
// jobs.json: [{ id, url, w, h }]. Each page: a fresh context at that viewport (1x), sessionStorage saying the opening was
// seen (so it never plays, as at rest), fonts ready, the page scrolled through so every lazy picture is asked for, every
// <img> loaded and decoded (counted, and any that failed listed), back to the top, a short settle, then the whole page.
// Also records the header globe's box (body > header.top .brand .mark: 36 px, 30 px on phones), to be masked.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const [jobsFile, out, conc0] = process.argv.slice(2);
const jobs = JSON.parse(fs.readFileSync(jobsFile, 'utf8'));
const CONC = +(conc0 || 4);
fs.mkdirSync(out, { recursive: true });
(async () => {
  const browser = await chromium.launch();
  let next = 0;
  const worker = async () => {
    while (next < jobs.length) {
      const j = jobs[next++];
      const ctx = await browser.newContext({ viewport: { width: j.w, height: j.h }, deviceScaleFactor: 1 });
      await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
      const p = await ctx.newPage();
      const errs = [];
      p.on('pageerror', e => errs.push(e.message));
      p.on('requestfailed', r => errs.push('failed ' + r.url().replace(/^.*\//, '')));
      await p.goto(j.url, { waitUntil: 'load' });
      const info = await p.evaluate(async () => {
        await document.fonts.ready;
        const H = () => document.documentElement.scrollHeight;
        for (let y = 0; y < H(); y += Math.round(innerHeight * 0.6)) { scrollTo(0, y); await new Promise(r => setTimeout(r, 40)); }
        scrollTo(0, H()); await new Promise(r => setTimeout(r, 80));
        // the pictures the page shows: an <img> with a box (one under display: none, such as the lamp row's phone
        // halves on a wide screen, is never asked for and paints nothing)
        const all = [...document.images], imgs = all.filter(i => i.getClientRects().length > 0);
        const wait = ms => new Promise(r => setTimeout(r, ms));
        await Promise.all(imgs.map(i => i.complete ? 0 : Promise.race([new Promise(r => { i.addEventListener('load', r, { once: true }); i.addEventListener('error', r, { once: true }); }), wait(10000)])));
        await Promise.all(imgs.map(i => (i.decode ? Promise.race([i.decode().catch(() => {}), wait(3000)]) : 0)));
        scrollTo(0, 0);
        await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
        await new Promise(r => setTimeout(r, 300));
        const m = document.querySelector('body > header.top .brand .mark');
        const b = m && m.getBoundingClientRect();
        const L = document.querySelector('.fig.sw .light'), lb = L && !L.hidden && L.getBoundingClientRect();
        return { light: lb && lb.width ? [lb.left + scrollX, lb.top + scrollY, lb.width, lb.height] : null, n: imgs.length, hidden: all.length - imgs.length, notLoaded: imgs.filter(i => !(i.complete && i.naturalWidth > 0)).map(i => i.currentSrc || i.src).map(s => s.replace(/^.*\//, '')),
                 mask: b ? [b.left + scrollX, b.top + scrollY, b.width, b.height] : null, height: H(), cls: document.documentElement.className };
      });
      await p.screenshot({ path: path.join(out, j.id + '.png'), fullPage: true, animations: 'disabled' });
      fs.writeFileSync(path.join(out, j.id + '.json'), JSON.stringify({ ...j, ...info, errs }));
      await ctx.close();
      process.stdout.write('.');
    }
  };
  await Promise.all([...Array(CONC)].map(worker));
  await browser.close();
  console.log('\nshot', jobs.length);
})().catch(e => { console.error(e); process.exit(1); });
