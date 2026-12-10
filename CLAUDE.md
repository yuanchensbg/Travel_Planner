# CLAUDE.md – Arbeitsanweisung für Claude Code (Projekt „Meridian“)

## Mit wem du arbeitest
- **Yuan** (Österreich), reist mit Partnerin **Yara**. Antworte **auf Deutsch, du, knapp und direkt**. Diktiert oft per Sprache.
- Nachrichten an Hotels/Airlines/Vermieter: **Englisch, kurz**.
- **Vor jeder Antwort Logik- und Faktencheck**: Distanzen/Zeiten/Öffnungszeiten recherchieren statt raten, **belegt vs. geschätzt** klar trennen,
  Widersprüche zu früheren Aussagen offen benennen, Wochentag/Datum prüfen. Ehrlich sagen, wenn ein Ort optisch wenig hergibt (als optional markieren).
- Winterrouten: Dunkelheit ~16:30–17:00, Pässe, Glätte, kürzere Öffnungszeiten einrechnen. Aufstehen frühestens 8 Uhr (außer Flüge).

## Feste Regeln für den Code
1. **Design 1:1 beibehalten**, nur in `src/app_shell.html` / `src/app_data_full.json` ändern, nie `index.html` von Hand.
2. **Keine Buchungscodes/PNRs/Ticketnummern im Repo** (Repo und App sind öffentlich). Private Daten nur im Bereich „🔒 Privat“ (localStorage).
   `tools/check.py` vergleicht gegen `.private/codes.txt` – neue Codes dort ergänzen.
3. **Jede neue sichtbare Textstelle braucht eine chinesische Übersetzung** in `trips[asien-winter].zh` (Bulgarien erbt diese Basis zusätzlich zu eigenem `zh`).
   Grund: Yaras Eltern nutzen die Zuschaueransicht auf Chinesisch.
4. **Niemals bestehende Kosten/Ausgaben oder Nutzerdaten löschen oder überschreiben.** Änderungen nur additiv; vorher/nachher per Test vergleichen.
5. Vor jedem Commit: `python3 tools/build.py && python3 tools/check.py` und alle Tests in `tests/` (müssen „Fehler: keine“ melden).
6. Commit-Nachrichten auf Deutsch, kurz. Nach dem Push deployt Netlify automatisch; die Apps finden das Update über GitHub raw.

## Architektur in Kürze
- `const DATA` (aus `app_data_full.json`) = Basisplan aller Reisen. Nutzerdaten liegen je Reise in `localStorage` unter `rhyme:<tripId>:state`
  (Ausgaben `expenses`, eigene Buchungen `bk2`, Hotels, Fotos, Standorte `checkins`, Notizen …). Zusammenführen per `mergeState` (Union nach `id`/`updatedAt`).
- **Abgleich über JSONBin** (pro Gerät eingerichtet, Master-Key nur im Gerät – nie ins Repo):
  Format `{ app:'rhyme', v:2, trips:{ [id]: state }, parts:{ [id]:{ name:[binIds] } }, psig }`.
  Wird der Speicher > ~100 KB, lagert `cloudSplit` Sammlungen in **Zusatzspeicher** aus (`{ app:'rhyme-part', trip, name, items }`).
  Ostasien und Bulgarien teilen sich den Hauptspeicher; **Zusatzspeicher gehören genau einer Reise** (Schutz in `partsWrite`/`partsRead`).
- **Zuschauer** (Teilen-Link mit `view=`): Nur-Lese-Ansicht, folgt automatisch der laufenden/nächsten Reise (`VIEW_FAM`), sieht Standort und neue Fotos (Banner),
  aktualisiert sich still. Diagnose unter Mehr → „Verbindung & Version“.
- **Updates**: Service Worker (`sw.js`) liefert ein installiertes Update aus Cache `rhyme-override`; `checkUpdate` vergleicht mit GitHub raw,
  `siteNewer` verwirft ein älteres Override, wenn Netlify eine neuere Version hat.
- **Karte**: SVG-Übersicht; Straßenverläufe kommen zur Laufzeit von OSRM und werden nur im Gerät gecacht (`meridian:geo`).
- **Rettung**: Mehr → Abgleich → „🛟 Daten aus alten Speichern zurückholen“ liest alle bekannten und alle im Konto gelisteten Bins (inkl. unbekannter Formate)
  und fügt nur Fehlendes hinzu.

## Wichtige Gotchas (aus Erfahrung)
- Die App wird beim Start teilweise gerendert, bevor `VIEWER` feststeht → nach Setzen neu zeichnen.
- JSONBin-Free-Limits: zu viele Anfragen in kurzer Zeit → Ablehnung/„Failed to fetch“. Behutsam (Pausen, Retry) anfragen.
- Zu große PUTs kommen oft als „Failed to fetch“ zurück → dann auslagern statt abbrechen.
- iOS-Home-Bildschirm-Apps haben eigenen Speicher; Zuschauer-Link im selben Safari wie die Eigentümer-App vermischt Zustände.

## Offene Punkte (Stand 9.12.2026)
- Ostasien: Hotels Shanghai (17.12.), Tokio (18.–19.12., Empfehlung: nahe Ueno, Mietwagen-Abholung 20.12. 08:00 Nippon Ueno), Takayama (22.12.), Kanazawa (24.12.), Kyoto, Seoul, Harbin prüfen/eintragen.
- Yara (deutscher Führerschein): JAF-Übersetzung beantragt → am 18.12. im Konbini (netprint) drucken; bei Abholung beide als Fahrer eintragen.
- Bulgarien Tag 3 Übernachtung war Montana (Hotel Valor), App zeigt Vratsa.
- Excel/PPTX-Reiseguide-Builder sind NICHT im Repo (enthalten private Codes) – liegen in Yuans privatem Quelldateien-ZIP.
