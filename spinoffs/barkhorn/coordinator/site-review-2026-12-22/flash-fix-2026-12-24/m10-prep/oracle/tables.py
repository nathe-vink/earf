# tables.py (m10-oracle): repro tables (Chromium vs each port) by viewport, scroll, radius.
# usage: /usr/bin/python3 -I tables.py <results.json>
import json, sys, collections
R = json.load(open(sys.argv[1]))
names = [e.split('/')[-1][:-3] for e in R['meta']['emus']]
T = [t for t in R['taps'] if t['kind'] == 'repro']
def short(k):
    return {'none': '-', 'menu-link': 'MENU-LINK', 'order': 'order', 'chip': 'chip', 'light': 'light'}.get(k, k)
for rep in ('gapTap-1', 'gapTap', 'gapTap+1', 'aboveLight'):
    print('==', rep, '(cells: Chromium / ' + ' / '.join(names) + ', over the 8 pages)')
    rows = collections.OrderedDict()
    for t in T:
        if t['rep'] != rep: continue
        k = ('%dx%d sy%d' % (t['vw'], t['vh'], t['sy']), t['r'])
        rows.setdefault(k, []).append(t)
    for (vp, r), ts in rows.items():
        cells = []
        for src in ['chrome'] + names:
            c = collections.Counter(short(t['chrome']['ctlKind'] if src == 'chrome' else t['emu'][src]['ctlKind']) + ('' if src == 'chrome' or t['chrome']['click'] else '') for t in ts)
            cells.append(','.join('%s%s' % (k, ('x%d' % v) if v > 1 else '') for k, v in sorted(c.items())))
        print('  %-16s r%-3d %s' % (vp, r, ' | '.join(cells)))
print('== heroTap by viewport and radius (Chromium / ports)')
rows = collections.OrderedDict()
for t in T:
    if t['rep'] != 'heroTap': continue
    rows.setdefault(('%dx%d sy%d' % (t['vw'], t['vh'], t['sy']), t['r']), []).append(t)
for (vp, r), ts in rows.items():
    cells = []
    for src in ['chrome'] + names:
        c = collections.Counter(short(t['chrome']['ctlKind'] if src == 'chrome' else t['emu'][src]['ctlKind']) for t in ts)
        cells.append(','.join('%s%s' % (k, ('x%d' % v) if v > 1 else '') for k, v in sorted(c.items())))
    print('  %-16s r%-3d n=%d  %s' % (vp, r, len(ts), ' | '.join(cells)))
