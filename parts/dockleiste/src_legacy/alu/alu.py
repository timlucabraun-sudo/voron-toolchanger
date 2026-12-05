import sys; sys.path.insert(0,'/home/claude/dock')
import numpy as np
from geo import *
from outline import holder_outline
from mate import tshape
from shapely.geometry import LineString, Polygon as SPoly
from OCP.TopoDS import TopoDS_Shape
from OCP.BRep import BRep_Builder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakeOffset
from OCP.gp import gp_Pnt, gp_Vec
from OCP.GeomAbs import GeomAbs_Arc
def common(a,b): return BRepAlgoAPI_Common(a,b).Shape()
def mv(s,d): return tshape(s,np.eye(3),np.array(d,float))
def rd(fn):
    s=TopoDS_Shape(); BRepTools.Read_s(s,fn,BRep_Builder()); return s
def poly_prism(pts2d,plane,a0,a1):
    """pts2d closed polygon in plane 'yz' (extrude x), 'xy' (extrude z), 'xz' (extrude y)"""
    mp=BRepBuilderAPI_MakePolygon()
    for u,v in pts2d:
        p={'yz':(a0,u,v),'xy':(u,v,a0),'xz':(u,a0,v)}[plane]; mp.Add(gp_Pnt(*p))
    mp.Close(); f=BRepBuilderAPI_MakeFace(mp.Wire()).Face()
    d={'yz':(a1-a0,0,0),'xy':(0,0,a1-a0),'xz':(0,a1-a0,0)}[plane]
    return BRepPrimAPI_MakePrism(f,gp_Vec(*d)).Shape()
def sheet_path(pts,t,r_in,n=10):
    """centre-line polyline with filleted corners (centre radius r_in+t/2), buffered to a closed outline"""
    rc=r_in+t/2; P=[np.array(p,float) for p in pts]; out=[P[0]]
    for i in range(1,len(P)-1):
        a,b,c=P[i-1],P[i],P[i+1]; u=(a-b)/np.linalg.norm(a-b); w=(c-b)/np.linalg.norm(c-b)
        ang=np.arccos(np.clip(u@w,-1,1)); d=rc/np.tan(ang/2); p1=b+u*d; p2=b+w*d
        bis=(u+w)/np.linalg.norm(u+w); cen=b+bis*rc/np.sin(ang/2)
        a1=np.arctan2(*(p1-cen)[::-1]); a2=np.arctan2(*(p2-cen)[::-1])
        da=(a2-a1+np.pi)%(2*np.pi)-np.pi
        for k in range(n+1): th=a1+da*k/n; out.append(cen+rc*np.array([np.cos(th),np.sin(th)]))
    out.append(P[-1])
    g=LineString(out).buffer(t/2,cap_style=2,join_style=1,resolution=8)
    return list(g.exterior.coords)[:-1]
RAIL_Z0,RAIL_Z1=471.904,491.904; RAIL_YF,RAIL_YB=-38.0,-18.0
# ============ Variant S: sheet metal 3 mm 5052, inner bend radius 3
T=3.0; RB=3.0; DS=-5.947    # dock shifted 6 mm forward: cowling front at Y -15
def variant_S(xc):
    parts={}
    yw0=RAIL_YB; yw1=RAIL_YB+T          # web Y -18..-15, front face on rail back face
    zc=RAIL_Z1+T/2; yc=yw0+T/2
    # hook: web (upper part) -> top -> front flange, centre-line in (y,z)
    hook=sheet_path([(yc,452.0),(yc,zc),(RAIL_YF-T/2,zc),(RAIL_YF-T/2,474.0)],T,RB)
    hookS=poly_prism(hook,'yz',xc-28,xc+28)
    web=box(xc-28,yw0,343.0,xc+28,yw1,452.5)
    web=cut(web,poly_prism([(xc-28.1,343-0.1),(xc-13,343-0.1),(xc-28.1,358)],'xz',yw0-1,yw1+1),
                poly_prism([(xc+28.1,343-0.1),(xc+13,343-0.1),(xc+28.1,358)],'xz',yw0-1,yw1+1))
    # bottom tab (flow blocker arm), bent towards the tool
    tab=sheet_path([(yc,350.0),(yc,329.5),(30.0+DS+6,329.5)],T,RB)
    tabS=poly_prism(tab,'yz',xc-13,xc+13)
    # side stiffening flanges, bent forward (-Y) from the web edges, tapered
    flS=[]
    for s in (-1,1):
        pl=sheet_path([(xc,yc),(xc+s*26.5,yc),(xc+s*26.5,-41.0)],T,RB) if s>0 else sheet_path([(xc,yc),(xc-26.5,yc),(xc-26.5,-41.0)],T,RB)
        fl=poly_prism(pl,'xy',396.0,466.0)
        taper=poly_prism([(-45,395),(-31.0,395),(-41.5,466.5),(-45,466.5)],'yz',xc-40,xc+40)
        flS.append(cut(fl,taper))
    S=fuse(hookS,web,tabS,*flS)
    # magnet windows, pin holes, bolt holes
    holes=[box(xc+dx-5.05,yw0-1,363-0.05,xc+dx+5.05,yw1+1,383.05) for dx in (-20,20)]
    holes+=[cyl((xc+dx,yw0-1,390),(0,1,0),2.0,T+2) for dx in (-19,19)]
    holes+=[cyl((xc,yw0-1,RAIL_Z0+10),(0,1,0),2.75,T+2)]                       # back bolt
    holes+=[cyl((xc,RAIL_YF-T-1,RAIL_Z0+10),(0,1,0),2.75,T+2)]                 # front bolt
    holes+=[fuse(cyl((xc-3,-28,RAIL_Z1-1),(0,0,1),2.75,T+2),cyl((xc+3,-28,RAIL_Z1-1),(0,0,1),2.75,T+2),box(xc-3,-30.75,RAIL_Z1-1,xc+3,-25.25,RAIL_Z1+T+1))]
    holes+=[box(xc-1.6,4.0,328,xc+1.6,6.0,332)]
    S=fix(cut(S,*holes))
    parts['blech']=S
    parts['magnete']=fuse(*[box(xc+dx-5,yw1-2.2,363,xc+dx+5,yw1-0.2,383) for dx in (-20,20)])
    parts['stifte']=fuse(*[fuse(cyl((xc+dx,yw0-1.0,390),(0,1,0),2.0,T+1.0+6.0),cyl((xc+dx,yw0-1.0,390),(0,1,0),3.2,1.0)) for dx in (-19,19)])
    parts['schrauben']=fuse(cyl((xc,yw1,RAIL_Z0+10),(0,-1,0),2.5,10),cyl((xc,yw1,RAIL_Z0+10),(0,1,0),4.25,3.5),
                            cyl((xc,RAIL_YF-T,RAIL_Z0+10),(0,1,0),2.5,8),cyl((xc,RAIL_YF-T,RAIL_Z0+10),(0,-1,0),4.25,3.5))
    return parts
# ============ Variant M: milled 6061-T6, same dock position as today
YR,YC=132.0,140.947; D=(0,-150,300)
def variant_M(xc):
    dx=xc-177.0
    H=rd('/home/claude/dock/brep5/holder.brep')                 # print frame
    H=common(H,box(100,100,26,260,200,250))                     # drop strut foot and print gussets (arm stays)
    # front rim shell below the rail
    f0,_,_=holder_outline(YR-14,YR,171.904,6.0,6.0)
    shell=common(f0,box(100,YR-15,30,260,YR+1,170))
    # inner pocket (offset 4 mm) from the front
    fi,_,_=holder_outline(YR-15,YR,171.904,6.0,6.0)
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    # approximate inward offset by an eroded copy: intersect shifted copies
    inner=fi
    for ddx,ddz in ((4,0),(-4,0),(0,4),(0,-4),(2.8,2.8),(-2.8,2.8),(2.8,-2.8),(-2.8,-2.8)):
        inner=common(inner,mv(fi,(ddx,0,ddz)))
    inner=common(inner,box(100,YR-16,34,260,YR+0.01-0.0,166))
    shell=cut(shell,mv(inner,(0,0,0)))
    M=fuse(H,shell)
    # hook over the rail (print frame: rail Y 112..132, Z 171.904..191.904)
    hk=fuse(box(162,YR-26,191.904,192,YC,197.904),box(162,YR-26,176.0,192,YR-20,197.904))
    from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
    mk=BRepFilletAPI_MakeFillet(hk); e=TopExp_Explorer(hk,TopAbs_EDGE)
    while e.More():
        ed=TopoDS.Edge(e.Current()); b=bbox(ed)
        if abs(b[3]-b[0])>20 and ((abs(b[1]-(YR-26))<1e-6 and abs(b[2]-197.904)<1e-6) or (abs(b[1]-YC)<1e-6 and abs(b[2]-197.904)<1e-6) or (abs(b[1]-(YR-26))<1e-6 and abs(b[2]-176.0)<1e-6) or (abs(b[1]-(YR-20))<1e-6 and abs(b[2]-176.0)<1e-6)):
            mk.Add(2.5,ed)
        e.Next()
    mk.Build(); hk=mk.Shape()
    M=fuse(M,hk)
    M=cut(M,cyl((177,YR-27,181.904),(0,1,0),2.75,8))             # front bolt hole in lip
    M=fix(M)
    W=lambda s: mv(s,(dx+D[0],D[1],D[2]))
    parts={'fraesteil':W(M)}
    for k in ('pins','mag_dock','strip','clamp','blocker_pad','adj_screw','clamp_screws'):
        parts[k]=W(rd(f'/home/claude/dock/brep5/{k}.brep'))
    return parts
if __name__=='__main__':
    import os; os.makedirs('brep',exist_ok=True)
    PS=variant_S(257.0); PM=variant_M(97.0)
    for k,v in PS.items(): BRepTools.Write_s(v,f'brep/S_{k}.brep'); print('S',k,valid(v),[round(x,1) for x in bbox(v)])
    for k,v in PM.items(): BRepTools.Write_s(v,f'brep/M_{k}.brep'); print('M',k,valid(v),[round(x,1) for x in bbox(v)])
