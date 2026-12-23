"""Where the lamp is in each 1200x1500 picture, against the judge's boxes (cap and shade x 241-958, y 468-952; cord
x 588-611, y 0-470): the box of the pixels that change by more than 8 L* between lit and unlit (the glowing shade and
the light on the wall right around it), and the box of the cord found as the dark column above the cap in the unlit one.
Usage: /usr/bin/python3 -I lampbox.py RC_DIR ADD_DIR"""
import sys, numpy as np
from PIL import Image
rc, add = sys.argv[1:3]
def Lstar(p):
    a = np.asarray(Image.open(p).convert('RGB'), dtype=float) / 255
    Y = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4) @ np.array([0.2126, 0.7152, 0.0722])
    return np.where(Y > 216 / 24389, 116 * np.cbrt(Y) - 16, Y * 24389 / 27)
for t in ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke']:
    lit, off = Lstar(f'{rc}/hemisphere-{t}.webp'), Lstar(f'{add}/hemisphere-{t}-unlit.webp')
    d = lit - off
    out = []
    for thr in (8, 20, 40):
        ys, xs = np.nonzero(d > thr)
        out.append(f'>{thr} L*: x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}' if len(xs) else f'>{thr}: none')
    # cord: in rows 20-440, the darkest 9-px-wide column band near the middle vs. the paper beside it
    band = off[20:440, 500:700]
    col = band.mean(axis=0)
    c = int(np.argmin(col)) + 500
    print(t, '|', ' | '.join(out), f'| darkest column above the cap x={c}, L* {col.min():.1f} vs paper {np.median(col):.1f}')
