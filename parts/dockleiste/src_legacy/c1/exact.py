import numpy as np
from OCP.GC import GC_MakeSegment, GC_MakeArcOfCircle
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
from OCP.gp import gp_Pnt, gp_Vec
def unify(s):
    u=ShapeUpgrade_UnifySameDomain(s,True,True,True); u.Build(); return u.Shape()
def exact_prism(pts,t,ri,x0,x1):
    """sheet strip along centre-line pts (y,z) with exact bend arcs (inner radius ri), extruded in X from x0 to x1"""
    rc=ri+t/2; P=[np.array(p,float) for p in pts]; h=t/2
    nrm=lambda d: np.array([-d[1],d[0]])
    segs=[]  # list of ('L',a,b) or ('A',a,m,b) on the centre line, with offsets computed below
    corners=[]
    for i in range(1,len(P)-1):
        a,b,c=P[i-1],P[i],P[i+1]; u=(a-b)/np.linalg.norm(a-b); w=(c-b)/np.linalg.norm(c-b)
        ang=np.arccos(np.clip(u@w,-1,1)); d=rc/np.tan(ang/2); T1=b+u*d; T2=b+w*d
        bis=(u+w)/np.linalg.norm(u+w); C=b+bis*rc/np.sin(ang/2); corners.append((T1,T2,C,b))
    def chain(side):
        out=[]; prev=P[0]
        for i,(T1,T2,C,b) in enumerate(corners):
            din=(T1-prev)/np.linalg.norm(T1-prev); n1=nrm(din)*side
            out.append(('L',prev+n1*h if not out else out[-1][-1],T1+n1*h))
            dout=(P[i+2]-T2)/np.linalg.norm(P[i+2]-T2); n2=nrm(dout)*side
            s0=T1+n1*h; s1=T2+n2*h; rr=np.linalg.norm(s0-C); m=C+rr*(b-C)/np.linalg.norm(b-C)
            out.append(('A',s0,m,s1)); prev=T2
        dl=(P[-1]-prev)/np.linalg.norm(P[-1]-prev); nl=nrm(dl)*side
        out.append(('L',out[-1][-1] if out else P[0]+nl*h,P[-1]+nl*h))
        return out
    L=chain(1); R=chain(-1)
    g=lambda p: gp_Pnt(x0,float(p[0]),float(p[1]))
    mw=BRepBuilderAPI_MakeWire()
    def add_edge(kind,*q):
        if kind=='L': e=BRepBuilderAPI_MakeEdge(GC_MakeSegment(g(q[0]),g(q[1])).Value()).Edge()
        else: e=BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(g(q[0]),g(q[1]),g(q[2])).Value()).Edge()
        mw.Add(e)
    for s in L: add_edge(s[0],*s[1:])
    add_edge('L',L[-1][-1],R[-1][-1])
    for s in reversed(R):
        if s[0]=='L': add_edge('L',s[2],s[1])
        else: add_edge('A',s[3],s[2],s[1])
    add_edge('L',R[0][1],L[0][1])
    f=BRepBuilderAPI_MakeFace(mw.Wire()).Face()
    return BRepPrimAPI_MakePrism(f,gp_Vec(x1-x0,0,0)).Shape()
