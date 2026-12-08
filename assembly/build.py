"""Gesamtmontage und Kollisionsprüfung.

Lädt das Referenzmodell (vendor/referenzmodell/*.step, Export des SolidCraft-Hauptmodells) und alle Bauteile aus
parts/*/part.yaml (Einträge `montage`). Körper des Referenzmodells, die ein Bauteil ersetzt (`referenz_ersetzt`,
Namensmuster mit *), werden ausgeblendet. Dann wird jedes Bauteil gegen alles andere geprüft.

  python assembly/build.py                 # alle Teile
  python assembly/build.py sexball         # nur diese Teile prüfen (gegen alles)
  python assembly/build.py --step          # zusätzlich assembly/out/Montage_Bauteile.step schreiben

Ergebnis: assembly/out/pruefbericht.md (+ Rückgabecode 1 bei unerlaubten Kollisionen).
Die Prüfung gilt für die Stellung im Referenzmodell (Dockstellung). Bewegte Stellungen: SolidCraft-Gelenke
"Z Gantry"/"Y Achse"/"X Achse" in einer Kopie fahren (siehe CLAUDE.md).
"""
import sys, re, pathlib, fnmatch, json, time, pickle
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import yaml
from vtc import *

TOL = 0.01                 # mm³ – kleinere Schnittmengen gelten als Berührung
DECKUNG = 0.9              # Anteil Überdeckung, ab dem ein Referenzkörper als ersetzt gilt (ohne Namen)
OUT = ROOT / 'assembly' / 'out'; CACHE = ROOT / 'assembly' / 'cache'

def referenz():
    refs = sorted((ROOT / 'vendor' / 'referenzmodell').glob('*.step'))
    if not refs: raise SystemExit('vendor/referenzmodell/*.step fehlt')
    src = refs[-1]; CACHE.mkdir(parents=True, exist_ok=True)
    cfile = CACHE / (src.stem + '.pkl')
    if cfile.exists() and cfile.stat().st_mtime > src.stat().st_mtime:
        names, bdir = pickle.load(open(cfile, 'rb'))
        return src.name, [(n, read_brep(CACHE / b)) for n, b in zip(names, bdir)]
    t = time.time(); print(f'Lese {src.name} (einmalig, danach Cache) …', flush=True)
    items = [(n, s) for n, s in read_step_named(src) if solids(s)]
    names, bfiles = [], []
    for i, (n, s) in enumerate(items):
        b = f'{src.stem}_{i:05d}.brep'; write_brep(CACHE / b, s); names.append(n); bfiles.append(b)
    pickle.dump((names, bfiles), open(cfile, 'wb')); print(f'  {len(items)} Körper, {time.time()-t:.0f} s')
    return src.name, items

def ausblenden(ref):
    """Fehlerhafte Referenzkörper ohne eindeutigen Namen ausblenden (assembly/ausgeblendet.yaml): je Eintrag Name, Volumen und
    Hüllquader eines Volumenkörpers oder eines ganzen zusammengesetzten Körpers (COMPOUND, Summe/Hüllquader aller Volumenkörper).
    Sonst werden COMPOUND in Volumenkörper zerlegt, nur die passenden entfallen."""
    f = ROOT / 'assembly' / 'ausgeblendet.yaml'
    regeln = (yaml.safe_load(f.read_text(encoding='utf-8')) or []) if f.exists() else []
    if not regeln: return ref, 0
    from OCP.TopoDS import TopoDS_Compound
    from OCP.BRep import BRep_Builder
    def passt(n, s, r):
        return match(n, r['name']) and abs(volume(s) - r['volumen']) <= r.get('tol_volumen', 0.05) and \
            all(abs(a - b) <= r.get('tol_bbox', 0.02) for a, b in zip(bbox(s), r['bbox']))
    out = []; weg = 0
    for n, s in ref:
        sl = solids(s)
        if len(sl) > 1 and any(passt(n, s, r) for r in regeln): weg += len(sl); continue   # ganzer zusammengesetzter Körper
        rest = [x for x in sl if not any(passt(n, x, r) for r in regeln)]
        if len(rest) == len(sl): out.append((n, s)); continue
        weg += len(sl) - len(rest)
        if not rest: continue
        c = TopoDS_Compound(); b = BRep_Builder(); b.MakeCompound(c)
        for x in rest: b.Add(c, x)
        out.append((n, c))
    return out, weg

def bauteile():
    out = []
    for py in sorted((ROOT / 'parts').glob('*/part.yaml')):
        meta = yaml.safe_load(py.read_text(encoding='utf-8')); meta['_dir'] = py.parent
        out.append(meta)
    return out

def match(name, pats):
    if isinstance(pats, str): pats = [pats]
    base = re.sub(r':\d+$', '', name)          # Instanz-Suffix ':1' aus dem Referenzmodell ignorieren
    return any(fnmatch.fnmatchcase(name, p) or fnmatch.fnmatchcase(base, p) for p in pats)

def bb_overlap(a, b, m=0.05):
    return all(a[i] <= b[i + 3] + m and b[i] <= a[i + 3] + m for i in range(3))

def main(args):
    nur = [a for a in args if not a.startswith('--')]
    refname, ref = referenz()
    ref, n_aus = ausblenden(ref)
    teile = bauteile(); ersetzt = [p for t in teile for p in t.get('referenz_ersetzt', [])]
    erlaubt = [tuple(e) for t in teile for e in t.get('erlaubte_beruehrung', [])]
    erlaubt += [tuple(e) for e in yaml.safe_load((ROOT / 'assembly' / 'erlaubt.yaml').read_text(encoding='utf-8')) or []]
    ref = [(n, s) for n, s in ref if not match(n, ersetzt)]
    welt = [('REF', n, s, bbox(s, tight=False)) for n, s in ref]
    pruef = []
    for t in teile:
        for m in t.get('montage', []):
            f = m if isinstance(m, str) else m['datei']; d = (0, 0, 0) if isinstance(m, str) else tuple(m.get('verschiebung', (0, 0, 0)))
            p = t['_dir'] / f
            if not p.exists(): print(f'FEHLT: {p} (erst parts/{t["name"]}/build.py laufen lassen?)'); continue
            for n, s in read_step_named(p):
                if not solids(s): continue
                s = mv(s, d) if any(d) else s
                e = (t['name'], n, s, bbox(s, tight=False)); welt.append(e)
                if not nur or t['name'] in nur: pruef.append(e)
    befunde = []; ersetzt_auto = []; t0 = time.time(); seen = set()
    # Referenzkörper, die ein Bauteilkörper genau wiedergeben (gleiches Volumen und gleicher Hüllquader: dasselbe Bauteil im Hauptmodell,
    # auch wenn der STEP-Export mehrere Bauteilkörper zu einem namenlosen COMPOUND zusammenfasst), entfallen. Ohne Boolesche Operation,
    # weil der Schnitt deckungsgleicher Körper unzuverlässig ist.
    from OCP.TopoDS import TopoDS_Compound
    from OCP.BRep import BRep_Builder
    sig = [(tn, n, s, volume(s), bbox(s)) for tn, n, s, b in welt if tn != 'REF']
    def gleich(x):
        """Bauteilkörper, den der Referenz-Volumenkörper x wiedergibt: genau gleich (Volumen, Hüllquader) oder zu ≥ DECKUNG
        von ihm überdeckt (älterer Stand desselben Körpers im Hauptmodell)."""
        v, bb = volume(x), bbox(x)
        for tn, n, s, v2, bb2 in sig:
            if abs(v - v2) <= max(0.05, 1e-3 * v2) and all(abs(p - q) <= 0.05 for p, q in zip(bb, bb2)): return tn, n
        for tn, n, s, v2, bb2 in sig:
            if bb_overlap(bb, bb2, 0) and volume(common(s, x)) >= DECKUNG * v: return tn, n
        # Rückfall: Der Schnitt fast deckungsgleicher Körper schlägt in OCC manchmal fehl (Ergebnis 0). Gleicher Hüllquader (±0,1)
        # und Volumen ±2 % = älterer Stand desselben Körpers (z. B. Cowling mit geänderten Bohrungen).
        for tn, n, s, v2, bb2 in sig:
            if abs(v - v2) <= 0.02 * v2 and all(abs(p - q) <= 0.1 for p, q in zip(bb, bb2)): return tn, n
        return None
    neu = []
    for e in welt:
        if e[0] != 'REF': neu.append(e); continue
        rest = []
        for x in solids(e[2]):
            g = gleich(x)
            if g: ersetzt_auto.append((g[0], g[1], e[1], volume(x)))
            else: rest.append(x)
        if len(rest) == len(solids(e[2])): neu.append(e); continue
        if not rest: continue
        c = TopoDS_Compound(); bld = BRep_Builder(); bld.MakeCompound(c)
        for x in rest: bld.Add(c, x)
        neu.append(('REF', e[1], c, bbox(c, tight=False)))
    welt = neu
    for (tn, n, s, b) in pruef:
        for (tn2, n2, s2, b2) in welt:
            if s2 is s or not bb_overlap(b, b2): continue
            key = tuple(sorted([(tn, n, id(s)), (tn2, n2, id(s2))]))   # je Körper, nicht je Name (namenlose COMPOUND/SOLID)
            if key in seen: continue
            seen.add(key)
            v = volume(common(s, s2))
            if v > TOL:
                if tn2 == 'REF' and v >= DECKUNG * min(volume(s), volume(s2)):
                    continue   # Bauteilkörper liegt fast ganz in einem Referenzkörper derselben Lage (Teilkopie)
                ok = any((match(n, a) and match(n2, c)) or (match(n2, a) and match(n, c)) for a, c in erlaubt)
                befunde.append((ok, tn, n, tn2, n2, v))
    OUT.mkdir(parents=True, exist_ok=True)
    fehler = [b for b in befunde if not b[0]]
    L = [f'# Prüfbericht Montage ({time.strftime("%Y-%m-%d %H:%M")})', '', f'- Referenz: `{refname}` ({len(ref)} Körper nach Ausblendung)',
         f'- Geprüfte Bauteilkörper: {len(pruef)} ({", ".join(sorted({p[0] for p in pruef}))}), Paare mit Hüllquader-Überlapp: {len(seen)}',
         f'- Unerlaubte Kollisionen: **{len(fehler)}**, gewollte Berührungen: {len(befunde) - len(fehler)}', f'- Automatisch ausgeblendet (gleich oder zu ≥ {DECKUNG:.0%} überdeckt, je Volumenkörper): {len(ersetzt_auto)} Referenzkörper', f'- Ausgeblendet laut assembly/ausgeblendet.yaml: {n_aus} Volumenkörper', f'- Rechenzeit {time.time()-t0:.0f} s', '']
    if befunde:
        L += ['| Status | Teil A | Körper A | Teil B | Körper B | Schnittvolumen mm³ |', '|---|---|---|---|---|---|']
        for ok, tn, n, tn2, n2, v in sorted(befunde, key=lambda x: (x[0], -x[5])):
            L.append(f'| {"ok (erlaubt)" if ok else "KOLLISION"} | {tn} | {n} | {tn2} | {n2} | {v:.2f} |')
    if ersetzt_auto:
        L += ['', '## Ersetzte Referenzkörper (deckungsgleich)', '', '| Teil | Körper | Referenzkörper | Volumen mm³ |', '|---|---|---|---|']
        L += [f'| {tn} | {n} | {n2} | {v:.1f} |' for tn, n, n2, v in ersetzt_auto]
    (OUT / 'pruefbericht.md').write_text('\n'.join(L) + '\n', encoding='utf-8'); print('\n'.join(L))
    if '--step' in args:
        write_step(OUT / 'Montage_Bauteile.step', [(f'{tn}: {n}', s) for tn, n, s, b in welt if tn != 'REF'])
    return 1 if fehler else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
