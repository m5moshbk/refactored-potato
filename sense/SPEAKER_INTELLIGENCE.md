# M5mOsH SENSE — Speaker Intelligence Design

**Status:** Architecture proposal only — not implemented  
**Scope:** Anonymous speaker diarization and detection of a previously unseen voice segment in a user-supplied recording  
**Owner:** M5mOsH  
**Rights:** © M5mOsH All Rights Reserved

## 1. Product meaning

SENSE distinguishes two different tasks:

1. **Speaker diarization:** identify which anonymous voice segment is speaking within one supplied recording. Output labels are temporary labels such as `SPEAKER_01`, `SPEAKER_02`; they are not names or real-world identities.
2. **Cross-recording speaker verification:** assess whether two recordings may come from the same person. This is biometric comparison and is **not part of the current release**. It requires separate explicit opt-in, legal/privacy review, anti-spoof testing, and calibrated human-reviewed thresholds.

"New voice detected" in the first future release means a new anonymous speaker cluster in the current recording, not a person's identity being discovered.

## 2. Proposed pipeline

1. User selects and supplies a recording; no covert or always-on microphone capture.
2. Validate codec, duration, sample rate, channel count, and file size.
3. Voice Activity Detection (VAD) identifies speech regions.
4. Overlap detection flags simultaneous speech rather than forcing a false single-speaker assignment.
5. Speaker embedding model creates local, short-lived segment representations.
6. Clustering groups segments into anonymous speaker labels.
7. Novelty check marks segments that do not fit existing clusters as a new anonymous candidate.
8. Human review can correct labels and mark uncertain segments.
9. Export only the minimum approved result; delete intermediate embeddings according to retention policy.

## 3. Feature layers

- Current core: RMS, dBFS, peak, clipping ratio, estimated F0, and time-indexed pitch contour.
- Future signal layer: spectrogram, spectral centroid/rolloff, zero-crossing rate, and voiced/unvoiced regions.
- Future diarization layer: VAD segments, overlap markers, speaker embeddings, clustering, confidence, and uncertainty.
- Do not treat pitch, accent, timbre, or a single embedding score as proof of identity.

## 4. Privacy and security gates

- Explicit permission for each supplied recording and any retained speaker representation.
- Local processing by default; no upload without a separate user action.
- Encrypt embeddings at rest with managed keys; never store keys alongside the data.
- Per-recording or per-subject key strategy before enabling retention.
- Retention period, deletion, export, consent withdrawal, and audit trail must be implemented and tested.
- No training on user recordings unless separately and explicitly opted into.
- No inferred age, gender, ethnicity, health, emotion, or other sensitive personal attributes.
- No identity lookup against public or private voice databases.

## 5. Evaluation protocol

Use a consented, labeled, representative Arabic and multilingual test corpus separated by speaker between train, validation, and test splits.

Measure:
- Diarization Error Rate (DER) and Jaccard Error Rate (JER).
- Missed speech, false alarm, and speaker-confusion components.
- Novel-speaker precision/recall and false-new-speaker rate.
- For any separately approved verification task: FAR, FRR, EER, ROC/DET curves, and calibrated operating thresholds.
- Robustness across devices, codecs, noise, reverberation, short utterances, overlapping speech, and dialect variation.

Thresholds must be selected from measured validation results and documented with confidence intervals. Do not invent an accuracy percentage or declare a speaker match when evidence is insufficient.

## 6. Release gates

| Gate | Required evidence | Status |
|---|---|---|
| G1 | VAD and segmentation benchmarks | Not started |
| G2 | Anonymous diarization model evaluation | Not started |
| G3 | New-cluster precision/recall and uncertainty handling | Not started |
| G4 | Local encrypted embedding vault and deletion workflow | Not started |
| G5 | Human review and consent withdrawal | Not started |
| G6 | Independent security/privacy/legal review | Not started |
| G7 | Cross-recording verification, if ever separately approved | Not in current scope |

## 7. Current boundary

The current SENSE implementation does **not** recognize people, create biometric voiceprints, identify a speaker across recordings, or detect new speakers. It analyzes signal properties and preserves pitch contours only. This document is a design contract for a future, separately gated phase.

© M5mOsH All Rights Reserved
