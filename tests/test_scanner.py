import datetime as dt
import unittest

from dealfinder import scanner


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

    def test_candidates(self):
        rows = [scanner.to_row("ASR", f"2027-0{m}", offer(p), "t") for m, p in
                [(1, 210), (2, 200), (3, 205), (4, 120), (5, 215)]]
        c = scanner.candidates(rows, [])
        self.assertEqual(len(c), 1)
        self.assertEqual(c[0]["price"], 120)
        self.assertEqual(c[0]["usual"], 205)
        self.assertEqual(c[0]["dest_name"], "Kayseri")

    def test_too_little_data(self):
        rows = [scanner.to_row("ASR", "2027-01", offer(100), "t")]
        self.assertEqual(scanner.candidates(rows, []), [])

    def test_trim(self):
        h = [{"checked_at": "2026-01-01T00:00:00"}, {"checked_at": "2026-12-20T00:00:00"}]
        self.assertEqual(len(scanner.trim(h, dt.date(2026, 12, 22))), 1)


if __name__ == "__main__":
    unittest.main()
