import json
import math
import os
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

from m5mosh_sense.audio import analyze_wav
from m5mosh_sense.importer import import_events_file
from m5mosh_sense.ledger import EventLedger, EventValidationError


def make_wav(path: Path, frequency: float = 220.0, seconds: float = 0.6, rate: int = 16000) -> None:
    samples = bytearray()
    for n in range(int(seconds * rate)):
        value = int(0.35 * 32767 * math.sin(2 * math.pi * frequency * n / rate))
        samples.extend(value.to_bytes(2, "little", signed=True))
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(samples)


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "events.sqlite3"
        self.ledger = EventLedger(self.db)

    def tearDown(self):
        self.tmp.cleanup()

    def sample(self):
        return {
            "event_id": "evt-test-00000001",
            "event_type": "click",
            "occurred_at": "2026-12-03T20:00:00+03:00",
            "platform": "web",
            "source": "browser_extension",
            "source_app": "sense-test",
            "consent_status": "authorized",
            "metadata": {"surface": "button", "action_label": "open", "url_host": "example.org"},
        }

    def test_unknown_consent_rejected(self):
        event = self.sample()
        event["consent_status"] = "unknown"
        with self.assertRaises(EventValidationError):
            self.ledger.append(event)

    def test_denied_consent_rejected(self):
        event = self.sample()
        event["consent_status"] = "denied"
        with self.assertRaises(EventValidationError):
            self.ledger.append(event)

    def test_account_reference_requires_target_id(self):
        event = self.sample()
        event["event_type"] = "account_reference"
        with self.assertRaises(EventValidationError):
            self.ledger.append(event)

    def test_target_id_requires_provenance(self):
        event = self.sample()
        event["target_id"] = "synthetic-account-42"
        with self.assertRaises(EventValidationError):
            self.ledger.append(event)

    def test_real_target_id_requires_encryption_key(self):
        event = self.sample()
        event["event_type"] = "account_reference"
        event["target_id"] = "synthetic-account-42"
        event["target_id_provenance"] = "synthetic-test-fixture"
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(EventValidationError):
                self.ledger.append(event)

    def test_target_id_is_encrypted_and_revealed_only_with_key(self):
        event = self.sample()
        event["event_type"] = "account_reference"
        event["target_id"] = "synthetic-account-42"
        event["target_id_provenance"] = "synthetic-test-fixture"
        key = "eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHg"
        with patch.dict(os.environ, {"SENSE_FIELD_ENCRYPTION_KEY": key}):
            saved = self.ledger.append(event)
            revealed = self.ledger.reveal_target_id(event["event_id"])
        self.assertIsNone(saved["target_id"])
        self.assertEqual(revealed, "synthetic-account-42")
        self.assertEqual(saved["target_id_encryption"], "AES-256-GCM+HMAC-SHA256")
        self.assertEqual(len(saved["target_id_fingerprint"]), 64)
        self.assertNotIn("synthetic-account-42", str(saved))
        with self.ledger._connect() as conn:
            stored = conn.execute("SELECT payload_json FROM events").fetchone()[0]
        self.assertNotIn("synthetic-account-42", stored)
        self.assertIn("target_id_ciphertext", stored)
        self.assertTrue(self.ledger.verify()["valid"])

    def test_browser_export_import_is_idempotent(self):
        export_path = Path(self.db.parent) / "browser-export.json"
        export_path.write_text(json.dumps({
            "schema_version": 1,
            "events": [self.sample()]
        }), encoding="utf-8")
        first = import_events_file(export_path, self.ledger)
        second = import_events_file(export_path, self.ledger)
        self.assertEqual(first["imported"], 1)
        self.assertEqual(second["imported"], 0)
        self.assertEqual(second["duplicates_skipped"], 1)
        self.assertTrue(self.ledger.verify()["valid"])

    def test_append_and_verify(self):
        event = self.sample()
        event["event_id"] = "evt-test-00000002"
        first = self.ledger.append(event)
        event["event_id"] = "evt-test-00000003"
        second = self.ledger.append(event)
        self.assertEqual(len(first["event_hash"]), 64)
        self.assertEqual(second["previous_hash"], first["event_hash"])
        self.assertTrue(self.ledger.verify()["valid"])
        self.assertEqual(self.ledger.verify()["checked"], 2)

    def test_tampering_is_detected(self):
        event = self.sample()
        self.ledger.append(event)
        with self.ledger._connect() as conn:
            conn.execute("UPDATE events SET payload_json='{}' WHERE sequence=1")
        self.assertFalse(self.ledger.verify()["valid"])

    def test_indexed_event_id_tampering_is_detected(self):
        self.ledger.append(self.sample())
        with self.ledger._connect() as conn:
            conn.execute("UPDATE events SET event_id='evt-tampered-0001' WHERE sequence=1")
        result = self.ledger.verify()
        self.assertFalse(result["valid"])
        self.assertEqual(result["reason"], "indexed_field_mismatch")

    def test_in_memory_database_remains_available_between_connections(self):
        ledger = EventLedger(":memory:")
        event = self.sample()
        ledger.append(event)
        self.assertTrue(ledger.contains_event_id(event["event_id"]))
        self.assertTrue(ledger.verify()["valid"])

    def test_import_rejects_empty_event_id(self):
        export_path = Path(self.db.parent) / "bad-export.json"
        event = self.sample()
        event["event_id"] = ""
        export_path.write_text(json.dumps({"schema_version": 1, "events": [event]}), encoding="utf-8")
        with self.assertRaises(ValueError):
            import_events_file(export_path, self.ledger)


class AudioTests(unittest.TestCase):
    def test_pitch_estimate_for_sine_fixture(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tone.wav"
            make_wav(path)
            result = analyze_wav(path)
            self.assertAlmostEqual(result["pitch_median_hz"], 220.0, delta=4.0)
            self.assertGreater(result["voiced_frames"], 0)
            self.assertGreater(len(result["pitch_contour"]), 0)
            self.assertGreaterEqual(result["pitch_max_hz"], result["pitch_min_hz"])
            self.assertFalse(result["identity_inference"])
            self.assertFalse(result["raw_audio_persisted"])

    def test_opposite_phase_stereo_is_not_cancelled(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "stereo.wav"
            frames = bytearray()
            rate = 16000
            for n in range(int(0.6 * rate)):
                value = int(0.35 * 32767 * math.sin(2 * math.pi * 220.0 * n / rate))
                frames.extend(value.to_bytes(2, "little", signed=True))
                frames.extend((-value).to_bytes(2, "little", signed=True))
            with wave.open(str(path), "wb") as wav:
                wav.setnchannels(2)
                wav.setsampwidth(2)
                wav.setframerate(rate)
                wav.writeframes(frames)
            result = analyze_wav(path)
            self.assertGreater(result["rms"], 0.1)
            self.assertAlmostEqual(result["pitch_median_hz"], 220.0, delta=4.0)

    def test_positive_full_scale_8_bit_samples_count_as_clipped(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "clipped-8bit.wav"
            with wave.open(str(path), "wb") as wav:
                wav.setnchannels(1)
                wav.setsampwidth(1)
                wav.setframerate(8000)
                wav.writeframes(bytes([255] * 800))
            result = analyze_wav(path)
            self.assertEqual(result["clipped_sample_ratio"], 1.0)

    def test_high_frequency_alias_is_filtered_before_pitch_estimation(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "ultrasonic.wav"
            rate = 96000
            samples = bytearray()
            for n in range(int(0.5 * rate)):
                value = int(0.7 * 32767 * math.sin(2 * math.pi * 7800.0 * n / rate))
                samples.extend(value.to_bytes(2, "little", signed=True))
            with wave.open(str(path), "wb") as wav:
                wav.setnchannels(1)
                wav.setsampwidth(2)
                wav.setframerate(rate)
                wav.writeframes(samples)
            result = analyze_wav(path)
            self.assertIsNone(result["pitch_median_hz"])

    def test_empty_file_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "empty.wav"
            with wave.open(str(path), "wb") as wav:
                wav.setnchannels(1)
                wav.setsampwidth(2)
                wav.setframerate(16000)
                wav.writeframes(b"")
            with self.assertRaises(ValueError):
                analyze_wav(path)


if __name__ == "__main__":
    unittest.main()
