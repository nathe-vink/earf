# Checks every text pair in the palette against WCAG AA (4.5:1 body text), and the logo against 3:1 (brand card).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palette import COLORS, PAPER, NIGHT, LOGO, cr, logo_ink
rows, bad = [], 0
print(f"{'color':7} {'wash':8} {'ink/wash':>8} {'deep':>9} {'pale':>9} {'block':>9} {'button':>9} {'hi/night':>9} {'logo':>14}")
for d in COLORS:
    pairs = [cr(d['ink'], d['wash']), cr(d['on_deep'], d['deep']), cr(d['on_pale'], d['pale']), cr(d['blk_ink'], d['blk']), cr(d['btn_ink'], d['btn']), cr(d['hi'], NIGHT)]
    ink, lc = logo_ink(d['wash'])
    flag = [p < 4.5 for p in pairs] + [lc < 3]
    bad += sum(flag)
    print(f"{d['name']:7} {d['wash']:8} " + ' '.join(f"{p:8.2f}{'!' if p < 4.5 else ' '}" for p in pairs) + f" {ink:>6} {lc:5.2f}{'!' if lc < 3 else ''}")
print('paper ink', round(cr('#1C1A18', PAPER), 2), ' night ink', round(cr('#F6F5F2', NIGHT), 2), ' paper soft #5b5650', round(cr('#5b5650', PAPER), 2))
# pairs set on the renders' own dark floors and the About quote
LAMP, COREBAND, FLOOR = '#231e1c', '#1b1b1b', '#2b2522'   # band colors, and a lighter floor sampled under the names
extra = [('lumens on lamp band', '#D9D1C8', LAMP), ('lumens on the lit floor (lightest)', '#D9D1C8', FLOOR), ('lumens on core band', '#D9D1C8', COREBAND)]
for d in COLORS:
    extra += [(d['name'] + ' name on lamp floor', d['hi'], FLOOR), (d['name'] + ' name on core band', d['hi'], COREBAND)]
from palette import BY
extra += [('About quote: fire on Smoke', BY['smoke']['blk'], BY['smoke']['wash']), ('About text on Smoke', BY['smoke']['ink'], BY['smoke']['wash']),
          ('room caption on night', '#F1ECE5', NIGHT), ('paper text', LOGO['black'], PAPER)]
low = min(extra, key=lambda e: cr(e[1], e[2]))
for name, a, b in extra:
    r = cr(a, b); bad += r < 4.5
    if r < 5: print(f'  {name}: {r:.2f}')
print('lowest of the rendered extras:', low[0], round(cr(low[1], low[2]), 2))
print('FAILS:', bad)
