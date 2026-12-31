import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:tonematch_tmp/chart.dart';

Map<String, dynamic> event(num start, num end, String chord) => {
  'start_seconds': start,
  'end_seconds': end,
  'symbol': chord,
};

Map<String, dynamic> report(List<Object?> events) => {
  'schema': 'tonematch-tmp-recipe/v1',
  'analysis_kind': 'chords',
  'source': {
    'file_name': 'private.wav',
    'duration_seconds': 4,
    'start_seconds': 15.5,
  },
  'chord_voicing': {'schema': 'tonematch-voicing/v1', 'events': events},
  'recipes': [],
  'features': {},
};

Chart project(String meter, String chart, {num bpm = 60}) => Chart.parse(
  jsonEncode({
    'schema': 'tonematch.practice/v2',
    'meter': meter,
    'chart': chart,
    'bpm': bpm,
  }),
);

void main() {
  test(
    'desktop chord edit is applied by index and segment offset only once',
    () {
      final data = report([event(0, 1.25, 'F♯7'), event(1.25, 3.5, '?')]);
      data['chord_voicing']['source_start_seconds'] = 15.5;
      data['chord_corrections'] = {'1': 'B♭m7♭5/F'};
      final chart = Chart.parse('\uFEFF  ${jsonEncode(data)}');
      expect(chart.cues.map((c) => c.chord), ['F#7', 'Bbm7b5/F']);
      expect(chart.cues.first.startMs, 15500);
      expect(chart.cues.last.startMs, 16750);
      expect(chart.cues.last.endMs, 19000);
      expect(jsonEncode(chart), isNot(contains('private.wav')));
      expect(jsonEncode(chart), isNot(contains('chord_corrections')));
    },
  );

  test('tone report respects uncertainty and does not guess through gaps', () {
    final chart = Chart.parse(
      jsonEncode(
        report([
          event(0, 1, 'D')..['chord_type'] = 'unknown',
          event(1.5, 3, 'Fm'),
          event(3, 4, 'G'),
        ])..['analysis_kind'] = 'tone',
      ),
    );
    expect(chart.cues.first.chord, '?');
    expect(
      [
        15499,
        15500,
        16499,
        16500,
        17000,
        18499,
        18500,
        19500,
        15500,
      ].map(chart.indexAt),
      [-1, 0, 0, -1, 1, 1, 2, -1, 0],
    );
  });

  test(
    'imports a standalone voicing and checks boundaries in milliseconds',
    () {
      final result = Chart.parse(
        jsonEncode({
          'schema': 'tonematch-voicing/v1',
          'events': [event(0.0008, 0.0108, 'Am')],
        }),
      );
      expect(result.indexAt(0), -1);
      expect(result.indexAt(1), 0);
      expect(result.indexAt(11), -1);
    },
  );

  test('edits are immutable, keep times and survive persistence', () {
    final original = [const Cue(5, 20, '?')];
    final before = Chart(original);
    original.clear();
    final after = before.edit(0, ' Dm6/9/A ');
    expect(before.cues.single.chord, '?');
    expect(() => after.cues.clear(), throwsUnsupportedError);
    final restored = Chart.parse(jsonEncode(after)).cues.single;
    expect(
      [restored.startMs, restored.endMs, restored.chord],
      [5, 20, 'Dm6/9/A'],
    );
    expect(() => before.edit(1, 'Am'), throwsFormatException);
    expect(() => before.edit(0, 'A/note'), throwsFormatException);
  });

  test('transpose roots, slash bass and 6/9 independently', () {
    expect(transposeChord('C/E', -2), 'A#/D');
    expect(transposeChord('Bb6/9/F', 2), 'C6/9/G');
    expect(transposeChord('F♯m7♭5/A', 1), 'Gm7b5/A#');
    expect(transposeChord('G7♯11', -12), 'G7#11');
    expect(transposeChord('?', 3), '?');
    expect(transposeChord('-', -4), '-');
    expect(transposeChord('Ebm(maj7)/Bb', -1), 'Dm(maj7)/A');
    expect(transposeChord('B#', 1), 'C#');
    expect(transposeChord('Cb', -1), 'Bb');
  });

  test('only supported symbols and explicit markers pass validation', () {
    for (final chord in [
      'Gm(add9)',
      'Bbmaj7#5',
      'Am6/9',
      'C/E',
      'Gdim7',
      '-',
      '?',
    ]) {
      expect(validChord(chord), isTrue, reason: chord);
    }
    for (final chord in [
      '',
      'h7',
      'A B',
      'C/E/G',
      'Db♭',
      'E9/9',
      'C\nD',
      'C:4',
    ]) {
      expect(validChord(chord), isFalse, reason: chord);
      expect(() => transposeChord(chord, 0), throwsFormatException);
    }
  });

  test(
    'desktop practice scores use one pass, correct pulses and explicit lengths',
    () {
      final legacy = Chart.parse(
        jsonEncode({
          'schema': 'tonematch.practice/v1',
          'chart': '| C D E |',
          'bpm': 120,
        }),
      );
      expect(legacy.cues.map((c) => c.endMs), [1000, 1500, 2000]);
      final triple = project('3/4', '[Intro]\n| C:1 Am:2 | - |');
      expect(triple.cues.map((c) => c.endMs), [1000, 3000, 6000]);
      final compound = project('6/8', '| C   ?   D   G | Em |');
      expect(compound.cues.map((c) => c.endMs), [667, 1000, 1667, 2000, 4000]);
      final long = project('6/8', '|${' F |' * 128}', bpm: 113.5);
      expect(long.cues.last.endMs, (128 * 2 * 60000 / 113.5).round());
    },
  );

  test(
    'rejects malformed practice scores without shifting the next measure',
    () {
      for (final line in [
        '| C:3 |',
        '| A:1 B |',
        '| C D E F G |',
        '| C || E |',
        '| |',
        '| C:0 D:4 |',
      ]) {
        expect(() => project('4/4', line), throwsFormatException);
      }
      expect(() => project('6/8', '| - |', bpm: 241), throwsFormatException);
      expect(() => project('7/4', '| - |'), throwsFormatException);
      expect(() => project('3/4', '|${' F |' * 129}'), throwsFormatException);
    },
  );

  test('malformed intervals, chord edits and payload types are rejected', () {
    for (final events in [
      <Object?>[],
      [null],
      [event(-1, 2, 'C')],
      [event(2, 2, 'D')],
      [event(1, 3, 'G'), event(2, 4, 'A')],
      [event(0, 5, 'C')],
      [event(1, 2, 'Am')..['end_seconds'] = '2'],
      [event(0, .0001, 'G')],
      [event(0, 1, 'D/C#b')],
    ]) {
      expect(
        () => Chart.parse(jsonEncode(report(events))),
        throwsFormatException,
      );
    }
    for (final edits in [
      {'1': 'C'},
      {'00': 'D'},
      {'0': null},
      {'0': 'H'},
      [],
    ]) {
      final data = report([event(0, 1, '?')])..['chord_corrections'] = edits;
      expect(() => Chart.parse(jsonEncode(data)), throwsFormatException);
    }
    for (final text in [
      '{',
      '{}',
      '[]',
      '{"schema":"new"}',
      '{"schema":"tonematch-voicing/v1","events":[{"symbol":"C","start_seconds":0,"end_seconds":1e309}]}',
      '{"schema":"tonematch.mobile-chart/v1","cues":[[0,1.5,"C"]]}',
    ]) {
      expect(() => Chart.parse(text), throwsFormatException);
    }
  });

  test('size and count limits bound imported charts', () {
    expect(
      () => Chart.parse(' ' * (8 * 1024 * 1024 + 1)),
      throwsFormatException,
    );
    expect(
      () => Chart(List.filled(10001, const Cue(0, 1, 'D'))),
      throwsFormatException,
    );
    final chart = Chart(
      List.generate(10000, (i) => Cue(i * 10, i * 10 + 10, 'C')),
    );
    expect(chart.indexAt(99999), 9999);
    expect(chart.indexAt(100000), -1);
  });
}
