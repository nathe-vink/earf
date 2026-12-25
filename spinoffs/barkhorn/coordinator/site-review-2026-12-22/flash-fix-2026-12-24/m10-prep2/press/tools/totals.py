# totals per tree, input and phase group over all cases (pieces, targets, press lengths)
import sys, json, collections, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ana.py')).read().split("rows = []")[0]
exec(src.replace("args = [a for a in sys.argv[1:] if not a.startswith('--')]", "args = []"))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'groups.py')).read().split("rows = []")[0].split("def grp")[1].join(["def grp", ""]) if False else "")
def grp(x):
    b = x['bucket']
    if b == 'pre-swap': return '1 before pageswap'
    if not b.startswith('r+'): return '2 pageswap-reveal'
    d = x['dr']
    if d < 40: return '3 reveal+0-40'
    if d < 100: return '4 reveal+40-100'
    if d < 250: return '5 reveal+100-250'
    return '6 reveal+250 and later'
rows = []
for f in sys.argv[1:]:
    for l in open(f):
        r = json.loads(l)
        if r.get('kind') == 'run': rows.append(classify(r))
LOST = ('lost', 'noeffect', 'inert')
TREES = [t for t in ['M7C', 'M9', 'VA', 'VB'] if any(x['tree'] == t for x in rows)]
for inp in ['cdp', 'x11', '*']:
    print('\ninput=%s  all pieces/targets/lengths; delivered/lost/doubled/wrong of n' % inp)
    print('%-24s' % 'phase' + ''.join('%-17s' % t for t in TREES))
    for g in ['1 before pageswap', '2 pageswap-reveal', '3 reveal+0-40', '4 reveal+40-100', '5 reveal+100-250', '6 reveal+250 and later', 'ALL']:
        cells = []
        for t in TREES:
            q = [x for x in rows if x['tree'] == t and (inp == '*' or x['input'] == inp) and (g == 'ALL' or grp(x) == g)]
            c = collections.Counter(x['cls'] for x in q)
            cells.append('%-17s' % ('%d/%d/%d/%d of %d' % (c['delivered'], sum(c[k] for k in LOST), c['doubled'], c['wrong'], len(q))))
        print('%-24s' % g + ''.join(cells))
    q = [x for x in rows if (inp == '*' or x['input'] == inp) and grp(x) == '4 reveal+40-100' and x['cls'] in LOST]
    print('  lost in reveal+40-100 by pattern:', dict(collections.Counter((x['tree'], x['reached'] or '(nothing)') for x in q)))
