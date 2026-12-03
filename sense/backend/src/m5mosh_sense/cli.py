from __future__ import annotations

import argparse
import json
from .audio import analyze_wav
from .ledger import EventLedger
from .security import generate_field_encryption_key


def main() -> None:
    parser = argparse.ArgumentParser(prog="sense", description="M5mOsH SENSE local-first tools")
    sub = parser.add_subparsers(dest="command", required=True)
    audio = sub.add_parser("analyze", help="Analyze a local PCM WAV file")
    audio.add_argument("path")
    verify = sub.add_parser("verify", help="Verify the local event hash chain")
    verify.add_argument("--db", default="./sense-events.sqlite3")
    sub.add_parser("keygen", help="Generate a 256-bit field-encryption key")
    args = parser.parse_args()
    if args.command == "analyze":
        result = analyze_wav(args.path)
    elif args.command == "verify":
        result = EventLedger(args.db).verify()
    else:
        result = {"environment_variable": "SENSE_FIELD_ENCRYPTION_KEY",
                  "value": generate_field_encryption_key(),
                  "instruction": "Store this value in a trusted secret manager; never commit it."}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
