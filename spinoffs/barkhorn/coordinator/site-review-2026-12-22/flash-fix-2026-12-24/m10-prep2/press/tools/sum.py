# pooled summary over batches: python3 -I sum.py <out.jsonl>...  (uses ana.py's classify)
import sys, json, collections, statistics as S, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ana.py')).read().split("rows = []")[0]
sys.argv = [sys.argv[0]] + sys.argv[1:]
files = [a for a in sys.argv[1:] if not a.startswith('--')]
exec(src.replace("args = [a for a in sys.argv[1:] if not a.startswith('--')]", "args = []"))
rows = []
for f in files:
    for l in open(f):
        r = json.loads(l)
        if r.get('kind') != 'run': continue
        x = classify(r); x['file'] = os.path.basename(f); rows.append(x)
LOSTC = ('lost', 'noeffect', 'inert')
ORDER = ['pre-swap', 'swap-rev', 'swap-rev?'] + ['r+%03d' % k for k in range(0, 200, 20)] + ['r+%03d' % k for k in range(200, 300, 25)] + ['r+300+']
TREES = [t for t in ['M7C', 'M9', 'VA', 'VB', 'VC', 'VC2', 'VD'] if any(x['tree'] == t for x in rows)]
def cnt(q):
    c = collections.Counter(x['cls'] for x in q)
    return c['delivered'], sum(c[k] for k in LOSTC), c['doubled'], c['wrong'], len(q)
for key in sorted(set((x['piece'], x['target'], x['dur'], x['input']) for x in rows)):
    sub = [x for x in rows if (x['piece'], x['target'], x['dur'], x['input']) == key]
    tr = [t for t in TREES if any(x['tree'] == t for x in sub)]
    print('\n### %s %s %dms %s  (runs %d)   cells: delivered/lost/doubled/wrong of n' % (key + (len(sub),)))
    print('%-9s' % 'bucket' + ''.join('%-16s' % t for t in tr))
    for bk in ORDER:
        cells = []; anyr = False
        for t in tr:
            q = [x for x in sub if x['tree'] == t and x['bucket'] == bk]
            if q: anyr = True
            cells.append('%-16s' % ('%d/%d/%d/%d of %d' % cnt(q) if q else '-'))
        if anyr: print('%-9s' % bk + ''.join(cells))
    print('%-9s' % 'TOTAL' + ''.join('%-16s' % ('%d/%d/%d/%d of %d' % cnt([x for x in sub if x['tree'] == t])) for t in tr))
    # after-reveal region where M7C delivered everything vs each tree
    post = [x for x in sub if x['bucket'].startswith('r+') and x['bucket'] >= 'r+040']
    print('%-9s' % 'r+40..end' + ''.join('%-16s' % ('%d/%d/%d/%d of %d' % cnt([x for x in post if x['tree'] == t])) for t in tr))
print('\n# lost-run event patterns (what reached the page after the press), by tree and phase group')
for t in TREES:
    q = [x for x in rows if x['tree'] == t and x['cls'] in LOSTC]
    g = collections.Counter(((('pre-reveal' if not x['bucket'].startswith('r+') else ('r+0..40' if x['bucket'] < 'r+040' else 'r+40..')), x['reached'] or '(nothing)', x['cls']) for x in q))
    print(t, dict(sorted(g.items())))
print('\n# fade length (pagereveal -> finished, ms) when the press came after the fade ended (untouched fades)')
for t in TREES:
    q = [x['fade'] for x in rows if x['tree'] == t and x['fade'] is not None and x['dr'] is not None and x['dr'] > x['fade'] + 5]
    if q: print(t, 'n=%d median %.1f [%.1f-%.1f]' % (len(q), S.median(q), min(q), max(q)))
print('\n# first switch: transition present at reveal (vt) per tree; dropped ones by phase')
for t in TREES:
    q = [x for x in rows if x['tree'] == t and x['vt'] is not None]
    nd = [x for x in q if not x['vt']]
    print(t, 'vt on %d/%d' % (len(q) - len(nd), len(q)), 'dropped by phase', dict(collections.Counter(x['bucket'] for x in nd)))
print('\n# errors', sum(x['errs'] for x in rows), 'in', len(rows), 'runs')
