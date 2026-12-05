"""STEP lesen/schreiben (mit Namen und Farben), STL schreiben, BREP-Cache."""
from OCP.STEPControl import STEPControl_Reader, STEPControl_AsIs
from OCP.STEPCAFControl import STEPCAFControl_Writer, STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label, TDF_ChildIterator
from OCP.Quantity import Quantity_Color, Quantity_TypeOfColor
from OCP.StlAPI import StlAPI_Writer
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Shape
from OCP.TopLoc import TopLoc_Location
import pathlib
try:
    from OCP.Message import Message, Message_Gravity
    for _p in list(Message.DefaultMessenger_s().Printers()): _p.SetTraceLevel(Message_Gravity.Message_Fail)
except Exception:
    pass

def read_step(fn):
    r = STEPControl_Reader(); r.ReadFile(str(fn)); r.TransferRoots(); return r.OneShape()
def read_step_named(fn):
    """Liste (Name, Shape) aller Blatt-Körper eines STEP mit Produktnamen, in Weltlage."""
    doc = TDocStd_Document(TCollection_ExtendedString('d'))
    r = STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(str(fn)); r.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); out = []
    def name(l):
        a = TDataStd_Name()
        n = a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(), a) else '?'
        return '?' if n.startswith('=>') or not n.strip() else n   # OCC-Ersatzname unbenannter Instanzen
    def children(l):
        it = TDF_ChildIterator(l, False); out_ = []
        while it.More(): out_.append(it.Value()); it.Next()
        return out_
    def walk(l, loc, nm):
        comps = [c for c in children(l) if st.IsComponent_s(c)] if st.IsAssembly_s(l) else []
        if not comps:
            s = st.GetShape_s(l); out.append((nm or name(l), s.Moved(loc) if not loc.IsIdentity() else s)); return
        for c in comps:
            ref = TDF_Label(); st.GetReferredShape_s(c, ref)
            walk(ref, loc * st.GetLocation_s(c), name(c) if name(c) != '?' else name(ref))
    for l in children(st.Label()):
        if st.IsFree_s(l) and st.IsShape_s(l): walk(l, TopLoc_Location(), None)
    return out
def write_step(fn, items):
    """items: Liste (Name, Shape, (r,g,b) 0..255 oder None)."""
    doc = TDocStd_Document(TCollection_ExtendedString('d'))
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    for it in items:
        n, s = it[0], it[1]; c = it[2] if len(it) > 2 else None
        l = st.AddShape(s, False); TDataStd_Name.Set_s(l, TCollection_ExtendedString(n))
        if c: ct.SetColor(l, Quantity_Color(c[0] / 255, c[1] / 255, c[2] / 255, Quantity_TypeOfColor.Quantity_TOC_RGB), XCAFDoc_ColorType.XCAFDoc_ColorGen)
    pathlib.Path(fn).parent.mkdir(parents=True, exist_ok=True)
    w = STEPCAFControl_Writer(); w.SetNameMode(True); w.SetColorMode(True); w.Transfer(doc, STEPControl_AsIs)
    assert int(w.Write(str(fn))) == 1, f'STEP-Export fehlgeschlagen: {fn}'
def write_stl(fn, s, tol=0.02):
    pathlib.Path(fn).parent.mkdir(parents=True, exist_ok=True)
    BRepMesh_IncrementalMesh(s, tol, False, 0.2, True); StlAPI_Writer().Write(s, str(fn))
def write_brep(fn, s): BRepTools.Write_s(s, str(fn))
def read_brep(fn):
    s = TopoDS_Shape(); BRepTools.Read_s(s, str(fn), BRep_Builder()); return s
__all__ = ['read_step', 'read_step_named', 'write_step', 'write_stl', 'write_brep', 'read_brep']
