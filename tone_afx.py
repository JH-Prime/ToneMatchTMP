"""Local guitar effect retrieval. See THIRD_PARTY_NOTICES.txt for derivation and rights.

Adapted for mono mid inference from ST-ITO / PANNs. Training, plugin hosting,
side-channel inference and optimizer state are unused. No audio is transmitted.
"""
from __future__ import annotations

import hashlib
import pickle
import http.client
from pathlib import Path

import numpy as np

from chord_assets import cached_download

REVISION = '6582cb5414094146759319819a4242967ecc7e39'
URL = f'https://huggingface.co/csteinmetz1/afx-rep/resolve/{REVISION}/afx-rep.ckpt'
SHA256 = '3587c4f3a1a8ecbc53b8023c480a0e6ff80719bcc26ce6ee6d08b8daf41d75d4'
SIZE = 1_156_477_784
BANK = Path(__file__).resolve().parent / 'resources' / 'guitar_reference.npz'
BANK_HASH = 'da3a5442f1a270a8dd178a6b662de0641e95b1c51b874ed1172ab9f3864bcd29'
EFFECTS = ('Clean', 'BluesDriver', 'TubeScreamer', 'RAT', 'Chorus', 'Flanger', 'Phaser',
           'Digital-Delay', 'Sweep-Echo', 'TapeEcho', 'Spring-Reverb', 'Hall-Reverb', 'Plate-Reverb')
FAMILIES = ('clean', 'drive', 'mod', 'delay', 'reverb')
FAMILY = ('clean',) + tuple(key for key in FAMILIES[1:] for _ in range(3))
RATE = 22050


def _check(cancel):
    if cancel and cancel():
        raise InterruptedError('Tone analysis cancelled')


def load_encoder(path):
    """Call with the verified, pinned checkpoint only. Map storage on demand."""
    import torch
    checkpoint = torch.load(path, weights_only=True, mmap=True, map_location='cpu')
    return {k.removeprefix('encoder.'): v for k, v in checkpoint['state_dict'].items()
            if k.startswith('encoder.')}


def encode(windows, state):
    """Embed a bounded batch of two-second analysis windows as unit vectors."""
    import torch
    from torch.nn import functional as F
    from scipy.signal import resample_poly

    if windows.ndim != 2 or windows.shape[1] != 2 * RATE or not 1 <= len(windows) <= 8:
        raise ValueError('Invalid guitar windows')
    with torch.inference_mode():
        x = torch.from_numpy(resample_poly(windows.astype('float32'), 320, 147, axis=1))
        x = x / x.abs().amax(1, keepdim=True).clamp_min(1e-8)
        padded = F.pad(x[:, None], (1024, 1024), mode='reflect')
        spectrum = sum(F.conv1d(padded, state[f'spectrogram_extractor.stft.conv_{part}.weight'],
                                stride=1024).square() for part in ('real', 'imag'))
        mel = spectrum.transpose(1, 2) @ state['logmel_extractor.melW']
        y = ((10 * mel.clamp_min(1e-10).log10()).clamp(-80, 40) + 80) / 60 - 1
        y = y[:, None]
        for block in range(1, 7):
            prefix = f'conv_block{block}.'
            for layer in (1, 2):
                y = F.conv2d(y, state[f'{prefix}conv{layer}.weight'], padding=1)
                params = [state[f'{prefix}bn{layer}.{key}']
                          for key in ('running_mean', 'running_var', 'weight', 'bias')]
                y = F.batch_norm(y, *params).relu()
            if block < 6:
                y = F.avg_pool2d(y, 2)
        y = y.mean(dim=3)
        vector = F.linear(y.amax(2) + y.mean(2), state['fc_mid.weight'], state['fc_mid.bias'])
        vectors = F.normalize(vector, dim=1).numpy()
        if vectors.shape != (len(windows), 512) or not np.isfinite(vectors).all():
            raise ValueError('Invalid guitar embeddings')
        return vectors


def read_bank():
    with BANK.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != BANK_HASH:
            raise ValueError('Guitar reference checksum mismatch')
        stream.seek(0)
        with np.load(stream, allow_pickle=False) as data:
            bank = data['vectors']
            if tuple(data['labels']) != EFFECTS or bank.shape != (len(EFFECTS), 24, 512):
                raise ValueError('Invalid guitar reference')
    if not np.allclose(np.linalg.norm(bank, axis=2), 1, atol=1e-5):
        raise ValueError('Invalid reference normalization')
    return bank


def windows_for(samples, rate):
    """Select at most five active windows across the song, including short tails."""
    if rate != RATE or samples.ndim not in (1, 2) or len(samples) < 2 * rate:
        raise ValueError('Unsupported tone input')
    width = 2 * rate
    starts = list(range(0, len(samples) - width + 1, width))
    if len(samples) - width - starts[-1] >= rate:
        starts.append(len(samples) - width)
    selected = []
    for section in np.array_split(starts, min(5, len(starts))):
        best, rms = None, 0.0003
        for pos in section:
            x = samples[pos:pos+width]
            if x.ndim == 2:
                mono = x.mean(axis=1)
                power = (x * x).mean(axis=0)
                if (mono * mono).mean() < 0.01 * power.max():
                    mono = x[:, power.argmax()]
                x = mono
            level = float(np.sqrt((x * x).mean()))
            if level > rms:
                best, rms = x, level
        if best is not None:
            selected.append(best)
    return np.stack(selected) if selected else None


def distances(vectors, bank):
    """Cosine distance per window and effect, nearest example per effect."""
    return 1 - (vectors @ bank.reshape(-1, 512).T).reshape(len(vectors), len(EFFECTS), -1).max(2)


def rank(vectors, bank):
    scores = distances(vectors, bank)
    avg = scores.mean(axis=0)
    order = avg.argsort(kind='stable')
    family = FAMILY[order[0]]
    other = next(i for i in order if FAMILY[i] != family)
    gap = float(avg[other] - avg[order[0]])
    votes = sum(FAMILY[i] == family for i in scores.argmin(axis=1))
    # Abstain on competing families, weak absolute similarity or inconsistent windows.
    unsure = gap < 0.015 or avg[order[0]] > 0.35 or votes <= len(scores) / 2
    return dict(method='afx', family=family, candidates=[EFFECTS[i] for i in order[:3]],
                uncertain=bool(unsure), windows=len(scores), agreement=votes,
                detail_uncertain=bool(unsure or avg[order[1]] - avg[order[0]] < 0.025))


def analyze(samples, rate, cancel=None, progress=None):
    """Keep model failures local to optional analysis. Cancellation must propagate."""
    _check(cancel)
    windows = windows_for(samples, rate)
    if windows is None:
        return dict(method='unavailable', reason='weak')
    try:
        bank = read_bank()
        path = cached_download('afx-rep-3587c4f3.ckpt', URL, SHA256, SIZE, cancel,
                               progress=progress, resource='tone')
        _check(cancel)
        state = load_encoder(path)
        _check(cancel)
        vectors = encode(windows, state)
        _check(cancel)
        match = rank(vectors, bank)
        match.update(texture(windows))
        return match
    except InterruptedError:
        raise
    except (OSError, ValueError, RuntimeError, KeyError, ImportError, MemoryError, EOFError,
            http.client.HTTPException, pickle.UnpicklingError):
        _check(cancel)
        return dict(method='unavailable', reason='unavailable')


def texture(windows):
    """Spectral change and envelope evidence inspired by AutoFX and NAM-EQ-Match."""
    frames = np.lib.stride_tricks.sliding_window_view(windows, 1024, axis=1)[:, ::512]
    mag = np.abs(np.fft.rfft(frames * np.hanning(1024)))
    unit = mag / np.maximum(mag.sum(axis=2, keepdims=True), 1e-12)
    flux = np.abs(np.diff(unit, axis=1)).sum(axis=2) / 2
    rms = np.sqrt((frames ** 2).mean(axis=2))
    sustain = np.median(rms, axis=1) / np.maximum(rms.max(axis=1), 1e-12)
    return dict(flux=round(float(np.median(flux)), 4), sustain=round(float(np.median(sustain)), 4))


def summary(match, language):
    """Describe evidence without implying identification of specific hardware."""
    ko = language == 'ko'
    if match.get('reason') == 'weak':
        return 'AFx-Rep이 기타 소리를 감지하지 못했습니다. 기타가 잘 들리는 구간을 선택하세요.' if ko else 'Weak guitar signal. Choose a passage with audible guitar for AFx-Rep.'
    if match.get('method') == 'unavailable':
        return ('AFx-Rep을 불러오지 못했습니다. 인터넷 연결과 저장 공간을 확인하고 다시 시도하세요.'
                if ko else 'AFx-Rep unavailable. Check connection and storage.')
    if match.get('method') != 'afx':
        return ''
    family = FAMILIES.index(match['family'])
    names = ('클린', '드라이브', '모듈레이션', '딜레이', '리버브') if ko else (
        'Clean', 'Drive', 'Modulation', 'Delay', 'Reverb')
    if match['uncertain']:
        label = '계열 미확정 · 근거 부족 또는 구간 불일치' if ko else 'Uncertain family · weak or inconsistent evidence'
    else:
        label = names[family]
        if match['detail_uncertain']:
            label += ' · 세부 효과 미확정' if ko else ' · similar effects'
    return 'AFx-Rep · ' + label + '\n' + ('후보  ' if ko else 'Candidates  ') + ' / '.join(match['candidates'])


def evidence(match, features, language):
    if match.get('method') != 'afx':
        return ''
    ko = language == 'ko'
    votes = f"{match['agreement']}/{match['windows']}"
    flux = f"{match['flux']:.2f}"
    sustain = f"{match['sustain']:.2f}"
    crest = f"{features['crest_factor_db']:.1f} dB"
    center = f"{features['spectral_centroid_hz']:.0f} Hz"
    if ko:
        return (f'구간 일치 {votes} · 음색 변화 {flux} · 지속도 {sustain} · 피크 대비 {crest} · 스펙트럼 중심 {center}'
                '\n단일 효과와 비교한 후보입니다. 실제 장비와 노브 값은 다를 수 있습니다.')
    return (f'Windows {votes} · Flux {flux} · Sustain {sustain} · Crest {crest} · Centroid {center}'
            '\nCompared with single effects. Hardware and settings may differ.')
