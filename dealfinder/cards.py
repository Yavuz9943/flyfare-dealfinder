"""Bausteine der Übersicht: Deal-Karten und Tabellenzeilen."""
from __future__ import annotations

import datetime as dt
import html
import urllib.parse

from . import config, core, season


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
    t = d.get("tier") or "Guter Preis"
    tags = [f'<span class="tag t{core.TIER_ORDER.get(t, 2)}">{e(t)}</span>']
    if d.get("season") == "Hochsaison":
        tags.append('<span class="tag hot">in der Hochsaison</span>')
    elif d.get("season"):
        tags.append(f'<span class="tag">{e(d["season"])}</span>')
    if d.get("record_low"):
        tags.append(f'<span class="tag hot">tiefster Preis seit {e(d.get("hist_days"))} Tagen</span>')
    return f"""
<article class="deal">
  <div class="tags">{''.join(tags)}</div>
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
        if h["dest"] not in config.DESTINATIONS:  # Ziel inzwischen entfernt
            continue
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
            f"<td class=\"low\">−{round(c['scan_discount'] * 100)} % <span class=\"muted\">({e(c.get('why', ''))})</span></td><td>{e(c.get('airline') or '–')}</td>"
            f"<td><a href=\"{e(link)}\" target=\"_blank\" rel=\"noopener\">prüfen</a></td></tr>"
        )
    return "\n".join(rows)


def season_rows(prof: dict) -> str:
    rows = []
    for code, (name, _) in config.DESTINATIONS.items():
        if code not in prof:
            continue
        high, low = season.summary(code, prof)
        rows.append(f"<tr><td>{e(name)} ({e(code)})</td><td>{e(high)}</td><td>{e(low)}</td></tr>")
    return "\n".join(rows)


def watch_card(w: dict) -> str:
    """Karte je Kundenreise mit Empfehlung und fertiger WhatsApp-Nachricht."""
    cls = {"Jetzt buchen": "t0", "Noch warten": "", "Beobachten": "t2"}.get(w.get("rec"), "")
    persons = w.get("persons", 1)
    price = f"{round(w['price'])} € p. P." if w.get("price") else "kein Preis"
    total = f" · {round(w['price'] * persons)} € gesamt" if w.get("price") and persons > 1 else ""
    alert = '<span class="tag hot">jetzt melden</span>' if w.get("alert") else ""
    return f"""
<article class="deal">
  <div class="tags"><span class="tag {cls}">{e(w.get('rec'))}</span>{alert}<span class="tag">{e(w['watch_id'])}</span></div>
  <span class="route">{e(config.ORIGIN_NAME if w.get('origin') == config.ORIGIN else w.get('origin'))} ⇄ {e(w['dest_name'])}</span>
  <span class="price">{price}<s>{('üblich ca. ' + str(w['usual']) + ' €') if w.get('usual') else ''}</s></span>
  <span class="small">{de_date(w['outbound'])} – {de_date(w['inbound'])} · {persons} Pers.{total}</span>
  <span class="small muted">{e(w.get('reason'))} · geprüft {de_date(w['checked_at'])}</span>
  <textarea class="msg" readonly rows="6">{e(w.get('message'))}</textarea>
</article>"""
