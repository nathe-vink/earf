# make a batch file: python3 -I mkbatch.py <out.json> <input cdp|x11> <trees csv name=port> <pieces csv> <targets csv> <durs csv> <offsets spec> [reps] [seed]
# offsets spec: comma list, or a:b:step ranges joined by '+'
import sys, json, random
out, inp, trees, pieces, targets, durs, offs = sys.argv[1:8]
reps = int(sys.argv[8]) if len(sys.argv) > 8 else 1
seed = int(sys.argv[9]) if len(sys.argv) > 9 else 1
T = [t.split('=') for t in trees.split(',')]
CASES = {'hemisphere': ('haze', 'fog'), 'core': ('ice', 'fog')}
def offsets(spec):
    o = []
    for part in spec.split('+'):
        if ':' in part:
            a, b, s = map(int, part.split(':')); o += list(range(a, b + 1, s))
        else: o += [int(x) for x in part.split(',') if x]
    return sorted(set(o))
OFF = offsets(offs)
runs = []
rnd = random.Random(seed)
for rep in range(reps):
    block = []
    for pc in pieces.split(','):
        for tg in targets.split(','):
            for d in durs.split(','):
                for off in OFF:
                    grp = []
                    for name, port in T:
                        S = 300 if tg != 'summary' else 1900
                        grp.append(dict(tree=name, base='http://127.0.0.1:%s' % port, piece=pc, frm=None, target=tg, dur=int(d), off=off, rep=rep, S=S))
                    rnd.shuffle(grp)
                    block.append(grp)
    rnd.shuffle(block)
    for g in block:
        for r in g:
            r['from'], r['to'] = CASES[r['piece']]; del r['frm']; runs.append(r)
json.dump({'input': inp, 'runs': runs}, open(out, 'w'), indent=0)
print(out, inp, len(runs), 'runs; offsets', OFF)
