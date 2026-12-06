"""Sexball-Probe hinten links hinter dem Bett (Rev B): LDO SexBall Probe Block + Buchse/Stift/Kugel, Halter fest am linken Bettträger.
Lage aus interfaces/schnittstellen.yaml (sexball.*, bett.*).   python parts/sexball/build.py

Prinzip: Kugel oben knapp über Bettniveau (sexball.kugel_oben_z), Block hängt hinter/unter der Plattenkante. Damit liegt nichts
höher als der tiefste Kopfteil hinter der Düse bei der ersten Schicht (Düse + 2,4) -> keine Sperrzone. Riemen/X-Profil (Düse + 28,2)
und Monolith-Stationen hinten (Düse + 20,7) laufen darüber. Die Düse erreicht die Kugel ± spread (bewegung.klipper_vorschlag.y).
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from vtc import *
HERE = part_dir('sexball'); OUT = HERE / 'out'
CX, CY = S('sexball.kugel_mitte'); ZK = S('sexball.kugel_oben_z')
TX0, TX1 = S('bett.traeger_2020_x')[0]          # linker Bettträger 2020
TZ1 = S('bett.traeger_2020_z')[1]               # Oberkante Träger
PLATTE_Y1 = S('bett.platte_mic6.y')[1]; PLATTE_Z0 = S('bett.platte_mic6.z')[0]
BC = ZK - 6.0                    # Kugelmitte (Kugel 12 mm)
DZ = BC - 22.0                   # LDO-Block lokal -> Welt (Kugelmitte lokal Z 22, Unterseite lokal -16,8)
BLK_Y_VORN = CY - 10.8           # Block um 180° gedreht: Rippen-/Schraubenseite zum Bett, Anlagefläche hinten bei CY + 10
WY0, WY1 = CY + 10.0, CY + 18.0  # Halterwand hinter dem Block (Anlage am Block)
HZ = DZ - 10.0; HX = (CX + 8.8, CX - 7.8)       # Blockschrauben M3 (lokal x -8,8 / +7,8, gedreht)
WX0 = CX - 15.5 - 3.0; WX1 = TX0             # Wand in X: Block -X-Ende - 3 bis an die Trägerseite
WZ0 = DZ - 16.8 - 1.7; WZ1 = TZ1 + 6.0          # Wand in Z: unter Blockunterseite bis Flanschoberkante
FY0, FY1 = WY0, WY0 + 24.0                       # Flansch auf dem Träger
M5_TOP = ((0.5 * (TX0 + TX1), FY0 + 6.0), (0.5 * (TX0 + TX1), FY1 - 6.0))
RX0 = TX0 - 4.0                                   # Seitenrippe 4 mm an der Trägerseite (X = TX0)
M5_SEITE = (FY1 - 6.0, TZ1 - 10.0)               # Nut Mitte Trägerseite (Y, Z)

def bauen():
    blk = rot(read_step(HERE / 'input' / 'LDO_SexBall_Probe_Block.step'), (0, 0, 0), (0, 0, 1), 180)
    blk = mv(blk, (CX, CY, DZ))
    bush = cut(cyl((CX, CY, DZ + 1.2), (0, 0, 1), 4.0, 10.0), cyl((CX, CY, DZ + 1.1), (0, 0, 1), 2.5, 10.2))
    pin = fuse(cyl((CX, CY, DZ - 5.1), (0, 0, 1), 3.0, 1.5), cyl((CX, CY, DZ - 3.6), (0, 0, 1), 2.5, 28.5))
    ball = cut(sphere((CX, CY, BC), 6.0), cyl((CX, CY, BC - 6.5), (0, 0, 1), 2.5, (DZ + 24.9) - (BC - 6.5)))
    # Halter: Wand hinter dem Block + Flansch auf dem Träger + Seitenrippe an der Trägerseite, ein Druckteil (PC-CF)
    wall = box(WX0, WY0, WZ0, WX1, WY1, WZ1)
    flan = box(RX0, FY0, TZ1, TX1, FY1, WZ1)
    rib = box(RX0, FY0, WZ0, WX1, FY1, TZ1)
    hal = fuse(wall, flan, rib)
    hal = fillet_parallel_edges(hal, 1.5, [(WX0, WZ0), (WX0, WZ1)], axis='y')
    for hx in HX: hal = cut(hal, cyl((hx, WY0 - 0.01, HZ), (0, 1, 0), 2.0, 5.0), cyl((hx, WY0, HZ), (0, 1, 0), 1.25, 5.5))
    for x, y in M5_TOP: hal = cut(hal, cyl((x, y, TZ1 - 0.01), (0, 0, 1), 2.75, WZ1 - TZ1 + 0.02))
    ys, zs = M5_SEITE; hal = cut(hal, cyl((RX0 - 0.01, ys, zs), (1, 0, 0), 2.75, WX1 - RX0 + 0.02))
    hal = fix(hal)
    P = [('LDO SexBall Probe Block', blk, (235, 235, 228)), ('Sexball Buchse 5x8x10', bush, (205, 160, 60)),
         ('Sexball Stift M5x30', pin, (170, 172, 178)), ('Sexball Kugel 12mm', ball, (215, 217, 222)),
         ('Sexball Halter (am Bettraeger)', hal, (30, 30, 32))]
    for i, hx in enumerate(HX):
        sfx = '' if i == 0 else ' (2)'
        P += [('Sexball Gewindeeinsatz M3x4' + sfx, cut(cyl((hx, WY0, HZ), (0, 1, 0), 2.0, 4.0), cyl((hx, WY0 - 0.01, HZ), (0, 1, 0), 1.25, 4.02)), (200, 150, 60)),
              ('Sexball M3x25 ISO7380' + sfx, bhcs((hx, BLK_Y_VORN, HZ), (0, 1, 0), 3, 25), (20, 20, 22))]
    for i, (x, y) in enumerate(M5_TOP):
        P.append(('Sexball Halter M5x10 ISO7380' + ('' if i == 0 else ' (2)'), bhcs((x, y, WZ1), (0, 0, -1), 5, 10), (20, 20, 22)))
    P.append(('Sexball Halter M5x10 ISO7380 (3)', bhcs((RX0, ys, zs), (1, 0, 0), 5, 10), (20, 20, 22)))
    write_step(OUT / 'Sexball_Montage_welt.step', P)
    # Drucklage: Wand flach (Y-Fläche nach unten)
    halp = to_origin(rot(hal, (0, 0, 0), (1, 0, 0), -90))
    write_step(OUT / 'Sexball_Halter_drucklage.step', [('Sexball Halter', halp)])
    write_stl(OUT / 'Sexball_Halter.stl', halp)
    b = bbox(blk)
    print(f'Kugel oben Z {BC + 6:.3f} | Kugel Y {CY - 6:.2f}…{CY + 6:.2f}, Platte bis Y {PLATTE_Y1} (Spalt {CY - 6 - PLATTE_Y1:.2f})')
    print(f'Block X {b[0]:.2f}…{b[3]:.2f} Y {b[1]:.2f}…{b[4]:.2f} Z {b[2]:.2f}…{b[5]:.2f} (Platte unten Z {PLATTE_Z0})')
    print(f'Halter {volume(hal):.1f} mm³, Hüllquader {[round(v, 2) for v in bbox(hal)]}')

if __name__ == '__main__':
    bauen()
