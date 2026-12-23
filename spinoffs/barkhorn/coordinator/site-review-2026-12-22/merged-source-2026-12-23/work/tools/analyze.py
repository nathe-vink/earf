# Reads a recording's samples.json and reports, frame by frame, which pose each globe drew.
# python3 analyze.py <samples.json> [--csv out.csv]
# Colour frames: 4 sheets of 6 x 5 tiles (k = sheet * 30 + row * 6 + col); one-colour: 10 x 4 cells (j = row * 10 + col).
import json, sys, re, math

def colour_k(bp):
    """The colour tile drawn from a multi-layer background-position (one layer per loaded sheet, the others parked at
    -9999px). None if nothing is drawn from the sheets (the inline still, or no frames)."""
    if not bp:
        return None
    layers = [l.strip() for l in bp.split(',')]
    for i, l in enumerate(layers):
        if '-9999px' in l:
            continue
        m = re.match(r'([\d.]+)% ([\d.]+)%', l)
        if not m:
            return None
        col, row = round(float(m.group(1)) / 20), round(float(m.group(2)) / 25)
        return i * 30 + row * 6 + col
    return None

def mono_j(bp):
    if not bp:
        return None
    m = re.match(r'([\d.]+)% ([\d.]+)%', bp.strip())
    if not m:
        return None
    col, row = round(float(m.group(1)) * 9 / 100), round(float(m.group(2)) * 3 / 100)
    return row * 10 + col

def load(p):
    d = json.load(open(p))
    S = d['rec']['s']
    rows = []
    for s in S:
        fl, tg, sp, spin = s.get('fl'), s.get('tg'), s.get('sp'), s.get('spin')
        r = dict(t=s['ts'], cls=s['cls'])
        r['fk'] = colour_k(fl['bp']) if fl else None
        r['fstill'] = bool(fl) and r['fk'] is None
        r['fop'] = float(fl['op']) if fl else None
        r['fbox'] = fl['box'] if fl else None
        r['tk'] = colour_k(tg['bp']) if tg and tg.get('nl') else None
        r['tvis'] = tg['vis'] if tg else None
        r['tbox'] = tg['box'] if tg else None
        r['sj'] = mono_j(spin['bp']) if spin else None
        r['svis'] = spin['vis'] if spin else None
        r['pvis'] = s['pic']['vis'] if s.get('pic') else None
        r['brand'] = s.get('brand')
        r['splash'] = sp['clip'] if sp else None
        r['spbg'] = sp['bg'] if sp else None
        r['G'] = s.get('G')
        rows.append(r)
    return d, rows

def header_pose(r):
    """What the header globe shows: ('colour', k) on live, ('mono', j) when its spin layer is visible, ('still', 0)."""
    if r['tvis'] != 'visible':
        return None
    if r['sj'] is not None and r['svis'] == 'visible':
        return ('mono', r['sj'])
    if r['tk'] is not None:
        return ('colour', r['tk'])
    return ('still', 0)

if __name__ == '__main__':
    d, rows = load(sys.argv[1])
    t_first = next((r['t'] for r in rows if r['fk'] is not None), None)
    print('frames sampled:', len(rows), ' first colour tile drawn at %.1f ms' % t_first if t_first else '')
    prev = None
    for r in rows:
        key = (r['fk'], r['fstill'], r['tvis'], header_pose(r), r['splash'] is not None, round(r['fop'] or 0, 2))
        if key != prev:
            hp = header_pose(r)
            print(f"{r['t']:8.1f}  flyer {'still' if r['fstill'] else r['fk']!s:>5} op {r['fop']}  header {hp}  splash {'on' if r['splash'] else '--'}  box {['%.1f' % v for v in r['fbox']] if r['fbox'] else None}  cls {r['cls']}")
            prev = key
