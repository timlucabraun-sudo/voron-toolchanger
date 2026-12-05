import sys; sys.path.insert(0,'/home/claude/dock'); sys.path.insert(0,'/home/claude/alu')
from geo import *
from alu import rd
from common import rays
c0=rd('cowling_orig.brep'); R=rays(c0)
for z in (57,56,55,54,53,52,51,50):
    print('z',z,' '.join(f'{x}:{[round(139+v,1) for v in R((x,139,z),(0,1,0))][:4]}' for x in (150,152,154,156,158,196,198,200,202,204)))
