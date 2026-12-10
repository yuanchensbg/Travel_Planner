# Meridian – Reise-App

Eine einzelne HTML-Datei (`index.html`) als installierbare Web-App (PWA) für die Reisen von Yuan & Yara:
**Winter in Ostasien** (16.12.2026–13.1.2027), **Bulgarien im Winter** (Dez. 2026) und **Mundo Maya** (abgeschlossen).

- Live: über die bestehende Netlify-Adresse (deployt automatisch bei jedem Push auf `main`).
- In-App-Update: Die App prüft `https://raw.githubusercontent.com/yuanchensbg/Travel_Planner/main/index.html`.
  Deshalb muss die gebaute `index.html` **immer im Repo-Stamm** liegen.

## Aufbau
| Pfad | Inhalt |
|---|---|
| `src/app_shell.html` | gesamter App-Code (HTML/CSS/JS), Platzhalter `__DATA__` und `__VERSION__` |
| `src/app_data_full.json` | **Hauptquelle aller Reisedaten** (Tage, Programm, Buchungen, Übersetzungen `zh`) |
| `src/static/` | Vorlagen für sw.js, Manifest, Icons |
| `tools/build.py` | baut `index.html` + Kalender (`*.ics`) |
| `tools/check.py` | Syntax, doppelte Funktionen, **keine privaten Codes** im Repo |
| `tests/` | Playwright-Browsertests (Ostasien, Zuschauer, Bulgarien, private Daten) |
| `index.html`, `sw.js`, `manifest.webmanifest`, `icon-*.png`, `*.ics` | was Netlify ausliefert |
| `.private/codes.txt` | **nicht im Repo** (gitignored): Liste privater Buchungscodes für die Prüfung |

## Ablauf
```bash
python3 tools/build.py      # baut index.html (+ Kalender)
python3 tools/check.py      # muss mit Exit 0 enden
python3 tests/t_ph.py && python3 tests/t_bg.py && python3 tests/t_priv.py   # alle "Fehler: keine"
git add -A && git commit -m "…" && git push
```
Voraussetzungen: Python 3, Node (für `node --check`), Playwright (`pip install playwright && playwright install chromium`).
