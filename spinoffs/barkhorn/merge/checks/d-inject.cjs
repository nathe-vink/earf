// route product pages through a replacement head script (file d-head.js, variant via VARIANT env), and optional extra css
const fs = require('fs');
module.exports = async function (ctx, opts = {}) {
  const variant = opts.variant || process.env.VARIANT || '';
  if (!opts.script && !process.env.HEAD) return;
  let js = fs.readFileSync(opts.script || process.env.HEAD, 'utf8').replace(/\n/g, '');
  if (variant.includes('pagehide')) js = js.replace('/*PAGEHIDE*/', 'addEventListener("pagehide",function(e){if(e.persisted)back()});');
  js = js.replace('/*PAGEHIDE*/', '');
  const css = opts.css || process.env.HEADCSS || '';
  await ctx.route(/^http:\/\/127\.0\.0\.1:\d+\/(tropos|mantle|hemisphere|core)\/[a-z]+$/, async r => {
    const res = await r.fetch(); let body = await res.text();
    const n0 = body.length; body = body.replace(/<script>\(function\(\)\{var c=null[\s\S]*?\}\)\(\)<\/script>/, () => '<script>' + js + '</script>');
    if (res.status() === 200 && body.length === n0 && !body.includes(js)) throw new Error('head script not found');
    if (css) body = body.replace('</head>', () => '<style>' + css + '</style></head>');
    await r.fulfill({ response: res, body, headers: { ...res.headers(), 'content-length': String(Buffer.byteLength(body)) } });
  });
};
