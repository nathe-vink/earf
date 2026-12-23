# Frame-by-frame check of one recorded opening (samples.json from record.js or screencast.js):
# the drawn pose in every frame (the flyer's colour tile, then the header's globe), the pace, the continuity at the
# handover, and where the globe lands. Poses are in steps of 1.5 degrees; the one-colour spin repeats every 40 steps,
# the colour turn every 120, so poses are compared modulo 40 (60 degrees).
# python3 verify.py <samples.json> [--json out.json]
import json, sys, os, re
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from analyze import load, header_pose

d, rows = load(sys.argv[1])
out = {}
S = d['rec']['s']
first_still = next((r['t'] for r in rows if r['fstill']), None)
first_tile = next((r['t'] for r in rows if r['fk'] is not None), None)
land = next((r['t'] for r in rows if r['fbox'] and r['splash'] is None), None)
flight0 = next((r['t'] for r in rows if r['fbox'] and abs(r['fbox'][2] - rows[0]['fbox'][2]) > 0.05), None) if rows and rows[0]['fbox'] else None
gone = next((r['t'] for r in rows if land and r['t'] > land and r['fbox'] is None), None)
out.update(first_still_ms=first_still, first_tile_ms=first_tile, flight_moves_ms=flight0, landed_ms=land, flyer_gone_ms=gone)

# the visible pose per frame: the flyer's tile while it is fully opaque, the header's once the flyer is gone; during the
# fade both, which must agree
series, both = [], []
for r in rows:
    hp = header_pose(r)
    if r['fk'] is not None and (r['fop'] or 0) >= 0.999 or (r['fk'] is not None and hp is None):
        series.append((r['t'], 'flyer', r['fk']))
    elif hp is not None and hp[0] in ('mono', 'colour') and (r['fk'] is None or (r['fop'] or 0) < 0.999):
        series.append((r['t'], 'header-' + hp[0], hp[1]))
    if r['fk'] is not None and hp is not None and hp[0] != 'still':
        both.append((r['t'], r['fk'], hp[0], hp[1], r['fop']))
# unwrap modulo 40 (each frame moves forward 0, 1 or 2 steps at 60 Hz)
un, prev = [], None
for t, who, v in series:
    m = v % 40
    if prev is None:
        u = v
    else:
        step = (m - prev[1] % 40) % 40
        if step > 20:
            step -= 40
        u = prev[1] + step
    un.append((t, who, v, u)); prev = (t, u)
T = np.array([x[0] for x in un]); U = np.array([x[3] for x in un], float)
end = (land + 2000) if land else T[-1]
sel = (T >= first_tile) & (T <= end)
slope, icpt = np.polyfit(T[sel] / 1000, U[sel], 1)
# the clock's ideal: 30 frames a second from the first drawn tile
ideal = (T[sel] - first_tile) * 0.03
dev = U[sel] - U[sel][0] - np.floor(ideal + 1e-6)
steps = np.diff(U[sel]); dts = np.diff(T[sel])
out['pace_fps_fit'] = round(float(slope), 3)
out['pace_window_ms'] = [round(float(first_tile), 1), round(float(end), 1)]
out['frames_in_window'] = int(sel.sum())
out['display_rate_hz'] = round(float(1000 / np.median(dts)), 1)
out['pose_minus_ideal_frames'] = [int(dev.min()), int(dev.max())]
out['backward_steps'] = int((steps < 0).sum())
out['steps_over_expected'] = int((np.abs(steps - dts * 0.03) > 1.0001).sum())
def phase(a, b):
    m = (T >= a) & (T <= b)
    if m.sum() < 3: return None
    return round(float(np.polyfit(T[m] / 1000, U[m], 1)[0]), 3)
if flight0 and land:
    out['pace_fps_before_flight'] = phase(first_tile, flight0)
    out['pace_fps_flight'] = phase(flight0, land)
    out['pace_fps_after_landing_2s'] = phase(land, land + 2000)

# the handover: every frame where the flyer and the header globe are both drawn, their poses agree modulo 40
mism = [(round(t, 1), k, kind, v) for t, k, kind, v, op in both if (k - v) % 40 != 0 and kind == 'mono' or kind == 'colour' and k != v]
out['frames_both_drawn'] = len(both)
out['frames_both_disagree'] = len(mism)
out['handover_frames'] = [(round(t, 1), k, f'{kind} {v}', round(op or 0, 3)) for t, k, kind, v, op in both[:3]] + \
                         [(round(t, 1), k, f'{kind} {v}', round(op or 0, 3)) for t, k, kind, v, op in both[-2:]]
# the step across the handover, in the visible series: the last flyer frame and the first header-only frame
iw = [i for i, x in enumerate(un) if x[1].startswith('header')]
if iw:
    i = iw[0]
    a, b = un[i - 1], un[i]
    out['across_handover'] = dict(last_flyer=(round(a[0], 1), a[2]), first_header_only=(round(b[0], 1), b[1], b[2]),
                                  steps=int(b[3] - a[3]), expected=round((b[0] - a[0]) * 0.03, 2))
# where it lands: the flyer's last box against the header globe's box
lr = [r for r in rows if r['fbox'] and r['tbox'] and r['splash'] is None]
if lr:
    fb, tb = lr[0]['fbox'], lr[0]['tbox']
    out['landing_flyer_box'] = [round(v, 2) for v in fb]
    out['landing_target_box'] = [round(v, 2) for v in tb]
    out['landing_centre_offset_px'] = [round(fb[0] + fb[2] / 2 - tb[0] - tb[2] / 2, 3), round(fb[1] + fb[3] / 2 - tb[1] - tb[3] / 2, 3)]
    out['landing_size_diff_px'] = round(fb[2] - tb[2], 3)
# the drawn tile against the clock in the same frame
cmp = [(r['fk'], int(np.floor(r['G']['f'])) % 120) for r in rows if r['fk'] is not None and r['G'] and r['G']['t'] is not None]
out['flyer_tile_vs_clock_disagree'] = sum(1 for a, b in cmp if a != b)
grounds = sorted({r['spbg'] for r in rows if r['spbg']})
out['ground_colours'] = grounds
out['errors'] = d['rec'].get('err', [])
out['console'] = d.get('console', [])[:5]
print(json.dumps(out, indent=1))
if '--json' in sys.argv:
    json.dump(dict(out, series=[(round(t, 2), who, v) for t, who, v, u in un]), open(sys.argv[sys.argv.index('--json') + 1], 'w'))
