"""The rooms' three wall pieces (the owner, 15 Dec 16:22: "you're using the same wall art in multiple places"): three
different works, no two sharing a medium, palette or motif, no circles, no black stroke on washed paper.

    W1  art-w1    1.00 x 0.62 m  an abstract painted with a knife on linen: angular scraped planes in earth and slate,
                                 the raw linen showing between them, impasto ridges along the knife's drag (+ a height map)
    W2  photo-bw  print area of the 0.70 x 0.95 glazed frame: a black-and-white photograph, a portrait crop of the bare
                                 tree over still water in Poly Haven's 'gray_pier' HDRI by Sergey Rudavin (CC0,
                                 polyhaven.com/a/gray_pier), toned to a neutral silver gelatin print with grain
    K   textile-k 0.50 x 0.68 m  a hand-woven panel: indigo and teal stripes of varied width on an undyed ground,
                                 the weave's warp and weft drawn in (+ a height map); hung from a rod, fringed (rooms3_ext)

All generated here from noise and geometry, no source artwork. Run with the CAD venv's Python (numpy, scipy, PIL):
    .venv-fab/bin/python spinoffs/barkhorn/campaign/rooms3/make_art.py
"""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G, map_coordinates

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'tex')
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255


def save(a, name, q=90):
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, name), quality=q)


def linen(h, w, rnd):
    """Raw linen: irregular slubbed threads both ways, about 22 threads per cm at 2000 px a metre (so ~9 px a thread)."""
    y, x = np.mgrid[0:h, 0:w].astype(float)
    jx = G(rnd.standard_normal((h, w)), 30) * 40; jy = G(rnd.standard_normal((h, w)), 30) * 40
    wa = 0.5 + 0.5 * np.sin(2 * np.pi * (x + jx) / 4.6); we = 0.5 + 0.5 * np.sin(2 * np.pi * (y + jy) / 4.6)
    slub = G(rnd.standard_normal((h, w)), (0.8, 12)) * 0.5 + G(rnd.standard_normal((h, w)), (12, 0.8)) * 0.5
    chk = ((np.floor((x + jx) / 4.6) + np.floor((y + jy) / 4.6)) % 2)
    return np.clip(0.5 + 0.25 * (chk * wa - (1 - chk) * we) + 0.6 * slub, 0, 1)


def art_w1(W=2000, H=1240, seed=11):
    rnd = np.random.default_rng(seed)
    y, x = np.mgrid[0:H, 0:W].astype(float)
    ln = linen(H, W, rnd)
    raw = hexc('#CFC2A8')[None, None] * (0.86 + 0.18 * ln[..., None])
    col = raw.copy(); hgt = 0.15 * ln; cover = np.zeros((H, W))
    # the planes: scraped quadrilaterals laid down in order, each dragged with the knife along its own angle
    planes = [('#4F5B62', [(-60, 260), (1180, 140), (1260, 760), (-80, 880)], 12),     # slate, the left mass
              ('#7A6A55', [(980, -40), (2080, -60), (2060, 620), (1060, 700)], -8),     # umber, upper right
              ('#A69A80', [(520, 640), (1540, 560), (1600, 1300), (430, 1300)], 4),     # pale ochre-grey, lower
              ('#353839', [(1180, 520), (1420, 500), (1460, 1080), (1210, 1120)], 88),  # charcoal, an upright slab
              ('#8C979A', [(140, 980), (700, 930), (760, 1300), (100, 1300)], -3),      # grey-blue, lower left
              ('#D6CFBF', [(1500, 700), (2060, 640), (2060, 1010), (1560, 1060)], 6)]   # chalk, a lit edge
    for hx, quad, ang in planes:
        q = np.array(quad, float) + rnd.normal(0, 18, (4, 2))
        # a ragged-edged mask: inside the polygon, its edge broken by the knife's lift
        from matplotlib.path import Path
        m = Path(q).contains_points(np.c_[x.ravel(), y.ravel()]).reshape(H, W).astype(float)
        edge = G(rnd.standard_normal((H, W)), 5) * 14 + G(rnd.standard_normal((H, W)), 25) * 40   # the knife's lift, fine and broad
        m = np.clip(G(m, 6.0) + 0.05 * edge, 0, 1); m = (m > 0.5).astype(float)
        a = np.radians(ang); u = x * np.cos(a) + y * np.sin(a); v = -x * np.sin(a) + y * np.cos(a)
        # drag: long streaks along u, where the paint is thin the linen shows through
        streak = G(rnd.standard_normal((H, W)), (2, 2)) ; streak = map_coordinates(G(rnd.standard_normal((H // 2 + 400, W // 2 + 400)), (1.6, 30)),
                                                                                [(v / 2) % (H // 2 + 399), (u / 6) % (W // 2 + 399)], order=1)
        streak = (streak - streak.mean()) / (streak.std() + 1e-9)
        patch = G(rnd.standard_normal((H, W)), 35); patch /= patch.std() + 1e-9
        thin = np.clip(0.62 + 0.16 * streak + 0.28 * patch, 0, 1)   # 1 thick paint, 0 scraped to the weave
        base = hexc(hx)[None, None]
        tone = base * (0.95 + 0.05 * np.clip(streak, -2, 2)[..., None] / 2) * (1 + 0.06 * patch[..., None])
        k = (m * (0.55 + 0.45 * thin))[..., None]
        k = np.where(m[..., None] > 0, np.maximum(k, 0.35 + 0.65 * (1 - 0.6 * (1 - ln[..., None]))), 0)
        col = col * (1 - k) + tone * k
        ridge = np.abs(G(np.diff(np.pad(thin, ((0, 0), (0, 1)), mode='edge'), axis=1), 1.5)) * 6
        hgt = hgt * (1 - m) + m * (0.45 + 0.35 * thin + ridge); cover = np.maximum(cover, m)
    # a knife's ridge along every plane's edge (paint pushed to the end of a stroke)
    e = G(cover, 1.2); rim = np.clip(np.abs(np.gradient(e)[0]) + np.abs(np.gradient(e)[1]), 0, 0.5) * 2
    hgt = np.clip(hgt + 0.5 * rim, 0, 1)
    shade = 1 + 0.10 * (G(hgt, 1.0) - G(hgt, 4.0))[..., None] * 3      # the impasto catches the light a little in the albedo
    save(col * shade, 'art-w1.jpg'); save(np.repeat(G(hgt, 0.7)[..., None], 3, -1), 'art-w1_h.png')


def photo_bw(W=900, H=1310, seed=5):
    sys.path.insert(0, os.path.join(ROOT, 'studio', 'engine')); import assets
    rgb = assets.read_hdr(os.path.join(ROOT, 'studio', 'assets', 'cache', 'hdris', 'gray_pier_4k.hdr'))   # CC0, Poly Haven
    h, w = rgb.shape[:2]
    cx, top, ch = int(w * 0.684), int(h * 0.115), int(h * 0.64)                # the bare tree, the bank and its reflection
    cw = int(ch * W / H)
    c = rgb[top:top + ch, cx - cw // 2:cx + cw // 2]
    y = c @ np.array([0.2126, 0.7152, 0.0722])
    y = y / (np.percentile(y, 99.5) + 1e-9); y = np.clip(y, 0, 1) ** (1 / 2.2)
    y = np.array(Image.fromarray((y * 65535).astype(np.uint16)).resize((W, H), Image.LANCZOS)) / 65535.0
    y = 0.04 + 0.92 * (3 * y ** 2 - 2 * y ** 3) ** 1.15                           # a print's paper white and black, a firm grade
    rnd = np.random.default_rng(seed)
    y = np.clip(y + 0.028 * G(rnd.standard_normal(y.shape), 0.6) * np.sqrt(np.clip(y * (1 - y), 0, 1)) * 2, 0, 1)   # silver grain
    yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / W, (yy - H / 2) / H)
    y = y * (1 - 0.10 * r ** 2)                                                      # a slight burn at the corners
    save(np.stack([y * 0.995, y * 0.99, y * 0.975], -1), 'photo-bw.jpg', 92)       # neutral, a hair warm (fibre paper)


def textile_k(W=1000, H=1360, seed=7):
    rnd = np.random.default_rng(seed)
    y, x = np.mgrid[0:H, 0:W].astype(float)
    pitch = 4.0                                                                       # about 5 threads a cm at 2000 px a m
    gx = np.floor(x / pitch); gy = np.floor(y / pitch)
    over = ((gx + gy) % 2).astype(float)                                              # plain weave: warp over, then weft
    ground = hexc('#D9CDB4'); indigo = hexc('#24395A'); teal = hexc('#2F6B6A'); dk = hexc('#1C2638')
    # the design in cells (weft-faced bands: the colour is the weft's), drawn on a coarse grid of 'picks'
    gy_c = gy; gx_c = gx
    col = np.broadcast_to(ground, (H, W, 3)).copy()
    def band(y0, y1, c):
        msk = (gy_c >= y0) & (gy_c < y1); col[msk] = c
    # (16:41, the coordinator: no diamonds, they echoed the rugs' lozenges) horizontal stripes of varied width, weft-faced,
    # grouped toward the top and the hem with a wide quiet ground between: picks counted from the top (340 in all)
    for y0, n, c in [(10, 3, indigo), (16, 12, indigo), (31, 2, teal), (36, 5, teal), (44, 2, indigo),
                     (118, 2, teal), (124, 22, indigo), (149, 3, teal), (155, 2, indigo),
                     (268, 4, teal), (275, 2, indigo), (280, 14, teal), (297, 2, indigo), (302, 8, indigo), (313, 2, teal)]:
        band(y0, y0 + n, c)
    # a weft-float ticking in two of the stripes (the yarns swapped every 6 warps), so they read as woven, not printed
    t = (np.floor(gx_c / 6) % 2 == 0)
    col[(gy_c >= 20) & (gy_c < 24) & t] = teal; col[(gy_c >= 285) & (gy_c < 289) & t] = indigo
    # abrash: the dyes vary pick by pick (hand-dyed yarn), and a thread's slub
    abr = 1 + 0.025 * G(rnd.standard_normal((int(H / pitch) + 1, 1)), (1.5, 0))[gy.astype(int), 0][..., None] * 3
    slub = 1 + 0.035 * G(rnd.standard_normal((H, W)), (0.7, 6))[..., None]
    thread = 0.88 + 0.12 * np.sin(np.pi * ((x % pitch) / pitch * over + (y % pitch) / pitch * (1 - over)))[..., None]
    col = np.clip(col * abr * slub * thread, 0, 1)
    hgt = 0.5 + 0.35 * (thread[..., 0] - 0.9) / 0.1 * 0.5 + 0.15 * over
    save(col, 'textile-k.jpg'); save(np.repeat(G(hgt, 0.5)[..., None], 3, -1), 'textile-k_h.png')


def rug_k(W=1500, H=1900, seed=21):
    """(20:48, the critic's K round) K's rug, not a Beni: a flatweave in an oatmeal ground, tightly weft-faced, heathered
    yarn with a faint abrash, and a quiet border: a 5 cm taupe band 7 cm in from the edge with a fine line inside it.
    No stripes in the field, no lozenges. About 1.0 m per 1000 px (the rug is sized in the room)."""
    rnd = np.random.default_rng(seed)
    y, x = np.mgrid[0:H, 0:W].astype(float)
    ground, band, line = hexc('#CDBFA6'), hexc('#9C8E78'), hexc('#7E7262')
    col = np.broadcast_to(ground, (H, W, 3)).copy()
    d = np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y))          # px from the nearest edge
    col[(d >= 70) & (d < 120)] = band
    col[(d >= 132) & (d < 137)] = line
    pitch = 3.0
    pick = np.floor(y / pitch)
    heather = G(rnd.standard_normal((H, W)), (0.6, 2.5)) * 0.06                       # yarns of several shades, along the weft
    abr = G(rnd.standard_normal((int(H / pitch) + 2, 1)), (2.0, 0))[pick.astype(int), 0] * 0.015
    ridge = 0.5 + 0.5 * np.cos(2 * np.pi * (y % pitch) / pitch)                    # each weft pick a low ridge
    warp = 0.5 + 0.5 * np.cos(2 * np.pi * x / 2.2)
    col = np.clip(col * (1 + heather[..., None] + abr[..., None]) * (0.93 + 0.07 * ridge[..., None]), 0, 1)
    hgt = 0.45 * ridge + 0.15 * warp + 0.4 * G(rnd.standard_normal((H, W)), 3) * 2
    save(col, 'rug-k-flat.jpg'); save(np.repeat(np.clip(hgt, 0, 1)[..., None], 3, -1), 'rug-k-flat_h.png')


def rug_k2(seed=21, mm=0.5, size=(1300, 1540), out='rug-k-flat2'):
    """(K1 final critic, fix 5) K's flatweave at its true size (1.30 x 1.39 m, 0.5 mm a pixel): a warmer flax ground
    (b* about +5 on the last), heathered yarn (about 4-6 L* at 0.5-3 cm), a weft-faced rib every 4 mm (the normal), a
    faint abrash along the picks, and a 5.5 cm taupe band 6 cm in from the edge, woven like the field, its inner edge
    wandering a few mm. Square corners; no hairlines."""
    rnd = np.random.default_rng(seed)
    W, H = int(size[0] / mm), int(size[1] / mm)            # (K1 critic D) 1.30 x 1.54 m, was 1.39 long
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    ground, band = hexc('#D2BF9B'), hexc('#8F7F68')
    d = np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y)) * mm        # mm from the nearest edge
    wob = G(rnd.standard_normal((H, W)).astype(np.float32), 60); wob = wob / wob.std() * 2.5     # the inner edge wanders (+-2.5 mm)
    pk = rnd.standard_normal((H, 1)).astype(np.float32) * 0.8                       # and steps a little with each pick
    inb = (d >= 60 + 0.4 * pk) & (d < 115 + wob + pk)
    col = np.where(inb[..., None], band, ground).astype(np.float32)
    pitch = 4.0 / mm                                                                # a rib every 4 mm, along the weft (x)
    ridge = 0.5 + 0.5 * np.cos(2 * np.pi * y / pitch)
    pick = np.floor(y / pitch).astype(int)
    abr = G(rnd.standard_normal(pick.max() + 2).astype(np.float32), 3)[pick] * 0.03            # abrash: picks of a shade
    heat = (G(rnd.standard_normal((H, W)).astype(np.float32), (4, 20)) * 3.0 +                  # 0.5-3 cm heathering
            G(rnd.standard_normal((H, W)).astype(np.float32), (12, 50)) * 6.0)
    heat = heat / heat.std() * 0.055                                                # about +-5 L* on the ground
    yarn = G(rnd.standard_normal((H, W)).astype(np.float32), (0.8, 3.0)); yarn = yarn / yarn.std() * 0.03
    col = np.clip(col * (1 + heat + yarn + abr)[..., None] * (0.94 + 0.06 * ridge)[..., None], 0, 1)
    warp = 0.5 + 0.5 * np.cos(2 * np.pi * x / (2.5 / mm))
    hgt = 0.55 * ridge + 0.12 * warp + 0.33 * (0.5 + yarn * 8)
    save(col, out + '.jpg'); Image.fromarray((np.clip(hgt, 0, 1) * 255).astype(np.uint8), 'L').save(os.path.join(OUT, out + '_h.png'), optimize=True)


def covers_top(N=700):
    """(W1 re-preview critic, fix 3: 'cream-b' showed twice) two wordless jackets used only in W1's top-centre bay:
    an ochre ground with a low black band and a small rust disc; a slate ground with a pale half-disc on a fine rule."""
    from PIL import ImageDraw, ImageFilter
    im = Image.new('RGB', (N, N), '#B58B4C'); d = ImageDraw.Draw(im)
    d.rectangle([0, int(N * 0.70), N, int(N * 0.76)], fill='#1D1A17')
    d.ellipse([int(N * 0.58), int(N * 0.30), int(N * 0.76), int(N * 0.48)], fill='#8E3B24')
    im = im.filter(ImageFilter.GaussianBlur(0.6)); a_ = np.asarray(im).astype(float) / 255
    a_ = np.clip(a_ * (1 + G(np.random.default_rng(3).standard_normal((N, N)), 3.0)[..., None] * 0.3), 0, 1)
    save(a_, 'cover-w1a.jpg')
    im = Image.new('RGB', (N, N), '#4A5560'); d = ImageDraw.Draw(im)
    d.pieslice([int(N * 0.18), int(N * 0.22), int(N * 0.82), int(N * 0.86)], 180, 360, fill='#D9CDB4')
    d.line([(int(N * 0.10), int(N * 0.54)), (int(N * 0.90), int(N * 0.54))], fill='#D9CDB4', width=3)
    im = im.filter(ImageFilter.GaussianBlur(0.6)); a_ = np.asarray(im).astype(float) / 255
    a_ = np.clip(a_ * (1 + G(np.random.default_rng(4).standard_normal((N, N)), 3.0)[..., None] * 0.3), 0, 1)
    save(a_, 'cover-w1b.jpg')


def vu_scale(W=440, H=280):
    """(W1 final critic, fix 5) a VU meter's printed scale, wordless: a cream card, a thin black arc with ticks, the last
    third of the arc and its ticks red, the needle's pivot below the card (the needle is modelled)."""
    from PIL import ImageDraw
    im = Image.new('RGB', (W, H), '#E8DDC2'); d = ImageDraw.Draw(im)
    cx, cy, r = W / 2, H * 1.18, H * 0.95
    import math as m
    a0, a1 = m.radians(-48), m.radians(48)
    pts = [(cx + r * m.sin(a0 + (a1 - a0) * t / 100), cy - r * m.cos(a0 + (a1 - a0) * t / 100)) for t in range(101)]
    d.line(pts[:68], fill='#1A1714', width=3); d.line(pts[67:], fill='#B3261E', width=5)
    for k in range(21):
        a = a0 + (a1 - a0) * k / 20; L = 22 if k % 5 == 0 else 12; col = '#B3261E' if k >= 14 else '#1A1714'
        d.line([(cx + r * m.sin(a), cy - r * m.cos(a)), (cx + (r - L) * m.sin(a), cy - (r - L) * m.cos(a))], fill=col, width=3 if k % 5 == 0 else 2)
    im.save(os.path.join(OUT, 'vu-scale.jpg'), quality=92)


if __name__ == '__main__':
    which = sys.argv[1:] or ['art_w1', 'photo_bw', 'textile_k']
    for f in which:
        globals()[f](); print('made', f)
