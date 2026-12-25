# e96/dark summary of ana96.json files: per mode x case x variant, whole-viewport DARK runs/frames/duration/position,
# flat picture frames as ana95 counts them, partial dark frames, the probe's own dark flag (dark95) for comparison,
# Fisher exact two-sided p-values for runs with >= 1 DARK frame (V2 vs V0, V2S vs V0, V2 vs M7C, V0 vs M7C, plus V2S vs M7C),
# and the load / timing covariates of dark against clean runs.
# Gapped recordings (dirs with -gap) are skipped (they were recorded again).
# usage: sum96.py <out.json> <rundir-glob>...
import sys, os, json, glob, math, statistics as st
out, pats = sys.argv[1], sys.argv[2:]
runs = []
for pat in pats:
    for D in sorted(glob.glob(pat)):
        if '-gap' in os.path.basename(D) or not os.path.exists(os.path.join(D, 'ana96.json')): continue
        s = json.load(open(os.path.join(D, 'ana96.json')))['summary']; s['dir'] = D; runs.append(s)
def fisher(a, b, c, d):
    """two-sided Fisher exact p for [[a, b], [c, d]] (sum of the probabilities of all tables as or less likely)"""
    r1, r2, c1, n = a + b, c + d, a + c, a + b + c + d
    def pr(x): return math.comb(r1, x) * math.comb(r2, c1 - x) / math.comb(n, c1)
    p0 = pr(a); lo, hi = max(0, c1 - r2), min(r1, c1)
    return min(1.0, sum(pr(x) for x in range(lo, hi + 1) if pr(x) <= p0 * (1 + 1e-7)))
def med(v): v = [x for x in v if x is not None]; return round(st.median(v), 2) if v else None
def mwu(x, y):
    """Mann-Whitney U (x vs y), two-sided p by the normal approximation with tie correction; None if too small"""
    if not x or not y: return None
    allv = sorted([(v, 0) for v in x] + [(v, 1) for v in y]); ranks = {}; i = 0; N = len(allv); tie = 0
    rk = [0.0] * N
    while i < N:
        j = i
        while j + 1 < N and allv[j + 1][0] == allv[i][0]: j += 1
        for k in range(i, j + 1): rk[k] = (i + j) / 2 + 1
        t = j - i + 1; tie += t ** 3 - t; i = j + 1
    R1 = sum(rk[k] for k in range(N) if allv[k][1] == 0); n1, n2 = len(x), len(y)
    U = R1 - n1 * (n1 + 1) / 2; mu = n1 * n2 / 2
    sd = math.sqrt(n1 * n2 / 12 * ((N + 1) - tie / (N * (N - 1)))) if N > 1 else 0
    if sd == 0: return {'U': U, 'p': None}
    z = (U - mu) / sd; p = math.erfc(abs(z) / math.sqrt(2))
    return {'U': round(U, 1), 'z': round(z, 2), 'p': round(p, 4), 'n1': n1, 'n2': n2}
L = lambda r: float(r['loads']['press'].split()[0]) if r.get('loads', {}).get('press') else None
groups = {}
for r in runs:
    v = r['run'].split('-')[0]; groups.setdefault((r['mode'], r['case'], v), []).append(r)
table = []
hdr = f"{'mode':6s} {'case':7s} {'var':4s} runs vt | DARK runs frames ms | dark95 runs | part runs | flat runs frames | gaps off-steps | load@press med [min-max] | reveal med | first med"
print(hdr)
for (mode, case, v), rs in sorted(groups.items()):
    row = {'mode': mode, 'case': case, 'var': v, 'runs': len(rs),
           'dark_runs': sum(1 for r in rs if r['ndark']), 'dark_frames': sum(r['ndark'] for r in rs), 'dark_ms': round(sum(r['dark_ms'] for r in rs), 1),
           'dark95_runs': sum(1 for r in rs if r['ndark95']), 'dark95_frames': sum(r['ndark95'] for r in rs),
           'part_runs': sum(1 for r in rs if r['npart']), 'part_frames': sum(r['npart'] for r in rs),
           'flat_runs': sum(1 for r in rs if r['nflat']), 'flat_frames': sum(r['nflat'] for r in rs), 'maxdev': max(r['maxdev'] for r in rs),
           'gaps': sum(len(r['gaps']) for r in rs), 'off_steps': sum(r['steps']['n_off'] for r in rs),
           'step_min': min(r['steps']['min'] for r in rs), 'step_max': max(r['steps']['max'] for r in rs),
           'vt_runs': sum(1 for r in rs if r['vt']),
           'load_med': med([L(r) for r in rs]), 'load_min': min(L(r) for r in rs), 'load_max': max(L(r) for r in rs),
           'reveal_med': med([r['reveal'] for r in rs]), 'first_med': med([r['first'] for r in rs]),
           'errs': sum(len(r['errs']) for r in rs),
           'dark_list': [{'run': r['run'], 'load': L(r), 'reveal': r['reveal'], 'first': r['first'], 'stretches': r['dark']} for r in rs if r['ndark']],
           'part_list': [{'run': r['run'], 'part': r['part']} for r in rs if r['npart']],
           'runs_list': [r['run'] for r in rs]}
    table.append(row)
    print(f"{mode:6s} {case:7s} {v:4s} {row['runs']:4d} {row['vt_runs']:2d} | {row['dark_runs']:4d} {row['dark_frames']:6d} {row['dark_ms']:6.0f} | {row['dark95_runs']:4d} | {row['part_runs']:4d} | {row['flat_runs']:4d} {row['flat_frames']:5d} | {row['gaps']} {row['off_steps']} | {row['load_med']} [{row['load_min']}-{row['load_max']}] | {row['reveal_med']} | {row['first_med']}")
# Fisher tests
G = {(t['mode'], t['case'], t['var']): t for t in table}
pairs = [('V2', 'V0'), ('V2S', 'V0'), ('V2', 'M7C'), ('V0', 'M7C'), ('V2S', 'M7C')]
tests = []
def addtest(label, a_runs, a_n, b_runs, b_n, A, B):
    p = fisher(a_runs, a_n - a_runs, b_runs, b_n - b_runs)
    tests.append({'set': label, 'A': A, 'B': B, 'A_dark': a_runs, 'A_n': a_n, 'B_dark': b_runs, 'B_n': b_n, 'p': round(p, 4)})
for mode, case in sorted({(t['mode'], t['case']) for t in table}):
    for A, B in pairs:
        a, b = G.get((mode, case, A)), G.get((mode, case, B))
        if a and b: addtest(f'{mode} {case}', a['dark_runs'], a['runs'], b['dark_runs'], b['runs'], A, B)
gl = [t for t in table if t['mode'] == 'glide']
if gl:
    for A, B in pairs:
        a = [t for t in gl if t['var'] == A]; b = [t for t in gl if t['var'] == B]
        if a and b: addtest('glide both cases', sum(t['dark_runs'] for t in a), sum(t['runs'] for t in a), sum(t['dark_runs'] for t in b), sum(t['runs'] for t in b), A, B)
print('\nFisher exact, runs with >= 1 whole-viewport DARK frame (two-sided):')
for t in tests: print(f"  {t['set']:18s} {t['A']:4s} {t['A_dark']}/{t['A_n']} vs {t['B']:4s} {t['B_dark']}/{t['B_n']}  p = {t['p']}")
# load and timing covariates (all dropped cuts = glide + gcold; and per variant)
cov = {}
def covset(label, rs):
    d = [r for r in rs if r['ndark']]; c = [r for r in rs if not r['ndark']]
    o = {'n_dark': len(d), 'n_clean': len(c)}
    for name, f in [('load_press', L), ('load_start', lambda r: float(r['loads']['start'].split()[0]) if r['loads'].get('start') else None),
                    ('reveal', lambda r: r['reveal']), ('first', lambda r: r['first']), ('raf_max_step', lambda r: r['raf']['max_step_first6'])]:
        xd = [f(r) for r in d if f(r) is not None]; xc = [f(r) for r in c if f(r) is not None]
        o[name] = {'dark_med': med(xd), 'clean_med': med(xc), 'dark_range': [min(xd), max(xd)] if xd else None, 'clean_range': [min(xc), max(xc)] if xc else None, 'mwu': mwu(xd, xc)}
    bins = [(0, 0.5), (0.5, 1.0), (1.0, 1.5), (1.5, 2.0), (2.0, 2.5), (2.5, 99)]
    o['by_load'] = [{'bin': f'{lo}-{hi}', 'runs': sum(1 for r in rs if lo <= L(r) < hi), 'dark_runs': sum(1 for r in rs if lo <= L(r) < hi and r['ndark'])} for lo, hi in bins]
    o['reveal_rs'] = {k: [sum(1 for r in d if r['reveal_rs'] == k), sum(1 for r in c if r['reveal_rs'] == k)] for k in sorted({r['reveal_rs'] for r in rs if r['reveal_rs']})}
    cov[label] = o
cuts = [r for r in runs if r['mode'] in ('glide', 'gcold')]
covset('all dropped cuts', cuts)
for v in sorted({r['run'].split('-')[0] for r in cuts}): covset('dropped cuts ' + v, [r for r in cuts if r['run'].startswith(v + '-')])
print('\nLoad / timing, dark vs clean runs:')
for k, o in cov.items():
    print(f"  {k}: dark {o['n_dark']} clean {o['n_clean']}; load@press med {o['load_press']['dark_med']} vs {o['load_press']['clean_med']} (MWU {o['load_press']['mwu']}); reveal {o['reveal']['dark_med']} vs {o['reveal']['clean_med']}; rAF max step {o['raf_max_step']['dark_med']} vs {o['raf_max_step']['clean_med']}")
    print('     by load bin: ' + ', '.join(f"{b['bin']}: {b['dark_runs']}/{b['runs']}" for b in o['by_load']) + f"; readyState at reveal (dark, clean) {o['reveal_rs']}")
json.dump({'table': table, 'fisher': tests, 'covariates': cov, 'n_runs': len(runs)}, open(out, 'w'), indent=1)
