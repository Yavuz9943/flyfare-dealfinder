"""Erfundene Beispieldaten, nur um die Übersicht ohne API-Schlüssel anzusehen."""
from __future__ import annotations

import datetime as dt
import random

from . import config, core


def fake_response(price, lo, hi, level, airline, legs=1):
    return {
        "price_insights": {"lowest_price": price, "typical_price_range": [lo, hi], "price_level": level},
        "best_flights": [{"price": price, "flights": [{"airline": airline}] * legs}],
        "search_metadata": {},
    }


def sample():
    rnd = random.Random(7)
    today = dt.date.today()
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    history = []
    airlines = ["Pegasus", "SunExpress", "Turkish Airlines", "Lufthansa", "Corendon"]
    for s in core.plan_searches(today):
        lo = rnd.randint(170, 320)
        hi = lo + rnd.randint(80, 200)
        mid = (lo + hi) / 2
        roll = rnd.random()
        if roll < 0.15:
            price, level = round(mid * rnd.uniform(0.45, 0.72)), "low"
        elif roll < 0.85:
            price, level = round(mid * rnd.uniform(0.85, 1.1)), "typical"
        else:
            price, level = round(mid * rnd.uniform(1.15, 1.4)), "high"
        data = fake_response(price, lo, hi, level, rnd.choice(airlines), rnd.choice([1, 1, 2]))
        history.append(core.parse_response(data, s, now).to_dict())
    deals = [d for d in (core.evaluate(h, history) for h in history) if d]
    deals.sort(key=lambda d: -d["discount"])
    cands = [
        {"dest": "TZX", "dest_name": "Trabzon", "outbound": "2027-05-04", "inbound": "2027-05-18",
         "price": 139, "usual": 230, "scan_discount": 0.396, "airline": "PC"},
        {"dest": "VAN", "dest_name": "Van", "outbound": "2027-03-09", "inbound": "2027-03-23",
         "price": 168, "usual": 245, "scan_discount": 0.314, "airline": "XQ"},
    ]
    return deals, history, cands
