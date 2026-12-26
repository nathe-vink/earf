// K1h a): the API gate's parts in this Chromium, with the real.js flags, headless and headed
const { chromium } = require('playwright'); const { launchOpts } = require('./real.js');
(async () => { for (const headed of [false, true]) { const b = await chromium.launch(launchOpts({ headed, display: process.env.DISPLAY })); const p = await b.newPage();
  await p.goto(`http://127.0.0.1:${process.env.PORT || 8892}/core/ice`, { waitUntil: 'load' });
  const r = await p.evaluate(() => { const L = document.createElement('link'); let hold = false; try { hold = 'blocking' in HTMLLinkElement.prototype && document.createElement('link').blocking.supports('render') === true; } catch (x) { hold = false; }
    return { ua: navigator.userAgent.match(/Chrome\/[\d.]+/)[0], blockingInProto: 'blocking' in HTMLLinkElement.prototype, supportsRender: L.blocking.supports('render'), hold, relListSupportsExpect: L.relList.supports('expect') }; });
  console.log(headed ? 'headed  ' : 'headless', JSON.stringify(r)); await b.close(); } })();
