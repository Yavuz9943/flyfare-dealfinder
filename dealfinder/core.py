"""Kernlogik: welche Suchen heute, Antwort auswerten, Deal erkennen."""
from __future__ import annotations

import datetime as dt
import statistics
from dataclasses import dataclass, asdict

from . import config


@dataclass
class Search:
    dest: str
    outbound: str  # YYYY-MM-DD
    inbound: str
    origin: str = ""   # leer = config.ORIGIN


@dataclass
class Result:
    checked_at: str
    origin: str
    dest: str
    dest_name: str
    outbound: str
    inbound: str
    price: float | None
    typical_low: float | None
    typical_high: float | None
    price_level: str | None
    airline: str | None
    stops: int | None
    link: str | None
    hist_median: float | None = None   # Googles Preisverlauf für diese Daten
    hist_min: float | None = None
    hist_points: int = 0
    hist_days: int = 0

    def to_dict(self):
        return asdict(self)


def due_today(tier: str, day: dt.date) -> bool:
    if tier == "A":
        return True
    if tier == "B":
        return day.toordinal() % 2 == 0
    if tier == "C":
        return day.weekday() in (0, 3)  # Montag, Donnerstag
    return False


def plan_searches(day: dt.date, limit: int | None = None, run: int = 0) -> list[Search]:
    """Suchen für heute. run = 0 (Morgenlauf) oder 1 (Abendlauf).
    Jeder Lauf bekommt andere Reisedaten und – bei knappem Budget – andere Ziele,
    damit über die Tage alle Ziele drankommen."""
    slot = day.toordinal() * 2 + run          # zählt jeden Lauf einzeln hoch
    dests = [code for code, (_, tier) in config.DESTINATIONS.items() if due_today(tier, day)]
    searches = []
    for i, code in enumerate(dests):
        weeks, length = config.DATE_WINDOWS[(slot + i) % len(config.DATE_WINDOWS)]
        out = day + dt.timedelta(weeks=weeks)
        searches.append(Search(code, out.isoformat(), (out + dt.timedelta(days=length)).isoformat()))
    if limit is not None and len(searches) > limit:
        start = (slot * limit) % len(searches)
        searches = (searches[start:] + searches[:start])[:limit]
    return searches


def monthly_budget(days: int = 30) -> int:
    start = dt.date.today()
    return sum(len(plan_searches(start + dt.timedelta(d))) for d in range(days))


def parse_response(data: dict, search: Search, checked_at: str) -> Result:
    insights = data.get("price_insights") or {}
    flights = (data.get("best_flights") or []) + (data.get("other_flights") or [])
    flights = [f for f in flights if isinstance(f.get("price"), (int, float))]
    best = min(flights, key=lambda f: f["price"]) if flights else None
    price = insights.get("lowest_price") or (best["price"] if best else None)
    rng = insights.get("typical_price_range") or [None, None]
    hist = [p for p in insights.get("price_history") or []
            if isinstance(p, (list, tuple)) and len(p) == 2 and isinstance(p[1], (int, float))]
    prices = [p[1] for p in hist]
    airline = stops = None
    if best:
        legs = best.get("flights") or []
        airline = legs[0].get("airline") if legs else None
        stops = max(len(legs) - 1, 0)
    return Result(
        checked_at=checked_at,
        origin=search.origin or config.ORIGIN,
        dest=search.dest,
        dest_name=config.DESTINATIONS.get(search.dest, (search.dest,))[0],
        outbound=search.outbound,
        inbound=search.inbound,
        price=price,
        typical_low=rng[0],
        typical_high=rng[1] if len(rng) > 1 else None,
        price_level=insights.get("price_level"),
        airline=airline,
        stops=stops,
        link=(data.get("search_metadata") or {}).get("google_flights_url"),
        hist_median=statistics.median(prices) if prices else None,
        hist_min=min(prices) if prices else None,
        hist_points=len(prices),
        hist_days=round((hist[-1][0] - hist[0][0]) / 86400) if len(hist) > 1 else 0,
    )


# Bewertung liegt in rating.py
from .rating import TIER_ORDER, evaluate, normal_price, tier  # noqa: E402,F401
