# sheet.py OUT [--black] NAME...: one contact sheet per call, each master's live (2026-11-10 final/) and cord-alone (here)
# side by side, 560 px high; with --black, final-black's (2026-12-07, the record) between them. final-black's sheet.py, extended.
import os, sys
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); LIVE = os.path.join(D, '../../../../2026-11-10/barkhorn/lamp-site/final')
BLACK = os.path.join(D, '../../../../2026-12-07/barkhorn/lamp-site/final-black')
out, names = sys.argv[1], sys.argv[2:]; black = '--black' in names; names = [n for n in names if n != '--black']
H, PAD, TOP, COLS = 560, 14, 40, 1 if black else 2
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
except OSError: F = ImageFont.load_default()
src = [(LIVE, 'live'), (BLACK, 'final-black')] if black else [(LIVE, 'live')]
src += [(D, 'cord alone')]
pairs = []
for n in names:
    ims = [Image.open(f'{p}/{n}.png').convert('RGB') for p, _ in src]
    ims = [i.resize((round(i.width * H / i.height), H), Image.LANCZOS) for i in ims]
    w = sum(i.width for i in ims) + PAD * (len(ims) - 1); c = Image.new('RGB', (w, H + TOP), (24, 24, 24)); d = ImageDraw.Draw(c); x = 0
    for k, (i, (_, lab)) in enumerate(zip(ims, src)):
        c.paste(i, (x, TOP)); d.text((x + 4, 8), f'{n}: {lab}' if k == 0 else lab, fill=(225, 225, 225), font=F); x += i.width + PAD
    pairs.append(c)
rows = [pairs[i:i + COLS] for i in range(0, len(pairs), COLS)]
W = max(sum(p.width for p in r) + PAD * (len(r) + 1) for r in rows); Ht = sum(max(p.height for p in r) + PAD for r in rows) + PAD
S = Image.new('RGB', (W, Ht), (12, 12, 12)); y = PAD
for r in rows:
    x = PAD
    for p in r: S.paste(p, (x, y)); x += p.width + PAD
    y += max(p.height for p in r) + PAD
S.save(out, quality=86); print(out, S.size, os.path.getsize(out))
