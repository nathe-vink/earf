# summarize oracle runs: per variant, disagreements by kind (different control / control where Chromium has none / none where Chromium has a control)
import json, sys, collections
rows = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
nv = len(rows[0]['v']); print('taps', len(rows), 'no click (excluded):', sum(r['oracle'] == 'noclick' for r in rows))
for i in range(nv):
    c = collections.Counter(); ex = collections.defaultdict(list)
    for r in rows:
        if r['oracle'] == 'noclick': continue
        e = r['v'][i]['r']; e = r['raw'] if e == 'noadj' else e; o = r['oracle']
        k = 'agree' if e == o else ('different control' if e != 'none' and o != 'none' else ('control where Chromium has none' if e != 'none' else 'none where Chromium has a control'))
        c[k] += 1
        if k != 'agree': ex[k].append(r)
    print('variant', i, dict(c), 'max ms', max(r['v'][i]['ms'] for r in rows))
    for k, L in ex.items():
        for r in L[:12]: print('   ', k, '|', r['vp'], r['piece'], r['col'], r['mode'], 'sy', r['sy'], 'rad', r['rad'], r['kind'], r['x'], r['y'], '| raw', r['raw'][:28], '| chromium', r['oracle'][:34], '| ta', r['v'][i]['r'][:34])
