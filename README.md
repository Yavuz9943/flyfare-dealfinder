# Flyfare Deal-Finder

Prüft jeden Tag automatisch Flugpreise ab Frankfurt zu 41 türkischen Zielen
und zeigt alle Flüge, die mindestens 25 % unter dem normalen Preis liegen.

## So funktioniert es

1. Jeden Morgen startet GitHub das Programm (kostenlos, dein Computer muss nicht an sein).
2. Es fragt über SerpApi die Google-Flights-Preise ab – wichtige Ziele täglich,
   kleinere seltener, jeden Tag mit anderen Reisedaten.
3. Google liefert zu jedem Flug die normale Preisspanne. Liegt der Preis mindestens
   25 % darunter, ist es ein Deal.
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
   „New repository secret“. Name: `SERPAPI_KEY`, Wert: dein Schlüssel aus dem
   SerpApi-Dashboard („Your private API key“).
5. **Webseite einschalten**: Settings → Pages → Source: „GitHub Actions“.
6. **Erster Lauf**: Reiter „Actions“ → „Flyfare Deal-Finder“ → „Run workflow“.
7. Die Übersicht findest du danach unter
   `https://DEIN-NAME.github.io/flyfare-dealfinder/`.

## Wie viele Suchen?

- Kostenloser SerpApi-Plan: 250 Suchen im Monat → Standard sind 8 Suchen pro Tag.
  Dann kommt jedes Ziel ungefähr alle 5 Tage dran.
- Alle 41 Ziele nach Plan brauchen ca. 700 Suchen im Monat → bezahlter Plan.
  Dann unter Settings → Secrets and variables → Actions → Variables eine Variable
  `MAX_SEARCHES` mit z. B. `30` anlegen.

## Anpassen

Alles Wichtige steht in `dealfinder/config.py`: Ziele, Stufen, Reisezeiträume,
Deal-Grenze (25 %), Familiengröße.

## Auf dem eigenen Computer testen

```
python -m unittest discover -s tests   # Tests
python -m dealfinder demo              # Vorschau mit erfundenen Daten -> docs/demo.html
python -m dealfinder budget            # Suchen pro Monat
SERPAPI_KEY=... python -m dealfinder run
```
