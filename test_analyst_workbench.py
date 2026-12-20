import json
import unittest
from pathlib import Path

from analyst_workbench import classify, correlate, remediate, utc


def fixture(name):
    return json.loads(Path(__file__).with_name(name).read_text())


class InvestigationTests(unittest.TestCase):
    def setUp(self):
        self.events = fixture("incident-evidence.json")

    def test_mixed_offsets_are_correlated_in_order(self):
        self.assertEqual(correlate(self.events)["matches"][0]["evidence"],
                         ["W-101", "E-203", "N-305"])

    def test_wrong_account_does_not_correlate(self):
        next(r for r in self.events if r["id"] == "E-203")["account"] = "lab-employee"
        self.assertEqual(correlate(self.events)["matches"], [])

    def test_wrong_host_flow_does_not_correlate(self):
        next(r for r in self.events if r["id"] == "N-305")["host"] = "WS-99"
        self.assertEqual(correlate(self.events)["matches"], [])

    def test_flow_outside_window_does_not_correlate(self):
        next(r for r in self.events if r["id"] == "N-305")["time"] = "2026-01-14T14:07:11Z"
        self.assertEqual(correlate(self.events)["matches"], [])

    def test_naive_timestamp_is_not_guessed(self):
        with self.assertRaises(ValueError):
            utc("2026-01-14T14:02:10")


class RemediationTests(unittest.TestCase):
    def test_exposure_and_exploitation_outweigh_base_score(self):
        self.assertEqual(remediate(fixture("vulnerability-fixture.json"))[0]["finding"], "EDGE-01")

    def test_reported_fix_is_not_closed(self):
        rows = {r["id"]: r for r in fixture("vulnerability-fixture.json")}
        self.assertEqual(classify(rows["APP-04"]), "retest_required")
        self.assertEqual(classify(rows["APP-05"]), "close_after_retest")

    def test_high_cvss_with_unconfirmed_evidence_needs_validation(self):
        rows = {r["id"]: r for r in fixture("vulnerability-fixture.json")}
        self.assertEqual(classify(rows["SANDBOX-03"]), "validate_evidence")


if __name__ == "__main__":
    unittest.main()
