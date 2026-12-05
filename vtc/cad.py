"""Grundkörper, Boolesche Operationen, Transformationen, Messung. Alle Maße in mm, Weltkoordinaten des Druckers."""
import math
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeSphere, BRepPrimAPI_MakePrism
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse, BRepAlgoAPI_Cut, BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace, BRepBuilderAPI_Transform
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.ShapeFix import ShapeFix_Shape
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE, TopAbs_SOLID
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.gp import gp_Pnt, gp_Vec, gp_Dir, gp_Ax2, gp_Ax1, gp_Trsf

def box(x0, y0, z0, x1, y1, z1):
    return BRepPrimAPI_MakeBox(gp_Pnt(min(x0, x1), min(y0, y1), min(z0, z1)), abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)).Shape()
def cyl(p, d, r, h):
    """Zylinder: Startpunkt p, Richtung d, Radius r, Länge h."""
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(*p), gp_Dir(*d)), r, h).Shape()
def sphere(c, r): return BRepPrimAPI_MakeSphere(gp_Pnt(*c), r).Shape()
def prism(pts, plane='xz', at=0.0, depth=1.0):
    """Polygon (2D) als Prisma. plane 'xz': pts=(x,z), Extrusion in +Y ab y=at; 'xy': pts=(x,y), +Z ab z=at; 'yz': pts=(y,z), +X ab x=at."""
    mk = BRepBuilderAPI_MakePolygon()
    for a, b in pts:
        P = {'xz': (a, at, b), 'xy': (a, b, at), 'yz': (at, a, b)}[plane]
        mk.Add(gp_Pnt(*P))
    mk.Close()
    v = {'xz': (0, depth, 0), 'xy': (0, 0, depth), 'yz': (depth, 0, 0)}[plane]
    return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(mk.Wire()).Face(), gp_Vec(*v)).Shape()
def _bool(op, a, *bs):
    for b in bs:
        o = op(a, b); o.Build(); a = o.Shape()
    return a
def fuse(a, *b): return _bool(BRepAlgoAPI_Fuse, a, *b)
def cut(a, *b): return _bool(BRepAlgoAPI_Cut, a, *b)
def common(a, *b): return _bool(BRepAlgoAPI_Common, a, *b)
def unify(s):
    u = ShapeUpgrade_UnifySameDomain(s, True, True, True); u.Build(); return u.Shape()
def fix(s):
    s = unify(s); f = ShapeFix_Shape(s); f.Perform(); return f.Shape()
def valid(s): return BRepCheck_Analyzer(s).IsValid()
def volume(s):
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g); return g.Mass()
def bbox(s, tight=True):
    b = Bnd_Box()
    (BRepBndLib.AddOptimal_s(s, b, False, False) if tight else BRepBndLib.Add_s(s, b))
    p, q = b.CornerMin(), b.CornerMax()
    return (p.X(), p.Y(), p.Z(), q.X(), q.Y(), q.Z())
def solids(s):
    e = TopExp_Explorer(s, TopAbs_SOLID); out = []
    while e.More(): out.append(e.Current()); e.Next()
    return out
def _tr(s, t): return BRepBuilderAPI_Transform(s, t, True).Shape()
def mv(s, d):
    t = gp_Trsf(); t.SetTranslation(gp_Vec(*d)); return _tr(s, t)
def rot(s, axis_p, axis_d, deg):
    t = gp_Trsf(); t.SetRotation(gp_Ax1(gp_Pnt(*axis_p), gp_Dir(*axis_d)), math.radians(deg)); return _tr(s, t)
def mirror_x(s, x0):
    t = gp_Trsf(); from OCP.gp import gp_Ax2 as A2; t.SetMirror(A2(gp_Pnt(x0, 0, 0), gp_Dir(1, 0, 0))); return _tr(s, t)
def to_origin(s):
    b = bbox(s); return mv(s, (-b[0], -b[1], -b[2]))
def fillet_parallel_edges(s, r, at, axis='y', tol=1e-4):
    """Rundet gerade Kanten parallel zu axis, deren Lage (in den beiden anderen Koordinaten) in `at` steht."""
    ia = 'xyz'.index(axis); others = [i for i in range(3) if i != ia]
    mk = BRepFilletAPI_MakeFillet(s); e = TopExp_Explorer(s, TopAbs_EDGE); n = 0; seen = set()
    while e.More():
        ed = TopoDS.Edge(e.Current()); c = BRepAdaptor_Curve(ed)
        a, b = c.Value(c.FirstParameter()), c.Value(c.LastParameter())
        A, B = (a.X(), a.Y(), a.Z()), (b.X(), b.Y(), b.Z())
        if all(abs(A[i] - B[i]) < tol for i in others) and abs(A[ia] - B[ia]) > tol:
            key = tuple(round(A[i], 3) for i in others)
            for p in at:
                if all(abs(A[i] - p[j]) < tol for j, i in enumerate(others)) and key not in seen:
                    mk.Add(r, ed); seen.add(key); n += 1
        e.Next()
    if n == 0: return s
    mk.Build(); return mk.Shape()
# --- Normteile ------------------------------------------------------------------------
_ISO7380 = {3: (5.7, 1.65, 2.0), 4: (7.6, 2.2, 2.5), 5: (9.5, 2.75, 3.0)}   # Kopf-Ø, Kopfhöhe, SW
def bhcs(p, d, size, length):
    """ISO 7380 Linsenkopfschraube (vereinfacht: Kopf als Kugelkappe-Zylinder, Schaft). p = Kopfauflage, d = Schaftrichtung."""
    D, k, sw = _ISO7380[size]
    import numpy as np
    d = np.array(d, float); d /= np.linalg.norm(d); p = np.array(p, float)
    shank = cyl(tuple(p), tuple(d), size / 2, length)
    head = cyl(tuple(p - d * k), tuple(d), D / 2, k)
    sock = cyl(tuple(p - d * (k + 0.01)), tuple(d), sw * 0.577, k * 0.6)
    return cut(fuse(shank, head), sock)
__all__ = [n for n in dir() if not n.startswith('_') and n not in ('math',)]
