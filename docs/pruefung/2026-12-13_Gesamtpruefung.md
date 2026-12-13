# Gesamtprüfung 13.12.2026 (Prüf-/Konzept-Agent)

Grundlage: `python assembly/build.py` (alle Teile, Referenz 2026-12-09) -> assembly/out/pruefbericht.md, part.yaml, schnittstellen.yaml, Übergaben. SC-Hauptmodell (Stand 09.12. 09:26 = Referenz-Export) lesend über Backup-Kopie 90_Backups/Voron_2.4r2_350_vor_Pruefagent_20261213_1754.sc geprüft.

## Befunde

| Prio | Befund | Zuständig | Vorschlag |
|---|---|---|---|
| P1 | Docks vorn begrenzen die Druckhöhe: Werkzeug im Dock Z 338,8…433,5, Y −9…66 (Düse Y 22,8). Aktives Werkzeug ist ~95 hoch -> ab Düsen-Z ≈ 244 ist vorn (Düse Y < ~100) Kollision mit den geparkten Werkzeugen möglich. Nirgends dokumentiert, keine Klipper-Grenze. | AP1/AP6 | Z-Weg messen (SC, Gelenk Z Gantry), Sperrzone Z/Y in schnittstellen.bewegung, Makro-Prüfung + Slicer-Druckhöhe |
| P1 | SC-Gelenk „Z Gantry“: Grenzen −30…326 = Düsen-Z 8,8…364,8 (Dock 300 = Düse 338,8). Untere Grenze erreicht das Bett nicht, obere lässt nur 26 mm über der Dockhöhe. Z-Weg also ~365, die Docks liegen bei 93 % davon. | AP1 | echte Z-Grenzen messen/eintragen, Druckhöhe vorn festlegen |
| P1 | AP1 offen seit 01.12.: Monolith-Riemen schneiden Shuttle Keeper (~210 mm³ je Riemen). Die Montageprüfung sieht das nicht (nur Teile gegen Referenz, nicht Referenz in sich). | AP1 | Status klären, Riemenklemme/Keeper |
| P2 | 6 neue Kollisionen seit 09.12. (gekürzte Extruderschrauben, 0a4a36d): M3x30/M3x25 ∩ Front_Body, Extruder Adapter, Cutter Holder (0,7…3,1 mm³). Ursache: WW-G2-Stapel im Referenzmodell liegt neben der Cowling-Nabe (Bohrungen Ref X 157,3/194,3 Y 23,0, Cowling 157,55/194,55 Y 22,8; Filamentachse Ref 176,8/23,0 statt Düse 177/22,8). | AP3 | Stapel im SC um ca. +0,2 X / −0,2 Y setzen oder Original-STLs gegenmessen; danach 0 Kollisionen |
| P2 | Extruderschraube links: Spitze 0,44 unter dem Mutterntaschengrund in massivem Material -> schneidet ins Plastik oder klemmt nicht voll. | AP3 | Taschengrund Ø3,3 × 1 freistellen oder Scheibe unter den Kopf |
| P2 | Rückwand ∩ Fanny-Pack-Block (8,82 mm³) wartet seit 06.12. auf Tim. Fanny Pack wird auf Klavierdraht umgebaut -> Blockkontur ändert sich ggf. | AP5 | Fenster erst nach dem Umbau festlegen |
| P2 | Bett −24,5: Plattenbohrungen/Bettbefestigung (AP1) und Klipper-Werte (AP6) noch offen; AP6-Übergabe widersprüchlich (faulty_region 0…80,5 vs. „keine faulty_region“). Kein firmware/-Ordner. | AP1/AP6 | Übergabe AP6 bereinigen |
| P2 | parts/sexball/part.yaml veraltet: Titel „vorn links“, rev A, fertigung nennt Sexball_Traeger.stl/Sockel.stl (existieren nicht, jetzt Sexball_Halter.stl). | AP4 | part.yaml auf Rev B |
| P2 | Doppelte Körper im SC: 8 Umlenkrollen „GT2 20T Idler 9mm“ und „GT2 20T Idler Gates 9mm“ deckungsgleich an denselben Stellen (Monolith + alter Satz). | AP1 | einen Satz löschen |
| P3 | Ausgeblendete Komponenten (Testdock, Konzept A) gehen mit in den Referenz-Export; Testdock-Magnete/Stifte/Flow-Blocker liegen deckungsgleich auf der Dockleiste (von der Prüfung automatisch übergangen). | AP2/AP5 | Export ohne ausgeblendete Körper, dann ausgeblendet.yaml leeren |
| ok | Werkzeug Rev G T0–T4 im SC: 5 Cowlings an X 21/99/177/255/333, Y/Z identisch, Volumen = Repo. Dockleiste Rev F, Sexball Rev B: deckungsgleich mit Repo-Export. | – | – |
| P3 | Prüfbericht im Repo war nur der dockleiste-Teillauf (09.12.); Gesamtlauf jetzt erneuert. | alle | Gesamtprüfung vor jedem Push (Hook) |
| P3 | Schlüssel werkzeug.lokal_nach_welt_dock_T0 / Werkzeug_A4T_T0_welt.step meinen Platz X 177 = T2. | AP3 | umbenennen bei nächster Schnittstellenänderung |
| P3 | schnittstellen.yaml `stand: 2026-12-06`, Änderungen bis 09.12. | Pflege | Datum mitführen |
| P3 | assembly/cache: 12-06 und 12-07 veraltet (~450 MB). | – | nach OK löschen |

## Ideen
1. Purge/Abstreifer hinten: Durch Bett −24,5 ist hinter der Platte (Y 330…347, X ~100…350) Platz neben der Sexball. Silikonbürste + Abstreifkante für jeden Werkzeugwechsel (Ooze), Anfahrt ohnehin von hinten.
2. Werkzeugerkennung im Dock: Hall-Sensor hinter einem Dock-Magneten je Pad -> „Werkzeug sitzt“ vor dem Lösen/Abfahren.
3. Hitzeliste 90 °C: alle Druckteile im Referenzmodell (WW-G2, Shuttle, Monolith, Sexball-Halter) mit Material erfassen.
4. Gesamtprüfung automatisch (git pre-push-Hook, `assembly/build.py`), damit der Bericht nie veraltet.
