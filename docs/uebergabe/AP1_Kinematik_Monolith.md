> Stand Repo (05.12.2026): Arbeitsablauf, Ordner und Regeln stehen in CLAUDE.md. Pfadangaben „Voron 2.4/…“ beziehen sich auf den alten Mac-Ordner (Archiv, SolidCraft-Modell); das zugehörige Teil liegt jetzt unter parts/<teil>/ im Repo.

# Übergabe AP1 – Kinematik / Monolith AWD / Reichweite

Vorher lesen: 00_Projektuebersicht_und_Regeln.md, Projekt-Doc claude/voron/monolith-awd-befunde.md

## Ziel
Monolith AWD Gantry (LDO-Kit V2, 9 mm, vorn und hinten NP, Hybrid-Z-Joints) funktionsfähig mit dem LDO-CNC-Shuttle. Bewegungsbereich klären und maximieren.

## Stand
- Monolith im Hauptmodell eingebaut. Gantry-Komponente 829 (Occ 830), X Axis 897 (Occ 898).
  - Stationen: Occ 2300/2303 vorn, 2306/2309 hinten.
  - XY-Joints 2294/2297, Z-Joints 2312…2321, Riemen 2324 (starrer Körper, läuft in Y nicht mit).
- Y-Schienen MGN9 an den Innenseiten der Y-Profile. NP-Z-Riemen ±6 mm versetzt.
- Reichweite (gemessen 01.12.):
  - Gantry-Gesamtweg Y 351,1 mm, entspricht der Monolith-FAQ (V2 AWD NP „+1 mm“).
  - Düse Y −3,75…347,35: die hinteren 7 mm der Platte sind nicht erreichbar. X −0,9…354,8.
  - Vordere Ecken: für Y < 39 nur X ≥ 20,5 / ≤ 333,5.
- Stellungs-Kopien (hinten/vorn links unten) wurden geprüft und gelöscht; bei Bedarf neu über joint.drive erzeugen.

## Offene Aufgaben (Priorität)
1. KONFLIKT Shuttle ↔ Riemen: Die Monolith-Riemen schneiden den Shuttle Keeper (ca. 210 mm³ je Riemen) und die Shuttle-Body-Kanten (ca. 0,5 mm).
   - Lösung suchen: Monolith-Riemenklemme / belt_lock in Shuttle-Version, oder angepasster Keeper.
   - Ins Modell übernehmen und prüfen.
2. Rear-P-Stationen (Protruding) statt NP prüfen.
   - Wie viel Y-Weg nach hinten bringen sie?
   - Kollision mit Alu-Rückwand (Y ab 472), Fanny Pack, Gehäuse?
   - Ziel: Düse hinter das Bett, damit die Sexball dort Platz hätte (Schnittstelle AP4).
3. Alternativ prüfen: Bett in Y verschieben (Bettträger 2020 bei X 92…112 / 242…262).
   - Modell-Inkonsistenz: Die Plattenbohrungen (6,5 | 102 / 252) passen nicht zu den Trägern.
4. Riemen als bewegliche Segmente modellieren (optional).
5. Klipper-Grenzen an AP6 liefern:
   - position_min/max X/Y mit Abstand zu den harten Anschlägen.
   - Liste der verbotenen Eckbereiche vorn.

## Hinweise
- Abbildung des 250er-Monolith-CADs auf 350: Welt = (177 + x ± 50, 217 + y ± 50, 378 + z). XY-Joints: Y-Versatz +59,5.
- Werkzeuge für die Reichweite: c6/reach*.py, xreach2/3.py (Projektion entlang X, Rasterung).
  - Exporte der beweglichen Teile per file.export_step.
- AWD-Frontmotoren liegen unter dem oberen Frontholm. Die Dockleiste (AP2) ist darauf abgestimmt (Steg X −9…363).
- Zukauf offen: 4× NEMA17 mit S45R-Langwelle, 9-mm-Riemen, NP-Spacer drucken, MGN9H.

## Schnittstellen
- AP2: Jede Änderung an den vorderen Stationen kann Grundriss und Dockleiste berühren.
- AP4: Y-Weg nach hinten entscheidet über den Sexball-Platz.
- AP5: Rear-P ragt eventuell über die Rahmenebene in Rückwand und Gehäuse.
- AP6: Bewegungsgrenzen.
