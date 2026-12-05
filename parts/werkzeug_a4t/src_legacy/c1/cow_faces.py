import sys; sys.path.insert(0,'/home/claude/dock'); sys.path.insert(0,'/home/claude/alu')
from geo import *
from alu import rd
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane
from OCP.TopAbs import TopAbs_FACE
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
c0=rd('cowling_orig.brep')
e=TopExp_Explorer(c0,TopAbs_FACE); rows=[]
while e.More():
    f=TopoDS.Face(e.Current()); a=BRepAdaptor_Surface(f)
    if a.GetType()==GeomAbs_Plane:
        pl=a.Plane(); n=pl.Axis().Direction(); 
        if f.Orientation()==1: n=n.Reversed()
        g=GProp_GProps(); BRepGProp.SurfaceProperties_s(f,g); A=g.Mass(); c=g.CentreOfMass()
        if A>30: rows.append((round(A),round(n.X(),3),round(n.Y(),3),round(n.Z(),3),round(c.X(),1),round(c.Y(),1),round(c.Z(),1),[round(v,1) for v in bbox(f)]))
    e.Next()
rows.sort(key=lambda r:-r[0])
for r in rows[:70]: print(r)
