# Ray probe (2026-12-07, the critic's minors): build a lamp_site frame without rendering, then cast camera rays on a
# grid and name what each hits, directly (HIT) and after one mirror bounce off the first surface (REFL).
# python3.11 probe.py FRAME OUT.json [W H]  (env as for lamp_site.py)
import sys, os, json
sys.path.insert(0, '/home/user/earf/spinoffs/barkhorn/companions')
import bpy
from mathutils import Vector
frame, out = sys.argv[1], sys.argv[2]; GW, GH = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (80, 100)
class _Stop(Exception): pass
def _no_render(*a, **k): raise _Stop()
try:
    bpy.ops.render.render = _no_render
except Exception as e:
    print('patch failed', e); sys.exit(1)
sys.argv = ['lamp_site.py', frame]
import lamp_site
try:
    lamp_site.build(frame, 1, 1.0)
except _Stop:
    pass
sc = bpy.context.scene; cam = sc.camera; dg = bpy.context.evaluated_depsgraph_get()
fr = [cam.matrix_world @ v for v in cam.data.view_frame(scene=sc)]   # tr, br, bl, tl
o = cam.matrix_world.translation
res = {'hit': [], 'refl': []}
for j in range(GH):
    rh, rr = [], []
    for i in range(GW):
        u, v = (i + 0.5) / GW, (j + 0.5) / GH
        top = fr[3].lerp(fr[0], u); bot = fr[2].lerp(fr[1], u); p = top.lerp(bot, v)
        d = (p - o).normalized()
        ok, loc, nrm, _, ob, _ = sc.ray_cast(dg, o, d)
        rh.append(ob.name if ok else '-')
        if ok:
            r = d - 2 * d.dot(nrm) * nrm
            ok2, _, _, _, ob2, _ = sc.ray_cast(dg, loc + r * 1e-4, r)
            rr.append(ob2.name if ok2 else 'world')
        else:
            rr.append('-')
    res['hit'].append(rh); res['refl'].append(rr)
json.dump(res, open(out, 'w')); print('PROBE', out)
