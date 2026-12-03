import math
import tempfile
import unittest
import wave
from pathlib import Path

from m5mosh_sense.audio import analyze_wav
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
            "event_type": "click",
            "occurred_at": "2026-12-03T20:00:00+03:00",
            "platform": "web",
            "source": "browser_extension",
            "source_app": "sense-test",
            "consent_status": "authorized",
            "metadata": {"surface": "test", "action_label": "open"},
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

    def test_target_id_requires_provenance(self):
        event = self.sample()
        event["target_id"] = "account-42"
        with self.assertRaises(EventValidationError):
            self.ledger.append(event)

    def test_append_and_verify(self):
        first = self.ledger.append(self.sample())
        second = self.ledger.append(self.sample())
        self.assertEqual(len(first["event_hash"]), 64)
        self.assertEqual(second["previous_hash"], first["event_hash"])
        self.assertTrue(self.ledger.verify()["valid"])
        self.assertEqual(self.ledger.verify()["checked"], 2)

    def test_tampering_is_detected(self):
        self.ledger.append(self.sample())
        with self.ledger._connect() as conn:
            conn.execute("UPDATE events SET payload_json='{}' WHERE sequence=1")
        self.assertFalse(self.ledger.verify()["valid"])


class AudioTests(unittest.TestCase):
    def test_pitch_estimate_for_sine_fixture(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tone.wav"
            make_wav(path)
            result = analyze_wav(path)
            self.assertAlmostEqual(result["pitch_median_hz"], 220.0, delta=4.0)
            self.assertFalse(result["identity_inference"])
            self.assertFalse(result["raw_audio_persisted"])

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
