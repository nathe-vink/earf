import math, itertools, sys
W, H = 960, 640
def cam(pos, tgt, lens, shift=0.0):
    yaw = math.atan2(tgt[1] - pos[1], tgt[0] - pos[0]); hd = math.hypot(tgt[0] - pos[0], tgt[1] - pos[1])
    t0 = (tgt[2] - pos[2]) / hd + shift * 36 / lens; F = lens / 36 * W
    f = (math.cos(yaw), math.sin(yaw)); r = (f[1], -f[0])
    def P(p):
        d = (p[0] - pos[0], p[1] - pos[1]); z = d[0] * f[0] + d[1] * f[1]; x = d[0] * r[0] + d[1] * r[1]
        return (W / 2 + F * x / z, H / 2 - F * ((p[2] - pos[2]) / z - t0), z)
    return P
W1 = cam((0, -1.6, 1.2), (0, 2.75, 1.2), 30, -0.01)
W2 = cam((1.95, 1.00, 1.10), (-1.778, -0.45, 0.86), 24)
hw = 0.30; yb = lambda z: 0.33 - 0.16 * z / 0.74
def parts(C, rz):
    a = math.radians(rz); c, s = math.cos(a), math.sin(a)
    T = lambda x, y, z: (C[0] + c * x - s * y, C[1] + s * x + c * y, z)
    seg = lambda p, q, n=12: [tuple(p[i] + (q[i] - p[i]) * k / n for i in range(3)) for k in range(n + 1)]
    up, arm, fl, fr, feet = [], [], [], [], []
    for sx in (-1, 1):
        x = sx * hw
        up += [T(*p) for p in seg((x, yb(0.30), 0.30), (x, 0.17, 0.74))]
        arm += [T(*p) for p in seg((x, -0.20, 0.53), (x, yb(0.53), 0.53))]
        fl += [T(*p) for p in seg((x, -0.30, 0.0), (x, -0.30, 0.45))]
        feet += [T(x, -0.30, 0), T(x, yb(0), 0)]
    up += [T(*p) for p in seg((-hw, yb(.7), .7), (hw, yb(.7), .7))]
    fr = [T(*p) for p in seg((-hw, -0.30, 0.30), (hw, -0.30, 0.30))]
    return up, arm, fl, fr, feet
BOX = (123, 250, 370, 560)
inbox = lambda u, v: BOX[0] < u < BOX[1] and BOX[2] < v < BOX[3]
RX, RY = (-2.1015, 1.75), (-1.88, 1.536)
def check(C, rz, verbose=False):
    up, arm, fl, fr, feet = parts(C, rz)
    bad = sum(inbox(*W1(p)[:2]) for p in up + arm + fl)
    rail = sum(inbox(*W1(p)[:2]) for p in fr)
    onrug = all(RX[0] + 0.01 < p[0] < RX[1] - 0.01 and RY[0] + 0.01 < p[1] < RY[1] - 0.01 for p in feet)
    f = (math.sin(math.radians(rz)), -math.cos(math.radians(rz)))
    hm = (C[0] + 0.25 * f[0], C[1] + 0.25 * f[1])
    cord = W1((hm[0], hm[1], 2.0))[0]; corner = W1((-2.25, 2.75, 1.0))[0]
    w2r = max(W2(p)[0] for p in up + arm + fl + fr)
    d = W2((hm[0], hm[1], 1.62)); rr = 0.2 * 24 / 36 * W / d[2]
    win = [W2((-2.25, y, z)) for y in (0.0, 1.10) for z in (0.62, 2.67)]
    wu = (min(q[0] for q in win), max(q[0] for q in win))
    dwin = min(abs(d[0] - rr - wu[1]), abs(d[0] + rr - wu[0])) if not (d[0] + rr < wu[0] or d[0] - rr > wu[1]) else -min(abs(d[0] - rr - wu[1]), abs(d[0] + rr - wu[0]))
    r = dict(bad=bad, rail=rail, onrug=onrug, cord_gap=round(cord - corner), w2_right=round(W - w2r), dome_u=round(d[0]), win=tuple(round(x) for x in wu), domeclear=round(dwin))
    return r
if __name__ == '__main__':
    print('rz50 now', check((-1.45, 1.33), 50))
    res = []
    for dx, dy, rz in itertools.product([i * 0.05 for i in range(-6, 7)], [i * 0.05 for i in range(-6, 5)], range(20, 111, 5)):
        C = (-1.45 + dx, 1.33 + dy); r = check(C, rz)
        if r['bad'] == 0 and r['onrug'] and r['cord_gap'] >= 40 and r['w2_right'] >= 50:
            res.append((r['rail'], abs(rz - 50) + 100 * math.hypot(dx, dy), round(C[0], 3), round(C[1], 3), rz, r))
    res.sort(key=lambda t: (t[0], t[1]))
    for t in res[:15]: print(t)
