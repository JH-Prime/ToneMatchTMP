import 'dart:async';
import 'dart:io';

import 'package:flutter/foundation.dart';
import 'package:material_ui/material_ui.dart';
import 'package:just_audio/just_audio.dart';
import 'package:path_provider/path_provider.dart';

import 'rhythm.dart';

class PracticePage extends StatefulWidget {
  const PracticePage({
    super.key,
    required this.initial,
    required this.onSave,
    required this.active,
  });

  final Map<String, dynamic>? initial;
  final ValueChanged<Map<String, dynamic>> onSave;
  final bool active;

  @override
  State<PracticePage> createState() => _PracticePageState();
}

// A cancelled render must never start a player or dispose a newer run.
class _Playback {
  AudioPlayer? player;
  Future<void>? _closing;

  Future<void> close() => _closing ??= _dispose();

  Future<void> _dispose() async {
    try {
      await player?.dispose();
    } catch (_) {
      // The platform may have already released the player on interruption.
    }
  }
}

class _PracticePageState extends State<PracticePage>
    with WidgetsBindingObserver {
  late PracticeLoop _loop;
  _Playback? _run;
  int _slot = -1;
  String? _message;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    final saved = widget.initial;
    try {
      _loop = saved == null ? PracticeLoop() : PracticeLoop.fromJson(saved);
    } on FormatException {
      _loop = PracticeLoop();
      _message = '저장된 연습을 읽을 수 없습니다. 블록을 새로 만들면 교체됩니다.';
    }
  }

  @override
  void didUpdateWidget(PracticePage oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (!widget.active) _stop();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state != AppLifecycleState.resumed) _stop();
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    unawaited(_run?.close());
    _run = null;
    super.dispose();
  }

  void _stop({bool error = false}) {
    final run = _run;
    if (run == null) return;
    setState(() {
      _run = null;
      _slot = -1;
      if (error) _message = '반주를 재생할 수 없습니다. 저장 공간과 오디오 연결을 확인해 주세요.';
    });
    unawaited(run.close());
  }

  Future<void> _play() async {
    if (!widget.active || _run != null || _loop.bars.isEmpty) return;
    final run = _Playback();
    setState(() {
      _run = run;
      _message = null;
    });
    Directory? directory;
    StreamSubscription<int>? positions;
    StreamSubscription<PlayerException>? errors;
    try {
      final bytes = await compute(renderLoop, _loop);
      if (run != _run) return;
      final cache = await getTemporaryDirectory();
      if (run != _run) return;
      directory = await cache.createTemp('tmp-practice-');
      final file = File('${directory.path}/loop.wav');
      await file.writeAsBytes(bytes, flush: true);
      if (run != _run) return;
      final player = run.player = AudioPlayer();
      errors = player.errorStream.listen((_) {
        if (run == _run) _stop(error: true);
      });
      await player.setFilePath(file.path);
      if (run != _run) return;
      await player.setLoopMode(LoopMode.one);
      if (run != _run) return;
      positions = player
          .createPositionStream(
            minPeriod: const Duration(milliseconds: 30),
            maxPeriod: const Duration(milliseconds: 35),
          )
          .map(_loop.slotAt)
          .distinct()
          .listen((slot) {
            if (run == _run) setState(() => _slot = slot);
          });
      await player.play();
    } catch (_) {
      if (run == _run) _stop(error: true);
    } finally {
      if (run == _run) _stop();
      await positions?.cancel();
      await errors?.cancel();
      await run.close();
      try {
        await directory?.delete(recursive: true);
      } on FileSystemException {
        // The OS owns the temporary directory and may already have removed it.
      }
    }
  }

  void _save(PracticeLoop value) {
    setState(() {
      _loop = value;
      _message = null;
    });
    widget.onSave(_loop.toJson());
  }

  Future<void> _edit(int index) async {
    final add = index == _loop.bars.length;
    final (root, quality) = add ? ('C', '') : _loop.chordAt(index);
    final value = await showModalBottomSheet<String>(
      context: context,
      isScrollControlled: true,
      useSafeArea: true,
      showDragHandle: true,
      builder: (_) =>
          _ChordEditor(index: index, add: add, root: root, quality: quality),
    );
    if (!mounted || value == null) return;
    final bars = List.of(_loop.bars);
    if (add) {
      bars.add(value);
    } else if (value.isEmpty) {
      bars.removeAt(index);
    } else {
      bars[index] = value;
    }
    _save(_loop.copyWith(bars: bars));
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final accent = theme.colorScheme.primary;
    final idle = _run == null;
    final bars = _loop.bars;
    final meter = _loop.meter;
    final current = _slot < 0 ? -1 : _slot ~/ _loop.slotsPerBar;
    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 24),
      children: [
        Wrap(
          alignment: WrapAlignment.spaceBetween,
          crossAxisAlignment: WrapCrossAlignment.center,
          spacing: 12,
          children: [
            Text('반복 연습', style: theme.textTheme.titleLarge),
            FilledButton.icon(
              icon: Icon(idle ? Icons.play_arrow_rounded : Icons.stop_rounded),
              label: Text(idle ? '반주 시작' : '정지'),
              onPressed: bars.isEmpty
                  ? null
                  : idle
                  ? _play
                  : () => _stop(),
            ),
          ],
        ),
        if (_message != null)
          Text(_message!, style: TextStyle(color: theme.colorScheme.error)),
        const SizedBox(height: 14),
        DecoratedBox(
          decoration: BoxDecoration(
            color: const Color(0xff14222c),
            border: Border.all(color: const Color(0xff2e424f)),
            borderRadius: BorderRadius.circular(20),
          ),
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Wrap(
                  spacing: 8,
                  alignment: WrapAlignment.spaceBetween,
                  children: [
                    Text(
                      '${_loop.bpm} BPM',
                      style: theme.textTheme.titleMedium?.copyWith(
                        color: accent,
                      ),
                    ),
                    Text(meter == '6/8' ? '점4분음표 기준' : '4분음표 기준'),
                  ],
                ),
                Row(
                  children: [
                    IconButton(
                      tooltip: '1 BPM 낮추기',
                      onPressed: idle && _loop.bpm > 40
                          ? () => _save(_loop.copyWith(bpm: _loop.bpm - 1))
                          : null,
                      icon: const Icon(Icons.remove),
                    ),
                    Expanded(
                      child: Slider(
                        value: _loop.bpm.toDouble(),
                        min: 40,
                        max: 240,
                        onChanged: idle
                            ? (v) => setState(
                                () => _loop = _loop.copyWith(bpm: v.round()),
                              )
                            : null,
                        onChangeEnd: idle
                            ? (v) => _save(_loop.copyWith(bpm: v.round()))
                            : null,
                      ),
                    ),
                    IconButton(
                      tooltip: '1 BPM 높이기',
                      onPressed: idle && _loop.bpm < 240
                          ? () => _save(_loop.copyWith(bpm: _loop.bpm + 1))
                          : null,
                      icon: const Icon(Icons.add),
                    ),
                  ],
                ),
                SegmentedButton<String>(
                  showSelectedIcon: false,
                  segments: [
                    for (final label in PracticeLoop.meters)
                      ButtonSegment(value: label, label: Text(label)),
                  ],
                  selected: {meter},
                  onSelectionChanged: idle
                      ? (values) => _save(_loop.copyWith(meter: values.single))
                      : null,
                ),
                const SizedBox(height: 14),
                Row(
                  children: [
                    for (var i = 0; i < _loop.slotsPerBar; i++)
                      Expanded(
                        child: Container(
                          height: 8,
                          margin: EdgeInsets.only(
                            left: i == 3 && meter == '6/8' ? 10 : 2,
                            right: 2,
                          ),
                          decoration: BoxDecoration(
                            color: _slot >= 0 && _slot % _loop.slotsPerBar == i
                                ? accent
                                : const Color(0xff354855),
                            borderRadius: BorderRadius.circular(4),
                          ),
                        ),
                      ),
                  ],
                ),
                if (!idle) ...[
                  const SizedBox(height: 10),
                  Text(
                    current < 0
                        ? '반주를 준비하고 있습니다…'
                        : '${current + 1}마디   ${bars[current]}',
                    style: theme.textTheme.titleMedium,
                    textAlign: TextAlign.center,
                  ),
                ],
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),
        Text(
          bars.isEmpty
              ? '＋를 눌러 첫 마디의 코드를 고르세요.'
              : idle
              ? '한 칸은 한 마디입니다. 눌러서 수정하거나 삭제하세요.'
              : '멈추면 박자와 코드를 바꿀 수 있어요.',
        ),
        const SizedBox(height: 12),
        LayoutBuilder(
          builder: (_, box) {
            final columns = ((box.maxWidth + 8) / 80).floor().clamp(2, 6);
            final size = (box.maxWidth + 8) / columns - 8;
            return Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                for (
                  int i = 0;
                  i <
                      bars.length +
                          (bars.length < PracticeLoop.maxBars ? 1 : 0);
                  i++
                )
                  SizedBox.square(
                    dimension: size,
                    child: Semantics(
                      label: i == bars.length
                          ? '마디 추가'
                          : '${i + 1}마디 ${bars[i]} 수정',
                      selected: i == current,
                      child: Material(
                        color: i == current ? accent : const Color(0xff14222c),
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(14),
                          side: BorderSide(
                            color: i >= bars.length || i == current
                                ? accent
                                : const Color(0xff405565),
                          ),
                        ),
                        clipBehavior: Clip.antiAlias,
                        child: InkWell(
                          onTap: idle ? () => _edit(i) : null,
                          child: i >= bars.length
                              ? Icon(Icons.add_rounded, color: accent, size: 32)
                              : Padding(
                                  padding: const EdgeInsets.all(8),
                                  child: FittedBox(
                                    fit: BoxFit.scaleDown,
                                    child: Column(
                                      children: [
                                        Text(
                                          '${i + 1}',
                                          style: TextStyle(
                                            color: i == current
                                                ? Colors.black87
                                                : Colors.white60,
                                            fontSize: 12,
                                          ),
                                        ),
                                        Text(
                                          bars[i],
                                          style: TextStyle(
                                            color: i == current
                                                ? Colors.black
                                                : Colors.white,
                                            fontWeight: FontWeight.bold,
                                            fontSize: 22,
                                          ),
                                        ),
                                      ],
                                    ),
                                  ),
                                ),
                        ),
                      ),
                    ),
                  ),
              ],
            );
          },
        ),
        const SizedBox(height: 12),
        Text(
          '${bars.length} / ${PracticeLoop.maxBars}마디',
          style: theme.textTheme.bodySmall,
        ),
      ],
    );
  }
}

class _ChordEditor extends StatefulWidget {
  const _ChordEditor({
    required this.index,
    required this.add,
    required this.root,
    required this.quality,
  });
  final int index;
  final bool add;
  final String root;
  final String quality;

  @override
  State<_ChordEditor> createState() => _ChordEditorState();
}

class _ChordEditorState extends State<_ChordEditor> {
  late String _root = widget.root;
  late String _quality = widget.quality;

  static const _labels = {'': '메이저', 'm': '마이너', 'dim': '디미니쉬', 'aug': '어그먼트'};

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return SafeArea(
      top: false,
      child: Padding(
        padding: const EdgeInsets.fromLTRB(18, 0, 18, 12),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              '${widget.index + 1}마디  ·  $_root$_quality',
              style: theme.textTheme.headlineSmall,
            ),
            Flexible(
              child: SingleChildScrollView(
                padding: const EdgeInsets.symmetric(vertical: 12),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('근음', style: theme.textTheme.titleSmall),
                    Wrap(
                      spacing: 6,
                      children: [
                        for (final root in roots)
                          ChoiceChip(
                            showCheckmark: false,
                            label: Text(root),
                            selected: _root == root,
                            onSelected: (_) => setState(() => _root = root),
                          ),
                      ],
                    ),
                    const SizedBox(height: 12),
                    Text('코드 종류', style: theme.textTheme.titleSmall),
                    Wrap(
                      spacing: 6,
                      children: [
                        for (final quality in qualities.keys)
                          ChoiceChip(
                            showCheckmark: false,
                            label: Text(_labels[quality] ?? quality),
                            selected: _quality == quality,
                            onSelected: (_) =>
                                setState(() => _quality = quality),
                          ),
                      ],
                    ),
                  ],
                ),
              ),
            ),
            Row(
              children: [
                if (!widget.add)
                  IconButton(
                    tooltip: '마디 삭제',
                    onPressed: () => Navigator.pop(context, ''),
                    icon: Icon(
                      Icons.delete_outline,
                      color: theme.colorScheme.error,
                    ),
                  ),
                Expanded(
                  child: FilledButton(
                    onPressed: () => Navigator.pop(context, _root + _quality),
                    child: Text(widget.add ? '마디 추가' : '코드 변경'),
                  ),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
