"""Select and align independent chord estimators on the original input timeline."""

import math
import sys
from bisect import bisect_right
from functools import lru_cache


# Saved results and offline regression fixtures also use the historical IDs below.
# The bundled Chordino host and plugin require Windows. Keep historical result IDs readable.
ACTIVE_METHODS = (('chordformer', 'madmom') if sys.platform == 'darwin' else
                  ('chordino', 'chordformer', 'madmom', 'madmom_chordino'))
DEFAULT_METHOD = ACTIVE_METHODS[0]
METHODS = ('cqt', 'fft', 'madmom', 'chordino', 'tmp_madmom', 'tmp_chordino', 'madmom_chordino', 'all_three',
           'chordformer', 'chordformer_combo')
PRIORITIES = ('chord', 'root')
_COMPONENTS = {
    'chordformer': ('chordformer',),
    'chordformer_combo': ('fft', 'madmom', 'chordino', 'chordformer'),
    'cqt': ('cqt',), 'fft': ('fft',), 'madmom': ('madmom',), 'chordino': ('chordino',),
    'tmp_madmom': ('fft', 'madmom'), 'tmp_chordino': ('fft', 'chordino'),
    'madmom_chordino': ('madmom', 'chordino'), 'all_three': ('fft', 'madmom', 'chordino'),
}
_NAMES = {'fft': 'FFT', 'cqt': 'CQT', 'madmom': 'madmom', 'chordino': 'Chordino', 'chordformer': 'ChordFormer'}


def method_label(method, language='ko'):
    """분석 결과와 내보내기에서 같은 분석기 이름을 사용한다."""
    if method == 'chordformer_combo':
        return 'ChordFormer + 기존 3종' if language == 'ko' else 'ChordFormer + legacy trio'
    if method == 'legacy':
        return '기존 방식' if language == 'ko' else 'Legacy'
    return ' + '.join('TMP FFT' if part == 'fft' and method != 'fft' else _NAMES[part]
                      for part in _COMPONENTS[method])


@lru_cache(maxsize=2048)
def _parse(symbol):
    from chord_edits import parse_symbol
    return parse_symbol(symbol)


def _choose(labels, priority):
    """근음·코드명 목표별 기준 엔진을 고르며 별도 엔진의 음을 임의로 합치지 않는다."""
    legacy = _legacy_choice(labels, priority)
    if labels.get('chordformer', '?') == '?':
        return legacy
    if legacy is None:
        return 'chordformer'
    roots = [_parse(labels.get(key, '?'))['root_pc'] for key in _COMPONENTS['all_three']]
    if priority == 'root':
        return legacy if len(set(roots)) == 1 else 'chordformer'
    # Preserve detail when the root agrees. A root change needs independent support.
    proposed = _parse(labels['chordformer'])['root_pc']
    if proposed != _parse(labels[legacy])['root_pc'] and proposed in roots:
        return 'chordformer'
    return legacy


def _legacy_choice(labels, priority):
    order = ('madmom', 'chordino', 'fft') if priority == 'root' else ('chordino', 'fft', 'madmom')
    anchor = next((key for key in order if labels.get(key, '?') != '?'), None)
    if anchor is None or priority == 'chord':
        return anchor
    root = _parse(labels[anchor])['root_pc']
    # Preserve one actually predicted chord. A root from one engine cannot create a new slash/extension.
    for key in ('chordino', 'fft'):
        candidate = labels.get(key, '?')
        if candidate != '?' and _parse(candidate)['root_pc'] == root:
            return key
    return anchor


def _timeline(sequence, duration):
    """검출기의 반올림 오차는 마지막 경계에서만 잘라내고 잘못된 구간은 거부한다."""
    rows = []
    for a,b,symbol in sequence:
        a,b = float(a),float(b)
        if not math.isfinite(a) or not math.isfinite(b) or a < 0 or b <= a or b > duration+.101:
            raise ValueError('Invalid detector timeline')
        if rows and a < rows[-1][1] - 1e-6:
            raise ValueError('Overlapping detector events')
        if a >= duration:
            continue
        a = max(a, rows[-1][1] if rows else 0.)
        b = min(b,duration)
        if b > a:
            _parse(symbol)
            rows.append((a,b,symbol))
    return rows


def _event(start, end, labels, source, tmp_event):
    symbol = labels[source] if source is not None else '?'
    info = _parse(symbol)
    observed = list((tmp_event or {}).get('evidence', {}).get('observed_pitch_classes', ()))
    evidence = {'engine_labels': dict(labels), 'label_source': source,
                'observed_pitch_classes': observed, 'required_pitch_classes': list(info['pitch_classes'])}
    if symbol == '?':
        evidence['uncertainty_reason'] = 'insufficient_tonal_evidence'
    alternatives = [{'symbol': value} for value in dict.fromkeys(labels.values()) if value not in (symbol,'?')]
    if alternatives:
        evidence['ambiguous'] = True
    event = dict(start_seconds=start, end_seconds=end, symbol=symbol, root_pc=info['root_pc'],
                 chord_type=info['chord_type'], bass_pc=info['bass_pc'], inversion='unknown',
                 pitch_classes=list(info['pitch_classes']), register='unknown', spacing='unknown',
                 evidence=evidence, alternatives=alternatives, candidate_shapes=[])
    if source == 'fft' and tmp_event is not None:
        event['confidence'] = tmp_event.get('confidence')
        event['inversion'] = tmp_event.get('inversion','unknown')
        for alt in tmp_event.get('alternatives', ()):
            name = alt.get('symbol')
            if name and name not in {symbol,'?',*(v['symbol'] for v in alternatives)} and len(alternatives)<3:
                alternatives.append(dict(alt))
    return event


def combine_predictions(streams, duration, priority, tmp_events=(), cancel_requested=None):
    """서로 다른 시간축을 교집합 경계로 맞추고 공백·미확정·근거를 보존한다."""
    if priority not in PRIORITIES or duration <= 0 or not math.isfinite(duration):
        raise ValueError('Invalid chord priority or duration')
    data = {k:_timeline(v,duration) for k,v in streams.items()}
    cuts = sorted({0.,duration} | {t for rows in data.values() for a,b,_ in rows for t in (a,b)})
    positions = dict.fromkeys(data, 0)
    tmp_starts = [e['start_seconds'] for e in tmp_events]
    events = []
    truncated = False
    for start,end in zip(cuts,cuts[1:]):
        if cancel_requested and cancel_requested():
            raise InterruptedError('Chord analysis cancelled')
        labels = {}
        for key,rows in data.items():
            j = positions[key]
            while j < len(rows) and rows[j][1] <= start:
                j += 1
            positions[key] = j
            labels[key] = rows[j][2] if j < len(rows) and rows[j][0] <= start else '?'
        source = _choose(labels, priority)
        index = bisect_right(tmp_starts, start)-1
        tmp = tmp_events[index] if index>=0 and start < tmp_events[index]['end_seconds'] else None
        event = _event(start,end,labels,source,tmp)
        if (events and events[-1]['evidence'] == event['evidence'] and
                events[-1]['alternatives'] == event['alternatives'] and events[-1].get('confidence') == event.get('confidence')):
            events[-1]['end_seconds'] = end
        elif len(events) >= 4095 and end < duration:
            omitted = _event(start,duration,{},None,None)
            omitted['evidence']['uncertainty_reason'] = 'output_limit'
            events.append(omitted)
            truncated = True
            break
        else:
            events.append(event)
    return events, truncated


def analyze_external(samples, sample_rate, method, priority, tmp_analyzer, progress, cancel_requested):
    """선택한 엔진만 한 번씩 실행하고 결과 출처와 판정 목표를 저장한다."""
    streams = {}
    tmp_events = ()
    components = _COMPONENTS[method]
    for index,key in enumerate(components):
        if cancel_requested and cancel_requested():
            raise InterruptedError('Chord analysis cancelled')
        if key == 'fft':
            tmp = tmp_analyzer(samples, sample_rate, method='fft', cancel_requested=cancel_requested,
                               progress=(lambda value: progress(value/len(components))) if progress else None)
            tmp_events = tmp['events']
            rows = [(row['start_seconds'],row['end_seconds'],row['symbol']) for row in tmp_events]
        elif key == 'chordformer':
            from chord_former import run_chordformer
            rows = run_chordformer(samples, sample_rate, cancel_requested=cancel_requested,
                                    progress=(lambda value: progress((index+value)/len(components))) if progress else None)
        elif key == 'madmom':
            from chord_madmom import run_madmom
            rows = run_madmom(samples,sample_rate,cancel_requested=cancel_requested)
        else:
            from chord_chordino import run_chordino
            rows = run_chordino(samples,sample_rate,cancel_requested=cancel_requested)
        streams[key] = rows
        if progress:
            progress((index+1)/len(components))
    duration = len(samples)/sample_rate
    events,truncated = combine_predictions(streams,duration,priority,tmp_events,cancel_requested)
    known = sum(e['end_seconds']-e['start_seconds'] for e in events if e['symbol']!='?')
    return {'schema':'tonematch-voicing/v1','method':method_label(method), 'method_id':method, 'priority':priority,
            'analysis_source':'original_mix','event_count':len(events),'events':events,
            'tonal_coverage':round(known/duration,4),'diagnostics':{'status':'detected' if known else 'no_reliable_chords',
            'reason':'detected' if known else 'ambiguous_harmony','engines':list(components),
            'events_truncated':truncated},'limitations':['identical_pitch_sets_can_have_multiple_names']}
