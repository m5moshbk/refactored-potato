"""Bounded import of locally exported SENSE browser events."""
from __future__ import annotations
import json
from pathlib import Path
from .ledger import EventLedger

MAX_IMPORT_BYTES = 5 * 1024 * 1024
MAX_IMPORT_EVENTS = 5000

class ImportValidationError(ValueError):
    pass

def import_events_file(path: str | Path, ledger: EventLedger) -> dict:
    source = Path(path).expanduser().resolve()
    if not source.is_file() or source.stat().st_size > MAX_IMPORT_BYTES:
        raise ImportValidationError("Import file is missing or exceeds the 5 MiB limit.")
    try:
        payload = json.loads(source.read_text(encoding="utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ImportValidationError("Import file must contain valid UTF-8 JSON.") from exc
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise ImportValidationError("Unsupported SENSE export schema.")
    events = payload.get("events")
    if not isinstance(events, list) or len(events) > MAX_IMPORT_EVENTS:
        raise ImportValidationError("Export must contain an events array with at most 5000 items.")

    imported = 0
    duplicates = 0
    for event in events:
        event_id = event.get("event_id") if isinstance(event, dict) else None
        if not isinstance(event_id, str) or not 8 <= len(event_id.strip()) <= 128:
            raise ImportValidationError("Every imported event must have a non-empty stable event_id (8-128 characters).")
        if event_id != event_id.strip():
            raise ImportValidationError("Imported event_id must not contain leading or trailing whitespace.")
        if ledger.contains_event_id(event["event_id"]):
            duplicates += 1
            continue
        ledger.append(event)
        imported += 1
    return {"imported": imported, "duplicates_skipped": duplicates, "total": len(events)}
