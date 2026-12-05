# voron-toolchanger

Voron 2.4 350 mit StealthChanger (LDO-CNC-Shuttle), 5× A4T, Monolith AWD, eigener Dockleiste und Sexball-Kalibrierung.

```bash
source .venv/bin/activate
python parts/rueckwand/build.py      # ein Teil bauen
python assembly/build.py             # Gesamtmontage + Kollisionsprüfung -> assembly/out/pruefbericht.md
```
Regeln und Aufbau: [CLAUDE.md](CLAUDE.md). Gemeinsame Maße: [interfaces/schnittstellen.yaml](interfaces/schnittstellen.yaml).

| Teil | AP | Rev | Quelle |
|---|---|---|---|
| dockleiste | AP2 | C | Legacy (released/) |
| werkzeug_a4t | AP3 | C | Legacy (released/) |
| sexball | AP4 | A | build.py |
| rueckwand | AP5 | A | build.py |
