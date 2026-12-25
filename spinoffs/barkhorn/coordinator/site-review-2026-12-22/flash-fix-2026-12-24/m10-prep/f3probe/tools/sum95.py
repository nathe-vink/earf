# f3probe: summary of ana.json files per variant x case x mode. Runs with gaps (dirs ending -gapN) are skipped.
# usage: sum95.py <outjson> <rundir-glob>...
import sys, os, json, glob, statistics as st
out, pats = sys.argv[1], sys.argv[2:]
runs = []
for pat in pats:
    for D in sorted(glob.glob(pat)):
        if '-gap' in os.path.basename(D) or not os.path.exists(os.path.join(D, 'ana.json')): continue
        runs.append(json.load(open(os.path.join(D, 'ana.json')))['summary'])
def med(v): v = [x for x in v if x is not None]; return round(st.median(v), 1) if v else None
def rng(v): v = [x for x in v if x is not None]; return f"{min(v):.0f}-{max(v):.0f}" if v else '-'
groups = {}
for r in runs:
    v = r['run'].split('-')[0]
    groups.setdefault((r['mode'], r['case'], v), []).append(r)
table = []
print(f"{'mode':6s} {'case':7s} var runs vt  bad-runs bad-frames flat-runs/frames dark-runs/frames diff maxdev maxcell | first after press med [range] | first after reveal | finished after press | finished after reveal | hold ms med [range] | errs gaps")
for (mode, case, v), rs in sorted(groups.items()):
    hold = [round(r['holdOff'] - r['holdOn'], 1) if r['holdOn'] is not None and r['holdOff'] is not None else None for r in rs]
    row = {'mode': mode, 'case': case, 'var': v, 'runs': len(rs), 'vt': sum(1 for r in rs if r['vt']), 'bad_runs': sum(1 for r in rs if r['nbad']),
           'bad_frames': sum(r['nbad'] for r in rs), 'flat_frames': sum(r['nflat'] for r in rs), 'dark_frames': sum(r.get('ndark', 0) for r in rs), 'dark_runs': sum(1 for r in rs if r.get('ndark')), 'diff_frames': sum(r.get('ndiff', 0) for r in rs), 'flat_runs': sum(1 for r in rs if r['nflat']), 'maxdev': max(r['maxdev'] for r in rs), 'maxcell': max(r['maxcell'] for r in rs),
           'first_med': med([r['first'] for r in rs]), 'first_rng': rng([r['first'] for r in rs]), 'fin_med': med([r['finished'] for r in rs]), 'fin_rng': rng([r['finished'] for r in rs]),
           'reveal_med': med([r['reveal'] for r in rs]),
           'first_rv_med': med([r['first'] - r['reveal'] if r['first'] is not None and r['reveal'] is not None else None for r in rs]),
           'first_rv_rng': rng([r['first'] - r['reveal'] if r['first'] is not None and r['reveal'] is not None else None for r in rs]),
           'fin_rv_med': med([r['finished'] - r['reveal'] if r['finished'] is not None and r['reveal'] is not None else None for r in rs]),
           'fin_rv_rng': rng([r['finished'] - r['reveal'] if r['finished'] is not None and r['reveal'] is not None else None for r in rs]), 'hold_med': med(hold), 'hold_rng': rng(hold), 'settle_med': med([r['settle'] for r in rs]),
           'errs': sum(len(r['errs']) for r in rs), 'gaps': sum(len(r['gaps']) for r in rs), 'badlist': [(r['run'], r['bad']) for r in rs if r['nbad']],
           'runs_list': [r['run'] for r in rs]}
    table.append(row)
    print(f"{mode:6s} {case:7s} {v:3s} {row['runs']:4d} {row['vt']:2d}  {row['bad_runs']:8d} {row['bad_frames']:10d} {row['flat_runs']:6d}/{row['flat_frames']:<3d} {row['dark_runs']:8d}/{row['dark_frames']:<3d} {row['diff_frames']:4d} {row['maxdev']:6.1f} {row['maxcell']:7.1f} | {row['first_med']!s:6s} [{row['first_rng']}] | {row['first_rv_med']!s:6s} [{row['first_rv_rng']}] | {row['fin_med']!s:6s} [{row['fin_rng']}] | {row['fin_rv_med']!s:6s} [{row['fin_rv_rng']}] | {row['hold_med']!s:5s} [{row['hold_rng']}] | {row['errs']} {row['gaps']}")
json.dump(table, open(out, 'w'), indent=1)
