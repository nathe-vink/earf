# The merged design (the owner, 23 Dec: "Looks good", live's opening, the Swatches picker, the light switch), built over
# C7's pages. site_v2.rc_finish calls first_frame() before C7 replaces live's home page, then build() after C7:
#   1. the eight unlit Hemisphere pictures, from the lamps lane's masters (r32-lamps-final), by the step the lit hero
#      pictures get (site_fix._grain_save after LANCZOS to 1200 wide); each must match merge/unlit-webps.sha256;
#   2. merge/gen.py (the coordinator's mockup builder, ported) reads the copy and every specification from C7's pages,
#      checks the switch pairs (the build stops on a pair that fails) and writes the home, the 32 product pages, the
#      contact page and the 404 at their addresses, with assets/site.css and assets/site.js;
#   3. the new pictures into img/rc/, the brand's small marks, spin sheets and icons into brand/, Instrument Serif into
#      fonts/.
import hashlib, html, json, os, re, runpy, shutil, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
MERGE = os.path.join(HERE, 'merge')
# the lamps lane's unlit masters (23 Dec, Ember 1cca3a5c9e to Smoke 0b50fd736d): one commit that holds all eight
UNLIT_GIT = ('0b50fd736d0a55eb2f8e8c9c7b1e5168c91ef004', 'renders/2026-12-23/barkhorn/lamp-site/unlit/hemisphere-{t}-direct-unlit.png')
# (M3) Core's unlit twins, beside its lit pours (the owner, 24 Dec): the same commit as site_v2.CORE_GIT
CORE_UNLIT_GIT = ('ee39690c8df1035137911697d6dbb0420c9221b6', 'renders/2026-12-23/barkhorn/lamp-site/core-pours/core-{t}-unlit.png')
TINTS = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke']
ORIGIN = 'https://www.earf.world'


def first_frame(web):
    """Live's opening still (frame 0 at 200 px), from live's home page as the build has it before C7's pages."""
    s = open(os.path.join(web.SITE, 'index.html'), encoding='utf-8').read()
    m = re.search(r'\.flyer \.turn \{ display: block; width: 100%; height: 100%; background: url\((data:image/webp;base64,[A-Za-z0-9+/=]+)\) 0 0 / 100% 100% no-repeat \}', s)
    assert m, "site_merge: live's opening still is no longer in live's index.html"
    return m.group(1)


def sums(f):
    return dict(reversed(l.split()) for l in open(os.path.join(MERGE, f)) if l.strip())


def unlit(add_rc):
    import site_v2, site_fix
    from PIL import Image
    want = sums('unlit-webps.sha256') | sums('core-unlit-webps.sha256')
    for name, (sha, path) in [(f'hemisphere-{t}-unlit.webp', (UNLIT_GIT[0], UNLIT_GIT[1].format(t=t))) for t in TINTS] + \
                             [(f'core-{t}-unlit.webp', (CORE_UNLIT_GIT[0], CORE_UNLIT_GIT[1].format(t=t))) for t in TINTS]:
        im = Image.open(site_v2._git_src(sha, path)).convert('RGB')
        im = im.resize((1200, round(im.height * 1200 / im.width)), Image.LANCZOS)
        out = os.path.join(add_rc, name)
        site_fix._grain_save(im, out)
        got = hashlib.sha256(open(out, 'rb').read()).hexdigest()
        assert got == want[name], f'site_merge: {name} is {got[:12]}, not the recorded {want[name][:12]}'


def c7_page(site, path):
    f = {'/': 'index.html', '/contact': 'contact.html', '/404': '404.html'}.get(path, path.lstrip('/') + '.html')
    return f, open(os.path.join(site, f), encoding='utf-8').read()


def desc_for(site):
    """A product page's description is C7's (the one its /s/ share page carries); the others keep the mockup's."""
    def desc(path, mock):
        if path.count('/') != 2:
            return mock
        f, c7 = c7_page(site, path)
        m = re.search(r'<meta name="description" content="([^"]*)"', c7)
        assert m and m.group(1), f'site_merge: C7 {f} has no description'
        return html.unescape(m.group(1))
    return desc


def head_for(site):
    def head(path, title, desc):
        f, c7 = c7_page(site, path) if path not in ('/sent', '/privacy') else (None, '')     # (F1) pages C7 never had
        g = lambda pat: (re.search(pat, c7) or [None, ''])[1]
        image, alt = g(r'<meta property="og:image" content="([^"]*)"'), g(r'<meta property="og:image:alt" content="([^"]*)"')
        t, d = html.escape(title, quote=True), html.escape(desc, quote=True)
        icons = '''<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">'''
        fonts = '<link rel="preload" href="/fonts/instrument-serif-400-latin.woff2" as="font" type="font/woff2" crossorigin>' + (
            '\n<link rel="preload" href="/fonts/instrument-serif-400-italic-latin.woff2" as="font" type="font/woff2" crossorigin>' if path == '/' else '')
        if path == '/404':       # as C7's: no address of its own, no share card
            return f'<meta name="robots" content="noindex, nofollow">\n{icons}\n{fonts}'
        if path in ('/sent', '/privacy'):     # (F1) their own address, no share card
            return f'<meta name="robots" content="noindex, nofollow">\n{icons}\n{fonts}\n<link rel="canonical" href="{ORIGIN}{path}">'
        assert image and alt, f'site_merge: C7 {f} has no share picture'
        return f'''<meta name="robots" content="noindex, nofollow">
{icons}
{fonts}
<link rel="canonical" href="{ORIGIN}{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="EARF">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{ORIGIN}{path}">
<meta property="og:image" content="{image}">
<meta property="og:image:alt" content="{alt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{image}">'''
    return head


def core_swap(site):
    """(M3) The 50 files made from the Core masters, by the site's own steps, each as recorded."""
    for name, want in sums('core-swap.sha256').items():
        got = hashlib.sha256(open(os.path.join(site, 'img', 'rc', name), 'rb').read()).hexdigest()
        assert got == want, f'site_merge: {name} is {got[:12]}, not the recorded {want[:12]}'
    return len(sums('core-swap.sha256'))


def build(web, first):
    site = os.path.join(web.SITE, '')
    n_core = core_swap(site)
    tmp = tempfile.mkdtemp(prefix='earf-merge-')
    add_rc = os.path.join(tmp, 'rc', '')
    os.makedirs(add_rc)
    unlit(add_rc)
    legacy = open(os.path.join(MERGE, 'legacy.js'), encoding='utf-8').read().strip()
    cfg = dict(site=site, first=first, add_rc=add_rc, data=os.path.join(tmp, 'data.json'), head=head_for(site), desc=desc_for(site), legacy=legacy)
    g = runpy.run_path(os.path.join(MERGE, 'gen.py'), init_globals={'CFG': cfg})
    # the new pictures, now that every pair has passed
    for f in sorted(os.listdir(add_rc)):
        shutil.copyfile(os.path.join(add_rc, f), os.path.join(site, 'img', 'rc', f))
    # the brand's small marks, spin sheets and icons; Instrument Serif beside the site's other fonts
    for d in ('small', 'spin', 'icons'):
        dst = os.path.join(site, 'brand', d)
        if os.path.isdir(dst):
            shutil.rmtree(dst)
        shutil.copytree(os.path.join(MERGE, 'brand', d), dst)
    os.remove(os.path.join(site, 'brand', 'spin', 'spin.json'))          # read by the build only
    for f in sorted(os.listdir(os.path.join(MERGE, 'fonts'))):
        shutil.copyfile(os.path.join(MERGE, 'fonts', f), os.path.join(site, 'fonts', f))
    shutil.rmtree(tmp)
    # (M7) /brand/ cached as /img/ is (an hour, then revalidate), so the header globe's sheets come back at once; the file is
    # json.dump(indent=2) without a final newline (site_next), so a round trip keeps every other byte
    vp = os.path.join(site, 'vercel.json')
    raw = open(vp).read()
    cfg = json.loads(raw)
    assert json.dumps(cfg, indent=2) == raw, 'site_merge: vercel.json is no longer in json.dump(indent=2) form'
    hs = cfg['headers']
    if not any(r.get('source') == '/brand/(.*)' for r in hs):
        i = next(k for k, r in enumerate(hs) if r.get('source') == '/img/(.*)')
        hs.insert(i + 1, {'source': '/brand/(.*)', 'headers': [{'key': 'Cache-Control', 'value': 'public, max-age=3600, must-revalidate'}]})
        open(vp, 'w').write(json.dumps(cfg, indent=2))
    for line in g['SWITCH_LOG']:
        print('site_merge:', line)
    print(f'site_merge: home, {g["COUNT"]} product pages, contact, 404, sent and privacy; {len(g["CHECKED"])} captions and figures checked; '
          f'switches: {len(g["SWITCH_CHECKED"])}; Core files as recorded: {n_core}')
