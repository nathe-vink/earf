# For trees that skip in pointerdown (M9, VC2, VD...): presses whose pointerdown reached <html> during the fade, by the
# pointerdown's time after pagereveal; did the release (pointerup) ever reach the page? usage: window.py <jsonl>...
import sys, json
rows = []
for f in sys.argv[1:]:
    for l in open(f):
        r = json.loads(l)
        if r.get('kind') != 'run': continue
        L = r['st']['log']; pc = '/' + r['piece'] + '/'
        rev = next((e for e in L if e['ev'] == 'pagereveal' and e['p'] == pc + r['to']), None)
        if not rev or not rev['vt']: continue
        pd = next((e for e in L if e['ev'] == 'pointerdown' and e['t'] >= r['tDown'] - 3 and e['p'] == pc + r['to']), None)
        if not pd or pd['tg'] != 'HTML': continue
        pu = any(e['ev'] == 'pointerup' and e['t'] >= pd['t'] and e['p'] == pc + r['to'] for e in L)
        rows.append((r['tree'], r['input'], r['piece'], r['dur'], round(pd['t'] - rev['t'], 1), pu))
for tree in sorted(set(x[0] for x in rows)):
    for inp in ('cdp', 'x11'):
        q = sorted([x for x in rows if x[0] == tree and x[1] == inp], key=lambda x: x[4])
        if not q: continue
        lost = [x[4] for x in q if not x[5]]; ok = [x[4] for x in q if x[5]]
        print('%-4s %-4s n=%3d  release lost %2d at pd=rev+%s' % (tree, inp, len(q), len(lost), lost))
        if lost:
            lo, hi = min(lost), max(lost)
            inside_ok = [v for v in ok if lo <= v <= hi]
            print('          window [%.1f, %.1f]: release arrived anyway in %d (%s); nearest ok below %.1f, above %.1f' % (lo, hi, len(inside_ok), inside_ok, max([v for v in ok if v < lo] or [float('nan')]), min([v for v in ok if v > hi] or [float('nan')])))
