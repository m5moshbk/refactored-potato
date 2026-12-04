"""Consent-gated, tamper-evident local interaction event ledger."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from .security import SensitiveFieldError, decrypt_identifier, encrypt_identifier

ALLOWED_EVENT_TYPES = {"click", "navigation", "account_reference", "custom"}
ALLOWED_PLATFORMS = {"ios", "windows", "web", "backend"}
ALLOWED_SOURCES = {"in_app", "approved_connector", "browser_extension", "platform_api"}
ALLOWED_CONSENT = {"authorized", "not_required"}
ALLOWED_METADATA_LENGTHS = {
    "surface": 80,
    "action_label": 120,
    "url_host": 253,
    "result_code": 48,
}
ALLOWED_FIELDS = {
    "event_id", "event_type", "occurred_at", "platform", "source", "source_app",
    "consent_status", "target_label", "target_id", "target_id_provenance", "metadata",
}
GENESIS_HASH = "0" * 64


class EventValidationError(ValueError):
    pass


class EventLedger:
    def __init__(self, db_path: str | Path):
        self.db_path = str(db_path)
        self._shared_memory = self.db_path == ":memory:"
        self._keeper = None
        if self._shared_memory:
            self.db_path = f"file:m5mosh-sense-{uuid.uuid4().hex}?mode=memory&cache=shared"
            self._keeper = sqlite3.connect(self.db_path, uri=True)
        else:
            Path(self.db_path).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path, uri=self._shared_memory)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _initialize(self) -> None:
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id TEXT NOT NULL UNIQUE,
                    occurred_at TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    previous_hash TEXT NOT NULL,
                    event_hash TEXT NOT NULL UNIQUE
                )
            """)

    @staticmethod
    def _canonical(payload: dict[str, Any]) -> str:
        return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

    @staticmethod
    def _digest(previous_hash: str, canonical_payload: str) -> str:
        material = (previous_hash + "\n" + canonical_payload).encode("utf-8")
        return hashlib.sha256(material).hexdigest()

    @staticmethod
    def validate_event(event: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(event, dict):
            raise EventValidationError("Event must be a JSON object.")
        unknown = set(event) - ALLOWED_FIELDS
        if unknown:
            raise EventValidationError(f"Unsupported fields: {', '.join(sorted(unknown))}")
        required = {"event_type", "occurred_at", "platform", "source", "source_app", "consent_status"}
        missing = required - event.keys()
        if missing:
            raise EventValidationError(f"Missing required fields: {', '.join(sorted(missing))}")
        if event["event_type"] not in ALLOWED_EVENT_TYPES:
            raise EventValidationError("Unsupported event_type.")
        if event["platform"] not in ALLOWED_PLATFORMS:
            raise EventValidationError("Unsupported platform.")
        if event["source"] not in ALLOWED_SOURCES:
            raise EventValidationError("Unsupported event source.")
        if event["consent_status"] not in ALLOWED_CONSENT:
            raise EventValidationError("Event denied: explicit authorization or not-required basis is required.")
        if not isinstance(event["source_app"], str) or not event["source_app"].strip() or len(event["source_app"]) > 120:
            raise EventValidationError("source_app must be a non-empty string up to 120 characters.")
        try:
            stamp = datetime.fromisoformat(str(event["occurred_at"]).replace("Z", "+00:00"))
        except ValueError as exc:
            raise EventValidationError("occurred_at must be an ISO-8601 timestamp.") from exc
        if stamp.tzinfo is None:
            raise EventValidationError("occurred_at must include a timezone.")

        event_id = event.get("event_id") or str(uuid.uuid4())
        if not isinstance(event_id, str) or not 8 <= len(event_id) <= 128:
            raise EventValidationError("event_id must be a string between 8 and 128 characters.")

        target_id = event.get("target_id")
        provenance = event.get("target_id_provenance")
        if event["event_type"] == "account_reference" and target_id is None:
            raise EventValidationError("account_reference events require a target_id.")
        if target_id is not None:
            if not isinstance(target_id, str) or not 1 <= len(target_id) <= 256:
                raise EventValidationError("target_id must be a string between 1 and 256 characters.")
            if not isinstance(provenance, str) or not 1 <= len(provenance.strip()) <= 240:
                raise EventValidationError("target_id_provenance is required and must be bounded.")
            if event["consent_status"] != "authorized":
                raise EventValidationError("A real account identifier requires explicit authorization.")
        elif provenance is not None:
            raise EventValidationError("target_id_provenance cannot be supplied without target_id.")

        target_label = event.get("target_label")
        if target_label is not None and (not isinstance(target_label, str) or len(target_label) > 160):
            raise EventValidationError("target_label must be a string up to 160 characters.")

        metadata = event.get("metadata", {})
        if not isinstance(metadata, dict) or (set(metadata) - ALLOWED_METADATA_LENGTHS.keys()):
            raise EventValidationError("metadata contains unsupported fields.")
        for key, value in metadata.items():
            if not isinstance(value, str) or len(value) > ALLOWED_METADATA_LENGTHS[key]:
                raise EventValidationError(f"metadata.{key} must be a bounded string.")

        return {
            "event_id": event_id,
            "event_type": event["event_type"],
            "occurred_at": stamp.astimezone(timezone.utc).isoformat(),
            "platform": event["platform"],
            "source": event["source"],
            "source_app": event["source_app"].strip(),
            "consent_status": event["consent_status"],
            "target_label": target_label,
            "target_id": target_id,
            "target_id_provenance": provenance,
            "metadata": metadata,
        }

    def append(self, event: dict[str, Any]) -> dict[str, Any]:
        payload = self.validate_event(event)
        if payload["target_id"] is not None:
            try:
                protected = encrypt_identifier(payload["target_id"], payload["event_id"])
            except SensitiveFieldError as exc:
                raise EventValidationError(str(exc)) from exc
            payload["target_id"] = None
            payload["target_id_ciphertext"] = protected["ciphertext"]
            payload["target_id_fingerprint"] = protected["fingerprint"]
            payload["target_id_encryption"] = protected["algorithm"]

        canonical = self._canonical(payload)
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute("SELECT event_hash FROM events ORDER BY sequence DESC LIMIT 1").fetchone()
            previous_hash = row["event_hash"] if row else GENESIS_HASH
            event_hash = self._digest(previous_hash, canonical)
            conn.execute(
                "INSERT INTO events(event_id,occurred_at,payload_json,previous_hash,event_hash) VALUES(?,?,?,?,?)",
                (payload["event_id"], payload["occurred_at"], canonical, previous_hash, event_hash),
            )
        return {**payload, "previous_hash": previous_hash, "event_hash": event_hash}

    def contains_event_id(self, event_id: str) -> bool:
        with self._connect() as conn:
            row = conn.execute("SELECT 1 FROM events WHERE event_id = ? LIMIT 1", (event_id,)).fetchone()
        return row is not None

    def reveal_target_id(self, event_id: str) -> str:
        with self._connect() as conn:
            row = conn.execute("SELECT payload_json FROM events WHERE event_id = ?", (event_id,)).fetchone()
        if row is None:
            raise EventValidationError("Unknown event_id.")
        payload = json.loads(row["payload_json"])
        ciphertext = payload.get("target_id_ciphertext")
        if not ciphertext:
            raise EventValidationError("This event has no encrypted target_id.")
        try:
            return decrypt_identifier(ciphertext, event_id)
        except SensitiveFieldError as exc:
            raise EventValidationError(str(exc)) from exc

    def verify(self) -> dict[str, Any]:
        expected_previous = GENESIS_HASH
        checked = 0
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT sequence,event_id,occurred_at,payload_json,previous_hash,event_hash FROM events ORDER BY sequence"
            ).fetchall()
        for row in rows:
            try:
                payload = json.loads(row["payload_json"])
            except (TypeError, json.JSONDecodeError):
                payload = None
            if (
                not isinstance(payload, dict)
                or payload.get("event_id") != row["event_id"]
                or payload.get("occurred_at") != row["occurred_at"]
            ):
                return {
                    "valid": False,
                    "checked": checked,
                    "failed_sequence": row["sequence"],
                    "reason": "indexed_field_mismatch",
                }
            actual_hash = self._digest(expected_previous, row["payload_json"])
            if row["previous_hash"] != expected_previous or row["event_hash"] != actual_hash:
                return {
                    "valid": False,
                    "checked": checked,
                    "failed_sequence": row["sequence"],
                    "reason": "hash_chain_mismatch",
                }
            expected_previous = row["event_hash"]
            checked += 1
        return {"valid": True, "checked": checked, "head_hash": expected_previous}

    def list_recent(self, limit: int = 100) -> list[dict[str, Any]]:
        if not 1 <= limit <= 1000:
            raise ValueError("limit must be between 1 and 1000")
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT payload_json,previous_hash,event_hash FROM events ORDER BY sequence DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [
            {**json.loads(row["payload_json"]), "previous_hash": row["previous_hash"], "event_hash": row["event_hash"]}
            for row in rows
        ]
