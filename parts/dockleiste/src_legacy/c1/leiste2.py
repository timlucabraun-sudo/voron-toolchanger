import sys; sys.path.insert(0,'/home/claude/dock'); sys.path.insert(0,'/home/claude/alu'); sys.path.insert(0,'/home/claude/c1')
import numpy as np
from geo import *
from alu import rd, mv, sheet_path, poly_prism, common
from torsion2 import section_rings
from exact import exact_prism, unify
from OCP.StdPrs import StdPrs_BRepFont, StdPrs_BRepTextBuilder
from OCP.NCollection import NCollection_String
from OCP.gp import gp_Ax3, gp_Pnt, gp_Dir, gp_Vec
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace
# ---------------- constants (world, mm)
T=3.0; RI=3.0
RAIL_Z0,RAIL_Z1=471.904,491.904; YFR=-38.0          # frame front plane (rail + uprights)
Y_FP=YFR-T/2                                         # front plate centre line  -39.5
Z_ST=402.5                                           # step centre line (faces 401/404)
PAD=5.0                                              # printed pad between web and cowling
Y_W=-9.053-PAD-T/2                                   # web centre line (web back face -14.053, pad face = cowling front -9.053)
Z_ARM=334.5-T/2                                      # arm centre line (top face 334.5 = old arm top)
X0,X1=-9.0,363.0                                     # web/step length: Monolith AWD front mounts end at X -14.4 / 368.4
XL,XR=-78.0,432.0                                    # front plate incl. wings on the uprights
XC=[21.0,99.0,177.0,255.0,333.0]                     # pitch 78 (Monolith AWD: cowling T0/T4 clear of front mounts)
PADSCR=[(-12.0,348.0),(12.0,348.0),(0.0,393.0)]           # pad screws (clear of pins, magnets, fan window)
PZ0,PZ1,PX=340.0,399.0,30.0
PIN_DX,PIN_Z=22.5,354.5                              # dowel pins 3x10 (A4T lower lobes, tool local x 154.5/199.5, z 54.5)
MAG_DX=(13.0,23.0); MAG_Z=(375.0,395.0)              # magnets Q20x10x3 (dock) / Q20x10x1 (tool), clear of the 4010 pockets
WIN_Z=372.0                                          # 2510 hotend-fan intake (tool local z 72)
BOLTS_M5=[(-40.0,481.904),(57.0,481.904),(137.0,481.904),(217.0,481.904),(297.0,481.904),(394.0,481.904),(-68.0,425.0),(-68.0,460.0),(422.0,425.0),(422.0,460.0)]
Y_ARM_END=9.0                                        # like the printed arm (Y 9) + 4 mm clamp shift; strip stays free behind it
ENGRAVE=True
def build():
    P={}
    main=exact_prism([(Y_FP,RAIL_Z1),(Y_FP,Z_ST),(Y_W,Z_ST),(Y_W,Z_ARM+RI+T/2)],T,RI,X0,X1)
    z_fp0=Z_ST+RI+T/2                                    # front plate flat starts (407)
    wings=[box(XL,YFR-T,z_fp0,X0,YFR,RAIL_Z1),box(X1,YFR-T,z_fp0,XR,YFR,RAIL_Z1)]
    arms=[]
    for xc in XC:
        arms.append(exact_prism([(Y_W,Z_ARM+RI+T/2+8),(Y_W,Z_ARM),(Y_ARM_END,Z_ARM)],T,RI,xc-16,xc+16))
    S=unify(fuse(main,*wings,*arms))
    H=[]
    # bend reliefs where the wings leave the S1 bend
    H+=[box(X0-3,YFR-T-1,z_fp0-3,X0,YFR+1,z_fp0+3),box(X1,YFR-T-1,z_fp0-3,X1+3,YFR+1,z_fp0+3)]
    # reliefs at arm roots (web bottom edge between arms sits at the bend tangent)
    for xc in XC:
        for s in (-1,1):
            H.append(box(xc+s*16-(1.5 if s>0 else 0)+(0 if s>0 else -1.5)*0, Y_W-T/2-1, Z_ARM+RI+T/2-0.01, xc+s*16+(1.5 if s>0 else 0)+(0 if s>0 else 0), Y_W+T/2+1, Z_ARM+RI+T/2+3) if False else
                     box(min(xc+s*16,xc+s*17.5),Y_W-T/2-1,Z_ARM+RI+T/2-0.01,max(xc+s*16,xc+s*17.5),Y_W+T/2+1,Z_ARM+RI+T/2+3))
    # front plate: M5 slots to the rail front slot and to the upright front slots (+-2 mm in X)
    for xb in (-40.0,57.0,137.0,217.0,297.0,394.0):
        H.append(slotY(xb,481.904,YFR-T-1,T+2,2.75,2.0))
    for xb in (-68.0,422.0):
        for zb in (425.0,460.0): H.append(slotY(xb,zb,YFR-T-1,T+2,2.75,2.0))
    for xc in XC:
        # light slot (LED strip behind the front plate)
        H.append(slotY(xc,417.0,YFR-T-1,T+2,1.5,11.0))
        # 2510 intake window (air for the hotend fan while parked), M3 holes for the pad, M3 threads in the arm
        H.append(cyl((xc,Y_W-T/2-1,WIN_Z),(0,1,0),12.5,T+2))
        H+=[cyl((xc+dx,Y_W-T/2-1,zz),(0,1,0),1.7,T+2) for dx,zz in PADSCR]                 # M3 screws to the pad
        H+=[cyl((xc+dx,yy,Z_ARM-T/2-1),(0,0,1),1.25,T+2) for dx,yy in ((-9,-4.0),(9,-4.0),(0,4.0))]   # M3 thread (core 2.5)
    S=unify(fix(cut(S,*H)))
    # engraved labels T0..T4 (0.4 mm deep) on the front face
    f=StdPrs_BRepFont(); f.Init(NCollection_String('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'),13.0,0)
    tb=StdPrs_BRepTextBuilder(); txt=[]
    for i,xc in enumerate(XC):
        s=tb.Perform(f,NCollection_String(f'T{i}'),gp_Ax3(gp_Pnt(0,0,0),gp_Dir(0,-1,0),gp_Dir(1,0,0)))
        b=bbox(s); s=mv(s,(xc-(b[0]+b[3])/2,YFR-T-0.01,444.0-(b[2]+b[5])/2))
        txt.append(BRepPrimAPI_MakePrism(s,gp_Vec(0,0.41,0)).Shape())
    if ENGRAVE: S=fix(cut(S,*txt))
    P['leiste']=S
    P['beschriftung']=fuse(*[mv(t_,(0,0.0,0)) for t_ in txt])   # for colouring only (fill of the engraving)
    D=(0,-150,300)
    B5=lambda k: rd(f'/home/claude/dock/brep5/{k}.brep')
    yb=-9.053
    P['magnete']=fuse(*[box(xc+s*a if s>0 else xc-b,yb-0.2-3.0,MAG_Z[0],xc+s*b if s>0 else xc-a,yb-0.2,MAG_Z[1]) for xc in XC for s in (-1,1) for a,b in (MAG_DX,)])
    P['stifte']=fuse(*[pin(xc+dx,PIN_Z,yb-4.0,10.0,1.5,0.5) for xc in XC for dx in (-PIN_DX,PIN_DX)])   # ISO 8734 3x10, 4 mm in the pad
    # flow blocker on the arm: clamp/screws moved +4 mm in Y (bend radius), strip shortened accordingly
    fb={}
    for k in ('strip','clamp','blocker_pad','adj_screw','clamp_screws'):
        s=B5(k); dy=0.0
        s=mv(s,(0,D[1]+dy,D[2]))
        fb[k]=fuse(*[mv(s,(xc-177,0,0)) for xc in XC])
    P.update({'fb_'+k:v for k,v in fb.items()})
    # M5 button-head screws ISO 7380 (head d 9.5 x 2.75) on the front face
    from fasteners import bhcs
    P['schrauben']=fuse(*[bhcs((xb,YFR-T,zb),(0,1,0),5,8.0) for xb,zb in BOLTS_M5])          # 10x M5x8 ISO 7380
    P['pad']=fuse(*[pad(xc) for xc in XC])
    P['pad_schrauben']=fuse(*[bhcs((xc+dx,Y_W-T/2,zz),(0,1,0),3,6.0) for xc in XC for dx,zz in PADSCR])   # 15x M3x6 ISO 7380
    # flow blocker: clamp 2x M3x6 ISO 7380 from above (head on clamp plate Z 336.7), adjuster M3x6 ISO 7380 from below (tip on strip Z 334.65)
    P['fb_clamp_screws']=fuse(*[bhcs((xc+dx,-4.0,336.7),(0,0,-1),3,6.0) for xc in XC for dx in (-9.0,9.0)])
    P['fb_adj_screw']=fuse(*[bhcs((xc,4.0,334.65-6.0),(0,0,1),3,6.0) for xc in XC])
    return P
def pad(xc):
    yb=-9.053; yf=yb-PAD
    p=box(xc-PX,yf,PZ0,xc+PX,yb,PZ1)
    p=fil_dir(p,4.0,(0,1,0))
    H=[box(xc+x0-0.05,yb-3.2,MAG_Z[0]-0.05,xc+x1+0.05,yb+1,MAG_Z[1]+0.05) for x0,x1 in ((-MAG_DX[1],-MAG_DX[0]),MAG_DX)]   # Q20x10x3 pockets, open to the tool, 0.2 recess
    H.append(cyl((xc,yf-1,WIN_Z),(0,1,0),12.0,PAD+2))                                  # 2510 intake window
    H+=[cyl((xc+dx,yb-4.0,PIN_Z),(0,1,0),1.475,5.0) for dx in (-PIN_DX,PIN_DX)]        # blind press fit d2.95 x 4 for 3 m6 dowels
    H+=[cyl((xc+dx,yf-1,zz),(0,1,0),2.0,1+4.5) for dx,zz in PADSCR]                   # heat-set insert M3 (d4.0 x 4.5)
    return fix(cut(p,*H))
def frame():
    F={}
    rail=rd('/home/claude/dock/out/strut510_world.brep'); rail=mv(rail,(0,20,165.904))
    F['holm']=cut(rail,box(-100,-100,0,-58,100,600),box(412,-100,0,500,100,600))
    R=section_rings(rd('/home/claude/dock/out/strut510_world.brep'),177.0,(-70,290,-20,340))
    def prof(map_,a0,a1,axis):
        sh=[]
        for ring in R:
            mp=BRepBuilderAPI_MakePolygon()
            for y,z in ring: mp.Add(gp_Pnt(*map_(y,z,a0)))
            mp.Close(); sh.append(mp.Wire())
        fm=BRepBuilderAPI_MakeFace(sh[0]); 
        for w in sh[1:]: fm.Add(w)
        face=fm.Face(); d={'z':(0,0,a1-a0),'y':(0,a1-a0,0)}[axis]
        return fix(BRepPrimAPI_MakePrism(face,gp_Vec(*d)).Shape())
    for nm,xc in (('senkrecht_links',-68.0),('senkrecht_rechts',422.0)):
        F[nm]=prof(lambda y,z,a,xc=xc:(xc+(y+48.0),-28.0+(z-316.0),a),250.0,RAIL_Z1,'z')
    for nm,xc in (('seitenholm_links',-68.0),('seitenholm_rechts',422.0)):
        F[nm]=prof(lambda y,z,a,xc=xc:(xc+(y+48.0),a,481.904+(z-316.0)),-18.0,120.0,'y')
    return F
if __name__=='__main__':
    P=build(); F=frame()
    for k,v in list(P.items())+list(F.items()):
        BRepTools.Write_s(v,f'brep2/{k}.brep'); print(k,valid(v),[round(x,2) for x in bbox(v)])
