// Live smoke test: cold color switches on www.earf.world at 10 Mbps; flag any frame whose first-picture box is a flat color.
const { chromium } = require('playwright');
const B = 'https://www.earf.world';
const cases = [['tropos','ember','fog'],['hemisphere','ember','ice'],['core','ember','smoke'],['mantle','ember','haze'],
               ['tropos','fog','acid'],['hemisphere','ice','dust'],['core','smoke','poison'],['mantle','haze','ice']];
(async () => {
  const browser = await chromium.launch();
  const out = [];
  for (const [p, a, b] of cases) {
    for (const vp of [{width:1440,height:900}, {width:390,height:844,mobile:true}]) {
      const ctx = await browser.newContext({ viewport:{width:vp.width,height:vp.height}, isMobile:!!vp.mobile, hasTouch:!!vp.mobile, deviceScaleFactor:1 });
      await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened','1'); } catch(e){} });
      const page = await ctx.newPage();
      const errs = []; page.on('pageerror', e => errs.push(String(e))); page.on('console', m => { if (m.type()==='error') errs.push(m.text()); });
      const cdp = await ctx.newCDPSession(page);
      await cdp.send('Network.enable');
      await cdp.send('Network.emulateNetworkConditions', { offline:false, latency:40, downloadThroughput:10e6/8, uploadThroughput:5e6/8 });
      await page.goto(`${B}/${p}/${a}`, { waitUntil:'load' });
      await page.waitForTimeout(600);
      const frames = [];
      cdp.on('Page.screencastFrame', async f => { frames.push({ t: f.metadata.timestamp, data: f.data }); try { await cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }); } catch(e){} });
      await cdp.send('Page.startScreencast', { format:'png', everyNthFrame:1 });
      await page.waitForTimeout(300);
      const link = page.locator(`a[href$="/${p}/${b}"]`).first();
      const t0 = Date.now() / 1000;
      await link.click();
      await page.waitForURL(`**/${p}/${b}`); await page.waitForLoadState('load'); await page.waitForTimeout(800);
      await cdp.send('Page.stopScreencast');
      const info = await page.evaluate(() => {
        const img = document.querySelector('.op-fig img'); const r = img.getBoundingClientRect();
        return { box:[r.x, r.y, r.width, r.height], loaded: img.complete && img.naturalWidth > 0,
                 htmlBg: getComputedStyle(document.documentElement).backgroundColor + ' ' + getComputedStyle(document.documentElement).backgroundImage,
                 wash: getComputedStyle(document.querySelector('.opener')).backgroundColor, aboutH: document.querySelectorAll('#about-h').length };
      });
      const dir = `${process.argv[2]}/${p}-${a}-${b}-${vp.width}`; require('fs').mkdirSync(dir, { recursive:true });
      frames.filter(f => f.t >= t0 - 0.05).forEach((f, i) => require('fs').writeFileSync(`${dir}/f${String(i).padStart(3,'0')}-${f.t.toFixed(3)}.png`, Buffer.from(f.data, 'base64')));
      out.push({ p, a, b, w: vp.width, frames: frames.length, ...info, errs });
      await ctx.close();
    }
  }
  require('fs').writeFileSync(`${process.argv[2]}/smoke.json`, JSON.stringify(out, null, 1));
  await browser.close();
})();
