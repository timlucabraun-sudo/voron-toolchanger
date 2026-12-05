"""Rückwand (Alu 3 mm) und gedruckte Testausschnitte. Alle Maße aus interfaces/schnittstellen.yaml (Abschnitt rueckwand).

  python parts/rueckwand/build.py            # baut alles nach parts/rueckwand/out/
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from vtc import *

R = S('rueckwand'); T = R['dicke']; Y0 = R['y_innen']
OUT = part_dir('rueckwand') / 'out'
STUFE_INNEN = {(250.5, 478.404), (103.5, 478.404)}     # einspringende Ecken der Fensterstufe bleiben scharf (wie Modell)

def platte(x0, x1, z0, z1, top_hat=True):
    """Rechteckiger Ausschnitt der Rückwand (Welt X/Z) mit allen darin liegenden Bohrungen und dem Fenster."""
    p = prism([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 'xz', Y0, T)
    p = cut(p, prism([tuple(q) for q in R['fenster']['punkte']], 'xz', Y0 - 0.1, T + 0.2))
    p = fillet_parallel_edges(p, R['ecken_r'], [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], axis='y')
    p = fillet_parallel_edges(p, R['fenster']['r'], [tuple(q) for q in R['fenster']['punkte'] if tuple(q) not in STUFE_INNEN], axis='y')
    for spec in (R['m5'], R['fanny_pack_m3']):
        for x, z in spec['punkte']:
            if x0 + spec['d'] < x < x1 - spec['d'] and z0 + spec['d'] < z < z1 - spec['d']:
                if not top_hat and z > S('rahmen.aussen.z')[1]: continue
                p = cut(p, cyl((x, Y0 - 0.1, z), (0, 1, 0), spec['d'] / 2, T + 0.2))
    return fix(p)

def drucklage(s):
    """Platte flach legen (Y -> Z) und in den Ursprung schieben."""
    return to_origin(rot(s, (0, 0, 0), (1, 0, 0), -90))

VARIANTEN = {
    # Name: (x0, x1, z0, z1, mit Top Hat)
    'Rueckwand_Alu_3mm':              (*R['kontur']['x'], *R['kontur']['z'], True),
    'Rueckwand_Test_ohneTopHat':      (67.0, 287.0, 380.0, S('rahmen.aussen.z')[1], False),
}

def bauen():
    erg = {}
    for n, (x0, x1, z0, z1, th) in VARIANTEN.items():
        s = platte(x0, x1, z0, z1, th)
        assert valid(s), n
        write_step(OUT / f'{n}_welt.step', [(n.replace('_', ' '), s, (150, 155, 162))])
        if n.startswith('Rueckwand_Test'):
            d = drucklage(s); write_step(OUT / f'{n}_drucklage.step', [(n, d)]); write_stl(OUT / f'{n}.stl', d)
        erg[n] = (round(volume(s), 1), [round(v, 2) for v in bbox(s)])
        print(f'{n:32s} V={erg[n][0]:>10} mm³  bbox={erg[n][1]}')
    return erg

if __name__ == '__main__':
    bauen()
