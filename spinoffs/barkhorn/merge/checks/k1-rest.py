import sys, glob, os, numpy as np
from PIL import Image
D, A, B = sys.argv[1:4]; n = bad = 0
for fa in sorted(glob.glob(f'{D}/{A}-*.png')):
    fb = fa.replace(f'/{A}-', f'/{B}-'); a = np.asarray(Image.open(fa).convert('RGB')).astype(int); b = np.asarray(Image.open(fb).convert('RGB')).astype(int); n += 1
    if a.shape != b.shape: bad += 1; print('SIZE', os.path.basename(fa), a.shape, b.shape); continue
    d = int((np.abs(a - b).max(2) > 0).sum())
    if d: bad += 1; print('DIFF', os.path.basename(fa), d, 'px')
print(f'{n} pairs, {n - bad} at 0 px')
