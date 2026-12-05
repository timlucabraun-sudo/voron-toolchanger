import sys; sys.path.insert(0,'/home/claude/dock'); sys.path.insert(0,'.')
from geo import *
from alu import variant_S, variant_M, rd, mv, DS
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
M=variant_M(177.0); S=variant_S(177.0)
D=(0,-150,300)
fb={k:mv(rd(f'/home/claude/dock/brep5/{k}.brep'),(0,D[1]+DS,D[2])) for k in ('strip','clamp','blocker_pad','adj_screw','clamp_screws')}
write('Dock_Alu_A_Fraesteil.step',[('Alu-Halter A (Fraesteil 6061)',M['fraesteil'],(40,40,44))]+[(f'A {k}',M[k],(150,153,158)) for k in ('pins','mag_dock','strip','clamp','blocker_pad','adj_screw','clamp_screws')])
write('Dock_Alu_B_Blech.step',[('Alu-Halter B (Blech 5052 3mm)',S['blech'],(185,188,192)),('B Magnete',S['magnete'],(150,153,158)),('B Zentrierstifte',S['stifte'],(150,153,158)),('B Schrauben M5',S['schrauben'],(30,30,30))]+[(f'B {k}',v,(150,153,158)) for k,v in fb.items()])
