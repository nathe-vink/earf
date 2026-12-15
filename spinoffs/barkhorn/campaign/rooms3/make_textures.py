"""rooms3's printed and woven things, all invented here (the coordinator's 14 Dec brief: two rooms rebuilt from real
references, "mix the references together"; no brands, logos or real titles anywhere):

- two Persian-style rugs (a medallion, spandrels, a lattice field, a vine border and guard stripes, built as a quarter and
  mirrored, then aged: abrash bands, a faded traffic path, worn patches where the warp shows, knot grain) with a pile
  height map for the bump;
- a kilim (stepped and hooked diamonds in bands) for the cushions and the throw;
- an atlas of book spines (hardbacks and paperbacks, invented titles and imprints, read bottom to top), with its json;
- magazine covers with invented mastheads, an ink-brush print, two invented posters, a photographic print (a crop of
  the CC0 garden_nook HDRI, toned);
- the woven lamp shade's weave and the hoop chair's cane, each with an alpha.

    .venv-fab/bin/python spinoffs/barkhorn/campaign/rooms3/make_textures.py   ->  rooms3/tex/*
"""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'tex')
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
FONTS = ['/usr/share/fonts/opentype/inter/Inter-Bold.otf', '/usr/share/fonts/opentype/inter/Inter-Medium.otf',
         '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',
         '/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf',
         '/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf', '/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf']
FONTS = [f for f in FONTS if os.path.exists(f)] or [None]
SYL = ['ka', 'ro', 'mi', 'ten', 'sa', 'vel', 'or', 'an', 'lu', 'dré', 'po', 'nis', 'ta', 'ber', 'el', 'ho', 'qui', 'mar',
       'ost', 'fen', 'li', 'gar', 'tu', 'win', 'del', 'sor', 'ae', 'brin', 'cal', 'ny', 'ves', 'ord', 'ham', 'zel']


def font(size, k=0):
    f = FONTS[k % len(FONTS)]
    return ImageFont.truetype(f, size) if f else ImageFont.load_default()


def word(rnd, n=None):
    return ''.join(rnd.choice(SYL) for _ in range(n or rnd.randint(2, 3))).capitalize()


def hexrgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def noise(shape, scale, rnd, octaves=4):
    """Smooth value noise in 0..1 (bilinear-upsampled random grids, summed over octaves)."""
    h, w = shape; out = np.zeros(shape); amp = 1.0; tot = 0.0
    for o in range(octaves):
        s = max(2, int(scale * 2 ** o))
        g = rnd.random((s + 1, int(s * w / h) + 2))
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
        out += amp * np.asarray(im, float) / 255; tot += amp; amp *= 0.5
    return out / tot


# ---- the rugs --------------------------------------------------------------------------------------------------
def rug(name, W, H, pal, seed):
    rnd = random.Random(seed); nr = np.random.default_rng(seed)
    P = {k: hexrgb(v) for k, v in pal.items()}
    # draw an index map at a quarter, mirror it to the whole
    qw, qh = W // 2, H // 2
    q = Image.new('L', (qw, qh), 0); d = ImageDraw.Draw(q)
    # 0 field, 1 border ground, 2 guard, 3 ivory, 4 gold, 5 accent, 6 dark outline, 7 medallion ground
    b0 = int(W * 0.035); b1 = int(W * 0.13); g = int(W * 0.012)
    d.rectangle([0, 0, qw, qh], fill=2)
    d.rectangle([g, g, qw, qh], fill=6)
    d.rectangle([2 * g, 2 * g, qw, qh], fill=4)
    d.rectangle([b0, b0, qw, qh], fill=1)
    d.rectangle([b1 - g, b1 - g, qw, qh], fill=6)
    d.rectangle([b1, b1, qw, qh], fill=0)
    # the vine border: rosettes and leaves along the band
    bw = b1 - b0; cy = b0 + bw // 2
    step = int(bw * 1.15)
    for x in range(b0 + step // 2, qw + step, step):
        r = bw * 0.30
        for k2 in range(8):
            a = k2 * math.pi / 4
            d.ellipse([x + math.cos(a) * r * 0.7 - r * 0.28, cy + math.sin(a) * r * 0.7 - r * 0.28,
                       x + math.cos(a) * r * 0.7 + r * 0.28, cy + math.sin(a) * r * 0.7 + r * 0.28], fill=3 if k2 % 2 else 5)
        d.ellipse([x - r * 0.35, cy - r * 0.35, x + r * 0.35, cy + r * 0.35], fill=4)
        d.line([x + r, cy, x + step - r, cy + (r * 0.6 if (x // step) % 2 else -r * 0.6)], fill=4, width=max(2, int(bw * 0.05)))
    for y in range(b0 + step // 2, qh + step, step):
        cx = b0 + bw // 2; r = bw * 0.30
        for k2 in range(8):
            a = k2 * math.pi / 4
            d.ellipse([cx + math.cos(a) * r * 0.7 - r * 0.28, y + math.sin(a) * r * 0.7 - r * 0.28,
                       cx + math.cos(a) * r * 0.7 + r * 0.28, y + math.sin(a) * r * 0.7 + r * 0.28], fill=3 if k2 % 2 else 5)
        d.ellipse([cx - r * 0.35, y - r * 0.35, cx + r * 0.35, y + r * 0.35], fill=4)
    # the field: a lattice of small diamonds with leaf pairs
    cell = int(W * 0.06)
    for yy in range(b1 + cell // 2, qh + cell, cell):
        for xx in range(b1 + cell // 2, qw + cell, cell):
            o = cell * 0.30
            off = (cell // 2) if ((yy - b1) // cell) % 2 else 0
            x0 = xx + off
            d.polygon([(x0, yy - o), (x0 + o * 0.7, yy), (x0, yy + o), (x0 - o * 0.7, yy)], fill=5 if (xx // cell) % 3 else 4)
            d.ellipse([x0 - o * 0.18, yy - o * 0.18, x0 + o * 0.18, yy + o * 0.18], fill=3)
            d.line([x0 + o * 0.8, yy - o * 0.8, x0 + o * 1.25, yy - o * 1.25], fill=6, width=2)
            d.line([x0 - o * 0.8, yy + o * 0.8, x0 - o * 1.25, yy + o * 1.25], fill=6, width=2)
    # a repeating floret between the lattice's diamonds (the critic, round 4: a random scatter read as a print); the
    # colour shifts by row, as a weaver changes yarn, and the knot grain and abrash below give the pile its variation
    for yy in range(b1 + cell, qh + cell, cell):
        row = (yy - b1) // cell
        for xx in range(b1 + cell, qw + cell, cell):
            x0 = xx + ((cell // 2) if row % 2 else 0) - cell // 2; o = cell * 0.13
            c = (3, 7, 4)[row % 3]
            for a in range(4):
                ax, ay = math.cos(a * math.pi / 2 + math.pi / 4) * o, math.sin(a * math.pi / 2 + math.pi / 4) * o
                d.ellipse([x0 + ax - o * 0.45, yy + ay - o * 0.45, x0 + ax + o * 0.45, yy + ay + o * 0.45], fill=c)
            d.ellipse([x0 - o * 0.35, yy - o * 0.35, x0 + o * 0.35, yy + o * 0.35], fill=6)
    # spandrel in the corner
    sp = int(W * 0.24)
    d.pieslice([b1 - sp, b1 - sp, b1 + sp, b1 + sp], 0, 90, fill=7)
    d.pieslice([b1 - sp * 0.8, b1 - sp * 0.8, b1 + sp * 0.8, b1 + sp * 0.8], 0, 90, fill=6)
    d.pieslice([b1 - sp * 0.74, b1 - sp * 0.74, b1 + sp * 0.74, b1 + sp * 0.74], 0, 90, fill=7)
    for k2 in range(6):
        a = math.radians(8 + k2 * 15); rr = sp * 0.45
        x, y = b1 + math.cos(a) * rr, b1 + math.sin(a) * rr
        d.ellipse([x - sp * 0.06, y - sp * 0.06, x + sp * 0.06, y + sp * 0.06], fill=4 if k2 % 2 else 3)
    # the medallion at the centre (the quarter's far corner), lobed
    mr = int(min(W, H) * 0.21)
    lob = 12
    for ring, fill in ((1.0, 6), (0.95, 7), (0.70, 6), (0.66, 4), (0.46, 5), (0.30, 3), (0.14, 6)):
        pts = []
        for i in range(lob * 8 + 1):
            a = math.pi + i / (lob * 8) * math.pi / 2
            r = mr * ring * (1 + 0.08 * math.cos(a * lob))
            pts.append((qw + math.cos(a) * r * 1.0, qh + math.sin(a) * r * 1.35))
        d.polygon([(qw, qh)] + pts, fill=fill)
    # pendants on the long axis, drawn whole beyond the medallion's outline (its top at about mr * 1.46): a lobed drop with
    # a dark outline, a gold body and an ivory heart, and a finial (the critic, round 4: a flat rhombus pasted across it)
    top = mr * 1.47
    for grow, fill in ((1.0, 6), (0.82, 4), (0.42, 3)):
        h0, h1, wd = top + mr * 0.04 * (1 - grow), top + mr * 0.40 * grow + mr * 0.04 * (1 - grow), mr * 0.16 * grow
        mid = (h0 + h1) / 2
        d.polygon([(qw, qh - h1), (qw - wd * 0.55, qh - mid - (h1 - h0) * 0.22), (qw - wd, qh - mid),
                   (qw - wd * 0.55, qh - mid + (h1 - h0) * 0.22), (qw, qh - h0)], fill=fill)
    d.ellipse([qw - mr * 0.05, qh - top - mr * 0.52, qw + mr * 0.05, qh - top - mr * 0.42], fill=6)
    qa = np.asarray(q)
    full = np.zeros((H, W), np.uint8)
    full[:qh, :qw] = qa; full[:qh, W - qw:] = qa[:, ::-1]
    full[H - qh:, :qw] = qa[::-1]; full[H - qh:, W - qw:] = qa[::-1, ::-1]
    cols = np.stack([P['field'], P['border'], P['guard'], P['ivory'], P['gold'], P['accent'], P['dark'], P['medal']])
    img = np.asarray(Image.fromarray(cols[full].astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1)), float)
    # knot grain: the image read in knots of 3 px, each a touch off
    kn = 3
    kj = nr.normal(0, 7, (H // kn + 1, W // kn + 1, 1)).repeat(kn, 0).repeat(kn, 1)[:H, :W]
    img = img + kj
    # abrash: horizontal bands where a new dye lot started
    ab = np.zeros((H, 1, 1)); y = 0
    while y < H:
        h2 = rnd.randint(H // 30, H // 8); ab[y:y + h2] = rnd.uniform(-14, 10); y += h2
    img = img + ab * np.array([1.0, 0.7, 0.5])
    # fading and wear: a traffic path along the long axis, light falling on one end, worn patches showing warp
    yy, xx = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]
    path = np.exp(-((xx - rnd.uniform(0.35, 0.65)) / 0.22) ** 2) * (0.5 + 0.5 * noise((H, W), 3, nr))
    sun = np.clip(1.2 - yy * 1.6, 0, 1) * 0.35
    lum = img.mean(-1, keepdims=True)
    fade = np.clip(path * 0.45 + sun, 0, 0.7)[..., None]
    img = img * (1 - fade) + (lum * 0.55 + hexrgb('#D8CCB4') * 0.45) * fade
    wn = noise((H, W), 6, nr)
    worn = np.clip((wn - 0.80) * 6, 0, 1) * np.clip(path * 1.6, 0, 1)
    warp = hexrgb('#CFC2A6') + ((np.arange(W) % 6 < 2)[None, :, None] * -18)
    img = img * (1 - worn[..., None]) + warp * worn[..., None]
    grime = noise((H, W), 2, nr)[..., None]
    img = img * (0.88 + 0.16 * grime)
    img = np.clip(img, 0, 255).astype(np.uint8)
    Image.fromarray(img).save(os.path.join(OUT, name + '.jpg'), quality=90)
    # pile height: knots, lower where worn
    hgt = 0.65 + 0.2 * (kj[..., 0] / 14) + 0.15 * noise((H, W), 40, nr, 2) - 0.55 * worn
    Image.fromarray((np.clip(hgt, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, name + '_h.png'))


# ---- the kilim -------------------------------------------------------------------------------------------------
def kilim(name='kilim', N=1024, seed=5):
    rnd = random.Random(seed); nr = np.random.default_rng(seed)
    pal = ['#8E2A1E', '#2B3550', '#C79A3E', '#E2D6BE', '#2A211C', '#6E7B4E', '#B5552C']
    im = Image.new('RGB', (N, N), pal[0]); d = ImageDraw.Draw(im)
    y = 0
    while y < N:
        h = rnd.choice([40, 64, 96, 140]); bg = rnd.choice(pal); fg = rnd.choice([p for p in pal if p != bg])
        d.rectangle([0, y, N, y + h], fill=bg)
        if h >= 64:
            w = h * 1.2; st = max(6, int(h / 8))
            for x in np.arange(0, N + w, w):
                cx, cy = x + w / 2, y + h / 2
                for k in range(0, int(h / 2), st):     # stepped diamond
                    d.rectangle([cx - (h / 2 - k) * 0.9, cy - k - st / 2, cx + (h / 2 - k) * 0.9, cy - k + st / 2], fill=fg)
                    d.rectangle([cx - (h / 2 - k) * 0.9, cy + k - st / 2, cx + (h / 2 - k) * 0.9, cy + k + st / 2], fill=fg)
                d.rectangle([cx - st, cy - st, cx + st, cy + st], fill=rnd.choice(pal))
                for s in (-1, 1):                       # hooks
                    d.rectangle([cx + s * h * 0.55 - st / 2, cy - h * 0.3, cx + s * h * 0.55 + st / 2, cy - h * 0.1], fill=fg)
        else:
            for x in range(0, N, 16):
                d.rectangle([x, y + h // 3, x + 8, y + 2 * h // 3], fill=fg)
        y += h
    a = np.asarray(im, float)
    a += nr.normal(0, 6, (N, N, 1)).repeat(1, -1)
    a += (np.arange(N) % 4 < 2)[None, :, None] * -10            # weft ribs
    a *= (0.9 + 0.12 * noise((N, N), 3, nr))[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, name + '.jpg'), quality=90)


# ---- book spines -----------------------------------------------------------------------------------------------
def books(name='books', H=1024, seed=11, count=180):
    """Spines bottom to top. H px is 260 mm, so a column of w px is w * 260 / H mm thick."""
    rnd = random.Random(seed); nr = np.random.default_rng(seed)
    cloth = ['#5B2C24', '#2E3B2F', '#1F2A3A', '#6B5A3A', '#3A2A33', '#7A6A4F', '#2B2B2B', '#8C3B2C', '#4E5A5E', '#A08B5B']
    paper = ['#E8DFC9', '#F0EBE0', '#D9472B', '#E7B23A', '#2F6E8E', '#1E1E1E', '#7FA36A', '#C9C2B2', '#9D2F3A', '#E6E1D3',
             '#4C6B9A', '#D7CBA8']
    widths = [int(rnd.choice([18, 22, 26, 30, 34, 40, 48, 56, 64, 80]) * rnd.uniform(0.9, 1.1)) for _ in range(count)]
    W = sum(widths); im = Image.new('RGB', (W, H), '#222'); d = ImageDraw.Draw(im)
    meta = []; x = 0
    for i, w in enumerate(widths):
        hard = rnd.random() < 0.45
        hmm = rnd.uniform(178, 198) if not hard else rnd.uniform(205, 250)
        top = int(H * (1 - hmm / 260))
        g = rnd.choice(cloth if hard else paper)
        d.rectangle([x, 0, x + w - 1, H], fill=g)
        gl = hexrgb(g).mean()
        ink = '#EDE6D2' if gl < 110 else '#1B1A18'
        if hard and rnd.random() < 0.6:
            ink = '#C9A55A'
        if hard:                                        # bands at head and tail
            for yb in (top + 28, H - 46):
                d.rectangle([x + 2, yb, x + w - 3, yb + 4], fill=ink)
        elif rnd.random() < 0.5:                        # a paperback's colour block
            d.rectangle([x, top + int((H - top) * 0.62), x + w - 1, top + int((H - top) * 0.80)], fill=rnd.choice(paper))
        # the title, rotated to read bottom to top, and an imprint block at the foot
        t = (word(rnd) + (' ' + word(rnd) if rnd.random() < 0.6 else '')).upper() if rnd.random() < 0.5 else word(rnd) + ' ' + word(rnd)
        fs = max(9, min(int(w * 0.55), 40))
        tl = Image.new('RGBA', (int((H - top) * 0.7), fs + 6), (0, 0, 0, 0))
        ImageDraw.Draw(tl).text((0, 0), t, font=font(fs, i), fill=ink)
        tl = tl.rotate(90, expand=True)
        im.paste(tl, (x + (w - tl.width) // 2, top + int((H - top) * 0.08)), tl)
        d.rectangle([x + w * 0.3, H - 30, x + w * 0.7, H - 18], fill=ink)
        meta.append({'u0': x / W, 'u1': (x + w) / W, 'v_top': top / H, 'w_mm': round(w * 260 / H, 1), 'h_mm': round(hmm, 1),
                     'hard': hard})
        x += w
    a = np.asarray(im, float)
    a *= (0.86 + 0.16 * noise((H, W), 4, nr))[..., None]       # scuffs and fading
    yy = np.arange(H)[:, None, None] / H
    a = a * (1 - 0.18 * np.clip((yy - 0.9) * 10, 0, 1)) + 22 * np.clip((yy - 0.9) * 10, 0, 1)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, name + '.jpg'), quality=90)
    json.dump({'height_px_mm': 260, 'spines': meta}, open(os.path.join(OUT, name + '.json'), 'w'), indent=0)
    # page edges
    pe = Image.new('RGB', (256, 256), '#E4DAC4'); dp = ImageDraw.Draw(pe)
    for yv in range(0, 256, 2):
        dp.line([0, yv, 256, yv], fill='#D6CBB2' if (yv // 2) % 3 else '#EAE2CF')
    pe.save(os.path.join(OUT, 'pages.jpg'), quality=90)


# ---- magazines, prints, posters, the photo ---------------------------------------------------------------------
def magazines(n=8, seed=21):
    rnd = random.Random(seed)
    for k in range(n):
        bgc = rnd.choice(['#EDE7DA', '#1C1C1C', '#D23A2A', '#F2C14E', '#2F5D7C', '#ECE9E2'])
        im = Image.new('RGB', (600, 800), bgc)
        d = ImageDraw.Draw(im)
        # a picture block of shapes, a masthead of invented type, a few lines
        d.rectangle([40, 190, 560, 690], fill=rnd.choice(['#8C6A4F', '#3E5A4C', '#B7A58A', '#5A4E6E', '#A8443A']))
        for _ in range(5):
            r = rnd.randint(40, 180); x, y = rnd.randint(60, 540), rnd.randint(210, 670)
            d.ellipse([x - r, y - r, x + r, y + r], fill=rnd.choice(['#E8DCC6', '#2A2622', '#C98A3A', '#6F8C9A']))
        ink = '#111' if hexrgb(bgc).mean() > 140 else '#F2EEE6'
        d.text((40, 40), word(rnd, 2).upper(), font=font(104, k), fill=ink)
        for j in range(3):
            d.text((40, 710 + j * 26), (word(rnd) + ' ' + word(rnd) + ' ' + word(rnd)).lower(), font=font(20, 1), fill=ink)
        d.rectangle([450, 720, 560, 760], fill=ink)
        im.save(os.path.join(OUT, f'mag-{k:02d}.jpg'), quality=88)


def ink_print(seed=31):
    """An enso: one round brush stroke, thick where the brush lands and dry where it lifts, its ends not meeting (the
    critic, 14 Dec: the earlier gestures read as malformed letters; a circle is clearly not one)."""
    rnd = random.Random(seed); nr = np.random.default_rng(seed)
    W, H = 1200, 1500
    a = np.full((H, W), 236.0) - 10 * noise((H, W), 30, nr, 2)
    im = Image.fromarray(a.astype(np.uint8)).convert('RGB'); d = ImageDraw.Draw(im)
    cx, cy, R = W / 2, H / 2 - 40, 380
    start = math.radians(rnd.uniform(200, 230)); sweep = math.radians(rnd.uniform(318, 334))
    n = 900
    for i in range(n):
        u = i / n; ang = start + sweep * u
        w = 78 * (1 - 0.55 * u) * (1 + 0.15 * math.sin(u * 9))
        rr = R * (1 + 0.03 * math.sin(u * 5 + 1))
        x, y = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
        if u > 0.7 and rnd.random() < (u - 0.7) * 2.2:          # the brush running dry near the end
            continue
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=(18, 18, 20))
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    a = np.asarray(im, float); a += nr.normal(0, 5, a.shape)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'print-ink.jpg'), quality=90)


def posters(seed=41):
    rnd = random.Random(seed)
    for k, (bg, a, b) in enumerate([('#E9E1CF', '#C2412D', '#1F2D3D'), ('#1D1B1A', '#E7B23A', '#DCD3C2')]):
        im = Image.new('RGB', (1000, 1400), bg); d = ImageDraw.Draw(im)
        if k == 0:
            for j in range(9):
                d.ellipse([500 - 420 + j * 40, 560 - 420 + j * 40, 500 + 420 - j * 40, 560 + 420 - j * 40], fill=a if j % 2 else bg)
        else:
            for j in range(14):
                d.rectangle([80 + j * 60, 200, 110 + j * 60, 1000 - j * 30], fill=a if j % 3 else b)
        # (round 3, the coordinator: made-up words on prints read as gibberish: the posters carry no words)
        d.rectangle([80, 1080, 920, 1096], fill=b if k == 0 else a)
        d.rectangle([80, 1130, 560, 1142], fill=b if k == 0 else a)
        im.save(os.path.join(OUT, f'poster-{k}.jpg'), quality=90)


def photo():
    """A photographic print: a crop of the CC0 garden_nook HDRI, toned to a warm silver print."""
    import sys
    sys.path.insert(0, os.path.join(ROOT, 'studio', 'engine'))
    import assets
    rgb = assets.read_hdr(os.path.join(ROOT, 'studio', 'assets', 'cache', 'hdris', 'garden_nook_4k.hdr'))
    h, w = rgb.shape[:2]
    c = rgb[int(h * 0.30):int(h * 0.62), int(w * 0.10):int(w * 0.10) + int(h * 0.32 * 1.4)]
    y = (c @ np.array([0.2126, 0.7152, 0.0722]))
    y = y / (np.percentile(y, 99) + 1e-6); y = np.clip(y, 0, 1) ** (1 / 2.2)
    y = 0.08 + 0.86 * (3 * y ** 2 - 2 * y ** 3)
    tone = np.stack([y * 1.0, y * 0.95, y * 0.86], -1)
    Image.fromarray((tone * 255).astype(np.uint8)).resize((1400, 1000), Image.LANCZOS).save(os.path.join(OUT, 'photo.jpg'), quality=90)


# ---- weaves ----------------------------------------------------------------------------------------------------
def woven(seed=51):
    """The table lamp's shade: an open diagonal weave of flat rattan strips; alpha 0 in the gaps."""
    nr = np.random.default_rng(seed); W, H = 2048, 768
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    p = 40.0
    s1 = (np.abs(((xx + yy) % p) - p / 2) < p * 0.12)          # flat strips with open diamonds between
    s2 = (np.abs(((xx - yy) % p) - p / 2) < p * 0.12)
    over = (((xx + yy) // p + (xx - yy) // p) % 2 == 0)
    strip = s1 | s2
    shade = np.where(s1 & s2, np.where(over, 1.0, 0.82), np.where(s1, 0.92, 0.88))
    base = hexrgb('#B98A52') * (0.85 + 0.2 * noise((H, W), 60, nr, 2))[..., None] * shade[..., None]
    rgba = np.dstack([np.clip(base, 0, 255), strip * 255]).astype(np.uint8)
    Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, 'woven.png'))


def cane(seed=61):
    """The hoop chair's woven bowl: close rattan cane with small octagonal openings."""
    nr = np.random.default_rng(seed); N = 1024
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    p = 32.0
    h = np.abs((yy % p) - p / 2) < p * 0.17
    v = np.abs((xx % p) - p / 2) < p * 0.17
    d1 = np.abs(((xx + yy) % (p * 1.0)) - p / 2) < p * 0.12
    d2 = np.abs(((xx - yy) % (p * 1.0)) - p / 2) < p * 0.12
    m = h | v | d1 | d2
    tone = (0.8 + 0.25 * noise((N, N), 40, nr, 2))
    base = hexrgb('#A87842') * tone[..., None] * np.where(h | v, 1.0, 0.86)[..., None]
    rgba = np.dstack([np.clip(base, 0, 255), m * 255]).astype(np.uint8)
    Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, 'cane.png'))


# ---- editorial (the owner, 15 Dec: "something you'd find in an architectural digest") ---------------------------
def beni(name='rug-beni', W=1536, H=2048, seed=71):
    """A cream wool pile rug in the Beni register, invented: a sparse lattice of dark hand-knotted lozenge lines (wobbling,
    broken, uneven in weight), the field's natural wool varying in tone, the pile worn lower at the ends and along a path;
    with a pile height map for the bump."""
    rnd = np.random.RandomState(seed); R = random.Random(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    tone = 0.92 + 0.08 * noise((H, W), 3, rnd) + 0.03 * (noise((H, W), 40, rnd, 2) - 0.5)
    base = hexrgb('#E6DDCB')[None, None, :] * tone[..., None]
    ink = np.zeros((H, W))
    pitch = W / 2.4; wob = (noise((H, W), 5, rnd) - 0.5) * 90 + (noise((H, W), 30, rnd, 2) - 0.5) * 14
    for sgn in (1, -1):                                     # two families of diagonals make the lozenges
        u = (xx * 1.0 + sgn * yy * 0.62 + wob) / pitch
        d = np.abs(u - np.round(u)) * pitch
        wgt = 7.0 + 6.0 * noise((H, W), 4, rnd)             # line weight varies along its length (hand-knotted)
        line = np.clip(1.4 - d / wgt, 0, 1)
        gaps = noise((H, W), 7, rnd) > 0.42                 # broken: some runs left out, so the lattice is sparse
        ink = np.maximum(ink, line * gaps)
    # a few small lozenge "eyes" at some crossings
    for _ in range(4):
        cx, cy, r = R.uniform(0.15, 0.85) * W, R.uniform(0.1, 0.9) * H, R.uniform(40, 70)
        dd = np.abs(xx - cx) / 0.62 + np.abs(yy - cy)
        ink = np.maximum(ink, np.clip(1.3 - np.abs(dd - r) / 7.0, 0, 1))
    ink = np.asarray(Image.fromarray((ink * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5)), float) / 255   # the pile softens the lines
    ink *= 0.85 + 0.15 * noise((H, W), 30, rnd, 2)
    dark = hexrgb('#2B2723')
    img = base * (1 - ink[..., None]) + dark[None, None, :] * ink[..., None]
    # wear: the pile lower at the two ends and down a soft path, the ground showing a little warmer and darker there
    ends = np.clip(1 - np.minimum(yy, H - 1 - yy) / (0.07 * H), 0, 1) ** 2
    path = np.exp(-((xx - 0.42 * W) / (0.22 * W)) ** 2) * (0.5 + 0.5 * noise((H, W), 4, rnd))
    wear = np.clip(0.55 * ends + 0.25 * path * (noise((H, W), 8, rnd) > 0.55), 0, 1)
    img = img * (1 - 0.18 * wear[..., None]) + hexrgb('#B9A78A')[None, None, :] * 0.18 * wear[..., None]
    grain = (noise((H, W), 220, rnd, 1) - 0.5) * 18
    img = np.clip(img + grain[..., None], 0, 255).astype(np.uint8)
    Image.fromarray(img).save(os.path.join(OUT, name + '.jpg'), quality=92)
    pile = 0.75 + 0.25 * noise((H, W), 160, rnd, 2) - 0.35 * wear - 0.08 * ink
    Image.fromarray((np.clip(pile, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, name + '_h.png'))


def beni_w(name='rug-beni-w', size=(3.875, 3.91), W=2048, H=2048, seed=73):
    """The speakers' room's rug, drawn at its real size (the coordinator, 15 Dec: at 3.9 m the first beni's lattice
    stretched into long thin crisp lines that read as tape or cables on a cream floor). Hand-knotted at this scale:
    lozenges about 30 cm across, the lines 2-3 cm wide, wobbling by a few cm, broken into runs, their edges ragged with
    the knots and sunk a little in the pile; the pile itself tufted, so it reads as wool."""
    rnd = np.random.RandomState(seed); R = random.Random(seed)
    w_m, h_m = size; mx, my = w_m / W, h_m / H                      # metres per pixel
    yy, xx = np.mgrid[0:H, 0:W].astype(float); xm, ym = xx * mx, yy * my
    cyc = lambda m: max(2, h_m / m)                                  # noise scale for a feature about m metres long
    tone = 0.92 + 0.08 * noise((H, W), cyc(1.2), rnd) + 0.07 * (noise((H, W), cyc(0.08), rnd, 2) - 0.5)   # the wool's mottle
    base = hexrgb('#E6DDCB')[None, None, :] * tone[..., None]
    knots = 0.6 * noise((H, W), cyc(0.012), rnd, 2) + 0.4 * noise((H, W), cyc(0.005), rnd, 1)   # knot-scale: ragged edges
    ink = np.zeros((H, W)); pitch = 0.30
    for sgn in (1, -1):                                              # two families of diagonals make the lozenges
        wob = (noise((H, W), cyc(0.9), rnd) - 0.5) * 0.10 + (noise((H, W), cyc(0.22), rnd, 2) - 0.5) * 0.07 \
            + (noise((H, W), cyc(0.05), rnd, 1) - 0.5) * 0.016           # the knots' own steps
        u = (xm + sgn * ym * 0.62 + wob) / pitch
        d = np.abs(u - np.round(u)) * pitch / np.sqrt(1 + 0.62 ** 2)  # distance across the line, metres
        half = 0.0150 + 0.0050 * (noise((H, W), cyc(0.5), rnd) - 0.5) * 2    # 2-4 cm wide along its length
        line = (d < half * (0.55 + 0.9 * knots)).astype(float)
        runs = noise((H, W), cyc(0.30), rnd, 2) > 0.40               # broken: runs left out
        ink = np.maximum(ink, line * runs)
    for _ in range(9):                                               # small lozenge eyes in some cells
        cx, cy, r = R.uniform(0.1, 0.9) * w_m, R.uniform(0.1, 0.9) * h_m, R.uniform(0.05, 0.08)
        dd = np.abs(xm - cx) / 0.62 + np.abs(ym - cy)
        ink = np.maximum(ink, (np.abs(dd - r) < 0.014 * (0.8 + 0.45 * knots)).astype(float))
    ink = np.asarray(Image.fromarray((ink * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5)), float) / 255
    halo = np.asarray(Image.fromarray((ink * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), float) / 255
    ink = np.maximum(ink, 0.6 * halo)                                # stray fibres of the dyed wool at the line's edge
    ink *= 0.62 + 0.25 * noise((H, W), cyc(0.15), rnd, 2)            # the dyed wool's own unevenness, sunk in the pile
    dark = hexrgb('#3A322B')
    img = base * (1 - ink[..., None]) + dark[None, None, :] * ink[..., None]
    ends = np.clip(1 - np.minimum(yy, H - 1 - yy) / (0.07 * H), 0, 1) ** 2
    path = np.exp(-((xx - 0.42 * W) / (0.22 * W)) ** 2) * (0.5 + 0.5 * noise((H, W), 4, rnd))
    wear = np.clip(0.55 * ends + 0.25 * path * (noise((H, W), 8, rnd) > 0.55), 0, 1)
    img = img * (1 - 0.18 * wear[..., None]) + hexrgb('#B9A78A')[None, None, :] * 0.18 * wear[..., None]
    tufts = noise((H, W), cyc(0.009), rnd, 2)                        # the pile's tufts, about a centimetre
    img = img * (0.93 + 0.10 * tufts)[..., None] + ((noise((H, W), cyc(0.004), rnd, 1) - 0.5) * 14)[..., None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(os.path.join(OUT, name + '.jpg'), quality=92)
    pile = 0.45 + 0.45 * tufts + 0.10 * noise((H, W), cyc(0.3), rnd) - 0.30 * wear - 0.12 * ink
    Image.fromarray((np.clip(pile, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, name + '_h.png'))


def _ringwear(img, rnd, S):
    """A record's ring worn into a jacket: a lighter, scuffed circle where the disc pressed, and soft corner wear."""
    yy, xx = np.mgrid[0:S, 0:S].astype(float); c = S / 2 + rnd.uniform(-6, 6)
    rr = np.hypot(xx - c, yy - c); ring = np.exp(-((rr - 0.455 * S) / (0.018 * S)) ** 2) * (0.6 + 0.4 * noise((S, S), 30, rnd, 2))
    disc = np.clip(1 - rr / (0.47 * S), 0, 1) ** 0.3 * 0.05 * noise((S, S), 6, rnd)
    corner = np.clip(1 - np.minimum(np.minimum(xx, S - 1 - xx), np.minimum(yy, S - 1 - yy)) / (0.03 * S), 0, 1) ** 2
    lift = np.clip(0.22 * ring + disc + 0.25 * corner * noise((S, S), 40, rnd, 1), 0, 1)[..., None]
    return img * (1 - lift) + 225 * lift


def ring_covers(S=1024):
    """Two LP covers for face-out display (round 7, W1-09): photographic, wordless, with ring wear. ring-a: a dusk
    seascape, soft and grainy (a photograph's tones, no subject); ring-b: a black-and-white study of light falling
    through a blind on a wall."""
    rnd = np.random.RandomState(211)
    yy, xx = np.mgrid[0:S, 0:S].astype(float); v = yy / S
    sky = np.array([[86, 92, 118], [214, 160, 120], [236, 196, 150]], float)
    t = np.clip((v - 0.05) / 0.55, 0, 1)[..., None]
    img = np.where(t < 0.6, sky[0] * (1 - t / 0.6) + sky[1] * (t / 0.6), sky[1] * (1 - (t - 0.6) / 0.4) + sky[2] * ((t - 0.6) / 0.4))
    hz = 0.62 + 0.01 * (noise((S, S), 3, rnd) - 0.5)
    sea = (v > hz)[..., None]
    water = np.array([48, 58, 74], float) + (noise((S, S), 60, rnd, 2)[..., None] - 0.5) * 40 + np.exp(-((xx - 0.6 * S) / (0.08 * S)) ** 2)[..., None] * (v > hz)[..., None] * 90
    img = np.where(sea, water, img)
    img = img + (rnd.normal(0, 7, (S, S, 1)))
    img = np.asarray(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), float)
    Image.fromarray(np.clip(_ringwear(img, rnd, S), 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'ring-a.jpg'), quality=90)
    base = 70 + 30 * noise((S, S), 4, rnd)
    bars = (np.sin((xx * 0.8 + yy * 0.45) / S * 2 * np.pi * 7) > 0.15).astype(float)
    mask = np.exp(-(((xx - 0.55 * S) / (0.33 * S)) ** 2 + ((yy - 0.45 * S) / (0.38 * S)) ** 2))
    g = base + 150 * bars * mask
    g = np.asarray(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), float) + rnd.normal(0, 9, (S, S))
    img = np.repeat(np.clip(g, 0, 255)[..., None], 3, 2)
    Image.fromarray(np.clip(_ringwear(img, rnd, S), 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'ring-b.jpg'), quality=90)


def pale_covers(S=1024):
    """(round 7b) Pale LP covers and a matted print, wordless: cream-a (a cream field, one soft ochre form), cream-b (warm
    grey, a thin drawn circle), mat-print (a cream mat, a small dusk photograph inset, as a print leaning on a shelf)."""
    rnd = np.random.RandomState(301)
    yy, xx = np.mgrid[0:S, 0:S].astype(float)
    base = hexrgb('#E7DDC9')[None, None, :] * (0.96 + 0.05 * noise((S, S), 6, rnd))[..., None]
    blob = np.exp(-(((xx - 0.62 * S) / (0.22 * S)) ** 2 + ((yy - 0.42 * S) / (0.30 * S)) ** 2)) * (0.8 + 0.2 * noise((S, S), 12, rnd))
    img = base * (1 - 0.35 * blob[..., None]) + hexrgb('#C59A5E')[None, None, :] * 0.35 * blob[..., None]
    img += rnd.normal(0, 3, (S, S, 1)); _save = lambda a, n: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, n), quality=90)
    _save(_ringwear(img, rnd, S), 'cream-a.jpg')
    img = hexrgb('#CFC6B6')[None, None, :] * (0.97 + 0.04 * noise((S, S), 5, rnd))[..., None]
    rr = np.hypot(xx - S / 2, yy - S / 2); ring = np.exp(-((rr - 0.3 * S) / 2.5) ** 2) * (0.7 + 0.3 * noise((S, S), 40, rnd, 1))
    img = img * (1 - 0.6 * ring[..., None]) + hexrgb('#4A4038')[None, None, :] * 0.6 * ring[..., None]
    img += rnd.normal(0, 3, (S, S, 1)); _save(_ringwear(img, rnd, S), 'cream-b.jpg')
    mat_ = hexrgb('#EEE7D8')[None, None, :] * np.ones((S, S, 1)) * (0.98 + 0.03 * noise((S, S), 8, rnd))[..., None]
    ph = np.asarray(Image.open(os.path.join(OUT, 'ring-a.jpg')).convert('RGB').resize((int(S * 0.56), int(S * 0.42))), float)
    y0, x0 = int(S * 0.24), int(S * 0.22)
    mat_[y0:y0 + ph.shape[0], x0:x0 + ph.shape[1]] = ph
    bev = np.zeros((S, S)); bev[y0 - 4:y0 + ph.shape[0] + 4, x0 - 4:x0 + ph.shape[1] + 4] = 1; bev[y0:y0 + ph.shape[0], x0:x0 + ph.shape[1]] = 0
    mat_ = mat_ * (1 - 0.08 * bev[..., None]) + 255 * 0.08 * bev[..., None]
    _save(mat_, 'mat-print.jpg')


def canvas(name='canvas', W=1260, H=1720, seed=81, mode='stroke'):           # portrait (on the window wall)
    """One large abstract painting, invented: earthy washes (ochre, umber, a pale putty, a dusty terracotta) laid in broad
    soft fields that bleed into each other, the raw canvas showing at the edges, and one dark brushed gesture."""
    rnd = np.random.RandomState(seed); R = random.Random(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    img = np.ones((H, W, 3)) * hexrgb('#E2D8C6')[None, None, :]
    fields = [('#C29A5C', 0.30, 0.50, 0.42, 0.55, 0.95), ('#7E5C40', 0.72, 0.36, 0.34, 0.38, 0.85),
              ('#A9654A', 0.52, 0.82, 0.40, 0.22, 0.8), ('#D9CCB2', 0.84, 0.76, 0.22, 0.30, 0.9)]
    if seed != 81:                                        # each painting its own layout (nothing duplicated)
        R.shuffle(fields)
        fields = [(c, R.uniform(0.15, 0.85), R.uniform(0.15, 0.85), rx * R.uniform(0.8, 1.3), ry * R.uniform(0.8, 1.3), a) for c, _, _, rx, ry, a in fields]
    for col, cx, cy, rx, ry, a in fields:
        edge = noise((H, W), 4, rnd) * 0.6
        f = np.clip(1.6 - np.sqrt(((xx / W - cx) / rx) ** 2 + ((yy / H - cy) / ry) ** 2) - edge, 0, 1) ** 0.8
        img = img * (1 - a * f[..., None]) + hexrgb(col)[None, None, :] * a * f[..., None]
    img *= (0.94 + 0.08 * noise((H, W), 12, rnd))[..., None]                  # the wash's own unevenness
    # one dark gesture: a loaded brush dragged in an arc, its edge dry-broken
    t = np.linspace(0, 1, 400)
    if mode == 'enso':                                    # a single brushed circle, left open
        a0 = R.uniform(0, 2 * np.pi); ang = a0 + t * 2 * np.pi * 0.88; rr = 0.30 * min(W, H)
        px = W * 0.5 + rr * np.cos(ang); py = H * 0.47 + rr * np.sin(ang)
    elif seed != 81:                                      # a long low sweep, its own curve
        a_, b_, c_, d_, e_ = R.uniform(0.10, 0.2), R.uniform(0.6, 0.75), R.uniform(0.35, 0.6), R.uniform(-0.25, 0.25), R.uniform(0.05, 0.15)
        px = (a_ + b_ * t) * W; py = (c_ + d_ * t - e_ * np.sin(np.pi * t * R.uniform(0.8, 1.6))) * H
    else:
        px = (0.18 + 0.62 * t) * W; py = (0.30 + 0.42 * t - 0.12 * np.sin(np.pi * t * 1.6)) * H
    ges = np.zeros((H, W))
    for k in range(len(t)):
        w_ = (60 * (1 - 0.8 * t[k]) ** 0.7 + 8) * (min(W, H) / 1260.0) * (0.7 if mode == 'enso' else 1.0)
        x0, x1 = int(max(px[k] - w_, 0)), int(min(px[k] + w_, W)); y0, y1 = int(max(py[k] - w_, 0)), int(min(py[k] + w_, H))
        dd = np.sqrt((xx[y0:y1, x0:x1] - px[k]) ** 2 + (yy[y0:y1, x0:x1] - py[k]) ** 2)
        ges[y0:y1, x0:x1] = np.maximum(ges[y0:y1, x0:x1], np.clip(1.3 - dd / w_, 0, 1))
    dry = noise((H, W), 90, rnd, 2)
    streak = noise((H, W), 4, rnd) * 0 + (np.sin(yy * 0.35 + xx * 0.12) * 0.5 + 0.5)       # the bristles' streaks
    ges = np.clip(ges * (0.8 + 0.5 * dry) * (0.92 + 0.1 * streak) - 0.5 * (dry < 0.3) * np.clip(1.2 - ges, 0, 1), 0, 1)
    ges = np.asarray(Image.fromarray((ges * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), float) / 255
    img = img * (1 - ges[..., None]) + hexrgb('#231D19')[None, None, :] * ges[..., None]
    edge = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)) + (noise((H, W), 20, rnd, 2) - 0.5) * 40
    raw = np.clip(1 - (edge - 25) / 30, 0, 1)[..., None]                       # the raw canvas showing at the edges
    img = img * (1 - raw) + hexrgb('#DCD1BD')[None, None, :] * raw
    weave = ((np.sin(xx * 1.9) * np.sin(yy * 1.9)) * 4)[..., None]            # the canvas's tooth
    img = np.clip(img + weave + (noise((H, W), 300, rnd, 1)[..., None] - 0.5) * 10, 0, 255).astype(np.uint8)
    Image.fromarray(img).save(os.path.join(OUT, name + '.jpg'), quality=92)


def canvas_w1():
    """W1's painting set into the built-in's wide bay (landscape), the same hand at another seed."""
    canvas('canvas-w1', W=1800, H=1200, seed=93)


def canvas_k():
    """The corner's smaller framed abstract (portrait), another seed."""
    canvas('canvas-k', W=1100, H=1500, seed=104, mode='enso')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    import sys
    if sys.argv[1:]:                                    # only the named ones (editorial: beni canvas)
        for n in sys.argv[1:]:
            globals()[n]()
        raise SystemExit
    rug('rug-a', 1536, 2304, {'field': '#7A1F1C', 'border': '#1E2A44', 'guard': '#9C4A26', 'ivory': '#D9CBB0',
                              'gold': '#B98A3E', 'accent': '#2C5E62', 'dark': '#231A17', 'medal': '#1E2A44'}, 1)
    rug('rug-b', 1280, 1920, {'field': '#D7C9AC', 'border': '#8E3B2A', 'guard': '#2B3550', 'ivory': '#EDE3CF',
                              'gold': '#B07A3A', 'accent': '#4D6A8A', 'dark': '#2A211C', 'medal': '#9C4A2E'}, 2)
    kilim()
    books()
    magazines()
    ink_print()
    posters()
    photo()
    woven()
    cane()
    print('\n'.join(sorted(os.listdir(OUT))))
