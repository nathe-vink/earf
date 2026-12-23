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
# the off-check (the coordinator, 18:01): pixels brighter unlit than lit by more than 3 levels (any channel), and each corner's
# 100 px patch mean, unlit minus lit (a corner must not be brighter)
up = (B - A).max(2)
cs = [(slice(0, 100), slice(0, 100)), (slice(0, 100), slice(-100, None)), (slice(-100, None), slice(0, 100)), (slice(-100, None), slice(-100, None))]
print(f'  off-check: brighter >3 levels {100 * (up > 3).mean():.3f} % (max {up.max():.0f}); corners unlit-lit '
      + ', '.join(f'{B[c].mean() - A[c].mean():+.2f}' for c in cs))
os.makedirs(out, exist_ok=True)
D = Image.fromarray(np.clip(d * 4, 0, 255).astype(np.uint8))
D.resize((D.width // 2, D.height // 2), Image.LANCZOS).save(os.path.join(out, f'{name}-diff.png'), optimize=True)
