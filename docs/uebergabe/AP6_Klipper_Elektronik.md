> Stand Repo (05.12.2026): Arbeitsablauf, Ordner und Regeln stehen in CLAUDE.md. Pfadangaben „Voron 2.4/…“ beziehen sich auf den alten Mac-Ordner (Archiv, SolidCraft-Modell); das zugehörige Teil liegt jetzt unter parts/<teil>/ im Repo.

# Übergabe AP6 – Klipper / Elektronik / Verkabelung (neu)

Vorher lesen: 00_Projektuebersicht_und_Regeln.md

## Ziel
Lauffähige Klipper-Konfiguration für StealthChanger mit 5 A4T-Werkzeugen (je Nitehawk36), Monolith AWD (4 A/B-Motoren), Docking und Sexball-Kalibrierung. Dazu der Verkabelungsplan.

## Ausgangsdaten
- **Kinematik:** CoreXY AWD (Monolith): 4 Motoren für A/B, 4 Z-Motoren.
- **Harte Anschläge der Düse:** X −0,9…354,8, Y −3,75…347,35.
  - Vorschlag: position_min Y ≈ −2, position_max Y ≤ 345, X 0…350.
  - Vorn (Y < 39) ist X < 20,5 und X > 333,5 verboten (Kopf ↔ AWD-Station). Das muss über Makros und die Slicer-Bettform abgefangen werden, Klipper kann es nicht.
- **Docks:** Düsen-X 21/99/177/255/333, Dock-Düsen-Y 22,8 bei Dock-Z 338,8 (Modell-Welt). Shuttle-Trennung durch 7 mm Absenken. Anfahrt von hinten.
- **Sexball (Rev B, 06.12.):** hinten, Kugel X 71,5 / Y 338, oben Z 1,5. Bett 24,5 mm nach vorn: Druckbereich Y −2…329,5, keine faulty_region. Siehe AP4.
- **Düsenreinigung (13.12.):** Klinge X 168, Bürste X 180…230, Y 338, Oberkante Z 1,5. Wischmakro nach jedem Werkzeugwechsel: Y 338, Z 0,5, X 160 → 235 → 160 (schnittstellen duesenreinigung.*).
  - bed_mesh faulty_region 0,0 – 80,51, solange der Träger montiert ist.
  - Schalterlogik mit QUERY_ENDSTOPS prüfen.
- **Z-Homing/Bed-Mesh:** StealthChanger-Sensor (TAP-artig) – Details mit Tim klären.
- **Elektronik:** Nitehawk36 je Werkzeug (USB), Hauptboard und Netzteil im Sockel (AP5). Kammer bis 90 °C: Kabel- und Steckerwahl.

## Offene Aufgaben
1. Firmware-Stack festlegen: klipper-toolchanger (viesturz) + StealthChanger-Makros. Mit Tim abstimmen.
2. printer.cfg-Struktur: [toolchanger], [tool T0…T4], [tools_calibrate], AWD-Stepper, Homing.
3. Verkabelungsplan: Umbilicals vom Fanny Pack, Bettkabel, Sexball-Kabel, Sockel.
4. Werte von AP1 (Grenzen), AP2 (Docks) und AP4 (Kalibrierung) übernehmen und gegenprüfen.

## Schnittstellen
AP1, AP2, AP4, AP5 (Sockel, Lüftung).
