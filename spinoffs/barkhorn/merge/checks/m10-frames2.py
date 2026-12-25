# M10 F3 (B3), reference-free: in the picture's box, every frame from the old page to the settled new page is measured
# for flatness (colour spread: the std of the box, a flat fill is under 3 levels against 29-36 for a picture) and for
# detail (mean absolute gradient against the settled picture's): a frame is FLAT when its spread is under 3, BLUR (the
# placeholder) when its detail is under 35% of the picture's while the new layer is mostly shown (its distance to the old
# page larger than to the new one), else it is the picture, the old page or a blend. python3 m10-frames2.py DIR...
import sys, json, subprocess, numpy as np
def frames(d, info, crop=None):
    W, H = info['W']
    if crop:
        x0, y0, x1, y1 = crop; vf = ['-vf', f'crop={x1-x0}:{y1-y0}:{x0}:{y0}']; w, h, fmt, ch = x1 - x0, y1 - y0, 'rgb24', 3
    else:
        vf = ['-vf', f'scale={W//4}:{H//4}']; w, h, fmt, ch = W // 4, H // 4, 'gray', 1
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', d + '/v.mkv'] + vf + ['-f', 'rawvideo', '-pix_fmt', fmt, '-'], capture_output=True).stdout
    n = len(raw) // (w * h * ch); return np.frombuffer(raw[:n * w * h * ch], np.uint8).reshape((n, h, w, ch) if ch > 1 else (n, h, w))
def detail(F): g = F.mean(2); return float(np.abs(np.diff(g, axis=0)).mean() + np.abs(np.diff(g, axis=1)).mean())
tot = {}
for d in sys.argv[1:]:
    info = json.load(open(d + '/marks.json')); s = info['scale']; b = info['box']
    if not b: print(d.split('/')[-1], 'no picture in view'); continue
    x0, y0, x1, y1 = [int(round(v * s)) for v in (b['l'], b['t'], b['r'], b['b'])]; x0 += 2; y0 += 2; x1 -= 2; y1 -= 2
    R = frames(d, info, (x0, y0, x1, y1)).astype(np.float32); G = frames(d, info).astype(np.int16)
    diff = np.array([0] + [np.abs(G[i] - G[i - 1]).mean() for i in range(1, len(G))])
    runs = []; st = 0
    for i in range(1, len(G)):
        if diff[i] > 0.05: runs.append((st, i - 1)); st = i
    runs.append((st, len(G) - 1)); runs = [r for r in runs if r[1] - r[0] >= 15]
    # the settled new page: the longest still stretch between the old page and the references (which come last)
    old = runs[0]; mid = runs[1:-2] if len(runs) > 3 else runs[1:-1]; new = max(mid, key=lambda r: r[1] - r[0])
    O, N = R[old[1]], R[new[0]]; dN = detail(N); stdN = float(R[new[0]].reshape(-1, 3).std(0).mean())
    lab = []
    for i in range(old[1] + 1, new[0] + 1):
        F = R[i]; sd = float(F.reshape(-1, 3).std(0).mean()); de = detail(F)
        do, dn = np.sqrt(((F - O) ** 2).mean()), np.sqrt(((F - N) ** 2).mean())
        if sd < 3 and stdN >= 3:
            m = F.reshape(-1, 3).mean(0); g = b.get('ground') or ''
            gr = [int(g[i:i + 2], 16) for i in (1, 3, 5)] if len(g) == 7 else None
            lab.append('FLATground' if gr and np.abs(m - gr).max() < 8 else 'FLAT#%02x%02x%02x' % tuple(int(v) for v in m))
        elif dn < 2.5: lab.append('new')
        elif do < 2.5: lab.append('old')
        elif dn < do and de < 0.35 * dN: lab.append('BLUR')
        else: lab.append('blend')
    out = []; prev = None; c = 0
    for x in lab:
        if x == prev: c += 1
        else:
            if prev: out.append(f'{prev}x{c}')
            prev, c = x, 1
    if prev: out.append(f'{prev}x{c}')
    nb, nf = lab.count('BLUR'), sum(1 for x in lab if x.startswith('FLAT') and x != 'FLATground'); ng = lab.count('FLATground')
    print(f"{d.split('/')[-1]:30s} {info['MODE']:5s} {b['src'].split('/')[-1]:28s} box {x1-x0}x{y1-y0} picture std {stdN:4.1f} detail {dN:4.1f}  frames {len(lab):3d}  blur {nb:3d}  flat {nf} ground {ng}  | {' '.join(out)}")
    vt = [m[0] for m in info['marks'] if m[0].startswith('reveal')]; vt = vt[-1].split('vt=')[-1] if vt else '?'
    print('   reveal vt=' + vt + ' stall_ms=' + str(info.get('stall')))
    k = (info['MODE'], 'phone' if info['PH'] else 'desk', 'fade' if vt == 'true' else 'cut'); t = tot.setdefault(k, [0, 0, 0, 0, 0]); t[0] += 1; t[1] += nb; t[2] += nf; t[3] = max(t[3], nb); t[4] += 1 if nf else 0
for k, t in sorted(tot.items()): print(f'{k}: runs {t[0]}, blur (placeholder) frames {t[1]} (at most {t[3]} in a run), flat frames {t[2]} (runs with any: {t[4]})')
