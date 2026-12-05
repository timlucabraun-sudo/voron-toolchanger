import sys; sys.path.insert(0,'/home/claude/dock'); sys.path.insert(0,'/home/claude/alu')
from geo import *
from alu import rd
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.GProp import GProp_GProps
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepGProp import BRepGProp
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN
c0=rd('cowling_orig.brep')
cls=BRepClass3d_SolidClassifier(c0)
def inside(p):
    cls.Perform(gp_Pnt(*p),1e-6); return cls.State()==TopAbs_IN
import numpy as np
# solid depth map: for (x,z) march in y from 141.0, step 0.25 until outside
print('solid depth from front (mm), rows z, cols x=146..208 step 2')
xs=list(range(146,210,2))
print('     '+''.join(f'{x%100:3d}' for x in xs))
for z in range(104,40,-2):
    row=''
    for x in xs:
        d=0.0; y=141.05
        if not inside((x,y,z)): row+='  .'; continue
        while y<160 and inside((x,y,z)): y+=0.25
        row+=f'{min(y-140.95,99):3.0f}'
    print(f'z{z:3d} '+row)
