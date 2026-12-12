"""Prepare private guitar and bass estimates on exactly the v0.1.16 study inputs."""
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch
from contextlib import ExitStack

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import separator

WORK = ROOT / 'work/v117-evidence'
CORPUS = ROOT / 'work/v114-corpus'
CLIPS = ROOT / 'work/v115-guitar-source'
RECORDS = ROOT / 'parent-session-runs/v0-1-16'
MIXES = ('electra_glider', 'puppet_master')
STEMS = ('guitar', 'bass')
RATE = 22050


def digest(path):
    with path.open('rb') as reader:
        return hashlib.file_digest(reader, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def main():
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['HF_HUB_DISABLE_TELEMETRY'] = '1'
    WORK.mkdir(parents=True, exist_ok=True)
    assert separator.separator_model_is_cached(), 'A local htdemucs_6s checkpoint is required'
    hashes = read(RECORDS / 'real-summary.json')['per_recording_pcm_sha256']
    fixtures = read(RECORDS / 'guitar-source-study.json')['paired_candidate']['takes']
    jobs = [(v['take'], v['input_wav_sha256']['controlled_mix']) for v in fixtures]
    jobs.extend((song, hashes[song]) for song in MIXES)
    with ExitStack() as guard:
        for blocked in ('tkinter.Tk', 'tkinter.Toplevel', 'sounddevice.play', 'sounddevice.OutputStream',
                        'sounddevice.Stream', 'socket.socket.connect', 'socket.socket.connect_ex'):
            guard.enter_context(patch(blocked, side_effect=AssertionError(blocked)))
        for track, source_hash in jobs:
            meta = WORK / (track + '.json')
            print('Separating', track, flush=True)
            outputs = {s: WORK / (track + '-' + s + '.npy') for s in STEMS}
            if meta.exists():
                cache = read(meta)
                if (cache['source_sha256'] == source_hash and cache['separator_sha256'] == digest(ROOT / 'separator.py')
                        and all(path.exists() and digest(path) == cache['stems'][s] for s,path in outputs.items())):
                    continue
            with tempfile.TemporaryDirectory(dir=WORK) as tmp:
                if track in MIXES:
                    pcm = np.load(CORPUS / 'pcm' / (track + '.npy'), allow_pickle=False)
                    assert hashlib.sha256(pcm.view(np.uint8)).hexdigest() == source_hash
                    source = Path(tmp) / 'separator-input.wav'
                    sf.write(source, resample_poly(pcm, 2, 1, axis=0), 44100, subtype='PCM_16')
                else:
                    source = CLIPS / (track + '_mix.wav')
                    assert digest(source) == source_hash
                chunks = {s: [] for s in STEMS}
                def consume(block):
                    for stem in STEMS:
                        chunks[stem].append(block[stem].mean(axis=0))
                info = separator.separate_stem_chunks(source, STEMS, consume, compute_preference='cpu',
                                                      language='en', local_files_only=True)
                assert not info.model_downloaded_during_run
                for stem,path in outputs.items():
                    np.save(path, resample_poly(np.concatenate(chunks[stem]), 1, 2).astype('float32'), allow_pickle=False)
                cache = {'source_sha256': source_hash, 'separator_input_wav_sha256': digest(source),
                         'separator_sha256': digest(ROOT / 'separator.py'), 'model': separator.SEPARATOR_MODEL,
                         'stems': {s:digest(path) for s,path in outputs.items()}}
                meta.write_text(json.dumps(cache, indent=2)+'\n',encoding='utf-8')
            print('Completed', track, flush=True)


if __name__ == '__main__':
    main()
