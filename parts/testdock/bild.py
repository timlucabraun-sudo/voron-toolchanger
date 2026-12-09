"""Bild Testdock: Schnitt YZ und 3D-Ansicht von der Werkzeugseite -> out/Testdock_Bild.png.   python parts/testdock/bild.py"""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import importlib.util
import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon as MP, Circle
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
_sp = importlib.util.spec_from_file_location('testdock_build', HERE / 'build.py'); td = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(td)
from vtc import *
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
D = td.D
def tris(s, tol=0.3):
    BRepMesh_IncrementalMesh(s, tol, False, 0.5, True); out = []
    e = TopExp_Explorer(s, TopAbs_FACE)
    while e.More():
        f = TopoDS.Face(e.Current()); loc = TopLoc_Location(); t = BRep_Tool.Triangulation_s(f, loc)
        if t:
            tr = loc.Transformation(); P = np.array([[q.X(), q.Y(), q.Z()] for q in (t.Node(i).Transformed(tr) for i in range(1, t.NbNodes() + 1))])
            for i in range(1, t.NbTriangles() + 1):
                a, b, c = t.Triangle(i).Get(); out.append(P[[a - 1, b - 1, c - 1]])
        e.Next()
    return np.array(out)
fig = plt.figure(figsize=(17, 8.5), dpi=110)
ax = fig.add_subplot(1, 2, 1)
p = td.profil()
ax.add_patch(MP(np.array(p.exterior.coords), closed=True, fc=(0.86, 0.36, 0.12), ec='k', lw=0.6))
for r in p.interiors: ax.add_patch(MP(np.array(r.coords), closed=True, fc='white', ec='k', lw=0.6))
ax.add_patch(Rectangle((-38, D.RAIL_Z0), 20, 20, fc='0.7', ec='k', lw=0.5)); ax.text(-28, D.Z_M5_HOLM, 'Holm\n2020', ha='center', va='center', fontsize=7)
sy, sz = td.STREBE['y'], td.STREBE['z']
ax.add_patch(Rectangle((sy[0], sz[0]), 20, 20, fc='0.7', ec='k', lw=0.5)); ax.text(sy[0] + 10, sz[0] + 10, 'Quer-\nstrebe\n2020', ha='center', va='center', fontsize=7)
ax.axvline(D.YB, color='0.4', ls=':', lw=0.8); ax.text(D.YB + 0.5, 470, 'Cowling-Front Y −9,053', fontsize=7, rotation=90, va='top')
ax.add_patch(Rectangle((D.YB - D.PIN_IN, D.PIN_Z - 2), D.PIN_L, 4, fc='0.6', ec='k', lw=0.4)); ax.text(D.YB + 4, D.PIN_Z + 3, f'Stift {D.PIN_D:g}x{D.PIN_L:g}', fontsize=7)
ax.add_patch(Rectangle((D.MAG_FLAECHE - D.MAG_T, D.MAG_ZM - D.MAG_D / 2), D.MAG_T, D.MAG_D, fc='0.4', ec='k', lw=0.4)); ax.text(D.YB + 1, D.MAG_ZM - 2, f'Magnet Ø{D.MAG_D:g}x{D.MAG_T:g}', fontsize=7)
ax.add_patch(Circle((S('werkzeug.dock_duese.y'), S('werkzeug.dock_duese.z')), 1.5, fc='r')); ax.text(24, 341, 'Düse', fontsize=7)
for (y, z), t in (((-41, D.Z_M5_HOLM), 'M5 in Holm-Frontnut'), ((-35, td.Z_M5_UNTEN), 'M5 von innen in Strebe'), ): ax.annotate(t, (y, z), (y - 35, z + 10), fontsize=7, arrowprops=dict(arrowstyle='->', lw=0.5))
ax.set_xlim(-80, 40); ax.set_ylim(295, 500); ax.set_aspect('equal'); ax.grid(lw=0.3); ax.set_xlabel('Y (Welt)'); ax.set_ylabel('Z (Welt)')
ax.set_title('Schnitt YZ (Profil über die ganze Breite 60 mm, Werkzeugseite rechts)')
ax2 = fig.add_subplot(1, 2, 2, projection='3d')
for n, s in read_step_named(td.OUT / 'Testdock_welt.step'):
    if not solids(s): continue
    if 'Querstrebe' in n: s = common(s, box(117, -100, 0, 237, 0, 600))
    c = (0.86, 0.36, 0.12) if 'Testdock T2' in n else (0.62, 0.62, 0.66) if 'Querstrebe' in n else (0.35, 0.35, 0.38)
    T = tris(s); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N /= (np.linalg.norm(N, axis=1)[:, None] + 1e-12)
    L = np.array([0.3, 0.8, 0.5]); L /= np.linalg.norm(L); sh = 0.4 + 0.6 * np.abs(N @ L)
    ax2.add_collection3d(Poly3DCollection(T, facecolors=[(c[0] * v, c[1] * v, c[2] * v) for v in sh], edgecolor='none'))
ax2.set_xlim(117, 237); ax2.set_ylim(-80, 40); ax2.set_zlim(300, 500); ax2.set_box_aspect((120, 120, 200))
ax2.view_init(15, 55); ax2.set_title('Ansicht von der Werkzeugseite'); ax2.set_xlabel('X'); ax2.set_ylabel('Y'); ax2.set_zlabel('Z')
plt.tight_layout(); plt.savefig(td.OUT / 'Testdock_Bild.png')
