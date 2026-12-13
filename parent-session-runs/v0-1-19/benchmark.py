"""Rebuild the CC BY 4.0 EGFxSet bank and paired metrics from verified two-second crops."""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np
from scipy.signal import resample_poly
from scipy.spatial.distance import cdist
import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import tone_afx as afx
import engine


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def evaluate(folder, output, bank_file):
    torch.set_num_threads(4)
    checkpoint = folder / 'afx-rep.ckpt'
    assert digest(checkpoint) == afx.SHA256
    state = afx.load_encoder(checkpoint)
    keys = sorted(f'{p}/{s}-{f}' for p in ['Bridge', 'Neck'] for s in [2, 6] for f in range(11, 23))
    source = json.loads(Path(__file__).with_name('inputs.json').read_text('utf8'))
    tmp, vectors = [], []
    fields = ['saturation', 'brightness', 'body', 'compression', 'ambience', 'modulation']
    pcm = hashlib.sha256()
    for label in afx.EFFECTS:
        path = folder / (label + '.npz')
        assert digest(path) == source[label], label
        with np.load(path, allow_pickle=False) as data:
            assert sorted(data.files) == keys
            x = resample_poly(np.stack([data[k] for k in keys]), 147, 320, axis=1)
        assert x.shape == (48, 44100) and np.isfinite(x).all()
        pcm.update(x.tobytes())
        rows = [engine.extract_features(np.column_stack((w, w)), afx.RATE) for w in x]
        tmp.append([[getattr(f, k) for k in fields] for f in rows])
        vectors.append(np.vstack([afx.encode(batch, state) for batch in np.split(x, 8)]))
        print(label, flush=True)
    tmp = np.array(tmp)
    embeddings = np.stack(vectors)
    bank = embeddings[:, :24].copy()
    np.savez(bank_file, labels=afx.EFFECTS, vectors=bank)
    queries = embeddings[:, 24:].reshape(-1, 512)
    gold = np.repeat(np.arange(13), 24)
    baseline = cdist(tmp[:, 24:].reshape(-1, 6), tmp[:, :24].reshape(-1, 6),
                     'sqeuclidean', w=[.30, .17, .15, .14, .16, .08]).reshape(312, 13, 24).min(2)
    model = afx.distances(queries, bank)
    result = dict(schema='tonematch-tone-paired/v1', baseline_tag='v0.1.18', queries=312, gallery=312,
                  labels=afx.EFFECTS, query_keys=keys[24:], reference_keys=keys[:24],
                  pcm_sha256=pcm.hexdigest(), checkpoint_sha256=afx.SHA256, bank_sha256=digest(bank_file),
                  source='EGFxSet, Pedroza, Meza, Roman (2022), https://zenodo.org/records/7044411 CC BY 4.0',
                  scope='Pickup holdout, same frets, single effects, 2 s each. No song, knob or preset ground truth.')
    hits = []
    for key, dist in [('tmp', baseline), ('afx', model)]:
        ordered = dist.argsort(axis=1, kind='stable')
        first = ordered[:, 0]
        fam = np.array(afx.FAMILY)
        hits.append(first == gold)
        cm = np.bincount(13 * gold + first, minlength=169).reshape(13, 13)
        result[key] = dict(top1=int(hits[-1].sum()), top3=int((ordered[:, :3] == gold[:, None]).any(1).sum()),
                           family=int((fam[gold] == fam[first]).sum()), confusion=cm.tolist())
    decisions = [afx.rank(q[None], bank) for q in queries]
    keep = np.array([not d['uncertain'] for d in decisions])
    assert all(d['candidates'][0] == afx.EFFECTS[i] for d, i in zip(decisions, first))
    result.update(gained=int((hits[1] & ~hits[0]).sum()), lost=int((hits[0] & ~hits[1]).sum()),
                  family_abstentions=int((~keep).sum()), correct_accepted_family=int(((fam[gold]==fam[first]) & keep).sum()),
                  detail_abstentions=sum(d['detail_uncertain'] for d in decisions))
    # Stronger control against recognizing the exact fret: opposite parity only.
    strict = {'tmp': [], 'afx': []}
    for parity in (0, 1):
        use = np.array([int(key.split('-')[-1]) % 2 == parity for key in keys[:24]])
        test = tmp[:, 24:][:, use].reshape(-1, 6)
        ref = tmp[:, :24][:, ~use].reshape(-1, 6)
        cmp = cdist(test, ref, 'sqeuclidean', w=[.30, .17, .15, .14, .16, .08]).reshape(156, 13, 12)
        strict['tmp'].append(cmp.min(axis=2))
        strict['afx'].append(afx.distances(embeddings[:, 24:][:, use].reshape(-1, 512), bank[:, ~use]))
    targets = np.tile(np.repeat(np.arange(13), 12), 2)
    result['opposite_fret_parity'] = {}
    for name, costs in strict.items():
        order = np.vstack(costs).argsort(axis=1)
        result['opposite_fret_parity'][name] = dict(top1=int((order[:, 0] == targets).sum()),
            top3=int((order[:, :3] == targets[:, None]).any(1).sum()))
    output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf8')
    print([(k, result[k]['top1'], result[k]['top3'], result[k]['family']) for k in ('tmp','afx')])
    print(result['bank_sha256'], result['family_abstentions'], result['detail_abstentions'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ('folder', 'output', 'bank'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    evaluate(args.folder, args.output, args.bank)
