# analyze-g.py (gesture-path oracle): breakdowns of oracle-g.js results, pointer-vs-gesture sizing, determinism.
# usage: /usr/bin/python3 -I analyze-g.py --runs <res-a.json>[,<res-b.json>...] [--again <res-a2.json>,...]
#                                          [--pointer <e95 res-m9-final.json>] [--out summary.json]
#   --runs    result files of one full set (e.g. M7C and M9 of run 1)
#   --again   the same set run again (determinism: same inputs -> same Chromium target and click point)
#   --pointer an earlier pointer-path (window pointerdown listener) results file on the same tree, compared tap for tap
import sys, json, collections

def argv(k, d=None):
    a = sys.argv[1:]
    return a[a.index('--' + k) + 1] if '--' + k in a else d

def load(fs):
    out = []
    for f in [x for x in (fs or '').split(',') if x]:
        R = json.load(open(f))
        for t in R['taps']:
            t['_tree'] = 'M7C' if 'tree17' in R['meta']['tree'] else ('M9' if 'tree22' in R['meta']['tree'] else R['meta']['tree'])
            t['_file'] = f
        out.append(R)
    return out

def key(t):
    return (t['_tree'] if '_tree' in t else '', t['page'], t['vw'], t['vh'], t['sy'], t.get('rep') or t['kind'], t['x'], t['y'], str(t['r']))

def classify(t, nm):
    e = t['emu'][nm]
    eh, ch = e['ctl'] != 'none', t['chrome']['ctl'] != 'none'
    if e['sameCtl']:
        return 'exact' if e['sameTg'] else 'ctl-only'
    return 'wrongCtl' if (eh and ch) else ('extra' if eh else 'missed')

def summarize(taps, names):
    S = {'taps': len(taps), 'byTree': dict(collections.Counter(t['_tree'] for t in taps)),
         'byKind': dict(collections.Counter(t.get('rep') or t['kind'] for t in taps)),
         'byShape': dict(collections.Counter(str(t['r']) for t in taps)),
         'chromeCtl': dict(collections.Counter(t['chrome']['ctlKind'] for t in taps).most_common()),
         'chromeNoClick': sum(1 for t in taps if not t['chrome']['click']),
         'scrollMoved': sum(1 for t in taps if t.get('scrollMoved')), 'emu': {}}
    edge = sum(1 for t in taps if t['kind'] == 'edge'); uni = sum(1 for t in taps if t['kind'] == 'uniform')
    S['edgeShareOfSampled'] = round(edge / max(1, edge + uni), 3)
    for nm in names:
        c = collections.Counter(classify(t, nm) for t in taps)
        d = {'exact': c['exact'], 'ctlOnly': c['ctl-only'], 'agreeCtl': c['exact'] + c['ctl-only'], 'wrongCtl': c['wrongCtl'], 'extra': c['extra'], 'missed': c['missed']}
        d['agreeCtlPct'] = round(100 * d['agreeCtl'] / max(1, len(taps)), 2); d['exactPct'] = round(100 * d['exact'] / max(1, len(taps)), 2)
        ms = sorted(t['emu'][nm].get('ms') or 0 for t in taps)
        d['msMedian'] = ms[len(ms) // 2] if ms else None; d['msMax'] = ms[-1] if ms else None
        d['errors'] = sum(1 for t in taps if t['emu'][nm].get('err'))
        byShape = collections.defaultdict(collections.Counter)
        for t in taps: byShape[str(t['r'])][classify(t, nm)] += 1
        d['byShape'] = {k: dict(v) for k, v in sorted(byShape.items())}
        byTree = collections.defaultdict(collections.Counter)
        for t in taps: byTree[t['_tree']][classify(t, nm)] += 1
        d['byTree'] = {k: dict(v) for k, v in byTree.items()}
        byKind = collections.defaultdict(collections.Counter)
        for t in taps: byKind[t.get('rep') or t['kind']][classify(t, nm)] += 1
        d['byKind'] = {k: dict(v) for k, v in byKind.items()}
        trans = collections.Counter()
        for t in taps:
            k = classify(t, nm)
            if k in ('wrongCtl', 'extra', 'missed'): trans[k + ': chrome ' + t['chrome']['ctlKind'] + ' -> port ' + t['emu'][nm]['ctlKind']] += 1
        d['transitions'] = dict(trans.most_common())
        ex = collections.defaultdict(list)
        for t in taps:
            k = classify(t, nm)
            if k != 'exact' and len(ex[k]) < 12:
                ex[k].append({'id': t['id'], 'tree': t['_tree'], 'page': t['page'], 'vp': '%dx%d' % (t['vw'], t['vh']), 'sy': t['sy'], 'kind': t.get('rep') or t['kind'],
                              'x': t['x'], 'y': t['y'], 'r': t['r'], 'chrome': t['chrome']['ctl'] + ' <- ' + t['chrome']['tg'], 'click': [t['chrome']['cx'], t['chrome']['cy'], t['chrome']['ox'], t['chrome']['oy']],
                              'port': t['emu'][nm]['ctl'] + ' <- ' + t['emu'][nm]['tg']})
        d['examples'] = dict(ex)
        S['emu'][nm] = d
    return S

def determinism(A, B):
    a = {key(t): t for t in A}; b = {key(t): t for t in B}
    common = set(a) & set(b)
    same_target = same_point = 0; diffs = []
    for k in common:
        x, y = a[k]['chrome'], b[k]['chrome']
        st = x['click'] == y['click'] and x['tgPath'] == y['tgPath'] and x['ctlPath'] == y['ctlPath']
        sp = st and [x['cx'], x['cy'], x['ox'], x['oy']] == [y['cx'], y['cy'], y['ox'], y['oy']]
        same_target += st; same_point += sp
        if not sp and len(diffs) < 20: diffs.append({'key': list(k), 'a': [x['ctl'], x['tg'], x['cx'], x['cy'], x['ox'], x['oy']], 'b': [y['ctl'], y['tg'], y['cx'], y['cy'], y['ox'], y['oy']]})
    return {'tapsA': len(A), 'tapsB': len(B), 'sameInputs': len(common), 'onlyA': len(set(a) - set(b)), 'onlyB': len(set(b) - set(a)),
            'sameTarget': same_target, 'sameTargetAndClickPoint': same_point, 'diffs': diffs}

def pointer_vs_gesture(G, P):
    # P: pointer-path results (e95 oracle, window pointerdown listener), G: gesture-path results on the same tree
    pk = {}
    for t in P['taps']:
        k = (t['page'], t['vw'], t['vh'], t['sy'], t['x'], t['y'], str(t['r']))
        pk[k] = t
    n = 0; same = 0; trans = collections.Counter(); ex = []
    byRep = collections.defaultdict(collections.Counter)
    for t in G:
        k = (t['page'], t['vw'], t['vh'], t['sy'], t['x'], t['y'], str(t['r']))
        if k not in pk: continue
        p = pk[k]; n += 1
        ok = p['chrome']['ctlPath'] == t['chrome']['ctlPath']
        same += ok
        byRep[t.get('rep') or t['kind']]['same' if ok else 'changed'] += 1
        if not ok:
            trans['pointer ' + p['chrome']['ctlKind'] + ' -> gesture ' + t['chrome']['ctlKind']] += 1
            if len(ex) < 15: ex.append({'page': t['page'], 'vp': '%dx%d' % (t['vw'], t['vh']), 'sy': t['sy'], 'kind': t.get('rep') or t['kind'], 'x': t['x'], 'y': t['y'], 'r': t['r'], 'pointerPath': p['chrome']['ctl'], 'gesturePath': t['chrome']['ctl']})
    return {'commonTaps': n, 'sameControl': same, 'changedControl': n - same, 'transitions': dict(trans.most_common()), 'byKind': {k: dict(v) for k, v in byRep.items()}, 'examples': ex}

def proofs(Rs):
    out = []
    for R in Rs:
        P = R['meta'].get('proofs', [])
        types = collections.Counter()
        for q in P:
            for ty in q['before']['types']: types[ty] += 1
        out.append({'file': R['meta'].get('tree'), 'loads': len(P), 'pointerOrTouchBefore': sum(len(q['before']['pointerOrTouch']) for q in P),
                    'pointerOrTouchAfter': sum(len(q['after']['pointerOrTouch']) for q in P), 'elementsChecked': sum(q['before']['elements'] for q in P),
                    'listenerTypesAtRest(loads)': dict(types)})
    return out

if __name__ == '__main__':
    runs = load(argv('runs')); again = load(argv('again'))
    names = list(runs[0]['meta']['emus']) if runs else []
    names = [n.split('/')[-1][:-3] if n.endswith('.js') else n.split('/')[-1] for n in names]
    taps = [t for R in runs for t in R['taps']]
    out = {'summary': summarize(taps, names), 'proofs': proofs(runs), 'seconds': [R['meta'].get('seconds') for R in runs], 'browser': runs[0]['meta'].get('browser') if runs else None}
    if again:
        out['determinism'] = determinism(taps, [t for R in again for t in R['taps']])
        out['againSummary'] = summarize([t for R in again for t in R['taps']], names)
    if argv('pointer'):
        P = json.load(open(argv('pointer')))
        out['pointerVsGesture_M9'] = pointer_vs_gesture([t for t in taps if t['_tree'] == 'M9'], P)
        out['pointerVsGesture_M7C_vs_M9pointer'] = pointer_vs_gesture([t for t in taps if t['_tree'] == 'M7C'], P)
    s = json.dumps(out, indent=1)
    if argv('out'): open(argv('out'), 'w').write(s)
    S = out['summary']
    print('taps', S['taps'], S['byTree'], 'kinds', S['byKind'], 'edge share of sampled', S['edgeShareOfSampled'])
    print('chrome controls', S['chromeCtl'], 'no click', S['chromeNoClick'], 'scroll moved', S['scrollMoved'])
    for nm, d in S['emu'].items():
        print(nm, {k: d[k] for k in ['agreeCtl', 'agreeCtlPct', 'exact', 'exactPct', 'ctlOnly', 'wrongCtl', 'extra', 'missed', 'errors', 'msMedian', 'msMax']})
        print('   by shape', json.dumps(d['byShape']))
        print('   by kind', json.dumps(d['byKind']))
        print('   transitions', json.dumps(d['transitions'])[:1500])
    print('proofs', json.dumps(out['proofs']))
    if 'determinism' in out:
        D = out['determinism']; print('determinism', {k: D[k] for k in ['tapsA', 'tapsB', 'sameInputs', 'onlyA', 'onlyB', 'sameTarget', 'sameTargetAndClickPoint']}, json.dumps(D['diffs'][:5]))
    for k in ['pointerVsGesture_M9', 'pointerVsGesture_M7C_vs_M9pointer']:
        if k in out:
            X = out[k]; print(k, {kk: X[kk] for kk in ['commonTaps', 'sameControl', 'changedControl']}, json.dumps(X['transitions']), json.dumps(X['byKind']))
