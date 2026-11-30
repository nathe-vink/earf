"""Drawings to build from, for any product: A3 sheets projected from the same solids as the cut files (hidden-line
removal on the CAD), dimensioned, numbered and titled, in one PDF.

Sheets, in order:
  1  General arrangement: front, right side and top at one standard scale, the overall sizes, the section line
  2  Section A-A: the product cut down its middle and seen from the right, cut faces hatched part by part
  3  Exploded view, each part ballooned with its line on the parts list
  4+ Sheet parts: the plain panels on one sheet; every panel with holes or pockets on its own, flat as the router sees
     it from its outer face, each feature marked and listed (size, centre from the lower-left corner, depth)
  .  Printed and machined parts, one per parts-list line, three views with hidden lines and their sizes
  .  The parts list (from bom.py) and the product's notes

    drawings.write(product, parts, recs, bom_rows, out)  ->  drawings/<name>-sheets.pdf and sheet-N.png

Conventions: millimetres, first-angle projection, views named for where they are seen from; every text 2.5 mm or more.
"""
import datetime, math, os, textwrap

import numpy as np

from model import Sheet, Printed, Machined, Bought

A3 = (420.0, 297.0)
PT = 72 / 25.4
INK, RED, CUT, POCKET = '#1a1a1a', '#b03030', '#e9e1d2', '#cdbfa6'
MIN_PT = 7.1                       # 2.5 mm text
PATTERN = 8                        # more alike features than this on a panel are a pattern: one mark, one table row
SCALES = [1, 2, 5, 10, 20, 50]
VIEWS = {
    'front': ((0, -1, 0), (0, 0, 1)),
    'back': ((0, 1, 0), (0, 0, 1)),
    'left': ((-1, 0, 0), (0, 0, 1)),
    'right': ((1, 0, 0), (0, 0, 1)),
    'top': ((0, 0, 1), (0, 1, 0)),
    'iso': ((1, -1.2, 0.9), (0, 0, 1)),
}


def basis(view):
    d, up = (np.array(v, float) for v in VIEWS[view])
    d /= np.linalg.norm(d)
    up = up - d * (up @ d); up /= np.linalg.norm(up)
    return np.cross(up, d), up


def to2d(view, pts):
    X, Y = basis(view)
    return np.c_[np.asarray(pts, float) @ X, np.asarray(pts, float) @ Y]


ANALYTIC = ('PLANE', 'CYLINDER', 'CONE', 'SPHERE', 'TORUS')


def _seams(shapes, view, edge_on=True, analytic=False):
    """The seams of closed faces (where a lofted or revolved surface meets itself), projected: no edge a drawing
    shows, but hidden-line removal draws a spline surface's seam as a line. A seam that lies on the face's silhouette
    in this view (the face turned edge-on to the eye along it) is the outline there, and stays, unless `edge_on` is
    False (the mesh pass draws outlines of its own). Analytic faces' seams only with `analytic` (the exact algorithm
    leaves them out itself)."""
    from OCP.BRep import BRep_Tool
    d = np.array(VIEWS[view][0], dtype=float); d /= np.linalg.norm(d)
    out = []
    for s in shapes:
        for f in s.faces():
            if f.geom_type.name in ANALYTIC and not analytic:
                continue
            for e in f.edges():
                if BRep_Tool.IsClosed_s(e.wrapped, f.wrapped):
                    n = int(min(2000, max(60, e.length / 0.4)))         # dense: the test is distance to its points
                    pts = [e.position_at(t) for t in np.linspace(0, 1, n)]
                    if edge_on:
                        try:
                            facing = [abs(np.dot([v.X, v.Y, v.Z], d)) for v in (f.normal_at(p) for p in pts[1:-1:max(1, n // 9)])]
                        except Exception:
                            facing = [1.0]
                        if np.median(facing) < 0.15:
                            continue              # edge-on: the seam is the silhouette in this view
                    out.append(to2d(view, [[p.X, p.Y, p.Z] for p in pts]))
    return out


def _projector(view):
    from OCP.HLRAlgo import HLRAlgo_Projector
    from OCP.gp import gp_Ax2
    from build123d import Vector
    d, up = VIEWS[view]
    n = Vector(d).normalized()
    return HLRAlgo_Projector(gp_Ax2(Vector(0, 0, 0).to_pnt(), n.to_dir(), Vector(up).normalized().cross(n).to_dir()))


def _curved(s):
    """Whether a shape has a face that is not plane, cylinder, cone, sphere or torus (a lofted waveguide's shell)."""
    return any(f.geom_type.name not in ANALYTIC for f in s.faces())


def _hlr_kinds(comp, view, hidden):
    """OpenCascade's exact hidden-line removal with its kinds kept apart (build123d's Drawing merges them): the edges, sharp
    and smooth, as Compounds (or None), and the outlines (a curved face's silhouette) as 2D polylines, visible and
    hidden. An outline is never a seam, even where a seam projects onto it, so only the edges are tested for seams."""
    from OCP.BRepLib import BRepLib
    from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
    from build123d import Compound, Shape
    from build123d.geometry import TOLERANCE
    algo = HLRBRep_Algo(); algo.Add(comp.wrapped)
    algo.Projector(_projector(view))
    algo.Update(); algo.Hide()
    h = HLRBRep_HLRToShape(algo)

    def kind(*cs):
        cs = [c for c in cs if not c.IsNull()]
        for c in cs:
            BRepLib.BuildCurves3d_s(c, TOLERANCE)
        return Compound([Shape(c) for c in cs]) if cs else None
    edges = kind(h.VCompound(), h.Rg1LineVCompound())
    h_edges = kind(h.HCompound()) if hidden else None
    out_v = _edge_lines(kind(h.OutLineVCompound()))
    out_h = _edge_lines(kind(h.OutLineHCompound())) if hidden else []
    return edges, h_edges, out_v, out_h


# Shapes with a spline face (round 11, the critic of barkhorn's look book: "the broken underside contour of the horn",
# "stray ticks", "the wobbly hand-traced outline of the plan view"). The exact algorithm finds no silhouette on a lofted
# spline face, so it neither draws a waveguide's shell nor hides what lies behind it: the cabinet's edges ran on under
# the horn in the plan, and the rim of a cavity inside the horn showed through as a tick. Such views are drawn from
# meshes of copies of the shapes instead (OpenCascade's polygonal algorithm), which hides behind any surface. Its
# silhouettes flicker where a surface turns edge-on, so the outline round each curved shape is traced from its mesh
# filled on a raster (hidden where a line from the eye meets another shape first), the pass's own copy of that outline
# taken out, and in the rest a short hidden stretch between two visible ends bridged where no other shape covers it.
MESH_MM, MESH_ANGLE = 0.25, 0.08    # the mesh's chord and angle deflection (mm, rad)
FOOT_PX, NEAR_MM = 0.25, 4.0        # the outline's raster pixel (mm); the pass's silhouettes nearer to it, along it, dropped
BRIDGE_MM, STRAY_MM, EASE_MM, MEET_MM = 80.0, 30.0, 6.0, 1.5


def _length(q):
    return float(np.hypot(*np.diff(q, axis=0).T).sum()) if len(q) > 1 else 0.0


def _resample(q, step):
    """A polyline with points every `step` mm along it (its ends kept)."""
    q = np.asarray(q, float)
    L = _length(q)
    if L == 0:
        return q[:1]
    t = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
    ts = np.linspace(0, L, max(int(np.ceil(L / step)) + 1, 2))
    return np.stack([np.interp(ts, t, q[:, 0]), np.interp(ts, t, q[:, 1])], axis=1)


def _tangents(r):
    t = np.gradient(r, axis=0)
    return t / np.maximum(np.hypot(*t.T), 1e-12)[:, None]


def _runs(flags):
    """The (start, stop) of each run of true flags."""
    out, a = [], None
    for i, f in enumerate(list(flags) + [False]):
        if f and a is None:
            a = i
        elif not f and a is not None:
            out.append((a, i)); a = None
    return out


def _join(lines, tol):
    """Polylines joined where an end of one lies within `tol` of an end of another (the nearest end first)."""
    lines = [np.asarray(q, float) for q in lines if len(q) > 1]
    if len(lines) < 2:
        return lines
    key = lambda p: (int(p[0] // tol), int(p[1] // tol))
    grid = {}
    for i, q in enumerate(lines):
        for e in (0, -1):
            grid.setdefault(key(q[e]), []).append((i, e))
    alive = [True] * len(lines)

    def partner(p):
        kx, ky, best = *key(p), None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j, f in grid.get((kx + dx, ky + dy), ()):
                    dd = float(np.hypot(*(p - lines[j][f]))) if alive[j] else 9e9
                    if dd <= tol and (best is None or dd < best[0]):
                        best = (dd, j, f)
        return best
    out = []
    for i in range(len(lines)):
        if not alive[i]:
            continue
        alive[i] = False
        q = lines[i]
        for tail in (True, False):
            while (b := partner(q[-1] if tail else q[0])) is not None:
                _, j, f = b
                alive[j] = False
                r = lines[j] if (f == 0) == tail else lines[j][::-1]
                q = np.vstack([q, r[1:]]) if tail else np.vstack([r[:-1], q])
        out.append(q)
    return out


def _ease(q, mm):
    """A polyline resampled every millimetre and averaged over `mm` of its length (its ends kept)."""
    L = _length(q)
    if L < 2 * mm or len(q) < 3:
        return q
    r = _resample(q, L / max(int(L), 3))
    k = max(int(mm), 1)
    out = r.copy()
    c = np.cumsum(np.vstack([np.zeros((1, 2)), r]), axis=0)
    out[k:len(r) - k] = (c[2 * k + 1:] - c[:len(r) - 2 * k]) / (2 * k + 1)
    return out


def _apart(lines, F, near):
    """`lines` with the stretches that run along the polylines F (nearer to them than `near`, in their direction)
    taken out."""
    from scipy.spatial import cKDTree
    F = [r for r in (_resample(f, 0.5) for f in F) if len(r) > 1]
    if not F or not lines:
        return lines
    B, TB = np.vstack(F), np.vstack([_tangents(f) for f in F])
    tree = cKDTree(B)
    out = []
    for q in lines:
        r = _resample(q, 0.5)
        if len(r) < 2:
            continue
        dist, j = tree.query(r, distance_upper_bound=near)
        along = np.zeros(len(r), bool)
        hit = np.isfinite(dist)
        along[hit] = np.abs((_tangents(r)[hit] * TB[j[hit]]).sum(axis=1)) > 0.8
        out += [r[a:b] for a, b in _runs(~along) if b - a >= 5]           # 2 mm or more
    return out


def _dedupe(lines, over=(), tol=0.45):
    """`lines` with what lies on `over`, or on what of themselves came before (longest first), taken out (within `tol`,
    point by point every half millimetre): a dashed line drawn over a copy of itself, or under a visible line, reads
    solid. The mesh pass chains edges that project onto each other (a hole's two rims seen end on) into one line."""
    cells = {}
    key = lambda p: (int(p[0] // tol), int(p[1] // tol))

    def near(p):
        kx, ky = key(p)
        return any((r[0] - p[0]) ** 2 + (r[1] - p[1]) ** 2 < tol * tol
                   for dx in (-1, 0, 1) for dy in (-1, 0, 1) for r in cells.get((kx + dx, ky + dy), ()))
    for q in over:
        for p in _resample(q, 0.5):
            cells.setdefault(key(p), []).append(p)
    out = []
    for q in sorted(lines, key=_length, reverse=True):
        r, free = _resample(q, 0.5), []
        for p in r:
            free.append(not near(p))
            if free[-1]:
                cells.setdefault(key(p), []).append(p)
        out += [r[a:b] for a, b in _runs(free) if b - a >= 5]
    return out


def _triangles(m):
    """A meshed shape's triangles: its points (n, 3) and their index triples (k, 3)."""
    from OCP.BRep import BRep_Tool
    from OCP.TopAbs import TopAbs_FACE
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopoDS import TopoDS
    P, T, n = [], [], 0
    ex = TopExp_Explorer(m, TopAbs_FACE)
    while ex.More():
        loc = TopLoc_Location()
        t = BRep_Tool.Triangulation_s(TopoDS.Face(ex.Current()), loc)
        if t is not None:
            tr = loc.Transformation()
            P.append([(p.X(), p.Y(), p.Z()) for p in (t.Node(i).Transformed(tr) for i in range(1, t.NbNodes() + 1))])
            T.append(np.array([[t.Triangle(i).Value(j) for j in (1, 2, 3)] for i in range(1, t.NbTriangles() + 1)]) - 1 + n)
            n += t.NbNodes()
        ex.Next()
    return np.array([p for ps in P for p in ps], float), np.vstack(T)


def _footprint(m, view):
    """The outline round a meshed shape seen from `view`: its triangles projected and filled on a raster of FOOT_PX mm,
    the filled area's edge traced (closed 2D polylines); and the raster (cells, origin, pixel) to test points with."""
    import contourpy
    from PIL import Image, ImageDraw
    P, T = _triangles(m)
    Q = to2d(view, P)
    lo = Q.min(axis=0) - 4 * FOOT_PX
    W, H = (np.ceil((Q.max(axis=0) - lo) / FOOT_PX) + 5).astype(int)
    im = Image.new('1', (int(W), int(H)), 0)
    draw = ImageDraw.Draw(im)
    for tri in ((Q[T] - lo) / FOOT_PX).reshape(-1, 6).tolist():
        draw.polygon(tri, fill=1, outline=1)
    A = np.asarray(im, bool)
    lines = contourpy.contour_generator(z=A.astype(float)).lines(0.5)
    return [lo + np.asarray(q) * FOOT_PX for q in lines if len(q) >= 8], (A, lo, FOOT_PX)


class _Rays:
    """Lines from the eye through points of a view, met with the shapes' surfaces: what lies in front of what."""

    def __init__(self, shapes, view):
        self.shapes = shapes
        d = np.array(VIEWS[view][0], float); self.d = d / np.linalg.norm(d)
        self.X, self.Y = basis(view)
        self.box, self.depth, self.ix = [], [], {}
        for s in shapes:
            bb = s.bounding_box()
            C = np.array([[x, y, z] for x in (bb.min.X, bb.max.X) for y in (bb.min.Y, bb.max.Y) for z in (bb.min.Z, bb.max.Z)])
            q = to2d(view, C)
            self.box.append((q.min(axis=0) - 1.0, q.max(axis=0) + 1.0))
            self.depth.append((float((C @ self.d).min()), float((C @ self.d).max())))

    def hits(self, i, p):
        """How far toward the eye shape i's surface meets the line through the view's point p."""
        lo, hi = self.box[i]
        if not (lo[0] <= p[0] <= hi[0] and lo[1] <= p[1] <= hi[1]):
            return []
        from OCP.gp import gp_Dir, gp_Lin, gp_Pnt
        from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
        if i not in self.ix:
            self.ix[i] = IntCurvesFace_ShapeIntersector(); self.ix[i].Load(self.shapes[i].wrapped, 1e-4)
        o = p[0] * self.X + p[1] * self.Y
        ix = self.ix[i]
        ix.Perform(gp_Lin(gp_Pnt(*o), gp_Dir(*self.d)), -1e7, 1e7)
        return [ix.WParameter(j) for j in range(1, ix.NbPnt() + 1)] if ix.IsDone() else []

    def before(self, k):
        """The other shapes that could lie in front of shape k somewhere."""
        return [i for i in range(len(self.shapes)) if i != k and self.depth[i][1] > self.depth[k][0] + 1e-3]

    def covered(self, p, k):
        return any(self.hits(i, p) for i in self.before(k))

    def unhidden(self, F, k, raster):
        """The stretches of shape k's outline F that no other shape hides: each point nudged into the shape, hidden
        where another shape's surface on the line through it lies nearer the eye than shape k's own."""
        others = self.before(k)
        if not others:
            return F
        A, lo, px = raster

        def inside(p):
            c, r = np.round((p - lo) / px).astype(int)
            return 0 <= r < A.shape[0] and 0 <= c < A.shape[1] and A[r, c]
        out = []
        for f in F:
            r = _resample(f, 1.0)
            if len(r) < 2:
                continue
            seen = []
            for p, t in zip(r, _tangents(r)):
                n = np.array([-t[1], t[0]]) * 0.4
                q = p + n if inside(p + n) else p - n
                own = self.hits(k, q)
                near = max(own) if own else -9e9
                seen.append(not any(h and max(h) > near + 0.05 for h in (self.hits(i, q) for i in others)))
            out += [r[a:b] for a, b in _runs(seen) if b - a >= 2]
        return out


def _bridged(vis, hid, k, rays):
    """Shape k's visible lines joined end to end, a short hidden stretch whose both ends meet visible ends bridged where
    no other shape covers it (there the mesh pass's visibility flickered)."""
    vis = _join(vis, 1.0)
    ends = [q[i] for q in vis for i in (0, -1)]
    for h in hid:
        if _length(h) <= BRIDGE_MM and all(min((np.hypot(*(h[i] - e)) for e in ends), default=9e9) <= MEET_MM for i in (0, -1)):
            mid = _resample(h, max(_length(h) / 2, 1e-3))
            if not rays.covered(mid[len(mid) // 2], k):
                vis.append(h)
    return _join(vis, MEET_MM)


def _hlr_mesh(shapes, view, hidden):
    """Hidden-line removal over meshes of copies of the shapes (see MESH_MM above): visible and hidden 2D polylines,
    seams left out."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Copy
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.HLRBRep import HLRBRep_PolyAlgo, HLRBRep_PolyHLRToShape
    pa, copies = HLRBRep_PolyAlgo(), []
    for s in shapes:
        m = BRepBuilderAPI_Copy(s.wrapped).Shape()
        BRepMesh_IncrementalMesh(m, MESH_MM, False, MESH_ANGLE, True)
        pa.Load(m); copies.append(m)
    pa.Projector(_projector(view)); pa.Update()
    ph = HLRBRep_PolyHLRToShape(); ph.Update(pa)
    seams = _seams(shapes, view, analytic=True)
    rays = _Rays(shapes, view)
    vis, hid = [], []
    for k, (s, m) in enumerate(zip(shapes, copies)):
        ev = _apart(_mesh_lines(ph.VCompound(m)) + _mesh_lines(ph.Rg1LineVCompound(m)), seams, 0.6)
        eh = _apart(_mesh_lines(ph.HCompound(m)) + _mesh_lines(ph.Rg1LineHCompound(m)), seams, 0.6)
        ov, oh = _mesh_lines(ph.OutLineVCompound(m)), _mesh_lines(ph.OutLineHCompound(m))
        foot = []
        if _curved(s):
            F, raster = _footprint(m, view)
            ov, oh, ev = _apart(ov, F, NEAR_MM), _apart(oh, F, NEAR_MM), _apart(ev, F, 1.0)
            foot = [_ease(q, 1.0) for q in rays.unhidden(F, k, raster)]
        vis += _bridged(ev, eh, k, rays) + [_ease(q, EASE_MM) for q in _bridged(ov, oh, k, rays)] + foot
        hid += eh + oh
    return [_thin(q, 0.05) for q in vis], ([_thin(q, 0.05) for q in _join(_dedupe(hid, vis), 1.0)] if hidden else [])


def _edge_lines(c):
    """A Compound's edges as 2D polylines, curves sampled about every millimetre."""
    out = []
    if c is None:
        return out
    for e in c.edges():
        L = e.length
        if L < 0.2:
            continue
        n = 2 if e.geom_type.name == 'LINE' else int(min(240, max(6, L / 1.0)))
        try:
            out.append(np.array([[p.X, p.Y] for p in (e.position_at(t) for t in np.linspace(0, 1, n))]))
        except Exception:                       # an HLR piece arc length cannot place (round 5's horn): its own parameter
            from OCP.BRepAdaptor import BRepAdaptor_Curve
            ad = BRepAdaptor_Curve(e.wrapped)
            ts = np.linspace(ad.FirstParameter(), ad.LastParameter(), n)
            out.append(np.array([[ad.Value(t).X(), ad.Value(t).Y()] for t in ts]))
    return out


def _mesh_lines(c, tol=0.05):
    """A mesh pass's outline (a compound of short straight pieces) as 2D polylines: the pieces joined end to end, then
    thinned to within `tol` of the line they make."""
    from collections import defaultdict, deque
    from OCP.BRep import BRep_Tool
    from OCP.TopAbs import TopAbs_EDGE
    from OCP.TopExp import TopExp, TopExp_Explorer
    from OCP.TopoDS import TopoDS
    if c.IsNull():
        return []
    segs = []
    ex = TopExp_Explorer(c, TopAbs_EDGE)
    while ex.More():
        e = TopoDS.Edge(ex.Current())
        a, b = BRep_Tool.Pnt_s(TopExp.FirstVertex_s(e)), BRep_Tool.Pnt_s(TopExp.LastVertex_s(e))
        if abs(a.X() - b.X()) + abs(a.Y() - b.Y()) > 1e-6:
            segs.append(((a.X(), a.Y()), (b.X(), b.Y())))
        ex.Next()
    key = lambda q: (round(q[0] * 1000), round(q[1] * 1000))
    ends = defaultdict(list)
    for i, (a, b) in enumerate(segs):
        ends[key(a)].append((i, 1)); ends[key(b)].append((i, 0))
    used = [False] * len(segs)
    lines = []
    for i in range(len(segs)):
        if used[i]:
            continue
        used[i] = True
        line = deque(segs[i])
        for forward in (True, False):
            while True:
                q = line[-1] if forward else line[0]
                nxt = next(((j, k) for j, k in ends[key(q)] if not used[j]), None)
                if nxt is None:
                    break
                j, k = nxt; used[j] = True
                r = segs[j][k]                 # the piece's far end
                line.append(r) if forward else line.appendleft(r)
        P = np.array(line)
        if np.hypot(*np.diff(P, axis=0).T).sum() >= 0.2:
            lines.append(_thin(P, tol))
    return lines


def _thin(P, tol):
    """Douglas-Peucker: the fewest of a polyline's points that keep it within `tol`."""
    if len(P) < 3:
        return P
    keep = np.zeros(len(P), bool); keep[0] = keep[-1] = True
    stack = [(0, len(P) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        a, ab = P[i], P[j] - P[i]
        seg = P[i + 1:j] - a
        L = np.hypot(*ab)
        dist = np.hypot(*seg.T) if L < 1e-12 else np.abs(ab[0] * seg[:, 1] - ab[1] * seg[:, 0]) / L
        k = int(np.argmax(dist))
        if dist[k] > tol:
            m = i + 1 + k; keep[m] = True; stack += [(i, m), (m, j)]
    return P[keep]


def hlr(shapes, view, hidden=False):
    """Visible (and hidden) edges seen from `view`, as 2D polylines in the view's frame (orthographic, origin at the
    world origin; the same frame as to2d). Seams of spline surfaces are left out; outlines are always kept. Shapes with
    a spline face are drawn from meshes (see MESH_MM above)."""
    from build123d import Compound
    shapes = list(shapes)
    if any(_curved(s) for s in shapes):
        vis, hid = _hlr_mesh(shapes, view, hidden)
        return _drop_slivers(vis), hid
    v_edges, h_edges, v_out, h_out = _hlr_kinds(Compound(children=shapes), view, hidden)
    seams = _seams(shapes, view)
    S = np.vstack(seams) if seams else None

    def on_seam(q):
        dd = np.sqrt(((q[:, None, :] - S[None, :, :]) ** 2).sum(axis=2)).min(axis=1)
        return float(dd.max()) < 0.6

    def edges(c):
        out = []
        for q in _edge_lines(c):
            if S is not None and on_seam(np.linspace(q[0], q[-1], 8) if len(q) == 2 else q[::max(1, len(q) // 12)]):
                continue
            out.append(q)
        return out
    return edges(v_edges) + v_out, (edges(h_edges) + h_out if hidden else [])


def _drop_slivers(lines, short=STRAY_MM, touch=2.0):
    """Lines shorter than `short` that touch no other line (neither end within `touch` of another line's points; a
    copy of the same line does not count)."""
    pts = [np.asarray(q, float) for q in lines]
    out = []

    def along(q, r):                                 # every point of r lies on q
        return float(np.hypot(*(r[:, None, :] - q[None, :, :]).transpose(2, 0, 1)).min(axis=1).max()) < 1.0
    for i, q in enumerate(pts):
        if _length(q) < short:
            rest = [r for j, r in enumerate(pts) if j != i and not (_length(r) < short + 2 and (along(q, r) or along(r, q)))]
            R = np.vstack(rest) if rest else np.zeros((0, 2))
            if len(R) and all(float(np.hypot(*(R - q[k]).T).min()) > touch for k in (0, -1)):
                continue
        out.append(q)
    return out


def fit_scale(w, h, box_w, box_h):
    """The largest standard reduction (1:n) at which a w x h model fits a box_w x box_h area of paper."""
    for n in SCALES:
        if w / n <= box_w and h / n <= box_h:
            return n
    return SCALES[-1]


def _bounds(polys):
    P = np.vstack(polys) if polys else np.zeros((1, 2))
    return P.min(axis=0), P.max(axis=0)


class Page:
    def __init__(self, product, number, total, title):
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        from matplotlib.patches import Rectangle
        self.plt = plt
        self.fig = plt.figure(figsize=(A3[0] / 25.4, A3[1] / 25.4))
        self.ax = self.fig.add_axes([0, 0, 1, 1]); ax = self.ax
        ax.set_xlim(0, A3[0]); ax.set_ylim(0, A3[1]); ax.set_aspect('equal'); ax.axis('off')
        ax.add_patch(Rectangle((10, 10), A3[0] - 20, A3[1] - 20, fill=False, lw=0.6 * PT, ec=INK))
        self.product, self.number, self.total, self.title = product, number, total, title
        self.style = dict(getattr(product, 'drawing_style', None) or {})
        self.face = self.face_bold = None
        if self.style.get('face'):
            from matplotlib import font_manager
            from matplotlib.font_manager import FontProperties
            for k in ('face', 'face_bold'):
                if self.style.get(k):
                    font_manager.fontManager.addfont(self.style[k])
            self.face = FontProperties(fname=self.style['face'])
            self.face_bold = FontProperties(fname=self.style.get('face_bold', self.style['face']))
        self.head_y = 281.0
        self._title_block()

    def _title_block(self):
        from matplotlib.patches import Rectangle
        ax = self.ax; x0, y0, w, h = A3[0] - 10 - 190, 10, 190, 34
        p = self.product
        ax.add_patch(Rectangle((x0, y0), w, h, fill=False, lw=0.5 * PT, ec=INK, zorder=8))
        ax.add_patch(Rectangle((x0, y0), w, h, fc='white', ec='none', zorder=7))
        ax.plot([x0, x0 + w], [y0 + 14, y0 + 14], color=INK, lw=0.25 * PT, zorder=8)
        ax.plot([x0 + 146, x0 + 146], [y0, y0 + 14], color=INK, lw=0.25 * PT, zorder=8)
        ax.text(x0 + 3, y0 + 28.5, self.title, fontsize=14, fontweight='bold', va='center', zorder=9)
        ax.text(x0 + 3, y0 + 20.0, f'{p.title}: {p.kind}'[:105], fontsize=MIN_PT, va='center', zorder=9)
        ax.text(x0 + 3, y0 + 9.3, f'mm  |  issue {datetime.date.today().isoformat()}  |  first angle', fontsize=MIN_PT, va='center', zorder=9)
        ax.text(x0 + 3, y0 + 4.0, 'Tolerances: sheet parts ±0.5, pockets ±0.2, holes +0.2/0, prints ±0.15', fontsize=MIN_PT, va='center', zorder=9)
        pre = p.drawing_prefix or p.name[:3].upper()
        ax.text(x0 + 168, y0 + 9.0, f'{self.number} of {self.total}', fontsize=13, fontweight='bold', ha='center', va='center', zorder=9)
        ax.text(x0 + 168, y0 + 3.4, f'{pre}-{self.number:03d}  rev {p.revision}', fontsize=MIN_PT, ha='center', va='center', zorder=9)

    def head(self, s, width=150):
        """A note at the top left of the sheet (its scale, how to read it), wrapped; each call goes under the last."""
        for ln in textwrap.wrap(s, width):
            self.ax.text(20, self.head_y, ln, fontsize=8.5, va='center', zorder=6)
            self.head_y -= 4.6

    def lines(self, polys, origin, k, lw=0.35, color=INK, ls='-', z=3):
        ox, oy = origin
        for q in polys:
            self.ax.plot(ox + q[:, 0] / k, oy + q[:, 1] / k, color=color, lw=lw * PT, ls=ls, solid_capstyle='round', zorder=z)

    def text(self, x, y, s, size=MIN_PT, **kw):
        s = _TF(s) if isinstance(s, str) else s                  # the product's house spelling (Product.text_filter)
        self.ax.text(x, y, s, fontsize=max(size, MIN_PT), zorder=kw.pop('zorder', 6), **kw)

    def label(self, x, y, s, size=None, **kw):
        """A view's name or a section's letter: bold, in the product's face and size when it sets them."""
        size = size or self.style.get('label_pt', 9)
        s = _TF(s) if isinstance(s, str) else s
        if self.face_bold is not None:
            self.ax.text(x, y, s, fontsize=size, fontproperties=self.face_bold, zorder=6, **kw)
        else:
            self.text(x, y, s, size=size, fontweight='bold', **kw)

    def dim(self, a, b, off, text, size=None):
        """A linear dimension between paper points a and b, its line `off` mm to the left of a->b."""
        a = np.array(a, float); b = np.array(b, float)
        d = b - a; L = np.linalg.norm(d)
        if L < 1e-6:
            return
        u = d / L; n = np.array([-u[1], u[0]])
        a2, b2 = a + n * off, b + n * off
        for p_, q_ in ((a, a2), (b, b2)):
            self.ax.plot([p_[0] + n[0] * np.sign(off), q_[0] + n[0] * 1.5 * np.sign(off)],
                         [p_[1] + n[1] * np.sign(off), q_[1] + n[1] * 1.5 * np.sign(off)], color=INK, lw=0.18 * PT, zorder=4)
        self.ax.annotate('', xy=b2, xytext=a2, arrowprops=dict(arrowstyle='<|-|>', lw=0.18 * PT, color=INK, shrinkA=0, shrinkB=0,
                                                               mutation_scale=4), zorder=4)
        m = (a2 + b2) / 2 + n * 1.8
        ang = math.degrees(math.atan2(u[1], u[0]))
        if ang > 90.1 or ang < -89.9:
            ang += 180
        size = size or MIN_PT
        m = (a2 + b2) / 2 + n * (1.8 + 0.12 * (size - MIN_PT))
        kw = {'fontproperties': self.face} if self.face is not None else {}
        self.ax.text(m[0], m[1], text, fontsize=size, ha='center', va='center', rotation=ang, zorder=6,
                     bbox=dict(fc='white', ec='none', pad=0.2), **kw)

    def box_dims(self, lo, hi, w_mm, h_mm):
        """Overall width (above) and height (right) of a view drawn between paper points lo and hi."""
        self.dim((lo[0], hi[1]), (hi[0], hi[1]), 6, f'{w_mm:.1f}'.rstrip('0').rstrip('.'))
        self.dim((hi[0], lo[1]), (hi[0], hi[1]), -6, f'{h_mm:.1f}'.rstrip('0').rstrip('.'))

    def save(self, pdf, out):
        os.makedirs(out, exist_ok=True)
        self.fig.savefig(os.path.join(out, f'sheet-{self.number}.png'), dpi=150)
        pdf.savefig(self.fig)
        self.plt.close(self.fig)


def _ds(p):
    """What a part's drawings show: its simpler stand-in if it has one (a driver's outline), else its solid."""
    return p.draw if getattr(p, 'draw', None) is not None else p.solid


def _extent(parts):
    allb = [p.solid.bounding_box() for p in parts]
    lo = np.array([min(b.min.X for b in allb), min(b.min.Y for b in allb), min(b.min.Z for b in allb)])
    hi = np.array([max(b.max.X for b in allb), max(b.max.Y for b in allb), max(b.max.Z for b in allb)])
    return lo, hi


def sheet_ga(pg, parts, cut_x):
    """Front, right and top in first angle (the right side drawn to the left of the front, the top below it), with the
    section line A-A on the front."""
    shapes = [_ds(p) for p in parts if not p.inside]
    views = {v: hlr(shapes, v)[0] for v in ('front', 'right', 'top')}
    b = {v: _bounds(views[v]) for v in views}
    W = b['front'][1][0] - b['front'][0][0]; H = b['front'][1][1] - b['front'][0][1]
    D = b['right'][1][0] - b['right'][0][0]
    k = fit_scale(W + D + 80, H + D + 60, 390 - 40, 250 - 60)
    fx = 30 + D / k + 35 - b['front'][0][0] / k; fy = 60 + D / k + 20 - b['front'][0][1] / k
    pg.lines(views['front'], (fx, fy), k)
    rx = 30 - b['right'][0][0] / k; ry = fy + (b['front'][0][1] - b['right'][0][1]) / k
    pg.lines(views['right'], (rx, ry), k)
    tx = fx; ty = 60 - b['top'][0][1] / k
    pg.lines(views['top'], (tx, ty), k)
    f0 = (fx + b['front'][0][0] / k, fy + b['front'][0][1] / k); f1 = (fx + b['front'][1][0] / k, fy + b['front'][1][1] / k)
    big = pg.style.get('dim_pt')                     # the product's figures, read off a slide as well as the sheet
    pg.dim((f0[0], f1[1]), (f1[0], f1[1]), 8, f'{W:.0f}', big)
    pg.dim((f1[0], f0[1]), (f1[0], f1[1]), -8, f'{H:.0f}', big)
    r0 = (rx + b['right'][0][0] / k, ry + b['right'][0][1] / k); r1 = (rx + b['right'][1][0] / k, ry + b['right'][1][1] / k)
    pg.dim((r0[0], r1[1]), (r1[0], r1[1]), 8, f'{D:.0f}', big)
    pg.label(f0[0], f0[1] - 7, 'FRONT')
    pg.label(r0[0], r0[1] - 7, 'FROM THE RIGHT')
    tb0 = (tx + b['top'][0][0] / k, ty + b['top'][0][1] / k)
    pg.label(tb0[0], tb0[1] - 7, 'FROM ABOVE')
    # the section plane, x = cut_x, seen from the right: a chain line with arrows pointing the way it is looked at
    sx = fx + to2d('front', [[cut_x, 0, 0]])[0][0] / k
    pg.ax.plot([sx, sx], [f0[1] - 4, f1[1] + 4], color=INK, lw=0.25 * PT, ls=(0, (8, 2, 1, 2)), zorder=5)
    for y, va in ((f1[1] + 4, 'bottom'), (f0[1] - 4, 'top')):
        pg.ax.annotate('', xy=(sx - 5, y), xytext=(sx, y), arrowprops=dict(arrowstyle='-|>', lw=0.3 * PT, color=INK, mutation_scale=6), zorder=5)
        pg.label(sx - 7, y + (1.5 if va == 'bottom' else -1.5), 'A', ha='center', va=va)
    pg.head(f'Scale 1:{k}. First angle: the view from the right is drawn to the left of the front, the view from above '
            'under it. A-A: the section on sheet 2.')
    return k


def _wire_pts(w, step=1.0):
    pts = []
    for e in (w.order_edges() if hasattr(w, 'order_edges') else w.edges()):
        n = 2 if e.geom_type.name == 'LINE' else int(min(240, max(8, e.length / step)))
        q = [e.position_at(t) for t in np.linspace(0, 1, n)]
        if pts and (pts[-1] - q[0]).length > 1e-3 and (pts[-1] - q[-1]).length < (pts[-1] - q[0]).length:
            q = q[::-1]
        pts += q if not pts else q[1:]
    return pts


def sheet_section(pg, parts, cut_x):
    """The product cut at x = cut_x, the half toward the viewer taken away, seen from the right: the cut faces hatched
    (each part its own angle, so neighbours read apart) over the edges beyond them."""
    from build123d import Box, Pos, Align
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path
    lo, hi = _extent(parts)
    pad = 50.0
    keep = Pos(lo[0] - pad, lo[1] - pad, lo[2] - pad) * Box(cut_x - lo[0] + pad, hi[1] - lo[1] + 2 * pad, hi[2] - lo[2] + 2 * pad,
                                                           align=(Align.MIN, Align.MIN, Align.MIN))
    halves, faces = [], []
    for i, p in enumerate(parts):
        try:
            hv = _ds(p) & keep
        except Exception:
            continue
        if hv is None or not hv.faces():
            continue
        halves.append(hv)
        for f in hv.faces():
            c = f.center()
            if abs(c.X - cut_x) < 1e-3 and f.geom_type.name == 'PLANE':
                rings = [to2d('right', np.array([[q.X, q.Y, q.Z] for q in _wire_pts(w)])) for w in [f.outer_wire()] + list(f.inner_wires())]
                faces.append((i, rings))
    vis, _ = hlr(halves, 'right')
    blo, bhi = _bounds(vis)
    k = fit_scale(*(bhi - blo), 360, 215)
    ox = 30 - blo[0] / k + (360 - (bhi - blo)[0] / k) / 2; oy = 52 - blo[1] / k + (215 - (bhi - blo)[1] / k) / 2
    pg.lines(vis, (ox, oy), k, lw=0.3)
    hatches = ['////', '\\\\\\\\', '|||', '---', '++', 'xx']
    for i, rings in faces:
        verts, codes = [], []
        for j, R in enumerate(rings):
            R = np.asarray(R)
            area = 0.5 * np.sum(R[:-1, 0] * R[1:, 1] - R[1:, 0] * R[:-1, 1])
            if (j == 0) != (area > 0):        # the outer ring anticlockwise, holes clockwise
                R = R[::-1]
            pts = np.c_[ox + R[:, 0] / k, oy + R[:, 1] / k]
            verts += pts.tolist() + [pts[0].tolist()]
            codes += [Path.MOVETO] + [Path.LINETO] * (len(pts) - 1) + [Path.CLOSEPOLY]
        pg.ax.add_patch(PathPatch(Path(verts, codes), fc='white', ec=INK, lw=0.35 * PT, hatch=hatches[i % len(hatches)], zorder=4))
    pg.head(f'Scale 1:{k}. Section A-A (sheet 1): the product cut at x {cut_x:.1f} and seen from the right; cut faces '
            'hatched, a different angle for each part.')
    return k


def sheet_exploded(pg, parts, numbers):
    """Each part pushed out from the product's centre along the line to its own centre, drawn in the iso view, and
    ballooned with its parts-list number in two columns either side, so no balloon sits on another."""
    from build123d import Pos
    from matplotlib.patches import Circle
    allb = [p.solid.bounding_box() for p in parts]
    lo, hi = _extent(parts)
    C = (lo + hi) / 2
    moved, centres = [], {}
    for p, b in zip(parts, allb):
        c = np.array([(b.min.X + b.max.X) / 2, (b.min.Y + b.max.Y) / 2, (b.min.Z + b.max.Z) / 2])
        v = (c - C) * 0.6
        moved.append(Pos(*v) * _ds(p))
        centres[p.name] = c + v
    vis, _ = hlr(moved, 'iso')
    blo, bhi = _bounds(vis)
    k = fit_scale(*(bhi - blo), 280, 215)
    ox = 70 - blo[0] / k + (280 - (bhi - blo)[0] / k) / 2; oy = 55 - blo[1] / k + (215 - (bhi - blo)[1] / k) / 2
    pg.lines(vis, (ox, oy), k, lw=0.3)
    anchors, seen = [], set()
    for p in parts:
        n = numbers.get(p.name)
        if n is None or n in seen:                    # one balloon a parts-list line: its other pieces are the same part
            continue
        seen.add(n)
        q = to2d('iso', [centres[p.name]])[0]
        anchors.append((n, ox + q[0] / k, oy + q[1] / k))
    mid = ox + (blo[0] + bhi[0]) / 2 / k
    left, right = max(28.0, ox + blo[0] / k - 22), min(392.0, ox + bhi[0] / k + 22)
    br = pg.style.get('balloon_r', 3.6); pitch = max(9.0, 2 * br + 1.4)
    bkw = {'fontproperties': pg.face} if pg.face is not None else {}
    cap = int(212.0 / (2 * br + 0.4)) + 1             # the most balloons a column holds
    cols = {-1: sorted([a for a in anchors if a[1] < mid], key=lambda a: a[1]),
            1: sorted([a for a in anchors if a[1] >= mid], key=lambda a: a[1])}
    while len(cols[-1]) > cap and len(cols[1]) < cap:   # a column too full: its balloons nearest the middle cross over
        cols[1].insert(0, cols[-1].pop())
    while len(cols[1]) > cap and len(cols[-1]) < cap:
        cols[-1].append(cols[1].pop(0))
    # both columns full (more balloons than two columns hold): the balloons smaller, so the fuller column still fits
    # between 60 and 272, under the sheet's note (round 15: 49 balloons ran the top one into it)
    fullest = max(len(cols[-1]), len(cols[1]))
    br0 = br
    if fullest > 1:
        br = min(br, (212.0 / (fullest - 1) - 0.4) / 2)
    bpt = max(MIN_PT, pg.style.get('balloon_pt', MIN_PT) * min(1.0, br / br0))
    for side, xb in ((-1, left), (1, right)):
        col = sorted(cols[side], key=lambda a: -a[2])
        p_ = pitch if len(col) < 2 else max(2 * br + 0.4, min(pitch, 212.0 / (len(col) - 1)))   # closer, if it must, to fit
        ys, prev = [], 272.0 + p_
        for _, _, y in col:
            yb = min(max(y, 60.0), prev - p_)
            ys.append(yb); prev = yb
        for i in range(len(ys) - 1, -1, -1):          # pushed off the bottom: lift those, each above the one below
            ys[i] = max(ys[i], 60.0 if i == len(ys) - 1 else ys[i + 1] + p_)
        for (n, x, y), yb in zip(col, ys):
            pg.ax.plot([x, xb - side * br], [y, yb], color=INK, lw=0.18 * PT, zorder=5)
            pg.ax.plot([x], [y], marker='o', ms=1.6, color=INK, zorder=5)
            pg.ax.add_patch(Circle((xb, yb), br, fc='white', ec=INK, lw=0.3 * PT, zorder=6))
            pg.ax.text(xb, yb, str(n), fontsize=bpt, ha='center', va='center', zorder=7, **bkw)
    pg.head(f'Scale 1:{k}, parts drawn apart. Balloons are the parts list\'s numbers (last sheet).')


def _shape(P):
    """What a closed 2D outline is, for the feature table: ('Ø', d) for a circle, ('rect', w, h), ('slot', w, h) for a
    slot with round ends (a router's), else ('profile',)."""
    P = np.asarray(P)
    c = (P.min(axis=0) + P.max(axis=0)) / 2
    r = np.linalg.norm(P - c, axis=1)
    if len(P) > 12 and r.std() < 0.05:
        return ('Ø', 2 * r.mean())
    w, h = np.ptp(P, axis=0)
    area = 0.5 * abs(np.sum(P[:-1, 0] * P[1:, 1] - P[1:, 0] * P[:-1, 1]))
    lo, hi = P.min(axis=0), P.max(axis=0)
    corners = [(lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1])]
    square = all(np.min(np.linalg.norm(P - np.array(c), axis=1)) < 0.1 for c in corners)   # a long slot's area alone
    if square and w * h > 0 and area / (w * h) > 0.995:                                       # is within 0.5 % of its box's
        return ('rect', w, h)
    if not square and w * h > 0 and abs(area / (w * h - (4 - math.pi) * (min(w, h) / 2) ** 2) - 1) < 0.01:
        return ('slot', w, h)
    return ('profile',)


def _size(s):
    return {'Ø': lambda: f'Ø{s[1]:.1f}', 'rect': lambda: f'{s[1]:.1f} x {s[2]:.1f}',
            'slot': lambda: f'slot {s[1]:.1f} x {s[2]:.1f}'}.get(s[0], lambda: 'profile (DXF)')()


def _group_size(fs):
    """A pattern's size for its one table row: the shape if all alike, else the slots' (or rectangles') width and the
    range of their lengths."""
    shapes = {tuple(round(v, 1) if isinstance(v, float) else v for v in f['shape']) for f in fs}
    if len(shapes) == 1:
        return _size(fs[0]['shape'])
    lengths = [max(f['shape'][1:3]) for f in fs]
    w = min(fs[0]['shape'][1:3])
    return f"{fs[0]['shape'][0]} {w:.1f} wide, {min(lengths):.0f}-{max(lengths):.0f} long"


def flat_features(rec):
    """The panel's features in its drawing's frame (outer face, origin the outline's lower left): through cuts H, pockets
    from the face P, pockets from the inner face U, each with its shape, centre and depth."""
    import flats as _fl
    L = rec['layers']
    o = np.array(rec['origin2d'])
    feats = []
    for it in L['CUT_INSIDE']:
        if it[0] == 'circle':
            feats.append(dict(kind='H', shape=('Ø', 2 * it[2]), c=np.array(it[1]), r=it[2], pts=None, depth='through'))
        else:
            P = it[1]
            feats.append(dict(kind='H', shape=_shape(P), c=(P.min(axis=0) + P.max(axis=0)) / 2, pts=P, depth='through'))
    for name, items in L.items():
        if name.startswith('POCKET_') and not name.endswith('UNDERSIDE'):
            d = float(name[7:-2])
            for it in items:
                P = it[1]
                feats.append(dict(kind='P', shape=_shape(P), c=(P.min(axis=0) + P.max(axis=0)) / 2, pts=P, depth=d))
    for d, ws in sorted(rec['under'].items()):
        for P3 in ws:
            P = _fl.to2d(rec, P3) - o
            feats.append(dict(kind='U', shape=_shape(P), c=(P.min(axis=0) + P.max(axis=0)) / 2, pts=P, depth=d))
    size = lambda f: f['shape'][1] if len(f['shape']) > 1 else 0.0

    def sig(f):                            # alike: the same shape, or slots (rectangles) of one width, any length
        s = f['shape']
        dims = (round(min(s[1:3]), 1),) if s[0] in ('slot', 'rect') else tuple(round(v, 1) for v in s[1:])
        return (f['kind'], s[0], dims, f['depth'])
    groups = {}
    for f in feats:
        groups.setdefault(sig(f), []).append(f)
    out = []
    for kind in 'PHU':                     # numbered largest first: a rebate before the cut-out inside it
        fs = sorted([f for f in feats if f['kind'] == kind], key=lambda f: (-size(f), -f['c'][1], f['c'][0]))
        i, seen = 0, {}
        for f in fs:
            g = groups[sig(f)]
            if len(g) > PATTERN:           # a pattern (a grille's slots): one mark for all of them, the DXF places them
                if sig(f) in seen:
                    f['mark'] = seen[sig(f)]; f['repeat'] = True; out.append(f); continue
                i += 1; f['mark'] = seen[sig(f)] = f'{kind}{i}'; f['count'] = len(g); f['group_size'] = _group_size(g)
            else:
                i += 1; f['mark'] = f'{kind}{i}'
            out.append(f)
    return out


def draw_flat(pg, rec, x0, y0, k, feats):
    """One sheet part, flat, at paper (x0, y0) and 1:k: outline, through cuts, pockets hatched, inner-face pockets dashed,
    each feature's mark beside it, and the overall size."""
    from matplotlib.patches import Polygon as MPoly, Circle
    L = rec['layers']
    for it in L['CUT_OUTSIDE']:
        P = it[1]
        pg.ax.add_patch(MPoly(np.c_[x0 + P[:, 0] / k, y0 + P[:, 1] / k], closed=True, fc=CUT, ec=INK, lw=0.35 * PT, zorder=2))
    for f in sorted(feats, key=lambda f: 'PHU'.index(f['kind'])):
        if f['kind'] == 'P':
            P = f['pts']
            pg.ax.add_patch(MPoly(np.c_[x0 + P[:, 0] / k, y0 + P[:, 1] / k], closed=True, fc=POCKET, ec=INK, lw=0.2 * PT, hatch='////', zorder=3))
        elif f['kind'] == 'H':
            if f['pts'] is None:
                pg.ax.add_patch(Circle((x0 + f['c'][0] / k, y0 + f['c'][1] / k), f['r'] / k, fc='white', ec=INK, lw=0.3 * PT, zorder=4))
            else:
                P = f['pts']
                pg.ax.add_patch(MPoly(np.c_[x0 + P[:, 0] / k, y0 + P[:, 1] / k], closed=True, fc='white', ec=INK, lw=0.3 * PT, zorder=4))
        else:
            P = f['pts']
            pg.ax.add_patch(MPoly(np.c_[x0 + P[:, 0] / k, y0 + P[:, 1] / k], closed=True, fill=False, ec=INK, lw=0.3 * PT, ls=(0, (3, 2)), zorder=5))
    # marks: on a ray from the feature's centre, just outside its edge, turned round until clear of the marks placed
    taken = []
    for f in feats:
        if f.get('repeat'):
            continue
        c = np.array(f['c'])
        half = None if f['shape'][0] == 'Ø' else np.ptp(f['pts'], axis=0) / 2
        a0 = {'P': 45, 'H': 20, 'U': 135}[f['kind']]
        for da in (0, 25, -25, 50, -50, 75, -75, 100, -100, 140, -140, 180):
            ang = math.radians(a0 + da)
            u = np.array([math.cos(ang), math.sin(ang)])
            if half is None:
                rr = f['shape'][1] / 2
            else:                              # where the ray leaves the feature's box
                rr = min(half[0] / max(abs(u[0]), 1e-9), half[1] / max(abs(u[1]), 1e-9))
            tip = c / k + u * (rr / k)
            lab = tip + u * 3.0
            bw, bh = 1.7 * len(f['mark']) + 1.0, 3.2
            bx = lab[0] + 0.6 * u[0] - (bw if u[0] < 0 else 0)
            box = (bx, lab[1], bx + bw, lab[1] + bh)
            if not any(box[0] < t[2] and t[0] < box[2] and box[1] < t[3] and t[1] < box[3] for t in taken):
                break
        taken.append(box)
        pg.ax.plot([x0 + tip[0], x0 + lab[0]], [y0 + tip[1], y0 + lab[1]], color=INK, lw=0.18 * PT, zorder=6)
        pg.ax.text(x0 + lab[0] + 0.6 * u[0], y0 + lab[1] + 0.6 * u[1], f['mark'], fontsize=MIN_PT, ha='left' if u[0] > 0 else 'right',
                   va='bottom', zorder=7, bbox=dict(fc='white', ec='none', pad=0.1))
    w, h = rec['w'], rec['h']
    pg.dim((x0, y0 + h / k), (x0 + w / k, y0 + h / k), 6, f'{w:.1f}')
    pg.dim((x0, y0), (x0, y0 + h / k), 6, f'{h:.1f}')


def feature_table(pg, feats, x, y):
    """The features of one panel as a table: mark, size, centre (from the outline's lower left, outer face), depth."""
    cols = [(x, 'mark'), (x + 11, 'size'), (x + 40, 'x'), (x + 55, 'y'), (x + 70, 'depth')]
    for cx, t in cols:
        pg.text(cx, y, t, size=8, fontweight='bold')
    y -= 5.2
    for f in feats:
        if f.get('repeat'):
            continue
        size = f.get('group_size') or _size(f['shape'])
        depth = 'through' if f['depth'] == 'through' else (f"{f['depth']:g} from face" if f['kind'] == 'P' else f"{f['depth']:g} from inside")
        at = [f"{f['c'][0]:.1f}", f"{f['c'][1]:.1f}"] if 'count' not in f else [f"{f['count']} off", 'DXF']
        lines = textwrap.wrap(size, 17) or ['']          # a pattern's size range runs to a second line
        for (cx, _), v in zip(cols, [f['mark'], lines[0], *at, depth]):
            pg.text(cx, y, v)
        for ln in lines[1:]:
            y -= 4.2; pg.text(cols[1][0], y, ln)
        y -= 4.6
        if y < 70:
            pg.text(x, y, 'more in the DXF', color=RED); y -= 4.6; break
    y -= 2
    for ln in ['H: cut through. P: pocket from the face shown.', 'U: pocket from the inner face (dashed; its own DXF).',
               'Centres from the lower-left corner,', 'seen from the outer face.']:
        pg.text(x, y, ln); y -= 4.4


def sheet_plain(pg, recs, product):
    """Panels with nothing but their outline, alike ones together, at one scale."""
    from matplotlib.patches import Rectangle
    groups = {}
    for nm, r in recs.items():
        p = r['part']
        key = (round(r['w'], 1), round(r['h'], 1), p.make.thickness, p.make.material, p.option)
        groups.setdefault(key, []).append(nm)
    keys = list(groups)[:6]
    one_row = len(keys) <= 3
    cells = [(25 + 128 * (i % 3), 268 - 108 * (i // 3)) for i in range(6)]
    k = max(fit_scale(kk[0], kk[1], 100, 180 if one_row else 72) for kk in keys)
    for (x0, ytop), kk in zip(cells, keys):
        w, h, T, mat, opt = kk
        x, y = x0 + 8, ytop - 12 - h / k
        pg.ax.add_patch(Rectangle((x, y), w / k, h / k, fc=CUT, ec=INK, lw=0.35 * PT, zorder=2))
        pg.dim((x, y + h / k), (x + w / k, y + h / k), 5, f'{w:.1f}')
        pg.dim((x + w / k, y), (x + w / k, y + h / k), -5, f'{h:.1f}')
        names = groups[kk]
        qty = sum(recs[n]['part'].qty for n in names) * product.count
        pg.text(x, y - 6, ', '.join(names), size=8, fontweight='bold')
        pg.text(x, y - 10.5, f'{T:g} mm {mat}, {qty} for the set' + (f'; option: {opt}' if opt else ''))
    pg.head(f'Scale 1:{k}. Panels cut to their outline only (DXF files in dxf/); sizes as seen from the outer face.')


def sheet_featured(pg, rec, product):
    feats = flat_features(rec)
    k = fit_scale(rec['w'] + 30, rec['h'] + 30, 250, 200)
    x0 = 32; y0 = 62 + (200 - rec['h'] / k) / 2
    draw_flat(pg, rec, x0, y0, k, feats)
    p = rec['part']
    pg.text(x0, y0 - 9, f"{rec['name']}: {rec['T']:g} mm {p.make.material}, {p.qty * product.count} for the set, seen from its outer face"
            + (f" (option: {p.option})" if p.option else ''), size=8, fontweight='bold')
    if rec['under']:
        pg.text(x0, y0 - 13.5, f"inner-face pockets: dxf/{rec['name']}-underside.dxf (seen from that face)")
    for i, odd in enumerate(rec['odd'][:3]):          # each on its own line (round 15: a frame's rounded mouth went unsaid)
        pg.text(x0, y0 - 18 - 4.2 * i, ('not in the cut file: ' if i == 0 else '    and: ') + odd[:110], color=RED)
    feature_table(pg, feats, 300, 268)
    pg.head(f'Scale 1:{k}. As the router sees it from the outer face; DXF: dxf/{rec["name"]}.dxf. Marks listed at the right.', 62)


def sheet_solids(pg, items):
    """Printed and machined parts, one parts-list line each: front, right and top with hidden lines, their sizes."""
    rows = [266.0, 154.0]
    for ytop, (p, row, n) in zip(rows, items):
        vh = {v: hlr([p.detail if getattr(p, 'detail', None) is not None else _ds(p)], v, hidden=True) for v in ('front', 'right', 'top')}
        b = {v: _bounds(vh[v][0] + vh[v][1]) for v in vh}
        sz = {v: b[v][1] - b[v][0] for v in vh}
        notes = textwrap.wrap('; '.join(p.notes), 200)[:8] if p.notes else []      # 2026-11-25: eight lines, was three
        extra = 4.2 * max(0, len(notes) - 1)          # the views step down under a longer note, and fit the less
        k = fit_scale(sz['front'][0] + sz['right'][0] + sz['top'][0], max(s[1] for s in sz.values()), 360 - 110, 64 - extra)
        x = 30.0
        y_base = ytop - 24 - extra - max(s[1] for s in sz.values()) / k
        for v, label in (('front', 'FRONT'), ('right', 'FROM THE RIGHT'), ('top', 'FROM ABOVE')):
            vis, hid = vh[v]
            o = (x - b[v][0][0] / k, y_base - b[v][0][1] / k)
            pg.lines(vis, o, k)
            pg.lines(hid, o, k, lw=0.2, ls=(0, (2.5, 1.5)))
            lo = (x, y_base); hi = (x + sz[v][0] / k, y_base + sz[v][1] / k)
            pg.box_dims(lo, hi, sz[v][0], sz[v][1])
            pg.label(x, y_base - 6, label, size=8)
            x = hi[0] + 34
        m = p.make
        what = (f'{m.material} print' + (f', {m.orient}' if getattr(m, 'orient', '') else '')) if isinstance(m, Printed) else f'{m.process}, {m.material}'
        pg.text(30, ytop - 6, f"{n}. {row['item']}: {what}; {p.solid.volume / 1000:.0f} cm3 each; {row['qty']} for the set; 1:{k}", size=8, fontweight='bold')
        more = p.notes and len(textwrap.wrap('; '.join(p.notes), 200)) > 8
        for j, ln in enumerate(notes):        # up to eight lines, above the views
            pg.text(30, ytop - 10.5 - 4.2 * j, ln + (' ...' if j == 7 and more else ''))
    pg.head('Three views each, hidden edges dashed; build.py writes STL and STEP files into stl/ and step/ (not kept in the repo). Numbers are the parts list\'s.')


PL_COLS = [(20, 'no.', 4), (30, 'item', 30), (88, 'make', 8), (104, 'qty', 5), (116, 'what', 82), (276, 'size', 40), (360, 'each USD', 12)]


def _row_cells(i, r):
    """A parts list row's cells, each wrapped to its column, and how many lines it takes (all of them: since 2026-11-25 a
    row is printed in full, never cut at three lines)."""
    vals = [str(i), r['item'], r['kind'], str(r['qty']), (f"[option: {r['option']}] " if r.get('option') else '') + str(r['what']), str(r['size']),
            f"{r['usd_each']:,.2f}" if isinstance(r['usd_each'], (int, float)) else '[PRICE]']
    wrapped = [textwrap.wrap(v, w) or [''] for v, (_, _, w) in zip(vals, PL_COLS)]
    return wrapped, max(len(wl) for wl in wrapped)


def plan_list_sheets(rows, notes):
    """The parts list and the notes on as few sheets as hold them all: one sheet when both fit (the list down to 110, the
    notes under it down to 50); else the list on sheets of its own and the notes on theirs, so that no line and no note
    is ever left off. [('both' | 'list' | 'notes', row indices, note indices), ...]"""
    hs = [4.2 * _row_cells(i, r)[1] + 1.6 for i, r in enumerate(rows, 1)]
    nh = [4.4 * len(textwrap.wrap(f'{j}. {n}', 120)) for j, n in enumerate(notes, 1)]
    if 262 - sum(hs) >= 110 and 262 - sum(hs) - 11 - sum(nh) >= 50:
        return [('both', list(range(len(rows))), list(range(len(notes))))]
    pages = []
    for kind, heights in (('list', hs), ('notes', nh)):
        y, cur = 262.0, []
        for k, h in enumerate(heights):
            if y - h < 50 and cur:
                pages.append((kind, cur, []) if kind == 'list' else (kind, [], cur)); y, cur = 262.0, []
            cur.append(k); y -= h
        if cur:
            pages.append((kind, cur, []) if kind == 'list' else (kind, [], cur))
    return pages


def sheet_parts_list(pg, rows, notes, rows_idx=None, notes_idx=None):
    """The parts list (the rows `rows_idx`, numbered as in the whole list) and, under it, the notes `notes_idx`; with
    no rows the sheet is the notes' alone."""
    rows_idx = range(len(rows)) if rows_idx is None else rows_idx
    notes_idx = range(len(notes)) if notes_idx is None else notes_idx
    y = 268
    if rows_idx:
        for x, t, _ in PL_COLS:
            pg.text(x, y, t, size=8, fontweight='bold')
        y -= 6
        for i in rows_idx:
            wrapped, nl = _row_cells(i + 1, rows[i])
            for (x, _, _), wl in zip(PL_COLS, wrapped):
                for j, ln in enumerate(wl[:nl]):
                    pg.text(x, y - 4.2 * j, ln)
            y -= 4.2 * nl + 1.6
        y -= 5
    if notes_idx:
        pg.text(20, y, 'Notes', size=9, fontweight='bold'); y -= 6
        for j in notes_idx:
            for ln in textwrap.wrap(f'{j + 1}. {notes[j]}', 120):
                pg.text(20, y, ln); y -= 4.4


_TF = lambda t: t                                   # set per product by write(): Product.text_filter, else unchanged


def write(product, parts, recs, bom_rows, out):
    global _TF
    _TF = getattr(product, 'text_filter', None) or (lambda t: t)
    from matplotlib.backends.backend_pdf import PdfPages
    dd = os.path.join(out, 'drawings'); os.makedirs(dd, exist_ok=True)
    plain = {n: r for n, r in recs.items() if not (r['holes'] or r['circles'] or r['pockets'] or r['under'] or r['odd'])}
    featured = [n for n in recs if n not in plain]
    numbers = {}
    for i, r in enumerate(bom_rows, 1):
        for n in r['item'].split(', '):
            numbers[n] = i
    by_name = {p.name: p for p in parts}
    solids = []
    for i, r in enumerate(bom_rows, 1):
        p = by_name.get(r['item'].split(', ')[0])
        if p is not None and isinstance(p.make, (Printed, Machined)):
            solids.append((p, r, i))
    solid_pages = [solids[i:i + 2] for i in range(0, len(solids), 2)]
    lists = plan_list_sheets(bom_rows, product.notes)
    total = 3 + bool(plain) + len(featured) + len(solid_pages) + len(lists)
    base = [p for p in parts if not p.option]          # the assembly drawings show the product without its options
    lo, hi = _extent(base)
    cut_x = (lo[0] + hi[0]) / 2
    path = os.path.join(dd, f'{product.name}-sheets.pdf')
    for f in os.listdir(dd):                  # a rebuild with fewer sheets leaves no stale ones
        if f.startswith('sheet-') and f.endswith('.png'):
            os.remove(os.path.join(dd, f))
    with PdfPages(path) as pdf:
        n = 1
        pg = Page(product, n, total, 'General arrangement'); sheet_ga(pg, base, cut_x); pg.save(pdf, dd); n += 1
        pg = Page(product, n, total, 'Section A-A'); sheet_section(pg, base, cut_x); pg.save(pdf, dd); n += 1
        pg = Page(product, n, total, 'Exploded view'); sheet_exploded(pg, base, numbers); pg.save(pdf, dd); n += 1
        if plain:
            pg = Page(product, n, total, 'Sheet parts: plain panels'); sheet_plain(pg, plain, product); pg.save(pdf, dd); n += 1
        for nm in featured:
            opt = recs[nm]['part'].option
            pg = Page(product, n, total, f'Sheet part: {nm}' + (f' (option: {opt})' if opt else ''))
            sheet_featured(pg, recs[nm], product); pg.save(pdf, dd); n += 1
        for items in solid_pages:
            pg = Page(product, n, total, 'Printed and machined parts'); sheet_solids(pg, items); pg.save(pdf, dd); n += 1
        nl = sum(1 for k, _, _ in lists if k == 'list')
        for k, (kind, ri, ni) in enumerate(lists):
            title = {'both': 'Parts list and notes', 'list': 'Parts list', 'notes': 'Notes'}[kind]
            if kind == 'list' and nl > 1:
                title += f' ({k + 1} of {nl})'
            pg = Page(product, n, total, title)
            if kind != 'notes':
                pg.head(f'For {product.count}; prices are budgets (bom.md says where each comes from).')
            sheet_parts_list(pg, bom_rows, product.notes, ri, ni); pg.save(pdf, dd); n += 1
    return path, total
