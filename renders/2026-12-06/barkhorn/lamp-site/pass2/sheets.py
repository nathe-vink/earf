# One contact sheet per Ember frame: the live master (2026-11-10 final/), inside white, inside black, side by side,
# each scaled to 800 px high, labelled. Into pass2/sheets/<frame>.jpg.
import os, sys
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); LIVE = os.path.join(D, '../../../../2026-11-10/barkhorn/lamp-site/final')
FR = ['hemisphere-ember', 'hemisphere-ember-direct', 'hemisphere-ember-under', 'hemisphere-ember-off', 'hemisphere-ember-cap',
      'hemisphere-ember-rim', 'hemisphere-ember-below', 'hemisphere-ember-cutaway', 'hemisphere-ember-inuse']
H, PAD, TOP = 800, 16, 56
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 28)
except OSError: F = ImageFont.load_default()
os.makedirs(os.path.join(D, 'sheets'), exist_ok=True)
for n in FR:
    srcs = [('live', f'{LIVE}/{n}.png'), ('inside white', f'{D}/inside-white/{n}.png'), ('inside black', f'{D}/inside-black/{n}.png')]
    if not all(os.path.exists(p) for _, p in srcs): print('skip', n); continue
    ims = [Image.open(p).convert('RGB') for _, p in srcs]
    ims = [i.resize((round(i.width * H / i.height), H), Image.LANCZOS) for i in ims]
    W = sum(i.width for i in ims) + PAD * 4
    c = Image.new('RGB', (W, H + TOP + PAD), (24, 24, 24)); d = ImageDraw.Draw(c); x = PAD
    for (lab, _), i in zip(srcs, ims):
        c.paste(i, (x, TOP)); d.text((x, 14), f'{n}: {lab}', fill=(230, 230, 230), font=F); x += i.width + PAD
    o = os.path.join(D, 'sheets', n + '.jpg'); c.save(o, quality=88); print(o, c.size, os.path.getsize(o))
