"""During the cross-fade only the lamp's light may change. For each page and direction (fadeframes.js): S is the page at
rest before the press, E at rest after the fade, F(t) the paused frames. Measures, per frame:
- outside the picture (the page around it, the footnote; the button's box left out): the largest change from S (0: nothing
  else moves);
- in the picture: the best mix S + b (E - S) (least squares over the pixels that change), and what is left over (max,
  RMS, 99.9th percentile, in 8-bit levels): a pure cross-fade leaves only rounding, a moving grain or a shift would leave
  far more; b against the CSS 'ease' curve; b never going back;
- where S and E are the same, the largest change (the grain there stays put);
- the shift of the frame's edges against S (phase correlation; integer and sub-pixel);
- the first paused frame against S, and the last against E (no jump when the fade starts or ends).
Usage: /usr/bin/python3 -I fadecheck.py <frames dir> <meta json> <out json>"""
import sys, json, os
import numpy as np
from PIL import Image

d, metaf, outf = sys.argv[1:4]
meta = json.load(open(metaf))


def bez(x1, y1, x2, y2):
    def f(x):
        lo, hi = 0.0, 1.0
        for _ in range(60):
            s = (lo + hi) / 2
            bx = 3 * (1 - s) ** 2 * s * x1 + 3 * (1 - s) * s ** 2 * x2 + s ** 3
            lo, hi = (s, hi) if bx < x else (lo, s)
        s = (lo + hi) / 2
        return 3 * (1 - s) ** 2 * s * y1 + 3 * (1 - s) * s ** 2 * y2 + s ** 3
    return f


ease = bez(0.25, 0.1, 0.25, 1.0)
load = lambda n: np.asarray(Image.open(os.path.join(d, n)).convert('RGB')).astype(float)


def edges(a):
    L = a @ np.array([0.299, 0.587, 0.114])
    gx = np.zeros_like(L); gy = np.zeros_like(L)
    gx[:, 1:-1] = L[:, 2:] - L[:, :-2]; gy[1:-1] = L[2:] - L[:-2]
    return np.hypot(gx, gy)


def shift(a, b):
    A, B = edges(a), edges(b)
    win = np.hanning(A.shape[0])[:, None] * np.hanning(A.shape[1])[None, :]
    X = np.fft.fft2(B * win) * np.conj(np.fft.fft2(A * win))
    r = np.fft.ifft2(X / (np.abs(X) + 1e-9)).real
    py, px = np.unravel_index(np.argmax(r), r.shape)
    H, W = r.shape
    sub = lambda m, c, p: 0.0 if (m - 2 * c + p) == 0 else 0.5 * (m - p) / (m - 2 * c + p)
    sx = sub(r[py, (px - 1) % W], r[py, px], r[py, (px + 1) % W]); sy = sub(r[(py - 1) % H, px], r[py, px], r[(py + 1) % H, px])
    dy = py - H if py > H / 2 else py; dx = px - W if px > W / 2 else px
    return [int(dx), int(dy)], [round(dx + sx, 3), round(dy + sy, 3)]


def hp(a):
    """The fine grain: luma minus its 5 x 5 mean."""
    L = a @ np.array([0.299, 0.587, 0.114])
    k = 5; pd = np.pad(L, k // 2, mode='edge')
    c = np.cumsum(np.cumsum(pd, 0), 1); c = np.pad(c, ((1, 0), (1, 0)))
    box = (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)
    return L - box


res = []
for m in meta:
    tag = m['tag']
    S0 = load(f'{tag}-rest-on.png')
    h, w = S0.shape[:2]
    box = lambda r, g=0: (max(0, int(np.floor(r[0])) - g), max(0, int(np.floor(r[1])) - g), min(w, int(np.ceil(r[2])) + g), min(h, int(np.ceil(r[3])) + g))
    mask = lambda r, g=0: (lambda x0, y0, x1, y1: (np.s_[y0:y1, x0:x1]))(*box(r, g))
    btn = np.zeros((h, w), bool); btn[mask(m['rects']['btn'], 2)] = True
    img = np.zeros((h, w), bool); img[mask(m['rects']['img'])] = True
    fn = np.zeros((h, w), bool); fn[mask(m['rects']['fn'])] = True
    P = img & ~fn & ~btn                  # the picture, as shown
    O = ~img & ~btn                       # everything around it (the footnote's block counted with the picture's box)
    FN = fn & ~btn
    x0, y0, x1, y1 = box(m['rects']['img'])
    for dd in m['dirs']:
        S = S0 if dd['dir'] == 'off' else load(f'{tag}-rest-off.png')
        E = load(f'{tag}-rest-{dd["dir"]}.png')
        D = E - S
        chg = (np.abs(D).max(axis=2) >= 3) & P
        same = (np.abs(D).max(axis=2) == 0) & P
        rows = []
        for t in dd['steps']:
            F = load(f'{tag}-{dd["dir"]}-{t:03d}.png')
            b = float(((F - S)[chg] * D[chg]).sum() / (D[chg] ** 2).sum())
            mix = S + b * D
            e = np.abs(F - mix)[P]
            bias = float((F - mix)[P].mean())
            gF, gM = hp(F)[P], hp(mix)[P]
            grain = float(np.corrcoef(gF, gM)[0, 1])
            sh, sub = shift(S[y0:y1, x0:x1], F[y0:y1, x0:x1])
            rows.append(dict(t=t, b=round(b, 4), ease=round(ease(t / 300), 4), opacity=dd['opacity'][dd['steps'].index(t)],
                             res_max=round(float(e.max()), 2), res_rms=round(float(np.sqrt((e ** 2).mean())), 3), res_p999=round(float(np.percentile(e, 99.9)), 2),
                             res_mean=round(bias, 3), grain_corr=round(grain, 4), grain_rms=round(float(gM.std()), 3),
                             static_max=float(np.abs(F - S)[same].max()) if same.any() else None,
                             outside_max=float(np.abs(F - S)[O].max()), footnote_max=float(np.abs(F - S)[FN].max()) if FN.any() else None,
                             shift=sh, shift_sub=sub))
        F0, F1 = load(f'{tag}-{dd["dir"]}-000.png'), load(f'{tag}-{dd["dir"]}-300.png')
        keep = ~btn
        bs = [r['b'] for r in rows]
        res.append(dict(page=m['page'], vp=m['vp'], dir=dd['dir'], timing=dd['timing'], pressed_after=dd['pressed'],
                        changing_px=int(chg.sum()), static_px=int(same.sum()), picture_px=int(P.sum()),
                        start_jump=float(np.abs(F0 - S)[keep].max()), end_jump=float(np.abs(F1 - E)[keep].max()),
                        b_vs_ease_max=round(max(abs(r['b'] - r['ease']) for r in rows), 4),
                        b_monotonic=all(bs[i + 1] >= bs[i] - 1e-3 for i in range(len(bs) - 1)),
                        res_max=max(r['res_max'] for r in rows), res_rms_max=max(r['res_rms'] for r in rows), res_p999_max=max(r['res_p999'] for r in rows),
                        res_mean_absmax=max(abs(r['res_mean']) for r in rows), grain_corr_min=min(r['grain_corr'] for r in rows),
                        grain_rms=min(r['grain_rms'] for r in rows),
                        static_max=max((r['static_max'] or 0) for r in rows), outside_max=max(r['outside_max'] for r in rows),
                        footnote_max=max((r['footnote_max'] or 0) for r in rows),
                        shifts=sorted({tuple(r['shift']) for r in rows}), shift_sub_max=max(max(abs(v) for v in r['shift_sub']) for r in rows),
                        layout_shift=round(sum(s['v'] for s in m['shifts']), 5), errs=m['errs'], rows=rows))
json.dump(res, open(outf, 'w'), indent=1)
for r in res:
    print(f"{r['page']:<18} {r['vp']:<8} {r['dir']:<3} px changing {r['changing_px']:>6}, still {r['static_px']:>6} | "
          f"start/end jump {r['start_jump']:.0f}/{r['end_jump']:.0f} | mix vs ease max {r['b_vs_ease_max']:.4f} {'monotonic' if r['b_monotonic'] else 'NOT MONOTONIC'} | "
          f"left over max {r['res_max']:.1f} rms {r['res_rms_max']:.2f} p99.9 {r['res_p999_max']:.1f} mean {r['res_mean_absmax']:.2f} | grain corr min {r['grain_corr_min']:.4f} (grain rms {r['grain_rms']:.2f}) | still px max {r['static_max']:.0f} | "
          f"outside max {r['outside_max']:.0f} footnote {r['footnote_max']:.0f} | shift {r['shifts']} sub {r['shift_sub_max']:.3f} | CLS {r['layout_shift']}")
