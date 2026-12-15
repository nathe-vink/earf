import itertools, math
from proj import *
RX, RY = (-2.1015, 1.75), (-1.88, 1.536)
EDGES = [470, 493, 568, 572, 739, 844]; RD = 0.11
def corners(C, rz):
    a = math.radians(rz); c, s = math.cos(a), math.sin(a)
    return [(C[0] + c*x - s*y, C[1] + s*x + c*y) for x in (-0.33, 0.33) for y in (-0.33, 0.36)]
out = []
for x, y, rz in itertools.product([-2.0 + i*0.05 for i in range(29)], [-1.2 + i*0.05 for i in range(53)], range(0, 360, 5)):
    C = (x, y); up, arm, fl, fr, feet = parts(C, rz); pts = up + arm + fl + fr
    if min(min(q) for q in [[p[0] for p in corners(C, rz)]]) < -2.05: continue
    on = [RX[0]+.02 < p[0] < RX[1]-.02 and RY[0]+.02 < p[1] < RY[1]-.02 for p in feet]
    off = [not (RX[0]-.02 < p[0] < RX[1]+.02 and RY[0]-.02 < p[1] < RY[1]+.02) for p in feet]
    if not (all(on) or all(off)): continue
    w2u = [W2(p)[0] for p in pts]
    if max(w2u) > 910 or min(w2u) < 60: continue
    f = (math.sin(math.radians(rz)), -math.cos(math.radians(rz)))
    tc = (1.95 - x, 1.00 - y); ang = math.degrees(math.acos((f[0]*tc[0] + f[1]*tc[1]) / math.hypot(*tc)))
    if not 20 <= ang <= 70: continue
    if max(W1(p)[0] for p in pts) > -5: continue
    for o in (0, .05, .1, .15, .2, .25):
        hm = (x + o*f[0], y + o*f[1])
        if max(W1((hm[0] + dx, hm[1], z))[0] for dx in (RD, -RD) for z in (1.55, 3.0)) > -5: continue
        d = W2((hm[0], hm[1], 1.62)); rr = RD * 24/36*W/d[2]
        if all(abs(d[0] - e) >= rr + 30 for e in EDGES):
            out.append((round(math.hypot(x+1.45, y-1.33), 2), round(x, 2), round(y, 2), rz, o, round(d[0]), round(ang), 'rug' if all(on) else 'boards', round(max(w2u))))
import sys
lo = float(sys.argv[1]) if len(sys.argv) > 1 else 0
out = [t for t in out if t[5] >= lo]; out.sort(); print(len(out))
seen = set()
for t in out:
    k = (t[1], t[2])
    if k in seen: continue
    seen.add(k); print(t)
    if len(seen) > 14: break
