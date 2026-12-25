# M10 F3 (B3): classify, in the picture's box, every frame from the old page to the settled new page, against three
# models of what the new layer shows: the picture (N), its placeholder (PH) or flat ground (FL). Each frame is fit as
# (1-a)*OLD + a*X for each X; the best fit names it. A frame counts as placeholder/flat when that model fits clearly
# better than the picture (by 1.0 level) at a >= 0.03. python3 m10-frames.py DIR... (each from m10-frames.cjs)
import sys, json, subprocess, numpy as np
def frames(d, info, crop=None):
    W, H = info['W']
    if crop:
        x0, y0, x1, y1 = crop; vf = ['-vf', f'crop={x1-x0}:{y1-y0}:{x0}:{y0}']; w, h, fmt, ch = x1 - x0, y1 - y0, 'rgb24', 3
    else:
        vf = ['-vf', f'scale={W//4}:{H//4}']; w, h, fmt, ch = W // 4, H // 4, 'gray', 1
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', d + '/v.mkv'] + vf + ['-f', 'rawvideo', '-pix_fmt', fmt, '-'], capture_output=True).stdout
    n = len(raw) // (w * h * ch); return np.frombuffer(raw[:n * w * h * ch], np.uint8).reshape((n, h, w, ch) if ch > 1 else (n, h, w))
tot = {}
for d in sys.argv[1:]:
    info = json.load(open(d + '/marks.json')); s = info['scale']; b = info['box']
    if not b: print(d.split('/')[-1], 'no picture in view'); continue
    x0, y0, x1, y1 = [int(round(v * s)) for v in (b['l'], b['t'], b['r'], b['b'])]; x0 += 2; y0 += 2; x1 -= 2; y1 -= 2
    R = frames(d, info, (x0, y0, x1, y1)).astype(np.float32); G = frames(d, info).astype(np.int16); F = G
    diff = np.array([0] + [np.abs(G[i] - G[i - 1]).mean() for i in range(1, len(G))])
    runs = []; st = 0
    for i in range(1, len(F)):
        if diff[i] > 0.05: runs.append((st, i - 1)); st = i
    runs.append((st, len(F) - 1)); runs = [r for r in runs if r[1] - r[0] >= 15]
    old, ph, fl = runs[0], runs[-2], runs[-1]; mid = [r for r in runs[1:-2]]
    if not mid or np.abs(G[ph[1]] - G[fl[1]]).mean() > 20:   # no placeholder: the two references are one run
        ph = fl = runs[-1]; mid = runs[1:-1]
    new = max(mid, key=lambda r: r[1] - r[0])
    O, N, P, L = R[old[1]], R[new[0]], R[ph[1]], R[fl[1]]
    def fit(Fr, X):
        dX = (X - O).ravel(); dF = (Fr - O).ravel(); den = float(dX @ dX)
        a = float(dF @ dX) / den if den > 1e-6 else 0.0; a = min(1, max(0, a)); res = float(np.sqrt(((Fr - (O + a * (X - O))) ** 2).mean())); return a, res
    seq = []; flagged = {'ph': 0, 'flat': 0}
    for i in range(old[1] + 1, new[0] + 1):
        fN, fP, fL = fit(R[i], N), fit(R[i], P), fit(R[i], L)
        lab = 'new' if fN[0] > 0.97 and fN[1] < 3 else 'old' if fN[0] < 0.03 and fN[1] < 3 else 'blend'
        if fP[1] + 1.0 < fN[1] and fP[0] >= 0.03: lab = 'PH'; flagged['ph'] += 1
        if fL[1] + 1.0 < min(fN[1], fP[1]) and fL[0] >= 0.03: lab = 'FLAT'; flagged['flat'] += 1
        seq.append((lab, round(fN[0], 2), round(fN[1], 1), round(fP[1], 1), round(fL[1], 1)))
    # run-length summary
    out = []; prev = None; c = 0
    for x in seq:
        if x[0] == prev: c += 1
        else:
            if prev: out.append(f'{prev}x{c}')
            prev, c = x[0], 1
    if prev: out.append(f'{prev}x{c}')
    vt = [m[0] for m in info['marks'] if m[0].startswith('reveal')][:2]
    print(f"{d.split('/')[-1]:34s} {info['MODE']:5s} {b['src'].split('/')[-1]:28s} box {x1-x0}x{y1-y0}  frames {len(seq):3d}  placeholder {flagged['ph']}  flat {flagged['flat']}  | {' '.join(out)}  | {vt[-1] if vt else ''}")
    if '-v' in sys.argv[0:1]: print(seq)
    k = (info['MODE'], 'phone' if info['PH'] else 'desk'); t = tot.setdefault(k, [0, 0, 0, 0]); t[0] += 1; t[1] += flagged['ph']; t[2] += flagged['flat']; t[3] += 1 if flagged['ph'] or flagged['flat'] else 0
for k, t in sorted(tot.items()): print(f'{k}: runs {t[0]}, placeholder frames {t[1]}, flat frames {t[2]}, runs with either {t[3]}')
