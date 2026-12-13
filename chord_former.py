"""Optional ChordFormer CPU inference for ToneMatch TMP.

Only pinned state dictionaries are fetched. The local frontend, bounded attention
windows and temporal decoder are independent of the MIREX submission runner.
"""

import math

import numpy as np

from chord_assets import cached_download


_REVISION = '3da11c078c802b3f5a2ff0f6f8ec184a41537844'
_BASE = f'https://raw.githubusercontent.com/mwaseemrandhawa/ChordFormer/{_REVISION}/cache_data/'
_DIGESTS = (
    '2c496ad69036bd58e59a78ec1f42f60c23840c20553f08c8dd8f93b0711f5c57',
    'c6072f4237bc64472bb0efc5e6ced5a8e76b15fd5a171d6b250fe88029d6647d',
    '239a96e76da24c0d654739d2657e1f8341dd649cb052ce90437b4b22a8ff6e51',
    '0e04b933293ad7cb6895c91a63aa6940832adb46a1b895e77afd3d837a24af1b',
    'e46e18ff3f2b3f8bef8446b744f4b544d4e6d98cf937ae2b98d42bb22b3da906',
)
_RATE, _HOP = 22050, 512
_HEADS = (73, 13, 4, 4, 3, 3)
_STRIDE, _MARGIN = 1280, 128


def _check(cancel):
    if cancel and cancel():
        raise InterruptedError('Chord analysis cancelled')


def _weights(cancel=None, progress=None):
    """Read each verified fold once. Never import code from a downloaded repository."""
    import torch
    folds = []
    for i, digest in enumerate(_DIGESTS):
        _check(cancel)
        name = f'chordformer_head16(1.0,1.0)_s{i}.best.sdict'
        path = cached_download(f'chordformer-{i}.sdict', _BASE + name, digest, 73652838, cancel)
        _check(cancel)
        state = torch.load(path, map_location='cpu', weights_only=True)['net']
        folds.append(state)
        if progress:
            progress((i + 1) / len(_DIGESTS))
    return folds


def _block(x, state, layer):
    """Apply a convolution-first, 16-head Conformer block to one time window."""
    import torch.nn.functional as f
    prefix = f'chordfor.conformer_layers.{layer}.'

    def params(name):
        return state[prefix + name + '.weight'], state[prefix + name + '.bias']

    def norm(tensor, name):
        return f.layer_norm(tensor, (256,), *params(name))

    def feed(tensor, name):
        y = norm(tensor, name + '.0')
        y = f.silu(f.linear(y, *params(name + '.1')))
        return tensor + 0.5 * f.linear(y, *params(name + '.4'))

    x = feed(x, 'ffn1.sequential')
    y = norm(x, 'conv_module.layer_norm').T.unsqueeze(0)
    y = f.glu(f.conv1d(y, *params('conv_module.sequential.0')), dim=1)
    y = f.conv1d(y, *params('conv_module.sequential.2'), padding=15, groups=256)
    y = f.silu(f.group_norm(y, 1, *params('conv_module.sequential.3')))
    x = x + f.conv1d(y, *params('conv_module.sequential.5'))[0].T
    key = prefix + 'self_attn.in_proj_'
    packed = f.linear(norm(x, 'self_attn_layer_norm'), state[key+'weight'], state[key+'bias'])
    q, k, v = packed.reshape(len(x), 3, 16, 16).permute(1, 2, 0, 3)
    y = f.scaled_dot_product_attention(q[None], k[None], v[None])
    x = x + f.linear(y[0].transpose(0, 1).reshape_as(x), *params('self_attn.out_proj'))
    return norm(feed(x, 'ffn2.sequential'), 'final_layer_norm')


def _probabilities(features, folds, cancel, progress):
    """Average probabilities per head. Discard the context on either side of each tile."""
    import torch
    result = np.empty((len(features), sum(_HEADS)), dtype=np.float32)
    with torch.inference_mode():
        for start in range(0, len(features), _STRIDE):
            end = min(len(features), start + _STRIDE)
            left = max(0, start - _MARGIN)
            window = torch.from_numpy(features[left:end + _MARGIN])
            mean = torch.zeros((end - start, sum(_HEADS)))
            for i, state in enumerate(folds):
                _check(cancel)
                x = window
                for layer in range(4):
                    x = _block(x, state, layer)
                scores = torch.nn.functional.linear(x[start-left:end-left],
                    state['chordfor.output_layer.weight'], state['chordfor.output_layer.bias'])
                mean += torch.cat([chunk.softmax(-1) for chunk in scores.split(_HEADS, dim=-1)], dim=-1)
                if progress:
                    progress((start + (end-start)*(i+1)/len(folds))/len(features))
            result[start:end] = (mean / len(folds)).numpy()
    if not np.isfinite(result).all():
        raise ValueError('Invalid ChordFormer probabilities')
    return result


def _vocabulary():
    """Map a TMP symbol to the triad, absolute bass and four extension head indices."""
    notes = 'C C# D Eb E F F# G Ab A Bb B'.split()
    # suffix, triad family, seventh, highest natural extension, possible bass offsets
    choices = (
        ('', 1, 0, 0, (0, 4, 7, 10, 2)), ('m', 2, 0, 0, (0, 3, 7, 10, 2)),
        ('sus4', 3, 0, 0, (0,)), ('sus2', 4, 0, 0, (0,)), ('dim', 5, 0, 0, (0,)),
        ('aug', 6, 0, 0, (0,)), ('7sus4', 3, 2, 0, (0,)), ('dim7', 5, 3, 0, (0,)),
        ('m7b5', 5, 2, 0, (0,)), ('m7', 2, 2, 0, (0,)), ('7', 1, 2, 0, (0,)),
        ('maj7', 1, 1, 0, (0,)), ('m9', 2, 2, 9, (0,)), ('9', 1, 2, 9, (0,)),
        ('maj9', 1, 1, 9, (0,)), ('11', 1, 2, 11, (0,)), ('13', 1, 2, 13, (0,)),
    )
    names, indices = ['?'], [(0,) * 6]
    for pc, root in enumerate(notes):
        for suffix, family, seventh, top, offsets in choices:
            for offset in offsets:
                bass = (pc + offset) % 12
                names.append(root + suffix + ('/' + notes[bass] if offset else ''))
                indices.append((12*(family-1)+pc+1, bass+1, seventh, top >= 9, top >= 11, top >= 13))
    return names, np.asarray(indices, dtype=np.int32)


def _decode(probabilities, duration, cancel=None):
    """Decode across tile boundaries with one change penalty and linear-memory backpointers."""
    names, indices = _vocabulary()
    n = len(probabilities)
    switches = np.zeros((n, len(names)), dtype=bool)
    best = np.zeros(n, dtype=np.int32)
    score = np.zeros(len(names), dtype=np.float64)
    columns = indices + np.cumsum((0,) + _HEADS[:-1])
    logp = np.log(np.maximum(probabilities, 1.e-30))
    for start in range(0, n, 1024):
        _check(cancel)
        window = logp[start:start+1024]
        obs = window[:, columns[:, 0]] + window[:, columns[:, 1]]
        for head in range(2, 6):
            obs[:, 1:] += window[:, columns[1:, head]]
        for t, likelihood in enumerate(obs, start):
            restart = score[best[t-1]] - 30.
            switches[t] = score < restart
            score = np.maximum(score, restart) + likelihood
            best[t] = score.argmax()
    path = best.copy()
    for t in range(n-1, 0, -1):
        if not switches[t, path[t]]:
            path[t-1] = path[t]
    cuts = np.flatnonzero(np.diff(path)) + 1
    return [(a * _HOP / _RATE, min(duration, b * _HOP / _RATE), names[path[a]])
            for a, b in zip([0, *cuts.tolist()], [*cuts.tolist(), n]) if a * _HOP / _RATE < duration]


def _downmix(audio):
    """Preserve an audible channel if opposite polarities cancel the stereo sum."""
    if audio.ndim == 1:
        return audio
    mono = audio.mean(axis=1)
    if audio.shape[1] == 2:
        energy = np.einsum('ij,ij->j', audio, audio, dtype=np.float64)
        strongest = int(energy.argmax())
        if np.einsum('i,i->', mono, mono, dtype=np.float64) < .001 * energy[strongest]:
            return audio[:, strongest].copy()
    return mono


def run_chordformer(samples, sample_rate, *, cancel_requested=None, progress=None, folds=None):
    """Analyze the complete mix in memory. Unknown covers silence and very short clips."""
    _check(cancel_requested)
    audio = np.asarray(samples, dtype=np.float32)
    if (audio.ndim not in (1, 2) or not audio.size or not np.isfinite(audio).all()
            or (audio.ndim == 2 and audio.shape[1] not in (1, 2))
            or not isinstance(sample_rate, (int, np.integer)) or not 8000 <= sample_rate <= 192000
            or len(audio) > sample_rate * 1200):
        raise ValueError('Invalid ChordFormer audio')
    duration = len(audio) / sample_rate
    mono = _downmix(audio)
    if duration < .1 or np.max(np.abs(mono)) < 1.e-7:
        return [(0., duration, '?')]
    if folds is None:
        folds = _weights(cancel_requested, (lambda x: progress(.2*x)) if progress else None)
    _check(cancel_requested)
    import librosa
    if sample_rate != _RATE:
        from scipy.signal import resample_poly
        factor = math.gcd(_RATE, sample_rate)
        mono = resample_poly(mono, _RATE//factor, sample_rate//factor)
    if len(mono) < 32768:
        mono = np.pad(mono, (0, 32768-len(mono)))
    # Limit the pitch-tracking matrices on long recordings. Choose a tonal sample
    # near the peak rather than estimating tuning from a possibly silent intro.
    tuning = None
    if len(mono) > 360 * _RATE:
        peak = int(np.argmax(np.abs(mono)))
        start = max(0, min(peak-60*_RATE, len(mono)-120*_RATE))
        tuning = librosa.estimate_tuning(y=mono[start:start+120*_RATE], sr=_RATE, bins_per_octave=36)
        _check(cancel_requested)
    spec = librosa.hybrid_cqt(mono, sr=_RATE, fmin=librosa.note_to_hz('F#0'),
                              hop_length=_HOP, n_bins=288, bins_per_octave=36, tuning=tuning)
    _check(cancel_requested)
    frames = math.ceil(duration*_RATE/_HOP)
    db = librosa.amplitude_to_db(np.abs(spec[:, :frames]), ref=np.max)
    features = np.pad(db[18:270].T.astype(np.float32), ((0, 0), (0, 4)))
    probabilities = _probabilities(features, folds, cancel_requested,
                                   (lambda x: progress(.3+.68*x)) if progress else None)
    return _decode(probabilities, duration, cancel_requested)
