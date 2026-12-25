# diagnostic runs (press_diag.js): for each M9 press whose pointerdown hit <html> during the fade: pointerdown time after
# reveal, after VT ready and after the first animation frame (first rAF after ready); release seen?; moves after the nudge
import sys, json
for f in sys.argv[1:]:
    for l in open(f):
        r = json.loads(l)
        if r.get('kind') != 'run': continue
        L = r['st']['log']; to = '/' + r['piece'] + '/' + r['to']
        rev = next((e for e in L if e['ev'] == 'pagereveal' and e['p'] == to), None)
        if not rev: continue
        rd = next((e for e in L if e['ev'] == 'ready' and e['p'] == to), None)
        rafs = [e['t'] for e in L if e['ev'] == 'raf' and e['p'] == to]
        f1 = next((t for t in rafs if rd and t > rd['t']), None)
        pd = next((e for e in L if e['ev'] == 'pointerdown' and e['t'] >= r['tDown'] - 3), None)
        pu = next((e for e in L if e['ev'] == 'pointerup' and pd and e['t'] >= pd['t']), None)
        mv = [e for e in L if e['ev'] in ('pointermove', 'mousemove') and r.get('tNudge') and e['t'] >= r['tNudge'] - 2]
        fin = next((e for e in L if e['ev'] in ('finished', 'finishedRej') and e['p'] == to), None)
        R = lambda e: '%+.1f' % (e - rev['t']) if e else '-'
        print('%-4s off%3d pd@rev%s (%s) ready@rev%s frame1@rev%s rafs@rev[%s] fin@rev%s | release %s | final %s | moves after nudge: %s' % (
            r['input'], r['off'], R(pd['t'] if pd else None), pd['tg'] if pd else '-', R(rd['t'] if rd else None), R(f1), ' '.join(R(t) for t in rafs[:7]),
            R(fin['t'] if fin else None), 'YES' if pu else 'NO', r['st']['u'].split('/')[2], ' '.join('%s:b%s@%+.0f' % (e['ev'][:5], e['bs'], e['t'] - r['tNudge']) for e in mv[:4])))
