# Änderungsprotokoll

## 2026-12-05 – Repo angelegt (Claude)
- Struktur, vtc-Bibliothek, schnittstellen.yaml v1 aus dem Stand des SolidCraft-Hauptmodells.
- Portiert (YAML-gesteuert): rueckwand (Alu-Platte = Modell, Abweichung 5 mm³), sexball.
- Übernommen als Legacy: dockleiste Rev C, werkzeug_a4t Rev C.
- Referenzmodell: vendor/referenzmodell/Voron_2.4r2_350_Referenz_2026-12-05.step (Export Hauptmodell, Dockstellung).

## 2026-12-05 – werkzeug_a4t (AP3)
- build.py portiert (vtc, schnittstellen.yaml, Ausgabe out/ in Welt); Cowling deckungsgleich mit released/ (0,04 mm³).
- Lüfter-Kollisionen geklärt (Cowling Rev C unverändert, nur Lüfter-Dummies):
  - 2510: Z 59,3 -> 59,093 (lokal), aus den Schraublöchern der Cowling (Lochmitte Z 81,593); vorher 0,207 mm in der Rippe Z 84,093.
  - 4010: Dummy im Auslassbereich um die Original-A4T-Kanallippe gekürzt (vorher bis 0,79 mm Überdeckung, vereinfachte Auslasswand).
  - 4010 rechts: Spiegelebene X 177,005 (Cowling-Mitte) statt 177,0 -> +0,01 mm in X.
  - Referenzkörper „T0 Luefter (2x 4010, 1x 2510)“ in referenz_ersetzt (alte Lüfter-Baugruppe).
  - Flächenbündige Anlage 4010 in der Tasche als erlaubte Berührung eingetragen (max. 0,04 mm).

## Anfragen zwischen Arbeitspaketen
| Datum | von | an | Anfrage | Status |
|---|---|---|---|---|
| 2026-12-05 | AP3 | Hauptmodell/Referenz (AP1) | Backplate A4T: lange Beinvariante (3)/(4), Unterkante Z 332,85, löschen; Referenz-STEP neu exportieren. Revo = kurze Beine (2)/(5), Z 341,28. | erledigt 05.12.: Weg B, ausgeblendet über assembly/ausgeblendet.yaml; Hauptmodell unverändert |
