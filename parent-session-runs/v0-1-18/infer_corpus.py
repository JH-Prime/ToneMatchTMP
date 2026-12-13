"""Offline, headless inference on the 182 frozen v116 PCM arrays. No audio output."""
from pathlib import Path
import hashlib
import json
import os
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
WORK = ROOT / 'work'
STUDY = WORK / 'v118-study'


def guard(event, args):
    if event in ('socket.connect', 'subprocess.Popen', 'os.startfile', 'os.system'):
        raise RuntimeError(event)
    if event == 'import' and args[0] in ('_tkinter', 'sounddevice', 'pygame', 'winsound'):
        raise RuntimeError(args[0])


def main():
    os.environ['LOCALAPPDATA'] = str(STUDY / 'profile')
    import torch
    import chord_assets
    import chord_former
    from chord_edits import parse_symbol
    torch.set_num_threads(4)
    sys.addaudithook(guard)
    out = STUDY / 'final-predictions'
    out.mkdir(parents=True, exist_ok=True)
    for i in range(5):
        local = chord_assets.cache_dir() / f'chordformer-{i}.sdict'
        if not local.exists():
            os.link(next((WORK / 'v118-checkpoints').glob(f'*_s{i}.best.sdict')), local)
    signature = hashlib.sha256(Path(chord_former.__file__).read_bytes()).hexdigest()
    folds = chord_former._weights()
    for name in chord_former._vocabulary()[0]:
        parse_symbol(name)
    prior = ROOT / 'parent-session-runs/v0-1-16/real-summary.json'
    hashes = json.loads(prior.read_text(encoding='utf-8'))['per_recording_pcm_sha256']
    for index, track in enumerate(sorted(hashes, key=lambda s: (s[0].isdigit(), s)), 1):
        target = out / (track+'.json')
        pcm = np.load(WORK / 'v114-corpus/pcm' / (track+'.npy'), allow_pickle=False)
        digest = hashlib.sha256(pcm.view(np.uint8)).hexdigest()
        if digest != hashes[track]:
            raise ValueError(track)
        if target.exists():
            prev = json.loads(target.read_text(encoding='utf-8'))
            if prev['source_sha256'] == signature and prev['pcm_sha256'] == digest:
                continue
        start = time.perf_counter()
        result = chord_former.run_chordformer(pcm, 22050, folds=folds)
        elapsed = time.perf_counter() - start
        data = dict(source_sha256=signature, pcm_sha256=digest, frames=len(pcm),
                    seconds=round(elapsed, 5), chordformer=result)
        pending = target.with_suffix('.tmp')
        pending.write_text(json.dumps(data), encoding='utf-8')
        pending.replace(target)
        print(index, track, round(elapsed, 3), len(result), [x[2] for x in result[:9]], flush=True)


if __name__ == '__main__':
    main()
