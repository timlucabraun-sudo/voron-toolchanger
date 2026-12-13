"""Düsenreinigung hinter dem Bett (Rev A): Silikon-Abstreifer + Bürste rechts neben der Sexball, Halter am rechten Bettträger.
Lage aus interfaces/schnittstellen.yaml (duesenreinigung.*, bett.*).   python parts/duesenreinigung/build.py

Prinzip wie Sexball Rev B: Oberkante Bürste/Klinge Z 1,5 = unter dem tiefsten Kopfteil hinter der Düse (Düse + 2,4) bei der
ersten Schicht -> keine Sperrzone. Die Halterleiste selbst bleibt unter Z −1, damit die Düse beim Wischen (Z ≈ 0,5) nur Klinge und
Borsten trifft. Wischen in X bei Y = y_mitte; Reihenfolge Klinge (Ooze abstreifen) -> Bürste.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from vtc import *
HERE = part_dir('duesenreinigung'); OUT = HERE / 'out'
ZO = S('duesenreinigung.oben_z'); YM = S('duesenreinigung.y_mitte')
BX0, BX1 = S('duesenreinigung.buerste_x'); BB, BH = S('duesenreinigung.buerste_breite'), S('duesenreinigung.buerste_hoehe')
KX = S('duesenreinigung.klinge_x'); KD, KL, KH = S('duesenreinigung.klinge')      # Dicke (X), Länge (Y), Höhe (Z)
TX0, TX1 = S('bett.traeger_2020_x')[1]          # rechter Bettträger 2020
TZ1 = S('bett.traeger_2020_z')[1]
PY1 = S('bett.platte_mic6.y')[1]
SPALT = 1.5                                       # Abstand zur Plattenkante (Wärmedehnung)
LY0, LY1 = PY1 + SPALT, YM + (YM - PY1 - SPALT)   # Leiste symmetrisch um YM
LZ0, LZ1 = -16.0, -1.0                            # Leiste (unter Düsen-Wischhöhe)
LX0 = KX - KD / 2 - 6.0
FX0, FY1, FZ1 = TX0 - 12.0, LY0 + 40.5, -10.5     # Fuß auf dem Träger
M5 = ((0.5 * (TX0 + TX1), LY1 + 6.5), (0.5 * (TX0 + TX1), FY1 - 7.0))   # hinter der Leiste

def bauen():
    leiste = box(LX0, LY0, LZ0, TX1, LY1, LZ1)
    fuss = box(FX0, LY0, TZ1, TX1, FY1, FZ1)
    hal = fuse(leiste, fuss)
    hal = fillet_parallel_edges(hal, 2.0, [(LX0, LZ0), (LX0, LZ1)], axis='y')
    # Tasche Bürste (Borstenblock steht bis ZO), Schlitz Klinge (Presssitz 0,1)
    hal = cut(hal, box(BX0 - 0.2, YM - BB / 2 - 0.2, ZO - BH, BX1 + 0.2, YM + BB / 2 + 0.2, LZ1 + 1))
    hal = cut(hal, box(KX - KD / 2 + 0.05, YM - KL / 2 - 0.2, ZO - KH, KX + KD / 2 - 0.05, YM + KL / 2 + 0.2, LZ1 + 1))
    for x, y in M5: hal = cut(hal, cyl((x, y, TZ1 - 0.01), (0, 0, 1), 2.75, FZ1 - TZ1 + 0.02))
    hal = fix(hal)
    buerste = box(BX0, YM - BB / 2, ZO - BH, BX1, YM + BB / 2, ZO)
    klinge = box(KX - KD / 2, YM - KL / 2, ZO - KH, KX + KD / 2, YM + KL / 2, ZO)
    P = [('Duesenreinigung Halter (am Bettraeger)', hal, (30, 30, 32)),
         (f'Duesenreinigung Silikonbuerste {BX1 - BX0:.0f}x{BB:.0f}x{BH:.0f}', buerste, (200, 70, 50)),
         (f'Duesenreinigung Silikonklinge {KD}x{KL:.0f}x{KH:.0f}', klinge, (220, 120, 60))]
    for i, (x, y) in enumerate(M5):
        P.append(('Duesenreinigung M5x10 ISO7380' + ('' if i == 0 else ' (2)'), bhcs((x, y, FZ1), (0, 0, -1), 5, 10), (20, 20, 22)))
    write_step(OUT / 'Duesenreinigung_Montage_welt.step', P)
    halp = to_origin(rot(hal, (0, 0, 0), (1, 0, 0), 180))          # Oberseite nach unten (Taschen offen nach oben -> unten flach)
    write_step(OUT / 'Duesenreinigung_Halter_drucklage.step', [('Duesenreinigung Halter', halp)])
    write_stl(OUT / 'Duesenreinigung_Halter.stl', halp)
    print(f'Leiste X {LX0:.1f}…{TX1} Y {LY0:.1f}…{LY1:.1f} Z {LZ0}…{LZ1} | Bürste X {BX0}…{BX1} | Klinge X {KX} | oben Z {ZO}')
    print(f'Halter {volume(hal):.1f} mm³, Hüllquader {[round(v, 2) for v in bbox(hal)]}')

if __name__ == '__main__':
    bauen()
