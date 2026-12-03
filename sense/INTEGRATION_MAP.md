# M5mOsH SENSE — Existing Project Reuse Map

**Status:** Read-only inventory and integration design  
**Owner:** M5mOsH  
**Rights:** © M5mOsH All Rights Reserved

This map records relevant existing M5mOsH assets inspected while extending SENSE. It is intended to prevent duplicated implementations and preserve existing project boundaries.

## 1. M5mOsH Voice Nexus / SADA Voice

**Location:** `m5moshbk/refactored-potato/sada-voice/`

Observed components:
- FastAPI audio routes for speech-to-text, voiceprint prototype, and verification.
- Speech-to-text integration path using OpenAI when configured.
- Voiceprint prototype hashes the exact audio-file bytes with SHA-256 and compares exact hash equality.
- Next.js frontend and SQLAlchemy data models.

Engineering conclusion:
- SHA-256 file hashing proves only byte-for-byte file equality; it is not a speaker biometric.
- SENSE does not replace the existing speech-to-text prototype.
- SENSE adds local signal analysis, time-indexed F0, consent-gated event tracking, and encrypted identifier storage.
- Any future shared speaker model must be evaluated and integrated deliberately, not inferred from the existing hash prototype.

## 2. ROOH Sensory Lab

**Location:** `m5moshbk/M5mOsH-Task-Orchestrator/rooh-lab/`

Observed capabilities in the existing v0.2 prototype:
- User-started microphone permission and local level meter through browser media APIs.
- Local speech synthesis (TTS).
- Browser speech recognition when the browser exposes it.
- Local camera preview.
- User-started screen sharing and explicit frame export.
- Optional ROOH Realtime WebRTC session; microphone audio is transmitted to OpenAI after the user starts the session, and screen frames are sent only after separate screen-sharing consent.
- No persistent raw-audio recording, speaker diarization, or persistent multimodal memory in the inspected prototype.

Integration decision:
- SENSE should not duplicate ROOH's microphone permission and capture UI.
- The current ROOH prototype does not expose a durable WAV export/handoff contract; it therefore cannot yet feed SENSE analysis automatically.
- Future bridge: add a separate, explicit **Export consented audio for local analysis** action in ROOH, then let SENSE analyze the user-selected WAV locally.
- Keep ROOH Realtime streaming separate from SENSE's offline local analysis. Never silently copy or persist the live stream.

## 3. M5mOsH Intelligence API

**Location:** `m5moshbk/M5mOsH-intelligence/`

Observed reusable architecture:
- Authenticated FastAPI API patterns.
- Strict metadata allowlists and request-size controls.
- Shared M5mOsH event-envelope JSON Schema.
- Evidence governance primitives with a hash-linked evidence ledger and scoped approval helper.
- Unit tests for request controls, event contracts, and evidence governance.

Integration decision:
- SENSE may later publish sanitized aggregate event metadata using the shared event-envelope contract.
- Do not transmit raw audio, plaintext account IDs, encrypted identifier ciphertext, voice embeddings, or private local paths to NEXUS/Intelligence.
- Keep SENSE's local event ledger independent until a separately reviewed transport and persistence contract exists.

## 4. SENSE responsibility boundary

| Capability | Existing project | SENSE role |
|---|---|---|
| Browser mic permission and level meter | ROOH Sensory Lab | Reuse through explicit file handoff later |
| Arabic TTS / browser ASR | ROOH + Voice Nexus | Do not duplicate in the core |
| Exact audio-file hash | Voice Nexus | Document as file integrity only |
| Local Pitch/F0 contour and signal metrics | New SENSE core | Own and maintain |
| Click event ledger | New SENSE core | Own and maintain |
| Account ID encryption at rest | New SENSE core | Own and maintain |
| Shared metadata evidence envelope | M5mOsH Intelligence / SADA contracts | Integrate later with explicit review |
| Speaker diarization | Not present in inspected projects | Future gated SENSE phase only |

## 5. Verification boundary

This is a source-code and documentation inventory, not a live deployment or runtime test. No existing project was modified by this inventory. The SENSE branch contains no production integration to ROOH, Voice Nexus, SADA, NEXUS, or the Intelligence API yet.

© M5mOsH All Rights Reserved
