# e96/dark frame analysis of one rec96.js recording (60 fps lossless x11grab, timestamps from ffprobe + ffmpeg start).
# PART 1 is f3probe's ana95.py, unchanged in what it computes (global blend alpha a, the lazy picture boxes, BAD / FLAT /
# its own dark flag, here stored as 'dark95'), so flat picture frames are counted exactly as ana95.py counts them.
# PART 2 adds an explicit whole-viewport dark test, with every number kept per frame for a recount:
#   BG   = the dark page background: the computed root background of the new page at rest (html if not transparent,
#          else body, which the canvas then takes; logged by rec96.js); fallback rgb(18,17,20).
#   mask = the viewport without the chips row (at rest AND as pressed: M7C does not keep the place) and, on desktop, the
#          bottom-left link status bubble corner (H-30.., 0..420) - the same exclusions ana95 uses, plus the pressed row.
#   per frame, on every 2nd pixel in x and y (as ana95):
#     dO2 / dR2 = mean |x - O| / |x - R| (0-255, mean of the 3 channels) over the mask
#                 (O = the old page as pressed, frame iP-2; R = the new page at rest, the last frame)
#     fBG = share of mask pixels whose largest channel difference from BG is <= 8
#     dBG = mean |x - BG| over the mask;  fBGb = fBG in the top / middle / bottom third of the viewport
#   DARK : dO2 > 20 and dR2 > 20 and fBG >= 0.90 (the whole viewport is far from both pages and is the dark background)
#   PART : not DARK, dO2 > 5, dR2 > 5 and fBG >= max(0.20, fBG(O) + 0.15, fBG(R) + 0.15) (a large part shows it)
#   dark stretch = consecutive DARK frames; its duration = time from its first frame to the next non-DARK frame.
#   position: t after the press, t after pagereveal (page log), and its place among the changed frames (1 = the first
#   frame that differs from O, ana95's 'first', mean |x-O| > 0.4).
# Frame steps: every step between frames (ms); 'gaps' = steps outside 8-25 ms (rec95's rule), 'off' = outside 15-18.5 ms.
# usage: ana96.py <rundir>...   (writes ana96.json into each run dir, prints one line per run)
import sys, os, json, subprocess, re, warnings
import numpy as np
TOL, FDARK = 8, 0.90
def pts(D):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'packet=pts_time', '-of', 'csv=p=0', os.path.join(D, 'cap.mkv')], capture_output=True, text=True).stdout
    return sorted(float(x.strip().strip(',')) for x in o.split() if x.strip())
def rgb(s):
    m = re.match(r'rgba?\(([\d.]+),\s*([\d.]+),\s*([\d.]+)(?:,\s*([\d.]+))?\)', s or '')
    if not m: return None
    return [float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)) if m.group(4) is not None else 1.0]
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
    if i != len(tm): raise RuntimeError('decoded %d frames but ffprobe lists %d packets' % (i, len(tm)))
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
    # ---- PART 2 set-up: background colour, mask with the pressed chips row too, reference shares
    bgh, bgb = rgb(M['rest'].get('bg', {}).get('html')), rgb(M['rest'].get('bg', {}).get('body'))
    if bgh and bgh[3] > 0: BG, bgsrc = bgh[:3], 'html'
    elif bgb and bgb[3] > 0: BG, bgsrc = bgb[:3], 'body'
    else: BG, bgsrc = [18.0, 17.0, 20.0], 'fallback'
    BGa = np.array(BG, np.float32)
    exD = ex.copy()
    if M.get('ct0') is not None:
        ch = c[3] - c[1]; t0p = int(M['ct0'] * dsf); exD[max(0, t0p - 6):max(0, t0p + ch + 6), max(0, c[0] - 6):c[2] + 6] = True
    kd = (~exD)[::2, ::2]
    hh2 = kd.shape[0]; bands = [(0, hh2 // 3), (hh2 // 3, 2 * hh2 // 3), (2 * hh2 // 3, hh2)]
    def bgstats(xs):
        ad = np.abs(xs - BGa); near = ad.max(2) <= TOL
        fb = float(near[kd].mean()); db = float(ad.mean(2)[kd].mean())
        fbb = [round(float(near[a:b][kd[a:b]].mean()), 3) if kd[a:b].any() else None for a, b in bands]
        return fb, db, fbb
    fBG_O, dBG_O, _ = bgstats(Os); fBG_R, dBG_R, _ = bgstats(Rs)
    rows = []; first = None; settle = None
    for i in range(iP, last + 1):
        xs = F[i][::2, ::2].astype(np.float32)
        a = float(((xs[fs] - Os[fs]) * dds).sum() / den) if den > 0 else 0.0
        ac = min(1.0, max(0.0, a))
        AO = np.abs(xs - Os).mean(2); AR = np.abs(xs - Rs).mean(2)
        dO = float(AO[ks].mean()); dR = float(AR[ks].mean())
        if first is None and dO > 0.4: first = i
        fm = float(xs.mean()); dark = dO > 20 and dR > 20 and fm < 0.6 * min(Om, Rm)
        row = {'i': i, 't': round(tm[i] - M['tPress'], 1), 'a': round(a, 3), 'dO': round(dO, 2), 'dR': round(dR, 2), 'fm': round(fm, 1), 'dark95': dark, 'b': []}
        for bx in boxes:
            x0, y0, x1, y1 = bx['r']; mc = bx['mc']; Oc, Rc = bx['Oc'], bx['Rc']
            xc = F[i][y0:y1, x0:x1].astype(np.float32)
            xb, Ob, Rb = xc[mc], Oc[mc], Rc[mc]
            E = (1 - ac) * Ob + ac * Rb
            dev = float(np.abs(xb - E).mean())
            sub = np.abs(xc - ((1 - ac) * Oc + ac * Rc)).mean(2); sub[~mc] = np.nan
            hh, ww = (sub.shape[0] // 32) * 32, (sub.shape[1] // 32) * 32
            with np.errstate(all='ignore'):
                warnings.simplefilter('ignore')
                cell = float(np.nanmax(np.nanmean(sub[:hh, :ww].reshape(hh // 32, 32, ww // 32, 32), axis=(1, 3)))) if hh and ww else float(np.nanmean(sub))
            flat, Fc = None, None
            if ac > 0.03:
                Nimp = (xb - (1 - ac) * Ob) / ac; Fc = Nimp.mean(0)
                flat = float(np.abs(xb - ((1 - ac) * Ob + ac * Fc)).mean())
            bad = dev >= 1.5 or cell >= 6
            kind = 'ok' if not bad else ('DARK' if dark else ('FLAT' if flat is not None and flat < 0.5 * dev else 'diff'))
            row['b'].append({'k': bx['k'], 'dev': round(dev, 2), 'cell': round(cell, 1), 'flat': None if flat is None else round(flat, 2), 'F': None if Fc is None else [int(round(float(v))) for v in np.clip(Fc, 0, 255)], 'kind': kind,
                             'mean': [round(float(v), 1) for v in xb.mean(0)], 'Rmean': [round(float(v), 1) for v in Rb.mean(0)]})
        # PART 2 per frame
        dO2 = float(AO[kd].mean()); dR2 = float(AR[kd].mean())
        fb, db, fbb = bgstats(xs)
        DK = dO2 > 20 and dR2 > 20 and fb >= FDARK
        PT = (not DK) and dO2 > 5 and dR2 > 5 and fb >= max(0.20, fBG_O + 0.15, fBG_R + 0.15)
        row.update({'dO2': round(dO2, 2), 'dR2': round(dR2, 2), 'fBG': round(fb, 4), 'dBG': round(db, 2), 'fBGb': fbb, 'DARK': DK, 'PART': PT,
                    'mrgb': [round(float(v), 1) for v in xs[kd].mean(0)] if fb >= 0.3 else None})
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
           'bad': badrows, 'nbad': len(set(b[0] for b in badrows)), 'nflat': len(set(b[0] for b in badrows if b[5] == 'FLAT')), 'ndark95': sum(1 for r in rows if r['dark95']),
           'ndiff': len(set(b[0] for b in badrows if b[5] == 'diff')),
           'maxdev': max([q['dev'] for r in rows for q in r['b']] or [0]), 'maxcell': max([q['cell'] for r in rows for q in r['b']] or [0]),
           'errs': M['errs'], 'rest': {k: M['rest'][k] for k in ('u', 'sy', 'ct', 'cls', 'hs')}, 'load': M.get('loadAtPress')}
    # ---- PART 2 summary
    st = [tm[k] - tm[k - 1] for k in range(1, len(tm))]
    out['steps'] = {'min': round(min(st), 2), 'max': round(max(st), 2), 'median': round(float(np.median(st)), 2), 'mean': round(float(np.mean(st)), 3), 'n_off': sum(1 for d in st if not 15 <= d <= 18.5), 'n_gap': len(gaps)}
    out['bg'] = {'used': BG, 'src': bgsrc, 'computed': M['rest'].get('bg'), 'tol': TOL, 'fdark': FDARK}
    out['ref'] = {'fBG_O': round(fBG_O, 4), 'fBG_R': round(fBG_R, 4), 'dBG_O': round(dBG_O, 2), 'dBG_R': round(dBG_R, 2), 'meanO': [round(float(v), 1) for v in Os[kd].mean(0)], 'meanR': [round(float(v), 1) for v in Rs[kd].mean(0)]}
    rv_t = out['reveal']; ifirst = first
    def cls(r):
        if r is None: return None
        if r['DARK']: return 'DARK'
        if r['dO2'] <= 0.4: return 'old'
        if r['dR2'] <= 0.4: return 'rest'
        fl = any(q['kind'] == 'FLAT' for q in r['b'])
        return ('new+flat' if fl else 'mixed') if r['dR2'] < r['dO2'] else 'near-old'
    stretches = []; k = 0
    while k < len(rows):
        if rows[k]['DARK']:
            j = k
            while j + 1 < len(rows) and rows[j + 1]['DARK']: j += 1
            nxt = rows[j + 1] if j + 1 < len(rows) else None; prv = rows[k - 1] if k > 0 else None
            t0 = rows[k]['t']; dur = round((nxt['t'] if nxt else rows[j]['t'] + 16.7) - t0, 1)
            stretches.append({'i0': rows[k]['i'], 'i1': rows[j]['i'], 'n': j - k + 1, 't_press': t0, 't_reveal': None if rv_t is None else round(t0 - rv_t, 1), 'dur': dur,
                              'pos_in_cut': None if ifirst is None else rows[k]['i'] - ifirst + 1, 'is_first_changed': ifirst == rows[k]['i'],
                              'mrgb': rows[k]['mrgb'], 'fBG': rows[k]['fBG'], 'dBG': rows[k]['dBG'], 'dO2': rows[k]['dO2'], 'dR2': rows[k]['dR2'],
                              'prev': None if prv is None else {'i': prv['i'], 'class': cls(prv), 'dO2': prv['dO2'], 'dR2': prv['dR2']},
                              'next': None if nxt is None else {'i': nxt['i'], 'class': cls(nxt), 'dO2': nxt['dO2'], 'dR2': nxt['dR2']}})
            k = j + 1
        else: k += 1
    out['ndark'] = sum(1 for r in rows if r['DARK']); out['dark'] = stretches
    out['dark_ms'] = round(sum(s_['dur'] for s_ in stretches), 1)
    out['npart'] = sum(1 for r in rows if r['PART']); out['part'] = [{'i': r['i'], 't': r['t'], 'fBG': r['fBG'], 'fBGb': r['fBGb'], 'dO2': r['dO2'], 'dR2': r['dR2']} for r in rows if r['PART']]
    out['maxfBG_changed'] = max([r['fBG'] for r in rows if r['dO2'] > 0.4] or [0])
    # page timing for the load / timing question
    smp = next((e for e in lg if e['ev'] == 'samples'), {}).get('S', [])
    rt = [s_[0] for s_ in smp]
    out['raf'] = {'n': len(rt), 'first_t': None if not rt else round(rt[0] - M['tPress'], 1), 'max_step_first6': None if len(rt) < 2 else round(max(rt[k] - rt[k - 1] for k in range(1, min(len(rt), 7))), 1)}
    out['reveal_rs'] = rv.get('rs'); out['raf1_rs'] = raf1.get('rs'); out['raf1_sy'] = raf1.get('sy'); out['nimg_reveal'] = rv.get('nimg')
    out['loads'] = {'start': M.get('loadStart'), 'press': M.get('loadAtPress'), 'end': M.get('loadEnd')}
    out['first_near_new'] = next((r['t'] for r in rows if r['dO2'] > 0.4 and not r['DARK'] and r['dR2'] < 12), None)
    json.dump({'summary': out, 'rows': rows}, open(os.path.join(D, 'ana96.json'), 'w'), indent=0)
    return out
if __name__ == '__main__':
    for D in sys.argv[1:]:
        try: o = ana(D)
        except Exception as e: print(os.path.basename(D.rstrip('/')), 'ANA-ERR', repr(e)); continue
        dk = ' '.join(f"[{s['n']}f {s['dur']}ms @{s['t_press']:.0f} rv+{s['t_reveal']} pos{s['pos_in_cut']} rgb{s['mrgb']} fBG{s['fBG']} {s['prev']['class'] if s['prev'] else '-'}>{s['next']['class'] if s['next'] else '-'}]" for s in o['dark'])
        print(f"{o['run']:26s} gaps {len(o['gaps'])} steps {o['steps']['min']}-{o['steps']['max']} off {o['steps']['n_off']} reveal {o['reveal']} first {o['first']} | DARK {o['ndark']} {dk} | dark95 {o['ndark95']} part {o['npart']} maxfBG {o['maxfBG_changed']} | flat {o['nflat']} bad {o['nbad']} diff {o['ndiff']} maxdev {o['maxdev']} | refO {o['ref']['fBG_O']} refR {o['ref']['fBG_R']} | load {o['loads']['press'].split(' ')[0] if o['loads']['press'] else None} rs {o['reveal_rs']} raf {o['raf']['max_step_first6']}")
