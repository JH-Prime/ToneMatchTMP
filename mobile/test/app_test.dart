import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:tonematch_tmp/chart.dart';
import 'package:tonematch_tmp/main.dart';
import 'package:tonematch_tmp/session.dart';

class _MemoryStore implements SessionStore {
  _MemoryStore(this.current);
  Session current;
  @override
  Future<Session> load() async => current;
  @override
  Future<void> save(Session state) async => current = state;
  @override
  get directory => throw UnsupportedError('In memory only');
}

void main() {
  testWidgets(
    'Korean phone shell restores chart and retains both tabs on a small screen',
    (tester) async {
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = const Size(320, 568);
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      final store = _MemoryStore(
        Session(chart: Chart([const Cue(0, 2000, 'G/B')])),
      );
      await tester.pumpWidget(ToneMatchApp(store: store));
      await tester.pumpAndSettle();
      expect(find.text('G/B'), findsWidgets);
      await tester.tap(find.text('블록 연습'));
      await tester.pumpAndSettle();
      await tester.tap(find.text('6/8'));
      await tester.pumpAndSettle();
      expect(store.current.practice?['meter'], '6/8');
      await tester.tap(find.text('코드표'));
      await tester.pumpAndSettle();
      expect(find.text('G/B'), findsWidgets);
      await tester.tap(find.byTooltip('사용 방법'));
      await tester.pumpAndSettle();
      expect(find.text('휴대폰으로 연습하기'), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );
}
