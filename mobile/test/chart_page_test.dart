import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:tonematch_tmp/chart.dart';
import 'package:tonematch_tmp/chart_page.dart';

Widget _studio({
  Chart? chart,
  VoidCallback? onImport,
  Future<String?> Function()? pickAudio,
  ValueChanged<Chart>? onEdit,
}) {
  var shift = 0;
  var capo = 0;
  return MaterialApp(
    theme: ThemeData.dark(useMaterial3: true),
    home: Scaffold(
      body: StatefulBuilder(
        builder: (context, redraw) => ChartPage(
          chart: chart,
          onEdit: (value) {
            redraw(() => chart = value);
            onEdit?.call(value);
          },
          shift: shift,
          capo: capo,
          onShift: (value) => redraw(() => shift = value),
          onCapo: (value) => redraw(() => capo = value),
          onImport: onImport ?? () {},
          pickAudio: pickAudio ?? () async => null,
          active: true,
        ),
      ),
    ),
  );
}

void main() {
  testWidgets(
    'picker requires a gesture and cancellation keeps the chart usable',
    (tester) async {
      var pickCount = 0;
      var imports = 0;
      await tester.pumpWidget(
        _studio(
          onImport: () => imports++,
          pickAudio: () async {
            pickCount++;
            return null;
          },
        ),
      );
      expect(find.text('내 코드표로 연주하기'), findsOneWidget);
      expect(pickCount, 0);
      await tester.tap(find.text('음원 연결'));
      await tester.pumpAndSettle();
      expect(pickCount, 1);
      expect(find.byTooltip('재생'), findsNothing);
      await tester.tap(find.text('코드표 열기'));
      await tester.pumpAndSettle();
      expect(imports, 1);
    },
  );

  testWidgets('never hands a URL to the local audio player', (tester) async {
    await tester.pumpWidget(
      _studio(
        chart: Chart([const Cue(0, 2000, 'G')]),
        pickAudio: () async => 'https://example.invalid/song',
      ),
    );
    await tester.tap(find.text('음원 연결'));
    await tester.pumpAndSettle();
    expect(find.textContaining('음원을 열 수 없습니다'), findsOneWidget);
    expect(find.text('G'), findsNWidgets(2));
  });

  testWidgets(
    'offset stays silent until the first cue and tapping a row moves focus',
    (tester) async {
      await tester.pumpWidget(
        _studio(
          chart: Chart([
            const Cue(5000, 6000, 'C/E'),
            const Cue(6000, 7000, 'Am7'),
          ]),
        ),
      );
      expect(find.text('—'), findsOneWidget);
      expect(find.text('C/E'), findsNWidgets(2));
      await tester.tap(find.text('00:06'));
      await tester.pumpAndSettle();
      expect(find.text('Am7'), findsNWidgets(2));
      expect(find.text('C/E'), findsOneWidget);
    },
  );

  testWidgets(
    'capo and transposition change shapes, editing changes only concert pitch',
    (tester) async {
      Chart? saved;
      await tester.pumpWidget(
        _studio(
          chart: Chart([const Cue(0, 2000, 'C/E')]),
          onEdit: (chart) => saved = chart,
        ),
      );
      await tester.tap(find.byTooltip('이조 및 카포'));
      await tester.pumpAndSettle();
      await tester.tap(find.byTooltip('카포 (프렛) 늘리기'));
      await tester.tap(find.byTooltip('이조 (반음) 줄이기'));
      await tester.pumpAndSettle();
      await tester.tap(find.text('설정 적용'));
      await tester.pumpAndSettle();
      expect(find.text('A#/D'), findsNWidgets(2));
      expect(find.textContaining('실음 C/E'), findsOneWidget);
      expect(saved, isNull);

      await tester.tap(find.byTooltip('1번 코드 수정'));
      await tester.pumpAndSettle();
      expect(
        tester.widget<EditableText>(find.byType(EditableText)).controller.text,
        'C/E',
      );
      await tester.enterText(find.byType(TextFormField), 'G???');
      await tester.tap(find.text('수정 적용'));
      await tester.pumpAndSettle();
      expect(find.text('코드 이름을 확인해 주세요.'), findsOneWidget);
      expect(saved, isNull);
      await tester.enterText(find.byType(TextFormField), ' Am7 ');
      await tester.tap(find.text('수정 적용'));
      await tester.pumpAndSettle();
      expect(saved!.cues.single.chord, 'Am7');
      expect(saved!.cues.single.endMs, 2000);
      expect(find.text('Gm7'), findsNWidgets(2));
    },
  );

  testWidgets(
    'small viewport and manual scrolling suspend follow until resumed',
    (tester) async {
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = const Size(320, 460);
      addTearDown(tester.view.resetDevicePixelRatio);
      addTearDown(tester.view.resetPhysicalSize);
      await tester.pumpWidget(
        _studio(
          chart: Chart(
            List.generate(
              100,
              (i) => Cue(i * 1000, (i + 1) * 1000, 'Cmaj7#11/E'),
            ),
          ),
        ),
      );
      expect(tester.takeException(), isNull);
      await tester.drag(find.byType(ListView), const Offset(0, -400));
      await tester.pumpAndSettle();
      expect(find.text('현재 위치'), findsOneWidget);
      await tester.tap(find.text('현재 위치'));
      await tester.pumpAndSettle();
      expect(find.text('따라가기'), findsOneWidget);
      expect(find.text('00:00'), findsOneWidget);
      tester.view.physicalSize = const Size(600, 180);
      await tester.pumpAndSettle();
      expect(tester.takeException(), isNull);
    },
  );
}
