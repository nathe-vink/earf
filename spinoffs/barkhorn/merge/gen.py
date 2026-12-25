# The merged EARF design (the owner's approval of 23 Dec), ported from the coordinator's mockup builder
# (r46-owner-notes, coordinator/site-review-2026-12-22/merged-source-2026-12-23/src/build.py) into the site's build.
# Run by site_merge.py with CFG (runpy init_globals): the C7 pages it reads its copy and specifications from, live's
# opening still, the new pictures' folder and the head of each page. It writes the home, the 32 product pages, the
# contact page and the 404 over C7's, at their own addresses, with the mockup's markup, stylesheet and script.
# Changes from the mockup builder: the addresses (/<piece>/<color>, the home at /, assets absolute); the head (noindex
# and C7's share cards); the old home anchors (#family, #about, #write); /contact and the 404 from the mockup's parts;
# NEAR, LIGHT_SWITCH_PREVIEW and the logo sheet retired. Everything else is the mockup builder's, comments included.
# Batch M2 (23 Dec): viewport-fit=cover, C7's share text on the product pages (site_merge.py), the footer's no-break
# space, the 404's strip line, and m2.css and menu.js after the mockup's stylesheet and script.
#
# (The mockup builder's notes:) Builds the merge mockup: home.html, the 32 product pages (<product>-<color>.html), the four defaults
# (tropos.html and mantle.html in Dust, hemisphere.html in Ice, core.html in Dust), logo-sheet.html, site.css and site.js.
# A static generator does the same: one template per page kind, one loop over 4 pieces x 8 colors.
# Two copies of the same pages: in this folder with file:// pictures (to open from disk, as before), and in site/ with
# relative addresses, the home as index.html, to serve over http with the home at '/' (python3 -m http.server -d site);
# site/img is a folder of links to the site's pictures (and copies of the new ones), site/brand a link to the brand
# files, site/fonts links to each font.
# The home carries live's opening (src/opening-head.js, opening.css, opening-clock.js; the flight and the header's turn
# in site.js), landing on the header's one-colour globe; the pages after it in the same visit turn on the same clock.
# The product pages' color picker is the Swatches picker (e78/b-chips option 3, the owner's pick of 23 Dec): a solid swatch
# of each color over its name, its rules in src/chips.css under the product pages' body class chips-swatches.
# The light switch on the lamp pictures (e78/c-lamps) shows only where SWITCH holds a real lit/unlit pair that passes
# the checks below: the first picture of each of the eight Hemisphere pages, lit, with its unlit twin.
# LIGHT_SWITCH_PREVIEW=1 builds the near pairs (NEAR) into scratch/preview-light-switch/ only.
# New pictures (the unlit twins) live in this folder's img-add/rc/, never in gate/: the pages here read them from there,
# and site/img is a real folder (a link to each of the site's pictures, and a copy of each new one).
#
# Where things come from, and what stops the build:
# - The copy and every specification are parsed from the live site's own pages (the source of e75/text). A field that
#   comes back empty stops the build.
# - Captions and the big spec figures are templates over each page's own specifications (SPEC): no figure is typed here.
#   Every number in a caption or a figure must be in that page's specifications, or the build stops; a caption must
#   not repeat a row of the page's "in brief" table (the table leaves out the rows the captions use).
# - The lit rows (eight Hemispheres, eight Cores) are measured in their renders: each object is found, the names' grid
#   is fitted to them, and an object more than 1% of the width off that grid, or outside the crop, stops the build.
# - A light switch flips between two renders of one lamp from one camera and studio light (SWITCH): twins of different
#   sizes, edges more than half a pixel apart, or paper more than 4 L* apart stop the build; so does a twin in which
#   switching the lamp off adds light (an 8 x 8 px tile brighter by more than 1 L*, beyond 0.01 % of the tiles for noise,
#   or a corner brighter by more than 0.5 L*), measured on the very files the pages show.
# - A new picture in img-add/rc/ with the name of one of the site's pictures stops the build: it never replaces one.
# - Before (python3 src/brand_assets.py): the header's small-cut marks, the spin sheets and the icons, exported by the
#   brand's own code.
import os, re, sys, html, json, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from palette import COLORS, BY, PAPER, NIGHT, LOGO, cr, logo_ink

OUT = HERE                       # this folder: brand/, fonts/, alts.json beside the sources
SITE = CFG['site']               # the C7 site, its pages just built (the copy and specifications are read from them)
RC = SITE + 'img/rc/'
R = '/img/rc/'
# new pictures (the unlit twins): made by site_merge.py into ADD_RC, copied to img/rc/ once the build passes
ADD_RC = CFG['add_rc']
RA = '/img/rc/'
ADDED = sorted(f for f in os.listdir(ADD_RC) if not f.startswith('.') and os.path.isfile(ADD_RC + f))
_clash = sorted(set(ADDED) & set(os.listdir(RC)))
assert not _clash, f'the new pictures {_clash} have the name of a picture the site has: a new picture never replaces one'
I = '/img/'
F = '/fonts/'
FM = '/fonts/'
BR = '/brand/'
ALTS = json.load(open(os.path.join(OUT, 'alts.json')))
for need in ('small/earf-globe-white-64.svg', 'small/earf-globe-black-32.svg', 'spin/earf-globe-white-spin.webp', 'icons/icon-fog-black.svg'):
    assert os.path.exists(os.path.join(OUT, 'brand', need)), f'brand/{need} is missing'
SPIN = json.load(open(os.path.join(OUT, 'brand', 'spin', 'spin.json')))
HOME_HREF = '/'                  # where the logo and the crumbs go home

# the opening's first frame before its sheets arrive: live's own still (frame 0 at 200 px), read by site_merge.py from
# live's home page as the build had it, before C7's pages replaced it
FIRST = CFG['first']
assert FIRST.startswith('data:image/webp;base64,'), "live's opening still is missing"
assert SPIN['frames'] == 40 and SPIN['step'] == 1.5 and 120 % SPIN['frames'] == 0, 'the one-colour spin no longer keeps the colour turn\'s step'

# the addresses: a piece in a color at /<piece>/<color>; where the mockup linked a piece's default page, its default color
DEFAULT = {'tropos': 'dust', 'mantle': 'dust', 'hemisphere': 'ice', 'core': 'dust'}


def U(p, c=None):
    return f'/{p}/{c or DEFAULT[p]}'


def alt(f, fallback):
    v = ALTS.get(f)
    return html.escape(v[0], quote=True) if v else html.escape(fallback, quote=True)


WORDMARK = re.search(r'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 300".*?</svg>',
                     open(SITE + 'index.html', encoding='utf-8').read(), re.S).group(0)

# ---------------------------------------------------------------- copy, parsed from the live pages
def parse(prod, c):
    s = open(f'{SITE}{prod}/{c}.html', encoding='utf-8').read()
    def g(pat):
        m = re.search(pat, s, re.S)
        return m.group(1).strip() if m else ''
    i = s.find('<div class="about-text">')
    about = s[i:s.find('<div class="pair', i)] if i >= 0 else ''
    facts = [f.strip() for f in re.findall(r'<p>(.*?)</p>', about, re.S)]
    specs = s[s.find('id="specs"'):]
    groups = []
    for m in re.finditer(r'<details[^>]*><summary>(.*?)</summary>(.*?)</details>', specs, re.S):
        rows = re.findall(r'<dt>(.*?)</dt><dd>(.*?)</dd>', m.group(2), re.S)
        paras = re.findall(r'<p>(.*?)</p>', m.group(2), re.S)
        groups.append((m.group(1), rows, paras))
    spec = {k: v for _, rows, _ in groups for k, v in rows}
    spec.update({t: paras[0] for t, rows, paras in groups if paras and not rows})  # a group that is one paragraph ("In the box", "Care")
    d = dict(kicker=g(r'<p class="kicker">(.*?)</p>'), name=g(r'<h1>(.*?)</h1>'), line=g(r'<p class="line">(.*?)</p>'),
             size=g(r'<p class="size">(.*?)</p>'), note=g(r'<p class="ask-note">(.*?)</p>'),
             mail=g(r'id="ask" href="(mailto:[^"]*)"'), facts=facts, groups=groups, spec=spec,
             fine=g(r'</div><p class="note">(.*?)</p>'))
    for k in ('kicker', 'name', 'line', 'size', 'note', 'mail', 'fine'):
        assert d[k], f'{prod}/{c}.html: the {k} came back empty (the live page changed shape)'
    assert len(facts) >= 2 and all(facts), f'{prod}/{c}.html: the About facts came back empty'
    assert groups and all(v for v in spec.values()), f'{prod}/{c}.html: a specification came back empty'
    return d


PRODS = ['tropos', 'mantle', 'hemisphere', 'core']
NAME = {'tropos': 'Tropos', 'mantle': 'Mantle', 'hemisphere': 'Hemisphere', 'core': 'Core'}
KIND = {'tropos': 'Horn speaker', 'mantle': 'Turntable', 'hemisphere': 'Pendant', 'core': 'Table lamp'}
# the one data file: every piece's copy and specifications in every color, parsed from the live pages; the templates
# below read only from it (a static generator would keep it and drop the parsing)
DATA = CFG['data']             # (a temporary file: the record is the C7 pages it is parsed from)
json.dump({f'{p}-{d["c"]}': parse(p, d['c']) for p in PRODS for d in COLORS}, open(DATA, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
COPY = {tuple(k.split('-')): v for k, v in json.load(open(DATA, encoding='utf-8')).items()}
for v in COPY.values():
    v['groups'] = [(t, [tuple(r) for r in rows], paras) for t, rows, paras in v['groups']]
CONTACT = open(SITE + 'contact.html', encoding='utf-8').read()
_m = re.search(r'Tell us</[^>]+>\s*<ul[^>]*>(.*?)</ul>', CONTACT, re.S)
TELL = re.findall(r'<li>(.*?)</li>', _m.group(1)) if _m else []
if not TELL:
    TELL = ['Which piece, and in which color', 'How many', 'The country it&rsquo;s going to', 'For trade: your studio or shop']
ABOUT = ('EARF was born out of my appreciation for speaker design and listening bars. I wanted to make something that didn&rsquo;t use traditional '
         'materials like plywood, something that harkened back to the technology I experienced as a kid, like see-through landline phones and Game Boys. '
         'Tropos came first: a horn speaker in see-through cast acrylic. The lamps and the turntable followed, to finish the room. '
         'Every piece comes in the same eight colors and is made to order.')      # (M5) the owner's changes, 24 Dec 05:40
_index = open(SITE + 'index.html', encoding='utf-8').read()
HOME_LEAD = re.search(r'<p class="lead">(.*?)</p>', _index, re.S).group(1).strip()
assert HOME_LEAD, 'the home lead came back empty'
_home_about = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', open(SITE + 'index.html', encoding='utf-8').read())))
assert html.unescape(ABOUT).replace('\u2019', "'") in _home_about.replace('\u2019', "'"), "the owner's About text no longer matches the live home page word for word"

# ---------------------------------------------------------------- numbers, and the checks on them
WORDNUM = {'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5', 'six': '6', 'seven': '7', 'eight': '8',
           'nine': '9', 'ten': '10', 'twenty-four': '24'}


def plain(t):
    return html.unescape(re.sub(r'<[^>]+>', ' ', t)).replace('\xa0', ' ')


def numbers(t):
    t = plain(t).lower()
    out = set(re.findall(r'\d+(?:\.\d+)?', t))
    out |= {n for w, n in WORDNUM.items() if re.search(r'\b' + w + r'\b', t)}
    return out


def allowed(cp):
    """Every number a page may print: its specifications, its copy."""
    t = ' '.join([cp['kicker'], cp['line'], cp['size'], cp['fine']] + cp['facts'] + list(cp['spec'].values()))
    return numbers(t)


CHECKED = []


def check(where, text, cp):
    assert not re.search(r'&[A-Za-z]+(?![A-Za-z;])|&#?\w*$', text), f'{where}: a broken entity in "{text}"'
    bad = numbers(text) - allowed(cp)
    assert not bad, f'{where}: {sorted(bad)} in "{plain(text)}" is not in its specifications'
    CHECKED.append(where)
    return text


def num(t, unit):
    """The figure before `unit` in a specification: '51', '165', '14.4'; or a number written as a word ('five')."""
    p = plain(t)
    m = re.search(r'([\d.]+)\s*' + re.escape(unit) + r'\b', p)
    if m:
        return m.group(1)
    w = re.search(r'\b(' + '|'.join(WORDNUM) + r')\s+' + re.escape(unit), p.lower())
    assert w, f'no figure in {unit} in "{p}"'
    return WORDNUM[w.group(1)]


KEEP_CASE = ('Rega', 'Ortofon', 'Hypex', 'FaitalPRO', 'Neo', 'B&amp;C', 'SVT', 'RCA', 'XLR', 'USB')


def lc(s):
    """A specification set after a label: its first letter lower, unless it begins a name."""
    return s if s.startswith(KEEP_CASE) or (len(s) > 1 and s[1].isupper()) else s[0].lower() + s[1:]


def uc(s):
    return s[0].upper() + s[1:]


def end(s):
    return s if s.rstrip().endswith(('.', '!', '?')) else s + '.'


def lm(prod, c):
    return num(COPY[(prod, c)]['spec']['Output'], 'lm')


def out_of(s, cname):
    """'About 51 lm out of the ball in this color' -> 'Out of the ball in Dust'."""
    t = re.sub(r'^About [\d.]+(&nbsp;|\s)lm ', '', s['Output'])
    assert t != s['Output'] and 'this color' in t, s['Output']
    return uc(t.replace('this color', cname))


# ---------------------------------------------------------------- captions: templates over each page's specifications
# Each returns (text, the specification keys it uses). The keys it uses leave that page's "in brief" table.
def cap_hero(prod, s, d):
    if prod == 'tropos':
        return 'With a pair: ' + end(lc(s['With a pair'])), ['With a pair']
    if prod == 'mantle':
        return end(s['Power']), ['Power']
    if prod == 'hemisphere':
        return 'The cord: ' + end(s['Cord']), ['Cord']
    return 'In the box: ' + end(lc(s['In the box'])), ['In the box']


def cap_cover(s):            # Mantle's cover, without its outside sizes
    body = s['Cover'].split(': ', 2)[-1]                     # '0.1 in (3 mm) cast acrylic, 17.6 x ... in (...), about 2.4 lb (1.1 kg). It rests ...'
    parts = body.split(', ')
    keep = [p for p in parts if ' x ' not in p]
    return 'The cover: ' + end(', '.join(keep))


def cap_balls(s):
    ball = re.match(r'(.+?) ball,', s['Size'])
    assert ball and 'sold separately' in s['Balls'], (s['Size'], s['Balls'])
    return f'Balls are sold separately; each is {ball.group(1)} across.'


def two(s, sep=', '):
    return sep.join(s.split(sep)[:2])


FIGS = {
    'tropos': lambda s, d: [(num(s['Size'], 'in'), 'in', two(s['Size'])), (num(s['Weight'], 'lb'), 'lb', s['Weight']),
                            (num(s['Loudness'], 'dB'), 'dB', s['Loudness']), (num(s['Bass'], 'Hz'), 'Hz', s['Bass'])],
    'mantle': lambda s, d: [(num(s['Size'], 'in'), 'in', two(s['Size'])),
                            ('/'.join(re.findall(r'\d+', plain(s['Speeds']).split('rpm')[0])), 'rpm', s['Speeds']),
                            (num(s['Weight'], 'lb'), 'lb', s['Weight']), (num(s['Platter'], 'in'), 'in', 'The platter: ' + lc(s['Platter']))],
    'hemisphere': lambda s, d: [(num(s['Output'], 'lm'), 'lm', out_of(s, d['name'])), (num(s['On the table'], 'lux'), 'lux', s['On the table']),
                                (s['CRI'], 'CRI', 'Color temperature ' + s['Color temperature']),
                                (num(s['Power'], 'W'), 'W', s['Power'] + '; ' + lc(s['Dimming']) + ' dimming')],
    'core': lambda s, d: [(num(s['Output'], 'lm'), 'lm', out_of(s, d['name']) + ': ' + lc(s['Use'])), (num(s['Runtime'], 'hours'), 'h', s['Runtime']),
                          (num(s['Cells'], 'Wh'), 'Wh', s['Cells']),
                          (re.search(r'([\d.]+)&nbsp;in \([\d.]+&nbsp;mm\) tall', s['Size']).group(1), 'in', ', '.join(s['Size'].split(', ')[1:]))],
}
FIG_KEYS = {'tropos': ['Size', 'Weight', 'Loudness', 'Bass'], 'mantle': ['Size', 'Speeds', 'Weight', 'Platter'],
            'hemisphere': ['Output', 'On the table', 'CRI', 'Color temperature', 'Power', 'Dimming'],
            'core': ['Output', 'Use', 'Runtime', 'Cells', 'Size']}
BRIEF = {'tropos': ['Acrylic', 'Woofer', 'Horn driver', 'Amplifier', 'Inputs', 'Power'],
         'mantle': ['Drive', 'Arm', 'Cartridge', 'Phono stage', 'Outputs', 'Base'],
         'hemisphere': ['Shade', 'Size', 'Cap', 'Drop', 'Weight', 'Canopy'],
         'core': ['Ball', 'Base', 'Control', 'Color temperature', 'In the box']}

# ---------------------------------------------------------------- the eight lit pieces, measured in their renders
ROWS = {  # hint: the first object's centre and the spacing (fractions of the width), checked and refined by measure_row;
          # win: the window shown (top, height in image px), desktop (8 across) and phone (two rows of four)
    'hemisphere': dict(src='hemisphere-row.webp', hint=(0.0813, 0.1195), band='#231e1c', win=(100, 460), win4=(40, 560),
                       alt='Eight Hemispheres in a row, lit, one in each color, in the order of the names on them.'),
    'core': dict(src='core-row.webp', hint=(0.1172, 0.1093), band='#1b1b1b', win=(150, 410), win4=(120, 500),
                 alt='Eight Cores in a row, lit, one in each color, in the order of the names on them.'),
}


def measure_row(r):
    im = Image.open(RC + r['src']).convert('RGB')
    a = np.asarray(im).astype(float)
    h, w, _ = a.shape
    bg = np.array([int(r['band'][i:i + 2], 16) for i in (1, 3, 5)], float)
    dist = np.sqrt(((a - bg) ** 2).sum(axis=2))
    col = np.percentile(dist, 99, axis=0)
    first, step = r['hint']
    cs, tops, bots = [], [], []
    for k in range(8):
        c = first + k * step
        x0, x1 = int((c - step / 2) * w), int((c + step / 2) * w)
        seg = col[x0:x1]
        xs = np.nonzero(seg > 0.5 * seg.max())[0]
        runs, s0, p = [], xs[0], xs[0]
        for x in xs[1:]:
            if x != p + 1:
                runs.append((s0, p)); s0 = x
            p = x
        runs.append((s0, p))
        a0, a1 = max(runs, key=lambda q: q[1] - q[0])
        cs.append((x0 + (a0 + a1) / 2) / w)
        lit = dist[:, x0 + a0:x0 + a1 + 1].max(axis=1) > 0.5 * seg.max()     # the rows where its lit part is
        ys = np.nonzero(lit)[0]
        tops.append(ys.min()); bots.append(ys.max())
    k = np.arange(8)
    step_f, first_f = np.polyfit(k, cs, 1)
    resid = np.abs(np.array(cs) - (first_f + step_f * k))
    assert resid.max() < 0.01, f'{r["src"]}: an object is {resid.max():.3f} of the width off an even grid'
    assert abs(first_f - first) < 0.01 and abs(step_f - step) < 0.01, f'{r["src"]}: the objects moved ({first_f:.4f}, {step_f:.4f})'
    for (y0, hgt), tag in ((r['win'], 'desktop'), (r['win4'], 'phone')):
        assert y0 <= min(tops) and max(bots) <= y0 + hgt * 0.8, f'{r["src"]}: the lit objects ({min(tops)}-{max(bots)}) leave the {tag} crop'
    return dict(first=float(first_f), step=float(step_f), w=w, h=h, resid=float(resid.max()), lit=(int(min(tops)), int(max(bots))))


MEASURED = {p: measure_row(r) for p, r in ROWS.items()}

# ---------------------------------------------------------------- shared pieces
def tokens_css():
    out = []
    for d in COLORS:
        ink, _ = logo_ink(d['wash'])
        out.append(f'[data-c="{d["c"]}"] {{ --wash: {d["wash"]}; --ink: {d["ink"]}; --deep: {d["deep"]}; --on-deep: {d["on_deep"]}; '
                   f'--pale: {d["pale"]}; --on-pale: {d["on_pale"]}; --blk: {d["blk"]}; --blk-ink: {d["blk_ink"]}; '
                   f'--btn: {d["btn"]}; --btn-ink: {d["btn_ink"]}; --hi: {d["hi"]}; --logo: var(--{ink}); }}')
    return '\n'.join(out)


def ink_of(c):
    return logo_ink(BY[c]['wash'])[0]


def icon(c, cls='ic'):
    return f'<img class="{cls}" src="{BR}icons/icon-{c}-{ink_of(c)}.svg" alt="" width="20" height="20">'


def mark(ground, phone=False):
    """The logo for a ground. On a color's wash: the brand's one-ink discs (the small cut for the header's size: up to 64 px
    for 36 px, up to 32 px for 30 px) and the wordmark in the same ink, chosen by contrast, with the black spin's frames
    in that ink ready for the turn. On the neutral grounds: the color (acrylic) globe; the wordmark ink on paper, white on night."""
    if ground in ('paper', 'night'):
        cls = 'ink-black' if ground == 'paper' else 'ink-white'
        return f'<a class="brand {cls} still" href="{HOME_HREF}" aria-label="EARF, home"><span class="globe" aria-hidden="true"></span>{WORDMARK}</a>'
    ink = ink_of(ground)
    if phone:   # the contact sheet's phone column: the 30 px cut, whatever the sheet's width
        pic = f'<img src="{BR}small/earf-globe-{ink}-32.svg" width="30" height="30" alt="">'
    else:
        pic = (f'<picture><source media="(max-width: 900px)" srcset="{BR}small/earf-globe-{ink}-32.svg">'
               f'<img src="{BR}small/earf-globe-{ink}-64.svg" width="36" height="36" alt=""></picture>')
    return (f'<a class="brand ink-{ink}" href="{HOME_HREF}" aria-label="EARF, home">'
            f'<span class="mark" aria-hidden="true">{pic}<span class="spin"></span></span>{WORDMARK}</a>')


def links(c=None):
    if c:
        return [(U(p, c), NAME[p], KIND[p]) for p in PRODS]
    return [(U(p), NAME[p], KIND[p]) for p in PRODS]


def header(ground, current=None, c=None, phone=False, cls=''):
    items = links(c) + [('#contact', 'Contact', '')]
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if t == current else ""}>{t}</a>' for h, t, _ in items)
    menu = ''.join(f'<a href="{h}">{t}<small>{s}</small></a>' for h, t, s in items)
    dc = f' data-c="{ground}"' if ground not in ('paper', 'night') else ''
    tone = 't-wash' if dc else f't-{ground}'
    return (f'<header class="top {tone} {cls}"{dc}>{mark(ground, phone)}<nav class="nav main" aria-label="Main">{nav}</nav>'
            f'<details class="menu"><summary>Menu</summary><nav aria-label="Main">{menu}</nav></details></header>')


def footer(c=None):
    nav = ''.join(f'<a href="{h}">{t}</a>' for h, t, _ in links(c)) + '<a href="#contact">Contact</a>'
    bar = ''.join(f'<i data-c="{d["c"]}"></i>' for d in COLORS)
    return (f'<footer class="foot t-night">{mark("night")}<nav class="nav" aria-label="Footer">{nav}</nav>'
            f'<div class="foot-small cap"><span>Designed in San Francisco. &copy; 2026 EARF</span><span>Pictures are renders. Nothing is built&nbsp;yet.</span></div></footer>\n'
            f'<div class="colorbar" aria-hidden="true">{bar}</div>')


def rc_file(f):
    """The file behind a picture's name: a new picture from img-add/rc/, else the site's own (never both: see ADDED)."""
    return ADD_RC + f if f in ADDED else RC + f


def rc_url(f):
    """A picture's address in the pages being written: img-add/rc/ here (RA) for a new one, else the site's (R); in
    site/ both are img/rc/."""
    return (RA if f in ADDED else R) + f


def fig(src, alt_text, cap=None, cls='', w=None, h=None, lazy=True, ar=None, pos=None, pos_m=None, ar_m=None, srcset=None, sizes=None, sw=None, extra=None, ph=False):
    a = f' width="{w}" height="{h}"' if w else ''
    ld = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    if ph:         # (M10) a picture that can be in view with the colour chips: its ground and blur under it, and marked
        cls = f'{cls} ph'.strip()                  # for the head script, which loads it at once on a chip arrival
        extra = f'{extra};{ph_extra(src)}' if extra else ph_extra(src)
        ld += ' data-near'
    st = ';'.join(f'{k}:{v}' for k, v in (('--ar', ar), ('--pos', pos), ('--pos-m', pos_m), ('--ar-m', ar_m)) if v)
    if extra:      # (M7) appended custom properties (the first picture's ground and blur)
        st = f'{st};{extra}' if st else extra
    st = f' style="{st}"' if st else ''
    ss = f' srcset="{srcset}" sizes="{sizes}"' if srcset else ''
    fn = f'<figcaption class="fn">{cap}</figcaption>' if cap else ''
    if not sw:
        return f'<figure class="fig {cls}"{st}><img src="{rc_url(src)}"{ss}{a} alt="{alt_text}"{ld}>{fn}</figure>'
    # the light switch (SWITCH below): the figure names its twin render; site.js fetches it after the page has loaded
    # (or at the first press) and lays it over this one once it has decoded. The button is hidden until site.js runs,
    # so without scripts the picture just stands as approved
    p = SWITCH[src]
    on = p['shown'] == 'on'
    twin = f' data-twin="{rc_url(p["twin"])}" data-twin-alt="{p["twin_alt"]}"'
    btn = (f'<button type="button" class="light" aria-pressed="{"true" if on else "false"}" hidden>'
           f'<span class="light-name">{p["label"]}</span><span class="light-track" aria-hidden="true"></span>'
           f'<span class="light-state" aria-hidden="true"><span class="w-on">On</span><span class="w-off">Off</span></span></button>')
    where = {'hang': ' sw-hang', 'top': ' sw-top-m'}[p['phone']]
    return (f'<figure class="fig sw{where} {cls}"{st}{twin}><img src="{rc_url(src)}"{ss}{a} alt="{alt_text}"{ld} data-light="{p["shown"]}">'
            f'{btn}{fn}</figure>')


# THE LIGHT SWITCH (the owner, 23 Dec: "I wonder if we should have an on/off switch on the lamp images"). A switch
# flips between two real renders of the same lamp from the same camera, framing and studio light, so that only the lamp
# changes: the lit picture's own recipe plus LIGHTS_OFF=1. Never a lit render darkened, never a composite. A cross-fade
# that also changes the room light and white balance fails the same-exposure rule (the record, 23 Dec 15:40).
# SWITCH HOLDS THE EIGHT HEMISPHERE PAIRS: each color page's first picture (hemisphere-<tint>.webp, lit) and its unlit
# twin (hemisphere-<tint>-unlit.webp, in img-add/rc/), made from the lane's unlit master by the site's own post step
# (LANCZOS to 1200 wide, grain from rng(7) at sigma 2, WebP q90 m6: the step that gives each live lit file byte for byte
# from its master), so the grain is the same in both. A pair goes in SWITCH as in NEAR (the page's picture as the key;
# its twin's name; the state the page opens in; the button's word; where the button goes on a phone; the twin's alt
# text), the twin's file in img-add/rc/; the checks below then decide, and a pair that fails stops the build.
# The live Hemisphere "Lit" pictures are final-cord's -direct masters, not its DCAM heroes (mean difference to the live
# file 0.95 / 1.01 / 1.02 levels for Ember / Ice / Dust, against 25.9 / 26.3 / 28.1 for the heroes): DOMECAM
# ((0, -1.04, 0.55), (0, 0, 0.55), 90 mm) under the NH set at 4000 K, 128 samples (Ember 3x). Each twin is its -direct
# line in final-cord/run.sh plus LIGHTS_OFF=1, which zeros only the 24 LEDs, all else unchanged (the lamps lane rendered
# all eight on r32-lamps-final on 23 Dec, Ember 1cca3a5c9e to Smoke 0b50fd736d, as
# renders/2026-12-23/barkhorn/lamp-site/unlit/hemisphere-<tint>-direct-unlit.png).
SWITCH = {        # the real pairs; the checks below decide
    'hemisphere-ember.webp': dict(shown='on', twin='hemisphere-ember-unlit.webp', label='Light', phone='top',
                                  twin_alt='Hemisphere in Ember, switched off.'),
    'hemisphere-dust.webp': dict(shown='on', twin='hemisphere-dust-unlit.webp', label='Light', phone='top',
                                 twin_alt='Hemisphere in Dust, switched off.'),
    'hemisphere-acid.webp': dict(shown='on', twin='hemisphere-acid-unlit.webp', label='Light', phone='top',
                                 twin_alt='Hemisphere in Acid, switched off.'),
    'hemisphere-poison.webp': dict(shown='on', twin='hemisphere-poison-unlit.webp', label='Light', phone='top',
                                   twin_alt='Hemisphere in Poison, switched off.'),
    'hemisphere-ice.webp': dict(shown='on', twin='hemisphere-ice-unlit.webp', label='Light', phone='top',
                                twin_alt='Hemisphere in Ice, switched off.'),
    'hemisphere-haze.webp': dict(shown='on', twin='hemisphere-haze-unlit.webp', label='Light', phone='top',
                                 twin_alt='Hemisphere in Haze, switched off.'),
    'hemisphere-fog.webp': dict(shown='on', twin='hemisphere-fog-unlit.webp', label='Light', phone='top',
                                twin_alt='Hemisphere in Fog, switched off.'),
    'hemisphere-smoke.webp': dict(shown='on', twin='hemisphere-smoke-unlit.webp', label='Light', phone='top',
                                  twin_alt='Hemisphere in Smoke, switched off.'),
    # (M3) the eight Cores' first pictures, lit, and their unlit twins (the owner, 24 Dec)
    'core-ember.webp': dict(shown='on', twin='core-ember-unlit.webp', label='Light', phone='hang', twin_alt='Core in Ember, switched off.'),
    'core-dust.webp': dict(shown='on', twin='core-dust-unlit.webp', label='Light', phone='hang', twin_alt='Core in Dust, switched off.'),
    'core-acid.webp': dict(shown='on', twin='core-acid-unlit.webp', label='Light', phone='hang', twin_alt='Core in Acid, switched off.'),
    'core-poison.webp': dict(shown='on', twin='core-poison-unlit.webp', label='Light', phone='hang', twin_alt='Core in Poison, switched off.'),
    'core-ice.webp': dict(shown='on', twin='core-ice-unlit.webp', label='Light', phone='hang', twin_alt='Core in Ice, switched off.'),
    'core-haze.webp': dict(shown='on', twin='core-haze-unlit.webp', label='Light', phone='hang', twin_alt='Core in Haze, switched off.'),
    'core-fog.webp': dict(shown='on', twin='core-fog-unlit.webp', label='Light', phone='hang', twin_alt='Core in Fog, switched off.'),
    'core-smoke.webp': dict(shown='on', twin='core-smoke-unlit.webp', label='Light', phone='hang', twin_alt='Core in Smoke, switched off.'),
}


def lines_up(a_file, b_file):
    """The two renders' edges, phase-correlated: the shift between them in px (the build stops over 0.5 px)."""
    def edges(f):
        L = np.asarray(Image.open(rc_file(f)).convert('L'), dtype=float)
        gx = np.zeros_like(L); gy = np.zeros_like(L)
        gx[:, 1:-1] = L[:, 2:] - L[:, :-2]; gy[1:-1] = L[2:] - L[:-2]
        return np.hypot(gx, gy)
    A, B = edges(a_file), edges(b_file)
    assert A.shape == B.shape, f'{a_file} and {b_file} differ in size: no switch between them'
    win = np.hanning(A.shape[0])[:, None] * np.hanning(A.shape[1])[None, :]
    X = np.fft.fft2(B * win) * np.conj(np.fft.fft2(A * win))
    r = np.fft.ifft2(X / (np.abs(X) + 1e-9)).real
    py, px = np.unravel_index(np.argmax(r), r.shape)
    dy = py - r.shape[0] if py > r.shape[0] / 2 else py
    dx = px - r.shape[1] if px > r.shape[1] / 2 else px
    return dx, dy


def paper_L(f):
    """L* of the paper in the frame's two top corners (8 % squares): the studio's light, where the lamp adds least."""
    a = np.asarray(Image.open(rc_file(f)).convert('RGB'), dtype=float) / 255
    Y = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4) @ np.array([0.2126, 0.7152, 0.0722])
    k = int(0.08 * min(Y.shape))
    return [116 * np.cbrt(y) - 16 if y > 0.008856 else 903.3 * y for y in (np.median(Y[:k, :k]), np.median(Y[:k, -k:]))]


OFF_TILE, OFF_TILES, OFF_CORNER = 1.0, 0.0001, 0.5   # L* a tile may rise; the share of tiles allowed to (noise); a corner


def off_check(lit_f, unlit_f, b=8):
    """Switching a lamp off can only remove light. Relative luminance Y (linear sRGB: 0.2126 R + 0.7152 G + 0.0722 B), so
    a channel that the renderer's view transform squeezed under a saturated glow (the red under Ice's blue) is not read
    as light added: averaged over b x b px tiles and turned into L*, unlit against lit; and the mean L* (from the mean Y)
    of each corner square, 1/8 of the frame's height and width. Returns the share of tiles that rise more than 1 L*,
    the largest rise, and the corners' L* (lit, unlit)."""
    def lum(f):
        a = np.asarray(Image.open(rc_file(f)).convert('RGB'), dtype=float) / 255
        return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4) @ np.array([0.2126, 0.7152, 0.0722])
    Ls = lambda y: np.where(y > 216 / 24389, 116 * np.cbrt(y) - 16, y * 24389 / 27)
    yl, yo = lum(lit_f), lum(unlit_f)
    assert yl.shape == yo.shape, f'{lit_f} and {unlit_f} differ in size: no switch between them'
    h, w = yl.shape
    h2, w2 = h - h % b, w - w % b
    tiles = lambda y: y[:h2, :w2].reshape(h2 // b, b, w2 // b, b).mean(axis=(1, 3))
    d = Ls(tiles(yo)) - Ls(tiles(yl))
    sq = {'TL': (0, h // 8, 0, w // 8), 'TR': (0, h // 8, w - w // 8, w), 'BL': (h - h // 8, h, 0, w // 8), 'BR': (h - h // 8, h, w - w // 8, w)}
    corners = {k: (float(Ls(yl[y0:y1, x0:x1].mean())), float(Ls(yo[y0:y1, x0:x1].mean()))) for k, (y0, y1, x0, x1) in sq.items()}
    return dict(up=float((d > OFF_TILE).mean()), max_rise=float(d.max()), corners=corners)


SWITCH_CHECKED, SWITCH_LOG = [], []
for _f, _p in SWITCH.items():
    _dx, _dy = lines_up(_f, _p['twin'])
    assert abs(_dx) <= 0.5 and abs(_dy) <= 0.5, f'{_f} and {_p["twin"]} are {_dx}, {_dy} px apart: no switch between them'
    _d = max(abs(u - v) for u, v in zip(paper_L(_f), paper_L(_p['twin'])))
    _lit, _unlit = (_f, _p['twin']) if _p['shown'] == 'on' else (_p['twin'], _f)
    _o = off_check(_lit, _unlit)
    _up_corners = [k for k, (l_, u_) in _o['corners'].items() if u_ > l_ + OFF_CORNER]
    SWITCH_LOG.append(f'switch {_lit} (lit) / {_unlit} (unlit): shift {_dx}, {_dy} px; top-corner paper {_d:.1f} L* apart; '
          f'8x8 tiles up more than 1 L*: {100 * _o["up"]:.3f} %, largest rise {_o["max_rise"]:.2f} L*; corners lit/unlit L* '
          + ', '.join(f'{k} {l_:.1f}/{u_:.1f}' for k, (l_, u_) in _o['corners'].items()))
    if True:
        assert _d <= 4, f'{_f} and {_p["twin"]}: the paper differs by {_d:.1f} L*, another studio light: no switch between them'
        assert _o['up'] <= OFF_TILES, (f'{_unlit} is brighter than {_lit} in {100 * _o["up"]:.3f} % of its 8x8 tiles (more than 1 L*, '
                                       f'up to {_o["max_rise"]:.1f}): switching a lamp off only removes light, so no switch between them')
        assert not _up_corners, (f'{_unlit} is brighter than {_lit} at the corners {_up_corners} (more than {OFF_CORNER} L*): '
                                 'another studio light, so no switch between them')
    SWITCH_CHECKED.append(_f)


def habitat_srcset(key):
    return f'{R}{key}-habitat-600.webp 600w, {R}{key}-habitat.webp 1200w'


# where the speaker stands in each habitat (measured): the focal point for crops narrower than 4:5
HAB_POS = {'red': '50% 60%', 'orange': '50% 52%', 'amber': '50% 55%', 'green': '50% 58%', 'blue': '50% 58%',
           'violet': '50% 62%', 'ice': '50% 72%', 'black': '50% 60%'}


def page(title, desc, body, cls='', head='', pre_head='', pre_body='', path='/', wash=None):
    """pre_head goes in <head> before the stylesheet (the opening's choice and its rules); pre_body first in <body>,
    before the skip link (the opening's ground, its globe and their clock), in live's order."""
    desc = CFG['desc'](path, desc)                  # (M2) a product page's share text is C7's
    # (M7) a product page's first paint held until the opener is parsed. (M7b: no html background line: it hid Safari's
    # top-bar tint and showed a wash band under the footer on a page shorter than the window)
    cv = '\n<link rel="expect" href="#about-h" blocking="render">' if wash else ''
    # (M9) the 'Page already revealed' rejection can come before the head script below is parsed (a slow line, the pointer
    # moving as the switch commits): its listener stands alone, (M10) the very first thing in the head
    top = ('\n<script>addEventListener("unhandledrejection",function(e){var r=e.reason;'
           'if(r&&r.name==="InvalidStateError"&&/Page already revealed$/.test(r.message||""))e.preventDefault()})</script>') if wash else ''
    # (M8, M8b) the short fade between two colors of one piece (the owner, 24 Dec 20:27): only the product pages opt in to a
    # cross-document view transition (never under reduced motion). It runs only when a colour chip is activated (a plain
    # click, tap or Enter) and leads to another colour of the same piece; everything else, back and forward included, is
    # the plain switch. Decided before the first render (the head), on both sides: pageswap on the old page, pagereveal on
    # the new one. (M8d) every transition's promises get a no-op handler, so a skipped or aborted one rejects quietly; when
    # the new page's HTML stalls (about 4 s), Chromium drops its fade and rejects it before pagereveal can quiet it: only
    # that rejection is kept quiet.
    # (M9, the gate of 25 Dec) the reader keeps their place: the old page is left as it is (no move), and only records, at
    # pageswap, where the chips stood in the window (sessionStorage, with the two addresses and the time). The new page, at
    # pagereveal (before its first frame), scrolls so the chips stand at that same height: with the fade or without it
    # (reduced motion, a fade Chromium dropped, a skipped one), so the landing is the same every time. The record is used
    # once and cleared at every reveal, at a restore from the back/forward cache, and on any other navigation, so a stopped
    # switch never applies later; back, forward and reload keep the browser's own scroll. Until the page has loaded and its
    # fonts are in, the chips are held there (scroll anchoring off for that time, its correction made before paint), and
    # a page revealed before its end is parsed is given the height to scroll to; the reader's first wheel, touch, key or
    # press ends the hold. While the fade runs, Chromium sends every press to <html>: the first press skips the fade and is
    # passed on as the browser would have done it: to the deepest element under it (a link, button, summary, label...),
    # with its modifier keys and button (a middle or modified click on a link opens it as the browser does), focus moved as
    # a press moves it, a touch that misses by a few pixels given to the nearest control under its contact area, and a
    # press that went down during the fade and comes up after it still delivered; nothing is activated twice
    # (M10, the gate of 25 Dec) a touch in the fade is re-aimed only as Chromium's own touch adjustment would aim it (Blink's
    # touch_adjustment.cc, ported as ta(): the touch rect, the list of what it hits front to back down to the first box that
    # holds it, text boxes included, the innermost responders, whole-pixel boxes and Blink's score), and only in Chromium;
    # where Chromium's hidden pixel snapping could tip it (two controls within 0.03 of each other, or the aimed point on a
    # target's last pixels) the press does nothing rather than guess. Focus goes where the press would have put it, its
    # ring held back until a key is pressed, as after a press. On a chip arrival only, decided here before the body is
    # parsed, the first paint also waits for the About rows (expect #specs-h: on a slow line the kept place is not drawn
    # half-built), the pictures that can be in view with the chips (data-near) load at once and decode with the page, and the
    # fade waits at its start (the new page not yet shown) until those in view, and their blurs, have decoded, 150 ms at
    # most. A second
    # press on the colour just chosen, within 600 ms, does nothing; the hold lets go on any scroll it did not make; a
    # click on the old page that is not on a link leaves a pending switch alone; when the switch cannot be recorded
    # (storage refused) the fade is skipped and the page opens at its top
    # A press that reaches the new page before its reveal (Chromium sends it there, to <html>, before the page is laid out)
    # is held and passed on at the reveal, at the reader's place, as the browser would have done it; one that lands
    # between pageswap and the new page being ready is not delivered to any page by Chromium (seen with listeners at
    # document start on both pages): nothing the page can do
    if wash:
        cv += ('\n<style>@view-transition{navigation:auto}@media (prefers-reduced-motion:reduce){@view-transition{navigation:none}}</style>'
               '\n<script>(function(){var c=null,bf=0,P=location.pathname,D=document.documentElement,K="earf-keep",'
               'CH=!!(navigator.userAgentData&&navigator.userAgentData.brands&&navigator.userAgentData.brands.some(function(b){return /Chromium/.test(b.brand)}));'
               'function nop(){}'
               'function same(f,to){var a=(f||"").split("/"),b=(to||"").split("/");return a.length===3&&b.length===3&&a[1]===b[1]&&f!==to}'
               'function hush(t){try{t.ready["catch"](nop);t.finished["catch"](nop);t.updateCallbackDone["catch"](nop)}catch(x){}}'
               'function ss(){try{return sessionStorage}catch(x){return null}}'
               'function drop(){try{ss().removeItem(K)}catch(x){}}'
               'function rec(){try{return JSON.parse(ss().getItem(K))}catch(x){return null}}'
               'function fresh(r,f){return !!r&&r.p===P&&r.f===f&&Math.abs(Date.now()-r.t)<1e4}'
               'var Q="a[href],button,summary,label,input,select,textarea,[tabindex]:not([tabindex=\'-1\'])",F="a[href],button,summary,input,select,textarea,[tabindex],[contenteditable]",R1=0,PB=null,PE=["pointerdown","mousedown","pointerup","mouseup","click","auxclick"];'
               'function act(l){return l&&l.closest?l.closest(Q):null}'
               'function fv(o){o.focus({preventScroll:true,focusVisible:false});function k(e){removeEventListener("keydown",k,true);if(document.activeElement===o){o.blur();o.focus({preventScroll:true,focusVisible:true})}}addEventListener("keydown",k,true)}'
               'function foc(l){var o=l&&l.closest?l.closest(F):null,v=document.activeElement;if(o)fv(o);else if(v&&v!==document.body&&v.blur)v.blur()}'
               'function fire(l,g,x,y){l.dispatchEvent(new MouseEvent(g.type==="auxclick"&&g.button===1&&l.closest("a[href]")?"click":g.type,{bubbles:true,cancelable:true,composed:true,view:window,detail:g.detail,screenX:g.screenX,screenY:g.screenY,clientX:x,clientY:y,ctrlKey:g.ctrlKey,shiftKey:g.shiftKey,altKey:g.altKey,metaKey:g.metaKey,button:g.button,buttons:g.buttons}))}'
               'function pre(e){if(R1)return;e.stopImmediatePropagation();e.preventDefault();if(e.type==="pointerdown")PB={x:e.clientX,y:e.clientY,w:e.width,h:e.height,u:e.pointerType==="touch",g:null};else if((e.type==="click"||e.type==="auxclick")&&PB&&!(e.type==="auxclick"&&e.button===2))PB.g=e}'
               '(function(){try{var N=navigation.activation,ty=N&&N.navigationType;if(!(ty==="push"||ty==="replace")||!fresh(rec(),new URL(N.from.url).pathname))return;'
               'var lk=document.createElement("link");lk.rel="expect";lk.href="#specs-h";lk.setAttribute("blocking","render");document.head.appendChild(lk);'
               'function go(n){var L=n.matches&&n.matches("img[data-near]")?[n]:n.querySelectorAll?n.querySelectorAll("img[data-near]"):[],i;for(i=0;i<L.length;i++){L[i].loading="eager";L[i].decoding="sync"}}'
               'var mo=new MutationObserver(function(ms){for(var i=0;i<ms.length;i++)for(var j=0;j<ms[i].addedNodes.length;j++)if(ms[i].addedNodes[j].nodeType===1)go(ms[i].addedNodes[j])});'
               'mo.observe(D,{childList:true,subtree:true});document.addEventListener("DOMContentLoaded",function(){mo.disconnect();go(document)});'
               'PE.forEach(function(v){addEventListener(v,pre,true)})}catch(x){}})();'
               'document.addEventListener("click",function(e){var a=e.target&&e.target.closest?e.target.closest("a[href]"):null;if(!a)return;'
               'c=a.closest("nav.chips")&&!e.button&&!(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)?{t:Date.now(),h:a.pathname}:null},true);'
               'addEventListener("pageshow",function(e){if(e.persisted){bf=1;c=null;drop()}});'
               'addEventListener("pageswap",function(e){var t=e.viewTransition;if(t)hush(t);var k=c;c=null;var A=e.activation,to=k&&k.h;'
               'try{if(A&&A.navigationType==="traverse")k=null;else if(A&&A.entry&&A.entry.url)to=new URL(A.entry.url).pathname}catch(x){}'
               'if(!k||Date.now()-k.t>1e4||to!==k.h||!same(P,to)){drop();if(t)t.skipTransition();return}'
               'var n=document.querySelector("nav.chips");try{ss().setItem(K,JSON.stringify({f:P,p:to,t:Date.now(),c:n.getBoundingClientRect().top}))}catch(x){drop();if(t)t.skipTransition()}});'
               'function keep(c){var n=document.querySelector("nav.chips");if(!n)return;var H=1,o=null,ex=0,I=["wheel","touchstart","keydown","pointerdown"],'
               'y=Math.round((n.getBoundingClientRect().top+scrollY-c)*64)/64;if(y<=0)return;'
               'function cl(){if(!D.getAttribute("style"))D.removeAttribute("style")}'
               'if(y>D.scrollHeight-D.clientHeight&&document.readyState==="loading"){D.style.minHeight=y+D.clientHeight+"px";document.addEventListener("DOMContentLoaded",function(){D.style.minHeight="";cl()})}'
               'function sto(v){scrollTo({top:v,left:0,behavior:"instant"});ex=scrollY}'
               'function pin(){if(!H)return;var d=Math.round((n.getBoundingClientRect().top-c)*64)/64;if(d<-.1||d>.1)sto(scrollY+d)}'
               'function sc(){if(H&&Math.abs(scrollY-ex)>.5)rel()}'
               'function rel(){if(!H)return;H=0;D.style.overflowAnchor="";cl();if(o)o.disconnect();removeEventListener("scroll",sc,true);I.forEach(function(v){removeEventListener(v,rel,true)})}'
               'function late(){pin();(document.fonts?document.fonts.ready:Promise.resolve()).then(function(){pin();rel()},rel)}'
               'D.style.overflowAnchor="none";sto(y);addEventListener("scroll",sc,true);I.forEach(function(v){addEventListener(v,rel,{capture:true,passive:true})});'
               'try{o=new ResizeObserver(pin);o.observe(D)}catch(x){}if(document.readyState==="complete")late();else addEventListener("load",late)}'
               'function dbl(){var t0=Date.now();function g(e){if(Date.now()-t0>600){removeEventListener("click",g,true);return}var a=e.target&&e.target.closest?e.target.closest("nav.chips a[aria-current]"):null;'
               'if(a&&!e.button&&!(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)){e.preventDefault();e.stopImmediatePropagation()}}addEventListener("click",g,true)}'
               'function hold(t){var W=[],i,b,im=document.images;for(i=0;i<im.length;i++){b=im[i].getBoundingClientRect();if(b.width&&b.height&&b.bottom>0&&b.top<innerHeight&&b.right>0&&b.left<innerWidth&&!/\\.svg([?#]|$)/.test(im[i].currentSrc||im[i].src))W.push(im[i])}'
               'if(!W.length)return;var hc=D.hasAttribute("class"),dn=0;function go(){if(dn)return;dn=1;D.classList.remove("vt-wait");if(!hc&&!D.className)D.removeAttribute("class")}'
               'D.classList.add("vt-wait");Promise.all(W.map(function(x){var u=/url\\("?(data:[^")]+)/.exec(getComputedStyle(x).backgroundImage),q;if(u){q=new Image;q.src=u[1];q=q.decode?q.decode()["catch"](nop):0}return Promise.all([x.decode?x.decode()["catch"](nop):0,q])})).then(go,go);setTimeout(go,150);try{t.finished.then(go,go)}catch(x){go()}}'
               'function ta(x,y,w,h,V){'
               'V=V||{};var z=devicePixelRatio||1,d=document,R=Math.round,F=Math.floor,C=Math.ceil,M=Math.max,N=Math.min;'
               'var hx=V.fl?F(x*z):R(x*z),hy=V.fl?F(y*z):R(y*z),mn=V.mn||12.5,hw=N(M(w/2,mn),16),hh=N(M(h/2,mn),16),X0=x-hw,X1=x+hw,Y0=y-hh,Y1=y+hh;'
               'var tl=F(X0*z),tt=F(Y0*z),tr=C(X1*z),tb=C(Y1*z),tw=tr-tl,th=tb-tt;'
               'var seen=new Set,L=[],i,j,k,a,e,b,xs=[],ys=[],s=V.st||1;for(i=X0+.01;i<X1;i+=s)xs.push(i);xs.push(X1-.01);for(j=Y0+.01;j<Y1;j+=s)ys.push(j);ys.push(Y1-.01);'
               'var aft=new Map,ind=new Map;for(i=0;i<xs.length;i++)for(j=0;j<ys.length;j++){a=d.elementsFromPoint(xs[i],ys[j]);'
               'for(k=0;k<a.length;k++){e=a[k];if(!seen.has(e)){seen.add(e);L.push(e);aft.set(e,new Set);ind.set(e,0)}if(k){b=aft.get(a[k-1]);if(!b.has(e)){b.add(e);ind.set(e,ind.get(e)+1)}}}}'
               'L.sort(function(p,q){return p===q?0:p.compareDocumentPosition(q)&4?1:-1});var O=[],Z=L.filter(function(n){return !ind.get(n)});'
               'while(Z.length){e=Z.shift();O.push(e);aft.get(e).forEach(function(n){ind.set(n,ind.get(n)-1);if(!ind.get(n)){Z.push(n);Z.sort(function(p,q){return p.compareDocumentPosition(q)&4?1:-1})}})}'
               'for(i=0;i<L.length;i++)if(O.indexOf(L[i])<0)O.push(L[i]);L=[];for(i=0;i<O.length;i++){L.push(O[i]);b=O[i].getBoundingClientRect();if(b.left<=X0&&b.top<=Y0&&b.right>=X1&&b.bottom>=Y1)break}'
               'var QM=new Map,tw_=d.createTreeWalker(d.body,4),tn,pe,pb,rg,rs,q2,st,f,m;'
               'while((tn=tw_.nextNode())){if(!/\\S/.test(tn.data))continue;pe=tn.parentElement;if(!pe)continue;pb=pe.getBoundingClientRect();if(pb.right<X0-80||pb.left>X1+80||pb.bottom<Y0-80||pb.top>Y1+80)continue;'
               'rg=d.createRange();rg.selectNodeContents(tn);rs=rg.getClientRects();for(k=0;k<rs.length;k++){q2=rs[k];if(!(q2.right>X0&&q2.left<X1&&q2.bottom>Y0&&q2.top<Y1))continue;'
               'st=d.elementsFromPoint((M(q2.left,X0)+N(q2.right,X1))/2,(M(q2.top,Y0)+N(q2.bottom,Y1))/2);f=null;for(m=0;m<st.length;m++)if(st[m]===pe||!pe.contains(st[m])){f=st[m];break}'
               'if(f&&(f===pe||f.contains(pe))&&getComputedStyle(pe).visibility==="visible"){QM.set(tn,rs);for(m=0;m<L.length;m++)if(L[m].contains(tn))break;L.splice(m,0,tn);break}}}'
               'var H=ta.H;if(!H){H=[];try{[].forEach.call(d.styleSheets,function S(t){[].forEach.call(t.cssRules||[],function(r){if(r.cssRules&&!r.selectorText){if(!r.media||matchMedia(r.media.mediaText).matches)S(r);return}'
               '(r.selectorText||"").split(",").forEach(function(x){var m=x.search(/:(hover|active)/),n;if(m<0)return;n=x.slice(m).search(/[\\s>+~]/);x=(n<0?x:x.slice(0,m+n)).replace(/::[a-z-]+|:(hover|active)/g,"");if(x.trim())H.push(x.trim())})})})}catch(x){}ta.H=H=H.join(",")||"x-none"}'
               'function resp(n){if(n===d)return !!ta.D;if(n.nodeType!==1)return false;var t=n.tagName;'
               'if((t==="A"||t==="AREA")&&n.hasAttribute("href"))return true;if(/^(BUTTON|INPUT|SELECT|TEXTAREA)$/.test(t))return !n.disabled&&n.type!=="hidden";'
               'if(t==="LABEL"||t==="IFRAME")return t==="LABEL";if(t==="SUMMARY")return !!(n.parentElement&&n.parentElement.tagName==="DETAILS"&&n.parentElement.querySelector(":scope>summary")===n);'
               'if(n.hasAttribute("tabindex")||n.isContentEditable||n.hasAttribute("onclick")||(ta.X&&n.matches(ta.X)))return true;try{return n.matches(H)}catch(x){return false}}'
               'var map=new Map,anc=new Set,cand=[],v,r,u;'
               'for(i=0;i<L.length;i++){var vis=[];r=null;for(v=L[i];v;v=v.parentNode){if(map.has(v)){r=map.get(v);break}vis.push(v);if(resp(v)){r=v;for(u=v.parentNode;u;u=u.parentNode){if(anc.has(u))break;anc.add(u)}break}}'
               'if(r){for(j=0;j<vis.length;j++)map.set(vis[j],r);cand.push(L[i])}}'
               'var best=Infinity,bn=null,bx=0,by=0,bk=0,rad=.25*(tw*tw+th*th),BC=new Map;'
               'for(i=0;i<cand.length;i++){if(anc.has(map.get(cand[i])))continue;var q=QM.get(cand[i])||cand[i].getClientRects(),cc=cand[i].nodeType===1?cand[i]:cand[i].parentElement;cc=cc.closest("a[href],button,summary,label,input,select,textarea,[tabindex]")||d;'
               'for(j=0;j<q.length;j++){var l=F(q[j].left*z),t=F(q[j].top*z),rr=C(q[j].right*z),bb=C(q[j].bottom*z),rw=rr-l,rh=bb-t;if(rw<=0||rh<=0)continue;'
               'var cx=N(M(hx,l),rr),cy=N(M(hy,t),bb),dist=((cx-hx)*(cx-hx)+(cy-hy)*(cy-hy))/rad,mo=M(N(tw,rw)*N(th,rh),1),'
               'ia=M(0,N(rr,tr)-M(l,tl))*M(0,N(bb,tb)-M(t,tt)),sc=1-ia/mo+dist,px,py,ok;'
               'if(hx>=l&&hx<rr&&hy>=t&&hy<bb){ok=1;px=hx;py=hy}else if(N(rr,tr)>M(l,tl)&&N(bb,tb)>M(t,tt)){ok=2;var il=M(l,tl),it=M(t,tt);px=il+F((N(rr,tr)-il)/2);py=it+F((N(bb,tb)-it)/2)}else ok=0;'
               'if(ok&&N(px-l,rr-1-px,py-t,bb-1-py)<(ok===1?(V.e1||0):(V.edge==null?3:V.edge)))ok=3;'
               'if(ok&&!(BC.get(cc)<=sc))BC.set(cc,sc);if(sc<best){if(ok){best=sc;bn=cand[i];bx=px;by=py;bk=ok}}else if(sc-best<1e-6&&ok&&bn&&bn!==cand[i]&&bn.contains(cand[i])){bn=cand[i];bx=px;by=py;bk=ok}}}'
               'if(bn&&BC.size>1){var bc=(bn.nodeType===1?bn:bn.parentElement).closest("a[href],button,summary,label,input,select,textarea,[tabindex]")||d;var amb=V.amb==null?.03:V.amb;var hit=0;'
               'BC.forEach(function(v,k2){if(k2!==bc&&v-best<amb)hit=1});if(hit)return 0}'
               'if(!bn)return null;if(bk===3)return 0;var at=d.elementFromPoint(bx/z,by/z);return [at||(bn.nodeType===1?bn:bn.parentElement),bx/z,by/z]}'
               'ta.D=1;ta.X="details.menu";'
               'addEventListener("pagereveal",function(e){var t=e.viewTransition;if(t)hush(t);var f="",ty="",tr=bf,r=rec();drop();'
               'try{var N=navigation.activation;ty=N.navigationType;if(ty==="traverse")tr=1;f=new URL(N.from.url).pathname}catch(x){try{f=new URL(document.referrer).pathname}catch(y){}}'
               'try{var T=(performance.getEntriesByType("navigation")[0]||{}).type;if(T==="back_forward")tr=1;if(T==="reload")ty="reload"}catch(z){}'
               'R1=1;PE.forEach(function(v){removeEventListener(v,pre,true)});'
               'var ok=!tr&&same(f,P),arr=ok&&ty!=="reload"&&fresh(r,f);if(arr){keep(r.c);dbl()}'
               'if(PB&&PB.g){var g0=PB.g,a0=PB.u&&CH?ta(PB.x,PB.y,PB.w,PB.h):null,l0=a0===0?null:a0?a0[0]:document.elementFromPoint(PB.x,PB.y);PB=null;if(t){t.skipTransition();t=null}'
               'if(l0&&l0!==D){if(g0.button!==2)foc(l0);fire(l0,g0,a0?a0[1]:g0.clientX,a0?a0[2]:g0.clientY)}}PB=null;'
               'if(!t)return;if(!ok){t.skipTransition();return}if(arr)hold(t);'
               'var p=null,fin=0,tm=0;'
               'function skip(){try{t.skipTransition()}catch(x){}}'
               'function off(){if(p)return;removeEventListener("pointerdown",down,true);removeEventListener("mousedown",md,true);removeEventListener("pointerup",up,true);removeEventListener("pointercancel",up,true);removeEventListener("click",clk,true);removeEventListener("auxclick",clk,true)}'
               'function down(g){if(g.target!==D)return;skip();clearTimeout(tm);var u=g.pointerType==="touch";p={i:g.pointerId,x:g.clientX,y:g.clientY,w:g.width,h:g.height,u:u,l:u?null:document.elementFromPoint(g.clientX,g.clientY)}}'
               'function md(g){if(g.target!==D||!p||p.u)return;g.preventDefault();foc(p.l)}'
               'function up(g){if(!p||g.pointerId!==p.i)return;clearTimeout(tm);tm=setTimeout(function(){p=null;if(fin)off()},g.type==="pointercancel"?0:1e3)}'
               'function stop(g){skip();g.stopImmediatePropagation();g.preventDefault()}'
               'function clk(g){if(g.type==="auxclick"&&g.button===2)return;var q=p,l,o,a2,nt;p=null;clearTimeout(tm);'
               'if(q&&q.u){nt=g.target===D?document.elementFromPoint(q.x,q.y):g.target;a2=CH?ta(q.x,q.y,q.w,q.h):null;'
               'if(a2===0)stop(g);else if(a2&&act(a2[0])!==act(nt)){stop(g);foc(a2[0]);fire(a2[0],g,a2[1],a2[2])}else if(g.target===D){stop(g);if(nt&&nt!==D)fire(nt,g,g.clientX,g.clientY)}}'
               'else if(g.target===D){stop(g);l=document.elementFromPoint(g.clientX,g.clientY);o=q&&q.l;if(l&&o&&o!==l&&!o.contains(l)&&!l.contains(o)&&act(o)!==act(l)){while(o&&!o.contains(l))o=o.parentNode;l=o}'
               'if(l&&l!==D&&l!==document)fire(l,g,g.clientX,g.clientY)}'
               'if(fin)off()}'
               'addEventListener("pointerdown",down,true);addEventListener("mousedown",md,true);addEventListener("pointerup",up,true);addEventListener("pointercancel",up,true);addEventListener("click",clk,true);addEventListener("auxclick",clk,true);'
               'function end(){fin=1;off()}try{t.finished.then(end,end)}catch(x){end()}})})()</script>')
    nx = '\n' + CFG['head'](path, title, desc)          # noindex, the icons, the canonical address, the share card
    return f'''<!doctype html>
<html lang="en">
<head>{top}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">{cv}{nx}
<title>{title}</title>
<meta name="description" content="{desc}">
{pre_head}<link rel="stylesheet" href="{CSS_HREF}">
<script src="{JS_HREF}" defer></script>
</head>
<body class="{cls}">
{pre_body}<a class="skip" href="#main">Skip to content</a>
{head}{body}
</body>
</html>
'''


def opening():
    """Live's opening for the home: (pre_head, pre_body). The globe lands on the home header's globe (the Ember wash: the
    one-colour spin in that header's ink)."""
    src = lambda f: open(os.path.join(HERE, f), encoding='utf-8').read().strip()
    mono = f'{{{{BR}}}}spin/earf-globe-{ink_of("ember")}-spin.webp'
    pre_head = (f'<script>{src("opening-head.js")}</script>\n'
                f'<style>\n{src("opening.css").replace("{{FIRST}}", FIRST)}\n</style>\n')
    pre_body = ('<div class="splash" aria-hidden="true"></div>\n'
                '<div class="flyer" role="progressbar" aria-label="Loading"><i class="turn" aria-hidden="true"></i></div>\n'
                f'<script>{src("opening-clock.js").replace("{{MONO}}", mono)}</script>\n')
    return pre_head, pre_body


def contact(c, mail=None, note=None, lead=None, n=None):
    mailto = mail or 'mailto:hello@earf.world'
    lead = lead or 'Everything is made to order, so we quote each piece instead of listing prices. Designers, dealers and press: the same address.'
    tell = ''.join(f'<li>{t}</li>' for t in TELL)
    ground = f'data-c="{c}" class="write t-wash"' if c else 'class="write t-paper"'
    btn = f'<a class="btn" href="{mailto}">Make first contact</a>' if note else ''      # (M6) no note beside it: the label says what it does
    return f'''<section {ground} id="contact" aria-labelledby="contact-h">
  <div class="sec-label label" id="write"><h2 id="contact-h">{n} &nbsp;Write to us</h2></div>
  <div class="write-main">
    <a class="mail" href="mailto:hello@earf.world">hello@earf.world</a>
    <p class="stand">{lead}</p>
  </div>
  <div class="write-side">
    {btn}
    <div class="tell"><p class="label">Tell us</p><ul>{tell}</ul></div>
  </div>
</section>'''


def lamps(prod, current=None, href=True):
    """The eight lit pieces in one render, cropped once so eight equal columns sit under them (the grid measured in the
    render), the names set in the render's dark floor. On a phone the same file shows as two rows of four."""
    r, m = ROWS[prod], MEASURED[prod]
    left, step = m['first'] - m['step'] / 2, m['step']
    names = []
    for d in COLORS:
        cur = ' aria-current="page"' if d['c'] == current else ''
        inner = f'<b>{d["name"]}</b><span>about {lm(prod, d["c"])}&nbsp;lm</span>'
        names.append(f'<li data-c="{d["c"]}">' + (f'<a href="{U(prod, d["c"])}"{cur}>{inner}</a>' if href else inner) + '</li>')

    def row(x0, n, win, cls, a):
        y0, hgt = win
        w = step * n
        pos = 100 * y0 / (m['h'] - hgt)
        img = (f'<img src="{R}{r["src"]}" width="{m["w"]}" height="{m["h"]}" alt="{a}" loading="lazy" decoding="async" '
               f'style="width:{100 / w:.3f}%;margin-left:{-100 * x0 / w:.3f}%;aspect-ratio:{m["w"]} / {hgt};object-position:50% {pos:.1f}%">')
        return f'<div class="lrow {cls}">{img}<ol class="lamp-names">{"".join(names[int(round((x0 - left) / step)):][:n])}</ol></div>'
    return (f'<div class="lamps" style="background:{r["band"]}">' + row(left, 8, r['win'], 'full', r['alt'])
            + row(left, 4, r['win4'], 'half', '') + row(left + 4 * step, 4, r['win4'], 'half', '') + '</div>')


def strip(prod, current=None, cls=''):
    out = []
    for d in COLORS:
        c = d['c']
        if prod == 'tropos':
            src, a = f'{d["key"]}-habitat-600.webp', alt(f'{d["key"]}-habitat.webp', f'Tropos in {d["name"]}')
            ss = f' srcset="{habitat_srcset(d["key"])}" sizes="(max-width: 900px) 50vw, 25vw"' if cls == 'worlds8' else ''
        else:
            src, a, ss = f'tile-{prod}-{c}.webp', f'{NAME[prod]} in {d["name"]}', ''
        cur = c == current
        tail = '<span class="now">Shown</span>' if cur else '<span class="go" aria-hidden="true"></span>'
        out.append(f'<li><a href="{U(prod, c)}" data-c="{c}"{" aria-current=\"page\"" if cur else ""}>'
                   f'<div class="pic"><img src="{R}{src}"{ss} alt="{a}" loading="lazy" decoding="async"></div>'
                   f'<p class="tab">{icon(c)}<b>{d["name"]}</b>{tail}</p></a></li>')
    return f'<ul class="strip {cls}">' + ''.join(out) + '</ul>'


# ---------------------------------------------------------------- HOME
def home():
    hi = lambda c: f'<span class="hi" data-c="{c}">{BY[c]["name"]}</span>'
    room_wide = (f'Tropos in {hi("acid")} &middot; Hemisphere in {hi("acid")}, {hi("ember")} and {hi("dust")} &middot; '
                 f'Core in {hi("acid")}, {hi("ember")} and {hi("dust")} &middot; Mantle in {hi("ember")}')
    room_tall = f'Tropos in {hi("acid")} &middot; Hemisphere in {hi("ember")} and {hi("acid")} &middot; Core in {hi("ember")} &middot; Mantle in {hi("ember")}'
    t, m, hm, co = COPY[('tropos', 'acid')], COPY[('mantle', 'dust')], COPY[('hemisphere', 'poison')], COPY[('core', 'ice')]
    te, th, tf = COPY[('tropos', 'ember')]['spec'], COPY[('tropos', 'haze')]['spec'], COPY[('tropos', 'fog')]['spec']

    def piece(prod, c, copy, figure, cls, extra=''):
        d = BY[c]
        return f'''<article class="piece {cls} t-wash" data-c="{c}" aria-labelledby="{prod}-h">
    <div class="piece-pad">
      <p class="sec-label label"><span>{copy["kicker"]}</span><span>Shown in {d["name"]}</span></p>
      <h3 class="piece-name" id="{prod}-h"><a href="{U(prod, c)}">{NAME[prod]}</a></h3>
      <div class="piece-text"><div><p class="stand">{copy["line"]}</p><p class="cap">{copy["size"]}</p></div><a class="arrow" href="{U(prod, c)}">See {NAME[prod]}</a></div>
      {extra}
    </div>
    {figure}
  </article>'''

    def world(c, cap, flip=False):
        d = BY[c]
        rows = ''.join(f'<li><a href="{U(p, c)}"><b>{NAME[p]}</b><span class="label">{KIND[p]}</span></a></li>' for p in PRODS)
        return f'''<article class="world{' flip' if flip else ' fn-r'}" data-c="{c}" aria-labelledby="w-{c}">
  {fig(f'{d["key"]}-habitat.webp', alt(f'{d["key"]}-habitat.webp', f'Tropos in {d["name"]}'), cap, w=1200, h=1500, pos_m=HAB_POS[d["key"]])}
  <div class="world-field t-wash">
    <h3 class="wname" id="w-{c}">{d["name"]}</h3>
    <div class="world-list"><p class="label">All four, in {d["name"]}</p><ul>{rows}</ul></div>
  </div>
</article>'''

    t_cap = check('home Tropos in Acid', end(t['spec']['Loudness']), t)
    m_cap = check('home Mantle in Dust', cap_cover(m['spec']), m)
    hs = hm['spec']
    h_cap = check('home Hemisphere in Poison', f'{hs["Color temperature"]}, CRI {hs["CRI"]}, {lc(hs["Power"])}.', hm)
    c_cap = check('home Core in Ice', out_of(co['spec'], 'Ice') + ': ' + end(lc(co['spec']['Use'])), co)
    cover_cap = check('home cover', 'Tropos in Ember. ' + end(te['Weight']), COPY[('tropos', 'ember')])
    haze_cap = check('home Haze', f'Woofer: {two(th["Woofer"])}. Horn driver: {end(th["Horn driver"])}', COPY[('tropos', 'haze')])
    fog_cap = check('home Fog', 'The cabinet: ' + end(lc(tf['Cabinet'])), COPY[('tropos', 'fog')])
    table = COPY[('hemisphere', 'ember')]['spec']['On the table']
    lamp_note = check('home lamp note', 'Hemisphere: light out of the shade, in each color. On the table: ' + end(lc(table)), COPY[('hemisphere', 'ember')])

    # (M6) no pull quote: the owner, 24 Dec 08:00, "the overblown quote of my quote is silly since it's readable right next to it"

    body = f'''<main id="main">
<section class="cover" data-c="ember" aria-labelledby="cover-h">
  <div class="cover-field t-wash">
    <div class="cover-main">
      <p class="label">{HOME_LEAD.rstrip('.')}</p>
      <h1 class="display" id="cover-h">A world<br>of sound,<br><em>in color.</em></h1>
    </div>
    <div class="cover-foot"><p class="cap">Pictures are renders. Nothing is built yet.</p>
      <div class="links"><a class="arrow" href="/tropos/ember">Meet Tropos</a><a class="arrow" href="#worlds">See the colors</a></div></div>
  </div>
  {fig('red-habitat.webp', alt('red-habitat.webp', 'Tropos in Ember'), cover_cap, cls='cover-fig t-wash', w=1200, h=1500, lazy=False, pos='50% 62%', pos_m=HAB_POS['red'])}
</section>

<section class="room t-night" aria-label="The listening bar">
  <picture><source media="(max-width: 900px)" srcset="{R}home-bar-tall-1200.webp"><img src="{R}home-ice-wide-2400.webp" width="2400" height="1350" alt="{alt('home-ice-wide-1600.webp', '')}" loading="lazy" decoding="async"></picture>
  <p class="room-cap cap"><span class="wide-only">{room_wide}</span><span class="tall-only">{room_tall}</span><span>Pictures are renders.</span></p>
</section>

<section class="family-home t-night" id="family" aria-labelledby="fam-h">
  <div class="sec-head">
    <p class="sec-label label"><span>01 &nbsp;The family</span><span>Four pieces</span></p>
    <h2 class="title" id="fam-h">Four pieces, one room.</h2>
    <p class="stand">A horn speaker, a turntable, a pendant and a table lamp. All four pieces come in all eight colors, in cast acrylic.</p>
  </div>
  <div class="mosaic">
  {piece('tropos', 'acid', t, fig('amber-tall.webp', alt('amber-tall.webp', 'Tropos in Acid'), t_cap, pos='50% 46%'), 'p1 wide',
         extra=fig('plate-amber.webp', alt('plate-amber.webp', 'The built-in amplifier of a Tropos in Acid, from behind.'), cls='extra', pos='50% 34%'))}
  {piece('mantle', 'dust', m, fig('mantle-dust-cover.webp', alt('mantle-dust-cover.webp', 'Mantle in Dust'), m_cap, pos='50% 64%', pos_m='50% 60%'), 'p2')}
  {piece('hemisphere', 'poison', hm, fig('hemisphere-poison.webp', alt('hemisphere-poison.webp', 'Hemisphere in Poison'), h_cap, pos='50% 40%', pos_m='50% 38%'), 'p3')}
  {piece('core', 'ice', co, fig('core-ice.webp', alt('core-ice.webp', 'Core in Ice'), c_cap, pos='50% 54%', pos_m='50% 54%'), 'p4')}
  </div>
</section>

<section class="worlds" id="worlds" aria-labelledby="worlds-h">
  <div class="sec-head t-paper">
    <p class="sec-label label"><span>02 &nbsp;Eight worlds</span><span>Ember to Smoke</span></p>
    <h2 class="title" id="worlds-h">Every color, its own world.</h2>
  </div>
  {world('haze', haze_cap)}
  {world('fog', fog_cap, flip=True)}
  <div class="worlds8 t-paper">
    <div class="strip-head"><p class="label">Tropos, in all eight</p></div>
    {strip('tropos', cls='worlds8')}
  </div>
</section>

<section class="colors t-paper" id="colors" aria-labelledby="colors-h">
  <div class="sec-head">
    <p class="sec-label label"><span>03 &nbsp;Eight colors</span><span>Hemisphere, lit</span></p>
    <h2 class="title" id="colors-h">Eight colors, lit.</h2>
    <p class="stand">A Hemisphere gives a different amount of light in each.</p>
  </div>
  {lamps('hemisphere')}
  <p class="lamp-note cap">{lamp_note}</p>
</section>

<section class="about t-wash" data-c="smoke" id="about" aria-labelledby="about-h">
  <div class="sec-label label"><h2 id="about-h">04 &nbsp;About EARF</h2></div>
  <p class="about-text">{ABOUT}</p>
</section>

{contact('dust', lead='We quote each piece instead of listing prices. Designers, dealers and press: the same address.', n='05')}
</main>
{footer()}'''
    pre_head, pre_body = opening()
    # the first picture asked for first, as live asks for its hero: so the opening's frame sheets never hold it back
    pre_head = f'<link rel="preload" as="image" href="{R}red-habitat.webp" fetchpriority="high">\n' + pre_head
    # the old single-page addresses (/#speaker-red and the rest) go to their pages before anything paints (C7's table)
    pre_head = f'<script>{CFG["legacy"]}</script>\n' + pre_head
    return page('EARF · A world of sound, in color', 'Horn speakers, lamps and a turntable in tinted cast acrylic, each in eight colors. Pictures are renders. Nothing is built yet.',
                body, 'home', head=header('ember', cls='over-cover'), pre_head=pre_head, pre_body=pre_body, path='/')


# ---------------------------------------------------------------- PRODUCT
def about_rows(prod, d, cp):
    """The About facts with their pictures. Kinds: cols (the numbers on one line, each fact over its picture, two or three
    across, the pictures of one height), pair (two facts beside one picture), pano (a picture across the page, the facts
    under it), solo (a picture across the page). Fixed-color room pictures appear only on the page of their color, so no
    page shows another color inside its own section."""
    c, k, n, s = d['c'], d['key'], d['name'], cp['spec']
    f = cp['facts']
    used = []

    def cap(where, text, keys):
        used.extend(keys)
        return check(f'{prod}-{c} {where}', text, cp)

    def text(i):
        return f'<div class="text"><span class="num" aria-hidden="true">{i:02d}</span><p class="fact">{f[i - 1]}</p></div>'

    def cols(items):
        return (f'<div class="fact-row cols n{len(items)}">'
                + ''.join(f'<div class="fcol">{text(i)}{fg}</div>' for i, fg in items) + '</div>')

    rows = []
    if prod == 'tropos':
        rows.append(cols([
            (1, fig(f'{k}-horn-back.webp', alt(f'{k}-horn-back.webp', ''), cap('horn', 'The horn driver: ' + end(s['Horn driver']), ['Horn driver']), ar='5 / 6', pos='52% 50%', ph=True)),
            (2, fig(f'{k}-tall.webp', alt(f'{k}-tall.webp', ''), cap('lining', 'The lining: ' + end(lc(s['Lining'])), ['Lining']), ar='5 / 6', ph=True)),
            (3, fig(f'plate-{k}.webp', alt(f'plate-{k}.webp', ''), cap('plate', 'Power: ' + end(s['Power']), ['Power']), ar='5 / 6', ph=True))]))
    elif prod == 'mantle':
        plinth = s['Plinth'].split('; ')[0]
        rows.append(cols([
            (1, fig(f'mantle-{c}.webp', alt(f'mantle-{c}.webp', ''), cap('plinth', 'The plinth: ' + end(lc(plinth)), ['Plinth']), ar='3 / 2', ph=True)),
            (2, fig(f'mantle-{c}-cover.webp', alt(f'mantle-{c}-cover.webp', ''), cap('cover', cap_cover(s), ['Cover']), ar='3 / 2', ph=True))]))
        if c == 'ember':   # its one room picture is in Ember: on the Ember page only
            high = ', '.join(s['Size'].split(', ')[2:])
            rows.append(f'<div class="fact-row solo">{fig("mantle-bar.webp", alt("mantle-bar.webp", ""), cap("bar", uc(end(high)), []), ar="2 / 1", pos="50% 58%", ar_m="3 / 2", ph=True)}</div>')
    elif prod == 'hemisphere':
        under = fig(f'hemisphere-{c}-under.webp', alt(f'hemisphere-{c}-under.webp', ''), cap('under', end(s['Shade']), ['Shade']), ar='4 / 5', ph=True)
        if c == 'ember':   # the table scene is in Ember: on the Ember page only
            drop = s['Drop'].replace(': ', '; ', 1)
            rows.append(cols([(1, under), (2, fig('hemisphere-ember-table.webp', alt('hemisphere-ember-table.webp', ''),
                                                  cap('table', 'The drop: ' + end(drop), ['Drop']), ar='4 / 5', pos='48% 50%', ph=True))]))
        else:
            rows.append(f'<div class="fact-row pair"><div class="texts">{text(1)}{text(2)}</div>{under}</div>')
    else:
        day = fig('core-row-day.webp', 'Eight Cores in a row, unlit, one in each color.', cap('balls', cap_balls(s), ['Balls']), ar='2000 / 500', pos='50% 70%', ar_m='2000 / 620', sw='core-row-day.webp' in SWITCH, ph=True)
        rows.append(f'<div class="fact-row pano">{day}<div class="texts">{text(1)}{text(2)}</div></div>')
        if c == 'ember':   # its bar-table picture is in Ember: on the Ember page only
            rows.append(f'<div class="fact-row solo">{fig("core-bar-table.webp", alt("core-bar-table.webp", ""), cap("bar table", end(s["Weight"]), ["Weight"]), ar="2 / 1", pos="50% 50%", ar_m="3 / 2", ph=True)}</div>')
    return '\n  '.join(rows), used


def family(prod, d):
    c, n = d['c'], d['name']
    out = []
    for p in PRODS:
        if p == prod:
            continue
        cp = COPY[(p, c)]
        s = cp['spec']
        if p == 'tropos':
            f_ = fig(f'{d["key"]}-habitat-600.webp', alt(f'{d["key"]}-habitat.webp', f'Tropos in {n}'), check(f'{prod}-{c} kin tropos', end(s['Loudness']), cp),
                     srcset=habitat_srcset(d['key']), sizes='(max-width: 900px) 42vw, 33vw', pos_m=HAB_POS[d['key']])
            tone = 't-wash'
        elif p == 'mantle':
            f_ = fig(f'tile-mantle-{c}.webp', f'Mantle in {n}.', check(f'{prod}-{c} kin mantle', end(s['Speeds']), cp))
            tone = 't-pale'
        elif p == 'hemisphere':
            f_ = fig(f'tile-hemisphere-{c}.webp', alt(f'hemisphere-{c}.webp', f'Hemisphere in {n}'), check(f'{prod}-{c} kin hemisphere', f'About {lm("hemisphere", c)}&nbsp;lm out of the shade in {n}.', cp))
            tone = 't-deep'
        else:
            f_ = fig(f'tile-core-{c}.webp', alt(f'core-{c}.webp', f'Core in {n}'), check(f'{prod}-{c} kin core', f'About {lm("core", c)}&nbsp;lm out of the ball in {n}.', cp))
            tone = 't-deep'
        out.append(f'''<a class="{tone}" data-c="{c}" href="{U(p, c)}">{f_}
      <div class="meta"><p class="label"><span>{cp["kicker"]}</span><span>{cp["size"]}</span></p><h3>{NAME[p]}</h3><p class="stand">{cp["line"]}</p></div></a>''')
    return '\n    '.join(out)


# (M7) THE COLOR SWITCH WITHOUT A FLASH (the coordinator's flash-fix-2026-12-24, mkfix-reference.py): the first picture's
# own ground and a 12 x 15 px blur of it, under the picture while it comes in, computed from the very file the page shows
def _lin(c):
    c = c / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _srgb(l):
    l = np.clip(l, 0, 1)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055) * 255


def _hexc(v):
    return '#%02X%02X%02X' % tuple(int(round(x)) for x in v)


def ground_of(product, src):
    im = np.asarray(Image.open(rc_file(src)).convert('RGB')).astype(float)
    if product == 'tropos':                       # a scene: its average, in light
        return _hexc(_srgb(_lin(im).reshape(-1, 3).mean(0)))
    b = np.concatenate([im[:12].reshape(-1, 3), im[-12:].reshape(-1, 3), im[:, :12].reshape(-1, 3), im[:, -12:].reshape(-1, 3)])
    return _hexc(np.median(b, 0))                 # a studio render: its backdrop


def lqip_of(src, w=12, h=15):
    import io, base64
    arr = _lin(np.asarray(Image.open(rc_file(src)).convert('RGB')).astype(float))     # averaged in light, then back
    H, W = arr.shape[:2]
    bh, bw = H // h, W // w
    blocks = arr[:bh * h, :bw * w].reshape(h, bh, w, bw, 3).mean((1, 3))
    buf = io.BytesIO()
    Image.fromarray(np.uint8(np.round(_srgb(blocks))), 'RGB').save(buf, 'WEBP', quality=70, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()


# (M7c) the alt text's ink when the first picture fails: drawn over the blur (on --ground), not the wash, so it takes
# the site's night ink or white, whichever has the higher contrast against the blur's top third, where the browser draws
# the broken-picture mark and the alt text's lines (its median cell: the lines run across many cells)
INKS = ('#121114', '#FFFFFF')      # the night ground (--night) and white (#fff, the stylesheet's own)


def _cr(a, b):
    def lum(c):
        c = np.asarray(c, float) / 255
        c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
        return float(0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2])
    la, lb = lum(a), lum(b)
    return (max(la, lb) + .05) / (min(la, lb) + .05)


def ground_ink(ground, lqip):
    import io, base64
    rgb = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    cells = np.asarray(Image.open(io.BytesIO(base64.b64decode(lqip.split(',', 1)[1]))).convert('RGB'))
    behind = np.median(cells[:cells.shape[0] // 3].reshape(-1, 3), 0)
    best = max(INKS, key=lambda ink: _cr(rgb(ink), behind))
    INK_LOG.append((ground, best, round(_cr(rgb(best), behind), 2)))
    return best


INK_LOG = []


def lqip_fit(src, cells=180):
    """(M10) a blur of the whole picture in a grid of about `cells` cells whose shape is the picture's own (within 0.5%),
    so under object-fit: cover at the picture's own object-position it lines up with the crop; averaged in light."""
    import io, base64
    im = Image.open(rc_file(src)).convert('RGB'); W, H = im.size
    best = min(((w, h) for h in range(4, 40) for w in [max(2, round(h * W / H))] if 0.6 * cells <= w * h <= 1.6 * cells),
               key=lambda t: abs(t[0] / t[1] - W / H) / (W / H))
    assert abs(best[0] / best[1] - W / H) / (W / H) < 0.005, (src, best)
    lin = _lin(np.asarray(im).astype(float))
    # box-average each cell over its share of the whole picture (no edge cropped)
    ys = np.linspace(0, H, best[1] + 1).round().astype(int); xs = np.linspace(0, W, best[0] + 1).round().astype(int)
    cell = np.array([[lin[ys[j]:ys[j + 1], xs[i]:xs[i + 1]].reshape(-1, 3).mean(0) for i in range(best[0])] for j in range(best[1])])
    buf = io.BytesIO()
    Image.fromarray(np.uint8(np.round(_srgb(cell))), 'RGB').save(buf, 'WEBP', quality=70, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()


def ph_extra(src):
    """(M10) a picture's ground (its backdrop: the median of its edges) and its fitted blur, as custom properties."""
    return f'--ground:{ground_of("studio", src)};--lqip:url({lqip_fit(src)})'


def first_extra(prod, src):
    g, l = ground_of(prod, src), lqip_of(src)
    return f'--ground:{g};--lqip:url({l});--ground-ink:{ground_ink(g, l)}'


HERO = {  # the first picture: file, alt, desktop and phone focal points
    'tropos': lambda d: (f'{d["key"]}-habitat.webp', alt(f'{d["key"]}-habitat.webp', f'Tropos in {d["name"]}'), '50% 60%', HAB_POS[d['key']]),
    'mantle': lambda d: (f'mantle-{d["c"]}-house.webp', f'Mantle in {d["name"]}, its cover off.', '50% 50%', '50% 70%'),
    'hemisphere': lambda d: (f'hemisphere-{d["c"]}.webp', alt(f'hemisphere-{d["c"]}.webp', f'Hemisphere in {d["name"]}'), '50% 40%', '50% 36%'),
    'core': lambda d: (f'core-{d["c"]}.webp', alt(f'core-{d["c"]}.webp', f'Core in {d["name"]}'), '50% 55%', '50% 55%'),
}


def product(prod, d):
    c, n = d['c'], d['name']
    cp = COPY[(prod, c)]
    s = cp['spec']
    src, a, pos, pos_m = HERO[prod](d)
    hero_cap, hero_keys = cap_hero(prod, s, d)
    hero_cap = check(f'{prod}-{c} hero', hero_cap, cp)
    rows, used = about_rows(prod, d, cp)
    used += hero_keys
    figs = FIGS[prod](s, d)
    for v, u, t in figs:
        check(f'{prod}-{c} figure {v} {u}', f'{v} {t}', cp)
    brief = [k for k in BRIEF[prod] if k not in used and k not in FIG_KEYS[prod]]
    assert len(brief) >= 4, f'{prod}-{c}: only {brief} left for the brief table'
    for k in used:   # no caption repeats a row of the table under it
        assert k not in brief
    # the Swatches picker (e78/b-chips option 3): each color's swatch with its icon, its name in its own box under it;
    # the links are the approved picker's
    chips = ''.join(f'<a href="{U(prod, e["c"])}" data-c="{e["c"]}"{" aria-current=\"page\"" if e["c"] == c else ""}>'
                    f'<i aria-hidden="true">{icon(e["c"])}</i><span class="nm">{e["name"]}</span></a>' for e in COLORS)
    figs_html = ''.join(f'<div class="figure"><b>{v}<small>{u}</small></b><p class="cap">{uc(t)}</p></div>' for v, u, t in figs)
    half = (len(brief) + 1) // 2
    dl = lambda keys: '<dl>' + ''.join(f'<div class="row"><dt>{k}</dt><dd>{s[k]}</dd></div>' for k in keys) + '</dl>'
    groups = ''
    gs = cp['groups']
    mid = (len(gs) + 1) // 2
    for col in (gs[:mid], gs[mid:]):
        groups += '<div>' + ''.join(f'<h3>{t}</h3>' + ('<dl>' + ''.join(f'<div class="row"><dt>{k}</dt><dd>{v}</dd></div>' for k, v in rows_) + '</dl>' if rows_ else '')
                                    + ''.join(f'<p>{p}</p>' for p in paras) for t, rows_, paras in col) + '</div>'
    if prod in ('hemisphere', 'core'):
        colors_block = lamps(prod, c) + f'<p class="lamp-note cap">{NAME[prod]}: light out of the {"shade" if prod == "hemisphere" else "ball"}, in each color.</p>'
    else:
        colors_block = strip(prod, c) + '<div class="strip-end"></div>'
    body = f'''<main id="main">
<section class="opener" data-c="{c}" aria-labelledby="name-h">
  <div class="op-field t-wash">
    <div class="op-main">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="{HOME_HREF}">Home</a><span aria-hidden="true">/</span><a href="{U(prod, c)}">{NAME[prod]}</a><span aria-hidden="true">/</span><span aria-current="page">{n}</span></nav>
      <p class="label">{cp["kicker"]}</p>
      <h1 class="op-name" id="name-h">{NAME[prod]}</h1>
      <div class="op-facts"><p class="stand">{cp["line"]}</p><p class="cap">{cp["size"]}</p></div>
      <div class="picker"><p class="row label"><span>Color</span><span>{n}</span></p><nav class="chips" aria-label="Colors">{chips}</nav></div>
      <div class="ask"><a class="btn" href="{cp["mail"]}">Make first contact</a></div>
    </div>
    <div class="op-foot"><p class="cap">Pictures are renders. Nothing is built yet.</p></div>
  </div>
  {fig(src, a, hero_cap, cls='op-fig t-wash', w=1200, h=1500, lazy=False, pos=pos, pos_m=pos_m, sw=src in SWITCH, extra=first_extra(prod, src))}
</section>

<section class="p-about t-wash" data-c="{c}" aria-labelledby="about-h">
  <div class="sec-label label"><h2 id="about-h">01 &nbsp;About {NAME[prod]}</h2><span>{NAME[prod]} in {n}</span></div>
  {rows}
</section>

<section class="specs t-deep" data-c="{c}" aria-labelledby="specs-h">
  <div class="sec-label label"><h2 id="specs-h">02 &nbsp;Specifications</h2><span>{NAME[prod]} in {n}</span></div>
  <div class="figures">{figs_html}</div>
  <div class="sheet">{dl(brief[:half])}{dl(brief[half:])}</div>
  <details class="all"><summary>All specifications</summary><div class="groups">{groups}</div></details>
  <p class="fineprint cap">{cp["fine"]}</p>
</section>

<section class="p-colors t-pale" data-c="{c}" aria-labelledby="colors-h">
  <div class="head"><p class="sec-label label"><span>03 &nbsp;Eight colors</span><span>Now: {n}</span></p>
  <h2 class="title" id="colors-h">{NAME[prod]} in all eight colors</h2>
  <p class="stand">All four pieces come in all eight colors, in cast acrylic.</p></div>
  {colors_block}
</section>

<section class="family t-wash" data-c="{c}" aria-labelledby="family-h">
  <div class="head"><p class="sec-label label"><span>04 &nbsp;The family</span><span>All in {n}</span></p>
  <h2 class="title" id="family-h">The rest of the room, in {n}.</h2></div>
  <div class="kin">
    {family(prod, d)}
  </div>
</section>

{contact(c, cp["mail"], cp["note"], n='05')}
</main>
{footer(c)}'''
    return page(f'{NAME[prod]} in {n} · EARF', f'{NAME[prod]}: {html.unescape(re.sub("<[^>]+>", "", cp["line"]))} Shown in {n}.', body, f'product {prod} chips-swatches',
                head=header(c, NAME[prod], c, cls='over-opener'), path=U(prod, c), wash=d['wash'])


# ---------------------------------------------------------------- CONTACT and 404 (C7 has them, the mockup did not):
# made only of the mockup's parts: the header, a color wash, the type, the caption block, the contact section, the
# strip, the footer
QUOTE = ('mailto:hello@earf.world?subject=A%20quote&amp;body=Product%3A%20%0D%0AColor%3A%20%0D%0AQuantity%3A%20%0D%0ACountry%3A%20')
TRADE = ('mailto:hello@earf.world?subject=Trade%20and%20dealers&amp;body=Studio%20or%20shop%3A%20%0D%0AProduct%3A%20%0D%0AColor%3A%20'
         '%0D%0AQuantity%3A%20%0D%0ACountry%3A%20')
PRESS = 'mailto:hello@earf.world?subject=Press&amp;body=Publication%3A%20%0D%0ADeadline%3A%20'
LEAD = 'Everything is made to order, so we quote each piece instead of listing prices. Designers, dealers and press: the same address.'


def contact_page():
    for m in (QUOTE, TRADE, PRESS):      # C7's three emails, word for word
        assert m in CONTACT, f'contact: C7 no longer has {m}'
    about = ('<div class="tell"><p class="label">Email us about</p><ul>'
             f'<li><a href="{QUOTE}">A quote</a></li><li><a href="{TRADE}">Trade and dealers</a></li><li><a href="{PRESS}">Press</a></li></ul></div>')
    tell = ''.join(f'<li>{t}</li>' for t in TELL)
    body = f'''<main id="main">
<section data-c="dust" class="write t-wash" id="contact" aria-labelledby="contact-h">
  <div class="sec-label label" id="write"><h1 id="contact-h">Contact</h1><span>Write to us</span></div>
  <div class="write-main">
    <a class="mail" href="mailto:hello@earf.world">hello@earf.world</a>
    <p class="stand">{LEAD}</p>
  </div>
  <div class="write-side">
    {about}
    <div class="tell"><p class="label">Tell us</p><ul>{tell}</ul></div>
  </div>
</section>
</main>
{footer()}'''
    return page('Contact · EARF', LEAD + ' hello@earf.world', body, 'contact', head=header('dust', 'Contact', cls='in-flow'), path='/contact')


def not_found():
    body = f'''<main id="main">
<section class="worlds" aria-labelledby="nf-h">
  <div class="sec-head t-paper">
    <p class="sec-label label"><span>404</span><span>Not found</span></p>
    <h1 class="title" id="nf-h">Not here.</h1>
    <p class="stand">That page doesn&rsquo;t exist. Start from the <a href="/">home page</a>, or open Tropos in any color below.</p>
  </div>
  <div class="worlds8 t-paper">
    <div class="strip-head"><p class="label">Tropos, in all eight</p></div>
    {strip('tropos', cls='worlds8')}
  </div>
</section>
</main>
{footer()}'''
    # no contact section on this page: its header and footer send Contact to the contact page
    # (M8d) a colour chip that leads here (a missing colour) starts a fade this page does not opt in to; Chromium rejects
    # it on this page, and only that rejection is kept quiet
    quiet = ('\n<script>addEventListener("unhandledrejection",function(e){var r=e.reason;'
             'if(r&&r.name==="InvalidStateError"&&/ViewTransition opt-in disabled$/.test(r.message||""))e.preventDefault()})</script>')
    out = page('Not found · EARF', 'That page does not exist.', body, 'not-found', head=header('paper', cls='in-flow'), path='/404').replace('href="#contact"', 'href="/contact"')
    vp = '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
    assert out.count(vp) == 1
    return out.replace(vp, vp + quiet)


# ---------------------------------------------------------------- write
def fill(s):
    return s.replace('{{R}}', R).replace('{{I}}', I).replace('{{F}}', F).replace('{{FM}}', FM).replace('{{BR}}', BR)


def write(dest, name, text):
    text = fill(text)
    assert '{{' not in text, name + ' still has a placeholder'
    # (M7b) a page that holds its first paint for #about-h must have exactly one, or it would hold until the timeout
    if 'rel="expect" href="#about-h"' in text:
        n_ids = text.count('id="about-h"')
        assert n_ids == 1, f'/{name}: holds its first paint for #about-h but carries id="about-h" {n_ids} times'
    path = os.path.join(dest, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(text)
    WRITTEN.append(name)


WRITTEN = []


def build_site(dest):
    """The stylesheet and the script into assets/ (versioned by their content), then every page at its address."""
    global CSS_HREF, JS_HREF
    import hashlib
    CHECKED.clear()
    css = (open(os.path.join(HERE, 'site.css'), encoding='utf-8').read().replace('{{TOKENS}}', tokens_css())
           .replace('{{SPIN_SIZE}}', f'{SPIN["cols"] * 100}% {SPIN["rows"] * 100}%'))
    # the picker's rules (chips.css), after the rest, as e78/b-chips --chips 3 built them
    css += '\n' + open(os.path.join(HERE, 'chips.css'), encoding='utf-8').read()
    css += open(os.path.join(HERE, 'm2.css'), encoding='utf-8').read()      # batch M2
    css += open(os.path.join(HERE, 'm7.css'), encoding='utf-8').read()      # batch M7, last
    css += open(os.path.join(HERE, 'm8.css'), encoding='utf-8').read()      # batch M8: the fade
    css += open(os.path.join(HERE, 'm10.css'), encoding='utf-8').read()     # batch M10: placeholders, the fade's hold
    # the contact page's heading sits in its section label, as the home's "Write to us" does: the same reset
    css += '\n.sec-label h1 { font: inherit; letter-spacing: inherit; text-transform: inherit; }\n'
    # their header stands above the page instead of over a picture: the side margins of the header over a picture
    css += '.top.in-flow { padding: 0 var(--m); }\n'
    js = open(os.path.join(HERE, 'site.js'), encoding='utf-8').read().replace('{{SPIN}}', json.dumps(SPIN))
    js += open(os.path.join(HERE, 'menu.js'), encoding='utf-8').read()     # batch M2
    css, js = fill(css), fill(js)
    v = lambda t: hashlib.sha1(t.encode()).hexdigest()[:10]
    CSS_HREF, JS_HREF = f'/assets/site.css?v={v(css)}', f'/assets/site.js?v={v(js)}'
    write(dest, 'assets/site.css', css)
    write(dest, 'assets/site.js', js)
    write(dest, 'index.html', home())
    count = 0
    for p in PRODS:
        for d in COLORS:
            write(dest, f'{p}/{d["c"]}.html', product(p, d)); count += 1
    write(dest, 'contact.html', contact_page())
    write(dest, '404.html', not_found())
    return count


COUNT = build_site(SITE)
