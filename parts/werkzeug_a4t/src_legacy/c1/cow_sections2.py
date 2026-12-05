import sys; sys.path.insert(0,'/home/claude/dock'); sys.path.insert(0,'/home/claude/alu')
from geo import *
from alu import rd
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln,gp_Pnt,gp_Dir
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.TopAbs import TopAbs_EDGE
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
c0=rd('cowling_orig.brep')
def sec(sh,n,p):
    s=BRepAlgoAPI_Section(sh,gp_Pln(gp_Pnt(*p),gp_Dir(*n))); s.Build(); out=[]
    e=TopExp_Explorer(s.Shape(),TopAbs_EDGE)
    while e.More():
        c=BRepAdaptor_Curve(TopoDS.Edge(e.Current())); u0,u1=c.FirstParameter(),c.LastParameter()
        pts=[c.Value(u0+(u1-u0)*i/30) for i in range(31)]; out.append([(q.X(),q.Y(),q.Z()) for q in pts]); e.Next()
    return out
fig,ax=plt.subplots(2,3,figsize=(21,13))
cfg=[((0,0,1),(0,0,54),0,1,'z=54 (X-Y)',(140,214,139,175)),((0,0,1),(0,0,51),0,1,'z=51 (X-Y)',(140,214,139,175)),((0,0,1),(0,0,57),0,1,'z=57 (X-Y)',(140,214,139,175)),
     ((1,0,0),(155,0,0),1,2,'x=155 (Y-Z)',(139,175,40,62)),((1,0,0),(199,0,0),1,2,'x=199 (Y-Z)',(139,175,40,62)),((0,1,0),(0,145,0),0,2,'y=145 (X-Z)',(140,214,40,104))]
for a,(n,p,i,j,t,lim) in zip(ax.flat,cfg):
    for pl in sec(c0,n,p): a.plot([q[i] for q in pl],[q[j] for q in pl],'k-',lw=0.8)
    a.set_title(t); a.set_aspect('equal'); a.grid(True,lw=0.3); a.set_xlim(lim[0],lim[1]); a.set_ylim(lim[2],lim[3])
plt.tight_layout(); plt.savefig('_cow_sections2.png',dpi=75); print('ok')
