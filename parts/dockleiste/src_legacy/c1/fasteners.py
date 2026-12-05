# ISO 7380-1 button head socket cap screws (BHCS), simplified but true-to-size
import sys; sys.path.insert(0,'/home/claude/dock'); sys.path.insert(0,'/home/claude/alu')
import numpy as np
from geo import *
from OCP.BRepPrimAPI import BRepPrimAPI_MakeSphere
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace, BRepBuilderAPI_Transform
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.gp import gp_Pnt, gp_Vec, gp_Trsf, gp_Ax3, gp_Dir, gp_Ax2
ISO7380={3:(5.7,1.65,2.0,1.04),4:(7.6,2.2,2.5,1.3),5:(9.5,2.75,3.0,1.56),6:(10.5,3.3,4.0,2.08)}   # dk,k,s,t
def _hexprism(s,z0,z1):
    r=s/np.sqrt(3); mp=BRepBuilderAPI_MakePolygon()
    for i in range(6):
        a=np.pi/6+i*np.pi/3; mp.Add(gp_Pnt(r*np.cos(a),r*np.sin(a),z0))
    mp.Close(); f=BRepBuilderAPI_MakeFace(mp.Wire()).Face()
    return BRepPrimAPI_MakePrism(f,gp_Vec(0,0,z1-z0)).Shape()
def bhcs_local(d,L):
    """head on z<0 (underside at z=0), shank along +z to z=L"""
    dk,k,s,t=ISO7380[d]; h0=0.25*k; rr=dk/2
    R=(rr*rr+(k-h0)**2)/(2*(k-h0))
    head=cyl((0,0,0),(0,0,-1),rr,k)
    sph=BRepPrimAPI_MakeSphere(gp_Pnt(0,0,-k+R),R).Shape()
    head=common_(head,sph)
    head=cut(head,_hexprism(s,-k-0.1,-k+t))
    shank=cyl((0,0,-0.01),(0,0,1),d/2,L+0.01)
    return fix(fuse(head,shank))
def common_(a,b):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
    return BRepAlgoAPI_Common(a,b).Shape()
def bhcs(p,dirn,d,L):
    """p: head underside centre (world), dirn: shank direction"""
    s=bhcs_local(d,L)
    dirn=np.array(dirn,float); dirn/=np.linalg.norm(dirn)
    ref=np.array([1,0,0]) if abs(dirn[0])<0.9 else np.array([0,1,0])
    xd=np.cross(ref,dirn); xd/=np.linalg.norm(xd)
    T=gp_Trsf(); T.SetTransformation(gp_Ax3(gp_Pnt(*p),gp_Dir(*dirn),gp_Dir(*xd)),gp_Ax3())
    return BRepBuilderAPI_Transform(s,T,True).Shape()
if __name__=='__main__':
    for d,L in ((3,6),(5,8)):
        s=bhcs((0,0,0),(0,1,0),d,L); print(d,L,valid(s),[round(v,2) for v in bbox(s)])
