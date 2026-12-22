"""Erfundene Beispieldaten, nur um die Übersicht ohne API-Schlüssel anzusehen."""
from __future__ import annotations

import datetime as dt
import random

from . import config, core, season


def fake_response(price, lo, hi, level, airline, legs=1, rnd=None):
    t0 = 1795000000
    hist = [[t0 + i * 86400 * 4, round((lo + hi) / 2 * rnd.uniform(0.9, 1.15))] for i in range(15)] if rnd else []
    return {
        "price_insights": {"lowest_price": price, "typical_price_range": [lo, hi], "price_level": level,
                           "price_history": hist},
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
        data = fake_response(price, lo, hi, level, rnd.choice(airlines), rnd.choice([1, 1, 2]), rnd)
        history.append(core.parse_response(data, s, now).to_dict())
    rows = []
    for code in config.DESTINATIONS:
        for m in range(1, 13):
            f = 1.35 if m in (7, 8) else (1.15 if m in (6, 9, 12) else (0.85 if m in (2, 3, 11) else 1.0))
            rows.append({"dest": code, "month": f"2027-{m:02d}", "price": round(200 * f)})
    prof = season.profile(rows)
    deals = [d for d in (core.evaluate(h, history, season.season_of(h["dest"], h["outbound"], prof))
                         for h in history) if d]
    deals.sort(key=lambda d: (core.TIER_ORDER[d["tier"]], -d["discount"]))
    cands = [
        {"dest": "TZX", "dest_name": "Trabzon", "outbound": "2027-05-04", "inbound": "2027-05-18",
         "price": 139, "usual": 230, "scan_discount": 0.396, "airline": "PC"},
        {"dest": "VAN", "dest_name": "Van", "outbound": "2027-03-09", "inbound": "2027-03-23",
         "price": 168, "usual": 245, "scan_discount": 0.314, "airline": "XQ"},
    ]
    return deals, history, cands, prof
