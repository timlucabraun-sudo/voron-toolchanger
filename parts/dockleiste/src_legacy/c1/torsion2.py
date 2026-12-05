import sys; sys.path.insert(0,'/home/claude/dock'); sys.path.insert(0,'/home/claude/alu')
import numpy as np, triangle
from geo import *
from alu import rd, common
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
from OCP.BRepTools import BRepTools_WireExplorer
from OCP.TopAbs import TopAbs_WIRE, TopAbs_REVERSED, TopAbs_FACE
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from shapely.geometry import Polygon
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
def section_rings(S,x0,bb):
    C=common(S,box(x0-0.5,bb[0],bb[1],x0,bb[2],bb[3]))
    e=TopExp_Explorer(C,TopAbs_FACE); F=None
    while e.More():
        f=TopoDS.Face(e.Current()); b=bbox(f)
        if abs(b[0]-x0)<1e-6 and abs(b[3]-x0)<1e-6: F=f
        e.Next()
    rings=[]; w=TopExp_Explorer(F,TopAbs_WIRE)
    while w.More():
        we=BRepTools_WireExplorer(TopoDS.Wire(w.Current()),F); pts=[]
        while we.More():
            ed=we.Current(); c=BRepAdaptor_Curve(ed); d=GCPnts_QuasiUniformDeflection(c,0.003)
            ps=[c.Value(d.Parameter(i)) for i in range(1,d.NbPoints()+1)]
            if ed.Orientation()==TopAbs_REVERSED: ps=ps[::-1]
            for p in ps[:-1]: pts.append((p.Y(),p.Z()))
            we.Next()
        rings.append(pts); w.Next()
    return rings
def torsion(rings,maxA=0.003):
    polys=[Polygon(r).buffer(0) for r in rings]; polys.sort(key=lambda p:-p.area)
    outer=polys[0]; holes=polys[1:]
    reg=outer
    for h in holes: reg=reg.difference(h)
    c=reg.centroid; V=[];Sg=[];H=[]
    def addring(cs):
        cs=list(cs)[:-1]; n0=len(V)
        for p in cs: V.append((p[0]-c.x,p[1]-c.y))
        for i in range(len(cs)): Sg.append((n0+i,n0+(i+1)%len(cs)))
    addring(reg.exterior.coords)
    for r in reg.interiors:
        addring(r.coords); q=Polygon(r).representative_point(); H.append((q.x-c.x,q.y-c.y))
    A=dict(vertices=np.array(V),segments=np.array(Sg))
    if H: A['holes']=np.array(H)
    T=triangle.triangulate(A,'pq30a%g'%maxA); X=T['vertices']; E=T['triangles']
    N=len(X); I=[];J=[];Vv=[]; f=np.zeros(N); data=[]
    for t in E:
        y=X[t,0]; z=X[t,1]; Ae=0.5*((y[1]-y[0])*(z[2]-z[0])-(y[2]-y[0])*(z[1]-z[0]))
        b=np.array([z[1]-z[2],z[2]-z[0],z[0]-z[1]])/(2*Ae); cc=np.array([y[2]-y[1],y[0]-y[2],y[1]-y[0]])/(2*Ae)
        K=Ae*(np.outer(b,b)+np.outer(cc,cc)); fe=Ae*(z.mean()*b-y.mean()*cc)
        for a_ in range(3):
            f[t[a_]]+=fe[a_]
            for b_ in range(3): I.append(t[a_]);J.append(t[b_]);Vv.append(K[a_,b_])
        data.append((t,Ae,b,cc,y,z))
    Kg=coo_matrix((Vv,(I,J)),shape=(N,N)).tolil(); Kg[0,:]=0; Kg[0,0]=1; f[0]=0
    w=spsolve(Kg.tocsc(),f); Jt=0; Ip=0; Iy=0; Ar=0
    for t,Ae,b,cc,y,z in data:
        yy=(y@y+y[0]*y[1]+y[1]*y[2]+y[0]*y[2])/6; zz=(z@z+z[0]*z[1]+z[1]*z[2]+z[0]*z[2])/6
        Ip+=Ae*2*(yy+zz)/2*2/2*2/2  # keep simple below
        Jt+=Ae*(yy+zz) + Ae*(y.mean()*(cc@w[t]) - z.mean()*(b@w[t]))
        Iy+=Ae*zz; Ar+=Ae
    return Ar,Iy,Jt,len(E)
if __name__=='__main__':
    S=rd('/home/claude/dock/out/strut510_world.brep')
    R=section_rings(S,177.0,(-70,290,-20,340))
    print('rings',len(R),[len(r) for r in R])
    for mA in (0.01,0.003):
        Ar,Iy,Jt,n=torsion(R,mA); print('maxA',mA,'tri',n,'A=%.1f Iy=%.0f J=%.0f'%(Ar,Iy,Jt))
