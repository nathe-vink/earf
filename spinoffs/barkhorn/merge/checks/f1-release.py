#!/usr/bin/env python3
"""(F1) The contact form's release check: run on the built site before it ships. Exit 1 while the Web3Forms access key
is empty (in gen.py or in any built form) or the privacy notice still has its date placeholder; exit 0 otherwise.
Usage: python3 merge/checks/f1-release.py [site dir]"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
site = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'site')
fails = []
gen = open(os.path.join(HERE, '..', 'gen.py'), encoding='utf-8').read()
m = re.search(r"^FORM_KEY = '([^']*)'", gen, re.M)
if not m or not m.group(1):
    fails.append('gen.py: FORM_KEY is empty')
forms = keys = 0
for root, _, files in os.walk(site):
    for f in files:
        if not f.endswith('.html'):
            continue
        s = open(os.path.join(root, f), encoding='utf-8').read()
        for form in re.findall(r'<form class="mailform".*?</form>', s, re.S):
            forms += 1
            k = re.search(r'name="access_key" value="([^"]*)"', form)
            if k and k.group(1):
                keys += 1
            else:
                fails.append(f'{os.path.relpath(os.path.join(root, f), site)}: a form with an empty access_key')
        if '[EFFECTIVE DATE]' in s:
            fails.append(f'{os.path.relpath(os.path.join(root, f), site)}: the privacy notice has no effective date')
if not forms:
    fails.append('no contact form found')
print(f'f1-release: {forms} forms, {keys} with a key; ' + ('FAIL' if fails else 'PASS'))
for x in fails[:12]:
    print('  ', x)
if len(fails) > 12:
    print(f'   ... and {len(fails) - 12} more')
sys.exit(1 if fails else 0)
