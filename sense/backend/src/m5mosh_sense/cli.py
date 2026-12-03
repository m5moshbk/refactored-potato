from __future__ import annotations

import argparse
import json
from .audio import analyze_wav
from .ledger import EventLedger


def main() -> None:
    parser = argparse.ArgumentParser(prog="sense", description="M5mOsH SENSE local-first tools")
    sub = parser.add_subparsers(dest="command", required=True)
    audio = sub.add_parser("analyze", help="Analyze a local PCM WAV file")
    audio.add_argument("path")
    verify = sub.add_parser("verify", help="Verify the local event hash chain")
    verify.add_argument("--db", default="./sense-events.sqlite3")
    args = parser.parse_args()
    if args.command == "analyze":
        result = analyze_wav(args.path)
    else:
        result = EventLedger(args.db).verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
