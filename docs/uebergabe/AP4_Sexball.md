> Stand Repo (05.12.2026): Arbeitsablauf, Ordner und Regeln stehen in CLAUDE.md. Pfadangaben „Voron 2.4/…“ beziehen sich auf den alten Mac-Ordner (Archiv, SolidCraft-Modell); das zugehörige Teil liegt jetzt unter parts/<teil>/ im Repo.

# Übergabe AP4 – Tool-Offset-Kalibrierung (Sexball)

Vorher lesen: 00_Projektuebersicht_und_Regeln.md, claude/voron/sexball-probe-befunde.md

## Ziel
Vollautomatische Kalibrierung der Tool-Offsets (X/Y/Z) ohne manuelles Eingreifen. Möglichst wenig Druckfläche verlieren.

## Stand Rev B (06.12.2026, Tim: „muss hinten sein, dann Druckbett verschieben“)
- **Lage:** hinten links hinter dem Bett. Kugelmitte X 71,5 / Y 338, Kugel oben Z 1,5 (schnittstellen sexball.*).
- **Bett:** 24,5 mm nach vorn (bett.versatz_y): MIC6 Y −25…330, Heizmatte −20,5…325,5. Kugel 2,0 mm hinter der Plattenkante.
- **Block:** LDO SexBall Probe Block um 180° gedreht (Rippen-/Schraubenseite zum Bett), hängt hinter/unter der Plattenkante, Z −43,3…−18,8 (8,7 mm unter der Platte).
- **Halter (ein Druckteil, PC-CF):** Wand hinter dem Block (2× M3x25 ISO 7380 in Einsätze M3x4), Flansch auf dem linken Bettträger (2× M5x10 ISO 7380 in Nutensteine), Seitenrippe an der Trägerseite (1× M5x10). Fest, nicht abnehmbar.
- **Freiraum:** Tiefster Kopfteil hinter der Düse liegt 2,4 mm über der Spitze (Werkzeug Rev E), bei erster Schicht Z 0,2 also Z 2,6 > Kugel 1,5. Riemen/X-Profil Düse + 28,2, Monolith-Stationen hinten Düse + 20,7. **Keine Sperrzone.**
- **Druckbereich:** Y −2…329,5 (Flex Sheet) statt −0,5…345.
- **Hauptmodell:** „Sexball Probe hinten Rev B (AP4)“, Bett verschoben (Backup 90_Backups/…_2026-12-06_1600_vor_AP4_Bettversatz.sc). Gesamtprüfung: sexball ohne Kollision.
- **Rev A (vorn links, Sockel an der MIC6-Stirnseite, Träger mit Magneten)** in der git-Historie bis e9578bb.

## Düsenreinigung (parts/duesenreinigung, Rev A, 13.12.)
- Silikon-Abstreifklinge 1,5 × 12 × 8 bei X 168 und Silikonbürste 50 × 10 × 10 bei X 180…230, beide quer bzw. längs zur Wischrichtung X, Mitte Y 338, Oberkante Z 1,5 (wie die Kugel, keine Sperrzone).
- Halter (PC-CF): Leiste X 161…262, Y 331,5…344,5 (1,5 hinter der Plattenkante), Oberkante Z −1 unter der Wischhöhe; Fuß auf dem rechten Bettträger mit 2× M5x10 ISO 7380 in Nutensteine.
- Ablauf je Werkzeugwechsel: Düse auf Y 338, Z ≈ 0,5, von X 160 nach X 235 über Klinge und Bürste, zurück. Zukauf: Silikonbürste und Silikonstreifen (hitzefest, 90 °C Kammer + Düse).

## Offene Aufgaben
1. Halter testdrucken (PETG), Sitz am Bettträger und Abstand Kugel–Plattenkante prüfen.
2. LDO-Bausatz prüfen: Schaltertyp, Öffner/Schließer, tatsächliche Stift-/Kugelhöhe. Danach Modell korrigieren (Kugel oben muss ≤ ca. 1,6 bleiben).
3. Klipper-Werte an AP6: tools_calibrate Start X 71,5 / Y 338 / Z ≈ 1,5 + Sicherheitsabstand, spread 7, lower_z ≤ 1,0 (Düse bleibt ≥ 0,5 über Bettniveau); Druckbereich Y −2…329,5; keine faulty_region.
4. AP1: Plattenbohrungen/Bettbefestigung für den Versatz −24,5.
5. Düsenreinigung: Bürste/Klinge beschaffen (Maße ggf. in schnittstellen duesenreinigung.* anpassen), Halter testdrucken, Klipper-Makro an AP6.

## Dateien
parts/sexball/out: Sexball_Montage_welt.step, Sexball_Halter.stl, Sexball_Halter_drucklage.step. Alter Stand (vorn) im Archiv 04_Sexball_Probe/.

Skripte: c6/probe.py, export_probe.py, excl2.py (Sperrzone, Minkowski mit Kopf-Punktwolke), xreach*.py.

## Schnittstellen
- AP1: Y-Weg.
- AP3: Düsen- und Kopfgeometrie.
- AP6: Konfiguration.
