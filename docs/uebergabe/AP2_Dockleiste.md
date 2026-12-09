> Stand Repo (05.12.2026): Arbeitsablauf, Ordner und Regeln stehen in CLAUDE.md. Pfadangaben „Voron 2.4/…“ beziehen sich auf den alten Mac-Ordner (Archiv, SolidCraft-Modell); das zugehörige Teil liegt jetzt unter parts/<teil>/ im Repo.

# Übergabe AP2 – Dockleiste / Docks / Fertigung

Vorher lesen: 00_Projektuebersicht_und_Regeln.md, Projekt-Doc claude/voron/dock-t0-befunde.md

## Ziel
Einteilige Dockleiste für 5 Werkzeuge vorn am Top-Hat-Rahmen, fertig zur Bestellung und Montage. Werkzeug wird per Magnet gehalten, Lage über waagerechte Stifte, Düse im Dock mit H2D Flow Blocker verschlossen.

## Stand Rev C (29.11., im Hauptmodell Komp 2335 / Occ 2336, gegroundet)
- **Blech:** AlMg3 / 5052-H32, t 3, r_i 3.
  - Frontplatte Y −41…−38 auf Holm und Senkrechtprofilen, Stufe, Steg Y −17,053…−14,053, 5 Arme für die Flow Blocker.
  - Steg/Stufe X −9…363, Teilung 78 → Werkzeugmitten X 21/99/177/255/333.
  - Zuschnitt 510,0 × 200,8, Masse ca. 0,62 kg.
  - Je Platz 1× Ø25 Fenster und 3× Ø3,4.
- **Befestigung:** 6× M5 ISO 7380 Frontnut Holm, 4× M5 Flügel an den Senkrechtprofilen, Langlöcher ±2.
- **Pad (Druck, PC-CF):** X ±30 / Z 340…399.
  - Magnete Q20×10×3 SH, Fenster Ø24, Stifte ISO 8734 3×10 im Sackloch (Presssitz).
  - 3× M3×6 ISO 7380 in Einsätze.
- **Werkzeugseite:** Cowling Remix Rev C, siehe AP3.
- **Flow Blocker:** Federstahl 0,2×10, Klemmplatte 2× M3, M3-Stellschraube von unten.
- **Bestellunterlagen** in 02_Dockleiste/Bestellung_RevC: Biegeteil-STEP (echte Biegezylinder), DXF Abwicklung mit/ohne Biegelinien, Zeichnung PDF, Klemmplatte DXF.
- **Druckteile:** 02_Dockleiste/Druckteile/Dock_Pad_Druckteil.stl/.step.

## Stand Rev E (06.12.2026, Repo)
- Quelle: parts/dockleiste/build.py + abwicklung.py (vtc, schnittstellen.yaml), Ausgabe out/ (Montage Welt, Biegeteil-STEP, DXF, Zeichnung PDF, Pad STEP/STL). Port deckungsgleich mit Rev C.
- Pad Rev D: 2× Magnet Ø8x3 SH je Platz, X Platz ±11, Z 391,5, Tasche Ø8,1 × 3,2, Spalt 0,4. Biegeteil unverändert Rev C.
- Pad Rev E: Z 340…405, Stifte ISO 8734 4x8 bei X Platz ±15,5, Z 399,393 (5 im Pad, 3 Überstand); alte Stifte 3x10 unten entfallen.
- Haltekraft rechnerisch 21,4 N je Werkzeug (vorher 35,2 N) – im Prototyp prüfen (Offene Aufgabe 3).
- released/ und src_legacy/ gelöscht (Freigabe Tim 06.12.; git-Historie bis 1bd7390). Kein Tag bis Testdruck.

## Stand Rev F (08.12.2026, Repo + SC-Hauptmodell)
- Zu Werkzeug Rev G: Stifte ISO 8734 4x10 bei Platz ±15,146 / Z 399,747 (5 im Pad, 5 Überstand), Magnete Ø10x3 SH bündig (Tasche Ø10,1). Biegeteil Rev C.
- Testdock (parts/testdock) Rev C: ein Platz, einteilig gedruckt, oben Holm-Frontnut, unten 2020-Querstrebe außen vor den Senkrechtprofilen. Druck liegend auf der Frontplatte (Löcher senkrecht), Stütze nur unter dem Fuß. Im Hauptmodell ausgeblendet, in assembly/ausgeblendet.yaml aus der Referenz genommen.

## Offene Aufgaben
1. Angebote für das Biegeteil einholen und Fertigbarkeit klären: Kantfolge S3 → S2 → S1, schmale Matrize, Funktionsmaß 23,95 ±0,2.
2. Shuttle-Trennung in Z (7 mm angesetzt) mit dem echten LDO-Shuttle prüfen.
3. Prototyp mit 1 Platz testen: Magnetkraft ca. 35 N je Werkzeug, Haltekraft, Flow-Blocker-Anpressung.
4. Flow Blocker detaillieren: Bambu-H2D-Original oder Nachbau, Federweg, Anpressung an die Düse.
5. Klipper-Dockpositionen an AP6 liefern: X 21/99/177/255/333, Dock-Y, Anfahrhöhen, Trennweg 7 mm.

## Hinweise
- Prüfung immer als Grundriss: Die Gantry fährt in Z über die ganze Höhe.
  - Abstände zu den AWD-Frontstationen: Cowling 4,3, Pads 5,4, Werkzeugkörper 7,4, Frontplatte 1,9 mm.
- Skripte: c1/leiste2.py (Parameter XC, PADSCR, PIN_DX/PIN_Z, MAG_*, WIN_Z), flat2.py (DXF), drawing.py (PDF), order.py, montage.py, exact.py (Biegezylinder).
- Frontrahmen des Gehäuses (AP5) hat Freistellungen für Flügel und M5-Köpfe.

## Schnittstellen
- AP1: Frontstationen.
- AP3: Cowling-Taschen, Stifte, Lüfterfreiräume.
- AP5: Frontrahmen und Tür.
- AP6: Dock-Makros.
