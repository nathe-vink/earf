# Join a frame's ten BORDER strips (run.sh): join.py STRIPS_DIR OUT H. H is the frame's real height (run.sh reads it from
# the audit's full-frame mask), never guessed from a strip. Each strip k covers Blender's rows [floor(lo*H), floor(hi*H))
# counted from the bottom (lo, hi as run.sh writes them, float32 as Blender holds them); the join fails if a strip's
# height disagrees. Prints each join's overlap difference (8-bit levels, the rows both neighbors rendered), then keeps
# each strip only between its nominal lines (k/10 of H).
import sys
import numpy as np
from PIL import Image
S, out, H = sys.argv[1], sys.argv[2], int(sys.argv[3])
f32 = np.float32
def span(k):
    lo = f32(float(f'{max(0.0, k / 10 - 0.012):.4f}')); hi = f32(float(f'{min(1.0, (k + 1) / 10 + 0.012):.4f}'))
    return int(np.floor(lo * f32(H))), int(np.floor(hi * f32(H)))
ims = [Image.open(f'{S}/s{k}.png') for k in range(10)]
mode = 'RGBA' if any(i.mode == 'RGBA' for i in ims) else 'RGB'   # Blender's strips are RGBA: kept
ims = [i.convert(mode) for i in ims]; W = ims[0].size[0]
top = {}
for k, im in enumerate(ims):
    a, b = span(k)
    if im.size != (W, b - a): sys.exit(f'JOIN FAIL {S} s{k}: {im.size}, expected {(W, b - a)} for H {H}')
    top[k] = H - b                                     # image row of the strip's first row
for k in range(9):                                     # strip k (lower) against k+1 (upper): their shared image rows
    y0, y1 = top[k], top[k + 1] + ims[k + 1].size[1]
    if y1 <= y0: continue
    A = np.asarray(ims[k])[0:y1 - y0, :, :3].astype(float); B = np.asarray(ims[k + 1])[y0 - top[k + 1]:, :, :3].astype(float)
    d = np.abs(A - B)
    print(f'join {k}/{k + 1}: {y1 - y0} rows, mean {d.mean():.2f}, p99 {np.percentile(d, 99):.0f}, max {d.max():.0f} levels')
c = Image.new(mode, (W, H))
for k, im in enumerate(ims):
    n0, n1 = round(H * (1 - (k + 1) / 10)), round(H * (1 - k / 10))   # nominal image rows of strip k
    c.paste(im.crop((0, n0 - top[k], W, n1 - top[k])), (0, n0))
assert c.size == (W, H)
from PIL import PngImagePlugin                          # (2026-12-07, the critic) the strips' own chunks, as a single
i0 = Image.open(f'{S}/s0.png'); pi = PngImagePlugin.PngInfo()   # render saves them: Blender's text, dpi and exif
for k_, v_ in i0.info.items():
    if isinstance(v_, str):
        pi.add_text(k_, v_)
pi.add_text('Strips', f'10 BORDER strips joined by join.py at H {H}')
kw = {'pnginfo': pi}
if 'dpi' in i0.info: kw['dpi'] = i0.info['dpi']
if 'exif' in i0.info: kw['exif'] = i0.info['exif']
c.save(out, optimize=True, **kw); print(out, c.size, c.mode)
