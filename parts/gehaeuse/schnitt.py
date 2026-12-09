"""Eckschnitt Gehäuse Konzept B (Draufsicht Z 300, Ecke vorn rechts): Profil, Scheibe, Dichtung, Rastsockel, Kappe, Tür.
Maße aus build.py.   python parts/gehaeuse/schnitt.py  -> out/render/Gehaeuse_KonzeptB_7_Eckschnitt.png"""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import build as B
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import box, Point, Polygon
from shapely.ops import unary_union
from shapely import affinity

R, t = B.R, B.T_KAP
def rundrect(x0, y0, x1, y1, r): return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, resolution=64)
aussen = rundrect(B.XS0, B.YF, B.XS1, B.YR, R); innen = rundrect(B.XS0 + t, B.YF + t, B.XS1 - t, B.YR - t, R - t)
# Ausschnitt Ecke vorn rechts
W = box(388, -60, 446, -2)
kappe = aussen.difference(innen).intersection(box(B.XS1 - B.BAND, B.YF - 1, B.XS1 + 1, B.YF + B.BAND))
# Rastrippe der Kappe (45°) mit Haken
c = (B.XS1 - R, B.YF + R)
rippe = Polygon([(0, -1.0), (4.2, -1.0), (4.2, -2.4), (5.6, -2.4), (5.6, 1.0), (0, 1.0)])
rippe = affinity.rotate(rippe, 180, origin=(0, 0)); rippe = affinity.translate(rippe, R - t + 0.3, 0)
rippe = affinity.rotate(rippe, -45, origin=(0, 0)); rippe = affinity.translate(rippe, *c)
kappe = unary_union([kappe, rippe.difference(innen.exterior.buffer(0.01).union(Point(c).buffer(R - t - 6)).difference(innen)) if False else rippe]).intersection(aussen)
prof = box(412, -38, 432, -18)
for (x0, y0, x1, y1) in [(419, -38, 425, -32), (419, -24, 425, -18), (412, -31, 418, -25), (426, -31, 432, -25)]:
    prof = prof.difference(box(x0, y0, x1, y1))
prof = prof.difference(Point(422, -28).buffer(2.1))
scheibe = box(B.RX[1] + B.DICHT + 0.05, B.YF + R + 2, B.RX[1] + B.DICHT + B.T_PC, 0)
dicht_s = box(432, -28, 433.5, -2)
tuer = box(370, B.TUER_Y[0], 398, B.TUER_Y[1]); frit = box(370, B.TUER_Y[1], 397.5, B.TUER_Y[1] + 0.3)
sockel = unary_union([box(402, -44.15, 431.6, -38), box(432.2, -38, 436.6, -30.6)])
sockel = sockel.intersection(innen.buffer(-0.4)).difference(rippe.buffer(0.25))
dicht_t = box(392, -45.65, 401.5, -44.15)
magnet = box(393.5, -44.15, 399.5, -41.15)
schr_kopf = box(422 - 4.75, -44.15, 422 + 4.75, -41.4); schr = box(422 - 2.5, -41.4, 422 + 2.5, -33.4)
nutstein = box(418, -36.5, 426, -33)
sockel = sockel.difference(schr_kopf.buffer(0.2)).difference(schr.buffer(0.2)).difference(magnet)

fig, ax = plt.subplots(figsize=(12, 10), dpi=200)
def f(g, col, ec='k', lw=0.6, z=1, alpha=1):
    gs = getattr(g, 'geoms', [g])
    for gg in gs:
        if gg.is_empty: continue
        x, y = gg.exterior.xy; ax.fill(x, y, fc=col, ec=ec, lw=lw, zorder=z, alpha=alpha)
        for i in gg.interiors: xi, yi = i.xy; ax.fill(xi, yi, fc='white', ec=ec, lw=lw, zorder=z + 0.1)
f(prof, '#c9ccd1'); f(scheibe, '#9fb3c4', alpha=0.8); f(dicht_s, '#e07b39'); f(tuer, '#9fb3c4', alpha=0.8); f(frit, '#111')
f(sockel, '#555a60'); f(dicht_t, '#e07b39'); f(magnet, '#b8860b'); f(schr_kopf, '#777'); f(schr, '#777'); f(nutstein, '#999')
f(kappe, '#24262a', z=3)
L = [((441, -20), (452, -12), 'Kappe R20, 2,5 mm, aufgerastet\n(PC-CF/PA-CF, Segmente ≤ 320 mm)'),
     ((432.2, -45.5), (452, -54), 'Rastrippe in der Kappe\nhakt in Nut des Sockels'),
     ((435.5, -8), (452, 0), 'Seitenscheibe PC 4 mm\n(steht 2,5 mm unter Kappe)'),
     ((432.7, -15), (452, 8), 'Dichtband Silikonschaum 1,5 mm'),
     ((422, -42.8), (404, -64), 'M5 ISO 7380 + Nutenstein\nin Profilnut (verdeckt)'),
     ((408, -41), (386, -24), 'Rastsockel (PC-CF), je 150–200 mm\n= Türanschlag'),
     ((396.5, -42.5), (360, -30), 'SH-Magnet Türverschluss'),
     ((394, -44.9), (360, -40), 'Türdichtung 1,5 mm'),
     ((380, -48), (360, -53), 'Tür PC 4 mm, Siebdruckrand innen'),
     ((420, -22), (392, -8), 'Senkrechtprofil 2020')]
for p, q, txt in L:
    ax.annotate(txt, p, q, fontsize=9, arrowprops=dict(arrowstyle='-', lw=0.6), ha='left' if q[0] > p[0] else 'right', va='center', zorder=5,
                bbox=dict(fc='white', ec='0.6', lw=0.5))
ax.annotate('', (B.XS1 - B.BAND, B.YF - 3), (B.TUER_Y[0] - 100, B.YF - 3))
ax.plot([398, 398], [-58, -50], 'k:', lw=0.5); ax.plot([400, 400], [-58, -52.5], 'k:', lw=0.5)
ax.text(399, -58.8, 'Spalt 2', ha='center', fontsize=8)
ax.plot([392, 392], [-50, -52.5], 'k', lw=0.8); ax.text(391, -51.2, 'Absatz 2,5', ha='right', fontsize=8, va='center')
ax.set_xlim(352, 470); ax.set_ylim(-68, 14); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('Gehäuse Konzept B – Schnitt Z 300, Ecke vorn rechts (Draufsicht, vorn = unten), Maße mm', fontsize=11)
out = HERE / 'out' / 'render' / 'Gehaeuse_KonzeptB_7_Eckschnitt.png'; fig.savefig(out, bbox_inches='tight', facecolor='white'); print(out.name)
