#!/usr/bin/env python3
"""(F1b) The whole-site diff gate: every file of OLD (main's site) against NEW. Fails on any change outside: the assets'
?v= hashes and their two files, the Write section (#contact), the opener's button href, the footer's Privacy link, the
contact page's description/og/twitter description; and on any file added but /sent and /privacy, or removed.
In the two asset files (F1c) only lines may be added: an old line removed or changed fails, except the opening's
old key hold in site.js. Usage: python3 f1-sitediff.py OLD NEW"""
import os, re, sys, difflib
old, new = sys.argv[1], sys.argv[2]
def files(d):
    return {os.path.relpath(os.path.join(r, f), d) for r, _, fs in os.walk(d) for f in fs}
O, N = files(old), files(new)
bad = []
added, removed = sorted(N - O), sorted(O - N)
if added != ['privacy.html', 'sent.html']:
    bad.append(f'added {added}')
if removed:
    bad.append(f'removed {removed}')
def norm(s, rel):
    s = re.sub(r'/assets/site\.(css|js)\?v=[0-9a-f]+', r'/assets/site.\1?v=*', s)
    s = re.sub(r'<section [^>]*id="contact"[^>]*>.*?</section>', '<section id="contact">*</section>', s, flags=re.S)
    s = re.sub(r'(<div class="ask"><a class="btn" href=")[^"]*(")', r'\1*\2', s)
    s = s.replace('<a class="foot-privacy" href="/privacy">Privacy</a>', '')
    if rel == 'contact.html':
        s = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*(")', r'\1*\2', s)
    return s
ALLOWED_GONE = "const hold = e => { if (e.type !== 'keydown' || KEYS.includes(e.key)) e.preventDefault(); };"
same = changed = 0
for rel in sorted(O & N):
    a, b = open(os.path.join(old, rel), 'rb').read(), open(os.path.join(new, rel), 'rb').read()
    if a == b:
        same += 1; continue
    changed += 1
    if rel in ('assets/site.css', 'assets/site.js'):
        # (F1c) the assets may only gain lines: any old line removed or changed fails, but the opening's old key hold
        gone = [l[2:] for l in difflib.ndiff(a.decode().splitlines(), b.decode().splitlines()) if l.startswith('- ')]
        gone = [l for l in gone if l.strip() != ALLOWED_GONE]
        if gone:
            bad.append(f'{rel}: {len(gone)} old line(s) removed or changed: ' + ' | '.join(t.strip()[:120] for t in gone[:3]))
        continue
    if not rel.endswith('.html'):
        bad.append(f'{rel}: changed'); continue
    x, y = norm(a.decode(), rel), norm(b.decode(), rel)
    if x != y:
        d = [l for l in difflib.unified_diff(x.splitlines(), y.splitlines(), lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
        bad.append(f'{rel}: changed outside the allowed parts: ' + ' | '.join(t[:160] for t in d[:4]))
print(f'f1-sitediff: {len(O & N)} shared files ({same} identical, {changed} changed, all changes in allowed parts: {not any(":" in b for b in bad)}); added {added}; removed {removed}')
for x in bad[:20]:
    print('  FAIL', x)
print('PASS' if not bad else 'FAIL')
sys.exit(1 if bad else 0)
