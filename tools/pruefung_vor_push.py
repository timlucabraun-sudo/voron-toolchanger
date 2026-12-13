#!/usr/bin/env python3
"""Gesamtprüfung vor jedem Push (Tim 13.12.2026).

Läuft als git pre-push-Hook (tools/githooks/pre-push). Ablauf:
1. Nur wenn die zu pushenden Commits Dateien unter parts/, interfaces/, assembly/, vendor/ oder vtc/ ändern.
2. `python assembly/build.py` (alle Teile, ~2 min).
3. Vergleich der KOLLISION-Zeilen mit assembly/kollisionen_bekannt.txt.
   Neue Kollision -> Push abgebrochen (Umgehen nur bewusst: git push --no-verify).
Der Bericht landet in .git/pruefbericht_vor_push.md; assembly/out/pruefbericht.md bleibt unverändert (Arbeitsbaum sauber).
"""
import sys, subprocess, pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parents[1]
RELEVANT = ('parts/', 'interfaces/', 'assembly/', 'vendor/', 'vtc/')
BEKANNT = ROOT / 'assembly' / 'kollisionen_bekannt.txt'
BERICHT = ROOT / 'assembly' / 'out' / 'pruefbericht.md'
NULL = '0' * 40


def git(*a):
    return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True).stdout


def geaenderte_dateien(stdin_text):
    files = set()
    for line in stdin_text.splitlines():
        p = line.split()
        if len(p) != 4 or p[1] == NULL:      # Löschen eines Branches
            continue
        lokal, remote = p[1], p[3]
        rng = [lokal, '--not', '--remotes'] if remote == NULL else [f'{remote}..{lokal}']
        for c in git('rev-list', *rng).split():
            files.update(git('diff-tree', '--no-commit-id', '--name-only', '-r', c).split('\n'))
    return {f for f in files if f}


def schluessel(zeile):
    z = [s.strip() for s in zeile.strip().strip('|').split('|')]
    return ' | '.join(z[1:5])                 # Teil A | Körper A | Teil B | Körper B


def bekannte():
    if not BEKANNT.exists():
        return set()
    return {l.strip() for l in BEKANNT.read_text().splitlines() if l.strip() and not l.startswith('#')}


def main():
    stdin_text = sys.stdin.read() if len(sys.argv) < 2 or sys.argv[1] != '--immer' else ''
    if stdin_text:
        files = geaenderte_dateien(stdin_text)
        rel = sorted(f for f in files if f.startswith(RELEVANT))
        if not rel:
            print('Gesamtprüfung: keine CAD-relevanten Änderungen im Push, übersprungen.')
            return 0
        print(f'Gesamtprüfung: {len(rel)} relevante Datei(en) im Push, assembly/build.py läuft (~2 min) …', flush=True)
    sicher = BERICHT.read_bytes() if BERICHT.exists() else None
    py = ROOT / '.venv' / 'bin' / 'python'
    r = subprocess.run([str(py if py.exists() else sys.executable), 'assembly/build.py'], cwd=ROOT,
                       capture_output=True, text=True)
    # build.py: 0 = keine Kollision, 1 = Kollisionen (Bericht neu geschrieben); alles andere / Traceback = Absturz
    neu_geschrieben = BERICHT.exists() and BERICHT.read_bytes() != sicher
    if r.returncode not in (0, 1) or 'Traceback' in r.stderr or not neu_geschrieben:
        if sicher is not None:
            BERICHT.write_bytes(sicher)
        print(r.stdout[-2000:], r.stderr[-2000:], sep='\n')
        print('Gesamtprüfung: assembly/build.py ist abgebrochen -> Push gestoppt (Umgehen: git push --no-verify).')
        return 1
    text = BERICHT.read_text()
    shutil.copy(BERICHT, ROOT / '.git' / 'pruefbericht_vor_push.md')
    if sicher is not None:
        BERICHT.write_bytes(sicher)
    gefunden = {schluessel(l): l for l in text.splitlines() if l.startswith('| KOLLISION')}
    alt = bekannte()
    neu = [gefunden[k] for k in gefunden if k not in alt]
    weg = sorted(alt - set(gefunden))
    print(f'Gesamtprüfung: {len(gefunden)} Kollision(en), davon bekannt {len(gefunden) - len(neu)}, neu {len(neu)}.')
    for k in weg:
        print(f'  behoben (aus assembly/kollisionen_bekannt.txt streichen): {k}')
    if neu:
        print('NEUE KOLLISIONEN:')
        for l in neu:
            print('  ' + l)
        print('Push gestoppt. Beheben, oder gewollte Berührung in part.yaml eintragen, oder (begründet) in '
              'assembly/kollisionen_bekannt.txt. Bericht: .git/pruefbericht_vor_push.md')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
