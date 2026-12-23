# sheet.py OUT PAIR...: a contact sheet, one row per pair: lit, unlit, and the difference (|lit - unlit| x4), each 700 px high.
# PAIR is LITPATH:UNLITPATH:LABEL. JPEG q86.
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
out, pairs = sys.argv[1], [p.split(':') for p in sys.argv[2:]]
H, PAD, TOP = 700, 14, 40
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
except OSError: F = ImageFont.load_default()
rows = []
for lit, unl, lab in pairs:
    a, b = Image.open(lit).convert('RGB'), Image.open(unl).convert('RGB')
    d = Image.fromarray(np.clip(np.abs(np.asarray(a).astype(np.int16) - np.asarray(b).astype(np.int16)) * 4, 0, 255).astype(np.uint8))
    ims = [i.resize((round(i.width * H / i.height), H), Image.LANCZOS) for i in (a, b, d)]
    w = sum(i.width for i in ims) + 2 * PAD; c = Image.new('RGB', (w, H + TOP), (24, 24, 24)); dr = ImageDraw.Draw(c); x = 0
    for i, t in zip(ims, (f'{lab}: lit', 'unlit', 'difference x4')):
        c.paste(i, (x, TOP)); dr.text((x + 4, 8), t, fill=(225, 225, 225), font=F); x += i.width + PAD
    rows.append(c)
W = max(r.width for r in rows) + 2 * PAD; S = Image.new('RGB', (W, sum(r.height + PAD for r in rows) + PAD), (12, 12, 12)); y = PAD
for r in rows: S.paste(r, (PAD, y)); y += r.height + PAD
S.save(out, quality=86); print(out, S.size)
