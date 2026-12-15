"""Fold a frame's intersection audit (render.py SHOT --out X --clash, X.clash.json) into its report.json as `clash`:
the count over 1 mm, the worst pairs, the board joints and contained props listed apart (the coordinator, 15 Dec: zero
is the bar, as for HIDDENCAST).

    python3 clash_into.py REPORT.json CLASH.json
"""
import json, sys

r = json.load(open(sys.argv[1])); c = json.load(open(sys.argv[2]))
r['clash'] = {k: c[k] for k in ('tol_mm', 'pairs_tested', 'clashes', 'worst', 'joints', 'contained', 'soft', 'floats', 'floating') if k in c}
json.dump(r, open(sys.argv[1], 'w'), indent=1)
print('CLASH', sys.argv[1], r['clash']['clashes'], 'over', r['clash']['tol_mm'], 'mm;', len(r['clash'].get('joints', [])), 'joints,',
      len(r['clash'].get('contained', [])), 'contained,', len(r['clash'].get('soft', [])), 'soft')
