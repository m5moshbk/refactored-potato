from __future__ import annotations

import argparse
import json
from pathlib import Path
from .audio import analyze_wav
from .importer import import_events_file
from .ledger import EventLedger
from .security import generate_field_encryption_key


def main() -> None:
    parser = argparse.ArgumentParser(prog="sense", description="M5mOsH SENSE local-first tools")
    sub = parser.add_subparsers(dest="command", required=True)
    audio = sub.add_parser("analyze", help="Analyze a local PCM WAV file")
    audio.add_argument("path")
    audio.add_argument("--output", type=Path, help="Save only the signal-feature JSON; never copies the audio")
    verify = sub.add_parser("verify", help="Verify the local event hash chain")
    verify.add_argument("--db", default="./sense-events.sqlite3")
    importer = sub.add_parser("import-events", help="Import a local SENSE Browser Adapter export")
    importer.add_argument("path")
    importer.add_argument("--db", default="./sense-events.sqlite3")
    reveal = sub.add_parser("reveal-id", help="Reveal one encrypted account ID locally")
    reveal.add_argument("event_id")
    reveal.add_argument("--db", default="./sense-events.sqlite3")
    reveal.add_argument("--confirm-sensitive-output", action="store_true")
    sub.add_parser("keygen", help="Generate a 256-bit field-encryption key")
    args = parser.parse_args()
    if args.command == "analyze":
        result = analyze_wav(args.path)
        if args.output:
            with args.output.open("x", encoding="utf-8") as handle:
                json.dump(result, handle, ensure_ascii=False, indent=2)
                handle.write("\n")
            result = {"profile_saved": str(args.output), "raw_audio_saved": False}
    elif args.command == "verify":
        db_path = Path(args.db).expanduser()
        if not db_path.is_file():
            parser.error(f"verify database does not exist: {db_path}")
        result = EventLedger(db_path).verify()
    elif args.command == "import-events":
        result = import_events_file(args.path, EventLedger(args.db))
    elif args.command == "reveal-id":
        if not args.confirm_sensitive_output:
            parser.error("reveal-id requires --confirm-sensitive-output because it prints a sensitive identifier")
        db_path = Path(args.db).expanduser()
        if not db_path.is_file():
            parser.error(f"reveal-id database does not exist: {db_path}")
        result = {"event_id": args.event_id, "target_id": EventLedger(db_path).reveal_target_id(args.event_id)}
    else:
        result = {"environment_variable": "SENSE_FIELD_ENCRYPTION_KEY",
                  "value": generate_field_encryption_key(),
                  "instruction": "Store this value in a trusted secret manager; never commit it."}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
