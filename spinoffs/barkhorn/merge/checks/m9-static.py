# static checks on a built site: local references resolve (clean URLs), noindex in every page, robots.txt and vercel.json locks
import os, re, sys, json, glob
D = sys.argv[1]; pages = glob.glob(D + '/**/*.html', recursive=True); refs = bad = 0; badl = []
def ok(u):
    u = u.split('#')[0].split('?')[0]
    if not u or not u.startswith('/') or u.startswith('//'): return True
    f = D + u
    return os.path.isfile(f) or os.path.isfile(f + '.html') or os.path.isfile(os.path.join(f, 'index.html'))
for p in pages:
    h = open(p, encoding='utf-8').read()
    for u in re.findall(r'(?:href|src|poster)="([^"]+)"', h) + [x.strip().split(' ')[0] for s in re.findall(r'srcset="([^"]+)"', h) for x in s.split(',')] + re.findall(r'url\((/[^)]+)\)', h):
        if u.startswith('/') and not u.startswith('//'):
            refs += 1
            if not ok(u): bad += 1; badl.append((p, u))
for c in glob.glob(D + '/assets/*.css'):
    for u in re.findall(r'url\(["\']?(/[^)"\']+)', open(c).read()): refs += 1; bad += 0 if ok(u) else 1
ni = sum(1 for p in pages if re.search(r'<meta name="robots" content="[^"]*noindex', open(p).read()))
rb = open(D + '/robots.txt').read(); vj = json.load(open(D + '/vercel.json'))
xr = any(h.get('key', '').lower() == 'x-robots-tag' and 'noindex' in h.get('value', '') for r in vj.get('headers', []) for h in r.get('headers', []))
print(f'pages {len(pages)}; local refs {refs}, unresolved {bad} {badl[:3]}; noindex meta {ni}/{len(pages)}; robots.txt Disallow / {"Disallow: /" in rb}; vercel.json X-Robots-Tag noindex {xr}')
