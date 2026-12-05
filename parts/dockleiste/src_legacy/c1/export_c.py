import sys; sys.path.insert(0,'/home/claude/dock'); sys.path.insert(0,'/home/claude/alu')
from geo import *
from alu import rd
sys.argv=['x']; exec(open('/home/claude/alu/export_alu.py').read().split('M=variant_M')[0].split('from alu import')[0])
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
L=lambda k: rd(f'brep/{k}.brep')
G=(150,153,158)
write('Dockleiste_Blech.step',[('Dockleiste T0-T4 (5052-H32 3mm)',L('leiste'),(38,38,43)),('Dockleiste Gravur (Fuellung)',L('beschriftung'),(210,212,216)),
    ('Dockleiste Magnete 10x20x2',L('magnete'),G),('Dockleiste Einpress-Stifte D4',L('stifte'),G),('Dockleiste Schrauben M5 ISO 7380',L('schrauben'),(25,25,25)),
    ('Flow Blocker Federstahl',L('fb_strip'),G),('Flow Blocker Klemmplatte',L('fb_clamp'),G),('Flow Blocker Pad',L('fb_blocker_pad'),(200,70,45)),
    ('Flow Blocker Stellschraube',L('fb_adj_screw'),G),('Flow Blocker Klemmschrauben',L('fb_clamp_screws'),G)])
