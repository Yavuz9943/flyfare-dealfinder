"""Preiswächter: prüft die Wunschflüge einzelner Kunden und sagt, ob sie jetzt
buchen, warten oder weiter beobachten sollen.

Kundenreisen stehen in data/watches.json – OHNE Namen oder Telefonnummer
(das Repository ist öffentlich). Wer zu welcher Kennung gehört, weißt nur du.
Beispiel-Eintrag:
  {"id": "F001", "origin": "FRA", "dest": "AYT", "dest_name": "Antalya",
   "outbound": "2027-07-15", "inbound": "2027-08-05", "persons": 4,
   "max_price": 220, "active": true}
max_price (Wunschpreis pro Person) ist freiwillig.
"""
from __future__ import annotations

import datetime as dt

from . import config, core

BUY, WAIT, WATCH = "Jetzt buchen", "Noch warten", "Beobachten"


def due(watches: list[dict], today: dt.date) -> list[dict]:
    """Aktive Reisen, deren Abflug noch in der Zukunft liegt."""
    return [w for w in watches if w.get("active", True) and w["outbound"] > today.isoformat()]


def for_run(watches: list[dict], limit: int, run: int) -> list[dict]:
    """Wenige Reisen: in jedem Lauf prüfen (2x am Tag). Viele Reisen: aufteilen,
    Morgenlauf die ersten, Abendlauf der Rest – so kommt jede mindestens 1x am Tag dran."""
    if len(watches) <= max(1, limit // 2):
        return watches
    return watches[run * limit:(run + 1) * limit]


def to_search(w: dict) -> core.Search:
    return core.Search(w["dest"], w["outbound"], w["inbound"], w.get("origin", ""))


def advise(w: dict, row: dict, prev: dict | None, today: dt.date) -> dict:
    """Empfehlung mit Begründung in einfachen Worten."""
    price = row.get("price")
    if not price:
        return {"rec": WATCH, "reason": "Gerade kein Preis gefunden – wir prüfen morgen wieder.", "alert": False}
    days_left = (dt.date.fromisoformat(w["outbound"]) - today).days
    lo, hi = row.get("typical_low"), row.get("typical_high")
    usual = row.get("hist_median") or ((lo + hi) / 2 if lo and hi else None)
    hist_min, level = row.get("hist_min"), row.get("price_level")
    target = w.get("max_price")

    if target and price <= target:
        rec, reason = BUY, f"Dein Wunschpreis von {target} € ist erreicht."
    elif hist_min and price <= hist_min * 1.03:
        rec, reason = BUY, f"Tiefster Preis seit {row.get('hist_days') or 'vielen'} Tagen."
    elif level == "low":
        rec, reason = BUY, "Google stuft den Preis als niedrig ein."
    elif days_left <= config.WATCH_BOOK_DAYS:
        rec, reason = BUY, f"Abflug in {days_left} Tagen – kurz vorher steigen die Preise meist."
    elif level == "high" and days_left > config.WATCH_WAIT_DAYS:
        rec, reason = WAIT, "Der Preis ist gerade hoch und es ist noch genug Zeit."
    else:
        rec, reason = WATCH, "Normaler Preis – wir melden uns, sobald er fällt."
    if usual and rec != WAIT:
        diff = round(usual - price)
        if diff > 0:
            reason += f" Das sind ca. {diff} € pro Person unter dem üblichen Preis."

    dropped = bool(prev and prev.get("price") and price <= prev["price"] * (1 - config.WATCH_DROP))
    alert = rec == BUY and (not prev or prev.get("rec") != BUY or dropped)
    return {"rec": rec, "reason": reason, "alert": alert, "usual": round(usual) if usual else None,
            "dropped": dropped, "days_left": days_left}


def de(iso: str) -> str:
    return dt.date.fromisoformat(iso).strftime("%d.%m.%Y")


def message(w: dict, row: dict, adv: dict) -> str:
    """Fertige WhatsApp-Nachricht für den Kunden (zum Kopieren)."""
    persons = w.get("persons", 1)
    name = w.get("dest_name") or row.get("dest_name") or w["dest"]
    origin = w.get("origin") or config.ORIGIN_NAME
    if origin == config.ORIGIN:
        origin = config.ORIGIN_NAME
    lines = [f"Flyfare Preiswächter – {origin} → {name}",
             f"{de(w['outbound'])} – {de(w['inbound'])}, {persons} {'Person' if persons == 1 else 'Personen'}"]
    if row.get("price"):
        lines.append(f"Aktuell: {round(row['price'])} € pro Person"
                     + (f" ({round(row['price'] * persons)} € gesamt)" if persons > 1 else ""))
    lines.append(f"Empfehlung: {adv['rec']}. {adv['reason']}")
    if adv["rec"] == BUY and row.get("link"):
        lines.append(f"Hier ansehen: {row['link']}")
    return "\n".join(lines)
