#!/usr/bin/env python3
"""(F1, hardened in F1b) The contact form's release check: run on the built site before it ships. Exit 1 on any of:
gen.py's FORM_KEY not a UUID; not exactly 34 data-form forms; a form whose access_key differs from gen.py's (a stale
build, or one page with an empty key); any other form that posts to Web3Forms; privacy.html missing, without
"Effective <Month> <D>, <YYYY>", or with a "[" placeholder; RETENTION not one of the two agreed strings. Exit 0 otherwise.
Usage: python3 merge/checks/f1-release.py [site dir] [gen.py]"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
site = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'site')
genp = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', 'gen.py')
UUID = re.compile(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', re.I)
MONTHS = 'January|February|March|April|May|June|July|August|September|October|November|December'
fails = []
gen = open(genp, encoding='utf-8').read()
m = re.search(r"^FORM_KEY = '([^']*)'", gen, re.M)
key = m.group(1) if m else None
if key is None or not UUID.fullmatch(key):
    fails.append(f'gen.py: FORM_KEY is not a UUID ({key!r})')
r = re.search(r"^RETENTIONS = \('([^']*)', '([^']*)'\)", gen, re.M)
ri = re.search(r"^RETENTION = RETENTIONS\[(\d)\]", gen, re.M)
if not r or (r.group(1), r.group(2)) != ('up to three years', '30 days') or not ri or int(ri.group(1)) not in (0, 1):
    fails.append('gen.py: RETENTION is not "up to three years" or "30 days"')
forms = 0
for root, _, files in os.walk(site):
    for f in sorted(files):
        if not f.endswith('.html'):
            continue
        rel = os.path.relpath(os.path.join(root, f), site)
        s = open(os.path.join(root, f), encoding='utf-8').read()
        ours = re.findall(r'<form\b[^>]*\bdata-form\b.*?</form>', s, re.S)
        forms += len(ours)
        for form in ours:
            k = re.search(r'name="access_key" value="([^"]*)"', form)
            if not k or k.group(1) != key:
                fails.append(f'{rel}: access_key {k.group(1) if k else None!r} is not gen.py\'s FORM_KEY')
        others = [x for x in re.findall(r'<form\b[^>]*>', s) if 'data-form' not in x and 'web3forms' in x]
        if others:
            fails.append(f'{rel}: a form posting to Web3Forms without data-form')
pp = os.path.join(site, 'privacy.html')
if not os.path.exists(pp):
    fails.append('privacy.html is missing')
else:
    s = open(pp, encoding='utf-8').read()
    if not re.search(rf'Effective ({MONTHS}) [1-9]\d?, 20\d\d<', s):
        fails.append('privacy.html: no "Effective <Month> <D>, <YYYY>"')
    body = re.sub(r'<[^>]+>', ' ', s[s.find('<body'):])
    if '[' in body:
        fails.append('privacy.html: a "[" placeholder is left')
if forms != 34:
    fails.append(f'{forms} data-form forms, not 34')
print(f'f1-release: {forms} forms; ' + ('FAIL' if fails else 'PASS'))
for x in fails[:12]:
    print('  ', x)
if len(fails) > 12:
    print(f'   ... and {len(fails) - 12} more')
sys.exit(1 if fails else 0)
