"""Offline madmom 0.16.1 DeepChroma and CRF inference using NumPy and SciPy.

Upstream method and model terms are documented in licenses/madmom-LICENSE.txt.
Only the two published, pinned model files are accepted. The numeric tensors are
read directly from their known layout. No pickle objects or opcodes are executed.
"""
from __future__ import annotations

from functools import lru_cache
import hashlib
import math
from pathlib import Path

import numpy as np
from scipy import fft
from scipy.signal import resample_poly
from scipy.special import expit

_MODEL_URL = "https://raw.githubusercontent.com/CPJKU/madmom_models/31fe6ce52affb794c2e3511908fbeccfd68f6925/"
_DNN = ("chroma/2016/chroma_dnn.pkl", "d91aff59113ec6b85de9c9b1aafb065ed0c756072284cebc61564237e901ca94", 2153203)
_CRF = ("chords/2016/chords_dccrf.pkl", "64e72027c989d6db8ecaa2f097592d3124b94f0362bde225d0c686a8a68d8d03", 4381)

# Verified positions of the C-order, little-endian float32 arrays in these two
# byte-identical upstream files. A new model needs a new digest and layout.
_DNN_LAYOUT = ((303, (256,)), (1381, (1575, 256)), (1614239, (256,)), (1615308, (256, 256)),
               (1877510, (256,)), (1878579, (256, 256)), (2140811, (12,)), (2140903, (256, 12)))
_CRF_LAYOUT = ((200, (25, 25)), (2743, (25,)), (2884, (25,)), (3026, (25,)), (3172, (12, 25)))
_RATE, _HOP, _FFT_SIZE = 44100, 4410, 8192
_ROOTS = ("A", "A#", "B", "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#")


def _check_cancelled(cancel_requested):
    if cancel_requested and cancel_requested():
        raise InterruptedError("Chord analysis cancelled")


def _read_model(asset, layout, cancel_requested):
    from chord_assets import cached_download

    name, digest, size = asset
    path = cached_download(Path(name).name, _MODEL_URL + name, digest, size, cancel_requested=cancel_requested)
    with Path(path).open("rb") as stream:
        raw = stream.read(size + 1)
    if len(raw) != size or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Unexpected madmom model contents: " + Path(name).name)
    return tuple(np.frombuffer(raw, dtype="<f4", offset=offset, count=math.prod(shape)).reshape(shape)
                 for offset, shape in layout)


@lru_cache(maxsize=1)
def _frontend():
    """Triangular log-frequency bank used by the trained 15-frame network."""
    steps = np.arange(math.floor(24 * math.log2(65 / 440)), math.ceil(24 * math.log2(2100 / 440)))
    frequencies = 440 * np.exp2(steps / 24)
    edges = np.unique(np.rint(frequencies[(frequencies >= 65) & (frequencies <= 2100)] * _FFT_SIZE / _RATE).astype(int))
    # Above the last filter all FFT bin weights are zero.
    bank = np.zeros((edges[-1], len(edges) - 2), dtype=np.float32)
    for band, (left, center, right) in enumerate(zip(edges, edges[1:], edges[2:])):
        weights = bank[left:right, band]
        weights[:center-left] = np.linspace(0., 1., center-left, endpoint=False)
        weights[center-left:] = np.linspace(1., 0., right-center, endpoint=False)
        weights /= weights.sum()
    return np.hanning(_FFT_SIZE), bank


def _audio_block(samples, sample_rate, start, stop):
    """Get a zero-padded 44.1-kHz mono interval with phase-aligned resampling."""
    divisor = math.gcd(sample_rate, _RATE)
    up, down = _RATE // divisor, sample_rate // divisor
    # The default resample_poly FIR spans ten times the larger rate factor on
    # either side. Include its support, aligning each chunk to the same phase.
    halo = math.ceil(10 * max(up, down) / up) + 1
    first = max(0, (start * down // up - halo) // down * down)
    last = min(len(samples), (stop * down + up - 1) // up + halo)
    block = samples[first:last]
    if not np.isfinite(block).all():
        raise ValueError("Expected finite audio samples")
    mono = np.mean(block, axis=1, dtype=np.float32)
    if samples.dtype.kind == "i":
        mono /= np.iinfo(samples.dtype).max
    if up != down:
        mono = resample_poly(mono, up, down)
    output = np.zeros(stop - start, dtype=np.float32)
    offset = first // down * up
    left, right = max(start, offset), min(stop, offset + len(mono))
    output[left-start:right-start] = mono[left-offset:right-offset]
    return output


def _chroma(samples, sample_rate, layers, cancel_requested):
    """Compute ten observations per second in bounded blocks of centered FFTs."""
    num_frames = (10 * len(samples) + sample_rate - 1) // sample_rate
    window, bank = _frontend()
    features = np.zeros((num_frames + 14, bank.shape[1]), dtype=np.float32)
    for first in range(0, num_frames, 64):
        _check_cancelled(cancel_requested)
        last = min(first + 64, num_frames)
        block = _audio_block(samples, sample_rate, first * _HOP - _FFT_SIZE // 2,
                             (last - 1) * _HOP + _FFT_SIZE // 2)
        frames = np.lib.stride_tricks.sliding_window_view(block, _FFT_SIZE)[::_HOP]
        spectrum = fft.rfft(frames * window, axis=1)[:, :len(bank)].astype(np.complex64)
        features[7 + first:7 + last] = np.log10(1. + np.abs(spectrum) @ bank)
    contexts = np.lib.stride_tricks.sliding_window_view(features, 15, axis=0).swapaxes(1, 2)
    chroma = np.empty((num_frames, 12), dtype=np.float32)
    for first in range(0, num_frames, 128):
        _check_cancelled(cancel_requested)
        last = min(first + 128, num_frames)
        values = np.ascontiguousarray(contexts[first:last]).reshape(last - first, -1)
        for index in range(0, len(layers), 2):
            bias, weights = layers[index:index + 2]
            values = values @ weights + bias
            if index < len(layers) - 2:
                np.maximum(values, 0., out=values)
        chroma[first:last] = expit(values)
    return chroma


def _decode(chroma, parameters, duration, cancel_requested):
    """Decode 12 major, 12 minor and one no-chord state with the upstream CRF."""
    transition, final, bias, costs, observations = parameters
    pointers = np.empty((len(chroma), 25), dtype=np.uint8)
    for t, frame in enumerate(chroma):
        if t % 128 == 0:
            _check_cancelled(cancel_requested)
        scores = costs[:, None] + transition
        pointers[t] = np.argmax(scores, axis=0)
        costs = bias + frame @ observations + np.max(scores, axis=0)
    states = np.empty(len(chroma), dtype=np.uint8)
    states[-1] = np.argmax(costs + final)
    for t in range(len(chroma) - 1, 0, -1):
        states[t-1] = pointers[t, states[t]]
    changes = np.r_[0, np.flatnonzero(np.diff(states)) + 1, len(states)]
    intervals = []
    for first, last in zip(changes[:-1], changes[1:]):
        state = int(states[first])
        symbol = "?" if state == 24 else _ROOTS[state % 12] + ("m" if state >= 12 else "")
        intervals.append((float(first) / 10, min(float(last) / 10, duration), symbol))
    return intervals


def run_madmom(samples, sample_rate, cancel_requested=None):
    """Analyze finite mono/stereo PCM and return source-relative chord intervals."""
    _check_cancelled(cancel_requested)
    if (not isinstance(sample_rate, int) or isinstance(sample_rate, bool)
            or not 8000 <= sample_rate <= 192000 or not isinstance(samples, np.ndarray)
            or samples.ndim != 2 or samples.shape[1] not in (1, 2) or samples.dtype.kind not in "fi"
            or not 0 < len(samples) <= sample_rate * 1200):
        raise ValueError("Expected at most 20 minutes of nonempty mono/stereo PCM at 8–192 kHz")
    dnn = _read_model(_DNN, _DNN_LAYOUT, cancel_requested)
    crf = _read_model(_CRF, _CRF_LAYOUT, cancel_requested)
    chroma = _chroma(samples, sample_rate, dnn, cancel_requested)
    _check_cancelled(cancel_requested)
    return _decode(chroma, crf, len(samples) / sample_rate, cancel_requested)
