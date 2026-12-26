"""Baut die Kontroll-Übersicht als eine HTML-Datei (für GitHub Pages)."""
from __future__ import annotations

from pathlib import Path

from . import config
from .cards import candidate_rows, de_date, deal_card, e, latest_rows, season_rows, watch_card
from .style import CSS, LOGO


def rules_text() -> str:
    return " · ".join(f"{e(n)}: Guter Preis ab {round(t['gut'] * 100)} %, Top-Deal ab {round(t['top'] * 100)} %, "
                      f"Fehlerpreis ab {round(t['fehler'] * 100)} %"
                      for n, t in config.REGIONS.items())


def build(out: Path, deals: list[dict], history: list[dict], now: str, demo: bool,
          candidates: list[dict] | None = None, season_prof: dict | None = None,
          watches: list[dict] | None = None) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    dests_seen = len({h["dest"] for h in history})
    banner = '<p class="demo">Beispieldaten – nur zur Vorschau. Diese Preise sind erfunden.</p>' if demo else ""
    deals_html = "".join(deal_card(d) for d in deals) or (
        '<div class="empty">Noch keine Deals gefunden. Sobald ein Flug deutlich unter seinem '
        'Normalpreis liegt, erscheint er hier.</div>')
    watch_html = "".join(watch_card(w) for w in (watches or [])) or (
        '<div class="empty">Noch keine Kundenreisen. Neue Reisen trägst du in data/watches.json ein.</div>')
    top = sum(1 for d in deals if d.get("tier") in ("Top-Deal", "Fehlerpreis"))
    srows = season_rows(season_prof or {})
    season_html = (f'<div class="tbl"><table><thead><tr><th>Ziel</th><th>Hochsaison (teurer)</th>'
                   f'<th>Nebensaison (günstiger)</th></tr></thead><tbody>{srows}</tbody></table></div>'
                   ) if srows else '<div class="empty">Noch keine Saisondaten – kommen nach dem ersten Scan.</div>'
    cand = candidate_rows(candidates or [])
    cand_html = (f'<div class="tbl"><table><thead><tr><th>Ziel</th><th>Reisedaten</th><th>Preis</th><th>Üblich</th>'
                 f'<th>Günstiger</th><th>Airline</th><th></th></tr></thead><tbody>{cand}</tbody></table></div>'
                 ) if cand else '<div class="empty">Keine Vorab-Treffer im letzten Scan.</div>'
    table = latest_rows(history)
    table_html = (f'<div class="tbl"><table><thead><tr><th>Ziel</th><th>Reisedaten</th><th>Preis</th>'
                  f'<th>Normal laut Google</th><th>Einschätzung</th><th>Airline</th><th>Geprüft</th></tr></thead>'
                  f'<tbody>{table}</tbody></table></div>') if table else '<div class="empty">Noch keine Preise gespeichert.</div>'
    page = f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Flyfare Deal-Übersicht</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
<header>{LOGO}<span class="muted small">Stand: {de_date(now)} {now[11:16]} UTC</span></header>
{banner}
<h1>Deal-Übersicht ab {e(config.ORIGIN_NAME)}</h1>
<p class="muted">Nur für dich: Hier landen alle Flüge, die deutlich unter ihrem Normalpreis liegen. Der Normalpreis kommt aus Googles Preisverlauf für genau diese Reisedaten (vergangene Preise) und Googles Preisspanne – es zählt der niedrigere Wert. Verschickt werden nur Top-Deals und Fehlerpreise.</p>
<p class="muted small">Regeln: {rules_text()}</p>
<div class="stats">
  <div class="stat"><b>{top}</b><span class="muted small">Top-Deals &amp; Fehlerpreise</span></div>
  <div class="stat"><b>{len(deals) - top}</b><span class="muted small">gute Preise</span></div>
  <div class="stat"><b>{len(history)}</b><span class="muted small">gespeicherte Preise</span></div>
  <div class="stat"><b>{dests_seen} / {len(config.DESTINATIONS)}</b><span class="muted small">Ziele schon geprüft</span></div>
</div>
<h2>Preiswächter – Kundenreisen</h2>
<p class="muted small">Jede Reise wird mindestens einmal am Tag geprüft. Bei „jetzt melden“ die Nachricht kopieren und dem Kunden per WhatsApp schicken.</p>
<div class="deals">{watch_html}</div>
<h2>Aktuelle Deals</h2>
<div class="deals">{deals_html}</div>
<h2>Vorab-Treffer aus dem Scan</h2>
<p class="muted small">Kostenloser Scan über alle Ziele und Monate. Diese Preise sind zwischengespeichert und noch nicht live geprüft – die besten werden automatisch nachgeprüft und landen oben, wenn sie stimmen.</p>
{cand_html}
<h2>Letzter Preis je Ziel</h2>
{table_html}
<h2>Saison je Ziel</h2>
<p class="muted small">Berechnet aus den Preisen der nächsten 12 Monate: welche Reisemonate pro Ziel deutlich teurer oder günstiger sind als üblich.</p>
{season_html}
</div>
</body>
</html>"""
    out.write_text(page, encoding="utf-8")
