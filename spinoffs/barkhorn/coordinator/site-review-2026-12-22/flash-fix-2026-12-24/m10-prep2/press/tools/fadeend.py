# when does the fade end for a press that lands on <html> during it? finished minus the press's pointerdown and pointerup
import sys, json, statistics as S, collections
D = collections.defaultdict(list)
for f in sys.argv[1:]:
    for l in open(f):
        r = json.loads(l)
        if r.get('kind') != 'run': continue
        L = r['st']['log']; to = '/' + r['piece'] + '/' + r['to']
        rev = next((e for e in L if e['ev'] == 'pagereveal' and e['p'] == to), None)
        fin = next((e for e in L if e['ev'] in ('finished', 'finishedRej') and e['p'] == to), None)
        pd = next((e for e in L if e['ev'] == 'pointerdown' and e['t'] >= r['tDown'] - 3 and e['p'] == to), None)
        pu = next((e for e in L if e['ev'] == 'pointerup' and pd and e['t'] >= pd['t'] and e['p'] == to), None)
        if not (rev and rev['vt'] and fin and pd and pd['tg'] == 'HTML'): continue
        if fin['t'] < pd['t'] - 1: continue
        D[(r['tree'], r['dur'])].append((fin['t'] - pd['t'], (fin['t'] - pu['t']) if pu else None, fin['t'] - rev['t']))
for k in sorted(D):
    v = D[k]; a = [x[0] for x in v]; b = [x[1] for x in v if x[1] is not None]
    nat = [x for x in v if x[2] > 200]
    print('%-4s %3dms n=%3d  finished - pointerdown: median %6.1f [%6.1f..%6.1f]   finished - pointerup: %s   (fade ran >200 ms after reveal in %d)' % (
        k[0], k[1], len(v), S.median(a), min(a), max(a), ('median %.1f [%.1f..%.1f]' % (S.median(b), min(b), max(b))) if b else '-', len(nat)))
