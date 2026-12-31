import 'dart:convert';

// Keep suffixes compatible with voicing.CHORD_SUFFIX after accidental normalization.
const _qualities = {
  '',
  '5',
  'm',
  'sus2',
  'sus4',
  'dim',
  '7',
  'maj7',
  'm7',
  '6',
  'm6',
  'm7b5',
  'dim7',
  'aug',
  'add9',
  'm(add9)',
  '9',
  'maj9',
  'm9',
  '7sus4',
  '7sus2',
  '11',
  'maj11',
  'm11',
  '13',
  'maj13',
  'm13',
  'm(maj7)',
  'm(maj9)',
  '6/9',
  'm6/9',
  '7b5',
  '7#5',
  '7b9',
  '7#9',
  '7#11',
  '7b13',
  'maj7#5',
  'maj7#11',
  'add11',
  'm(add11)',
};

final _symbol = RegExp(r'^([A-G][#b]?)(.*?)(?:/([A-G][#b]?))?$');

String _normalize(String s) =>
    s.trim().replaceAll('♭', 'b').replaceAll('♯', '#');

bool validChord(String chord) {
  if (chord.length > 32) return false;
  final symbol = _normalize(chord);
  if (symbol == '-' || symbol == '?') return true;
  final match = _symbol.firstMatch(symbol);
  return match != null && _qualities.contains(match[2]);
}

String _readChord(Object? value) {
  if (value is! String || !validChord(value)) {
    throw const FormatException('지원하지 않는 코드입니다. C, Am7, C/E 또는 ?처럼 적어 주세요.');
  }
  return _normalize(value);
}

String transposeChord(String chord, int semitones) {
  final symbol = _readChord(chord);
  if (symbol == '?' || symbol == '-' || semitones % 12 == 0) return symbol;
  final parts = _symbol.firstMatch(symbol)!;
  const pitches = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11};
  const sharps = [
    'C',
    'C#',
    'D',
    'D#',
    'E',
    'F',
    'F#',
    'G',
    'G#',
    'A',
    'A#',
    'B',
  ];
  const flats = [
    'C',
    'Db',
    'D',
    'Eb',
    'E',
    'F',
    'Gb',
    'G',
    'Ab',
    'A',
    'Bb',
    'B',
  ];
  final names = parts[1]!.endsWith('b') ? flats : sharps;
  String move(String note) {
    final delta = note.length == 1 ? 0 : (note[1] == 'b' ? -1 : 1);
    return names[(pitches[note[0]]! + delta + semitones) % 12];
  }

  final bass = parts[3];
  final moved = move(parts[1]!) + parts[2]!;
  return bass == null ? moved : '$moved/${move(bass)}';
}

class Cue {
  const Cue(this.startMs, this.endMs, this.chord);

  final int startMs;
  final int endMs;
  final String chord;
}

const _maxCues = 10000;
const _maxFileBytes = 8 * 1024 * 1024;
const _maxMs = Duration.millisecondsPerDay;
const _mobileSchema = 'tonematch.mobile-chart/v1';
const _invalid = FormatException('TMP 코드 분석 JSON의 형식과 시간 정보를 확인해 주세요.');
const _empty = FormatException('저장된 코드 구간이 없습니다. 코드 분석 후 다시 저장해 주세요.');

/// Time is absolute on the original recording. Gaps and rests are intentional.
class Chart {
  Chart(List<Cue> cues) : cues = List.unmodifiable(cues) {
    if (cues.length > _maxCues) throw _invalid;
    var previous = 0;
    for (final cue in cues) {
      if (cue.startMs < previous ||
          cue.endMs <= cue.startMs ||
          cue.endMs > _maxMs) {
        throw const FormatException('코드의 시간 범위가 겹치거나 올바르지 않습니다.');
      }
      _readChord(cue.chord);
      previous = cue.endMs;
    }
  }

  final List<Cue> cues;

  // Half-open intervals make the new chord active at an exact boundary.
  int indexAt(int milliseconds) {
    var low = 0;
    var high = cues.length;
    while (low < high) {
      final mid = (low + high) ~/ 2;
      if (cues[mid].endMs <= milliseconds) {
        low = mid + 1;
      } else {
        high = mid;
      }
    }
    return low < cues.length && cues[low].startMs <= milliseconds ? low : -1;
  }

  Chart edit(int index, String chord) {
    if (index < 0 || index >= cues.length) {
      throw const FormatException('수정할 코드 구간을 선택해 주세요.');
    }
    final old = cues[index];
    return Chart(
      [...cues]..[index] = Cue(old.startMs, old.endMs, _readChord(chord)),
    );
  }

  // Never copy the source path, report metadata or arbitrary text into storage.
  Map<String, dynamic> toJson() => {
    'schema': _mobileSchema,
    'cues': [
      for (final c in cues) [c.startMs, c.endMs, c.chord],
    ],
  };

  static Chart parse(String text) {
    if (text.length > _maxFileBytes ||
        utf8.encode(text).length > _maxFileBytes) {
      throw const FormatException('8 MB 이하의 TMP JSON 파일을 선택해 주세요.');
    }
    final Object? value;
    try {
      value = jsonDecode(text.startsWith('\uFEFF') ? text.substring(1) : text);
    } on FormatException {
      throw const FormatException('JSON을 읽을 수 없습니다. TMP에서 저장한 파일을 선택해 주세요.');
    }
    final chart = Chart.fromJson(value);
    if (chart.cues.isEmpty) throw _empty;
    return chart;
  }

  static Chart fromJson(Object? value) {
    if (value is! Map) throw _invalid;
    switch (value['schema']) {
      case _mobileSchema:
        final rows = value['cues'];
        if (rows is! List || rows.length > _maxCues) throw _invalid;
        final cues = <Cue>[];
        for (final row in rows) {
          if (row is! List ||
              row.length != 3 ||
              row[0] is! int ||
              row[1] is! int) {
            throw _invalid;
          }
          cues.add(Cue(row[0], row[1], _readChord(row[2])));
        }
        return Chart(cues);
      case 'tonematch.practice/v1':
      case 'tonematch.practice/v2':
        return _practice(value);
      case 'tonematch-voicing/v1':
        return _report({}, value);
      case 'tonematch-tmp-recipe/v1':
      case null: // Older reports omit the schema field.
        final voicing = value['chord_voicing'];
        if (voicing is! Map) throw _empty;
        return _report(value, voicing);
      default:
        throw const FormatException('이 버전에서 지원하지 않는 파일입니다.');
    }
  }
}

num _seconds(Object? value) {
  if (value is! num || !value.isFinite || value < 0 || value > 86400) {
    throw _invalid;
  }
  return value;
}

Chart _report(Map report, Map voicing) {
  if (report.containsKey('analysis_kind') &&
      !const {'tone', 'chords'}.contains(report['analysis_kind'])) {
    throw _invalid;
  }
  final source = report['source'] ?? {};
  if (source is! Map) throw _invalid;
  final offset = _seconds(
    voicing['source_start_seconds'] ?? source['start_seconds'] ?? 0,
  );
  final duration = _seconds(source['duration_seconds'] ?? 1200.1);
  if (duration <= 0 || duration > 1200.1) throw _invalid;
  final events = voicing['events'];
  if (events is! List || events.isEmpty) throw _empty;
  if (events.length > _maxCues) throw _invalid;
  final changes = report['chord_corrections'] ?? {};
  if (changes is! Map || changes.length > events.length) throw _invalid;
  for (final key in changes.keys) {
    if (key is! String || key.length > 5) throw _invalid;
    final index = int.tryParse(key);
    if (index == null ||
        index < 0 ||
        index >= events.length ||
        key != '$index') {
      throw _invalid;
    }
  }

  final cues = <Cue>[];
  num previous = 0;
  for (var i = 0; i < events.length; i++) {
    final event = events[i];
    if (event is! Map) throw _invalid;
    final start = _seconds(event['start_seconds']);
    final end = _seconds(event['end_seconds']);
    if (start < previous || end <= start || end > duration + .01) {
      throw _invalid;
    }
    previous = end;
    final symbol = event['chord_type'] == 'unknown' ? '?' : event['symbol'];
    final chord = _readChord(
      changes.containsKey('$i') ? changes['$i'] : symbol,
    );
    cues.add(
      Cue(
        ((offset + start) * 1000).round(),
        ((offset + end) * 1000).round(),
        chord,
      ),
    );
  }
  return Chart(cues);
}

// The app imports a single pass through the desktop score. Count-in, style,
// section captions and looping are playback settings, not timeline events.
const _beats = <String, List<List<int>>>{
  '3/4': [
    [],
    [3],
    [2, 1],
    [1, 1, 1],
  ],
  '4/4': [
    [],
    [4],
    [2, 2],
    [2, 1, 1],
    [1, 1, 1, 1],
  ],
  '6/8': [
    [],
    [6],
    [3, 3],
    [2, 2, 2],
    [2, 1, 2, 1],
    [2, 1, 1, 1, 1],
    [1, 1, 1, 1, 1, 1],
  ],
};

Chart _practice(Map data) {
  const error = FormatException('연습 코드표의 박자, 템포와 각 마디의 길이를 확인해 주세요.');
  final meter = data['schema'] == 'tonematch.practice/v1'
      ? '4/4'
      : data['meter'];
  final defaults = _beats[meter];
  final bpm = data['bpm'];
  final chart = data['chart'];
  if (defaults == null ||
      bpm is! num ||
      !bpm.isFinite ||
      bpm < 40 ||
      bpm > 240 ||
      chart is! String ||
      chart.length > 24576) {
    throw error;
  }
  final slots = defaults.length - 1;
  // Round the absolute position, not each chord's duration.
  int time(int tick) => (tick * 60000 / (bpm * (slots == 6 ? 3 : 1))).round();
  final cues = <Cue>[];
  var tick = 0;
  var bars = 0;
  for (final raw in const LineSplitter().convert(chart)) {
    final line = raw.trim();
    if (line.isEmpty ||
        (line.startsWith('[') && line.endsWith(']') && !line.contains('|'))) {
      continue;
    }
    if (!line.startsWith('|') || !line.endsWith('|') || line.length < 3) {
      throw error;
    }
    for (final bar in line.substring(1, line.length - 1).split('|')) {
      if (++bars > 128 || bar.trim().isEmpty) throw error;
      final tokens = bar.trim().split(RegExp(r'\s+'));
      if (tokens.length > slots) throw error;
      final explicit = bar.contains(':');
      final start = tick;
      for (var i = 0; i < tokens.length; i++) {
        final pair = tokens[i].split(':');
        if (pair.length != (explicit ? 2 : 1)) throw error;
        final beats = explicit
            ? int.tryParse(pair.last)
            : defaults[tokens.length][i];
        if (beats == null || beats < 1 || beats > slots) throw error;
        cues.add(Cue(time(tick), time(tick + beats), _readChord(pair.first)));
        tick += beats;
      }
      if (tick - start != slots) throw error;
    }
  }
  if (cues.isEmpty) throw _empty;
  return Chart(cues);
}
