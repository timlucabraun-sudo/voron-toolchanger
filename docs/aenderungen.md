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

## 2026-12-05 – schnittstellen: werkzeug.magnete_werkzeug / magnete_dock (AP3, Freigabe Tim)
- Alt: Q20x10x1 SH, lokal x 154–164 / 190–200, z 75–95; Dock Q20x10x3 SH. Tasche schnitt die Fase der 2510-Öffnung, 0,78 mm Wand vor dem 4010.
- Neu: Ø8x2 SH axial, Mitten lokal x 166,0 / 188,0, z 91,5 (Welt Z 391,5), Tasche Ø8,1, Magnet 0,2 versenkt; Dock Ø8x3 SH, Spalt 0,4 unverändert.
- Kleinste Wand an der Werkzeugtasche 1,4 mm. Betroffen: werkzeug_a4t (umgesetzt), dockleiste (Pad-Taschen, Anfrage unten).
- werkzeug_a4t Rev D: Cowling mit Ø8,1×2,2-Taschen, Dateien out/A4T_Cowling_Remix_Dock_RevD*. Alte Werkzeugmagnete im Referenzmodell über assembly/ausgeblendet.yaml ausgeblendet. Kein Tag, bis das Dock-Pad nachgezogen und ein Testdruck gemacht ist.

## 2026-12-06 – werkzeug_a4t Schrauben (AP3)
- Fehlende Schrauben des Druckkopfs in der Montagedatei ergänzt (build.py SCHRAUBEN, aus den Bohrungen des Referenzmodells): Cowling unten 2× ISO 4762 M3x45, Cowling oben 2× ISO 7380 M3x6, Revo-Kühlkörper 4× M3x8, WW-G2 → Cowling M3x35 (links) / M3x30 (rechts), WW-G2 hinten M3x30 in den Einsatz Rear_Plate. Dazu 4 Gewindeeinsätze M3 in den leeren Backplate-Bohrungen. Kein Einfluss auf die Druckdatei.
- Shuttle Stift rechts: M3x10 ISO 7380 ergänzt (Spiegelbild von Referenz „M3x10 BHCS v1:4“, Lage laut Tim richtig).
- SC-Hauptmodell: defekte Cowling Rev C (0 Flächen) und alte Lüfter durch Rev D + Lüfter ersetzt, Schrauben als eigene Komponente (out/Werkzeug_A4T_T0_Cowling_welt.step, …_Schrauben_welt.step).

## 2026-12-06 – dockleiste (AP2)
- assembly/build.py: Kollisionspaare je Körper statt je Namenspaar. Vorher wurde von mehreren namenlosen Referenzkörpern (COMPOUND/SOLID) nur der erste geprüft; dadurch waren 41 Kollisionen der Dockleiste verdeckt.
- build.py portiert (vtc, schnittstellen.yaml: rahmen.*, dockleiste.*, werkzeug.*; Ausgabe out/ in Welt), Abwicklung DXF + Zeichnung PDF in abwicklung.py. Biegeteil, Pads, Magnete, Stifte, Flow Blocker, DXF deckungsgleich mit released/ Rev C. Abweichungen: Gravur-Schrift DejaVu Sans Bold (Liberation fehlt auf dem Mac), Schrauben als vtc.bhcs, Zeichnung ohne 3D-Einsatzbild.
- Rev D (Anfrage AP3): Dock-Pad mit 2× Ø8x3 SH je Platz, Mitten X Platz ±11 (lokal 166/188), Z 391,5, Tasche Ø8,1 × 3,2, Magnetfläche Y −9,253 = 0,2 hinter der Pad-Front, Spalt 0,4 zur Werkzeugmagnetfläche. Q20x10x3-Taschen entfallen. Kleinste Wände: Taschengrund 1,80 (danach Steg 3 mm Alu), Oberkante 3,45, Einsatz M3 5,05, Fenster 2510 6,34. Biegeteil unverändert (Rev C).
- Haltekraft (Ladungsmodell wie Legacy magforce4.py, Br 1,33 T): Ø8x3/Ø8x2 bei 0,4 mm 10,7 N je Paar, 21,4 N je Werkzeug; vorher Q20x10x3/Q20x10x1 17,6 N je Paar, 35,2 N je Werkzeug (Zielwert 35 N, Übergabe AP2).
- Kollision Dock-Stifte ∩ SOLID 59,7 mm³ geklärt: kein alter Stift, sondern die Cowlings T1–T4 eines alten gedruckten Dockstands (Teilung 80, Legacy dock/brep5) im Referenzmodell, ohne Stiftbohrungen. Der ganze alte Stand (Halter, Stifte, Magnete, Flow Blocker, Extruder T1–T4, Beschriftungsleiste) über assembly/ausgeblendet.yaml ausgeblendet (5 COMPOUND, 4 SOLID, 114 Volumenkörper); ausblenden() kann dazu ganze COMPOUND erkennen. Hauptmodell unverändert. Danach dockleiste ohne Kollision. Werkzeug Rev D an allen 5 Plätzen gegen die Dockleiste geprüft (Kopie um ±78/±156 in X): keine Überschneidung.

## 2026-12-06 – Schnittstelle werkzeug.stifte (AP3, Tim freigegeben)
- Alt: ISO 8734 3x10, dx 22,5, Z Welt 354,5, Werkzeugbohrung Ø3,1 (Wand zur Cowling-Frontkante 0,08 mm).
- Neu: ISO 8734 4x8 m6, dx 15,5 (X 161,5 / 192,5 bei T0), Z Welt 399,393 = Achse der oberen A4T-Zugangsbohrungen Ø3,4. Werkzeug: Ø4,1 × 3,5 tief + Fase 0,5 (links Passung, rechts Langloch), dahinter Ø3,4 frei (Schlüssel M3x6). Stift ragt 3,0 aus der Pad-Front.
- Wand Ø4,1: ≥ 1,42 mm bis 3 mm Tiefe, 0,54 mm bei 3,5 mm (Ecke 4010-Tasche). Bild docs/uebergabe/AP3_Bohrung_D4_1_Querschnitte.png.
- Betroffen: werkzeug_a4t (umgesetzt), dockleiste (Anfrage: Pad bis über Z ~404, Stiftbohrungen Ø4 Presssitz, Überstand 3,0).
- werkzeug_a4t Rev E: alte Stiftbohrungen (unten, Ø3,1) entfallen, neue Ø4,1 × 3,5 + Fase links, Langloch 4,1 × 5,6 rechts. Wand am Bohrungsgrund (Ecke 4010-Tasche): links 0,43 mm, rechts (Langloch) 0,25 mm; davor ≥ 1,4 mm. Dateien out/A4T_Cowling_Remix_Dock_RevE*. Rev-D-Dateien entfernt.

## 2026-12-06 – dockleiste Rev E (AP2, Anfrage AP3)
- Dock-Stifte nach werkzeug.stifte: ISO 8734 4x8 m6, X Platz ±15,5, Z 399,393, 5,0 im Pad (ganze Dicke, Bohrung Ø3,95 durch, Presssitz), 3,0 Überstand. Stiftende liegt an der Steg-Vorderseite an (Z < 398, darüber Biegung S2). Alte Stifte 3x10 (Z 354,5, ±22,5) und ihre Sacklöcher entfallen.
- Pad Z 340…405 (vorher 399). Frei zur Stufe (Unterseite Z 401 erst ab Y −20,053, Pad ab Y −14,053). Wände: Stiftloch -> Oberkante 3,63, Stiftloch -> Magnettasche 3,06, Magnettaschengrund 1,80. Biegeteil unverändert (Rev C).
- Montageprüfung: dockleiste ohne Kollision; Werkzeug Rev E (Cowling, Schrauben) an allen 5 Plätzen gegen die Dockleiste frei.

## 2026-12-06 – dockleiste: Legacy entfernt (AP2, Freigabe Tim)
- parts/dockleiste/released/ und src_legacy/ gelöscht; Quelle ist build.py + abwicklung.py, Fertigungsdateien in out/. Alter Stand in der git-Historie bis 1bd7390.

## 2026-12-06 – schnittstellen: dockleiste.rev C -> E (AP2, Freigabe Tim)
- Teilrevision nachgezogen (Pad Rev D Magnete Ø8x3, Rev E Stifte 4x8). Biegeteil-Geometrie unverändert Rev C. build.py prüft REV gegen dockleiste.rev.

## 2026-12-06 – Schnittstelle werkzeug.stifte.bohrtiefe_werkzeug 3,5 -> 3,75 (AP3, Tim)
- Bohrungsgrund im Werkzeug 0,25 tiefer, Übergang zur Zugangsbohrung Ø3,4 als 45°-Dach statt waagrechtem Absatz (Druckbarkeit). Überstand Dock-Stift 3,0 unverändert, Luft am Grund 0,75. Betroffen nur werkzeug_a4t.
- werkzeug_a4t Rev E: Langloch rechts ±0,75 -> ±0,3 (4,1 × 4,7). Wand zur 4010-Tasche am Grund: links 0,49, rechts 0,37 mm (vorher 0,62 / 0,41 bei Tiefe 3,5 und ±0,75).

## 2026-12-06 – werkzeug_a4t Druckdatei mit Original-Stützen (AP3)
- Neu: out/A4T_Cowling_Remix_Dock_RevE_mit_Stuetzen.stl = Rev E + die 5 eingebauten Stützschalen der Original-STL „A4T Cowling - Revo-Voron - G2-Orbiter spacing [cw2-tap]“ (vendor/a4t, A4T-Repo STL/Cowlings). Gleiche Drucklage, Stützen berühren die Cowling nur (Punktprüfung: kein Stützpunkt im Material), keine Stütze im Bereich Magnettaschen/Stiftbohrungen.
- Crossbow-Cutter als optional vermerkt (AP3-Übergabe, Projektübersicht).

## 2026-12-06 – Hauptmodell bereinigt, Referenz neu (AP3, Freigabe Tim)
- werkzeug_a4t schreibt nur noch eine Welt-STEP out/Werkzeug_A4T_T0_welt.step (Cowling, Magnete, Lüfter, Schrauben, Einsätze); Cowling_welt/Schrauben_welt entfallen.
- Hauptmodell (Backup 90_Backups/Voron_2.4r2_350_2026-12-06_1452_vor_AP3_Bereinigung.sc):
  - T0 A4T: „T0 Schrauben Druckkopf“ und „T0 Cowling Remix (Dock) Rev E + Luefter“ ersetzt durch eine Komponente „T0 Werkzeug A4T Rev E (AP3)“ (22 Körper).
  - StealthChanger Backplate A4T (3)/(4) (lange Beine, Unterkante Z 332,85) gelöscht (Remove-Feature).
  - „Dockreihe Konzept“ gelöscht: alter gedruckter Dockstand T0–T4 Teilung 80 mit Werkzeugkopien (114 Körper).
  - Leere Komponente „A4T Cowling - Revo-Voron - G2-Orbiter spacing [cw2-tap]“ (alte Rev C, 0 Körper) und ihr Remove-Feature gelöscht.
- Referenz: vendor/referenzmodell/Voron_2.4r2_350_Referenz_2026-12-06.step (381 Körper), 2026-12-05 entfernt. assembly/ausgeblendet.yaml leer.
- assembly/build.py: Referenzkörper, die ein Bauteilkörper wiedergibt, werden je Volumenkörper erkannt (gleiches Volumen + Hüllquader, sonst ≥ 90 % überdeckt) und entfallen ganz, auch innerhalb eines namenlosen COMPOUND. Vorher wurde nur das einzelne Paar übersprungen; ein im Hauptmodell stehendes Bauteil kollidierte dann mit den eigenen Nachbarkörpern.
- Gesamtprüfung: 1 Kollision, Rueckwand Alu 3mm ∩ REF SOLID:48 8,82 mm³ (bekannt, Anfrage AP2 → AP5).

## 2026-12-06 – SC-Hauptmodell: Dockleiste Rev E (AP2, Freigabe Tim)
- Backup 90_Backups/Voron_2.4r2_350_vor_AP2_DockleisteRevE_2026-12-06_1542.sc. Komponente „Dockleiste T0-T4“ (2335, Rev C: Q20x10x3, Stifte 3x10) gelöscht, out/Dockleiste_Montage_welt.step als „Dockleiste T0-T4 Rev E“ eingefügt (flatten, Link auf die Repo-Datei), gegroundet. Kontrolle: Blech 232097,965 mm³, Pad T2 16547,401 mm³ = build.py. Werkzeuge T0–T4 stehen bei X 21/99/177/255/333. Referenz-STEP exportiert AP5 als Letzter.

## 2026-12-06 – Hauptmodell: Sexball-Schrauben, Gehäuse Konzept A on hold (AP4/AP5, Tim)
- Backup 90_Backups/Voron_2.4r2_350_2026-12-06_1548_vor_AP4_AP5.sc.
- AP4: Komponente „Sexball Probe vorn links“ (alte Schrauben M3x25 200,7 mm³) ersetzt durch „Sexball Probe vorn links Rev A (AP4)“ aus parts/sexball/out/Sexball_Montage_welt.step (18 Körper, M3x25 ISO 7380 214,7 mm³). Lage unverändert; Umzug nach hinten wartet auf Tims Freigabe zum Bettversatz (Anfrage unten).
- AP5: „Gehaeuse Konzept A“ und „Fronttuer Konzept A“ on hold (Tim: Idee gut, noch nicht optimal, überarbeitet er später). Im Hauptmodell ausgeblendet, nicht gelöscht, umbenannt in „… (ON HOLD)“. Backplate Alu 3mm, Chassis Erweiterung, Fanny Pack unverändert.
- AP5: Kollision Rueckwand Alu 3mm ∩ REF SOLID:48 (8,82 mm³) geklärt: SOLID:48 ist der Fanny-Pack-/Umbilical-Anschlussblock (X 97,7…256,3, Y 450,9…480,8, Z 425,7…491,7), der durch das Fenster der Rückwand ragt. Das Fenster ist ohne Spiel auf seine Kontur gelegt: Unterkante 435,904 statt 435,9 (1,6 mm³), Stufe 478,404 statt 478,4, und die R3,5 an den unteren Außenecken des breiten Teils (X 97/257, Z 478,4) lassen Material in den eckigen Flansch des Blocks (je 3,6 mm³). Vorschlag (Schnittstelle rueckwand.fenster, wartet auf Tim): Fenster = Blockkontur + 0,5 mm (X 103,1…250,9 unten, 97,0…257,0 oben, Unterkante 435,4, Stufe 477,9), untere Außenecken des breiten Teils R1,5 statt R3,5.

## 2026-12-06 – schnittstellen: bett versatz_y −24,5, sexball hinten (AP4, Tim: „muss hinten sein, dann Druckbett verschieben“)
- bett: neu versatz_y −24,5; platte_mic6.y −0,5…354,5 → −25,0…330,0; heizmatte.y 4…350 → −20,5…325,5; Flex-Sheet-Laschen vorn Y −32,5…−24,5; neu traeger_2020_z [−38,096, −18,096]. Träger 2020 selbst unverändert (Y −18…452).
- sexball: kugel_mitte 28,5/6,5 → 71,5/338,0; kugel_oben_z 45,2 → 1,5; sperrzone_bed_mesh und sockel_gewinde_m3 entfallen.
- Warum: Hinter dem Bett ist nur Platz, wenn die Düse die Kugel ± spread erreicht (Y max 345 laut klipper_vorschlag) und die Platte davor endet (Kugel 2 mm hinter der Plattenkante). Kugel oben Z 1,5 liegt unter dem tiefsten Kopfteil hinter der Düse (Düse + 2,4, Messung am Werkzeug Rev E) bei der ersten Schicht; Riemen/X-Profil (+28,2) und Monolith-Stationen hinten (+20,7) laufen darüber. Damit keine Sperrzone mehr.
- Kosten: druckbare Tiefe Y −2…329,5 (Flex Sheet) ≈ 331 mm statt 345,5; die vorderen ca. 23 mm der Platte erreicht die Düse nicht.
- Betroffen: sexball (umgesetzt, Rev B), Hauptmodell-Bett (AP4 verschiebt es mit), AP1 (Plattenbohrungen/Bettbefestigung), AP6 (Grenzen, tools_calibrate, keine faulty_region), AP5 (Zugang vorn links entfällt).

## 2026-12-06 – sexball Rev B, Hauptmodell Bett verschoben (AP4)
- sexball Rev B: Probe hinten links, Halter am linken Bettträger (Einzelteil Sexball_Halter.stl), Träger/Sockel Rev A entfallen.
- Hauptmodell (Backup 90_Backups/Voron_2.4r2_350_2026-12-06_1600_vor_AP4_Bettversatz.sc): Occurrence „Voron_2.4r2_350_Bett“ (MIC6, Magnet Sheet, Flex Sheet, Heizmatte, Thermosicherung) um −24,5 in Y verschoben; Bettträger 2020 unverändert. Sexball Rev A durch „Sexball Probe hinten Rev B (AP4)“ ersetzt.
- Referenz 2026-12-06 neu exportiert. Gesamtprüfung: 1 Kollision (Rückwand ∩ SOLID:48, bekannt, Vorschlag wartet auf Tim).

## 2026-12-07 – Hauptmodell: Werkzeuge T0–T4 benannt, Referenz neu (AP3, Tim)
- Werkzeugkopien an allen 5 Plätzen (Instanzen der Komponente „Werkzeug A4T“, vorher „T0 A4T“). Benennung wie die Dockleisten-Gravur: T0 X 21, T1 X 99, T2 X 177 (am Shuttle, Gelenk „T2 Uebergabe“), T3 X 255, T4 X 333; je Platz eine Komponente „Tn (X …)“ unter „Toolchanger A4T (Shuttle + T0-T4)“.
- Referenz: Voron_2.4r2_350_Referenz_2026-12-07.step (933 Körper), 2026-12-06 entfernt. Gesamtprüfung: nur die bekannte Kollision Rückwand ∩ SOLID:48 (AP5).
- Offen: Schnittstellenschlüssel werkzeug.lokal_nach_welt_dock_T0 und Dateiname Werkzeug_A4T_T0_welt.step meinen den mittleren Platz X 177 (= T2).

## 2026-12-07 – Schnittstelle werkzeug.stifte / magnete_werkzeug nach Testdruck (AP3, Tim)
- stifte.bohrung_werkzeug 4,1 -> 4,3: Stift Ø4 ging im PETG-Testdruck nur mit viel Kraft hinein. Wand zur 4010-Tasche am Grund 0,40 (links) / ca. 0,3 mm (rechts, Langloch). Tiefe bleibt 3,75 (tiefer: Wand < 0,3).
- magnete_werkzeug.versenkt 0,2 -> 0,4 (Tasche 2,4 tief, Boden dahinter 1,1 mm): Drucktoleranz. Spalt zum Dock-Magneten bleibt 0,4, dadurch liegt die Dock-Magnetfläche jetzt bündig mit der Pad-Front (vorher 0,2 vorstehend). Betroffen: werkzeug_a4t, dockleiste (neu bauen).
- werkzeug_a4t Rev F (Rev E war der Testdruck): Druckdateien out/A4T_Cowling_Remix_Dock_RevF*.stl/.step, RevE-Dateien entfernt (git-Historie). Montageprüfung ohne neue Kollision.

## 2026-12-07 – dockleiste nach werkzeug Rev F (AP2, Anfrage AP3)
- magnete_werkzeug.versenkt 0,2 -> 0,4: Dock-Magnetfläche jetzt bündig mit der Pad-Front (Y −9,053), Tasche Ø8,1 × 3,0, Taschengrund 2,00. Spalt 0,4 unverändert (Werkzeugmagnet Y −8,653). stifte.bohrung_werkzeug betrifft nur das Werkzeug. Pad bleibt Rev E (nicht getaggt, noch nicht gedruckt). Werkzeug Rev F an allen 5 Plätzen frei.
- SC-Hauptmodell: Backup 90_Backups/Voron_2.4r2_350_vor_AP2_MagnetbuendigRevE_2026-12-07_0652.sc, „Dockleiste T0-T4 Rev E“ neu eingefügt (Komp 2402 / Occ 2403, gegroundet). Referenz-STEP neu exportiert (vendor/referenzmodell/Voron_2.4r2_350_Referenz_2026-12-07.step, ersetzt den Stand von 00:07). Montageprüfung: nur Altbefund Rückwand (AP5).

## 2026-12-07 – testdock Rev A (AP2, Auftrag Tim)
- Neues Teil parts/testdock: ein Platz der Dockleiste Rev E als Druckteil für die Maßprüfung mit einem Werkzeug (Platz X 177). Werkzeugseite identisch zur Dockleiste (Pad-Front Y −9,053, Stifte 4x8 ±15,5 / Z 399,393, Magnete Ø8x3 bündig, Fenster Ø24, Arm-Oberseite Z 334,5 mit Flow Blocker), Maße aus parts/dockleiste/build.py.
- Gedruckt dicker als das Blech: Frontplatte Y −44…−38, Stufe Z 396…404, Steg+Pad Y −17,053…−9,053 (8), Arm Z 328,5…334,5 mit Einsätzen M3 von unten, Brücke und Fuß unten, Breite 60.
- Oben wie die Dockleiste: 2× M5x10 in die Frontnut des vorderen oberen Holms (Z 481,904). Unten wie StealthChanger-Dock an einer 2020-Querstrebe: HFSB5-2020-500 außen vor den Senkrechtprofilen (Y −58…−38, Z 306…326, 2× M5 durch die Strebe in die Frontnuten der Senkrechtprofile bei X −68/422), Fuß hinter der Strebe, 2× M5x10 von innen in die hintere Nut. Zwischen den Senkrechtprofilen (Y −38…−18) geht keine Strebe: Monolith-Frontstationen.
- Prüfung: frei gegen Werkzeug Rev F und Referenzmodell ohne Dockleiste. Drucklage Profilseite auf dem Bett, 186 × 53 × 60, ohne Stützen.

## 2026-12-08 – Schnittstelle werkzeug.stifte / magnete Ø10, werkzeug_a4t Rev G (AP3, Tim)
- stifte: Z Welt 399,393 -> 400,593 (1,2 über der A4T-Zugangsbohrung Ø3,4, überlappt sie), Bohrung Werkzeug 4,3 -> 4,4, Tiefe 3,75 -> 6,0 (45°-Spitze), Stift ISO 8734 4x8 -> 4x10, Überstand 3,0 -> 5,0 (Presssitz im Pad weiter 5,0), Luft am Grund 1,0. Grund: auf alter Höhe stößt jede tiefere Bohrung in die 4010-Tasche (Wand ab Tiefe 5 nur 0,07). Der Steg über der Zugangsbohrung (Z lokal bis ~104,3…105) trägt die versetzte Bohrung bis Tiefe 8 mit ~1,1 mm Wand oben und unten. dx 15,5 unverändert, Langloch rechts ±0,3 bleibt.
- magnete_werkzeug Ø8x2 -> Ø10x2 (Tasche Ø10,1 × 2,4, Wand zur 4010-Tasche 0,85, zur Stiftbohrung 2,9), magnete_dock Ø8x3 -> Ø10x3, Spalt 0,4. Haltekraft geschätzt ×1,5 (Fläche).
- werkzeug_a4t Rev G: out/A4T_Cowling_Remix_Dock_RevG*.stl/.step, Schnittbilder docs/uebergabe/AP3_RevG_Stift_Magnet_Schnitte.png. Montage: einzige Kollision Cowling ∩ Dock-Stifte 4x8 an alter Lage (AP2 muss neu bauen).

## 2026-12-08 – dockleiste Rev F, testdock Rev B (AP2, Anfrage AP3 Rev G)
- schnittstellen: dockleiste.rev E -> F (nur Teilrevision, keine Maßänderung für andere Teile) – Tim 09.12.: „alles an die Änderungen vom Druckkopf anpassen“.
- Pad Rev F: Stifte ISO 8734 4x10 bei Platz ±15,146 / Z 399,747, 5 im Pad (Bohrung Ø3,95 durch), 5 Überstand; Magnete Ø10x3 SH bündig, Tasche Ø10,1 × 3,0. Pad Z 340…405 unverändert, Biegeteil Rev C unverändert. Wände: Stiftloch -> Oberkante 3,28, Tasche -> Stiftloch 2,21, Tasche -> Einsatz M3 4,05, Taschengrund 2,0.
- testdock Rev B: gleiche Werkzeugseite. Frei gegen Werkzeug Rev G (common = 0).
- SC-Hauptmodell (09.12., Stifte ±15,146 / Z 399,747): Dockleiste Rev F eingesetzt, Testdock T2 Rev B als eigene Komponente eingefügt und ausgeblendet (Backup 90_Backups/…_vor_AP2_DockleisteRevF_Testdock_20261209_0824.sc). Referenz-STEP noch nicht neu exportiert: Prüfbericht zeigt deshalb 4× Dock-Stifte 4x10 ∩ Werkzeugkopien T0/T1/T3/T4 Rev F aus der alten Referenz (17,55 mm³ je Platz); T2 (Werkzeug Rev G aus dem Repo) frei.

## 2026-12-09 – werkzeug.stifte dx 15,146 / Z 399,747 (AP3, Tim)
- Stiftbohrung Ø4,4 nicht mehr senkrecht über, sondern diagonal versetzt zur A4T-Zugangsbohrung Ø3,4: innen tangential an der engsten Stelle zur 4010-Tasche (unten außen, 45°). Mitte 0,354 nach innen und 0,354 hoch: dx 15,5 -> 15,146, z_welt 400,034 -> 399,747. Wand dort wie beim Original: min. 0,56 (links) / 0,46 mm (rechts, Langloch ±0,15). Übrige Stiftmaße unverändert. werkzeug_a4t Rev G angepasst (noch nicht gedruckt). Betroffen: dockleiste, testdock (Stift-X und -Z).

## 2026-12-08 – werkzeug.stifte Z 400,034, Langloch ±0,15 (AP3, Tim: Optik)
- stifte.z_welt 400,593 -> 400,034 (0,641 über der Zugangsbohrung Ø3,4): Rand der Ø4,4 trifft die Ø3,4 unten links und rechts unter 45°, keine Stufe sichtbar. Wand zur 4010-Tasche min. 0,56 (links) / 0,48 mm (rechts, Langloch auf ±0,15 verkleinert). Übrige Stiftmaße unverändert (Ø4,4 × 6, 4x10, Überstand 5,0). werkzeug_a4t Rev G angepasst (noch nicht gedruckt). Betroffen: dockleiste, testdock (Stift-Z).


## 2026-12-09 – testdock Rev C, Referenz neu (AP2, Tim)
- Tim: Testdock auf der Seite mit den Bohrungen drucken (gegen Verzug). Drucklage jetzt liegend auf der Frontplatte (M5-Seite): Stift-, Magnet- und M5-Löcher senkrecht, Bettfläche ~99 cm². Dafür zwei Rippen Frontplatte -> Steg (Z 347…351, 386…390; Brücke unter dem Pad max. 35 statt 61,5, Fenster frei, Kammer seitlich offen) und Frontplatte bis 0,5 über die Querstrebe (Z 326,5). Stütze nur unter dem Fuß (6 mm über dem Bett).
- Dockleiste Rev F gegen Werkzeug Rev G mit gekürzten Extruderschrauben (0a4a36d) und Langloch −0,5/+0,15 (4bdbbd5) geprüft: frei.
- SC-Hauptmodell: Testdock T2 Rev C ersetzt Rev B (ausgeblendet), Backup …_vor_AP2_TestdockRevC_20261209_0926.sc. Referenz-STEP 2026-12-09 exportiert, 2026-12-07 entfernt. assembly/ausgeblendet.yaml: Testdock-Compound aus der Referenz ausgeblendet. Prüfung dockleiste: 0 Kollisionen.
- Hinweis an AP3: parts/werkzeug_a4t/part.yaml Zeile 5 (status) ist kein gültiges YAML („: “ im Text) – assembly/build.py bricht ab; Prüfung hier mit toleranter Kopie des Laders gelaufen.
## 2026-12-13 – duesenreinigung Rev A, sexball part.yaml (AP4, Tim)
- Neu parts/duesenreinigung (Idee aus der Gesamtprüfung 13.12., Tim): Silikonklinge + Bürste hinter dem Bett rechts neben der Sexball, Oberkante Z 1,5, Halter am rechten Bettträger (2× M5). Schnittstelle duesenreinigung.* (f4aa2d5). Montageprüfung ohne Kollision (Klinge im Schlitz als Presssitz erlaubt).
- sexball/part.yaml war beim Umzug (ccaa20d) nicht mitgekommen: jetzt Rev B, Fertigung Sexball_Halter.stl, erlaubte Berührung M5 ↔ Bettträger (a251cb3).

## Anfragen zwischen Arbeitspaketen
| Datum | von | an | Anfrage | Status |
|---|---|---|---|---|
| 2026-12-05 | AP3 | Hauptmodell/Referenz (AP1) | Backplate A4T: lange Beinvariante (3)/(4), Unterkante Z 332,85, löschen; Referenz-STEP neu exportieren. Revo = kurze Beine (2)/(5), Z 341,28. | erledigt 05.12.: Weg B, ausgeblendet über assembly/ausgeblendet.yaml; Hauptmodell unverändert |
| 2026-12-05 | AP3 | AP2 | Dock-Pad: Magnettaschen auf Ø8x3 SH an den neuen Mitten (lokal x 166/188 relativ Platz 177, Welt Z 391,5), Spalt 0,4 zur Werkzeugmagnetfläche (Werkzeugmagnet 0,2 hinter Cowling-Front). Alte Q20x10x3-Taschen entfallen. | erledigt 06.12.: dockleiste Rev D (Pad), Haltekraft 21 N statt 35 N je Werkzeug – Prototyp prüfen |
| 2026-12-06 | AP2 | AP5 | Seit der Prüfung je Körper sichtbar: Rueckwand Alu 3mm ∩ REF SOLID:48, 8,82 mm³ (vorher durch die Namens-Deduplizierung verdeckt). Klären. | geklärt 06.12. (AP5): Fanny-Pack-Block im Fenster ohne Spiel, Vorschlag Fenster +0,5 mm / Ecken R1,5 wartet auf Tim |
| 2026-12-06 | AP2 | AP1 | Hauptmodell: alten gedruckten Dockstand T0–T4 (Teilung 80) und Werkzeugkopien T1–T4 löschen bzw. T1–T4 auf Teilung 78 setzen, Referenz-STEP neu exportieren; danach die Einträge in assembly/ausgeblendet.yaml entfernen. | erledigt 06.12. (AP3, Freigabe Tim): Dockstand gelöscht, Werkzeugkopien T1–T4 nicht neu gesetzt, Referenz 2026-12-06, ausgeblendet.yaml leer |
| 2026-12-06 | AP3 | AP2 | Dock-Stifte nach Schnittstelle werkzeug.stifte neu (2b79f7e): ISO 8734 4x8 m6, Platzmitte ± 15,5, Z Welt 399,393, Überstand 3,0 ab Pad-Front (Presssitz Ø4 × 5 im Pad). Pad muss dafür bis über Z ~404 reichen (heute Z 340…399); alte Stifte (Z 354,5, ±22,5) entfallen. Montageprüfung zeigt bis dahin Kollision Cowling Rev E ∩ Dock-Stifte 3x10. | erledigt 06.12.: dockleiste Rev E (Pad bis Z 405, Bohrung Ø3,95 durch) |
| 2026-12-06 | AP4 | AP1, AP6, AP5 | Sexball nach hinten (Tim): Kugel X 71,5 / Y 338, oben Z 1,5, Block hinter/unter der Plattenkante, Halter am linken Bettträger. Dafür Bett 24,5 mm nach vorn (MIC6 Y −25…330). AP1: Bettbefestigung/Plattenbohrungen und Bett im Hauptmodell verschieben. AP6: Druckbereich Y −2…329, tools_calibrate Start X 71,5 / Y 338 / Z ≈ 1,5, keine faulty_region mehr. AP5: Zugang vorn links entfällt. | Schnittstelle freigegeben 06.12. (Tim); sexball Rev B umgesetzt; AP1/AP6 offen |
| 2026-12-07 | AP3 | AP2 | Schnittstelle werkzeug.magnete_werkzeug.versenkt 0,2 -> 0,4 (Spalt 0,4 unverändert): dockleiste neu bauen, Dock-Magnetfläche rückt 0,2 nach hinten (bündig mit Pad-Front). Stiftbohrung Werkzeug jetzt Ø4,3 (nur Werkzeug). | erledigt 07.12.: dockleiste Rev E neu gebaut (ac191b1) |
| 2026-12-08 | AP3 | AP2 | Schnittstelle werkzeug.stifte (Z Welt 400,593, ISO 8734 4x10, Überstand 5,0) und magnete Ø10 (Werkzeug Ø10x2, Dock Ø10x3, Spalt 0,4): dockleiste und testdock neu bauen; Pad muss bis über Z ~404 reichen. | erledigt 08.12.: dockleiste Rev F, testdock Rev B, SC-Hauptmodell; Referenz-Export offen |
| 2026-12-08 | AP3 | AP2 | werkzeug.stifte.z_welt 400,593 -> 400,034 (Tim, Optik): Dock-Stifte in dockleiste/testdock um −0,559 in Z. | erledigt 08.12.: dockleiste Rev F, testdock Rev B neu gebaut (Commit wartet auf Freigabe dockleiste.rev F) |
| 2026-12-09 | AP3 | AP2 | werkzeug.stifte dx 15,5 -> 15,146, z_welt 400,034 -> 399,747 (Tim): Dock-Stifte in dockleiste/testdock je 0,354 nach innen und um −0,287 in Z. | erledigt 09.12.: dockleiste Rev F, testdock Rev B neu gebaut (SC-Hauptmodell 09.12.; Commit wartet auf Freigabe dockleiste.rev F) |

## 2026-12-09 – gehaeuse Konzept B (AP5, Renderings)
- Neues Teil parts/gehaeuse (ersetzt Konzept A, das ON HOLD bleibt): PC 4 mm einschalig auf Silikonschaum 1,5 mm, umlaufende Rundkanten-Kappen R20 (2,5 mm, aufgerastet auf verschraubte Rastsockel M5 + Nutenstein), Fronttür bündig in der Scheibenebene (Absatz 2,5 zur Kappe, Spalt 2), Anschlag links, Griffmulde rechts, 5"-Display im oberen Frontband, an der Oberkante neigbar 0–30°.
- Hülle X −86…440, Y −52,5…488, Z −129…702 (526 × 540,5 × 831, Füße bis −143,1). Engstellen: Rundung vorn oben links 0,5 mm um Rahmen-/Dockleistenecke, Seitenscheibe 1,2 mm zum Z-Lagerblock (X −78,3).
- Noch keine Fertigungsdaten, keine Schnittstelle in schnittstellen.yaml (erst nach Tims Freigabe). Prüfung `assembly/build.py gehaeuse`: 0 Kollisionen.
- assembly/ausgeblendet.yaml: Körper von Gehäuse/Fronttür Konzept A (im Hauptmodell ausgeblendet, aber mit exportiert) aus der Prüfung genommen.

## 2026-12-13 – Gesamtprüfung automatisch vor jedem Push (Prüf-Agent, Tim)
- tools/githooks/pre-push (Git LFS + tools/pruefung_vor_push.py), aktiv über `git config core.hooksPath tools/githooks` (je Klon einmal).
- Läuft nur, wenn der Push Dateien unter parts/, interfaces/, assembly/, vendor/ oder vtc/ ändert (~2 min). Stoppt bei Kollisionen, die nicht in assembly/kollisionen_bekannt.txt stehen (Start: die 7 aus docs/pruefung/2026-12-13_Gesamtpruefung.md). Bericht .git/pruefbericht_vor_push.md, assembly/out/pruefbericht.md bleibt unverändert. Umgehen nur bewusst mit `git push --no-verify`.
