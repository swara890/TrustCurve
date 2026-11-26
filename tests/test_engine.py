"""Run with:  python3 -m unittest discover -s tests -v   (from the trustcurve folder)"""
import os
import sys
import tempfile
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
os.environ["TRUSTCURVE_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")

import database  # noqa: E402
import engine  # noqa: E402
import regulator  # noqa: E402
import register  # noqa: E402
from app import run_assessment  # noqa: E402

TODAY = date(2026, 11, 10)


def ev(d, t, a=0):
    return {"date": d, "type": t, "amount": a}


class PromiseTests(unittest.TestCase):
    def test_monthly_percent(self):
        r = engine.analyse_promise("Get 4% per month guaranteed")
        self.assertAlmostEqual(r["annual_pct"], 48)
        self.assertGreaterEqual(r["points"], 24)

    def test_amount_per_day(self):
        r = engine.analyse_promise("Earn Rs 72 per day on Rs 2,800")
        self.assertGreater(r["annual_pct"], 900)
        self.assertEqual(r["points"], 30)

    def test_lakh_per_month(self):
        r = engine.analyse_promise("Rs 3,000 a month for every Rs 1 lakh")
        self.assertAlmostEqual(r["annual_pct"], 36)

    def test_doubling_period(self):
        r = engine.analyse_promise("Your money will double in 15 months")
        self.assertTrue(r["doubling"])
        self.assertAlmostEqual(r["annual_pct"], 100 * 365 / (15 * 30), places=1)

    def test_modest_rate_low_points(self):
        self.assertLess(engine.analyse_promise("7% per year")["points"], 10)


class StageTests(unittest.TestCase):
    def test_s0_no_payout(self):
        r = run_assessment({"promise": "double in 15 months", "events": [ev("2026-11-01", "deposit", 5000)]}, TODAY)
        self.assertEqual(r["stage"]["id"], 0)

    def test_s1_small_payout_only(self):
        r = run_assessment({"promise": "double in 15 months",
                            "events": [ev("2026-10-01", "deposit", 5000), ev("2026-10-05", "payout", 500)]}, TODAY)
        self.assertEqual(r["stage"]["id"], 1)
        self.assertGreaterEqual(r["eri"], 35)

    def test_s2_bait_then_big_ask(self):
        # the reported Mangaluru-style pattern: 3,500 in, 1,000 back, then a huge request
        r = run_assessment({"promise": "double your money", "referral": "group",
                            "events": [ev("2026-10-01", "deposit", 3500), ev("2026-10-03", "payout", 1000),
                                       ev("2026-11-09", "request", 500000)]}, TODAY)
        self.assertEqual(r["stage"]["id"], 2)
        self.assertGreaterEqual(r["eri"], 60)
        self.assertEqual(r["money"]["ratio"], 500.0)

    def test_s3_blocked(self):
        r = run_assessment({"promise": "x", "events": [ev("2026-10-01", "deposit", 5000), ev("2026-11-01", "blocked")]}, TODAY)
        self.assertEqual(r["stage"]["id"], 3)
        self.assertGreaterEqual(r["eri"], 85)

    def test_s4_offline(self):
        r = run_assessment({"promise": "x", "events": [ev("2026-10-01", "deposit", 5000), ev("2026-11-01", "offline")]}, TODAY)
        self.assertEqual(r["stage"]["id"], 4)
        self.assertGreaterEqual(r["eri"], 95)


class SafetyTests(unittest.TestCase):
    def test_payout_never_lowers_risk(self):
        """False-reassurance guard: adding a clean payout must not reduce the index."""
        base = {"promise": "double in 15 months", "entity": "Test Scheme",
                "events": [ev("2026-10-01", "deposit", 5000)]}
        with_payout = {**base, "events": base["events"] + [ev("2026-10-05", "payout", 500)]}
        self.assertGreaterEqual(run_assessment(with_payout, TODAY)["eri"], run_assessment(dict(base), TODAY)["eri"])

    def test_never_says_safe(self):
        r = run_assessment({"promise": "7% per year", "events": []}, TODAY)
        text = " ".join(r["warnings"]) + r["level"] + r["stage"]["headline"]["en"]
        self.assertNotIn("is safe", text.lower())
        self.assertTrue(any("NOT an endorsement" in w for w in r["warnings"]))

    def test_unknown_entity_is_unknown_not_safe(self):
        reg = regulator.lookup("Totally Made Up Firm")
        self.assertEqual(reg["status"], "unknown")
        self.assertGreater(reg["points"], 0)

    def test_bad_input_rejected(self):
        with self.assertRaises(ValueError):
            engine.parse_events([{"date": "2099-01-01", "type": "deposit", "amount": 5}], TODAY)
        with self.assertRaises(ValueError):
            engine.parse_events([{"date": "2026-01-01", "type": "nonsense", "amount": 5}], TODAY)
        with self.assertRaises(ValueError):
            engine.parse_events([{"date": "2026-01-01", "type": "deposit", "amount": -5}], TODAY)


class RegistryAndRegulatorTests(unittest.TestCase):
    def test_register_counts(self):
        s = register.stats()
        self.assertEqual(s["documented"], 29)
        self.assertEqual(s["illustrative"], 1)

    def test_illustrative_row_not_evidence(self):
        self.assertEqual(register.find("Illustrative explainer case"), [])

    def test_alias_match(self):
        self.assertTrue(register.find("acumen"))
        self.assertTrue(register.find("Apex Biz Corp"))

    def test_shivam_flagged(self):
        self.assertEqual(regulator.lookup("Shivam Associates")["status"], "flagged_unregistered")


class DatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database.init()

    def test_dedupe_and_decay(self):
        ok, _ = database.add_report("dupetest", "Dupe Test", "withdrawal_blocked", "2026-11-09", "", "rep1", TODAY)
        self.assertTrue(ok)
        ok, msg = database.add_report("dupetest", "Dupe Test", "withdrawal_blocked", "2026-11-09", "", "rep1", TODAY)
        self.assertFalse(ok)
        s = database.entity_summary("dupetest", TODAY)
        self.assertEqual(s["distinct"], 1)
        self.assertLess(database.weight("2026-05-01", TODAY), database.weight("2026-11-01", TODAY))

    def test_rate_limit(self):
        # created_at uses the real clock, so use today's real date for the limit check
        results = []
        for i in range(7):
            ok, _ = database.add_report("ratelimit%d" % i, "Rate Limit %d" % i, "payout_received",
                                        date.today().isoformat(), "", "spammer")
            results.append(ok)
        self.assertEqual(results.count(True), database.MAX_REPORTS_PER_DAY)

    def test_corroboration_raises_score(self):
        for i in range(3):
            database.add_report("corrotest", "Corro Test", "withdrawal_blocked", "2026-11-05", "", "r%d" % i, TODAY)
        base = {"promise": "double in 15 months", "entity": "Corro Test", "events": [ev("2026-10-01", "deposit", 5000)]}
        r = run_assessment(base, TODAY)
        self.assertEqual(r["reports"]["distinct"], 3)
        self.assertTrue(any("reported this name" in x["title"] for x in r["reasons"]))


if __name__ == "__main__":
    unittest.main()
