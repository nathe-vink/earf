"""The intersection audit (the coordinator, 2026-12-15: four props passed through others in two days and only eyes
caught them: plant clumps through walls, sleeves through a print, jackets sunk in a rug, a Core inside two books).

Every renderable mesh is put in a group: a product block's pieces, or a set prop's pieces (support.groups_from_scene,
an ext prop split into the things that stand apart); an object no prop made is its own group. Pieces of one group are
built together on purpose and are not checked against each other. For every pair of objects in different groups whose
world bounding boxes overlap, the two evaluated meshes' BVH trees are tested for triangle overlap; where they cross,
the penetration is measured: each vertex of the crossing triangles that lies behind the other mesh's nearest surface
(inside it), and how far. A pair that goes in by more than `tol` (1 mm) is a clash; a resting contact within it is not.

    render.py SHOT --out X --clash            writes X.clash.json, prints CLASH lines; no render
"""
import os

from mathutils import Vector
from mathutils.bvhtree import BVHTree


def _world(bpy, dg, o):
    oe = o.evaluated_get(dg)
    try:
        me = oe.to_mesh()
    except RuntimeError:
        return None
    me.calc_loop_triangles()
    mw = oe.matrix_world
    V = [mw @ v.co for v in me.vertices]
    T = [tuple(t.vertices) for t in me.loop_triangles]
    oe.to_mesh_clear()
    if not T:
        return None
    lo = Vector([min(v[i] for v in V) for i in range(3)]); hi = Vector([max(v[i] for v in V) for i in range(3)])
    return {'V': V, 'T': T, 'lo': lo, 'hi': hi, 'bvh': None}


def _tree(m):
    if m['bvh'] is None:
        m['bvh'] = BVHTree.FromPolygons(m['V'], m['T'], all_triangles=True)
    return m['bvh']


def _inside(tb, v):
    """Ray parity: an odd number of crossings of the other mesh along a skew ray means the point is inside it (sound for
    closed meshes; an open sheet seldom gives a false inside, and only for points close behind it)."""
    d = Vector((0.5774, 0.5803, 0.5745)).normalized(); o = v.copy(); n = 0
    for _ in range(64):
        loc, _nn, _i, dist = tb.ray_cast(o, d)
        if loc is None:
            break
        n += 1; o = loc + d * 1e-6
    return n % 2 == 1


def _depth(a, b, pairs, side):
    """How far the crossing triangles' vertices of `a` lie inside `b` (by ray parity), to b's nearest surface, metres,
    and the deepest vertex."""
    tb = _tree(b); worst = (0.0, None); seen = set()
    for p in pairs:
        for vi in a['T'][p[side]]:
            if vi in seen:
                continue
            seen.add(vi); v = a['V'][vi]
            if not all(b['lo'][k] <= v[k] <= b['hi'][k] for k in range(3)) or not _inside(tb, v):
                continue
            loc, _n, _i, d = tb.find_nearest(v)
            if loc is not None and d > worst[0]:
                worst = (d, v)
    return worst


def _merge(groups, pad=0.002):
    """Product groups whose pieces' boxes meet are one product (a speaker drawn from two blocks: its cabinet and its
    pod): their fits are the product's CAD, not a set's."""
    from mathutils import Vector as V_
    bb = []
    for lbl, objs in groups:
        ws = [o.matrix_world @ V_(c) for o in objs if o.type == 'MESH' for c in o.bound_box]
        bb.append(([min(w[i] for w in ws) for i in range(3)], [max(w[i] for w in ws) for i in range(3)]) if ws else None)
    par = list(range(len(groups)))
    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    for i in range(len(groups)):
        for j in range(i + 1, len(groups)):
            if bb[i] and bb[j] and all(bb[i][0][k] <= bb[j][1][k] + pad and bb[j][0][k] <= bb[i][1][k] + pad for k in range(3)):
                par[f(i)] = f(j)
    return [f(i) for i in range(len(groups))]


def check(bpy, groups, tol=0.001, pad=0.0005, boxes=(), lamps=(), inside=(), soft=(), soft_cap=0.010, rest=True, hung=(), walls=None, hung_lamps=()):
    """`groups`: the product blocks' pieces [(label, objs)], merged where they meet. Set props by their objects' names
    (propNN-kit...: one group per prop, an ext's pieces together). `lamps`: [(label, x, y, z0, z1, r)], the family's
    lamps (their parts carry no prop tag): an untagged part inside one's cylinder is that lamp's. Everything else
    untagged is the room builder's shell, one group. `boxes`: objects of plain box props (boards): two boards that
    meet are a joint, as a cabinet's are (the built-in, the credenza), listed apart under 'joints', not counted.
    `inside`: pairs of prop indices (i, j), prop i standing in container j (twigs in a glass of water, kept inside its
    bore by construction): the audit cannot tell a hollow's cavity from its wall, so these are listed apart under
    'contained', not counted. `soft`: prop indices of upholstery and soft things (a sofa, cushions, a book left on a
    seat): two of them pressing in by up to `soft_cap` (10 mm) is compression, listed under 'soft', not counted;
    anything hard into anything stays a clash."""
    import re
    dg = bpy.context.evaluated_depsgraph_get()
    gid, label = {}, {}
    root = _merge(groups)
    for k, (lbl, objs) in enumerate(groups):
        for o in objs:
            gid.setdefault(o.name, ('product', root[k])); label.setdefault(o.name, lbl)
    meshes = {}
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.hide_render or not o.visible_get() or o.get('engine_light') or o.get('engine_light_body'):
            continue
        m = _world(bpy, dg, o)
        if not m:
            continue
        meshes[o.name] = m
        if o.name in gid:
            continue
        mt = re.match(r'prop(\d+)-', o.name)
        if mt:
            gid[o.name] = ('prop', int(mt.group(1))); label[o.name] = 'prop' + mt.group(1); continue
        c = (m['lo'] + m['hi']) / 2
        for li, (ll, x, y, z0, z1, r) in enumerate(lamps):
            if (c.x - x) ** 2 + (c.y - y) ** 2 <= r * r and z0 <= c.z <= z1:
                gid[o.name] = ('lamp', li); label[o.name] = ll; break
        else:
            gid[o.name] = 'room'; label[o.name] = 'room shell'
    names = sorted(meshes, key=lambda n: meshes[n]['lo'].x)
    out, joints, held, squash, tested = [], [], [], [], 0
    soft = {('prop', i) for i in soft}
    inside = {frozenset((('prop', i), ('prop', j))) for i, j in inside}
    for i, na in enumerate(names):
        A = meshes[na]
        for nb in names[i + 1:]:
            B = meshes[nb]
            if B['lo'].x > A['hi'].x + pad:
                break
            if gid[na] == gid[nb]:
                continue
            if any(B['lo'][k] > A['hi'][k] + pad or A['lo'][k] > B['hi'][k] + pad for k in (1, 2)):
                continue
            tested += 1
            pairs = _tree(A).overlap(_tree(B))
            if not pairs:
                continue
            d, at = max(_depth(A, B, pairs, 0), _depth(B, A, pairs, 1), key=lambda t: t[0])
            if d > tol:
                (joints if na in boxes and nb in boxes else held if frozenset((gid[na], gid[nb])) in inside
                 else squash if gid[na] in soft and gid[nb] in soft and d <= soft_cap else out).append({'a': na, 'a_group': label[na], 'b': nb, 'b_group': label[nb], 'depth_mm': round(d * 1000, 1), 'at': [round(c, 3) for c in at],
                            'crossing_tris': len(pairs)})
    out.sort(key=lambda r: -r['depth_mm']); joints.sort(key=lambda r: -r['depth_mm'])
    fl = rests(bpy, meshes, gid, label, {('prop', i) for i in hung} | {('lamp', i) for i in hung_lamps}, walls,
               joined={gid[r['a']] for r in joints} | {gid[r['b']] for r in joints},
               held={gid[r['a']] for r in squash + held} | {gid[r['b']] for r in squash + held}) if rest else []
    return {'floating': fl, 'floats': len(fl), 'tol_mm': tol * 1000, 'pairs_tested': tested, 'clashes': len(out), 'worst': out, 'joints': joints, 'contained': held, 'soft': squash}


def rests(bpy, meshes, gid, label, skip_groups=(), walls=None, tol=0.003, band=0.003, samples=64, hover=0.03, joined=(), held=()):
    """What each thing stands on (round 7, the coordinator: the clash audit cannot see a thing floating, as the
    credenza's plinth did over the rug's end). For every group but the room shell and those in `skip_groups` (things
    hung, draped or held: a painting, a pendant, a curtain, a throw), points on its underside (the vertices and face
    centres within `band` of its lowest point, and 5 mm in from their corners) are tested: a point bears if some other thing lies within `tol` of it, or
    a ray cast down from `tol` above it meets another thing within `tol` below. A group none of whose points bears is
    FLOATING; one with 10 % or more of its points hovering (clear by 5 mm to `hover`, 3 cm: the
    gap of a rug's thickness, a missed seat) HOVERS. A board spanning between supports (its middle over a 30 cm drop)
    is neither; nor is a board held in a joint (`joined`: groups with a board joint), a soft thing pressed into
    upholstery or a thing in a container (`held`), or the ground itself."""
    V, T, own = [], [], []
    for n, m in meshes.items():
        b = len(V); V += m['V']; T += [(a + b, c + b, d + b) for a, c, d in m['T']]; own += [gid[n]] * len(m['T'])
    tree = BVHTree.FromPolygons(V, T, all_triangles=True)
    by = {}
    for n, m in meshes.items():
        if gid[n] == 'room' or gid[n] in skip_groups or gid[n] in joined or gid[n] in held:
            continue
        by.setdefault(gid[n], []).append(n)
    down = Vector((0, 0, -1)); out = []
    for g, names in by.items():
        z0 = min(meshes[n]['lo'].z for n in names)
        if z0 < -0.005:                                         # the ground itself
            continue
        pts = []                                            # the underside: down-facing faces near the lowest point
        for n in names:
            m = meshes[n]
            for t in m['T']:
                a, b_, c = (m['V'][k] for k in t)
                if max(a.z, b_.z, c.z) <= z0 + band and (b_ - a).cross(c - a).normalized().z < -0.5:
                    ctr = (a + b_ + c) / 3; pts.append(ctr)
                    for q in (a, b_, c):                    # and 5 mm in from each corner, where a board meets its supports
                        dv = ctr - q
                        if dv.length > 0.006:
                            pts.append(q + dv.normalized() * 0.005)
        if not pts:                                         # no face looks down (a thin edge stands on): its low vertices
            pts = [v for n in names for v in meshes[n]['V'] if v.z <= z0 + 0.0005]
        if not pts:
            continue
        step = max(1, len(pts) // samples); pts = pts[::step]
        if walls and all(min(abs(q.x - walls[0]), abs(q.x - walls[2]), abs(q.y - walls[1]), abs(q.y - walls[3])) < 0.03 for q in pts):
            continue
        bear, hov, gaps = 0, 0, []
        for q in pts:
            if any(own[i] != g for _l, _n, i, _d in tree.find_nearest_range(q, tol)):
                bear += 1; continue
            o = q + Vector((0, 0, tol)); gap = None
            for _ in range(16):
                loc, _n, i, d = tree.ray_cast(o, down)
                if loc is None:
                    break
                if own[i] == g:
                    o = loc + down * 1e-5; continue
                gap = q.z - loc.z; loc_hit = (round(loc.z, 4), [k for k, v in gid.items() if v == own[i]][:1]); break
            gap = 9.0 if gap is None else gap
            gaps.append(gap)
            if gap <= tol:
                bear += 1
            elif 0.005 < gap <= hover:                     # 3-5 mm: a rounded underside's own curve, not a hover
                hov += 1
                if os.environ.get('CLASH_DEBUG') and os.environ['CLASH_DEBUG'] in label[names[0]]:
                    print('HOVERPT', label[names[0]], tuple(round(c, 4) for c in q), 'gap', round(gap, 4), 'over', loc_hit)
        n_ = len(pts)
        if bear == 0 or hov / n_ >= 0.10:
            out.append({'group': label[names[0]], 'objects': names[:4], 'state': 'floating' if bear == 0 else 'hovers',
                        'bears': round(bear / n_, 2), 'hovering': round(hov / n_, 2),
                        'min_gap_mm': round(min(gaps) * 1000, 1) if gaps else None, 'z': round(z0, 4)})
    out.sort(key=lambda r: (r['state'], r['bears']))
    return out
