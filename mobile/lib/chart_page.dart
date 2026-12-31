import 'dart:async';

import 'package:just_audio/just_audio.dart';
import 'package:material_ui/material_ui.dart';

import 'chart.dart';

/// Desktop timestamps stay in concert pitch. Neither display control changes
/// the recording or the values written back to the chart.
class ChartPage extends StatefulWidget {
  const ChartPage({
    super.key,
    required this.chart,
    required this.onEdit,
    required this.capo,
    required this.shift,
    required this.onCapo,
    required this.onShift,
    required this.onImport,
    required this.pickAudio,
    required this.active,
  });

  final Chart? chart;
  final ValueChanged<Chart> onEdit;
  final int capo;
  final int shift;
  final ValueChanged<int> onCapo;
  final ValueChanged<int> onShift;
  final VoidCallback onImport;
  final Future<String?> Function() pickAudio;
  final bool active;

  @override
  State<ChartPage> createState() => _ChartPageState();
}

class _ChartPageState extends State<ChartPage> with WidgetsBindingObserver {
  final _scroll = ScrollController();
  final _position = ValueNotifier<int>(0);
  final _listeners = <StreamSubscription<dynamic>>[];
  AudioPlayer? _player;
  int _duration = 0;
  int _current = -1;
  bool _playing = false;
  bool _allowPlayback = false;
  bool _opening = false;
  bool _seeking = false;
  bool _follow = true;
  bool _scrubbing = false;
  Chart? _pendingEdit;
  int _playRequest = 0;
  double _rowHeight = 74;

  List<Cue> get _cues => widget.chart?.cues ?? const [];
  int get _offset => widget.shift - widget.capo;
  String _shape(int index) => transposeChord(_cues[index].chord, _offset);

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _current = widget.chart?.indexAt(0) ?? -1;
  }

  @override
  void didUpdateWidget(ChartPage oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (!widget.active && oldWidget.active) unawaited(_pause());
    if (widget.chart != oldWidget.chart) {
      if (_pendingEdit != widget.chart) {
        _follow = true;
        if (_player == null) _position.value = 0;
        WidgetsBinding.instance.addPostFrameCallback((_) {
          if (mounted) _checkLength();
        });
      }
      _pendingEdit = null;
      _current = widget.chart?.indexAt(_position.value) ?? -1;
      _reveal();
    } else if (widget.active && !oldWidget.active) {
      _reveal();
    }
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state != AppLifecycleState.resumed) unawaited(_pause());
  }

  void _detach() {
    _playRequest++;
    _allowPlayback = false;
    _scrubbing = false;
    for (final subscription in _listeners) {
      unawaited(subscription.cancel());
    }
    _listeners.clear();
    final previous = _player;
    _player = null;
    if (previous != null) unawaited(previous.dispose());
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _detach();
    _position.dispose();
    _scroll.dispose();
    super.dispose();
  }

  void _notice(String message) {
    if (!mounted || !widget.active) return;
    ScaffoldMessenger.of(context)
      ..hideCurrentSnackBar()
      ..showSnackBar(SnackBar(content: Text(message)));
  }

  void _audioError(AudioPlayer player) {
    if (!mounted || _player != player) return;
    _detach();
    setState(() {
      _duration = 0;
      _playing = false;
    });
    _notice('재생할 수 없습니다. 휴대폰에 저장한 음원을 다시 선택해 주세요.');
  }

  Future<void> _pause() async {
    _playRequest++;
    _allowPlayback = false;
    final player = _player;
    if (player == null) return;
    try {
      await player.pause().timeout(const Duration(seconds: 5));
    } catch (_) {
      _audioError(player);
    }
  }

  Future<void> _chooseAudio() async {
    if (_opening || _seeking) return;
    setState(() => _opening = true);
    AudioPlayer? candidate;
    try {
      await _pause();
      if (!mounted || !widget.active) return;
      final path = await widget.pickAudio();
      if (!mounted || !widget.active || path == null) return;
      if (!path.startsWith('/')) throw const FormatException();
      final player = AudioPlayer();
      candidate = player;
      final duration = await player
          .setFilePath(path)
          .timeout(const Duration(seconds: 30));
      if (!mounted || !widget.active) return;
      if (duration == null || duration.inMilliseconds <= 0) {
        throw const FormatException();
      }
      // Do not discard the previous selection until the new file has loaded.
      _detach();
      _player = player;
      candidate = null;
      _duration = duration.inMilliseconds;
      _follow = true;
      _playing = false;
      _move(0);
      _reveal();
      const tick = Duration(milliseconds: 60);
      _listeners.add(
        player.createPositionStream(minPeriod: tick, maxPeriod: tick).listen((
          value,
        ) {
          if (_player == player && !_seeking && !_scrubbing) {
            _move(value.inMilliseconds);
          }
        }),
      );
      _listeners.add(
        player.playerStateStream.listen((state) {
          if (_player != player) return;
          // The audio session may request an automatic resume after a call.
          if (state.playing && (!_allowPlayback || !widget.active)) {
            unawaited(_pause());
            return;
          }
          final completed = state.processingState == ProcessingState.completed;
          final playing = state.playing && !completed;
          if (_playing != playing) setState(() => _playing = playing);
          if (completed && !_seeking && !_scrubbing) {
            _move(_duration);
            if (state.playing) unawaited(_pause());
          }
        }),
      );
      _listeners.add(player.errorStream.listen((_) => _audioError(player)));
      _checkLength();
    } catch (_) {
      _notice('음원을 열 수 없습니다. 이 기기에서 재생할 수 있는 파일을 선택해 주세요.');
    } finally {
      if (candidate != null) unawaited(candidate.dispose());
      if (mounted) setState(() => _opening = false);
    }
  }

  void _checkLength() {
    if (_player != null &&
        _cues.isNotEmpty &&
        _cues.last.endMs > _duration + 1000) {
      _notice('코드표가 음원보다 깁니다. 음원 끝까지 재생할 수 있습니다.');
    }
  }

  Future<void> _toggle() async {
    final player = _player;
    if (player == null || _seeking || _opening) return;
    if (player.playing) {
      await _pause();
      return;
    }
    final request = ++_playRequest;
    if (_position.value >= _duration) await _seek(0);
    if (!mounted ||
        !widget.active ||
        _player != player ||
        request != _playRequest) {
      return;
    }
    try {
      _allowPlayback = true;
      await player.play();
    } catch (_) {
      _audioError(player);
    }
  }

  Future<void> _seek(int milliseconds) async {
    if (_seeking || _opening) return;
    if (!_follow) setState(() => _follow = true);
    final player = _player;
    if (player == null) {
      _move(milliseconds);
      _reveal();
      return;
    }
    if (milliseconds > _duration) {
      _notice('이 구간은 음원 끝을 지납니다.');
      return;
    }
    setState(() => _seeking = true);
    try {
      await player
          .seek(Duration(milliseconds: milliseconds))
          .timeout(const Duration(seconds: 8));
      if (_player == player) {
        _move(milliseconds);
        _reveal();
      }
    } catch (_) {
      _audioError(player);
    } finally {
      if (mounted) setState(() => _seeking = false);
    }
  }

  void _move(int milliseconds) {
    _position.value = milliseconds;
    final index = widget.chart?.indexAt(milliseconds) ?? -1;
    if (index == _current && (index != -1 || !_seeking)) return;
    setState(() => _current = index);
    _reveal();
  }

  void _reveal() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted || !widget.active || !_follow || !_scroll.hasClients) return;
      final view = _scroll.position;
      final y = _current * _rowHeight;
      if (_current < 0) {
        final next = _cues.indexWhere((cue) => cue.startMs > _position.value);
        if (next >= 0) {
          _scroll.jumpTo((next * _rowHeight).clamp(0.0, view.maxScrollExtent));
        }
        return;
      }
      if (y >= view.pixels &&
          y + _rowHeight <= view.pixels + view.viewportDimension) {
        return;
      }
      final target = y - (view.viewportDimension - _rowHeight) * .35;
      _scroll.jumpTo(target.clamp(0.0, view.maxScrollExtent));
    });
  }

  Future<void> _edit(int index) async {
    final chart = widget.chart!;
    await _pause();
    if (!mounted || !widget.active || widget.chart != chart) return;
    var draft = chart.cues[index].chord;
    final form = GlobalKey<FormState>();
    final result = await showModalBottomSheet<String>(
      context: context,
      isScrollControlled: true,
      useSafeArea: true,
      showDragHandle: true,
      builder: (context) {
        void submit() {
          if (form.currentState!.validate()) {
            Navigator.pop(context, draft.trim());
          }
        }

        return SingleChildScrollView(
          padding: EdgeInsets.fromLTRB(
            20,
            4,
            20,
            MediaQuery.viewInsetsOf(context).bottom + 28,
          ),
          child: Form(
            key: form,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text('실음 코드 수정', style: Theme.of(context).textTheme.titleLarge),
                const SizedBox(height: 16),
                TextFormField(
                  autofocus: true,
                  initialValue: draft,
                  autocorrect: false,
                  enableSuggestions: false,
                  decoration: const InputDecoration(
                    labelText: '이조·카포 적용 전 코드',
                    hintText: 'C, Am7, G/B',
                    border: OutlineInputBorder(),
                  ),
                  validator: (value) => validChord(value?.trim() ?? '')
                      ? null
                      : '코드 이름을 확인해 주세요.',
                  onChanged: (value) => draft = value,
                  onFieldSubmitted: (_) => submit(),
                ),
                const SizedBox(height: 16),
                FilledButton(onPressed: submit, child: const Text('수정 적용')),
              ],
            ),
          ),
        );
      },
    );
    if (mounted && result != null && widget.chart == chart) {
      final edited = chart.edit(index, result);
      _pendingEdit = edited;
      widget.onEdit(edited);
    }
  }

  void _settings() {
    var shift = widget.shift;
    var capo = widget.capo;
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      useSafeArea: true,
      showDragHandle: true,
      builder: (sheet) => StatefulBuilder(
        builder: (context, redraw) {
          Widget counter(
            String name,
            int value,
            int min,
            int max,
            ValueChanged<int> change,
          ) {
            return Row(
              children: [
                Expanded(child: Text(name)),
                IconButton(
                  tooltip: '$name 줄이기',
                  onPressed: value > min
                      ? () => redraw(() => change(value - 1))
                      : null,
                  icon: const Icon(Icons.remove),
                ),
                SizedBox(
                  width: 46,
                  child: Text('$value', textAlign: TextAlign.center),
                ),
                IconButton(
                  tooltip: '$name 늘리기',
                  onPressed: value < max
                      ? () => redraw(() => change(value + 1))
                      : null,
                  icon: const Icon(Icons.add),
                ),
              ],
            );
          }

          return SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(20, 4, 20, 28),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text('연주 코드 설정', style: Theme.of(context).textTheme.titleLarge),
                const SizedBox(height: 8),
                const Text('코드표의 표시만 바뀝니다. 음원은 원래 높이로 재생됩니다.'),
                const SizedBox(height: 12),
                counter('이조 (반음)', shift, -12, 12, (v) => shift = v),
                counter('카포 (프렛)', capo, 0, 12, (v) => capo = v),
                const SizedBox(height: 12),
                FilledButton(
                  onPressed: () {
                    if (shift != widget.shift) widget.onShift(shift);
                    if (capo != widget.capo) widget.onCapo(capo);
                    Navigator.pop(sheet);
                  },
                  child: const Text('설정 적용'),
                ),
              ],
            ),
          );
        },
      ),
    );
  }

  Widget _tools() {
    final busy = _opening || _seeking;
    Widget action(String name, IconData icon, VoidCallback callback) {
      return Expanded(
        child: FilledButton.tonal(
          onPressed: busy ? null : callback,
          style: FilledButton.styleFrom(
            padding: const EdgeInsets.symmetric(horizontal: 6),
          ),
          child: FittedBox(
            fit: BoxFit.scaleDown,
            child: Row(
              children: [
                Icon(icon, size: 18),
                const SizedBox(width: 6),
                Text(name),
              ],
            ),
          ),
        ),
      );
    }

    return Row(
      children: [
        action('코드표 열기', Icons.folder_open_rounded, () async {
          await _pause();
          if (mounted && widget.active) widget.onImport();
        }),
        const SizedBox(width: 8),
        action(
          _opening
              ? '준비 중…'
              : _player == null
              ? '음원 연결'
              : '음원 변경',
          Icons.audio_file_outlined,
          _chooseAudio,
        ),
        if (_cues.isNotEmpty)
          IconButton(
            tooltip: '이조 및 카포',
            onPressed: _settings,
            icon: const Icon(Icons.tune_rounded),
          ),
      ],
    );
  }

  Widget _transport() {
    return ValueListenableBuilder<int>(
      valueListenable: _position,
      builder: (context, position, _) => Row(
        children: [
          IconButton.filled(
            tooltip: _playing ? '일시 정지' : '재생',
            icon: Icon(
              _playing ? Icons.pause_rounded : Icons.play_arrow_rounded,
            ),
            onPressed: _seeking || _opening ? null : _toggle,
          ),
          const SizedBox(width: 6),
          Text(_time(position), style: Theme.of(context).textTheme.labelSmall),
          Expanded(
            child: Slider(
              value: position.clamp(0, _duration).toDouble(),
              max: _duration.toDouble(),
              onChangeStart: (_) => _scrubbing = true,
              onChanged: _seeking || _opening
                  ? null
                  : (v) => _position.value = v.round(),
              onChangeEnd: (v) {
                _scrubbing = false;
                unawaited(_seek(v.round()));
              },
            ),
          ),
          Text(_time(_duration), style: Theme.of(context).textTheme.labelSmall),
        ],
      ),
    );
  }

  Widget _hero() {
    final next = _current == -1
        ? _cues.indexWhere((cue) => cue.startMs > _position.value)
        : _current + 1;
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
      decoration: BoxDecoration(
        color: const Color(0xff143632),
        borderRadius: BorderRadius.circular(18),
      ),
      child: Row(
        children: [
          Expanded(flex: 3, child: _chordLabel('현재 코드', _current, 32)),
          const Icon(Icons.chevron_right_rounded, color: Color(0xff77a59d)),
          const SizedBox(width: 12),
          Expanded(flex: 2, child: _chordLabel('다음', next, 23)),
        ],
      ),
    );
  }

  Widget _chordLabel(String label, int index, double size) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          label,
          style: const TextStyle(fontSize: 12, color: Color(0xffb8d2ce)),
        ),
        FittedBox(
          fit: BoxFit.scaleDown,
          child: Text(
            index < 0 || index >= _cues.length ? '—' : _shape(index),
            style: TextStyle(
              color: const Color(0xff66edc2),
              fontWeight: FontWeight.w700,
              fontSize: size,
            ),
          ),
        ),
      ],
    );
  }

  Widget _chartBar() {
    final shift = widget.shift > 0 ? '+${widget.shift}' : '${widget.shift}';
    return Row(
      children: [
        Expanded(
          child: FittedBox(
            fit: BoxFit.scaleDown,
            alignment: Alignment.centerLeft,
            child: Text(
              '${_cues.length}구간   ·   이조 $shift   ·   카포 ${widget.capo}',
            ),
          ),
        ),
        TextButton.icon(
          icon: Icon(_follow ? Icons.gps_fixed : Icons.gps_not_fixed, size: 16),
          label: Text(_follow ? '따라가기' : '현재 위치'),
          onPressed: () {
            setState(() => _follow = !_follow);
            if (_follow) _reveal();
          },
        ),
      ],
    );
  }

  Widget _chart() {
    return NotificationListener<ScrollStartNotification>(
      onNotification: (event) {
        if (event.dragDetails != null && _follow) {
          setState(() => _follow = false);
        }
        return false;
      },
      child: ListView.builder(
        controller: _scroll,
        itemCount: _cues.length,
        itemExtent: _rowHeight,
        itemBuilder: (context, index) {
          final cue = _cues[index];
          final selected = index == _current;
          return Padding(
            padding: const EdgeInsets.only(bottom: 6),
            child: Material(
              color: selected
                  ? const Color(0xff17463f)
                  : const Color(0xff14222c),
              borderRadius: BorderRadius.circular(14),
              clipBehavior: Clip.antiAlias,
              child: InkWell(
                onTap: () => _seek(cue.startMs),
                child: Row(
                  children: [
                    Container(
                      width: 4,
                      color: selected ? const Color(0xff47e1b1) : null,
                    ),
                    const SizedBox(width: 12),
                    Text(
                      _time(cue.startMs),
                      style: Theme.of(context).textTheme.labelMedium,
                    ),
                    const SizedBox(width: 16),
                    Expanded(
                      child: FittedBox(
                        fit: BoxFit.scaleDown,
                        alignment: Alignment.centerLeft,
                        child: Row(
                          children: [
                            Text(
                              _shape(index),
                              style: TextStyle(
                                fontSize: 23,
                                fontWeight: FontWeight.w700,
                                color: selected
                                    ? const Color(0xff75ffd3)
                                    : Colors.white,
                              ),
                            ),
                            if (_offset != 0)
                              Text(
                                '   실음 ${cue.chord}',
                                style: const TextStyle(fontSize: 13),
                              ),
                          ],
                        ),
                      ),
                    ),
                    IconButton(
                      tooltip: '${index + 1}번 코드 수정',
                      onPressed: () => _edit(index),
                      icon: const Icon(Icons.edit_outlined, size: 19),
                    ),
                  ],
                ),
              ),
            ),
          );
        },
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 14),
      child: LayoutBuilder(
        builder: (context, box) {
          final scale = MediaQuery.textScalerOf(context).scale(14) / 14;
          _rowHeight = 74 * scale.clamp(1, 1.6);
          final hasAudio = _player != null;
          if (_cues.isEmpty) {
            return ListView(
              children: [
                _tools(),
                if (hasAudio) _transport(),
                const SizedBox(height: 40),
                const Icon(
                  Icons.queue_music_rounded,
                  color: Color(0xff47e1b1),
                  size: 52,
                ),
                const SizedBox(height: 12),
                Text(
                  '내 코드표로 연주하기',
                  textAlign: TextAlign.center,
                  style: Theme.of(context).textTheme.titleLarge,
                ),
                const SizedBox(height: 16),
                const Text(
                  '컴퓨터에서 TMP가 저장한 코드표 JSON을 열고 같은 곡의 음원을 연결하세요.\n\n코드를 누르면 해당 구간으로 이동합니다. 음원은 앱을 다시 열 때 다시 선택해 주세요.',
                  style: TextStyle(height: 1.6),
                  textAlign: TextAlign.center,
                ),
              ],
            );
          }
          final compact = box.maxHeight < 330 * scale;
          final body = Column(
            children: [
              _tools(),
              if (!compact) ...[const SizedBox(height: 6), _hero()],
              if (hasAudio) _transport(),
              _chartBar(),
              Expanded(child: _chart()),
            ],
          );
          if (box.maxHeight < 230 * scale) {
            return SingleChildScrollView(
              child: SizedBox(height: 260 * scale, child: body),
            );
          }
          return body;
        },
      ),
    );
  }
}

String _time(int milliseconds) {
  final seconds = milliseconds ~/ 1000;
  return '${(seconds ~/ 60).toString().padLeft(2, '0')}:${(seconds % 60).toString().padLeft(2, '0')}';
}
