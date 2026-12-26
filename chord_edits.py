"""원본 분석과 분리된 코드 수정 지도 및 제한된 분석 JSON 재열기."""

from copy import deepcopy
import json
import math
from pathlib import Path
import re

from chord_chart import UNCERTAINTY_REASONS, build_chord_chart, initial_chart_settings
from catalog import APP_VERSION, TARGET_FIRMWARE, MODEL_GUIDE_REVISION
from reference_compare import restore_reference_profile
from voicing import CHORD_INTERVALS, CHORD_SUFFIX


MAX_RESULT_BYTES = 8 * 1024 * 1024
MAX_EDIT_EVENTS = 10_000
# 20분 CQT의 50ms 관측 간격과 정수 샘플 반올림 여유를 포함한다.
MAX_EVIDENCE_WINDOWS = 25_000
_NOTES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
_SUFFIX_TYPES = {CHORD_SUFFIX[key].replace('♭', 'b').replace('♯', '#'): key for key in CHORD_INTERVALS}


def _note_pc(note):
    """검증된 음이름의 임시표를 반영해 pitch class로 바꾼다."""
    return (_NOTES[note[0]] + (1 if note.endswith('#') else -1 if note.endswith('b') else 0)) % 12


def parse_symbol(symbol):
    """지원 코드 문법만 허용하며 6/9와 마지막 베이스 음표를 구분한다."""
    if not isinstance(symbol, str) or not 1 <= len(symbol.strip()) <= 32:
        raise ValueError('Invalid chord symbol / 코드 기호를 확인하세요.')
    symbol = symbol.strip().replace('♭', 'b').replace('♯', '#')
    if symbol == '?':
        return {'symbol': '?', 'chord_type': 'unknown', 'root_pc': None, 'bass_pc': None, 'pitch_classes': []}
    match = re.fullmatch(r'([A-G][#b]?)(.*?)(?:/([A-G][#b]?))?', symbol)
    if not match or match[2] not in _SUFFIX_TYPES:
        raise ValueError('Unsupported chord symbol / 지원하지 않는 코드 기호입니다.')
    root, suffix, bass = match.groups()
    chord_type = _SUFFIX_TYPES[suffix]
    root_pc = _note_pc(root)
    return {'symbol': symbol, 'chord_type': chord_type, 'root_pc': root_pc,
            'bass_pc': _note_pc(bass) if bass else None,
            'pitch_classes': [(root_pc + interval) % 12 for interval in CHORD_INTERVALS[chord_type]]}


def validated_lyrics(lyrics):
    """마디 번호별로 직접 입력한 한 줄 가사를 검증한다."""
    if not isinstance(lyrics, dict) or len(lyrics) > MAX_EDIT_EVENTS:
        raise ValueError("Invalid lyrics")
    for key, line in lyrics.items():
        if (not isinstance(key, str) or not re.fullmatch(r"0|-?[1-9][0-9]{0,5}", key)
                or not isinstance(line, str) or len(line) > 300 or not line.isprintable()):
            raise ValueError("Invalid lyric line / 한 마디에 300자까지 한 줄로 입력하세요.")
    return {key: line.strip() for key, line in lyrics.items() if line.strip()}


def _validated_corrections(result):
    """수정 지도는 기존 이벤트 범위의 정규화된 문자열 키만 받는다."""
    events = result.get('chord_voicing', {}).get('events', [])
    corrections = result.get('chord_corrections', {})
    if not isinstance(events, list) or len(events) > MAX_EDIT_EVENTS or not isinstance(corrections, dict):
        raise ValueError('Invalid chord corrections')
    normalized = {}
    for key, value in corrections.items():
        if not isinstance(key, str) or not re.fullmatch(r'0|[1-9][0-9]{0,4}', key) or int(key) >= len(events):
            raise ValueError('Correction index outside analysis')
        normalized[key] = parse_symbol(value)['symbol']
    return normalized


def set_correction(result, event_index, symbol):
    """새 결과 사본에만 수정·복원을 적용하여 검증 실패의 부분 변경을 막는다."""
    corrections = _validated_corrections(result)
    events = result.get('chord_voicing', {}).get('events', [])
    if type(event_index) is not int or not 0 <= event_index < len(events):
        raise ValueError('Correction index outside analysis')
    if symbol is None:
        corrections.pop(str(event_index), None)
    else:
        corrections[str(event_index)] = parse_symbol(symbol)['symbol']
    return {**result, 'chord_corrections': corrections}


def effective_voicing(result):
    """표시용 수정 이벤트를 만들고 자동 분석의 근거·신뢰도는 원본에 남긴다."""
    corrections = _validated_corrections(result)
    analysis = deepcopy(result.get('chord_voicing', {}))
    for key, symbol in corrections.items():
        index = int(key)
        original = analysis['events'][index]
        parsed = parse_symbol(symbol)
        analysis['events'][index] = {
            'start_seconds': original['start_seconds'], 'end_seconds': original['end_seconds'],
            **parsed, 'confidence': None, 'candidate_shapes': [], 'manual_edit': True,
            'original_symbol': original.get('symbol', '?'), 'register': 'unknown',
            'spacing': 'unknown', 'inversion': 'unknown',
        }
    return analysis


def _validate_tree(value, depth=0):
    """작은 로컬 JSON만 허용하고 비유한 숫자·과도한 깊이와 컬렉션을 거부한다."""
    if depth > 24:
        raise ValueError('Analysis JSON is too deeply nested')
    if isinstance(value, dict):
        if len(value) > MAX_EDIT_EVENTS:
            raise ValueError('Analysis object is too large')
        for key, child in value.items():
            if len(key) > 128:
                raise ValueError('Analysis key is too long')
            _validate_tree(child, depth + 1)
    elif isinstance(value, list):
        if len(value) > MAX_EDIT_EVENTS:
            raise ValueError('Analysis list is too large')
        for child in value:
            _validate_tree(child, depth + 1)
    elif isinstance(value, str) and len(value) > 4096:
        raise ValueError('Analysis string is too long')
    elif isinstance(value, (int, float)) and (not math.isfinite(value) or abs(value) > 1e12):
        raise ValueError('Analysis number is invalid')


def _separation_diagnostics(separation):
    """기존 보고서의 분리 측정값을 복원하고 파일 경로를 가져오지 않는다."""
    if not isinstance(separation, dict) or type(separation.get('used', False)) is not bool:
        raise ValueError('Invalid tone separation metadata')
    diagnostics = {'used': separation.get('used', False)}
    optional_fields = {
        ('mode', 'model', 'backend', 'requested_device', 'resolved_device'): (str, type(None)),
        ('guitar_rms_dbfs', 'guitar_peak_dbfs', 'source_duration_seconds',
         'inference_total_seconds', 'inference_seconds_per_chunk', 'realtime_factor'): (int, float),
        ('sample_rate', 'processed_chunks'): (int,),
        ('peak_gpu_memory_bytes',): (int, type(None)),
        ('model_downloaded_during_run',): (bool,),
    }
    for keys, types in optional_fields.items():
        for key in keys:
            if key in separation:
                value = separation[key]
                if type(value) not in types:
                    raise ValueError('Invalid tone separation metadata')
                diagnostics[key] = value
    return diagnostics


def load_result(path, language='ko'):
    """검증된 분석 JSON만 다시 열고 파일 경로·명령·임의 재생 요청은 가져오지 않는다."""
    with Path(path).open('rb') as stream:
        return decode_result(stream.read(MAX_RESULT_BYTES + 1), language)


def _validated_tone(match):
    """저장된 AFx 결과를 다시 표시하기 전에 허용된 값과 숫자 범위를 확인한다."""
    from tone_afx import EFFECTS, FAMILIES

    if not isinstance(match, dict):
        raise ValueError("Invalid tone result")
    if match.get("method") == "unavailable":
        return dict(method="unavailable", reason="weak" if match.get("reason") == "weak" else "unavailable")
    if match.get("method") != "afx":
        return {}
    candidates = match.get("candidates")
    if (match.get("family") not in FAMILIES or not isinstance(candidates, list)
            or not 1 <= len(candidates) <= 3 or any(c not in EFFECTS for c in candidates)
            or any(type(match.get(k)) is not bool for k in ("uncertain", "detail_uncertain"))
            or any(type(match.get(k)) is not int for k in ("agreement", "windows"))
            or not 0 <= match["agreement"] <= match["windows"] or match["windows"] < 1
            or any(type(match.get(k)) not in (int, float) or not 0 <= match[k] <= 1 for k in ("flux", "sustain"))):
        raise ValueError("Invalid tone result")
    return {k: match[k] for k in ("method", "family", "candidates", "uncertain", "detail_uncertain",
                                  "windows", "agreement", "flux", "sustain")}


def decode_result(payload, language='ko'):
    """수동 파일과 최근 분석에 동일한 입력 검증을 적용한다."""
    from engine import ANALYSIS_SCHEMA, ToneFeatures, TEMPLATES, relocalize_result

    try:
        if len(payload) > MAX_RESULT_BYTES:
            raise ValueError('Analysis file exceeds 8 MiB')
        incoming = json.loads(payload)
        _validate_tree(incoming)
        if not isinstance(incoming, dict):
            raise ValueError('Analysis must be an object')
        if incoming.get('schema', ANALYSIS_SCHEMA) != ANALYSIS_SCHEMA:
            raise ValueError('Unsupported analysis schema')
        kind = incoming.get('analysis_kind', 'tone')
        if kind not in {'tone', 'chords'}:
            raise ValueError('Invalid analysis purpose')
        chord_only = kind == 'chords'
        features = incoming['features']
        if not isinstance(features, dict) or (chord_only and features):
            raise ValueError('Invalid chord-only features')
        if not chord_only:
            ToneFeatures(**features)
        if not all(type(value) in (int, float) for value in features.values()):
            raise ValueError('Invalid analysis features')
        source = incoming['source']
        start, duration = float(source.get('start_seconds', 0)), float(source['duration_seconds'])
        if not math.isfinite(start + duration) or start < 0 or not 0 < duration <= 1200.1:
            raise ValueError('Invalid analysis range')
        recipes = incoming['recipes']
        templates = {item['id'] for item in TEMPLATES}
        if incoming.get('device_id') == 'quad_cortex':
            from quad_cortex import STARTING_POINTS
            templates = {f'qc_{index}' for index in range(len(STARTING_POINTS))}
        if not isinstance(recipes, list) or (len(recipes) != 0 if chord_only else not 1 <= len(recipes) <= 3):
            raise ValueError('Invalid recipes')
        for recipe in recipes:
            if recipe['template_id'] not in templates or not 0 <= float(recipe['match_percent']) <= 100:
                raise ValueError('Invalid recipe template or score')
        analysis = incoming.get('chord_voicing', {})
        from chord_methods import PRIORITIES
        from song_chords import chord_method_id
        if not isinstance(analysis, dict):
            raise ValueError('Invalid chord analysis')
        chord_method_id(analysis)
        if analysis.get('priority', 'chord') not in PRIORITIES:
            raise ValueError('Unsupported chord analysis priority')
        result = {key: incoming[key] for key in ('features', 'input_profile', 'recipes', 'chord_voicing',
                  'chord_corrections', 'chord_chart_settings', 'device_id', 'app_version') if key in incoming}
        result['schema'] = ANALYSIS_SCHEMA
        if not chord_only:
            if 'tone_match' in incoming:
                result['tone_match'] = _validated_tone(incoming['tone_match'])
            raw_features = incoming.get('raw_features')
            if raw_features is not None:
                if not isinstance(raw_features, dict) or not all(type(value) in (int, float) for value in raw_features.values()):
                    raise ValueError('Invalid raw tone features')
                if raw_features:
                    ToneFeatures(**raw_features)
                    result['raw_features'] = raw_features
            if 'reference_spectrum' in incoming:
                profile = incoming['reference_spectrum']
                result['reference_spectrum'] = None if profile is None else restore_reference_profile(profile)
        result['analysis_kind'] = kind
        result['source'] = {'file_name': Path(str(source.get('file_name', 'analysis'))).name,
                            'start_seconds': start, 'end_seconds': start + duration, 'duration_seconds': duration}
        separation = incoming.get('source_separation', {'used': analysis.get('analysis_source') == 'guitar_stem'})
        result['source_separation'] = _separation_diagnostics(separation)
        for key, default in (('app_version', APP_VERSION), ('target_firmware', TARGET_FIRMWARE), ('model_guide', MODEL_GUIDE_REVISION)):
            value = incoming.get(key, default)
            if not isinstance(value, str):
                raise ValueError('Invalid report metadata')
            result[key] = value
        result['chord_corrections'] = _validated_corrections(result)
        for name in ('diagnostics', 'fallback'):
            metadata = analysis.get(name, {})
            if not isinstance(metadata, dict):
                raise ValueError('Invalid chord metadata')
            for key in ('input_rms_dbfs', 'primary_input_rms_dbfs'):
                if key in metadata and type(metadata[key]) not in (int, float):
                    raise ValueError('Invalid chord level')
        for event in analysis.get('events', []):
            symbol = event.get('symbol')
            if not isinstance(symbol, str) or not symbol.strip() or len(symbol) > 32 or event.get('chord_type') not in (*CHORD_INTERVALS, 'unknown'):
                raise ValueError('Invalid chord event')
            if not 0 <= float(event['start_seconds']) < float(event['end_seconds']) <= duration + .01:
                raise ValueError('Chord time outside source range')
            for key in ('root_pc', 'bass_pc'):
                value = event.get(key)
                if value is not None and (type(value) is not int or not 0 <= value < 12):
                    raise ValueError('Invalid pitch class')
            score = event.get('confidence')
            if score is not None and type(score) not in (int, float):
                raise ValueError('Invalid evidence score')
            evidence = event.get('evidence') or {}
            if not isinstance(evidence, dict):
                raise ValueError('Invalid chord evidence')
            labels = evidence.get('engine_labels', {})
            if not isinstance(labels, dict) or any(
                    key not in ('fft', 'madmom', 'chordino', 'chordformer') or not isinstance(value, str) or not 1 <= len(value) <= 32
                    for key, value in labels.items()):
                raise ValueError('Invalid per-engine chord labels')
            if evidence.get('label_source') is not None and evidence['label_source'] not in labels:
                raise ValueError('Invalid chord label source')
            if 'uncertainty_reason' in evidence:
                reason = evidence['uncertainty_reason']
                if not isinstance(reason, str) or reason not in UNCERTAINTY_REASONS:
                    raise ValueError('Invalid chord uncertainty reason')
            if 'reanalysis_recovered' in evidence:
                recovered = evidence['reanalysis_recovered']
                if type(recovered) is not bool or (recovered and (event.get('chord_type') == 'unknown' or event.get('symbol', '?') == '?')):
                    raise ValueError('Invalid chord reanalysis status')
            for values in (event.get('pitch_classes', []), evidence.get('observed_pitch_classes', []),
                           evidence.get('required_pitch_classes', [])):
                if not isinstance(values, list) or len(values) > 12 or any(type(pc) is not int or not 0 <= pc < 12 for pc in values):
                    raise ValueError('Invalid evidence notes')
            for key in ('supported_window_count', 'analyzed_window_count'):
                if key in evidence and (type(evidence[key]) is not int or not 0 <= evidence[key] <= MAX_EVIDENCE_WINDOWS):
                    raise ValueError('Invalid evidence counts')
            alternatives = event.get('alternatives', [])
            if not isinstance(alternatives, list) or len(alternatives) > 3:
                raise ValueError('Invalid chord alternatives')
            for alternative in alternatives:
                if not isinstance(alternative, dict) or not isinstance(alternative.get('symbol'), str) or len(alternative['symbol']) > 32:
                    raise ValueError('Invalid alternative symbol')
            for shape in event.get('candidate_shapes', []):
                frets = shape['frets_low_e_to_high_e']
                if len(frets) != 6 or not all(value in ('x', 'X') or (type(value) is int and 0 <= value <= 36) for value in frets):
                    raise ValueError('Invalid guitar shape')
        settings = initial_chart_settings(result)
        if 'bar_lyrics' in incoming:
            result['bar_lyrics'] = validated_lyrics(incoming['bar_lyrics'])
        saved = result.get('chord_chart_settings', {})
        if not isinstance(saved, dict):
            raise ValueError('Invalid chart settings')
        settings.update({key: saved[key] for key in ('bpm', 'beats_per_bar', 'first_downbeat_seconds') if key in saved})
        build_chord_chart(effective_voicing(result), **settings)
        return relocalize_result(result, language)
    except (KeyError, TypeError, AttributeError, OverflowError, RecursionError, json.JSONDecodeError, UnicodeError) as exc:
        raise ValueError('Invalid ToneMatch analysis JSON / 올바른 분석 JSON이 아닙니다.') from exc
