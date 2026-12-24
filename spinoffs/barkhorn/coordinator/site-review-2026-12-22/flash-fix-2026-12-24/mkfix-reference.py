#!/usr/bin/python3
# Builds a scratch copy of the site with some of the flash fixes, from the gate tree (read only).
# usage: mkfix.py <out-dir> [--canvas] [--ground flat|lqip] [--preload] [--brandcache] [--expect]
#                 [--spec prerender:moderate|prefetch:eager|...] [--vt fade|hold] [--vtms 200]
import sys, os, re, json, shutil, base64, io, hashlib, argparse
import numpy as np
from PIL import Image

GATE = '/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/gate/tree13/spinoffs/barkhorn/site'
PRODUCTS = ['tropos', 'mantle', 'hemisphere', 'core']
COLORS = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke']
WASH = {'ember': '#B30F0C', 'dust': '#DF6C1F', 'acid': '#D3C720', 'poison': '#08702A', 'ice': '#1464B8', 'haze': '#5520B8', 'fog': '#BFCDD6', 'smoke': '#2D2A2B'}

ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('--canvas', action='store_true')
ap.add_argument('--ground', choices=['flat', 'lqip'])
ap.add_argument('--preload', action='store_true')
ap.add_argument('--brandcache', action='store_true')
ap.add_argument('--expect', action='store_true')
ap.add_argument('--spec')
ap.add_argument('--vt', choices=['fade', 'fade2', 'hold'])
ap.add_argument('--vtms', type=int, default=200)
a = ap.parse_args()

if os.path.exists(a.out): shutil.rmtree(a.out)
shutil.copytree(GATE, a.out)

def lin(c): c = c / 255.0; return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def srgb(l): l = np.clip(l, 0, 1); return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055) * 255
def hexc(v): return '#%02X%02X%02X' % tuple(int(round(x)) for x in v)

def ground_of(product, src):
    im = np.asarray(Image.open(GATE + src).convert('RGB')).astype(float)
    if product == 'tropos':                       # a scene: its average, in light
        return hexc(srgb(lin(im).reshape(-1, 3).mean(0)))
    b = np.concatenate([im[:12].reshape(-1, 3), im[-12:].reshape(-1, 3), im[:, :12].reshape(-1, 3), im[:, -12:].reshape(-1, 3)])
    return hexc(np.median(b, 0))                  # a studio render: its backdrop

def lqip_of(src, w=12, h=15):
    im = Image.open(GATE + src).convert('RGB')
    # average in light, then back: a true blur of the picture
    arr = lin(np.asarray(im).astype(float))
    H, W = arr.shape[:2]
    bh, bw = H // h, W // w
    blocks = arr[:bh * h, :bw * w].reshape(h, bh, w, bw, 3).mean((1, 3))
    small = Image.fromarray(np.uint8(np.round(srgb(blocks))), 'RGB')
    buf = io.BytesIO(); small.save(buf, 'WEBP', quality=70, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()

css_add = []
notes = []

# ---------- per page ----------
for p in PRODUCTS:
    for c in COLORS:
        fp = os.path.join(a.out, p, c + '.html')
        h = open(fp).read()
        m = re.search(r'(<figure class="fig[^"]*op-fig[^"]*"[^>]*?)( style="([^"]*)")?([^>]*)><img src="([^"]+)"', h)
        src = m.group(5)
        head_add = []
        if a.canvas:
            w = WASH[c]
            head_add.append(f'<style>html{{background:#121114 linear-gradient({w},{w}) 0 0/100% 100vh no-repeat}}</style>')
        if a.preload:
            head_add.append(f'<link rel="preload" as="image" href="{src}" fetchpriority="high">')
        if a.expect:
            head_add.append('<link rel="expect" href="#about-h" blocking="render">')
        if head_add:
            # right after the viewport meta: before the stylesheet, so the first bytes carry them
            h = h.replace('<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
                          '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n' + '\n'.join(head_add), 1)
        if a.ground:
            g = ground_of(p, src)
            extra = f'--ground:{g}'
            if a.ground == 'lqip': extra += f';--lqip:url({lqip_of(src)})'
            fig_open = m.group(0)
            if m.group(2):
                new_open = fig_open.replace(m.group(2), f' style="{m.group(3)};{extra}"', 1)
            else:
                new_open = fig_open.replace(m.group(1), m.group(1) + f' style="{extra}"', 1)
            h = h.replace(fig_open, new_open, 1)
        if a.spec:
            kind, eager = a.spec.split(':')
            rules = {kind: [{'where': {'selector_matches': '.picker .chips a:not([aria-current])'}, 'eagerness': eager}]}
            h = h.replace('</body>', '<script type="speculationrules">' + json.dumps(rules) + '</script>\n</body>', 1)
        open(fp, 'w').write(h)

if a.canvas:
    css_add.append('/* the first screen\'s ground while the page comes in: the opener carries its wash itself, so a page drawn before its\n   picture box is parsed shows its own color there, not the night ground (with the head\'s inline canvas color) */\n.opener { background: var(--wash); }')
if a.ground:
    css_add.append("/* the first picture's own box, until the picture is drawn over it: its render's ground (and, with --lqip, a\n   12 x 15 px blur of the render, laid as the picture is: cover, at its --pos), not the wash. On the picture, not the\n   figure, whose box on a phone also holds the footnote's row, where the wash stays */\n.op-fig > img:first-child { background-color: var(--ground, transparent); }")
    if a.ground == 'lqip':
        css_add.append('.op-fig > img:first-child { background-image: var(--lqip, none); background-repeat: no-repeat; background-size: cover; background-position: var(--pos, 50% 50%); }\n@media (max-width: 900px) { .op-fig > img:first-child { background-position: var(--pos-m, var(--pos, 50% 50%)); } }')
if a.vt == 'fade':
    css_add.append(f'/* a short cross-fade between the color pages (Chromium 126+, Safari 18.2+); none under reduced motion */\n@view-transition {{ navigation: auto; }}\n::view-transition-old(root), ::view-transition-new(root) {{ animation-duration: {a.vtms}ms; }}\n@media (prefers-reduced-motion: reduce) {{ @view-transition {{ navigation: none; }} }}')
if a.vt == 'fade2':
    css_add.append(f'/* a short cross-fade between the color pages (Chromium 126+, Safari 18.2+), none under reduced motion: the new page\n   dissolves in over the old one, which stays as it was underneath until the end (so a late first frame of the new page\n   shows the old page, never the dark ground behind both) */\n@view-transition {{ navigation: auto; }}\n::view-transition-old(root) {{ animation: none; }}\n::view-transition-new(root) {{ animation: vt-in {a.vtms}ms ease both; mix-blend-mode: normal; }}\n@keyframes vt-in {{ from {{ opacity: 0; }} }}\n@media (prefers-reduced-motion: reduce) {{ @view-transition {{ navigation: none; }} }}')
if a.vt == 'hold':
    css_add.append(f'/* the old page held, unchanged, until the new one\'s picture is in (at most {a.vtms} ms), then the cut: no fade */\n@view-transition {{ navigation: auto; }}\n::view-transition-old(root) {{ animation: vt-hold {a.vtms}ms step-end both; }}\n::view-transition-new(root) {{ animation: none; }}\n@keyframes vt-hold {{ from {{ opacity: 1; }} to {{ opacity: 0; }} }}')

if css_add:
    cp = os.path.join(a.out, 'assets', 'site.css')
    css = open(cp).read() + '\n\n/* ---------- e89 flash fixes (scratch) ---------- */\n' + '\n'.join(css_add) + '\n'
    open(cp, 'w').write(css)
    v = hashlib.md5(css.encode()).hexdigest()[:10]
    for root, _, files in os.walk(a.out):
        for f in files:
            if f.endswith('.html'):
                fp = os.path.join(root, f); s = open(fp).read()
                if 'site.css?v=' in s: open(fp, 'w').write(re.sub(r'site\.css\?v=\w+', 'site.css?v=' + v, s))

if a.vt in ('fade', 'fade2'):
    js = open(os.path.join(a.out, 'assets', 'site.js')).read()
    js += '''
// (e89, scratch) The cross-fade only between colors of the same piece: any other way here ends it at once.
addEventListener('pagereveal', e => {
  const vt = e.viewTransition; if (!vt) return;
  let from = ''; try { from = new URL(document.referrer).pathname; } catch (x) {}
  if (from.split('/')[1] !== location.pathname.split('/')[1]) vt.skipTransition();
});
'''
    open(os.path.join(a.out, 'assets', 'site.js'), 'w').write(js)
    v = hashlib.md5(js.encode()).hexdigest()[:10]
    for root, _, files in os.walk(a.out):
        for f in files:
            if f.endswith('.html'):
                fp = os.path.join(root, f); s2 = open(fp).read()
                if 'site.js?v=' in s2: open(fp, 'w').write(re.sub(r'site\.js\?v=\w+', 'site.js?v=' + v, s2))

if a.vt == 'hold':
    js = open(os.path.join(a.out, 'assets', 'site.js')).read()
    js += '''
// (e89, scratch) The hold: on a page reached through a view transition, the old page stays painted (by the stylesheet)
// until this page's first picture is decoded, at most the stylesheet's time, then the transition ends at once: no fade.
addEventListener('pagereveal', e => {
  const vt = e.viewTransition; if (!vt) return;
  const hero = document.querySelector('.op-fig > img');
  if (!hero) { vt.skipTransition(); return; }
  const ready = hero.complete && hero.naturalWidth ? Promise.resolve() : new Promise(r => { hero.addEventListener('load', r, { once: true }); hero.addEventListener('error', r, { once: true }); });
  ready.then(() => hero.decode ? hero.decode().catch(() => {}) : null).then(() => requestAnimationFrame(() => vt.skipTransition()));
});
'''
    open(os.path.join(a.out, 'assets', 'site.js'), 'w').write(js)
    v = hashlib.md5(js.encode()).hexdigest()[:10]
    for root, _, files in os.walk(a.out):
        for f in files:
            if f.endswith('.html'):
                fp = os.path.join(root, f); s = open(fp).read()
                if 'site.js?v=' in s: open(fp, 'w').write(re.sub(r'site\.js\?v=\w+', 'site.js?v=' + v, s))

if a.brandcache:
    vp = os.path.join(a.out, 'vercel.json')
    cfg = json.load(open(vp))
    # after the /img/ rule, the same policy: an hour, then revalidate
    i = next(k for k, r in enumerate(cfg['headers']) if r['source'] == '/img/(.*)')
    cfg['headers'].insert(i + 1, {'source': '/brand/(.*)', 'headers': [{'key': 'Cache-Control', 'value': 'public, max-age=3600, must-revalidate'}]})
    json.dump(cfg, open(vp, 'w'), indent=2)
    open(vp, 'a').write('\n')

print('built', a.out, vars(a))
