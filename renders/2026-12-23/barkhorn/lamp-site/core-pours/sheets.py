# sheets.py: the two Core sheets (the coordinator, 18:01). sheet-new-vs-live.jpg: per tint, the live final/core-<tint>.png
# (17 Nov) beside the new core-<tint>.png. sheet-lit-unlit.jpg: per tint, the new lit above the new unlit. 500 px per frame high
# in the first, 420 in the second; eight columns in tint order; JPEG q86.
import os
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); LIVE = os.path.join(D, '../../../../2026-11-10/barkhorn/lamp-site/final')
T = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke']
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
except OSError: F = ImageFont.load_default()
def grid(rows, h, labels, out):
    ims = [[Image.open(p).convert('RGB') for p in r] for r in rows]
    ims = [[i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in r] for r in ims]
    w = ims[0][0].width; PAD, TOP = 10, 30
    S = Image.new('RGB', (len(T) * (w + PAD) + PAD, len(rows) * (h + TOP + PAD) + PAD), (12, 12, 12)); d = ImageDraw.Draw(S)
    for ri, r in enumerate(ims):
        for ci, im in enumerate(r):
            x, y = PAD + ci * (w + PAD), PAD + ri * (h + TOP + PAD)
            d.text((x + 4, y + 4), f'{T[ci]}: {labels[ri]}', fill=(225, 225, 225), font=F); S.paste(im, (x, y + TOP))
    S.save(os.path.join(D, out), quality=86); print(out, S.size)
grid([[f'{LIVE}/core-{t}.png' for t in T], [f'{D}/core-{t}.png' for t in T]], 500, ['live (17 Nov)', 'new pours'], 'sheet-new-vs-live.jpg')
grid([[f'{D}/core-{t}.png' for t in T], [f'{D}/core-{t}-unlit.png' for t in T]], 420, ['new, lit', 'new, unlit'], 'sheet-lit-unlit.jpg')
