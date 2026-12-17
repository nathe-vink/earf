"""rooms3's builders (the coordinator's 14 Dec brief: the speakers' room and the Core's corner rebuilt from real
references). Kit extensions: {"kind": "kit", "shape": "ext", "path": "spinoffs/barkhorn/campaign/rooms3/rooms3_ext.py",
"fn": NAME, ...}. Each returns its objects. Every piece is solid geometry that casts shadows; the practicals' light comes
from real lamps in the shot's `lights` (a bulb in the woven shade, one in the salt lamp) or from a flame's own emission.

  asset_part   one plant (or piece) out of a Poly Haven pack that lays several side by side
  rug          a worn Persian-style rug: rippled, a corner lifted, fringed at its ends, the pile in the bump
  sofa         a slouched tweed sofa: rounded frame and arms, seat and back cushions that sag and crease
  cushion      a stuffed cushion in the kilim (or any image)
  throw        a throw laid over an edge (bar_life's drape, turned), in the kilim or wool
  woven_lamp   a table lamp: a turned stoneware base, an open rattan weave shade (alpha), a frosted bulb
  salt_lamp    a lump of rock salt on a wood block, translucent orange
  candle       a pillar or taper with its flame, the flame a small real emitter
  books        a row of books from the spine atlas (leaning at the end), or a stack lying flat
  magazines    a loose pile of magazines
  mug          a turned mug with a handle
  framed       a framed print: moulding, a mount, the print
  leaded       leaded panes in a window opening: lead cames and a few tinted panes
  cornice      a run cornice round the room's top
  radiator     a cast column radiator on its feet
  hoop_chair   a rattan hoop chair: a cane bowl in a ring on splayed legs, a deep cushion
  sleeves      LP jackets standing in a row (in a crate, or leaning against something)
  plaster_relief  an uneven, patched plaster for the walls (a bump of low hills and old repairs)
"""
import math, os, random, sys
import bmesh
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, 'tex')
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
LIFE_TEX = os.path.join(ROOT, 'spinoffs', 'barkhorn', 'campaign', 'bar_life', 'tex')
sys.path.insert(0, os.path.join(ROOT, 'studio', 'engine'))


def _lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def _img(bpy, path, colour=True):
    im = bpy.data.images.load(path, check_existing=True)
    if not colour:
        im.colorspace_settings.name = 'Non-Color'
    return im


def mat(bpy, name, color='#808080', rough=0.6, image=None, alpha=False, bump_img=None, bump=0.3, noise_bump=0.0,
        sss=0.0, sss_radius=0.01, transmission=0.0, metal=0.0, emission=None, strength=0.0, sheen=0.0, uv_scale=(1, 1),
        ior=1.45, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*_lin(color), 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['IOR'].default_value = ior
    if coat:
        b.inputs['Coat Weight'].default_value = coat
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = 0.5
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (sss_radius, sss_radius * 0.6, sss_radius * 0.35)
        b.inputs['Subsurface Scale'].default_value = 1.0
    if transmission:
        b.inputs['Transmission Weight'].default_value = transmission
    if emission:
        b.inputs['Emission Color'].default_value = (*_lin(emission), 1); b.inputs['Emission Strength'].default_value = strength
    tc = None
    if image or bump_img:
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (uv_scale[0], uv_scale[1], 1)
        nt.links.new(tc.outputs['UV'], mp.inputs['Vector']); tc = mp
    if image:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = _img(bpy, image); nt.links.new(tc.outputs['Vector'], t.inputs['Vector'])
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        if alpha:
            nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    nrm = None
    if bump_img:
        t2 = nt.nodes.new('ShaderNodeTexImage'); t2.image = _img(bpy, bump_img, False); nt.links.new(tc.outputs['Vector'], t2.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.004
        nt.links.new(t2.outputs['Color'], bp.inputs['Height']); nrm = bp
    if noise_bump:
        geo = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 60.0; nz.inputs['Detail'].default_value = 6.0
        nt.links.new(geo.outputs['Object'], nz.inputs['Vector'])
        bp2 = nt.nodes.new('ShaderNodeBump'); bp2.inputs['Strength'].default_value = noise_bump; bp2.inputs['Distance'].default_value = 0.002
        nt.links.new(nz.outputs['Fac'], bp2.inputs['Height'])
        if nrm:
            nt.links.new(nrm.outputs['Normal'], bp2.inputs['Normal'])
        nrm = bp2
    if nrm:
        nt.links.new(nrm.outputs['Normal'], b.inputs['Normal'])
    return m


def obj(bpy, name, bm, materials, smooth=True, loc=(0, 0, 0), rz=0.0):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in (materials if isinstance(materials, (list, tuple)) else [materials]):
        me.materials.append(m)
    if smooth:
        for f in me.polygons:
            f.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler.z = math.radians(rz)
    return o


def _box_uv(bm, scale=1.0):
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co
            u, v = [(c.y, c.z), (c.x, c.z), (c.x, c.y)][ax]
            l[uv].uv = (u * scale, v * scale)


def _rbox(bm, size, center, bevel=0.02, segs=3):
    """A rounded box into bm; returns its verts."""
    r = bmesh.ops.create_cube(bm, size=1.0)
    vs = r['verts']
    for v in vs:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + Vector(center)
    if bevel > 0:
        edges = list({e for v in vs for e in v.link_edges})
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=segs, profile=0.5, affect='EDGES', clamp_overlap=True)
    return [v for v in bm.verts]


def _place(objs, pos, rz):
    R = Matrix.Rotation(math.radians(rz), 4, 'Z'); T = Matrix.Translation(Vector(pos))
    for o in objs:
        o.matrix_world = T @ R @ o.matrix_world
    return objs


# ---- asset_part ------------------------------------------------------------------------------------------------
def asset_part(bpy, name, p, kit):
    """One piece of a Poly Haven pack: `model`, `keep` (index among its top-level objects sorted by x, or a name
    substring), `position` (where its footprint's centre and its foot go), `rotate` z, `scale` (number or [x, y, z]).
    `list_only`: print the pack's top-level objects with their sizes and keep nothing."""
    import assets
    root = assets.place(bpy, p['model'], p.get('res', '2k'), (0, 0, 0), (0, 0, 0), 1.0, name)
    bpy.context.view_layer.update()
    tops = sorted(list(root.children), key=lambda o: _bbox(o)[0][0])
    def desc(o):
        lo, hi = _bbox(o); return f'{o.name} x {lo[0]:.2f}..{hi[0]:.2f} size {hi[0]-lo[0]:.2f} {hi[1]-lo[1]:.2f} {hi[2]-lo[2]:.2f}'
    print('ASSET_PART', p['model'], len(tops), 'parts:', '; '.join(f'[{i}] ' + desc(o) for i, o in enumerate(tops)))
    ks = p.get('keep', 0); ks = ks if isinstance(ks, list) else [ks]
    keep = [o for i, o in enumerate(tops) if any((k == i) if isinstance(k, int) else (k in o.name) for k in ks)]
    for o in tops:
        if o not in keep:
            for c in [o] + list(o.children_recursive):
                bpy.data.objects.remove(c, do_unlink=True)
    lo, hi = _bbox_many([o for o in keep if p['anchor'] in o.name] if p.get('anchor') else keep)   # (20:48) `anchor`: one part sets the centre and foot
    sc = p.get('scale', 1.0); sc = (sc,) * 3 if isinstance(sc, (int, float)) else tuple(sc)
    off = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]))
    for o in keep:
        o.location -= off
    root.scale = sc
    root.rotation_euler.z = math.radians(p.get('rotate', 0.0))
    root.location = Vector(p['position'])
    bpy.context.view_layer.update()
    lo2, hi2 = _bbox_many(keep)
    print('ASSET_PART kept', [o.name for o in keep], 'world', [round(v, 3) for v in lo2], [round(v, 3) for v in hi2])
    if p.get('subsurf'):                    # (the critic, round 4: a big leaf near the lens showed a faceted outline)
        for o in [c for k in keep for c in [k] + list(k.children_recursive)]:
            if o.type == 'MESH' and p.get('subsurf_match', 'leaves') in o.name.lower():
                m = o.modifiers.new('smooth', 'SUBSURF'); m.levels = m.render_levels = p['subsurf']
                print('ASSET_PART subsurf', o.name, len(o.data.polygons))
    cu = p.get('cull')                      # (W2 final critic 19:03, F3) leaves removed: {'above': z} or {'spheres': [[x, y, z, r], ...]}
    if cu:
        bpy.context.view_layer.update()
        for o in [c for k in keep for c in [k] + list(k.children_recursive)]:
            if o.type != 'MESH' or 'leaves' not in o.name.lower():
                continue
            bm = bmesh.new(); bm.from_mesh(o.data); M = o.matrix_world; gone = []
            for f_ in bm.faces:
                c_ = M @ f_.calc_center_median()
                if ('above' in cu and c_.z > cu['above']) or any((c_ - Vector(s_[:3])).length < s_[3] for s_ in cu.get('spheres', [])):
                    gone.append(f_)
            bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(o.data); bm.free()
            print('ASSET_PART cull', o.name, len(gone), 'faces')
    return [root] + [c for o in keep for c in [o] + list(o.children_recursive)]


def _bbox(o):
    pts = []
    for c in [o] + list(o.children_recursive):
        if c.type == 'MESH':
            pts += [c.matrix_world @ Vector(v) for v in c.bound_box]
    if not pts:
        pts = [o.matrix_world.translation]
    return [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]


def _bbox_many(objs):
    bs = [_bbox(o) for o in objs]
    return [min(b[0][i] for b in bs) for i in range(3)], [max(b[1][i] for b in bs) for i in range(3)]


# ---- rug -------------------------------------------------------------------------------------------------------
def rug(bpy, name, p, kit):
    """`image` (rooms3/tex name), `size` [w, l] m, `position` [x, y] its centre, `z` the floor under it, `rotate`,
    `t` thickness, `ripple` m, `curl` [corner 0-3, lift m, reach m], `fringe` m, `seed`, `bump` (the pile, 0.5)."""
    rnd = random.Random(p.get('seed', 1))
    w, l = p['size']; t = p.get('t', 0.008); amp = p.get('ripple', 0.006)
    nx, ny = 48, int(48 * l / w)
    waves = [(rnd.uniform(1.5, 4.0), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)) for _ in range(3)]
    curl = p.get('curl'); over = p.get('over', [])
    px0, py0 = p['position']; rz0 = math.radians(p.get('rotate', 0.0))
    def hgt(u, v):
        x, y = (u - 0.5) * w, (v - 0.5) * l
        z = sum(amp / 3 * (0.5 + 0.5 * math.sin(f * x * 2 + a) * math.sin(f * y * 1.3 + b)) for f, a, b in waves)
        if over:                                                       # lying over another rug: lifted by its thickness
            ca, sa = math.cos(rz0), math.sin(rz0)
            wx, wy = px0 + x * ca - y * sa, py0 + x * sa + y * ca
            for ox, oy, ow, ol, orz, ot in over:
                cb, sb = math.cos(math.radians(orz)), math.sin(math.radians(orz))
                lx, ly = (wx - ox) * cb + (wy - oy) * sb, -(wx - ox) * sb + (wy - oy) * cb
                m = min(ow / 2 - abs(lx), ol / 2 - abs(ly))
                if m > -0.02:
                    z += ot * min(1.0, (m + 0.02) / 0.03)
        if curl:
            cu, cv = [(0, 0), (1, 0), (1, 1), (0, 1)][curl[0]]
            d = math.hypot((u - cu) * w, (v - cv) * l)
            if d < curl[2]:
                z += curl[1] * (1 - d / curl[2]) ** 2
        return z
    pile = p.get('pile')       # (W2 final critic, fix 7) a thick pile: {cell m, sink m (the dark lines sink), undul m, edge m, low (edge top / t), wobble m}
    if pile:
        import numpy as np
        nx = int(w / pile.get('cell', 0.006)); ny = int(l / pile.get('cell', 0.006))
        im = bpy.data.images.load(os.path.join(TEX, p['image'] + '.jpg'), check_existing=True)
        W_, H_ = im.size; px = np.empty(W_ * H_ * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(H_, W_, 4)
        lum = 0.3 * px[..., 0] + 0.59 * px[..., 1] + 0.11 * px[..., 2]
        hi_ = os.path.join(TEX, p['image'] + '_h.png')
        hm = None
        if os.path.exists(hi_):
            ih = bpy.data.images.load(hi_, check_existing=True); ph = np.empty(ih.size[0] * ih.size[1] * 4, np.float32)
            ih.pixels.foreach_get(ph); hm = ph.reshape(ih.size[1], ih.size[0], 4)[..., 0]
        ew, low, wob = pile.get('edge', 0.03), pile.get('low', 0.45), pile.get('wobble', 0.005)
        per = 2 * (w + l); wv = [(rnd.uniform(0.0015, 0.004), rnd.randint(3, 40), rnd.uniform(0, 6.28)) for _ in range(6)]
        def pile_z(u, v):
            a_ = lum[min(H_ - 1, int(v * H_)), min(W_ - 1, int(u * W_))]
            z = -pile.get('sink', 0.006) * min(1.0, max(0.0, (0.55 - a_) / 0.22))           # the grey lines sink into the pile
            if hm is not None:
                z += pile.get('undul', 0.0015) * (hm[min(hm.shape[0] - 1, int(v * hm.shape[0])), min(hm.shape[1] - 1, int(u * hm.shape[1]))] - 0.65)
            x, y = (u - 0.5) * w, (v - 0.5) * l
            e = min(x + w / 2, w / 2 - x, y + l / 2, l / 2 - y)
            if e < ew:                                                                 # a rolled, soft edge
                z -= (t - 0.0005) * (1 - low) * (1 - math.sin(math.pi / 2 * e / ew) ** 0.7)
            return z
        def wobble(u, v):                                                              # the outline wanders a few mm
            x, y = (u - 0.5) * w, (v - 0.5) * l
            e = min(x + w / 2, w / 2 - x, y + l / 2, l / 2 - y)
            if e >= ew:
                return 0.0, 0.0
            s_ = (x + w / 2) if (y + l / 2) == e else (w + y + l / 2) if (w / 2 - x) == e else (w + l + w / 2 - x) if (l / 2 - y) == e else (2 * w + l + l / 2 - y)
            d_ = sum(a_ * math.sin(2 * math.pi * k_ * s_ / per + ph_) for a_, k_, ph_ in wv) * min(1.0, wob / 0.006) * (1 - e / ew) ** 2
            nxv = -1 if (x + w / 2) == e else 1 if (w / 2 - x) == e else 0
            nyv = (-1 if (y + l / 2) == e else 1 if (l / 2 - y) == e else 0) if nxv == 0 else 0
            return d_ * nxv, d_ * nyv
    else:
        pile_z = lambda u, v: 0.0
        wobble = lambda u, v: (0.0, 0.0)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    def _xy(i, j):
        dx_, dy_ = wobble(i / nx, j / ny); return (i / nx - 0.5) * w + dx_, (j / ny - 0.5) * l + dy_
    top = [[bm.verts.new((*_xy(i, j), t + hgt(i / nx, j / ny) + pile_z(i / nx, j / ny))) for i in range(nx + 1)] for j in range(ny + 1)]
    bot = [[bm.verts.new((*_xy(i, j), 0.0005 + hgt(i / nx, j / ny) * 1.0)) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new([top[j][i], top[j][i + 1], top[j + 1][i + 1], top[j + 1][i]])
            for lp, (a, b_) in zip(f.loops, [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]):
                lp[uvl].uv = (a / nx, b_ / ny)
            bm.faces.new([bot[j][i], bot[j + 1][i], bot[j + 1][i + 1], bot[j][i + 1]])
    edge = [(top[0][i], bot[0][i]) for i in range(nx + 1)] + [(top[j][nx], bot[j][nx]) for j in range(1, ny + 1)] + \
           [(top[ny][i], bot[ny][i]) for i in range(nx - 1, -1, -1)] + [(top[j][0], bot[j][0]) for j in range(ny - 1, 0, -1)]
    for (a1, b1), (a2, b2) in zip(edge, edge[1:] + edge[:1]):
        bm.faces.new([a1, a2, b2, b1])
    img = os.path.join(TEX, p['image'] + '.jpg'); hi = os.path.join(TEX, p['image'] + '_h.png')
    m = mat(bpy, name + '-pile', image=img, bump_img=hi if os.path.exists(hi) else None, bump=p.get('bump', 0.5), rough=0.92, sheen=0.35)
    o = obj(bpy, name, bm, m, smooth=p.get('smooth', True))      # (K1 final, fix 5) smooth=False: square corners
    objs = [o]
    fr = p.get('fringe', 0.06)
    if fr:
        fb = bmesh.new(); n = int(w / 0.012)
        soft = p.get('fringe_soft'); ga = 0.0                       # (round 7, K1-12) tufts that lie their own ways
        for end in (-1, 1):
            for k in range(n):
                x = (k + 0.5) / n * w - w / 2; y0 = end * l / 2
                ln = fr * rnd.uniform(0.75, 1.1); a = math.radians(rnd.gauss(0, 9))
                if soft:
                    if k % 4 == 0:
                        ga = rnd.gauss(0, 16)
                    if rnd.random() < 0.12:
                        continue
                    ln = fr * rnd.uniform(0.5, 1.25); a = math.radians(ga + rnd.gauss(0, 6))
                x1 = x + math.sin(a) * ln; y1 = y0 + end * math.cos(a) * ln
                r = bmesh.ops.create_cube(fb, size=1.0)
                for v in r['verts']:
                    v.co = Vector((v.co.x * 0.0035, v.co.y * ln, v.co.z * 0.0018))
                M = Matrix.Translation(Vector(((x + x1) / 2, (y0 + y1) / 2, 0.0011 + hgt((x + w / 2) / w, 0.0 if end < 0 else 1.0) * 0.3))) @ \
                    Matrix.Rotation(-a * end, 4, 'Z')
                bmesh.ops.transform(fb, matrix=M, verts=r['verts'])
        objs.append(obj(bpy, name + '-fringe', fb, mat(bpy, name + '-fringe', '#D9CDB4', 0.9), smooth=False))
    return _place(objs, (p['position'][0], p['position'][1], p.get('z', 0.0)), p.get('rotate', 0.0))


# ---- sofa ------------------------------------------------------------------------------------------------------
def _sag(verts, cx, cy, top, depth, rnd, creases=4):
    """Push a cushion's top down where it is sat on, with a few creases."""
    cr = [(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.002, 0.006), rnd.uniform(0, 3.14)) for _ in range(creases)]
    for v in verts:
        if v.co.z > top - 0.03:
            dx, dy = (v.co.x - cx), (v.co.y - cy)
            fall = math.exp(-(dx * dx) / 0.05 - (dy * dy) / 0.04)
            c = sum(a * math.cos((dx * math.cos(ang) + dy * math.sin(ang)) * 40) * math.exp(-((dx - ox * 0.1) ** 2 + (dy - oy * 0.1) ** 2) / 0.02)
                    for ox, oy, a, ang in cr)
            v.co.z -= depth * fall + c


def sofa(bpy, name, p, kit):
    """A slouched three-seat sofa: `position` [x, y] (its foot's centre), `rotate`, `w`, `d`, `seat` height, `back`
    height, `fabric` (a Poly Haven fabric id, 'caban' tweed by default), `tint`, `seed`. Faces -y before turning."""
    import assets
    rnd = random.Random(p.get('seed', 3))
    W, D = p.get('w', 2.05), p.get('d', 0.92); SH, BH = p.get('seat', 0.44), p.get('back', 0.80)
    arm = 0.17; base_h = 0.24
    fab = assets.pbr(bpy, p.get('fabric', 'poly_wool_herringbone'), '2k', p.get('tex_scale', 0.5), tint=p.get('tint', '#6E665A'),
                     tint_mix=p.get('tint_mix', 0.55), coords='object', name=name + '-tweed')
    objs = []
    bm = bmesh.new()
    _rbox(bm, (W, D, base_h), (0, 0, 0.09 + base_h / 2), 0.03)                       # the frame's base
    _rbox(bm, (W, 0.22, BH - 0.09), (0, D / 2 - 0.11, 0.09 + (BH - 0.09) / 2), 0.05)  # the back
    for s in (-1, 1):                                                                # the arms, rounded over
        _rbox(bm, (arm, D, 0.60 - 0.09), (s * (W / 2 - arm / 2), 0, 0.09 + (0.60 - 0.09) / 2), 0.06)
    objs.append(obj(bpy, name + '-frame', bm, fab))
    ns = p.get('seats', 3); sw = (W - 2 * arm) / ns
    for k in range(ns):                                                                # seat cushions, sat on
        bm = bmesh.new(); cx = -W / 2 + arm + sw * (k + 0.5)
        _rbox(bm, (sw - 0.012, D - 0.24, SH - 0.09 - base_h + 0.02), (cx, -0.10, 0.09 + base_h + (SH - 0.09 - base_h + 0.02) / 2 - 0.01), 0.045, 4)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=p.get('cuts', 2), use_grid_fill=True)
        _sag(bm.verts, cx + rnd.uniform(-0.08, 0.08), -0.1, SH + 0.01, p.get('sag', rnd.uniform(0.02, 0.035)), rnd)
        if p.get('seam'):                  # (the critic, round 4) the cushion tucked down where it meets the back: a crease
            yb_ = -0.10 + (D - 0.24) / 2
            for v in bm.verts:
                if v.co.z > SH - 0.04:
                    v.co.z -= p['seam'] * math.exp(-((v.co.y - yb_) ** 2) / 0.0012)
                    v.co.y -= p['seam'] * 0.5 * math.exp(-((v.co.y - yb_) ** 2) / 0.0012)
        objs.append(obj(bpy, f'{name}-seat{k}', bm, fab))
    for k in range(ns):                                                                # back cushions, slumped
        bm = bmesh.new(); cx = -W / 2 + arm + sw * (k + 0.5)
        h = BH - SH + 0.06
        _rbox(bm, (sw - 0.02, 0.17, h), (0, 0, h / 2), 0.06, 4)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
        for v in bm.verts:                                                             # belly and a slump to one side
            v.co.y -= 0.03 * math.exp(-((v.co.z - h * 0.45) ** 2) / 0.02) * math.exp(-(v.co.x ** 2) / 0.05)
        lean = math.radians(rnd.uniform(12, 20)); sl = math.radians(rnd.uniform(-5, 5))
        M = Matrix.Translation(Vector((cx, D / 2 - 0.22 - 0.09, SH - 0.03))) @ Matrix.Rotation(sl, 4, 'Y') @ Matrix.Rotation(-lean, 4, 'X')
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts[:])
        objs.append(obj(bpy, f'{name}-back{k}', bm, fab))
    legs = bmesh.new()                                                                 # short dark legs
    for sx in (-1, 1):
        for sy in (-1, 1):
            r = bmesh.ops.create_cone(legs, cap_ends=True, segments=12, radius1=0.022, radius2=0.018, depth=0.09)
            bmesh.ops.translate(legs, vec=Vector((sx * (W / 2 - 0.06), sy * (D / 2 - 0.06), 0.045)), verts=r['verts'])
    objs.append(obj(bpy, name + '-legs', legs, mat(bpy, name + '-legs', '#2A1E16', 0.5)))
    return _place(objs, (p['position'][0], p['position'][1], p.get('z', 0.0)), p.get('rotate', 0.0))


# ---- cushion, throw --------------------------------------------------------------------------------------------
def cushion(bpy, name, p, kit):
    """`size` [w, h, t], `position` [x, y, z] (the cushion's centre), `rotate` [rx, ry, rz] deg, `image`."""
    w, h, t = p.get('size', [0.45, 0.45, 0.14])
    bm = bmesh.new(); r = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=8, use_grid_fill=True)
    fe = p.get('feather', 0.0)                 # (W2 final critic 19:03) fuller, feather-filled, soft creases toward the corners
    if fe:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    rc = random.Random(p.get('seed', 3))
    ph = [rc.uniform(0, 6.283) for _ in range(4)]
    for v in bm.verts:
        x, y, z = v.co.x * 2, v.co.y * 2, v.co.z * 2                     # -1..1
        puff = (1 - x * x) * (1 - y * y)
        if fe:
            puff = puff ** 0.6                                          # a rounder, fuller belly
        X_, Y_ = x * w / 2 * (1 - 0.08 * (1 - y * y)), y * h / 2 * (1 - 0.08 * (1 - x * x))
        Z_ = z * t / 2 * (0.25 + 0.75 * puff)
        if fe:                                                          # creases radiating into each corner
            cn = (abs(x) * abs(y)) ** 2
            ang = math.atan2(y, x); q_ = (0 if x > 0 else 1) + (0 if y > 0 else 2)
            Z_ += math.copysign(1, z) * fe * t * cn * math.sin(7 * ang + ph[q_]) * 0.5
        v.co = Vector((X_, Y_, Z_))
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = (l.vert.co.x / w + 0.5, l.vert.co.y / h + 0.5)
    if p.get('color'):                     # round 5 (the critic): a plain woven cover (linen, boucle) instead of a print
        m = mat(bpy, name + '-cover', p['color'], 0.9, sheen=0.45, noise_bump=p.get('weave', 0.35))
        if fe and p.get('loops', True):
            _albedo_loops(m, [0.006, 0.86])
    else:
        m = mat(bpy, name + '-cover', image=os.path.join(TEX, p.get('image', 'kilim') + '.jpg'), rough=0.85, sheen=0.3, noise_bump=0.15,
                uv_scale=p.get('uv_scale', (0.5, 0.5)))
    o = obj(bpy, name, bm, m)
    rx, ry, rz = p.get('rotate', [0, 0, 0])
    o.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz)); o.location = Vector(p['position'])
    return [o]


def throw(bpy, name, p, kit):
    """bar_life's drape (a cloth on a top, round an edge, hanging), built along x and then turned by `rotate` about
    `pivot`; re-dressed in `image` (the kilim) or left wool."""
    sys.path.insert(0, os.path.join(ROOT, 'spinoffs', 'barkhorn', 'campaign', 'bar_life'))
    import bar_life
    objs = bar_life.drape(bpy, name, p, kit)
    if p.get('weave'):                      # (round 7) a heavier wool with its weave (a cached CC0 set), tinted
        folder = os.path.join(CACHE, 'textures', p['weave'])
        m = _cmat(bpy, name + '-weave', folder, p['weave'] + '_diff_2k.jpg', 0.92, p['weave'] + '_disp_2k.png', 0.5, p.get('uv', (1.0, 1.0)),
                  tint=p.get('color'), sheen=0.5)
        for o in objs:
            if o.type == 'MESH':
                o.data.materials.clear(); o.data.materials.append(m)
                if not o.data.uv_layers:
                    bm = bmesh.new(); bm.from_mesh(o.data); _box_uv(bm, 1.2); bm.to_mesh(o.data); bm.free()
    elif p.get('image'):
        m = mat(bpy, name + '-weave', image=os.path.join(TEX, p['image'] + '.jpg'), rough=0.85, sheen=0.4, noise_bump=0.2,
                uv_scale=p.get('uv_scale', (1, 1)))
        for o in objs:
            if o.type == 'MESH':
                o.data.materials.clear(); o.data.materials.append(m)
                if not o.data.uv_layers:
                    bm = bmesh.new(); bm.from_mesh(o.data); _box_uv(bm, 1.2); bm.to_mesh(o.data); bm.free()
    piv = Vector(p.get('pivot', [0, 0, 0]))
    R = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(p.get('rotate', 0.0)), 4, 'Z') @ Matrix.Translation(-piv)
    for o in objs:
        o.matrix_world = R @ o.matrix_world
    return objs


# ---- lathe helper ----------------------------------------------------------------------------------------------
def _lathe(bm, prof, seg=48, cap_top=False, uv=None):
    rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    uvl = bm.loops.layers.uv.verify() if uv else None
    for j, (a, b) in enumerate(zip(rings, rings[1:])):
        for k in range(seg):
            f = bm.faces.new([a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]])
            if uvl:
                for lp, (kk, jj) in zip(f.loops, [(k, j), (k + 1, j), (k + 1, j + 1), (k, j + 1)]):
                    lp[uvl].uv = (kk / seg * uv[0], jj / (len(prof) - 1) * uv[1])
    if prof[0][0] > 0:
        bm.faces.new(rings[0][::-1])
    if cap_top and prof[-1][0] > 0:
        bm.faces.new(rings[-1])
    return rings


# ---- lamps -----------------------------------------------------------------------------------------------------
def woven_lamp(bpy, name, p, kit):
    """A table lamp: `position` [x, y, z] its foot; a stoneware base `base_h` tall, a brass neck, a frosted bulb at
    `bulb_z` above the foot (the shot's lamp sits there), an open rattan shade (rooms3/tex/woven.png, alpha) from
    r `shade_r` [bottom, top] over `shade_h`. Returns the bulb's world centre in its name."""
    bh = p.get('base_h', 0.26); sr0, sr1 = p.get('shade_r', [0.19, 0.12]); sh = p.get('shade_h', 0.26)
    bulb_z = bh + 0.07; sz0 = bulb_z - sh * p.get('bulb_in', 0.45)   # bulb_in: the bulb's height in the shade, as a share of it
    objs = []
    bm = bmesh.new()
    _lathe(bm, [(0.075, 0), (0.085, 0.01), (0.105, bh * 0.35), (0.095, bh * 0.75), (0.045, bh * 0.95), (0.02, bh)], cap_top=True)
    objs.append(obj(bpy, name + '-base', bm, mat(bpy, name + '-stone', '#7C5A3E', 0.55, noise_bump=0.4, coat=0.3)))
    sock = 0.045 if p.get('no_globe') else 0.02     # a bare bulb: the socket sits under the glass, not against the filament
    bm = bmesh.new(); _lathe(bm, [(0.008, bh - 0.002), (0.008, bulb_z - sock - 0.005), (0.014, bulb_z - sock)], cap_top=True)
    objs.append(obj(bpy, name + '-neck', bm, mat(bpy, name + '-brass', '#8C6A3A', 0.35, metal=1.0)))
    bm = bmesh.new(); r = bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=0.03)
    bmesh.ops.translate(bm, vec=Vector((0, 0, bulb_z)), verts=r['verts'])
    if not p.get('no_globe'):                       # no_globe: a bare bulb hidden in the shade, so it lights by direct rays
        objs.append(obj(bpy, name + '-bulb', bm, mat(bpy, name + '-frost', '#F4EEE4', 0.35, transmission=1.0, ior=1.45)))
    bm = bmesh.new()
    _lathe(bm, [(sr0, sz0), (sr1, sz0 + sh)], seg=64, uv=(0.6, 0.45))    # about 30 open diamonds round: the bulb throws them on the walls
    if p.get('shade') == 'opaque':                                      # a plain card drum: no light through it
        m = mat(bpy, name + '-card', p.get('shade_color', '#3A3430'), 0.6)
    elif p.get('shade') == 'linen':                                       # a plain linen drum: light through, no pattern
        m = mat(bpy, name + '-linen', p.get('shade_color', '#EFE3CC'), 0.85, transmission=p.get('shade_tr', 0.55), ior=1.3, noise_bump=0.15)
    else:
        m = mat(bpy, name + '-weave', image=os.path.join(TEX, 'woven.png'), alpha=True, rough=0.8, uv_scale=(1, 1))
        m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = 0.0
    sh_o = obj(bpy, name + '-shade', bm, m)
    for ring_z, rr in ((sz0, sr0), (sz0 + sh, sr1)):                     # the shade's two wire rims
        bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=False, radius=rr, segments=64)
        o = obj(bpy, f'{name}-rim{int(ring_z * 1000)}', bm, mat(bpy, name + '-wire', '#5A4630', 0.5), smooth=False)
        o.location.z = ring_z
        mod = o.modifiers.new('w', 'SKIN') if False else None
        objs.append(o)
    objs.append(sh_o)
    for o in objs:
        o.location += Vector(p['position'])
    print('WOVEN_LAMP bulb at', [round(v, 4) for v in (Vector(p['position']) + Vector((0, 0, bulb_z)))])
    return objs


def salt_lamp(bpy, name, p, kit):
    """A lump of rock salt (`size` [w, d, h]) on a wood block; its bulb (the shot's lamp) at the lump's centre."""
    rnd = random.Random(p.get('seed', 7))
    w, d, h = p.get('size', [0.13, 0.11, 0.17])
    objs = []
    bm = bmesh.new(); _rbox(bm, (w * 0.9, d * 0.9, 0.04), (0, 0, 0.02), 0.006)
    objs.append(obj(bpy, name + '-block', bm, mat(bpy, name + '-wood', '#4A3424', 0.6, noise_bump=0.3)))
    bm = bmesh.new(); r = bmesh.ops.create_icosphere(bm, subdivisions=4, radius=0.5)
    facets = [(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.4, 1))).normalized(), rnd.uniform(0.38, 0.47)) for _ in range(14)]
    for v in bm.verts:
        n = v.co.normalized(); rr = 0.5
        for fn, dist in facets:                                            # cleaved faces
            c = n.dot(fn)
            if c > 0.2:
                rr = min(rr, dist / c)
        v.co = n * rr
        v.co = Vector((v.co.x * w, v.co.y * d, v.co.z * h)) + Vector((0, 0, 0.04 + h / 2 - 0.004))
    objs.append(obj(bpy, name + '-salt', bm, mat(bpy, name + '-salt', p.get('color', '#E08A4A'), 0.55, sss=0.8, sss_radius=0.03,
                                                       transmission=0.35, ior=1.54, noise_bump=0.5), smooth=False))
    for o in objs:
        o.location += Vector(p['position'])
    print('SALT_LAMP centre at', [round(v, 4) for v in (Vector(p['position']) + Vector((0, 0, 0.04 + h / 2)))])
    return objs


def candle(bpy, name, p, kit):
    """A pillar (`r`, `h`) of worn wax with its flame, the flame a small emitter at `lm` lumens (the lamp lane's
    0.0065 W a lumen, spread over the flame's area)."""
    r, h = p.get('r', 0.035), p.get('h', 0.09)
    objs = []
    bm = bmesh.new()
    _lathe(bm, [(r, 0), (r, h - 0.006), (r - 0.004, h), (r * 0.55, h - 0.008), (0.0, h - 0.009)])
    objs.append(obj(bpy, name + '-wax', bm, mat(bpy, name + '-wax', '#EDE3CC', 0.5, sss=0.6, sss_radius=0.01)))
    bm = bmesh.new(); _lathe(bm, [(0.0012, h - 0.009), (0.0012, h + 0.004)], seg=8)
    objs.append(obj(bpy, name + '-wick', bm, mat(bpy, name + '-wick', '#1A1612', 0.8)))
    bm = bmesh.new()
    prof = [(0.0001, h + 0.003)] + [(0.0045 * math.sin(math.pi * t) ** 0.8 * (1 - 0.55 * t), h + 0.003 + 0.022 * t) for t in [k / 10 for k in range(1, 10)]] + [(0.0001, h + 0.025)]
    _lathe(bm, prof, seg=16)
    area = 2 * math.pi * 0.003 * 0.022
    watts = p.get('lm', 12) * 0.0065
    if p.get('lit', True):                 # round 5: `lit` False, a blown-out candle (no flame, the wick burnt)
      objs.append(obj(bpy, name + '-flame', bm, mat(bpy, name + '-flame', '#000000', 1.0, emission='#FFB04A', strength=watts / area)))
    for o in objs:
        o.location += Vector(p['position'])
    return objs


# ---- books, magazines, mug -------------------------------------------------------------------------------------
_BOOKS = None


def _book_mats(bpy):
    global _BOOKS
    import json
    if _BOOKS is None:
        meta = json.load(open(os.path.join(TEX, 'books.json')))
        sp = mat(bpy, 'books-spines', image=os.path.join(TEX, 'books.jpg'), rough=0.7)
        pg = mat(bpy, 'books-pages', image=os.path.join(TEX, 'pages.jpg'), rough=0.85)
        _BOOKS = (meta['spines'], sp, pg)
    return _BOOKS


def _book(bm, spine, w, h, d, M):
    """One book, spine facing -y, foot at z 0, its left face at x 0; spine UVs from the atlas, pages elsewhere."""
    r = bmesh.ops.create_cube(bm, size=1.0)
    vs = r['verts']
    for v in vs:
        v.co = Vector(((v.co.x + 0.5) * w, (v.co.y + 0.5) * d, (v.co.z + 0.5) * h))
    uv = bm.loops.layers.uv.verify()
    faces = {f for v in vs for f in v.link_faces}
    for f in faces:
        n = f.normal
        if n.y < -0.9:
            f.material_index = 0
            for l in f.loops:
                c = l.vert.co
                l[uv].uv = (spine['u0'] + (spine['u1'] - spine['u0']) * (c.x / w), 1 - (1 - spine['v_top']) * (c.z / h) - 0.0)
        else:
            f.material_index = 1 if abs(n.z) > 0.9 or n.y > 0.9 else 0
            for l in f.loops:
                c = l.vert.co
                l[uv].uv = (spine['u0'] + 0.002, 0.5) if f.material_index == 0 else (c.x * 4, c.z * 4 + c.y * 4)
    bmesh.ops.transform(bm, matrix=M, verts=vs)


def books(bpy, name, p, kit):
    """`mode` 'row': books from `start` [x, y, z] along +x (turned by `rotate` about start) for `length` m, the spines
    on the -y face at y; the last few lean on their neighbour. 'stack': `count` lying flat at `start`, each a little
    turned. `max_h` limits heights (a shelf's clear height), `seed`."""
    rnd = random.Random(p.get('seed', 1))
    spines, sp, pg = _book_mats(bpy)
    bm = bmesh.new()
    mode = p.get('mode', 'row'); maxh = p.get('max_h', 0.30)
    sx, sy, sz = p['start']
    if mode == 'row':
        x = 0.0; L = p['length']; n = 0
        while True:
            s = rnd.choice(spines)
            w, h = s['w_mm'] / 1000, s['h_mm'] / 1000
            if h > maxh:
                continue
            d = min(p.get('depth', 0.24), h * rnd.uniform(0.62, 0.74))
            if x + w > L:
                break
            back = rnd.uniform(0.0, 0.025)
            _book(bm, s, w, h, d, Matrix.Translation(Vector((x, back, 0))))
            x += w + rnd.uniform(0, 0.002); n += 1
        lean_room = L - x
        if lean_room > 0.03 and p.get('lean', True):                     # the last ones lean into the gap
            ang = min(math.radians(25), math.atan2(lean_room, 0.2))
            for k in range(rnd.randint(1, 3)):
                s = rnd.choice([q for q in spines if q['h_mm'] / 1000 < maxh * 0.95])
                w, h = s['w_mm'] / 1000, s['h_mm'] / 1000; d = h * 0.68
                M = Matrix.Translation(Vector((x, 0.01, 0))) @ Matrix.Rotation(-ang, 4, 'Y')
                _book(bm, s, w, h, d, M)
                x += w / math.cos(ang) + 0.001
                if x > L - 0.005:
                    break
    else:
        z = 0.0
        for k in range(p.get('count', 6)):
            s = rnd.choice(spines); w, h = s['w_mm'] / 1000, s['h_mm'] / 1000; d = h * 0.7
            a = math.radians(rnd.uniform(-8, 8))
            M = Matrix.Translation(Vector((0, 0, z))) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation(Vector((-h / 2, -d / 2, 0))) @ \
                Matrix.Rotation(math.radians(90), 4, 'Y') @ Matrix.Translation(Vector((-w, 0, 0)))
            # (lying flat: the book's thickness up, its spine facing -y)
            _book(bm, s, w, h, d, Matrix.Translation(Vector((0, 0, z))) @ Matrix.Rotation(a, 4, 'Z') @
                  Matrix.Translation(Vector((-h / 2, -d / 2, w))) @ Matrix.Rotation(math.radians(90), 4, 'Y'))
            z += w
    o = obj(bpy, name, bm, [sp, pg], smooth=False)
    o.matrix_world = Matrix.Translation(Vector((sx, sy, sz))) @ Matrix.Rotation(math.radians(p.get('rotate', 0.0)), 4, 'Z')
    return [o]


def magazines(bpy, name, p, kit):
    """A loose pile of `count` magazines (A4-ish, 4 mm) at `position` [x, y, z], each turned a little."""
    rnd = random.Random(p.get('seed', 2))
    objs = []; z = 0.0
    sw, sl, st = p.get('size', [0.21, 0.28, 0.004])
    imgs = p.get('images') or [os.path.join(TEX, f'mag-{k:02d}.jpg') for k in range(8)]
    imgs = [i if os.path.isabs(i) else (os.path.join(TEX, i) if os.path.exists(os.path.join(TEX, i)) else os.path.join(LIFE_TEX, i)) for i in imgs]
    for k in range(p.get('count', 4)):
        bm = bmesh.new(); r = bmesh.ops.create_cube(bm, size=1.0)
        for v in r['verts']:
            v.co = Vector((v.co.x * sw, v.co.y * sl, (v.co.z + 0.5) * st))
        uv = bm.loops.layers.uv.verify()
        for f in bm.faces:
            for l in f.loops:
                l[uv].uv = (l.vert.co.x / sw + 0.5, l.vert.co.y / sl + 0.5) if f.normal.z > 0.9 else (0.02, 0.02)
        img = rnd.choice(imgs)
        o = obj(bpy, f'{name}-{k}', bm, mat(bpy, f'{name}-{k}', image=img, rough=0.45), smooth=False)
        o.rotation_euler.z = math.radians(p.get('rotate', 0) + rnd.uniform(-20, 20))
        o.location = Vector(p['position']) + Vector((rnd.uniform(-0.04, 0.04), rnd.uniform(-0.04, 0.04), z + 0.0002))
        z += st + 0.0002; objs.append(o)
    return objs


def mug(bpy, name, p, kit):
    """A stoneware mug (`r`, `h`) at `position` [x, y, z], its handle toward `rotate`; `fill` coffee level (0 none)."""
    r, h = p.get('r', 0.042), p.get('h', 0.095); t = 0.005
    bm = bmesh.new()
    _lathe(bm, [(r - 0.004, 0), (r, 0.004), (r, h), (r - t, h), (r - t, 0.008), (0.0, 0.008)])
    tr = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.006, radius2=0.006, depth=0.001)
    bmesh.ops.delete(bm, geom=tr['verts'], context='VERTS')
    tor = bmesh.new()
    seg, sseg, R, rr = 24, 10, 0.026, 0.006
    ring = []
    for i in range(seg + 1):
        a = -math.pi / 2 + math.pi * i / seg
        c = Vector((r + R * math.cos(a) * 0.9, 0, h * 0.5 + R * math.sin(a) * 1.2))
        ring.append([tor.verts.new(c + Vector((rr * math.cos(b) * math.cos(a), rr * math.sin(b), rr * math.cos(b) * math.sin(a)))) for b in
                     [2 * math.pi * k / sseg for k in range(sseg)]])
    for a_, b_ in zip(ring, ring[1:]):
        for k in range(sseg):
            tor.faces.new([a_[k], a_[(k + 1) % sseg], b_[(k + 1) % sseg], b_[k]])
    m = mat(bpy, name + '-glaze', p.get('color', '#3E4A52'), 0.25, coat=0.4, noise_bump=0.1)
    objs = [obj(bpy, name, bm, m), obj(bpy, name + '-handle', tor, m)]
    if p.get('fill'):
        bm = bmesh.new(); r2 = bmesh.ops.create_circle(bm, cap_ends=True, radius=r - t - 0.0005, segments=32)
        bmesh.ops.translate(bm, vec=Vector((0, 0, p['fill'])), verts=r2['verts'])
        objs.append(obj(bpy, name + '-coffee', bm, mat(bpy, name + '-coffee', '#1E120B', 0.05)))
    for o in objs:
        o.rotation_euler.z = math.radians(p.get('rotate', 0.0)); o.location = Vector(p['position'])
    return objs


# ---- framed prints ---------------------------------------------------------------------------------------------
def framed(bpy, name, p, kit):
    """A framed print hung on a wall: `image` (a rooms3/tex or bar_life/tex file name), outer `size` [w, h], `moulding`
    width, `depth`, `color`, `mount` margin (0 none); `position` [x, y, z] the back's centre on the wall's face,
    `rotate` z (0 faces -y, i.e. hung on a wall whose face looks to -y), `tilt` deg forward at the top."""
    W, H = p['size']; mw = p.get('moulding', 0.03); dp = p.get('depth', 0.025); mt = p.get('mount', 0.05)
    objs = []
    fm = mat(bpy, name + '-moulding', p.get('color', '#1C1916'), p.get('rough', 0.45), noise_bump=0.1)
    bm = bmesh.new()
    for (cx, cz, sx, sz) in ((0, H / 2 - mw / 2, W, mw), (0, -H / 2 + mw / 2, W, mw), (W / 2 - mw / 2, 0, mw, H - 2 * mw),
                             (-W / 2 + mw / 2, 0, mw, H - 2 * mw)):
        _rbox(bm, (sx, dp, sz), (cx, -dp / 2, cz), 0.002, 1)
    objs.append(obj(bpy, name + '-frame', bm, fm, smooth=False))
    iw, ih = W - 2 * mw, H - 2 * mw
    bm = bmesh.new(); r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r['verts']:
        v.co = Vector((v.co.x * iw, (v.co.y + 0.5) * 0.004 - 0.008, v.co.z * ih))
    objs.append(obj(bpy, name + '-mount', bm, mat(bpy, name + '-mount', '#ECE6DA', 0.9), smooth=False))
    pw, ph = iw - 2 * mt, ih - 2 * mt
    src = p['image']
    path = src if os.path.isabs(src) else (os.path.join(TEX, src) if os.path.exists(os.path.join(TEX, src)) else os.path.join(LIFE_TEX, src))
    bm = bmesh.new(); uv = bm.loops.layers.uv.verify()
    vs = [bm.verts.new((x * pw / 2, -0.0085, z * ph / 2)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = bm.faces.new(vs)
    for l, (u, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uv].uv = (u, v)
    objs.append(obj(bpy, name + '-print', bm, mat(bpy, name + '-print', image=path, rough=p.get('print_rough', 0.7)), smooth=False))
    if p.get('glazed'):     # (16:22) float glass in the rebate, 1.5 mm, 1 mm short of the moulding all round, 1.5 mm in front of the print
        bm = bmesh.new(); r = bmesh.ops.create_cube(bm, size=1.0)
        for v in r['verts']:
            v.co = Vector((v.co.x * (iw - 0.002), -0.01075 + v.co.y * 0.0015, v.co.z * (ih - 0.002)))
        objs.append(obj(bpy, name + '-glass', bm, mat(bpy, name + '-glass', '#FFFFFF', 0.02, transmission=1.0, ior=1.52), smooth=False))
    M = Matrix.Translation(Vector(p['position'])) @ Matrix.Rotation(math.radians(p.get('rotate', 0.0)), 4, 'Z') @ \
        Matrix.Rotation(math.radians(-p.get('tilt', 0.0)), 4, 'X')
    for o in objs:
        o.matrix_world = M @ o.matrix_world
    return objs


# ---- the shell's details ---------------------------------------------------------------------------------------
def leaded(bpy, name, p, kit):
    """Leaded panes for a window opening in a wall whose face is the plane x = `x` (facing +x), the opening centred at
    y `along`, its sill at `sill`, `size` [w, h]; `cols`, `rows` of panes; `tints` {"i,j": hex} tinted panes, the rest
    clear; `upper` the share of the height that is the leaded transom (the rest left as the room's plain glazing bars)."""
    w, h = p['size']; c, r = p.get('cols', 3), p.get('rows', 4)
    x = p['x']; y0 = p['along'] - w / 2; z0 = p['sill'] + h * (1 - p.get('upper', 1.0))
    hh = h * p.get('upper', 1.0)
    objs = []
    lead = mat(bpy, name + '-lead', '#2B2A28', 0.5, metal=0.6)
    bm = bmesh.new()
    for i in range(c + 1):
        _rbox(bm, (0.012, 0.007, hh), (x + 0.03, y0 + w * i / c, z0 + hh / 2), 0.0, 1)
    for j in range(r + 1):
        _rbox(bm, (0.012, w, 0.007), (x + 0.03, y0 + w / 2, z0 + hh * j / r), 0.0, 1)
    objs.append(obj(bpy, name + '-cames', bm, lead, smooth=False))
    tints = p.get('tints', {})
    for i in range(c):
        for j in range(r):
            col = tints.get(f'{i},{j}')
            bm = bmesh.new(); rr = bmesh.ops.create_cube(bm, size=1.0)
            for v in rr['verts']:
                v.co = Vector((x + 0.03 + v.co.x * 0.004, y0 + w * (i + 0.5) / c + v.co.y * (w / c - 0.008), z0 + hh * (j + 0.5) / r + v.co.z * (hh / r - 0.008)))
            g = mat(bpy, f'{name}-pane{i}{j}', col or '#F2F1EA', 0.04 if not col else 0.12, transmission=1.0, ior=1.5, noise_bump=0.4 if not col else 0.2)
            objs.append(obj(bpy, f'{name}-pane{i}-{j}', bm, g, smooth=False))
    return objs


def cornice(bpy, name, p, kit):
    """A run cornice round a room: `box` [x0, y0, x1, y1] the walls' faces, `top` the ceiling height, `profile`
    [[out, down], ...] metres from the wall and down from the ceiling (a cove with steps by default)."""
    x0, y0, x1, y1 = p['box']; zt = p['top']
    prof = p.get('profile', [[0.0, 0.11], [0.012, 0.105], [0.016, 0.092], [0.03, 0.085], [0.05, 0.07], [0.07, 0.05], [0.085, 0.03],
                             [0.092, 0.016], [0.105, 0.012], [0.11, 0.0]])
    bm = bmesh.new(); loops = []
    for o, dn in prof:
        z = zt - dn
        loops.append([bm.verts.new(v) for v in ((x0 + o, y0 + o, z), (x1 - o, y0 + o, z), (x1 - o, y1 - o, z), (x0 + o, y1 - o, z))])
    for a, b in zip(loops, loops[1:]):
        for k in range(4):
            bm.faces.new([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]])
    o = obj(bpy, name, bm, mat(bpy, name + '-plaster', p.get('color', '#EAE4D8'), 0.9, noise_bump=0.2), smooth=False)
    return [o]


def radiator(bpy, name, p, kit):
    """A cast column radiator against a wall facing +x at `x`, centred at y `along`: `cols` sections, `h` tall."""
    n, h = p.get('cols', 14), p.get('h', 0.62); pitch = 0.06
    bm = bmesh.new()
    for k in range(n):
        y = p['along'] + (k - (n - 1) / 2) * pitch
        for dx in (0.03, 0.09):
            _rbox(bm, (0.035, 0.045, h - 0.1), (p['x'] + dx, y, 0.12 + (h - 0.1) / 2), 0.012, 2)
        _rbox(bm, (0.12, 0.05, 0.03), (p['x'] + 0.06, y, h - 0.005), 0.01, 2)
        _rbox(bm, (0.12, 0.05, 0.03), (p['x'] + 0.06, y, 0.115), 0.01, 2)
    for s in (-1, 1):
        _rbox(bm, (0.12, 0.04, 0.10), (p['x'] + 0.06, p['along'] + s * (n - 1) / 2 * pitch, 0.05), 0.008, 1)
    objs = [obj(bpy, name, bm, mat(bpy, name + '-paint', p.get('color', '#D9D2C4'), 0.45, noise_bump=0.25))]
    if p.get('plumbed'):                    # (round 7, W2 O) plumbed: a valve and a lockshield on 15 mm pipes from the boards
        cu = mat(bpy, name + '-chrome', '#C9C7C2', 0.2, metal=1.0)
        wht = mat(bpy, name + '-valvehead', '#E8E6E0', 0.4)
        pb = bmesh.new(); hb = bmesh.new()
        xc = p['x'] + 0.06; ye = (n - 1) / 2 * pitch + 0.025      # the end columns' outer faces
        for s_, head in ((-1, True), (1, False)):
            y_end = p['along'] + s_ * ye
            _sweep(pb, [(xc, y_end - s_ * 0.004, 0.115), (xc, y_end + s_ * 0.045, 0.115)], 0.0075, 12)          # the tail out of the end
            g = bmesh.ops.create_cone(pb, cap_ends=True, segments=16, radius1=0.013, radius2=0.013, depth=0.05)   # the valve body
            bmesh.ops.translate(pb, vec=Vector((xc, y_end + s_ * 0.06, 0.115)), verts=g['verts'])
            _sweep(pb, [(xc, y_end + s_ * 0.06, 0.09), (xc, y_end + s_ * 0.06, 0.0043)], 0.0075, 12)              # down to the boards
            g = bmesh.ops.create_cone(pb, cap_ends=True, segments=24, radius1=0.016, radius2=0.016, depth=0.004)  # the collar
            bmesh.ops.translate(pb, vec=Vector((xc, y_end + s_ * 0.06, 0.0003 + 0.002 + 0.0005)), verts=g['verts'])
            if head:                         # a thermostatic head; the other end a lockshield cap
                g = bmesh.ops.create_cone(hb, cap_ends=True, segments=24, radius1=0.022, radius2=0.02, depth=0.06)
                bmesh.ops.translate(hb, vec=Vector((xc, y_end + s_ * 0.06, 0.115 + 0.025 + 0.03)), verts=g['verts'])
            else:
                g = bmesh.ops.create_cone(pb, cap_ends=True, segments=16, radius1=0.01, radius2=0.01, depth=0.022)
                bmesh.ops.translate(pb, vec=Vector((xc, y_end + s_ * 0.06, 0.115 + 0.025 + 0.011)), verts=g['verts'])
        _sweep(pb, [(xc, p['along'] + ye - 0.004, h - 0.005), (xc, p['along'] + ye + 0.012, h - 0.005)], 0.004, 8)   # the bleed valve
        for yy in (p['along'] - ye + 0.09, p['along'] + ye - 0.09):                                              # two wall stays
            _sweep(pb, [(p['x'] - p.get('stay_back', 0.0235) + 0.0005, yy, h - 0.06), (p['x'] + 0.012, yy, h - 0.06)], 0.005, 8)
        objs += [obj(bpy, name + '-valves', pb, cu), obj(bpy, name + '-heads', hb, wht)]
    return objs


# ---- the hoop chair --------------------------------------------------------------------------------------------
def hoop_chair(bpy, name, p, kit):
    """A rattan hoop chair: a ring `R` across tilted back `tilt` deg, a cane bowl inside it, four splayed legs, a deep
    round cushion; `position` [x, y] its foot's centre, `rotate` (0 faces -y), `seat` height of the bowl's low point."""
    R = p.get('R', 0.48); tilt = math.radians(p.get('tilt', 38)); seat = p.get('seat', 0.40)   # tilt: the ring from horizontal
    objs = []
    rat = mat(bpy, name + '-rattan', '#9C6B3A', 0.55, noise_bump=0.4)
    cane = mat(bpy, name + '-cane', image=os.path.join(TEX, 'cane.png'), alpha=True, rough=0.7, uv_scale=(1, 1))
    depth0 = R * 0.55
    cz = seat + depth0 * math.cos(tilt) * 0.85
    Mtilt = Matrix.Translation(Vector((0, -0.04, cz))) @ Matrix.Rotation(tilt, 4, 'X')    # the bowl opens up and toward -y
    bm = bmesh.new()                                                      # the hoop: a torus
    seg, sseg, rr = 64, 12, 0.013
    rings = [[bm.verts.new(Vector(((R + rr * math.cos(b)) * math.cos(a), (R + rr * math.cos(b)) * math.sin(a), rr * math.sin(b))))
              for b in [2 * math.pi * k / sseg for k in range(sseg)]] for a in [2 * math.pi * i / seg for i in range(seg)]]
    for i in range(seg):
        for k in range(sseg):
            a_, b_ = rings[i], rings[(i + 1) % seg]
            bm.faces.new([a_[k], a_[(k + 1) % sseg], b_[(k + 1) % sseg], b_[k]])
    bmesh.ops.transform(bm, matrix=Mtilt, verts=bm.verts[:])
    objs.append(obj(bpy, name + '-hoop', bm, rat))
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify()                   # the bowl: a cap of a sphere behind the hoop
    depth = R * 0.55; seg2, rng = 48, 12
    grid = []
    for j in range(rng + 1):
        t = j / rng; rad = R * math.sqrt(max(0.0, 1 - t * t * 0.0)) * (1 - t ** 2 * 0.98)
        z = -depth * (1 - (1 - t) ** 2) if False else -depth * math.sin(t * math.pi / 2)
        rad = R * math.cos(t * math.pi / 2) + 0.002
        grid.append([bm.verts.new(Vector((rad * math.cos(2 * math.pi * k / seg2), rad * math.sin(2 * math.pi * k / seg2), z))) for k in range(seg2)])
    for j in range(rng):
        for k in range(seg2):
            f = bm.faces.new([grid[j][k], grid[j][(k + 1) % seg2], grid[j + 1][(k + 1) % seg2], grid[j + 1][k]])
            for lp, (u, v) in zip(f.loops, [(k, j), (k + 1, j), (k + 1, j + 1), (k, j + 1)]):
                lp[uvl].uv = (u / seg2 * 8, v / rng * 2)
    bmesh.ops.transform(bm, matrix=Mtilt, verts=bm.verts[:])
    objs.append(obj(bpy, name + '-bowl', bm, cane))
    low = min((Mtilt @ Vector((0, 0, -depth))).z, cz - R * 0.5)
    legs = bmesh.new()                                                    # splayed legs from the bowl to the floor
    for ax, ay in ((0.32, -0.30), (-0.32, -0.30), (0.30, 0.34), (-0.30, 0.34)):
        top = Mtilt @ Vector((ax * 0.55, ay * 0.55, -depth * 0.8)); bot = Vector((ax * 1.15, ay * 1.15 + 0.02, 0.0))
        d = top - bot; L = d.length
        r = bmesh.ops.create_cone(legs, cap_ends=True, segments=10, radius1=0.012, radius2=0.011, depth=L)
        M = Matrix.Translation((top + bot) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.transform(legs, matrix=M, verts=r['verts'])
    objs.append(obj(bpy, name + '-legs', legs, rat))
    bm = bmesh.new(); r = bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=1.0)   # the cushion
    cr = R * 0.88; ct = 0.14
    rnd = random.Random(p.get('seed', 4))
    for v in bm.verts:
        x, y, z = v.co
        bulge = 1 + 0.04 * math.sin(math.atan2(y, x) * 5 + 1.0)
        v.co = Vector((x * cr * bulge, y * cr * bulge, z * ct / 2 * (0.6 + 0.4 * (1 - x * x - y * y) ** 0.5 if (1 - x * x - y * y) > 0 else 0.6)))
        if v.co.z > 0:                                                  # sat-in hollow
            v.co.z -= 0.03 * math.exp(-((v.co.x) ** 2 + (v.co.y + 0.06) ** 2) / 0.05)
    Mc = Matrix.Translation(Vector((0, 0, -depth * 0.62))) @ Matrix.Rotation(0.0, 4, 'X')
    bm2 = bm
    for v in bm2.verts:                                                  # follow the bowl's curve
        rr2 = math.hypot(v.co.x, v.co.y) / cr
        v.co.z += depth * 0.55 * rr2 ** 2
    bmesh.ops.transform(bm2, matrix=Mtilt @ Mc, verts=bm2.verts[:])
    objs.append(obj(bpy, name + '-cushion', bm2, mat(bpy, name + '-linen', p.get('cushion', '#B8A88E'), 0.9, sheen=0.4, noise_bump=0.3)))
    return _place(objs, (p['position'][0], p['position'][1], 0.0), p.get('rotate', 0.0))


# ---- LP jackets ------------------------------------------------------------------------------------------------
def sleeves(bpy, name, p, kit):
    """`count` LP jackets (315 mm, 3 mm) standing in a row from `start` [x, y, z] along +y (turned by `rotate`), their
    faces toward -x, leaning `lean` deg back (toward +x) with a little scatter; covers from bar_life/tex/cover-NN."""
    rnd = random.Random(p.get('seed', 9))
    objs = []
    covers = [mat(bpy, f'{name}-cover{k:02d}', image=os.path.join(LIFE_TEX, f'cover-{k:02d}.png'), rough=0.55) for k in range(16)]
    pick = p.get('covers')                  # (round 7) named covers (rooms3/tex), one per jacket in turn, face out
    if pick:
        covers = [mat(bpy, f'{name}-cv{k}', image=os.path.join(TEX, c + '.jpg'), rough=0.6, noise_bump=0.05) for k, c in enumerate(pick)]
        covers += [covers[-1]] * (16 - len(covers))
    edge = mat(bpy, name + '-card', '#D8CFBE', 0.8)
    # (16:43) `spines`: hex colours, one per jacket in turn, for its edges (spine-out records read as spines, not card)
    spines = [mat(bpy, f'{name}-sp{j}', h, 0.7, noise_bump=0.05) for j, h in enumerate(p.get('spines', []))]
    # (W1 re-preview critic, fix 1) `plain`: {jacket index: hex}, a plain card cover (no print) on that jacket's faces
    plain = {int(k): v for k, v in (p.get('plain') or {}).items()}
    pmats = [mat(bpy, f'{name}-plain{k}', h, 0.75, noise_bump=0.08) for k, h in sorted(plain.items())]
    pidx = {k: 17 + len(spines) + j for j, k in enumerate(sorted(plain))}
    bm = bmesh.new(); y = 0.0
    for k in range(p['count']):
        t = rnd.choice([0.003, 0.003, 0.0035, 0.006]); t = p.get('t', t)
        r = bmesh.ops.create_cube(bm, size=1.0)
        vs = r['verts']
        for v in vs:
            v.co = Vector(((v.co.x + 0.5) * t, (v.co.y + 0.5) * 0.315, (v.co.z + 0.5) * 0.315))
        uv = bm.loops.layers.uv.verify(); ci = rnd.randrange(16)
        if pick:
            ci = k % len(pick)
        for f in {f for v in vs for f in v.link_faces}:
            f.material_index = (pidx.get(k, ci)) if abs(f.normal.x) > 0.9 else (17 + k % len(spines) if spines else 16)
            for l in f.loops:
                l[uv].uv = (l.vert.co.y / 0.315, l.vert.co.z / 0.315)
        sc = p.get('scatter', 1.0)         # 0: every jacket at exactly `lean`, square (placed to touch something)
        lean = math.radians(p.get('lean', 8) + rnd.uniform(-1.5, 1.5) * sc)
        step = Vector((y, 0, 0)) if p.get('stack') == 'x' else Vector((0, y, 0))   # 'x': face to back, as in a crate
        M = Matrix.Translation(step) @ Matrix.Rotation(math.radians(rnd.uniform(-1.5, 1.5) * sc), 4, 'Z') @ Matrix.Rotation(lean, 4, 'Y')
        bmesh.ops.transform(bm, matrix=M, verts=vs)
        y += 0.315 * 0 + t / math.cos(lean) * 1.0 + (rnd.uniform(0, 0.0015) if sc else p.get('gap', 0.0008))
    o = obj(bpy, name, bm, covers + [edge] + spines + pmats, smooth=False)
    o.matrix_world = Matrix.Translation(Vector(p['start'])) @ Matrix.Rotation(math.radians(p.get('rotate', 0.0)), 4, 'Z')
    return [o]


def plaster_relief(bpy, name, p, kit):
    """The room's walls re-plastered as an old flat's are: the wall material's normal gets low hills (`hills`, a bump
    over a metre or so) and old patches (a second noise at a step); its colour drifts a little more."""
    for m in bpy.data.materials:
        if m.name.split('.')[0] in p.get('materials', ['wall']) and m.use_nodes:
            nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if not b:
                continue
            geo = nt.nodes.new('ShaderNodeNewGeometry')
            n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 1.6; n1.inputs['Detail'].default_value = 3.0
            nt.links.new(geo.outputs['Position'], n1.inputs['Vector'])
            n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 5.0; n2.inputs['Detail'].default_value = 1.0
            nt.links.new(geo.outputs['Position'], n2.inputs['Vector'])
            st = nt.nodes.new('ShaderNodeMath'); st.operation = 'GREATER_THAN'; st.inputs[1].default_value = 0.62
            nt.links.new(n2.outputs['Fac'], st.inputs[0])
            add = nt.nodes.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; add.inputs[1].default_value = 0.25
            nt.links.new(st.outputs[0], add.inputs[0]); nt.links.new(n1.outputs['Fac'], add.inputs[2])
            bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = p.get('hills', 0.35); bp.inputs['Distance'].default_value = 0.01
            nt.links.new(add.outputs[0], bp.inputs['Height'])
            old = b.inputs['Normal'].links
            if old:
                nt.links.new(old[0].from_socket, bp.inputs['Normal'])
            nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
            print('PLASTER_RELIEF on', m.name)
    return []


def twigs(bpy, name, p, kit):
    """Bare twigs in a jar, for C1's lace shadow: `stems` from `position` [x, y, z] (the jar's floor), each growing
    `height` up and splitting `depth` times, thinning from `r0` to a hair; small buds at the tips; `seed`."""
    rnd = random.Random(p.get('seed', 3))
    bm = bmesh.new()
    def seg(a, b, r1, r2):
        d = b - a; L = d.length
        if L < 1e-4:
            return
        r = bmesh.ops.create_cone(bm, cap_ends=False, segments=6, radius1=r1, radius2=r2, depth=L)
        M = Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.transform(bm, matrix=M, verts=r['verts'])
    neck = p.get('neck'); clip = p.get('clip')            # (the clash audit, 15 Dec) both optional; without them as before
    axis = Vector(p['position'])
    def inside(q):
        return clip is None or all(clip[i] <= q[i] <= clip[i + 3] for i in range(3))
    def grow(a, dirn, L, r, lvl):
        n = rnd.randint(3, 5); pts = [a]
        for k in range(n):                                     # a bent, wandering length
            dirn = (dirn + Vector((rnd.gauss(0, 0.12), rnd.gauss(0, 0.12), rnd.gauss(0, 0.05)))).normalized()
            q = pts[-1] + dirn * (L / n)
            if neck and q.z < neck[0]:                         # up a bottle's neck: kept within its bore
                off = Vector((q.x - axis.x, q.y - axis.y, 0.0))
                if off.length > neck[1]:
                    q = Vector((axis.x, axis.y, q.z)) + off.normalized() * neck[1]
            if not inside(q):                                  # clear of the wall and the cornice: the twig ends here
                break
            pts.append(q)
        n = len(pts) - 1
        for k in range(n):
            seg(pts[k], pts[k + 1], r * (1 - 0.5 * k / max(n, 1)), r * (1 - 0.5 * (k + 1) / max(n, 1)))
        if lvl <= 0 or n == 0:
            bud = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r * 1.6)
            bmesh.ops.translate(bm, vec=pts[-1], verts=bud['verts'])
            return
        for k in range(1, n + 1):
            if rnd.random() < 0.55 or k == n:
                side = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.2, 0.9))).normalized()
                nd = (dirn * 0.55 + side * 0.65).normalized()
                if neck and pts[k].z < neck[0]:                # no shoot inside the neck
                    continue
                grow(pts[k], nd, L * rnd.uniform(0.45, 0.7), max(0.0006, r * 0.62), lvl - 1)
    base = Vector(p['position'])
    lean = p.get('lean', 0.25)
    for s in range(p.get('stems', 4)):
        d0 = Vector((rnd.uniform(-lean, lean), rnd.uniform(-lean, lean), 1.0)).normalized()
        jit = p.get('jitter', 0.012)
        start = base + Vector((rnd.uniform(-jit, jit), rnd.uniform(-jit, jit), 0.0))
        grow(start, d0, p.get('height', 0.55) * rnd.uniform(0.6, 0.85), p.get('r0', 0.0035), p.get('depth', 4))
    return [obj(bpy, name, bm, mat(bpy, name + '-bark', '#3B2E24', 0.75), smooth=True)]


# ---- round 2 (the coordinator, 14 Dec 02:26: "still bare and too dark") ---------------------------------------
def _tube_path(bm, pts, r, sides=10):
    """A round tube along a polyline (open ends capped by the next piece or left open where hidden)."""
    pts = [Vector(q) for q in pts]
    for a, b in zip(pts, pts[1:]):
        d = b - a; L = d.length
        if L < 1e-5:
            continue
        g = bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=r, radius2=r, depth=L)
        M = Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.transform(bm, matrix=M, verts=g['verts'])
    for q in pts[1:-1]:                                           # round the joints
        g = bmesh.ops.create_uvsphere(bm, u_segments=sides, v_segments=6, radius=r)
        bmesh.ops.translate(bm, vec=q, verts=g['verts'])


def pleated_floor_lamp(bpy, name, p, kit):
    """A floor lamp with a pleated linen shade (S1): a weighted disc, a brass pole, the shade `shade_r` [bottom, top]
    over `shade_h`, its centre at `height`; the bulb (the shot's lamp) at the shade's centre. `position` [x, y, z]."""
    x, y, z0 = p['position']; H = p.get('height', 1.42); r0, r1 = p.get('shade_r', [0.24, 0.16]); sh = p.get('shade_h', 0.30)
    objs = []
    bm = bmesh.new(); _lathe(bm, [(0.16, 0), (0.165, 0.008), (0.15, 0.022), (0.02, 0.026)], cap_top=True)
    objs.append(obj(bpy, name + '-base', bm, mat(bpy, name + '-iron', '#2A2724', 0.45, metal=0.8)))
    bm = bmesh.new(); _lathe(bm, [(0.009, 0.025), (0.009, H - 0.04), (0.012, H - 0.03)], cap_top=True, seg=16)
    objs.append(obj(bpy, name + '-pole', bm, mat(bpy, name + '-brass', '#8C6A3A', 0.35, metal=1.0)))
    bm = bmesh.new(); seg = 192; n = 36; rings = []
    for j in range(9):
        t = j / 8; zz = H - sh / 2 + sh * t; rr = r0 + (r1 - r0) * t
        rings.append([bm.verts.new(((rr * (1 + 0.035 * abs(math.sin(math.pi * n * k / seg)))) * math.cos(2 * math.pi * k / seg),
                                    (rr * (1 + 0.035 * abs(math.sin(math.pi * n * k / seg)))) * math.sin(2 * math.pi * k / seg), zz)) for k in range(seg)])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new([a_[k], a_[(k + 1) % seg], b_[(k + 1) % seg], b_[k]])
    sm = mat(bpy, name + '-linen', p.get('color', '#EFE3CC'), 0.85, transmission=0.55, ior=1.3, noise_bump=0.15)
    objs.append(obj(bpy, name + '-shade', bm, sm))
    bm = bmesh.new(); g = bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.03)
    bmesh.ops.translate(bm, vec=Vector((0, 0, H)), verts=g['verts'])
    objs.append(obj(bpy, name + '-bulb', bm, mat(bpy, name + '-frost', '#F4EEE4', 0.35, transmission=1.0)))
    for o in objs:
        o.location += Vector((x, y, z0))
    return objs


def mushroom_lamp(bpy, name, p, kit):
    """A small mushroom table lamp (S1, on the record wall's top): an opal dome `r` on a short stem; the bulb (the
    shot's lamp) under the dome at `bulb_z` (default 0.17) above `position`."""
    r = p.get('r', 0.13); objs = []
    bm = bmesh.new(); _lathe(bm, [(0.065, 0), (0.07, 0.012), (0.05, 0.022), (0.022, 0.03), (0.02, 0.15), (0.03, 0.16)], cap_top=True)
    col = p.get('color', '#5E8A6A')
    objs.append(obj(bpy, name + '-stem', bm, mat(bpy, name + '-glaze', col, 0.25, coat=0.5)))
    bm = bmesh.new()
    prof = [(r * math.cos(a), 0.15 + r * 0.75 * math.sin(a)) for a in [math.pi / 2 * (1 - k / 16) for k in range(17)]][::-1]
    prof = [(max(q[0], 0.0), q[1]) for q in prof]
    _lathe(bm, [(r, 0.15)] + [q for q in prof[1:]])
    objs.append(obj(bpy, name + '-dome', bm, mat(bpy, name + '-opal', '#F2E9DA', 0.35, transmission=0.6, sss=0.4, sss_radius=0.02)))
    for o in objs:
        o.location += Vector(p['position'])
    return objs


def hanging_plant(bpy, name, p, kit):
    """A plant in a hanging pot: three cords from a ceiling hook at `hook` [x, y, z] to the pot's rim, its foot at
    `pot_z`; a clump from a Poly Haven pack (`model`, `keep`, `scale`) on its soil."""
    hx, hy, hz = p['hook']; pz = p['pot_z']; r = 0.11; h = 0.12
    objs = []
    bm = bmesh.new(); _lathe(bm, [(r * 0.62, 0), (r * 0.66, 0.006), (r, h), (r - 0.006, h)], cap_top=False)
    objs.append(obj(bpy, name + '-pot', bm, mat(bpy, name + '-ceramic', p.get('color', '#E8E2D6'), 0.4, coat=0.3)))
    bm = bmesh.new(); g = bmesh.ops.create_circle(bm, cap_ends=True, radius=r - 0.008, segments=32)
    bmesh.ops.translate(bm, vec=Vector((0, 0, h - 0.015)), verts=g['verts'])
    objs.append(obj(bpy, name + '-soil', bm, mat(bpy, name + '-soil', '#2A2018', 0.95)))
    for o in objs:
        o.location = Vector((hx, hy, pz))
    cb = bmesh.new()
    for k in range(3):
        a = 2 * math.pi * k / 3
        _tube_path(cb, [(hx, hy, hz - 0.01), (hx + r * 0.98 * math.cos(a), hy + r * 0.98 * math.sin(a), pz + h - 0.005)], 0.0018, 6)
    g = bmesh.ops.create_uvsphere(cb, u_segments=8, v_segments=6, radius=0.008)
    bmesh.ops.translate(cb, vec=Vector((hx, hy, hz - 0.008)), verts=g['verts'])
    objs.append(obj(bpy, name + '-cords', cb, mat(bpy, name + '-jute', '#B59C74', 0.9)))
    objs += asset_part(bpy, name + '-plant', {'model': p['model'], 'keep': p.get('keep', [0]), 'scale': p.get('scale', 1.0),
                                             'position': [hx, hy, pz + h - 0.015], 'rotate': p.get('rotate', 0.0)}, kit)
    return objs


def wood_armchair(bpy, name, p, kit):
    """A plain bent-wood armchair (S1): turned legs, a seat with a fabric cushion, arms and a curved back rail, all in
    honey wood; `position` [x, y] its foot's centre, `rotate` (0 faces -y), `cushion` colour."""
    wood = mat(bpy, name + '-wood', p.get('wood', '#9A6A3E'), 0.45, coat=0.25)
    W, D, SH = 0.56, 0.54, 0.40; r = 0.016
    bm = bmesh.new()
    def bend(pts, n=6):                                      # a bent-wood curve through the points (Catmull-Rom)
        P = [Vector(q) for q in pts]; out = []
        for k in range(len(P) - 1):
            p0, p1, p2, p3 = P[max(k - 1, 0)], P[k], P[k + 1], P[min(k + 2, len(P) - 1)]
            for i in range(n):
                s = i / n
                out.append(0.5 * ((2 * p1) + (-p0 + p2) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s * s + (-p0 + 3 * p1 - 3 * p2 + p3) * s ** 3))
        out.append(P[-1]); return out
    for sx in (-1, 1):
        _sweep(bm, bend([(sx * W / 2 * 0.92, -D / 2 * 0.9, 0.0), (sx * W / 2 * 0.95, -D / 2 * 0.92, SH - 0.02), (sx * W / 2 * 0.98, -D / 2 * 0.85, 0.60),
                         (sx * W / 2 * 0.98, 0.0, 0.62), (sx * W / 2 * 0.96, D / 2 * 0.8, 0.64)]), r)                   # front leg up into the arm
        _sweep(bm, bend([(sx * W / 2 * 0.90, D / 2 * 0.95, 0.0), (sx * W / 2 * 0.92, D / 2 * 0.85, SH - 0.02), (sx * W / 2 * 0.94, D / 2 * 0.98, 0.80)]), r)
    arc = [(W / 2 * 0.94 * math.cos(a), D / 2 * 0.98 + 0.06 * math.sin(a), 0.76 + 0.03 * math.sin(a)) for a in [math.pi * k / 24 for k in range(25)]]
    _sweep(bm, arc, 0.022)                                                                             # the back rail
    _sweep(bm, [(-W / 2 * 0.95, -D / 2 * 0.9, 0.14), (W / 2 * 0.95, -D / 2 * 0.9, 0.14)], 0.01)
    _sweep(bm, [(-W / 2 * 0.9, D / 2 * 0.88, 0.14), (W / 2 * 0.9, D / 2 * 0.88, 0.14)], 0.01)
    _rbox(bm, (W * 0.95, D * 0.92, 0.03), (0, 0, SH - 0.015), 0.01, 2)                                 # the seat
    objs = [obj(bpy, name + '-frame', bm, wood)]
    cb = bmesh.new(); _rbox(cb, (W * 0.86, D * 0.82, 0.07), (0, -0.01, SH + 0.035), 0.03, 3)
    for v in cb.verts:
        if v.co.z > SH + 0.05:
            v.co.z -= 0.012 * math.exp(-(v.co.x ** 2 + v.co.y ** 2) / 0.03)
    objs.append(obj(bpy, name + '-cushion', cb, mat(bpy, name + '-cover', p.get('cushion', '#2E4A7A'), 0.85, sheen=0.4, noise_bump=0.3)))
    return _place(objs, (p['position'][0], p['position'][1], p.get('z', 0.0)), p.get('rotate', 0.0))


def open_book(bpy, name, p, kit):
    """A book left open, face up: two page blocks bowed a little, the cover under them; `position` [x, y, z], `rotate`."""
    w, h, t = p.get('size', [0.15, 0.22, 0.012])
    _, sp, pg = _book_mats(bpy)
    objs = []
    cb = bmesh.new(); _rbox(cb, (2 * w + 0.01, h + 0.006, 0.002), (0, 0, 0.001), 0.0, 1)
    objs.append(obj(bpy, name + '-cover', cb, mat(bpy, name + '-cloth', p.get('color', '#5B2C24'), 0.6), smooth=False))
    for s in (-1, 1):
        bm = bmesh.new(); g = bmesh.ops.create_grid(bm, x_segments=12, y_segments=2, size=0.5)
        for v in g['verts']:
            u = v.co.x + 0.5
            v.co = Vector((s * (0.004 + u * w), v.co.y * h, 0.002 + t * 0.5 + t * 0.6 * math.sin(math.pi * min(1.0, u * 1.4)) * (1 - u * 0.4)))
        uv = bm.loops.layers.uv.verify()
        for f in bm.faces:
            for l in f.loops:
                l[uv].uv = (abs(l.vert.co.x) * 6, l.vert.co.y * 6)
        objs.append(obj(bpy, f'{name}-pages{s}', bm, mat(bpy, f'{name}-paper{s}', '#ECE4D2', 0.85)))
        sb = bmesh.new(); _rbox(sb, (w, h, t * 0.5), (s * (0.004 + w / 2), 0, 0.002 + t * 0.25), 0.0, 1)
        objs.append(obj(bpy, f'{name}-block{s}', sb, pg, smooth=False))
    for o in objs:
        o.rotation_euler.z = math.radians(p.get('rotate', 0.0)); o.location = Vector(p['position'])
    return objs


def discs(bpy, name, p, kit):
    """LPs out of their sleeves, lying flat: `count` black discs with paper labels at `position` [x, y, z], fanned."""
    rnd = random.Random(p.get('seed', 5)); objs = []
    vinyl = mat(bpy, name + '-vinyl', '#0C0C0C', 0.22, coat=0.6)
    for k in range(p.get('count', 2)):
        # 1.5 mm vinyl; the paper label a 0.2 mm solid standing 0.3 mm proud (the critic, round 4: a label 0.05 mm over
        # the vinyl rendered as exact black, a coplanar face)
        bm = bmesh.new(); _lathe(bm, [(0.1505, 0), (0.1505, 0.0015), (0.0035, 0.0015)], seg=96)
        lb = bmesh.new(); _lathe(lb, [(0.05, 0.0013), (0.05, 0.0018), (0.0035, 0.0018)], seg=48)
        lab = mat(bpy, f'{name}-label{k}', rnd.choice(['#D9C9A8', '#B33A2C', '#E9E2D2', '#2F5D7C']), 0.6)
        o1 = obj(bpy, f'{name}-{k}', bm, vinyl); o2 = obj(bpy, f'{name}-{k}-label', lb, lab)
        off = Vector((rnd.uniform(-0.06, 0.06), rnd.uniform(-0.06, 0.06), k * 0.0020))
        for o in (o1, o2):
            o.location = Vector(p['position']) + off
        objs += [o1, o2]
    return objs



def uplight(bpy, name, p, kit):
    """A small floor uplight can (a real practical people stand behind plants and speakers): a black spun can `r`
    across, `h` tall, open at the top; its bulb (the shot's lamp) sits just inside the rim. `position` [x, y, z]."""
    r, h = p.get('r', 0.055), p.get('h', 0.11)
    bm = bmesh.new()
    _lathe(bm, [(r * 0.9, 0), (r, 0.006), (r, h), (r - 0.003, h), (r - 0.003, 0.01), (0.0, 0.01)], seg=40)
    o = obj(bpy, name, bm, mat(bpy, name + '-can', '#1B1A19', 0.45, metal=0.5))
    o.location = Vector(p['position'])
    return [o]


def facade(bpy, name, p, kit):
    """The house across the street, seen through the window: a plastered facade standing in the plane x = `x` (facing
    +x), `w` wide from y `y0`, `h` tall, with `cols` x `rows` windows; the ones in `lit` glow warm (a few lamps on
    over there, each a real emitter at `lit_w` W/m2), the rest dark glass. A cornice line at the top."""
    rnd = random.Random(p.get('seed', 11))
    x, y0, w, h = p['x'], p['y0'], p['w'], p['h']; c, r = p.get('cols', 6), p.get('rows', 4)
    objs = []
    wall = mat(bpy, name + '-render', p.get('color', '#8E8578'), 0.9, noise_bump=0.3)
    bm = bmesh.new()
    ww_, wh_ = w / c * 0.42, (h - 2.0) / r * 0.55
    zs = [1.0 + (h - 2.0) * (j + 0.5) / r for j in range(r)]; ys = [y0 + w * (i + 0.5) / c for i in range(c)]
    # piers between the window columns, and spandrels between the rows within each column: the wall with holes
    edges_y = [y0] + [v for yc in ys for v in (yc - ww_ / 2, yc + ww_ / 2)] + [y0 + w]
    for a_, b_ in zip(edges_y[0::2], edges_y[1::2]):
        _rbox(bm, (0.3, b_ - a_, h), (x - 0.15, (a_ + b_) / 2, h / 2), 0.0, 1)
    edges_z = [0.0] + [v for zc in zs for v in (zc - wh_ / 2, zc + wh_ / 2)] + [h]
    for yc in ys:
        for a_, b_ in zip(edges_z[0::2], edges_z[1::2]):
            _rbox(bm, (0.3, ww_, b_ - a_), (x - 0.15, yc, (a_ + b_) / 2), 0.0, 1)
    objs.append(obj(bpy, name + '-wall', bm, wall, smooth=False))
    bm = bmesh.new(); _rbox(bm, (0.12, w + 0.2, 0.25), (x + 0.06, y0 + w / 2, h - 0.4), 0.02, 2)
    objs.append(obj(bpy, name + '-cornice', bm, wall))
    dark = mat(bpy, name + '-dark', '#14161A', 0.9)
    frame_m = mat(bpy, name + '-frames', '#D9D4C8', 0.5)
    glass = mat(bpy, name + '-glass', '#E8ECEE', 0.05, transmission=1.0, ior=1.5)
    curtain_m = mat(bpy, name + '-curtain', '#E9DCC4', 0.9, transmission=0.6, ior=1.2)
    lit = set(tuple(q) for q in p.get('lit', []))
    for i in range(c):
        for j in range(r):
            cy = y0 + w * (i + 0.5) / c; cz = 1.0 + (h - 2.0) * (j + 0.5) / r
            ww, wh = w / c * 0.42, (h - 2.0) / r * 0.55
            # (W2's round 4: frames, sills, and the lit rooms glowing through drawn curtains behind the glass)
            fb = bmesh.new()
            for dy, dz, sy_, sz_ in ((0, wh / 2, ww + 0.1, 0.06), (0, -wh / 2, ww + 0.1, 0.06), (ww / 2, 0, 0.06, wh), (-ww / 2, 0, 0.06, wh), (0, 0, 0.04, wh)):
                _rbox(fb, (0.08, sy_, sz_), (x + 0.04, cy + dy, cz + dz), 0.0, 1)
            _rbox(fb, (0.16, ww + 0.16, 0.05), (x + 0.08, cy, cz - wh / 2 - 0.05), 0.0, 1)               # the sill
            objs.append(obj(bpy, f'{name}-frame{i}-{j}', fb, frame_m, smooth=False))
            bm = bmesh.new(); _rbox(bm, (0.01, ww, wh), (x + 0.005, cy, cz), 0.0, 1)
            objs.append(obj(bpy, f'{name}-glass{i}-{j}', bm, glass, smooth=False))
            back = bmesh.new(); _rbox(back, (0.02, ww * 1.1, wh * 1.1), (x - 0.35, cy, cz), 0.0, 1)
            if (i, j) in lit:
                m = mat(bpy, f'{name}-lit{i}{j}', '#000000', 1.0, emission=rnd.choice(['#FFB867', '#FFC98A', '#FFAE5C']),
                        strength=p.get('lit_w', 3.0))
                cu = bmesh.new(); frac = rnd.uniform(0.25, 0.45)
                for s_ in (-1, 1):
                    _rbox(cu, (0.01, ww * frac, wh * 0.98), (x - 0.12, cy + s_ * (ww / 2 - ww * frac / 2), cz), 0.0, 1)
                objs.append(obj(bpy, f'{name}-curtain{i}-{j}', cu, curtain_m, smooth=False))
            else:
                m = dark
            objs.append(obj(bpy, f'{name}-room{i}-{j}', back, m, smooth=False))
    return objs


def path_guiding(bpy, name, p, kit):
    """Cycles' path guiding on (the coordinator, 14 Dec: the house's light model at clamp 0 with both caustics; guiding,
    as the speakers' room tested it with the Core, beats the caustic speckle without dropping paths). No geometry."""
    cy = bpy.context.scene.cycles
    cy.use_guiding = True
    cy.use_surface_guiding = True
    cy.use_volume_guiding = False
    cy.guiding_training_samples = int(p.get('training', 128))
    print('PATH_GUIDING on, training', cy.guiding_training_samples)
    return []


def lamp_env(bpy, name, p, kit):
    """Set the lamps lane's switches (`env`, name -> value) in the environment before the family's prop builds, so its
    code builds the live lamp (round 5: the Hemisphere's top A without the lock, cord alone, canopy). No geometry."""
    for k, v in p.get('env', {}).items():
        os.environ[k] = str(v)
    print('LAMP_ENV', ' '.join(f'{k}={v}' for k, v in p.get('env', {}).items()))
    return []


def split_passes(bpy, name, p, kit):
    """For a final in two passes of samples (the 2-hour task limit): store the denoising data (albedo, normal) with the
    raw beauty, write a multilayer EXR, and seed the sampler with `seed`, so Cycles' merge_images can join the passes and
    denoise_animation denoise the joined frame once. No geometry. The engine sets the file format after the build, so
    the format is set again when the render starts."""
    sc = bpy.context.scene
    sc.cycles.seed = int(p.get('seed', 0)); sc.cycles.use_animated_seed = False
    for vl in sc.view_layers:
        vl.cycles.denoising_store_passes = True; vl.use_pass_vector = True   # denoise_animation asks for vectors
        vl.cycles.pass_debug_sample_count = True if hasattr(vl.cycles, 'pass_debug_sample_count') else False

    out = p['ml_out']

    def _save(scene, *a):                  # after the render: every pass, as a multilayer EXR, beside the engine's file
        bpy.app.handlers.render_post.remove(_save)   # once: the mask and swatch renders after it must not overwrite it
        ims = scene.render.image_settings; keep = (ims.media_type, ims.file_format, ims.color_depth)
        ims.media_type = 'MULTI_LAYER_IMAGE'; ims.file_format = 'OPEN_EXR_MULTILAYER'; ims.color_depth = '32'   # Blender 5: multilayer
        bpy.data.images['Render Result'].save_render(out, scene=scene)
        ims.media_type, ims.file_format, ims.color_depth = keep
        print('SPLIT_PASSES saved', out)
    bpy.app.handlers.render_post.append(_save)
    print('SPLIT_PASSES seed', sc.cycles.seed)
    return []


def arm_throw(bpy, name, p, kit):
    """A throw draped over a sofa or armchair's arm (the coordinator, 14 Dec: not a slab): the cloth lies across the
    arm's top from `x_in` to the outer edge, rounds it (radius `r`), and hangs `drop` down the outer side, with soft
    folds that deepen toward the hem, a sag where it leaves the arm, and a hem that is not straight. In the chair's own
    frame (the arm's outer face at x = `x_out`, its top at z = `top`), `length` along y about `y0`; then placed by the
    chair's `position` [x, y, z] and `rotate`. `image` the weave (kilim)."""
    rnd = random.Random(p.get('seed', 9))
    x_in, x_out, top, r = p.get('x_in', 0.33), p.get('x_out', 0.49), p.get('top', 0.60), p.get('r', 0.06)
    drop, L, y0, t = p.get('drop', 0.32), p.get('length', 0.70), p.get('y0', 0.0), p.get('t', 0.006)
    ca = x_out - r                                                      # the round's centre x
    s_top = ca - x_in; s_rnd = math.pi / 2 * (r + t); s_all = s_top + s_rnd + drop
    folds = [(rnd.uniform(2.0, 3.5), rnd.uniform(0, 6.28), rnd.uniform(0.012, 0.022)) for _ in range(3)]
    G = p.get('gather', 0.0)               # (the critic, round 4: the throw lay smooth) soft ridges where it lies on the arm
    gph = [rnd.uniform(0, 6.28) for _ in range(2)]
    def gat(v):
        return G * (0.5 + 0.3 * math.sin(2 * math.pi * 3.2 * v + gph[0]) + 0.2 * math.sin(2 * math.pi * 5.7 * v + gph[1])) ** 2
    def pt(s, v):
        """The cloth's mid-surface at arc length s across, v along (-0.5..0.5)."""
        y = y0 + v * L
        if s <= s_top:
            x, z = x_in + s, top + t / 2
            z += 0.004 * math.sin(math.pi * s / s_top) * math.cos(v * 9)        # a little slack on top
            z += gat(v) * math.sin(math.pi * s / s_top) ** 0.5                   # gathers, standing up off the arm only
            return Vector((x, y, z))
        if s <= s_top + s_rnd:
            a = (s - s_top) / (r + t); rr = r + t / 2 + gat(v)
            return Vector((ca + rr * math.sin(a), y, top - r + rr * math.cos(a)))
        h = s - s_top - s_rnd; u = h / drop
        x = x_out + t / 2
        amp = sum(A * math.sin(f * 2 * math.pi * v + ph) for f, ph, A in folds) * u ** 1.3
        x += abs(amp) + 0.012 * u ** 2                                         # folds stand off the arm, the hem swings out
        sag = 0.035 * u * (1 - (2 * v) ** 2)                                   # the middle sags lower than the corners
        hem = 0.02 * math.sin(v * 11 + 1.3) * u
        return Vector((x, y, top - r - h - sag - hem))
    nu, nv = 60, 48
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    grid = [[bm.verts.new(pt(s_all * i / nu, j / nv - 0.5)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            f = bm.faces.new([grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]])
            for lp, (a_, b_) in zip(f.loops, [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]):
                lp[uvl].uv = (a_ / nu * s_all * 1.6, b_ / nv * L * 1.6)
    if p.get('hem'):                       # (round 7) a rolled hem along the hanging edge, a little heavier than the cloth
        _sweep(bm, [pt(s_all, j / nv - 0.5) + Vector((t * 0.3, 0, 0)) for j in range(nv + 1)], p['hem'], 8)
    if p.get('side', 1) < 0:               # (round 7) over the chair's other arm: the cloth mirrored in x
        bmesh.ops.scale(bm, vec=Vector((-1, 1, 1)), verts=bm.verts[:]); bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if p.get('weave'):                     # (round 7) a heavier wool with its weave: a cached CC0 set, tinted
        folder = os.path.join(CACHE, 'textures', p['weave'])
        _wm = _cmat(bpy, name + '-weave', folder, p['weave'] + '_diff_2k.jpg', 0.92, p['weave'] + '_disp_2k.png', 0.5, p.get('uv', (1.0, 1.0)),
                    tint=p.get('color'), sheen=0.5)
    else:
        _wm = mat(bpy, name + '-wool', p['color'], 0.9, sheen=0.5, noise_bump=0.35) if p.get('color') else None   # editorial: plain wool
    o = obj(bpy, name, bm, _wm or mat(bpy, name + '-weave', image=os.path.join(TEX, p.get('image', 'kilim') + '.jpg'), rough=0.85, sheen=0.4,
                                       noise_bump=0.2))
    sol = o.modifiers.new('cloth', 'SOLIDIFY'); sol.thickness = t; sol.offset = 0.0
    o.matrix_world = Matrix.Translation(Vector(p['position'])) @ Matrix.Rotation(math.radians(p.get('rotate', 0.0)), 4, 'Z')
    return [o]


# ---- the critic's verified list (14 Dec 04:51) ---------------------------------------------------------------
def _sweep(bm, pts, r, sides=12):
    """One continuous tube along a polyline (rings at each point, turned to the averaged direction), so the surface
    and its shading run through the joints (the critic: the chair's arms changed tone at hard lines)."""
    P = [Vector(q) for q in pts]
    rings = []
    for k, q in enumerate(P):
        d = (P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]).normalized()
        up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
        a = d.cross(up).normalized(); b = d.cross(a).normalized()
        rings.append([bm.verts.new(q + r * (math.cos(2 * math.pi * i / sides) * a + math.sin(2 * math.pi * i / sides) * b)) for i in range(sides)])
    for ra, rb in zip(rings, rings[1:]):
        for i in range(sides):
            bm.faces.new([ra[i], ra[(i + 1) % sides], rb[(i + 1) % sides], rb[i]])
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])


def amp(bpy, name, p, kit):
    """An integrated amp with no marks: a dark brushed faceplate on a pale case, two raised knobs with pointer lines,
    a small power LED (a real emitter, a few lumens' worth), four feet with a gap under the case, a lead out the back.
    `position` [x, y, z] the case's foot centre (the front faces -y), `rotate`."""
    W, D, H = p.get('size', [0.32, 0.30, 0.085])
    objs = []
    case = mat(bpy, name + '-case', p.get('color', '#B9B6AE'), 0.35, metal=0.85)
    plate = mat(bpy, name + '-plate', '#2A2928', 0.3, metal=0.8, noise_bump=0.05)
    if p.get('meters'):                     # (round 7, W1-09) a believable amp: a brushed aluminium face
        plate = mat(bpy, name + '-plate', '#C4C0B6', 0.32, metal=1.0, noise_bump=0.08)
    knob_m = mat(bpy, name + '-knob', '#C9C6BE', 0.25, metal=1.0)
    feet_z = 0.012
    bm = bmesh.new(); _rbox(bm, (W, D, H), (0, 0, feet_z + H / 2), 0.004, 2)
    objs.append(obj(bpy, name + '-case', bm, case))
    bm = bmesh.new(); _rbox(bm, (W + 0.006, 0.006, H + 0.004), (0, -D / 2 - 0.003, feet_z + H / 2), 0.002, 1)
    objs.append(obj(bpy, name + '-plate', bm, plate))
    for kx, kr in ((-0.09, 0.022), (0.07, 0.015)):                       # knobs, standing proud, with pointer lines
        bm = bmesh.new(); _lathe(bm, [(kr, 0), (kr, 0.016), (kr * 0.92, 0.02), (0.0, 0.0205)], seg=32)
        bmesh.ops.rotate(bm, verts=bm.verts[:], cent=Vector((0, 0, 0)), matrix=Matrix.Rotation(math.radians(90), 3, 'X'))
        bmesh.ops.translate(bm, vec=Vector((kx, -D / 2 - 0.006, feet_z + H / 2)), verts=bm.verts[:])
        objs.append(obj(bpy, f'{name}-knob{kx:+.2f}', bm, knob_m))
        bm = bmesh.new(); _rbox(bm, (0.002, 0.002, kr * 0.7), (kx, -D / 2 - 0.0265, feet_z + H / 2 + kr * 0.35), 0.0, 1)
        objs.append(obj(bpy, f'{name}-pointer{kx:+.2f}', bm, mat(bpy, f'{name}-pointer{kx:+.2f}', '#1A1918', 0.5), smooth=False))
    if p.get('meters'):                     # two backlit VU meters between the knobs, their needles resting; slots on top
        dark = mat(bpy, name + '-bezel', '#141312', 0.35)
        # (W1 final critic, fix 5: the faces read cold, flat L* 89) a printed scale (make_art.vu_scale), a warm incandescent
        # backlight (~2300 K, so it stays warm under the frame's 3000 K balance) at a quarter of the old strength, a glass front
        face = mat(bpy, name + '-vu', image=os.path.join(TEX, 'vu-scale.jpg'), rough=0.5, emission='#FF9B45', strength=p.get('vu_strength', 0.009))   # (W1 re-preview critic, fix 4: L* 68, b* +15 against 55-65, +25-35) 0.015 -> 0.009   # (W1 checks: 0.045 read L* 78, b* +11; 0.02 L* 67, b* +17)
        # (the coordinator, 01:09) a backlit dial's ink blocks the light: the emission is the printed scale times the warm tint
        nt_ = face.node_tree; bs_ = next(n for n in nt_.nodes if n.type == 'BSDF_PRINCIPLED')
        ti_ = next(n for n in nt_.nodes if n.type == 'TEX_IMAGE')
        mx_m = nt_.nodes.new('ShaderNodeMix'); mx_m.data_type = 'RGBA'; mx_m.blend_type = 'MULTIPLY'; mx_m.inputs['Factor'].default_value = 1.0
        mx_m.inputs['B'].default_value = tuple(p.get('vu_tint', (1.0, 0.45, 0.12))) + (1.0,)   # (fix 4) the amber in the emission colour; was (1.0, 0.24, 0.03)
        nt_.links.new(ti_.outputs['Color'], mx_m.inputs['A']); nt_.links.new(mx_m.outputs['Result'], bs_.inputs['Emission Color'])
        if p.get('vu_card'):                                                    # (W1 check, test a) the printed card itself amber
            mc_ = nt_.nodes.new('ShaderNodeMix'); mc_.data_type = 'RGBA'; mc_.blend_type = 'MULTIPLY'; mc_.inputs['Factor'].default_value = 1.0
            hx_ = p['vu_card'].lstrip('#'); cl_ = [int(hx_[i:i + 2], 16) / 255 for i in (0, 2, 4)]
            lin_ = lambda c: (c / 12.92) if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
            cream_ = [lin_(c / 255) for c in (0xE8, 0xDD, 0xC2)]                 # the printed card's ground (make_art.vu_scale)
            mc_.inputs['B'].default_value = tuple(min(1.0, lin_(c) / g) for c, g in zip(cl_, cream_)) + (1.0,)
            nt_.links.new(ti_.outputs['Color'], mc_.inputs['A']); nt_.links.new(mc_.outputs['Result'], bs_.inputs['Base Color'])
        vglass = mat(bpy, name + '-vuglass', '#FFFFFF', 0.06, transmission=1.0, ior=1.5)
        ndl = mat(bpy, name + '-needle', '#1A1412', 0.4)
        zc = feet_z + H * 0.55
        for mx_ in (-0.040, 0.016):
            bm = bmesh.new(); _rbox(bm, (0.050, 0.003, 0.034), (mx_, -D / 2 - 0.006 - 0.0015, zc), 0.002, 1)
            objs.append(obj(bpy, f'{name}-bezel{mx_:+.3f}', bm, dark, smooth=False))
            bm = bmesh.new(); uvl = bm.loops.layers.uv.verify()               # (fix 5) a UV'd face for the printed scale
            yq = -D / 2 - 0.0092
            vq = [bm.verts.new((mx_ + dx, yq, zc + dz)) for dx, dz in ((-0.022, -0.014), (0.022, -0.014), (0.022, 0.014), (-0.022, 0.014))]
            fq = bm.faces.new(vq)
            for l, uvq in zip(fq.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                l[uvl].uv = uvq
            if fq.normal.y > 0:
                fq.normal_flip()
            objs.append(obj(bpy, f'{name}-vu{mx_:+.3f}', bm, face, smooth=False))
            bm = bmesh.new(); _rbox(bm, (0.0007, 0.0006, 0.022), (0, 0, 0.011), 0.0, 1)
            ang_ = 8.0 if mx_ < 0 else 12.0                 # (01:09) a record playing: near 0 VU (60 % across), left and right apart
            bm.transform(Matrix.Translation(Vector((mx_, -D / 2 - 0.0090 - 0.0006, zc - 0.012))) @ Matrix.Rotation(math.radians(ang_), 4, 'Y'))
            objs.append(obj(bpy, f'{name}-needle{mx_:+.3f}', bm, ndl, smooth=False))
            # the glass 0.3 mm ahead of the needle (its front at -0.0099), seated in a pocket on the bezel: four walls its
            # edges touch, from the bezel's face (-0.009) to a 1 mm lip over the glass's front edge
            gy0, gy1 = -D / 2 - 0.0102, -D / 2 - 0.0108
            bm = bmesh.new(); _rbox(bm, (0.046, gy0 - gy1, 0.030), (mx_, (gy0 + gy1) / 2, zc), 0.0, 1)
            objs.append(obj(bpy, f'{name}-vuglass{mx_:+.3f}', bm, vglass, smooth=False))
            ya, yb_ = -D / 2 - 0.0090, -D / 2 - 0.0112; yl = (ya + yb_) / 2; dl = ya - yb_
            bm = bmesh.new()
            for (cx_, cz_, sx_, sz_) in ((mx_, zc + 0.0155, 0.048, 0.001), (mx_, zc - 0.0155, 0.048, 0.001),
                                         (mx_ + 0.0235, zc, 0.001, 0.030), (mx_ - 0.0235, zc, 0.001, 0.030)):
                _rbox(bm, (sx_, dl, sz_), (cx_, yl, cz_), 0.0, 1)                                   # the pocket's walls
            for (cx_, cz_, sx_, sz_) in ((mx_, zc + 0.0145, 0.046, 0.001), (mx_, zc - 0.0145, 0.046, 0.001),
                                         (mx_ + 0.0225, zc, 0.001, 0.028), (mx_ - 0.0225, zc, 0.001, 0.028)):
                _rbox(bm, (sx_, 0.0004, sz_), (cx_, gy1 - 0.0002, cz_), 0.0, 1)                     # the lip on the glass's front edge
            objs.append(obj(bpy, f'{name}-vulip{mx_:+.3f}', bm, dark, smooth=False))
        bm = bmesh.new()
        for k in range(9):                  # ventilation slots over the output stage
            _rbox(bm, (0.004, 0.11, 0.0006), (0.02 + k * 0.012, 0.04, feet_z + H + 0.0003 + 0.0003), 0.0, 1)
        objs.append(obj(bpy, name + '-vents', bm, dark, smooth=False))
    bm = bmesh.new(); g = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.0025)
    bmesh.ops.translate(bm, vec=Vector((0.125, -D / 2 - 0.006, feet_z + H * 0.72)), verts=g['verts'])
    objs.append(obj(bpy, name + '-led', bm, mat(bpy, name + '-led', '#000000', 0.3, emission='#FFB25A', strength=3.0)))
    fb = bmesh.new()
    for sx in (-1, 1):
        for sy in (-1, 1):
            g = bmesh.ops.create_cone(fb, cap_ends=True, segments=16, radius1=0.014, radius2=0.012, depth=feet_z)
            bmesh.ops.translate(fb, vec=Vector((sx * (W / 2 - 0.03), sy * (D / 2 - 0.03), feet_z / 2)), verts=g['verts'])
    objs.append(obj(bpy, name + '-feet', fb, mat(bpy, name + '-rubber', '#141414', 0.8)))
    cb = bmesh.new()
    _sweep(cb, [(0.08, D / 2 - 0.002, feet_z + 0.03), (0.08, D / 2 + 0.03, feet_z + 0.028), (0.09, D / 2 + 0.06, feet_z + 0.01),
                (0.10, D / 2 + 0.07, 0.0035)], 0.003, 8)           # (the clash audit) lying on the top, not 8 mm into it
    objs.append(obj(bpy, name + '-lead', cb, mat(bpy, name + '-cable', '#151413', 0.5)))
    return _place(objs, tuple(p['position']), p.get('rotate', 0.0))


def pane(bpy, name, p, kit):
    """A real window pane (the critic: the glass reflected nothing): clear float glass, IOR 1.5, `t` thick, in the
    plane x = `x`, from y `y0` to `y1`, z `z0` to `z1`."""
    t = p.get('t', 0.006)
    bm = bmesh.new(); _rbox(bm, (t, p['y1'] - p['y0'], p['z1'] - p['z0']), (p['x'], (p['y0'] + p['y1']) / 2, (p['z0'] + p['z1']) / 2), 0.0, 1)
    return [obj(bpy, name, bm, mat(bpy, name + '-glass', '#FFFFFF', 0.0, transmission=1.0, ior=1.5), smooth=False)]


def floor_finish(bpy, name, p, kit):
    """The worn boards' material, given a real albedo floor and a satin coat (the critic: the floor read 0.000 beside
    lit walls): the base colour is lifted to at least `floor_lin` linear and a thin coat gives the lamps' sheen."""
    for m in bpy.data.materials:
        if p.get('match', 'old_wooden_floor') in m.name and m.use_nodes:
            nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if not b:
                continue
            src = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
            if src:
                mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'LIGHTEN'
                mx.inputs['Factor'].default_value = 1.0
                nt.links.new(src, mx.inputs['A']); mx.inputs['B'].default_value = (*([p.get('floor_lin', 0.09)] * 3), 1)
                mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
                nt.links.new(mx.outputs['Result'], mul.inputs['A']); mul.inputs['B'].default_value = (1.0, 0.86, 0.68, 1)
                nt.links.new(mul.outputs['Result'], b.inputs['Base Color'])
            b.inputs['Coat Weight'].default_value = p.get('coat', 0.35); b.inputs['Coat Roughness'].default_value = p.get('coat_rough', 0.3)
            print('FLOOR_FINISH on', m.name)
    return []


def street_lamp(bpy, name, p, kit):
    """A street lamp outside: a painted post and a lantern head; its lamp (the shot's light) sits in the head.
    `position` [x, y] its foot, `z0` the street's level, `height` the head's."""
    x, y = p['position']; z0 = p.get('z0', 0.0); H = p.get('height', 4.5)
    objs = []
    bm = bmesh.new(); _lathe(bm, [(0.08, 0), (0.07, 0.3), (0.05, 0.35), (0.045, H - 0.3), (0.06, H - 0.25)], seg=16, cap_top=True)
    objs.append(obj(bpy, name + '-post', bm, mat(bpy, name + '-paint', '#1F2420', 0.5, metal=0.6)))
    bm = bmesh.new(); _lathe(bm, [(0.06, H - 0.25), (0.22, H - 0.05), (0.22, H), (0.05, H + 0.12)], seg=24, cap_top=True)
    objs.append(obj(bpy, name + '-hood', bm, mat(bpy, name + '-hood', '#1F2420', 0.5, metal=0.6)))
    bm = bmesh.new(); g = bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.10)
    bmesh.ops.translate(bm, vec=Vector((0, 0, H - 0.14)), verts=g['verts'])
    objs.append(obj(bpy, name + '-globe', bm, mat(bpy, name + '-opal', '#F4EEE4', 0.4, transmission=0.7, sss=0.3)))
    for o in objs:
        o.location += Vector((x, y, z0))
    return objs


def limewash(bpy, name, p, kit):
    """Editorial walls: the wall material's colour given a limewash's depth of tone. A broad cloud (`scale`, over a
    metre or two) and a brushed grain (a noise stretched `stretch` times along the wall's height, the strokes) multiply
    its colour by 1 -+ `cloud` and 1 -+ `brush`. Only the colour: the plaster's bump and relief stay as they are."""
    for m in bpy.data.materials:
        if m.name.split('.')[0] in p.get('materials', ['wall']) and m.use_nodes:
            nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if not b or not b.inputs['Base Color'].links:
                continue
            src = b.inputs['Base Color'].links[0].from_socket
            geo = nt.nodes.new('ShaderNodeNewGeometry')
            def ranged(vec, scale, detail, amt):
                n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
                nt.links.new(vec, n.inputs['Vector'])
                r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = 0.3; r.inputs['From Max'].default_value = 0.7
                r.inputs['To Min'].default_value = 1 - amt; r.inputs['To Max'].default_value = 1 + amt
                nt.links.new(n.outputs['Fac'], r.inputs['Value']); return r.outputs['Result']
            cloud = ranged(geo.outputs['Position'], p.get('scale', 0.35), 4.0, p.get('cloud', 0.09))
            sv = nt.nodes.new('ShaderNodeVectorMath'); sv.operation = 'MULTIPLY'
            sv.inputs[1].default_value = (p.get('stretch', 6.0), p.get('stretch', 6.0), 1.0)      # strokes run up the wall
            nt.links.new(geo.outputs['Position'], sv.inputs[0])
            brush = ranged(sv.outputs['Vector'], p.get('brush_scale', 0.9), 2.0, p.get('brush', 0.04))
            mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
            nt.links.new(cloud, mul.inputs[0]); nt.links.new(brush, mul.inputs[1])
            if p.get('cloud2'):             # (round 7, K1-02) the lime's own clouding in patches of 10-40 cm
                c2 = ranged(geo.outputs['Position'], p.get('scale2', 4.0), 3.0, p['cloud2'])
                m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'
                nt.links.new(mul.outputs[0], m2.inputs[0]); nt.links.new(c2, m2.inputs[1]); mul = m2
            if p.get('relief'):             # (round 7) 0.5-1 mm of relief at 2-10 cm, so raking lamplight shows the trowel
                rn = nt.nodes.new('ShaderNodeTexNoise'); rn.inputs['Scale'].default_value = p.get('relief_scale', 14.0)
                rn.inputs['Detail'].default_value = 4.0; rn.inputs['Roughness'].default_value = 0.55
                nt.links.new(geo.outputs['Position'], rn.inputs['Vector'])
                bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0; bp.inputs['Distance'].default_value = p['relief']
                nt.links.new(rn.outputs['Fac'], bp.inputs['Height'])
                if b.inputs['Normal'].links:
                    nt.links.new(b.inputs['Normal'].links[0].from_socket, bp.inputs['Normal'])
                nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
            comb = nt.nodes.new('ShaderNodeCombineColor')
            for ch in ('Red', 'Green', 'Blue'):
                nt.links.new(mul.outputs[0], comb.inputs[ch])
            ins = [x for x in mx.inputs if x.type == 'RGBA']
            nt.links.new(src, ins[0]); nt.links.new(comb.outputs['Color'], ins[1])
            nt.links.new([x for x in mx.outputs if x.type == 'RGBA'][0], b.inputs['Base Color'])
            print('LIMEWASH on', m.name)
    return []


# ---- editorial pieces (15 Dec: the owner, "architectural digest"; the coordinator's picks, anchor A) ------------
CACHE = os.path.join(ROOT, 'studio', 'assets', 'cache')


def _cmat(bpy, name, folder, color_file, rough=0.6, bump_file=None, bump=0.2, uv=(1, 1), tint=None, coat=0.0, sheen=0.0):
    """A material from a cached CC0 texture set (its colour map, optionally tinted, and a bump from a height map)."""
    m = mat(bpy, name, '#808080', rough, image=os.path.join(folder, color_file),
            bump_img=os.path.join(folder, bump_file) if bump_file else None, bump=bump, uv_scale=uv, coat=coat, sheen=sheen)
    if tint:
        nt = m.node_tree; b = nt.nodes['Principled BSDF']; src = b.inputs['Base Color'].links[0].from_socket
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        ins = [x for x in mx.inputs if x.type == 'RGBA']; nt.links.new(src, ins[0]); ins[1].default_value = (*_lin(tint), 1)
        nt.links.new([x for x in mx.outputs if x.type == 'RGBA'][0], b.inputs['Base Color'])
    return m


def boucle_sofa(bpy, name, p, kit):
    """A low, generous modular sofa in cream boucle (A): `n` armless seat modules on a soft plinth, each a rounded seat
    block and a rounded low back, all big radii; `w` x `d`, the seat's top `seat`, the back's top `back`, `back_d` deep.
    `position` [x, y] its footprint's centre, `rotate` (0 faces -y), `z` the floor under it. The seats sag a little,
    one more than the others (sat in)."""
    rnd = random.Random(p.get('seed', 5))
    W, D = p.get('w', 2.3), p.get('d', 0.98); n = p.get('n', 3); base = p.get('base', 0.16)
    st, bt, bd = p.get('seat', 0.38), p.get('back', 0.68), p.get('back_d', 0.25); g = 0.012
    tex = os.path.join(CACHE, 'textures', 'wool_boucle')
    # the cached set's colour map is a plaid: only its height map (the boucle's loops) is used, on a plain cream
    fab = mat(bpy, name + '-boucle', p.get('color', '#E3D8C6'), 0.95, bump_img=os.path.join(tex, 'wool_boucle_disp_2k.png'), bump=0.7,
              uv_scale=(4.0, 4.0), sheen=0.45)
    linen = p.get('fabric') == 'linen'
    if linen:                                  # (W2 critic 17 Dec, fix 1: boucle read as cottage cheese, a speckle print at 1600)
        fab = _linen(bpy, name + '-linen', p.get('color', '#E3D8C6'))
    else:
        _boucle_nubs(fab)
    v2 = p.get('v2', False) and not linen                    # (W2 final critic 19:03, blocker 2: still foam) displaced nubs, sheen, crowns, a dent
    if v2:
        bs_ = next(n_ for n_ in fab.node_tree.nodes if n_.type == 'BSDF_PRINCIPLED')
        bs_.inputs['Sheen Weight'].default_value = 0.9; bs_.inputs['Sheen Roughness'].default_value = 0.55
        _albedo_loops(fab, p.get('loops', [0.012, 0.80]))     # the loops' shaded crevices in the albedo, which the denoiser keeps
    objs = []
    bm = bmesh.new(); _rbox(bm, (W, D, base), (0, 0, base / 2), 0.05, 4); _box_uv(bm, 1.0)
    objs.append(obj(bpy, name + '-plinth', bm, fab))
    mw = W / n
    for k in range(n):
        cx = -W / 2 + mw * (k + 0.5)
        bm = bmesh.new(); sd = D - bd - g
        _rbox(bm, (mw - g, sd, st - base), (cx, -D / 2 + sd / 2, base + (st - base) / 2), 0.07, 5)
        sag = 0.012 + (0.012 if k == p.get('sat', 1) else 0.0) * rnd.uniform(0.8, 1.2)
        if v2 or linen:                                      # rows enough for the crown and the dent
            bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if (e.verts[0].co - e.verts[1].co).length > 0.05], cuts=10, use_grid_fill=True)
        crown = rnd.uniform(-0.008, 0.010) if (v2 or linen) else 0.0   # (v2) each module's crown a little different
        dx_, dy_ = rnd.uniform(-0.12, 0.12), rnd.uniform(-0.05, 0.05)
        for v in bm.verts:                                   # a soft dip in the seat's top, deepest at its middle
            if v.co.z > st - 0.03:
                u = (v.co.x - cx) / (mw / 2); q = (v.co.y + D / 2 - sd / 2) / (sd / 2)
                bell = max(0.0, 1 - u * u) * max(0.0, 1 - q * q)
                v.co.z -= sag * bell - crown * bell
                if (v2 or linen) and k == p.get('sat', 1):   # one sitting dent, off centre toward the front
                    r2 = ((v.co.x - cx - dx_) ** 2 + (v.co.y - (-D / 2 + sd * 0.42 + dy_)) ** 2) / 0.16 ** 2
                    v.co.z -= 0.022 * math.exp(-r2)
        _box_uv(bm, 1.0); objs.append(obj(bpy, f'{name}-seat{k}', bm, fab))
        bm = bmesh.new()
        _rbox(bm, (mw - g, bd, bt - base), (cx, D / 2 - bd / 2, base + (bt - base) / 2), 0.08, 5)
        _box_uv(bm, 1.0); objs.append(obj(bpy, f'{name}-back{k}', bm, fab))
        # (W2 final critic, fix 3) a welt along each seat's front and sides and along each back's top, on the bevel's crest
        bm = bmesh.new(); uvl = bm.loops.layers.uv.verify(); rw = 0.006
        def crest(r_):                                        # the point of a rounded edge 45 deg round its radius
            return r_ * (1 - math.sqrt(0.5))
        hx = (mw - g) / 2; c7 = crest(0.07); y0s = -D / 2; y1s = -D / 2 + sd
        zt = st - c7 - 0.002
        _tube_uv(bm, uvl, [(cx - hx + c7, y0s + c7 - 0.001, zt), (cx + hx - c7, y0s + c7 - 0.001, zt)], rw, (0, 0, 1), sides=8)
        for sx_ in (-1, 1):
            _tube_uv(bm, uvl, [(cx + sx_ * (hx - c7 + 0.001), y0s + c7, zt), (cx + sx_ * (hx - c7 + 0.001), y1s - 0.02, zt)], rw, (0, 0, 1), sides=8)
        c8 = crest(0.08)
        _tube_uv(bm, uvl, [(cx - hx + c8, D / 2 - bd + c8 - 0.001, bt - c8), (cx + hx - c8, D / 2 - bd + c8 - 0.001, bt - c8)], rw, (0, 0, 1), sides=8)
        objs.append(obj(bpy, f'{name}-welt{k}', bm, fab))
    if v2 and p.get('nub', True):        # (masks: nub null skips the 6 mm relief, the mask step's memory)
        _boucle_displace(bpy, name, [o for o in objs if '-welt' not in o.name and '-plinth' not in o.name], (p.get('nub') if isinstance(p.get('nub'), list) else [0.018, 0.0035, 0.008, 0.0015]))
    return _place(objs, (p['position'][0], p['position'][1], p.get('z', 0.0)), p.get('rotate', 0.0))


def _linen(bpy, name, color):
    """(W2 critic 17 Dec) natural oatmeal linen: a fine weave as bump only (the cached rough_linen height, fine scale),
    slub streaks along the weft in the albedo (stretched noise, 2-15 cm long, 1-3 mm wide, +-3.5 %), a soft dry sheen."""
    tex = os.path.join(CACHE, 'textures', 'rough_linen')
    disp = next((os.path.join(tex, f_) for f_ in sorted(os.listdir(tex)) if 'disp' in f_ and f_.endswith('.png')), None) if os.path.isdir(tex) else None
    m = mat(bpy, name, color, 0.86, bump_img=disp, bump=0.35, uv_scale=(9.0, 9.0), sheen=0.3) if disp else mat(bpy, name, color, 0.86, noise_bump=0.2, sheen=0.3)
    nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Sheen Roughness'].default_value = 0.5
    base = tuple(bs.inputs['Base Color'].default_value)
    tc = nt.nodes.new('ShaderNodeTexCoord'); vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY'
    vm.inputs[1].default_value = (12.0, 450.0, 450.0)                  # weft along the object's x: streaks long in x, thin across
    nt.links.new(tc.outputs['Object'], vm.inputs[0])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 3.0
    nt.links.new(vm.outputs['Vector'], nz.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.30; mr.inputs['From Max'].default_value = 0.70
    mr.inputs['To Min'].default_value = 0.965; mr.inputs['To Max'].default_value = 1.035; mr.clamp = True
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    ins = [x for x in mx.inputs if x.type == 'RGBA']; ins[0].default_value = base
    cc = nt.nodes.new('ShaderNodeCombineColor')
    for ch in ('Red', 'Green', 'Blue'):
        nt.links.new(mr.outputs['Result'], cc.inputs[ch])
    nt.links.new(cc.outputs['Color'], ins[1])
    if bs.inputs['Base Color'].links:
        nt.links.new(bs.inputs['Base Color'].links[0].from_socket, ins[0])
    nt.links.new([x for x in mx.outputs if x.type == 'RGBA'][0], bs.inputs['Base Color'])
    return m


def _albedo_loops(m, lp):
    """(v3) boucle reads at 960 only if its loops survive the denoiser, which keeps albedo detail: the base colour darkened
    in the crevices between `lp`[0]-sized loops (Voronoi, distance to edge, global coords) down to `lp`[1] of itself."""
    nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    base = tuple(bs.inputs['Base Color'].default_value)
    tc = nt.nodes.new('ShaderNodeTexCoord'); vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'
    vo.inputs['Scale'].default_value = 1.0 / lp[0]; nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.5 / lp[0]; nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.25
    mr.inputs['To Min'].default_value = lp[1]; mr.inputs['To Max'].default_value = 1.0
    nt.links.new(vo.outputs['Distance'], mr.inputs['Value'])
    m2 = nt.nodes.new('ShaderNodeMapRange'); m2.inputs['To Min'].default_value = 0.93; m2.inputs['To Max'].default_value = 1.04
    nt.links.new(nz.outputs['Fac'], m2.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; nt.links.new(mr.outputs['Result'], mul.inputs[0]); nt.links.new(m2.outputs['Result'], mul.inputs[1])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    ins = [x for x in mx.inputs if x.type == 'RGBA']; ins[0].default_value = base
    cc = nt.nodes.new('ShaderNodeCombineColor')
    for ch in ('Red', 'Green', 'Blue'):
        nt.links.new(mul.outputs[0], cc.inputs[ch])
    nt.links.new(cc.outputs['Color'], ins[1])
    if bs.inputs['Base Color'].links:
        nt.links.new(bs.inputs['Base Color'].links[0].from_socket, ins[0])
    nt.links.new([x for x in mx.outputs if x.type == 'RGBA'][0], bs.inputs['Base Color'])


def _boucle_displace(bpy, name, objs, nub):
    """(v2) real boucle relief: a simple subdivision down to about 6 mm, then nubs clustered 1.5-2.5 cm (Voronoi, `nub`[0]
    cells, `nub`[1] high) over 6-10 mm loops (clouds, `nub`[2], `nub`[3] high), displaced about the surface (mid 0.5)."""
    tv = bpy.data.textures.new(name + '-nubs', 'VORONOI'); tv.noise_scale = nub[0]; tv.distance_metric = 'DISTANCE'
    tv.weight_1 = 1.0; tv.weight_2 = 0.0; tv.noise_intensity = 1.0
    tc = bpy.data.textures.new(name + '-loops', 'CLOUDS'); tc.noise_scale = nub[2]; tc.noise_depth = 2; tc.noise_basis = 'BLENDER_ORIGINAL'
    for o in objs:
        me = o.data
        mx = max(((me.vertices[e.vertices[0]].co - me.vertices[e.vertices[1]].co).length for e in me.edges), default=0.01)
        lv = max(0, min(6, math.ceil(math.log2(max(mx, 1e-3) / 0.006))))
        if lv:
            sm = o.modifiers.new('fine', 'SUBSURF'); sm.subdivision_type = 'SIMPLE'; sm.levels = lv; sm.render_levels = lv
        for tex, st_ in ((tv, nub[1]), (tc, nub[3])):
            dm = o.modifiers.new('boucle', 'DISPLACE'); dm.texture = tex; dm.texture_coords = 'GLOBAL'; dm.strength = st_; dm.mid_level = 0.5


def oak_lounge(bpy, name, p, kit):
    """A low, heavy-limbed lounge chair (unnamed, built here): two solid-oak side frames of thick rounded members (a
    front leg rising into the arm, the arm running back, a raked back leg), joined by rails; a worn cognac leather sling
    hung from the front rail to the top back rail, sagging, with a loose leather back pad. 0 faces -y."""
    wood = mat(bpy, name + '-oak', p.get('wood', '#9A6C42'), 0.5, coat=0.15, noise_bump=0.15)
    lth = mat(bpy, name + '-leather', p.get('leather', '#8A4B26'), 0.42, coat=0.12, noise_bump=0.35)
    hw = p.get('w', 0.66) / 2 - 0.03; r = 0.03
    bm = bmesh.new()
    def curve(pts, n=6):
        P = [Vector(q) for q in pts]; out = []
        for k in range(len(P) - 1):
            p0, p1, p2, p3 = P[max(k - 1, 0)], P[k], P[k + 1], P[min(k + 2, len(P) - 1)]
            for i in range(n):
                s_ = i / n
                out.append(0.5 * ((2 * p1) + (-p0 + p2) * s_ + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s_ * s_ + (-p0 + 3 * p1 - 3 * p2 + p3) * s_ ** 3))
        out.append(P[-1]); return out
    for sx in (-1, 1):
        x = sx * hw
        _sweep(bm, curve([(x, -0.30, r), (x, -0.30, 0.30), (x, -0.27, 0.50), (x, -0.10, 0.53), (x, 0.12, 0.52), (x, 0.24, 0.40)]), r)
        _sweep(bm, curve([(x, 0.33, r), (x, 0.26, 0.30), (x, 0.20, 0.62), (x, 0.17, 0.74)]), r * 0.9)
    for (y, z, rr) in ((-0.28, 0.30, 0.022), (0.27, 0.13, 0.018), (0.18, 0.70, 0.022)):   # front, low back, top back rails
        _sweep(bm, [(-hw, y, z), (hw, y, z)], rr)
    objs = [obj(bpy, name + '-frame', bm, wood)]
    # the sling: across the width (inside the frames), a strip from the front rail sagging to the back's top rail
    prof = curve([(-0.28, 0.326), (-0.16, 0.25), (0.02, 0.21), (0.12, 0.26), (0.17, 0.45), (0.18, 0.70)], 8)
    bm = bmesh.new(); sw = hw - r - 0.008; t = 0.006
    rows = []
    for i, (y, z) in enumerate(prof):                        # 6 mm thick along the sling's own normal (sitter's side up/front)
        a_, b_ = prof[max(i - 1, 0)], prof[min(i + 1, len(prof) - 1)]
        ty, tz = b_[0] - a_[0], b_[1] - a_[1]; L = math.hypot(ty, tz); ny, nz = -tz / L, ty / L
        up = [(y + ny * t / 2, z + nz * t / 2), (y - ny * t / 2, z - nz * t / 2)]
        rows.append([bm.verts.new((xx, up[0][0], up[0][1])) for xx in (-sw, sw)] + [bm.verts.new((xx, up[1][0], up[1][1])) for xx in (sw, -sw)])
    for a, b_ in zip(rows, rows[1:]):
        for k in range(4):
            bm.faces.new([a[k], a[(k + 1) % 4], b_[(k + 1) % 4], b_[k]])
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    objs.append(obj(bpy, name + '-sling', bm, lth))
    # the loose back pad lying on the sling's back (which leans back about 8 degrees), 2 mm off it
    bm = bmesh.new(); _rbox(bm, (2 * sw - 0.03, 0.07, 0.30), (0, 0, 0), 0.03, 3)
    bm.transform(Matrix.Translation(Vector((0, 0.133, 0.52))) @ Matrix.Rotation(math.radians(-8), 4, 'X'))
    objs.append(obj(bpy, name + '-pad', bm, lth))
    return _place(objs, (p['position'][0], p['position'][1], p.get('z', 0.0)), p.get('rotate', 0.0))


def slab_table(bpy, name, p, kit):
    """A solid stone block table (travertine, honed): `size` [w, d, h], soft edges `r`, `position` [x, y], `rotate`,
    `z` the floor under it; the CC0 travertine set from ambientCG (its colour and normal; pores in the colour)."""
    w, d, h = p.get('size', [1.10, 0.62, 0.34])
    folder = os.path.join(CACHE, 'ambientcg', 'Travertine001_2K')
    m = _cmat(bpy, name + '-travertine', folder, 'Travertine001_2K-JPG_Color.jpg', 0.55, 'Travertine001_2K-JPG_Displacement.jpg', 0.25, (1.2, 1.2),
              tint=p.get('tint', '#F2E9DA'))
    # the set is vein-cut (strong bands, which read as wood at this size): mixed 60 % toward a pale cream, so it reads as
    # the pale cross-cut stone of the references, its bands faint and its pores (in the bump) kept
    nt = m.node_tree; bsdf = nt.nodes['Principled BSDF']; src = bsdf.inputs['Base Color'].links[0].from_socket
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'; mx.inputs['Factor'].default_value = p.get('flat', 0.6)
    ins = [x for x in mx.inputs if x.type == 'RGBA']; nt.links.new(src, ins[0]); ins[1].default_value = (*_lin(p.get('cream', '#E4D9C4')), 1)
    nt.links.new([x for x in mx.outputs if x.type == 'RGBA'][0], bsdf.inputs['Base Color'])
    bm = bmesh.new(); _rbox(bm, (w, d, h), (0, 0, h / 2), p.get('r', 0.02), 3); _box_uv(bm, 0.8)
    return _place([obj(bpy, name, bm, m)], (p['position'][0], p['position'][1], p.get('z', 0.0)), p.get('rotate', 0.0))


def stretched_canvas(bpy, name, p, kit):
    """A large painting on a stretched canvas (35 mm deep, its wrapped sides the raw canvas) floating in a thin oak tray
    frame (an 8 mm shadow gap); hung on a wall: `position` the back's centre on the wall face, `rotate` z (0 faces -y),
    `size` [w, h] the canvas, `image` (rooms3/tex)."""
    W, H = p['size']; cd, gap, ft, fd = 0.035, 0.008, 0.012, 0.045
    objs = []
    bm = bmesh.new(); uv = bm.loops.layers.uv.verify()
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r['verts']:
        v.co = Vector((v.co.x * W, (v.co.y - 0.5) * cd, v.co.z * H))
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = (l.vert.co.x / W + 0.5, l.vert.co.z / H + 0.5)
        f.material_index = 0 if f.normal.y < -0.9 else 1
    img = os.path.join(TEX, p['image'] + '.jpg')
    bimg = os.path.join(TEX, p['bump']) if p.get('bump') else None        # (16:22) the painting's own impasto (make_art.py)
    objs.append(obj(bpy, name + '-canvas', bm, [mat(bpy, name + '-paint', image=img, rough=p.get('rough', 0.75), bump_img=bimg,
                                                    bump=p.get('bump_s', 0.6), noise_bump=0.0 if bimg else 0.08),
                                               mat(bpy, name + '-raw', '#D8CCB6', 0.9, noise_bump=0.2)], smooth=False))
    fm = mat(bpy, name + '-tray', p.get('frame', '#A07A50'), 0.5, coat=0.1, noise_bump=0.1)
    bm = bmesh.new(); ow, oh = W + 2 * gap + 2 * ft, H + 2 * gap + 2 * ft
    for (cx, cz, sx, sz) in ((0, oh / 2 - ft / 2, ow, ft), (0, -oh / 2 + ft / 2, ow, ft), (ow / 2 - ft / 2, 0, ft, oh - 2 * ft), (-ow / 2 + ft / 2, 0, ft, oh - 2 * ft)):
        _rbox(bm, (sx, fd, sz), (cx, -fd / 2 - 0.001, cz), 0.0015, 1)
    _rbox(bm, (W + 2 * gap, 0.006, H + 2 * gap), (0, -0.001 - 0.003, 0), 0.0, 1)        # the tray's back, the canvas on it
    objs.append(obj(bpy, name + '-tray', bm, fm, smooth=False))
    objs[0].location.y -= 0.007
    M = Matrix.Translation(Vector(p['position'])) @ Matrix.Rotation(math.radians(p.get('rotate', 0.0)), 4, 'Z')
    for o in objs:
        o.matrix_world = M @ o.matrix_world
    return objs


def stone_planter(bpy, name, p, kit):
    """A matte stone planter (a slightly tapered cylinder, `r_top`, `r_bot`, `h`, walls 25 mm) with its soil 30 mm below
    the rim; the CC0 concrete set from ambientCG, tinted warm. `position` [x, y, z] its foot."""
    rt, rb, h = p.get('r_top', 0.24), p.get('r_bot', 0.20), p.get('h', 0.46); wt = p.get('wall', 0.025)
    folder = os.path.join(CACHE, 'ambientcg', 'Concrete044A_2K')
    col = next((f for f in os.listdir(folder) if f.endswith('_Color.jpg')), None)
    if p.get('glaze'):                      # (round 7) a glazed stoneware: the colour pooling darker, a gloss coat over a fine bump
        m = mat(bpy, name + '-glaze', p['glaze'], 0.3, coat=0.8, noise_bump=0.12)
    else:
        m = _cmat(bpy, name + '-stone', folder, col, 0.85, None, 0.0, (1.5, 1.5), tint=p.get('tint', '#CFC3B0')) if col else mat(bpy, name + '-stone', '#B9AE9C', 0.85, noise_bump=0.3)
    bm = bmesh.new()
    _lathe(bm, [(0.0, 0.0), (rb, 0.0), (rb + 0.004, 0.006), (rt, h - 0.004), (rt - 0.003, h), (rt - wt, h), (rt - wt - 0.002, h - 0.03)], seg=64,
           uv=(4.0, 1.0))
    objs = [obj(bpy, name, bm, m)]
    bm = bmesh.new(); _lathe(bm, [(0.0, h - 0.03), (rt - wt - 0.002, h - 0.03)], seg=64)
    objs.append(obj(bpy, name + '-soil', bm, mat(bpy, name + '-soil', '#2A2018', 0.95, noise_bump=0.4)))
    for o in objs:
        o.location += Vector(p['position'])
    return objs


def bowl(bpy, name, p, kit):
    """A stoneware bowl, thrown: `r`, `h`, a speckled matte glaze outside and in. `position` [x, y, z] its foot."""
    r, h = p.get('r', 0.11), p.get('h', 0.07); t = 0.006
    bm = bmesh.new()
    _lathe(bm, [(0.0, 0.0), (r * 0.42, 0.0), (r * 0.45, 0.008), (r * 0.80, h * 0.45), (r, h), (r - t, h), (r * 0.78 - t, h * 0.48), (r * 0.40, 0.008 + t), (0.0, 0.008 + t)], seg=64)
    o = obj(bpy, name, bm, mat(bpy, name + '-glaze', p.get('color', '#CFC6B4'), 0.55, noise_bump=0.25, coat=0.2))
    o.location = Vector(p['position']); return [o]


def art_books(bpy, name, p, kit):
    """A stack of `count` large art books (cloth covers in muted colours, no titles), each turned and shifted a little,
    the page block inset 3 mm and cream. `position` [x, y, z] the stack's foot, `rotate` z."""
    rnd = random.Random(p.get('seed', 7)); z = 0.0; objs = []
    cols = p.get('colors', ['#3F4A44', '#8C7B62', '#B9AE98', '#5A4636', '#2E3440', '#A4876A', '#6E6A5E', '#C9BBA2'])
    for k in range(p.get('count', 3)):
        w, d, t = rnd.uniform(0.25, 0.33), rnd.uniform(0.21, 0.27), rnd.uniform(0.022, 0.042)
        w, d, t = p.get('w', w), p.get('d', d), p.get('t', t)     # (7b) a given format
        bk_ = (p.get('books') or [{}] * 99)[k]               # (W2 final critic, fix 6) each book its own: w, d, t, color, pages, band, rz
        w, d, t = bk_.get('w', w), bk_.get('d', d), bk_.get('t', t)
        if k and not p.get('books'):                         # each a little smaller than the one under it, mostly
            w, d = min(w, pw + 0.01), min(d, pd + 0.01)
        bt = 0.0025                                          # boards and a spine in cloth, the page block 3 mm inside
        bm = bmesh.new()
        _rbox(bm, (w, d, bt), (0, 0, bt / 2), 0.0008, 1); _rbox(bm, (w, d, bt), (0, 0, t - bt / 2), 0.0008, 1)
        _rbox(bm, (0.004, d, t - 2 * bt + 0.0004), (-w / 2 + 0.002, 0, t / 2), 0.0, 1)
        cc_ = rnd.choice(cols); cm = mat(bpy, f'{name}-cloth{k}', bk_.get('color', cc_), 0.8, noise_bump=0.25)
        o = obj(bpy, f'{name}-{k}', bm, cm, smooth=False)
        bm2 = bmesh.new(); _rbox(bm2, (w - 0.004 - 0.003, d - 0.006, t - 2 * bt - 0.0004), (-w / 2 + 0.004 + (w - 0.007) / 2, 0.0, t / 2), 0.0, 1)
        pg_ = bk_.get('pages', '#EAE2D2'); pm_ = mat(bpy, f'{name}-pages{k}', pg_, 0.35 if bk_.get('gilt') else 0.85, metal=0.8 if bk_.get('gilt') else 0.0)
        o2 = obj(bpy, f'{name}-pages{k}', bm2, pm_, smooth=False)
        parts_ = [o, o2]
        if bk_.get('band'):                                  # a printed band round the spine, no words (the house rule)
            bm3 = bmesh.new(); _rbox(bm3, (0.0006, d * 0.98, t * 0.32), (-w / 2 - 0.0003, 0.0, t * 0.5), 0.0, 1)
            parts_.append(obj(bpy, f'{name}-band{k}', bm3, mat(bpy, f'{name}-band{k}', bk_['band'], 0.6), smooth=False))
        a = math.radians(p.get('rotate', 0.0) + bk_.get('rz', 0.0) + rnd.uniform(-5, 5)); dx, dy = rnd.uniform(-0.01, 0.01), rnd.uniform(-0.01, 0.01)
        for q in parts_:
            q.matrix_world = Matrix.Translation(Vector(p['position']) + Vector((dx, dy, z))) @ Matrix.Rotation(a, 4, 'Z') @ q.matrix_world
        objs += parts_; z += t + 0.0004; pw, pd = w, d
    return objs


def drum_table(bpy, name, p, kit):
    """A small drum side table in oxblood lacquer (the corner's references): a cylinder `r` x `h` with softly rounded
    top and foot edges and a 15 mm shadow recess at the foot. `position` [x, y, z] its foot."""
    r, h = p.get('r', 0.22), p.get('h', 0.52); e = 0.008
    prof = [(0.0, 0.0), (r - 0.02, 0.0), (r - 0.02, 0.015), (r - e, 0.015), (r, 0.015 + e), (r, h - e), (r - e * 0.3, h - e * 0.3), (r - e, h), (0.0, h)]
    bm = bmesh.new(); _lathe(bm, prof, seg=96)
    m = mat(bpy, name + '-lacquer', p.get('color', '#4A1D18'), 0.28, coat=0.7)
    o = obj(bpy, name, bm, m); o.location = Vector(p['position']); return [o]


# ---- round 7 (the coordinator, 15 Dec 12:19: the critic's W1/K1 list) -------------------------------------------
def _tube_uv(bm, uvl, pts, r, side, sides=16, tile=0.6):
    """A tube along a planar polyline whose rings keep one fixed `side` axis (no twist), UV'd with u along its length and
    v round it, both in metres / `tile`, so a veneer's grain runs along the member."""
    P = [Vector(q) for q in pts]; S = Vector(side).normalized()
    s = [0.0]
    for a, b in zip(P, P[1:]):
        s.append(s[-1] + (b - a).length)
    rings = []
    for k, q in enumerate(P):
        d = (P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]).normalized()
        a = (S - d * S.dot(d)).normalized(); b = d.cross(a)
        rings.append([bm.verts.new(q + r * (math.cos(2 * math.pi * i / sides) * a + math.sin(2 * math.pi * i / sides) * b)) for i in range(sides)])
    for k, (ra, rb) in enumerate(zip(rings, rings[1:])):
        for i in range(sides):
            f = bm.faces.new([ra[i], ra[(i + 1) % sides], rb[(i + 1) % sides], rb[i]])
            for lp, (kk, ii) in zip(f.loops, [(k, i), (k, i + 1), (k + 1, i + 1), (k + 1, i)]):
                lp[uvl].uv = (s[kk] / tile, ii / sides * 2 * math.pi * r / tile)
    for ring, rev in ((rings[0], True), (rings[-1], False)):
        f = bm.faces.new(ring[::-1] if rev else ring)
        for lp in f.loops:
            lp[uvl].uv = (0.0, 0.0)


def _fillet(p0, c, p1, R, n=14):
    """The polyline p0 -> c -> p1 with its corner at c rounded at a constant radius R (a steam-bent member)."""
    p0, c, p1 = Vector(p0), Vector(c), Vector(p1)
    u0 = (p0 - c).normalized(); u1 = (p1 - c).normalized()
    half = u0.angle(u1) / 2; d = R / math.tan(half)
    t0, t1 = c + u0 * d, c + u1 * d
    bis = (u0 + u1).normalized(); ctr = c + bis * (R / math.sin(half))
    a0, a1 = (t0 - ctr).normalized(), (t1 - ctr).normalized()
    out = [p0]
    for i in range(n + 1):
        f = i / n; v = (a0 * math.sin((1 - f) * (math.pi - 2 * half)) + a1 * math.sin(f * (math.pi - 2 * half))) / math.sin(math.pi - 2 * half)
        out.append(ctr + v.normalized() * R)
    out.append(p1)
    return out


def _leather(bpy, name, color, rough=0.45):
    """Aniline leather: its colour a little uneven, a fine pebble grain (a Voronoi bump about 1.5 mm across) under a thin coat."""
    m = mat(bpy, name, color, rough, coat=0.12)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 650.0; nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    ns = nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 18.0; nt.links.new(tc.outputs['Object'], ns.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.0006
    nt.links.new(vo.outputs['Distance'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.9; mr.inputs['To Max'].default_value = 1.08
    nt.links.new(ns.outputs['Fac'], mr.inputs['Value'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    cc = nt.nodes.new('ShaderNodeCombineColor')
    for ch in ('Red', 'Green', 'Blue'):
        nt.links.new(mr.outputs['Result'], cc.inputs[ch])
    ins = [x for x in mx.inputs if x.type == 'RGBA']; ins[0].default_value = (*_lin(color), 1); nt.links.new(cc.outputs['Color'], ins[1])
    nt.links.new([x for x in mx.outputs if x.type == 'RGBA'][0], b.inputs['Base Color'])
    return m


def oak_lounge2(bpy, name, p, kit):
    """The oak sling chair rebuilt (round 7, the critic K1-01, a blocker; W1-12): each side frame one steam-bent member,
    the front leg rising into the arm round a constant 10 cm radius, the arm running level back into the raked back
    leg at a visible joint; solid oak with its grain along every member (a veneer scan, tinted to oak, laid by UVs along
    the length); rails between the frames. The sling: aniline leather with a pebble grain, 6 mm, wrapped round the front
    rail and the top back rail, drooping a few millimetres between the frames, with stretch creases where it wraps; a
    loose leather pad on its back. Same footprint and arm as oak_lounge (arm top 0.56, outer face at x 0.33). 0 faces -y."""
    rnd = random.Random(p.get('seed', 4))
    folder = os.path.join(CACHE, 'textures', 'american_walnut_veneer')
    oak = _cmat(bpy, name + '-oak', folder, 'american_walnut_veneer_diff_2k.jpg', 0.45, 'american_walnut_veneer_disp_2k.png', 0.15,
                (1.0, 1.0), tint=p.get('wood', '#E2B887'), coat=0.12)
    lth = _leather(bpy, name + '-leather', p.get('leather', '#8A4B26'))
    hw = p.get('w', 0.66) / 2 - 0.03; r = 0.03; AZ = 0.53
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    yb_at = lambda z: 0.33 - 0.16 * (z / 0.74)                   # the raked back leg's centre line
    for sx in (-1, 1):
        x = sx * hw
        # (the rests-on audit) the front leg's end cut flat on the floor (the old chair's legs stopped 3 cm short of it)
        _tube_uv(bm, uvl, _fillet((x, -0.30, 0.0), (x, -0.30, AZ), (x, yb_at(AZ), AZ), 0.10), r, (1, 0, 0))   # leg, bend, arm
        zb = 0.95 * r * math.sin(math.atan2(0.16, 0.74)) + 0.0001                                    # its tilted end's low edge on the floor
        nv0 = len(bm.verts)
        _tube_uv(bm, uvl, [(x, yb_at(zb), zb), (x, 0.17, 0.74)], r * 0.95, (1, 0, 0))                     # the back leg
        bm.verts.ensure_lookup_table()
        for v in bm.verts[nv0:nv0 + 16]:                                                             # its foot cut level
            v.co.z = 0.0
    for (y, z, rr) in ((-0.30, 0.30, 0.022), (yb_at(0.13), 0.13, 0.018), (yb_at(0.70), 0.70, 0.022)):     # front, low back, top back rails
        _tube_uv(bm, uvl, [(-hw, y, z), (hw, y, z)], rr, (0, 0, 1))
    objs = [obj(bpy, name + '-frame', bm, oak)]
    # the sling's mid-surface profile in (y, z): wrapped over the front rail, sagging to the seat, up and over the top rail
    t = 0.006; cl = 0.002
    F, rf = (-0.30, 0.30), 0.022 + t / 2 + cl
    T, rt = (yb_at(0.70), 0.70), 0.022 + t / 2 + cl
    wrapF = [(F[0] + rf * math.cos(math.radians(a)), F[1] + rf * math.sin(math.radians(a))) for a in range(215, 59, -12)]
    wrapT = [(T[0] + rt * math.cos(math.radians(a)), T[1] + rt * math.sin(math.radians(a))) for a in range(200, -41, -12)]
    def cr(pts, n=8):
        P = [Vector((0, a, b)) for a, b in pts]; out = []
        for k in range(len(P) - 1):
            p0, p1, p2, p3 = P[max(k - 1, 0)], P[k], P[k + 1], P[min(k + 2, len(P) - 1)]
            for i in range(n):
                s_ = i / n
                q = 0.5 * ((2 * p1) + (-p0 + p2) * s_ + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s_ * s_ + (-p0 + 3 * p1 - 3 * p2 + p3) * s_ ** 3)
                out.append((q.y, q.z))
        return out
    mid = cr([wrapF[-1], (-0.16, 0.25), (0.02, 0.21), (0.12, 0.26), (0.160, 0.45), wrapT[0]], 10)
    prof = wrapF[:-1] + mid + wrapT
    nW = len(wrapF) - 1; nT = len(prof) - len(wrapT)
    dwrap = []                                                  # distance (along the profile) from the nearer wrap
    acc = [0.0]
    for a, b in zip(prof, prof[1:]):
        acc.append(acc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    sF, sT = acc[nW], acc[nT]
    for i in range(len(prof)):
        dwrap.append(max(0.0, min(acc[i] - sF, sT - acc[i])))
    sw = hw - r - 0.008; nx = 28
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); grid = []
    for i, (y, z) in enumerate(prof):
        a_, b_ = prof[max(i - 1, 0)], prof[min(i + 1, len(prof) - 1)]
        ty, tz = b_[0] - a_[0], b_[1] - a_[1]; L = math.hypot(ty, tz) or 1.0; ny, nz = -tz / L, ty / L      # the sitter's side
        row = []
        for j in range(nx + 1):
            u = j / nx * 2 - 1; xx = u * sw
            w = 1 - math.exp(-dwrap[i] / 0.05)                   # taut at the wraps, free between
            droop = -0.004 * (1 - u * u) * w                     # it droops between the frames
            near = math.exp(-dwrap[i] / 0.035) if dwrap[i] > 0 else 0.0
            crease = 0.0015 * near * abs(math.sin(2 * math.pi * xx / 0.055 + ph[0] + 0.7 * math.sin(xx * 31 + ph[1])))   # outward only
            off = droop + crease
            row.append(bm.verts.new((xx, y + ny * off, z + nz * off)))
        grid.append(row)
    for i in range(len(grid) - 1):
        for j in range(nx):
            f = bm.faces.new([grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]])
            for lp, (ii, jj) in zip(f.loops, [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]):
                lp[uvl].uv = (jj / nx * 2 * sw, acc[ii])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = obj(bpy, name + '-sling', bm, lth)
    sol = o.modifiers.new('leather', 'SOLIDIFY'); sol.thickness = t; sol.offset = 0.0
    objs.append(o)
    # the loose back pad on the sling's back, 2 mm off it at its middle (the sling's y at z 0.52, measured on the profile)
    zc = 0.52
    yc = min((abs(z - zc), y) for y, z in mid)[1]
    bm = bmesh.new(); _rbox(bm, (2 * sw - 0.03, 0.07, 0.30), (0, 0, 0), 0.03, 3)
    bm.transform(Matrix.Translation(Vector((0, yc - t / 2 - 0.002 - 0.035, zc))) @ Matrix.Rotation(math.radians(-8), 4, 'X'))
    objs.append(obj(bpy, name + '-pad', bm, lth))
    return _place(objs, (p['position'][0], p['position'][1], p.get('z', 0.0)), p.get('rotate', 0.0))


def folded_throw(bpy, name, p, kit):
    """(W2 critic 17 Dec, fix 2: the arm throw read as a dark tea towel) a wool throw folded lengthwise into a band
    (`w` wide, `t` thick at the fold, its long edges rounded thinner), laid over oak_lounge2's top back rail, down the
    front of its back pad and onto the seat, where the pendant lights it. Built in the chair's frame along a path in
    (y, z) clear of the rail, the pad and the sling by `gap`; `xc` its centre across; placed like the chair."""
    w, t, xc, gap = p.get('w', 0.38), p.get('t', 0.024), p.get('xc', 0.04), p.get('gap', 0.004)
    off = t / 2 + gap
    yb = 0.33 - 0.16 * (0.70 / 0.74); rr = 0.022 + 0.006 + 0.002 + off
    arc = [(yb + rr * math.cos(math.radians(a)), 0.70 + rr * math.sin(math.radians(a))) for a in range(10, 171, 20)]
    pad_top, pad_bot = 0.124 - 0.035 + 0.021 - off, 0.124 - 0.035 - 0.021 - off
    path = [(yb + rr + 0.004, 0.58), (yb + rr + 0.002, 0.66)] + arc + [(0.124, 0.67 + off + 0.006), (pad_top, 0.65), (pad_top - 0.016, 0.52),
            (pad_bot + 0.004, 0.40), (pad_bot - 0.004, 0.31), (0.040, 0.21 + 0.006 + off + 0.016), (-0.01, 0.21 + 0.006 + off + 0.008), (-0.075, 0.226 + off)]
    P = [Vector((0, a_, b_)) for a_, b_ in path]; pts = []
    for k in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(k - 1, 0)], P[k], P[k + 1], P[min(k + 2, len(P) - 1)]
        for i in range(6):
            s_ = i / 6
            pts.append(0.5 * ((2 * p1) + (-p0 + p2) * s_ + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s_ * s_ + (-p0 + 3 * p1 - 3 * p2 + p3) * s_ ** 3))
    pts.append(P[-1])
    rnd = random.Random(p.get('seed', 12)); ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    nx = 24; bm = bmesh.new(); rows = []
    for j, c in enumerate(pts):
        a_, b_ = pts[max(j - 1, 0)], pts[min(j + 1, len(pts) - 1)]
        tg = (b_ - a_); tg.x = 0; tg.normalize(); nrm = Vector((0, -tg.z, tg.y))
        if nrm.z < -0.2 or (abs(nrm.z) <= 0.2 and nrm.y > 0):
            nrm = -nrm
        top, bot = [], []
        for i in range(nx + 1):
            u = i / nx; x = xc - w / 2 + w * u
            e = math.sin(math.pi * u) ** 0.35                              # the folded edges round off, thinner
            ripple = 0.003 * math.sin(2 * math.pi * (j / 18.0) + ph[0] + 3 * u) * math.sin(math.pi * u)
            h = t / 2 * (0.35 + 0.65 * e)
            q = c + nrm * ripple
            top.append(bm.verts.new((x, (q + nrm * h).y, (q + nrm * h).z))); bot.append(bm.verts.new((x, (q - nrm * h).y, (q - nrm * h).z)))
        rows.append((top, bot))
    for (t0, b0), (t1, b1) in zip(rows, rows[1:]):
        for i in range(nx):
            bm.faces.new([t0[i], t0[i + 1], t1[i + 1], t1[i]]); bm.faces.new([b0[i + 1], b0[i], b1[i], b1[i + 1]])
        bm.faces.new([t0[0], t1[0], b1[0], b0[0]]); bm.faces.new([t0[nx], b0[nx], b1[nx], t1[nx]])
    for (tt, bb) in (rows[0], rows[-1]):
        for i in range(nx):
            bm.faces.new([tt[i], bb[i], bb[i + 1], tt[i + 1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); _box_uv(bm, 1.2)
    folder = os.path.join(CACHE, 'textures', p.get('weave', 'poly_wool_herringbone'))
    m = _cmat(bpy, name + '-wool', folder, p.get('weave', 'poly_wool_herringbone') + '_diff_2k.jpg', 0.92, p.get('weave', 'poly_wool_herringbone') + '_disp_2k.png', 0.5,
              p.get('uv', (1.4, 1.4)), tint=p.get('color', '#D8CBB0'), sheen=0.5)
    o = obj(bpy, name, bm, m, smooth=True)
    return _place([o], (p['position'][0], p['position'][1], p.get('z', 0.0)), p.get('rotate', 0.0))


def leaf_glow(bpy, name, p, kit):
    """(round 7, K2-02) Leaves let a little light through: every leaf material (its name matching one of `match`) gets a
    translucent lobe mixed in at `amount` (3-8 %), its colour the leaf's own weighted toward green, so a leaf the lamp
    lights from behind glows olive with its darker veins instead of going black."""
    keys = p.get('match', ['leaves', 'leaf', 'calathea', 'fern', 'anthurium'])
    amt = p.get('amount', 0.06); w = p.get('weight', (0.7, 1.0, 0.45))
    for m in bpy.data.materials:
        if not m.use_nodes or not any(k in m.name.lower() for k in keys):
            continue
        nt = m.node_tree
        out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not out or not out.inputs['Surface'].links or not b:
            continue
        src = out.inputs['Surface'].links[0].from_socket
        tr = nt.nodes.new('ShaderNodeBsdfTranslucent')
        mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
        ins = [x for x in mul.inputs if x.type == 'RGBA']
        if b.inputs['Base Color'].links:
            nt.links.new(b.inputs['Base Color'].links[0].from_socket, ins[0])
        else:
            ins[0].default_value = b.inputs['Base Color'].default_value
        ins[1].default_value = (*w, 1.0)
        nt.links.new([x for x in mul.outputs if x.type == 'RGBA'][0], tr.inputs['Color'])
        if b.inputs['Normal'].links:
            nt.links.new(b.inputs['Normal'].links[0].from_socket, tr.inputs['Normal'])
        mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = amt
        nt.links.new(src, mx.inputs[1]); nt.links.new(tr.outputs['BSDF'], mx.inputs[2])
        nt.links.new(mx.outputs['Shader'], out.inputs['Surface'])
        print('LEAF_GLOW on', m.name)
    return []


def sash_window(bpy, name, p, kit):
    """(round 7, W2-01/02/12/15) A real window inside the room's opening (the wall's face the plane x = `x`, facing +x;
    the opening centred at y `along`, from `sill` up, `size` [w, h]; the engine's box frame `frame_w` wide, `frame_d`
    deep, at `inset` from the face): a 6 cm transom rail; over it the leaded light (cames and panes, `tints` as before)
    seated at the frame's mid-depth; under it a pair of double-hung sashes, the upper sash 4 cm outside the lower, 6 cm
    stiles, 5 cm top rails, 4 cm meeting rails, a 9 cm bottom rail, each glazed at its own mid-depth; a brass fastener
    on the meeting rails and two lifts on the lower sash. Painted timber (`color`)."""
    W, H = p['size']; X = p['x']; fw, fd, ins = p.get('frame_w', 0.05), p.get('frame_d', 0.07), p.get('inset', 0.20)
    ya, yb = p['along'] - W / 2 + fw, p['along'] + W / 2 - fw
    za, zb = p['sill'] + fw, p['sill'] + H - fw
    xm = X - ins - fd / 2                                        # the frame's mid-depth (outside is -x)
    paint = mat(bpy, name + '-paint', p.get('color', '#DCD2C2'), 0.42, coat=0.1, noise_bump=0.05)
    glass = mat(bpy, name + '-glass', '#FFFFFF', 0.0, transmission=1.0, ior=1.5)
    brass = mat(bpy, name + '-brass', '#B08D57', 0.3, metal=1.0)
    lead = mat(bpy, name + '-lead', '#2B2A28', 0.5, metal=0.6)
    objs = []
    up = p.get('upper', 0.32); zt = zb - (zb - za) * up          # the transom rail's centre
    tr = 0.06
    bm = bmesh.new(); _rbox(bm, (fd, yb - ya, tr), (xm, (ya + yb) / 2, zt), 0.003, 1)
    objs.append(obj(bpy, name + '-transom', bm, paint, smooth=False))
    # the leaded light over the rail: cames and panes at mid-depth
    c, r = p.get('cols', 4), p.get('rows', 3); y0, y1, z0, z1 = ya, yb, zt + tr / 2, zb
    bm = bmesh.new()                                             # the inner cames (the frame and rail hold the outer edges)
    for i in range(1, c):
        _rbox(bm, (0.012, 0.007, z1 - z0 - 0.002), (xm, y0 + (y1 - y0) * i / c, (z0 + z1) / 2), 0.0, 1)
    for j in range(1, r):
        _rbox(bm, (0.012, y1 - y0 - 0.002, 0.007), (xm, (y0 + y1) / 2, z0 + (z1 - z0) * j / r), 0.0, 1)
    objs.append(obj(bpy, name + '-cames', bm, lead, smooth=False))
    tints = p.get('tints', {})
    for i in range(c):
        for j in range(r):
            col = tints.get(f'{i},{j}')
            bm = bmesh.new(); _rbox(bm, (0.004, (y1 - y0) / c - 0.008, (z1 - z0) / r - 0.008),
                                    (xm, y0 + (y1 - y0) * (i + 0.5) / c, z0 + (z1 - z0) * (j + 0.5) / r), 0.0, 1)
            g = mat(bpy, f'{name}-pane{i}{j}', col or '#F2F1EA', 0.04 if not col else 0.12, transmission=1.0, ior=1.5, noise_bump=0.4 if not col else 0.2)
            objs.append(obj(bpy, f'{name}-pane{i}-{j}', bm, g, smooth=False))
    # the two sashes under the rail
    st, trl, mr, br, sd = 0.06, 0.05, 0.04, 0.09, 0.045
    lo_z0, hi_z1 = za, zt - tr / 2
    meet = (lo_z0 + hi_z1) / 2
    for k, (s0, s1, xs, bot, top) in enumerate(((lo_z0, meet + mr / 2, xm + 0.02, br, mr), (meet - mr / 2, hi_z1, xm - 0.02, mr, trl))):
        bm = bmesh.new()
        _rbox(bm, (sd, st, s1 - s0), (xs, ya + st / 2, (s0 + s1) / 2), 0.002, 1)
        _rbox(bm, (sd, st, s1 - s0), (xs, yb - st / 2, (s0 + s1) / 2), 0.002, 1)
        _rbox(bm, (sd, yb - ya - 2 * st, bot), (xs, (ya + yb) / 2, s0 + bot / 2), 0.002, 1)
        _rbox(bm, (sd, yb - ya - 2 * st, top), (xs, (ya + yb) / 2, s1 - top / 2), 0.002, 1)
        _rbox(bm, (sd * 0.6, 0.02, s1 - s0 - bot - top), (xs, (ya + yb) / 2, s0 + bot + (s1 - s0 - bot - top) / 2), 0.001, 1)   # its glazing bar
        objs.append(obj(bpy, f'{name}-sash{k}', bm, paint, smooth=False))
        bm = bmesh.new(); _rbox(bm, (0.004, yb - ya - 2 * st + 0.01, s1 - s0 - bot - top + 0.01), (xs, (ya + yb) / 2, s0 + bot + (s1 - s0 - bot - top) / 2), 0.0, 1)
        objs.append(obj(bpy, f'{name}-sash{k}-glass', bm, glass, smooth=False))
    bm = bmesh.new()
    _rbox(bm, (0.012, 0.05, 0.014), (xm + 0.02 + sd / 2 + 0.006 + 0.0005, (ya + yb) / 2, meet + mr / 2 + 0.007 + 0.0005), 0.002, 1)   # fastener
    for yy in (ya + 0.18, yb - 0.18):                                                                                         # lifts
        _rbox(bm, (0.018, 0.035, 0.012), (xm + 0.02 + sd / 2 + 0.009 + 0.0005, yy, lo_z0 + br * 0.5), 0.003, 1)
    objs.append(obj(bpy, name + '-brass', bm, brass, smooth=False))
    return objs


def facade2(bpy, name, p, kit):
    """(round 7, W2-01, the blocker) The house across the street rebuilt: a painted stucco front (a CC0 plaster scan,
    tinted `color`, its 2-4 mm relief as a normal) standing in the plane x = `x` (facing +x), `w` wide from y `y0`, `h`
    tall, `cols` x `rows` windows, each in a `reveal` deep opening with a projecting stone sill and a lintel band, a
    2-over-2 sash pair (frames, meeting rails, a glazing bar) glazed with real glass that mirrors the sky, and behind it
    a closed dark room. The windows in `lit` open on a shallow room with warm walls instead, lit by a real lamp that
    the shot's `lights` carry (`lit_rooms` in the report: each room's centre). A cornice line at the top."""
    x, y0, w, h = p['x'], p['y0'], p['w'], p['h']; c, r = p.get('cols', 7), p.get('rows', 4); rv = p.get('reveal', 0.22)
    objs = []
    folder = os.path.join(CACHE, 'textures', 'concrete_wall_008')
    stucco = _cmat(bpy, name + '-stucco', folder, 'concrete_wall_008_diff_2k.jpg', 0.85, 'concrete_wall_008_disp_2k.png', 0.6, (0.5, 0.5),
                   tint=p.get('color', '#5E574F'))
    stone = mat(bpy, name + '-stone', p.get('stone', '#8A8274'), 0.8, noise_bump=0.25)
    paint = mat(bpy, name + '-paint', '#CFC8BA', 0.45)
    glass = mat(bpy, name + '-glass', '#FFFFFF', 0.0, transmission=1.0, ior=1.5)
    dark = mat(bpy, name + '-dark', '#121315', 0.9)
    warm = mat(bpy, name + '-warm', p.get('room', '#B49A7A'), 0.85)
    ww, wh = w / c * 0.42, (h - 2.0) / r * 0.55
    ys = [y0 + w * (i + 0.5) / c for i in range(c)]; zs = [1.0 + (h - 2.0) * (j + 0.5) / r for j in range(r)]
    T = rv + 0.03
    bm = bmesh.new()
    edges_y = [y0] + [v for yc in ys for v in (yc - ww / 2, yc + ww / 2)] + [y0 + w]
    for a_, b_ in zip(edges_y[0::2], edges_y[1::2]):
        _rbox(bm, (T, b_ - a_, h), (x - T / 2, (a_ + b_) / 2, h / 2), 0.0, 1)
    edges_z = [0.0] + [v for zc in zs for v in (zc - wh / 2, zc + wh / 2)] + [h]
    for yc in ys:
        for a_, b_ in zip(edges_z[0::2], edges_z[1::2]):
            _rbox(bm, (T, ww, b_ - a_), (x - T / 2, yc, (a_ + b_) / 2), 0.0, 1)
    _box_uv(bm, 1.0)
    objs.append(obj(bpy, name + '-wall', bm, stucco, smooth=False))
    bm = bmesh.new(); _rbox(bm, (0.14, w + 0.2, 0.25), (x + 0.07, y0 + w / 2, h - 0.4), 0.02, 2); _box_uv(bm, 1.0)
    objs.append(obj(bpy, name + '-cornice', bm, stucco))
    lit = set(tuple(q) for q in p.get('lit', []))
    sb = bmesh.new(); fb = bmesh.new(); gb = bmesh.new(); db = bmesh.new(); wb = bmesh.new()
    for i, yc in enumerate(ys):
        for j, zc in enumerate(zs):
            _rbox(sb, (rv * 0.5 + 0.05, ww + 0.10, 0.06), (x - rv * 0.5 + (rv * 0.5 + 0.05) / 2, yc, zc - wh / 2 - 0.03), 0.004, 1)   # sill
            _rbox(sb, (0.015, ww + 0.16, 0.10), (x + 0.0075, yc, zc + wh / 2 + 0.05 + 0.001), 0.002, 1)                   # lintel band
            xf = x - rv
            for dz, sz_ in ((wh / 2 - 0.025, 0.05), (-wh / 2 + 0.035, 0.07)):                                             # frame head, sill rail
                _rbox(fb, (0.06, ww, sz_), (xf - 0.03, yc, zc + dz), 0.0, 1)
            for dy in (-ww / 2 + 0.025, ww / 2 - 0.025):
                _rbox(fb, (0.06, 0.05, wh - 0.12), (xf - 0.03, yc + dy, zc + 0.01 - 0.01), 0.0, 1)
            _rbox(fb, (0.05, ww - 0.10, 0.04), (xf - 0.03, yc, zc), 0.0, 1)                                                  # meeting rails
            _rbox(fb, (0.03, 0.02, wh - 0.12), (xf - 0.03, yc, zc), 0.0, 1)                                                  # glazing bar
            _rbox(gb, (0.004, ww - 0.09, wh - 0.11), (xf - 0.03, yc, zc), 0.0, 1)
            # behind the glass: a closed room, dark, or a shallow lit one
            dep = 1.2 if (i, j) not in lit else 0.9
            tgt = wb if (i, j) in lit else db
            bx0 = xf - 0.06 - 0.001
            for (cx, cy, cz, sx, sy, sz) in ((bx0 - dep - 0.01, yc, zc, 0.02, ww + 1.2, wh + 0.8),                          # back wall
                                             (bx0 - dep / 2, yc - (ww + 1.2) / 2, zc, dep, 0.02, wh + 0.8), (bx0 - dep / 2, yc + (ww + 1.2) / 2, zc, dep, 0.02, wh + 0.8),
                                             (bx0 - dep / 2, yc, zc - (wh + 0.8) / 2, dep, ww + 1.2, 0.02), (bx0 - dep / 2, yc, zc + (wh + 0.8) / 2, dep, ww + 1.2, 0.02)):
                _rbox(tgt, (sx, sy, sz), (cx - 0.02, cy, cz), 0.0, 1)
    objs += [obj(bpy, name + '-sills', sb, stone, smooth=False), obj(bpy, name + '-sashes', fb, paint, smooth=False),
             obj(bpy, name + '-glass', gb, glass, smooth=False), obj(bpy, name + '-rooms', db, dark, smooth=False),
             obj(bpy, name + '-litroom', wb, warm, smooth=False)]
    return objs


def sheer(bpy, name, p, kit):
    """(round 7b, W2-02) A linen sheer hung from a rod along a wall (the cloth's mean plane x = `x`, from y `y0` to `y1`,
    its heading at z `top`): irregular folds, each `pitch` 8-15 cm and `depth` 6-10 cm (each +-25 %), pinched at the
    heading and opening toward the hem, `fullness` (2-2.5x) taken up in the folds, a 1-2 cm break lying on the boards,
    a slubbed linen normal and sheer transmission (`translucent` 0.45). The room side is +x (`side` -1: -x)."""
    rnd = random.Random(p.get('seed', 21)); sd = p.get('side', 1)
    x0, ya, yb, top = p['x'], p['y0'], p['y1'], p['top']; span = yb - ya
    folds, y = [], 0.0
    while y < span - 0.04:
        if p.get('v2'):                                  # (W2 final critic, fix 5) pitch +-30 %, depth +-40 %
            pt = 0.115 * rnd.uniform(0.7, 1.3); folds.append((y, pt, 0.08 * rnd.uniform(0.6, 1.4))); y += pt
        else:
            pt = rnd.uniform(0.08, 0.15); folds.append((y, pt, rnd.uniform(0.06, 0.10) * rnd.uniform(0.75, 1.25))); y += pt
    sc = span / y; folds = [(a * sc, b * sc, d) for a, b, d in folds]
    brk = p.get('break', 0.015); hd = p.get('heading', 0.0); fan = p.get('fan', 0.0)
    bw = [(rnd.uniform(0.003, 0.008), rnd.uniform(4, 14), rnd.uniform(0, 6.28)) for _ in range(3)]
    def brk_at(yy):                                      # an uneven break: 2-4 cm, wandering along the hem
        if not isinstance(brk, (list, tuple)):
            return brk
        m_ = (brk[0] + brk[1]) / 2
        return max(brk[0], min(brk[1], m_ + sum(a_ * math.sin(k_ * yy + ph_) for a_, k_, ph_ in bw)))
    def disp(yy, z):                                     # the fold's offset from the mean plane at (y along, z)
        for a, b, d in folds:
            if a <= yy <= a + b + 1e-9:
                u = (yy - a) / b
                if hd:                                   # a stiff heading tape: pinch pleats, then the folds open below it
                    s_ = top - z
                    taper = 0.22 if s_ < hd else 0.22 + 0.78 * min(1.0, (s_ - hd) / 0.55)
                else:
                    taper = 0.45 + 0.55 * min(1.0, (top - z) / 0.6)        # pinched at the heading, full below
                return sd * d / 2 * math.sin(2 * math.pi * u) * taper
        return 0.0
    fa_ = p.get('fan_anchor', 0.5) * span               # the folds fan out toward the hem, about this point (0 the y0 edge, 1 the y1)
    def fy(yy, z):
        return fa_ + (yy - fa_) * (1 + fan * (top - z) / top)
    nu, nv = 220, 48
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); grid = []
    for j in range(nv + 1):
        z = top - (top - 0.0006) * j / nv
        row = []
        for i in range(nu + 1):
            yy = span * i / nu
            row.append(bm.verts.new((x0 + disp(yy, z), ya + fy(yy, z), z)))
        grid.append(row)
    # the break: the hem turns out onto the boards toward the room by `brk`
    if isinstance(brk, (list, tuple)):                   # the cloth's last 4 cm curve onto the boards, unevenly
        base = grid[-1]; zb_ = 0.0006
        for f_ in (0.45, 0.8, 1.0):
            sx_ = p.get('stop_x')                        # the break stops short of a rug's edge (sd 1: x <= stop_x)
            def bx_(v, i):
                x_ = v.co.x + sd * brk_at(span * i / nu) * f_
                return min(x_, max(v.co.x, sx_)) if (sx_ is not None and sd > 0) else x_
            grid.append([bm.verts.new((bx_(v, i), v.co.y, zb_ + 0.012 * (1 - f_) ** 1.5)) for i, v in enumerate(base)])
        for v in base:                                   # the last fall row lifts a little: the cloth bends, not folds
            v.co.z = 0.012
    else:
        hem = [bm.verts.new((v.co.x + sd * brk, v.co.y, 0.0006)) for v in grid[-1]]
        grid.append(hem)
    for j in range(len(grid) - 1):
        for i in range(nu):
            f = bm.faces.new([grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]])
            for lp, (jj, ii) in zip(f.loops, [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]):
                lp[uvl].uv = (ii / nu * span * p.get('fullness', 2.2) * 2.0, (nv - jj) / nv * top * 2.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    folder = os.path.join(CACHE, 'textures', 'rough_linen')
    m = _cmat(bpy, name + '-linen', folder, 'rough_linen_diff_2k.jpg', 0.9, 'rough_linen_disp_2k.png', 0.4, (1.0, 1.0),
              tint=p.get('color', '#ECE4D4'), sheen=0.3)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs['Color'].default_value = (*_lin(p.get('color', '#ECE4D4')), 1)
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = p.get('translucent', 0.45)
    nt.links.new(b.outputs['BSDF'], mx.inputs[1]); nt.links.new(tr.outputs['BSDF'], mx.inputs[2]); nt.links.new(mx.outputs['Shader'], out.inputs['Surface'])
    if p.get('slub'):                                    # linen slubs: short thick weft runs, a bump chained after the weave's
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (6.0, 160.0, 1.0)
        nz_ = nt.nodes.new('ShaderNodeTexNoise'); nz_.inputs['Scale'].default_value = 3.0; nz_.inputs['Detail'].default_value = 3.0
        cr_ = nt.nodes.new('ShaderNodeMapRange'); cr_.inputs['From Min'].default_value = 0.58; cr_.inputs['From Max'].default_value = 0.75
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; bp.inputs['Distance'].default_value = 0.0006
        nt.links.new(tc.outputs['UV'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], nz_.inputs['Vector'])
        nt.links.new(nz_.outputs['Fac'], cr_.inputs['Value']); nt.links.new(cr_.outputs['Result'], bp.inputs['Height'])
        old = b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].is_linked else None
        if old is not None:
            nt.links.new(old, bp.inputs['Normal'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    o = obj(bpy, name, bm, m)
    sol = o.modifiers.new('cloth', 'SOLIDIFY'); sol.thickness = 0.0008; sol.offset = 0.0
    objs_ = [o]
    if p.get('rings'):                                   # a ring at each pinch, hanging on the rod above, its foot on the heading
        rz_ = p['rings']; rb = bmesh.new()
        for a_, b_, d_ in folds:
            yy = fy(a_, top)
            R_, r_ = 0.0135, 0.0018                      # its inside 11.7 mm, clear of the 16 mm rod's corners (11.3)
            r2 = _torus(rb, R_, r_, 24, 8)
            zc_ = rz_ + 0.008 + 0.0003 - math.sqrt((R_ - r_) ** 2 - 0.008 ** 2)   # hung on the square rod's two top corners
            bmesh.ops.transform(rb, matrix=Matrix.Translation(Vector((x0, ya + yy, zc_))) @ Matrix.Rotation(math.pi / 2, 4, 'X'), verts=r2)
        objs_.append(obj(bpy, name + '-rings', rb, mat(bpy, name + '-rings', '#2A2622', 0.4, metal=0.6)))
    return objs_


def _torus(bm, R, r, nu, nv):
    """A torus in the xy plane round the origin; returns its verts."""
    vs = [[bm.verts.new(((R + r * math.cos(2 * math.pi * j / nv)) * math.cos(2 * math.pi * i / nu),
                         (R + r * math.cos(2 * math.pi * j / nv)) * math.sin(2 * math.pi * i / nu), r * math.sin(2 * math.pi * j / nv)))
           for j in range(nv)] for i in range(nu)]
    for i in range(nu):
        for j in range(nv):
            bm.faces.new([vs[i][j], vs[(i + 1) % nu][j], vs[(i + 1) % nu][(j + 1) % nv], vs[i][(j + 1) % nv]])
    return [v for row in vs for v in row]


def textile_panel(bpy, name, p, kit):
    """(16:22) A hand-woven panel hung from a rod: `size` [w, h] the panel below the rod, `image`/`bump` (rooms3/tex), its
    top a sleeve round an oak rod (ø 18) whose ends rest on two small oak brackets screwed to the wall, a fringe of
    undyed warp ends below (`fringe` long). `position` [x, y, z]: the wall face at the panel's centre (x, y) and the
    rod's centre height (z); `rotate` z (0 faces -y). The cloth hangs straight down from the rod's front, 2 mm thick."""
    W, H = p['size']; t = 0.002; rr = 0.009; d0 = 0.030          # the rod's centre 30 mm off the wall
    rnd = random.Random(p.get('seed', 3)); objs = []
    img = os.path.join(TEX, p['image']); bimg = os.path.join(TEX, p['bump']) if p.get('bump') else None
    cloth = mat(bpy, name + '-weave', image=img, rough=0.92, bump_img=bimg, bump=0.5, sheen=0.4)
    # the profile in (d off the wall, z from the rod's centre): the back flap's end, round the rod's top, down the front
    rs = rr + 0.0005
    prof = [(d0 - rs, -0.03), (d0 - rs, 0.0)]
    prof += [(d0 - rs * math.cos(math.radians(a)), rs * math.sin(math.radians(a))) for a in range(15, 180, 15)]
    prof += [(d0 + rs, 0.0)]
    nz = 40
    prof += [(d0 + rs + 0.0015 * math.sin(k * 1.7), -H * k / nz) for k in range(1, nz + 1)]   # a faint ripple down the drop
    L = [0.0]
    for a_, b_ in zip(prof, prof[1:]):
        L.append(L[-1] + math.hypot(b_[0] - a_[0], b_[1] - a_[1]))
    i0 = len(prof) - nz - 1                                       # the front's top: v 1 there, 0 at the hem
    nx = 48
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify()
    def nrm(i):
        a_, b_ = prof[max(i - 1, 0)], prof[min(i + 1, len(prof) - 1)]
        dx, dz = b_[0] - a_[0], b_[1] - a_[1]; n = math.hypot(dx, dz)
        return (dz / n, -dx / n)                                    # the walk's right: away from the rod, out from the wall
    rows = []
    for side in (0, 1):
        ring = []
        for i, (dd, zz) in enumerate(prof):
            n = nrm(i); off = t if side else 0.0
            ring.append([bm.verts.new((-W / 2 + W * j / nx, -(dd + n[0] * off), zz + n[1] * off)) for j in range(nx + 1)])
        rows.append(ring)
    vv = lambda i: 1.0 if i <= i0 else max(0.0, 1.0 - (L[i] - L[i0]) / (L[-1] - L[i0]))
    for side in (0, 1):
        R = rows[side]
        for i in range(len(prof) - 1):
            for j in range(nx):
                q = [R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j]]
                f = bm.faces.new(q if side else q[::-1])
                for l, (ii, jj) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)) if side else ((i + 1, j), (i + 1, j + 1), (i, j + 1), (i, j))):
                    l[uvl].uv = (jj / nx, vv(ii))
    for i in range(len(prof) - 1):                                # the side edges and the two ends
        for j in (0, nx):
            bm.faces.new((rows[0][i][j], rows[0][i + 1][j], rows[1][i + 1][j], rows[1][i][j]))
    for i in (0, len(prof) - 1):
        for j in range(nx):
            bm.faces.new((rows[0][i][j], rows[0][i][j + 1], rows[1][i][j + 1], rows[1][i][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    objs.append(obj(bpy, name + '-cloth', bm, cloth))
    oak = mat(bpy, name + '-oak', '#B08A5E', 0.5, coat=0.1, noise_bump=0.1)
    ext_ = W / 2 + 0.035
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=rr, radius2=rr, depth=2 * ext_)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'Y'))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, -d0, 0))
    objs.append(obj(bpy, name + '-rod', bm, oak))
    bm = bmesh.new()                                              # the brackets: oak blocks from the wall, the rod on their tops
    for sx in (-1, 1):
        _rbox(bm, (0.022, d0 + 0.008, 0.03), (sx * (W / 2 + 0.018), -(d0 + 0.008) / 2, -rr - 0.015), 0.002, 1)
    objs.append(obj(bpy, name + '-brackets', bm, oak, smooth=False))
    # the fringe: undyed warp ends knotted in pairs, hanging from the hem
    fr = p.get('fringe', 0.06); yarn = mat(bpy, name + '-yarn', p.get('yarn', '#D6C9AE'), 0.95, sheen=0.5)
    bm = bmesh.new(); zh = -H; dh = d0 + rs + t / 2 + 0.0015 * math.sin(nz * 1.7)
    nfr = int(W / 0.007)
    for k in range(nfr):
        x = -W / 2 + 0.004 + (W - 0.008) * k / (nfr - 1); ln = fr * rnd.uniform(0.85, 1.1)
        sw = rnd.uniform(-0.004, 0.004)
        pts = [(x, -dh, zh + 0.002), (x + sw * 0.3, -dh - 0.001, zh - ln * 0.4), (x + sw, -dh - 0.002, zh - ln)]
        _tube_uv(bm, bm.loops.layers.uv.verify(), pts, 0.0011, (0, 1, 0), sides=6)
    objs.append(obj(bpy, name + '-fringe', bm, yarn))
    M = Matrix.Translation(Vector(p['position'])) @ Matrix.Rotation(math.radians(p.get('rotate', 0.0)), 4, 'Z')
    for o in objs:
        o.matrix_world = M @ o.matrix_world
    return objs


def _boucle_nubs(m):
    """(W2 final critic, fix 3: the sofa read as smooth foam) boucle loops at a scale the frame resolves: a Voronoi bump
    (cells ~5 mm, object space) chained over the existing height map, and the roughness broken into nubs."""
    nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    prev = bs.inputs['Normal'].links[0].from_socket if bs.inputs['Normal'].links else None
    tc = nt.nodes.new('ShaderNodeTexCoord')
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 190.0
    vo.inputs['Randomness'].default_value = 1.0
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60.0; nz.inputs['Detail'].default_value = 4.0
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector']); nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.8; bp.inputs['Distance'].default_value = 0.0018
    nt.links.new(vo.outputs['Distance'], bp.inputs['Height'])
    if prev is not None:
        nt.links.new(prev, bp.inputs['Normal'])
    nt.links.new(bp.outputs['Normal'], bs.inputs['Normal'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.82; mr.inputs['To Max'].default_value = 1.0
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], bs.inputs['Roughness'])


# ---- (K1 final critic, fixes 1 and 2) folded acetate readers; a book left open, face down -------------------------
def _hexbox(bm, corners):
    """A hexahedron from its 8 corners (bottom 4 then top 4, counter-clockwise); returns its verts."""
    vs = [bm.verts.new(c) for c in corners]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([vs[i] for i in f])
    return vs


def _ring_prism(bm, cx, cy, ow, oh, rim, z0, z1, r=0.012, n=40):
    """A rounded-rectangle rim (outside ow x oh, `rim` wide) as a closed solid from z0 to z1."""
    def loop(w, h, rr):
        pts = []
        for k in range(n):
            a = 2 * math.pi * k / n; c, s = math.cos(a), math.sin(a)
            px = (w / 2 - rr) * (1 if c >= 0 else -1) + rr * c; py = (h / 2 - rr) * (1 if s >= 0 else -1) + rr * s
            pts.append((cx + px, cy + py))
        return pts
    O, I = loop(ow, oh, r), loop(ow - 2 * rim, oh - 2 * rim, max(0.002, r - rim))
    ob = [bm.verts.new((x, y, z0)) for x, y in O]; ot = [bm.verts.new((x, y, z1)) for x, y in O]
    ib = [bm.verts.new((x, y, z0)) for x, y in I]; it = [bm.verts.new((x, y, z1)) for x, y in I]
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new([ob[k], ob[j], ot[j], ot[k]]); bm.faces.new([ib[j], ib[k], it[k], it[j]])
        bm.faces.new([ot[k], ot[j], it[j], it[k]]); bm.faces.new([ob[j], ob[k], ib[k], ib[j]])
    return I


def _bar_path(bm, pts, w, t, side):
    """A rectangular bar (`w` wide along `side`, `t` thick) along a polyline `pts` (3-tuples), one block a segment,
    each a hair longer so the joints close."""
    S = Vector(side).normalized()
    for a_, b_ in zip(pts, pts[1:]):
        A, B = Vector(a_), Vector(b_); d = (B - A); L = d.length; d.normalize()
        A, B = A - d * 0.0008, B + d * 0.0008
        n = d.cross(S).normalized(); s_ = n.cross(d).normalized()
        c = [A - s_ * w / 2 - n * t / 2, B - s_ * w / 2 - n * t / 2, B + s_ * w / 2 - n * t / 2, A + s_ * w / 2 - n * t / 2]
        c2 = [q + n * t for q in c]
        _hexbox(bm, [tuple(q) for q in c] + [tuple(q) for q in c2])


def readers(bpy, name, p, kit):
    """(K2 re-preview critic, fix 3) Reading glasses in black acetate, folded and standing as folded readers land: soft-oval
    rims (`lens` [w, h], 5 mm faces, 5 mm deep) and a keyhole bridge; end-pieces with hinge barrels; both temples folded
    flat behind the front, their ear bends turned down; the front leaning back `tilt` deg from upright, its rims' bottoms
    on the surface, the ear-bend tips on the surface behind. `position` [x, y, z] the surface, `rotate` z (the front faces
    -y before turning)."""
    lw, lh = p.get('lens', [0.050, 0.036]); rim, dep = 0.005, 0.005; gap = 0.017
    slim = p.get('slim', False)                                                      # (the owner: bulky) fine metal rims
    if slim:
        rim, dep = 0.0018, 0.0022
    bw, eh, ed, hr, tw, tt = (0.0018, 0.0016, 0.006, 0.0011, 0.0019, 0.0013) if slim else (0.0045, 0.004, 0.010, 0.0022, 0.0045, 0.0035)
    tilt = math.radians(p.get('tilt', 25.0))
    if slim:
        ac = mat(bpy, name + '-metal', p.get('color', '#B48C52'), 0.28, metal=1.0)
    else:
        ac = mat(bpy, name + '-acetate', p.get('color', '#16100C'), 0.22, coat=0.6)
    gl = mat(bpy, name + '-lens', '#FFFFFF', 0.03, transmission=1.0, ior=1.5)
    fb, lb, tb = bmesh.new(), bmesh.new(), bmesh.new()
    cxs = (-(gap / 2 + lw / 2), gap / 2 + lw / 2); zc = lh / 2                     # built upright: x across, z up, y back
    n = 48
    def oval(cx, w, h, k=2.6):                                                       # a soft oval (superellipse)
        return [(cx + w / 2 * math.copysign(abs(math.cos(2 * math.pi * i / n)) ** (2 / k), math.cos(2 * math.pi * i / n)),
                 zc + h / 2 * math.copysign(abs(math.sin(2 * math.pi * i / n)) ** (2 / k), math.sin(2 * math.pi * i / n))) for i in range(n)]
    for cx in cxs:
        O, I = oval(cx, lw, lh), oval(cx, lw - 2 * rim, lh - 2 * rim)
        of = [fb.verts.new((x, 0.0, z)) for x, z in O]; ob = [fb.verts.new((x, dep, z)) for x, z in O]
        inf = [fb.verts.new((x, 0.0, z)) for x, z in I]; ib = [fb.verts.new((x, dep, z)) for x, z in I]
        for k in range(n):
            q = (k + 1) % n
            fb.faces.new([of[k], of[q], ob[q], ob[k]]); fb.faces.new([inf[q], inf[k], ib[k], ib[q]])
            fb.faces.new([of[q], of[k], inf[k], inf[q]]); fb.faces.new([ob[k], ob[q], ib[q], ib[k]])
        I2 = oval(cx, lw - 2 * rim + 0.0006, lh - 2 * rim + 0.0006)                  # the lens seated 0.3 mm into the rim
        lf = [lb.verts.new((x, dep / 2 - 0.001, z)) for x, z in I2]; lbk = [lb.verts.new((x, dep / 2 + 0.001, z)) for x, z in I2]
        lb.faces.new(lf[::-1]); lb.faces.new(lbk)
        for k in range(n):
            q = (k + 1) % n; lb.faces.new([lf[k], lf[q], lbk[q], lbk[k]])
    # the bridge: a low keyhole arch joining the rims' upper inner sides
    br = [(-gap / 2 - 0.002, 0.0, zc + 0.006), (-gap / 4, 0.0, zc + 0.010), (gap / 4, 0.0, zc + 0.010), (gap / 2 + 0.002, 0.0, zc + 0.006)]
    _bar_path(fb, [(x, dep / 2, z) for x, _, z in br], bw, dep - 0.0004, (0, 1, 0))
    # end-pieces at the rims' outer tops, reaching back to the hinge barrels
    ex = gap / 2 + lw - (0.0004 if slim else 0.001); ze = zc + lh * 0.28
    for sg_ in (-1, 1):
        _hexbox(fb, [(sg_ * ex, -0.0002, ze - eh), (sg_ * (ex + eh), -0.0002, ze - eh), (sg_ * (ex + eh), ed, ze - eh), (sg_ * ex, ed, ze - eh),
                     (sg_ * ex, -0.0002, ze + eh), (sg_ * (ex + eh), -0.0002, ze + eh), (sg_ * (ex + eh), ed, ze + eh), (sg_ * ex, ed, ze + eh)])
        hb = bmesh.ops.create_cone(fb, cap_ends=True, segments=16, radius1=hr, radius2=hr, depth=0.009 * (0.6 if slim else 1.0))
        bmesh.ops.translate(fb, verts=hb['verts'], vec=Vector((sg_ * (ex + 0.0005), ed - 0.0005, ze)))
    # the temples folded in behind the front (the left over the right), straight to the ear bend, which turns down
    for sg_, yb_ in (((-1, 0.0060), (1, 0.0085)) if slim else ((-1, 0.0125), (1, 0.0175))):
        x0 = sg_ * (ex + 0.0005); x1 = x0 - sg_ * 0.108
        pts = [(x0, yb_, ze), (x0 - sg_ * 0.010, yb_, ze), (x1, yb_, ze - 0.003)]
        th_ = -tilt; zt_ = (dep * math.sin(th_) - yb_ * math.sin(th_)) / math.cos(th_)   # the tip lands level with the rims' feet
        D = ze - 0.003 - zt_ - 0.0018                                               # (less half the bar: its underside on the surface)
        if p.get('tilt', 25.0) > 60:                                                 # lying folded: the ear bends just turned, not legs
            D = 0.004 if slim else 0.006
        for k in range(1, 7):                                                        # the ear bend, curving down to the surface
            a_ = math.radians(15 * k); pts.append((x1 - sg_ * 0.014 * math.sin(a_), yb_, ze - 0.003 - D * (1 - math.cos(a_))))
        _bar_path(tb, pts, tw, tt, (0, 1, 0))
    for b_ in (fb, tb, lb):
        bmesh.ops.recalc_face_normals(b_, faces=b_.faces[:])
    objs = [obj(bpy, name + '-front', fb, ac, smooth=True), obj(bpy, name + '-temples', tb, ac, smooth=False),
            obj(bpy, name + '-lenses', lb, gl, smooth=True)]
    # stand them: the front leans back `tilt` about its rims' bottom line; then lift so the lowest point is on the surface
    R = Matrix.Rotation(-tilt, 4, 'X')
    for o in objs:
        o.matrix_world = R @ o.matrix_world
    bpy.context.view_layer.update()
    zmin = min((o.matrix_world @ v.co).z for o in objs for v in o.data.vertices)
    for o in objs:
        o.matrix_world = Matrix.Translation(Vector((0, 0, -zmin + 0.0002))) @ o.matrix_world
    return _place(objs, tuple(p['position']), p.get('rotate', 0.0))

def book_open_down(bpy, name, p, kit):
    """A hardback left open, face down: two halves (cloth board over its page block) sloping from a raised spine at
    `angle` to the surface. `size` [w one half, h, t the whole page block], `color`, `position` [x, y, z], `rotate` z,
    `tilt` [rx, ry] deg (the surface's slope), `rz_local` deg."""
    w, h, t = p.get('size', [0.15, 0.23, 0.026]); bt = 0.0025; a = math.radians(p.get('angle', 11.0))
    th = bt + t / 2; Zr = w * math.sin(a) + th * math.cos(a)
    cb, pb = bmesh.new(), bmesh.new()
    for s in (-1, 1):
        o = Vector((s * math.cos(a), 0, -math.sin(a))); n = Vector((s * math.sin(a), 0, math.cos(a))); R = Vector((0, 0, Zr))
        def C(u, v, y):
            return tuple(R + o * u + n * v + Vector((0, y, 0)))
        cv = [C(0.002, -bt, -h / 2), C(w, -bt, -h / 2), C(w, -bt, h / 2), C(0.002, -bt, h / 2),
              C(0.002, 0, -h / 2), C(w, 0, -h / 2), C(w, 0, h / 2), C(0.002, 0, h / 2)]
        if s < 0:
            cv = [cv[1], cv[0], cv[3], cv[2], cv[5], cv[4], cv[7], cv[6]]
        _hexbox(cb, cv)
        i = 0.003
        pv = [C(0.004, -th + 0.0003, -h / 2 + i), C(w - i, -th + 0.0003, -h / 2 + i), C(w - i, -th + 0.0003, h / 2 - i), C(0.004, -th + 0.0003, h / 2 - i),
              C(0.004, -bt - 0.0002, -h / 2 + i), C(w - i, -bt - 0.0002, -h / 2 + i), C(w - i, -bt - 0.0002, h / 2 - i), C(0.004, -bt - 0.0002, h / 2 - i)]
        if p.get('flat', False):                         # the pages splay flat onto the surface under the raised spine
            pv = [(q[0], q[1], 0.0003) for q in pv[:4]] + pv[4:]
        if s < 0:
            pv = [pv[1], pv[0], pv[3], pv[2], pv[5], pv[4], pv[7], pv[6]]
        _hexbox(pb, pv)
    # the spine, a rounded cloth back over the ridge
    sp = bmesh.new(); rr = 0.006; nseg = 10
    ring = [(rr * math.cos(math.pi * k / nseg), Zr - rr * 0.55 + rr * 0.55 * math.sin(math.pi * k / nseg)) for k in range(nseg + 1)]
    vb = [sp.verts.new((x, -h / 2, z)) for x, z in ring]; vt = [sp.verts.new((x, h / 2, z)) for x, z in ring]
    for k in range(nseg):
        sp.faces.new([vb[k], vb[k + 1], vt[k + 1], vt[k]])
    sp.faces.new(vb[::-1]); sp.faces.new(vt)
    if p.get('grid', True):                              # a grid under the pages, so a support check sees where they bear
        bmesh.ops.subdivide_edges(pb, edges=pb.edges[:], cuts=6, use_grid_fill=True)
    for b_ in (cb, pb, sp):
        bmesh.ops.recalc_face_normals(b_, faces=b_.faces[:])
    cl = mat(bpy, name + '-cloth', p.get('color', '#3E5F5A'), 0.8, noise_bump=0.25)
    objs = [obj(bpy, name + '-boards', cb, cl, smooth=False), obj(bpy, name + '-pages', pb, mat(bpy, name + '-pages', '#EAE2D2', 0.85), smooth=False),
            obj(bpy, name + '-spine', sp, cl, smooth=True)]
    rx, ry = p.get('tilt', [0.0, 0.0])
    M = Matrix.Translation(Vector(p['position'])) @ Matrix.Rotation(math.radians(p.get('rotate', 0.0)), 4, 'Z') @ \
        Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Rotation(math.radians(p.get('rz_local', 0.0)), 4, 'Z')
    rd = p.get('readers')                                # (the owner: put down by the reader) folded readers on one half
    if rd:
        ro = readers(bpy, name + '-readers', dict(rd, position=[0.0, 0.0, 0.0], rotate=rd.get('rz', 90.0)), kit)
        s_ = rd.get('side', 1); u0 = rd.get('u', 0.075); y0 = rd.get('y', 0.0)
        T = Matrix.Translation(Vector((s_ * u0 * math.cos(a), y0, Zr - u0 * math.sin(a)))) @ Matrix.Rotation(s_ * a, 4, 'Y')
        for q in ro:
            q.matrix_world = T @ q.matrix_world
        objs += ro
    for q in objs:
        q.matrix_world = M @ q.matrix_world
    return objs


def glasses_case(bpy, name, p, kit):
    """(K2 re-preview critic, fix 2: a bar of mint soap) a hard clamshell for the readers in pebble-grain leatherette: a
    superellipsoid `size` [l, w, h] with softly tapered ends, a flat foot, a slightly domed lid, a 0.5 mm recessed seam at
    40 % of its height; a fine pebble bump, roughness 0.5. `position` [x, y, z] the surface under it, `rotate` z."""
    l, w, h = p.get('size', [0.15, 0.06, 0.032]); a, b, c = l / 2, w / 2, h / 2
    sg = lambda t, e: math.copysign(abs(t) ** e, t)
    v2 = 'seam' in p                                     # (the coordinator 16:16: at K2's scale a 0.5 mm seam is under a pixel)
    e1, e2, nu, nv = 0.35, 0.62, 96, (160 if v2 else 40) # (the readers lie on it) a flatter crown; rows fine enough for the seam
    zs, zf = -c + p.get('seam_at', 0.40) * h, -0.86 * c  # the seam's height; the flat foot
    sw, sd = p.get('seam', [0.0012, 0.0005])             # its width and depth
    bm = bmesh.new(); rows = []
    for j in range(nv + 1):
        et = -math.pi / 2 + math.pi * j / nv; row = []
        for i in range(nu):
            om = -math.pi + 2 * math.pi * i / nu
            x = a * sg(math.cos(et), e1) * sg(math.cos(om), e2); y = b * sg(math.cos(et), e1) * sg(math.sin(om), e2)
            z = c * sg(math.sin(et), e1)
            if z > 0:
                z *= 1.0 + 0.06 * (1 - (x / a) ** 2)     # the lid a little domed
            z = max(z, zf)
            g = math.exp(-((z - zs) / (sw / 2.4)) ** 2)  # the seam: `sd` in at its centre, about `sw` across
            k = 1 - sd * g / max(math.hypot(x, y), 1e-4)
            row.append(bm.verts.new((x * k, y * k, z - zf)))
        rows.append(row)
    for j in range(nv):
        for i in range(nu):
            bm.faces.new([rows[j][i], rows[j][(i + 1) % nu], rows[j + 1][(i + 1) % nu], rows[j + 1][i]])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    m = mat(bpy, name + '-leather', p.get('color', '#1A50D0'), p.get('rough', 0.62))   # (K2 test: a 0.1 coat made the top a white sheen) no coat
    nt = m.node_tree; bs = nt.nodes['Principled BSDF']                 # pebble grain: Voronoi cells about 1.2 mm
    if 'spec' in p:                                                    # (16:16) a dry leather's weaker specular
        bs.inputs['Specular IOR Level'].default_value = p['spec']
    tc = nt.nodes.new('ShaderNodeTexCoord'); vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'
    vo.inputs['Scale'].default_value = 800.0; nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.7; bp.inputs['Distance'].default_value = 0.0004
    nt.links.new(vo.outputs['Distance'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], bs.inputs['Normal'])
    o = obj(bpy, name, bm, m, smooth=True)
    if v2:                                               # the opening line's shadowed gap, a dark band in the groove
        o.data.materials.append(mat(bpy, name + '-seam', '#050506', 0.9))
        for f_ in o.data.polygons:
            if abs(f_.center.z - (zs - zf)) < sw / 2:
                f_.material_index = 1
    return _place([o], tuple(p['position']), p.get('rotate', 0.0))

def core_foot(bpy, name, p, kit):
    """(K2 re-preview critic, fix 1: an untinted light line under the Core's base, from its open bottom through the 0.2 mm
    lift) the product's closed bottom (companions/ip/core/core-7-bottom.png): a dark felt foot disc, r 70 mm (5 mm inside
    the base's 75 mm foot), 2.15 mm thick, under the base; the Core stands 2 mm up on it, so the disc's top is 0.05 mm
    under the acrylic foot ring and closes the bottom. `position` [x, y, z] the surface under it."""
    r, h = p.get('r', 0.070), p.get('h', 0.00215)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=96, radius1=r, radius2=r, depth=h)
    for v in bm.verts:
        v.co.z += h / 2
    o = obj(bpy, name, bm, mat(bpy, name + '-felt', p.get('color', '#151413'), 0.95, noise_bump=0.2), smooth=True)
    return _place([o], tuple(p['position']), 0.0)
