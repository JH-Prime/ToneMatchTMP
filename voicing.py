"""guitar stem에서 코드와 보이싱 특성을 보수적으로 추정한다.

오디오만으로 동일 음높이의 정확한 현·프렛 조합을 유일하게 복원할 수 없으므로,
검출 결과는 구성음·베이스/역위·음역·간격과 별도의 연주 후보 운지로 구분한다.
"""

from __future__ import annotations

import math
import re
from dataclasses import asdict, dataclass, field, replace
from functools import lru_cache
from typing import Iterable

import numpy as np

from guitar_shapes import candidate_shapes


NOTE_NAMES = ("C", "C♯", "D", "E♭", "E", "F", "F♯", "G", "A♭", "A", "B♭", "B")
CHORD_INTERVALS: dict[str, tuple[int, ...]] = {
    "power5": (0, 7),
    "major": (0, 4, 7),
    "minor": (0, 3, 7),
    "sus2": (0, 2, 7),
    "sus4": (0, 5, 7),
    "dim": (0, 3, 6),
    "7": (0, 4, 7, 10),
    "maj7": (0, 4, 7, 11),
    "min7": (0, 3, 7, 10),
    "6": (0, 4, 7, 9),
    "min6": (0, 3, 7, 9),
    "min7b5": (0, 3, 6, 10),
    "dim7": (0, 3, 6, 9),
    "aug": (0, 4, 8),
    "add9": (0, 4, 7, 2),
    "minadd9": (0, 3, 7, 2),
    "9": (0, 4, 7, 10, 2),
    "maj9": (0, 4, 7, 11, 2),
    "min9": (0, 3, 7, 10, 2),
    "7sus4": (0, 5, 7, 10),
    "7sus2": (0, 2, 7, 10),
    # 11·13화음은 모든 확장 구성음이 실제 관측된 경우만 채택한다.
    # 연주에서 흔한 5도·11도 생략이나 루트리스 보이싱을 임의로 보충하지 않는다.
    "11": (0, 4, 7, 10, 2, 5),
    "maj11": (0, 4, 7, 11, 2, 5),
    "min11": (0, 3, 7, 10, 2, 5),
    "13": (0, 4, 7, 10, 2, 5, 9),
    "maj13": (0, 4, 7, 11, 2, 5, 9),
    "min13": (0, 3, 7, 10, 2, 5, 9),
    "minmaj7": (0, 3, 7, 11),
    "minmaj9": (0, 3, 7, 11, 2),
    "6add9": (0, 4, 7, 9, 2),
    "min6add9": (0, 3, 7, 9, 2),
    "7b5": (0, 4, 6, 10),
    "7sharp5": (0, 4, 8, 10),
    "7b9": (0, 4, 7, 10, 1),
    "7sharp9": (0, 4, 7, 10, 3),
    "7sharp11": (0, 4, 7, 10, 6),
    "7b13": (0, 4, 7, 10, 8),
    "maj7sharp5": (0, 4, 8, 11),
    "maj7sharp11": (0, 4, 7, 11, 6),
    "add11": (0, 4, 7, 5),
    "minadd11": (0, 3, 7, 5),
}
CHORD_SUFFIX = {
    "power5": "5",
    "major": "",
    "minor": "m",
    "sus2": "sus2",
    "sus4": "sus4",
    "dim": "dim",
    "7": "7",
    "maj7": "maj7",
    "min7": "m7",
    "6": "6",
    "min6": "m6",
    "min7b5": "m7♭5",
    "dim7": "dim7",
    "aug": "aug",
    "add9": "add9",
    "minadd9": "m(add9)",
    "9": "9",
    "maj9": "maj9",
    "min9": "m9",
    "7sus4": "7sus4",
    "7sus2": "7sus2",
    "11": "11",
    "maj11": "maj11",
    "min11": "m11",
    "13": "13",
    "maj13": "maj13",
    "min13": "m13",
    "minmaj7": "m(maj7)",
    "minmaj9": "m(maj9)",
    "6add9": "6/9",
    "min6add9": "m6/9",
    "7b5": "7♭5",
    "7sharp5": "7♯5",
    "7b9": "7♭9",
    "7sharp9": "7♯9",
    "7sharp11": "7♯11",
    "7b13": "7♭13",
    "maj7sharp5": "maj7♯5",
    "maj7sharp11": "maj7♯11",
    "add11": "add11",
    "minadd11": "m(add11)",
    "unknown": "?",
}

# A missing perfect fifth is allowed only when the root, third and every
# named extension remain observed. Altered fifths and bare triads stay strict.
_OPTIONAL_FIFTH_TYPES = frozenset(("7", "maj7", "min7", "9", "maj9", "min9"))
_OMITTED_FIFTH_PENALTY = 0.06


@dataclass(frozen=True)
class VoicingEvent:
    """하나로 합쳐진 시간 구간의 코드·보이싱 추정값을 정의한다."""

    start_seconds: float
    end_seconds: float
    root_pc: int | None
    chord_type: str
    symbol: str
    bass_pc: int | None
    inversion: str
    pitch_classes: tuple[int, ...]
    register: str
    spacing: str
    confidence: float
    candidate_shapes: tuple[dict, ...]
    alternatives: tuple[dict, ...] = ()
    evidence: dict = field(default_factory=dict)


@dataclass(frozen=True)
class VoicingAnalysis:
    """전체 코드 보이싱 분석의 설정·통계·시간 이벤트를 정의한다."""

    schema: str
    method: str
    window_seconds: float
    hop_seconds: float
    event_count: int
    tonal_coverage: float
    events: tuple[VoicingEvent, ...]
    limitations: tuple[str, ...]
    diagnostics: dict = field(default_factory=dict)


def _next_power_of_two(value: int) -> int:
    """FFT 효율을 위해 입력 이상인 가장 작은 2의 거듭제곱을 구한다."""
    return 1 << max(1, int(value - 1).bit_length())


@lru_cache(maxsize=8)
def _guitar_midi_frequencies(tuning_reference_hz: float = 440.0) -> tuple[np.ndarray, np.ndarray]:
    """기타 기본음과 주요 배음을 포괄하는 MIDI 번호와 주파수를 만든다."""
    midi = np.arange(28, 89, dtype=np.int16)
    frequencies = tuning_reference_hz * np.power(2.0, (midi.astype(np.float64) - 69.0) / 12.0)
    return midi, frequencies


@lru_cache(maxsize=8)
def _analysis_window(length: int) -> np.ndarray:
    """같은 길이의 보이싱 창이 반복될 때 재사용할 Hann 창을 만든다."""
    return np.hanning(int(length))


def _local_spectral_peak(magnitude: np.ndarray, frequency: float, sample_rate: int, fft_size: int) -> float:
    """목표 주파수 부근 세 FFT bin 중 가장 큰 크기를 반환한다."""
    index = int(round(frequency * fft_size / sample_rate))
    if index < 1 or index >= len(magnitude) - 1:
        return 0.0
    return float(np.max(magnitude[index - 1 : index + 2]))


def _spectral_peaks(
    magnitude: np.ndarray,
    frequencies: np.ndarray,
    sample_rate: int,
    fft_size: int,
) -> np.ndarray:
    """여러 목표 주파수 주변의 세 FFT bin 최댓값을 네이티브 NumPy 연산으로 함께 구한다."""
    indexes = np.rint(frequencies * fft_size / sample_rate).astype(np.int64)
    valid = (indexes >= 1) & (indexes < len(magnitude) - 1)
    safe = np.clip(indexes, 1, max(1, len(magnitude) - 2))
    peaks = np.maximum.reduce((magnitude[safe - 1], magnitude[safe], magnitude[safe + 1]))
    return np.where(valid, peaks, 0.0).astype(np.float64, copy=False)


def _independent_pitch_peaks(
    magnitude: np.ndarray, frequencies: np.ndarray, sample_rate: int, fft_size: int
) -> np.ndarray:
    """국소 잡음보다 뚜렷한 기본음만 남기고 낮은 음의 정수배 배음 중복을 억제한다."""
    resolution = sample_rate / fft_size
    amplitudes = np.zeros(len(frequencies), dtype=np.float64)
    measured = np.zeros(len(frequencies), dtype=np.float64)
    for note_index, frequency in enumerate(frequencies):
        center = int(round(frequency / resolution))
        radius = max(1, int(math.ceil(frequency * 0.027 / resolution)))
        low, high = max(1, center - radius), min(len(magnitude) - 1, center + radius + 1)
        if high <= low:
            continue
        peak = low + int(np.argmax(magnitude[low:high]))
        if peak <= 0 or peak >= len(magnitude) - 1:
            continue
        value = float(magnitude[peak])
        if value <= 0 or value < max(float(magnitude[peak - 1]), float(magnitude[peak + 1])):
            continue
        # 로그 포물선 보간으로 인접 MIDI bin이 같은 저음 피크를 중복 채택하지 않는다.
        triple = np.log(np.maximum(magnitude[peak - 1 : peak + 2], np.finfo(float).tiny))
        denominator = float(triple[0] - 2.0 * triple[1] + triple[2])
        offset = float(np.clip(0.5 * (triple[0] - triple[2]) / denominator, -0.5, 0.5)) if denominator < -1e-12 else 0.0
        actual_frequency = (peak + offset) * resolution
        if abs(1200.0 * math.log2(actual_frequency / frequency)) > 42.0:
            continue
        noise_radius = max(12, int(round(frequency * 0.16 / resolution)))
        neighborhood = magnitude[max(1, peak - noise_radius) : min(len(magnitude), peak + noise_radius + 1)]
        noise_floor = float(np.median(neighborhood))
        if value < 4.5 * max(noise_floor, np.finfo(float).tiny):
            continue
        amplitudes[note_index] = max(0.0, value - noise_floor)
        measured[note_index] = actual_frequency
    # 분명한 낮은 기본음과 같은 배음열에 속하는 피크는 독립적인 기타 음의 증거가 아니다.
    # 낮은 음이 없는 높은 음은 그대로 남기며, 누락된 기본음을 가정해 새 음을 만들지 않는다.
    strongest = float(np.max(amplitudes)) if amplitudes.size else 0.0
    if strongest <= 0:
        return amplitudes
    amplitudes[amplitudes < strongest * 0.055] = 0.0
    for lower in range(len(amplitudes)):
        if amplitudes[lower] <= 0:
            continue
        for upper in range(lower + 1, len(amplitudes)):
            if amplitudes[upper] <= 0 or amplitudes[lower] < amplitudes[upper] * 0.18:
                continue
            ratio = measured[upper] / measured[lower]
            harmonic = int(round(ratio))
            if 2 <= harmonic <= 32 and abs(measured[upper] - harmonic * measured[lower]) <= max(resolution * 0.65, measured[upper] * 0.0018):
                amplitudes[upper] = 0.0
    return amplitudes


def _fft_fundamentals(window: np.ndarray, sample_rate: int, frequencies: np.ndarray) -> tuple[np.ndarray, float]:
    """Resolve independent pitches without cancelling opposite-phase stereo channels."""
    channel_samples = window[:, None] if window.ndim == 1 else window
    centered = channel_samples.astype(np.float64, copy=False) - np.mean(channel_samples, axis=0, dtype=np.float64)
    rms = math.sqrt(float(np.mean(centered * centered))) if centered.size else 0.0
    fft_size = _next_power_of_two(len(centered))
    tapered = centered * _analysis_window(len(centered))[:, None]
    spectrum = np.fft.rfft(tapered, n=fft_size, axis=0)
    magnitude = np.sqrt(np.mean(np.abs(spectrum) ** 2, axis=1))
    return _independent_pitch_peaks(magnitude, frequencies, sample_rate, fft_size), rms


def _window_pitch_profile(window: np.ndarray, sample_rate: int, tuning_reference_hz: float = 440.0) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """Combine sustained FFT peaks with pitches repeatedly resolved within the same window."""
    midi, frequencies = _guitar_midi_frequencies(tuning_reference_hz)
    pitches, rms = _fft_fundamentals(window, sample_rate, frequencies)
    short_size = max(2048, round(.4 * sample_rate))
    if rms >= 1e-5 and pitches.any() and len(window) >= 2 * short_size:
        # Rearticulated notes may cancel across one long FFT. Pool magnitudes
        # after measuring local fundamentals; a lone short-window peak cannot
        # introduce a pitch. The long view retains its low-frequency resolution.
        starts = range(0, len(window) - short_size + 1, short_size // 2)
        short_peaks = np.stack([_fft_fundamentals(window[start:start + short_size], sample_rate, frequencies)[0]
                                for start in starts])
        repeated = short_peaks.mean(axis=0)
        repeated[np.count_nonzero(short_peaks, axis=0) < 2] = 0.0
        if repeated.any():
            pitches = pitches / pitches.max() + repeated / repeated.max()
    chroma = np.zeros(12, dtype=np.float64)
    octave_weights = np.where((midi >= 40) & (midi <= 76), 1.0, 0.72)
    np.add.at(chroma, midi.astype(np.int64) % 12, pitches * octave_weights)
    if float(np.sum(chroma)) > 0:
        chroma /= float(np.sum(chroma))
    return chroma, pitches, pitches, rms


def _score_chord(chroma: np.ndarray, root: int, chord_type: str) -> float:
    """구성음 보상과 비구성음 벌점을 조합해 한 코드 템플릿 점수를 만든다."""
    intervals = CHORD_INTERVALS[chord_type]
    included = np.array([(root + interval) % 12 for interval in intervals], dtype=int)
    threshold = max(float(np.max(chroma)) * 0.12, 1e-12)
    optional = (np.array(intervals) == 7) & (chord_type in _OPTIONAL_FIFTH_TYPES)
    if np.any(chroma[included[~optional]] < threshold):
        return -1.0
    coverage = float(np.sum(chroma[included]))
    outside_mask = np.ones(12, dtype=bool)
    outside_mask[included] = False
    if chord_type == "power5" and float(np.sum(chroma[outside_mask])) > 0.18:
        return -1.0
    # 평균 음 에너지로 비교하면 같은 입력에서 5음 코드가 3화음보다 불리해진다.
    # 전체 설명력에서 음 개수 비용을 빼서 실재하는 확장음은 보존하되 매우 약한
    # 잔여 피크 하나만으로 더 복잡한 이름을 선택하지 않는다.
    outside = float(np.sum(chroma[outside_mask]))
    omitted = bool(np.any(chroma[included[optional]] < threshold))
    return coverage - 0.35 * outside - 0.045 * max(0, len(intervals) - 2) - _OMITTED_FIFTH_PENALTY * omitted


@lru_cache(maxsize=1)
def _template_groups():
    """Same-sized templates share array operations, not new scoring rules."""
    groups = []
    for size in sorted({len(notes) for notes in CHORD_INTERVALS.values()}):
        labels = [(root, kind) for root in range(12) for kind, notes in CHORD_INTERVALS.items()
                  if len(notes) == size]
        included = [[(root + interval) % 12 for interval in CHORD_INTERVALS[kind]] for root, kind in labels]
        outside = [[pc for pc in range(12) if pc not in notes] for notes in included]
        optional = [[interval == 7 and kind in _OPTIONAL_FIFTH_TYPES for interval in CHORD_INTERVALS[kind]]
                    for _root, kind in labels]
        groups.append((labels, np.array(included), np.array(outside), np.array(optional), size))
    return groups


def _template_scores(chroma):
    """Vectorized equivalent of _score_chord, including tone and power gates."""
    threshold = max(float(np.max(chroma)) * .12, 1e-12)
    result = []
    for labels, included, outside, optional, size in _template_groups():
        energies = chroma[included]
        outside_energy = np.sum(chroma[outside], axis=1)
        scores = np.sum(energies, axis=1) - .35 * outside_energy - .045 * max(0, size - 2)
        supported = energies >= threshold
        valid = np.all(supported | optional, axis=1)
        scores -= _OMITTED_FIFTH_PENALTY * np.any(~supported & optional, axis=1)
        if size == 2:  # The vocabulary's two-note template is power5 only.
            valid &= outside_energy <= .18
        scores[~valid] = -1.0
        result.extend((float(score), root, kind) for score, (root, kind) in zip(scores, labels))
    return result


def _infer_bass_pc(midi: np.ndarray, fundamentals: np.ndarray) -> int | None:
    """충분히 강한 가장 낮은 기타 음을 찾아 베이스 pitch class로 사용한다."""
    if not fundamentals.size or float(np.max(fundamentals)) <= 0:
        return None
    threshold = float(np.max(fundamentals)) * 0.16
    candidates = np.flatnonzero((fundamentals >= threshold) & (midi <= 67))
    return int(midi[int(candidates[0])] % 12) if len(candidates) else None


def _voicing_profile(midi: np.ndarray, salience: np.ndarray) -> tuple[tuple[int, ...], str, str]:
    """활성 음들의 pitch class, 평균 음역과 음 간격 폭을 보수적으로 분류한다."""
    if not salience.size or float(np.max(salience)) <= 0:
        return (), "unknown", "unknown"
    active = salience >= float(np.max(salience)) * 0.28
    active_midi = midi[active]
    active_salience = salience[active]
    if not len(active_midi):
        return (), "unknown", "unknown"
    pitch_strength: dict[int, float] = {}
    for note, strength in zip(active_midi, active_salience):
        pitch_class = int(note) % 12
        pitch_strength[pitch_class] = pitch_strength.get(pitch_class, 0.0) + float(strength)
    ordered = tuple(key for key, _value in sorted(pitch_strength.items(), key=lambda item: item[1], reverse=True)[:6])
    center = float(np.average(active_midi, weights=active_salience))
    register = "low" if center < 50 else "mid" if center < 65 else "high"
    span = int(np.max(active_midi) - np.min(active_midi))
    spacing = "close" if span <= 12 else "medium" if span <= 24 else "wide"
    return ordered, register, spacing


def _barre_shape(root_pc: int, chord_type: str, sixth_string: bool) -> dict | None:
    """검출값과 별개로 연주해 볼 수 있는 E형 또는 A형 바레 후보를 만든다."""
    if sixth_string:
        fret = (root_pc - 4) % 12
        relative = {
            "major": (0, 2, 2, 1, 0, 0),
            "minor": (0, 2, 2, 0, 0, 0),
            "7": (0, 2, 0, 1, 0, 0),
            "maj7": (0, 2, 1, 1, 0, 0),
            "min7": (0, 2, 0, 0, 0, 0),
            "power5": (0, 2, 2, -1, -1, -1),
        }.get(chord_type)
        label = "E-shape barre"
    else:
        fret = (root_pc - 9) % 12
        relative = {
            "major": (-1, 0, 2, 2, 2, 0),
            "minor": (-1, 0, 2, 2, 1, 0),
            "7": (-1, 0, 2, 0, 2, 0),
            "maj7": (-1, 0, 2, 1, 2, 0),
            "min7": (-1, 0, 2, 0, 1, 0),
            "power5": (-1, 0, 2, 2, -1, -1),
        }.get(chord_type)
        label = "A-shape barre"
    if relative is None:
        return None
    frets: list[int | str] = ["x" if value < 0 else int(fret + value) for value in relative]
    return {"label": label, "frets_low_e_to_high_e": frets, "detected": False}


def candidate_guitar_shapes(root_pc: int | None, chord_type: str) -> tuple[dict, ...]:
    """코드 이름을 실제로 시험할 수 있는 최대 두 개의 일반 운지 후보로 바꾼다."""
    if root_pc is None or chord_type == "unknown":
        return ()
    shapes = [
        shape
        for shape in (
            _barre_shape(root_pc, chord_type, True),
            _barre_shape(root_pc, chord_type, False),
        )
        if shape is not None
    ]
    if shapes:
        return tuple(shapes[:2])
    intervals = CHORD_INTERVALS.get(chord_type)
    return candidate_shapes(root_pc, chord_type, intervals) if intervals else ()


def _classify_window(chroma: np.ndarray, salience: np.ndarray, fundamentals: np.ndarray, rms: float,
                     midi: np.ndarray | None = None) -> dict:
    """한 분석창을 코드, 베이스/역위, 음역, 간격과 신뢰도로 분류한다."""
    if midi is None:
        midi, _frequencies = _guitar_midi_frequencies()
    if rms < 1e-5:
        return _unknown_window({}, 'low_signal')
    observed = tuple(int(pc) for pc in np.flatnonzero(chroma >= max(float(np.max(chroma)) * 0.12, 1e-12)))
    uncertain = {'evidence': {'observed_pitch_classes': observed}}
    if float(np.max(chroma)) < 0.10 or len(observed) < 2:
        return _unknown_window(uncertain, 'insufficient_tonal_evidence')
    bass_pc = _infer_bass_pc(midi, fundamentals)
    candidates = sorted(
        ((score + (0.018 if root == bass_pc else 0.0), root, chord_type)
         for score, root, chord_type in _template_scores(chroma)),
        reverse=True,
    )
    best_score, root, chord_type = candidates[0]
    if best_score < 0:
        return _unknown_window(uncertain, 'insufficient_tonal_evidence')
    runner_score = max(0.0, candidates[1][0])
    intervals = CHORD_INTERVALS[chord_type]
    coverage = float(np.sum(chroma[[(root + interval) % 12 for interval in intervals]]))
    margin = min(0.15, max(0.0, best_score - runner_score))
    confidence = float(np.clip(0.18 + 1.7 * margin + 0.70 * max(0.0, coverage - 0.38), 0.0, 1.0))
    _pitch_classes, register, spacing = _voicing_profile(midi, salience)
    if confidence < 0.34 or coverage < 0.60:
        # Display-only alternatives still require all non-optional tones locally.
        # They never enter the accepted-chord or temporal candidate pool.
        alternatives = []
        for score, candidate_root, candidate_type in candidates:
            if score < max(0.0, best_score - .040):
                break
            pcs = tuple((candidate_root + note) % 12 for note in CHORD_INTERVALS[candidate_type])
            if float(np.sum(chroma[list(pcs)])) < .50:
                continue
            symbol = NOTE_NAMES[candidate_root] + CHORD_SUFFIX[candidate_type]
            if bass_pc in pcs and bass_pc != candidate_root:
                symbol += f'/{NOTE_NAMES[bass_pc]}'
            alternatives.append({'root_pc': candidate_root, 'chord_type': candidate_type,
                                 'symbol': symbol, 'score_delta': round(best_score - score, 4)})
        uncertain['alternatives'] = tuple(alternatives[:3])
        return _unknown_window(uncertain, 'weak_match')
    evidenced = []
    # 같은 구성음인 C6/Am7, 감7 전위 등은 베이스 선호로 정렬하되 다른 해석을
    # 숨기지 않는다. 모든 후보는 현재 창에 필요한 음들이 직접 존재해야 한다.
    for score, candidate_root, candidate_type in candidates:
        if score < 0.0:
            break
        candidate_pcs = tuple((candidate_root + interval) % 12 for interval in CHORD_INTERVALS[candidate_type])
        supported_pcs = tuple(pc for pc in candidate_pcs if pc in observed)
        candidate_coverage = float(np.sum(chroma[list(candidate_pcs)]))
        if candidate_coverage < 0.60:
            continue
        candidate_confidence = min(confidence, 0.18 + 1.7 * min(0.15, max(0.0, score - runner_score))
                                   + 0.70 * max(0.0, candidate_coverage - 0.38))
        if candidate_confidence < 0.34:
            continue
        inversion = "root" if bass_pc == candidate_root else "inversion" if bass_pc in candidate_pcs else "uncertain"
        symbol = NOTE_NAMES[candidate_root] + CHORD_SUFFIX[candidate_type]
        if inversion == "inversion":
            symbol += f"/{NOTE_NAMES[bass_pc]}"
        evidenced.append({"root_pc": candidate_root, "chord_type": candidate_type, "symbol": symbol,
                          "bass_pc": bass_pc, "inversion": inversion, "pitch_classes": supported_pcs,
                          "register": register, "spacing": spacing,
                          "confidence": candidate_confidence,
                          "_score": score,
                          "evidence": {"explained_energy": round(candidate_coverage, 4),
                                       "template_margin": round(max(0.0, score - runner_score), 4),
                                       "observed_pitch_classes": observed,
                                       "required_pitch_classes": supported_pcs}})
    for candidate in evidenced:
        alternative_rows = tuple({"root_pc": other["root_pc"], "chord_type": other["chord_type"],
                                  "symbol": other["symbol"],
                                  "score_delta": round(float(candidate["_score"] - other["_score"]), 4)}
                                 for other in evidenced if other is not candidate
                                 and abs(candidate["_score"] - other["_score"]) <= 0.040)[:3]
        candidate["alternatives"] = alternative_rows
        candidate["evidence"]["ambiguous"] = bool(alternative_rows)
    result = dict(evidenced[0])
    # Compare competing variants of the same chord. An added or altered
    # extension with its own complete template does not swap two guide tones.
    best_intervals = frozenset(CHORD_INTERVALS[result['chord_type']])
    for other in evidenced[1:]:
        if result['_score'] - other['_score'] > .040:
            break
        if other['root_pc'] != result['root_pc']:
            continue
        other_intervals = frozenset(CHORD_INTERVALS[other['chord_type']])
        if len(best_intervals) != len(other_intervals):
            continue
        disputed = best_intervals ^ other_intervals
        reason = {frozenset((3, 4)): 'conflicting_third', frozenset((6, 7)): 'conflicting_fifth',
                  frozenset((7, 8)): 'conflicting_fifth', frozenset((10, 11)): 'conflicting_seventh'}.get(disputed)
        if reason and all((result['root_pc'] + degree) % 12 in observed for degree in disputed):
            alternative = {key: other[key] for key in ('root_pc', 'chord_type', 'symbol')}
            return _unknown_window(dict(result, alternatives=(alternative,)), reason)
    result["_candidates"] = [candidate for candidate in evidenced if candidate["_score"] >= best_score - 0.040]
    # 순간 멜로디가 만든 확장화음 하나가 기존 화음의 국소 증거를 목록에서
    # 지워서는 안 된다. 시간 추적에는 같은 절대 근거 기준을 통과한 모든
    # 후보를 제공하고, 표시용 대안은 여전히 근접 점수에 한정한다.
    result["_temporal_candidates"] = evidenced
    return result


def _unknown_window(window: dict, reason: str | None = None) -> dict:
    """Abstain from a chord claim while retaining bounded local observations."""
    evidence = dict(window.get('evidence', {}))
    evidence.pop('required_pitch_classes', None)
    evidence.pop('explained_energy', None)
    evidence.pop('template_margin', None)
    evidence.pop('reanalysis_recovered', None)
    evidence['uncertainty_reason'] = reason or evidence.get('uncertainty_reason',
        'temporal_instability' if window.get('chord_type', 'unknown') != 'unknown' else 'insufficient_tonal_evidence')
    alternatives = list(window.get('alternatives', ()))
    if window.get('chord_type', 'unknown') != 'unknown':
        alternatives.insert(0, {key: window[key] for key in ('root_pc', 'chord_type', 'symbol')})
    unique = {}
    for item in alternatives:
        unique.setdefault(item['symbol'], item)
    alternatives = tuple(unique.values())[:3]
    evidence['ambiguous'] = bool(alternatives)
    return {"root_pc": None, "chord_type": "unknown", "symbol": "?", "bass_pc": None,
            "inversion": "unknown", "pitch_classes": (), "register": "unknown",
            "spacing": "unknown", "confidence": 0.0, "alternatives": alternatives, "evidence": evidence,
            "_start_seconds": window.get("_start_seconds", 0.0),
            "_evidence_seconds": window.get('_evidence_seconds', .6)}


def _smooth_labels(windows: list[dict]) -> list[dict]:
    """각 창의 직접 근거와 인접 창의 반복 근거가 있는 후보만 시간 경로에 사용한다."""
    if not windows:
        return []
    candidates = [item.get("_temporal_candidates") or item.get("_candidates") or [item] for item in windows]
    if len(candidates) > 1:
        labels_by_window = [{(option["root_pc"], option["chord_type"]) for option in options}
                            for options in candidates]
        supported_candidates = []
        for index, options in enumerate(candidates):
            neighbors = set()
            if index > 0:
                neighbors.update(labels_by_window[index - 1])
            if index + 1 < len(candidates):
                neighbors.update(labels_by_window[index + 1])
            supported = [option for option in options if option["chord_type"] == "unknown"
                         or (option["root_pc"], option["chord_type"]) in neighbors]
            supported_candidates.append(supported or [_unknown_window(windows[index])])
        candidates = supported_candidates
    costs: list[list[float]] = []
    previous_indexes: list[list[int]] = []
    for index, options in enumerate(candidates):
        current_costs, current_previous = [], []
        # Finer overlapping observations must not count as extra independent
        # evidence. Legacy FFT windows keep the original 0.6-second weight.
        evidence_weight = windows[index].get("_evidence_seconds", 0.6) / 0.6
        if index:
            previous_costs = costs[-1]
            best_any = max(range(len(previous_costs)), key=previous_costs.__getitem__)
            best_same = {}
            for previous_index, before in enumerate(candidates[index - 1]):
                label = (before["root_pc"], before["chord_type"])
                if label not in best_same or previous_costs[previous_index] > previous_costs[best_same[label]]:
                    best_same[label] = previous_index
        for option in options:
            emission = float(option.get("_score", 0.0)) * evidence_weight
            if index == 0:
                current_costs.append(emission)
                current_previous.append(-1)
                continue
            label = (option["root_pc"], option["chord_type"])
            # Every label change has the same cost: one overall maximum and
            # one same-label maximum are sufficient, without a K-by-K scan.
            best_previous = best_any
            best_value = previous_costs[best_any] - 0.045
            same_index = best_same.get(label)
            if same_index is not None:
                same_value = previous_costs[same_index]
                if same_value > best_value or (same_value == best_value and same_index < best_previous):
                    best_previous, best_value = same_index, same_value
            current_costs.append(best_value + emission)
            current_previous.append(best_previous)
        costs.append(current_costs)
        previous_indexes.append(current_previous)
    selected: list[dict] = []
    chosen = int(np.argmax(costs[-1]))
    for index in range(len(windows) - 1, -1, -1):
        result = dict(candidates[index][chosen])
        result["_start_seconds"] = windows[index].get("_start_seconds", 0.0)
        selected.append(result)
        chosen = previous_indexes[index][chosen]
    selected.reverse()
    # 하나의 창에서만 나타나는 라벨은 순간적인 멜로디/배음 조합일 수 있다.
    # 인접 창의 같은 코드 증거를 요구하되, 분석창 하나뿐인 짧은 입력은 예외다.
    if len(selected) > 1:
        labels = [(item["root_pc"], item["chord_type"]) for item in selected]
        for index, label in enumerate(labels):
            supported = (index > 0 and labels[index - 1] == label) or (index + 1 < len(labels) and labels[index + 1] == label)
            if label[1] != "unknown" and not supported:
                selected[index] = _unknown_window(selected[index])
    return selected


def _merge_events(windows: list[dict], hop_seconds: float, window_seconds: float, duration: float,
                  *, include_shapes: bool = True) -> list[VoicingEvent]:
    """연속해서 같은 코드로 분류된 시간창을 하나의 타임라인 이벤트로 합친다."""
    if not windows:
        return []
    groups: list[list[dict]] = []
    start_index = 0
    def identity(item):
        label = (item['root_pc'], item['chord_type'], item['symbol'])
        if item['chord_type'] == 'unknown':
            evidence = item.get('evidence', {})
            # A question mark does not make changing note evidence equivalent.
            # Keep its time-local sets separate instead of losing later notes.
            return label + (evidence.get('uncertainty_reason'),
                            tuple(sorted(set(evidence.get('observed_pitch_classes', ())))),
                            tuple(sorted(row['symbol'] for row in item.get('alternatives', ()))))
        return label
    for index in range(1, len(windows) + 1):
        previous = windows[index - 1]
        # 기호에 반영되는 실제 역위는 보존한다. 비화성 베이스로 판정 불가인
        # 순간까지 별도 동일 코드 이벤트로 쪼개지는 것은 피한다.
        boundary = index == len(windows) or identity(windows[index]) != identity(previous)
        if not boundary:
            continue
        groups.append(windows[start_index:index])
        start_index = index

    events: list[VoicingEvent] = []
    for group_index, group in enumerate(groups):
        representative = max(group, key=lambda item: item["confidence"])
        confidence = float(np.mean([item["confidence"] for item in group]))
        evidence = dict(representative.get("evidence", {}))
        alternatives_by_label: dict[tuple, dict] = {}
        if representative['chord_type'] == 'unknown':
            alternatives_by_label = {row['symbol']: row for row in representative.get('alternatives', ())}
            evidence['analyzed_window_count'] = len(group)
        if representative["chord_type"] != "unknown":
            if any(item.get('evidence', {}).get('reanalysis_recovered') for item in group):
                evidence['reanalysis_recovered'] = True
            for item in group:
                for alternative in item.get("alternatives", ()):
                    alternatives_by_label.setdefault((alternative["root_pc"], alternative["chord_type"]), alternative)
            evidence.update(
                explained_energy=round(float(np.mean([item.get("evidence", {}).get("explained_energy", 0.0) for item in group])), 4),
                template_margin=round(float(np.mean([item.get("evidence", {}).get("template_margin", 0.0) for item in group])), 4),
                ambiguous=bool(alternatives_by_label),
                supported_window_count=len(group),
                analyzed_window_count=len(group),
            )
        # 인접한 겹침 창 중심의 중간점을 코드 전환점으로 삼아 이벤트가 겹치거나
        # 마지막 비정규 창 때문에 뒤로 밀리지 않게 한다.
        if group_index == 0:
            start_time = 0.0
        else:
            previous_group = groups[group_index - 1]
            previous_start = float(previous_group[-1].get("_start_seconds", 0.0))
            current_start = float(group[0].get("_start_seconds", previous_start + hop_seconds))
            start_time = (previous_start + current_start + window_seconds) * 0.5
        if group_index == len(groups) - 1:
            end_time = duration
        else:
            next_group = groups[group_index + 1]
            current_start = float(group[-1].get("_start_seconds", 0.0))
            next_start = float(next_group[0].get("_start_seconds", current_start + hop_seconds))
            end_time = (current_start + next_start + window_seconds) * 0.5
        start_time = min(max(0.0, start_time), duration)
        end_time = min(max(start_time, end_time), duration)
        events.append(
            VoicingEvent(
                start_seconds=round(start_time, 3),
                end_seconds=round(end_time, 3),
                root_pc=representative["root_pc"],
                chord_type=representative["chord_type"],
                symbol=representative["symbol"],
                bass_pc=representative["bass_pc"],
                inversion=representative["inversion"],
                pitch_classes=tuple(representative["pitch_classes"]),
                register=representative["register"],
                spacing=representative["spacing"],
                confidence=round(confidence, 4),
                candidate_shapes=candidate_guitar_shapes(representative["root_pc"], representative["chord_type"]) if include_shapes else (),
                alternatives=tuple(alternatives_by_label.values())[:3],
                evidence=evidence,
            )
        )
    return events


def _limit_timeline_events(events: list[VoicingEvent], max_events: int) -> list[VoicingEvent]:
    """표시 상한을 넘는 약한 후보는 미확정으로 합치되 전체 시간대와 무음 간격을 보존한다."""
    if len(events) <= max_events:
        return events

    def retained_timeline(keep: set[int]) -> list[VoicingEvent]:
        """선택하지 않은 후보와 기존 미확정 구간을 연속 미확정 구간으로 모은다."""
        timeline: list[VoicingEvent] = []
        for index, event in enumerate(events):
            if index in keep:
                timeline.append(event)
                continue
            unknown = replace(event, root_pc=None, chord_type="unknown", symbol="?", bass_pc=None,
                              inversion="unknown", pitch_classes=(), register="unknown", spacing="unknown",
                              confidence=0.0, candidate_shapes=(), alternatives=(),
                              evidence={'uncertainty_reason': 'output_limit'})
            if timeline and timeline[-1].chord_type == "unknown":
                timeline[-1] = replace(timeline[-1], end_seconds=unknown.end_seconds)
            else:
                timeline.append(unknown)
        return timeline

    ranked = sorted((index for index, event in enumerate(events) if event.chord_type != "unknown"),
                    key=lambda index: (events[index].end_seconds - events[index].start_seconds) * events[index].confidence,
                    reverse=True)
    kept: set[int] = set()
    timeline_count = 1
    for index in ranked:
        # Splitting an omitted run adds only its remaining left/right pieces.
        # This preserves the greedy budget rule without rescanning kept events.
        added = int(index > 0 and index - 1 not in kept) + int(index + 1 < len(events) and index + 1 not in kept)
        if timeline_count + added <= max_events:
            kept.add(index)
            timeline_count += added
    return retained_timeline(kept)


def analyze_voicings(
    samples: np.ndarray,
    sample_rate: int,
    tuning_reference_hz: float = 440.0,
    max_events: int = 4096,
    *, progress=None, cancel_requested=None, include_shapes: bool = True,
) -> VoicingAnalysis:
    """guitar stem 전체에서 시간대별 코드와 보이싱 프로필을 결정론적으로 추정한다."""
    if samples.ndim != 2 or samples.shape[1] < 1 or sample_rate < 8_000:
        raise ValueError("스테레오 또는 모노 PCM과 8 kHz 이상의 샘플레이트가 필요합니다.")
    if not np.all(np.isfinite(samples)):
        raise ValueError("PCM에는 NaN 또는 무한대가 포함될 수 없습니다.")
    if not 420.0 <= float(tuning_reference_hz) <= 460.0:
        raise ValueError("튜닝 기준은 420~460 Hz 범위여야 합니다.")
    max_events = int(max_events)
    if max_events < 1:
        raise ValueError("최대 이벤트 수는 1 이상이어야 합니다.")
    channels = samples[:, : min(2, samples.shape[1])]
    input_rms = math.sqrt(float(np.einsum("ij,ij->", channels, channels, dtype=np.float64)) / channels.size) if channels.size else 0.0
    input_peak = max(abs(float(np.min(channels))), abs(float(np.max(channels)))) if channels.size else 0.0
    duration = len(channels) / sample_rate
    window_seconds = 1.20
    hop_seconds = 0.60
    window_frames = max(4096, int(round(window_seconds * sample_rate)))
    hop_frames = max(1024, int(round(hop_seconds * sample_rate)))
    if len(channels) < window_frames:
        channels = np.pad(channels, ((0, window_frames - len(channels)), (0, 0)))
    starts = list(range(0, max(1, len(channels) - window_frames + 1), hop_frames))
    final_start = max(0, len(channels) - window_frames)
    if not starts or starts[-1] != final_start:
        starts.append(final_start)
    windows: list[dict] = []
    active_frame_count = 0
    polyphonic_frame_count = 0
    for index, start in enumerate(starts):
        if cancel_requested and cancel_requested():
            raise InterruptedError('Chord analysis cancelled')
        chroma, salience, fundamentals, rms = _window_pitch_profile(channels[start : start + window_frames], sample_rate, float(tuning_reference_hz))
        active_frame_count += int(rms >= 1e-5)
        polyphonic_frame_count += int(rms >= 1e-5 and np.count_nonzero(chroma >= max(float(np.max(chroma)) * 0.12, 1e-12)) >= 2)
        classified = _classify_window(chroma, salience, fundamentals, rms)
        classified["_start_seconds"] = start / sample_rate
        windows.append(classified)
        if progress:
            progress((index + 1) / (len(starts) + 1))
    if cancel_requested and cancel_requested():
        raise InterruptedError('Chord analysis cancelled')
    raw_candidate_frame_count = sum(item["chord_type"] != "unknown" for item in windows)
    windows = _smooth_labels(windows)
    events = _merge_events(windows, hop_seconds, window_seconds, duration, include_shapes=include_shapes)
    event_count_before_limit = len(events)
    events = _limit_timeline_events(events, max_events)
    tonal_coverage = float(np.mean([item["chord_type"] != "unknown" for item in windows])) if windows else 0.0
    reliable_frame_count = sum(item["chord_type"] != "unknown" for item in windows)
    reason = "detected" if reliable_frame_count else "silent_or_very_quiet" if not active_frame_count else "insufficient_polyphonic_evidence" if not polyphonic_frame_count else "ambiguous_harmony"
    diagnostics = {
        "status": "detected" if reliable_frame_count else "no_reliable_chords",
        "reason": reason,
        "input_rms_dbfs": round(20.0 * math.log10(max(input_rms, 1e-12)), 3),
        "input_peak_dbfs": round(20.0 * math.log10(max(input_peak, 1e-12)), 3),
        "input_level": "silent" if input_rms < 1e-5 else "very_quiet" if input_rms < 10.0 ** (-55.0 / 20.0) else "normal",
        "analyzed_frame_count": len(windows),
        "active_frame_count": active_frame_count,
        "polyphonic_frame_count": polyphonic_frame_count,
        "raw_candidate_frame_count": raw_candidate_frame_count,
        "reliable_frame_count": reliable_frame_count,
        "unknown_frame_count": len(windows) - reliable_frame_count,
        "channel_policy": "first_two_channels_rms_spectrum_no_phase_cancellation",
        "tuning_reference_hz": float(tuning_reference_hz),
        "event_count_before_limit": event_count_before_limit,
        "events_truncated": event_count_before_limit > max_events,
        "max_events": max_events,
        "temporal_policy": "absolute_local_evidence_candidates_pruned_for_adjacent_support_before_path_selection",
        "timeline_limit_policy": "omitted_candidates_become_unknown_without_time_gaps",
        "chord_template_count": len(CHORD_INTERVALS),
        "template_tone_policy": "selected_seventh_ninth_perfect_fifth_optional_all_other_tones_required",
        "ambiguous_event_count": sum(bool(event.evidence.get("ambiguous")) for event in events),
        "score_semantics": "heuristic_evidence_not_accuracy_probability",
    }
    limitations = (
        "exact_string_fret_not_identifiable_from_audio",
        "candidate_shapes_are_playable_suggestions_not_detections",
        "source_separation_bleed_and_distortion_can_change_results",
        "capo_drop_tuning_pitch_effects_and_fast_riffs_need_manual_review",
        "confidence_is_template_margin_not_statistical_accuracy",
        "harmonically_overlapping_notes_and_missing_fundamentals_can_remain_unknown",
        "isolated_short_chords_without_repeated_evidence_remain_unknown",
        "identical_pitch_class_sets_can_have_multiple_valid_chord_names",
        "selected_seventh_ninth_chords_may_omit_perfect_fifth",
    )
    if cancel_requested and cancel_requested():
        raise InterruptedError('Chord analysis cancelled')
    if progress:
        progress(1.0)
    return VoicingAnalysis(
        schema="tonematch-voicing/v1",
        method="NumPy phase-safe independent-pitch chroma + coverage-weighted extended chord templates with explicit alternatives",
        window_seconds=window_seconds,
        hop_seconds=hop_seconds,
        event_count=len(events),
        tonal_coverage=round(tonal_coverage, 4),
        events=tuple(events),
        limitations=limitations,
        diagnostics=diagnostics,
    )


def voicing_analysis_dict(analysis: VoicingAnalysis) -> dict:
    """불변 보이싱 분석 객체와 이벤트를 JSON 직렬화 가능한 사전으로 바꾼다."""
    return asdict(analysis)


def pitch_class_names(values: Iterable[int]) -> str:
    """pitch class 정수 모음을 사람이 읽는 음이름 문자열로 바꾼다."""
    return " · ".join(NOTE_NAMES[int(value) % 12] for value in values)


def without_bass_note(symbol: str) -> str:
    """끝에 붙은 역위 베이스 음이름만 제거하고 6/9 같은 코드 유형 표기는 보존한다."""
    return re.sub(r"/[A-G](?:[♯♭#b])?$", "", symbol)
