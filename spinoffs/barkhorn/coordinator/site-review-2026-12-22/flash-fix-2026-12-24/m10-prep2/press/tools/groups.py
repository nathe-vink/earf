# compact table: phase groups x trees, per (piece, target, press length, input). Cells: delivered/lost/doubled/wrong of n
import sys, json, collections, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ana.py')).read().split("rows = []")[0]
files = [a for a in sys.argv[1:] if not a.startswith('--')]
exec(src.replace("args = [a for a in sys.argv[1:] if not a.startswith('--')]", "args = []"))
rows = []
for f in files:
    for l in open(f):
        r = json.loads(l)
        if r.get('kind') == 'run': rows.append(classify(r))
def grp(x):
    b = x['bucket']
    if b == 'pre-swap': return '1 before pageswap'
    if not b.startswith('r+'): return '2 pageswap-reveal'
    d = x['dr']
    if d < 40: return '3 reveal+0-40'
    if d < 100: return '4 reveal+40-100'
    if d < 250: return '5 reveal+100-250'
    return '6 reveal+250 and later'
LOST = ('lost', 'noeffect', 'inert')
TREES = [t for t in ['M7C', 'M9', 'VA', 'VB', 'VC', 'VC2', 'VD'] if any(x['tree'] == t for x in rows)]
G = ['1 before pageswap', '2 pageswap-reveal', '3 reveal+0-40', '4 reveal+40-100', '5 reveal+100-250', '6 reveal+250 and later']
keys = sorted(set((x['piece'], x['target'], x['dur'], x['input']) for x in rows))
if '--pool-input' in sys.argv: keys = sorted(set((x['piece'], x['target'], x['dur'], '*') for x in rows))
for key in keys:
    sub = [x for x in rows if (x['piece'], x['target'], x['dur']) == key[:3] and (key[3] == '*' or x['input'] == key[3])]
    tr = [t for t in TREES if any(x['tree'] == t for x in sub)]
    print('\n%s %s %dms %s (%d runs)  delivered/lost/doubled/wrong of n' % (key + (len(sub),)))
    print('%-24s' % 'phase of the press' + ''.join('%-15s' % t for t in tr))
    for g in G + ['ALL']:
        cells = []
        for t in tr:
            q = [x for x in sub if x['tree'] == t and (g == 'ALL' or grp(x) == g)]
            c = collections.Counter(x['cls'] for x in q)
            cells.append('%-15s' % (('%d/%d/%d/%d of %d' % (c['delivered'], sum(c[k] for k in LOST), c['doubled'], c['wrong'], len(q))) if q else '-'))
        print('%-24s' % g + ''.join(cells))
