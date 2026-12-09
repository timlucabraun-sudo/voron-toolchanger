"""Dockleiste T0–T4: Biegeblech AlMg3 3 mm (Frontplatte, Stufe, Steg, 5 Arme) + 5 Druck-Pads + Stifte, Magnete, Schrauben, Flow Blocker.
Portiert aus dem Legacy-Stand c1/leiste2.py, montage.py, order.py (Rev C, 29.11.2026; git-Historie bis 1bd7390, Ordner src_legacy/).
Maße mit Bezug zu anderen Teilen aus interfaces/schnittstellen.yaml (rahmen.*, dockleiste.*, werkzeug.*). Alles in Weltkoordinaten.

  python parts/dockleiste/build.py

Ausgabe out/:
  Dockleiste_Montage_welt.step          Montage (Welt, Dockstellung) für assembly/build.py
  Dockleiste_Biegeteil.step             Bestellung Biegeteil (echte Biegezylinder, ohne Gravur)
  Dockleiste_Abwicklung*.dxf            Abwicklung K 0,44 (mit/ohne Biegelinien, Gravur-Layer)
  Klemmplatte_FlowBlocker_2mm.dxf       Klemmplatte Flow Blocker
  Dockleiste_Zeichnung.pdf              Werkstattzeichnung Biegeteil (zeichnung.py)
  Dock_Pad_Druckteil.step/.stl          Dock-Pad in Drucklage (Werkzeugseite auf dem Bett)
"""
import sys, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import numpy as np
from OCP.GC import GC_MakeSegment, GC_MakeArcOfCircle
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism, BRepPrimAPI_MakeCone
from OCP.StdPrs import StdPrs_BRepFont, StdPrs_BRepTextBuilder
from OCP.NCollection import NCollection_String
from OCP.gp import gp_Pnt, gp_Vec, gp_Dir, gp_Ax2, gp_Ax3
from vtc import *

HERE = part_dir('dockleiste'); OUT = HERE / 'out'; INP = HERE / 'input'
REV = 'F'                                   # Teil (Pad Rev D: Magnete Ø8x3, Rev E: Stifte 4x8 oben, Rev F: Werkzeug Rev G – Stifte 4x10 Z 399,747, Magnete Ø10x3)
BLECH_REV = 'C'                             # Biegeteil unverändert seit Rev C
assert REV == S('dockleiste.rev'), 'part REV != schnittstellen dockleiste.rev'

# ---------------- Schnittstellen (Welt, mm)
T = S('dockleiste.blech.t'); RI = S('dockleiste.blech.ri')
RAIL_Z0, RAIL_Z1 = S('rahmen.holm_vorn_oben.z')            # vorderer oberer Holm
YFR = S('dockleiste.frontplatte_y')[1]                      # Rahmenebene vorn -38 (Rückseite Frontplatte)
assert YFR == S('rahmen.aussen.y')[0] and S('dockleiste.frontplatte_y')[0] == YFR - T
XL, XR = S('rahmen.aussen.x')                               # Frontplatte inkl. Flügel auf den Senkrechtprofilen
X0, X1 = S('dockleiste.steg.x')                             # Steg/Stufe (Monolith-AWD-Frontstationen enden bei X -14,4 / 368,4)
STEG_Y = S('dockleiste.steg.y')                             # Steg Y -17,053…-14,053
assert abs(STEG_Y[1] - STEG_Y[0] - T) < 1e-9
XC = list(S('werkzeug.plaetze_x'))                          # Teilung 78
L2W = S('werkzeug.lokal_nach_welt_dock_T0')                 # Werkzeug lokal -> Welt am Platz X 177
XM = XC[2]
YB = S('werkzeug.cowling_front_lokal_y') + L2W[1]           # Cowling-Front = Pad-Anlagefläche, Welt Y -9,053
PAD = YB - STEG_Y[1]                                        # Pad-Dicke 5,0 (Steg-Vorderseite bis Cowling)
Y_W = STEG_Y[0] + T / 2                                     # Steg-Mittellinie -15,553
Y_FP = YFR - T / 2                                          # Frontplatte-Mittellinie -39,5
M5_HOLM = [float(x) for x in S('dockleiste.m5_holm_x')]
M5_FL_X = [float(x) for x in S('dockleiste.m5_fluegel.x')]; M5_FL_Z = [float(z) for z in S('dockleiste.m5_fluegel.z')]
Z_M5_HOLM = (RAIL_Z0 + RAIL_Z1) / 2                         # Nutmitte Holm 481,904
_st = S('werkzeug.stifte')
PIN_DX, PIN_Z = _st['dx'], _st['z_welt']                    # Stifte ISO 8734 (Rev F: 4x10, 1,2 über der A4T-Zugangsbohrung)
_dxl = lambda txt: tuple(float(v) for v in re.search(r'(\d+(?:\.\d+)?)x(\d+(?:\.\d+)?)', txt).groups())
PIN_D, PIN_L = _dxl(_st['norm'])
PIN_IN = PIN_L - _st['ueberstand']                          # Stift im Pad (5,0 = ganze Pad-Dicke)
_mw, _md = S('werkzeug.magnete_werkzeug'), S('werkzeug.magnete_dock')
MAG_DX = [x - XM for x in _mw['x_lokal']]                   # Magnetmitten relativ Platzmitte: -11 / +11
MAG_ZM = _mw['z_lokal'] + L2W[2]                            # Welt Z 391,5
MAG_D, MAG_T = _dxl(_md['typ'])                             # Dockmagnet Ø10 × 3 SH, axial in Y
assert MAG_D == _mw['d']
MAG_FLAECHE = YB + _mw['versenkt'] - _md['spalt']           # Magnetfläche Dock = Magnetfläche Werkzeug − Spalt (Y -9,253)

# ---------------- teileigene Maße (Rev C, Magnete Rev D)
Z_ST = 402.5                                 # Stufe, Mittellinie (Flächen 401/404)
Z_ARM = 334.5 - T / 2                        # Arm-Mittellinie (Oberseite 334,5)
Y_ARM_END = 9.0                              # Armende
PADSCR = [(-12.0, 348.0), (12.0, 348.0), (0.0, 393.0)]      # Pad-Schrauben M3 (frei von Stiften, Magneten, Lüfterfenster)
PZ0, PZ1, PX, PAD_R = 340.0, 405.0, 30.0, 4.0                # Pad X ±30, Z 340…405 (Rev E: oben +6 für die Stifte), Ecken R4
WIN_Z = 372.0                                # Ansaugung 2510-Hotend-Lüfter (Werkzeug lokal z 72)
WIN_R_BLECH, WIN_R_PAD = 12.5, 12.0          # Fenster Ø25 im Blech, Ø24 im Pad
LICHT_Z = 417.0                              # Lichtschlitz Frontplatte (LED-Leiste dahinter) 25 × 3
GRAVUR_Z, GRAVUR_T, GRAVUR_H = 444.0, 0.4, 13.0
FONT = pathlib.Path(__import__('matplotlib').get_data_path()) / 'fonts' / 'ttf' / 'DejaVuSans-Bold.ttf'
ARM_M3 = ((-9, -4.0), (9, -4.0), (0, 4.0))   # Gewinde M3 im Arm (Klemmplatte, Stellschraube), Kernloch Ø2,5
INSERT_R, INSERT_T = 2.0, 4.5                # Gewindeeinsatz M3 Ø4,0 × 4,5 im Pad
PIN_PRESS_R = PIN_D / 2 - 0.025              # Bohrung Ø3,95 für Stift m6 (Presssitz), durch das Pad
MAG_TASCHE_D = MAG_D + 0.1                   # Magnettasche im Pad Ø10,1 (wie Werkzeug), offen zum Werkzeug, Grund = Magnetrückseite
# Flow Blocker (Werkzeug-Lokal, mittlerer Platz): Federstahl 0,2×10, Klemmplatte 2 mm, Pad-Platzhalter
FB_TEILE = ('strip', 'clamp', 'blocker_pad')
FB_KLEMM = ((-9.0, -4.0), (9.0, -4.0)); FB_KLEMM_Z = 336.7  # Klemmschrauben von oben (Kopf auf Klemmplatte)
FB_STELL = (0.0, 4.0); FB_STELL_Z = 334.65                  # Stellschraube von unten (Spitze am Federstahl)

# ---------------- Hilfsfunktionen
def exact_prism(pts, t, ri, x0, x1):
    """Blechstreifen entlang der Mittellinie pts (y,z) mit exakten Biegezylindern (Innenradius ri), in X von x0 bis x1."""
    rc = ri + t / 2; P = [np.array(p, float) for p in pts]; h = t / 2
    nrm = lambda d: np.array([-d[1], d[0]])
    corners = []
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]; u = (a - b) / np.linalg.norm(a - b); w = (c - b) / np.linalg.norm(c - b)
        ang = np.arccos(np.clip(u @ w, -1, 1)); d = rc / np.tan(ang / 2)
        bis = (u + w) / np.linalg.norm(u + w); corners.append((b + u * d, b + w * d, b + bis * rc / np.sin(ang / 2), b))
    def chain(side):
        out = []; prev = P[0]
        for i, (T1, T2, C, b) in enumerate(corners):
            n1 = nrm((T1 - prev) / np.linalg.norm(T1 - prev)) * side
            out.append(('L', prev + n1 * h if not out else out[-1][-1], T1 + n1 * h))
            n2 = nrm((P[i + 2] - T2) / np.linalg.norm(P[i + 2] - T2)) * side
            s0 = T1 + n1 * h; s1 = T2 + n2 * h; m = C + np.linalg.norm(s0 - C) * (b - C) / np.linalg.norm(b - C)
            out.append(('A', s0, m, s1)); prev = T2
        nl = nrm((P[-1] - prev) / np.linalg.norm(P[-1] - prev)) * side
        out.append(('L', out[-1][-1] if out else P[0] + nl * h, P[-1] + nl * h))
        return out
    L = chain(1); R = chain(-1)
    g = lambda p: gp_Pnt(x0, float(p[0]), float(p[1]))
    mw = BRepBuilderAPI_MakeWire()
    def edge(kind, *q):
        c = GC_MakeSegment(g(q[0]), g(q[1])) if kind == 'L' else GC_MakeArcOfCircle(g(q[0]), g(q[1]), g(q[2]))
        mw.Add(BRepBuilderAPI_MakeEdge(c.Value()).Edge())
    for s in L: edge(s[0], *s[1:])
    edge('L', L[-1][-1], R[-1][-1])
    for s in reversed(R):
        if s[0] == 'L': edge('L', s[2], s[1])
        else: edge('A', s[3], s[2], s[1])
    edge('L', R[0][1], L[0][1])
    return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(mw.Wire()).Face(), gp_Vec(x1 - x0, 0, 0)).Shape()
def slot_y(cx, cz, y0, L, r, half):
    """Langloch entlang +Y, in X gestreckt (±half)."""
    return fuse(cyl((cx - half, y0, cz), (0, 1, 0), r, L), cyl((cx + half, y0, cz), (0, 1, 0), r, L), box(cx - half, y0, cz - r, cx + half, y0 + L, cz + r))
def pin(x, z, y0, L, r, ch):
    """Zylinderstift entlang +Y, Fase ch an der Spitze y0+L."""
    tip = BRepPrimAPI_MakeCone(gp_Ax2(gp_Pnt(x, y0 + L - ch, z), gp_Dir(0, 1, 0)), r, r - ch, ch).Shape()
    return fuse(cyl((x, y0, z), (0, 1, 0), r, L - ch), tip)
def gravur():
    """Schrift T0…T4 auf der Frontplatte (Vorderseite), Prismen 0,41 tief in +Y."""
    f = StdPrs_BRepFont(); assert f.Init(NCollection_String(str(FONT)), GRAVUR_H, 0), f'Schrift fehlt: {FONT}'
    tb = StdPrs_BRepTextBuilder(); out = []
    for i, xc in enumerate(XC):
        s = tb.Perform(f, NCollection_String(f'T{i}'), gp_Ax3(gp_Pnt(0, 0, 0), gp_Dir(0, -1, 0), gp_Dir(1, 0, 0)))
        b = bbox(s); s = mv(s, (xc - (b[0] + b[3]) / 2, YFR - T - 0.01, GRAVUR_Z - (b[2] + b[5]) / 2))
        out.append(BRepPrimAPI_MakePrism(s, gp_Vec(0, GRAVUR_T + 0.01, 0)).Shape())
    return out

# ---------------- Bauteile
def blech(engrave=True):
    z_arm_top = Z_ARM + RI + T / 2                            # Steg-Unterkante = Tangente Biegung S3
    main = exact_prism([(Y_FP, RAIL_Z1), (Y_FP, Z_ST), (Y_W, Z_ST), (Y_W, z_arm_top)], T, RI, X0, X1)
    z_fp0 = Z_ST + RI + T / 2                                 # Frontplatte eben ab Z 407
    wings = [box(XL, YFR - T, z_fp0, X0, YFR, RAIL_Z1), box(X1, YFR - T, z_fp0, XR, YFR, RAIL_Z1)]
    arms = [exact_prism([(Y_W, z_arm_top + 8), (Y_W, Z_ARM), (Y_ARM_END, Z_ARM)], T, RI, xc - 16, xc + 16) for xc in XC]
    s = unify(fuse(main, *wings, *arms))
    H = [box(X0 - 3, YFR - T - 1, z_fp0 - 3, X0, YFR + 1, z_fp0 + 3), box(X1, YFR - T - 1, z_fp0 - 3, X1 + 3, YFR + 1, z_fp0 + 3)]   # Freistiche Flügel/S1
    for xc in XC:                                             # Freistiche an den Armwurzeln
        for sg in (-1, 1):
            H.append(box(xc + sg * 16, Y_W - T / 2 - 1, z_arm_top - 0.01, xc + sg * 17.5, Y_W + T / 2 + 1, z_arm_top + 3))
    for xb in M5_HOLM: H.append(slot_y(xb, Z_M5_HOLM, YFR - T - 1, T + 2, 2.75, 2.0))   # M5-Langlöcher ±2 in X
    for xb in M5_FL_X:
        for zb in M5_FL_Z: H.append(slot_y(xb, zb, YFR - T - 1, T + 2, 2.75, 2.0))
    for xc in XC:
        H.append(slot_y(xc, LICHT_Z, YFR - T - 1, T + 2, 1.5, 11.0))                     # Lichtschlitz
        H.append(cyl((xc, Y_W - T / 2 - 1, WIN_Z), (0, 1, 0), WIN_R_BLECH, T + 2))       # Fenster 2510
        H += [cyl((xc + dx, Y_W - T / 2 - 1, zz), (0, 1, 0), 1.7, T + 2) for dx, zz in PADSCR]       # Ø3,4 Pad-Schrauben
        H += [cyl((xc + dx, yy, Z_ARM - T / 2 - 1), (0, 0, 1), 1.25, T + 2) for dx, yy in ARM_M3]    # Kernloch M3
    s = unify(fix(cut(s, *H)))
    txt = gravur()
    if engrave: s = fix(cut(s, *txt))
    return s, txt

def pad(xc):
    yf = YB - PAD
    p = box(xc - PX, yf, PZ0, xc + PX, YB, PZ1)
    p = fillet_parallel_edges(p, PAD_R, [(xc + sx * PX, z) for sx in (-1, 1) for z in (PZ0, PZ1)], axis='y')
    H = [cyl((xc + dx, MAG_FLAECHE - MAG_T, MAG_ZM), (0, 1, 0), MAG_TASCHE_D / 2, YB + 1 - (MAG_FLAECHE - MAG_T)) for dx in MAG_DX]   # Magnettaschen
    H.append(cyl((xc, yf - 1, WIN_Z), (0, 1, 0), WIN_R_PAD, PAD + 2))                                 # Fenster 2510
    H += [cyl((xc + dx, YB - PIN_IN - 1, PIN_Z), (0, 1, 0), PIN_PRESS_R, PIN_IN + 2) for dx in (-PIN_DX, PIN_DX)]   # Stiftbohrung (durch)
    H += [cyl((xc + dx, yf - 1, zz), (0, 1, 0), INSERT_R, 1 + INSERT_T) for dx, zz in PADSCR]          # Gewindeeinsatz M3
    return fix(cut(p, *H))

def wandstaerken():
    """Kleinste Wände an den Magnettaschen des Pads (analytisch, Taschen-Ø MAG_TASCHE_D)."""
    r = MAG_TASCHE_D / 2; w = {}
    w['Taschengrund -> Pad-Rückseite (Steg)'] = (MAG_FLAECHE - MAG_T) - (YB - PAD)
    w['Tasche -> Pad-Oberkante'] = PZ1 - (MAG_ZM + r)
    w['Tasche -> Pad-Seitenkante'] = PX - (max(abs(d) for d in MAG_DX) + r)
    w['Tasche -> Tasche'] = abs(MAG_DX[1] - MAG_DX[0]) - 2 * r
    w['Tasche -> Gewindeeinsatz M3'] = min(np.hypot(dx - sx, MAG_ZM - z) for dx in MAG_DX for sx, z in PADSCR) - r - INSERT_R
    w['Tasche -> Fenster 2510'] = min(np.hypot(dx, MAG_ZM - WIN_Z) for dx in MAG_DX) - r - WIN_R_PAD
    w['Tasche -> Stiftloch'] = min(np.hypot(dx - sg * PIN_DX, MAG_ZM - PIN_Z) for dx in MAG_DX for sg in (-1, 1)) - r - PIN_PRESS_R
    w['Stiftloch -> Pad-Oberkante'] = PZ1 - (PIN_Z + PIN_PRESS_R)
    w['Stiftloch -> Gewindeeinsatz M3'] = min(np.hypot(sg * PIN_DX - sx, PIN_Z - z) for sg in (-1, 1) for sx, z in PADSCR) - PIN_PRESS_R - INSERT_R
    w['Stiftloch -> Pad-Seitenkante'] = PX - PIN_DX - PIN_PRESS_R
    return w

def magnete():
    return [cyl((xc + dx, MAG_FLAECHE - MAG_T, MAG_ZM), (0, 1, 0), MAG_D / 2, MAG_T) for xc in XC for dx in MAG_DX]

def nutstein(xb, zb, ax):
    """Einlege-Nutenstein M5 (2020, Nut 6), vereinfacht: Körper 10 × 9,5 × 1,9 + Hals, Bohrung M5."""
    L_, W_ = 10.0, 9.5
    if ax == 'x': body = box(xb - L_ / 2, YFR + 2.1, zb - W_ / 2, xb + L_ / 2, YFR + 4.0, zb + W_ / 2); neck = box(xb - L_ / 2, YFR + 0.1, zb - 2.8, xb + L_ / 2, YFR + 2.1, zb + 2.8)
    else:       body = box(xb - W_ / 2, YFR + 2.1, zb - L_ / 2, xb + W_ / 2, YFR + 4.0, zb + L_ / 2); neck = box(xb - 2.8, YFR + 0.1, zb - L_ / 2, xb + 2.8, YFR + 2.1, zb + L_ / 2)
    return cut(fuse(body, neck), cyl((xb, YFR, zb), (0, 1, 0), 2.5, 6.0))

def flow_blocker():
    out = {}
    for k in FB_TEILE:
        s = mv(read_brep(INP / f'FlowBlocker_{k}_lokal.brep'), tuple(L2W))
        out[k] = fuse(*[mv(s, (xc - XM, 0, 0)) for xc in XC])
    return out

def bauen():
    leiste, txt = blech(engrave=True)
    leiste_bestellung, _ = blech(engrave=False)
    assert valid(leiste) and valid(leiste_bestellung), 'Blech ungültig'
    pads = [pad(xc) for xc in XC]
    assert all(valid(p) and len(solids(p)) == 1 for p in pads), 'Pad ungültig'
    assert 0 < PIN_IN <= PAD, 'Stift länger als Pad + Überstand'
    assert min(wandstaerken().values()) >= 1.5, wandstaerken()
    bolts = [(x, Z_M5_HOLM, 'x') for x in M5_HOLM] + [(x, z, 'z') for x in M5_FL_X for z in M5_FL_Z]
    fb = flow_blocker()
    G, DK, ST = (150, 153, 158), (25, 25, 25), (170, 172, 176)
    P = [('Dockleiste T0-T4 (AlMg3 3mm)', leiste, (38, 38, 43)), ('Dockleiste Gravur', fuse(*txt), (210, 212, 216))]
    P += [(f'Dock-Pad T{i} (PC-CF)', p, (220, 92, 30)) for i, p in enumerate(pads)]
    P += [(f'Dock-Magnete D{MAG_D:g}x{MAG_T:g} SH', fuse(*magnete()), G),
          (f'Dock-Stifte ISO 8734 {PIN_D:g}x{PIN_L:g}', fuse(*[pin(xc + dx, PIN_Z, YB - PIN_IN, PIN_L, PIN_D / 2, 0.5) for xc in XC for dx in (-PIN_DX, PIN_DX)]), ST),
          ('Dockleiste M5x8 ISO7380', fuse(*[bhcs((xb, YFR - T, zb), (0, 1, 0), 5, 8.0) for xb, zb, _ in bolts]), DK),
          ('Dockleiste Nutensteine M5', fuse(*[nutstein(*b) for b in bolts]), G),
          ('Dock-Pad M3x6 ISO7380', fuse(*[bhcs((xc + dx, Y_W - T / 2, zz), (0, 1, 0), 3, 6.0) for xc in XC for dx, zz in PADSCR]), DK),
          ('Flow Blocker Federstahl 0.2x10', fb['strip'], ST), ('Flow Blocker Klemmplatte', fb['clamp'], G),
          ('Flow Blocker (Platzhalter)', fb['blocker_pad'], (200, 70, 45)),
          ('Flow Blocker Stellschraube M3x6 ISO7380', fuse(*[bhcs((xc + FB_STELL[0], FB_STELL[1], FB_STELL_Z - 6.0), (0, 0, 1), 3, 6.0) for xc in XC]), DK),
          ('Flow Blocker Klemmschrauben M3x6 ISO7380', fuse(*[bhcs((xc + dx, dy, FB_KLEMM_Z), (0, 0, -1), 3, 6.0) for xc in XC for dx, dy in FB_KLEMM]), DK)]
    write_step(OUT / 'Dockleiste_Montage_welt.step', P)
    write_step(OUT / 'Dockleiste_Biegeteil.step', [('Dockleiste T0-T4 Biegeteil AlMg3 3mm', leiste_bestellung, (60, 60, 66))])
    # Pad in Drucklage: Werkzeugseite (Y = YB) auf dem Bett
    p = rot(pad(XM), (0, 0, 0), (1, 0, 0), -90); b = bbox(p)
    p = mv(p, (-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]))
    write_step(OUT / 'Dock_Pad_Druckteil.step', [(f'Dock-Pad (Druck, PC/PA-CF) Rev {REV} Drucklage', p, (220, 95, 30))])
    write_stl(OUT / 'Dock_Pad_Druckteil.stl', p, tol=0.02)
    import abwicklung; abwicklung.schreiben(OUT)
    for n, s, _ in P: print(f'{n:42s} {volume(s):11.3f} mm³  bbox', [round(v, 3) for v in bbox(s)])
    for k, v in wandstaerken().items(): print(f'Wand {k:38s} {v:6.2f} mm')
    print('Pad Drucklage bbox', [round(v, 3) for v in bbox(p)])

if __name__ == '__main__':
    sys.path.insert(0, str(HERE))
    bauen()
