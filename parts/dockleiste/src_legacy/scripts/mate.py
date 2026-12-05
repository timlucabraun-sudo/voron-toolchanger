import sys, itertools, numpy as np
sys.path.insert(0,'/home/claude/scripts')
from flat import load,bbox
from holes import cyls
# 24 proper rotations
def rots():
    R=[]
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product([1,-1],repeat=3):
            M=np.zeros((3,3))
            for i,(p,s) in enumerate(zip(perm,signs)): M[i,p]=s
            if round(np.linalg.det(M))==1: R.append(M)
    return R
def holes_world(shape,T=None,rmin=1.2,rmax=3.2):
    H=[]
    for r,c,d in cyls(shape,rmin,rmax):
        c=np.array(c); d=np.array(d)
        if T is not None: c=T[0]@c+T[1]; d=T[0]@d
        H.append((r,c,d/np.linalg.norm(d)))
    return H
def line_dist(c1,d1,c2):
    v=c2-c1; return np.linalg.norm(v-np.dot(v,d1)*d1)
def solve(part_holes,target_holes,tol=0.25,rtol=0.15,need=2):
    best=[]
    for R in rots():
        P=[(r,R@c,R@d) for r,c,d in part_holes]
        cands={}
        for (r1,c1,d1) in P:
            for (r2,c2,d2) in target_holes:
                if abs(r1-r2)>rtol or abs(abs(np.dot(d1,d2))-1)>1e-3: continue
                t=c2-c1; t=t-np.dot(t,d2)*d2  # translation perpendicular to axis
                key=tuple(np.round(t,0))
                cands.setdefault(key,[]).append(t)
        for key,ts in cands.items():
            t0=np.mean(ts,axis=0)
            # free along axis? evaluate matches with t0 (axial position unresolved for parallel holes)
            m=0
            for (r1,c1,d1) in P:
                for (r2,c2,d2) in target_holes:
                    if abs(r1-r2)<=rtol and abs(abs(np.dot(d1,d2))-1)<1e-3 and line_dist(c2,d2,c1+t0)<tol:
                        m+=1; break
            best.append((m,R,t0))
    best.sort(key=lambda x:-x[0])
    return best[:10]

from OCP.gp import gp_Trsf, gp_Mat, gp_XYZ, gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
def tshape(s,R,t):
    tr=gp_Trsf(); tr.SetValues(R[0,0],R[0,1],R[0,2],t[0],R[1,0],R[1,1],R[1,2],t[1],R[2,0],R[2,1],R[2,2],t[2])
    return BRepBuilderAPI_Transform(s,tr,True).Shape()
def vol(s):
    g=GProp_GProps(); BRepGProp.VolumeProperties_s(s,g); return g.Mass()
def overlap(a,b):
    return vol(BRepAlgoAPI_Common(a,b).Shape())
def dist(a,b):
    d=BRepExtrema_DistShapeShape(a,b); d.Perform(); return d.Value()
def slide(part,R,t,axis,others,lo=-60,hi=60):
    """find axial offset s where part touches 'others' (union list) without overlap, scanning from far side"""
    best=None
    for direction in (1,-1):
        # start far away and move toward contact using bisection on overlap
        a,b=(hi,lo) if direction==1 else (lo,hi)
        def ov(s):
            p=tshape(part,R,t+axis*s); return sum(overlap(p,o) for o in others)
        if ov(a)>1e-3: continue
        # step until overlap
        steps=np.linspace(a,b,61); prev=a; hit=None
        for s in steps:
            if ov(s)>1e-3: hit=s; break
            prev=s
        if hit is None: continue
        for _ in range(25):
            m=(prev+hit)/2
            if ov(m)>1e-3: hit=m
            else: prev=m
        best=(best or [])+[(direction,prev)]
    return best
