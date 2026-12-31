import 'dart:convert';

import 'package:file_selector/file_selector.dart';
import 'package:flutter/foundation.dart';
import 'package:material_ui/material_ui.dart';
import 'package:path_provider/path_provider.dart';

import 'chart.dart';
import 'chart_page.dart';
import 'practice.dart';
import 'session.dart';

const accent = Color(0xff47e1b1);
const surface = Color(0xff14222c);

void main() =>
    runApp(ToneMatchApp(store: SessionStore(getApplicationSupportDirectory)));

class ToneMatchApp extends StatelessWidget {
  const ToneMatchApp({super.key, required this.store});

  final SessionStore store;

  @override
  Widget build(BuildContext context) {
    final scheme =
        ColorScheme.fromSeed(
          seedColor: accent,
          brightness: Brightness.dark,
        ).copyWith(
          primary: accent,
          onPrimary: const Color(0xff04271e),
          surface: surface,
          surfaceContainer: const Color(0xff1b303c),
          onSurface: const Color(0xfff1f6f9),
          onSurfaceVariant: const Color(0xffb7cbd4),
        );
    return MaterialApp(
      title: 'ToneMatch TMP',
      debugShowCheckedModeBanner: false,
      locale: const Locale('ko'),
      supportedLocales: const [Locale('ko')],
      localizationsDelegates: GlobalMaterialLocalizations.delegates,
      theme: ThemeData(
        colorScheme: scheme,
        scaffoldBackgroundColor: const Color(0xff0d171e),
        appBarTheme: const AppBarTheme(
          backgroundColor: Color(0xff0d171e),
          surfaceTintColor: Colors.transparent,
        ),
        inputDecorationTheme: const InputDecorationTheme(
          border: OutlineInputBorder(),
        ),
        navigationBarTheme: const NavigationBarThemeData(
          backgroundColor: surface,
          indicatorColor: Color(0xff235746),
          height: 68,
        ),
        snackBarTheme: const SnackBarThemeData(
          behavior: SnackBarBehavior.floating,
        ),
      ),
      home: Studio(store: store),
    );
  }
}

enum SaveState { idle, writing, saved, failed }

class Studio extends StatefulWidget {
  const Studio({super.key, required this.store});
  final SessionStore store;
  @override
  State<Studio> createState() => _StudioState();
}

class _StudioState extends State<Studio> {
  int tab = 0;
  Session? session;
  SaveState status = SaveState.idle;
  bool busy = false;

  @override
  void initState() {
    super.initState();
    _restore();
  }

  void _message(String text) {
    if (!mounted) return;
    ScaffoldMessenger.of(context)
      ..hideCurrentSnackBar()
      ..showSnackBar(SnackBar(content: Text(text)));
  }

  Future<void> _restore() async {
    try {
      final saved = await widget.store.load();
      if (mounted) setState(() => session = saved);
    } catch (_) {
      if (!mounted) return;
      setState(() => session = const Session());
      _message('기록을 복원하지 못했습니다. 원본 JSON을 다시 열어 주세요.');
    }
  }

  Future<void> _save(Session next) async {
    setState(() {
      session = next;
      status = SaveState.writing;
    });
    try {
      await widget.store.save(next);
      if (mounted && identical(session, next)) {
        setState(() => status = SaveState.saved);
      }
    } catch (_) {
      if (mounted && identical(session, next)) {
        setState(() => status = SaveState.failed);
        _message('기기에 저장하지 못했습니다. 저장 공간을 확인하고 다시 시도해 주세요.');
      }
    }
  }

  Future<String?> _pickAudio() async {
    final file = await openFile(
      acceptedTypeGroups: const [
        XTypeGroup(
          label: '음원',
          mimeTypes: ['audio/*'],
          uniformTypeIdentifiers: ['public.audio'],
        ),
      ],
    );
    return file?.path;
  }

  Future<void> _import() async {
    if (busy) return;
    setState(() => busy = true);
    try {
      final file = await openFile(
        acceptedTypeGroups: const [
          XTypeGroup(
            label: 'TMP 코드표',
            extensions: ['json'],
            mimeTypes: ['application/json', 'text/plain'],
            uniformTypeIdentifiers: ['public.json', 'public.plain-text'],
          ),
        ],
      );
      if (file == null || !mounted) return;
      if (await file.length() > maxReportBytes) {
        throw const FormatException('8 MB 이하의 TMP 분석 JSON을 선택해 주세요.');
      }
      final bytes = await file.readAsBytes();
      if (!mounted) return;
      final chart = await compute(_decodeChart, bytes);
      if (!mounted) return;
      if (session!.chart != null) {
        final replace = await showDialog<bool>(
          context: context,
          builder: (context) => AlertDialog(
            title: const Text('현재 코드표를 바꿀까요?'),
            content: Text(
              '새 코드표에 ${chart.cues.length}개 구간이 있습니다. 기존 코드표에 저장한 수정과 카포·이조 설정은 사라집니다. 원본 파일은 그대로 남습니다.',
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(context, false),
                child: const Text('취소'),
              ),
              FilledButton(
                onPressed: () => Navigator.pop(context, true),
                child: const Text('바꾸기'),
              ),
            ],
          ),
        );
        if (replace != true || !mounted) return;
      }
      await _save(session!.update(chart: chart, capo: 0, shift: 0));
    } on FormatException catch (e) {
      _message(
        e.source == null && e.message.length < 100
            ? e.message
            : 'TMP에서 저장한 JSON 파일을 확인해 주세요.',
      );
    } catch (_) {
      _message('파일을 열지 못했습니다. 기기에 저장한 TMP 분석 JSON을 선택해 주세요.');
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  void _help() {
    showModalBottomSheet<void>(
      context: context,
      showDragHandle: true,
      isScrollControlled: true,
      useSafeArea: true,
      builder: (context) => SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(22, 0, 22, 22),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                '휴대폰으로 연습하기',
                style: Theme.of(context).textTheme.headlineSmall,
              ),
              const SizedBox(height: 16),
              const Text(
                '1   컴퓨터에서 TMP 코드 분석을 마치고 JSON 저장을 누르세요. 원본 음원과 JSON을 휴대폰 파일 앱으로 옮겨 주세요.',
              ),
              const SizedBox(height: 14),
              const Text(
                '2   코드표에서 JSON과 같은 원본 음원을 여세요. 재생하면 현재 위치를 따라갑니다. 이조와 카포는 표시만 바꿉니다.',
              ),
              const SizedBox(height: 14),
              const Text(
                '3   블록 연습은 파일 없이도 쓸 수 있습니다. 한 마디씩 코드를 고르고 박자와 속도를 정하세요.',
              ),
              const SizedBox(height: 14),
              const Text(
                '마지막 코드표와 연습 설정은 기기에 자동 저장됩니다. 앱을 다시 열면 음원을 다시 선택해 주세요. 데스크톱의 AI 분석과 악기 분리는 모바일에 포함되지 않습니다.',
              ),
              const SizedBox(height: 12),
              TextButton(
                onPressed: () => showLicensePage(
                  context: context,
                  applicationName: 'ToneMatch TMP',
                  applicationVersion: '0.1.27 (1)',
                ),
                child: const Text('오픈소스 라이선스'),
              ),
            ],
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final state = session;
    if (state == null) {
      return const Scaffold(body: Center(child: CircularProgressIndicator()));
    }
    return Scaffold(
      appBar: AppBar(
        leading: Padding(
          padding: const EdgeInsets.all(10),
          child: ClipRRect(
            borderRadius: BorderRadius.circular(9),
            child: Image.asset('assets/mark.png'),
          ),
        ),
        titleSpacing: 0,
        centerTitle: false,
        title: const Text(
          'ToneMatch TMP',
          style: TextStyle(
            fontSize: 18,
            fontWeight: FontWeight.w700,
            letterSpacing: -0.5,
          ),
        ),
        actions: [
          if (status == SaveState.failed)
            IconButton(
              tooltip: '저장 재시도',
              icon: const Icon(Icons.save_outlined),
              onPressed: () => _save(state),
            )
          else if (status != SaveState.idle)
            Tooltip(
              message: status == SaveState.saved ? '기기에 저장됨' : '기기에 저장 중',
              child: Icon(
                status == SaveState.saved
                    ? Icons.check_circle_outline
                    : Icons.more_horiz,
                size: 18,
                color: accent,
              ),
            ),
          IconButton(
            onPressed: _help,
            tooltip: '사용 방법',
            icon: const Icon(Icons.help_outline_rounded),
          ),
        ],
        bottom: busy
            ? const PreferredSize(
                preferredSize: Size.fromHeight(2),
                child: LinearProgressIndicator(),
              )
            : null,
      ),
      body: SafeArea(
        top: false,
        bottom: false,
        child: AbsorbPointer(
          absorbing: busy,
          child: IndexedStack(
            index: tab,
            sizing: StackFit.expand,
            children: [
              ChartPage(
                chart: state.chart,
                onEdit: (chart) => _save(session!.update(chart: chart)),
                capo: state.capo,
                shift: state.shift,
                onCapo: (value) => _save(session!.update(capo: value)),
                onShift: (value) => _save(session!.update(shift: value)),
                onImport: _import,
                pickAudio: _pickAudio,
                active: tab == 0,
              ),
              PracticePage(
                initial: state.practice,
                onSave: (p) => _save(session!.update(practice: p)),
                active: tab == 1,
              ),
            ],
          ),
        ),
      ),
      bottomNavigationBar: NavigationBar(
        selectedIndex: tab,
        onDestinationSelected: busy
            ? null
            : (value) => setState(() => tab = value),
        destinations: const [
          NavigationDestination(
            icon: Icon(Icons.view_agenda_outlined),
            selectedIcon: Icon(Icons.view_agenda),
            label: '코드표',
          ),
          NavigationDestination(
            icon: Icon(Icons.grid_view_outlined),
            selectedIcon: Icon(Icons.grid_view_rounded),
            label: '블록 연습',
          ),
        ],
      ),
    );
  }
}

Chart _decodeChart(Uint8List bytes) {
  if (bytes.length > maxReportBytes) throw const FormatException('파일이 너무 큽니다.');
  return Chart.parse(utf8.decode(bytes));
}
