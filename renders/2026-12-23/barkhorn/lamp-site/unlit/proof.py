# proof.py LIT UNLIT OUTDIR NAME: the alignment of an unlit master against its lit one, and a difference image.
# Alignment: phase correlation of the two frames' edge maps (Sobel magnitude of luma), whole frame and the top half (the cap,
# cord and paper, which the lamp's light changes least), integer pixels; 0,0 is a match. Also the unchanged share: pixels whose
# value moved under 2 levels. The difference image: |lit - unlit| x4, 8-bit; written as OUTDIR/NAME-diff.png at half size.
import sys, os, numpy as np
from PIL import Image
lit, unl, out, name = sys.argv[1:5]
A = np.asarray(Image.open(lit).convert('RGB')).astype(np.float32)
B = np.asarray(Image.open(unl).convert('RGB')).astype(np.float32)
assert A.shape == B.shape, (A.shape, B.shape)
def edges(X):
    L = X.mean(2); gx = np.zeros_like(L); gy = np.zeros_like(L)
    gx[:, 1:-1] = L[:, 2:] - L[:, :-2]; gy[1:-1] = L[2:] - L[:-2]
    return np.hypot(gx, gy)
def shift(a, b):
    F = np.fft.fft2(a - a.mean()) * np.conj(np.fft.fft2(b - b.mean()))
    r = np.fft.ifft2(F / (np.abs(F) + 1e-9)).real; y, x = np.unravel_index(r.argmax(), r.shape)
    return (int(x - r.shape[1]) if x > r.shape[1] // 2 else int(x), int(y - r.shape[0]) if y > r.shape[0] // 2 else int(y))
EA, EB = edges(A), edges(B); h = A.shape[0] // 2
d = np.abs(A - B)
print(f'{name}: shift whole {shift(EA, EB)}, top half {shift(EA[:h], EB[:h])}; unchanged (<2 levels) {100 * (d.max(2) < 2).mean():.1f} %; '
      f'mean |diff| {d.mean():.2f}; lit mean {A.mean():.1f}, unlit mean {B.mean():.1f}; unlit max {B.max():.0f}')
# the off-check (the coordinator, 18:06; replaces the per-channel test of 18:01): relative luminance Y (linear sRGB,
# 0.2126 R + 0.7152 G + 0.0722 B) averaged over 8 x 8 px tiles, as L*; no tile may rise more than 1 L* from lit to unlit, and
# no 1/8 corner (W/8 x H/8) more than 0.5 L*
def Ylin(X):
    c = X / 255.0; c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
def Lstar(Y):
    return np.where(Y > 216 / 24389, 116 * np.cbrt(Y) - 16, Y * 24389 / 27)
def tiles(Y):
    h_, w_ = Y.shape[0] // 8 * 8, Y.shape[1] // 8 * 8
    return Y[:h_, :w_].reshape(h_ // 8, 8, w_ // 8, 8).mean((1, 3))
YA, YB = Ylin(A), Ylin(B); rise = Lstar(tiles(YB)) - Lstar(tiles(YA))
hh, ww = A.shape[0] // 8, A.shape[1] // 8
cs = [(slice(0, hh), slice(0, ww)), (slice(0, hh), slice(-ww, None)), (slice(-hh, None), slice(0, ww)), (slice(-hh, None), slice(-ww, None))]
cr = [float(Lstar(YB[c].mean()) - Lstar(YA[c].mean())) for c in cs]
ok = (rise > 1).mean() == 0 and max(cr) <= 0.5
print(f'  off-check (L*): tiles rising >1 L* {100 * (rise > 1).mean():.3f} %, max rise {rise.max():+.2f}; corners (TL TR BL BR) '
      + ' '.join(f'{x:+.2f}' for x in cr) + (' PASS' if ok else ' FAIL'))
os.makedirs(out, exist_ok=True)
D = Image.fromarray(np.clip(d * 4, 0, 255).astype(np.uint8))
D.resize((D.width // 2, D.height // 2), Image.LANCZOS).save(os.path.join(out, f'{name}-diff.png'), optimize=True)
