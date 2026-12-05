import sys; sys.path.insert(0,'/home/claude/dock'); sys.path.insert(0,'/home/claude/alu'); sys.path.insert(0,'/home/claude/c1')
from geo import *
from alu import rd, mv
from render import Scene
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut
L=lambda k: rd(f'/home/claude/c1/brep2/{k}.brep')
D=(0,-150,300); xc=177.0; off=(xc-177,D[1],D[2])
T=lambda k: mv(rd(f'{k}.brep'),off)
cw,mt,fl,fr,fh=T('cowling_remix_c'),T('mag_tool_c'),T('fan_l'),T('fan_r'),T('fan_he')
clip=box(xc-45,-60,325,xc+45,60,420)
C=lambda s,b=clip: BRepAlgoAPI_Common(s,b).Shape()
P={k:C(L(k)) for k in ('leiste','pad','stifte','magnete','pad_schrauben','fb_strip','fb_clamp','fb_clamp_screws','fb_adj_screw')}
# 1) section at the left pin plane x = xc-22.5, keep x > plane
half=box(xc-22.5,-60,325,xc+45,60,420)
S=Scene(1500,1100)
col={'leiste':(0.2,0.2,0.23),'pad':(0.86,0.36,0.12),'stifte':(0.75,0.77,0.8),'magnete':(0.65,0.67,0.72),'pad_schrauben':(0.05,0.05,0.06)}
for k,c in col.items(): S.add(C(P[k],half),c)
S.add(C(cw,half),(0.25,0.27,0.3)); S.add(C(mt,half),(0.65,0.67,0.72))
for f in (fl,fr,fh): S.add(C(f,half),(0.95,0.75,0.2))
S.cam((xc,10,370),(xc-260,-120,450),(0,0,1),120); S.save('_revc_schnitt.png')
# 2) dock pad from the tool side (tool hidden) + ghost fans
S=Scene(1500,1100)
for k,c in col.items(): S.add(P[k],c)
for k in ('fb_strip','fb_clamp','fb_clamp_screws','fb_adj_screw'): S.add(P[k],(0.6,0.62,0.66))
S.cam((xc,-12,370),(xc+150,180,420),(0,0,1),110); S.save('_revc_pad.png'); print('ok')
