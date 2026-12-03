# SENSE Verification Plan

| Test | Requirement | Current state |
|---|---|---|
| Consent gate | unknown/denied events rejected | implemented |
| ID provenance | target_id without provenance rejected | implemented |
| ID encryption | AES-256-GCM before SQLite persistence | implemented; CI passed |
| ID lookup | keyed HMAC fingerprint | implemented; CI passed |
| Missing key | real account ID rejected when key unavailable | implemented; CI passed |
| Hash chain | sequential linkage and verification | implemented |
| Tamper detection | payload modification detected | implemented |
| WAV validation | malformed/empty/oversized/non-PCM rejected | implemented; expand fixtures |
| Pitch estimate | synthetic tone within tolerance | implemented |
| Pitch contour | time-indexed F0 profile is preserved/exportable | implemented |
| Browser consent | capture starts only after explicit user action | implemented |
| Browser scope | active tab only; no broad host permission | implemented |
| Browser export | local JSON export, no server upload | implemented |
| Import idempotency | duplicate event IDs are skipped | implemented |
| Pythonista iOS adapter | Python 3.10-compatible app-scoped events | implemented |
| Windows adapter | app-scoped Python UI event hooks | implemented |
| Speaker diarization | anonymous speaker labels in user-supplied audio | design only |
| New-speaker candidate detection | measured precision/recall and uncertainty | design only |
| Cross-recording speaker verification | separate opt-in and independent biometric review | not in current scope |
| Native iOS Swift adapter | native SwiftUI integration | not implemented |
| Real speech benchmark | labeled, consented audio corpus | not run |
| Adapter authentication | source authentication and origin allowlists | not implemented |
| Key rotation | versioned rotation and re-encryption | not implemented |
| Retention/deletion | bounded retention and verified deletion workflow | not implemented |
| Signed checkpoints | protected signing key + immutable backup | not implemented |

## Acceptance boundary
Passing unit tests establishes only the tested local-core behaviors. It does not establish speaker recognition, production security, legal compliance, or platform-wide event capture.
