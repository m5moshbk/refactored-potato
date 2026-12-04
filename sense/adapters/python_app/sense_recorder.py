"""Python 3.10+ app-scoped event recorder for Pythonista/iOS and Windows.

Call these methods only from your own application's explicit UI handlers.
No global hooks, keylogging, microphone capture, or external-app inspection.
"""
from __future__ import annotations

import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

MAX_EVENTS = 5000
EMAIL_PATTERN = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.IGNORECASE)
PHONE_PATTERN = re.compile(r"\+?\d[\d\s().-]{7,}\d")


def _safe_label(value):
    text = " ".join(str(value or "").split())
    text = EMAIL_PATTERN.sub("[redacted]", text)
    text = PHONE_PATTERN.sub("[redacted]", text)
    return text[:120]


class EventRecorder:
    def __init__(self, platform, source_app, export_path):
        if platform not in ("ios", "windows"):
            raise ValueError("platform must be ios or windows")
        if not isinstance(source_app, str) or not source_app.strip() or len(source_app) > 120:
            raise ValueError("source_app must be a bounded non-empty string")
        self.platform = platform
        self.source_app = source_app.strip()
        self.path = Path(export_path).expanduser()
        self.events = []
        if self.path.exists():
            self._load()

    def _load(self):
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise ValueError("Existing SENSE export is unreadable or invalid") from exc
        if not isinstance(payload, dict) or payload.get("schema_version") != 1:
            raise ValueError("Existing SENSE export schema is unsupported")
        events = payload.get("events")
        if not isinstance(events, list) or len(events) > MAX_EVENTS:
            raise ValueError("Existing SENSE export has an invalid event list")
        self.events = events

    def _append(self, event_type, label, surface):
        if len(self.events) >= MAX_EVENTS:
            raise ValueError("SENSE local event limit reached; export and archive first")
        safe_label = _safe_label(label)
        if not safe_label:
            raise ValueError("A non-empty UI action label is required")
        if surface not in ("button", "link", "menu_item", "screen", "other"):
            raise ValueError("Unsupported UI surface")
        event = {
            "event_id": str(uuid.uuid4()),
            "event_type": event_type,
            "occurred_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "platform": self.platform,
            "source": "in_app",
            "source_app": self.source_app,
            "consent_status": "not_required",
            "target_label": safe_label,
            "metadata": {
                "surface": surface,
                "action_label": safe_label
            }
        }
        self.events.append(event)
        self._write()
        return event

    def record_click(self, label, surface="button"):
        return self._append("click", label, surface)

    def record_navigation(self, screen_label):
        return self._append("navigation", screen_label, "screen")

    def export(self):
        return {
            "schema_version": 1,
            "exported_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "source": "M5mOsH SENSE Python App Adapter",
            "events": list(self.events)
        }

    def _write(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = self.path.with_name(self.path.name + ".tmp")
        encoded = json.dumps(self.export(), ensure_ascii=False, indent=2) + "\n"
        temp_path.write_text(encoded, encoding="utf-8")
        try:
            os.chmod(temp_path, 0o600)
        except OSError:
            pass
        os.replace(str(temp_path), str(self.path))
