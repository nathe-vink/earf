import sys, numpy as np
from PIL import Image
def grain_save(im, path, q=90, sigma=2.0, seed=7):
    a = np.asarray(im.convert('RGB')).astype(np.float32)
    n = np.random.default_rng(seed).normal(0, sigma, a.shape[:2])[..., None]
    Image.fromarray(np.clip(a + n, 0, 255).round().astype(np.uint8)).save(path, 'WEBP', quality=q, method=6)
src, out, w = sys.argv[1], sys.argv[2], int(sys.argv[3])
im = Image.open(src).convert('RGB')
im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
grain_save(im, out)
print(out, im.size)
