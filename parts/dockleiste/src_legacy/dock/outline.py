from geo import *
from OCP.GC import GC_MakeArcOfCircle, GC_MakeSegment
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet2d
from OCP.TopAbs import TopAbs_VERTEX
from OCP.BRep import BRep_Tool
def P3(x,z,y): return gp_Pnt(x,y,z)
def holder_outline(y0,y1,ZT=171.904,ZL=6.0,blend=6.0):
    zt=ZT+20; R1=None
    # upper tangent arc: vertical at (162,ZT) -> (149,98)
    dz=ZT-98.0; w=13.0; R1=(w*w+dz*dz)/(2*w)
    # lower tangent arc: vertical at (163,ZL+20) -> (149,64)
    dz2=64.0-(ZL+20); w2=14.0; R2=(w2*w2+dz2*dz2)/(2*w2)
    segs=[]  # (type, pts) in (x,z)
    def arc(c,R,p1,p2):
        c=np.array(c); a=np.array(p1); b=np.array(p2); m=(a+b)/2-c; m=c+R*m/np.linalg.norm(m)
        return ('a',(tuple(a),tuple(m),tuple(b)))
    L=lambda a,b:('l',(a,b))
    segs+=[L((166,zt),(188,zt)), arc((188,zt-4),4,(188,zt),(192,zt-4)), L((192,zt-4),(192,ZT)),
           arc((192+R1,ZT),R1,(192,ZT),(205,98)), L((205,98),(205,64)), arc((191+R2,ZL+20),R2,(205,64),(191,ZL+20)),
           L((191,ZL+20),(191,ZL+3)), arc((188,ZL+3),3,(191,ZL+3),(188,ZL)), L((188,ZL),(166,ZL)), arc((166,ZL+3),3,(166,ZL),(163,ZL+3)),
           L((163,ZL+3),(163,ZL+20)), arc((163-R2,ZL+20),R2,(163,ZL+20),(149,64)), L((149,64),(149,98)),
           arc((162-R1,ZT),R1,(149,98),(162,ZT)), L((162,ZT),(162,zt-4)), arc((166,zt-4),4,(162,zt-4),(166,zt))]
    mw=BRepBuilderAPI_MakeWire()
    for t,p in segs:
        if t=='l': e=BRepBuilderAPI_MakeEdge(P3(*p[0],y0),P3(*p[1],y0)).Edge()
        else: e=BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(P3(*p[0],y0),P3(*p[1],y0),P3(*p[2],y0)).Value()).Edge()
        mw.Add(e)
    face=BRepBuilderAPI_MakeFace(mw.Wire()).Face()
    if blend:
        f2=BRepFilletAPI_MakeFillet2d(face); e=TopExp_Explorer(face,TopAbs_VERTEX); done=[]
        while e.More():
            v=TopoDS.Vertex(e.Current()); p=BRep_Tool.Pnt_s(v); e.Next()
            key=(round(p.X(),3),round(p.Z(),3))
            if key in done: continue
            if any(abs(p.X()-x)<1e-6 and abs(p.Z()-z)<1e-6 for x,z in ((149,98),(205,98),(149,64),(205,64))): f2.AddFillet(v,blend); done.append(key)
        f2.Build(); face=f2.Shape()
    return BRepPrimAPI_MakePrism(face,gp_Vec(0,y1-y0,0)).Shape(), R1, R2
if __name__=='__main__':
    s,R1,R2=holder_outline(132.0,140.947); print(valid(s),[round(v,2) for v in bbox(s)],round(R1,1),round(R2,1))
