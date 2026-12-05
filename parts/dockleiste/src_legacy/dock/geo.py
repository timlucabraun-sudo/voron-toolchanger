from common import *
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakePrism, BRepPrimAPI_MakeCone
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse, BRepAlgoAPI_Cut
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet, BRepFilletAPI_MakeChamfer
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir, gp_Vec
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.BRepTools import BRepTools
def box(x0,y0,z0,x1,y1,z1): return BRepPrimAPI_MakeBox(gp_Pnt(x0,y0,z0),gp_Pnt(x1,y1,z1)).Shape()
def cyl(p,d,r,h): return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(*p),gp_Dir(*d)),r,h).Shape()
def fuse(*s):
    a=s[0]
    for b in s[1:]: a=BRepAlgoAPI_Fuse(a,b).Shape()
    return a
def cut(a,*s):
    for b in s: a=BRepAlgoAPI_Cut(a,b).Shape()
    return a
def fil(sh,r,skip_y=None):
    mk=BRepFilletAPI_MakeFillet(sh); e=TopExp_Explorer(sh,TopAbs_EDGE)
    while e.More():
        ed=TopoDS.Edge(e.Current()); b=bbox(ed)
        if not (skip_y is not None and abs(b[1]-skip_y)<1e-3 and abs(b[4]-skip_y)<1e-3): mk.Add(r,ed)
        e.Next()
    mk.Build(); return mk.Shape() if mk.IsDone() else sh
def prism_yz(pts,x0,x1):
    pg=BRepBuilderAPI_MakePolygon()
    for y,z in pts: pg.Add(gp_Pnt(x0,y,z))
    pg.Close(); return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(pg.Wire()).Face(),gp_Vec(x1-x0,0,0)).Shape()
def slotY(cx,cz,y0,L,r,half):  # hole along +Y, elongated in X
    return fuse(cyl((cx-half,y0,cz),(0,1,0),r,L),cyl((cx+half,y0,cz),(0,1,0),r,L),box(cx-half,y0,cz-r,cx+half,y0+L,cz+r))
def pin(x,z,y0,L,r=2.0,ch=0.8):  # pin along +Y with chamfered tip at y0+L
    body=cyl((x,y0,z),(0,1,0),r,L-ch)
    tip=BRepPrimAPI_MakeCone(gp_Ax2(gp_Pnt(x,y0+L-ch,z),gp_Dir(0,1,0)),r,r-ch,ch).Shape()
    return fuse(body,tip)

from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.ShapeFix import ShapeFix_Shape
from OCP.gp import gp_Trsf, gp_Ax1
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
def fix(sh):
    if BRepCheck_Analyzer(sh).IsValid(): return sh
    f=ShapeFix_Shape(sh); f.Perform(); return f.Shape()
def valid(sh): return BRepCheck_Analyzer(sh).IsValid()
def prism_xz(pts,y0,y1):
    pg=BRepBuilderAPI_MakePolygon()
    for x,z in pts: pg.Add(gp_Pnt(x,y0,z))
    pg.Close(); return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(pg.Wire()).Face(),gp_Vec(0,y1-y0,0)).Shape()
def rotx(sh,ang_deg,p):
    t=gp_Trsf(); t.SetRotation(gp_Ax1(gp_Pnt(*p),gp_Dir(1,0,0)),np.radians(ang_deg))
    return BRepBuilderAPI_Transform(sh,t,True).Shape()
def fil_dir(sh,r,d=(0,1,0),tol=1e-3):
    """fillet only straight edges parallel to direction d"""
    from OCP.BRepAdaptor import BRepAdaptor_Curve
    from OCP.GeomAbs import GeomAbs_Line
    mk=BRepFilletAPI_MakeFillet(sh); e=TopExp_Explorer(sh,TopAbs_EDGE); n=0; seen=set()
    while e.More():
        ed=TopoDS.Edge(e.Current()); c=BRepAdaptor_Curve(ed)
        if c.GetType()==GeomAbs_Line:
            v=c.Line().Direction()
            if abs(abs(v.X()*d[0]+v.Y()*d[1]+v.Z()*d[2])-1)<tol:
                h=ed.__hash__()
                if h not in seen: mk.Add(r,ed); seen.add(h); n+=1
        e.Next()
    try:
        mk.Build()
        if mk.IsDone(): return mk.Shape()
    except Exception as ex: print('fil_dir fail',ex)
    print('fil_dir not done',n); return sh
def rbox_y(x0,z0,x1,z1,y0,y1,r):
    """rounded rectangle (XZ) extruded along Y"""
    b=box(x0,y0,z0,x1,y1,z1); return fil_dir(b,r)
