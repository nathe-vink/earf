"""The guard: the site's post step applied to each LIT master must give gate/tree8's hemisphere-<tint>.webp byte for
byte. Full size: e80/calib/post.py itself (LANCZOS to 1200 wide, grain rng(7) sigma 2, WebP q90 m6), run as a separate
process. As an extra, the -800 (LANCZOS to 800, q82 m6, no grain) and -th (168 wide, q80 m6, no grain) recipes from
the master. Writes the made files into OUTDIR and prints one JSON line per tint.
Usage: /usr/bin/python3 -I guard.py MASTERS_DIR SITE_RC OUTDIR POST_PY"""
import sys, os, json, hashlib, subprocess
from PIL import Image

masters, rc, outdir, post = sys.argv[1:5]
os.makedirs(outdir, exist_ok=True)
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
for t in ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke']:
    m = os.path.join(masters, f'hemisphere-{t}-direct.png')
    r = dict(tint=t)
    full = os.path.join(outdir, f'hemisphere-{t}.webp')
    subprocess.run(['/usr/bin/python3', '-I', post, m, full, '1200'], check=True, capture_output=True)
    live = os.path.join(rc, f'hemisphere-{t}.webp')
    r['full'] = dict(made=sha(full), site=sha(live), bytes=os.path.getsize(full), identical=open(full, 'rb').read() == open(live, 'rb').read())
    im = Image.open(m).convert('RGB')
    for suf, w, q in (('-800', 800, 82), ('-th', 168, 80)):
        p = os.path.join(outdir, f'hemisphere-{t}{suf}.webp')
        im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(p, 'WEBP', quality=q, method=6)
        s = os.path.join(rc, f'hemisphere-{t}{suf}.webp')
        r[suf] = dict(identical=os.path.exists(s) and open(p, 'rb').read() == open(s, 'rb').read(), size=Image.open(s).size if os.path.exists(s) else None)
    print(json.dumps(r))
