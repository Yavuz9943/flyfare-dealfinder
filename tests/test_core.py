import datetime as dt
import unittest

from dealfinder import config, core


# Aufbau wie eine echte SerpApi-Antwort (Felder aus dem Test FRA–LIS)
REAL_SHAPE = {
    "search_metadata": {"google_flights_url": "https://www.google.com/travel/flights?x"},
    "price_insights": {"lowest_price": 228, "price_level": "typical", "typical_price_range": [200, 265]},
    "best_flights": [
        {"price": 228, "flights": [{"airline": "Lufthansa"}]},
        {"price": 252, "flights": [{"airline": "TAP"}]},
    ],
    "other_flights": [{"price": 243, "flights": [{"airline": "Air Europa"}, {"airline": "Air Europa"}]}],
}


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.s = core.Search("ASR", "2027-02-12", "2027-02-15")

    def test_parse(self):
        r = core.parse_response(REAL_SHAPE, self.s, "2026-12-22T10:00:00+00:00")
        self.assertEqual(r.price, 228)
        self.assertEqual((r.typical_low, r.typical_high), (200, 265))
        self.assertEqual(r.airline, "Lufthansa")
        self.assertEqual(r.stops, 0)
        self.assertTrue(r.link.startswith("https://"))

    def test_typical_price_is_no_deal(self):
        r = core.parse_response(REAL_SHAPE, self.s, "2026-12-22T10:00:00+00:00").to_dict()
        self.assertIsNone(core.evaluate(r, [r]))

    def test_cheap_price_is_deal(self):
        data = dict(REAL_SHAPE, price_insights={"lowest_price": 129, "price_level": "low",
                                                "typical_price_range": [340, 420]})
        r = core.parse_response(data, self.s, "2026-12-22T10:00:00+00:00").to_dict()
        d = core.evaluate(r, [r])
        self.assertIsNotNone(d)
        self.assertEqual(d["normal_price"], 380)
        self.assertAlmostEqual(d["discount"], 0.661, places=3)
        self.assertEqual(d["family_saving"], 1004)
        self.assertEqual(d["tier"], "Fehlerpreis")

    def test_google_history_is_stricter(self):
        # Fall Istanbul: Spanne 100–270 (Mitte 185), Verlauf meist um 160
        hist = [[1790000000 + i * 86400, p] for i, p in enumerate([150, 155, 160, 165, 160, 170, 158, 162])]
        data = dict(REAL_SHAPE, price_insights={"lowest_price": 135, "price_level": "typical",
                                                "typical_price_range": [100, 270], "price_history": hist})
        r = core.parse_response(data, self.s, "t").to_dict()
        self.assertEqual(r["hist_points"], 8)
        self.assertIsNone(core.evaluate(r, [r]))  # nur 16 % unter 160 -> kein Deal mehr
        cheap = dict(r, price=115)
        d = core.evaluate(cheap, [cheap])
        self.assertEqual(d["normal_price"], 160)
        self.assertEqual(d["tier"], "Guter Preis")
        self.assertTrue(d["basis"].startswith("Google-Preisverlauf"))
        self.assertTrue(d["record_low"])
        self.assertIsNone(core.evaluate(dict(cheap, price_level="high"), [cheap]))

    def test_tiers_by_region(self):
        self.assertEqual(core.tier(0.22, "AYT", 0, "typical"), "Guter Preis")
        self.assertEqual(core.tier(0.35, "AYT", 0, "low"), "Top-Deal")
        self.assertEqual(core.tier(0.35, "AYT", 2, "low"), "Guter Preis")  # zu viele Umstiege
        self.assertEqual(core.tier(0.15, "AYT", 0, "low"), "Guter Preis")  # Google sagt "niedrig"
        self.assertIsNone(core.tier(0.15, "AYT", 0, "typical"))
        self.assertIsNone(core.tier(0.12, "AYT", 0, "low"))
        self.assertEqual(config.region("BKK"), "Fernreise")
        self.assertIsNone(core.tier(0.35, "BKK", 0, "typical"))
        self.assertEqual(core.tier(0.6, "BKK", 1, "low"), "Top-Deal")

    def test_history_fallback(self):
        data = {"best_flights": [{"price": 100, "flights": [{"airline": "X"}]}]}
        r = core.parse_response(data, self.s, "t").to_dict()
        self.assertIsNone(core.evaluate(r, [r]))  # zu wenig Daten
        past = [dict(r, price=p) for p in (200, 210, 190, 205, 195)]
        self.assertIsNotNone(core.evaluate(r, past + [r]))
        other_month = [dict(p, outbound="2027-07-10") for p in past]
        self.assertIsNone(core.evaluate(r, other_month + [r]))  # anderer Reisemonat zählt nicht

    def test_tiers_and_limit(self):
        mon = dt.date(2026, 12, 21)  # Montag
        all_today = core.plan_searches(mon)
        tiers = {config.DESTINATIONS[s.dest][1] for s in all_today}
        self.assertIn("C", tiers)
        tue = dt.date(2026, 12, 22)
        self.assertNotIn("C", {config.DESTINATIONS[s.dest][1] for s in core.plan_searches(tue)})
        self.assertEqual(len(core.plan_searches(mon, 8)), 8)
        for s in all_today:
            self.assertLess(s.outbound, s.inbound)
            self.assertGreater(s.outbound, mon.isoformat())

    def test_demand_order(self):
        first = core.plan_searches(dt.date(2026, 12, 21))[0]
        self.assertEqual(first.dest, next(iter(config.DESTINATIONS)))

    def test_two_runs_differ(self):
        day = dt.date(2026, 12, 26)
        morning = core.plan_searches(day, 4, 0)
        evening = core.plan_searches(day, 4, 1)
        self.assertNotEqual([(s.dest, s.outbound) for s in morning], [(s.dest, s.outbound) for s in evening])

    def test_all_destinations_covered_within_a_week(self):
        seen = set()
        start = dt.date(2027, 1, 4)
        for d in range(7):
            for run in (0, 1):
                seen |= {s.dest for s in core.plan_searches(start + dt.timedelta(d), 4, run)}
        a_and_b = {c for c, (_, t) in config.DESTINATIONS.items() if t in "AB"}
        self.assertTrue(a_and_b <= seen, a_and_b - seen)

    def test_limit_rotates_over_days(self):
        seen = set()
        start = dt.date(2027, 1, 1)
        for d in range(14):
            seen |= {s.dest for s in core.plan_searches(start + dt.timedelta(d), 8)}
        self.assertGreaterEqual(len(seen), len(config.DESTINATIONS) - 2)


if __name__ == "__main__":
    unittest.main()
