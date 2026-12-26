"""Kostenloser Vorfilter: Travelpayouts liefert pro Abfrage die günstigsten
Hin- und Rückflüge eines ganzen Monats. Daraus suchen wir Kandidaten, die
danach mit SerpApi (live, mit Googles Preisspanne) nachgeprüft werden."""
from __future__ import annotations

import datetime as dt
import json
import statistics
import time
import urllib.parse
import urllib.request

from . import config


def months_ahead(today: dt.date, n: int) -> list[str]:
    out, y, m = [], today.year, today.month
    for _ in range(n):
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m > 12:
            y, m = y + 1, 1
    return out


def fetch_month(dest: str, month: str, token: str) -> list[dict]:
    params = {
        "origin": config.ORIGIN,
        "destination": dest,
        "departure_at": month,
        "one_way": "false",
        "currency": "eur",
        "sorting": "price",
        "limit": 100,
    }
    req = urllib.request.Request(
        config.TRAVELPAYOUTS_URL + "?" + urllib.parse.urlencode(params),
        headers={"X-Access-Token": token, "Accept-Encoding": "identity"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data.get("data") or []


def cheapest(offers: list[dict]) -> dict | None:
    """Günstigstes Angebot mit Hin- und Rückflug und gültigen Daten."""
    ok = [o for o in offers
          if isinstance(o.get("price"), (int, float)) and o.get("departure_at") and o.get("return_at")]
    return min(ok, key=lambda o: o["price"]) if ok else None


def valid(offers: list[dict]) -> list[dict]:
    return [o for o in offers
            if isinstance(o.get("price"), (int, float)) and o.get("departure_at") and o.get("return_at")]


def trip_days(o: dict) -> int:
    d1 = dt.date.fromisoformat(o["departure_at"][:10])
    d2 = dt.date.fromisoformat(o["return_at"][:10])
    return (d2 - d1).days


def similar(offer: dict, others: list[dict]) -> list[dict]:
    """Nur Angebote mit ähnlicher Reisedauer (±25 %, mind. ±2 Tage) –
    ein Kurztrip wird nicht mit einem Monat Aufenthalt verglichen."""
    n = trip_days(offer)
    tol = max(2, round(n * 0.25))
    return [o for o in others if abs(trip_days(o) - n) <= tol]


def to_row(dest: str, month: str, offer: dict, checked_at: str, others: list[dict] | None = None) -> dict:
    """Bestpreis des Monats; dazu der Median der anderen Angebote im Monat
    mit ähnlicher Reisedauer (andere Tage), um Ausreißer-Tage zu erkennen."""
    prices = sorted(o["price"] for o in similar(offer, others or []))
    return {
        "month_median": statistics.median(prices) if len(prices) >= config.SCAN_MIN_OFFERS else None,
        "offers": len(prices),
        "checked_at": checked_at,
        "dest": dest,
        "month": month,
        "price": offer["price"],
        "outbound": offer["departure_at"][:10],
        "inbound": offer["return_at"][:10],
        "airline": offer.get("airline"),
        "transfers": offer.get("transfers"),
    }


def scan(token: str, today: dt.date, checked_at: str, pause: float = 0.15) -> tuple[list[dict], int]:
    rows, errors = [], 0
    months = months_ahead(today, config.SCAN_MONTHS_AHEAD)
    for dest in config.DESTINATIONS:
        for month in months:
            try:
                offers = valid(fetch_month(dest, month, token))
                best = cheapest(offers)
            except Exception as e:  # Netzwerk, Limit, kaputte Antwort
                errors += 1
                print(f"  Scan {dest} {month}: Fehler – {e}")
                continue
            if best:
                row = to_row(dest, month, best, checked_at, offers)
                if row["outbound"] > today.isoformat():
                    rows.append(row)
            time.sleep(pause)
    return rows, errors


def usual_price(dest: str, month: str, rows: list[dict]) -> float | None:
    """Üblicher Preis = Median früherer Scans desselben Ziels im selben Reisemonat.
    So wird Juli mit Juli verglichen und Nebensaison nicht für einen Deal gehalten."""
    prices = [r["price"] for r in rows if r["dest"] == dest and r["month"] == month]
    return statistics.median(prices) if len(prices) >= config.SCAN_MIN_POINTS else None


def candidates(current: list[dict], history: list[dict]) -> list[dict]:
    """Scan-Treffer, die deutlich unter dem üblichen Preis liegen. Zwei Vergleiche:
    1. gegen frühere Scans desselben Ziels im selben Reisemonat (Preissturz)
    2. gegen die anderen Tage im selben Monat (Ausreißer-Tag)
    Es zählt der größere Rabatt."""
    out = []
    for r in current:
        gut = config.REGIONS[config.region(r["dest"])]["gut"]
        checks = []
        usual = usual_price(r["dest"], r["month"], history)
        if usual:
            checks.append((1 - r["price"] / usual, usual, "Preissturz ggü. Vortagen"))
        if r.get("month_median"):
            checks.append((1 - r["price"] / r["month_median"], r["month_median"], "billigster Tag im Monat"))
        if not checks:
            continue
        discount, base, why = max(checks)
        if discount >= gut:
            out.append({**r, "usual": round(base), "scan_discount": round(discount, 3), "why": why,
                        "dest_name": config.DESTINATIONS[r["dest"]][0]})
    return sorted(out, key=lambda c: -c["scan_discount"])


def trim(history: list[dict], today: dt.date) -> list[dict]:
    """Alte Scans weg, pro Tag, Ziel und Monat nur den Bestpreis behalten."""
    cutoff = (today - dt.timedelta(days=config.SCAN_KEEP_DAYS)).isoformat()
    best = {}
    for h in history:
        if h["checked_at"][:10] < cutoff:
            continue
        k = (h["checked_at"][:10], h.get("dest"), h.get("month"))
        if k not in best or h.get("price", 0) < best[k].get("price", 0):
            best[k] = h
    return list(best.values())
