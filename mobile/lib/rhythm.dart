import 'dart:math' as math;
import 'dart:typed_data';

const roots = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'];
const qualities = <String, List<int>>{
  '': [0, 4, 7],
  'm': [0, 3, 7],
  'dim': [0, 3, 6],
  'aug': [0, 4, 8],
  '7': [0, 4, 7, 10],
  'maj7': [0, 4, 7, 11],
  'm7': [0, 3, 7, 10],
  'm7b5': [0, 3, 6, 10],
  'dim7': [0, 3, 6, 9],
  'sus2': [0, 2, 7],
  'sus4': [0, 5, 7],
  'add9': [0, 4, 7, 14],
  '6': [0, 4, 7, 9],
  'm6': [0, 3, 7, 9],
  '9': [0, 4, 7, 10, 14],
  'm9': [0, 3, 7, 10, 14],
};

final _chords = {
  for (final root in roots)
    for (final quality in qualities.keys) root + quality: (root, quality),
};

class PracticeLoop {
  static const maxBars = 16;
  static const meters = ['3/4', '4/4', '6/8'];
  final String meter;
  final int bpm;
  final List<String> bars;

  PracticeLoop({
    this.meter = '4/4',
    this.bpm = 90,
    List<String> bars = const [],
  }) : bars = List.unmodifiable(bars) {
    if (!meters.contains(meter) ||
        bpm < 40 ||
        bpm > 240 ||
        bars.length > maxBars ||
        bars.any((s) => !_chords.containsKey(s))) {
      throw const FormatException('저장한 연습 설정을 확인해 주세요.');
    }
  }

  factory PracticeLoop.fromJson(Map<String, dynamic> value) {
    final bars = value['bars'];
    final bpm = value['bpm'];
    final meter = value['meter'];
    if (bars is! List ||
        bars.length > maxBars ||
        bars.any((s) => s is! String) ||
        bpm is! int ||
        meter is! String) {
      throw const FormatException('저장한 연습 형식을 확인해 주세요.');
    }
    return PracticeLoop(meter: meter, bpm: bpm, bars: bars.cast<String>());
  }

  Map<String, dynamic> toJson() => {'meter': meter, 'bpm': bpm, 'bars': bars};

  (String, String) chordAt(int index) => _chords[bars[index]]!;

  PracticeLoop copyWith({String? meter, int? bpm, List<String>? bars}) =>
      PracticeLoop(
        meter: meter ?? this.meter,
        bpm: bpm ?? this.bpm,
        bars: bars ?? this.bars,
      );

  int get slotsPerBar => int.parse(meter[0]);
  int get slotCount => slotsPerBar * bars.length;
  // The desktop project counts dotted quarters in 6/8.
  int get _slotsPerMinute => bpm * (meter == '6/8' ? 3 : 1);

  int slotAt(Duration position) {
    if (bars.isEmpty || position.isNegative) return -1;
    final index =
        position.inMicroseconds *
        _slotsPerMinute ~/
        Duration.microsecondsPerMinute;
    return index % slotCount;
  }

  // Round absolute positions once, so a fractional slot never accumulates drift.
  int sampleAt(int slot) => (slot * 60 * _rate / _slotsPerMinute).round();
}

const _rate = 22050;

Uint8List renderLoop(PracticeLoop loop) {
  if (loop.bars.isEmpty) throw const FormatException('코드 블록을 먼저 추가하세요.');
  final samples = loop.sampleAt(loop.slotCount);
  final data = ByteData(44 + samples * 2);
  void tag(int offset, String text) {
    for (int i = 0; i < text.length; i++) {
      data.setUint8(offset + i, text.codeUnitAt(i));
    }
  }

  tag(0, 'RIFF');
  data.setUint32(4, data.lengthInBytes - 8, Endian.little);
  tag(8, 'WAVEfmt ');
  data.setUint32(16, 16, Endian.little);
  data.setUint16(20, 1, Endian.little);
  data.setUint16(22, 1, Endian.little);
  data.setUint32(24, _rate, Endian.little);
  data.setUint32(28, _rate * 2, Endian.little);
  data.setUint16(32, 2, Endian.little);
  data.setUint16(34, 16, Endian.little);
  tag(36, 'data');
  data.setUint32(40, samples * 2, Endian.little);

  for (var bar = 0; bar < loop.bars.length; bar++) {
    final (root, quality) = loop.chordAt(bar);
    final midi = 48 + roots.indexOf(root);
    final voices = [
      for (final step in [-12, ...qualities[quality]!])
        2 * math.pi * 440 * math.pow(2, (midi + step - 69) / 12) / _rate,
    ];
    final offset = bar * loop.slotsPerBar;
    final downbeat = loop.sampleAt(offset);
    final end = loop.sampleAt(offset + loop.slotsPerBar);
    for (var beat = 0; beat < loop.slotsPerBar; beat++) {
      final start = loop.sampleAt(offset + beat);
      final stop = loop.sampleAt(offset + beat + 1);
      final accent = beat == 0 || loop.meter == '6/8' && beat == 3;
      final click = 2 * math.pi * (accent ? 1350 : 900) / _rate;
      for (var i = start; i < stop; i++) {
        final n = i - downbeat;
        final pulse = i - start;
        var chord = 0.0;
        for (final omega in voices) {
          chord += math.sin(n * omega) + 0.15 * math.sin(n * omega * 2);
        }
        final gate = math.min(1.0, math.min(n / 220, (end - i - 1) / 880));
        final body =
            chord /
            voices.length *
            gate *
            (0.12 + 0.15 * math.exp(-3 * n / _rate));
        final tick = pulse < 700
            ? (accent ? 0.09 : 0.05) *
                  math.sin(click * pulse) *
                  math.exp(-pulse / 95)
            : 0.0;
        // Each voice peaks at 1.15. The combined signal stays below 0.41 FS.
        data.setInt16(
          44 + i * 2,
          ((body + tick) * 32767).round(),
          Endian.little,
        );
      }
    }
  }
  return data.buffer.asUint8List();
}
