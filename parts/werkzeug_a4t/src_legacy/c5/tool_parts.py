# A4T: fans (2x 4010 blower, 1x 2510 axial) + cowling remix C (dock interface without pin bosses) -- tool-local coords (T0 A4T component frame)
import sys; sys.path.insert(0,'/home/claude/dock'); sys.path.insert(0,'/home/claude/alu'); sys.path.insert(0,'/home/claude/c1')
import numpy as np
from geo import *
from alu import rd, mv
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane
from OCP.TopAbs import TopAbs_FACE
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCone
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.gp import gp_Trsf, gp_Ax3, gp_Ax2, gp_Pnt, gp_Dir
from OCP.BRepTools import BRepTools
c0=rd('/home/claude/c1/cowling_orig.brep')
YC=140.947
# ---- plane equations of the blower pocket (left), from the cowling faces
def planes():
    out=[]; e=TopExp_Explorer(c0,TopAbs_FACE)
    while e.More():
        f=TopoDS.Face(e.Current()); a=BRepAdaptor_Surface(f)
        if a.GetType()==GeomAbs_Plane:
            pl=a.Plane(); n=pl.Axis().Direction(); p=pl.Location()
            if f.Orientation()==1: n=n.Reversed()
            g=GProp_GProps(); BRepGProp.SurfaceProperties_s(f,g)
            out.append((np.array([n.X(),n.Y(),n.Z()]),np.array([p.X(),p.Y(),p.Z()]),g.Mass(),bbox(f)))
        e.Next()
    return out
PL=planes()
def find(n,xr,zr=None,minA=50):
    n=np.array(n,float); n/=np.linalg.norm(n); r=[]
    for nn,p,A,b in PL:
        if A>=minA and np.dot(nn,n)>0.999 and xr[0]<=(b[0]+b[3])/2<=xr[1] and (zr is None or zr[0]<=(b[2]+b[5])/2<=zr[1]):
            r.append((round(float(np.dot(n,p)),3),round(A),[round(v,1) for v in b]))
    return r
c,s=np.cos(np.radians(10)),np.sin(np.radians(10))
eu=np.array([c,s,0.0]); et=np.array([-s,c,0.0])
print('pocket outer wall (n=+eu):',find(eu,(140,152)))
print('pocket inner wall (n=-eu):',find(-eu,(150,162)))
print('pocket front stop (n=+et):',find(et,(148,163)))
print('floor/ceiling:',find((0,0,1),(140,162),(50,65)),find((0,0,-1),(140,162),(90,100)))
print('2510 walls:',find((1,0,0),(160,168)),find((-1,0,0),(186,192)),find((0,1,0),(160,195),(55,100)))

# ================= build =================
def frame_tf(sh,O,ex,ey,ez):
    T=gp_Trsf(); T.SetTransformation(gp_Ax3(gp_Pnt(*O),gp_Dir(*ez),gp_Dir(*ex)),gp_Ax3()); return BRepBuilderAPI_Transform(sh,T,True).Shape()
def rbox_xyz(a,b,c,r):  # box 0..a (x),0..b (y),0..c (z) with rounded edges along x (corners in y-z plane)
    bx=box(0,0,0,a,b,c); return fil_dir(bx,r,(1,0,0))
def blower4010():
    # local: x = thickness (0..10, x=0 intake/outer side), y = 0..40 (front->back), z = 0..40 (bottom->top)
    h=rbox_xyz(10.0,40.0,40.0,2.5)
    ring=cut(cyl((-0.1,21.0,22.0),(1,0,0),15.0,1.1),cyl((-0.2,21.0,22.0),(1,0,0),6.5,1.4))   # intake recess
    h=cut(h,ring)
    h=cut(h,box(1.6,2.0,-0.1,8.4,17.0,3.0))                                                # outlet (bottom, front)
    return fix(h)
def fan2510():
    # local: x 0..25, y 0..10 (y=0 intake/front), z 0..25
    f=fil_dir(box(0,0,0,25,10,25),2.0,(0,1,0))
    ann=cut(cyl((12.5,-0.1,12.5),(0,1,0),11.8,10.2),cyl((12.5,-0.2,12.5),(0,1,0),5.2,10.4))
    f=cut(f,ann)
    hub=cyl((12.5,0.6,12.5),(0,1,0),5.2,9.4)
    from OCP.gp import gp_Trsf as _T, gp_Ax1 as _A
    for a in (90,210,330):
        sp=box(-0.8,8.2,4.0,0.8,10.0,12.3)                       # spoke along +z in local, at the back face
        tr=_T(); tr.SetRotation(_A(gp_Pnt(0,0,0),gp_Dir(0,1,0)),np.radians(a)); sp=BRepBuilderAPI_Transform(sp,tr,True).Shape()
        hub=fuse(hub,mv(sp,(12.5,0,12.5)))
    f=fuse(f,fix(hub))
    f=cut(f,*[cyl((12.5+dx,-0.1,12.5+dz),(0,1,0),1.6,10.2) for dx in (-10,10) for dz in (-10,10)])
    return fix(f)
B=blower4010()
U0,U1,T0_,Z0=172.943,182.943,113.926,57.79
Ol=U0*eu+T0_*et+np.array([0,0,Z0])
fan_l=frame_tf(B,tuple(Ol),tuple(eu),tuple(et),(0,0,1))
# right blower = mirror image of the left about x=177
Tm=gp_Trsf(); Tm.SetMirror(gp_Ax2(gp_Pnt(177.0,0,0),gp_Dir(1,0,0)))
fan_r=fix(BRepBuilderAPI_Transform(fan_l,Tm,True).Shape())
fan_he=mv(fan2510(),(164.505,144.547,59.3))
print('fan_l',[round(v,2) for v in bbox(fan_l)],'fan_r',[round(v,2) for v in bbox(fan_r)],'2510',[round(v,2) for v in bbox(fan_he)])
# ---- cowling remix C
MAGX=[(154.0,164.0),(190.0,200.0)]; MAGZ=(75.0,95.0)
PINL=(154.5,54.5); PINR=(199.5,54.5); PR=1.55; PD=7.0
cuts=[box(x0-0.05,YC-1,MAGZ[0]-0.05,x1+0.05,YC+1.2,MAGZ[1]+0.05) for x0,x1 in MAGX]           # Q20x10x1 pockets, 0.2 recess
cuts.append(cyl((PINL[0],YC-1,PINL[1]),(0,1,0),PR,1+PD))
cuts.append(BRepPrimAPI_MakeCone(gp_Ax2(gp_Pnt(PINL[0],YC-0.01,PINL[1]),gp_Dir(0,1,0)),PR+0.51,PR,0.5).Shape())
cuts.append(slotY(PINR[0],PINR[1],YC-1,1+PD,PR,0.75))
cwr=fix(cut(c0,*cuts))
mag_t=fuse(*[box(x0,YC+0.2,MAGZ[0],x1,YC+1.2,MAGZ[1]) for x0,x1 in MAGX])
print('remix valid',valid(cwr))
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
def vol(s):
    g=GProp_GProps(); BRepGProp.VolumeProperties_s(s,g); return g.Mass()
def ov(a,b): return vol(BRepAlgoAPI_Common(a,b).Shape())
old=rd('/home/claude/dock/brep5/cowling_remix.brep')
for nm,f in (('4010 links',fan_l),('4010 rechts',fan_r),('2510',fan_he)):
    print(f'{nm:12s} Ueberdeckung mit Original {ov(f,c0):7.2f} mm3 | alter Remix (Rev B) {ov(f,old):7.2f} mm3 | neuer Remix {ov(f,cwr):7.2f} mm3 | Werkzeugmagnete neu {ov(f,mag_t):5.2f}')
oldmag=rd('/home/claude/dock/brep5/mag_tool.brep'); sl=rd('/home/claude/dock/brep5/sleeve.brep')
print('alte Werkzeugmagnete vs Luefter',round(ov(oldmag,fuse(fan_l,fan_r,fan_he)),2),' Huelse vs Luefter',round(ov(sl,fuse(fan_l,fan_r,fan_he)),2))
for k,v in (('fan_l',fan_l),('fan_r',fan_r),('fan_he',fan_he),('cowling_remix_c',cwr),('mag_tool_c',mag_t)):
    BRepTools.Write_s(v,f'{k}.brep')
