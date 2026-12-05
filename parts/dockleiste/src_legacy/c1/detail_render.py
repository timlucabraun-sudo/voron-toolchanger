import sys; sys.path.insert(0,'/home/claude/dock'); sys.path.insert(0,'/home/claude/alu'); sys.path.insert(0,'.')
from geo import *
from alu import rd, mv
from render import Scene
import leiste2 as LZ
P=LZ.build(); F={k:rd(f'brep2/{k}.brep') for k in ('holm','senkrecht_links','seitenholm_links')}
clip=box(-80,-60,300,70,40,500)
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
C=lambda s: BRepAlgoAPI_Common(s,clip).Shape()
S=Scene(1400,1000)
for k,v in F.items(): S.add(C(v),(0.78,0.80,0.84))
S.add(C(P['leiste']),(0.2,0.2,0.23)); S.add(C(P['pad']),(0.86,0.36,0.12))
for k in ('schrauben','pad_schrauben','fb_clamp_screws','fb_adj_screw'): S.add(C(P[k]),(0.05,0.05,0.06))
for k in ('fb_strip','fb_clamp','stifte','magnete'): S.add(C(P[k]),(0.62,0.64,0.68))
S.cam((10,-15,380),(10+170,-15-260,380-150),(0,0,1),150); S.save('_detail_unten.png')
S.cam((10,-15,380),(10+200,-15+230,380+120),(0,0,1),150); S.save('_detail_hinten.png'); print('ok')
