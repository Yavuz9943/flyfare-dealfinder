"""Baut die Kontroll-Übersicht als eine HTML-Datei (für GitHub Pages)."""
from __future__ import annotations

import datetime as dt
import html
import urllib.parse
from pathlib import Path

from . import config
from .style import CSS, LOGO


def e(x) -> str:
    return html.escape("" if x is None else str(x))


def de_date(iso: str) -> str:
    d = dt.date.fromisoformat(iso[:10])
    return d.strftime("%d.%m.%Y")


def fallback_link(r: dict) -> str:
    q = f"Flights from {r['origin']} to {r['dest']} on {r['outbound']} through {r['inbound']}"
    return "https://www.google.com/travel/flights?" + urllib.parse.urlencode({"q": q, "hl": "de", "curr": "EUR"})


def deal_card(d: dict) -> str:
    link = d.get("link") or fallback_link(d)
    stops = "Direktflug" if d.get("stops") == 0 else (f"{d['stops']} Umstieg" if d.get("stops") == 1 else
                                                     (f"{d['stops']} Umstiege" if d.get("stops") else ""))
    extra = " · ".join(x for x in [e(d.get("airline")), stops] if x)
    return f"""
<article class="deal">
  <span class="badge">−{round(d['discount'] * 100)} %</span>
  <span class="route">{e(config.ORIGIN_NAME)} ⇄ {e(d['dest_name'])}</span>
  <span class="price">{round(d['price'])} €<s>sonst ca. {e(d['normal_price'])} €</s></span>
  <span class="small">{de_date(d['outbound'])} – {de_date(d['inbound'])}{(' · ' + extra) if extra else ''}</span>
  <span class="small muted">Für {config.FAMILY_SIZE} Personen ca. {e(d['family_saving'])} € gespart · Basis: {e(d['basis'])} · gefunden {de_date(d['checked_at'])}</span>
  <a class="btn" href="{e(link)}" target="_blank" rel="noopener">Bei Google Flights prüfen</a>
</article>"""


def latest_rows(history: list[dict]) -> str:
    latest = {}
    for h in history:
        if h["dest"] not in latest or h["checked_at"] > latest[h["dest"]]["checked_at"]:
            latest[h["dest"]] = h
    rows = []
    rank = {code: i for i, code in enumerate(config.DESTINATIONS)}
    for h in sorted(latest.values(), key=lambda r: rank.get(r["dest"], 999)):
        lo, hi = h.get("typical_low"), h.get("typical_high")
        rng = f"{round(lo)}–{round(hi)} €" if lo and hi else "–"
        level = {"low": "günstig", "typical": "normal", "high": "teuer"}.get(h.get("price_level") or "", "–")
        cls = ' class="low"' if h.get("price_level") == "low" else ""
        price = f"{round(h['price'])} €" if h.get("price") else "–"
        rows.append(
            f"<tr><td>{e(h['dest_name'])} ({e(h['dest'])})</td><td>{de_date(h['outbound'])} – {de_date(h['inbound'])}</td>"
            f"<td class=\"num\">{price}</td><td class=\"num\">{rng}</td><td{cls}>{level}</td>"
            f"<td>{e(h.get('airline') or '–')}</td><td>{de_date(h['checked_at'])}</td></tr>"
        )
    return "\n".join(rows)


def candidate_rows(cands: list[dict]) -> str:
    rows = []
    for c in cands:
        link = fallback_link({"origin": config.ORIGIN, **c})
        rows.append(
            f"<tr><td>{e(c['dest_name'])} ({e(c['dest'])})</td><td>{de_date(c['outbound'])} – {de_date(c['inbound'])}</td>"
            f"<td class=\"num\">{round(c['price'])} €</td><td class=\"num\">{e(c['usual'])} €</td>"
            f"<td class=\"low\">−{round(c['scan_discount'] * 100)} %</td><td>{e(c.get('airline') or '–')}</td>"
            f"<td><a href=\"{e(link)}\" target=\"_blank\" rel=\"noopener\">prüfen</a></td></tr>"
        )
    return "\n".join(rows)


def build(out: Path, deals: list[dict], history: list[dict], now: str, demo: bool,
          candidates: list[dict] | None = None) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    dests_seen = len({h["dest"] for h in history})
    banner = '<p class="demo">Beispieldaten – nur zur Vorschau. Diese Preise sind erfunden.</p>' if demo else ""
    deals_html = "".join(deal_card(d) for d in deals) or (
        '<div class="empty">Noch keine Deals gefunden. Sobald ein Flug mindestens '
        f'{round(config.MIN_DISCOUNT * 100)} % unter dem Normalpreis liegt, erscheint er hier.</div>')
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
<p class="muted">Nur für dich: Hier landen alle Flüge, die mindestens {round(config.MIN_DISCOUNT * 100)} % unter dem normalen Preis liegen. Prüfe jeden Deal kurz bei Google Flights, bevor du ihn verschickst.</p>
<div class="stats">
  <div class="stat"><b>{len(deals)}</b><span class="muted small">aktive Deals</span></div>
  <div class="stat"><b>{len(history)}</b><span class="muted small">gespeicherte Preise</span></div>
  <div class="stat"><b>{dests_seen} / {len(config.DESTINATIONS)}</b><span class="muted small">Ziele schon geprüft</span></div>
</div>
<h2>Aktuelle Deals</h2>
<div class="deals">{deals_html}</div>
<h2>Vorab-Treffer aus dem Scan</h2>
<p class="muted small">Kostenloser Scan über alle Ziele und Monate. Diese Preise sind zwischengespeichert und noch nicht live geprüft – die besten werden automatisch nachgeprüft und landen oben, wenn sie stimmen.</p>
{cand_html}
<h2>Letzter Preis je Ziel</h2>
{table_html}
</div>
</body>
</html>"""
    out.write_text(page, encoding="utf-8")
