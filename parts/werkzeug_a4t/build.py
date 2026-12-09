"""Werkzeug A4T (T0): Cowling Remix (Dock) Rev G mit Werkzeugmagneten Ø10x2, Stiftbohrungen Ø4,4 × 6 oben (unten 45° bündig mit der Zugangsbohrung), Magnettaschen Ø10,1 × 2,4, Lüfter 2× 4010 (Radial, seitlich, 10° gedreht) + 1× 2510 (vorn),
fehlende Schrauben des Druckkopfs (Cowling, Revo, WW-G2) und Gewindeeinsätze in der Backplate.
Portiert aus dem Legacy-Stand c5/tool_parts.py + export_tool.py (git-Historie bis 9672127). Maße mit Bezug zu anderen Teilen aus interfaces/schnittstellen.yaml (werkzeug.*).

Konstruiert wird in Werkzeug-Lokalkoordinaten (Komponente T0 A4T im Hauptmodell), Ausgabe in Weltkoordinaten der Dockstellung T0
(Verschiebung werkzeug.lokal_nach_welt_dock_T0). Druckdatei in A4T-CAD-Lage (Frontfläche auf dem Bett).

  python parts/werkzeug_a4t/build.py
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import numpy as np
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCone
from OCP.gp import gp_Trsf, gp_Ax2, gp_Ax3, gp_Pnt, gp_Dir
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from vtc import *

HERE = part_dir('werkzeug_a4t'); OUT = HERE / 'out'
L2W = tuple(S('werkzeug.lokal_nach_welt_dock_T0'))   # Werkzeug lokal -> Welt (Dockstellung T0)
XM = S('werkzeug.plaetze_x')[2]                       # Werkzeugmitte lokal = mittlerer Platz (X 177)
YC = S('werkzeug.cowling_front_lokal_y')              # Cowling-Frontfläche (Anlage am Dock-Pad), lokal

# Original-Cowling "A4T Cowling - Revo-Voron - G2-Orbiter spacing [cw2-tap]" in Werkzeug-Lokalkoordinaten:
# p_lokal = RC · p_cad + TC  (A4T-CAD-Lage: Frontfläche in der CAD-XY-Ebene)
COWLING_ORIG = HERE / 'input' / 'A4T_Cowling_Revo-Voron_orig_lokal.brep'
RC = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); TC = np.array([177.005, 140.947, 82.593])

# Dock-Schnittstelle (AP2): Zentrierstifte und Werkzeugmagnete
_st = S('werkzeug.stifte')
PIN_Z = _st['z_welt'] - L2W[2]                        # 99,747 lokal: Ø4,4 innen tangential an die Zugangsbohrung Ø3,4 (99,393, X ±15,5) unten außen unter 45° (engste Stelle zur 4010-Tasche)
PINL = (XM - _st['dx'], PIN_Z); PINR = (XM + _st['dx'], PIN_Z)   # links Bohrung, rechts Langloch
PR = _st['bohrung_werkzeug'] / 2                      # Ø4,4
PD = _st['bohrtiefe_werkzeug']                        # 6,0 ab Frontfläche, Grund als 45°-Spitze (grund_45); überlappt die Zugangsbohrung Ø3,4 (Schlüssel für M3x6)
PIN_FASE = 0.5                                        # Fase 0,5 × 45° an beiden Stiftbohrungen (Druckbarkeit, Front liegt auf dem Bett; links Ø5,1 an der Front)
SLOT_INNEN, SLOT_AUSSEN = 0.5, 0.15                   # Langloch rechts 4,4 × 5,05 in X (Tim 09.12.: länger): nach innen 0,5 (Wand dort 1,28), nach außen 0,15 (Wand zur 4010-Tasche 0,46; 0,3 gäbe 0,38)
SLOT_HALB = (SLOT_INNEN + SLOT_AUSSEN) / 2; SLOT_X = PINR[0] - (SLOT_INNEN - SLOT_AUSSEN) / 2   # Langloch als symmetrisches Langloch um SLOT_X
_mg = S('werkzeug.magnete_werkzeug')
MAG_X = list(_mg['x_lokal']); MAG_Z = _mg['z_lokal']   # Mitten (Scheibenmagnete, axial in Y)
MAG_D, MAG_T = _mg['d'], _mg['h']                     # Ø8 × 2
MAG_TASCHE_R = _mg['tasche_d'] / 2                    # Ø8,1
MAG_VERSENK = _mg['versenkt']                         # Magnetfläche 0,4 hinter der Cowling-Front (Tasche 2,4 tief)

# Lüfter (Lage aus den Taschen der Original-Cowling bestimmt, Legacy c5/tool_parts.py)
FAN_DREH = 10.0                                       # 4010 um Z gedreht
U0, T0_, Z0 = 172.943, 113.926, 57.79                 # 4010 links: Ursprung im gedrehten System (eu, et), Unterkante Z
# 2510: Ecke min (x, y, z), lokal. X/Z aus den Schraublöchern der Cowling (Lochmitten X 167,005 / 187,005, Z 81,593 = obere Löcher,
# Lochabstand 20 -> Z0 = 81,593 - 22,5 = 59,093; Oberkante liegt an der Rippe Z 84,093 an). Y: Frontfläche an der Taschenwand 144,547.
HE_POS = (164.505, 144.547, 59.093)
# Original-A4T-STL mit eingebauten Stützen (A4T-Repo STL/Cowlings, gleiche CAD-Lage wie die Drucklage). Stützen = alle Schalen außer der Cowling selbst.
STL_ORIG_STUETZEN = HERE.parents[1] / 'vendor' / 'a4t' / 'A4T Cowling - Revo-Voron - G2-Orbiter spacing [cw2-tap].stl'
ANPASS_ZONEN = [(6.0, -1.0, -1.0, 12.0, 7.0, 3.5)]       # 4010-Lokalsystem (u, v, z): Cowling-Kanallippe am Auslass (bis 0,79 mm)
XS = TC[0]                                                # Symmetrieebene der Cowling (X 177,005): rechte Lüftertasche = Spiegelbild

def frame_tf(sh, O, ex, ez):
    T = gp_Trsf(); T.SetTransformation(gp_Ax3(gp_Pnt(*O), gp_Dir(*ez), gp_Dir(*ex)), gp_Ax3())
    return BRepBuilderAPI_Transform(sh, T, True).Shape()
def slot_y(cx, cz, y0, L, r, half):
    """Langloch entlang +Y, in X gestreckt (±half)."""
    return fuse(cyl((cx - half, y0, cz), (0, 1, 0), r, L), cyl((cx + half, y0, cz), (0, 1, 0), r, L), box(cx - half, y0, cz - r, cx + half, y0 + L, cz + r))

def fase_gerade(cx, cz, half):
    """Fase 45° an den geraden Langlochkanten: Trapez (Z ±(PR+Fase) an der Front -> ±PR in Tiefe Fase), in X über ±half extrudiert."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace
    from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
    from OCP.gp import gp_Vec
    y0, y1, a, b = YC - 0.01, YC + PIN_FASE, PR + PIN_FASE + 0.01, PR
    pg = BRepBuilderAPI_MakePolygon(gp_Pnt(cx - half, y0, cz - a), gp_Pnt(cx - half, y0, cz + a), gp_Pnt(cx - half, y1, cz + b), gp_Pnt(cx - half, y1, cz - b), True)
    return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(pg.Wire()).Face(), gp_Vec(2 * half, 0, 0)).Shape()

def grund_45(cx, cz, half):
    """Bohrungsgrund als 45°-Dach: Kegel (r PR -> 0) an den Langlochenden x ± half ab Tiefe PD, dazwischen ein Dreieckskeil.
    Geht innerhalb ~0,35 mm Tiefe in die vorhandene Zugangsbohrung Ø3,4 über, ohne waagrechten Absatz (Front liegt beim Druck auf dem Bett)."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace
    from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
    from OCP.gp import gp_Vec
    y0 = YC + PD - 0.01
    k = [BRepPrimAPI_MakeCone(gp_Ax2(gp_Pnt(x, y0, cz), gp_Dir(0, 1, 0)), PR, 0.0, PR).Shape() for x in {cx - half, cx + half}]
    if half > 0:
        pg = BRepBuilderAPI_MakePolygon(gp_Pnt(cx - half, y0, cz - PR), gp_Pnt(cx - half, y0, cz + PR), gp_Pnt(cx - half, y0 + PR, cz), True)
        k.append(BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(pg.Wire()).Face(), gp_Vec(2 * half, 0, 0)).Shape())
    return fuse(*k) if len(k) > 1 else k[0]

def blower4010():
    """4010-Radiallüfter, lokal: x Dicke 0…10 (x=0 Ansaugseite außen), y 0…40 (vorn->hinten), z 0…40."""
    h = fillet_parallel_edges(box(0, 0, 0, 10, 40, 40), 2.5, [(0, 0), (40, 0), (0, 40), (40, 40)], axis='x')
    ring = cut(cyl((-0.1, 21.0, 22.0), (1, 0, 0), 15.0, 1.1), cyl((-0.2, 21.0, 22.0), (1, 0, 0), 6.5, 1.4))   # Ansaugvertiefung
    h = cut(h, ring, box(1.6, 2.0, -0.1, 8.4, 17.0, 3.0))                                                     # Auslass unten vorn
    return fix(h)
def fan2510():
    """2510-Axiallüfter, lokal: x 0…25, y 0…10 (y=0 Ansaugseite vorn), z 0…25."""
    f = fillet_parallel_edges(box(0, 0, 0, 25, 10, 25), 2.0, [(0, 0), (25, 0), (0, 25), (25, 25)], axis='y')
    f = cut(f, cut(cyl((12.5, -0.1, 12.5), (0, 1, 0), 11.8, 10.2), cyl((12.5, -0.2, 12.5), (0, 1, 0), 5.2, 10.4)))
    hub = cyl((12.5, 0.6, 12.5), (0, 1, 0), 5.2, 9.4)
    for a in (90, 210, 330):                                                  # Stege an der Rückseite
        hub = fuse(hub, mv(rot(box(-0.8, 8.2, 4.0, 0.8, 10.0, 12.3), (0, 0, 0), (0, 1, 0), a), (12.5, 0, 12.5)))
    f = fuse(f, fix(hub))
    f = cut(f, *[cyl((12.5 + dx, -0.1, 12.5 + dz), (0, 1, 0), 1.6, 10.2) for dx in (-10, 10) for dz in (-10, 10)])
    return fix(f)

def luefter(c0):
    """Lüfter-Dummies. Der 4010-Dummy ist vereinfacht (Quader 40×40×10 mit Auslassnut, Auslasswand 1,6). Die Original-A4T-Cowling greift
    mit ihrer Kanallippe in den Auslass des echten Lüfters (dünnere Auslasswand); im Dummy ergäbe das bis 0,79 mm Überdeckung
    (Bereich lokal u 7,7…10, v 0…6,6, z 0…3). Daher wird in ANPASS_ZONEN die unveränderte Original-Cowling vom Dummy abgezogen.
    Rest: an der oberen Vorderkante innen (Rundung R2,5 des Dummys) liegt die Cowling 0,04 mm im Dummy – Messgenauigkeit, belassen. Außerhalb davon liegt der Dummy flächenbündig in der Tasche (Taschenbreite = 10,000 = Lüfterdicke)."""
    c, s = np.cos(np.radians(FAN_DREH)), np.sin(np.radians(FAN_DREH))
    eu = np.array([c, s, 0.0]); et = np.array([-s, c, 0.0])
    Ol = U0 * eu + T0_ * et + np.array([0, 0, Z0])
    fan_l = frame_tf(blower4010(), tuple(Ol), tuple(eu), (0, 0, 1))
    zone_l = fuse(*[frame_tf(box(*z), tuple(Ol), tuple(eu), (0, 0, 1)) for z in ANPASS_ZONEN])
    fan_r = fix(mirror_x(fan_l, XS)); zone_r = mirror_x(zone_l, XS)              # rechts = Spiegelbild um die Cowling-Mitte
    fan_l = fix(cut(fan_l, common(c0, zone_l)))
    fan_r = fix(cut(fan_r, common(read_brep(COWLING_ORIG), zone_r)))
    fan_he = mv(fan2510(), HE_POS)
    for n, f in (('4010 links', fan_l), ('4010 rechts', fan_r)): assert valid(f) and len(solids(f)) == 1, f'{n} ungültig'
    return fan_l, fan_r, fan_he

def cowling(c0):
    cuts = [cyl((x, YC - 1, MAG_Z), (0, 1, 0), MAG_TASCHE_R, 1 + MAG_VERSENK + MAG_T) for x in MAG_X]
    cuts.append(cyl((PINL[0], YC - 1, PINL[1]), (0, 1, 0), PR, 1 + PD))
    fase = lambda x: BRepPrimAPI_MakeCone(gp_Ax2(gp_Pnt(x, YC - 0.01, PIN_Z), gp_Dir(0, 1, 0)), PR + PIN_FASE + 0.01, PR, PIN_FASE + 0.01).Shape()
    cuts.append(fase(PINL[0]))
    cuts += [fase(SLOT_X - SLOT_HALB), fase(SLOT_X + SLOT_HALB), fase_gerade(SLOT_X, PINR[1], SLOT_HALB)]   # Langloch: Kegel an den Enden + Keil dazwischen
    cuts.append(slot_y(SLOT_X, PINR[1], YC - 1, 1 + PD, PR, SLOT_HALB))
    cuts += [grund_45(PINL[0], PINL[1], 0.0), grund_45(SLOT_X, PINR[1], SLOT_HALB)]   # Bohrungsgrund 45° statt Absatz zur Ø3,4 (Druckbarkeit)
    cw = fix(cut(c0, *cuts))
    mags = [cyl((x, YC + MAG_VERSENK, MAG_Z), (0, 1, 0), MAG_D / 2, MAG_T) for x in MAG_X]
    return cw, mags

# Schrauben und Gewindeeinsätze am Druckkopf, die im Referenzmodell fehlen. Weltkoordinaten (Dockstellung T0), aus den Bohrungen des
# Referenzmodells bestimmt (Achse, Auflagefläche, Gewindebereich). Einträge: (Name, Typ, Auflage p, Schaftrichtung d, Länge).
SCHRAUBEN = [
    # Cowling unten -> Backplate (Einsatz): Senkungsgrund y −6,05, Einsatz y 37,25…41,15, Spitze y 38,95
    ('ISO 4762 M3x45 Cowling unten links', 'shcs', (160.74, -6.05, 356.09), (0, 1, 0), 45),
    ('ISO 4762 M3x45 Cowling unten rechts', 'shcs', (193.26, -6.05, 356.09), (0, 1, 0), 45),
    # Cowling oben (Ohren) -> Backplate (Einsatz): Senkungsgrund y 33,95, Einsatz y 37,25…41,35, Spitze y 39,95
    ('ISO 7380 M3x6 Cowling oben links', 'bhcs', (161.51, 33.95, 399.39), (0, 1, 0), 6),
    ('ISO 7380 M3x6 Cowling oben rechts', 'bhcs', (192.50, 33.95, 399.39), (0, 1, 0), 6),
    # Revo-Kühlkörper -> Cowling: Auflage z 392,89, Gewinde im Kühlkörper z 384,39…387,69, Spitze z 384,89
    *[(f'ISO 7380 M3x8 Revo-Kuehlkoerper {i + 1}', 'bhcs', (x, y, 392.89), (0, 0, -1), 8)
      for i, (x, y) in enumerate(((172, 18.55), (172, 27.05), (182, 18.55), (182, 27.05)))],
    # Shuttle, Stift 4x12 rechts: wie "M3x10 BHCS v1:1"/"v1:4" im Referenzmodell (Tim 06.12.: Lage passt), Spiegelbild von v1:4 um X 177
    ('ISO 7380 M3x10 Shuttle Stift rechts', 'bhcs', (194.5, 49.2, 396.12), (0, 0, -1), 10),
    # WW-G2 Front_Body -> Cowling: Bohrung Ø3,3 in der Cowling-Nabe (z 403,5…405,1, Mitte x 157,55 / 194,55, y 22,8) in die
    # Mutterntasche M3 (z 400,9…403,5). Unter z 400,9 ist die Cowling massiv, darunter liegt rechts die Zugangsbohrung Ø3,4.
    # Daher Spitze ≥ ~400,5 (Tim 09.12.: vorher M3x35/M3x30 bis z 395,5/396,2, rechts durch die Zugangsbohrung). Senkung Ø6,25
    ('ISO 4762 M3x30 Extruder links', 'shcs', (157.55, 22.8, 430.46), (0, 0, -1), 30),   # Spitze z 400,46 (0,44 unter dem Taschengrund)
    ('ISO 4762 M3x25 Extruder rechts', 'shcs', (194.55, 22.8, 426.18), (0, 0, -1), 25),  # Spitze z 401,18 (in der Mutter)
    # (Motorschrauben WW-G2 sind im Referenzmodell vorhanden: "M3x35 SCHS (1)", "M3x25 SCHS")
    # Abstandshülse (1) -> Einsatz im Rear_Plate (y 33,71…36,96), von hinten
    ('ISO 7380 M3x30 Extruder hinten', 'bhcs', (187.66, 64.13, 427.4), (0, -1, 0), 30),       # Spitze y 34,13
]
# Gewindeeinsätze M3 5x4 in den leeren Backplate-Bohrungen (vereinfacht: Hülse außen Ø4,7 = Bohrung, innen Ø2,9): (Name, (x, z), y0, y1)
EINSAETZE = [(f'Gewindeeinsatz M3 Backplate {n}', (x, z), y0, y1) for n, x, z, y0, y1 in (
    ('unten links', 160.74, 356.09, 37.25, 41.15), ('unten rechts', 193.26, 356.09, 37.25, 41.15),
    ('oben links', 161.51, 399.39, 37.25, 41.35), ('oben rechts', 192.50, 399.39, 37.25, 41.35))]

def shcs(p, d, size, length):
    """ISO 4762 Zylinderschraube (vereinfacht: Kopf Ø5,5 × 3, Innensechskant SW 2,5 als Zylinder). p = Kopfauflage, d = Schaftrichtung."""
    D, k, sw = {3: (5.5, 3.0, 2.5)}[size]
    d = np.array(d, float); d /= np.linalg.norm(d); p = np.array(p, float)
    return cut(fuse(cyl(tuple(p), tuple(d), size / 2, length), cyl(tuple(p - d * k), tuple(d), D / 2, k)),
               cyl(tuple(p - d * (k + 0.01)), tuple(d), sw * 0.577, k * 0.6))

def schrauben():
    sch = [(n, (shcs if t == 'shcs' else bhcs)(p, d, 3, L)) for n, t, p, d, L in SCHRAUBEN]
    ein = [(n, fix(cut(cyl((x, y0, z), (0, 1, 0), 2.35, y1 - y0), cyl((x, y0 - 1, z), (0, 1, 0), 1.45, y1 - y0 + 2)))) for n, (x, z), y0, y1 in EINSAETZE]
    return sch, ein

def stl_lesen(fn):
    """Dreiecke (n, 3, 3) aus binärer oder ASCII-STL."""
    import struct
    d = open(fn, 'rb').read()
    n = struct.unpack('<I', d[80:84])[0]
    if 84 + 50 * n == len(d):
        a = np.frombuffer(d[84:], dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), count=n)
        return a['v'].astype(float)
    v = [list(map(float, l.split()[1:4])) for l in d.decode().splitlines() if l.strip().startswith('vertex')]
    return np.array(v).reshape(-1, 3, 3)

def stl_schreiben(fn, T):
    import struct
    T = np.asarray(T, np.float32); nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(nrm, axis=1, keepdims=True); nrm = nrm / np.where(l == 0, 1, l)
    a = np.zeros(len(T), dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])); a['n'] = nrm; a['v'] = T
    with open(fn, 'wb') as f: f.write(b'A4T Cowling Remix + Original-Stuetzen'.ljust(80, b' ')); f.write(struct.pack('<I', len(T))); f.write(a.tobytes())

def original_stuetzen():
    """Stützschalen der Original-A4T-STL: Zusammenhangskomponenten über gemeinsame Eckpunkte, größte Komponente = Cowling (entfällt).
    Stützen liegen alle außerhalb der geänderten Bereiche (Magnettaschen, Stiftbohrungen an der Front)."""
    V = stl_lesen(STL_ORIG_STUETZEN)
    _, inv = np.unique(np.round(V.reshape(-1, 3) * 1e4).astype(np.int64), axis=0, return_inverse=True); F = inv.reshape(-1, 3)
    lab = np.arange(F.max() + 1)
    while True:
        m = lab[F].min(axis=1); new = lab.copy()
        for k in range(3): np.minimum.at(new, F[:, k], m)
        new = new[new]
        if np.array_equal(new, lab): break
        lab = new
    tl = lab[F[:, 0]]; u, c = np.unique(tl, return_counts=True)
    vol = lambda T: np.einsum('ij,ij->i', T[:, 0], np.cross(T[:, 1], T[:, 2])).sum() / 6
    # Schalen mit negativem Volumen sind innere Schlitze der Cowling selbst (auch im CAD-Eingang vorhanden) -> nicht übernehmen
    keep = [l for l in u if l != u[np.argmax(c)] and vol(V[tl == l]) > 0]
    return V[np.isin(tl, keep)], len(keep)

def drucklage(s):
    """Werkzeug-lokal -> A4T-CAD-Lage: p_cad = RCᵀ (p - TC)."""
    Ri = RC.T; ti = -Ri @ TC; t = gp_Trsf()
    t.SetValues(*Ri[0], ti[0], *Ri[1], ti[1], *Ri[2], ti[2])
    return BRepBuilderAPI_Transform(s, t, True).Shape()

def bauen():
    c0 = read_brep(COWLING_ORIG)
    cw, mags = cowling(c0)
    assert valid(cw), 'Cowling ungültig'
    fan_l, fan_r, fan_he = luefter(read_brep(COWLING_ORIG))   # eigene Kopie: Boolesche Op. ändern Toleranzen der Argumente
    W = lambda s: mv(s, L2W)
    SCHWARZ, MAGNET, LUEFTER = (30, 30, 32), (170, 172, 178), (45, 45, 48)
    P = [('A4T Cowling Remix (Dock) Rev G', W(cw), SCHWARZ)]
    P += [(f'Magnet Werkzeug D{MAG_D:g}x{MAG_T:g} SH{"" if i == 0 else f" ({i + 1})"}', W(m), MAGNET) for i, m in enumerate(mags)]
    P += [('4010 Radialluefter links', W(fan_l), LUEFTER), ('4010 Radialluefter rechts', W(fan_r), LUEFTER), ('2510 Hotend-Luefter', W(fan_he), LUEFTER)]
    STAHL, MESSING = (60, 60, 64), (200, 160, 60)
    sch, ein = schrauben()                                     # bereits in Weltkoordinaten
    P += [(n, x, STAHL) for n, x in sch] + [(n, x, MESSING) for n, x in ein]
    write_step(OUT / 'Werkzeug_A4T_T0_welt.step', P)          # komplettes Werkzeug T0 (Montage und SC-Hauptmodell)
    cad = drucklage(cw)
    write_step(OUT / 'A4T_Cowling_Remix_Dock_RevG_Drucklage.step', [('A4T Cowling Remix (Dock) Rev G', cad, SCHWARZ)])
    write_stl(OUT / 'A4T_Cowling_Remix_Dock_RevG.stl', cad, tol=0.01)
    stz, n_stz = original_stuetzen()
    stl_schreiben(OUT / 'A4T_Cowling_Remix_Dock_RevG_mit_Stuetzen.stl', np.vstack([stl_lesen(OUT / 'A4T_Cowling_Remix_Dock_RevG.stl'), stz]))
    print(f'Original-Stützen: {n_stz} Schalen, {len(stz)} Dreiecke -> A4T_Cowling_Remix_Dock_RevG_mit_Stuetzen.stl')
    for n, s, _ in P: print(f'{n:34s} {volume(s):10.3f} mm³  bbox', [round(v, 3) for v in bbox(s)])
    print('Drucklage bbox', [round(v, 3) for v in bbox(cad)])

if __name__ == '__main__':
    bauen()
