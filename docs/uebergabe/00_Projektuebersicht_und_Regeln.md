> Stand Repo (05.12.2026): Arbeitsablauf, Ordner und Regeln stehen in CLAUDE.md. Pfadangaben „Voron 2.4/…“ beziehen sich auf den alten Mac-Ordner (Archiv, SolidCraft-Modell); das zugehörige Teil liegt jetzt unter parts/<teil>/ im Repo.

# Voron 2.4 350 Toolchanger – Projektübersicht und gemeinsame Regeln (Stand 05.12.2026)

## Projekt
Tims Voron 2.4 (350, 550-mm-Vertikale) wird zum Toolchanger umgebaut:
- StealthChanger mit LDO-CNC-Shuttle, 5 Werkzeuge A4T mit Revo, WW-G2 (Crossbow-Cutter optional, vorerst ohne – Tim 06.12.).
- Monolith AWD Gantry.
- Eigene einteilige Dockleiste vorn (Biegeblech + Druck-Pads, Magnete, Zentrierstifte, H2D Flow Blocker).
- Sexball-Probe für die Tool-Offsets.
- Gehäuse für 90 °C Kammer.

## Arbeitspakete (je ein Agent)
| AP | Thema | Übergabe |
|---|---|---|
| 1 | Kinematik / Monolith AWD / Reichweite | AP1_Kinematik_Monolith.md |
| 2 | Dockleiste / Docks / Fertigung | AP2_Dockleiste.md |
| 3 | Werkzeugkopf A4T (T0…T4) | AP3_Werkzeug_A4T.md |
| 4 | Offset-Kalibrierung Sexball | AP4_Sexball.md |
| 5 | Gehäuse / Rückwand / Tür | AP5_Gehaeuse.md |
| 6 | Klipper / Elektronik / Verkabelung | AP6_Klipper_Elektronik.md |

## Arbeitsweise mit Tim
- Antworten auf Deutsch, kurz, präzise, sachlich. Keine Höflichkeitsfloskeln, keine Empathie.
- Arbeiten selbständig im Hintergrund, kein Dauerreporting.
- Im Modell Schrauben als ISO 7380 (BHCS) darstellen.
- Magnete SH-Grade (90-°C-Kammer), tragende Druckteile PC-CF/PA-CF.
- Dateien im Nutzerordner nicht ohne Freigabe löschen. Löschrecht muss pro Sitzung angefragt werden.
- Ergebnisse als Befund-Doc im claude.ai-Projekt „3D Print“ ablegen, Ordner claude/voron/.

## Ordner auf dem Mac
Basis: /Users/tim/Documents/3D Print/Voron 2.4/
- 00_Modell/Voron_2.4r2_350.sc – Hauptmodell (SolidCraft), Dockstellung.
- (Stellungs-Kopien gelöscht 05.12.; Stellungen bei Bedarf in einer Kopie über die Gelenke fahren.)
- 01_Kinematik_Monolith/ – Monolith-Stationen, Riemen, Kinematik-STEP.
- 02_Dockleiste/ – Bestellung_RevC, Druckteile, Montage, Archiv Rev A/B.
- 03_Werkzeug_A4T/ – CAD (Toolchanger_T0_A4T_v2, Cowling Remix Rev C, Lüfter), Druckteile, A4T-STLs_Original.
- 04_Sexball_Probe/
- 05_Gehaeuse_Rueckwand/ – Gehäuse Konzept A, Fanny Pack/Umbilical.
- 06_Bett/
- 10_Uebergabe/ – diese Protokolle, Skripte_Claude_2026-12-05.tgz.
- 90_Backups/ – vor_Monolith, vor_DockRevC, vor_Sexball.
- 99_Archiv/ – alte Dock-Konzepte (28.11.), alte Renderings.

## Hauptmodell: Regeln für parallele Agenten
- Das .sc wird als Ganzes gespeichert (ca. 120 MB) und kann nicht zusammengeführt werden. Es darf immer nur ein Agent gleichzeitig darin schreiben.
- Eigene Teile in einem separaten Skript bzw. STEP entwickeln. Erst zur Integration ins Hauptmodell gehen.
- Vor jeder Integration ein Backup anlegen: 90_Backups/Voron_2.4r2_350_backup_vor_<Thema>.sc.
- Nach der Integration Kollisionsprüfung (inspect.interference) mit den Nachbarteilen, dann speichern.
- Nur gewollte Pressungen und Gewinde dürfen übrig bleiben. Die bekannte Paarung Magnet Sheet ↔ MIC6 Plate ist ein Altfehler.
- Gantry-Stellung im Hauptmodell nicht verändern (Dockstellung). Bewegte Stellungen nur in Kopien.

## SolidCraft (MCP) – Erfahrungen
- Die App muss laufen. Ohne App startet der MCP-Server headless ohne Zugriff.
- Erlaubte Pfade: nur der Ordner der in dieser Sitzung geöffneten Konstruktion (00_Modell/ und Unterordner) und der Recovery-Ordner.
  - Exporte und Screenshots daher nach 00_Modell/_export/ schreiben, oder den Server mit --allow-path "/Users/tim/Documents/3D Print/Voron 2.4" starten.
  - Das Modell zuerst in der App öffnen.
- Aufrufe brechen nach ca. 140 s ab, laufen aber weiter. Status mit running/pending prüfen, nicht doppelt senden.
  - Große Löschungen dauern bis ca. 15 min.
- STEP einfügen:
  - Zielkomponente aktivieren (component.activate), dann file.insert_step {path, flatten:true, name}, dann occurrence.ground.
  - Eingefügte STEPs sind eingebettet, nicht verlinkt.
- Bewegungen laufen über Gelenke: „Z Gantry“ (Slider, 300 = Dockstellung), „Y Achse“ (−150 = Dock), „X Achse“ (0 = Mitte). joint.drive {joint, value}, Grenzen mit joint.limits.
  - occurrence.move wird durch die Gelenke zurückgesetzt.
- Große Antworten (component.list, measure names_only, list_commands) werden in Dateien ausgelagert. Mit grep/python auswerten.
- device_commit_files: Beim Überschreiben eines gleichen Staging-Pfads wurde einmal eine alte Version geschrieben.
  - Immer neue Dateinamen unter /mnt/user-data/outputs verwenden und die sha256 auf dem Gerät prüfen.
- Skripte (OCP/OpenCascade, Hilfsfunktionen geo.py / alu.py / fasteners.py) liegen in 10_Uebergabe/Skripte_Claude_2026-12-05.tgz.
  - c1 Dockleiste, c3/c4 Monolith, c5 Werkzeugteile, c6 Sexball/Reichweite, encl Gehäuse.
  - Pfade in den Skripten zeigen auf /home/claude/... und müssen angepasst werden.

## Koordinaten (Welt, Modell)
- Flex-Sheet-Oberkante Z −0,086 (≈ Bett Z 0). MIC6-Platte X/Y −0,5…354,5, Z −10,06…−2,3. Heizmatte 4…350.
- Rahmen X −78…432, Y −38…472, Z −58,1…491,9 (Top-Hat-Erweiterung bis 691,9). Frontebene Y −38.
- Dockstellung: Düse T0 bei X 177 / Y 22,8 / Z 338,8, X-Profil Y 73…93. Werkzeug lokal → Welt (0, −150, 300).
- Werkzeugplätze (Düsen-X) 21 / 99 / 177 / 255 / 333.
- Düsen-Reichweite (harte Anschläge):
  - Y −3,75…347,35, X −0,9…354,8.
  - Vorne für Y < 39 nur X ≥ 20,5 bzw. ≤ 333,5 (Kopf ↔ AWD-Frontstation).

## Projekt-Docs (claude.ai „3D Print“, Ordner claude/voron/)
monolith-awd-befunde.md, dock-t0-befunde.md, sexball-probe-befunde.md, gehaeuse-konzept-a.md, uebergabe/*.md.
