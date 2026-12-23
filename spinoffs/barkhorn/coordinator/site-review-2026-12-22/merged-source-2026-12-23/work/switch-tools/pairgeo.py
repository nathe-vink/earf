"""Geometry and studio checks for a lit/unlit pair (masters or site WebPs).
Usage: /usr/bin/python3 -I pairgeo.py LIT UNLIT
Prints one JSON line: size and mode of each; alpha range (RGBA only); the edge phase-correlation shift exactly as the
build's lines_up() computes it (integer peak), plus a sub-pixel estimate (parabolic fit around the peak) and the peak's
height; the top-corner paper L* (the build's paper_L: medians of the two 8 % squares) of each and the largest gap."""
import sys, json
import numpy as np
from PIL import Image


def edges(im):
    L = np.asarray(im.convert('L'), dtype=float)
    gx = np.zeros_like(L); gy = np.zeros_like(L)
    gx[:, 1:-1] = L[:, 2:] - L[:, :-2]; gy[1:-1] = L[2:] - L[:-2]
    return np.hypot(gx, gy)


def shift(a, b):
    A, B = edges(a), edges(b)
    win = np.hanning(A.shape[0])[:, None] * np.hanning(A.shape[1])[None, :]
    X = np.fft.fft2(B * win) * np.conj(np.fft.fft2(A * win))
    r = np.fft.ifft2(X / (np.abs(X) + 1e-9)).real
    py, px = np.unravel_index(np.argmax(r), r.shape)
    dy = py - r.shape[0] if py > r.shape[0] / 2 else py
    dx = px - r.shape[1] if px > r.shape[1] / 2 else px
    H, W = r.shape
    def sub(m, c, p):
        d = m - 2 * c + p
        return 0.0 if d == 0 else 0.5 * (m - p) / d
    sx = sub(r[py, (px - 1) % W], r[py, px], r[py, (px + 1) % W])
    sy = sub(r[(py - 1) % H, px], r[py, px], r[(py + 1) % H, px])
    second = np.partition(r.ravel(), -2)[-2]
    return int(dx), int(dy), float(dx + sx), float(dy + sy), float(r[py, px]), float(second)


def paper_L(im):
    a = np.asarray(im.convert('RGB'), dtype=float) / 255
    Y = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4) @ np.array([0.2126, 0.7152, 0.0722])
    k = int(0.08 * min(Y.shape))
    return [float(116 * np.cbrt(y) - 16 if y > 0.008856 else 903.3 * y) for y in (np.median(Y[:k, :k]), np.median(Y[:k, -k:]))]


lit, off = Image.open(sys.argv[1]), Image.open(sys.argv[2])
out = dict(lit=dict(size=lit.size, mode=lit.mode), unlit=dict(size=off.size, mode=off.mode))
for k, im in (('lit', lit), ('unlit', off)):
    if im.mode == 'RGBA':
        a = np.asarray(im.getchannel('A'))
        out[k]['alpha'] = [int(a.min()), int(a.max())]
out['same_size_mode'] = lit.size == off.size and lit.mode == off.mode
dx, dy, sx, sy, peak, second = shift(lit, off)
out['shift'] = [dx, dy]
out['shift_sub'] = [round(sx, 3), round(sy, 3)]
out['peak'] = round(peak, 4); out['second_peak'] = round(second, 4)
pl, po = paper_L(lit), paper_L(off)
out['paper_L_lit'] = [round(v, 2) for v in pl]; out['paper_L_unlit'] = [round(v, 2) for v in po]
out['paper_gap'] = round(max(abs(u - v) for u, v in zip(pl, po)), 2)
print(json.dumps(out))
