# Legacy-Quellstand (Cloud-Sitzung bis 05.12.2026)

Unveränderte Skripte und Zwischen-BREPs, mit denen der freigegebene Stand in `../released/` erzeugt wurde.
Die Skripte verwenden absolute Pfade `/home/claude/{c1,c5,dock,alu,scripts}/…` und laufen nur, wenn diese Ordnerstruktur
nachgebildet wird (z. B. `ln -s` der Unterordner nach /home/claude). Sie lesen **nicht** aus `interfaces/schnittstellen.yaml`.

Aufgabe des zuständigen Arbeitspakets: auf `vtc` portieren (`../build.py` nach dem Muster von `parts/sexball/build.py`),
Konstanten durch `S('…')` aus der Schnittstellendatei ersetzen, Ergebnis gegen `../released/` vergleichen
(Volumen/Hüllquader je Körper), danach diesen Ordner löschen.
