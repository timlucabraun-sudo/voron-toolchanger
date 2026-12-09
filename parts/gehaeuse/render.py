"""Renderings Gehäuse Konzept B (VTK, offscreen). Referenzmodell + alle Teile + Gehäuse.

  python parts/gehaeuse/render.py            # -> out/render/*.png  (vorher build.py)
"""
import sys, pathlib, re, math
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / 'assembly'))
import numpy as np, vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
import build as A
from vtc import *
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / 'out' / 'render'

def mesh(s, defl=0.25):
    BRepMesh_IncrementalMesh(s, defl, False, 0.35, True)
    V, F, off = [], [], 0
    ex = TopExp_Explorer(s, TopAbs_FACE)
    while ex.More():
        f = TopoDS.Face(ex.Current()); loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(f, loc)
        if tri is not None:
            tr = loc.Transformation(); n = tri.NbNodes()
            for i in range(1, n + 1):
                p = tri.Node(i).Transformed(tr); V.append((p.X(), p.Y(), p.Z()))
            rev = f.Orientation() == TopAbs_REVERSED
            for i in range(1, tri.NbTriangles() + 1):
                a, b, c = tri.Triangle(i).Get()
                F.append((off + a - 1, off + c - 1, off + b - 1) if rev else (off + a - 1, off + b - 1, off + c - 1))
            off += n
        ex.Next()
    return np.array(V, float), np.array(F, np.int64)

def polydata(V, F):
    pd = vtk.vtkPolyData(); pts = vtk.vtkPoints(); pts.SetData(numpy_to_vtk(V, deep=True)); pd.SetPoints(pts)
    cells = np.hstack([np.full((len(F), 1), 3, np.int64), F]).ravel()
    ca = vtk.vtkCellArray(); ca.SetCells(len(F), numpy_to_vtkIdTypeArray(cells, deep=True)); pd.SetPolys(ca)
    return pd

KONZEPT_A = lambda n, b: 'Konzept A' in n or (n in ('COMPOUND', 'SOLID') and (b[1] < -59.5 or b[2] < -123.9 and b[0] < -93))

# Farbe (r,g,b 0..1), Glanz
ALU = ((0.78, 0.79, 0.81), 0.5); STAHL = ((0.42, 0.43, 0.45), 0.6); DRUCK = ((0.17, 0.17, 0.19), 0.15)
ROT = ((0.80, 0.20, 0.15), 0.2); SCHWARZ = ((0.06, 0.06, 0.07), 0.2); PEI = ((0.80, 0.64, 0.28), 0.3)
REGELN = [(r'Cowling Remix|Dock-Pad', ROT), (r'Flex Sheet', PEI), (r'Magnet Sheet|heater|Belt|Rubber|NEMA|Stepper|Radialluefter|Luefter', SCHWARZ),
          (r'2020|HFSB|MGN|MIC6|Rueckwand|Dockleiste T0|FacePlate|Base Plate|Heat Sink|Heatsink', ALU),
          (r'BHCS|SHCS|SCHS|FHCS|ISO|Pin|Stift|Shaft|Bearing|2RS|MR1|Gear|Idler|Insert|Gewinde|Kugel|Buchse|Magnet|Standoff|Nutenstein|Federstahl', STAHL)]
def farbe(n):
    for rx, c in REGELN:
        if re.search(rx, n): return c
    return DRUCK

GEH = {'Abdeckkappen': ((0.13, 0.135, 0.145), 0.35, 1.0), 'Tueranschlag': ((0.1, 0.1, 0.11), 0.2, 1.0), 'Displaytasche': ((0.1, 0.1, 0.11), 0.2, 1.0),
       'PC4': ((0.30, 0.33, 0.36), 0.9, 0.22), 'Tuer offen': ((0.30, 0.33, 0.36), 0.9, 0.22), 'Siebdruck': ((0.03, 0.03, 0.035), 0.5, 1.0),
       'Display 5in': ((0.05, 0.05, 0.055), 0.4, 1.0), 'Display geneigt': ((0.05, 0.05, 0.055), 0.4, 1.0),
       'Glas': ((1, 1, 1), 0.9, 1.0), 'band': ((0.22, 0.23, 0.25), 0.6, 1.0)}
def geh_farbe(n):
    for k, v in GEH.items():
        if k in n: return v
    return ((0.2, 0.2, 0.2), 0.3, 1.0)

def ui_textur(fn):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(11.3, 6.3), dpi=100); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 113); ax.set_ylim(0, 63); ax.axis('off')
    fig.patch.set_facecolor('#0d1117'); ax.add_patch(plt.Rectangle((0, 0), 113, 63, color='#0d1117'))
    ax.text(4, 56, 'Voron 2.4 TC', color='white', fontsize=20, weight='bold', va='center')
    ax.text(109, 56, 'Kammer 90 °C', color='#f0a23b', fontsize=18, ha='right', va='center')
    for i in range(5):
        x = 4 + i * 21.4; act = i == 2
        ax.add_patch(plt.Rectangle((x, 24), 19, 24, color='#1f6feb' if act else '#21262d'))
        ax.text(x + 9.5, 43, f'T{i}', color='white', fontsize=17, ha='center', va='center', weight='bold')
        ax.text(x + 9.5, 33, '260°' if act else '170°', color='white', fontsize=15, ha='center', va='center')
        ax.text(x + 9.5, 27.5, 'PC-CF' if i % 2 == 0 else 'PETG', color='#8b949e', fontsize=10, ha='center', va='center')
    ax.add_patch(plt.Rectangle((4, 10), 105, 5, color='#21262d')); ax.add_patch(plt.Rectangle((4, 10), 66, 5, color='#3fb950'))
    ax.text(4, 4.5, 'gehaeuse_testteil.gcode', color='#c9d1d9', fontsize=13, va='center'); ax.text(109, 4.5, '63 %  ·  1:42 h', color='#c9d1d9', fontsize=13, ha='right', va='center')
    fig.savefig(fn, facecolor=fig.get_facecolor()); plt.close(fig)

def szene(offen):
    _, ref = A.referenz(); ref, _ = A.ausblenden(ref)
    teile = A.bauteile(); ersetzt = [p for t in teile for p in t.get('referenz_ersetzt', [])]
    items = [(n, s, 'REF') for n, s in ref if not A.match(n, ersetzt) and not KONZEPT_A(n, bbox(s))]
    for t in teile:
        for m in t.get('montage', []):
            p = t['_dir'] / (m if isinstance(m, str) else m['datei'])
            for n, s in read_step_named(p):
                if solids(s): items.append((n, s, t['name']))
    if offen:
        weg = ('Gehaeuse B Tuer PC4', 'Gehaeuse B Tuer Siebdruckrand', 'Gehaeuse B Display 5in', 'Gehaeuse B Display Glas', 'Gehaeuse B Tuerband')
        items = [i for i in items if not i[0].startswith(weg)]
        items += [(n, s, 'gehaeuse') for n, s in read_step_named(HERE / 'out' / 'Gehaeuse_KonzeptB_offen.step')]
    return items

def actors(items, tex_fn, ohne_gehaeuse=False):
    gruppen = {}; acts = []
    tex = vtk.vtkTexture(); r = vtk.vtkPNGReader(); r.SetFileName(str(tex_fn)); tex.SetInputConnection(r.GetOutputPort()); tex.InterpolateOn()
    for n, s, teil in items:
        if teil == 'gehaeuse':
            if ohne_gehaeuse: continue
            col, spec, op = geh_farbe(n)
        else:
            col, spec = farbe(n); op = 1.0
        V, F = mesh(s)
        if len(F) == 0: continue
        if teil == 'gehaeuse' and 'Glas' in n:
            # Bildfläche als Rechteck vor der Glasfront: Hauptachsen der Glasplatte (dünnste = Normale, nach vorn -Y)
            c = V.mean(0); u, sv, vt = np.linalg.svd(V - c); ax_w, ax_h, ax_n = vt
            if ax_w[0] < 0: ax_w = -ax_w
            if ax_h[2] < 0: ax_h = -ax_h
            if ax_n[1] > 0: ax_n = -ax_n
            pw = (V - c) @ ax_w; ph = (V - c) @ ax_h; pn = (V - c) @ ax_n
            o = c + ax_w * pw.min() + ax_h * ph.min() + ax_n * (pn.max() + 0.05)
            ps = vtk.vtkPlaneSource(); ps.SetOrigin(*o); ps.SetPoint1(*(o + ax_w * (pw.max() - pw.min()))); ps.SetPoint2(*(o + ax_h * (ph.max() - ph.min())))
            m = vtk.vtkPolyDataMapper(); m.SetInputConnection(ps.GetOutputPort()); a = vtk.vtkActor(); a.SetMapper(m); a.SetTexture(tex)
            a.GetProperty().SetAmbient(1.0); a.GetProperty().SetDiffuse(0.0); a.GetProperty().SetSpecular(0.3); a.GetProperty().LightingOff(); acts.append(a); continue
        key = (col, spec, op)
        gruppen.setdefault(key, []).append((V, F))
    for (col, spec, op), lst in gruppen.items():
        V = np.vstack([v for v, f in lst]); offs = np.cumsum([0] + [len(v) for v, f in lst[:-1]])
        F = np.vstack([f + o for (v, f), o in zip(lst, offs)])
        nm = vtk.vtkPolyDataNormals(); nm.SetInputData(polydata(V, F)); nm.SetFeatureAngle(35); nm.SplittingOn(); nm.ConsistencyOff(); nm.Update()
        m = vtk.vtkPolyDataMapper(); m.SetInputData(nm.GetOutput()); a = vtk.vtkActor(); a.SetMapper(m)
        p = a.GetProperty(); p.SetColor(*col); p.SetOpacity(op); p.SetDiffuse(0.85); p.SetAmbient(0.18)
        p.SetSpecular(spec); p.SetSpecularPower(40 if op < 1 else 25)
        if op < 1: p.BackfaceCullingOff()
        acts.append(a)
    return acts

def boden(z=-143.1):
    src = vtk.vtkDiskSource(); src.SetInnerRadius(0); src.SetOuterRadius(1400); src.SetCircumferentialResolution(120)
    tr = vtk.vtkTransform(); tr.Translate(177, 218, z - 0.2)
    f = vtk.vtkTransformPolyDataFilter(); f.SetInputConnection(src.GetOutputPort()); f.SetTransform(tr)
    m = vtk.vtkPolyDataMapper(); m.SetInputConnection(f.GetOutputPort()); a = vtk.vtkActor(); a.SetMapper(m)
    a.GetProperty().SetColor(0.86, 0.87, 0.89); a.GetProperty().SetAmbient(0.55); a.GetProperty().SetDiffuse(0.5); a.GetProperty().SetSpecular(0)
    return a

def render(acts, fn, pos, foc=(177, 218, 280), view_angle=24, size=(1800, 1500), ortho=None):
    ren = vtk.vtkRenderer(); ren.SetBackground(0.97, 0.975, 0.98); ren.SetBackground2(0.80, 0.82, 0.85); ren.GradientBackgroundOn()
    for a in acts: ren.AddActor(a)
    ren.AddActor(boden())
    win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetSize(*size); win.AddRenderer(ren); win.SetMultiSamples(0)
    win.SetAlphaBitPlanes(1); ren.SetUseDepthPeeling(1); ren.SetMaximumNumberOfPeels(12); ren.SetOcclusionRatio(0.0); ren.UseFXAAOn()
    lk = vtk.vtkLightKit(); lk.SetKeyLightIntensity(0.95); lk.SetKeyToFillRatio(2.2); lk.SetKeyLightElevation(55); lk.SetKeyLightAzimuth(-25); lk.AddLightsToRenderer(ren)
    cam = ren.GetActiveCamera(); cam.SetFocalPoint(*foc); cam.SetPosition(*pos); cam.SetViewUp(0, 0, 1); cam.SetViewAngle(view_angle)
    if ortho: cam.ParallelProjectionOn(); cam.SetParallelScale(ortho)
    ren.ResetCameraClippingRange()
    win.Render()
    w2i = vtk.vtkWindowToImageFilter(); w2i.SetInput(win); w2i.ReadFrontBufferOff(); w2i.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(str(fn)); wr.SetInputConnection(w2i.GetOutputPort()); wr.Write()
    print('  ', fn.name)

def kamera(az, el, dist, foc=(177, 218, 280)):
    a, e = math.radians(az), math.radians(el)
    return (foc[0] + dist * math.cos(e) * math.sin(a), foc[1] - dist * math.cos(e) * math.cos(a), foc[2] + dist * math.sin(e))

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); tex = OUT / 'Display_UI_Textur.png'; ui_textur(tex)
    nur = sys.argv[1:]
    zu = actors(szene(False), tex)
    jobs = {'1_vorn_links': (zu, kamera(-35, 18, 2600)), '3_hinten_rechts': (zu, kamera(145, 20, 2600)),
            '4_vorn_gerade': (zu, kamera(0, 4, 2600))}
    for k, (acts, pos) in jobs.items():
        if not nur or k in nur: render(acts, OUT / f'Gehaeuse_KonzeptB_{k}.png', pos, foc=(177, 0, 560) if k.startswith('5') else (177, 218, 280))
    if not nur or '2_tuer_offen' in nur or '6_display_geneigt' in nur:
        of = actors(szene(True), tex)
        render(of, OUT / 'Gehaeuse_KonzeptB_2_tuer_offen.png', kamera(30, 16, 3100, (60, 120, 300)), foc=(60, 120, 300))
        render(of, OUT / 'Gehaeuse_KonzeptB_6_display_geneigt.png', kamera(-28, 2, 1000, (177, -20, 600)), foc=(177, -20, 600))
