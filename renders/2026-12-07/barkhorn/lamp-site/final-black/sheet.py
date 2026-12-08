# sheet.py OUT NAME...: one contact sheet, each master's live (2026-11-10 final/) and new (here) side by side, 560 px high.
import os, sys
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); LIVE = os.path.join(D, '../../../../2026-11-10/barkhorn/lamp-site/final')
out, names = sys.argv[1], sys.argv[2:]; H, PAD, TOP, COLS = 560, 14, 40, 2
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
except OSError: F = ImageFont.load_default()
pairs = []
for n in names:
    ims = [Image.open(p).convert('RGB') for p in (f'{LIVE}/{n}.png', f'{D}/{n}.png')]
    ims = [i.resize((round(i.width * H / i.height), H), Image.LANCZOS) for i in ims]
    w = ims[0].width + ims[1].width + PAD; c = Image.new('RGB', (w, H + TOP), (24, 24, 24)); d = ImageDraw.Draw(c)
    c.paste(ims[0], (0, TOP)); c.paste(ims[1], (ims[0].width + PAD, TOP))
    d.text((4, 8), f'{n}: live', fill=(225, 225, 225), font=F); d.text((ims[0].width + PAD + 4, 8), 'new (inside black)', fill=(225, 225, 225), font=F)
    pairs.append(c)
rows = [pairs[i:i + COLS] for i in range(0, len(pairs), COLS)]
W = max(sum(p.width for p in r) + PAD * (len(r) + 1) for r in rows); Ht = sum(max(p.height for p in r) + PAD for r in rows) + PAD
S = Image.new('RGB', (W, Ht), (12, 12, 12)); y = PAD
for r in rows:
    x = PAD
    for p in r: S.paste(p, (x, y)); x += p.width + PAD
    y += max(p.height for p in r) + PAD
S.save(out, quality=86); print(out, S.size, os.path.getsize(out))
