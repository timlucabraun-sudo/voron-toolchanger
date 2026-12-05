import sys, numpy as np
sys.path.insert(0,'/home/claude/scripts')
from flat import load,bbox
from mate import tshape
A='/home/claude/ext/A4T/CAD/'
Rc=np.array([[1,0,0],[0,0,1],[0,-1,0]],float); tc=np.array([177.005,140.947,82.593])
def cowling():
    cw=[s for p,s,c in load(A+'Cowlings/A4T Cowling - Revo-Voron - G2-Orbiter spacing [cw2-tap].step') if 'Revo-Voron' in p[-1]][0]
    return tshape(cw,Rc,tc)
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Lin,gp_Pnt,gp_Dir
def rays(s):
    I=IntCurvesFace_ShapeIntersector(); I.Load(s,1e-4)
    def f(p,d):
        I.Perform(gp_Lin(gp_Pnt(*p),gp_Dir(*d)),-1e9,1e9)
        return sorted(round(I.WParameter(i+1),2) for i in range(I.NbPnt()))
    return f
