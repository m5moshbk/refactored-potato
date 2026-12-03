# SENSE Architecture — 0.1.1

## Trust boundaries
1. Platform adapters may emit only events available through documented APIs and explicit user/operator permission.
2. The core rejects events whose consent state is unknown or denied.
3. Supplied account IDs require source/provenance metadata and explicit authorization.
4. Account IDs are encrypted with AES-256-GCM before SQLite persistence; keyed HMAC fingerprints support equality lookup without storing the raw identifier.
5. The encryption key is supplied externally through `SENSE_FIELD_ENCRYPTION_KEY`; it is never stored in the database or source control.
6. Audio analysis reads a local WAV file and returns signal measurements only; no raw audio is persisted.
7. No network server, upload, background capture, or biometric matching is part of this foundation.

## Integrity model
Each row stores canonical JSON payload, previous event hash, and current SHA-256 hash over previous hash + canonical payload. This is tamper-evident, not tamper-proof. Production hardening requires signed checkpoints, protected key storage, external immutable backup, and audit access controls.

## Identifier protection
- AES-256-GCM uses a fresh 96-bit nonce per encrypted identifier and event ID as associated authenticated data.
- HKDF-SHA256 derives separate encryption and lookup-fingerprint keys from the external 256-bit master key.
- HMAC-SHA256 fingerprint is stable for equality lookup but is not reversible; it remains sensitive metadata and must be access-controlled.
- Missing/invalid key prevents identifier persistence.
- Key rotation, per-subject crypto-shredding, secure retrieval, and legacy plaintext migration are not yet implemented. Synthetic IDs only until those controls are reviewed.

## Audio model
- WAV PCM input, 8–96 kHz, mono/stereo, 8/16/24/32-bit.
- Downmix to mono for aggregate signal measurements.
- 40 ms frames with 20 ms hop for autocorrelation F0 estimation.
- Returns median estimated F0 only when enough voiced/high-confidence frames exist.
- Does not infer speaker identity, age, gender, emotion, or health state.

## Platform boundaries
- iOS apps cannot inspect all taps or account IDs in other apps. SENSE records its own interactions and supported integrations only.
- Windows integrations are app-scoped and permission-bound.
- Web extensions require explicit host permissions and should disclose what pages are observed.
- No bypass of sandbox, browser isolation, OS privacy controls, or application access controls.

## Future gated work
1. Adapter SDKs and event source authentication.
2. Spectrogram export and quality benchmarks.
3. Speaker diarization for explicitly supplied recordings, with error analysis.
4. Consent-based speaker comparison only after privacy/legal review, anti-spoof evaluation, independent benchmarks, and a human-review fallback.
