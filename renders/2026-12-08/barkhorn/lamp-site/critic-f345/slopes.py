# slopes.py CROP.png: track each cable/cord line in the B crop (x 300-1100, top 240 rows of the 2000 px cluster) and fit
# its slope (px of x per px of y) above and below a split row. Lines: (name, seed x at row 0 in the crop, split row).
# The split is the mesh's bend (rim + 732.5) for cables and the cord's top (rim + 750) for cords, as rows found by eye in B0.
import sys, numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert('L')).astype(float); H, W = a.shape
def track(x0, half=3):
    xs = []; x = float(x0)
    for y in range(H):
        lo, hi = max(0, int(round(x)) - half), min(W, int(round(x)) + half + 1)
        seg = a[y, lo:hi]; bg = np.median(a[y, max(0, lo - 12):min(W, hi + 12)]); w = np.clip(bg - seg, 0, None)
        if w.sum() < 4: xs.append(np.nan); continue
        x = (w * np.arange(lo, hi)).sum() / w.sum(); xs.append(x)
    return np.array(xs)
def fit(xs, r0, r1):
    y = np.arange(r0, r1); x = xs[r0:r1]; m = ~np.isnan(x)
    if m.sum() < 10: return float('nan'), 0, float('nan')
    p = np.polyfit(y[m], x[m], 1); res = x[m] - np.polyval(p, y[m]); return p[0], int(m.sum()), res.std()
for name, x0, split in [(n, float(x), int(s)) for n, x, s in (l.split(':') for l in sys.argv[2:])]:
    xs = track(x0, 4 if "cord" in name else 3)
    su, nu, eu = fit(xs, 2, split - 6); sd, nd, ed = fit(xs, split + 6, H - 2)
    print(f'{name:14s} above {su:+.4f} ({nu} rows, rms {eu:.2f})  below {sd:+.4f} ({nd} rows, rms {ed:.2f})  '
          f'bend {np.degrees(np.arctan(sd) - np.arctan(su)):+.2f} deg')
    lu, _, _ = fit(xs, max(2, split - 30), split - 4); ld, _, _ = fit(xs, split + 4, min(H - 2, split + 30))
    print(f'{"":14s} local (26 rows each side) above {lu:+.4f} below {ld:+.4f}  turn {np.degrees(np.arctan(ld) - np.arctan(lu)):+.2f} deg')
