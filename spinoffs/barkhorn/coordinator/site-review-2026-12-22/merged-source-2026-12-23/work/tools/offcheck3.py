"""Lamp-off check on luminance: switching a lamp off can only remove light.
Usage: offcheck3.py LIT UNLIT [BLOCK]
Compares relative luminance Y (linear) averaged over BLOCK x BLOCK tiles (default 8), as L*.
Reports the share of tiles whose L* rises by more than 1 and by more than 2, the largest rise, and the four 1/8 corners."""
import sys
from PIL import Image
import numpy as np
def Y(rgb):
    c = rgb / 255.0
    l = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * l[..., 0] + 0.7152 * l[..., 1] + 0.0722 * l[..., 2]
def L(y):
    return np.where(y > 216 / 24389, 116 * np.cbrt(y) - 16, y * 24389 / 27)
lit = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
off = np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(float)
b = int(sys.argv[3]) if len(sys.argv) > 3 else 8
h, w = lit.shape[:2]; h2, w2 = h - h % b, w - w % b
def tiles(a):
    y = Y(a[:h2, :w2]); return y.reshape(h2 // b, b, w2 // b, b).mean(axis=(1, 3))
d = L(tiles(off)) - L(tiles(lit))
print('tiles %dx%d: L* up >1: %.3f %%, up >2: %.3f %%, max rise %.2f' % (b, b, 100 * (d > 1).mean(), 100 * (d > 2).mean(), d.max()))
yl, yo = Y(lit), Y(off)
for name, (y0, y1, x0, x1) in {'TL': (0, h // 8, 0, w // 8), 'TR': (0, h // 8, w - w // 8, w), 'BL': (h - h // 8, h, 0, w // 8), 'BR': (h - h // 8, h, w - w // 8, w)}.items():
    print(f'  corner {name}: L* lit {float(L(yl[y0:y1, x0:x1].mean())):5.1f}  off {float(L(yo[y0:y1, x0:x1].mean())):5.1f}')
