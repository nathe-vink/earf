"""pendants-lit-and-unlit.jpg: every pair in the switch, the site's lit picture above its unlit twin (the 1200x1500
WebPs the pages show, scaled to fit), in the site's color order, with one title line naming the order.
Usage: /usr/bin/python3 -I pendants-sheet.py <site rc dir> <img-add rc dir> <out.jpg> <tint,tint,...>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
rc, add, out, tints = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
NAME = {'ember': 'Ember', 'dust': 'Dust', 'acid': 'Acid', 'poison': 'Poison', 'ice': 'Ice', 'haze': 'Haze', 'fog': 'Fog', 'smoke': 'Smoke'}
CW, CH, G, M, TITLE = 440, 550, 12, 40, 96
W = M * 2 + len(tints) * CW + (len(tints) - 1) * G
H = M + TITLE + 2 * CH + G + M
sheet = Image.new('RGB', (W, H), (0xF2, 0xEF, 0xEA))
d = ImageDraw.Draw(sheet)
font = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf', 40)
title = 'Hemisphere, left to right: ' + ', '.join(NAME[t] for t in tints)
d.text((M, M + 8), title, fill=(0x12, 0x11, 0x14), font=font)
for i, t in enumerate(tints):
    x = M + i * (CW + G)
    for j, p in enumerate((os.path.join(rc, f'hemisphere-{t}.webp'), os.path.join(add, f'hemisphere-{t}-unlit.webp'))):
        im = Image.open(p).convert('RGB')
        assert im.size == (1200, 1500), (p, im.size)
        sheet.paste(im.resize((CW, CH), Image.LANCZOS), (x, M + TITLE + j * (CH + G)))
sheet.save(out, quality=90, subsampling=0, optimize=True)
print(out, sheet.size, os.path.getsize(out), title)
