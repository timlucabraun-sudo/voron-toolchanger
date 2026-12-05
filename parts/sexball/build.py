"""Sexball-Probe vorn links: LDO SexBall Probe Block + Buchse/Stift/Kugel, Sockel (fest an MIC6-Stirnseite), Träger (abnehmbar).
Lage aus interfaces/schnittstellen.yaml (sexball.kugel_mitte, bett.*).   python parts/sexball/build.py
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from vtc import *
HERE = part_dir('sexball'); OUT = HERE / 'out'
CX, CY = S('sexball.kugel_mitte'); ZS = S('bett.flex_sheet_oben_z')
PLATTE_Y0 = S('bett.platte_mic6.y')[0]; PLATTE_Z0 = S('bett.platte_mic6.z')[0]
ZB = ZS + 0.5                      # Blockunterseite 0,5 über Flex-Sheet
DZ = ZB + 16.8                     # LDO-Block lokal -> Welt (Unterseite lokal -16,8)
X0, X1 = 8.8, 43.0                 # Träger/Sockel in X (Lasche Flex-Sheet ab X 44 freihalten)
YW0, YW1, ZT0, ZT1 = -11.5, -3.5, -0.6, 14.0
S0, S1 = -12.0, PLATTE_Y0
DOW = ((14.0, -7.5), (38.0, -7.5)); MAG = ((21.5, -7.0), (30.5, -7.0))
SCR = [(x, S('sexball.sockel_gewinde_m3.z')) for x in S('sexball.sockel_gewinde_m3.x')]
HZ = DZ - 10.0; HX = (CX - 8.8, CX + 7.8)

def bauen():
    blk = mv(read_step(HERE / 'input' / 'LDO_SexBall_Probe_Block.step'), (CX, CY, DZ))
    bush = cut(cyl((CX, CY, DZ + 1.2), (0, 0, 1), 4.0, 10.0), cyl((CX, CY, DZ + 1.1), (0, 0, 1), 2.5, 10.2))
    pin = fuse(cyl((CX, CY, DZ - 5.1), (0, 0, 1), 3.0, 1.5), cyl((CX, CY, DZ - 3.6), (0, 0, 1), 2.5, 28.5))
    BC = DZ + 22.0
    ball = cut(sphere((CX, CY, BC), 6.0), cyl((CX, CY, BC - 6.5), (0, 0, 1), 2.5, (DZ + 24.9) - (BC - 6.5)))
    car = box(X0, YW0, ZT0, X1, YW1, ZT1)
    car = fillet_parallel_edges(car, 1.5, [(X0, YW0), (X1, YW0), (X0, YW1), (X1, YW1)], axis='z')
    for hx in HX: car = cut(car, cyl((hx, YW1 + 0.01, HZ), (0, -1, 0), 2.0, 5.0), cyl((hx, YW1, HZ), (0, -1, 0), 1.25, 5.5))
    for x, y in DOW: car = cut(car, cyl((x, y, ZT0 - 0.01), (0, 0, 1), 1.975, 5.01))
    for x, y in MAG: car = cut(car, cyl((x, y, ZT0 - 0.01), (0, 0, 1), 3.05, 3.21))
    car = fix(car)
    soc = box(X0, S0, PLATTE_Z0, X1, S1, ZT0)
    soc = fillet_parallel_edges(soc, 1.5, [(X0, S0), (X1, S0), (X0, S1), (X1, S1)], axis='z')
    for x, z in SCR: soc = cut(soc, cyl((x, S0 - 0.01, z), (0, 1, 0), 1.7, S1 - S0 + 0.02), cyl((x, S0 - 0.01, z), (0, 1, 0), 3.25, 1.81))
    for x, y in DOW: soc = cut(soc, cyl((x, y, ZT0 - 6.0), (0, 0, 1), 2.05, 6.01))
    for x, y in MAG: soc = cut(soc, cyl((x, y, ZT0 - 3.2), (0, 0, 1), 3.05, 3.21))
    soc = fix(soc)
    P = [('LDO SexBall Probe Block', blk, (235, 235, 228)), ('Sexball Buchse 5x8x10', bush, (205, 160, 60)),
         ('Sexball Stift M5x30', pin, (170, 172, 178)), ('Sexball Kugel 12mm', ball, (215, 217, 222)),
         ('Sexball Traeger (abnehmbar)', car, (30, 30, 32)), ('Sexball Sockel (an Bettplatte)', soc, (30, 30, 32))]
    for i, hx in enumerate(HX):
        sfx = '' if i == 0 else ' (2)'
        P += [('Sexball Gewindeeinsatz M3x4' + sfx, cut(cyl((hx, YW1, HZ), (0, -1, 0), 2.0, 4.0), cyl((hx, YW1 + 0.01, HZ), (0, -1, 0), 1.25, 4.02)), (200, 150, 60)),
              ('Sexball M3x25 ISO7380' + sfx, bhcs((hx, CY + 10.8, HZ), (0, -1, 0), 3, 25), (20, 20, 22))]
    for i, (x, y) in enumerate(DOW):
        P.append(('Sexball Stift ISO 8734 4x10' + ('' if i == 0 else ' (2)'), cyl((x, y, ZT0 - 5.0), (0, 0, 1), 2.0, 10.0), (170, 172, 178)))
    for i, (x, y) in enumerate(MAG):
        sfx = '' if i == 0 else ' (2)'
        P += [('Sexball Magnet 6x3 Traeger' + sfx, cyl((x, y, ZT0 + 0.2), (0, 0, 1), 3.0, 3.0), (160, 162, 170)),
              ('Sexball Magnet 6x3 Sockel' + sfx, cyl((x, y, ZT0 - 3.2), (0, 0, 1), 3.0, 3.0), (160, 162, 170))]
    for i, (x, z) in enumerate(SCR):
        P.append(('Sexball Sockel M3x16 ISO7380' + ('' if i == 0 else ' (2)'), bhcs((x, S0 + 1.8, z), (0, 1, 0), 3, 16), (20, 20, 22)))
    write_step(OUT / 'Sexball_Montage_welt.step', P)
    carp = mv(car, (-X0, -YW0, -ZT0)); socp = mv(soc, (-X0, -S0, -PLATTE_Z0))
    write_step(OUT / 'Sexball_Traeger_Sockel_drucklage.step', [('Sexball Traeger', carp), ('Sexball Sockel', mv(socp, (0, 20, 0)))])
    write_stl(OUT / 'Sexball_Traeger.stl', carp); write_stl(OUT / 'Sexball_Sockel.stl', socp)
    print('Kugel oben Z', round(BC + 6, 3), '| Träger', round(volume(car), 1), '| Sockel', round(volume(soc), 1))

if __name__ == '__main__':
    bauen()
