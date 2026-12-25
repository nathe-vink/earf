# analyze.py (m10-oracle): breakdown of an oracle results file.
# usage: /usr/bin/python3 -I analyze.py <results.json> [<summary-out.json>]
import json, sys, collections

R = json.load(open(sys.argv[1]))
T = R['taps']
emus = R['meta']['emus']
names = [e.split('/')[-1][:-3] for e in emus]
out = {'file': sys.argv[1], 'tree': R['meta']['tree'], 'browser': R['meta'].get('browser'), 'seconds': R['meta'].get('seconds'),
       'taps': len(T), 'kinds': dict(collections.Counter(t['kind'] for t in T)),
       'repro': dict(collections.Counter(t.get('rep') for t in T if t['kind'] == 'repro')),
       'radii': dict(collections.Counter(t['r'] for t in T)),
       'viewports': dict(collections.Counter('%dx%d' % (t['vw'], t['vh']) for t in T)),
       'pages': len(set(t['page'] for t in T)),
       'chromeNoClick': sum(1 for t in T if not t['chrome']['click']),
       'chromeControlKinds': dict(collections.Counter(t['chrome']['ctlKind'] for t in T)),
       'pointerdown': {'sizeIs2r': sum(1 for t in T if t['chrome']['pd'] and t['chrome']['pd']['w'] == 2 * t['r'] and t['chrome']['pd']['h'] == 2 * t['r']),
                       'xyRaw': sum(1 for t in T if t['chrome']['pd'] and t['chrome']['pd']['x'] == t['fx'] and t['chrome']['pd']['y'] == t['fy']),
                       'targetIsClickTarget': sum(1 for t in T if t['chrome']['pd'] and t['chrome']['pd']['same'])},
       'scrollMoved': sum(1 for t in T if t.get('scrollMoved')), 'byEmu': {}}
nonrep = [t for t in T if t['kind'] != 'repro']
out['edgeFractionOfSampled'] = round(sum(1 for t in nonrep if t['kind'] == 'edge') / max(1, len(nonrep)), 4)

def cls(t, nm):
    e = t['emu'][nm]
    if e['sameCtl']:
        return 'agree'
    eh, ch = e['ctl'] != 'none', t['chrome']['ctl'] != 'none'
    return 'wrongCtl' if (eh and ch) else ('extra' if eh else 'missed')

for nm in names:
    c = collections.Counter(cls(t, nm) for t in T)
    d = {'agreeCtl': c['agree'], 'agreeExact': sum(1 for t in T if t['emu'][nm]['sameTg']), 'wrongCtl': c['wrongCtl'], 'extra': c['extra'], 'missed': c['missed'],
         'errors': sum(1 for t in T if t['emu'][nm].get('err'))}
    d['agreeCtlPct'] = round(100 * d['agreeCtl'] / len(T), 2)
    d['agreeExactPct'] = round(100 * d['agreeExact'] / len(T), 2)
    ms = sorted(t['emu'][nm]['ms'] for t in T)
    d['msMedian'] = ms[len(ms) // 2]; d['msMax'] = ms[-1]
    bad = [t for t in T if cls(t, nm) != 'agree']
    d['disagreeBy'] = {
        'kind': dict(collections.Counter(t.get('rep') or t['kind'] for t in bad)),
        'radius': dict(collections.Counter(t['r'] for t in bad)),
        'viewport': dict(collections.Counter('%dx%d' % (t['vw'], t['vh']) for t in bad)),
        'pair chrome->emu': dict(collections.Counter('%s -> %s' % (t['chrome']['ctlKind'], t['emu'][nm]['ctlKind']) for t in bad).most_common(20)),
    }
    rep = [t for t in T if t['kind'] == 'repro']
    d['repro'] = {}
    for rn in sorted(set(t['rep'] for t in rep)):
        rr = [t for t in rep if t['rep'] == rn]
        d['repro'][rn] = {'n': len(rr), 'agreeCtl': sum(1 for t in rr if cls(t, nm) == 'agree'),
                          'chrome': dict(collections.Counter(t['chrome']['ctlKind'] for t in rr)),
                          'emu': dict(collections.Counter(t['emu'][nm]['ctlKind'] for t in rr))}
    exact_only = [t for t in T if t['emu'][nm]['sameCtl'] and not t['emu'][nm]['sameTg']]
    d['exactOnlyDiffs'] = len(exact_only)
    def ex(t):
        return {'id': t['id'], 'page': t['page'], 'vp': '%dx%d' % (t['vw'], t['vh']), 'sy': t['sy'], 'kind': t.get('rep') or t['kind'], 'x': t['x'], 'y': t['y'], 'r': t['r'],
                'chrome': t['chrome']['ctl'] + ' <- ' + t['chrome']['tg'], 'emu': t['emu'][nm]['ctl'] + ' <- ' + t['emu'][nm]['tg'], 'class': cls(t, nm)}
    d['examples'] = {k: [ex(t) for t in bad if cls(t, nm) == k][:12] for k in ('wrongCtl', 'extra', 'missed')}
    d['examples']['exactOnly'] = [ex(t) for t in exact_only][:12]
    out['byEmu'][nm] = d

s = json.dumps(out, indent=1)
if len(sys.argv) > 2:
    open(sys.argv[2], 'w').write(s)
print(s[:12000])
