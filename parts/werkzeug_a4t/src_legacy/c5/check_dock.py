import sys; sys.path.insert(0,'/home/claude/dock'); sys.path.insert(0,'/home/claude/alu'); sys.path.insert(0,'/home/claude/c1')
from geo import *
from alu import rd, mv
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
import leiste2 as LZ
def vol(s):
    g=GProp_GProps(); BRepGProp.VolumeProperties_s(s,g); return g.Mass()
def ov(a,b): return vol(BRepAlgoAPI_Common(a,b).Shape())
def dist(a,b):
    d=BRepExtrema_DistShapeShape(a,b); d.Perform(); return d.Value()
L=lambda k: rd(f'/home/claude/c1/brep2/{k}.brep')
T=lambda k: rd(f'{k}.brep')
D=(0,-150,300)
xc=LZ.XC[0]   # check one dock (T0), all docks identical
off=(xc-177,D[1],D[2])
cw=mv(T('cowling_remix_c'),off); mt=mv(T('mag_tool_c'),off)
fans=[mv(T(k),off) for k in ('fan_l','fan_r','fan_he')]
clip=box(xc-40,-60,320,xc+40,60,420)
C=lambda s: BRepAlgoAPI_Common(s,clip).Shape()
pins,pad,mag,leiste=C(L('stifte')),C(L('pad')),C(L('magnete')),C(L('leiste'))
print('Stifte  vs Cowling-Remix  Ueberdeckung %.3f mm3, Abstand %.2f mm'%(ov(pins,cw),dist(pins,cw)))
print('Pad     vs Cowling        Ueberdeckung %.3f mm3, Abstand %.3f mm'%(ov(pad,cw),dist(pad,cw)))
print('Stifte  vs Luefter        Abstand', [round(dist(pins,f),2) for f in fans])
print('Pad     vs Luefter        Abstand', [round(dist(pad,f),2) for f in fans])
print('Magnete Dock vs Werkzeug: Abstand %.2f mm (Luftspalt)'%dist(mag,mt))
print('Werkzeugmagnete vs Luefter Abstand',[round(dist(mt,f),2) for f in fans])
print('Stifte vs Blech: Ueberdeckung %.3f mm3, Abstand %.2f'%(ov(pins,leiste),dist(pins,leiste)))
# pin engagement depth & radial clearance in recess
pb=bbox(pins); print('Stift Y',round(pb[1],2),'..',round(pb[4],2),' Ueberstand vor Pad',round(pb[4]-(-9.053),2))
