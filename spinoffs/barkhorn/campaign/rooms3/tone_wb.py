"""White-balance tests from a render's linear EXR (the coordinator, 15 Dec, round 6 A1): the frame toned through the
shot's view transform and look at each white balance (K), its exposure found so the median L* holds at `target`, and
the midtone chroma reported (median C*ab over pixels with 20 < L* < 80; the references sit at 2-23).

    python3.11 tone_wb.py SHOT.json IN.exr OUT_PREFIX TARGET_L K [K ...]        (K 0: no white balance)
    python3.11 tone_wb.py SHOT.json IN.exr OUT_PREFIX --offsets K OFF [OFF ...]  (fixed exposure offsets at one K)
"""
import json, sys

import bpy
import numpy as np


def lab(png):
    im = bpy.data.images.load(png)
    w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float64).reshape(h, w, 4)[..., :3]
    bpy.data.images.remove(im)
    c = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    L = 116 * f[..., 1] - 16; A = 500 * (f[..., 0] - f[..., 1]); B = 200 * (f[..., 1] - f[..., 2])
    return L, np.hypot(A, B), A, B


def main(argv):
    shot, exr, prefix = argv[0], argv[1], argv[2]
    R = json.load(open(shot))['render']
    scene = bpy.context.scene; vs = scene.view_settings
    vs.view_transform = R.get('view', 'Khronos PBR Neutral')
    if R.get('look'):
        vs.look = R['look']
    scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_depth = '8'
    img = bpy.data.images.load(exr)

    def tone(k, ev, out):
        vs.use_white_balance = bool(k)
        if k:
            vs.white_balance_temperature = k; vs.white_balance_tint = R.get('white_balance_tint', 10.0)
        vs.exposure = ev
        img.save_render(out, scene=scene)
        return lab(out)

    def report(out, k, ev):
        L, C, A, B = lab(out); mid = (L > 20) & (L < 80)
        print(f'WB {out.split("/")[-1]}: {k or "none"} K, exposure {ev:.2f}: median L* {np.median(L):.1f}, midtone C* {np.median(C[mid]):.1f} '
              f'(a* {np.median(A[mid]):+.1f}, b* {np.median(B[mid]):+.1f}), midtones {mid.mean() * 100:.0f}%')

    if argv[3] == '--offsets':
        k = float(argv[4])
        for off in map(float, argv[5:]):
            ev = R.get('exposure', 0.0) + off; out = f'{prefix}-{int(k)}K{off:+.1f}.png'
            tone(k, ev, out); report(out, k, ev)
        return
    target = float(argv[3])
    for k in map(float, argv[4:]):
        lo, hi = R.get('exposure', 0.0) - 3, R.get('exposure', 0.0) + 3; out = f'{prefix}-{int(k)}K.png'
        for _ in range(14):
            mid = (lo + hi) / 2; L = tone(k, mid, out)[0]
            lo, hi = (mid, hi) if np.median(L) < target else (lo, mid)
        ev = (lo + hi) / 2; tone(k, ev, out); report(out, k, ev)


if __name__ == '__main__':
    main(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
