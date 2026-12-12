"""Experimental per-frame bass and upper-guitar observations for the paired study."""
from pathlib import Path
import sys

import numpy as np
import librosa
from scipy.signal import resample_poly

from prepare_stem_study import RATE, ROOT, WORK, digest, read

sys.path.insert(0, str(ROOT))
from voicing import _fft_fundamentals

HOP = 1024


def measure(track):
    meta = read(WORK / (track + '.json'))
    paths = {s: WORK / (track + '-' + s + '.npy') for s in ('bass','guitar')}
    assert all(digest(path) == meta['stems'][stem] for stem,path in paths.items())
    bass, guitar = (np.load(paths[s], allow_pickle=False) for s in ('bass','guitar'))
    f0, voiced, prob = librosa.pyin(resample_poly(bass,1,4), sr=RATE/4, fmin=35, fmax=320,
                                      frame_length=1024, hop_length=HOP//4)
    pitches = np.full(len(f0), -1, dtype=int)
    use = voiced & (prob >= .5) & np.isfinite(f0)
    pitches[use] = np.rint(librosa.hz_to_midi(f0[use])).astype(int) % 12
    midi = np.arange(40,89)
    hz = librosa.midi_to_hz(midi)
    pcs = np.zeros((len(f0),12), dtype=bool)
    radius = round(.15*RATE)
    for i in range(len(f0)):
        frame = guitar[max(0,i*HOP-radius):i*HOP+radius]
        if len(frame)<radius:
            continue
        amplitudes,rms = _fft_fundamentals(frame,RATE,hz)
        if rms >= 1e-4 and amplitudes.max()>0:
            pcs[i,midi[amplitudes >= .12*amplitudes.max()]%12] = True
    return (np.arange(len(f0))*HOP/RATE, pitches, pcs)


def candidate(interval, observations, *, use_bass, use_guitar):
    start,end,label = interval
    if label is None or end-start < .25:
        return label
    times,bass,guitar = observations
    lo,hi = np.searchsorted(times,(start,end))
    if hi-lo<4:
        return label
    root,intervals,bass_pc = label
    if use_guitar and intervals in ((frozenset((0,3,7))),frozenset((0,4,7))):
        sustained = {i for i,share in enumerate(guitar[lo:hi].mean(axis=0)) if share>=2/3}
        rel = {(pc-root)%12 for pc in sustained}
        seventh = rel & {10,11}
        if 0 in rel and rel & (intervals & {3,4}) and len(seventh)==1:
            intervals = intervals | seventh
    if use_bass:
        votes = bass[lo:hi]
        counts = np.bincount(votes[votes>=0], minlength=12)
        winner = int(counts.argmax())
        if counts[winner] >= (hi-lo)*2/3 and (winner-root)%12 in intervals:
            bass_pc = winner
    return root,intervals,bass_pc
