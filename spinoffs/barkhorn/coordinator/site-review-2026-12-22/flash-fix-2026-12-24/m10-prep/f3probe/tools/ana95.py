# f3probe frame analysis of one rec95.js recording (60 fps lossless x11grab, timestamps from ffprobe + ffmpeg start).
# O = the old page as pressed (frame 2 before the press), R = the new page at rest (last frame, ~1.3 s after the press).
# Excluded everywhere: the chips row (hover / active / tap highlight) and, on desktop, the link status bubble corner.
# Per frame from the press: global blend alpha a, least squares of x-O on R-O over pixels where O and R differ (> 30),
#   outside the lazy picture boxes. Per lazy picture box in view at the kept place (from the page at rest; V2 marks flipped
#   pictures loading=eager decoding=sync):
#   dev  = mean |x - ((1-a)O + aR)| in the box (0-255): how far the screen is from the correct blend
#   flat = mean |x - ((1-a)O + aF)|, F = the best single colour for the new layer in the box (a flat fill)
#   cell = the worst 32x32 cell of |x - ((1-a)O + aR)| (device px) in the box
#   A frame is BAD for a box when dev >= 1.5 (or cell >= 6); FLAT when also flat < 0.5 dev (the new layer's box is
#   explained by one colour F, reported: the page colour where the picture should be).
# Also: first visible change (first frame after the press whose mean |x-O| outside the exclusions exceeds 0.4) and the
# settle frame (from where every frame is within 0.4 of R).
# usage: ana95.py <rundir>... (writes ana.json into each run dir, prints one line per run)
import sys, os, json, subprocess
import numpy as np
def pts(D):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'packet=pts_time', '-of', 'csv=p=0', os.path.join(D, 'cap.mkv')], capture_output=True, text=True).stdout
    return sorted(float(x.strip().strip(',')) for x in o.split() if x.strip())
def ana(D):
    M = json.load(open(os.path.join(D, 'meta.json'))); W, H = M['W'], M['H']; dsf = 2 if M['C']['dev'] == 'p' else 1
    ts = pts(D); tm = [M['tStart'] + t * 1000 for t in ts]
    gaps = [(i, round(tm[i] - tm[i - 1], 1)) for i in range(1, len(tm)) if not 8 <= tm[i] - tm[i - 1] <= 25]
    iP = next(i for i in range(len(tm)) if tm[i] >= M['tPress'])
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', os.path.join(D, 'cap.mkv'), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    F = {}; n = W * H * 3; i = 0
    while True:
        bts = p.stdout.read(n)
        if len(bts) < n: break
        if i >= iP - 2: F[i] = np.frombuffer(bts, np.uint8).reshape(H, W, 3)
        i += 1
    p.wait(); last = max(F)
    O = F[iP - 2].astype(np.float32); R = F[last].astype(np.float32)
    ex = np.zeros((H, W), bool)
    c = [int(v * dsf) for v in M['rest']['chips']]; ex[max(0, c[1] - 6):max(0, c[3] + 6), max(0, c[0] - 6):c[2] + 6] = True
    if dsf == 1: ex[H - 30:, :420] = True
    boxes = []
    for im in M['rest']['imgs']:
        if not (im['lz'] == 'lazy' or (im['lz'] == 'eager' and im['dec'] == 'sync')): continue
        x0, y0, x1, y1 = [v * dsf for v in im['r']]
        x0, y0, x1, y1 = max(0, int(np.ceil(x0))), max(0, int(np.ceil(y0))), min(W, int(x1)), min(H, int(y1))
        if x1 - x0 < 8 or y1 - y0 < 8: continue
        bm = np.zeros((H, W), bool); bm[y0:y1, x0:x1] = True; bm &= ~ex
        if bm.sum() < 64: continue
        boxes.append({'k': im['k'], 'src': im['src'], 'r': [x0, y0, x1, y1], 'm': bm})
    allbox = np.zeros((H, W), bool)
    for bx in boxes: allbox |= bx['m']
    dd = R - O; fitm = (np.abs(dd).max(2) > 30) & ~ex & ~allbox
    fs = fitm[::2, ::2]; dds = dd[::2, ::2][fs]; den = float((dds ** 2).sum())
    keepm = ~ex
    Os, Rs, ks = O[::2, ::2], R[::2, ::2], keepm[::2, ::2]; Om, Rm = float(Os.mean()), float(Rs.mean())
    for bx in boxes:
        x0, y0, x1, y1 = bx['r']; bx['mc'] = bx['m'][y0:y1, x0:x1]; bx['Oc'] = O[y0:y1, x0:x1]; bx['Rc'] = R[y0:y1, x0:x1]
    rows = []; first = None; settle = None
    for i in range(iP, last + 1):
        xs = F[i][::2, ::2].astype(np.float32)
        a = float(((xs[fs] - Os[fs]) * dds).sum() / den) if den > 0 else 0.0
        ac = min(1.0, max(0.0, a))
        dO = float(np.abs(xs - Os).mean(2)[ks].mean()); dR = float(np.abs(xs - Rs).mean(2)[ks].mean())
        if first is None and dO > 0.4: first = i
        fm = float(xs.mean()); dark = dO > 20 and dR > 20 and fm < 0.6 * min(Om, Rm)
        row = {'i': i, 't': round(tm[i] - M['tPress'], 1), 'a': round(a, 3), 'dO': round(dO, 2), 'dR': round(dR, 2), 'fm': round(fm, 1), 'dark': dark, 'b': []}
        for bx in boxes:
            x0, y0, x1, y1 = bx['r']; mc = bx['mc']; Oc, Rc = bx['Oc'], bx['Rc']
            xc = F[i][y0:y1, x0:x1].astype(np.float32)
            xb, Ob, Rb = xc[mc], Oc[mc], Rc[mc]
            E = (1 - ac) * Ob + ac * Rb
            dev = float(np.abs(xb - E).mean())
            sub = np.abs(xc - ((1 - ac) * Oc + ac * Rc)).mean(2); sub[~mc] = np.nan
            hh, ww = (sub.shape[0] // 32) * 32, (sub.shape[1] // 32) * 32
            with np.errstate(all='ignore'):
                import warnings; warnings.simplefilter('ignore')
                cell = float(np.nanmax(np.nanmean(sub[:hh, :ww].reshape(hh // 32, 32, ww // 32, 32), axis=(1, 3)))) if hh and ww else float(np.nanmean(sub))
            flat, Fc = None, None
            if ac > 0.03:
                Nimp = (xb - (1 - ac) * Ob) / ac; Fc = Nimp.mean(0)
                flat = float(np.abs(xb - ((1 - ac) * Ob + ac * Fc)).mean())
            bad = dev >= 1.5 or cell >= 6
            kind = 'ok' if not bad else ('DARK' if dark else ('FLAT' if flat is not None and flat < 0.5 * dev else 'diff'))
            row['b'].append({'k': bx['k'], 'dev': round(dev, 2), 'cell': round(cell, 1), 'flat': None if flat is None else round(flat, 2), 'F': None if Fc is None else [int(round(float(v))) for v in np.clip(Fc, 0, 255)], 'kind': kind,
                             'mean': [round(float(v), 1) for v in xb.mean(0)], 'Rmean': [round(float(v), 1) for v in Rb.mean(0)]})
        rows.append(row)
    for r in rows:
        if all(q['dR'] < 0.4 for q in rows if q['i'] >= r['i']): settle = r['i']; break
    lg = [e for e in M['log'] if e['p'] == '/%s/%s' % (M['C']['piece'], M['C']['to'])]
    g = lambda n: next((round(e['t'] - M['tPress'], 1) for e in lg if e['ev'] == n), None)
    rv = next((e for e in lg if e['ev'] == 'pagereveal'), {})
    raf1 = next((e for e in lg if e['ev'] == 'raf1'), {})
    inview = [q for q in raf1.get('imgs', []) if q['src'] in [bx['src'] for bx in boxes]]
    loads = [(e['src'], round(e['t'] - M['tPress'], 1)) for e in lg if e['ev'] == 'imgload' and e['src'] in [bx['src'] for bx in boxes]]
    badrows = [(r['t'], r['a'], q['k'], q['dev'], q['cell'], q['kind']) for r in rows for q in r['b'] if q['kind'] != 'ok']
    out = {'run': os.path.basename(D.rstrip('/')), 'case': M['CASE'], 'mode': M['MODE'], 'base': M['BASE'], 'S': M['sy'], 'n': len(tm), 'gaps': gaps, 'vt': rv.get('vt'),
           'reveal': g('pagereveal'), 'holdOn': g('holdOn'), 'holdOff': g('holdOff'), 'ready': g('ready'), 'finished': g('finished'), 'skip': g('SKIP'),
           'first': None if first is None else round(tm[first] - M['tPress'], 1), 'settle': None if settle is None else round(tm[settle] - M['tPress'], 1),
           'boxes': [{'k': bx['k'], 'src': bx['src'], 'r': bx['r'], 'area': int(bx['m'].sum())} for bx in boxes], 'inview_at_raf1': inview, 'boxload': loads,
           'bad': badrows, 'nbad': len(set(b[0] for b in badrows)), 'nflat': len(set(b[0] for b in badrows if b[5] == 'FLAT')), 'ndark': sum(1 for r in rows if r['dark']),
           'ndiff': len(set(b[0] for b in badrows if b[5] == 'diff')),
           'maxdev': max([q['dev'] for r in rows for q in r['b']] or [0]), 'maxcell': max([q['cell'] for r in rows for q in r['b']] or [0]),
           'errs': M['errs'], 'rest': {k: M['rest'][k] for k in ('u', 'sy', 'ct', 'cls', 'hs')}, 'load': M.get('loadAtPress')}
    json.dump({'summary': out, 'rows': rows}, open(os.path.join(D, 'ana.json'), 'w'), indent=1)
    return out
if __name__ == '__main__':
    for D in sys.argv[1:]:
        try: o = ana(D)
        except Exception as e: print(os.path.basename(D.rstrip('/')), 'ANA-ERR', repr(e)); continue
        bl = ' '.join(f"[{b[0]:.0f}ms a{b[1]:.2f} dev{b[3]} cell{b[4]} {b[5]}]" for b in o['bad'][:8])
        print(f"{o['run']:24s} vt {o['vt']!s:5s} gaps {len(o['gaps'])} reveal {o['reveal']} hold {o['holdOn']}..{o['holdOff']} ready {o['ready']} fin {o['finished']} first {o['first']} settle {o['settle']} | bad {o['nbad']} flat {o['nflat']} dark {o['ndark']} diff {o['ndiff']} maxdev {o['maxdev']} maxcell {o['maxcell']} | {bl} | load@raf1 {[(q['c'], q['nw'], q['lz'], q['dec']) for q in o['inview_at_raf1']]} boxload {o['boxload']} errs {len(o['errs'])}")
