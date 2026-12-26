import datetime as dt
import unittest

from dealfinder import watch

TODAY = dt.date(2027, 3, 1)
W = {"id": "F001", "origin": "FRA", "dest": "AYT", "dest_name": "Antalya",
     "outbound": "2027-07-15", "inbound": "2027-08-05", "persons": 4}


def row(price, level="typical", lo=200, hi=300, hist_median=250, hist_min=210):
    return {"price": price, "price_level": level, "typical_low": lo, "typical_high": hi,
            "hist_median": hist_median, "hist_min": hist_min, "hist_days": 60, "dest_name": "Antalya",
            "link": "https://www.google.com/travel/flights?x"}


class WatchTests(unittest.TestCase):
    def test_due_and_runs(self):
        ws = [dict(W, id=str(i)) for i in range(6)] + [dict(W, id="alt", outbound="2027-02-01"),
                                                     dict(W, id="aus", active=False)]
        due = watch.due(ws, TODAY)
        self.assertEqual(len(due), 6)
        self.assertEqual([w["id"] for w in watch.for_run(due, 4, 0)], ["0", "1", "2", "3"])
        self.assertEqual([w["id"] for w in watch.for_run(due, 4, 1)], ["4", "5"])
        self.assertEqual(len(watch.for_run(due[:2], 4, 1)), 2)   # wenige: in jedem Lauf

    def test_buy_at_record_low(self):
        a = watch.advise(W, row(212), None, TODAY)
        self.assertEqual(a["rec"], watch.BUY)
        self.assertTrue(a["alert"])
        self.assertIn("38 €", a["reason"])  # 250 - 212

    def test_target_price(self):
        a = watch.advise(dict(W, max_price=240), row(235), None, TODAY)
        self.assertEqual(a["rec"], watch.BUY)
        self.assertIn("Wunschpreis", a["reason"])

    def test_wait_when_high_and_far(self):
        a = watch.advise(W, row(320, "high"), None, TODAY)
        self.assertEqual(a["rec"], watch.WAIT)
        self.assertFalse(a["alert"])

    def test_buy_shortly_before(self):
        a = watch.advise(W, row(320, "high"), None, dt.date(2027, 7, 1))
        self.assertEqual(a["rec"], watch.BUY)

    def test_watch_normal(self):
        self.assertEqual(watch.advise(W, row(260), None, TODAY)["rec"], watch.WATCH)

    def test_no_repeat_alert_unless_drop(self):
        prev = {"price": 212, "rec": watch.BUY}
        self.assertFalse(watch.advise(W, row(211), prev, TODAY)["alert"])
        self.assertTrue(watch.advise(W, row(195, hist_min=200), prev, TODAY)["alert"])

    def test_message(self):
        a = watch.advise(W, row(212), None, TODAY)
        m = watch.message(W, row(212), a)
        self.assertIn("Frankfurt → Antalya", m)
        self.assertIn("848 € gesamt", m)
        self.assertIn("Jetzt buchen", m)
        self.assertIn("https://", m)


if __name__ == "__main__":
    unittest.main()
