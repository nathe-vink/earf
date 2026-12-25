# f3probe (d): pagereveal -> all in-view decode() resolved, per variant x case (timing runs, no video). The page called
# decode() on every picture in view at the first animation frame after reveal (after keep() scrolled). Also: was the
# lazy picture already complete at that frame, and when did its load event fire (relative to reveal).
# usage: sumD.py <outjson> <rundir-glob>
import sys, json, glob, os, statistics as st
out, pat = sys.argv[1], sys.argv[2]
rows = {}
for f in sorted(glob.glob(os.path.join(pat, 'meta.json'))):
    M = json.load(open(f)); v = M['TAG'].split('-')[0]; c = M['CASE']
    to = '/%s/%s' % (M['C']['piece'], M['C']['to'])
    lg = [e for e in M['log'] if e['p'] == to]
    rv = next((e for e in lg if e['ev'] == 'pagereveal'), None)
    dec = next((e for e in lg if e['ev'] == 'decAll'), None)
    if not rv or not dec: rows.setdefault((c, v), []).append({'run': M['TAG'], 'missing': True, 'errs': M['errs']}); continue
    lazy = [q for q in dec['imgs'] if q['lz'] == 'lazy' or (q['lz'] == 'eager' and q['dec'] == 'sync')]
    lk = [q['k'] for q in lazy]
    per = {k: t for k, t, s in dec['per']}
    loads = [round(e['t'] - rv['t'], 1) for e in lg if e['ev'] == 'imgload' and e['src'] in [q['src'] for q in lazy]]
    rows.setdefault((c, v), []).append({'run': M['TAG'], 'all': dec['fromReveal'], 'called': dec['called'], 'lazy_dec': [per.get(k) for k in lk], 'lazy_complete_at_raf1': [q['c'] for q in lazy],
                                        'lazy_load_vs_reveal': loads, 'n_inview': len(dec['imgs']), 'vt': rv['vt'], 'errs': M['errs']})
res = []
print(f"{'case':7s} var  n  reveal->all decode() resolved: median [range] ms | lazy picture: complete at 1st frame | its load event vs reveal (ms) | errs")
for (c, v), rs in sorted(rows.items()):
    ok = [r for r in rs if not r.get('missing')]
    a = [r['all'] for r in ok]
    row = {'case': c, 'var': v, 'n': len(rs), 'missing': len(rs) - len(ok), 'all_med': round(st.median(a), 1) if a else None, 'all_rng': [min(a), max(a)] if a else None,
           'complete_at_raf1': sum(1 for r in ok if all(r['lazy_complete_at_raf1'])), 'loads': [r['lazy_load_vs_reveal'] for r in ok], 'errs': sum(len(r['errs']) for r in rs), 'runs': rs}
    res.append(row)
    print(f"{c:7s} {v:4s} {len(rs)}  {row['all_med']} [{row['all_rng'][0] if a else '-'}-{row['all_rng'][1] if a else '-'}] | {row['complete_at_raf1']}/{len(ok)} | {row['loads']} | {row['errs']}")
json.dump(res, open(out, 'w'), indent=1)
