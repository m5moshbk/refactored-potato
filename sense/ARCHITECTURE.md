# SENSE Architecture — 0.1.0

## Trust boundaries
1. Platform adapters may emit only events available through documented APIs and explicit user/operator permission.
2. The core rejects events whose consent state is unknown or denied.
3. Supplied account IDs require source/provenance metadata; SENSE never invents IDs.
4. The event ledger stores minimized metadata and a hash-chain link, not raw audio.
5. Audio analysis reads a local WAV file and returns signal measurements only.
6. No network server, upload, background capture, or biometric matching is part of this foundation.

## Event envelope
Required fields: event_id, event_type, occurred_at, platform, source, source_app, consent_status.  
Optional target identity fields: target_label, target_id, target_id_provenance.  
Only allow-listed metadata keys are accepted.

## Integrity model
Each row stores:
- canonical JSON payload
- previous event hash
- current SHA-256 hash over previous hash + canonical payload

This is tamper-evident, not tamper-proof. A privileged attacker able to rewrite the entire database and recompute the chain can forge a new history. Production hardening requires signed checkpoints, protected key storage, external immutable backup, and audit access controls.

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
