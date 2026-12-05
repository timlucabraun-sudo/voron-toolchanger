import sys; sys.path.insert(0,'/home/claude/dock'); sys.path.insert(0,'/home/claude/alu'); sys.path.insert(0,'/home/claude/scripts')
import numpy as np
from geo import *
from alu import rd
from mate import tshape
import common
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
from OCP.TDataStd import TDataStd_Name
from OCP.Quantity import Quantity_Color, Quantity_TypeOfColor
from OCP.StlAPI import StlAPI_Writer
from OCP.BRepMesh import BRepMesh_IncrementalMesh
def write(fn,items):
    doc=TDocStd_Document(TCollection_ExtendedString("d")); st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); ct=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    for n,s,c in items:
        l=st.AddShape(s,False); TDataStd_Name.Set_s(l,TCollection_ExtendedString(n))
        ct.SetColor(l,Quantity_Color(c[0]/255,c[1]/255,c[2]/255,Quantity_TypeOfColor.Quantity_TOC_RGB),XCAFDoc_ColorType.XCAFDoc_ColorGen)
    w=STEPCAFControl_Writer(); w.SetNameMode(True); w.SetColorMode(True); w.Transfer(doc,STEPControl_AsIs); print(fn,w.Write(fn))
cw=rd('cowling_remix_c.brep'); mt=rd('mag_tool_c.brep')
from OCP.TopAbs import TopAbs_SOLID
mags=[]; e=TopExp_Explorer(mt,TopAbs_SOLID)
while e.More(): mags.append(TopoDS.Solid(e.Current())); e.Next()
write('T0_Cowling_Remix_Dock_RevC.step',[('A4T Cowling Remix (Dock) Rev C',cw,(30,30,32))]+[(f'Magnet Werkzeug Q20x10x1 SH{"" if i==0 else " (2)"}',m,(170,172,178)) for i,m in enumerate(mags)])
write('A4T_Luefter.step',[('4010 Radialluefter links',rd('fan_l.brep'),(45,45,48)),('4010 Radialluefter rechts',rd('fan_r.brep'),(45,45,48)),('2510 Hotend-Luefter',rd('fan_he.brep'),(45,45,48))])
# print file in A4T CAD orientation (front face on the bed): p_cad = R^T (p - t)
R=common.Rc; t=common.tc; Ri=R.T; ti=-Ri@t
cad=tshape(cw,Ri,ti); print('print bbox',[round(v,2) for v in bbox(cad)])
write('A4T_Cowling_Remix_Dock_RevC_Drucklage.step',[('A4T Cowling Remix (Dock) Rev C',cad,(30,30,32))])
BRepMesh_IncrementalMesh(cad,0.01,False,0.15,True); StlAPI_Writer().Write(cad,'A4T_Cowling_Remix_Dock_RevC.stl'); print('stl ok')
