# Voron 2.4 350 Toolchanger – Regeln für alle Agenten

## Projekt in einem Satz
Voron 2.4 (350, 550-mm-Vertikale) wird zum Toolchanger: StealthChanger mit LDO-CNC-Shuttle, 5× A4T mit Revo/WW-G2,
Monolith AWD Gantry, eigene Dockleiste vorn (Biegeblech + Druck-Pads + H2D-Flow-Blocker), Sexball für die Offsets,
Gehäuse für 90 °C Kammer. Eigentümer: Tim.

## Mit Tim kommunizieren
- Deutsch, kurz, präzise, sachlich. Keine Höflichkeitsfloskeln, keine Empathie.
- Selbständig arbeiten, nicht jeden Schritt melden. Am Ende: was ist fertig, wo liegt es, was ist offen.
- Nichts im Nutzerordner löschen ohne Rückfrage.

## Aufbau des Repos (einzige Quelle)
```
interfaces/schnittstellen.yaml   gemeinsame Maße aller Teile (Weltkoordinaten, mm)
vtc/                             CAD-Hilfsbibliothek (OCP): Grundkörper, Bool, STEP/STL-Export, S('pfad') liest die YAML
parts/<teil>/build.py            parametrisches Bauteil, liest nur aus schnittstellen.yaml, schreibt nach out/
parts/<teil>/part.yaml           Metadaten: AP, Rev, Montage-Dateien (Welt), Fertigungsdateien, ersetzte Referenzkörper, erlaubte Berührungen
parts/<teil>/released/           freigegebener Stand (nur bei Teilen, die noch nicht portiert sind)
parts/<teil>/src_legacy/         alter Quellstand (absolute Cloud-Pfade) – portieren, dann löschen
assembly/build.py                Gesamtmontage = Referenzmodell + alle Teile, Kollisionsprüfung -> assembly/out/pruefbericht.md
assembly/erlaubt.yaml            projektweite erlaubte Berührungen (mit Begründung)
vendor/referenzmodell/           STEP-Export des SolidCraft-Hauptmodells (Rahmen, Kinematik, Bett, Toolhead, Fremdteile)
vendor/                          weitere Fremd-CAD (Monolith, A4T-Original-STLs)
docs/uebergabe/                  Übergabeprotokolle je Arbeitspaket (AP1…AP6)
docs/aenderungen.md              Änderungsprotokoll (Schnittstellen, Revisionen)
```
Alter Mac-Ordner `~/Documents/3D Print/Voron 2.4/` = Archiv und SolidCraft-Hauptmodell (`00_Modell/Voron_2.4r2_350.sc`).

## Arbeitsablauf (Pflicht)
1. `source .venv/bin/activate` (Mac) – Python 3.12 mit cadquery-ocp, numpy, shapely, matplotlib, pyyaml, ezdxf.
2. Nur im eigenen Teil arbeiten (`parts/<dein teil>/`). Fremde Teile nicht ändern; Bedarf beim zuständigen AP anmelden (docs/aenderungen.md, Abschnitt „Anfragen“).
3. Maße, die ein anderes Teil berühren, gehören in `interfaces/schnittstellen.yaml`. Änderung dort = eigener Commit
   `schnittstellen: <was> (<AP>)` + Eintrag in docs/aenderungen.md. Danach alle Teile mit dieser Schnittstelle neu bauen.
4. Bauen: `python parts/<teil>/build.py`. Prüfen: `python assembly/build.py <teil>` → keine Zeile „KOLLISION“.
   Neue gewollte Pressung/Gewinde in `part.yaml: erlaubte_beruehrung` eintragen (mit Kommentar).
5. Commit klein und beschreibend: `<teil>: <was> (Rev X)`. Push nach `origin main`. Bei Konflikt: `git pull --rebase`.
   Vor jedem Push läuft automatisch die Gesamtprüfung (`tools/githooks/pre-push`, einmalig je Klon: `git config core.hooksPath tools/githooks`).
   Sie stoppt den Push bei Kollisionen, die nicht in `assembly/kollisionen_bekannt.txt` stehen; Bericht in `.git/pruefbericht_vor_push.md`.
6. Freigabe einer neuen Revision: `rev` in part.yaml erhöhen, git-Tag `<teil>-rev<X>`, Eintrag in docs/aenderungen.md.

## Konstruktionsregeln
- Koordinaten: Welt des Druckers (siehe schnittstellen.yaml). Flex-Sheet-Oberkante Z −0,086. Rahmenebene hinten Y 472, vorn Y −38.
- Werkzeug-Lokalkoordinaten → Welt in Dockstellung T0: (0, −150, +300). Werkzeugplätze X 21/99/177/255/333.
- Schrauben ISO 7380 (BHCS) im Modell, `vtc.bhcs()`. Gewindeeinsätze M3 Ø4. Nutensteine M5 für 2020 (Nut 6).
- Magnete SH-Grade (90 °C Kammer). Tragende Druckteile PC-CF/PA-CF, Testdrucke PETG.
- Alles an der Front/in den Ecken: Grundriss der Monolith-Frontstationen freihalten (Gantry fährt in Z über die volle Höhe).
- Düsen-Reichweite: X −0,9…354,8, Y −3,75…347,35; vorn (Y < 39) nur X ≥ 20,5 / ≤ 333,5. Riemen/X-Profil überstreichen Y ≥ Düse + 31,9 in Höhe Düse + 28,2.
- Druck auf Tims Bambu H2C: Bett links 325 × 320, rechts 305 × 320, Höhe 325.

## SolidCraft (MCP, nur Ansicht/Bewegungsprüfung)
- App muss laufen; MCP-Server hat `--allow-path` für dieses Repo und `~/Documents/3D Print/Voron 2.4`.
- Hauptmodell `…/Voron 2.4/00_Modell/Voron_2.4r2_350.sc` ist das Abbild, nicht die Quelle. Nur ein Agent gleichzeitig darin; vorher Backup nach `…/Voron 2.4/90_Backups/`.
- Teil ins Modell: Zielkomponente aktivieren → `file.insert_step {path, flatten:true, name}` → `occurrence.ground`; alte Version vorher löschen.
- Bewegung nur über Gelenke `Z Gantry` (300 = Dock), `Y Achse` (−150 = Dock), `X Achse` (0 = Mitte) mit `joint.drive`; Stellungen nur in Kopien speichern.
- Referenzmodell aktualisieren: `file.export_step` (ohne Körperliste) nach `vendor/referenzmodell/Voron_2.4r2_350_Referenz_<Datum>.step`, alte Datei entfernen.
- Aufrufe > 140 s laufen weiter: mit `running`/`pending` prüfen, nicht doppelt senden.

## Arbeitspakete
| AP | Teil(e) | Übergabe |
|---|---|---|
| 1 | Kinematik/Monolith/Reichweite (Referenzmodell, Shuttle-Riemen) | docs/uebergabe/AP1_Kinematik_Monolith.md |
| 2 | parts/dockleiste | docs/uebergabe/AP2_Dockleiste.md |
| 3 | parts/werkzeug_a4t | docs/uebergabe/AP3_Werkzeug_A4T.md |
| 4 | parts/sexball | docs/uebergabe/AP4_Sexball.md |
| 5 | parts/rueckwand, Gehäuse | docs/uebergabe/AP5_Gehaeuse.md |
| 6 | Klipper/Elektronik (firmware/) | docs/uebergabe/AP6_Klipper_Elektronik.md |
