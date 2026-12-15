import numpy as np
from scipy.ndimage import gaussian_filter as G
from PIL import Image
V = 'ice sky hemi acid wall'.split()
A = {v: np.load(f'{v}.npy').astype(np.float64) for v in V}
T = sum(A.values())
Y = lambda a: a @ [0.2126, 0.7152, 0.0722]
k = 0.18 / np.median(Y(T))          # scale: the total's median at L* ~50
def lab(a):
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    x = np.clip(a * k, 1e-9, None) @ M.T / [0.9505, 1.0, 1.089]
    f = np.where(x > 0.008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def blur(a, s): return np.stack([G(a[..., i], s, mode='nearest') for i in range(3)], -1)
Image.fromarray((np.clip((T * k) ** (1 / 2.2), 0, 1) * 255).astype(np.uint8)).save('total.png')
# wall mask: pixels near a heavy blur (no objects), inner margin 30 px
LT = lab(T)[..., 0]; sm = G(LT, 20)
m = (np.abs(LT - sm) < 6); m[:30] = m[-30:] = False; m[:, :30] = m[:, -30:] = False
print(f'mask {m.mean()*100:.0f}% of the crop; total median L* {np.median(LT[m]):.1f}')
base = blur(T, 100)
print('group   share   band50-100 L* a* b*     detrended L* a* b*')
rows = []
for v in V + ['total']:
    X = T if v == 'total' else base + (A[v] - blur(A[v], 100))
    L = lab(X); share = np.median(Y(A[v])[m]) / np.median(Y(T)[m]) if v != 'total' else 1
    band = lab(base + blur(X - base, 12.5)) - lab(base + blur(X - base, 25))   # sigma 12.5-25 ~ 50-100 px features
    det = lab(base + blur(X - base, 3)) - lab(blur(X, 100))
    b = [band[..., i][m].std() for i in range(3)]; d = [det[..., i][m].std() for i in range(3)]
    print(f'{v:6s} {share*100:5.1f}%   ' + ' '.join(f'{x:5.2f}' for x in b) + '     ' + ' '.join(f'{x:5.2f}' for x in d))
