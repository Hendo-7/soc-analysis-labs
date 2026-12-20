"""End-to-end tests of both command-line interfaces."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent


class TestLabs(unittest.TestCase):
    def invoke(self, script, fixture):
        return subprocess.run(
            [sys.executable, str(ROOT / script), str(fixture)],
            capture_output=True, text=True, check=False,
        )

    def parse_success(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        return [json.loads(line) for line in result.stdout.splitlines()]

    def invoke_invalid(self, script, text):
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory) / "invalid.jsonl"
            fixture.write_text(text, encoding="utf-8")
            return self.invoke(script, fixture)

    def test_timeline_utc_sort_and_tie_order(self):
        result = self.parse_success(self.invoke("timeline.py", ROOT / "timeline.jsonl"))
        self.assertEqual([row["input_line"] for row in result], [2, 3, 4, 1])
        self.assertEqual([row["timestamp_utc"] for row in result], [
            "2026-10-01T14:03:00Z", "2026-10-01T14:03:00Z",
            "2026-10-01T14:04:30.250000Z", "2026-10-01T14:05:00Z",
        ])

    def test_timeline_rejects_unknown_local_time_without_partial_output(self):
        valid = '{"timestamp":"2026-10-01T14:03:00Z","source":"lab","actor":"test","event":"sign_in"}'
        invalid = valid.replace("00Z", "00")
        result = self.invoke_invalid("timeline.py", valid + "\n" + invalid + "\n")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("invalid.jsonl:2:", result.stderr)

    def test_bad_offset_minutes_are_rejected(self):
        result = self.invoke_invalid("timeline.py", '{"timestamp":"2026-10-01T14:03:00+01:99"}')
        self.assertEqual(result.returncode, 2)
        self.assertIn("known offset", result.stderr)

    def test_triage_has_distinct_decisions_and_vpn_cannot_override_escalation(self):
        result = self.parse_success(self.invoke("triage.py", ROOT / "signins.jsonl"))
        self.assertEqual([row["decision"] for row in result], [
            "DOCUMENT_EXPECTED_CONTEXT", "ESCALATE_FOR_REVIEW",
            "ESCALATE_FOR_REVIEW", "INVESTIGATE_CONTEXT",
        ])
        self.assertIn("KNOWN_VPN", result[2]["reasons"])
        self.assertIn("UNEXPECTED_PRIVILEGED_ACTIVITY", result[2]["reasons"])

    def test_triage_rejects_string_boolean(self):
        result = self.invoke_invalid("triage.py", '{"case":"test","known_vpn":"false"}\n')
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("known_vpn must be a JSON boolean", result.stderr)

    def test_malformed_json_fails_with_line_number(self):
        result = self.invoke_invalid("triage.py", "\nnot-json\n")
        self.assertEqual(result.returncode, 2)
        self.assertIn("invalid.jsonl:2:", result.stderr)


if __name__ == "__main__":
    unittest.main()
