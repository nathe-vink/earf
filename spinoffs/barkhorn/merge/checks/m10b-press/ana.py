# M10b mouse presses in the fade (press.js output): per tree, for presses whose pointerdown lands on the new page, was
# the release delivered (pointerup or mouseup, and a click), and the effect; lost = pointerdown + mousedown, then nothing
import sys, json, collections
rows = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
rows = [r for r in rows if r.get('kind') == 'run']
tot = collections.defaultdict(collections.Counter); lost = collections.defaultdict(list)
for r in rows:
    L = r['st']['log']; to = '/' + r['piece'] + '/' + r['to']
    rv = next((e for e in L if e['ev'] == 'pagereveal' and e['p'] == to), None)
    ev = [e for e in L if e['t'] > r['tDown'] - 5 and e['ev'] in ('pointerdown', 'mousedown', 'pointerup', 'mouseup', 'click')]
    pd = next((e for e in ev if e['ev'] == 'pointerdown'), None)
    k = (r['tree'], r['input'])
    if not pd or pd['p'] != to: tot[k]['press not on the new page'] += 1; continue
    dr = pd['t'] - rv['t'] if rv else None
    up = any(e['ev'] in ('pointerup', 'mouseup') for e in ev); ck = [e for e in ev if e['ev'] == 'click']
    want = (r['st']['u'].endswith('/smoke') if r['target'] == 'chip' else r['st']['light'] == 'false')
    tag = 'html' if pd['tg'] == 'HTML' else 'element'
    if not up and not ck: tot[k]['LOST (down, then nothing)'] += 1; lost[k].append(round(dr, 1) if dr is not None else None)
    else: tot[k][f'delivered, down on {tag}'] += 1
    if len([e for e in ck if not e['tr']]) > 1: tot[k]['DOUBLE synthetic'] += 1
    tot[k]['effect' if want else 'no effect'] += 1
    if r['errs']: tot[k]['errors'] += 1
for k in sorted(tot): print(k, dict(tot[k]), 'lost at reveal+', lost[k])
# pointerdown time after reveal, for presses that went down on the new page, in 20 ms buckets: delivered / lost
B = collections.defaultdict(lambda: [0, 0])
for r in rows:
    L = r['st']['log']; to = '/' + r['piece'] + '/' + r['to']
    rv = next((e for e in L if e['ev'] == 'pagereveal' and e['p'] == to), None)
    ev = [e for e in L if e['t'] > r['tDown'] - 5 and e['ev'] in ('pointerdown', 'mousedown', 'pointerup', 'mouseup', 'click')]
    pd = next((e for e in ev if e['ev'] == 'pointerdown'), None)
    if not pd or pd['p'] != to or not rv: continue
    dr = pd['t'] - rv['t']; b = 'pre' if dr < 0 else '%03d-%03d' % (dr // 20 * 20, dr // 20 * 20 + 20) if dr < 200 else '200+'
    ok = any(e['ev'] in ('pointerup', 'mouseup', 'click') for e in ev)
    B[(r['tree'], r['input'], b)][0 if ok else 1] += 1
for k in sorted(B): print('  %-5s %-4s %-8s delivered %3d lost %d' % (k + tuple(B[k])))
