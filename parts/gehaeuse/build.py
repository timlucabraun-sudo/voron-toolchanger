"""Gehäuse Konzept B (AP5): einschalige PC-Scheiben 4 mm auf dünner Dichtung, umlaufende Rundkanten-Abdeckungen R20
(aufgerastet auf verschraubte Rastsockel), Fronttür bündig in der Scheibenebene, neigbares Display im oberen Frontband.

Stand Konzept/Rendering, KEINE Fertigungsdaten. Maße des Rahmens aus interfaces/schnittstellen.yaml, Hüllmaße unten.

  python parts/gehaeuse/build.py            # -> out/Gehaeuse_KonzeptB_welt.step (+ Tür/Display offen für Renderings)
"""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from vtc import *
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Curve

OUT = part_dir('gehaeuse') / 'out'
RX, RY, RZ = S('rahmen.aussen.x'), S('rahmen.aussen.y'), S('rahmen.aussen.z')
RW_Y = S('rueckwand.y_innen') + S('rueckwand.dicke')          # Außenfläche Rückwand 475

# --- Konzeptmaße ----------------------------------------------------------------------------------------
T_PC   = 4.0      # Scheibe PC (Makrolon), einschalig
DICHT  = 1.5      # Dichtband Scheibe -> Profil (Silikonschaum)
T_KAP  = 2.5      # Wandstärke Abdeckkappe = Absatz Kappe -> Scheibe
R      = 20.0     # Rundkante (senkrecht und oben)
R_UNTEN = 3.0     # Unterkante Sockel
LIPPE  = 20.0     # ebene Überlappung der Kappe über die Scheibe (ab Ende Rundung)
BAND   = R + LIPPE
SPALT  = 2.0      # Tür -> Kappe

XS0 = RX[0] - DICHT - T_PC - T_KAP          # -86   Außenfläche Kappe links
XS1 = RX[1] + DICHT + T_PC + T_KAP          # 440
YF  = -52.5       # Kappe vorn: Tür außen Y -50 (Dockleiste-Schrauben bis Y -43,8, Tür innen -46)
YR  = 488.0       # Kappe hinten: hintere Rundung muss die Rückwandecke (X -78 / Y 475 / Z 691,9) umschließen
ZT  = 702.0       # Kappe oben: Ecke oben vorn/hinten umschließt Rahmenecke Z 691,9
ZB  = -129.0      # Sockel unten, über den Gummifüßen (Fußplatten Z -127 liegen innen)
Z_GURT = RZ[0] + 20.0                       # Oberkante Sockel = Unterkante Scheiben-Sichtfeld (-38)
Z_KOPF = 586.0    # Unterkante oberes Frontband (Display)
TUER_Y = (YF + T_KAP, YF + T_KAP + T_PC)    # -50 … -46

def _fillet(s, r, pred):
    mk = BRepFilletAPI_MakeFillet(s); e = TopExp_Explorer(s, TopAbs_EDGE); n = 0; seen = []
    while e.More():
        ed = TopoDS.Edge(e.Current()); c = BRepAdaptor_Curve(ed)
        a, b = c.Value(c.FirstParameter()), c.Value(c.LastParameter())
        A, B = (a.X(), a.Y(), a.Z()), (b.X(), b.Y(), b.Z())
        if pred(A, B) and not any(ed.IsSame(x) for x in seen): mk.Add(r, ed); seen.append(ed); n += 1
        e.Next()
    mk.Build(); return mk.Shape()

def rundkasten(x0, y0, z0, x1, y1, z1, r, r_unten=None):
    b = box(x0, y0, z0, x1, y1, z1)
    senk = lambda A, B: abs(A[0] - B[0]) < 1e-6 and abs(A[1] - B[1]) < 1e-6
    b = _fillet(b, r, senk)
    b = _fillet(b, r, lambda A, B: abs(A[2] - z1) < 1e-6 and abs(B[2] - z1) < 1e-6)
    if r_unten: b = _fillet(b, r_unten, lambda A, B: abs(A[2] - z0) < 1e-6 and abs(B[2] - z0) < 1e-6)
    return b

def kappe():
    """Abdeckung: Rundkörper als Schale (unten offen), Fenster je Seite ausgeschnitten -> 12 Rundkanten + Sockel + Kopfband."""
    aussen = rundkasten(XS0, YF, ZB, XS1, YR, ZT, R, R_UNTEN)
    t = T_KAP
    innen = rundkasten(XS0 + t, YF + t, ZB - 10, XS1 - t, YR - t, ZT - t, R - t)
    s = cut(aussen, innen)
    f = []
    f.append(box(XS0 - 1, YF + BAND, Z_GURT, XS0 + t + 1, YR - BAND, ZT - BAND))          # links
    f.append(box(XS1 - t - 1, YF + BAND, Z_GURT, XS1 + 1, YR - BAND, ZT - BAND))          # rechts
    f.append(box(XS0 + BAND, YF - 1, Z_GURT, XS1 - BAND, YF + t + 1, Z_KOPF))             # vorn = Türöffnung
    f.append(box(XS0 + BAND, YR - t - 1, Z_GURT, XS1 - BAND, YR + 1, ZT - BAND))          # hinten = Rückwand sichtbar
    f.append(box(XS0 + BAND, YF + BAND, ZT - t - 1, XS1 - BAND, YR - BAND, ZT + 1))       # oben
    # Griffmulde rechts an der Türkante
    gx = XS1 - BAND
    g = fuse(box(gx - 1, YF - 1, 250, gx + 13, TUER_Y[1], 330),
             cyl((gx + 6, YF - 1, 250), (0, 1, 0), 7, 7), cyl((gx + 6, YF - 1, 330), (0, 1, 0), 7, 7))
    f.append(g)
    # Lüftungsschlitze Sockel links/rechts
    for i in range(5):
        z = -104 + i * 9
        for x0 in (XS0 - 1, XS1 - t - 1):
            f.append(box(x0, 60, z, x0 + t + 2, 380, z + 4))
    # Display-Tasche im Kopfband
    f.append(box(*DISP_XZ[:1], YF - 1, DISP_XZ[2], DISP_XZ[1], YF + t + 1, DISP_XZ[3]))
    # Taster + USB-C Sockel vorn rechts
    f.append(cyl((360, YF - 1, -84), (0, 1, 0), 6, t + 2))
    f.append(box(330, YF - 1, -86.5, 339, YF + t + 1, -83.3))
    s = cut(s, *f)
    # Rückwand-Rücksprung: Kappe hinten steht 10,5 vor der Alu-Rückwand -> umlaufende Leibung bis zur Rückwand
    x0, x1, z0, z1 = XS0 + BAND, XS1 - BAND, Z_GURT, ZT - BAND
    leib = cut(box(x0 - t, RW_Y + 0.05, z0 - t, x1 + t, YR - t + 0.01, z1 + t), box(x0, RW_Y, z0, x1, YR, z1))
    s = fuse(s, leib)
    return fix(s)

DISP_XZ = (107.0, 247.0, 595.0, 680.0)      # Tasche X0, X1, Z0, Z1 (5"-Display, 140 x 86)

def display(winkel=0.0):
    x0, x1, z0, z1 = DISP_XZ
    k = box(x0 + 0.5, YF, z0 + 0.5, x1 - 0.5, YF + 11.5, z1 - 0.5)
    k = fillet_parallel_edges(k, 4, [(x0 + 0.5, z0 + 0.5), (x1 - 0.5, z0 + 0.5), (x0 + 0.5, z1 - 0.5), (x1 - 0.5, z1 - 0.5)], axis='y')
    glas = box(x0 + 13, YF - 0.3, z0 + 10, x1 - 13, YF, z1 - 12)      # aktive Fläche ~ 113 x 63
    ach = (0, YF + 6, z1 - 3)
    if winkel:
        k = rot(k, ach, (1, 0, 0), -winkel); glas = rot(glas, ach, (1, 0, 0), -winkel)
    return k, glas

def display_tasche():
    x0, x1, z0, z1 = DISP_XZ
    return cut(box(x0 - 2, YF + T_KAP, z0 - 2, x1 + 2, -38.6, z1 + 2), box(x0, YF, z0, x1, -40.6, z1))

def scheiben():
    g = 0.05
    y0, y1 = YF + R, YR - R          # Scheibe reicht bis Ende Rundung unter die Lippe
    z1 = ZT - R
    L = box(RX[0] - DICHT - T_PC, y0 + 2, RZ[0] + 2, RX[0] - DICHT - g, y1 - 2, z1 - 2)
    Rr = box(RX[1] + DICHT + g, y0 + 2, RZ[0] + 2, RX[1] + DICHT + T_PC, y1 - 2, z1 - 2)
    D = box(XS0 + R + 2, y0 + 2, ZT - T_KAP - T_PC, XS1 - R - 2, y1 - 2, ZT - T_KAP - g)
    return L, Rr, D

def tuer(winkel=0.0):
    x0, x1 = XS0 + BAND + SPALT, XS1 - BAND - SPALT
    z0, z1 = Z_GURT + SPALT, Z_KOPF - SPALT
    t = box(x0, TUER_Y[0] + 0.05, z0, x1, TUER_Y[1], z1)
    t = fillet_parallel_edges(t, 3, [(x0, z0), (x1, z0), (x0, z1), (x1, z1)], axis='y')
    frit = cut(box(x0 + 0.5, TUER_Y[1], z0 + 0.5, x1 - 0.5, TUER_Y[1] + 0.3, z1 - 0.5), box(x0 + 16, TUER_Y[1] - 1, z0 + 16, x1 - 16, TUER_Y[1] + 1, z1 - 16))
    ach = (XS0 + BAND, YF - 3.6, 0)
    band = []
    for za, zb in ((z0 + 20, z0 + 60), (z1 - 60, z1 - 20)):
        band.append(fuse(cyl((ach[0], ach[1], za), (0, 0, 1), 3.2, zb - za), box(ach[0], ach[1] - 1, za, ach[0] + 30, TUER_Y[0] + 0.05 - 0.01, zb)))
    if winkel:
        t, frit = rot(t, ach, (0, 0, 1), winkel), rot(frit, ach, (0, 0, 1), winkel)
        band = [rot(b, ach, (0, 0, 1), winkel) for b in band]
    return t, frit, band

def anschlag():
    """Türanschlag mit Dichtfläche (Rahmen innen hinter der Kappe), Y -46 … -44,5."""
    y0 = TUER_Y[1] + 0.35          # hinter dem Siebdruckrand der Tür
    a = box(XS0 + 10, y0, Z_GURT - 10, XS1 - 10, y0 + 1.5, Z_KOPF + 6)
    return cut(a, box(XS0 + BAND + 8, y0 - 1, Z_GURT + 8, XS1 - BAND - 8, y0 + 3, Z_KOPF - 8))

FARBE = {'kappe': (38, 40, 44), 'pc': (120, 130, 140), 'frit': (12, 12, 14), 'disp': (20, 20, 22), 'glas': (10, 20, 35), 'band': (60, 62, 66)}

def bauen():
    k = kappe(); assert valid(k), 'Kappe ungültig'
    L, Rr, D = scheiben(); t, frit, band = tuer(); d, g = display(); a = anschlag(); dt = display_tasche()
    teile = [('Gehaeuse B Abdeckkappen R20', k, FARBE['kappe']), ('Gehaeuse B Seitenscheibe links PC4', L, FARBE['pc']),
             ('Gehaeuse B Seitenscheibe rechts PC4', Rr, FARBE['pc']), ('Gehaeuse B Dachscheibe PC4', D, FARBE['pc']),
             ('Gehaeuse B Tuer PC4', t, FARBE['pc']), ('Gehaeuse B Tuer Siebdruckrand', frit, FARBE['frit']),
             ('Gehaeuse B Tueranschlag', a, FARBE['kappe']), ('Gehaeuse B Display 5in', d, FARBE['disp']),
             ('Gehaeuse B Display Glas', g, FARBE['glas']), ('Gehaeuse B Displaytasche', dt, FARBE['kappe'])]
    teile += [(f'Gehaeuse B Tuerband {i+1}', b, FARBE['band']) for i, b in enumerate(band)]
    write_step(OUT / 'Gehaeuse_KonzeptB_welt.step', teile)
    t2, f2, b2 = tuer(-105); d2, g2 = display(30)
    write_step(OUT / 'Gehaeuse_KonzeptB_offen.step', [('Tuer offen', t2, FARBE['pc']), ('Tuer Siebdruckrand offen', f2, FARBE['frit']),
               ('Display geneigt', d2, FARBE['disp']), ('Display Glas geneigt', g2, FARBE['glas'])] + [(f'Tuerband offen {i+1}', b) for i, b in enumerate(b2)])
    print(f'Kappe Volumen {volume(k)/1e3:.0f} cm³, Hülle {XS1-XS0:.1f} x {YR-YF:.1f} x {ZT-ZB:.1f} mm (+Füße bis Z -143,1)')
    for n, s, *_ in teile: print(f'  {n}: bbox {[round(v,1) for v in bbox(s)]}')

if __name__ == '__main__':
    bauen()
