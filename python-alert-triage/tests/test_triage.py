import json
import tempfile
import unittest
from pathlib import Path

from triage import (
    calculate_priority,
    extract_indicators,
    is_public_ip,
    load_alerts,
    triage_alert,
)


class AlertTriageTests(unittest.TestCase):
    def test_extracts_ip_and_hash(self):
        alert = {
            "data": {"srcip": "198.51.100.24"},
            "full_log": "Observed file hash "
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        }
        result = extract_indicators(alert)
        self.assertEqual(result["ips"], ["198.51.100.24"])
        self.assertEqual(
            result["hashes"],
            ["aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"],
        )

    def test_rejects_invalid_ip_candidate(self):
        result = extract_indicators({"message": "999.999.999.999"})
        self.assertEqual(result["ips"], [])

    def test_documentation_ip_is_not_public(self):
        self.assertFalse(is_public_ip("198.51.100.24"))
        self.assertFalse(is_public_ip("127.0.0.1"))

    def test_priority_bands(self):
        self.assertEqual(calculate_priority(15, 10), (100, "CRITICAL"))
        self.assertEqual(calculate_priority(15, 0), (60, "HIGH"))
        self.assertEqual(calculate_priority(8, 0)[1], "MEDIUM")
        self.assertEqual(calculate_priority(0, 0), (0, "LOW"))

    def test_triage_normalises_alert(self):
        alert = {
            "timestamp": "2026-12-24T10:15:00Z",
            "rule": {"id": "5710", "level": 10, "description": "SSH failures"},
            "agent": {"name": "linux-endpoint"},
            "data": {"srcip": "198.51.100.24"},
        }
        result = triage_alert(alert)
        self.assertEqual(result["agent"], "linux-endpoint")
        self.assertEqual(result["rule_id"], "5710")
        self.assertEqual(result["priority"], "MEDIUM")
        self.assertEqual(result["score"], 40)

    def test_loads_json_array_and_ndjson(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "alerts.json"
            path.write_text(json.dumps([{"a": 1}, {"b": 2}]), encoding="utf-8")
            self.assertEqual(len(load_alerts(path)), 2)
            path.write_text('{"a": 1}\n{"b": 2}\n', encoding="utf-8")
            self.assertEqual(len(load_alerts(path)), 2)


if __name__ == "__main__":
    unittest.main()
