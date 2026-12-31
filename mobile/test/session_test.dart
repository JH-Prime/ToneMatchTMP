import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:tonematch_tmp/chart.dart';
import 'package:tonematch_tmp/session.dart';

void main() {
  late Directory dir;
  late SessionStore store;
  setUp(() async {
    dir = await Directory.systemTemp.createTemp('tmp-session-');
    store = SessionStore(() async => dir);
  });
  tearDown(() => dir.delete(recursive: true));

  test(
    'concurrent saves retain last edit, practice, capo and shift together',
    () async {
      expect((await store.load()).chart, isNull);
      final chart = Chart([const Cue(2000, 3000, 'C/E')]);
      final start = Session(
        chart: chart,
        capo: 2,
        shift: -3,
        practice: {
          'meter': '3/4',
          'bpm': 120,
          'bars': ['Dm'],
        },
      );
      final end = start.update(chart: chart.edit(0, 'G7/B'));
      await Future.wait([store.save(start), store.save(end)]);
      final restored = await SessionStore(() async => dir).load();
      expect(restored.chart!.cues.single.chord, 'G7/B');
      expect(restored.toJson(), end.toJson());
      expect(dir.listSync().length, 1);
    },
  );

  test('a failed write can retry without losing the previous chart', () async {
    await store.save(const Session(capo: 1));
    final blocked = Directory('${dir.path}/session-v1.json.tmp');
    await blocked.create();
    await expectLater(
      store.save(const Session(capo: 2)),
      throwsA(isA<FileSystemException>()),
    );
    expect((await store.load()).capo, 1);
    await blocked.delete();
    await store.save(const Session(capo: 4));
    expect((await store.load()).capo, 4);
  });

  test(
    'unknown versions and invalid pitch controls cannot overwrite a session',
    () {
      for (final data in [
        '{}',
        '{"version":2}',
        '{"version":1,"capo":13,"shift":0}',
        '{"version":1,"capo":0,"shift":-13}',
      ]) {
        expect(() => Session.decode(data), throwsFormatException);
      }
    },
  );
}
