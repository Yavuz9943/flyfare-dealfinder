"""Bewertung: Normalpreis bestimmen und Deal-Stufe je Region vergeben."""
from __future__ import annotations

import statistics

from . import config


def normal_price(result: dict, history: list[dict]) -> tuple[float | None, str]:
    """Normalpreis, vorsichtig gerechnet:
    1. Googles Preisverlauf (echte vergangene Preise für genau diese Reisedaten)
    2. Googles typische Preisspanne (Mitte)
    Gibt es beides, zählt der niedrigere Wert – so rutschen keine schwachen
    Deals durch. 3. Ohne Google: eigene Messungen im selben Reisemonat."""
    bases = []
    if result.get("hist_median") and result.get("hist_points", 0) >= config.MIN_GOOGLE_HISTORY:
        bases.append((result["hist_median"], f"Google-Preisverlauf ({result.get('hist_days', 0)} Tage)"))
    lo, hi = result.get("typical_low"), result.get("typical_high")
    if lo and hi:
        bases.append(((lo + hi) / 2, "Google-Preisspanne"))
    if bases:
        return min(bases)
    month = result["outbound"][5:7]
    past = [h["price"] for h in history
            if h["dest"] == result["dest"] and h.get("price") and h is not result
            and h["outbound"][5:7] == month]
    if len(past) >= config.MIN_HISTORY_POINTS:
        return statistics.median(past), "eigene Messungen (gleicher Reisemonat)"
    return None, "noch zu wenig Daten"


def tier(discount: float, dest: str, stops: int | None, level: str | None) -> str | None:
    """Stufe je nach Region: Guter Preis / Top-Deal / Fehlerpreis."""
    if level == "high":  # Google sagt "teuer" -> nie ein Deal
        return None
    t = config.REGIONS[config.region(dest)]
    if discount >= t["fehler"]:
        name = "Fehlerpreis"
    elif discount >= t["top"]:
        name = "Top-Deal"
    elif discount >= t["gut"] or (level == "low" and discount >= t["gut_low"]):
        name = "Guter Preis"
    else:
        return None
    if name != "Guter Preis" and (stops or 0) > config.MAX_STOPS_TOP:
        name = "Guter Preis"
    return name


TIER_ORDER = {"Fehlerpreis": 0, "Top-Deal": 1, "Guter Preis": 2}


def evaluate(result: dict, history: list[dict], season: str | None = None) -> dict | None:
    """Gibt einen Deal zurück, wenn der Preis klar unter dem Normalpreis liegt."""
    price = result.get("price")
    if not price:
        return None
    normal, basis = normal_price(result, history)
    if not normal:
        return None
    discount = 1 - price / normal
    name = tier(discount, result["dest"], result.get("stops"), result.get("price_level"))
    if not name:
        return None
    return {
        **result,
        "tier": name,
        "region": config.region(result["dest"]),
        "season": season,
        "record_low": bool(result.get("hist_min")) and price <= result["hist_min"],
        "normal_price": round(normal),
        "basis": basis,
        "discount": round(discount, 3),
        "family_saving": round((normal - price) * config.FAMILY_SIZE),
    }
