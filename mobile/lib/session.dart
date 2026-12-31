import 'dart:convert';
import 'dart:io';

import 'chart.dart';

const maxReportBytes = 8 * 1024 * 1024;

class Session {
  const Session({this.chart, this.capo = 0, this.shift = 0, this.practice});

  final Chart? chart;
  final int capo;
  final int shift;
  final Map<String, dynamic>? practice;

  Session update({
    Chart? chart,
    int? capo,
    int? shift,
    Map<String, dynamic>? practice,
  }) => Session(
    chart: chart ?? this.chart,
    capo: capo ?? this.capo,
    shift: shift ?? this.shift,
    practice: practice ?? this.practice,
  );

  Map<String, dynamic> toJson() => {
    'version': 1,
    'chart': chart?.toJson(),
    'capo': capo,
    'shift': shift,
    'practice': practice,
  };

  factory Session.decode(String contents) {
    final data = jsonDecode(contents);
    if (data is! Map<String, dynamic> || data['version'] != 1) {
      throw const FormatException('저장 형식을 확인해 주세요.');
    }
    final capo = data['capo'];
    final shift = data['shift'];
    final practice = data['practice'];
    if (capo is! int ||
        capo < 0 ||
        capo > 12 ||
        shift is! int ||
        shift.abs() > 12 ||
        (practice != null && practice is! Map<String, dynamic>)) {
      throw const FormatException('저장한 설정을 읽을 수 없습니다.');
    }
    return Session(
      chart: data['chart'] == null
          ? null
          : Chart.parse(jsonEncode(data['chart'])),
      capo: capo,
      shift: shift,
      practice: practice as Map<String, dynamic>?,
    );
  }
}

// Only the normalized chart and controls are retained. Never persist a media path or raw report.
class SessionStore {
  SessionStore(this.directory);
  final Future<Directory> Function() directory;
  Future<void> _tail = Future.value();

  Future<File> _file() async =>
      File('${(await directory()).path}/session-v1.json');

  Future<Session> load() async {
    await _tail;
    final file = await _file();
    if (!await file.exists()) return const Session();
    if (await file.length() > maxReportBytes) {
      throw const FormatException('저장 크기 초과');
    }
    return Session.decode(await file.readAsString());
  }

  Future<void> save(Session state) {
    final write = _tail.then((_) async {
      final file = await _file();
      final temp = File('${file.path}.tmp');
      await temp.writeAsString(jsonEncode(state), flush: true);
      // Both phone targets support atomic replacement inside the same private directory.
      await temp.rename(file.path);
    });
    // A failure belongs to the initiating operation. A later save can retry.
    _tail = write.catchError((Object _) {});
    return write;
  }
}
