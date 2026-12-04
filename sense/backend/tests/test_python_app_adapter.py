import ast
import json
import sys
import tempfile
import unittest
from pathlib import Path

ADAPTER_DIR = Path(__file__).resolve().parents[3] / "sense" / "adapters" / "python_app"
sys.path.insert(0, str(ADAPTER_DIR))
from sense_recorder import EventRecorder


class PythonAppAdapterTests(unittest.TestCase):
    def test_adapter_source_parses_as_python_310(self):
        source = (ADAPTER_DIR / "sense_recorder.py").read_text(encoding="utf-8")
        ast.parse(source, feature_version=(3, 10))

    def test_ios_and_windows_app_events_export_in_shared_contract(self):
        for platform in ("ios", "windows"):
            with self.subTest(platform=platform), tempfile.TemporaryDirectory() as tmp:
                output = Path(tmp) / "events.json"
                recorder = EventRecorder(platform, "M5mOsH-Test-App", output)
                event = recorder.record_click("Open settings", "button")
                recorder.record_navigation("Settings")
                payload = json.loads(output.read_text(encoding="utf-8"))
                self.assertEqual(payload["schema_version"], 1)
                self.assertEqual(len(payload["events"]), 2)
                self.assertEqual(event["platform"], platform)
                self.assertEqual(event["source"], "in_app")
                self.assertEqual(event["consent_status"], "not_required")

    def test_sensitive_label_fragments_are_redacted(self):
        with tempfile.TemporaryDirectory() as tmp:
            recorder = EventRecorder("ios", "M5mOsH-Test-App", Path(tmp) / "events.json")
            event = recorder.record_click("Contact user@example.com +1 555 123 4567")
            self.assertNotIn("user@example.com", event["target_label"])
            self.assertNotIn("555 123 4567", event["target_label"])
            self.assertIn("[redacted]", event["target_label"])


if __name__ == "__main__":
    unittest.main()
