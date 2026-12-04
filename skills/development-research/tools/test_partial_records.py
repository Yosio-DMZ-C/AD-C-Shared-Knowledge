import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from partial_records import collect, save_new

SCRIPT = Path(__file__).with_name("partial_records.py")


class CollectionTests(unittest.TestCase):
    def cli(self, records, existing=None, raw=None, missing_parent=False):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            src = root / "入力.json"
            dst = root / ("missing/result.json" if missing_parent else "結果.json")
            src.write_text(raw if raw is not None else json.dumps({"required": ["http"], "optional": ["ssid", "bssid"], "records": records}, ensure_ascii=False), encoding="utf-8")
            if existing is not None:
                dst.write_text(existing, encoding="utf-8")
            p = subprocess.run([sys.executable, str(SCRIPT), str(src), str(dst)], capture_output=True, text=True, timeout=5)
            return p.returncode, json.loads(p.stdout), dst.read_text(encoding="utf-8") if dst.exists() else None

    def test_normal(self):
        rc, status, out = self.cli([{"http": 200, "ssid": "日本語", "bssid": "dummy"}])
        self.assertEqual(rc, 0)
        self.assertTrue(status["saved_verified"])
        self.assertEqual(json.loads(out)["accepted"][0]["values"]["ssid"], "日本語")

    def test_partial_optional(self):
        rc, _, out = self.cli([{"http": 200, "ssid": "wifi"}])
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["accepted"][0]["missing_optional"], ["bssid"])

    def test_all_optional_absent(self):
        rc, _, out = self.cli([{"http": 200}])
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["accepted"][0]["missing_optional"], ["ssid", "bssid"])

    def test_invalid_row_isolated(self):
        rc, status, out = self.cli([{"http": 200}, {"ssid": "wifi"}, None])
        self.assertEqual(rc, 2)
        self.assertEqual((status["accepted"], status["rejected"]), (1, 2))
        self.assertEqual(len(json.loads(out)["rejected"]), 2)

    def test_distinct_values(self):
        report = collect({"required": ["x"], "optional": ["y"], "records": [{"x": 0, "y": None}, {"x": False, "y": ""}, {"x": ""}, {"x": None}]})
        self.assertEqual(len(report["accepted"]), 3)
        self.assertIs(report["accepted"][1]["values"]["x"], False)
        self.assertEqual(report["accepted"][2]["missing_optional"], ["y"])
        self.assertEqual(len(report["rejected"]), 1)

    def test_existing_preserved(self):
        rc, status, out = self.cli([{"http": 200}], existing="original")
        self.assertEqual(rc, 1)
        self.assertFalse(status["saved_verified"])
        self.assertEqual(out, "original")

    def test_malformed_and_duplicate(self):
        for raw in ["{", '{"required":[],"required":[],"optional":[],"records":[]}', '{"required":["x"],"optional":[],"records":[{"x":NaN}]}']:
            with self.subTest(raw=raw):
                rc, status, out = self.cli([], raw=raw)
                self.assertEqual(rc, 1)
                self.assertFalse(status["saved_verified"])
                self.assertIsNone(out)

    def test_missing_parent(self):
        rc, status, out = self.cli([{"http": 200}], missing_parent=True)
        self.assertEqual(rc, 1)
        self.assertFalse(status["saved_verified"])
        self.assertIsNone(out)

    def test_no_valid_rows(self):
        rc, status, out = self.cli([{}])
        self.assertEqual(rc, 2)
        self.assertEqual(status["accepted"], 0)
        self.assertEqual(json.loads(out)["accepted"], [])

    def test_publish_failure_cleanup(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with patch("partial_records.os.link", side_effect=OSError("synthetic failure")):
                with self.assertRaises(OSError):
                    save_new(root / "result.json", {"accepted": []})
            self.assertEqual(list(root.iterdir()), [])

    def test_regression_old_gate(self):
        row = {"http": 200, "ssid": "test"}
        old_saved = all(row.get(k) for k in ("http", "ssid", "bssid"))
        rc, status, _ = self.cli([row])
        self.assertFalse(old_saved)
        self.assertEqual(rc, 0)
        self.assertEqual(status["accepted"], 1)


if __name__ == "__main__":
    unittest.main()
