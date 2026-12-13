"""Run after inference in the local study workspace. No playback or network access.

Inputs: v0.1.14 PCM/reference corpus, v0.1.16 frozen component caches and one
work/v118-study/final-predictions/<track>.json per recording with pcm_sha256, frames,
chordformer [[start, end, TMP symbol], ...] and seconds. --baseline-only checks
the existing selector and published two-song replay without writing a report.
"""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import sys
import zipfile

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'v0-1-17'))
from score_stem_study import (CORPUS, GUIDES, MIXES, RATE, RECORDS, ROOT, SUPPORTED,
                              digest, harte, product, read, timeline)
from chord_methods import PRIORITIES, combine_predictions
from voicing import CHORD_INTERVALS

WORK = ROOT / 'work'
LEVELS = {'root': 'tonal_seconds', 'exact': 'supported_seconds'}
DEGREES = {'third': {3, 4}, 'fifth': {6, 7, 8}, 'seventh': {10, 11}}
EXTENSIONS = {frozenset(CHORD_INTERVALS[k]): extra for k, extra in
              [('7sharp9', 3), ('7sharp11', 6), ('maj7sharp11', 6), ('7b13', 8)]}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def aligned(*streams):
    starts = [[a for a, _, _ in rows] for rows in streams]
    cuts = sorted({t for rows in streams for a, b, _ in rows for t in (a, b)})
    for a, b in zip(cuts, cuts[1:]):
        labels = []
        for rows, index in zip(streams, starts):
            i = bisect_right(index, a) - 1
            labels.append(rows[i][2] if i >= 0 and rows[i][1] > a else None)
        yield a, b, labels


def boundaries(rows):
    return [right[0] for left, right in zip(rows, rows[1:])
            if abs(left[1] - right[0]) < .0011 and left[2] and right[2] and left[2] != right[2]]


def changes(ref, pred):
    r, p = boundaries(ref), boundaries(pred)
    i = j = matched = 0
    while i < len(r) and j < len(p):
        if p[j] < r[i] - .2:
            j += 1
        elif r[i] < p[j] - .2:
            i += 1
        else:
            matched += 1
            i += 1
            j += 1
    return Counter(reference_changes=len(r), reported_changes=len(p), matched_changes_200ms=matched)


@lru_cache(None)
def degrees(intervals):
    core = intervals - {EXTENSIONS.get(intervals)}
    return {name: core & group for name, group in DEGREES.items() if len(core & group) == 1}


def score(reference, baseline, prediction):
    counts = changes(reference, prediction)
    for a, b, (ref, old, new) in aligned(reference, baseline, prediction):
        if ref is None:
            continue
        dt = b - a
        same_root = new is not None and new[0] == ref[0]
        for level, denominator in LEVELS.items():
            if level == 'exact' and ref[1] not in SUPPORTED:
                continue
            before = old == ref if level == 'exact' else old is not None and old[0] == ref[0]
            after = new == ref if level == 'exact' else same_root
            counts[denominator] += dt
            counts[level + '_correct_seconds'] += dt * after
            counts[level + '_unknown_seconds'] += dt * (new is None)
            counts[level + '_gained_seconds'] += dt * (after and not before)
            counts[level + '_lost_seconds'] += dt * (before and not after)
        if ref[1] in GUIDES:
            for name, expected in degrees(ref[1]).items():
                counts[name + '_evaluated_seconds'] += dt
                counts[name + '_correct_seconds'] += dt * (same_root and degrees(new[1]).get(name) == expected)
    for level in LEVELS:
        diff = counts[level + '_gained_seconds'] - counts[level + '_lost_seconds']
        counts[level + ('_improved' if diff > 1e-6 else '_regressed' if diff < -1e-6 else '_tied')] = 1
    return counts


def pct(value, total):
    return round(100 * value / total, 4) if total else None


def summary(c, compact=False):
    out = {} if compact else {k: round(v, 4) for k, v in c.items()}
    for level, denominator in LEVELS.items():
        total = c[denominator]
        for suffix in ('correct', 'unknown'):
            out[level + '_' + suffix + '_pct'] = pct(c[level + '_' + suffix + '_seconds'], total)
        gained, lost = c[level + '_gained_seconds'], c[level + '_lost_seconds']
        out[level + '_gained_seconds'] = round(gained, 4)
        out[level + '_lost_seconds'] = round(lost, 4)
        out[level + '_delta_pp'] = pct(gained - lost, total)
        if not compact:
            for direction in ('improved', 'regressed', 'tied'):
                out.setdefault(level + '_' + direction, 0)
    out['boundary_f1_pct'] = pct(2 * c['matched_changes_200ms'], c['reference_changes'] + c['reported_changes'])
    for name in DEGREES:
        out[name + '_root_and_degree_correct_pct'] = pct(c[name + '_correct_seconds'], c[name + '_evaluated_seconds'])
    return out


def selected(streams, duration, limit, priority):
    rows, truncated = combine_predictions(streams, duration, priority)
    require(not truncated, 'Product output limit reached')
    return timeline([(r['start_seconds'], r['end_seconds'], r['symbol']) for r in rows], limit, product)


def replay(public, legacy, components, local_cf):
    """Frozen two-song hypotheses. This function takes no reference labels."""
    results = defaultdict(list)
    for a, b, labels in aligned(public['ChordFormer'], public['MuQ-BTC'],
                                legacy['root'], legacy['chord'], local_cf, *components):
        cf, mu, root, chord, local, *older = labels
        unanimous_root = all(older) and len({c[0] for c in older}) == 1
        unanimous_label = all(older) and len(set(older)) == 1
        options = {
            ('cf', 'root'): cf,
            ('muq', 'chord'): mu,
            ('cf_tmp', 'root'): root if unanimous_root else cf or root,
            ('muq_tmp', 'chord'): chord if unanimous_label else mu or chord,
        }
        if local_cf:
            # Exploratory control, before preserving detail on agreeing roots.
            options['local_unanimous_control', 'chord'] = chord if unanimous_label else local or chord
        for name, model in [('cf_muq_tmp', cf), ('local_cf_muq_tmp', local)]:
            if name.startswith('local') and not local_cf:
                continue
            options[name, 'root'] = root if root and mu and root[0] == mu[0] else model or root
            veto = chord and model and mu and model[0] == chord[0] != mu[0]
            options[name, 'chord'] = chord if veto else mu or chord
        for key, value in options.items():
            results[key].append((a, b, value))
    return {key: timeline(rows, rows[-1][1], lambda label: label) for key, rows in results.items()}


def reference(track, duration, archive):
    if track in MIXES:
        data = read(CORPUS / (track + '.json'))
        require(data['audio_offset'] == 0 and abs(duration - data['duration']) < .05, track)
        limit = min(duration, data['duration'])
        public = {item['name']: timeline(item['chords'], limit, harte) for item in data['systems']
                  if item['name'] in ('ChordFormer', 'MuQ-BTC')}
        return limit, timeline(data['reference'], limit, harte), public
    jam = json.loads(archive.read(track + '.jams'))
    _, played = [x for x in jam['annotations'] if x['namespace'] == 'chord']
    require('sheet-informed' in played['annotation_metadata']['annotation_rules'], track)
    rows = [(e['time'], e['time'] + e['duration'], e['value']) for e in played['data']]
    return duration, timeline(rows, duration, harte), {}


def group_names(track):
    kind = 'mirex' if track in MIXES else 'guitarset_performed'
    split = 'development' if track == MIXES[0] or track[:2] in ('00', '01', '02') else 'held_out'
    return [kind, kind + '_' + split] + ([track] if track in MIXES else [])


def add_digest(hasher, track, sha, rows):
    hasher.update(json.dumps([track, sha, rows], separators=(',', ':'), ensure_ascii=False).encode() + b'\n')


def aggregates(totals):
    result = {}
    for group, by_method in totals.items():
        result[group] = {}
        for (method, priority), scores in by_method.items():
            result[group].setdefault(method, {})[priority] = summary(scores)
    return result

def run(baseline_only):
    source = ['chord_methods.py', 'chord_former.py', 'chord_edits.py', 'voicing.py']
    source_hashes = {} if baseline_only else {name: digest(ROOT / name) for name in source}
    prior = read(RECORDS / 'real-summary.json')
    selector = read(RECORDS / 'selector-study.json')
    inputs = prior['per_recording_pcm_sha256']
    require(inputs == selector['matched_pcm_sha256'] and len(inputs) == 182, 'Recording list mismatch')
    for name, checksum in prior['reference_file_sha256'].items():
        require(digest(CORPUS / name) == checksum, 'Reference mismatch ' + name)
    sums = defaultdict(lambda: defaultdict(Counter))
    research = defaultdict(lambda: defaultdict(Counter))
    direct = defaultdict(Counter)
    digests = defaultdict(hashlib.sha256)
    sizes, timing, audio = Counter(), Counter(), Counter()
    records = {}
    fft_dir = WORK / 'v116-study' / ('predictions-' + selector['frozen_builtin_candidate'])
    with zipfile.ZipFile(CORPUS / 'annotation.zip') as archive:
        for track, sha in sorted(inputs.items()):
            song = track + '.json'
            pcm = np.load(CORPUS / 'pcm' / (track + '.npy'), allow_pickle=False, mmap_mode='r')
            require(hashlib.sha256(pcm.view(np.uint8)).hexdigest() == sha, 'PCM mismatch ' + track)
            ft = read(fft_dir / song)
            mm = read(WORK / 'v116-open/madmom' / song)
            ci = read(WORK / 'v116-open/predictions' / song)
            caches = [ft, mm, ci]
            if not baseline_only:
                cf = read(WORK / 'v118-study/final-predictions' / song)
                require(cf['source_sha256'] == source_hashes['chord_former.py'], 'Stale ChordFormer cache ' + track)
                caches.append(cf)
                require(math.isfinite(cf['seconds']) and cf['seconds'] > 0, 'Invalid timing ' + track)
                add_digest(digests['chordformer'], track, sha, cf['chordformer'])
            require(all(d['pcm_sha256'] == sha and d['frames'] == len(pcm) for d in caches), track)
            for key, data in [('built_in', (ft['fft'], ft['cqt'])), ('madmom', mm['events']),
                              ('chordino', ci['chordino'])]:
                add_digest(digests[key], track, sha, data)
            duration = len(pcm) / RATE
            limit, ref, public = reference(track, duration, archive)
            groups = group_names(track)
            sizes.update(groups)
            for group in groups:
                audio[group] += duration
                if not baseline_only:
                    timing[group] += cf['seconds']
            streams = {'fft': ft['fft'], 'madmom': [(a, min(b, duration), s) for a, b, s in mm['events'] if a < duration],
                       'chordino': ci['chordino']}
            legacy = {p: selected(streams, duration, limit, p) for p in PRIORITIES}
            estimates = {('all_three', p): legacy[p] for p in PRIORITIES}
            if not baseline_only:
                model = {'chordformer': cf['chordformer']}
                for p in PRIORITIES:
                    estimates['chordformer', p] = selected(model, duration, limit, p)
                    estimates['chordformer_combo', p] = selected({**streams, **model}, duration, limit, p)
            record = records[track] = {'duration_seconds': round(duration, 4), 'scores': {}}
            if not baseline_only:
                record['chordformer_seconds'] = round(cf['seconds'], 4)
            for (method, priority), prediction in estimates.items():
                counts = score(ref, legacy[priority], prediction)
                for group in groups:
                    sums[group][method, priority].update(counts)
                record['scores'].setdefault(method, {})[priority] = summary(counts, compact=True)
                record['tonal_seconds'] = round(counts['tonal_seconds'], 4)
                record['supported_seconds'] = round(counts['supported_seconds'], 4)
            if public:
                components = [timeline(rows, limit, product) for rows in streams.values()]
                local_cf = estimates.get(('chordformer', 'root'), [])
                if not baseline_only:
                    paired = score(ref, public['ChordFormer'], local_cf)
                    for group in ('mirex', track):
                        direct[group].update(paired)
                for (method, priority), prediction in replay(public, legacy, components, local_cf).items():
                    counts = score(ref, legacy[priority], prediction)
                    for group in ('mirex', track):
                        research[group][method, priority].update(counts)
    hashes = {k: h.hexdigest() for k, h in digests.items()}
    for name, expected in selector['ordered_component_event_sha256'].items():
        require(hashes[name] == expected, 'Legacy timeline mismatch ' + name)
    require(sizes == selector['recordings_per_group'], 'Corpus split mismatch')
    groups, published = aggregates(sums), aggregates(research)
    for name, group in groups.items():
        for p in PRIORITIES:
            before = selector['groups'][name]['all_three'][p]
            actual = group['all_three'][p]
            for metric in ('root_correct_pct', 'exact_correct_pct', 'root_unknown_pct', 'exact_unknown_pct',
                           'third_root_and_degree_correct_pct', 'fifth_root_and_degree_correct_pct',
                           'seventh_root_and_degree_correct_pct', 'boundary_f1_pct'):
                require(abs(actual[metric] - before[metric]) < .00011, f'{name}/{p}/{metric} {actual[metric]} vs {before[metric]}')
    for method, priority, expected in [('cf', 'root', 85.85), ('muq', 'chord', 66.47),
                                       ('cf_tmp', 'root', 85.92), ('muq_tmp', 'chord', 66.26),
                                       ('cf_muq_tmp', 'root', 86.98), ('cf_muq_tmp', 'chord', 70.73)]:
        metric = 'root_correct_pct' if priority == 'root' else 'exact_correct_pct'
        value = published['mirex'][method][priority][metric]
        require(abs(value - expected) < .0051, f'{method} {metric}: {value} vs {expected}')
    if baseline_only:
        print('Verified 182 legacy timelines, both priorities, matched references and six two-mix replay scores')
        return
    require(all(digest(ROOT / name) == sha for name, sha in source_hashes.items()), 'Product code changed during scoring')
    report = {
        'schema': 'tonematch-paired-model-study/v1', 'baseline_tag': 'v0.1.17', 'recordings': len(inputs),
        'recordings_per_group': sizes, 'excluded': [],
        'protocol': (
            'The same PCM and frozen FFT, madmom, Chordino predictions as the v0.1.16 selector study. '
            'Both priorities replay the product selector against all_three at the same priority. '
            'Duration-weighted tonal root and supported exact (root, interval set, bass) agreement. '
            'Uncovered or unknown predictions stay in the denominators. One-to-one change matching within 200 ms. '
            'Degrees require a matching root on the earlier six-quality guide subset. '
            'The earlier held_out split denotes prior FFT tuning only. These are known examples. '
            'The 180 performed guitar takes include repeated arrangements by six players, separate from two full mixes.'),
        'source_sha256': source_hashes,
        'scorer_sha256': {path.name: digest(path) for path in
                          [Path(__file__), HERE.parent / 'v0-1-17/score_stem_study.py', RECORDS / 'selector-study.json']},
        'per_recording_pcm_sha256': inputs, 'reference_file_sha256': prior['reference_file_sha256'],
        'ordered_component_event_sha256': hashes,
        'processing': {g: {'audio_seconds': round(audio[g], 4), 'chordformer_seconds': round(t, 4),
                           'seconds_per_audio_second': round(t / audio[g], 5)} for g, t in timing.items()},
        'groups': groups,
        'replay_scope': ('Research only. Published ChordFormer and MuQ-BTC time spans from two mixes. '
                         'local_cf_muq_tmp substitutes local ChordFormer only. No local MuQ-BTC inference.'),
        'public_replay': published,
        'local_vs_published_chordformer': {group: summary(counts) for group, counts in direct.items()},
        'per_recording': records,
    }
    output = HERE / 'accuracy-study.json'
    temporary = output.with_suffix('.json.tmp')
    temporary.write_text(json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2) + '\n',
                         encoding='utf-8', newline='\n')
    temporary.replace(output)
    for name in ('mirex', 'guitarset_performed', *MIXES):
        for method, data in groups[name].items():
            print(name, method, 'root', data['root']['root_correct_pct'], 'strict', data['chord']['exact_correct_pct'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline-only', action='store_true')
    run(parser.parse_args().baseline_only)
