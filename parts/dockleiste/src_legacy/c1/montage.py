import sys; sys.path.insert(0,'/home/claude/dock'); sys.path.insert(0,'/home/claude/alu'); sys.path.insert(0,'.')
import leiste2 as LZ
from geo import *
from alu import rd, mv
exec(open('order.py').read().split("LZ.ENGRAVE=False")[0].split("exec(open('export_c.py')")[0])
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
LZ.ENGRAVE=True
P=LZ.build()
T=LZ.T; YFR=LZ.YFR
# M5x8 ISO 7380 (head d9.5 x 2.75) + drop-in T-nut M5 (2020 slot)
BOLTS=[(x,481.904,'x') for x in (-40.0,57.0,137.0,217.0,297.0,394.0)]+[(x,z,'z') for x in (-68.0,422.0) for z in (425.0,460.0)]
scr=[];tn=[]
for xb,zb,ax in BOLTS:
    pass
    L_,W_=(10.0,9.5)
    if ax=='x': body=box(xb-L_/2,YFR+2.1,zb-W_/2,xb+L_/2,YFR+4.0,zb+W_/2); neck=box(xb-L_/2,YFR+0.1,zb-2.8,xb+L_/2,YFR+2.1,zb+2.8)
    else:       body=box(xb-W_/2,YFR+2.1,zb-L_/2,xb+W_/2,YFR+4.0,zb+L_/2); neck=box(xb-2.8,YFR+0.1,zb-L_/2,xb+2.8,YFR+2.1,zb+L_/2)
    tn.append(cut(fuse(body,neck),cyl((xb,YFR,zb),(0,1,0),2.5,6.0)))
G=(150,153,158); DK=(25,25,25); ST=(170,172,176)
items=[('Dockleiste T0-T4 (AlMg3 3mm)',P['leiste'],(38,38,43)),('Dockleiste Gravur',P['beschriftung'],(210,212,216))]
for i,xc in enumerate(LZ.XC):
    items.append((f'Dock-Pad T{i} (PC-CF)',LZ.pad(xc),(220,92,30)))
items+=[('Dock-Magnete Q20x10x3 SH',P['magnete'],G),('Dock-Stifte ISO 8734 3x10',P['stifte'],ST),('Dockleiste M5x8 ISO7380',P['schrauben'],DK),('Dockleiste Nutensteine M5',fuse(*tn),G),
        ('Dock-Pad M3x6 ISO7380',P['pad_schrauben'],DK),('Flow Blocker Federstahl 0.2x10',P['fb_strip'],ST),('Flow Blocker Klemmplatte',P['fb_clamp'],G),
        ('Flow Blocker (Platzhalter)',P['fb_blocker_pad'],(200,70,45)),('Flow Blocker Stellschraube M3x6 ISO7380',P['fb_adj_screw'],DK),('Flow Blocker Klemmschrauben M3x6 ISO7380',P['fb_clamp_screws'],DK)]
for n,s,c in items: print(n,valid(s))
write('Dockleiste_Montage.step',items)
