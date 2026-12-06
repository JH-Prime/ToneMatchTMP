"""원본 믹스에서 CQT·크로마와 시간 문맥으로 악기 독립적인 코드를 추정한다."""

from dataclasses import asdict
import math
from typing import Callable

import numpy as np

from chord_methods import METHODS, PRIORITIES, analyze_external
from voicing import (CHORD_INTERVALS, _classify_window, _unknown_window, _merge_events, _smooth_labels, _limit_timeline_events,
                     analyze_voicings, voicing_analysis_dict)


def chord_method_id(analysis):
    """명시적 방식은 검증하고 이전 결과는 실제 기록된 근거에서만 추론한다."""
    if 'method_id' in analysis:
        value = analysis['method_id']
        if value not in METHODS:
            raise ValueError('Unsupported chord analysis method')
        return value
    method = str(analysis.get('method', ''))
    if method.startswith('CQT'):
        return 'cqt'
    if method.startswith(('FFT', 'NumPy phase-safe independent-pitch chroma')):
        return 'fft'
    return 'legacy'


class ChordAnalysisCancelled(Exception):
    """코드 분석의 사용자 취소를 일반 신호 오류와 구분한다."""


def _check_cancelled(cancel_requested):
    """작은 분석 작업 사이에서 취소를 전달한다."""
    if cancel_requested and cancel_requested():
        raise ChordAnalysisCancelled()


def _estimate_tuning(samples, sample_rate, cancel_requested=None):
    """앞·중간·끝 최대 12초의 일관된 피크만 튜닝 근거로 사용한다."""
    import librosa
    length = min(len(samples), sample_rate * 4)
    if length < sample_rate // 4:
        return 0.0, 'insufficient_tonal_evidence'
    clips = []
    for start in sorted({0, (len(samples) - length) // 2, len(samples) - length}):
        _check_cancelled(cancel_requested)
        clip = samples[start:start + length]
        # 가장 강한 채널을 고르되 역상 채널을 더해서 지우지 않는다.
        channel = int(np.argmax(np.sum(clip.astype(np.float64) ** 2, axis=0)))
        mono = np.ascontiguousarray(clip[:, channel], dtype=np.float32)
        if sample_rate > 22050:
            mono = librosa.resample(mono, orig_sr=sample_rate, target_sr=22050)
        clips.append(mono)
    audio = np.concatenate(clips)
    if np.max(np.abs(audio)) < 1e-5:
        return 0.0, 'insufficient_tonal_evidence'
    rate = min(sample_rate, 22050)
    n_fft = min(8192, 2 ** int(math.log2(len(audio))))
    pitches, magnitudes = librosa.piptrack(y=audio, sr=rate, n_fft=n_fft,
                                         fmin=65, fmax=min(2000, rate * .45), threshold=.2)
    strong = magnitudes > 0
    if np.count_nonzero(strong) < 12:
        return 0.0, 'insufficient_tonal_evidence'
    strong &= magnitudes >= np.median(magnitudes[strong])
    notes = 69 + 12 * np.log2(pitches[strong] / 440)
    residual = (notes + .5) % 1 - .5
    weights = magnitudes[strong].astype(np.float64)
    histogram, _ = np.histogram(residual, bins=100, range=(-.5, .5), weights=weights)
    center = (int(np.argmax(histogram)) + .5) / 100 - .5
    delta = (residual - center + .5) % 1 - .5
    consistent = np.abs(delta) <= .08
    if float(np.sum(weights[consistent])) < .55 * float(np.sum(weights)):
        return 0.0, 'diffuse_pitch_peaks'
    offset = center + float(np.average(delta[consistent], weights=weights[consistent]))
    cents = ((offset + .5) % 1 - .5) * 100
    # 표준 튜닝 근처의 작은 측정 편차는 기존 CQT 격자를 유지한다.
    return (0.0 if abs(cents) < 3 else round(cents, 2)), 'estimated'


def _cqt_magnitudes(audio, sample_rate, midi, tuning_cents=0.0):
    """위상이 반대인 채널도 소실시키지 않는 실제 상수 Q 스펙트럼을 만든다."""
    import librosa
    # 최저음의 긴 필터와 재귀 다운샘플링에 필요한 길이를 보장한다.
    padded = np.pad(audio, ((0, max(0, sample_rate * 4 - len(audio))), (0, 0)))
    frequency = 440 * 2 ** ((int(midi[0]) - 69) / 12)
    spectrum = librosa.cqt(
        np.ascontiguousarray(padded.T, dtype=np.float32), sr=sample_rate,
        hop_length=512, fmin=frequency, n_bins=len(midi) * 3,
        bins_per_octave=36, tuning=tuning_cents * 36 / 1200, scale=False, sparsity=0.01,
    )
    return np.sqrt(np.mean(np.abs(spectrum) ** 2, axis=0))


def _pitch_profile(magnitude):
    """국소 잡음 바닥을 낮추되 작은 구성음을 평균 문턱으로 삭제하지 않는다."""
    from scipy.ndimage import median_filter
    # 시간 방향의 지속 성분을 우선하고 수직으로 넓은 타격 성분을 감쇠한다.
    harmonic = median_filter(magnitude, size=(1, 9), mode="nearest")
    percussive = median_filter(magnitude, size=(15, 1), mode="nearest")
    weight = harmonic ** 2 / (harmonic ** 2 + percussive ** 2 + 1e-20)
    return magnitude * weight


def _harmonic_change_times(audio, sample_rate):
    """Locate spectral changes, independently of their eventual chord names.

    A short STFT supplies timing only; CQT still supplies all chord pitches.
    Compare normalized spectra so a level change alone is not a new harmony.
    """
    import librosa
    from scipy.signal import find_peaks
    # Resolve adjacent low notes well enough that beating is not an onset.
    size = 2 ** math.ceil(math.log2(sample_rate * .12))
    if len(audio) < size:
        return np.empty(0)
    hop = max(64, round(sample_rate * .01))
    spectrum = librosa.stft(np.ascontiguousarray(audio.T, dtype=np.float32),
                           n_fft=size, hop_length=hop)
    magnitude = np.sqrt(np.mean(np.abs(spectrum) ** 2, axis=0))
    frequencies = np.fft.rfftfreq(size, 1 / sample_rate)
    band = (frequencies >= 50) & (frequencies <= 4000)
    magnitude = magnitude[band]
    norm = np.linalg.norm(magnitude, axis=0)
    normalized = magnitude / np.maximum(norm, 1e-12)
    novelty = np.zeros(len(norm))
    novelty[2:-2] = np.clip(1 - np.sum(normalized[:, :-4] * normalized[:, 4:], axis=0), 0, 1)
    # A held bass can hide a new third or seventh above it. Compare the upper
    # register on its own only where it is audible and both sides are bass-led.
    upper = magnitude[frequencies[band] >= 180]
    upper_norm = np.linalg.norm(upper, axis=0)
    bass_led = (norm > 1e-4) & (upper_norm > .035 * norm) & (upper_norm < .50 * norm)
    upper = upper / np.maximum(upper_norm, 1e-12)
    upper_change = 1 - np.sum(upper[:, :-8] * upper[:, 8:], axis=0)
    novelty[4:-4] = np.maximum(novelty[4:-4], upper_change * (bass_led[:-8] & bass_led[8:]))
    # Edge frames contain centered STFT padding; its disappearing spectral
    # leakage must not create a tiny first/last chord on a held input.
    edge = math.ceil(size / (2 * hop))
    novelty[:edge] = 0.
    novelty[-edge:] = 0.
    novelty[np.maximum(np.roll(norm, 2), np.roll(norm, -2)) < 1e-4] = 0
    peaks, _ = find_peaks(novelty, height=.12, prominence=.08,
                          distance=max(1, round(.12 * sample_rate / hop)))
    times = peaks * hop / sample_rate
    return times[(times > 0) & (times < len(audio) / sample_rate)]


def _bounded_evidence(center, width, changes, duration):
    """Shift a window inside its harmonic region instead of mixing two chords."""
    index = int(np.searchsorted(changes, center, side='right'))
    left = float(changes[index - 1]) if index else 0.0
    right = float(changes[index]) if index < len(changes) else duration
    start = max(left, min(center - width / 2, right - width))
    return start, min(right, start + width)


def _calibrated_cqt_notes(salience, midi, clip, sample_rate, tuning_cents, frames):
    """Confirm register-corrected CQT notes against independently resolved peaks."""
    if clip is None or len(clip) < sample_rate * .16:
        return None
    # With scale=False, an equal-amplitude sinusoid gives half the CQT response
    # for each octave up. Compare pitch evidence after removing that length gain.
    calibrated = salience * np.exp2((midi - midi[0]) / 12)
    strongest = float(calibrated.max())
    if strongest <= 0:
        return None
    active = np.flatnonzero(calibrated >= .12 * strongest)
    # A passing melody can occupy half a window and survive its median. Only
    # boost upper notes with energy throughout the bounded harmonic interval.
    if frames is not None and frames.shape[1] >= 4:
        upper = active[active > np.argmax(salience)]
        energy = frames[3 * upper]
        last = energy.shape[1] - 1
        low, high = last // 4, (3 * last) // 4
        quartiles = np.partition(energy, (low, high), axis=1)
        fleeting = upper[quartiles[:, low] < .25 * quartiles[:, high]]
        active = np.setdiff1d(active, fleeting, assume_unique=True)
    if len(set(midi[active] % 12)) < 3:
        return None
    frequencies = _spectral_peak_frequencies(clip, sample_rate, .05)
    if len(frequencies) < 3:
        return None
    # The CQT bins move with the estimated tuning. Use the same reference
    # when matching physical peaks to those bins, including in split windows.
    measured = 69 + 12 * np.log2(frequencies / 440) - tuning_cents / 100
    distances = np.abs(measured[:, None] - midi[active])
    closest = distances.argmin(axis=0)
    matched = distances[closest, np.arange(len(active))] < .5
    active = active[matched]
    frequencies = frequencies[closest[matched]]
    if len(active) < 3:
        return None
    # An upper pitch corroborated only by an integer multiple of a lower peak
    # can be an overtone. Keep the tempered twelfth (~1.96 cents off 3:1).
    ratios = frequencies[:, None] / frequencies[None, :]
    harmonic = np.rint(ratios)
    cents = np.abs(1200 * np.log2(ratios / np.maximum(1, harmonic)))
    independent = ~np.any((harmonic >= 2) & (harmonic <= 24) & (cents < 1), axis=1)
    active = active[independent]
    if len(set(midi[active] % 12)) < 3:
        return None
    confirmed = np.zeros_like(calibrated)
    confirmed[active] = calibrated[active]
    return confirmed


def _classify_cqt_profile(profile, midi, rms, clip=None, sample_rate=None, tuning_cents=0.0, frames=None):
    """Require resolved notes before octave folding an aggregate CQT profile."""
    # Check diffuseness before peak picking removes the noise floor: otherwise
    # random maxima can look like a sparse tonal spectrum.
    raw = np.pad(profile, (1, 1))
    raw_notes = np.maximum.reduce([raw[0:-2:3], raw[1:-1:3], raw[2::3]])
    raw_chroma = np.bincount(midi % 12, weights=raw_notes, minlength=12)
    diffuse = (float(np.exp(np.mean(np.log(np.maximum(raw_chroma, 1e-12)))))
               / max(float(np.mean(raw_chroma)), 1e-12)) > .85
    # Adjacent CQT filters respond to the same tone. Only resolved local peaks
    # may vote for a note; filter shoulders are not extensions.
    neighbors = np.pad(profile, (1, 1))
    profile = np.where((profile >= neighbors[:-2]) & (profile >= neighbors[2:]), profile, 0)
    padded = np.pad(profile, (1, 1))
    salience = np.maximum.reduce([padded[0:-2:3], padded[1:-1:3], padded[2::3]])
    salience = np.maximum(0, salience - float(np.median(salience)))
    # Weak onset/edge responses across octaves must not sum to a new pitch
    # class. Apply the classifier's presence floor before octave folding.
    retained = np.where(salience >= .12 * float(np.max(salience)), salience, 0)
    calibrated = None if diffuse or rms < 1e-5 else _calibrated_cqt_notes(
        salience, midi, clip, sample_rate, tuning_cents, frames)
    if calibrated is not None:
        retained = calibrated
    chroma = np.bincount(midi % 12, weights=retained, minlength=12)
    bass_note = int(midi[np.argmax(retained)])
    if (clip is not None and not diffuse and bass_note < 48 and np.count_nonzero(chroma) == 1
            and len(clip) >= sample_rate * .25):
        upper = np.where(midi >= 48, salience, 0.)
        peak = float(upper.max())
        upper[upper < max(.15 * peak, .006 * retained.max())] = 0.
        upper_chroma = np.bincount(midi % 12, weights=upper, minlength=12)
        if np.count_nonzero(upper_chroma) >= 3 and _independent_upper_tones(
                clip, sample_rate, bass_note, upper_chroma):
            # The original bass still determines the inversion. Avoid counting
            # its upper-register duplicate twice in the harmonic template.
            chroma = upper_chroma
            if not chroma[bass_note % 12]:
                chroma[bass_note % 12] = peak
    total = float(np.sum(chroma))
    if total:
        chroma /= total
    flatness = float(np.exp(np.mean(np.log(np.maximum(chroma, 1e-12))))) / max(float(np.mean(chroma)), 1e-12)
    if diffuse or flatness > .85:
        chroma[:] = 0
    return _classify_window(chroma, retained, retained, rms, midi=midi)


def _spectral_peak_frequencies(clip, sample_rate, relative_floor):
    """Interpolate resolved spectral peaks without summing opposite-phase channels."""
    from scipy.signal import find_peaks, resample_poly
    stride = max(1, sample_rate // 22050)
    if stride > 1:
        clip = resample_poly(clip, 1, stride, axis=0)
        sample_rate /= stride
    clip = clip.astype(np.float64) - np.mean(clip, axis=0)
    size = 2 ** math.ceil(math.log2(len(clip) * 4))
    spectrum = np.fft.rfft(clip * np.hanning(len(clip))[:, None], n=size, axis=0)
    amplitude = np.sqrt(np.mean(np.abs(spectrum) ** 2, axis=1))
    peaks = find_peaks(amplitude)[0]
    peaks = peaks[(peaks * sample_rate / size >= 30) & (peaks * sample_rate / size <= 4000)]
    peaks = peaks[amplitude[peaks] > relative_floor * float(np.max(amplitude))]
    if not len(peaks):
        return np.empty(0)
    logarithm = np.log(np.maximum(amplitude, 1e-20))
    curvature = logarithm[peaks - 1] - 2 * logarithm[peaks] + logarithm[peaks + 1]
    if np.any(curvature >= -1e-12):
        return np.empty(0)
    offset = .5 * (logarithm[peaks - 1] - logarithm[peaks + 1]) / curvature
    return (peaks + offset) * sample_rate / size


def _independent_upper_tones(clip, sample_rate, bass_note, upper_chroma):
    """Require two resolved pitch classes that one bass harmonic series cannot explain."""
    frequencies = _spectral_peak_frequencies(clip, sample_rate, .035)
    notes = 69 + 12 * np.log2(frequencies / 440)
    bass = frequencies[np.abs(notes - bass_note) < .45]
    if len(bass) != 1:
        return False
    ratios = frequencies / bass[0]
    nearest = np.maximum(1., np.rint(ratios))
    tuned_notes = bass_note + 12 * np.log2(ratios)
    resolved = ((notes >= 47.5) & (ratios <= 12) & (np.abs(tuned_notes - np.rint(tuned_notes)) < .30)
                & (np.abs(1200 * np.log2(ratios / nearest)) > 8.))
    independent = np.unique(np.rint(tuned_notes[resolved]).astype(int) % 12)
    return np.count_nonzero(upper_chroma[independent[independent != bass_note % 12]]) >= 2


def _harmonic_fifth_only(clip, sample_rate, root_pc):
    """Withhold a fifth supported only by one precisely coherent partial series."""
    if len(clip) < sample_rate * .45:
        return False
    frequencies = _spectral_peak_frequencies(clip, sample_rate, .04)
    pitch_classes = np.rint(69 + 12 * np.log2(frequencies / 440)).astype(int) % 12
    roots = frequencies[pitch_classes == root_pc]
    fifths = frequencies[pitch_classes == (root_pc + 7) % 12]
    if not len(roots) or len(fifths) < 2:
        return False
    ratios = fifths / roots[0]
    partials = np.rint(ratios)
    if np.any(partials < 2):
        return False
    # Much tighter than tuning tolerance: a separately played equal-tempered
    # fifth must not disappear merely because it is near a root's third partial.
    return bool(np.all(np.abs(1200 * np.log2(ratios / partials)) < .02))


def _classify_cqt_region(audio, magnitude, midi, sample_rate, region, tuning_cents=0.0):
    """Classify a bounded interval without extending sustained notes with a passing tone."""
    region_start, region_end = region
    clip = audio[round(region_start * sample_rate):round(region_end * sample_rate)]
    rms = math.sqrt(float(np.einsum('ij,ij->', clip, clip, dtype=np.float64)) / clip.size) if clip.size else 0.0
    if magnitude is not None:
        first = max(0, math.ceil(region_start * sample_rate / 512))
        last = min(magnitude.shape[1], max(first + 1, math.ceil(region_end * sample_rate / 512)))
        if first < last:
            frames = magnitude[:, first:last]
            primary = _classify_cqt_profile(np.median(frames, axis=1), midi, rms, clip, sample_rate, tuning_cents, frames)
            evidence = primary['evidence']
            # Transform bleed from neighboring audio must not rescue silence.
            if evidence.get('uncertainty_reason') == 'low_signal':
                return primary
            # A minority-note union may rescue fully sequential evidence only
            # when the median retains no pitches at all. Never replace a
            # supported chord, complete a sustained dyad, or add an extension.
            if primary['chord_type'] == 'unknown' and not evidence.get('observed_pitch_classes'):
                primary = _classify_cqt_profile(np.quantile(frames, .7, axis=1), midi, rms)
            if primary['chord_type'] == 'power5' and _harmonic_fifth_only(clip, sample_rate, primary['root_pc']):
                rejected_root = primary['root_pc']
                primary = _unknown_window(primary, 'insufficient_tonal_evidence')
                # The rejected harmonic explanation is not a valid alternative
                # for local recovery or temporal decoding to resurrect.
                primary['alternatives'] = ()
                primary['evidence']['ambiguous'] = False
                primary['_harmonic_rejected_root'] = rejected_root
            return primary
    return _classify_cqt_profile(np.zeros(3 * len(midi)), midi, rms)


def _smooth_cqt_labels(windows, hop_seconds=.05):
    """Keep repeated harmonic rejection when smoothing an isolated candidate.

    Only an already-abstained, temporally unsupported power-chord alternative
    is affected. Known labels, other alternatives and one-sided evidence stay.
    """
    smoothed = _smooth_labels(windows)
    for index in range(1, len(windows) - 1):
        row = smoothed[index]
        if (row['chord_type'] != 'unknown'
                or row.get('evidence', {}).get('uncertainty_reason') != 'temporal_instability'):
            continue
        left, center, right = windows[index - 1:index + 2]
        root = left.get('_harmonic_rejected_root')
        if root is None or right.get('_harmonic_rejected_root') != root:
            continue
        times = [item.get('_start_seconds', -1.) for item in (left, center, right)]
        if not all(0 < gap <= hop_seconds * 1.1 for gap in np.diff(times)):
            continue
        row['alternatives'] = tuple(candidate for candidate in row.get('alternatives', ())
                                    if (candidate['root_pc'], candidate['chord_type']) != (root, 'power5'))
        row['evidence']['ambiguous'] = bool(row['alternatives'])
    return smoothed


def _recover_cqt_window(primary, center, audio, magnitude, midi, changes, sample_rate, cancel_requested=None,
                        tuning_cents=0.0):
    """Retry only plausible abstentions, with two agreeing local evidence widths.

    Neither overlapping observations nor alternate windows are independent
    measurements. Agreement is a conservative gate, not a probability boost.
    """
    if primary['chord_type'] != 'unknown' or not primary.get('alternatives') or magnitude is None:
        return primary, False
    regions = [_bounded_evidence(center, width, changes, len(audio) / sample_rate) for width in (.3, 1.0)]
    if regions[0][1] - regions[0][0] >= .8 * (regions[1][1] - regions[1][0]):
        return primary, False
    reviews = []
    for region in regions:
        _check_cancelled(cancel_requested)
        reviews.append(_classify_cqt_region(audio, magnitude, midi, sample_rate, region, tuning_cents))
    label = lambda item: (item['root_pc'], item['chord_type'], item['symbol'])
    if label(reviews[0]) != label(reviews[1]) or reviews[0]['chord_type'] == 'unknown':
        return primary, True
    if label(reviews[0]) not in {label(candidate) for candidate in primary['alternatives']}:
        return primary, True
    observed = set(primary.get('evidence', {}).get('observed_pitch_classes', ()))
    for review in reviews:
        if (review['confidence'] < .5 or review['evidence'].get('explained_energy', 0) < .7
                or not set(review['evidence'].get('required_pitch_classes', ())) <= observed):
            return primary, True
    candidate = {key: value for key, value in reviews[0].items() if key not in ('_candidates', '_temporal_candidates')}
    candidate['evidence'] = dict(candidate['evidence'], reanalysis_recovered=True)
    # Only the agreed label may enter temporal decoding; other names remain
    # display alternatives and cannot be promoted via a different path.
    return dict(candidate, _candidates=[candidate], _temporal_candidates=[candidate]), True


def analyze_song_chords(
    samples: np.ndarray, sample_rate: int, *,
    method: str = 'cqt', priority: str = 'chord',
    progress: Callable[[float], None] | None = None,
    cancel_requested: Callable[[], bool] | None = None,
) -> dict:
    """최대 20분 원본 PCM을 겹치는 구간으로 처리하고 근거·대안을 남긴다."""
    _check_cancelled(cancel_requested)
    if method not in METHODS or priority not in PRIORITIES:
        raise ValueError('Unsupported chord analysis method or priority')
    if (not isinstance(samples, np.ndarray) or samples.ndim != 2
            or samples.shape[1] not in (1, 2) or not isinstance(sample_rate, int)
            or isinstance(sample_rate, bool) or not 8000 <= sample_rate <= 192000):
        raise ValueError("Expected mono/stereo PCM and an 8–192 kHz sample rate")
    if len(samples) > sample_rate * 1200 or not len(samples) or not np.all(np.isfinite(samples)):
        raise ValueError("Expected nonempty finite PCM, at most 20 minutes")
    if method not in ('cqt', 'fft'):
        try:
            return analyze_external(samples, sample_rate, method, priority, analyze_song_chords, progress, cancel_requested)
        except InterruptedError as exc:
            raise ChordAnalysisCancelled() from exc
    if method == 'fft':
        try:
            result = voicing_analysis_dict(analyze_voicings(samples, sample_rate, include_shapes=False,
                progress=progress, cancel_requested=cancel_requested))
        except InterruptedError as exc:
            raise ChordAnalysisCancelled() from exc
        _check_cancelled(cancel_requested)
        result.update(method_id='fft', priority=priority, analysis_source='original_mix', method='FFT · ' + result['method'])
        # 기존 불변 FFT 객체의 tuple을 새 곡 분석/수정 계약의 이벤트 목록으로 정규화한다.
        result['events'] = list(result['events'])
        result['limitations'] = ['identical_pitch_sets_can_have_multiple_names',
                                'missing_notes_melody_percussion_and_overtones_can_confuse_templates',
                                'evidence_score_is_not_calibrated_accuracy']
        for row in result['events']:
            row['register'] = row['spacing'] = 'unknown'
            row['evidence']['pitch_method'] = 'FFT'
        return result
    duration = len(samples) / sample_rate
    window_seconds, hop_seconds = 0.6, 0.05
    window_frames, hop_frames = round(window_seconds * sample_rate), round(hop_seconds * sample_rate)
    # Place observations at the endpoints too: a short opening/final chord
    # must not disappear behind half an evidence window.
    centers = list(range(0, len(samples), hop_frames)) + [len(samples)]
    starts = [center - window_frames // 2 for center in centers]
    midi = np.arange(24, 108 if sample_rate >= 11025 else 96)
    windows = []
    active = 0
    reanalysis_attempts = 0
    input_rms = math.sqrt(float(np.einsum("ij,ij->", samples, samples, dtype=np.float64)) / samples.size)
    tuning_cents, tuning_status = _estimate_tuning(samples, sample_rate, cancel_requested)
    # Keep roughly six seconds of observations per transform despite finer hops.
    batch_size = 120
    for offset in range(0, len(starts), batch_size):
        _check_cancelled(cancel_requested)
        batch = starts[offset:offset + batch_size]
        # 곡 전체 CQT를 보관하지 않고 저음 필터용 앞뒤 여백만 공유한다.
        left = max(0, batch[0] - sample_rate) // 512 * 512
        right = min(len(samples), batch[-1] + window_frames + sample_rate)
        audio = samples[left:right]
        magnitude = None
        changes = np.empty(0)
        if np.max(np.abs(audio)) >= 1e-5:
            magnitude = _pitch_profile(_cqt_magnitudes(audio, sample_rate, midi, tuning_cents))
            changes = _harmonic_change_times(audio, sample_rate)
        for start in batch:
            _check_cancelled(cancel_requested)
            center = (start - left) / sample_rate + window_seconds / 2
            region_start, region_end = _bounded_evidence(
                center,
                window_seconds, changes, len(audio) / sample_rate)
            clip = audio[round(region_start * sample_rate):round(region_end * sample_rate)]
            rms = math.sqrt(float(np.einsum("ij,ij->", clip, clip, dtype=np.float64)) / clip.size)
            active += int(rms >= 1e-5)
            item = _classify_cqt_region(audio, magnitude, midi, sample_rate, (region_start, region_end), tuning_cents)
            item, attempted = _recover_cqt_window(item, center, audio, magnitude, midi, changes,
                                                  sample_rate, cancel_requested, tuning_cents)
            reanalysis_attempts += int(attempted)
            item["_start_seconds"] = start / sample_rate
            index = len(windows)
            previous_gap = (start - starts[index - 1]) / sample_rate if index else 0.0
            next_gap = (starts[index + 1] - start) / sample_rate if index + 1 < len(starts) else 0.0
            item["_evidence_seconds"] = (previous_gap + next_gap) * 0.5
            windows.append(item)
        if progress:
            progress(min(1.0, (offset + len(batch)) / len(starts)))
    _check_cancelled(cancel_requested)
    windows = _smooth_cqt_labels(windows, hop_seconds)
    events = _merge_events(windows, hop_seconds, window_seconds, duration, include_shapes=False)
    event_count_before_limit = len(events)
    events = _limit_timeline_events(events, 4096)
    reliable = sum(item["chord_type"] != "unknown" for item in windows)
    rows = []
    for event in events:
        row = asdict(event)
        row["register"] = row["spacing"] = "unknown"
        row["evidence"]["pitch_method"] = "CQT"
        if row["chord_type"] != "unknown":
            row["evidence"]["bass_pitch_class"] = row["bass_pc"]
        rows.append(row)
    return {
        "schema": "tonematch-voicing/v1", "method": "CQT (36 bins/octave) + harmonic weighting + chroma + temporal templates",
        "method_id": "cqt", "priority": priority,
        "analysis_source": "original_mix", "window_seconds": window_seconds,
        "hop_seconds": hop_seconds, "event_count": len(rows), "events": rows,
        "tonal_coverage": round(reliable / len(windows), 4),
        "diagnostics": {
            "status": "detected" if reliable else "no_reliable_chords",
            "reason": "detected" if reliable else "silent_or_very_quiet" if not active else "ambiguous_harmony",
            "input_rms_dbfs": round(20 * math.log10(max(input_rms, 1e-12)), 3),
            "analyzed_frame_count": len(windows), "active_frame_count": active,
            "reliable_frame_count": reliable, "unknown_frame_count": len(windows) - reliable,
            "event_count_before_limit": event_count_before_limit,
            "events_truncated": event_count_before_limit > 4096, "max_events": 4096,
            "timeline_limit_policy": "omitted_candidates_become_unknown_without_time_gaps",
            "score_semantics": "heuristic_evidence_not_accuracy_probability",
            "chord_template_count": len(CHORD_INTERVALS), "cqt_bins_per_octave": 36,
            "pitch_range_midi": [int(midi[0]), int(midi[-1])],
            "tuning_cents": tuning_cents, "tuning_status": tuning_status,
            "tuning_policy": "bounded_12s_pitch_peak_consensus_55pct_with_zero_fallback",
            "channel_policy": "channel_magnitude_rms_no_phase_cancellation",
            "temporal_policy": "duration_weighted_locally_supported_candidates_with_transition_cost",
            "observation_window_seconds": window_seconds, "observation_hop_seconds": hop_seconds,
            "cqt_batch_observations": batch_size,
            "boundary_policy": "normalized_stft_changes_bound_cqt_evidence_no_audio_upsampling",
            "cqt_frame_hop_seconds": 512 / sample_rate,
            "reanalysis_policy": "two_bounded_widths_agree_with_original_candidate_and_temporal_support",
            "reanalysis_window_seconds": [.3, 1.0],
            "reanalysis_attempted_frame_count": reanalysis_attempts,
            "reanalysis_recovered_frame_count": sum(bool(item.get('evidence', {}).get('reanalysis_recovered')) for item in windows),
            "uncertain_candidate_frame_count": sum(item['chord_type'] == 'unknown' and bool(item.get('alternatives')) for item in windows),
        },
        "limitations": ["identical_pitch_sets_can_have_multiple_names",
                        "missing_notes_melody_percussion_and_overtones_can_confuse_templates",
                        "evidence_score_is_not_calibrated_accuracy"],
    }
