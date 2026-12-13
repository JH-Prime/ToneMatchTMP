"""Replay fixed MIREX 2026 predictions against public annotations. No audio or inference.

Use --fetch to cache missing, hash-pinned archives locally. No extraction or redistribution.
Run from the v0.1.18 checkout with the same Python environment as benchmark.py.
"""
import argparse
from collections import Counter
import csv
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import tarfile
from urllib.request import urlopen
import zipfile

from benchmark import GUIDES, SUPPORTED, aligned, degrees, harte, pct, require

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[1] / 'work/v118-public'
SOURCES = {
    'ace-output.zip': (
        'https://codeload.github.com/ismir-mirex/ace-output/zip/efde07c70d6b57995875adb963ef9edf89e4765f',
        '52ea0011f217cc1628b2d483746da53d50a8e1e10d3aaabe54a5c1eb2423dece'),
    'JSIR.zip': (
        'https://codeload.github.com/MALerLab/JSIR/zip/d2b9312c772d453de12d23186493a5a2919ba97b',
        '8ffb95e45f2c482f100cefdf7bebc33dad20a02d5fee19936d94d4baf47f6b7e'),
    'labs.zip': (
        'https://raw.githubusercontent.com/MTG/JAAH/6fec3f6dd1d60c21cf9af855ea173be38e6d7243/labs.zip',
        'b8d4ebed1d55c4be4764b82a8763114325f3b88aaad01ee9e85c516c128e764b'),
    'mirex-evaluation.zip': (
        'https://codeload.github.com/ismir-mirex/mirex-evaluation/zip/b9fa0b0b32e2145af31f35830f78fc9d09a4301b',
        'a6cbbde6b5931ac127b48bd95c068123223307e1f2b986ca2b867ac489288c2c'),
    'billboard-2.0.1-lab.tar.gz': (
        'https://www.dropbox.com/s/t390alzrkx0c9yt/billboard-2.0.1-lab.tar.gz?dl=1',
        '718f870cbe37134c3f3a52add7c46058ad313f1a568518438887fcd2dcf27d01'),
}
DATASETS = {'JSIR': 267, 'JAAH': 113, 'RWC-Popular': 100, 'Billboard2012': 188}
SYSTEMS = ('ChordFormer', 'MuQ-BTC', 'Chordino')
METHODS = SYSTEMS + ('root_hybrid', 'chord_hybrid')
METRICS = ('root', 'exact', 'seventh')
BASES = {'ChordFormer': ('Chordino',), 'MuQ-BTC': ('Chordino',), 'Chordino': (),
         'root_hybrid': ('Chordino', 'ChordFormer'), 'chord_hybrid': ('Chordino', 'MuQ-BTC')}


def archives(fetch):
    for name, (url, expected) in SOURCES.items():
        path = CACHE / name
        if not path.exists() and fetch:
            CACHE.mkdir(parents=True, exist_ok=True)
            with urlopen(url, timeout=90) as response:
                data = response.read(80_000_000)
            require(sha256(data).hexdigest() == expected, 'Unexpected download digest: ' + name)
            path.write_bytes(data)
        require(path.exists(), f'Missing {name}. Run again with --fetch.')
        require(sha256(path.read_bytes()).hexdigest() == expected, 'Unexpected cache digest: ' + name)


def read_zip(name, prefix, extension):
    # Drop exactly one archive root. Do not extract paths from third parties.
    with zipfile.ZipFile(CACHE / name) as z:
        return {f.split('/', 1)[1]: z.read(f) for f in z.namelist()
                if '/' in f and f.split('/', 1)[1].startswith(prefix) and f.endswith(extension)}


def references(dataset):
    if dataset == 'JSIR':
        table = read_zip('JSIR.zip', ('chords/', 'segments/'), '.csv')
        return {Path(k).stem: (v, table[k.replace('chords/', 'segments/')])
                for k, v in table.items() if k.startswith('chords/')}
    if dataset == 'Billboard2012':
        with tarfile.open(CACHE / 'billboard-2.0.1-lab.tar.gz') as z:
            return {str(int(m.name.split('/')[1])): (z.extractfile(m).read(),)
                    for m in z if m.isfile() and m.name.endswith('/full.lab')}
    if dataset == 'JAAH':
        table = read_zip('labs.zip', '', '.lab')
    else:
        table = read_zip('mirex-evaluation.zip',
                         'MIREX-public-datasets/audio-chord-estimation/Ground-Truth/RWC-Popular/', '.lab')
    return {Path(k).stem: (v,) for k, v in table.items()}


@lru_cache(None)
def chord(symbol):
    # Harte degree-only spellings have an implicit root. Expand extra shorthands
    # found in these corpora without changing the v0.1.17 parser or the product.
    note, _, quality = symbol.partition(':')
    if not quality:
        # Bare major inversions such as G/b5 must not feed b5 to the root parser.
        root, sep, bass = symbol.partition('/')
        return harte(root + ':maj/' + bass if sep else symbol)
    kind, sep, bass = quality.partition('/')
    name, bracket, changes = kind.partition('(')
    expanded = {'': '1', '1': '1', '5': '1,5', '13': '1,3,5,b7,9,11,13',
                'maj13': '1,3,5,7,9,11,13'}.get(name)
    if expanded:
        kind = '(' + expanded + (',' + changes if bracket else ')')
    return harte(note + ':' + kind + sep + bass)


def lab(data):
    rows = []
    for line in data.decode('utf-8-sig').splitlines():
        if not line.strip():
            continue
        start, end, label = line.split()
        a, b = float(start), float(end)
        if rows and abs(a - rows[-1][1]) < 1e-9:  # Billboard has rounding differences of ~1e-12 s.
            a = rows[-1][1]
        require(0 <= a <= b and (not rows or a >= rows[-1][1]), 'Invalid LAB timeline')
        if a < b:  # Chordino appends a zero-duration marker.
            rows.append((a, b, chord(label)))
    require(rows, 'Empty LAB timeline')
    return rows


def jsir(chords, segments):
    windows = [(float(r['start']), float(r['end'])) for r in csv.DictReader(segments.decode().splitlines())]
    events = [(float(r['time']), chord(r['chord'].strip())) for r in csv.DictReader(chords.decode().splitlines())]
    require(all(x[0] <= y[0] for x, y in zip(events, events[1:])), 'Unordered chord onsets')
    require(all(a < b and (i == 0 or a >= windows[i-1][1]) for i, (a, b) in enumerate(windows)),
            'Invalid JSIR mask')
    # Hold each event until the following onset. Clip to valid regions only.
    events.append((max(windows[-1][1], events[-1][0]), None))
    return [(max(a, start), min(b, end), value) for start, end in windows
            for (a, value), (b, _) in zip(events, events[1:]) if max(a, start) < min(b, end)]


def same_root(a, b):
    return a is not None and b is not None and a[0] == b[0]


def select(cf, mu, ci):
    """Use only the three contemporary estimates, never the annotation."""
    root = ci if cf is None or same_root(mu, ci) else cf
    chord_name = ci if mu is None or (same_root(cf, ci) and not same_root(mu, ci)) else mu
    return cf, mu, ci, root, chord_name


def compare(reference, estimates):
    counts = Counter()
    for a, b, (ref, cf, mu, ci) in aligned(reference, *estimates):
        if ref is None:
            continue
        dt = b - a
        values = select(cf, mu, ci)
        roots = [same_root(v, ref) for v in values]
        tests = {'root': roots}
        if ref[1] in SUPPORTED:
            tests['exact'] = [v == ref for v in values]
        if ref[1] in GUIDES and 'seventh' in degrees(ref[1]):
            target = degrees(ref[1])['seventh']
            tests['seventh'] = [right and degrees(v[1]).get('seventh') == target
                                for right, v in zip(roots, values)]
        for metric, hits in tests.items():
            counts[metric] += dt
            for method, hit in zip(METHODS, hits):
                if hit:
                    counts[metric, method] += dt
                for base in BASES[method]:
                    if hit != hits[METHODS.index(base)]:
                        counts[metric, method, base, 'gain' if hit else 'loss'] += dt
    require(counts['root'] > 0, 'No tonal reference')
    for metric in METRICS:
        for method in METHODS:
            for base in BASES[method]:
                delta = counts[metric, method] - counts[metric, base]
                key = (metric, method, base)
                require(abs(delta - counts[key + ('gain',)] + counts[key + ('loss',)]) < 1e-6,
                        'Unpaired intervals')
                if counts[metric]:
                    counts[key + ('win' if delta > 1e-6 else 'loss_track' if delta < -1e-6 else 'tie',)] = 1
    return counts


def summarize(counts):
    result = {}
    for metric in METRICS:
        seconds = counts[metric]
        summary = {'evaluated_seconds': round(seconds, 4)}
        for method in METHODS:
            row = {'pct': pct(counts[metric, method], seconds)}
            for base in BASES[method]:
                key = (metric, method, base)
                wins, ties, losses = (counts[key + (k,)] for k in ('win', 'tie', 'loss_track'))
                gain, loss = (counts[key + (k,)] for k in ('gain', 'loss'))
                row['vs_' + base] = dict(delta_pp=pct(gain - loss, seconds), gained_seconds=round(gain, 4),
                                         lost_seconds=round(loss, 4), improved=wins, tied=ties, regressed=losses)
            summary[method] = row
        result[metric] = summary
    return result


def study(dataset, outputs):
    refs = references(dataset)
    groups = []
    for name in SYSTEMS:
        prefix = f'2026/{dataset}/{name}/'
        groups.append({Path(f).stem: data for f, data in outputs.items()
                       if f.startswith(prefix) and f.endswith('.lab')})
    ids = set(groups[0])
    require(len(ids) == DATASETS[dataset] and all(set(g) == ids for g in groups)
            and ids <= refs.keys(), f'Unpaired records in {dataset}')
    totals = Counter()
    digest = sha256()
    for song in sorted(ids):
        inputs = refs[song]
        labs = [g[song] for g in groups]
        digest.update(song.encode() + b'\0')
        for blob in (*inputs, *labs):
            digest.update(sha256(blob).digest())
        ref = jsir(*inputs) if dataset == 'JSIR' else lab(*inputs)
        totals.update(compare(ref, [lab(data) for data in labs]))
    flags = {}
    for name in SYSTEMS:
        for flag in ('FAILED_PLACEHOLDERS', 'SANITIZED'):
            key = f'2026/{dataset}/{name}/_{flag}.txt'
            if key in outputs:
                flags[name + '_' + flag] = len([l for l in outputs[key].splitlines() if l and not l.startswith(b'#')])
    return dict(recordings=len(ids), official_log_row_counts=flags,
                ordered_input_sha256=digest.hexdigest(), metrics=summarize(totals))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='Download missing public archives only')
    args = parser.parse_args()
    archives(args.fetch)
    outputs = read_zip('ace-output.zip', '2026/', ('.lab', '.txt'))
    result = {
        'study': 'MIREX 2026 public estimate replay. No local inference, TMP ensemble, guitar extraction or audio.',
        'limits': [
            'No pooled accuracy or independent holdout claim. Recordings and training sets may overlap.',
            'Billboard2012 and RWC are training-overlap risks. Billboard2013 IDs exceed the public reference range. Yamaha references unavailable.',
            'Same recording IDs and timestamps, no realignment. An ID match cannot verify identical audio bytes.',
            'Official sanitized outputs as published. Failed N placeholders count as misses on tonal references.',
            'Chordino is the sole legacy comparator. No model weights, confidence, TMP voting or product post-processing.',
        ],
        'rules': {
            'root_hybrid': 'Use Chordino if ChordFormer abstains or MuQ-BTC and Chordino agree on a root. Otherwise ChordFormer.',
            'chord_hybrid': 'Use MuQ-BTC unless it abstains or both others agree on a different root. Then Chordino.',
            'scoring': 'Duration-weighted union of all event boundaries. Exclude N/X reference and gaps. Prediction gaps are misses. Not official MIREX scoring.',
            'JSIR': 'CSV onsets held until next onset or last valid endpoint, masked to published segments.',
            'root': 'Tonal reference, enharmonic pitch class.',
            'exact': 'TMP-supported reference intervals only. Root, full pitch-class set and bass must match.',
            'seventh': 'Correct root and seventh on reference dominant 7, maj7, min7, min7b5.',
            'paired': 'Improved/tied/regressed counts use tracks with positive evaluated time. Delta is percentage points across seconds.',
            'ordered_input_sha256': 'For sorted IDs hash UTF-8 ID, NUL, then raw SHA256 digests of reference, JSIR mask if applicable, ChordFormer, MuQ-BTC and Chordino files.',
        },
        'archives': {k: dict(url=u, sha256=h) for k, (u, h) in SOURCES.items()},
        'datasets': {k: study(k, outputs) for k in DATASETS},
    }
    (HERE / 'public-replay.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n',
                                             encoding='utf-8', newline='\n')
    for name, group in result['datasets'].items():
        print(name, group['recordings'])
        for metric, values in group['metrics'].items():
            print(metric, *(values[method]['pct'] for method in METHODS))


if __name__ == '__main__':
    main()
