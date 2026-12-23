"""Where the masked pixels of the pixel compare differ: inside the switch button's box, or inside the header globe's
box (the globe turns in some visits). Confirms that what the masks hide is the button itself and the globe, nothing else.
Usage: /usr/bin/python3 -I maskparts.py <pixdiff.json> <pairs.json>"""
import sys, json, math
import numpy as np
from PIL import Image
res = {r['label']: r for r in json.load(open(sys.argv[1]))}
pairs = json.load(open(sys.argv[2]))
tot = dict(button=0, globe=0, button_area=0, pairs_button=0, pairs_globe=0)
for p in pairs:
    r = res[p['label']]
    if not (r['diff_px_in_masks']):
        continue
    a = np.asarray(Image.open(p['a'] + '.png').convert('RGB')).astype(int)
    b = np.asarray(Image.open(p['b'] + '.png').convert('RGB')).astype(int)
    d = np.abs(a - b).max(axis=2) > 0
    ja, jb = json.load(open(p['a'] + '.json')), json.load(open(p['b'] + '.json'))
    def m(boxes):
        k = np.zeros(d.shape, bool)
        for x, y, w, h in [q for q in boxes if q]:
            k[max(0, math.floor(y)):math.ceil(y + h), max(0, math.floor(x)):math.ceil(x + w)] = True
        return k
    B, G = m([ja.get('light'), jb.get('light')]), m([ja['mask'], jb['mask']])
    nb, ng = int((d & B).sum()), int((d & G & ~B).sum())
    tot['button'] += nb; tot['globe'] += ng; tot['button_area'] += int(B.sum())
    tot['pairs_button'] += nb > 0; tot['pairs_globe'] += ng > 0
print(json.dumps(tot))
