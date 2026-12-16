"""Texture kept at 1.5 px on W2's soft goods, from the split halves: kept = cov(D(A_den), D(B_raw)) / cov(D(A_raw), D(B_raw)),
D(x) = x - G(x, 1.5) on luminance; the halves' noise is independent, so the raw-raw covariance is the texture's own power.
Averaged both ways (A against B, B against A)."""
import sys, numpy as np
from scipy.ndimage import gaussian_filter as G
Y = lambda a: a @ [0.2126, 0.7152, 0.0722]
L = lambda n: Y(np.load(n + '.npy').astype(float))
Ad, Bd, Ar, Br = L('w2-A'), L('w2-B'), L('w2-A.raw'), L('w2-B.raw')
D = lambda y: y - G(y, 1.5)
regs = {'sofa seat': (slice(452, 500), slice(150, 340)), 'cushion': (slice(362, 440), slice(140, 228)),
        'sheers': (slice(60, 400), slice(500, 560)), 'rug': (slice(520, 610), slice(520, 800))}
for nm, s in regs.items():
    c = lambda a, b: np.mean((D(a)[s] - D(a)[s].mean()) * (D(b)[s] - D(b)[s].mean()))
    sig = c(Ar, Br)
    k = (c(Ad, Br) + c(Bd, Ar)) / 2 / sig if sig > 0 else float('nan')
    print(f'{nm}: texture kept {k * 100:.0f}% (texture power {sig:.3g}, noise power {c(Ar, Ar) - sig:.3g})')
