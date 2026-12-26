import datetime as dt
import unittest

from dealfinder import scanner, season


def offer(price, dep="2027-03-02T06:00:00+03:00", ret="2027-03-16T09:00:00+03:00"):
    return {"price": price, "departure_at": dep, "return_at": ret, "airline": "PC", "transfers": 0}


class ScannerTests(unittest.TestCase):
    def test_months(self):
        self.assertEqual(scanner.months_ahead(dt.date(2026, 11, 5), 3), ["2026-11", "2026-12", "2027-01"])

    def test_cheapest_skips_incomplete(self):
        best = scanner.cheapest([offer(90, ret=None), offer(150), offer(120)])
        self.assertEqual(best["price"], 120)
        self.assertIsNone(scanner.cheapest([]))

    def test_row(self):
        r = scanner.to_row("ASR", "2027-03", offer(120), "2026-12-22T10:00:00+00:00")
        self.assertEqual((r["outbound"], r["inbound"]), ("2027-03-02", "2027-03-16"))

    def test_candidates_same_month(self):
        past = [dict(scanner.to_row("ASR", "2027-03", offer(p), f"2026-12-{d}T05:00:00"))
                for d, p in [(18, 210), (19, 200), (20, 205)]]
        july = [scanner.to_row("ASR", "2027-07", offer(400), "2026-12-20T05:00:00")] * 3
        now = [scanner.to_row("ASR", "2027-03", offer(150), "t"), scanner.to_row("ASR", "2027-07", offer(390), "t")]
        c = scanner.candidates(now, past + july)
        self.assertEqual(len(c), 1)
        self.assertEqual((c[0]["price"], c[0]["usual"], c[0]["dest_name"]), (150, 205, "Kayseri"))

    def test_cheap_season_is_no_candidate(self):
        # Februar ist immer günstig – ohne Februar-Verlauf kein Kandidat
        past = [scanner.to_row("ASR", "2027-07", offer(400), f"2026-12-{d}T05:00:00") for d in (18, 19, 20)]
        self.assertEqual(scanner.candidates([scanner.to_row("ASR", "2027-02", offer(150), "t")], past), [])

    def test_cheapest_day_in_month(self):
        offers = [offer(p) for p in (95, 210, 220, 200, 230, 215)]
        row = scanner.to_row("BKK", "2027-03", offer(95), "t", offers)
        self.assertEqual(row["month_median"], 212.5)
        c = scanner.candidates([row], [])   # ohne Verlauf, nur Tagesvergleich
        self.assertEqual(len(c), 1)
        self.assertEqual(c[0]["why"], "billigster Tag im Monat")
        few = scanner.to_row("BKK", "2027-03", offer(95), "t", offers[:3])
        self.assertIsNone(few["month_median"])

    def test_only_similar_trip_lengths(self):
        best = offer(95)  # 14 Tage
        long = [offer(400, ret="2027-04-20T09:00:00+03:00")] * 6   # 49 Tage – zählt nicht
        row = scanner.to_row("BKK", "2027-03", best, "t", [best] + long)
        self.assertIsNone(row["month_median"])

    def test_trim(self):
        h = [{"checked_at": "2026-01-01T00:00:00", "dest": "ASR", "month": "2027-03", "price": 1},
             {"checked_at": "2026-12-20T05:00:00", "dest": "ASR", "month": "2027-03", "price": 200},
             {"checked_at": "2026-12-20T16:00:00", "dest": "ASR", "month": "2027-03", "price": 180}]
        t = scanner.trim(h, dt.date(2026, 12, 22))
        self.assertEqual([r["price"] for r in t], [180])

    def test_season(self):
        rows = [{"dest": "AYT", "month": f"2027-{m:02d}", "price": p}
                for m, p in zip(range(1, 13), [180, 160, 170, 200, 220, 260, 320, 330, 250, 200, 165, 230])]
        prof = season.profile(rows)
        self.assertEqual(season.season_of("AYT", "2027-08-03", prof), "Hochsaison")
        self.assertEqual(season.season_of("AYT", "2027-02-10", prof), "Nebensaison")
        self.assertEqual(season.summary("AYT", prof)[0], "Jun, Jul, Aug, Sep")


if __name__ == "__main__":
    unittest.main()
