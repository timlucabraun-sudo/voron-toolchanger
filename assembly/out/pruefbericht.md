# Prüfbericht Montage (2026-12-06 00:17)

- Referenz: `Voron_2.4r2_350_Referenz_2026-12-05.step` (375 Körper nach Ausblendung)
- Geprüfte Bauteilkörper: 42 (dockleiste, rueckwand, sexball, werkzeug_a4t), Paare mit Hüllquader-Überlapp: 272
- Unerlaubte Kollisionen: **1**, gewollte Berührungen: 19
- Automatisch ausgeblendet (deckungsgleich ≥ 90%): 10 Referenzkörper
- Ausgeblendet laut assembly/ausgeblendet.yaml: 118 Volumenkörper
- Rechenzeit 13 s

| Status | Teil A | Körper A | Teil B | Körper B | Schnittvolumen mm³ |
|---|---|---|---|---|---|
| KOLLISION | rueckwand | Rueckwand Alu 3mm | REF | SOLID:48 | 8.82 |
| ok (erlaubt) | dockleiste | Dockleiste T0-T4 (AlMg3 3mm) | dockleiste | Flow Blocker Klemmschrauben M3x6 ISO7380 | 64.80 |
| ok (erlaubt) | sexball | Sexball Sockel M3x16 ISO7380 (2) | REF | 350 MIC6 Plate:1 | 44.53 |
| ok (erlaubt) | sexball | Sexball Sockel M3x16 ISO7380 | REF | 350 MIC6 Plate:1 | 44.53 |
| ok (erlaubt) | dockleiste | Dockleiste T0-T4 (AlMg3 3mm) | dockleiste | Flow Blocker Stellschraube M3x6 ISO7380 | 32.40 |
| ok (erlaubt) | sexball | Sexball Gewindeeinsatz M3x4 | sexball | Sexball M3x25 ISO7380 | 8.64 |
| ok (erlaubt) | sexball | Sexball Gewindeeinsatz M3x4 (2) | sexball | Sexball M3x25 ISO7380 (2) | 8.64 |
| ok (erlaubt) | dockleiste | Dock-Pad T0 (PC-CF) | dockleiste | Dock-Stifte ISO 8734 3x10 | 1.87 |
| ok (erlaubt) | dockleiste | Dock-Pad T1 (PC-CF) | dockleiste | Dock-Stifte ISO 8734 3x10 | 1.87 |
| ok (erlaubt) | dockleiste | Dock-Pad T2 (PC-CF) | dockleiste | Dock-Stifte ISO 8734 3x10 | 1.87 |
| ok (erlaubt) | dockleiste | Dock-Pad T3 (PC-CF) | dockleiste | Dock-Stifte ISO 8734 3x10 | 1.87 |
| ok (erlaubt) | dockleiste | Dock-Pad T4 (PC-CF) | dockleiste | Dock-Stifte ISO 8734 3x10 | 1.87 |
| ok (erlaubt) | sexball | Sexball Traeger (abnehmbar) | sexball | Sexball Stift ISO 8734 4x10 | 1.56 |
| ok (erlaubt) | sexball | Sexball Traeger (abnehmbar) | sexball | Sexball Stift ISO 8734 4x10 (2) | 1.56 |
| ok (erlaubt) | dockleiste | Flow Blocker Federstahl 0.2x10 | dockleiste | Flow Blocker Stellschraube M3x6 ISO7380 | 0.53 |
| ok (erlaubt) | rueckwand | Rueckwand Alu 3mm | REF | 2020x470 Oberer Ring:2 | 0.43 |
| ok (erlaubt) | rueckwand | Rueckwand Alu 3mm | REF | HFSB5-2020-470-TPW (7):1 | 0.43 |
| ok (erlaubt) | werkzeug_a4t | A4T Cowling Remix (Dock) Rev D | werkzeug_a4t | 4010 Radialluefter rechts | 0.29 |
| ok (erlaubt) | rueckwand | Rueckwand Alu 3mm | REF | HFSB5-2020-470-TPW (4):1 | 0.29 |
| ok (erlaubt) | werkzeug_a4t | A4T Cowling Remix (Dock) Rev D | werkzeug_a4t | 4010 Radialluefter links | 0.28 |

## Ersetzte Referenzkörper (deckungsgleich)

| Teil | Körper | Referenzkörper | Volumen mm³ |
|---|---|---|---|
| sexball | LDO SexBall Probe Block | SOLID | 10705.9 |
| sexball | Sexball Buchse 5x8x10 | COMPOUND | 306.3 |
| sexball | Sexball Stift M5x30 | COMPOUND | 602.0 |
| sexball | Sexball Kugel 12mm | COMPOUND | 735.3 |
| sexball | Sexball M3x25 ISO7380 | COMPOUND | 208.7 |
| sexball | Sexball M3x25 ISO7380 (2) | COMPOUND | 208.7 |
| sexball | Sexball Magnet 6x3 Traeger | COMPOUND | 84.8 |
| sexball | Sexball Magnet 6x3 Sockel | COMPOUND | 84.8 |
| sexball | Sexball Magnet 6x3 Traeger (2) | COMPOUND | 84.8 |
| sexball | Sexball Magnet 6x3 Sockel (2) | COMPOUND | 84.8 |
