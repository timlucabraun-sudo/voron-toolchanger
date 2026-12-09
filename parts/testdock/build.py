"""Testdock: ein Platz der Dockleiste Rev E als Druckteil (Maßprüfung mit einem Werkzeug).

Form wie ein Platz der Dockleiste (Frontplatte am oberen Holm, Stufe, Steg + Pad, Arm mit Flow Blocker), aber einteilig gedruckt und
dicker. Rev C: Druck liegend auf der Frontplatte (Seite mit den M5-Bohrungen), dafür zwei Rippen Frontplatte -> Steg und Frontplatte bis 0,5 über die
Querstrebe; Stütze nur unter dem Fuß. Oben wie die Dockleiste: Frontplatte vor dem vorderen oberen Holm, M5 in dessen Frontnut. Unten wie beim StealthChanger-Dock an einer
2020-Querstrebe: Strebe HFSB5-2020-500 außen vor den Senkrechtprofilen (LDO-Anordnung, Bohrungen 5 mm von den Enden in die Frontnuten der
Senkrechtprofile), Fuß hinter der Strebe, M5 von innen in deren hintere Nut. Werkzeugseitige Maße (Pad-Front, Stifte, Magnete, Fenster, Arm)
kommen aus parts/dockleiste/build.py und damit aus schnittstellen.yaml.

  python parts/testdock/build.py

Ausgabe out/: Testdock_welt.step (Platz X 177, mit Strebe, Schrauben, Magneten, Stiften, Flow Blocker), Testdock_Drucklage.step/.stl, Testdock_Bild.png
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import importlib.util
import numpy as np
from shapely.geometry import box as sbox
from shapely.ops import unary_union
from vtc import *
_spec = importlib.util.spec_from_file_location('dockleiste_build', pathlib.Path(__file__).resolve().parents[1] / 'dockleiste' / 'build.py')
D = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(D)   # parts/dockleiste/build.py (Maße der Werkzeugseite)

HERE = part_dir('testdock'); OUT = HERE / 'out'
REV = 'C'
XC = D.XM                                            # Platz X 177 (Werkzeug-STEP liegt dort)
BX = D.PX                                            # Breite ±30 = Pad
YB = D.YB                                            # Pad-Front / Cowling-Front −9,053
YFR = D.YFR                                          # Rahmenebene vorn −38
Y_STEG = D.STEG_Y[0]                                 # Steg-Rückseite −17,053 (wie Blech)

# ---------------- Profil (Y, Z), gedruckt dicker als das Blech
FP_Y0 = YFR - 6.0                                    # Frontplatte Y −44…−38 (Blech −41…−38)
FP_Z0 = 326.5                                        # Frontplatte bis 0,5 über die Querstrebe (Rev C: trägt die Brücke im Druck)
ST_Z = (396.0, 404.0)                                # Stufe, Oberseite wie Blech (404), 8 dick
ARM_Z = (328.5, 334.5)                               # Arm, Oberseite wie Blech (334,5 = Auflage Flow Blocker), 6 dick
ARM_Y1 = D.Y_ARM_END                                 # Armende Y 9
FUSS_Y = (YFR, YFR + 6.0)                            # Fuß hinter der Querstrebe Y −38…−32
STREBE = dict(y=(YFR - 20.0, YFR), z=(306.0, 326.0), x=(-73.0, 427.0))   # HFSB5-2020-500 außen vor den Senkrechtprofilen
FUSS_Z0 = STREBE['z'][0]
R_INNEN = 3.0                                        # Innenradien im Profil
RIPPEN_Z = ((347.0, 351.0), (386.0, 390.0))          # Rev C: Rippen Frontplatte -> Steg (Druck auf der Frontplatte: Brücke unter dem Pad 61,5 -> max. 35), Fenster Z 360…384 frei
LUFT_STREBE = 0.5

M5_X = (-18.0, 18.0)                                 # je 2× M5: oben Holm-Frontnut, unten Strebe hinten
Z_M5_OBEN = D.Z_M5_HOLM; Z_M5_UNTEN = sum(STREBE['z']) / 2
INSERT_D, INSERT_T = 4.0, 4.5                        # Gewindeeinsatz M3 im Arm (von unten), darüber Ø3,4

def profil():
    yb_max = YB
    teile = [sbox(FP_Y0, FP_Z0, YFR, D.RAIL_Z1),                     # Frontplatte
             sbox(FP_Y0, ST_Z[0], Y_STEG, ST_Z[1]),                  # Stufe
             sbox(Y_STEG, ARM_Z[0], yb_max, D.PZ1),                  # Steg + Pad (8 dick)
             sbox(Y_STEG, ARM_Z[0], ARM_Y1, ARM_Z[1]),               # Arm
             sbox(YFR, ARM_Z[0], Y_STEG, ARM_Z[1]),                  # Brücke unten
             sbox(FUSS_Y[0], FUSS_Z0, FUSS_Y[1], ARM_Z[1])]          # Fuß
    teile += [sbox(YFR, z0, Y_STEG, z1) for z0, z1 in RIPPEN_Z]       # Rippen (Kammer bleibt seitlich offen für die Lüfteransaugung)
    p = unary_union(teile)
    p = p.buffer(R_INNEN, join_style=1, resolution=16).buffer(-R_INNEN, join_style=1, resolution=16)   # nur Innenecken runden
    p = p.difference(sbox(YB, ARM_Z[1], 100.0, 600.0))                 # Ecke Pad-Front/Arm scharf: Klemmplatte liegt ab Y −9 auf
    p = p.difference(sbox(STREBE['y'][0] - 1, STREBE['z'][0] - 1, STREBE['y'][1], STREBE['z'][1] + LUFT_STREBE))   # Luft zur Querstrebe
    return p

def koerper():
    p = profil()
    pts = list(p.exterior.coords)[:-1]
    s = prism(pts, 'yz', at=XC - BX, depth=2 * BX)
    for ring in p.interiors:                                         # Fenster im Rahmen
        s = cut(s, prism(list(ring.coords)[:-1], 'yz', at=XC - BX - 1, depth=2 * BX + 2))
    H = []
    for dx in D.MAG_DX:                                              # Magnettaschen Ø8,1 × 3,0, Magnet bündig
        H.append(cyl((XC + dx, D.MAG_FLAECHE - D.MAG_T, D.MAG_ZM), (0, 1, 0), D.MAG_TASCHE_D / 2, YB + 1 - (D.MAG_FLAECHE - D.MAG_T)))
    for sg in (-1, 1):                                               # Stiftbohrungen Ø3,95 × 5 (Sackloch, Grund = Stiftende)
        H.append(cyl((XC + sg * D.PIN_DX, YB - D.PIN_IN, D.PIN_Z), (0, 1, 0), D.PIN_PRESS_R, D.PIN_IN + 1))
    H.append(cyl((XC, Y_STEG - 1, D.WIN_Z), (0, 1, 0), D.WIN_R_PAD, YB - Y_STEG + 2))      # Fenster 2510 Ø24
    for dx, dy in D.ARM_M3:                                          # Arm: Einsatz M3 von unten, darüber Ø3,4
        H.append(cyl((XC + dx, dy, ARM_Z[0] - 1), (0, 0, 1), INSERT_D / 2, INSERT_T + 1))
        H.append(cyl((XC + dx, dy, ARM_Z[0]), (0, 0, 1), 1.7, ARM_Z[1] - ARM_Z[0] + 1))
    for dx in M5_X:
        H.append(cyl((XC + dx, FP_Y0 - 1, Z_M5_OBEN), (0, 1, 0), 2.75, YFR - FP_Y0 + 2))   # M5 Frontplatte -> Holm
        H.append(cyl((XC + dx, FUSS_Y[0] - 1, Z_M5_UNTEN), (0, 1, 0), 2.75, FUSS_Y[1] - FUSS_Y[0] + 2))   # M5 Fuß -> Strebe
    return fix(cut(s, *H))

def nut_hinten(xb, zb):
    """Nutenstein der Strebe (hintere Nut, Fläche Y −38): Dockleiste-Nutenstein um Z gedreht."""
    return rot(D.nutstein(xb, zb, 'x'), (xb, YFR, 0), (0, 0, 1), 180)

def bauen():
    k = koerper()
    assert valid(k) and len(solids(k)) == 1, 'Testdock ungültig'
    G, DK, ST = (150, 153, 158), (25, 25, 25), (170, 172, 176)
    strebe = cut(box(STREBE['x'][0], STREBE['y'][0], STREBE['z'][0], STREBE['x'][1], STREBE['y'][1], STREBE['z'][1]),
                 *[cyl((x, STREBE['y'][0] - 1, Z_M5_UNTEN), (0, 1, 0), 2.75, 22) for x in (-68.0, 422.0)])
    fb = {}
    for kk in D.FB_TEILE: fb[kk] = mv(read_brep(D.INP / f'FlowBlocker_{kk}_lokal.brep'), tuple(D.L2W))
    P = [(f'Testdock T2 Rev {REV} (PETG/PC-CF)', k, (220, 92, 30)),
         (f'Testdock Magnete D{D.MAG_D:g}x{D.MAG_T:g} SH', fuse(*[cyl((XC + dx, D.MAG_FLAECHE - D.MAG_T, D.MAG_ZM), (0, 1, 0), D.MAG_D / 2, D.MAG_T) for dx in D.MAG_DX]), G),
         (f'Testdock Stifte ISO 8734 {D.PIN_D:g}x{D.PIN_L:g}', fuse(*[D.pin(XC + sg * D.PIN_DX, D.PIN_Z, YB - D.PIN_IN, D.PIN_L, D.PIN_D / 2, 0.5) for sg in (-1, 1)]), ST),
         ('Testdock M5x10 ISO7380 oben', fuse(*[bhcs((XC + dx, FP_Y0, Z_M5_OBEN), (0, 1, 0), 5, 10.0) for dx in M5_X]), DK),
         ('Testdock M5x10 ISO7380 unten', fuse(*[bhcs((XC + dx, FUSS_Y[1], Z_M5_UNTEN), (0, -1, 0), 5, 10.0) for dx in M5_X]), DK),
         ('Testdock Nutensteine M5 oben', fuse(*[D.nutstein(XC + dx, Z_M5_OBEN, 'x') for dx in M5_X]), G),
         ('Testdock Nutensteine M5 unten', fuse(*[nut_hinten(XC + dx, Z_M5_UNTEN) for dx in M5_X]), G),
         ('Testaufbau Querstrebe HFSB5-2020-500', strebe, (150, 150, 155)),
         ('Testdock Flow Blocker Federstahl 0.2x10', fb['strip'], ST), ('Testdock Flow Blocker Klemmplatte', fb['clamp'], G),
         ('Testdock Flow Blocker (Platzhalter)', fb['blocker_pad'], (200, 70, 45)),
         ('Testdock Flow Blocker Klemmschrauben M3x8 ISO7380', fuse(*[bhcs((XC + dx, dy, D.FB_KLEMM_Z), (0, 0, -1), 3, 8.0) for dx, dy in D.FB_KLEMM]), DK),
         ('Testdock Flow Blocker Stellschraube M3x8 ISO7380', bhcs((XC + D.FB_STELL[0], D.FB_STELL[1], D.FB_STELL_Z - 8.0), (0, 0, 1), 3, 8.0), DK)]
    write_step(OUT / 'Testdock_welt.step', P)
    # Drucklage Rev C: Frontplatte (Y = FP_Y0, Seite mit den M5-Bohrungen) aufs Bett, Y wird Z -> Stift-, Magnet- und M5-Löcher senkrecht;
    # Stütze nur unter dem Fuß (Z 306…326,5, 6 mm über dem Bett)
    p = rot(k, (0, 0, 0), (1, 0, 0), 90); b = bbox(p)
    p = mv(p, (-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]))
    write_step(OUT / 'Testdock_Drucklage.step', [(f'Testdock T2 Rev {REV} Drucklage', p, (220, 92, 30))])
    write_stl(OUT / 'Testdock.stl', p, tol=0.01)
    for n, s, _ in P: print(f'{n:52s} {volume(s):11.3f} mm³  bbox', [round(v, 3) for v in bbox(s)])
    print('Drucklage bbox', [round(v, 3) for v in bbox(p)])
    return P

if __name__ == '__main__':
    bauen()
