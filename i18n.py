"""ToneMatch TMP의 한국어/영어 표시 문자열과 선택값 변환 도구."""

from __future__ import annotations

import math
import re
import sys

from chord_methods import DEFAULT_METHOD, method_label


_GUITAR_ENGINE = method_label(DEFAULT_METHOD)
LANGUAGE_LABELS = {"ko": "한국어", "en": "English"}


def ui_font_family(language: str) -> str:
    """Keep the app and secondary windows on the same platform fonts."""
    if sys.platform == "darwin":
        return "Helvetica Neue" if language == "en" else "Apple SD Gothic Neo"
    return "Arial Narrow" if language == "en" else "Malgun Gothic"


# Only the selector includes usage guidance. Reports and saved methods retain canonical names.
_METHOD_USES = {
    "cqt": ("음높이 비교", "Pitch detail"),
    "fft": ("기본 분석", "Basic analysis"),
    "madmom": ("장·단화음", "Major & minor"),
    "chordino": ("상세 코드 추천", "Detailed chords"),
    "tmp_madmom": ("근음 비교", "Compare roots"),
    "tmp_chordino": ("7음·분수코드 비교", "7ths & inversions"),
    "madmom_chordino": ("근음·코드명 비교", "Roots & labels"),
    "all_three": ("후보 비교", "Compare candidates"),
    "chordformer": ("근음 추천", "Recommended for roots"),
    "chordformer_combo": ("전체 믹스 추천", "Full mix pick"),
}


def chord_method_choice(method, language):
    """드롭다운 안에서 분석 방식 옆에 용도를 짧게 표시한다."""
    use = _METHOD_USES[method][0 if language == "ko" else 1]
    return f"{method_label(method, language)}  ·  {use}"


TEXT: dict[str, dict[str, str]] = {
    "practice.open": {"ko": "연습 반주…", "en": "Practice backing…"},
    "analysis.method": {"ko": "코드 분석 방식", "en": "Chord analysis method"},
    "analysis.method_used": {"ko": "분석 방식: {method}", "en": "Analysis method: {method}"},
    "analysis.priority": {"ko": "분석 기준", "en": "Analysis priority"},
    "feedback.open": {"ko": "피드백 보내기", "en": "Send feedback"},
    "analysis.priority_root": {"ko": "근음 중심", "en": "Root first"},
    "analysis.priority_chord": {"ko": "코드명 중심", "en": "Chord name first"},
    "analysis.root": {"ko": "근음", "en": "Root"},
    "analysis.chord_name": {"ko": "코드명", "en": "Chord name"},
    "analysis.engine_estimates": {"ko": "엔진별 후보", "en": "Engine estimates"},
    "analysis.label_source": {"ko": "채택한 엔진", "en": "Label source"},
    "analysis.legacy_method": {"ko": "이전 결과 · 방식 미기록", "en": "Legacy result · method not recorded"},
    "progress.chord_method": {"ko": "전체 음원의 코드 분석 중 · {method}", "en": "Analyzing chords in the full recording · {method}"},
    "analysis.chords": {"ko": "코드만 분석", "en": "Chords only"},
    "analysis.tone": {"ko": "톤 + 코드 분석", "en": "Tone + chords"},
    "analysis.chords_notice": {"ko": "원본 전체 음원의 {method} 코드 추정입니다. 기타 분리·톤 추천 없이 분석하며 코드의 정답을 보장하지 않습니다.", "en": "Original-mixture {method} chord estimate without guitar separation or tone matching. Chord correctness is not guaranteed."},
    "qc.catalog": {"ko": "Quad Cortex 장비 목록", "en": "Quad Cortex catalog"},
    "warning.qc": {"ko": "Quad Cortex 내장 모델의 휴리스틱 추천입니다. 원 장비 식별이나 정확도 확률이 아니며 장비 기본값부터 수동 적용하세요. Neural DSP와 무관한 비공식 도구입니다.", "en": "Heuristic Quad Cortex native-device suggestions, not equipment identification or accuracy probabilities. Apply manually from device defaults. Unofficial and unaffiliated with Neural DSP."},
    "pdf.save": {"ko": "코드표 PDF 저장…", "en": "Save chord chart PDF…"},
    "pdf.preview": {"ko": "PDF 저장 후 열기 / 인쇄…", "en": "Save and open PDF / print…"},
    "pdf.working": {"ko": "PDF 저장 중… 앱 종료 시 취소됩니다.", "en": "Saving PDF… Closing the app cancels it."},
    "pdf.saved": {"ko": "PDF 저장 완료: {path}", "en": "PDF saved: {path}"},
    "pdf.failed": {"ko": "PDF 저장 실패. 기존 파일은 변경하지 않았습니다.", "en": "PDF export failed. Existing files were not changed."},
    "pdf.cancelled": {"ko": "PDF 저장을 취소했습니다.", "en": "PDF export cancelled."},
    "mixer.title": {"ko": "악기별 믹서", "en": "Instrument mixer"},
    "mixer.prepared": {"ko": "분리 완료", "en": "Tracks ready"},
    "status.stem_prepared": {"ko": "분리가 끝났습니다. 믹서에서 듣거나 MR에서 뺄 소리를 선택하세요.", "en": "Tracks are ready. Open the mixer or choose sounds to remove from the MR."},
    "status.tone_stems": {"ko": "분석 완료 · {names} 선택됨. 악기별 믹서에서 바로 듣거나 저장하세요.", "en": "Ready · {names}. Open the mixer to listen or save."},
    "mixer.open": {"ko": "이 입력으로 악기별 믹서 열기…", "en": "Open mixer with this input…"},
    "mixer.notice": {"ko": "한 번 분리한 6개 추정음을 재사용합니다. 악기 누출이 있을 수 있으며 piano는 모든 건반을 뜻하지 않습니다. 개별 WAV는 fader와 무관한 원래 상대 레벨에 공통 헤드룸을 적용합니다. 0=끝까지, 최대 20분.", "en": "Reuse six estimated stems after one separation. Leakage may remain; piano does not mean all keyboards. Individual WAVs use original relative levels with shared headroom, regardless of faders. End 0 means up to 20 minutes."},
    "mixer.prepare": {"ko": "악기 분리 시작", "en": "Start separation"},
    "mixer.analyze_guitar": {"ko": f"분리 기타 {_GUITAR_ENGINE} 분석", "en": f"Analyze guitar stem ({_GUITAR_ENGINE})"},
    "mixer.analyzing_guitar": {"ko": f"분리한 기타의 코드를 {_GUITAR_ENGINE}로 분석 중…", "en": f"Analyzing the separated guitar with {_GUITAR_ENGINE}…"},
    "mixer.show_guitar": {"ko": f"기타 {_GUITAR_ENGINE} 코드표 보기", "en": f"Show guitar {_GUITAR_ENGINE} chart"},
    "mixer.guitar_time": {"ko": "원본 구간 (초)", "en": "Source interval (s)"},
    "mixer.guitar_chord": {"ko": f"분리 기타 코드 ({_GUITAR_ENGINE})", "en": f"Guitar stem chord ({_GUITAR_ENGINE})"},
    "mixer.invalid_guitar_pcm": {"ko": "분리 기타 PCM을 읽을 수 없습니다. 믹서에서 다시 분리해 주세요.", "en": "Invalid guitar stem PCM. Prepare the mixer stems again."},
    "mixer.mute": {"ko": "음소거", "en": "Mute"},
    "mixer.solo": {"ko": "솔로", "en": "Solo"},
    "mixer.original": {"ko": "원본 비교 (믹스 음량에 맞춤 · 듣기 전용)", "en": "Compare original (level matched, monitor only)"},
    "mixer.play": {"ko": "재생", "en": "Play"},
    "mixer.pause": {"ko": "일시정지", "en": "Pause"},
    "mixer.export": {"ko": "믹스 WAV 저장…", "en": "Save mix WAV…"},
    "mixer.ready": {"ko": "준비됨: {file} · {start:g}–{end:g}초 · 공통 레벨 {gain:.1f}%", "en": "Prepared: {file} · {start:g}–{end:g}s · Shared level {gain:.1f}%"},
    "mixer.empty": {"ko": "아직 분리하지 않았습니다. MR 만들기 탭에서 원본과 구간을 선택하세요.", "en": "Choose the source and range in Make MR before separating tracks."},
    "mixer.working": {"ko": "처리 중… 취소할 수 있습니다.", "en": "Working… You can cancel."},
    "mixer.idle": {"ko": "솔로가 있으면 해당 악기만 들립니다. 음소거는 솔로보다 우선합니다.", "en": "When solo is selected, only soloed stems are heard. Mute takes precedence."},
    "mixer.saved": {"ko": "WAV 저장 완료: {file}", "en": "WAV saved: {file}"},
    "recent.open": {"ko": "최근 분석", "en": "Recent analyses"},
    "recent.chords": {"ko": "코드", "en": "Chords"},
    "recent.tone": {"ko": "톤", "en": "Tone"},
    "recent.empty": {"ko": "아직 저장된 분석이 없습니다.", "en": "No recent analyses yet."},
    "recent.retention": {"ko": "최근 4개 · 분석일로부터 30일 보관", "en": "Last 4 results · 30 days from analysis"},
    "recent.failed": {"ko": "최근 분석을 저장하지 못했습니다. 필요한 결과는 JSON으로 저장하세요.", "en": "Could not update history. Save this result as JSON to keep it."},
    "recent.unavailable": {"ko": "기록이 만료되었거나 열 수 없습니다.", "en": "This record expired or could not be opened."},
    "edit.short": {"ko": "코드 수정", "en": "Edit chord"},
    "edit.save": {"ko": "저장", "en": "Save"},
    "edit.selection": {"ko": "{bar}마디 {beat}박 · {symbol}", "en": "Bar {bar} · {beat} · {symbol}"},
    "edit.gap": {"ko": "분석된 코드 구간이 없습니다. 수정할 코드명 또는 미확정 구간을 선택하세요.", "en": "No event here. Select an analyzed chord or an uncertain event."},
    "edit.tools": {"ko": "도구", "en": "Tools"},
    "edit.title": {"ko": "코드 직접 수정", "en": "Edit chord"},
    "edit.notice": {"ko": "실음 코드를 입력하세요. 여러 마디에 이어진 코드는 선택한 시간 구간 전체가 바뀝니다. 원본은 보존됩니다.", "en": "Enter the concert chord. The edit applies to the full time range shown, including sustained bars. The original is preserved."},
    "edit.original": {"ko": "원래 추정: {symbol}", "en": "Original estimate: {symbol}"},
    "edit.examples": {"ko": "예: Cmaj7, Dm9, G7b9, C6/9/E · 미확정: ?", "en": "Examples: Cmaj7, Dm9, G7b9, C6/9/E · Unknown: ?"},
    "edit.apply": {"ko": "적용", "en": "Apply"},
    "edit.undo": {"ko": "되돌리기", "en": "Undo"},
    "edit.restore": {"ko": "원본 복원", "en": "Restore"},
    "edit.close": {"ko": "닫기", "en": "Close"},
    "edit.applied": {"ko": "수정을 반영했습니다. JSON으로 저장하면 다음에 다시 열 수 있습니다.", "en": "Edit applied. Save JSON to reopen it later."},
    "edit.manual": {"ko": "사용자 수정 *", "en": "User edit *"},
    "edit.open": {"ko": "분석 JSON 열기…", "en": "Open analysis JSON…"},
    "edit.link_audio": {"ko": "재생 원본 연결…", "en": "Link playback audio…"},
    "edit.link_notice": {"ko": "저장 결과는 오디오 파일을 포함하지 않습니다. 분석에 사용한 원본 음원을 직접 선택해 연결하세요.", "en": "Saved results do not contain audio. Select the original analyzed file to link playback."},
    "play.play": {"ko": "재생", "en": "Play"},
    "play.pause": {"ko": "일시정지", "en": "Pause"},
    "play.stop": {"ko": "정지", "en": "Stop"},
    "play.cancel": {"ko": "취소", "en": "Cancel"},
    "play.loop": {"ko": "선택 마디 반복", "en": "Loop bar"},
    "play.follow": {"ko": "악보 따라가기", "en": "Follow"},
    "play.preparing": {"ko": "재생용 음원 준비 중… 정지로 취소할 수 있습니다.", "en": "Preparing audio… Stop cancels preparation."},
    "play.no_source": {"ko": "분석한 원본이 연결되면 재생할 수 있습니다.", "en": "Playback needs the analyzed source file."},
    "app.subtitle": {"ko": "전체 음원 코드표 · 선택한 장비의 톤 시작점", "en": "Whole-song chords · Starting points for your selected device"},
    "app.unofficial": {"ko": "비공식 톤 레시피", "en": "UNOFFICIAL TONE RECIPE"},
    "ui.language": {"ko": "언어", "en": "Language"},
    "ui.device": {"ko": "멀티이펙터 선택", "en": "Multi-effects unit"},
    "ui.audio_section": {"ko": "분석할 오디오", "en": "Audio to analyze"},
    "ui.audio_rights": {"ko": "직접 보유하거나 분석 권한이 있는 파일을 선택하세요.", "en": "Choose a local file you own or have permission to analyze."},
    "ui.choose_file": {"ko": "파일 선택", "en": "Choose file"},
    "ui.start_seconds": {"ko": "시작 (초)", "en": "Start (seconds)"},
    "ui.end_seconds": {"ko": "끝 (초) · 0/빈칸=전체, 최대 20분", "en": "End (seconds) · 0/blank=full, max 20 min"},
    "ui.pickup": {"ko": "내 기타 픽업", "en": "My guitar pickup"},
    "ui.mix": {"ko": "소스 구성", "en": "Source type"},
    "ui.output": {"ko": "멀티이펙터 출력 연결", "en": "Multi-effects output connection"},
    "ui.analyze": {"ko": "분석 시작", "en": "Analyze"},
    "ui.analyzing": {"ko": "분석 중…", "en": "Analyzing…"},
    "ui.analyze_again": {"ko": "다시 분석", "en": "Analyze again"},
    "ui.result": {"ko": "분석 결과", "en": "Analysis results"},
    "ui.save_json": {"ko": "JSON 저장", "en": "Save JSON"},
    "ui.html_report": {"ko": "HTML 리포트", "en": "HTML report"},
    "ui.copy_recipe": {"ko": "현재 탭 복사", "en": "Copy current tab"},
    "ui.empty_summary": {"ko": "파일을 분석하면 TMP 블록 순서와 노브 시작값을 담은 추천 3가지를 보여드립니다.", "en": "Analyze a file to see three TMP block chains and suggested knob starting values."},
    "ui.recipe_tab": {"ko": "추천 {rank}", "en": "Recipe {rank}"},
    "ui.tone_analysis_tab": {"ko": "톤·코드 분석", "en": "Tone / chords"},
    "ui.harmony_tab": {"ko": "코드·스케일 사전", "en": "Chord & scale guide"},
    "ui.harmony_intro": {"ko": "음원 분석 결과가 아닌 이론 사전입니다. 12개 기준음을 골라 코드·스케일·다이어토닉 화음을 건반으로 확인하세요. 음원 없이도 사용할 수 있습니다.", "en": "A theory guide, not an audio-analysis result. Explore chords, scales and diatonic harmony in all 12 roots on a keyboard. No audio file is needed."},
    "ui.harmony_root": {"ko": "기준음", "en": "Root / tonic"},
    "ui.harmony_category": {"ko": "구분", "en": "Category"},
    "ui.harmony_chord": {"ko": "코드 · 함께 울리는 음", "en": "Chord · simultaneous tones"},
    "ui.harmony_scale": {"ko": "스케일 · 음계", "en": "Scale · ordered notes"},
    "ui.harmony_diatonic": {"ko": "다이어토닉 · 음계의 화음", "en": "Diatonic · chords in a scale"},
    "ui.harmony_selection": {"ko": "코드 / 스케일 종류", "en": "Chord / scale type"},
    "ui.harmony_notes": {"ko": "구성음", "en": "Notes"},
    "ui.harmony_degrees": {"ko": "음정", "en": "Degrees"},
    "ui.harmony_semitones": {"ko": "반음 간격", "en": "Semitone intervals"},
    "ui.harmony_keyboard": {"ko": "건반 구성음 예시 · 초록: 기준음 / 파랑: 나머지 구성음", "en": "Keyboard tone example · green: root / blue: other members"},
    "ui.harmony_degree": {"ko": "도수", "en": "Degree"},
    "ui.harmony_triad": {"ko": "삼화음", "en": "Triad"},
    "ui.harmony_seventh": {"ko": "7화음", "en": "Seventh"},
    "ui.harmony_diatonic_select": {"ko": "아래 행을 선택하면 해당 화음의 건반과 구성음을 볼 수 있습니다.", "en": "Select a row below to show its chord tones and keyboard."},
    "ui.harmony_keyboard_chord": {"ko": "건반에 표시할 화음", "en": "Chord shown on keyboard"},
    "ui.harmony_notice": {"ko": "이론 사전입니다. 음원의 조성·스케일 자동 검출이나 실제 연주 운지의 확정 결과가 아닙니다. 펜타토닉은 5음 스케일이며, 다이어토닉은 음계 안의 음으로 만든 화음 체계입니다.", "en": "This is a theory guide, not automatic key/scale detection or a reconstruction of played fingering. Pentatonic is a five-note scale; diatonic harmony uses notes from a scale."},
    "ui.diagnostics": {"ko": "성능 · DSP 진단", "en": "Performance · DSP"},
    "ui.compute_backend": {"ko": "AI 기타 분리 가속", "en": "AI isolation acceleration"},
    "ui.compute_hint": {"ko": "자동은 호환되는 NVIDIA GPU를 우선 사용하고, 없으면 CPU를 사용합니다. 풀믹스 AI 기타 분리에만 적용됩니다.", "en": "Auto prefers a compatible NVIDIA GPU and otherwise uses the CPU. This applies only to full-mix AI guitar isolation."},
    "ui.recheck_hardware": {"ko": "다시 확인", "en": "Recheck"},
    "ui.changelog_tab": {"ko": "사용자 리포트", "en": "User reports"},
    "ui.spectrum_tab": {"ko": "실시간 스펙트럼", "en": "Live spectrum"},
    "ui.spectrum_device": {"ko": "모니터 입력", "en": "Monitor input"},
    "ui.start_spectrum": {"ko": "스펙트럼 시작", "en": "Start spectrum"},
    "ui.stop_spectrum": {"ko": "스펙트럼 중지", "en": "Stop spectrum"},
    "ui.waveform": {"ko": "입력 파형", "en": "Input waveform"},
    "ui.frequency_spectrum": {"ko": "주파수 스펙트럼 · 20 Hz~20 kHz", "en": "Frequency spectrum · 20 Hz~20 kHz"},
    "ui.reference_compare_tab": {"ko": "EQ 설정", "en": "EQ settings"},
    "ui.stem_removal_tab": {"ko": "MR 만들기", "en": "Make MR"},
    "ui.stem_removal_title": {"ko": "MR 만들기", "en": "Make MR"},
    "ui.stem_removal_intro": {"ko": "선택한 소리를 줄여 반주용 WAV로 저장합니다. 원본은 그대로 유지됩니다.", "en": "Save a backing track as WAV with the selected sounds reduced. The source stays unchanged."},
    "ui.stem_source": {"ko": "오디오·영상 파일 또는 YouTube 링크", "en": "Audio, video or YouTube link"},
    "ui.stem_use_analysis_source": {"ko": "톤·코드 분석 탭에서 입력 복사", "en": "Copy input from Tone & chords"},
    "ui.stem_copy_help": {"ko": "다른 탭의 파일·링크와 구간만 복사합니다. 위에 직접 넣었다면 바로 믹서를 여세요.", "en": "Copies only the other tab’s source and range. Already set above? Open the mixer directly."},
    "status.analysis_copy_empty": {"ko": "톤·코드 분석 탭에 복사할 입력이 없습니다. 위에 넣은 파일·링크는 그대로 믹서에서 사용할 수 있습니다.", "en": "No input to copy from Tone & chords. You can still use the current MR input in the mixer."},
    "status.analysis_copied": {"ko": "파일 또는 링크와 구간을 복사했습니다. 악기별 믹서에서 분리를 시작하세요.", "en": "Source and range copied. Open the mixer to separate tracks."},
    "ui.stem_destination": {"ko": "MR 저장 위치 (WAV)", "en": "MR destination (WAV)"},
    "ui.stem_choose_output": {"ko": "저장 위치", "en": "Choose output"},
    "ui.stem_compute": {"ko": "AI 분리 가속", "en": "AI separation acceleration"},
    "ui.stem_end_seconds": {"ko": "끝 (초) · 0=전체/최대 20분", "en": "End (seconds) · 0=full/max 20 min"},
    "ui.stem_select_remove": {"ko": "MR에서 뺄 소리 · 1~5개 선택", "en": "Choose 1–5 sounds to remove from the MR"},
    "ui.stem_start": {"ko": "MR 만들기 시작", "en": "Create MR"},
    "ui.stem_cancel": {"ko": "MR 만들기 취소", "en": "Cancel MR"},
    "ui.stem_local_notice": {"ko": "로컬 PC에서만 처리하며 업로드하지 않습니다. 개별 stem은 저장하지 않고 최종 혼합 WAV 한 개만 저장합니다.", "en": "Processing stays on this PC with no upload. Individual stems are not saved; only one final mixed WAV is written."},
    "ui.stem_experimental_notice": {"ko": "실험 기능 · AI 분리는 완벽하지 않아 제거한 악기가 남거나, 원하는 소리가 함께 줄어들 수 있습니다. 피아노 분리는 모든 건반을 포함하지 않으며 신시사이저·오르간은 나머지 소리에 남을 수 있습니다.", "en": "Experimental · Removed instruments may remain and wanted sound may be reduced. Piano separation does not cover every keyboard; synthesizers and organs may remain in Other."},
    "ui.stem_result_empty": {"ko": "완료 후 저장 파일과 처리 요약을 여기에 표시합니다.", "en": "The saved file and processing summary will appear here."},
    "ui.stem_result_summary": {"ko": "MR 저장 · {file}\n뺀 소리 · {removed}\n남긴 소리 · {kept}\n구간 {duration:.1f}초", "en": "MR saved · {file}\nRemoved · {removed}\nKept · {kept}\nDuration {duration:.1f}s"},
    "stem.vocals": {"ko": "보컬", "en": "Vocals"},
    "stem.drums": {"ko": "드럼", "en": "Drums"},
    "stem.bass": {"ko": "베이스", "en": "Bass"},
    "stem.guitar": {"ko": "기타", "en": "Guitar"},
    "stem.piano": {"ko": "피아노", "en": "Piano"},
    "stem.other": {"ko": "나머지 소리", "en": "Other"},
    "ui.reference_file": {"ko": "분석 기준", "en": "Analyzed reference"},
    "ui.start_reference_compare": {"ko": "비교 시작", "en": "Start compare"},
    "ui.stop_reference_compare": {"ko": "비교 중지", "en": "Stop compare"},
    "ui.reference_difference": {"ko": "주파수 차이 · 현재 − 기준 (dB)", "en": "Frequency difference · Current − Reference (dB)"},
    "ui.reference_compare_note": {"ko": "기준 음원과 비교해 장비에서 EQ를 직접 맞춰 보세요. 음량을 맞춘 뒤 현재 입력이 더 강한 대역은 +, 약한 대역은 −로 표시합니다.", "en": "Adjust EQ manually on your device using the reference track. After level matching, + means the live band is stronger and − means it is weaker."},
    "ui.compare_band": {"ko": "대역", "en": "Band"},
    "ui.compare_reference": {"ko": "기준", "en": "Reference"},
    "ui.compare_current": {"ko": "현재", "en": "Current"},
    "ui.compare_delta": {"ko": "Δ 현재−기준", "en": "Δ Current−Reference"},
    "band.low": {"ko": "저역", "en": "Low"},
    "band.low_mid": {"ko": "중저역", "en": "Low Mid"},
    "band.mid": {"ko": "중역", "en": "Mid"},
    "band.presence": {"ko": "프레즌스", "en": "Presence"},
    "band.treble": {"ko": "고역", "en": "Treble"},
    "band.air": {"ko": "에어", "en": "Air"},
    "ui.pipeline": {"ko": "처리 시퀀스", "en": "Processing sequence"},
    "ui.click_block": {"ko": "블록을 누르면 실제 배포 코드를 표시합니다.", "en": "Click a block to view the actual bundled source."},
    "ui.runtime_log": {"ko": "실시간 처리 로그", "en": "Live processing log"},
    "ui.metric": {"ko": "측정 항목", "en": "Metric"},
    "ui.value": {"ko": "측정값", "en": "Value"},
    "ui.footer": {"ko": "Fender·Neural DSP와 무관한 비공식 도구 · 추천은 수동 조정용 시작점입니다.", "en": "Unofficial; unaffiliated with Fender or Neural DSP · Starting points for manual adjustment."},
    "ui.tip": {"ko": "팁 · 톤 분석의 풀믹스/영상은 AI 기타 분리 후 처리합니다. 코드만 분석은 원본 전체 음원을 사용하며 AI가 필요 없습니다. CPU 분리는 오래 걸릴 수 있습니다.\n분석 권한이 있는 로컬 파일 또는 녹음이 허용된 재생음을 사용하세요.", "en": "TIP · Tone analysis of full mixes uses AI guitar separation. Chords-only analyzes the original mixture without AI. CPU separation can take a while.\nUse local files you are authorized to analyze or playback you are permitted to record."},
    "status.choose_file": {"ko": "오디오 파일을 선택하면 준비가 끝납니다.", "en": "Choose an audio file to get started."},
    "status.ready": {"ko": "준비됨 · 끝을 0으로 두면 최대 20분까지 전체를 분석합니다.", "en": "Ready · Set End to 0 to analyze the full item, up to 20 minutes."},
    "status.unsupported_device": {"ko": "톤 추천은 TMP·Quad Cortex를 지원합니다. 코드만 분석은 기기와 무관합니다.", "en": "Tone recipes support TMP and Quad Cortex. Chords-only is device-independent."},
    "status.preparing": {"ko": "분석 준비 중…", "en": "Preparing analysis…"},
    "status.failed": {"ko": "분석 실패 · 입력 파일과 구간을 확인해 주세요.", "en": "Analysis failed · Check the input file and time range."},
    "status.complete": {"ko": "분석 완료 · 상위 추천 3개를 비교해 보세요.", "en": "Analysis complete · Compare the top three recipes."},
    "status.stem_ready": {"ko": "원본과 MR 저장 위치를 고르고 뺄 소리를 선택하세요.", "en": "Choose a source, MR destination and sounds to remove."},
    "status.stem_preparing": {"ko": "MR 만들기 준비 중…", "en": "Preparing MR…"},
    "status.stem_cancelling": {"ko": "현재 AI 처리 조각이 끝나는 대로 취소합니다…", "en": "Cancelling after the current AI chunk…"},
    "status.stem_cancelled": {"ko": "MR 만들기를 취소했습니다. 파일은 저장되지 않았습니다.", "en": "MR creation cancelled. No file was saved."},
    "status.stem_failed": {"ko": "MR 만들기 실패 · 원본과 구간, 저장 위치를 확인하세요.", "en": "Could not create MR. Check the source, range and destination."},
    "status.stem_complete": {"ko": "MR 저장 완료 · {file}", "en": "MR saved · {file}"},
    "status.spectrum_ready": {"ko": "입력 장치를 고른 뒤 시작하세요. DSP 시간은 push 처리만 측정하며 캡처·AI·입출력 지연이 아닙니다. ASIO 엔진은 아닙니다.", "en": "Choose an input and start. DSP time measures push only, not capture, AI or I/O latency. This is not an ASIO engine."},
    "status.spectrum_running": {"ko": "실시간 입력 · 약 {rate:.1f} Hz · DSP는 push 처리시간만 표시(캡처·AI·입출력 지연 아님). 창/대기는 엔진 내부 통계입니다.", "en": "Live input · about {rate:.1f} Hz · DSP is push time only (not capture, AI or I/O latency). Windows/pending count engine buffers."},
    "status.spectrum_stopping": {"ko": "현재 오디오 블록이 끝나는 대로 스펙트럼을 중지합니다…", "en": "Stopping the spectrum after the current audio block…"},
    "status.spectrum_stopped": {"ko": "스펙트럼을 중지했습니다. 마지막 측정 화면을 유지합니다.", "en": "Spectrum stopped. The last measured frame remains visible."},
    "status.spectrum_failed": {"ko": "실시간 스펙트럼 실패 · 입력 장치와 DSP 상태를 확인해 주세요.", "en": "Live spectrum failed · Check input-device and DSP status."},
    "status.spectrum_backend_pending": {"ko": "DSP · 시작 시 선택", "en": "DSP · selected on start"},
    "status.spectrum_backend_cpp": {"ko": "DSP · C++ PCM/FFT", "en": "DSP · C++ PCM/FFT"},
    "status.spectrum_backend_numpy_missing": {"ko": "DSP · NumPy 대체 · C++ DLL 없음", "en": "DSP · NumPy fallback · C++ DLL missing"},
    "status.spectrum_backend_numpy_abi": {"ko": "DSP · NumPy 대체 · ABI 불일치", "en": "DSP · NumPy fallback · ABI mismatch"},
    "status.spectrum_backend_numpy_unavailable": {"ko": "DSP · NumPy 대체 · C++ 초기화 불가", "en": "DSP · NumPy fallback · C++ unavailable"},
    "status.spectrum_diagnostics_pending": {"ko": "DSP — · 창 0 · 대기 0", "en": "DSP — · W 0 · pending 0"},
    "status.spectrum_diagnostics": {"ko": "DSP {ms}ms · 창 {windows} · 대기 {pending}", "en": "DSP {ms}ms · W {windows} · pending {pending}"},
    "status.reference_missing": {"ko": "먼저 로컬 또는 녹음 파일을 분석해 기준 스펙트럼을 만드세요.", "en": "Analyze a local or recorded file first to create a reference spectrum."},
    "status.reference_ready": {"ko": "기준 준비됨 · {file} · 입력 장치를 고른 뒤 비교를 시작하세요.", "en": "Reference ready · {file} · choose an input and start comparing."},
    "status.reference_running": {"ko": "{file} 기준으로 실시간 비교 중 · 약 {rate:.1f} Hz", "en": "Comparing live input against {file} · about {rate:.1f} Hz"},
    "status.reference_stopping": {"ko": "현재 오디오 블록이 끝나는 대로 비교를 중지합니다…", "en": "Stopping comparison after the current audio block…"},
    "status.reference_stopped": {"ko": "비교를 중지했습니다. 마지막 유효 차이를 유지합니다.", "en": "Comparison stopped. The last valid difference remains visible."},
    "status.reference_quiet": {"ko": "현재 입력이 너무 작아 비교를 갱신하지 않았습니다. 마지막 유효 차이를 유지합니다.", "en": "The live input is too quiet to update the comparison. The last valid difference remains visible."},
    "status.reference_failed": {"ko": "EQ 비교 실패 · 기준 데이터와 입력 장치를 확인해 주세요.", "en": "EQ comparison failed · Check the reference data and input device."},
    "status.json_saved": {"ko": "JSON 저장 완료 · {path}", "en": "JSON saved · {path}"},
    "status.html_saved": {"ko": "HTML 리포트 저장 완료 · {path}", "en": "HTML report saved · {path}"},
    "status.copied": {"ko": "추천 {rank}을 클립보드에 복사했습니다.", "en": "Recipe {rank} copied to the clipboard."},
    "status.tab_copied": {"ko": "{tab} 내용을 클립보드에 복사했습니다.", "en": "Copied {tab} to the clipboard."},
    "dialog.choose_audio_title": {"ko": "분석할 오디오 선택", "en": "Choose audio to analyze"},
    "dialog.choose_stem_source_title": {"ko": "MR 원본 오디오·영상 선택", "en": "Choose MR source audio or video"},
    "dialog.choose_stem_output_title": {"ko": "MR 저장 (WAV)", "en": "Save MR (WAV)"},
    "dialog.audio_files": {"ko": "오디오 파일", "en": "Audio files"},
    "dialog.all_files": {"ko": "모든 파일", "en": "All files"},
    "dialog.save_json_title": {"ko": "분석 결과 JSON 저장", "en": "Save analysis JSON"},
    "dialog.save_html_title": {"ko": "분석 리포트 HTML 저장", "en": "Save analysis HTML report"},
    "dialog.open_report": {"ko": "HTML 리포트를 저장했습니다. 지금 열까요?", "en": "The HTML report was saved. Open it now?"},
    "dialog.save_failed": {"ko": "파일을 저장하지 못했습니다.\n\n{error}", "en": "Could not save the file.\n\n{error}"},
    "dialog.unexpected": {"ko": "예상하지 못한 오류가 발생했습니다.\n\n{error}", "en": "An unexpected error occurred.\n\n{error}"},
    "error.choose_file": {"ko": "분석할 로컬 오디오 파일을 선택해 주세요.", "en": "Choose a local audio file to analyze."},
    "error.stem_choose_source": {"ko": "MR을 만들 오디오·영상 파일이나 허용된 링크를 선택하세요.", "en": "Choose an audio or video file or permitted link for your MR."},
    "error.stem_choose_destination": {"ko": "MR을 저장할 위치를 선택하세요.", "en": "Choose where to save the MR."},
    "error.stem_output_wav": {"ko": "출력 파일 확장자는 .wav여야 합니다.", "en": "The output file extension must be .wav."},
    "error.stem_output_folder": {"ko": "출력 폴더가 존재하지 않습니다. 다른 저장 위치를 선택해 주세요.", "en": "The output folder does not exist. Choose another destination."},
    "error.stem_same_file": {"ko": "원본 파일은 덮어쓸 수 없습니다. 다른 이름의 새 WAV를 선택해 주세요.", "en": "The source cannot be overwritten. Choose a new WAV with a different name."},
    "error.stem_output_exists": {"ko": "기존 파일은 덮어쓰지 않습니다. 새 파일 이름을 선택해 주세요.", "en": "Existing files are not overwritten. Choose a new file name."},
    "error.stem_select_one": {"ko": "MR에서 뺄 소리를 하나 이상 선택하세요.", "en": "Choose at least one sound to remove from the MR."},
    "error.stem_keep_one": {"ko": "최종 WAV에 남길 소리가 하나 이상 필요합니다. 제거 항목은 최대 5개까지 선택하세요.", "en": "At least one sound must remain in the final WAV. Select no more than five sounds to remove."},
    "error.time_number": {"ko": "시작과 끝 시간은 초 단위 숫자로 입력해 주세요.", "en": "Enter numeric start and end times in seconds."},
    "error.time_positive": {"ko": "시작과 끝 시간은 0 이상의 숫자로 입력해 주세요.", "en": "Enter valid non-negative times."},
    "error.end_after_start": {"ko": "끝은 0(전체)이거나 시작 시간보다 커야 합니다.", "en": "End must be 0 (full item) or greater than Start."},
    "error.minimum_segment": {"ko": "분석 구간은 최소 3초 이상이어야 합니다.", "en": "The analysis segment must be at least 3 seconds."},
    "error.unsupported_device": {"ko": "Tone Master Pro·Quad Cortex 또는 코드만 분석을 선택하세요.", "en": "Choose Tone Master Pro, Quad Cortex or Chords only."},
    "error.file_missing": {"ko": "선택한 오디오 파일을 찾을 수 없습니다.", "en": "The selected audio file could not be found."},
    "error.decoder_missing": {"ko": "내장 오디오 디코더(ffmpeg.exe)를 찾을 수 없습니다.", "en": "The bundled audio decoder (ffmpeg.exe) could not be found."},
    "error.decode_failed": {"ko": "오디오 변환 실패: {detail}", "en": "Audio conversion failed: {detail}"},
    "error.unknown": {"ko": "알 수 없는 오류", "en": "Unknown error"},
    "error.audio_read": {"ko": "오디오를 읽지 못했습니다.", "en": "Could not read the audio."},
    "error.too_short": {"ko": "선택 구간에 분석할 오디오가 3초 미만입니다.", "en": "The selected segment contains less than 3 seconds of audio."},
    "error.bit_depth": {"ko": "지원하지 않는 WAV 비트 깊이입니다: {bits}비트", "en": "Unsupported WAV bit depth: {bits}-bit"},
    "error.no_channels": {"ko": "오디오 채널을 찾을 수 없습니다.", "en": "No audio channels were found."},
    "error.pcm_shape": {"ko": "스테레오 또는 모노 PCM 배열이 필요합니다.", "en": "A stereo or mono PCM array is required."},
    "error.silence": {"ko": "선택 구간이 거의 무음입니다. 기타가 들리는 구간을 선택해 주세요.", "en": "The selected segment is nearly silent. Choose a passage where the guitar is audible."},
    "progress.decode": {"ko": "선택한 전체 구간을 PCM 오디오로 변환하는 중…", "en": "Converting the selected full range to PCM audio…"},
    "progress.decode_done": {"ko": "PCM 변환 완료 · 분석 버퍼를 확인하는 중…", "en": "PCM conversion complete · Checking the analysis buffer…"},
    "progress.features": {"ko": "스펙트럼·다이내믹·공간 특징을 계산하는 중…", "en": "Calculating spectral, dynamic, and spatial features…"},
    "progress.features_done": {"ko": "DSP 톤 지문 계산 완료", "en": "DSP tone fingerprint complete"},
    "progress.correction": {"ko": "선택한 소스 구성에 따른 풀믹스 영향을 보정하는 중…", "en": "Correcting full-mix influence for the selected source type…"},
    "progress.matching": {"ko": "선택한 장비의 모델 후보를 매칭하는 중…", "en": "Matching model candidates for the selected device…"},
    "progress.recipe": {"ko": "선택한 장비의 추천 블록과 적용 안내를 만드는 중…", "en": "Building recommended blocks and setup guidance for the selected device…"},
    "progress.assembling": {"ko": "추천 레시피와 진단 내용을 정리하는 중…", "en": "Assembling recipes and diagnostics…"},
    "progress.complete": {"ko": "분석 완료", "en": "Analysis complete"},
    "recipe.match": {"ko": "톤 유사도 {value}%", "en": "Tone similarity {value}%"},
    "recipe.pickup_correction": {"ko": "픽업 보정", "en": "Pickup correction"},
    "recipe.output_route": {"ko": "출력 연결", "en": "Output route"},
    "recipe.route_applicability": {"ko": "경로 적용도", "en": "Route applicability"},
    "recipe.reason": {"ko": "이유", "en": "Reason"},
    "recipe.caution": {"ko": "주의", "en": "Caution"},
    "result.feature_summary": {"ko": "포화도 {sat:.0f}% · 밝기 {bright:.0f}% · 바디 {body:.0f}% · 공간감 {amb:.0f}% · 분석 신뢰도 {conf:.0f}%", "en": "Saturation {sat:.0f}% · Brightness {bright:.0f}% · Body {body:.0f}% · Ambience {amb:.0f}% · Confidence {conf:.0f}%"},
    "category.Dynamics": {"ko": "다이내믹", "en": "Dynamics"},
    "category.Stompbox": {"ko": "스톰프박스", "en": "Stompbox"},
    "category.Amp Head": {"ko": "앰프 헤드", "en": "Amp Head"},
    "category.Cabinet": {"ko": "캐비닛", "en": "Cabinet"},
    "category.Modulation": {"ko": "모듈레이션", "en": "Modulation"},
    "category.Delay": {"ko": "딜레이", "en": "Delay"},
    "category.Reverb": {"ko": "리버브", "en": "Reverb"},
    "category.EQ": {"ko": "EQ", "en": "EQ"},
    "reason.gate": {"ko": "하이게인 노이즈와 풀믹스 저역 오검출 억제", "en": "Suppress high-gain noise and low-frequency false positives from a full mix"},
    "reason.compressor": {"ko": "클린 어택을 유지하면서 다이내믹 정리", "en": "Control dynamics while preserving clean attack"},
    "reason.drive": {"ko": "분석된 포화도와 어택에 맞춘 프런트엔드", "en": "Front end adjusted to the measured saturation and attack"},
    "reason.amp": {"ko": "코어 게인·EQ·다이내믹을 담당", "en": "Provides the core gain, EQ, and dynamics"},
    "reason.cab": {"ko": "TMP 캐비닛 모델, 마이크 위치와 컷 필터로 최종 캐릭터 구성", "en": "Shapes the final character with the TMP cabinet model, mic position, and cut filters"},
    "reason.mod": {"ko": "주기적 레벨 변화와 스테레오 폭 추정치 반영", "en": "Reflects periodic level movement and estimated stereo width"},
    "reason.delay": {"ko": "온셋 자기상관에서 추정한 반복 시간과 공간감 반영", "en": "Uses repeat timing and ambience estimated from onset autocorrelation"},
    "reason.reverb": {"ko": "잔향 꼬리·스테레오 폭 추정치 반영", "en": "Reflects the estimated decay tail and stereo width"},
    "reason.eq": {"ko": "풀믹스의 불필요한 저역·초고역을 안전하게 정리", "en": "Safely removes unnecessary lows and extreme highs from the full mix"},
    "limit.full_mix": {"ko": "풀믹스 영향이 커서 게인·리버브 수치는 넓은 범위의 시작점입니다.", "en": "Full-mix influence is high, so gain and reverb values are broad starting points."},
    "limit.real_cab": {"ko": "실제 캐비닛을 사용하므로 Cabinet/IR 블록을 제외했습니다.", "en": "The Cabinet/IR block is omitted because a real guitar cabinet is in use."},
    "limit.reference_cab": {"ko": "기준 조합의 캐비닛은 {cabinet}입니다. 실제 캐비닛·스피커가 다르면 EQ를 직접 조정하세요.", "en": "The reference combination uses {cabinet}. Adjust EQ manually if your real cabinet or speaker differs."},
    "limit.amp_front": {"ko": "앰프 전면 입력에서는 코어 앰프 톤을 복원할 수 없어 이펙트 중심으로 추천합니다.", "en": "An amp's front input cannot reproduce the core amp model, so this recipe focuses on effects."},
    "route.high": {"ko": "높음 · 추천 블록 전체 적용", "en": "High · all recommended blocks apply"},
    "route.medium": {"ko": "중간 · 실제 캐비닛 영향 확인 필요", "en": "Medium · verify the real cabinet's influence"},
    "route.low": {"ko": "제한적 · 실제 앰프가 코어 톤 담당", "en": "Limited · the real amp provides the core tone"},
    "warning.inference": {"ko": "이 결과는 원 장비를 식별한 것이 아니라, 측정 특징에 가까운 Tone Master Pro 시작점을 추천합니다.", "en": "This does not identify the original equipment; it recommends Tone Master Pro starting points close to the measured features."},
    "warning.manual_apply": {"ko": "프리셋 자동 쓰기 API가 공개되지 않아 Pro Control 또는 본체에서 값을 수동 입력해야 합니다.", "en": "Because no public preset-writing API is available, enter the values manually in Pro Control or on the unit."},
    "warning.full_mix": {"ko": "드럼·베이스·심벌 등 풀믹스의 영향 가능성이 감지되었습니다. 기타가 단독으로 들리는 10–30초 구간을 쓰면 정확도가 올라갑니다.", "en": "Possible influence from drums, bass, cymbals, or the full mix was detected. A 10–30 second isolated-guitar passage will improve accuracy."},
    "warning.clipping": {"ko": "원본 클리핑이 감지되어 포화도 추정 오차가 커질 수 있습니다.", "en": "Source clipping was detected and may increase saturation-estimation error."},
    "warning.reference_unavailable": {"ko": "선택한 구간에서 기준 스펙트럼을 만들 신호가 부족해 실시간 톤 비교를 사용할 수 없습니다.", "en": "The selected passage has too little spectral signal for live tone comparison."},
    "warning.short": {"ko": "분석 구간이 매우 짧습니다. 여러 코드와 어택이 포함된 더 긴 구간을 권장합니다.", "en": "The analyzed range is very short. Use a longer passage containing varied chords and attacks."},
    "step.new_preset": {"ko": "Tone Master Pro 또는 Pro Control에서 새 프리셋을 만듭니다.", "en": "Create a new preset on Tone Master Pro or in Pro Control."},
    "step.series": {"ko": "Instrument Series 경로에 추천 블록을 위에서부터 순서대로 추가합니다.", "en": "Add the recommended blocks from top to bottom in an Instrument Series path."},
    "step.amp_only": {"ko": "Amp는 Amp Only(헤드) 변형을 선택하고 별도 Cabinet 블록을 사용합니다.", "en": "Choose the Amp Only (head) variant and use a separate Cabinet block."},
    "step.power_amp_real_cab": {"ko": "Amp Only(헤드) 블록은 사용하되 Cabinet/IR은 넣지 않고 Tone Master Pro 출력을 실제 파워앰프와 기타 캐비닛에 연결합니다.", "en": "Use the Amp Only (head) block, omit Cabinet/IR, and connect Tone Master Pro to the real power amp and guitar cabinet."},
    "step.amp_front": {"ko": "Amp와 Cabinet 블록은 넣지 않습니다. 실제 앰프의 채널·게인·EQ가 코어 톤을 담당하도록 맞춥니다.", "en": "Omit Amp and Cabinet blocks. Set the real amp's channel, gain, and EQ to provide the core tone."},
    "step.parameters": {"ko": "각 파라미터를 표시값에 맞춘 뒤 프리셋 볼륨으로 최종 음량만 맞춥니다.", "en": "Enter the displayed parameters, then use preset volume only for final level matching."},
    "step.ab": {"ko": "원곡과 같은 음량으로 A/B하고 Gain → Cab/Mic → EQ → 공간계 순으로 미세 조정합니다.", "en": "Level-match and A/B against the reference, then fine-tune Gain → Cab/Mic → EQ → ambience."},
    "step.ab_power_amp": {"ko": "원곡과 같은 음량으로 A/B하고 Gain → 실제 캐비닛에 맞춘 Amp EQ → 공간계 순으로 미세 조정합니다.", "en": "Level-match and A/B against the reference, then fine-tune Gain → Amp EQ for the real cabinet → ambience."},
    "step.ab_amp_front": {"ko": "원곡과 같은 음량으로 A/B하고 실제 앰프의 채널·게인·EQ를 먼저 맞춘 뒤 드라이브와 공간계를 조정합니다.", "en": "Level-match and A/B against the reference, set the real amp's channel, gain, and EQ first, then adjust drive and ambience."},
    "pickup.strat_bridge": {"ko": "Strat 싱글코일 - 브리지", "en": "Strat single-coil - bridge"},
    "pickup.strat_neck": {"ko": "Strat 싱글코일 - 넥", "en": "Strat single-coil - neck"},
    "pickup.tele_bridge": {"ko": "Tele 싱글코일 - 브리지", "en": "Tele single-coil - bridge"},
    "pickup.p90": {"ko": "P-90", "en": "P-90"},
    "pickup.humbucker_bridge": {"ko": "험버커 - 브리지", "en": "Humbucker - bridge"},
    "pickup.humbucker_neck": {"ko": "험버커 - 넥", "en": "Humbucker - neck"},
    "pickup.unknown": {"ko": "직접 입력/모름", "en": "Direct input / Unknown"},
    "pickup_note.strat_bridge": {"ko": "낮은 출력과 밝은 브리지 싱글코일 보정", "en": "Corrects for a lower-output, bright bridge single-coil"},
    "pickup_note.strat_neck": {"ko": "낮은 출력과 넥 픽업의 두꺼운 저역 보정", "en": "Corrects for lower output and thicker neck-pickup lows"},
    "pickup_note.tele_bridge": {"ko": "강한 어택과 밝은 브리지 픽업 보정", "en": "Corrects for a sharp attack and bright bridge pickup"},
    "pickup_note.p90": {"ko": "중간 출력 P-90 기준", "en": "Uses a medium-output P-90 reference"},
    "pickup_note.humbucker_bridge": {"ko": "높은 출력과 어두운 브리지 험버커 보정", "en": "Corrects for a higher-output, darker bridge humbucker"},
    "pickup_note.humbucker_neck": {"ko": "높은 출력과 넥 픽업의 풍부한 저역 보정", "en": "Corrects for high output and full neck-pickup lows"},
    "pickup_note.unknown": {"ko": "픽업 보정 없음", "en": "No pickup correction"},
    "mix.auto": {"ko": "풀믹스/영상 → AI 기타 분리 (권장)", "en": "Full mix/video → AI guitar isolation (recommended)"},
    "mix.isolated": {"ko": "이미 기타만 있는 파일 → 분리 생략", "en": "Guitar-only file → skip separation"},
    "mix.full_mix": {"ko": "풀믹스 → AI 기타 분리 (호환 모드)", "en": "Full mix → AI guitar isolation (compatibility mode)"},
    "output.frfr": {"ko": "FRFR / 헤드폰 / USB / PA", "en": "FRFR / headphones / USB / PA"},
    "output.power_amp_cab": {"ko": "파워앰프 + 실제 기타 캐비닛 (캐비닛 제외)", "en": "Power amp + real guitar cabinet (omit cab block)"},
    "output.amp_front": {"ko": "기타 앰프 전면 입력 (앰프/캐비닛 제외)", "en": "Guitar amp front input (omit amp/cab blocks)"},
    "feature.saturation": {"ko": "포화도", "en": "Saturation"},
    "feature.brightness": {"ko": "밝기", "en": "Brightness"},
    "feature.body": {"ko": "바디", "en": "Body"},
    "feature.compression": {"ko": "압축감", "en": "Compression"},
    "feature.ambience": {"ko": "공간감", "en": "Ambience"},
    "feature.modulation": {"ko": "모듈레이션", "en": "Modulation"},
    "feature.delay": {"ko": "딜레이 단서", "en": "Delay evidence"},
    "feature.stereo_width": {"ko": "스테레오 폭", "en": "Stereo width"},
    "feature.contamination": {"ko": "풀믹스 영향", "en": "Full-mix influence"},
    "feature.confidence": {"ko": "분석 신뢰도", "en": "Analysis confidence"},
    "feature.bpm": {"ko": "추정 BPM", "en": "Estimated BPM"},
    "feature.delay_ms": {"ko": "반복 시간 후보", "en": "Repeat-time candidate"},
    "feature.centroid": {"ko": "스펙트럼 중심", "en": "Spectral centroid"},
    "feature.dynamic_range": {"ko": "다이내믹 범위", "en": "Dynamic range"},
    "feature.rms": {"ko": "RMS", "en": "RMS"},
    "feature.peak": {"ko": "Peak", "en": "Peak"},
    "ui.input_method": {"ko": "입력 방법", "en": "Input method"},
    "input.local": {"ko": "오디오·영상 파일 또는 YouTube 링크", "en": "Local file or YouTube link"},
    "link.paste": {"ko": "YouTube 링크 붙여넣기", "en": "Paste YouTube link"},
    "link.notice": {"ko": "저장·분석 허용 영상만", "en": "Authorized videos only"},
    "error.mac_links": {"ko": "이 macOS 버전에서는 링크를 지원하지 않습니다. Mac에 저장된 오디오나 영상 파일을 선택하세요.", "en": "This macOS build does not support links. Choose an audio or video file on your Mac."},
    "link.bad": {"ko": "YouTube 동영상 주소 하나를 복사해 주세요.", "en": "Copy one YouTube video link."},
    "link.ready": {"ko": "시작 시간을 확인하고 분석을 누르세요.", "en": "Check the start time and select Analyze."},
    "link.consent": {
        "ko": "YouTube와 권리자가 다운로드·분석을 허용한 영상만 사용하세요.\n\nGitHub 공식 배포처에서 yt-dlp와 Deno를 받아 검증 후 실행합니다. 처음 약 68 MB를 받으며, 도구가 손상되면 다시 받습니다. 영상 주소는 YouTube에 요청하고 음원은 이 PC에서 분석합니다. 브라우저 쿠키는 사용하지 않습니다. 임시 음원은 정상 종료 시 삭제됩니다.\n\n이 조건으로 링크 분석을 사용하시겠습니까?",
        "en": "Only use videos that YouTube and the rights holder allow you to download and analyze.\n\nTMP downloads, verifies and runs yt-dlp and Deno from official GitHub releases (about 68 MB initially, downloaded again if damaged). The video ID is requested from YouTube. Analysis is local. No browser cookies are used. Temporary audio is removed on normal exit.\n\nEnable link analysis?"},
    "input.record": {"ko": "PC 재생음 또는 오디오 입력 녹음", "en": "Record PC playback or audio input"},
    "ui.record_device": {"ko": "녹음 장치", "en": "Recording device"},
    "ui.refresh_devices": {"ko": "새로고침", "en": "Refresh"},
    "ui.record_limit": {"ko": "최대 녹음 시간 (초)", "en": "Maximum recording time (seconds)"},
    "ui.start_record": {"ko": "재생음 녹음 시작", "en": "Start playback recording"},
    "ui.stop_record": {"ko": "녹음 중지", "en": "Stop recording"},
    "ui.cancel_analysis": {"ko": "분석 취소", "en": "Cancel analysis"},
    "ui.source_section": {"ko": "1 · 입력 소스", "en": "1 · Input source"},
    "ui.tone_stems": {"ko": "분리 후 믹서에서 들을 악기", "en": "Solo in mixer after separation"},
    "ui.track_hint": {"ko": "선택한 악기는 믹서에서 솔로로 준비됩니다. 선택하지 않으면 톤만 분석합니다.", "en": "Selected tracks start soloed. Leave unchecked to skip the mixer."},
    "ui.track_off": {"ko": "전체 믹스의 톤 분석에서 선택할 수 있습니다.", "en": "Available for full-mix tone analysis."},
    "ui.tone_section": {"ko": "2 · 기타 및 출력 조건", "en": "2 · Guitar and output settings"},
    "ui.record_notice": {"ko": "PC 재생음은 출력 장치(loopback)를 고르세요. 저작권·서비스 이용 조건을 지킬 책임은 사용자에게 있습니다.", "en": "For PC playback, choose an output (loopback) device. You are responsible for copyright and service terms."},
    "record.loopback": {"ko": "PC 재생음", "en": "PC playback"},
    "record.input": {"ko": "오디오 입력", "en": "Audio input"},
    "status.recording_ready": {"ko": "재생할 곡을 준비한 뒤 녹음을 시작하세요.", "en": "Prepare playback, then start recording."},
    "status.recording_complete": {"ko": "녹음 완료 · {seconds:.1f}초 · 이제 톤 분석을 시작할 수 있습니다.", "en": "Recording complete · {seconds:.1f}s · Ready for tone analysis."},
    "status.recording_stopped": {"ko": "녹음을 중지하는 중…", "en": "Stopping recording…"},
    "status.cancelling": {"ko": "현재 처리 구간이 끝나는 대로 분석을 취소합니다…", "en": "Cancelling after the current processing block finishes…"},
    "error.no_capture_devices": {"ko": "사용 가능한 녹음 장치를 찾지 못했습니다.", "en": "No recording devices were found."},
    "error.record_device": {"ko": "녹음 장치를 열지 못했습니다: {detail}", "en": "Could not open the recording device: {detail}"},
    "error.record_device_missing": {"ko": "선택한 녹음 장치를 더 이상 찾을 수 없습니다.", "en": "The selected recording device is no longer available."},
    "error.record_failed": {"ko": "녹음 실패: {detail}", "en": "Recording failed: {detail}"},
    "error.record_too_short": {"ko": "녹음이 3초 미만이라 분석할 수 없습니다.", "en": "The recording is shorter than 3 seconds and cannot be analyzed."},
    "error.cancelled": {"ko": "사용자가 분석을 취소했습니다.", "en": "Analysis was cancelled by the user."},
    "error.separator_runtime": {"ko": "AI 기타 분리 런타임을 불러오지 못했습니다: {detail}", "en": "Could not load the AI guitar-separation runtime: {detail}"},
    "error.separator_model": {"ko": "AI 기타 분리 모델을 불러오지 못했습니다. 모델 파일 또는 런타임 오류를 확인해 주세요: {detail}", "en": "Could not load the AI guitar model. Check the model files or runtime error: {detail}"},
    "error.separator_network": {"ko": "AI 모델 다운로드 서버에 연결하지 못했습니다. 인터넷이 연결되어 있어도 서버 접근·방화벽·인증서 문제일 수 있습니다. 다시 시도해 주세요: {detail}", "en": "Could not reach the AI model download server. Server access, firewall, or certificate issues can occur even when internet is connected. Please retry: {detail}"},
    "error.separator_cache": {"ko": "AI 모델 캐시 파일에 접근하지 못했습니다. 저장 공간과 폴더 쓰기 권한을 확인해 주세요: {detail}", "en": "Could not access the AI model cache. Check free disk space and folder permissions: {detail}"},
    "error.separator_memory": {"ko": "AI 모델을 준비할 메모리가 부족합니다. 다른 프로그램을 닫거나 CPU 모드로 다시 시도해 주세요: {detail}", "en": "Not enough memory to prepare the AI model. Close other programs or retry in CPU mode: {detail}"},
    "error.separator_no_guitar": {"ko": "선택한 AI 모델에 guitar stem 출력이 없습니다.", "en": "The selected AI model has no guitar-stem output."},
    "error.separator_format": {"ko": "AI 분리 입력은 44.1 kHz 16-bit PCM이어야 합니다.", "en": "AI separation input must be 44.1 kHz 16-bit PCM."},
    "error.separation_failed": {"ko": "AI 기타 분리 실패: {detail}", "en": "AI guitar separation failed: {detail}"},
    "error.separation_empty": {"ko": "AI가 기타 stem을 만들지 못했습니다.", "en": "The AI did not produce a guitar stem."},
    "error.guitar_not_found": {"ko": "분리된 guitar stem이 거의 무음입니다. 기타가 실제로 들리는 곡인지 확인해 주세요.", "en": "The separated guitar stem is nearly silent. Check that the source contains audible guitar."},
    "error.cuda_unavailable": {"ko": "NVIDIA CUDA를 사용할 수 없습니다. 자동 선택 또는 CPU를 선택해 주세요. ({detail})", "en": "NVIDIA CUDA is unavailable. Choose Auto or CPU. ({detail})"},
    "progress.separator_model": {"ko": "Demucs 기타 분리 모델 준비 중 · 첫 실행이면 모델을 내려받습니다…", "en": "Preparing the Demucs guitar model · the first run downloads the model…"},
    "progress.overall": {"ko": "전체 단계 {percent:.1f}% · 경과 {elapsed}", "en": "Overall stages {percent:.1f}% · Elapsed {elapsed}"},
    "progress.stem_overall": {"ko": "MR 만들기 {percent:.1f}% · 경과 {elapsed}", "en": "Creating MR {percent:.1f}% · Elapsed {elapsed}"},
    "progress.separator_cache": {"ko": "AI 모델 캐시 확인 중…", "en": "Checking the AI model cache…"},
    "progress.separator_download": {"ko": "모델 다운로드 · {filename} · {downloaded_mb}/{total_mb} MB ({percent}%)", "en": "Model download · {filename} · {downloaded_mb}/{total_mb} MB ({percent}%)"},
    "progress.separator_download_bytes": {"ko": "모델 다운로드 · {filename} · {downloaded_mb} MB 수신", "en": "Model download · {filename} · {downloaded_mb} MB received"},
    "progress.separator_loading": {"ko": "모델 다운로드 확인 완료 · 메모리에 불러오는 중…", "en": "Model download checked · loading into memory…"},
    "progress.separating_segment": {"ko": "기타 분리 · {current}/{total} 조각 · 음원 {completed_seconds}/{total_seconds}초 처리 완료", "en": "Isolating guitar · chunk {current}/{total} · {completed_seconds}/{total_seconds}s of audio processed"},
    "progress.separating_chunk": {"ko": "건반·베이스·드럼 등을 제외하고 기타 분리 중 · {current}/{total} 조각", "en": "Isolating guitar from keys, bass, drums, and other sounds · chunk {current}/{total}"},
    "progress.separation_done": {"ko": "guitar stem 분리 완료 · 이제 기타 소리만 분석합니다.", "en": "Guitar stem isolated · only the guitar audio will now be analyzed."},
    "progress.separation_skipped": {"ko": "사용자 지정: 이미 기타 단독인 파일이라 AI 분리를 생략했습니다.", "en": "User setting: skipped AI separation because the file is already guitar-only."},
    "progress.recording": {"ko": "녹음 중 · {elapsed:.1f}/{limit:.0f}초", "en": "Recording · {elapsed:.1f}/{limit:.0f}s"},
    "warning.separation_experimental": {"ko": "추천값은 AI로 분리한 guitar stem만 사용했습니다. 다만 소스 분리는 잔여 악기 누출이나 인공음을 만들 수 있습니다.", "en": "Recommendations use only the AI-isolated guitar stem, but source separation can leave bleed or artifacts."},
    "value.level_match": {"ko": "{value} (레벨 매칭용)", "en": "{value} (for level matching)"},
    "ui.debug_bundle": {"ko": "디버그 번들 ZIP", "en": "Debug bundle ZIP"},
    "ui.guitar_source": {"ko": "분석 오디오", "en": "Analyzed audio"},
    "ui.guitar_stem_only": {"ko": "AI 분리 guitar stem만 사용", "en": "AI-isolated guitar stem only"},
    "ui.separator_model": {"ko": "기타 분리 모델", "en": "Guitar-isolation model"},
    "compute.auto": {"ko": "자동 선택 (권장)", "en": "Auto (recommended)"},
    "compute.cuda": {"ko": "NVIDIA GPU (CUDA)", "en": "NVIDIA GPU (CUDA)"},
    "compute.cpu": {"ko": "CPU (호환 모드)", "en": "CPU (compatibility mode)"},
    "diag.compute_preference": {"ko": "선택한 가속 모드", "en": "Selected acceleration mode"},
    "diag.recommended_device": {"ko": "자동 선택 결과", "en": "Auto-selected device"},
    "diag.effective_device": {"ko": "이번 분석의 실제 연산 장치", "en": "Active device for this analysis"},
    "diag.cuda_available": {"ko": "CUDA 사용 가능", "en": "CUDA available"},
    "diag.cuda_build": {"ko": "PyTorch CUDA 빌드", "en": "PyTorch CUDA build"},
    "diag.gpu_model": {"ko": "GPU 모델", "en": "GPU model"},
    "diag.gpu_memory": {"ko": "GPU 전체/여유 메모리", "en": "GPU total/free memory"},
    "diag.runtime_versions": {"ko": "PyTorch / CUDA", "en": "PyTorch / CUDA"},
    "diag.model_cache": {"ko": "Demucs 모델 캐시", "en": "Demucs model cache"},
    "diag.requested_device": {"ko": "분석 요청 장치", "en": "Requested analysis device"},
    "diag.inference_time": {"ko": "AI 추론 시간", "en": "AI inference time"},
    "diag.chunk_speed": {"ko": "30초 조각 평균", "en": "Average per 30-second chunk"},
    "diag.realtime_factor": {"ko": "AI 처리 속도", "en": "AI processing speed"},
    "diag.peak_gpu_memory": {"ko": "GPU 최대 사용 메모리", "en": "Peak GPU memory"},
    "diag.fallback_reason": {"ko": "CPU 전환 이유", "en": "CPU fallback reason"},
    "diag.native_dsp": {"ko": "DSP 실행 방식", "en": "DSP execution"},
    "diag.hardware_status": {"ko": "하드웨어 확인", "en": "Hardware check"},
    "value.checking": {"ko": "확인 중…", "en": "Checking…"},
    "value.available": {"ko": "사용 가능", "en": "Available"},
    "value.unavailable": {"ko": "사용 불가", "en": "Unavailable"},
    "value.yes": {"ko": "예", "en": "Yes"},
    "value.no": {"ko": "아니요", "en": "No"},
    "value.unknown": {"ko": "확인되지 않음", "en": "Unknown"},
    "value.cached": {"ko": "준비됨", "en": "Ready"},
    "value.not_cached": {"ko": "첫 분석 시 다운로드", "en": "Downloads on first analysis"},
    "value.not_applicable": {"ko": "적용 안 됨 · 기타 분리 생략", "en": "Not used · isolation skipped"},
    "value.numpy_native": {"ko": "NumPy 네이티브 벡터 연산 · 실시간 C++ 엔진 확장 준비", "en": "Native NumPy vector kernels · ready for a future real-time C++ engine"},
    "ui.voicing_tab": {"ko":"코드표","en":"Chord chart"},
    "ui.chart_view": {"ko": "코드표", "en": "chord chart"},
    "ui.chart_bpm": {"ko": "템포 (BPM)", "en": "Tempo (BPM)"},
    "ui.chart_meter": {"ko": "마디당 박", "en": "Beats/bar"},
    "ui.chart_downbeat": {"ko": "첫 마디 시작 (초)", "en": "First bar (s)"},
    "ui.chart_apply": {"ko": "적용", "en": "Apply"},
    "ui.chart_settings": {"ko": "마디 설정", "en": "Grid settings"},
    "ui.chart_manual_notice": {"ko": "임시 마디 격자 · BPM은 추정값, 기본 4박입니다. 첫 마디는 선택 구간 기준 초이며 직접 보정하세요. 박자·강박 자동 검출이나 변속 추적은 아닙니다.", "en": "Tentative grid · estimated BPM, default 4 beats. First bar is seconds from the selected excerpt; correct it manually. Meter/downbeats and tempo changes are not detected."},
    "ui.chart_invalid": {"ko": "설정을 확인하세요: BPM 20–300, 마디당 박 2–12 정수, 첫 마디는 유한한 초. 전체 마디 수는 10,000개 이하여야 합니다.", "en": "Check settings: BPM 20–300, 2–12 integer beats/bar, finite first-bar seconds; at most 10,000 bars."},
    "ui.chart_pickup": {"ko": "못갖춘 {bar}", "en": "Pickup {bar}"},
    "ui.chart_beat": {"ko": "{beat}박", "en": "Beat {beat}"},
    "ui.chart_source_guitar_stem": {"ko": "기타 분리음 · 추정 코드", "en": "Guitar stem · estimated chords"},
    "ui.chart_source_provided_audio": {"ko": "선택 오디오 · 추정 코드", "en": "Selected audio · estimated chords"},
    "ui.chart_source_original_mix": {"ko":"전체 음원 · 코드 분석","en":"Whole recording · song chords"},
    "ui.voicing_intro": {"ko":"코드 기호 아래에서 관측음·분석 근거·다른 후보를 확인하세요.","en":"See observed notes, evidence and alternative candidates below the chord symbols."},
    "ui.voicing_empty": {"ko": "신뢰할 수 있는 코드 구간을 찾지 못했습니다.", "en": "No sufficiently reliable chord segment was found."},
    "ui.voicing_candidates_available": {"ko": "코드를 확정하지 못했습니다. 아래 후보·근거를 확인하거나 직접 수정하세요.", "en": "Chords remain unresolved. Review the candidates and evidence below, or edit them."},
    "ui.voicing_source_guitar_stem": {"ko": "분석 대상 · AI가 분리한 기타 신호. 코드는 추정 후보이며 실제 현·프렛 검출은 아닙니다.", "en": "Analyzed source · AI-isolated guitar. Chords are estimates, not detected strings or frets."},
    "ui.voicing_source_provided_audio": {"ko": "분석 대상 · 사용자가 선택한 오디오. 기타 외 악기가 포함되면 전체 화성이 반영될 수 있습니다.", "en": "Analyzed source · User-selected audio. Other instruments may contribute to the harmony."},
    "ui.voicing_source_original_mix": {"ko":"전체 음원을 바탕으로 추정한 곡의 화성입니다. 특정 악기의 연주나 운지를 뜻하지 않습니다.","en":"Song harmony estimated from the whole recording, not an instrument part or fingering."},
    "ui.voicing_diagnostics": {"ko": "코드 근거가 있는 창 {reliable}/{total} · 활성 창 {active} · 입력 RMS {rms} dBFS", "en": "Chord-supported windows {reliable}/{total} · Active windows {active} · Input RMS {rms} dBFS"},
    "ui.voicing_time_note": {"ko": "시간은 원본 파일 위치입니다(선택 구간 시작 {start:.1f}초). 근거 점수는 템플릿 적합도이며 상단 톤 분석 신뢰도·정답 확률과 다릅니다. 실제 연주·악보와 함께 확인하세요.", "en": "Times refer to the original file (selection starts at {start:.1f}s). Evidence scores describe template fit, not tone-analysis confidence or an accuracy probability. Check against the performance or score."},
    "ui.voicing_fallback_selected": {"ko": "기타 분리음의 근거가 약해 원본 믹스를 보조 분석했습니다. 톤 추천과 Reference Compare의 분석 신호는 바꾸지 않았습니다.", "en": "Limited guitar-stem evidence triggered a separate original-mix analysis. Tone recipes and Reference Compare still use the original analysis signal."},
    "ui.voicing_fallback_unavailable": {"ko": "원본 보조 분석을 완료하지 못해 기타 신호 결과를 유지했습니다. 원본 파일이 그대로 있는지 확인해 주세요.", "en": "The auxiliary analysis was unavailable; guitar results were retained. Check that the original file is still accessible."},
    "ui.voicing_fallback_no_better": {"ko": "원본 믹스도 확인했지만 더 안정적인 코드 근거를 얻지 못해 기존 결과를 유지했습니다.", "en": "The original mix did not provide stronger chord evidence, so the original results were retained."},
    "ui.voicing_weak_stem": {"ko": "분리된 기타 신호가 매우 약합니다. 기타가 실제로 포함된 음원인지 확인하고 아래 후보를 청음으로 검토하세요.", "en": "The isolated guitar signal is very weak. Check that audible guitar is present and review any candidates by ear."},
    "ui.voicing_hint_generic": {"ko": "보완 방법 · 화음이 뚜렷하게 유지되는 10–30초 구간을 선택하세요. 단음 리프·드럼·잡음만 있는 구간은 코드로 확정하지 않습니다.", "en": "Try a 10–30 second passage with sustained, audible harmony. Single-note riffs, drums and noise alone are not confirmed as chords."},
    "ui.voicing_hint_quiet": {"ko": "입력이 무음이거나 측정하기에 너무 약합니다. 더 잘 들리는 구간이나 기타가 포함된 원본을 선택하세요.", "en": "The input is silent or too weak to measure. Choose an audible passage or a source containing guitar."},
    "ui.voicing_mix_profile": {"ko": "원본 믹스 화성 참고", "en": "Original-mix harmony reference"},
    "ui.voicing_unknown": {"ko": "? · 코드 미확정", "en": "? · Chord undetermined"},
    "ui.voicing_truncated": {"ko": "표시 제한 · 전체 {total}개 구간을 {shown}개로 요약했습니다. 제한 때문에 생략된 후보는 미확정 구간으로 표시합니다.", "en": "Display limit · Summarized {total} segments into {shown}. Candidates omitted by the limit are shown as undetermined spans."},
    "warning.weak_guitar": {"ko": "분리된 기타 신호가 매우 약해 톤 추천이 불안정할 수 있습니다. 반주곡에 기타가 포함되어 있는지 확인하세요. 원본 믹스 화성 참고는 기타 톤 분석을 대체하지 않습니다.", "en": "The isolated guitar is very weak, so tone recommendations may be unreliable. Check whether the backing track contains guitar. Original-mix harmony does not replace guitar-tone analysis."},
    "ui.voicing_time": {"ko": "시간", "en": "Time"},
    "ui.voicing_chord": {"ko": "추정 코드", "en": "Estimated chord"},
    "ui.voicing_notes": {"ko": "구성음 후보", "en": "Candidate pitch classes"},
    "ui.voicing_profile": {"ko": "보이싱 특성", "en": "Voicing profile"},
    "ui.voicing_confidence": {"ko": "근거 점수", "en": "Evidence score"},
    "ui.voicing_observed_notes": {"ko": "검출 구성음 후보", "en": "Observed pitch-class candidates"},
    "ui.voicing_template_notes": {"ko": "코드 해석의 구성음", "en": "Chord-template pitch classes"},
    "ui.voicing_alternatives": {"ko": "다른 해석", "en": "Alternative readings"},
    "ui.voicing_ambiguous": {"ko": "여러 코드 해석이 가능합니다. 구성음과 베이스를 함께 확인하세요.", "en": "Several chord readings are plausible. Check the pitch classes and bass together."},
    "ui.voicing_window_support": {"ko": "이 구간의 {supported}/{total}개 분석 창에 근거", "en": "Supported by {supported}/{total} windows in this interval"},
    "ui.playable_shapes": {"ko": "연주 후보(검출 아님)", "en": "Playable candidates (not detected)"},
    "ui.voicing_limit": {"ko":"코드 이름은 같은 구성음에서도 여러 해석이 가능합니다. 근거 점수는 정답 확률이 아니며, 멜로디·배음·드럼과 빠른 변화는 직접 확인하세요.","en":"The same pitch collection can have multiple chord names. Evidence scores are not accuracy probabilities; review melody, overtones, percussion and fast changes."},
    "voicing.register.low": {"ko": "낮은 음역", "en": "low register"},
    "voicing.register.mid": {"ko": "중간 음역", "en": "mid register"},
    "voicing.register.high": {"ko": "높은 음역", "en": "high register"},
    "voicing.register.unknown": {"ko": "음역 불명", "en": "register unknown"},
    "voicing.spacing.close": {"ko": "좁은 간격", "en": "close spacing"},
    "voicing.spacing.medium": {"ko": "중간 간격", "en": "medium spacing"},
    "voicing.spacing.wide": {"ko": "넓은 간격", "en": "wide spacing"},
    "voicing.spacing.unknown": {"ko": "간격 불명", "en": "spacing unknown"},
    "voicing.inversion.root": {"ko": "근음 베이스", "en": "root in bass"},
    "voicing.inversion.inversion": {"ko": "역위 가능", "en": "possible inversion"},
    "voicing.inversion.uncertain": {"ko": "베이스 불확실", "en": "bass uncertain"},
    "voicing.inversion.unknown": {"ko": "역위 불명", "en": "inversion unknown"},
    "progress.voicing": {"ko":"전체 음원의 코드 흐름을 분석하는 중…","en":"Analyzing the chord sequence of the full mix…"},
    "progress.voicing_done": {"ko":"전체 음원 코드 진행 계산 완료","en":"Song chord progression complete"},
    "progress.voicing_mix": {"ko": "기타 코드 근거가 약해 원본 믹스의 화성을 보조 분석 중…", "en": "Limited guitar-chord evidence · checking original-mix harmony…"},
    "dialog.wait_for_task": {"ko": "녹음·분석·실시간 스펙트럼·MR 만들기 작업이 끝난 뒤 다시 시도해 주세요.", "en": "Try again after recording, analysis, live spectrum monitoring, or MR creation finishes."},
    "dialog.debug_bundle_title": {"ko": "다른 PC용 디버그 번들 저장", "en": "Save debug bundle for another PC"},
    "status.debug_bundle_saved": {"ko": "디버그 번들 저장 완료 · {path}", "en": "Debug bundle saved · {path}"},
}


if sys.platform == "darwin":
    TEXT.update({
        "input.local": {"ko": "오디오·영상 파일", "en": "Local audio or video file"},
        "ui.stem_source": {"ko": "오디오·영상 파일", "en": "Local audio or video file"},
        "ui.stem_copy_help": {"ko": "다른 탭의 파일과 구간만 복사합니다. 이미 파일을 선택했다면 바로 믹서를 여세요.", "en": "Copies the file and range from the other tab. If a file is already selected, open the mixer directly."},
        "status.analysis_copy_empty": {"ko": "복사할 파일이 없습니다. 현재 MR 탭의 파일은 그대로 믹서에서 사용할 수 있습니다.", "en": "No file to copy. You can still use the current MR file in the mixer."},
        "status.analysis_copied": {"ko": "파일과 구간을 복사했습니다. 악기별 믹서에서 분리를 시작하세요.", "en": "File and range copied. Open the mixer to separate tracks."},
        "error.stem_choose_source": {"ko": "MR을 만들 오디오나 영상 파일을 선택하세요.", "en": "Choose an audio or video file for your MR."},
        "link.bad": TEXT["error.mac_links"],
        "ui.record_notice": {"ko": "마이크나 오디오 인터페이스를 선택하고 macOS에서 마이크 접근을 허용하세요.", "en": "Choose a microphone or audio interface and allow microphone access in macOS."},
    })


CHOICE_KEYS: dict[str, tuple[str, ...]] = {
    "pickup": ("strat_bridge", "strat_neck", "tele_bridge", "p90", "humbucker_bridge", "humbucker_neck", "unknown"),
    "mix": ("auto", "isolated"),
    "output": ("frfr", "power_amp_cab", "amp_front"),
    "compute": ("auto", "cuda", "cpu"),
}

CHOICE_DEFAULTS: dict[str, str] = {
    "pickup": "unknown",
    "mix": "auto",
    "output": "frfr",
    "compute": "auto",
}


def tr(key: str, language: str = "ko", **values: object) -> str:
    """문자열 키를 선택 언어로 번역하고 선택적인 자리표시자를 채운다."""
    localized = TEXT.get(key, {}).get(language)
    if localized is None:
        localized = TEXT.get(key, {}).get("ko", key)
    try:
        return localized.format(**values)
    except (KeyError, ValueError):
        return localized


def chord_display_labels(event: dict, priority: str, language: str) -> tuple[str, str]:
    """현재 유효 이벤트의 근음과 코드명을 선택한 우선순위로 표시한다."""
    from voicing import NOTE_NAMES
    symbol = event.get('symbol', event.get('label', '?')) or '?'
    if event.get('chord_type') == 'unknown':
        symbol = '?'
    pc = event.get('root_pc')
    root = NOTE_NAMES[pc] if type(pc) is int and 0 <= pc < 12 else '?'
    # Older results can retain a full symbol without a root field. Keep the
    # spelling of the selected chord, including a user's enharmonic choice.
    match = re.match(r'([A-G])([#♯b♭]?)', symbol)
    if match:
        step = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[match[1]]
        adjustment = {'#': 1, '♯': 1, 'b': -1, '♭': -1, '': 0}[match[2]]
        if pc is None or (step + adjustment) % 12 == pc:
            root = match[0]
    if priority == 'root':
        return root, tr('analysis.chord_name', language) + ' · ' + symbol
    return symbol, tr('analysis.root', language) + ' · ' + root


def engine_evidence_line(event: dict, language: str) -> str:
    """구간마다 실제로 사용한 엔진별 후보와 최종 기호의 출처를 설명한다."""
    evidence = event.get('evidence') or {}
    labels = evidence.get('engine_labels') or {}
    if not labels:
        return ''
    estimates = ', '.join(method_label(engine, language) + ' ' + symbol for engine, symbol in labels.items())
    line = tr('analysis.engine_estimates', language) + ' · ' + estimates
    source = evidence.get('label_source')
    if source in labels:
        line += ' | ' + tr('analysis.label_source', language) + ' · ' + method_label(source, language)
    return line


def voicing_context_lines(analysis: dict, language: str = "ko") -> list[str]:
    """GUI와 HTML에서 코드의 분석 출처·근거·보조 분석·실패 안내를 일관되게 만든다."""
    source = analysis.get("analysis_source", "guitar_stem")
    if source not in {"guitar_stem", "provided_audio", "original_mix"}:
        source = "provided_audio"
    lines = [tr(f"ui.voicing_source_{source}", language)]
    from song_chords import chord_method_id
    method = chord_method_id(analysis)
    label = method_label(method, language) if method != 'legacy' else tr('analysis.legacy_method', language)
    lines.append(tr('analysis.method_used', language, method=label) + ' · '
                 + tr('analysis.priority_' + analysis.get('priority', 'chord'), language))
    diagnostics = analysis.get("diagnostics", {})
    fallback = analysis.get("fallback", {})
    if fallback.get("selected"):
        lines.append(tr("ui.voicing_fallback_selected", language))
    elif fallback.get("attempted"):
        key = "ui.voicing_fallback_unavailable" if fallback.get("reason") == "fallback_unavailable" else "ui.voicing_fallback_no_better"
        lines.append(tr(key, language))
    if float(fallback.get("primary_input_rms_dbfs", 0.0)) < -50.0 and source == "guitar_stem":
        lines.append(tr("ui.voicing_weak_stem", language))
    if diagnostics and (method in ('legacy', 'cqt', 'fft') or 'input_rms_dbfs' in diagnostics):
        level = float(diagnostics.get("input_rms_dbfs", -240.0))
        rms = f"{level:.1f}" if math.isfinite(level) else "—"
        lines.append(tr("ui.voicing_diagnostics", language, reliable=diagnostics.get("reliable_frame_count", 0),
                        total=diagnostics.get("analyzed_frame_count", 0), active=diagnostics.get("active_frame_count", 0), rms=rms))
    if not any(event.get("chord_type", "unknown") != "unknown" for event in analysis.get("events", [])):
        quiet = diagnostics.get("active_frame_count") == 0 or diagnostics.get("reason") in {"silence", "too_quiet", "silence_or_too_quiet", "silent_or_very_quiet"}
        lines.append(tr("ui.voicing_hint_quiet" if quiet else "ui.voicing_hint_generic", language))
    if diagnostics.get("events_truncated"):
        lines.append(tr("ui.voicing_truncated", language, total=diagnostics.get("event_count_before_limit", 0), shown=len(analysis.get("events", []))))
    lines.append(tr("ui.voicing_time_note", language, start=float(analysis.get("source_start_seconds", 0.0))))
    return lines


def choice_label(group: str, code: str, language: str = "ko") -> str:
    """안정적인 선택 코드에 대응하는 현재 언어의 콤보박스 라벨을 만든다."""
    return tr(f"{group}.{code}", language)


def choice_values(group: str, language: str = "ko") -> tuple[str, ...]:
    """한 선택 그룹에 속한 모든 현재 언어 라벨을 정의 순서대로 반환한다."""
    return tuple(choice_label(group, code, language) for code in CHOICE_KEYS[group])


def choice_code(group: str, label: str) -> str:
    """한국어 또는 영어 라벨을 언어 독립적인 선택 코드로 되돌린다."""
    for code in CHOICE_KEYS[group]:
        if label in {choice_label(group, code, "ko"), choice_label(group, code, "en")}:
            return code
    if group == "mix" and label in {"밴드 풀믹스", "Full band mix", "full_mix"}:
        return "auto"
    if group == "mix" and label in {"기타 단독/타브 영상", "Isolated guitar / tab video"}:
        return "isolated"
    if label in CHOICE_KEYS[group]:
        return label
    return CHOICE_DEFAULTS[group]


def language_code(label: str) -> str:
    """언어 콤보박스 라벨을 ``ko`` 또는 ``en`` 코드로 변환한다."""
    for code, visible in LANGUAGE_LABELS.items():
        if visible == label:
            return code
    return "ko"
