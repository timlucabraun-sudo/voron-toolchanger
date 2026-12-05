import sys; sys.path.insert(0,'/home/claude/dock'); sys.path.insert(0,'/home/claude/alu'); sys.path.insert(0,'.')
import numpy as np
import leiste2 as LZ
from geo import *
from alu import rd, mv
from OCP.gp import gp_Trsf, gp_Ax1, gp_Pnt, gp_Dir, gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
exec(open('export_c.py').read().split("L=lambda k")[0].split("sys.argv=['x']")[0])
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
from OCP.TDataStd import TDataStd_Name
from OCP.Quantity import Quantity_Color, Quantity_TypeOfColor
def write(fn,items):
    doc=TDocStd_Document(TCollection_ExtendedString("d")); st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); ct=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    for n,s,c in items:
        l=st.AddShape(s,False); TDataStd_Name.Set_s(l,TCollection_ExtendedString(n))
        ct.SetColor(l,Quantity_Color(*[x/255 for x in c],Quantity_TypeOfColor.Quantity_TOC_RGB),XCAFDoc_ColorType.XCAFDoc_ColorGen)
    w=STEPCAFControl_Writer(); w.SetNameMode(True); w.SetColorMode(True); w.Transfer(doc,STEPControl_AsIs); print(fn,w.Write(fn))
LZ.ENGRAVE=False
P=LZ.build()
sheet=P['leiste']; print('Blech gueltig',valid(sheet),[round(v,2) for v in bbox(sheet)])
write('Dockleiste_Biegeteil.step',[('Dockleiste T0-T4 Biegeteil AlMg3 3mm',sheet,(60,60,66))])
BRepTools.Write_s(sheet,'brep2/leiste_ohne_gravur.brep')
# pad, print orientation: tool face on the bed
pad=LZ.pad(177.0)
T=gp_Trsf(); T.SetRotation(gp_Ax1(gp_Pnt(0,0,0),gp_Dir(1,0,0)),-np.pi/2)
p=BRepBuilderAPI_Transform(pad,T,True).Shape(); b=bbox(p)
p=mv(p,(-(b[0]+b[3])/2,-(b[1]+b[4])/2,-b[2])); print('Pad Drucklage',[round(v,2) for v in bbox(p)],valid(p))
write('Dock_Pad_Druckteil.step',[('Dock-Pad (Druck, PC/PA-CF) Drucklage',p,(220,95,30))])
BRepMesh_IncrementalMesh(p,0.02,False,0.2,True); w=StlAPI_Writer(); w.Write(p,'Dock_Pad_Druckteil.stl'); print('stl ok')
