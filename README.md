# Flyfare Deal-Finder

Prüft jeden Tag automatisch Flugpreise ab Frankfurt zu 28 Zielen – Türkei, Europa und Fernreisen
und zeigt alle Flüge, die deutlich unter ihrem normalen Preis liegen (Grenzen je Region).

## So funktioniert es

1. Zweimal am Tag startet GitHub das Programm (kostenlos, dein Computer muss nicht an sein).
2. **Kostenloser Scan** über Travelpayouts: alle Ziele, jeweils die nächsten 12 Monate.
   Daraus wird auch die Saison je Ziel berechnet (welche Monate teuer/günstig sind).
   Kandidat wird ein Preis, der deutlich unter früheren Scans desselben Reisemonats liegt
   oder deutlich billiger ist als die anderen Tage im selben Monat.
3. **Live-Prüfung** über SerpApi (Google Flights): zuerst die Kandidaten, dann die normale
   Runde. Google liefert den Preisverlauf (vergangene Preise für genau diese Daten) und die
   normale Preisspanne. Der niedrigere Wert gilt als Normalpreis. Je nach Region ist der Flug
   dann ein „Guter Preis“, „Top-Deal“ oder „Fehlerpreis“ (Grenzen in `config.py` unter `REGIONS`).
4. Alles wird in `data/` gespeichert, die Übersicht landet in `docs/index.html`
   und wird als Webseite veröffentlicht.

## Einrichtung (einmalig, ca. 15 Minuten)

1. **GitHub-Konto** anlegen (kostenlos) auf github.com.
2. **Neues Repository** erstellen: Name `flyfare-dealfinder`.
   Hinweis: Die Übersicht als Webseite (GitHub Pages) geht im kostenlosen Plan nur
   bei einem **öffentlichen** Repository. Dein SerpApi-Schlüssel bleibt trotzdem geheim,
   sichtbar wären nur die Preise. Willst du es privat, siehst du die Übersicht als Datei.
3. **Dateien hochladen**: „Add file“ → „Upload files“ → den ganzen Inhalt dieses
   Ordners hineinziehen. Wichtig: Der Ordner `.github` muss mit hoch. Falls er fehlt:
   „Add file“ → „Create new file“, als Namen `.github/workflows/dealfinder.yml`
   eintippen und den Inhalt der Datei hineinkopieren.
4. **Schlüssel hinterlegen**: Settings → Secrets and variables → Actions →
   „New repository secret“:
   - `SERPAPI_KEY` = Schlüssel aus dem SerpApi-Dashboard („Your private API key“)
   - `TRAVELPAYOUTS_TOKEN` = Token aus Travelpayouts → Profil → API token
5. **Webseite einschalten**: Settings → Pages → Source: „Deploy from a branch“,
   Branch `main`, Ordner `/docs`.
6. **Erster Lauf**: Reiter „Actions“ → „Flyfare Deal-Finder“ → „Run workflow“.
7. Die Übersicht findest du danach unter
   `https://DEIN-NAME.github.io/flyfare-dealfinder/`.

## Wie viele Suchen?

- Der Scan über Travelpayouts ist kostenlos: 336 Abfragen pro Lauf.
- SerpApi kostenlos: 250 Suchen im Monat → 4 Live-Prüfungen pro Lauf, 2 Läufe am Tag
  (Morgen- und Abendlauf prüfen verschiedene Ziele und Reisedaten).
- Mit bezahltem SerpApi-Plan unter Settings → Secrets and variables → Actions → Variables
  eine Variable `MAX_SEARCHES` mit z. B. `80` anlegen.

## Anpassen

Alles Wichtige steht in `dealfinder/config.py`: Ziele, Stufen, Reisezeiträume,
Rabatt-Grenzen je Region, Saison-Grenzen, Familiengröße.

## Auf dem eigenen Computer testen

```
python -m unittest discover -s tests   # Tests
python -m dealfinder demo              # Vorschau mit erfundenen Daten -> docs/demo.html
python -m dealfinder budget            # Suchen pro Monat
SERPAPI_KEY=... python -m dealfinder run
```
