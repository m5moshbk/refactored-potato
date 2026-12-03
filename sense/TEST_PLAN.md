# SENSE Verification Plan

| Test | Requirement | Current state |
|---|---|---|
| Consent gate | unknown/denied events rejected | implemented |
| ID provenance | target_id without provenance rejected | implemented |
| Hash chain | sequential linkage and verification | implemented |
| Tamper detection | payload modification detected | implemented |
| WAV validation | malformed/empty/oversized/non-PCM rejected | implemented; expand fixtures |
| Pitch estimate | synthetic tone within tolerance | implemented |
| Real speech benchmark | labeled, consented audio corpus | not run |
| iOS adapter | app-scoped events and visible mic permission | not implemented |
| Windows adapter | app-scoped events | not implemented |
| Browser extension | explicit host permissions | not implemented |
| Authentication | adapter/API identity and authorization | not implemented |
| ID field encryption | encrypted target_id at rest with managed key | not implemented — synthetic IDs only |\n| Retention/deletion | bounded retention and verified deletion workflow | not implemented |\n| Signed checkpoints | protected signing key + immutable backup | not implemented |

## Acceptance boundary
Passing unit tests establishes only the tested local-core behaviors. It does not establish speaker recognition, production security, legal compliance, or platform-wide event capture.
