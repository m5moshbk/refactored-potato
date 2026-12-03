# M5mOsH SENSE
**Digital Interaction & Voice Signal Intelligence** · Foundation `0.1.0`

Owner: **M5mOsH**  
Status: Isolated development branch — local-first foundation  
Rights: © M5mOsH All Rights Reserved

## Purpose
SENSE is a cross-platform foundation for (1) recording explicitly authorized interaction events exposed by an application or approved integration, and (2) measuring non-identifying audio signal characteristics such as duration, RMS level, clipping, and estimated fundamental frequency (F0/Pitch).

It is designed to complement **M5mOsH Voice Nexus / صدى الحرف**, not duplicate or silently replace it.

## Implemented in this foundation
- SQLite append-only event ledger with a SHA-256 hash chain.
- Fail-closed consent gate for event ingestion.
- Identifier provenance requirement when a target account/user ID is supplied.
- WAV PCM signal analyzer (8/16/24/32-bit PCM, mono/stereo).
- F0 estimate using windowed autocorrelation; reports no estimate for unvoiced/low-confidence frames.
- CLI for event-ledger verification and WAV analysis.
- Standard-library tests.

## Explicit non-goals
- No global click/key logging or cross-app surveillance.
- No hidden/background microphone recording.
- No scraping of private account IDs or bypassing app/OS permissions.
- No speaker identity matching, biometric enrollment, voiceprint database, or identity claims.
- No audio upload or raw-audio persistence.
- Pitch, timbre, or spectral similarity must not be treated as proof of identity.

## Requirements
- Python 3.11+
- Core implementation uses Python standard library only.

## Quick start
```bash
cd sense/backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -e .
python -m unittest discover -s tests -v
```

## Analyze a local WAV file
```bash
python -m m5mosh_sense analyze path/to/consented-sample.wav
```
The analyzer reads the file locally and returns measurements; it does not copy or upload the recording.

## Verify an event ledger
```bash
python -m m5mosh_sense verify --db ./sense-events.sqlite3
```

## Cross-platform adapter roadmap
- **iOS:** Swift app-scoped events and user-initiated microphone capture only; OS permissions remain authoritative.
- **Windows:** app-scoped integration; no global keylogger or covert capture.
- **Web:** browser extension limited to user-granted host permissions.
- All adapters must preserve event source, timestamp, consent state, and identifier provenance.

## Voice Nexus relationship
Voice Nexus already contains authentication, accessibility, browser speech, and an earlier audio-hash prototype. That earlier SHA-256 file equality is not speaker recognition. SENSE keeps signal analysis and event evidence separate. Any future speaker diarization or consent-based speaker verification must be a separate, independently reviewed capability with validated datasets, anti-spoof testing, measured FAR/FRR, revocation, retention, and deletion controls.

© M5mOsH All Rights Reserved
