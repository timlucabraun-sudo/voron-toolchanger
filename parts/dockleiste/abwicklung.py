"""Abwicklung (DXF) und Werkstattzeichnung (PDF) des Biegeteils. Portiert aus Legacy c1/flat2.py und drawing.py (git-Historie bis 1bd7390).
Maße aus build.py (dort aus schnittstellen.yaml). Wird von build.py aufgerufen; maßgeblich bleibt Dockleiste_Biegeteil.step."""
import numpy as np
from shapely.geometry import Polygon, box as B, Point, LineString
from shapely.ops import unary_union
import ezdxf
import build as D

t, r = D.T, D.RI; K = 0.44                    # K-Faktor
BA = np.pi / 2 * (r + K * t); rc = r + t / 2   # Biegezugabe 90°
XC, XL, XR, X0, X1 = D.XC, D.XL, D.XR, D.X0, D.X1
L_fp = D.RAIL_Z1 - (D.Z_ST + rc); L_st = (D.Y_W - rc) - (D.Y_FP + rc)
L_web = (D.Z_ST - rc) - (D.Z_ARM + rc); L_arm = D.Y_ARM_END - (D.Y_W + rc)
M = {}; v = 0.0
for n, Lg in (('Front', L_fp), ('S1', BA), ('Stufe', L_st), ('S2', BA), ('Steg', L_web), ('S3', BA), ('Arm', L_arm)): M[n] = (v, v + Lg); v += Lg
TOT = v
vz_fp = lambda z: D.RAIL_Z1 - z
vz_web = lambda z: M['Steg'][0] + ((D.Z_ST - rc) - z)
vy_arm = lambda y: M['Arm'][0] + (y - (D.Y_W + rc))
blank = unary_union([B(XL, 0, XR, M['Front'][1]), B(X0, M['Front'][1], X1, M['Steg'][1])] + [B(xc - 16, M['Steg'][1], xc + 16, M['Arm'][1]) for xc in XC])
cuts = [B(X0 - 3, M['Front'][1] - 3, X0, M['Front'][1]), B(X1, M['Front'][1] - 3, X1 + 3, M['Front'][1])]
for xc in XC: cuts += [B(xc + 16, M['Steg'][1] - 3, xc + 17.5, M['Steg'][1]), B(xc - 17.5, M['Steg'][1] - 3, xc - 16, M['Steg'][1])]
blank = blank.difference(unary_union(cuts))
HL = []                                        # (Art, x, v, Parameter)
for xb in D.M5_HOLM: HL.append(('slot', xb, vz_fp(D.Z_M5_HOLM), 2.0, 2.75))
for xb in D.M5_FL_X:
    for zb in D.M5_FL_Z: HL.append(('slot', xb, vz_fp(zb), 2.0, 2.75))
for xc in XC:
    HL.append(('slot', xc, vz_fp(D.LICHT_Z), 11.0, 1.5))
    HL.append(('circ', xc, vz_web(D.WIN_Z), D.WIN_R_BLECH))
    for dx, zz in D.PADSCR: HL.append(('circ', xc + dx, vz_web(zz), 1.7))
    for dx, yy in D.ARM_M3: HL.append(('circ', xc + dx, vy_arm(yy), 1.25))
def shp(h):
    if h[0] == 'slot': return LineString([(h[1] - h[3], h[2]), (h[1] + h[3], h[2])]).buffer(h[4], 64)
    return Point(h[1], h[2]).buffer(h[3], 64)
part = blank.difference(unary_union([shp(h) for h in HL]))
bends = [('S1', '90° ab', M['S1'], X0, X1), ('S2', '90° auf', M['S2'], X0, X1)] + [('S3', '90° ab', M['S3'], xc - 16, xc + 16) for xc in XC]

def dxf(fn, with_bends):
    doc = ezdxf.new('R2010'); doc.units = ezdxf.units.MM; msp = doc.modelspace()
    doc.layers.add('KONTUR', color=7)
    if with_bends: doc.layers.add('BIEGELINIEN', color=1); doc.layers.add('GRAVUR', color=3)
    msp.add_lwpolyline([(x, -y) for x, y in blank.exterior.coords], close=True, dxfattribs={'layer': 'KONTUR'})
    for h in HL:
        if h[0] == 'slot':
            xc, vc, half, rr = h[1], h[2], h[3], h[4]
            msp.add_lwpolyline([(xc - half, -vc + rr, 0, 0, 1), (xc - half, -vc - rr, 0, 0, 0), (xc + half, -vc - rr, 0, 0, 1), (xc + half, -vc + rr, 0, 0, 0)],
                               format='xyseb', close=True, dxfattribs={'layer': 'KONTUR'})
        else: msp.add_circle((h[1], -h[2]), h[3], dxfattribs={'layer': 'KONTUR'})
    if with_bends:
        for n, txt, (v0, v1), xa, xb in bends: msp.add_line((xa, -(v0 + v1) / 2), (xb, -(v0 + v1) / 2), dxfattribs={'layer': 'BIEGELINIEN'})
        for i, xc in enumerate(XC):
            msp.add_text(f'T{i}', height=9.4, dxfattribs={'layer': 'GRAVUR'}).set_placement((xc, -vz_fp(D.GRAVUR_Z)), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
    doc.saveas(str(fn))

def klemmplatte(fn):
    doc = ezdxf.new('R2010'); doc.units = ezdxf.units.MM; msp = doc.modelspace(); doc.layers.add('KONTUR', color=7)
    w, h, rr = 26.0, 10.0, 1.0; bu = np.tan(np.pi / 8)
    msp.add_lwpolyline([(rr, 0, 0, 0, 0), (w - rr, 0, 0, 0, bu), (w, rr, 0, 0, 0), (w, h - rr, 0, 0, bu), (w - rr, h, 0, 0, 0), (rr, h, 0, 0, bu), (0, h - rr, 0, 0, 0), (0, rr, 0, 0, bu)],
                       format='xyseb', close=True, dxfattribs={'layer': 'KONTUR'})
    for x in (4.0, 22.0): msp.add_circle((x, 5.0), 1.7, dxfattribs={'layer': 'KONTUR'})
    doc.saveas(str(fn))

def zeichnung(fn):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP, Rectangle
    mm = 1 / 25.4; f2 = lambda x: f'{x:.2f}'.replace('.', ',')
    fig = plt.figure(figsize=(420 * mm, 297 * mm)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 420); ax.set_ylim(0, 297); ax.axis('off')
    ax.add_patch(Rectangle((10, 10), 400, 277, fill=False, lw=0.7))
    def txt(x, y, s, fs=7, **kw): ax.text(x, y, s, fontsize=fs, **kw)
    def dimh(x0, x1, y, s, fs=6.5, ext0=None, ext1=None):
        ax.annotate('', xy=(x0, y), xytext=(x1, y), arrowprops=dict(arrowstyle='<|-|>', lw=0.3, color='k', mutation_scale=5))
        if ext0 is not None: ax.plot([x0, x0], [ext0, y], lw=0.2, color='k')
        if ext1 is not None: ax.plot([x1, x1], [ext1, y], lw=0.2, color='k')
        ax.text((x0 + x1) / 2, y + 0.8, s, fontsize=fs, ha='center', va='bottom')
    def dimv(x, y0, y1, s, fs=6.5, ext0=None, ext1=None, side='l'):
        ax.annotate('', xy=(x, y0), xytext=(x, y1), arrowprops=dict(arrowstyle='<|-|>', lw=0.3, color='k', mutation_scale=5))
        if ext0 is not None: ax.plot([ext0, x], [y0, y0], lw=0.2, color='k')
        if ext1 is not None: ax.plot([ext1, x], [y1, y1], lw=0.2, color='k')
        ax.text(x + (-0.8 if side == 'l' else 0.8), (y0 + y1) / 2, s, fontsize=fs, ha='right' if side == 'l' else 'left', va='center', rotation=90)
    # Abwicklung 1:2
    Sc = 0.5; OX, OY = 22 - XL * Sc, 272
    P = lambda x, v: (OX + x * Sc, OY - v * Sc)
    def ring(coords, **kw): ax.add_patch(MP(np.array([P(x, v) for x, v in coords]), closed=True, **kw))
    ring(blank.exterior.coords, fc=(0.93, 0.94, 0.96), ec='k', lw=0.35)
    for h in HL: ring(shp(h).exterior.coords, fc='white', ec='k', lw=0.25)
    for n, tx, (v0, v1), xa, xb in bends:
        vm = (v0 + v1) / 2; (a, b), (c, d) = P(xa, vm), P(xb, vm); ax.plot([a, c], [b, d], ls=(0, (6, 2, 1, 2)), lw=0.35, color=(0.75, 0, 0))
    for nm, lab in (('S1', 'S1  90° ab'), ('S2', 'S2  90° auf')):
        x, y = P(X1, sum(M[nm]) / 2); txt(x + 1.5, y, lab, 6.5, va='center', color=(0.7, 0, 0))
    x, y = P(XC[-1] + 16, sum(M['S3']) / 2); txt(x + 1.5, y, 'S3  90° ab (5×)', 6.5, va='center', color=(0.7, 0, 0))
    for i, xc in enumerate(XC):
        x, y = P(xc, vz_fp(D.GRAVUR_Z)); txt(x, y, f'T{i}', 6.5, ha='center', va='center', color='0.45', style='italic')
    a, _ = P(XL, 0); b, _ = P(XR, 0); _, yb = P(0, TOT)
    dimh(a, b, yb - 7, f'{XR - XL:.1f}'.replace('.', ','), ext0=yb, ext1=yb)
    xr, _ = P(XR, 0); _, yt = P(0, 0)
    dimv(xr + 18, yb, yt, f'{TOT:.1f}'.replace('.', ','), side='r', ext0=xr + 1, ext1=xr + 1)
    for nm, dx in (('S1', 8), ('S2', 13)):
        _, ym = P(0, sum(M[nm]) / 2); dimv(xr + dx, ym, yt, f2(sum(M[nm]) / 2), fs=5.5, side='r', ext1=xr + 1)
    xa, _ = P(XL, 0); xw, _ = P(X0, 0); _, yw = P(0, M['Front'][1]); dimh(xa, xw, yw - 4, f'{X0 - XL:.1f}'.replace('.', ','), fs=5.5, ext0=yw)
    x1, _ = P(XC[0], 0); x2, _ = P(XC[1], 0); dimh(x1, x2, yb - 2.5, f'{XC[1] - XC[0]:g} (Teilung)', fs=5.5, ext0=yb, ext1=yb)
    dimh(xa, x1, yb - 2.5, f'{XC[0] - XL:.1f}'.replace('.', ','), fs=5.5, ext1=yb)
    txt(22, 280, 'Abwicklung (Ansicht Sichtseite = Vorderseite Frontplatte)   M 1:2   –   Referenz, maßgeblich ist die STEP-Datei', 8, fontweight='bold')
    # Schnitt 1:1 durch einen Platz (Querschnitt des Biegeteils bei X = Platzmitte)
    SX = 396; Q = lambda y, z: (SX + y, z - 238)
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
    from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
    import vtc
    sec_shape = vtc.common(D.exact_prism([(D.Y_FP, D.RAIL_Z1), (D.Y_FP, D.Z_ST), (D.Y_W, D.Z_ST), (D.Y_W, D.Z_ARM)], t, r, 0, 1),
                           vtc.box(-1, -100, 0, 2, 100, 1000))
    sec_shape = vtc.fuse(sec_shape, D.exact_prism([(D.Y_W, D.Z_ARM + rc + 8), (D.Y_W, D.Z_ARM), (D.Y_ARM_END, D.Z_ARM)], t, r, 0, 1))
    sec_poly = _yz_polygon(vtc.unify(sec_shape))
    ax.add_patch(MP(np.array([Q(y, z) for y, z in sec_poly]), closed=True, fc=(0.25, 0.25, 0.28), ec='k', lw=0.3))
    txt(305, 272, 'Schnitt durch einen Platz   M 1:1', 8, fontweight='bold')
    zt, zs1, za = D.RAIL_Z1, D.Z_ST - t / 2, D.Z_ARM - t / 2           # Oberkante, Stufe unten, Arm unten
    fm = D.STEG_Y[0] - D.YFR                                            # Funktionsmaß Rückseite Frontplatte -> Rückseite Steg
    xa, ya = Q(D.YFR, zt); xb, _ = Q(D.STEG_Y[0] + t, zt)
    xb_ = Q(D.STEG_Y[1], zt)[0]
    dimh(xa, xb_, ya + 6, f'{fm + t:.2f}'.replace('.', ',') + ' ±0,2 *', fs=6, ext0=ya, ext1=Q(0, D.Z_ST + t / 2)[1])
    xa2, _ = Q(D.YFR - t, 0); dimh(xa2, xb_, ya + 12, f2(D.STEG_Y[1] - (D.YFR - t)), fs=6, ext0=ya, ext1=Q(0, D.Z_ST + t / 2)[1])
    xc_, yc_ = Q(D.Y_ARM_END, za); dimh(xb_, xc_, yc_ - 6, f2(D.Y_ARM_END - D.STEG_Y[1]), fs=6, ext0=Q(0, D.Z_ARM + 4)[1], ext1=yc_)
    x0_, y0_ = Q(D.YFR - t, zt); _, y1_ = Q(0, zs1); dimv(x0_ - 6, y1_, y0_, f2(zt - zs1), ext0=x0_, ext1=x0_)
    _, y2_ = Q(0, za); dimv(x0_ - 6, y2_, y1_, f2(zs1 - za), ext0=Q(-17, 0)[0])
    dimv(x0_ - 13, y2_, y0_, f2(zt - za), ext0=Q(-17, 0)[0])
    for (y, z), lab in (((D.Y_FP, D.Z_ST), 'S1'), ((D.Y_W, D.Z_ST), 'S2'), ((D.Y_W, D.Z_ARM), 'S3')):
        x, yy = Q(y, z); ax.plot(x, yy, 'o', ms=7, mfc=(1, 0.85, 0.3), mec='k', mew=0.4); txt(x, yy, lab, 5, ha='center', va='center', fontweight='bold')
    txt(Q(-12, 452)[0], Q(0, 452)[1], f't = {t:.1f}'.replace('.', ',') + f'\nalle Biegungen 90°\nr innen = {r:g}', 6.5, va='center')
    txt(Q(-12, 372)[0], Q(0, 372)[1], f'Steg: 1× Ø{2 * D.WIN_R_BLECH:g} (Lüfter)\n3× Ø3,4 je Platz', 6, va='center')
    txt(Q(-12, 345)[0], Q(0, 346)[1], 'Arm: 3× M3', 6, va='center')
    txt(Q(-36, 470)[0], Q(0, 470)[1], 'Frontplatte', 6, rotation=90, va='center', ha='center', color='w')
    txt(305, 96, '* Funktionsmaß: Rückseite Frontplatte → Rückseite Steg\n  (bestimmt die Dock-Position)', 6)
    n_m3 = len(XC) * len(D.PADSCR); n_arm = len(XC) * len(D.ARM_M3); n_sl = len(D.M5_HOLM) + len(D.M5_FL_X) * len(D.M5_FL_Z)
    masse = part.area * t * 2.68e-6
    notes = ['Anmerkungen',
             '1  Werkstoff: EN AW-5754 (AlMg3) H22/H111, alternativ EN AW-5052 H32.  Blechdicke 3,0 mm.',
             '2  Alle Biegungen 90°, Innenradius 3 mm. Werkstatt-Standardradius 2,5–4 mm zulässig;',
             f'    Abwicklung dann aus STEP mit eigenem K-Faktor neu rechnen (hier K {K:g}, BA {BA:.2f}).'.replace('.', ',').replace('K 0,44', 'K 0,44'),
             '3  Maßgeblich: Dockleiste_Biegeteil.step. DXF-Abwicklung nur Referenz; Biegelinien ab',
             '    Oberkante (Mitte Biegezone): ' + ' · '.join(f'{k} {f2(sum(M[k]) / 2)}' for k in ('S1', 'S2', 'S3')) + '.',
             f'4  Funktionsmaß {f2(fm + t)} ±0,2. Lochbilder im Steg je Platz zueinander ±0,1; Teilung {XC[1] - XC[0]:.1f}.'.replace('78.0', '78,0'),
             f'5  Bohrungen: {len(XC)}× Ø{2 * D.WIN_R_BLECH:g} (Fenster 2510-Lüfter) · {n_m3}× Ø3,4 · {n_arm}× Gewinde M3 in den Armen',
             f'    (Kernloch Ø2,5; bei Gewindeformen anpassen) · {n_sl}× Langloch 5,5×9,5 · {len(XC)}× Schlitz 25×3.',
             '6  Allgemeintoleranzen ISO 2768-mK, Biegewinkel ±1°, Schnittqualität DIN EN ISO 9013.',
             '7  Oberfläche: schwarz eloxiert (E6/C35) oder pulverbeschichtet schwarz matt;',
             '    Gewinde M3 maskieren. Sichtseite = Vorderseite Frontplatte (kratzfrei).',
             '8  Optional: Lasergravur „T0“ … „T4“ auf Sichtseite, Schrifthöhe 9,4 mm (DXF-Layer GRAVUR).',
             '9  Kantfolge (Vorschlag): S3 (5 Arme, ein Hub) → S2 → S1. S1 = Z-Kantung, 21 mm Innen-',
             '    abstand zum Steg, Steg hängt 65 mm: schmale Matrize nötig – Machbarkeit bitte bestätigen.',
             '10 Entgraten, Kanten gebrochen.']
    for i, l in enumerate(notes): txt(16, 154 - i * 5.6, l, 7.2 if i else 8.5, fontweight='bold' if i == 0 else 'normal', family='DejaVu Sans')
    ax.add_patch(Rectangle((230, 10), 180, 50, fill=False, lw=0.6))
    rows = [('Benennung', f'Dockleiste T0–T4 (Biegeteil)  Rev. {D.BLECH_REV}'), ('Projekt', 'Voron 2.4 350 – Toolchanger, Docks'), ('Werkstoff', 'EN AW-5754 (AlMg3), t = 3,0 mm'),
            ('Zuschnitt / Masse', f'{XR - XL:.1f} × {TOT:.1f} mm  /  ≈ {masse:.2f} kg'.replace('.', ',')), ('Stückzahl', '1'), ('Maßstab', 'Abwicklung 1:2 · Schnitt 1:1'),
            ('Dateien', 'Dockleiste_Biegeteil.step, Dockleiste_Abwicklung.dxf'), ('Datum / Name', '29.11.2026 / Tim    Rev. C: Stifte nur im Pad, Lüfterfenster Ø25')]
    for i, (k, v_) in enumerate(rows):
        y = 60 - (i + 1) * 6.25; ax.plot([230, 410], [y, y], lw=0.25, color='k'); txt(232, y + 2, k, 6.2, color='0.35'); txt(268, y + 2, v_, 7)
    ax.plot([266, 266], [10, 60], lw=0.25, color='k')
    fig.savefig(str(fn)); plt.close(fig)

def _yz_polygon(s):
    """Äußere Kontur der Stirnfläche x = 0 eines Prismas als (y, z)-Punktliste (Bögen fein unterteilt)."""
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
    from OCP.TopoDS import TopoDS
    from OCP.BRepTools import BRepTools, BRepTools_WireExplorer
    from OCP.BRepAdaptor import BRepAdaptor_Curve
    from OCP.GCPnts import GCPnts_QuasiUniformDeflection
    import vtc
    e = TopExp_Explorer(s, TopAbs_FACE)
    while e.More():
        f = TopoDS.Face(e.Current()); b = vtc.bbox(f)
        if abs(b[0]) < 1e-6 and abs(b[3]) < 1e-6: break
        e.Next()
    we = BRepTools_WireExplorer(BRepTools.OuterWire_s(f), f); pts = []
    while we.More():
        ed = we.Current(); c = BRepAdaptor_Curve(ed); d = GCPnts_QuasiUniformDeflection(c, 0.005)
        ps = [c.Value(d.Parameter(i)) for i in range(1, d.NbPoints() + 1)]
        if ed.Orientation() == TopAbs_REVERSED: ps = ps[::-1]
        pts += [(p.Y(), p.Z()) for p in ps[:-1]]; we.Next()
    return pts

def schreiben(out):
    dxf(out / 'Dockleiste_Abwicklung.dxf', False); dxf(out / 'Dockleiste_Abwicklung_mit_Biegelinien.dxf', True)
    klemmplatte(out / 'Klemmplatte_FlowBlocker_2mm.dxf'); zeichnung(out / 'Dockleiste_Zeichnung.pdf')
    print('Abwicklung: Front %.3f S1 %.3f Stufe %.3f S2 %.3f Steg %.3f S3 %.3f Arm %.3f -> %.3f' % (L_fp, BA, L_st, BA, L_web, BA, L_arm, TOT))
    print('Biegelinien (Mitte) ab Oberkante: S1 %.2f  S2 %.2f  S3 %.2f' % tuple(sum(M[k]) / 2 for k in ('S1', 'S2', 'S3')))
    print('Zuschnitt %.1f x %.2f, Teilfläche %.0f cm², Masse %.3f kg' % (XR - XL, TOT, part.area / 100, part.area * t * 2.68e-6))
