> Stand Repo (05.12.2026): Arbeitsablauf, Ordner und Regeln stehen in CLAUDE.md. Pfadangaben „Voron 2.4/…“ beziehen sich auf den alten Mac-Ordner (Archiv, SolidCraft-Modell); das zugehörige Teil liegt jetzt unter parts/<teil>/ im Repo.

# Übergabe AP5 – Gehäuse / Rückwand / Tür

Vorher lesen: 00_Projektuebersicht_und_Regeln.md, claude/voron/gehaeuse-konzept-a.md

## Ziel
Kammer bis 90 °C, geringe Wärmeverluste, Optik wie ein Seriengerät: runde Kanten, keine sichtbaren Profile.

## ON HOLD (Tim, 06.12.2026)
- „Gehaeuse Konzept A“ (Umrandung) und „Fronttuer Konzept A“: Idee gut, aber noch nicht optimal. Tim überarbeitet sie später selbst. Bis dahin nicht weiterentwickeln.
- Im Hauptmodell ausgeblendet (nicht gelöscht), Komponenten umbenannt in „Gehaeuse Konzept A (ON HOLD)“ / „Fronttuer Konzept A (ON HOLD)“.
- Nicht betroffen: Backplate Alu 3 mm (parts/rueckwand), Chassis-Erweiterung / Top Hat, Fanny Pack.
- Die offenen Aufgaben 1–4 unten ruhen damit ebenfalls.

## Konzept B (09.12.2026, ersetzt Konzept A)
- Tims Vorgaben: einfache Wand Plexiglas o. ä. 2–5 mm, temperaturfest, dünne Randdichtung; Rundkanten wie H2C, auf Schraubsockel geknackt; Fronttür ohne großen Absatz, kleiner Absatz durch Überlappung der Rundkanten über die Scheiben; Display auf angenehmer Höhe, neigbar. Erst Renderings.
- Umsetzung parts/gehaeuse (build.py, render.py, schnitt.py), Renderings out/render/. PC statt PMMA (PMMA nur ~80 °C Dauer).
- Rückwand = Alu-Backplate (parts/rueckwand), Kappe hinten steht 13 mm davor (Rundung muss die Plattenecke umschließen), Leibung schließt den Spalt.
- Offen: Tims Feedback zu Optik/Displaylage; danach Schnittstelle (Hülle, Rastsockel-Raster), Segmentierung der Kappen für H2C, Scharnier, Dach abnehmbar, Kammerheizung/Filter, Sockel-Elektronik (AP6).

## Stand (Konzept A, 29.11.)
- **Im Hauptmodell:** „Gehaeuse Konzept A“ (Occ 2280), „Fronttuer Konzept A“ (Occ 2277, ausgeblendet), Backplate Alu 3 mm (Occ 665), Fanny Pack (Occ 712), Chassis-Erweiterung / Top Hat (Occ 622).
- **Material:** PC-Paneele, gedämmte Rückwand (Basotect + Alu-Deckblech), Eckprofile R25, Sockel mit Elektronikraum.
- **Verglasung:** Empfehlung 2+4+2 oder einfach 4 mm. Tim hält 14 mm für unnötig. Das Modell hat noch 14 mm.
- **Dateien:** 05_Gehaeuse_Rueckwand/ (Gehaeuse_KonzeptA.step, _Tuer.step, Renderings, Rueckwand_Ausschnitt_Vergleich.png, FannyPack_Umbilical.step).

## Offene Aufgaben
1. Verglasungsdicke mit Tim festlegen, Modell anpassen (Hülle wird schmaler).
2. Scheibenhalterung ins Modell übernehmen: Nuten, Haltestege M5 + Nutenstein, Bodenleiste, Türrahmen, Dichtungen.
3. Tür: Anschlag links bestätigen, Scharnierzapfen, SH-Magnetverschluss, Dichtungsprofil.
   - Die Sexball-Probe (AP4) sitzt vorn links nahe der Tür. Zugang zum Abnehmen des Trägers einplanen.
4. Dach: Doppel-PC oder gedämmt. Kammerheizung, Nevermore-Filter, Bodendämmung zur Elektronik.
5. Rear-P-Stationen (falls AP1 sie wählt) ragen eventuell in die Rückwand: Freiraum prüfen.

## Hinweise
- Engste Stellen: Z-Lagerblöcke / Gantry bei X −78,3/432,3 → 1,7 mm zur Seitenwand.
- Frontrahmen ist an Dock-Strebe und Dockleiste ausgespart (AP2).
- Skripte: encl/ im Skript-Archiv.

## Schnittstellen
- AP2: Front.
- AP1: Rear-Stationen.
- AP6: Sockel, Elektronik, Lüftung.
