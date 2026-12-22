"""earf.world, rebuilt (C7, the coordinator 22 Dec 2026, the owner's 'Go for it'): real pages from one product list.

The image pipeline (web.py, site_v2.py, site_fix.py) still makes every picture and the old single-page build. This module
runs last: it reads that build's data (the D object in index.html, the share cards, the heads) and writes every HTML page
afresh, with one stylesheet built on a few tokens (site_next.css) and one small script (site_next.js).

Order everywhere: Tropos, Mantle, Hemisphere, Core. Every page: header, its sections, one enquiry block, the footer.
"""
import hashlib
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
MAIL = 'hello@earf.world'
RENDER_NOTE = 'Pictures are renders. Nothing is built yet.'
# the specs' footnote (the coordinator 22 Dec 18:46): 'and their simulation' only where a figure came from one (Tropos's
# acoustics; the lamps' lumens and lux, from the photometry renders); Mantle's figures are the drawings' alone
SPEC_NOTE = {'tropos': 'Design figures, from the drawings and their simulation; measured ones follow with the first pair.',
             'mantle': 'Design figures, from the drawings; measured ones follow once the first one is built.',
             'hemisphere': 'Design figures, from the drawings and their simulation; measured ones follow once the first one is built.',
             'core': 'Design figures, from the drawings and their simulation; measured ones follow once the first one is built.'}
ASK = 'Make first contact'              # the owner's label (24 Nov)
WRITE_LINE = 'Everything is made to order, so we quote each piece instead of listing prices. Designers, dealers and press: the same address.'

KEYS = ['red', 'orange', 'amber', 'green', 'blue', 'violet', 'ice', 'black']        # spectrum order, as everywhere
# the color dots as live shows them (its later :root block; the coordinator 22 Dec 19:25)
DOT = {'red': '#B50404', 'orange': '#D35D17', 'amber': '#C5BC1E', 'green': '#027614', 'blue': '#1169C1', 'violet': '#500CB4', 'ice': '#F6F8F8', 'black': '#34323A'}

# the one product list: nav, footer, tiles and breadcrumbs all read it
PRODUCTS = [
    dict(id='speaker', route='tropos', name='Tropos', kind='Horn speaker', size='51 in (1295 mm) tall',
         line='A powered horn speaker, sold in pairs.', tile=lambda k, n: f'{k}-tall.webp'),
    dict(id='turntable', route='mantle', name='Mantle', kind='Turntable', size='17.7 in (450 mm) wide',
         line='A belt-drive turntable with its phono stage built&nbsp;in.', tile=lambda k, n: f'tile-mantle-{n}.webp'),
    dict(id='dome', route='hemisphere', name='Hemisphere', kind='Pendant', size='7.9 in (200 mm) across',
         line='The shade comes off by hand; shades in all eight colors are sold separately.', tile=lambda k, n: f'tile-hemisphere-{n}.webp'),
    dict(id='orb', route='core', name='Core', kind='Table lamp', size='7.4 in (187 mm) tall',
         line='Cordless, with about five hours a charge.', tile=lambda k, n: f'tile-core-{n}.webp'),
]
BYROUTE = {p['route']: p for p in PRODUCTS}

# About <name>: two or three plain sentences, drawn only from the spec (drafts for the owner's approval)
ABOUT = {
    'tropos': ['The horn is thermoformed from 0.4 in (10 mm) cast acrylic and polished inside and out.',
               'The cabinet&rsquo;s walls are 0.8 in (20 mm) of {see-through acrylic, tinted all the way through|clear acrylic}, so the white lining inside shows.',
               'A Hypex amplifier, set up for its horn and woofer, is built in, so it needs no separate amp.'],
    'mantle': ['A Rega motor sits under the plinth, and the Rega RB330 arm comes with an Ortofon 2M Black cartridge installed.',
               'It plays 33 and 45 rpm records, switched by a button on its power supply, and the dust cover is included.'],
    'hemisphere': ['Twenty-four LEDs face away from you, so there&rsquo;s no bright point to look into.',
                   'It&rsquo;s designed to work with standard wall dimmers.'],
    'core': ['It charges on its dock in two to three hours, and its three cells are replaceable, behind a hatch under the base.',
             'The ball comes off by hand, and the lamp is designed to meet IP44, for terraces and spilled drinks.'],
}
# About EARF: the owner's own words (the coordinator 22 Dec 18:19), exactly; 'recycled' is the aim and appears nowhere else
ABOUT_EARF = ['EARF was born out of my appreciation for speaker design and listening bars. I wanted to make something from '
              'recycled materials instead of traditional ones like plywood, something that harkened back to the technology I grew '
              'up with, like see-through landline phones and Game Boys. Tropos came first: a horn speaker in cast acrylic, tinted '
              'all the way through. The lamps and the turntable followed, to finish the room. Every piece comes in the same eight '
              'colors and is made to order.']

HERO_WIDE_ALT = 'Two Tropos in Acid at a bar, Hemispheres over the counter, Cores and Mantle on it, a wall of records behind'
HERO_TALL_ALT = 'The EARF bar with a Tropos in Acid in its bay, two Hemispheres in Ember and Acid overhead, Mantle and a Core in Ember on the bar, record shelves behind'
# what each crop shows, read from the pictures (the lamps' colors by hue): the wide crop, then the phone's 4:5 crop
HERO_NAMES = {'wide': [('tropos', ['amber']), ('hemisphere', ['amber', 'red', 'orange']), ('core', ['amber', 'red', 'orange']),
                       ('mantle', ['red'])],
              'tall': [('tropos', ['amber']), ('hemisphere', ['red', 'amber']), ('core', ['red']), ('mantle', ['red'])]}


UNITS = r'(?:in|mm|m|ft|lb|kg|W|V|Hz|kHz|dB|lm|lux|K|Wh|rpm|&Omega;|Ω)'


def nb(s):
    """A number and its unit joined by a no-break space, so '(10 mm)' never breaks as '(10 / mm)'."""
    return re.sub(r'(\d)\s+(' + UNITS + r')(?![A-Za-z])', r'\1&nbsp;\2', s)


def esc(s):
    return html.escape(s, quote=True)


def plain(s):
    """Text from a snippet with entities, for attributes and mail bodies."""
    return html.unescape(re.sub(r'<[^>]+>', '', s))


class Site:
    def __init__(self, web):
        self.web = web
        self.root = web.SITE
        idx = open(os.path.join(self.root, 'index.html'), encoding='utf-8').read()
        i = idx.index('const D = ') + len('const D = ')
        self.D = json.loads(idx[i:idx.index(', BY = Object', i)])
        self.C = {c['k']: c for c in self.D['clouds']}
        self.name = {k: self.C[k]['name'] for k in KEYS}
        self.slug = {k: self.name[k].lower() for k in KEYS}
        self.heads = {}                       # the old pages' heads: titles, descriptions, share cards
        for rel in self.pages_old():
            self.heads[rel] = self.read_head(os.path.join(self.root, rel))
        import site_fix, site_v2
        self.SPEC, self.KELVIN = site_fix.SPEC, site_fix.KELVIN
        self.LM = {'dome': site_v2.HEMI_LM, 'orb': site_v2.CORE_LM}
        self.css = self.asset('site_next.css', 'site.css')
        self.js = self.asset('site_next.js', 'site.js')
        m = re.search(r'\.brand \.globe \{[^}]*url\(data:image/webp;base64,([A-Za-z0-9+/=]+)\)', idx)
        if m:
            import base64
            open(os.path.join(self.root, 'img', 'globe-still.webp'), 'wb').write(base64.b64decode(m.group(1)))
        assert os.path.exists(os.path.join(self.root, 'img', 'globe-still.webp')), 'site_next: no globe still'
        self.wordmark = re.search(r'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 300" aria-hidden="true">.*?</svg>', idx, re.S).group(0)

    # -- files ---------------------------------------------------------------------------------------------------------
    def pages_old(self):
        out = []
        for d, _, fs in os.walk(self.root):
            for f in fs:
                if f.endswith('.html') and '/s' not in d.replace(self.root, ''):
                    out.append(os.path.relpath(os.path.join(d, f), self.root))
        return out

    @staticmethod
    def read_head(path):
        s = open(path, encoding='utf-8').read()
        g = lambda pat: (re.search(pat, s) or [None, ''])[1]
        return {'title': html.unescape(g(r'<title>([^<]*)</title>')), 'desc': html.unescape(g(r'<meta name="description" content="([^"]*)"')),
                'image': g(r'<meta property="og:image" content="([^"]*)"'), 'alt': html.unescape(g(r'<meta property="og:image:alt" content="([^"]*)"'))}

    def asset(self, src, name):
        data = open(os.path.join(HERE, src), encoding='utf-8').read()
        os.makedirs(os.path.join(self.root, 'assets'), exist_ok=True)
        open(os.path.join(self.root, 'assets', name), 'w', encoding='utf-8').write(data)
        return f'/assets/{name}?v={hashlib.sha1(data.encode()).hexdigest()[:10]}'

    def write(self, rel, text):
        p = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8').write(text)

    def size(self, src):
        from PIL import Image
        with Image.open(os.path.join(self.root, src.lstrip('/'))) as im:
            return im.size

    # -- pieces --------------------------------------------------------------------------------------------------------
    def img(self, src, alt, cls='', sizes=None, lazy=True, srcset=None, extra=''):
        src = '/' + src.lstrip('/')
        w, h = self.size(src)
        a = [f'src="{src}"', f'width="{w}"', f'height="{h}"', f'alt="{esc(plain(alt))}"']
        if srcset:
            a.append(f'srcset="{srcset}"')
        if sizes:
            a.append(f'sizes="{sizes}"')
        if lazy:
            a.append('loading="lazy" decoding="async"')
        if cls:
            a.append(f'class="{cls}"')
        return f'<img {" ".join(a)}{extra}>'

    def srcset600(self, src):
        """img/rc/x.webp with img/rc/x-600.webp beside it: both widths."""
        s6 = src.replace('.webp', '-600.webp')
        if os.path.exists(os.path.join(self.root, s6)):
            w, _ = self.size(src)
            return f'/{s6} 600w, /{src} {w}w'
        return None

    def mailto(self, subject, body):
        from urllib.parse import quote
        return f'mailto:{MAIL}?subject={quote(subject)}&body={quote(body.replace(chr(10), chr(13) + chr(10)))}'      # RFC 6068: CRLF

    def ask_href(self, p, k):
        t = f'{p["name"]} in {self.name[k]}'
        return self.mailto(t, f'{t}\n{"Pairs" if p["route"] == "tropos" else "Quantity"}: \nCountry: \n')

    def head(self, rel, title, desc, image='', alt='', canonical=''):
        t, d = esc(title), esc(desc)
        url = 'https://www.earf.world' + canonical
        og = ''
        if image:
            og = (f'<meta property="og:image" content="{esc(image)}">\n<meta property="og:image:alt" content="{esc(alt)}">\n'
                  f'<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:image" content="{esc(image)}">\n')
        return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{t}</title>
<meta name="description" content="{d}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#F4F1EC">
<meta name="color-scheme" content="light">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="EARF">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
{og}<link rel="preload" href="/fonts/instrument-sans-400-700-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{self.css}">
<script src="{self.js}" defer></script>
</head>
'''

    def header(self, here='', exact=True):
        cur = ' aria-current="page"' if exact else ' aria-current="true"'      # a product's other colors: its nav link is 'true', not 'page'
        items = ''.join(f'<li><a href="/{p["route"]}/ember"{cur if here == p["route"] else ""}>'
                        f'<span class="nav-name">{p["name"]}</span><span class="nav-kind">{p["kind"]}</span></a></li>' for p in PRODUCTS)
        items += f'<li><a href="/contact"{" aria-current=\"page\"" if here == "contact" else ""}><span class="nav-name">Contact</span></a></li>'
        return f'''<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head"><div class="col head-row">
  <a class="brand" href="/" aria-label="EARF, home"><span class="globe" aria-hidden="true"></span>{self.wordmark}</a>
  <nav class="nav" aria-label="Pages"><button type="button" class="menu" aria-expanded="false" aria-controls="nav-list">Menu</button>
  <ul id="nav-list">{items}</ul></nav>
</div></header>
<main id="main">
'''

    def footer(self):
        links = ''.join(f'<li><a href="/{p["route"]}/ember">{p["name"]}</a></li>' for p in PRODUCTS) + '<li><a href="/contact">Contact</a></li>'
        return f'''</main>
<footer class="site-foot"><div class="col foot-row">
  <a class="brand brand-small" href="/" aria-label="EARF, home">{self.wordmark}</a>
  <ul class="foot-links">{links}</ul>
  <p class="foot-line">Designed in San Francisco. &copy; 2026 EARF</p>
</div></footer>
</body>
</html>
'''

    def section_head(self, h, id_=None, lead=''):
        i = f' id="{id_}-h"' if id_ else ''
        return f'<div class="sec-head"><h2{i}>{h}</h2>{f"<p class=lead>{lead}</p>" if lead else ""}</div>'

    def tile(self, p, k, h='h3', current=False):
        n = self.slug[k]
        alt = f'{p["name"]} in {self.name[k]}'
        return (f'<a class="tile" href="/{p["route"]}/{n}">{self.img("img/rc/" + p["tile"](k, n), "", sizes="(max-width: 760px) 50vw, 25vw")}'
                f'<span class="kicker">{p["kind"]}</span><{h} class="tile-name">{p["name"]}</{h}></a>')

    def family(self, k='red', skip=None, heading='The family'):
        ps = [p for p in PRODUCTS if p['route'] != skip]
        cls = 'tiles tiles-3' if skip else 'tiles tiles-4'
        return (f'<section class="sec col" id="family" aria-labelledby="family-h">{self.section_head(heading, "family")}'
                f'<div class="{cls}">{"".join(self.tile(p, k) for p in ps)}</div></section>')

    def colors(self, p, current=None, lead=True):
        """The one 'Eight colors' component: eight equal 4:5 tiles, the name alone under each, the current one underlined."""
        out = []
        for k in KEYS:
            n = self.slug[k]
            cur = ' aria-current="page"' if k == current else ''
            out.append(f'<li><a href="/{p["route"]}/{n}"{cur}>{self.img("img/rc/" + p["tile"](k, n), "", sizes="(max-width: 760px) 25vw, 12vw")}'
                       f'<span class="swatch-name">{self.name[k]}</span></a></li>')
        return (f'<section class="sec col" id="colors" aria-labelledby="colors-h">'
                f'{self.section_head("Eight colors", "colors", "All four pieces come in all eight colors, in cast acrylic." if lead else "")}'
                f'<ul class="swatches">{"".join(out)}</ul></section>')

    def enquiry(self, href=None, line=None):
        href = href or f'mailto:{MAIL}'
        line = line or WRITE_LINE
        return (f'<section class="sec col enquiry" id="write" aria-labelledby="write-h">'
                f'{self.section_head("Write to us", "write")}'
                f'<p class="lead">{line}</p>'
                f'<p class="address"><a href="{esc(href)}">{MAIL}</a></p></section>')

    # -- pages ---------------------------------------------------------------------------------------------------------
    def home(self):
        names = {}
        for crop, rows in HERO_NAMES.items():
            parts = []
            for route, ks in rows:
                p = BYROUTE[route]
                cs = [f'<a href="/{route}/{self.slug[k]}">{self.name[k]}</a>' for k in ks]
                cs = cs[0] if len(cs) == 1 else ', '.join(cs[:-1]) + ' and ' + cs[-1]
                parts.append(f'<span class="hn">{p["name"]} in {cs}</span>')
            if crop == 'tall':      # the phone: each 'Product in Color' its own link, never broken
                parts = [f'<a class="hn" href="/{route}/{self.slug[k]}">{BYROUTE[route]["name"]} in {self.name[k]}</a>' for route, ks in rows for k in ks]
            names[crop] = ' <span aria-hidden="true" class="dot">&middot;</span> '.join(parts)
        wide, tall = 'img/rc/home-ice-wide-1600.webp', 'img/rc/home-bar-tall-800.webp'
        hero = f'''<section class="hero" aria-labelledby="hero-h">
  <div class="hero-stage">
  <div class="col hero-text">
    <h1 id="hero-h" class="display">A world of sound,<br class="br-narrow"> in color.</h1>
    <p class="lead">Horn speakers, lamps and a turntable in tinted cast acrylic.</p>
    <p class="actions"><a class="btn" href="/tropos/acid">Meet Tropos</a> <a class="btn btn-line" href="#colors">See the colors</a></p>
  </div>
  <figure class="hero-pic">
    <picture><source media="(max-width: 760px)" srcset="/img/rc/home-bar-tall-800.webp 800w, /img/rc/home-bar-tall-1200.webp 1200w" sizes="100vw" width="1200" height="1500">
    {self.img(wide, HERO_WIDE_ALT, lazy=False, srcset="/img/rc/home-ice-wide-1600.webp 1600w, /img/rc/home-ice-wide-2400.webp 2400w", sizes="100vw", extra=f' fetchpriority="high" data-alt-tall="{esc(HERO_TALL_ALT)}"')}</picture>
  </figure>
  </div>
  <p class="col hero-cap"><span class="names names-wide">{names["wide"]}</span><span class="names names-tall">{names["tall"]}</span>
    <span class="render-note">{RENDER_NOTE}</span></p>
</section>'''
        tr = BYROUTE['tropos']
        about = f'''<section class="sec col about" id="about" aria-labelledby="about-h">
  <div class="about-text">{self.section_head("About EARF", "about")}<!-- the owner's words, 22 Dec -->
    {''.join(f"<p>{s}</p>" for s in ABOUT_EARF)}</div>
  <div class="pair" style="{self.cols(['img/rc/blue-horn-back.webp', 'img/rc/plate-blue.webp'])}">{self.fig_simple('img/rc/blue-horn-back.webp', 'The horn of a Tropos in Ice from behind: its compression driver, on four black posts.')}{self.fig_simple('img/rc/plate-blue.webp', 'The built-in amplifier of a Tropos in Ice, from behind.')}</div>
</section>'''
        h = self.heads.get('index.html', {})
        page = (self.head('index.html', h.get('title') or 'EARF', 'Horn speakers, lamps and a turntable in tinted cast acrylic, in eight colors, made to order.',
                          h.get('image', ''), 'Tropos in all eight colors', '/')
                + self.header() + hero + self.family('red') + self.colors(tr, lead=False) + about
                + self.enquiry(line='We quote each piece instead of listing prices. Designers, dealers and press: the same address.') + self.footer())
        self.write('index.html', page)

    def about_lines(self, p, k):
        lines = [self.alt_fog(s, k) for s in ABOUT[p['route']]]
        if p['route'] == 'tropos' and k == 'black':      # Smoke: the smoked walls show no lining
            lines[1] = 'The cabinet&rsquo;s walls are 0.8 in (20 mm) of smoked acrylic, tinted all the way through.'
        return lines

    @staticmethod
    def alt_fog(s, k):
        """{a|b}: a, or b on Fog (water-clear)."""
        return re.sub(r'\{([^{}|]*)\|([^{}]*)\}', lambda m: m.group(2) if k == 'ice' else m.group(1), s)

    def cols(self, srcs):
        """Columns in proportion to the pictures' widths at one height, so a pair stands level."""
        if len(srcs) < 2:
            return ''
        return '--cols: ' + ' '.join(f'minmax(0, {w / h:.3f}fr)' for w, h in (self.size(s) for s in srcs))

    def fig_simple(self, src, alt, cap=''):
        return f'<figure class="pic">{self.img(src, alt, sizes="(max-width: 760px) 100vw, 40vw")}{f"<figcaption>{cap}</figcaption>" if cap else ""}</figure>'

    def shown(self, ks, k):
        """'Shown in Acid.' on the colors a picture doesn't show; nothing on its own."""
        if k in ks:
            return ''
        ns = [self.name[x] for x in KEYS if x in ks]
        return 'Shown in ' + (ns[0] if len(ns) == 1 else ', '.join(ns[:-1]) + ' and ' + ns[-1]) + '.'

    def views(self, p, k):
        """The product's pictures in this color: (gallery rows, about pictures). A row is one or two figures."""
        n, N = self.slug[k], self.name[k]
        R = p['route']
        if R == 'tropos':
            v = self.C[k]['views']
            front = 'The 15-inch woofer and the two ports.' if k == 'black' else 'The 15-inch woofer, the two ports, and the lining showing through the walls.'
            g = [[('img/rc/' + os.path.basename(v['off']['src']), front, ''),
                  ('img/rc/' + os.path.basename(v['habitat']['src']), self.C[k].get('hab_alt') or f'Tropos in {N}, out', '')],
                 [('img/rc/tropos-bar.webp', 'Two Tropos in Acid in bays in a wall of records. Five Hemispheres in Ember, Dust and Acid hang over the counter. Three Cores in Ember, Dust and Acid and Mantle in Ember sit on the counter.',
                   self.shown(['amber'], k))]]
            a = [(f'img/rc/{k}-horn-back.webp', 'The horn from behind: its compression driver, on four black posts.', ''),
                 (f'img/rc/plate-{k}.webp', 'The built-in amplifier, from behind.', '')]
        elif R == 'mantle':
            g = [[(f'img/rc/mantle-{n}.webp', f'Mantle in {N}, under a spot.', '')]]      # (the house picture is its tile, not repeated here)
            a = [(f'img/rc/mantle-{n}-cover.webp', f'Mantle in {N}, its dust cover on.', ''),
                 ('img/rc/mantle-bar.webp', 'Mantle in Ember on the bar with a record on, a Core in Ember beside it, a Tropos and record shelves behind.', self.shown(['red'], k))]
        elif R == 'hemisphere':
            e = self.shown(['red'], k)
            cut = ('img/rc/hemisphere-ember-cutaway-phone.webp', 'Hemisphere in Ember, cut in half: the white diffuser, the clear shell tinted outside, the black center, the LEDs on a ring facing up, and warm white light going down', e)
            if k != 'red':      # another color: its own two pictures, the bar and the cluster; the Ember details stay on Ember's page
                g = [[(f'img/rc/hemisphere-{n}.webp', f'Hemisphere lit, its {N} shade glowing beneath a satin black cap.', ''),
                      (f'img/rc/hemisphere-{n}-under.webp', f'Hemisphere from below, lit: the opal diffuser inside its {N} shade.', '')],
                     [('img/rc/bar-pendants.webp', 'Five Hemispheres over a bar in Acid, Ember and Dust, two Cores on the counter below.', self.shown(['red', 'orange', 'amber'], k))],
                     [('img/rc/hemisphere-cluster.webp', 'Eight Hemispheres hung at different heights, one in each color.', '')]]
                return g, [cut]
            g = [[(f'img/rc/hemisphere-{n}.webp', f'Hemisphere lit, its {N} shade glowing beneath a satin black cap.', ''),
                  (f'img/rc/hemisphere-{n}-under.webp', f'Hemisphere from below, lit: the opal diffuser inside its {N} shade.', '')],
                 [('img/rc/hemisphere-ember-table.webp', 'Hemisphere in Ember, lit, its rim 20 in (0.5 m) over an oak table.', e)],
                 [('img/rc/hemisphere-ember-off.webp', 'Hemisphere in Ember, switched off.', e),
                  ('img/rc/hemisphere-ember-cap.webp', 'Its cap, satin black anodized aluminum.', e)],
                 [('img/rc/bar-pendants.webp', 'Five Hemispheres over a bar in Acid, Ember and Dust, two Cores on the counter below.', self.shown(['red', 'orange', 'amber'], k))],
                 [('img/rc/hemisphere-cluster.webp', 'Eight Hemispheres hung at different heights, one in each color.', '')]]
            a = [cut,
                 ('img/rc/hemisphere-ember-rim.webp', 'The rim of the Ember shade, lit, with the opal diffuser within.', e)]
        else:
            g = [[(f'img/rc/core-{n}.webp', f'Core lit in {N}, sitting low in its satin base of the same color.', '', None, 'crop54')]]      # across the column, 5:4
            a = [('img/rc/core-bar-table.webp', 'Core in Ember on a bar table, a wall of records behind.', self.shown(['red'], k))]
        return g, a

    def figure(self, f, sizes, lazy=True, cls='pic', high=False):
        src, alt, cap = f[0], f[1], f[2]
        phone = f[3] if len(f) > 3 else None
        extra = f' {f[4]}' if len(f) > 4 else ''
        im = self.img(src, alt, lazy=lazy, sizes=sizes, srcset=self.srcset600(src), extra=' fetchpriority="high"' if high else '')
        if phone:
            w, h = self.size(phone)
            im = f'<picture><source media="(max-width: 760px)" srcset="/{phone}" width="{w}" height="{h}">{im}</picture>'
        w, h = self.size(src)
        shape = 'tall' if h > w * 1.05 else 'wide' if w > h * 1.05 else 'square'
        return f'<figure class="{cls} {shape}{extra}">{im}{f"<figcaption>{cap}</figcaption>" if cap else ""}</figure>'

    def spec(self, p, k):
        c = self.C[k]
        care = self.D['care']

        def fill(s):
            s = re.sub(r'\{([^{}|]*)\|([^{}]*)\}', lambda m: m.group(2) if k == 'ice' else m.group(1), s)
            lm = (self.LM.get(p['id']) or {}).get(k, '')
            return (s.replace('{tint}', c['tint']).replace('{lm}', str(lm)).replace('{K}', str(self.KELVIN.get(k, ''))).replace('{care}', care)).replace('they craze acrylic', 'they leave fine cracks in acrylic')
        fix = {('orb', 'Base'): ('Base', 'Same color as the ball, satin'), ('orb', 'Cleaning'): ('Care', '{care}'),
               ('turntable', 'Cartridge'): ('Cartridge', 'Ortofon 2M Black, installed'),
               ('dome', 'Canopy'): ('Canopy', 'Satin black anodized aluminum, 5.9 in (150 mm) across, 2.0 in (50 mm) deep')}
        groups = []
        for i, (h, rows) in enumerate(self.SPEC[p['id']]):
            rows = [fix.get((p['id'], a), (a, b)) for a, b in rows]
            body = (f'<p>{nb(fill(rows[0][1]))}</p>' if len(rows) == 1 else
                    '<dl>' + ''.join(f'<div><dt>{a}</dt><dd>{nb(fill(b))}</dd></div>' for a, b in rows) + '</dl>')
            groups.append(f'<details{" open" if i == 0 else ""}><summary>{h}</summary>{body}</details>')
        return (f'<section class="sec col specs" id="specs" aria-labelledby="specs-h">{self.section_head("Specifications", "specs")}'
                f'<div class="spec-groups">{"".join(groups)}</div><p class="note">{SPEC_NOTE[p['route']]}</p></section>')

    def product(self, p, k):
        n, N = self.slug[k], self.name[k]
        rel = f'{p["route"]}/{n}.html'
        g, a = self.views(p, k)
        rows = []
        for ri, row in enumerate(g):
            figs = []
            for fi, f in enumerate(row):
                figs.append(self.figure(f, '(max-width: 760px) 88vw, ' + ('30vw' if len(row) == 2 else '60vw'), lazy=ri > 0, high=(ri == 0 and fi == 0)))
            style = f' style="{self.cols([f[0] for f in row])}"' if len(row) == 2 else ''
            rows.append(f'<div class="g-row g-{len(row)}"{style}>{"".join(figs)}</div>')
        dots = ''.join(f'<li><a href="/{p["route"]}/{self.slug[x]}"{" class=light" if x in ("ice", "amber") else ""} style="--c:{DOT[x]}" aria-label="{self.name[x]}"'
                       f'{" aria-current=\"page\"" if x == k else ""}></a></li>' for x in KEYS)
        ask = self.ask_href(p, k)
        buy = f'''<div class="buy">
    <div class="buy-head"><p class="kicker">{p["kind"]}</p><h1>{p["name"]}</h1><p class="render-note">{RENDER_NOTE}</p></div>
    <div class="buy-body">
      <p class="color-line"><span class="label">Color</span> {N}</p><ul class="dots" aria-label="Colors">{dots}</ul>
      <p class="line">{nb(p["line"])}</p>
      <p class="size">{nb(p["size"])}</p>
      <p class="ask"><a class="btn btn-wide" id="ask" href="{esc(ask)}">{ASK}</a></p>
      <p class="ask-note">Opens an email to {MAIL} with {p["name"]} in {N} filled&nbsp;in.</p>
    </div>
  </div>'''
        about_figs = ''.join(self.figure(f, '(max-width: 760px) 100vw, 40vw') for f in a)
        about = (f'<section class="sec col about about-product" id="about" aria-labelledby="about-h">'
                 f'<div class="about-text">{self.section_head("About " + p["name"], "about")}{"".join(f"<p>{nb(s)}</p>" for s in self.about_lines(p, k))}</div>'
                 f'<div class="pair pair-{len(a)}" style="{self.cols([f[0] for f in a])}">{about_figs}</div></section>')
        crumbs = (f'<nav class="col crumbs" aria-label="Breadcrumb"><ol><li><a href="/">Home</a></li>'
                  f'<li><a href="/{p["route"]}/ember">{p["name"]}</a></li><li aria-current="page">{N}</li></ol></nav>')
        pdp = f'<div class="col pdp"><div class="gallery-wrap"><div class="gallery" role="group" aria-label="Pictures">{"".join(rows)}</div></div>{buy}</div>'
        bar = f'<div class="ask-bar" hidden><a class="btn btn-wide" href="{esc(ask)}">{ASK}</a></div>'
        h = self.heads.get(rel, {})
        title = h.get('title') or f'{p["name"]} in {N} · EARF'
        page = (self.head(rel, title, h.get('desc') or '', h.get('image', ''), h.get('alt', ''), f'/{p["route"]}/{n}')
                + self.header(p['route'], exact=(k == 'red')) + crumbs + pdp + about + self.colors(p, k) + self.spec(p, k)
                + self.family(k, skip=p['route'], heading=f'The family in {N}') + self.enquiry(ask) + bar + self.footer())
        self.write(rel, page)

    def contact(self):
        def link(label, subject, fields=('Product', 'Color', 'Quantity', 'Country')):
            return f'<li><a href="{esc(self.mailto(subject, chr(10).join(x + ": " for x in fields)))}">{label}</a></li>'
        h = self.heads.get('contact.html', {})
        body = f'''<section class="sec col contact" aria-labelledby="contact-h">
  <h1 id="contact-h">Contact</h1>
  <p class="lead">{WRITE_LINE}</p>
  <p class="address"><a href="mailto:{MAIL}">{MAIL}</a></p>
  <div class="contact-cols">
    <div><h2>Email us about</h2><ul class="mail-links">{link("A quote", "A quote")}{link("Trade and dealers", "Trade and dealers", ("Studio or shop", "Product", "Color", "Quantity", "Country"))}{link("Press", "Press", ("Publication", "Deadline"))}</ul></div>
    <div><h2>Tell us</h2><ul class="tell"><li>Which piece, and in which color</li><li>How many</li><li>The country it&rsquo;s going to</li><li>For trade: your studio or shop</li></ul></div>
  </div>
</section>'''
        self.write('contact.html', self.head('contact.html', h.get('title') or 'Contact · EARF', f'{WRITE_LINE} {MAIL}', h.get('image', ''), h.get('alt', ''), '/contact')
                   + self.header('contact') + body + self.footer())

    def redirect(self, rel, to, title='EARF'):
        self.write(rel, f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>{esc(title)}</title><meta name="robots" content="noindex, nofollow">
<link rel="canonical" href="https://www.earf.world{to}"><meta http-equiv="refresh" content="0; url={to}"><script>location.replace({json.dumps(to)} + location.hash)</script></head>
<body><p><a href="{to}">{esc(title)}</a></p></body></html>
''')

    def not_found(self):
        body = f'''<section class="sec col contact" aria-labelledby="nf-h"><h1 id="nf-h">Not here</h1>
<p class="lead">That page doesn&rsquo;t exist. The four pieces are below, or start from the <a href="/">home page</a>.</p></section>'''
        self.write('404.html', self.head('404.html', 'Not found · EARF', 'That page does not exist.', canonical='/404')
                   + self.header() + body + self.family('red') + f'<p class="col render-note nf-note">{RENDER_NOTE}</p>' + self.footer())

    def share_pages(self):
        """The /s/ preview pages forwarded to the old hashes; they now go to the real addresses."""
        sdir = os.path.join(self.root, 's')
        for f in sorted(os.listdir(sdir)):
            p = os.path.join(sdir, f)
            s = open(p, encoding='utf-8').read()

            def to(m):
                h = m.group(1)
                kind, _, name = h.partition('-')
                route = {'speaker': 'tropos', 'color': 'tropos', 'hemisphere': 'hemisphere', 'core': 'core', 'mantle': 'mantle'}.get(kind)
                return f'/{route}/{name}' if route and name else '/'
            t = re.sub(r'/#([a-z]+-[a-z]+)', lambda m: to(m), s)
            if t != s:
                open(p, 'w', encoding='utf-8').write(t)

    def build(self):
        self.home()
        for p in PRODUCTS:
            for k in KEYS:
                self.product(p, k)
        self.contact()
        self.not_found()
        for k in KEYS:
            self.redirect(f'colors/{self.slug[k]}.html', f'/tropos/{self.slug[k]}', f'Tropos in {self.name[k]} · EARF')
        self.redirect('tropos.html', '/tropos/ember', 'Tropos · EARF')
        self.redirect('mantle.html', '/mantle/ember', 'Mantle · EARF')
        self.redirect('lighting.html', '/#family', 'EARF')
        self.share_pages()
        self.redirects()

    def redirects(self):
        """/lighting is retired: it goes to the home page's family (vercel.json takes redirects only)."""
        p = os.path.join(self.root, 'vercel.json')
        v = json.load(open(p))
        r = v.setdefault('redirects', [])
        if not any(x.get('source') == '/lighting' for x in r):
            r.append({'source': '/lighting', 'destination': '/#family', 'permanent': False})
        hs = v.setdefault('headers', [])
        for src, val in (('/assets/(.*)', 'public, max-age=31536000, immutable'), ('/fonts/(.*)', 'public, max-age=2592000')):
            if not any(x.get('source') == src for x in hs):
                hs.append({'source': src, 'headers': [{'key': 'Cache-Control', 'value': val}]})
        json.dump(v, open(p, 'w'), indent=2)


def build(web):
    Site(web).build()
