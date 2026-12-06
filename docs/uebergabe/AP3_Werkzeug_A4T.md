> Stand Repo (05.12.2026): Arbeitsablauf, Ordner und Regeln stehen in CLAUDE.md. Pfadangaben „Voron 2.4/…“ beziehen sich auf den alten Mac-Ordner (Archiv, SolidCraft-Modell); das zugehörige Teil liegt jetzt unter parts/<teil>/ im Repo.

# Übergabe AP3 – Werkzeugkopf A4T (T0…T4)

Vorher lesen: 00_Projektuebersicht_und_Regeln.md, claude/voron/dock-t0-befunde.md (Abschnitt Rev C)

## Ziel
Vollständiges, druckfertiges Werkzeug A4T (Revo Voron, WW-G2, Lüfter; Crossbow-Cutter optional) mit Dock-Schnittstelle. Danach T1…T4 als Kopien.

## Stand
- **Im Hauptmodell:** Toolchanger_T0_A4T_v2 (Occ 1839) mit CNC-Shuttle LDO (Occ 1841) und T0 A4T (Komp 1862 / Occ 1863).
  - Darunter: „T0 Cowling Remix (Dock) Rev C“ (Occ 2339) und „T0 Luefter (2x 4010, 1x 2510)“ (Occ 2345).
- **Cowling Remix Rev C:**
  - Stiftbohrung links Ø3,1 × 7 mit Fase, rechts Langloch 3,1 × 4,6.
  - Magnettaschen Q20×10×1 SH, 1,2 tief.
  - Lüfter: 4010 seitlich, um 10° gedreht, 2510 vorn.
- **Dateien:** 03_Werkzeug_A4T/CAD (T0_Cowling_Remix_Dock_RevC.step und A4T_Luefter.step in Werkzeug-Lokalkoordinaten, Toolchanger_T0_A4T_v2.step), Druckteile (Cowling RevC STL + Drucklage-STEP), A4T-STLs_Original.
- Werkzeug-Lokal → Welt: (0, −150, 300) in der Dockstellung.

## Offene Aufgaben
1. FEHLER im Modell: „StealthChanger Backplate A4T (3)/(4)“ reichen 5,95 mm unter die Düsenspitze (Z 332,85).
   - Wohl eine zweite Beinvariante neben (2)/(5), die bei Z 341,28 endet.
   - Richtige Variante für Revo klären, falsche ausblenden oder löschen.
2. Prüfen, ob das LDO-Shuttle-CAD (Geometrie SC V1.1) dem gekauften Teil entspricht.
   - Riemenkonflikt mit Monolith siehe AP1.
3. Kabel / Umbilical / Nitehawk36 am Werkzeug modellieren. Fanny Pack + Umbilical: 05_Gehaeuse_Rueckwand/FannyPack_Umbilical.step.
4. OPTIONAL (vorerst ohne, Tim 06.12.): Crossbow-Cutter. Cowling bleibt gleich; statt „A4T - WWG2 - Extruder Adapter [cw2-tap]“ käme „Crossbow cutter holder - WW-G2 (Oribiter2 Spacing)“ (A4T-Repo, Ordner Extruder Adapters) + fester Anschlag im Bauraum (Reichweite AP1, Makros AP6).
5. T1…T4 als Instanzen an den Dockplätzen X 99/177/255/333 einsetzen und Kollisionen der Nachbarn im Dock prüfen.
6. Druckmaterial: Cowling und Teile nahe Hotend und Kammer in PC-CF/PA-CF. Magnete SH.

## Hinweise
- Lüfterfreiräume sind knapp. Frontwand über den 4010 nur 1,3…3,3 mm.
- Skripte: c5/tool_parts.py, export_tool.py, check_dock.py, render_c.py. Original-Cowling-BREP in c1/cowling_orig.brep.

## Schnittstellen
- AP2: Pad, Stifte, Magnete.
- AP1: Shuttle/Riemen.
- AP4: Düsengeometrie für die Kalibrierung.
- AP6: Verkabelung, Nitehawk.
