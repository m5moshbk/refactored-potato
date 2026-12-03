"""Local WAV PCM signal analysis. No audio is persisted or uploaded."""
from __future__ import annotations

import math
import statistics
import struct
import wave
from pathlib import Path


class AudioValidationError(ValueError):
    pass


def _decode_pcm(raw: bytes, sample_width: int) -> list[float]:
    if sample_width == 1:
        return [(b - 128) / 128.0 for b in raw]
    if sample_width == 2:
        count = len(raw) // 2
        return [x / 32768.0 for x in struct.unpack("<" + "h" * count, raw)]
    if sample_width == 3:
        values = []
        for i in range(0, len(raw), 3):
            value = int.from_bytes(raw[i:i + 3], "little", signed=False)
            if value & 0x800000:
                value -= 1 << 24
            values.append(value / 8388608.0)
        return values
    if sample_width == 4:
        count = len(raw) // 4
        return [x / 2147483648.0 for x in struct.unpack("<" + "i" * count, raw)]
    raise AudioValidationError("Only 8/16/24/32-bit PCM WAV files are supported.")


def _estimate_pitch(frame: list[float], sample_rate: int, min_hz: float, max_hz: float) -> tuple[float | None, float]:
    if not frame:
        return None, 0.0
    mean = sum(frame) / len(frame)
    centered = [x - mean for x in frame]
    energy = sum(x * x for x in centered) / len(centered)
    if energy < 1e-5:
        return None, 0.0
    min_lag = max(1, int(sample_rate / max_hz))
    max_lag = min(len(centered) // 2, int(sample_rate / min_hz))
    if max_lag <= min_lag:
        return None, 0.0
    correlations = []
    for lag in range(min_lag, max_lag + 1):
        left = centered[:-lag]
        right = centered[lag:]
        corr = sum(a * b for a, b in zip(left, right))
        norm = math.sqrt(sum(a * a for a in left) * sum(b * b for b in right))
        correlations.append(corr / norm if norm else 0.0)

    # Prefer the earliest strong local peak to avoid selecting a multiple of
    # the true period (a common octave/subharmonic error in raw autocorrelation).
    global_peak = max(correlations)
    threshold = max(0.55, global_peak * 0.85)
    for index in range(1, len(correlations) - 1):
        current = correlations[index]
        if current >= threshold and current >= correlations[index - 1] and current >= correlations[index + 1]:
            best_lag = min_lag + index
            return sample_rate / best_lag, current
    return None, max(0.0, global_peak)


def _anti_alias_decimate(signal: list[float], factor: int) -> list[float]:
    """Windowed-sinc low-pass filtering before integer decimation."""
    if factor <= 1:
        return signal[:]
    radius = 6 * factor
    cutoff = 0.45 / factor
    kernel = []
    for offset in range(-radius, radius + 1):
        if offset == 0:
            sinc = 2.0 * cutoff
        else:
            sinc = math.sin(2.0 * math.pi * cutoff * offset) / (math.pi * offset)
        window = 0.54 + 0.46 * math.cos(math.pi * offset / radius)
        kernel.append(sinc * window)
    output = []
    for center in range(0, len(signal), factor):
        weighted = 0.0
        weight_sum = 0.0
        for index, weight in enumerate(kernel):
            source_index = center + index - radius
            if 0 <= source_index < len(signal):
                weighted += signal[source_index] * weight
                weight_sum += weight
        output.append(weighted / weight_sum if weight_sum else signal[center])
    return output


def analyze_wav(
    path: str | Path,
    *,
    max_bytes: int = 20 * 1024 * 1024,
    max_duration_seconds: float = 30.0,
    min_pitch_hz: float = 60.0,
    max_pitch_hz: float = 400.0,
) -> dict:
    file_path = Path(path).expanduser().resolve()
    if file_path.suffix.lower() != ".wav" or not file_path.is_file():
        raise AudioValidationError("Provide an existing local .wav file.")
    if file_path.stat().st_size > max_bytes:
        raise AudioValidationError("Audio file exceeds the configured size limit.")
    try:
        with wave.open(str(file_path), "rb") as wav:
            channels = wav.getnchannels()
            width = wav.getsampwidth()
            sample_rate = wav.getframerate()
            frames_count = wav.getnframes()
            compression = wav.getcomptype()
            if compression != "NONE":
                raise AudioValidationError("Compressed WAV is not supported; use PCM WAV.")
            if channels not in (1, 2):
                raise AudioValidationError("Only mono or stereo WAV is supported.")
            if not 8000 <= sample_rate <= 96000:
                raise AudioValidationError("Sample rate must be between 8 kHz and 96 kHz.")
            if width not in (1, 2, 3, 4):
                raise AudioValidationError("Only 8/16/24/32-bit PCM is supported.")
            if frames_count <= 0:
                raise AudioValidationError("Audio file is empty.")
            duration = frames_count / sample_rate
            if duration > max_duration_seconds:
                raise AudioValidationError(f"Audio duration exceeds {max_duration_seconds:g} seconds.")
            raw = wav.readframes(frames_count)
    except (wave.Error, EOFError) as exc:
        raise AudioValidationError("Invalid or unsupported WAV file.") from exc

    interleaved = _decode_pcm(raw, width)
    channel_signals = [interleaved[index::channels] for index in range(channels)]
    if not channel_signals or not channel_signals[0]:
        raise AudioValidationError("Audio file contains no decodable samples.")

    # Measure all channels independently so opposite-phase stereo does not cancel.
    sample_count = sum(len(channel) for channel in channel_signals)
    peak = max(abs(sample) for channel in channel_signals for sample in channel)
    rms = math.sqrt(
        sum(sample * sample for channel in channel_signals for sample in channel) / sample_count
    )
    positive_full_scale = (2 ** (width * 8 - 1) - 1) / (2 ** (width * 8 - 1))
    clipped = sum(
        1 for channel in channel_signals for sample in channel
        if sample <= -1.0 or sample >= positive_full_scale
    )

    # Analyze the strongest channel to avoid destructive phase cancellation.
    pitch_source = max(
        channel_signals,
        key=lambda channel: sum(sample * sample for sample in channel) / len(channel),
    )
    decimation = max(1, math.ceil(sample_rate / 8000))
    pitch_rate = sample_rate / decimation
    pitch_signal = _anti_alias_decimate(pitch_source, decimation)
    frame_size = max(1, int(pitch_rate * 0.040))
    hop = max(1, int(pitch_rate * 0.020))
    pitches, confidences, pitch_contour = [], [], []
    for start in range(0, len(pitch_signal) - frame_size + 1, hop):
        frame = pitch_signal[start:start + frame_size]
        pitch, confidence = _estimate_pitch(frame, int(pitch_rate), min_pitch_hz, max_pitch_hz)
        if pitch is not None:
            pitches.append(pitch)
            confidences.append(confidence)
            pitch_contour.append({
                "time_seconds": round(start / pitch_rate, 3),
                "pitch_hz": round(pitch, 2),
                "confidence": round(confidence, 3),
            })

    pitch_min = min(pitches) if pitches else None
    pitch_max = max(pitches) if pitches else None
    return {
        "filename": file_path.name,
        "duration_seconds": round(frames_count / sample_rate, 4),
        "sample_rate_hz": sample_rate,
        "channels": channels,
        "sample_width_bits": width * 8,
        "rms": round(rms, 6),
        "rms_dbfs": round(20 * math.log10(max(rms, 1e-12)), 2),
        "peak": round(peak, 6),
        "clipped_sample_ratio": round(clipped / sample_count, 6),
        "pitch_median_hz": round(statistics.median(pitches), 2) if pitches else None,
        "pitch_min_hz": round(pitch_min, 2) if pitch_min is not None else None,
        "pitch_max_hz": round(pitch_max, 2) if pitch_max is not None else None,
        "pitch_range_hz": round(pitch_max - pitch_min, 2) if pitch_min is not None else None,
        "pitch_contour": pitch_contour,
        "voiced_frames": len(pitches),
        "mean_pitch_confidence": round(statistics.mean(confidences), 3) if confidences else None,
        "analysis_scope": "signal_measurements_only",
        "identity_inference": False,
        "raw_audio_persisted": False,
    }
