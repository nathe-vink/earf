"""Is every Core lit? (the coordinator, 15 Dec: W2's Ice Core rendered dark, its LED buried in the books under it; an
emission line per Core in each report settles it.) Projects each Core's ball centre into the frame, reads the
scene-referred luminance there from the render's EXR, and compares it with the frame's median: a lit ball is many
times brighter than the walls; an unlit one is darker than them. Writes 'cores_lit' into the report.

    python3.11 core_lit.py SHOT.json RENDER.exr [REPORT.json]     exit 1 if any Core reads unlit
"""
import json, os, sys

import bpy
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import shots  # noqa: E402

LIT = 4.0          # a lit ball's centre is at least this many times the frame's median luminance


def main(argv):
    shot, exr = argv[0], argv[1]
    s = json.load(open(shot))
    img = bpy.data.images.load(exr)
    W, H = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)[::-1]      # rows from the top
    Y = px[..., 0] * 0.2126 + px[..., 1] * 0.7152 + px[..., 2] * 0.0722
    med = float(np.median(Y))
    out, bad = [], 0
    for c in shots.family_centres(s):
        if c['product'] != 'core':
            continue
        u, v = int(round(c['x'] / 100 * W)), int(round(c['y'] / 100 * H))
        if not (0 <= u < W and 0 <= v < H):
            out.append({'tint': c['tint'], 'in_frame': False}); print(f"CORE {c['tint']}: out of frame"); continue
        r = max(2, W // 400)
        y = float(np.median(Y[max(0, v - r):v + r + 1, max(0, u - r):u + r + 1]))
        ok = y >= LIT * med; bad += not ok
        out.append({'tint': c['tint'], 'in_frame': True, 'px': [u, v], 'lum': round(y, 4), 'x_median': round(y / med, 1), 'lit': ok})
        print(f"CORE {c['tint']}: px ({u},{v}) luminance {y:.4f} = {y / med:.1f}x the frame median -> {'LIT' if ok else 'UNLIT'}")
    if len(argv) > 2:
        r_ = json.load(open(argv[2])); r_['cores_lit'] = out; json.dump(r_, open(argv[2], 'w'), indent=1)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
