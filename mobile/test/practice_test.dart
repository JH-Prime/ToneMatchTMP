import 'dart:typed_data';

import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:tonematch_tmp/practice.dart';
import 'package:tonematch_tmp/rhythm.dart';

void main() {
  test('persisted practice keeps meter, tempo and sharp and flat symbols', () {
    final draft = ['F#m7', 'Bbdim'];
    final loop = PracticeLoop(meter: '6/8', bpm: 137, bars: draft);
    draft.clear();
    final restored = PracticeLoop.fromJson(loop.toJson());
    expect(restored.chordAt(0), ('F#', 'm7'));
    expect(restored.chordAt(1), ('Bb', 'dim'));
    expect(restored.bpm, 137);
    expect(restored.meter, '6/8');
    expect(() => restored.bars.clear(), throwsUnsupportedError);
  });

  test('invalid persisted state never reaches audio generation', () {
    final saved = PracticeLoop().toJson();
    for (final change in [
      {'bpm': 0},
      {'bpm': 241},
      {'bpm': 50.5},
      {'meter': '7/8'},
      {'bars': 'C'},
      {
        'bars': [null],
      },
      {
        'bars': ['x'],
      },
      {'bars': List.filled(17, 'C')},
    ]) {
      expect(
        () => PracticeLoop.fromJson({...saved, ...change}),
        throwsFormatException,
      );
    }
    expect(() => renderLoop(PracticeLoop()), throwsFormatException);
  });

  for (final (meter, slots, ms) in [
    ('3/4', 3, 600),
    ('4/4', 4, 600),
    ('6/8', 6, 200),
  ]) {
    test('$meter follows the desktop pulse and wraps at the last slot', () {
      final loop = PracticeLoop(meter: meter, bpm: 100, bars: ['C', 'C']);
      expect(loop.slotCount, slots * 2);
      expect(loop.slotAt(const Duration(microseconds: -1)), -1);
      expect(loop.slotAt(Duration(milliseconds: ms - 1)), 0);
      expect(loop.slotAt(Duration(milliseconds: ms)), 1);
      expect(loop.slotAt(Duration(milliseconds: ms * slots)), slots);
      expect(loop.slotAt(Duration(milliseconds: ms * slots * 2)), 0);
      expect(loop.sampleAt(slots), (22050 * slots * ms / 1000).round());
    });
  }

  test('long loops round the absolute sample number once', () {
    final loop = PracticeLoop(
      meter: '6/8',
      bpm: 137,
      bars: List.filled(16, 'C'),
    );
    expect(loop.sampleAt(loop.slotCount), (22050 * 16 * 120 / 137).round());
  });

  test(
    'generated PCM has a consistent duration, bounded gain and quiet seam',
    () {
      final loop = PracticeLoop(bpm: 240, meter: '6/8', bars: ['Ddim7']);
      final wav = renderLoop(loop);
      final data = ByteData.sublistView(wav);
      expect(String.fromCharCodes(wav.take(4)), 'RIFF');
      expect(data.getUint32(4, Endian.little), wav.length - 8);
      expect(data.getUint32(24, Endian.little), 22050);
      expect(data.getUint32(40, Endian.little), wav.length - 44);
      expect(wav.length, 44 + 11025 * 2);
      expect(data.getInt16(44, Endian.little), 0);
      expect(data.getInt16(wav.length - 2, Endian.little), 0);
      var peak = 0;
      for (int i = 44; i < wav.length; i += 2) {
        final sample = data.getInt16(i, Endian.little).abs();
        if (sample > peak) peak = sample;
      }
      expect(peak, inInclusiveRange(500, 13500));
    },
  );

  testWidgets(
    'small phone builds, changes and deletes blocks without starting playback',
    (tester) async {
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = const Size(320, 568);
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      final saved = <Map<String, dynamic>>[];
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: PracticePage(initial: null, onSave: saved.add, active: true),
          ),
        ),
      );
      Future<void> tap(Finder finder) async {
        await tester.ensureVisible(finder);
        await tester.pumpAndSettle();
        await tester.tap(finder);
        await tester.pumpAndSettle();
      }

      await tap(find.text('6/8'));
      expect(saved.last['meter'], '6/8');
      await tap(find.byTooltip('1 BPM 높이기'));
      expect(saved.last['bpm'], 91);
      await tap(find.byIcon(Icons.add_rounded));
      await tap(find.text('F#'));
      await tap(find.text('디미니쉬'));
      await tap(find.text('마디 추가'));
      expect(saved.last['bars'], ['F#dim']);
      await tap(find.text('F#dim'));
      await tap(find.text('마이너'));
      await tap(find.text('코드 변경'));
      expect(saved.last['bars'], ['F#m']);
      await tap(find.text('F#m'));
      await tap(find.byTooltip('마디 삭제'));
      expect(saved.last['bars'], isEmpty);
      expect(tester.takeException(), isNull);
    },
  );
}
