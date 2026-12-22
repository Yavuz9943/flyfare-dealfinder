"""Saison je Ziel: aus den gescannten Preisen der nächsten 12 Monate.

Für jedes Ziel wird pro Reisemonat der mittlere Preis berechnet und mit dem
Jahresschnitt verglichen. So erkennt das Programm z. B., dass Antalya im
August teuer und im Februar günstig ist – unabhängig von Schulferien."""
from __future__ import annotations

import statistics

from . import config

MONTHS = ["Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"]


def profile(rows: list[dict]) -> dict[str, dict[int, float]]:
    """{Ziel: {Monat 1–12: Preisfaktor}}; 1.0 = Jahresschnitt."""
    by = {}
    for r in rows:
        if r.get("price"):
            by.setdefault(r["dest"], {}).setdefault(int(r["month"][5:7]), []).append(r["price"])
    out = {}
    for dest, months in by.items():
        if len(months) < 6:  # zu wenig Monate für eine Saisonkurve
            continue
        med = {m: statistics.median(p) for m, p in months.items()}
        base = statistics.median(med.values())
        out[dest] = {m: round(v / base, 2) for m, v in med.items()}
    return out


def label(factor: float | None) -> str | None:
    if factor is None:
        return None
    if factor >= config.SEASON_HIGH:
        return "Hochsaison"
    if factor <= config.SEASON_LOW:
        return "Nebensaison"
    return "Normale Saison"


def season_of(dest: str, iso_date: str, prof: dict) -> str | None:
    return label(prof.get(dest, {}).get(int(iso_date[5:7])))


def summary(dest: str, prof: dict) -> tuple[str, str]:
    """Hoch- und Nebensaison-Monate als Text, z. B. ("Jul, Aug", "Feb, Nov")."""
    p = prof.get(dest, {})
    high = [MONTHS[m - 1] for m in sorted(p) if label(p[m]) == "Hochsaison"]
    low = [MONTHS[m - 1] for m in sorted(p) if label(p[m]) == "Nebensaison"]
    return ", ".join(high) or "–", ", ".join(low) or "–"
