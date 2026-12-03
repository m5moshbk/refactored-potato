# SENSE Architecture — 0.1.1

## Trust boundaries
1. Platform adapters may emit only events available through documented APIs and explicit user/operator permission.
2. The core rejects events whose consent state is unknown or denied.
3. Account-reference events require a supplied target ID, explicit authorization, and provenance.
4. Account IDs are encrypted with AES-256-GCM before SQLite persistence; keyed HMAC fingerprints support equality lookup without storing the raw identifier.
5. The encryption key is supplied externally through `SENSE_FIELD_ENCRYPTION_KEY`; it is never stored in the database or source control.
6. A local CLI reveal operation requires an explicit confirmation flag; no API endpoint returns decrypted IDs.
7. Audio analysis reads a local WAV file and returns signal measurements only; no raw audio is persisted.
8. No network server, upload, background capture, or biometric matching is part of this foundation.

## Integrity model
Each row stores canonical JSON payload, previous event hash, and current SHA-256 hash over previous hash + canonical payload. This is tamper-evident, not tamper-proof. Production hardening requires signed checkpoints, protected key storage, external immutable backup, and audit access controls.

## Identifier protection
- AES-256-GCM uses a fresh 96-bit nonce per encrypted identifier and event ID as associated authenticated data.
- HKDF-SHA256 derives separate encryption and lookup-fingerprint keys from the external 256-bit master key.
- HMAC-SHA256 fingerprint is stable for equality lookup but is not reversible; it remains sensitive metadata and must be access-controlled.
- Missing/invalid key prevents identifier persistence and decryption.
- Key rotation, per-subject crypto-shredding, and legacy plaintext migration are not yet implemented. Synthetic IDs only until those controls are reviewed.

## Audio model
- WAV PCM input, 8–96 kHz, mono/stereo, 8/16/24/32-bit.
- Downmix to mono for aggregate signal measurements.
- 40 ms frames with 20 ms hop for autocorrelation F0 estimation.
- Returns median estimated F0 and time-indexed pitch contour only when voiced/high-confidence frames exist.
- Does not infer speaker identity, age, gender, emotion, or health state.

## Platform boundaries
- iOS apps cannot inspect all taps or account IDs in other apps. SENSE records its own interactions and supported integrations only.
- Windows integrations are app-scoped and permission-bound.
- Web extension requires user-started active-tab permission and does not request broad host permissions.
- No bypass of sandbox, browser isolation, OS privacy controls, or application access controls.

## Speaker intelligence
Anonymous diarization and new-speaker cluster detection are design-only. See `SPEAKER_INTELLIGENCE.md`. Cross-recording identity verification is outside this release.

© M5mOsH All Rights Reserved
