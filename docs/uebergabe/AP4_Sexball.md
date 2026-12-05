> Stand Repo (05.12.2026): Arbeitsablauf, Ordner und Regeln stehen in CLAUDE.md. Pfadangaben „Voron 2.4/…“ beziehen sich auf den alten Mac-Ordner (Archiv, SolidCraft-Modell); das zugehörige Teil liegt jetzt unter parts/<teil>/ im Repo.

# Übergabe AP4 – Tool-Offset-Kalibrierung (Sexball)

Vorher lesen: 00_Projektuebersicht_und_Regeln.md, claude/voron/sexball-probe-befunde.md

## Ziel
Vollautomatische Kalibrierung der Tool-Offsets (X/Y/Z) ohne manuelles Eingreifen. Möglichst wenig Druckfläche verlieren.

## Stand (eingebaut 01.12., Komp 2350 / Occ 2351 „Sexball Probe vorn links“)
- **Lage:** vorn links auf dem Bett, Kugelmitte X 28,5 / Y 6,5, Kugel oben ca. Z 45,3.
- **Gehäuse:** LDO SexBall Probe Block, Buchse 5×8×10, Stift M5×30, Kugel 12 mm.
- **Halter:**
  - Sockel fest an der MIC6-Stirnseite (2× M3×16 ISO 7380 in Gewinde M3 bei X 19/33, Z −7,0, Tiefe ≥ 8).
  - Träger abnehmbar (2 Stifte 4×10, 2 Magnetpaare 6×3).
- **Sperrzone bei montiertem Träger:** Düse Z 0,2 → X ≤ 79, Y ≤ 51. Frei ab Z ca. 45. Slicer und Bed-Mesh sperren: X 0…80 / Y 0…51.
- **Warum nicht hinten:**
  - Düse erreicht hinten nur Y 347,35, die Platte endet bei 354,5. Neben dem Bett gibt es keinen erreichbaren Platz.
  - Riemen und X-Profil (Düse + 28 mm) überstreichen Y ≥ 28. Eine ~45 mm hohe Probe hinten auf dem Bett würde getroffen.
- **Tim** hält hinten neben dem Bett für sinnvoller. Er hat die Endstellungen hinten und vorn geprüft (Kopien inzwischen gelöscht), Entscheidung offen.

## Offene Aufgaben
1. Mit AP1 klären, ob Rear-P-Stationen genug Y-Weg bringen (nötig: Düse ≥ ca. Bettkante + 18 mm).
   - Wenn ja: Probe hinter das Bett auf den Bettträger-Überstand (2020, X 92…112 / 242…262, Y bis 452) setzen, z. B. SexBolt 2020 Top Mount.
   - Wenn nein: vorn links lassen, oder eine flache Probe (≤ 24 mm) für hinten entwerfen.
2. Den LDO-Bausatz prüfen: Schaltertyp, Öffner/Schließer, tatsächliche Stift-/Kugelhöhe. Danach das Modell (vereinfacht) korrigieren.
3. Klipper-Werte an AP6 liefern: tools_calibrate (spread, lower_z, Startposition), Anfahrweg ohne Eckbereiche, bed_mesh faulty_region.

## Dateien
04_Sexball_Probe/: Sexball_Montage.step (Welt), Traeger/Sockel Druck-STL und Drucklage-STEP, LDO_SexBall_Probe_Block.stl, Sperrzone- und Modellbild.

Skripte: c6/probe.py, export_probe.py, excl2.py (Sperrzone, Minkowski mit Kopf-Punktwolke), xreach*.py.

## Schnittstellen
- AP1: Y-Weg.
- AP3: Düsen- und Kopfgeometrie.
- AP6: Konfiguration.
