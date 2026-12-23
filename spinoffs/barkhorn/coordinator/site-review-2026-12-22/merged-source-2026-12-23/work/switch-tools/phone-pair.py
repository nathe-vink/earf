"""switch-phone.png: the two phone screens (phone-shot.js) side by side on the brand's paper, no words added.
Usage: /usr/bin/python3 -I phone-pair.py <on.png> <off.png> <out.png>"""
import sys, os
from PIL import Image
a, b = Image.open(sys.argv[1]).convert('RGB'), Image.open(sys.argv[2]).convert('RGB')
assert a.size == b.size == (780, 1688), (a.size, b.size)
M, G = 48, 48
im = Image.new('RGB', (2 * a.width + G + 2 * M, a.height + 2 * M), (0xF2, 0xEF, 0xEA))
im.paste(a, (M, M)); im.paste(b, (M + a.width + G, M))
im.save(sys.argv[3], optimize=True)
print(sys.argv[3], im.size, os.path.getsize(sys.argv[3]))
