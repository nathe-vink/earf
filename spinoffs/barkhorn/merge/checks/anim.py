# the opening's pace from the page's own drawn frames (sampler): the flyer's frame k (colour turn, 120 frames in 4 s), then
# the header's one-colour frame j (40 frames, the same 1.5 degrees a frame); steps backward; the handover (j == k mod 40)
import json, sys, re
c = json.load(open(sys.argv[1])); S = c['rec']['s']; land = c['land']
def unwrap(seq, n):
    out = [seq[0]]
    for a, b in zip(seq, seq[1:]):
        st = (b - a) % n
        if st > n / 2: st -= n
        out.append(out[-1] + st)
    return out
fl = [(s['ts'], s['fl']['k']) for s in S if s['fl'] and s['fl'].get('k') is not None]
def mono(bp):
    m = re.match(r'([\d.]+)% ([\d.]+)%', bp or '')
    return None if not m else round(float(m.group(2)) * 3 / 100) * 10 + round(float(m.group(1)) * 9 / 100)
sp = [(s['ts'], mono(s['spin']['bp'])) for s in S if s.get('spin') and s['brand'] and 'spinning' in s['brand'] and mono(s['spin']['bp']) is not None and s['spin']['vis'] != 'hidden']
res = {'land_ms': land}
if fl:
    u = unwrap([k for _, k in fl], 120); t = [x for x, _ in fl]
    res['flyer'] = dict(frames=len(fl), pace_fps=round((u[-1] - u[0]) / ((t[-1] - t[0]) / 1000), 2), backward=sum(1 for a, b in zip(u, u[1:]) if b < a),
                        over_two=sum(1 for a, b in zip(u, u[1:]) if b - a > 2), first_ms=round(t[0], 1), last_ms=round(t[-1], 1), last_k=fl[-1][1])
if sp:
    u = unwrap([j for _, j in sp], 40); t = [x for x, _ in sp]
    res['header'] = dict(frames=len(sp), pace_fps=round((u[-1] - u[0]) / ((t[-1] - t[0]) / 1000), 2), backward=sum(1 for a, b in zip(u, u[1:]) if b < a),
                         over_two=sum(1 for a, b in zip(u, u[1:]) if b - a > 2), first_ms=round(t[0], 1))
    # the handover: in each drawn frame where both are on, the header's pose against the flyer's (k mod 40)
    both = [(s['ts'], s['fl']['k'] % 40, mono(s['spin']['bp'])) for s in S if s['fl'] and s['fl'].get('k') is not None and s.get('spin') and s['brand'] and 'spinning' in s['brand'] and mono(s['spin']['bp']) is not None]
    res['handover'] = dict(frames_with_both=len(both), disagree=sum(1 for _, a, b in both if a != b))
print(json.dumps(res))
